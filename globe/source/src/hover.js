/* Hovering a province: which province is under the pointer (the ray meets the terrain, the point goes back through the map-to-Earth
   fit to a pixel of the game's raster), its outline and a tint drawn over the globe, and a small box with its name and owner.
   Clicking a province opens a window with its figures (and keeps its outline until the window is closed).

   The outline is the province's own vector rings (the same arcs the borders are drawn from, curved the same way), put on the terrain
   and projected every frame onto a canvas of its own, so nothing has to be reloaded when the pointer moves.  Where the province meets the sea
   the game's coast is some km from the real one, so those arcs are laid on the real coast (Natural Earth, the same that cuts the sea layer):
   the outline then follows the shore you see. */
import {Cartesian2, Cartesian3, Cartographic, Matrix4, Ellipsoid} from "@cesium/engine";
import {smoothCurve} from './curves.js';
import {describe, infoHtml} from './info.js';
import {coastNow, coastNear, loadCoast} from './coast.js';

const E = Ellipsoid.WGS84, TAU = 2 * Math.PI, EPS = 1e-4, CW = 40075016.686;
const mercLon = x => (x - 0.5) * TAU;
const mercLat = y => 2 * Math.atan(Math.exp((0.5 - y) * TAU)) - Math.PI / 2;

/* ---- laying the coastal arcs on the real coast ---- */

/** a grid over coast segments (Web Mercator fractions) answering "the nearest point of the coast within r" */
function coastGrid(segs, cell) {
  const cells = new Map(), key = (i, j) => i * 262144 + j;
  for (let s = 0; s < segs.length; s += 4) {
    const ax = segs[s], ay = segs[s + 1], bx = segs[s + 2], by = segs[s + 3], n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / (cell * 0.5)));
    let last = -1;
    for (let k = 0; k <= n; k++) {
      const t = k / n, i = Math.floor((ax + (bx - ax) * t) / cell), j = Math.floor((ay + (by - ay) * t) / cell), q = key(i, j);
      if (q === last) continue; last = q;
      let L = cells.get(q); if (!L) cells.set(q, L = []); if (L[L.length - 1] !== s) L.push(s);
    }
  }
  return {
    cells,
    /** the nearest point of the coast within r, or, among the points nearly as near (within 1.3 x), the one closest to `prev` (so the line keeps to one
        stretch of shore instead of jumping across to another branch of it: a lagoon, an inlet) */
    nearest(x, y, r, out, prev) {
      const ci = Math.floor(x / cell), cj = Math.floor(y / cell), R = Math.ceil(r / cell); let best = r * r, found = false;
      const scan = (maxRing, lim2, pick) => {
        for (let ring = 0; ring <= maxRing; ring++) {
          for (let di = -ring; di <= ring; di++) for (let dj = -ring; dj <= ring; dj++) {
            if (Math.max(Math.abs(di), Math.abs(dj)) !== ring) continue;
            const L = cells.get(key(ci + di, cj + dj)); if (!L) continue;
            for (const s of L) {
              const ax = segs[s], ay = segs[s + 1], ex = segs[s + 2] - ax, ey = segs[s + 3] - ay, l2 = ex * ex + ey * ey;
              let t = l2 > 0 ? ((x - ax) * ex + (y - ay) * ey) / l2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
              const px = ax + ex * t, py = ay + ey * t, d = (x - px) * (x - px) + (y - py) * (y - py);
              if (d < lim2) pick(px, py, d);
            }
          }
          if (found && Math.sqrt(best) <= ring * cell && maxRing === R) break;
        }
      };
      scan(R, best, (px, py, d) => { if (d < best) { best = d; out[0] = px; out[1] = py; found = true; } });
      if (!found || !prev) return found;
      const lim = best * 1.69; let bp = Infinity, bx = out[0], by = out[1];
      scan(Math.min(R, Math.ceil(Math.sqrt(lim) / cell) + 1), lim, (px, py) => { const dp = (px - prev[0]) * (px - prev[0]) + (py - prev[1]) * (py - prev[1]); if (dp < bp) { bp = dp; bx = px; by = py; } });
      out[0] = bx; out[1] = by; return true;
    },
  };
}

/** pieces of one ring ({X, Y} in Web Mercator fractions, `coastal` where the arc borders the sea): the coastal ones laid on the real coast, their neighbours eased to meet them */
function layOnCoast(pieces, grid, rmax, spacing) {
  const np = pieces.length, d0 = new Array(np), d1 = new Array(np), hit = [0, 0];
  for (let p = 0; p < np; p++) {
    const pc = pieces[p]; if (!pc.coastal || pc.X.length < 2) continue;
    const X = pc.X, Y = pc.Y, n = X.length; let len = 0;
    for (let i = 1; i < n; i++) len += Math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]);
    const ds = Math.max(spacing, len / 1400), nx = [], ny = [];
    for (let i = 0; i + 1 < n; i++) {                                    // more points along the arc, so that it can follow the shore's turns
      const k = Math.max(1, Math.ceil(Math.hypot(X[i + 1] - X[i], Y[i + 1] - Y[i]) / ds));
      for (let j = 0; j < k; j++) { nx.push(X[i] + (X[i + 1] - X[i]) * j / k); ny.push(Y[i] + (Y[i + 1] - Y[i]) * j / k); }
    }
    nx.push(X[n - 1]); ny.push(Y[n - 1]);
    const ox = nx[0], oy = ny[0], ex = nx[nx.length - 1], ey = ny[ny.length - 1], sx = [], sy = [];
    for (let i = 0; i < nx.length; i++) {
      let x = nx[i], y = ny[i];
      if (grid.nearest(x, y, rmax, hit, sx.length ? [sx[sx.length - 1], sy[sy.length - 1]] : null)) { x = hit[0]; y = hit[1]; nx[i] = x; ny[i] = y; }
      if (sx.length && Math.abs(x - sx[sx.length - 1]) < 1e-10 && Math.abs(y - sy[sy.length - 1]) < 1e-10) continue;
      sx.push(x); sy.push(y);
    }
    pc.X = sx; pc.Y = sy;
    d0[p] = [sx[0] - ox, sy[0] - oy]; d1[p] = [sx[sx.length - 1] - ex, sy[sy.length - 1] - ey];
  }
  for (let p = 0; p < np; p++) {                                         // the arcs between: move their ends with the coast's ends, the push dying out along the arc
    const pc = pieces[p]; if (pc.coastal) continue;
    const prev = (p + np - 1) % np, next = (p + 1) % np, ds = pieces[prev].coastal ? d1[prev] : null, de = pieces[next].coastal ? d0[next] : null;
    if (!ds && !de) continue;
    const X = pc.X, Y = pc.Y, n = X.length, cum = new Float64Array(n);
    for (let i = 1; i < n; i++) cum[i] = cum[i - 1] + Math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]);
    const len = cum[n - 1] || 1, tau = Math.min(0.5, (rmax * 1.5) / len), nx = new Array(n), ny = new Array(n);
    for (let i = 0; i < n; i++) {
      const t = cum[i] / len; let x = X[i], y = Y[i];
      if (ds) { const w = Math.max(0, 1 - t / tau); x += ds[0] * w; y += ds[1] * w; }
      if (de) { const w = Math.max(0, 1 - (1 - t) / tau); x += de[0] * w; y += de[1] * w; }
      nx[i] = x; ny[i] = y;
    }
    pc.X = nx; pc.Y = ny;
  }
}

/** a province's rings as lon/lat (radians), the arcs curved as the borders are, the sea-side arcs laid on the real coast */
export function buildOutline(geo, pid, coast) {
  const k = geo.classOf[pid]; if (k === undefined || k < 0) return null;
  const {S, mx, my, cbox} = geo, rings = geo.classRings[k];
  const coastArcs = geo.coastSet || (geo.coastSet = new Set(geo.coast));
  const bx0 = cbox[k * 4], by0 = cbox[k * 4 + 1], span = Math.max(cbox[k * 4 + 2] - bx0, cbox[k * 4 + 3] - by0, 1e-6);
  const K = Math.max(420 / span, 4 * geo.mapW), cx = [], cy = [], out = [];
  let grid = null, rmax = 0, spacing = 0;
  if (coast) {
    const latc = mercLat((cbox[k * 4 + 1] + cbox[k * 4 + 3]) / 2), cosl = Math.max(0.05, Math.cos(latc)), pad = 0.0018 / cosl;
    rmax = 60000 / (CW * cosl); spacing = 1500 / (CW * cosl);
    const segs = coastNear(coast.land, cbox[k * 4] - pad, cbox[k * 4 + 1] - pad, cbox[k * 4 + 2] + pad, cbox[k * 4 + 3] + pad);
    if (segs.length) grid = coastGrid(segs, rmax / 4);
  }
  for (const ring of rings) {
    const pieces = [];
    for (const ref of ring) {
      const a = Math.abs(ref) - 1, s = S.start[a], e = S.start[a + 1] - 1, n = e - s + 1;
      const bx = new Float64Array(n), by = new Float64Array(n);
      for (let i = 0; i < n; i++) { const j = ref > 0 ? s + i : e - i; bx[i] = (mx[j] - bx0) * K; by[i] = (my[j] - by0) * K; }
      let m = n, ox = bx, oy = by;
      if (n >= 3) { m = smoothCurve(bx, by, n, S.closed[a] === 1, cx, cy); ox = cx; oy = cy; }
      const X = new Array(m), Y = new Array(m);
      for (let i = 0; i < m; i++) { X[i] = bx0 + ox[i] / K; Y[i] = by0 + oy[i] / K; }
      pieces.push({X, Y, coastal: grid !== null && coastArcs.has(a)});
    }
    if (grid) layOnCoast(pieces, grid, rmax, spacing);
    const lon = [], lat = [];
    for (const pc of pieces) for (let i = lon.length ? 1 : 0; i < pc.X.length; i++) { lon.push(mercLon(pc.X[i])); lat.push(mercLat(pc.Y[i])); }
    if (lon.length >= 3) out.push({lon: Float64Array.from(lon), lat: Float64Array.from(lat), n: lon.length, xyz: null, t: 0});
  }
  return out;
}

const STYLES = {
  hover: {fill: 'rgba(255,238,190,0.17)', halo: 'rgba(10,7,4,0.82)', haloW: 4.6, core: '#f6dc92', coreW: 2.1, glow: 9},
  sel: {fill: 'rgba(255,238,190,0.07)', halo: 'rgba(10,7,4,0.7)', haloW: 3.6, core: '#e9cf86', coreW: 1.5, glow: 0},
};

export class Hover {
  constructor(A, host) {
    this.A = A; this.scene = A.widget.scene; this.cv = document.createElement('canvas'); this.cv.className = 'hover'; host.appendChild(this.cv);
    this.ctx = this.cv.getContext('2d'); this.tip = document.getElementById('tip'); this.card = document.getElementById('card'); this.cardBody = document.getElementById('cardBody');
    this.pid = 0; this.sel = 0; this.px = -1; this.py = -1; this.inside = false; this.down = false; this.on = true; this.downAt = null;
    this.outlines = new Map(); this.last = ''; this.lastPick = 0; this.camKey = ''; this.dirty = true;
    this._ray = undefined; this._pt = new Cartesian3(); this._carto = new Cartographic(); this._VP = new Matrix4(); this._px = [0, 0];
    loadCoast();                                                        // the real coast, for the outlines of coastal provinces
    const cvs = this.scene.canvas;
    cvs.addEventListener('pointermove', e => { const r = cvs.getBoundingClientRect(); this.px = e.clientX - r.left; this.py = e.clientY - r.top; this.inside = true; this.dirty = true; });
    cvs.addEventListener('pointerleave', () => { this.inside = false; this.set(0); });
    cvs.addEventListener('pointerdown', e => { this.down = true; this.set(0); this.downAt = {x: e.clientX, y: e.clientY, t: e.timeStamp}; });
    window.addEventListener('pointerup', e => {
      this.down = false; this.dirty = true;
      const d = this.downAt; this.downAt = null;
      if (d && e.target === cvs && Math.hypot(e.clientX - d.x, e.clientY - d.y) < 5) {      // a press that did not move is a click, not a drag
        const r = cvs.getBoundingClientRect(); this.px = e.clientX - r.left; this.py = e.clientY - r.top; this.click();
      }
    });
    window.addEventListener('keydown', e => { if (e.key === 'Escape' && this.sel) this.select(0); });
    document.getElementById('cardX').onclick = () => this.select(0);
    this.scene.postRender.addEventListener(() => this.frame());
  }
  /** a new save: forget the outlines and close the window */
  reset() { this.outlines.clear(); this.sel = 0; this.set(0); this.paintCard(); }
  /** the date or the map mode changed: the boxes and the legend marker are written again */
  refresh() { this.last = ''; this.paintTip(); this.paintCard(); }

  /* ---- which province ---- */
  pidAt(lon, lat) {
    const S = this.A.state, g = S.geo; if (!g) return 0;
    const p = this._px; g.pixelOf(lon, lat, p);
    const w = g.mapW, h = g.mapH, x0 = Math.floor(p[0]), y0 = Math.floor(p[1]);
    const land = (x, y) => { if (y < 0 || y >= h) return 0; x = ((x % w) + w) % w; const id = g.ids[y * w + x]; return id > 0 && g.classOf[id] >= 0 && !g.sea.has(id) ? id : 0; };
    let id = land(x0, y0); if (id) return id;
    for (let r = 1; r <= 3; r++) {                     // the game's coast and the real one differ by a pixel or two
      for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        id = land(x0 + dx, y0 + dy); if (id) return id;
      }
    }
    return 0;
  }
  pick() {
    const sc = this.scene, cam = sc.camera;
    if (cam.positionCartographic.height > 1.3e7) return 0;
    this._ray = cam.getPickRay(new Cartesian2(this.px, this.py), this._ray);
    const hit = this._ray && sc.globe.pick(this._ray, sc, this._pt);
    if (!hit) return 0;
    const c = Cartographic.fromCartesian(hit, E, this._carto);
    return this.pidAt(c.longitude, c.latitude);
  }
  outline(pid) {
    let o = this.outlines.get(pid);
    if (o === undefined) {
      o = buildOutline(this.A.state.geo, pid, coastNow()); this.outlines.set(pid, o);
      if (this.outlines.size > 60) this.outlines.delete(this.outlines.keys().next().value);
    }
    return o;
  }

  set(pid) {
    if (pid === this.pid) return;
    this.pid = pid; this.dirty = true; this.last = '';
    this.paintTip();
    if (pid) this.outline(pid);
  }
  click() {
    const pid = this.on && this.A.state.ready ? this.pick() : 0;
    this.select(pid === this.sel ? 0 : pid);
  }
  select(pid) {
    this.sel = pid; this.last = '';
    if (pid) this.outline(pid);
    this.paintCard(); this.paintTip();
    if (this.scene.requestRender) this.scene.requestRender();
  }

  /* ---- the boxes ---- */
  paintTip() {
    const t = this.tip, S = this.A.state;
    if (!this.on || !S.ready) { t.classList.remove('on'); this.A.legendPin && this.A.legendPin(null); return; }
    const pid = this.pid || this.sel;                                     // the legend marker follows the hovered province, else the chosen one
    if (!pid) { t.classList.remove('on'); this.A.legendPin && this.A.legendPin(null); return; }
    const info = describe(S, pid);
    this.A.legendPin && this.A.legendPin(info);
    if (!this.pid) { t.classList.remove('on'); return; }
    t.innerHTML = infoHtml(info, this.A.mode, true); t.classList.add('on');
    this.placeTip();
  }
  paintCard() {
    const S = this.A.state, c = this.card;
    if (!this.sel || !S.ready || !S.doc) { c.classList.remove('on'); return; }
    this.cardBody.innerHTML = infoHtml(describe(S, this.sel), this.A.mode);
    c.classList.add('on');
  }
  placeTip() {
    const t = this.tip, W = window.innerWidth, H = window.innerHeight, w = t.offsetWidth, h = t.offsetHeight;
    let x = this.px + 20, y = this.py + 18;
    if (x + w > W - 10) x = this.px - w - 16;
    if (y + h > H - 10) y = H - h - 10;
    t.style.transform = `translate(${Math.max(8, x)}px,${Math.max(8, y)}px)`;
  }

  /* ---- every frame ---- */
  frame() {
    const sc = this.scene, cam = sc.camera, now = performance.now(), cv = this.cv, dpr = window.devicePixelRatio || 1;
    const W = sc.canvas.clientWidth, H = sc.canvas.clientHeight;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + 'px'; cv.style.height = H + 'px'; this.dirty = true; }
    const c = cam.positionWC, d = cam.directionWC, key = [c.x, c.y, c.z, d.x, d.y, d.z].map(Math.round).join('|');
    const moved = key !== this.camKey; this.camKey = key;
    if (this.on && this.inside && !this.down && this.A.state.ready && (this.dirty || moved) && now - this.lastPick > 60) {
      this.lastPick = now; this.dirty = false; this.set(this.pick());
      if (this.pid) this.placeTip();
    }
    const oh = this.pid && this.on ? this.outlines.get(this.pid) : null, os = this.sel && this.on && this.sel !== this.pid ? this.outlines.get(this.sel) : null;
    const sig = (oh ? this.pid : 0) + '|' + (os ? this.sel : 0) + '|' + key + '|' + W + 'x' + H + '|' + (oh ? oh.map(r => r.t).join(',') : '') + '|' + (os ? os.map(r => r.t).join(',') : '');
    if (sig === this.last) return;
    this.last = sig;
    const g = this.ctx; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    if (os) { this.heights(os); this.draw(g, os, W, H, STYLES.sel); }
    if (oh) { this.heights(oh); this.draw(g, oh, W, H, STYLES.hover); }
  }

  /* terrain heights under the outline's points: what the globe shows there (getHeight already includes the relief exaggeration), as far as it has loaded;
     asked at a few hundred points of each ring and eased between, and again later while the terrain grows */
  heights(o) {
    const globe = this.scene.globe, ve = this.scene.verticalExaggeration, now = performance.now(), cg = this._carto;
    for (const r of o) {
      if (r.xyz && r.ve === ve && (now - r.t < 1500 || r.stable)) continue;
      if (!r.xyz) r.xyz = new Float64Array(r.n * 3);
      const st = Math.max(1, Math.ceil(r.n / 240)), ns = Math.floor((r.n - 1) / st) + 1 + ((r.n - 1) % st ? 1 : 0), hs = new Float64Array(ns), idx = new Int32Array(ns);
      let any = 0, prev = 0;
      for (let q = 0; q < ns; q++) {
        const i = Math.min(r.n - 1, q * st); idx[q] = i;
        cg.longitude = r.lon[i]; cg.latitude = r.lat[i]; cg.height = 0;
        let h = globe.getHeight(cg); if (h === undefined) h = prev; else any++;
        if (!(h > 0)) h = 0; hs[q] = prev = h;
      }
      for (let q = 0; q + 1 < ns; q++) {
        for (let i = idx[q]; i < idx[q + 1]; i++) {
          const h = hs[q] + (hs[q + 1] - hs[q]) * (i - idx[q]) / Math.max(1, idx[q + 1] - idx[q]);
          Cartesian3.fromRadians(r.lon[i], r.lat[i], h + 8, E, this._pt);
          r.xyz[i * 3] = this._pt.x; r.xyz[i * 3 + 1] = this._pt.y; r.xyz[i * 3 + 2] = this._pt.z;
        }
      }
      { const i = r.n - 1; Cartesian3.fromRadians(r.lon[i], r.lat[i], hs[ns - 1] + 8, E, this._pt); r.xyz[i * 3] = this._pt.x; r.xyz[i * 3 + 1] = this._pt.y; r.xyz[i * 3 + 2] = this._pt.z; }
      r.t = now; r.ve = ve; r.stable = any === ns && this.scene.globe.tilesLoaded;
    }
  }

  draw(g, o, W, H, st) {
    const cam = this.scene.camera, VP = Matrix4.multiply(cam.frustum.projectionMatrix, cam.viewMatrix, this._VP), m = VP, cp = cam.positionWC;
    const path = new Path2D();
    for (const r of o) {
      const px = [], py = [], pz = [], pw = [];
      for (let i = 0; i < r.n; i++) {
        const x = r.xyz[i * 3], y = r.xyz[i * 3 + 1], z = r.xyz[i * 3 + 2];
        if (cp.x * x + cp.y * y + cp.z * z < x * x + y * y + z * z) continue;                  // beyond the horizon
        px.push(m[0] * x + m[4] * y + m[8] * z + m[12]); py.push(m[1] * x + m[5] * y + m[9] * z + m[13]); pw.push(m[3] * x + m[7] * y + m[11] * z + m[15]);
      }
      const n = px.length; if (n < 3) continue;
      // clip against the near side (w > EPS) on the way round, then divide
      const sx = [], sy = [];
      const emit = (x, y, w) => { sx.push((x / w * 0.5 + 0.5) * W); sy.push((1 - (y / w * 0.5 + 0.5)) * H); };
      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n, ai = pw[i] > EPS, aj = pw[j] > EPS;
        if (ai) emit(px[i], py[i], pw[i]);
        if (ai !== aj) { const t = (EPS - pw[i]) / (pw[j] - pw[i]); emit(px[i] + (px[j] - px[i]) * t, py[i] + (py[j] - py[i]) * t, EPS); }
      }
      if (sx.length < 3) continue;
      path.moveTo(sx[0], sy[0]); for (let i = 1; i < sx.length; i++) path.lineTo(sx[i], sy[i]); path.closePath();
    }
    g.lineJoin = 'round'; g.lineCap = 'round';
    g.fillStyle = st.fill; g.fill(path, 'nonzero');
    g.strokeStyle = st.halo; g.lineWidth = st.haloW; g.stroke(path);
    g.save(); if (st.glow) { g.shadowColor = 'rgba(244,214,120,0.7)'; g.shadowBlur = st.glow; } g.strokeStyle = st.core; g.lineWidth = st.coreW; g.stroke(path); g.restore();
  }
}
