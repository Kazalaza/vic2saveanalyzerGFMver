// The roads of the period between neighbouring towns, as the analyzer lays them over the terrain (round
// steep ground, along valleys, fording or bridging rivers, never across the sea; joining one another
// where they lead the same way), painted into the ground tiles as the railways are: gravel and earth in
// the country, metalled and paved in the towns, a plank or stone deck where they cross a river. The towns
// are laid out along them: their main streets are these roads.
import * as THREE from 'three';
import { RAIL_BINS } from './earth/terrainMaterial.js';
import { dirOf, M2R } from './earth/geo.js';
import { easeCorners } from './ease.js';

const MIN_Z = 9;

const merc = (lat, lon) => {
  const la = Math.max(-85, Math.min(85, lat)) * Math.PI / 180;
  return [(lon + 180) / 360, (1 - Math.log(Math.tan(la) + 1 / Math.cos(la)) / Math.PI) / 2];
};

function simplify(pts, tol) {
  if (pts.length < 3) return pts;
  const keep = new Uint8Array(pts.length);
  keep[0] = keep[pts.length - 1] = 1;
  const stack = [[0, pts.length - 1]];
  while (stack.length) {
    const [a, b] = stack.pop();
    if (b <= a + 1) continue;
    const [px, py] = pts[a], [qx, qy] = pts[b];
    const dx = qx - px, dy = qy - py, len = Math.hypot(dx, dy) || 1e-12;
    let best = -1, bestD = tol;
    for (let i = a + 1; i < b; i++) {
      const d = Math.abs(dy * (pts[i][0] - px) - dx * (pts[i][1] - py)) / len;
      if (d > bestD) { bestD = d; best = i; }
    }
    if (best >= 0) { keep[best] = 1; stack.push([a, best], [best, b]); }
  }
  return pts.filter((_, i) => keep[i]);
}

export class Roads {
  constructor(globe) {
    this.globe = globe;
    this.lines = [];
    this.byZoom = new Map();
    this.cells = new Map();          // one-degree cell -> lines through it
    this.visible = true;
    this.loaded = false;
    this.onLoad = [];
    globe.terrain.onTileShown.push(t => this.paintTile(t));
  }

  /** the roads, from the analyzer's binary list (see Routes.roadNetwork) */
  setData(buf) {
    const dv = new DataView(buf);
    let o = 0;
    const n = buf.byteLength >= 4 ? dv.getInt32(o, true) : 0;
    o += 4;
    const lines = [];
    for (let i = 0; i < n && o + 5 <= buf.byteLength; i++) {
      const cls = dv.getUint8(o); o += 1;
      const k = dv.getInt32(o, true); o += 4;
      let ll = new Array(k);
      for (let j = 0; j < k; j++) { ll[j] = [dv.getInt32(o, true) / 1e5, dv.getInt32(o + 4, true) / 1e5]; o += 8; }
      // (eased into curves: found on cells of some hundreds of metres)
      ll = easeCorners(ll, 0.15, 70);
      const pts = ll.map(([la, lo]) => merc(la, lo));
      for (let j = 1; j < pts.length; j++) pts[j][0] -= Math.round(pts[j][0] - pts[j - 1][0]);
      let la0 = 90, la1 = -90, lo0 = 540, lo1 = -540;
      for (const [la, lo] of ll) { la0 = Math.min(la0, la); la1 = Math.max(la1, la); lo0 = Math.min(lo0, lo); lo1 = Math.max(lo1, lo); }
      lines.push({ cls, ll, pts, box: [la0, la1, lo0, lo1] });
    }
    this.lines = lines;
    this.cells.clear();
    lines.forEach((l, i) => {
      for (let la = Math.floor(l.box[0]); la <= Math.floor(l.box[1]); la++)
        for (let lo = Math.floor(l.box[2]); lo <= Math.floor(l.box[3]); lo++) {
          const key = la * 1000 + ((lo % 360) + 360) % 360;
          (this.cells.get(key) || this.cells.set(key, []).get(key)).push(i);
        }
    });
    this.byZoom.clear();
    this.loaded = true;
    for (const t of this.globe.terrain.tiles.values()) if (t.state === 'ready' && t.material) this.paintTile(t);
    for (const f of this.onLoad) f();
  }

  linesAt(z) {
    let l = this.byZoom.get(z);
    if (!l) {
      const tol = 1 / (256 * (1 << z)) * 0.3;
      l = this.lines.map(line => {
        const pts = simplify(line.pts, tol);
        let x0 = 1, x1 = 0, y0 = 1, y1 = 0;
        for (const [x, y] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
        return { pts, box: [x0, y0, x1, y1], cls: line.cls };
      });
      this.byZoom.set(z, l);
    }
    return l;
  }

  /** the roads of a ground tile, binned as the railways are (a road between two province towns marked in its first coordinate) */
  paintTile(t) {
    if (!this.lines.length || t.z < MIN_Z || !t.material) return;
    const n = 1 << t.z;
    const tx0 = t.x / n, ty0 = t.y / n, ts = 1 / n;
    const margin = ts * 0.03;
    const segs = [];
    for (const l of this.linesAt(Math.min(t.z, 15))) {
      const [x0, y0, x1, y1] = l.box;
      if (x1 < tx0 - margin || x0 > tx0 + ts + margin || y1 < ty0 - margin || y0 > ty0 + ts + margin) continue;
      for (let i = 0; i + 1 < l.pts.length; i++) {
        const [ax, ay] = l.pts[i], [bx, by] = l.pts[i + 1];
        if (Math.max(ax, bx) < tx0 - margin || Math.min(ax, bx) > tx0 + ts + margin || Math.max(ay, by) < ty0 - margin || Math.min(ay, by) > ty0 + ts + margin) continue;
        segs.push([(ax - tx0) / ts + l.cls * 4, (ay - ty0) / ts, (bx - tx0) / ts, (by - ty0) / ts]);
        if (segs.length >= 1500) break;
      }
    }
    if (!segs.length) { this.globe.terrain.setRoads(t, null, 0); return; }
    const B = RAIL_BINS, pad = 0.02;
    const bins = Array.from({ length: B * B }, () => []);
    segs.forEach((s, i) => {
      const ax = s[0] >= 2 ? s[0] - 4 : s[0];
      const bx0 = Math.max(0, Math.floor((Math.min(ax, s[2]) - pad) * B)), bx1 = Math.min(B - 1, Math.floor((Math.max(ax, s[2]) + pad) * B));
      const by0 = Math.max(0, Math.floor((Math.min(s[1], s[3]) - pad) * B)), by1 = Math.min(B - 1, Math.floor((Math.max(s[1], s[3]) + pad) * B));
      for (let y = by0; y <= by1; y++) for (let x = bx0; x <= bx1; x++) if (bins[y * B + x].length < 64) bins[y * B + x].push(i);
    });
    const idx = [];
    const hdr = bins.map(b => { const start = idx.length; idx.push(...b); return [start, b.length]; });
    const segRows = Math.ceil(segs.length / 256), idxRows = Math.max(1, Math.ceil(idx.length / 256));
    const H = 1 + segRows + idxRows;
    const data = new Float32Array(256 * H * 4);
    hdr.forEach(([s, c], i) => { data[i * 4] = s; data[i * 4 + 1] = c; });
    data[16 * 4] = 1 + segRows;
    segs.forEach((s, i) => { data.set(s, (256 + i) * 4); });
    idx.forEach((v, k) => { data[((1 + segRows) * 256 + k) * 4] = v; });
    const tex = new THREE.DataTexture(data, 256, H, THREE.RGBAFormat, THREE.FloatType);
    tex.minFilter = tex.magFilter = THREE.NearestFilter;
    tex.needsUpdate = true;
    if (t.roadTex) t.roadTex.dispose();
    t.roadTex = tex;
    this.globe.terrain.setRoads(t, tex, segs.length);
  }

  /**
   * The roads within radiusM of a place, as polylines in metres east and north of it in the frame given
   * ({up, E, N}), each with its class: for a town to lay its main streets along them.
   */
  near(lat, lon, radiusM, frame) {
    const out = [];
    if (!this.lines.length) return out;
    const R = radiusM / 111200, Rl = R / Math.max(0.15, Math.cos(lat * Math.PI / 180));
    const seen = new Set();
    for (let la = Math.floor(lat - R); la <= Math.floor(lat + R); la++)
      for (let lo = Math.floor(lon - Rl); lo <= Math.floor(lon + Rl); lo++) {
        for (const i of this.cells.get(la * 1000 + ((lo % 360) + 360) % 360) || []) {
          if (seen.has(i)) continue;
          seen.add(i);
          const l = this.lines[i];
          if (l.box[1] < lat - R || l.box[0] > lat + R || l.box[3] < lon - Rl || l.box[2] > lon + Rl) continue;
          const pts = [];
          const v = new THREE.Vector3();
          for (const [a, b] of l.ll) {
            dirOf(a, b, v).sub(frame.up).multiplyScalar(1 / M2R);
            pts.push([v.dot(frame.E), v.dot(frame.N)]);
          }
          out.push({ cls: l.cls, pts });
        }
      }
    return out;
  }

  setVisible(on) {
    this.visible = on;
    this.globe.shared.uRoadOn.value = on ? 1 : 0;
  }
}
