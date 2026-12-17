/* Cities: a marker where the province's city stands and its name beside it, written on a canvas over the globe.  The names are the ones
   in force on the date (GFM renames by owner); the biggest cities and the capitals are named first, and as the view comes closer, smaller
   ones fit between them.  Nothing here is fetched; the list is made once per date from the save's own provinces. */
import {Cartesian2, Cartesian3, Cartographic, Ellipsoid, Matrix4} from "@cesium/engine";
import {cityPoint} from './rails.js';
import {SERIF, onFontsReady} from './fonts.js';

const E = Ellipsoid.WGS84, EPS = 1e-4;
const sstep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** the places of the save: lon/lat/ECEF once per save */
export function cityPlaces(S) {
  const map = S.doc.map, ll = [0, 0], out = new Map();
  for (const key of Object.keys(map.cities || {})) {
    const pid = +key; if (!cityPoint(S.geo, map, pid, ll)) continue;
    const p = Cartesian3.fromRadians(ll[0], ll[1], 0, E), up = E.geodeticSurfaceNormal(p, new Cartesian3());
    out.set(pid, {pid, lon: ll[0], lat: ll[1], p, up, h: 0, ht: -1e9});
  }
  return out;
}

/** the cities of one date: owned provinces with a city, biggest first (capitals counted as bigger) */
export function cityList(S) {
  const doc = S.doc, date = S.date, di = S.dateIndex, own = S.tables[date].own, Ly = S.Ly;
  const caps = new Set(Object.values((doc.map.capitals || {})[date] || {}).map(Number)), list = [];
  const row = Ly ? Ly.byDate[date] : null, popOf = new Map(), pops = doc.pops && doc.pops[date];
  if (!row && pops) for (let i = 0; i < pops.length; i += 2) popOf.set(pops[i], pops[i + 1]);
  for (const [pid, place] of S.places) {
    if (!own.has(pid)) continue;
    let pop = 0; if (row) { const i = Ly.idx.get(pid); if (i !== undefined) pop = row.pop[i] * 4; } else pop = popOf.get(pid) || 0;
    const cap = caps.has(pid), imp = Math.log10(Math.max(pop, 1500)) - 3.1 + (cap ? 1.3 : 0);
    list.push({place, name: S.namer.provinceName(pid, di), cap, imp, pop});
  }
  list.sort((a, b) => b.imp - a.imp);
  return list;
}

export class Cities {
  constructor(scene, host) {
    this.scene = scene; this.cv = document.createElement('canvas'); this.cv.className = 'cities'; host.appendChild(this.cv);
    this.ctx = this.cv.getContext('2d'); this.list = []; this.on = true; this.last = ''; this._VP = new Matrix4(); this._c = new Cartographic(); this._p = new Cartesian3();
    this.widths = new Map();
    scene.postRender.addEventListener(() => this.draw());
    onFontsReady(() => { this.widths.clear(); this.last = ''; });
  }
  set(list) { this.list = list; this.last = ''; }
  height(pl, now) {
    if (now - pl.ht < 2500) return pl.h;
    const c = this._c; c.longitude = pl.lon; c.latitude = pl.lat; c.height = 0;
    const h = this.scene.globe.getHeight(c); pl.h = h > 0 ? h : 0; pl.ht = now;
    return pl.h;
  }
  draw() {
    const sc = this.scene, cam = sc.camera, cv = this.cv, dpr = window.devicePixelRatio || 1, now = performance.now();
    const W = sc.canvas.clientWidth, H = sc.canvas.clientHeight;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + 'px'; cv.style.height = H + 'px'; this.last = ''; }
    const c = cam.positionWC, d = cam.directionWC, ch = cam.positionCartographic.height;
    const key = [c.x, c.y, c.z, d.x, d.y, d.z, W, H, this.list.length, this.on, sc.verticalExaggeration].map(v => typeof v === 'number' ? Math.round(v) : v).join('|');
    if (key === this.last && now - (this.lastT || 0) < 2600) return;
    this.last = key; this.lastT = now;
    const g = this.ctx; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    const fade = 1 - sstep(3.4e6, 6.6e6, ch);
    if (!this.on || !this.list.length || fade <= 0.01) return;
    const m = Matrix4.multiply(cam.frustum.projectionMatrix, cam.viewMatrix, this._VP);
    const spacing = 34 + 30 * sstep(3e5, 2.6e6, ch), maxN = Math.round(60 + 90 * (1 - sstep(4e5, 3e6, ch)));
    const placed = [], marks = [];
    g.textBaseline = 'middle'; g.lineJoin = 'round';
    let n = 0;
    for (const it of this.list) {
      if (n >= maxN) break;
      const pl = it.place, to = Cartesian3.subtract(c, pl.p, this._p), dist = Cartesian3.magnitude(to), facing = Cartesian3.dot(pl.up, to) / dist;
      if (facing < 0.14) continue;
      // cheap reject before the terrain height is asked: where would it land on the ground?
      let x = pl.p.x, y = pl.p.y, z = pl.p.z;
      let cx = m[0] * x + m[4] * y + m[8] * z + m[12], cy = m[1] * x + m[5] * y + m[9] * z + m[13], cw = m[3] * x + m[7] * y + m[11] * z + m[15];
      if (cw < EPS) continue;
      let sx = (cx / cw * 0.5 + 0.5) * W, sy = (1 - (cy / cw * 0.5 + 0.5)) * H;
      if (sx < -80 || sx > W + 80 || sy < -30 || sy > H + 30) continue;
      if (ch < 1.5e6) {                                           // close enough for the ground to matter: stand on it
        const h = this.height(pl, now) + 6;
        x += pl.up.x * h; y += pl.up.y * h; z += pl.up.z * h;
        cx = m[0] * x + m[4] * y + m[8] * z + m[12]; cy = m[1] * x + m[5] * y + m[9] * z + m[13]; cw = m[3] * x + m[7] * y + m[11] * z + m[15];
        if (cw < EPS) continue;
        sx = (cx / cw * 0.5 + 0.5) * W; sy = (1 - (cy / cw * 0.5 + 0.5)) * H;
      }
      if (sy > H - 70 && sx < 440) continue;                       // keep clear of the panels at the bottom
      if (sy > H - 40) continue;
      // markers keep their distance from each other (capitals are exempt: they matter more than the spacing)
      let crowd = false; if (!it.cap) for (const q of marks) if ((q[0] - sx) ** 2 + (q[1] - sy) ** 2 < spacing * spacing) { crowd = true; break; }
      if (crowd) continue;
      const big = Math.max(0, Math.min(1, it.imp / 3.4)), fs = Math.round((11 + 3.2 * big + (it.cap ? 1.2 : 0)) * 2) / 2, r = it.cap ? 4.6 : 2.3 + 1.7 * big;
      const font = `${it.cap ? '700' : 'italic 400'} ${fs}px ${SERIF}`;
      g.font = font;
      const wk = font + it.name; let tw = this.widths.get(wk); if (tw === undefined) { tw = g.measureText(it.name).width; this.widths.set(wk, tw); if (this.widths.size > 4000) this.widths.clear(); }
      const th = fs * 1.15, cand = [[sx + r + 4, sy - th / 2, 'left'], [sx - r - 4 - tw, sy - th / 2, 'right'], [sx - tw / 2, sy - r - 3 - th, 'above'], [sx - tw / 2, sy + r + 3, 'below']];
      let spot = null;
      for (const cd of cand) {
        const b = [cd[0] - 2, cd[1], cd[0] + tw + 2, cd[1] + th];
        if (b[0] < 4 || b[2] > W - 4 || b[1] < 4 || b[3] > H - 4) continue;
        let hit = false; for (const q of placed) if (b[0] < q[2] && b[2] > q[0] && b[1] < q[3] && b[3] > q[1]) { hit = true; break; }
        if (!hit) { spot = [cd, b]; break; }
      }
      if (!spot) continue;
      placed.push(spot[1], [sx - r - 1, sy - r - 1, sx + r + 1, sy + r + 1]); marks.push([sx, sy]); n++;
      const a = fade * Math.min(1, (facing - 0.14) / 0.2);
      marks[marks.length - 1][2] = {sx, sy, r, cap: it.cap, text: it.name, x: spot[0][0], y: spot[0][1] + th / 2, font, a};
    }
    for (const mk of marks) {
      const o = mk[2]; g.globalAlpha = o.a;
      g.beginPath();
      if (o.cap) { g.moveTo(o.sx, o.sy - o.r); g.lineTo(o.sx + o.r, o.sy); g.lineTo(o.sx, o.sy + o.r); g.lineTo(o.sx - o.r, o.sy); g.closePath(); } else g.arc(o.sx, o.sy, o.r, 0, 6.2832);
      g.fillStyle = o.cap ? '#f3cf74' : '#efe4c6'; g.fill(); g.lineWidth = 1.3; g.strokeStyle = 'rgba(10,8,6,0.92)'; g.stroke();
      g.font = o.font; g.textAlign = 'left';
      g.lineWidth = 3.4; g.strokeStyle = 'rgba(8,10,14,0.82)'; g.strokeText(o.text, o.x, o.y);
      g.fillStyle = o.cap ? '#f7dc8e' : '#f0e8d0'; g.fillText(o.text, o.x, o.y);
    }
    g.globalAlpha = 1;
  }
}
