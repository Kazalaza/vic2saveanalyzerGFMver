/* Relief shading from the elevation tiles, lit by the sun the globe is lit by: where it stands over each tile (azimuth and height above the
   horizon), slopes that face it light up and slopes that turn away darken, and mountains throw shadows on what lies behind them.
   The result is a layer of black and white with alpha, laid over the imagery; flat ground and the sea stay as they are, so the globe's own
   day and night does the overall light and this adds the shape of the land.  Tiles are cached per layer (one sun direction each). */
import {getDem, demAbsent, DEM_SIZE} from './dem.js';

const DEG = Math.PI / 180, S = DEM_SIZE;
const cache = new Map();

/** where the sun is over a place, from its ECEF direction: {az (from north, clockwise), el} in radians */
export function sunAt(v, lon, lat) {
  const sl = Math.sin(lon), cl = Math.cos(lon), sp = Math.sin(lat), cp = Math.cos(lat);
  const e = -sl * v.x + cl * v.y, n = -sp * cl * v.x - sp * sl * v.y + cp * v.z, u = cp * cl * v.x + cp * sl * v.y + sp * v.z;
  return {az: Math.atan2(e, n), el: Math.asin(Math.max(-1, Math.min(1, u)))};
}

const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

async function mosaic(zd, x, y, around) {
  if (!around) { const d = await getDem(zd, x, y); return d ? {H: d, M: S, o: 0} : null; }
  const tiles = [];
  for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) tiles.push(getDem(zd, x + i, y + j));
  const got = await Promise.all(tiles); if (!got[4]) return null;
  for (let k = 0; k < 9; k++) if (!got[k] && !demAbsent(zd, x + (k % 3) - 1, y + Math.floor(k / 3) - 1)) return null;   // a neighbour that did not load: no half-shaded tile, try again
  const M = 3 * S, H = new Float32Array(M * M);
  for (let k = 0; k < 9; k++) {
    const t = got[k] || got[4], bx = (k % 3) * S, by = Math.floor(k / 3) * S;       // a missing neighbour is taken to be like the middle tile
    for (let r = 0; r < S; r++) H.set(t.subarray(r * S, r * S + S), (by + r) * M + bx);
  }
  return {H, M, o: S};
}

async function build(zd, x, y, az, el, ve) {
  const empty = () => { const c = document.createElement('canvas'); c.width = c.height = S; return c; };
  const amp = smooth(2 * DEG, 12 * DEG, el);
  if (amp <= 0.004) { return empty(); }                                           // night: nothing to add
  const n = 1 << zd, mo = await mosaic(zd, x, y, zd >= 9); if (!mo) return null;
  const {H, M, o} = mo, hAt = (i, j) => { i += o; j += o; i = i < 0 ? 0 : i >= M ? M - 1 : i; j = j < 0 ? 0 : j >= M ? M - 1 : j; const h = H[j * M + i]; return h < 0 ? 0 : h; };
  const elS = Math.max(el, 10 * DEG), lx = Math.sin(az) * Math.cos(elS), ly = -Math.cos(az) * Math.cos(elS), lz = Math.sin(elS), flat = lz;
  const ex = 1.2 * ve;                                                              // slopes read steeper, as the relief does in 3D
  // the shadow of the highest ground: only where a ray towards the sun meets something higher (computed on every second pixel)
  const castEl = Math.max(el, 4 * DEG), tanE = Math.tan(castEl), dxs = Math.sin(az), dys = -Math.cos(az);
  let maxH = 0; if (zd >= 8) for (let i = 0; i < H.length; i += 7) if (H[i] > maxH) maxH = H[i];
  const shadowOn = zd >= 8 && maxH > 150, SH = S >> 1, shadow = shadowOn ? new Uint8Array(SH * SH) : null;
  const cv = empty(), c = cv.getContext('2d'), img = c.createImageData(S, S), d = img.data;
  const ps = new Float64Array(S);
  for (let j = 0; j < S; j++) { const lat = Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + (j + 0.5) / S) / n))); ps[j] = 40075016.686 * Math.cos(lat) / (S * n); }
  if (shadowOn) {
    const maxK = 90;
    for (let j = 0; j < SH; j++) for (let i = 0; i < SH; i++) {
      const pi = i * 2 + 1, pj = j * 2 + 1, h0 = hAt(pi, pj) * ve, step = ps[pj];
      const reach = Math.min(maxK, Math.ceil((maxH * ve - h0) / (step * tanE)));
      let hit = 0;
      for (let k = 1; k <= reach; k++) {
        const qi = Math.round(pi + dxs * k), qj = Math.round(pj + dys * k);
        if (hAt(qi, qj) * ve > h0 + k * step * tanE + 2) { hit = 1; break; }
      }
      shadow[j * SH + i] = hit;
    }
  }
  for (let j = 0; j < S; j++) {
    const inv8 = 1 / (8 * ps[j]);
    for (let i = 0; i < S; i++) {
      const dzdx = ((hAt(i + 1, j - 1) + 2 * hAt(i + 1, j) + hAt(i + 1, j + 1)) - (hAt(i - 1, j - 1) + 2 * hAt(i - 1, j) + hAt(i - 1, j + 1))) * inv8;
      const dzdy = ((hAt(i - 1, j + 1) + 2 * hAt(i, j + 1) + hAt(i + 1, j + 1)) - (hAt(i - 1, j - 1) + 2 * hAt(i, j - 1) + hAt(i + 1, j - 1))) * inv8;
      // the surface normal in (east, south, up): the slope towards the south is dzdy, so the normal leans the other way
      const nx = -dzdx * ex, ny = -dzdy * ex, inv = 1 / Math.hypot(nx, ny, 1);
      const s = (nx * lx + ny * ly + lz) * inv, v = (s - flat) * 2.4, p = (j * S + i) * 4;
      let dark = v < 0 ? -v * 190 : 0;
      if (shadow && shadow[(j >> 1) * SH + (i >> 1)]) dark = Math.max(dark, 128);
      if (dark > 0) { d[p] = 10; d[p + 1] = 14; d[p + 2] = 28; d[p + 3] = Math.min(150, dark) * amp; }
      else if (v > 0) { d[p] = 255; d[p + 1] = 250; d[p + 2] = 235; d[p + 3] = Math.min(110, v * 120) * amp; }
    }
  }
  c.putImageData(img, 0, 0);
  return cv;
}

/** the shading of one DEM tile for a sun at (az, el).  `id` names the sun the layer was made for, so that every tile of one layer
    is shaded from the same sun (rounding the angles per tile would show as a step at the tile edges) */
export function shadeTile(zd, x, y, az, el, ve, id) {
  const key = zd + '/' + x + '/' + y + '/' + id + '/' + Math.round(ve * 10);
  let p = cache.get(key);
  if (p) return p;
  p = build(zd, x, y, az, el, Math.round(ve * 10) / 10);
  cache.set(key, p);
  const forget = () => { if (cache.get(key) === p) cache.delete(key); };                    // a failure is not kept
  p.then(v => { if (!v) forget(); }, forget);
  if (cache.size > 220) cache.delete(cache.keys().next().value);
  return p;
}
