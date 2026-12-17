/* Shared pieces of the fit tools: the real coast (Natural Earth, as the globe has it) with a nearest-point index, and the game's own coast. */
import {loadCoast} from '../src/coast.js';
import {build} from '../src/political.js';
const D = Math.PI / 180;
export const lonOf = x => x * 360 - 180;
export const latOf = y => (2 * Math.atan(Math.exp(Math.PI * (1 - 2 * y))) - Math.PI / 2) / D;

/** the real coast as segments in degrees, with a grid index (cells of `cell` degrees) */
export async function realCoast(cell = 0.5) {
  const C = await loadCoast();
  // land and lakes are two sets; chain them as one list of rings (the game draws big lakes as sea provinces)
  const mx = Float64Array.from([...C.land.mx.subarray(0, C.land.ring[C.land.ring.length - 1]), ...C.lake.mx.subarray(0, C.lake.ring[C.lake.ring.length - 1])]);
  const my = Float64Array.from([...C.land.my.subarray(0, C.land.ring[C.land.ring.length - 1]), ...C.lake.my.subarray(0, C.lake.ring[C.lake.ring.length - 1])]);
  const off = C.land.ring[C.land.ring.length - 1];
  const ring = Uint32Array.from([...C.land.ring, ...Array.from(C.lake.ring).slice(1).map(v => v + off)]);
  const nr = ring.length - 1, gw = Math.ceil(360 / cell), gh = Math.ceil(180 / cell);
  const LON = new Float32Array(mx.length), LAT = new Float32Array(mx.length);
  for (let i = 0; i < mx.length; i++) { LON[i] = lonOf(mx[i]); LAT[i] = latOf(my[i]); }
  // segment i -> i+1 within a ring; store the index of its first vertex
  const buckets = new Map();
  const add = (cx, cy, i) => { const k = cy * gw + cx; let a = buckets.get(k); if (!a) buckets.set(k, a = []); a.push(i); };
  let nseg = 0;
  for (let r = 0; r < nr; r++) {
    for (let i = ring[r]; i < ring[r + 1] - 1; i++) {
      const x0 = LON[i], y0 = LAT[i], x1 = LON[i + 1], y1 = LAT[i + 1];
      if (Math.abs(x1 - x0) > 180) continue;
      const cx0 = Math.floor((Math.min(x0, x1) + 180) / cell), cx1 = Math.floor((Math.max(x0, x1) + 180) / cell);
      const cy0 = Math.floor((90 - Math.max(y0, y1)) / cell), cy1 = Math.floor((90 - Math.min(y0, y1)) / cell);
      for (let cy = cy0; cy <= cy1; cy++) for (let cx = cx0; cx <= cx1; cx++) add(Math.max(0, Math.min(gw - 1, cx)), Math.max(0, Math.min(gh - 1, cy)), i);
      nseg++;
    }
  }
  /** nearest point of the real coast to (lon, lat) within `maxKm`: returns [lon, lat, km] or null */
  const nearest = (lon, lat, maxKm = 80) => {
    const kx = Math.cos(lat * D) * 111.2, ky = 111.2, rr = Math.ceil((maxKm / 111.2 / cell) + 1);
    const cx = Math.floor((lon + 180) / cell), cy = Math.floor((90 - lat) / cell);
    let best = 1e18, bx = 0, by = 0;
    for (let dy = -rr; dy <= rr; dy++) for (let dx = -rr; dx <= rr; dx++) {
      const gx = ((cx + dx) % gw + gw) % gw, gy = cy + dy; if (gy < 0 || gy >= gh) continue;
      const a = buckets.get(gy * gw + gx); if (!a) continue;
      for (const i of a) {
        const ax = LON[i], ay = LAT[i], bx2 = LON[i + 1], by2 = LAT[i + 1];
        let ox = lon - ax; if (ox > 180) ox -= 360; if (ox < -180) ox += 360;
        const vx = (bx2 - ax) * kx, vy = (by2 - ay) * ky, wx = ox * kx, wy = (lat - ay) * ky, L = vx * vx + vy * vy;
        let t = L > 0 ? (wx * vx + wy * vy) / L : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
        const px = wx - vx * t, py = wy - vy * t, d = px * px + py * py;
        if (d < best) { best = d; bx = ax + (bx2 - ax) * t; by = ay + (by2 - ay) * t; }
      }
    }
    const km = Math.sqrt(best); return km <= maxKm ? [bx, by, km] : null;
  };
  return {nearest, nseg};
}

/** the game's coast: map-pixel points along every arc between a land province and the sea, every `step` vertices */
export async function gameCoast(map, fitDoc, step = 2) {
  const g = await build(map, fitDoc);
  const pts = [];
  for (const a of g.coast) { const s = g.S.start[a], e = g.S.start[a + 1]; for (let i = s; i < e; i += step) pts.push([g.S.px[i], g.S.py[i]]); }
  return {geo: g, pts};
}
