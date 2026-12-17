/* Railways: from the town of every province with a railroad to the middle of the border it shares with a neighbour that also has one, and on
   to that neighbour's town.  Each half is in the colour of its own province's level, so a line changes colour where two levels meet.
   The net (which provinces touch, and the line between them in Web Mercator fractions) is built once; each date only picks the levels.
   Drawn per tile as vectors, so the lines stay crisp at any zoom; below ~z8 they are plain lines, closer in they get sleepers. */
import {mercX, mercY} from './geo.js';

const RAIL_COL = ['', '#e3d9c0', '#f2c14b', '#f28a30', '#e2452f', '#c22e86', '#8b40d6'];
export const railCol = l => RAIL_COL[Math.max(1, Math.min(l, RAIL_COL.length - 1))];
export const RAIL_LEVELS = RAIL_COL.length - 1;

const RAD = Math.PI / 180;
/** where a province's town stands as lon/lat (radians): the real town of its name if the data file knows one (map.townLL, degrees),
    else where the fit puts the game's city sprite */
export function cityPoint(geo, map, pid, out) {
  const t = map.townLL && map.townLL[pid];
  if (t) { out[0] = t[0] * RAD; out[1] = t[1] * RAD; return true; }
  const c = (map.cities || {})[pid];
  let x, y;
  if (c) { x = c[0]; y = c[1]; } else if (geo.cen.n[pid] > 0) { x = geo.cen.x[pid] / geo.cen.n[pid]; y = geo.cen.y[pid] / geo.cen.n[pid]; } else return false;
  geo.lonLat(x, y, out); return true;
}

/** A data file made before the real town places existed (or by an exporter that did not find towns.json) has no map.townLL: the cities then stand
    where the fit puts the game's sprites, which can be some km into the sea.  The table that ships with the viewer is for this map (same province
    numbers); it is taken only when the file's own city sprites agree with it, so the file of another map is left alone.  Returns whether it was applied. */
export function builtInTowns(geo, map, table) {
  if (map.townLL || !map.cities) return false;
  const keys = Object.keys(table).filter(k => map.cities[k] && geo.cen.n[+k] > 0); if (keys.length < 60) return false;
  const ll = [0, 0]; let ok = 0;
  for (const k of keys) {
    cityPoint(geo, map, +k, ll); const t = table[k], dl = (ll[0] - t[0] * RAD) * Math.cos(t[1] * RAD), dp = ll[1] - t[1] * RAD;
    if (Math.hypot(dl, dp) * 6371 < 150) ok++;
  }
  if (ok < 0.9 * keys.length) return false;
  const out = {}; for (const k of keys) out[k] = table[k]; map.townLL = out; return true;
}

export function buildRailNet(geo, map) {
  const {S} = geo, pairs = new Map(), ll = [0, 0];
  for (let a = 0; a < S.left.length; a++) {
    const l = S.left[a], r = S.right[a]; if (l <= 0 || r <= 0 || l === r) continue;
    const s = S.start[a], e = S.start[a + 1];
    let len = 0; for (let i = s + 1; i < e; i++) len += Math.hypot(S.px[i] - S.px[i - 1], S.py[i] - S.py[i - 1]);
    const k = l < r ? l * 65536 + r : r * 65536 + l;
    let p = pairs.get(k); if (!p) pairs.set(k, p = {a: Math.min(l, r), b: Math.max(l, r), len: 0, best: 0, mx: 0, my: 0});
    p.len += len;
    if (len > p.best) {                                    // the middle of the longest stretch of their common border
      p.best = len; let acc = 0, h = len / 2, i = s + 1;
      for (; i < e; i++) { const d = Math.hypot(S.px[i] - S.px[i - 1], S.py[i] - S.py[i - 1]); if (acc + d >= h) break; acc += d; }
      i = Math.min(i, e - 1); const j = Math.max(s, i - 1); p.mx = (S.px[i] + S.px[j]) / 2; p.my = (S.py[i] + S.py[j]) / 2;
    }
  }
  const pos = new Map();
  const at = pid => {
    let v = pos.get(pid); if (v !== undefined) return v;
    const c = (map.cities || {})[pid], t = map.townLL && map.townLL[pid]; let xy = null;
    if (t) { geo.pixelOf(t[0] * RAD, t[1] * RAD, ll); xy = [ll[0], ll[1]]; } else if (c) xy = c; else if (geo.cen.n[pid] > 0) xy = [geo.cen.x[pid] / geo.cen.n[pid], geo.cen.y[pid] / geo.cen.n[pid]];
    if (xy) { if (t) { ll[0] = t[0] * RAD; ll[1] = t[1] * RAD; } else geo.lonLat(xy[0], xy[1], ll); v = [xy, mercX(ll[0]), mercY(ll[1])]; } else v = null;
    pos.set(pid, v); return v;
  };
  const half = (A, B) => {                                 // map pixels A -> B, bent by the fit, as Web Mercator fractions
    const len = Math.hypot(B[0] - A[0], B[1] - A[1]), n = Math.max(2, Math.min(14, Math.ceil(len / 22))), pts = new Float64Array((n + 1) * 2);
    let x0 = 9, y0 = 9, x1 = -9, y1 = -9;
    for (let i = 0; i <= n; i++) {
      const t = i / n; geo.lonLat(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, ll);
      const x = mercX(ll[0]), y = mercY(ll[1]); pts[i * 2] = x; pts[i * 2 + 1] = y;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
    }
    return {pts, box: [x0, y0, x1, y1]};
  };
  const list = [];
  for (const p of pairs.values()) {
    if (p.len < 3) continue;
    const A = at(p.a), B = at(p.b); if (!A || !B) continue;
    const M = [p.mx, p.my];
    list.push({a: p.a, b: p.b, ha: half(A[0], M), hb: half(M, B[0])});
  }
  const towns = new Map(); for (const pid of pos.keys()) { const v = pos.get(pid); if (v) towns.set(pid, [v[1], v[2]]); }
  return {list, towns};
}

/** the lines and stations of one date: rail = level per province id, own = province -> owner */
export function railsAt(net, railOf, own) {
  const segs = [], stations = [], linked = new Set();
  for (const p of net.list) {
    const ra = railOf(p.a), rb = railOf(p.b);
    if (ra < 1 || rb < 1 || !own.has(p.a) || !own.has(p.b)) continue;
    segs.push({h: p.ha, level: ra}, {h: p.hb, level: rb}); linked.add(p.a); linked.add(p.b);
  }
  net.towns.forEach((xy, pid) => { const l = railOf(pid); if (l >= 1 && own.has(pid)) stations.push({x: xy[0], y: xy[1], level: l, linked: linked.has(pid)}); });
  return {segs, stations};
}

export function drawRails(ctx, z, tx, ty, size, R) {
  if (z < 3) return false;
  const sc = size * (1 << z), x0 = tx * size, y0 = ty * size, u = size / 256, m = 12 / sc;
  const fx0 = x0 / sc - m, fy0 = y0 / sc - m, fx1 = (x0 + size) / sc + m, fy1 = (y0 + size) / sc + m;
  const paths = new Map();
  for (const s of R.segs) {
    const b = s.h.box; if (b[0] > fx1 || b[2] < fx0 || b[1] > fy1 || b[3] < fy0) continue;
    let p = paths.get(s.level); if (!p) paths.set(s.level, p = new Path2D());
    const q = s.h.pts; p.moveTo(q[0] * sc - x0, q[1] * sc - y0);
    for (let i = 2; i < q.length; i += 2) p.lineTo(q[i] * sc - x0, q[i + 1] * sc - y0);
  }
  const st = z >= 5 ? R.stations.filter(s => s.x > fx0 && s.x < fx1 && s.y > fy0 && s.y < fy1) : [];
  if (!paths.size && !st.length) return false;
  const w = (0.5 + 0.3 * Math.max(0, Math.min(9, z - 3))) * u, lv = [...paths.keys()].sort((a, b) => a - b);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.strokeStyle = 'rgba(10,8,12,0.78)'; ctx.lineWidth = w + 1.1 * u; for (const l of lv) ctx.stroke(paths.get(l));
  if (z >= 8) {                                             // sleepers
    ctx.lineCap = 'butt'; ctx.strokeStyle = 'rgba(30,22,18,0.9)'; ctx.lineWidth = w * 2.3; ctx.setLineDash([w * 0.7, w * 2.0]);
    for (const l of lv) ctx.stroke(paths.get(l));
    ctx.setLineDash([]); ctx.lineCap = 'round';
  }
  ctx.lineWidth = w; for (const l of lv) { ctx.strokeStyle = railCol(l); ctx.stroke(paths.get(l)); }
  const r = (1.2 + 0.3 * Math.max(0, Math.min(8, z - 5))) * u;
  for (const s of st) {
    ctx.beginPath(); ctx.arc(s.x * sc - x0, s.y * sc - y0, r, 0, 6.2832); ctx.fillStyle = railCol(s.level);
    ctx.fill(); ctx.lineWidth = 0.9 * u; ctx.strokeStyle = 'rgba(14,9,16,0.9)'; ctx.stroke();
  }
  ctx.restore();
  return true;
}
