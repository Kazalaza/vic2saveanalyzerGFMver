/* The satellite base with more in it than the satellite has.
   Sentinel-2 cloudless is 10 m a pixel (its zoom 14); closer than that a map server only stretches it, and the picture goes soft.  This
   provider asks for the real tile and does three things to it:
     - from zoom 15 on it cuts the part of the real tile that lies under the new tile, enlarges it and sharpens it (an unsharp mask whose
       radius follows the enlargement), so the ground can be looked at from a few hundred metres up (to zoom 18, about 0.6 m a pixel);
     - it paints what a 10 m pixel cannot hold, from the colours of the pixel it replaces: farmland as a patchwork of fields (each with its
       own crop colour and furrows) cut by hedgerows, tree canopy as speckle, bare ground as grain.  Which of these a pixel is comes from its
       colour (green and bright = field, green and dark = wood, blue = water, white = snow, sandy = bare), so a field is never put on a lake
       or a desert;
     - all of it is a function of where on the Earth the pixel is (metres, not tile pixels), so the fields continue across tile edges and
       stay put as the zoom changes: a hedge seen from 5 km is the same hedge seen from 300 m.
   The pixels are worked in a few small workers (the source of `detailCore` is sent to them as text, which is why it uses nothing from
   outside itself); if workers are not possible the same function runs in the page.
   It is a texture, not a survey: the fields are made up (the real ones are not in a 10 m picture, and the field pattern of 1850 is not in any
   picture), and where the satellite itself shows fields, towns or roads they are the 2020 ones. */
import {UrlTemplateImageryProvider, WebMercatorTilingScheme, Credit} from "@cesium/engine";
import {Event as CEvent} from "@cesium/core";

/** one tile's worth of pixels, `m.data` = RGBA of (size + 2 pad)^2, already enlarged by 2^sh; returns {data} */
export function detailCore(m) {
  const S = m.size, P = m.pad, W = S + 2 * P, d = m.data, z = m.z, sh = m.sh, TX = m.x, TY = m.y, k = m.k;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const sstep = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const hash = (a, b, s) => {
    let h = (Math.imul(a | 0, 0x9E3779B1) + Math.imul(b | 0, 0x85EBCA77) + Math.imul((s | 0) + 1013, 0xC2B2AE3D)) | 0;
    h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D); h ^= h >>> 12; h = Math.imul(h, 0x297A2D39); h ^= h >>> 15; return (h >>> 0) / 4294967296;
  };
  const vnoise = (x, y, s) => {
    const ix = Math.floor(x), iy = Math.floor(y); let fx = x - ix, fy = y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    const a = hash(ix, iy, s), b = hash(ix + 1, iy, s), c = hash(ix, iy + 1, s), e = hash(ix + 1, iy + 1, s);
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + e) * fx * fy;
  };

  // 1. pixels the enlargement could not fill (beyond the edge of the real tile) take the nearest ones
  for (let j = 0; j < W; j++) {
    let lo = -1, hi = -1;
    for (let i = 0; i < W; i++) if (d[(j * W + i) * 4 + 3] > 200) { if (lo < 0) lo = i; hi = i; }
    if (lo < 0) continue;
    for (let i = 0; i < lo; i++) { const o = (j * W + i) * 4, q = (j * W + lo) * 4; d[o] = d[q]; d[o + 1] = d[q + 1]; d[o + 2] = d[q + 2]; d[o + 3] = 255; }
    for (let i = hi + 1; i < W; i++) { const o = (j * W + i) * 4, q = (j * W + hi) * 4; d[o] = d[q]; d[o + 1] = d[q + 1]; d[o + 2] = d[q + 2]; d[o + 3] = 255; }
  }
  for (let j = 0; j < W; j++) {
    if (d[(j * W) * 4 + 3] > 200) continue;
    let s = j - 1; while (s >= 0 && d[(s * W) * 4 + 3] < 200) s--; if (s < 0) { s = j + 1; while (s < W && d[(s * W) * 4 + 3] < 200) s++; }
    if (s < 0 || s >= W) continue;
    d.copyWithin(j * W * 4, s * W * 4, (s + 1) * W * 4);
  }

  // 2. an unsharp mask: the more the tile has been enlarged, the wider and stronger
  const amt = [0.32, 0.55, 0.75, 0.9, 1.0][sh] || 1.0, rad = sh === 0 ? 1 : Math.max(1, Math.round(0.6 * (1 << sh)));
  const N = W * W, A = new Float32Array(N * 3), B = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { A[i * 3] = d[i * 4]; A[i * 3 + 1] = d[i * 4 + 1]; A[i * 3 + 2] = d[i * 4 + 2]; }
  const box = (src, dst, horiz) => {
    const L = 2 * rad + 1, st = horiz ? 3 : W * 3;
    for (let line = 0; line < W; line++) for (let c = 0; c < 3; c++) {
      const base = (horiz ? line * W : line) * 3 + c; let acc = 0;
      const at = n => src[base + clamp(n, 0, W - 1) * st];
      for (let n = -rad; n <= rad; n++) acc += at(n);
      for (let n = 0; n < W; n++) { dst[base + n * st] = acc / L; acc += at(n + rad + 1) - at(n - rad); }
    }
  };
  box(A, B, true);
  const blurred = new Float32Array(N * 3); box(B, blurred, false);
  const out = d;

  // 3. what the satellite cannot see
  const R = 6378137, CW = 2 * Math.PI * R, n2 = Math.pow(2, z);
  const CELL = 190, JIT = 0.85;
  const growth = sh === 0 ? 0.0 : sh === 1 ? 0.45 : 1.0;     // made-up hedges only where the real picture has run out
  for (let j = 0; j < W; j++) {
    const fy = (TY + (j - P + 0.5) / S) / n2;
    const pxM = CW / (S * n2);                          // Web Mercator metres in one pixel (a ground metre at the equator; 0.7 of one at 45 degrees)
    const fieldFade = clamp((CELL / pxM - 1.5) / 3, 0, 1), hedgeFade = clamp((CELL / pxM - 5) / 8, 0, 1) * growth;
    const canopyFade = clamp((11 / pxM - 1.5) / 3, 0, 1), grainFade = clamp(9 / pxM - 0.4, 0, 1);
    for (let i = 0; i < W; i++) {
      const o = (j * W + i) * 4, q = (j * W + i) * 3;
      let r = d[o] + amt * (d[o] - blurred[q]), g = d[o + 1] + amt * (d[o + 1] - blurred[q + 1]), b = d[o + 2] + amt * (d[o + 2] - blurred[q + 2]);
      r = clamp(r, 0, 255); g = clamp(g, 0, 255); b = clamp(b, 0, 255);
      const fx = (TX + (i - P + 0.5) / S) / n2;
      const lum = 0.299 * r + 0.587 * g + 0.114 * b, mx = Math.max(r, g, b), mn = Math.min(r, g, b), sat = (mx - mn) / (mx + 8), green = g - 0.5 * (r + b);
      const wWater = clamp(((b - r) - 4) / 14, 0, 1) * clamp((135 - lum) / 40, 0, 1);
      const wSnow = clamp((lum - 185) / 30, 0, 1) * clamp((0.14 - sat) / 0.08, 0, 1);
      const wForest = clamp((green - 5) / 12, 0, 1) * clamp((105 - lum) / 35, 0, 1);
      let wField = clamp((green + 6) / 14, 0, 1) * (1 - wForest) * clamp(sat / 0.1, 0, 1);
      wField *= 1 - clamp((lum - 150) / 30, 0, 1) * clamp((14 - green) / 10, 0, 1);       // bright and not green: sand or rock, not a field
      wField *= 1 - wWater - wSnow; if (wField < 0) wField = 0;
      const wBare = Math.max(0, 1 - wField - wForest - wWater - wSnow);
      const X = fx * CW, Y = fy * CW;                  // the noise lives in Mercator metres: conformal, so shapes are right and nothing shears; feature size shrinks with cos(latitude)
      let mr = 1, mg = 1, mb = 1, hedge = 0;
      if (wField > 0.04 && fieldFade > 0) {
        // fields run one way over a district of a few km and another way beyond it: the district is the nearest point of a coarse jittered grid
        const rx = X / 2600, ry = Y / 2600, ri = Math.floor(rx), rj = Math.floor(ry);
        let rd = 9, rI = 0, rJ = 0;
        for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
          const a = ri + di, c = rj + dj, dd = (rx - a - 0.5 - (hash(a, c, 21) - 0.5) * 0.9) * (rx - a - 0.5 - (hash(a, c, 21) - 0.5) * 0.9) + (ry - c - 0.5 - (hash(a, c, 22) - 0.5) * 0.9) * (ry - c - 0.5 - (hash(a, c, 22) - 0.5) * 0.9);
          if (dd < rd) { rd = dd; rI = a; rJ = c; }
        }
        const th = (hash(rI, rJ, 20) - 0.5) * 3.1416, tc = Math.cos(th), ts = Math.sin(th), str = 1.15 + 0.8 * hash(rI, rJ, 23);
        const px = (X * tc + Y * ts) / CELL / str, py = (-X * ts + Y * tc) / CELL, ci = Math.floor(px), cj = Math.floor(py);
        let d1 = 9, d2 = 9, f1x = 0, f1y = 0, f2x = 0, f2y = 0, id1 = 0, jd1 = 0;
        for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
          const a = ci + di, c = cj + dj, ax = a + 0.5 + (hash(a, c, 1) - 0.5) * JIT, ay = c + 0.5 + (hash(a, c, 2) - 0.5) * JIT;
          const dd = Math.max(Math.abs(px - ax), Math.abs(py - ay)) + 0.18 * Math.hypot(px - ax, py - ay);   // nearly the max-norm: parcels with square-ish corners
          if (dd < d1) { d2 = d1; f2x = f1x; f2y = f1y; d1 = dd; f1x = ax; f1y = ay; id1 = a; jd1 = c; } else if (dd < d2) { d2 = dd; f2x = ax; f2y = ay; }
        }
        const edge = (d2 - d1) * 0.42 * CELL * (0.5 + 0.5 * str);      // metres to the nearest field boundary (roughly: the lattice is stretched)
        const tone = hash(id1, jd1, 3) * 2 - 1, kind = hash(id1, jd1, 5), ang = th + (hash(id1, jd1, 4) < 0.6 ? 0 : 1.5708) + (hash(id1, jd1, 15) - 0.5) * 0.25;
        const sw = wField * fieldFade * (sh === 0 ? 0.55 : 1);
        let kr, kg, kb;                                                     // crop colours, scaled so that their average over the fields is no change at all
        if (kind < 0.30) { kr = 0.921; kg = 1.003; kb = 1.038; }            // pasture
        else if (kind < 0.62) { kr = 1.089; kg = 1.023; kb = 0.971; }       // ripe grain
        else if (kind < 0.80) { kr = 1.020; kg = 0.895; kb = 0.959; }       // ploughed
        else { kr = 0.960; kg = 1.052; kb = 1.027; }                       // meadow
        const br = 1 + 0.07 * tone;
        mr *= 1 + (kr * br - 1) * sw * 0.65; mg *= 1 + (kg * br - 1) * sw * 0.65; mb *= 1 + (kb * br - 1) * sw * 0.65;
        if (kind >= 0.30 && kind < 0.80) {                                  // furrows, once the pixel is small enough to hold them
          const spacing = 3.2 + 2.6 * hash(id1, jd1, 6), sf = clamp((spacing / pxM - 2.2) / 2.5, 0, 1);
          if (sf > 0) { const s = (X * Math.cos(ang) + Y * Math.sin(ang)) / spacing, v = Math.sin(6.2832 * s) * 0.5; const f = 1 + 0.05 * v * sf * wField; mr *= f; mg *= f; mb *= f; }
        }
        if (hedgeFade > 0) {
          const wob = (vnoise(X / 23, Y / 23, 12) - 0.5) * 3.2 + (vnoise(X / 7, Y / 7, 13) - 0.5) * 1.2, tree = sstep(0.62, 0.8, vnoise(X / 9, Y / 9, 15));
          const hw = Math.max(3.1, 1.15 * pxM) * (0.95 + 0.35 * vnoise(X / 40, Y / 40, 14) + 0.9 * tree), a = (1 - sstep(0.3 * hw, hw, edge + wob)) * hedgeFade * wField * (0.66 + 0.2 * tree);
          if (a > 0.01) hedge = a;
        }
      }
      if (wForest > 0.04 && canopyFade > 0) {
        const n = vnoise(X / 11, Y / 11, 7) + 0.6 * vnoise(X / 4.4, Y / 4.4, 8) + 0.35 * vnoise(X / 2.1, Y / 2.1, 16) - 0.975;
        const f = 1 + 0.40 * n * canopyFade * wForest; mr *= f; mg *= f * 1.01; mb *= f;
      }
      if (wBare > 0.1 && grainFade > 0) {
        const n = vnoise(X / 7, Y / 7, 9) - 0.5, f = 1 + 0.16 * n * grainFade * wBare; mr *= f; mg *= f; mb *= f;
      }
      if (sh > 0) {                                                        // film grain at the texel, so an enlarged picture does not look like plastic
        const gn = (hash(TX * S + i, TY * S + j, 10 + z) - 0.5) * (0.035 + 0.01 * sh) * (1 - 0.8 * wWater - 0.5 * wSnow); mr += gn; mg += gn; mb += gn;
      }
      r *= mr; g *= mg; b *= mb;
      if (hedge > 0) {
        const tex = 0.75 + 0.5 * vnoise(X / 2.5, Y / 2.5, 11);
        r += (34 * tex - r) * hedge; g += (55 * tex - g) * hedge; b += (28 * tex - b) * hedge;
      }
      out[o] = r < 0 ? 0 : r > 255 ? 255 : r; out[o + 1] = g < 0 ? 0 : g > 255 ? 255 : g; out[o + 2] = b < 0 ? 0 : b > 255 ? 255 : b; out[o + 3] = 255;
    }
  }
  return {data: out};
}

/* ---- a small pool of workers running detailCore ---- */
let pool = null, rr = 0, jobId = 0;
function makePool() {
  pool = [];
  try {
    if (typeof Worker === 'undefined' || typeof Blob === 'undefined') return;
    const src = 'const core=' + detailCore.toString() + ';onmessage=function(e){var m=e.data;try{var r=core(m);postMessage({id:m.id,data:r.data},[r.data.buffer]);}catch(x){postMessage({id:m.id,error:String(x)});}};';
    const url = URL.createObjectURL(new Blob([src], {type: 'text/javascript'})), n = Math.max(1, Math.min(3, (navigator.hardwareConcurrency || 4) - 1));
    for (let i = 0; i < n; i++) {
      const w = new Worker(url); w.jobs = new Map();
      w.onmessage = e => { const j = w.jobs.get(e.data.id); if (!j) return; w.jobs.delete(e.data.id); if (e.data.error) j.reject(new Error(e.data.error)); else j.resolve(e.data.data); };
      w.onerror = () => { for (const j of w.jobs.values()) j.reject(new Error('worker')); w.jobs.clear(); pool = []; };
      pool.push(w);
    }
  } catch (e) { pool = []; }
}
function runDetail(m) {
  if (!pool) makePool();
  if (!pool.length) return Promise.resolve(detailCore(m).data);
  const w = pool[rr++ % pool.length], id = ++jobId; m.id = id;
  return new Promise((resolve, reject) => { w.jobs.set(id, {resolve, reject}); try { w.postMessage(m, [m.data.buffer]); } catch (e) { w.jobs.delete(id); reject(e); } });
}

/** the satellite layer: real tiles to `maxReal`, the same tiles worked up beyond that to `maxLevel`; `detail` false gives the tiles as they are */
export class SatProvider {
  constructor({url, maxReal = 14, maxLevel = 18, detail = true, credit}) {
    this.tilingScheme = new WebMercatorTilingScheme(); this.rectangle = this.tilingScheme.rectangle;
    this.tileWidth = 256; this.tileHeight = 256; this.maximumLevel = detail ? maxLevel : maxReal; this.minimumLevel = 0;
    this.tileDiscardPolicy = undefined; this.errorEvent = new CEvent(); this.errorEvent.addEventListener(e => { if (e.timesRetried < 3) e.retry = true; }); this.credit = typeof credit === 'string' ? new Credit(credit) : credit; this.proxy = undefined; this.hasAlphaChannel = false; this.ready = true;
    this._real = new UrlTemplateImageryProvider({url, maximumLevel: maxReal, tileWidth: 256, tileHeight: 256, credit});
    this._maxReal = maxReal; this._detail = detail; this._cache = new Map();
  }
  getTileCredits() { return []; }
  pickFeatures() { return undefined; }
  _fetch(z, x, y, request) {
    const key = z + '/' + x + '/' + y; let p = this._cache.get(key);
    if (p) { this._cache.delete(key); this._cache.set(key, p); return p; }
    const r = this._real.requestImage(x, y, z, request);
    if (!r) return undefined;                                                          // held back by the request throttle: Cesium asks again
    p = Promise.resolve(r).then(img => { if (!img) throw new Error('no tile'); return img; });
    p.catch(() => this._cache.delete(key));
    this._cache.set(key, p);
    if (this._cache.size > 48) this._cache.delete(this._cache.keys().next().value);
    return p;
  }
  requestImage(x, y, level, request) {
    const zr = Math.min(level, this._maxReal), sh = level - zr, p = this._fetch(zr, x >> sh, y >> sh, request);
    return p ? p.then(img => this._work(img, x, y, level, zr, sh), () => this._lower(x, y, level, zr, sh, 0)) : undefined;
  }
  /** the real tile is not there (the imagery has holes, or the server did not answer): the one above it, worked up one step further, so there is no patch of blur */
  _lower(x, y, level, zr, sh, tries) {
    if (zr <= 3 || tries >= 3) throw new Error('no tile');
    const p = this._fetch(zr - 1, x >> (sh + 1), y >> (sh + 1), undefined);
    if (!p) throw new Error('no tile');
    return p.then(img => this._work(img, x, y, level, zr - 1, sh + 1), () => this._lower(x, y, level, zr - 1, sh + 1, tries + 1));
  }
  async _work(img, x, y, level, zr, sh) {
    const sx = x >> sh, sy = y >> sh;
    if (sh === 0 && (!this._detail || level < 9)) return img;                       // from far away nothing but the satellite is wanted (and no cost)
    const S = 256, k = 1 << sh, P = sh <= 2 ? 4 : (1 << sh), W = S + 2 * P, N = img.width || 256, cw = N / k;
    const cv = document.createElement('canvas'); cv.width = cv.height = W;
    const g = cv.getContext('2d', {willReadFrequently: true}); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    const ox = (x - (sx << sh)) * cw, oy = (y - (sy << sh)) * cw, pw = P / k * (N / 256);
    const a0 = ox - pw, b0 = oy - pw, a1 = ox + cw + pw, b1 = oy + cw + pw, c0 = Math.max(0, a0), e0 = Math.max(0, b0), c1 = Math.min(N, a1), e1 = Math.min(N, b1);
    const sc = W / (a1 - a0);
    g.drawImage(img, c0, e0, c1 - c0, e1 - e0, (c0 - a0) * sc, (e0 - b0) * sc, (c1 - c0) * sc, (e1 - e0) * sc);
    let id;
    try { id = g.getImageData(0, 0, W, W); } catch (e) { return img; }                 // a tainted canvas: leave the tile as it is
    if (!this._detail) { const out = document.createElement('canvas'); out.width = out.height = S; out.getContext('2d').drawImage(cv, P, P, S, S, 0, 0, S, S); return out; }
    try {
      const data = await runDetail({data: id.data, size: S, pad: P, z: zr + 0 + sh, x, y, sh, k});
      const out = document.createElement('canvas'); out.width = out.height = S;
      const og = out.getContext('2d'), tmp = document.createElement('canvas'); tmp.width = tmp.height = W;
      tmp.getContext('2d').putImageData(new ImageData(data, W, W), 0, 0);
      og.drawImage(tmp, P, P, S, S, 0, 0, S, S);
      return out;
    } catch (e) {
      const out = document.createElement('canvas'); out.width = out.height = S; out.getContext('2d').drawImage(cv, P, P, S, S, 0, 0, S, S); return out;
    }
  }
}
