// Railways as the analyzer laid them: one network, its track cut at the junctions into segments,
// each painted once onto the ground tiles (so it follows every fold of the land, and no two lines
// ever run through one another): a dark line from the air, ballast, sleepers and two rails close up.
// Over water the line goes on a bridge of its time, built in three dimensions where the camera is
// near (stone arches for short spans, iron girders and then trusses for the longer, on piers, with
// abutments on the banks); where the water is too wide for any bridge of the period the track stops
// at the shore. Each line ends at a station on its town's edge. Trains run along the lines (a
// locomotive with its smoke and a rake of wagons), on the bridges at the height of their decks, more
// of them as the network grows; telegraph poles stand beside the track close up.
import { easeCorners } from './ease.js';
import * as THREE from 'three';
import { dirOf, frame, R_M, M2R, EXAG, latLonOf, distanceM } from './earth/geo.js';
import { RAIL_BINS } from './earth/terrainMaterial.js';
import { SHAPES, ModelBuilder, pbrBuildingMaterial, smokeMaterial } from './buildings.js';

const MIN_Z = 6;
const TRAIN_ALT = 0.006;
let POLE_ALT = 0.0008, POLE_REACH_M = 4000;
const POLE_STEP = 55;      // telegraph poles below 5 km, within 4 km
let BRIDGE_ALT = 0.0014, BRIDGE_REACH_M = 9000;
/** the reach of the poles and bridges, scaled by the draw distance setting */
export function setRailReach(k) { POLE_ALT = 0.0008 * k; POLE_REACH_M = 4000 * k; BRIDGE_ALT = 0.0014 * k; BRIDGE_REACH_M = 9000 * k; }                   // bridges below 9 km, within 9 km
const MAX_BRIDGE_M = 3500;                                          // longer than this, no bridge of the period

const merc = (lat, lon) => {
  const la = Math.max(-85, Math.min(85, lat)) * Math.PI / 180;
  return [(lon + 180) / 360, (1 - Math.log(Math.tan(la) + 1 / Math.cos(la)) / Math.PI) / 2];
};

/** Douglas-Peucker on [x, y] points */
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

/** a polyline of [lat, lon] with its cumulative lengths in metres and its box */
function track(ll) {
  const cum = [0];
  let la0 = 90, la1 = -90, lo0 = 540, lo1 = -540;
  for (let i = 0; i < ll.length; i++) {
    if (i > 0) cum.push(cum[i - 1] + distanceM(ll[i - 1], ll[i]));
    la0 = Math.min(la0, ll[i][0]); la1 = Math.max(la1, ll[i][0]); lo0 = Math.min(lo0, ll[i][1]); lo1 = Math.max(lo1, ll[i][1]);
  }
  return { ll, cum, len: cum[cum.length - 1], box: [la0, la1, lo0, lo1], dirs: ll.map(([a, b]) => dirOf(a, b)) };
}

/** the place a distance s along a track: lat, lon */
function along(tr, s) {
  const { ll, cum } = tr;
  s = Math.max(0, Math.min(tr.len, s));
  let lo = 0, hi = cum.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; }
  const f = (s - cum[lo]) / Math.max(1e-6, cum[hi] - cum[lo]);
  const a = ll[lo], b = ll[hi];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (((b[1] - a[1]) + 540) % 360 - 180) * f];
}

// ---------------------------------------------------------------------------- bridges

const STONE = '#a89c88', IRON = '#4a4642', DECK = '#5a5048';

/** a bridge of length L (metres, along x from -L/2 to L/2), its deck at height H above the water, of the year */
function bridgeModel(M, L, H, year) {
  const w = 8.5;                                          // the deck: double track
  if (L < 70 || year < 1845) {
    // stone (or brick) arches: spans of about 20 m, piers in the water
    const n = Math.max(1, Math.round(L / 22)), span = L / n;
    M.add('box', 0, 0, H - 1.6, L + 4, w + 1, 1.6, STONE);                                 // the deck and its parapets
    M.add('box', 0, w / 2 + 0.2, H, L + 4, 0.4, 1.0, STONE).add('box', 0, -w / 2 - 0.2, H, L + 4, 0.4, 1.0, STONE);
    const top = H - 1.6;
    for (let k = 0; k <= n; k++) {
      const x = -L / 2 + k * span;
      M.add('box', x, 0, -6, span * 0.2, w + 1, top + 6, STONE);                            // a pier, down into the bed
      if (k < n) {
        // the arch between two piers: its haunches stepped in from each pier, its crown under the deck
        for (const [u, wd, z0] of [[0.13, 0.26, 0.45], [0.87, 0.26, 0.45], [0.22, 0.2, 0.7], [0.78, 0.2, 0.7], [0.5, 0.5, 0.86]])
          M.add('box', x + span * u, 0, top * z0, span * wd, w + 0.8, top * (1 - z0), STONE);
      }
    }
  } else if (L < 400 || year < 1860) {
    // iron girders on masonry piers
    const n = Math.max(1, Math.round(L / 45)), span = L / n;
    M.add('box', 0, 0, H - 2.4, L + 4, w, 0.6, DECK);
    for (const y of [w / 2 - 0.3, -w / 2 + 0.3]) M.add('box', 0, y, H - 2.6, L + 4, 0.5, 3.2, IRON);    // the girders
    for (let k = 0; k <= n; k++) M.add('box', -L / 2 + k * span, 0, -6, 4.5, w + 2, H - 2.6 + 6, STONE);
  } else {
    // trusses on tall piers: spans of 80 to 120 m
    const n = Math.max(1, Math.round(L / 100)), span = L / n;
    M.add('box', 0, 0, H - 1.2, L + 4, w, 0.6, DECK);
    for (let k = 0; k < n; k++) {
      const x0 = -L / 2 + k * span;
      for (const y of [w / 2, -w / 2]) {
        M.add('box', x0 + span / 2, y, H - 1.2, span, 0.5, 0.6, IRON).add('box', x0 + span / 2, y, H + 8.4, span * 0.92, 0.5, 0.6, IRON);
        const bays = 6;
        for (let b = 0; b < bays; b++) {
          const xa = x0 + b * span / bays, xb = xa + span / bays;
          M.beam([xa, y, H - 0.9], [xb, y, H + 8.7], 0.35, IRON);
          M.beam([xa, y, H + 8.7], [xa, y, H - 0.9], 0.35, IRON);
        }
      }
      M.add('box', x0 + span / 2, 0, H + 8.4, span * 0.92, w, 0.3, IRON);                    // the top bracing
    }
    for (let k = 0; k <= n; k++) M.add('box', -L / 2 + k * span, 0, -8, 7, w + 3, H - 1.2 + 8, STONE);
  }
  // the abutments on either bank
  for (const x of [-L / 2 - 6, L / 2 + 6]) M.add('box', x, 0, -3, 12, w + 3, H + 3, STONE);
  // the track across it
  for (const y of [1.9, -1.9]) for (const r of [0.72, -0.72]) M.add('box', 0, y + r, H, L + 16, 0.12, 0.18, '#7a7a80');
}

// ---------------------------------------------------------------------------- stations

/** a station: from a halt's house to a terminus's hall and iron-and-glass train shed; tracks along x */
function stationModel(M, size, year) {
  const brick = '#8c5a44', stone = '#cfc6b4', slate = '#4f5358';
  if (size < 1.5) {
    M.add('box', 0, 9, 0, 22, 9, 6.5, brick).gable(0, 9, 6.5, 22.6, 9.6, 3.2, slate);
    M.add('box', 0, 4, 0, 120, 4, 0.9, stone);                                        // the platform
  } else if (size < 3) {
    M.add('box', 0, 16, 0, 48, 13, 9, stone).gable(0, 16, 9, 48.6, 13.6, 4, slate);
    M.add('box', 0, 0, 0, 110, 26, 1.0, stone);
    if (year > 1850) M.add('gable', 0, 0, 7, 110, 28, 6, '#6d7176');                   // the platforms' roof
    for (const x of [-50, -25, 0, 25, 50]) for (const y of [-12, 12]) M.add('box', x, y, 0, 0.6, 0.6, 7, '#3a3c40');
  } else {
    const L = 200, W = 70;
    M.add('box', -L / 2 - 14, 0, 0, 28, W + 20, 16, stone).add('pyramid', -L / 2 - 14, 0, 16, 29, W + 21, 6, slate);
    M.add('box', -L / 2 - 14, W / 2 + 14, 0, 14, 14, 30, stone).add('pyramid', -L / 2 - 14, W / 2 + 14, 30, 14.5, 14.5, 9, slate);     // the clock tower
    M.add('box', 0, 0, 0, L, W, 1.0, stone);
    // the train shed: a great arched roof of iron and glass (as a gable), its side walls in brick
    M.add('box', 0, W / 2, 0, L, 2, 12, brick).add('box', 0, -W / 2, 0, L, 2, 12, brick);
    M.add('gable', 0, 0, 12, L, W + 2, 16, year > 1860 ? '#7f8a90' : '#5d6266');
  }
}

export class Railways {
  constructor(globe) {
    this.globe = globe;
    this.lines = [];
    this.visible = true;
    this.byZoom = new Map();
    this.trains = [];
    this.time = 0;
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.bridges = new Map();          // segment id -> { built: Group, spans: [[s0, s1, deckM]] }
    this.stationMeshes = null;
    globe.terrain.onTileShown.push(t => this.paintTile(t));
  }

  setData(rails, world, net) {
    this.world = world;
    this.year = (world && world.meta.year) || 1836;
    for (const b of this.bridges.values()) this.disposeBridge(b);
    this.bridges.clear();
    // the segments of the network (each drawn once); without a network, each line's own track
    // (each eased into curves: the track was found on cells of some hundreds of metres)
    const segs = (net && net.segments ? net.segments.map(s => s.path) : rails.map(r => r.path)).map(p => easeCorners(p));
    this.segs = segs.map((path, id) => ({ id, ...track(path) }));
    this.lines = this.segs.map(s => {
      const pts = s.ll.map(([la, lo]) => merc(la, lo));
      for (let i = 1; i < pts.length; i++) pts[i][0] -= Math.round(pts[i][0] - pts[i - 1][0]);
      return { pts, seg: s };
    });
    // the lines, as their segments in order, for the trains
    this.routes = net && net.lines ? net.lines.map(l => ({ a: l.a, b: l.b, parts: l.segs.map(([id, dir]) => ({ seg: this.segs[id], dir })) }))
      : this.segs.map((s, i) => ({ a: rails[i].a, b: rails[i].b, parts: [{ seg: s, dir: 1 }] }));
    for (const r of this.routes) {
      let acc = 0;
      for (const p of r.parts) { p.at = acc; acc += p.seg.len; }
      r.len = acc;
    }
    this.stations = (net && net.stations) || [];
    this.byZoom.clear();
    for (const t of this.globe.terrain.tiles.values()) if (t.state === 'ready' && t.material) this.paintTile(t);
    this.buildTrains();
    this.buildStations();
  }

  /** the tracks simplified for a zoom level (tolerance about a fifth of a texel) */
  linesAt(z) {
    let l = this.byZoom.get(z);
    if (!l) {
      const tol = 1 / (256 * (1 << z)) * 0.3;
      l = this.lines.map(line => {
        const pts = simplify(line.pts, tol);
        let x0 = 1, x1 = 0, y0 = 1, y1 = 0;
        for (const [x, y] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
        return { pts, box: [x0, y0, x1, y1] };
      });
      this.byZoom.set(z, l);
    }
    return l;
  }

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
        segs.push([(ax - tx0) / ts, (ay - ty0) / ts, (bx - tx0) / ts, (by - ty0) / ts]);
        if (segs.length >= 1500) break;
      }
    }
    if (!segs.length) { this.globe.terrain.setRails(t, null, 0); return; }
    // bins of the tile, each listing the segments that come near it
    const B = RAIL_BINS, pad = 0.02;
    const bins = Array.from({ length: B * B }, () => []);
    segs.forEach((s, i) => {
      const bx0 = Math.max(0, Math.floor((Math.min(s[0], s[2]) - pad) * B)), bx1 = Math.min(B - 1, Math.floor((Math.max(s[0], s[2]) + pad) * B));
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
    if (t.railTex) t.railTex.dispose();
    t.railTex = tex;
    this.globe.terrain.setRails(t, tex, segs.length);
  }

  setVisible(on) { this.visible = on; this.group.visible = on; }

  /** the track near a place, as chords of unit vectors with the half-width they take (for everything else to keep clear of) */
  linesNear(c, r) {
    const out = [];
    if (!this.segs) return out;
    const [cl, cn] = latLonOf(c);
    const R = r * 180 / Math.PI, Rl = R / Math.max(0.2, Math.cos(cl * Math.PI / 180));
    for (const s of this.segs) {
      const [la0, la1, lo0, lo1] = s.box;
      if (la1 < cl - R || la0 > cl + R || lo1 < cn - Rl || lo0 > cn + Rl) continue;
      for (let i = 0; i + 1 < s.dirs.length; i++) {
        const a = s.dirs[i], b = s.dirs[i + 1];
        if (a.angleTo(c) > r + 0.01 && b.angleTo(c) > r + 0.01) continue;
        out.push({ a, b, w: 7 });
      }
    }
    return out;
  }

  /** the stations' grounds, for the towns to keep their blocks off */
  keepOutNear(c, r) {
    const out = [];
    for (const st of this.stations || []) {
      const d = st.dir || (st.dir = dirOf(st.ll[0], st.ll[1]));
      const rr = (60 + 40 * Math.min(3, st.n)) * M2R;
      if (d.angleTo(c) < r + rr) out.push({ dir: d, r: rr });
    }
    return out;
  }

  // ------------------------------------------------------------------ bridges, near the camera

  /** the bridges of the segments near the view: where the track crosses water, a bridge of its time */
  updateBridges(controls, target) {
    const near = this.visible && controls.alt < BRIDGE_ALT && this.segs;
    for (const b of this.bridges.values()) if (b.built) b.built.visible = !!near;
    if (!near) return;
    const g = this.globe;
    const [tl, tn] = latLonOf(target);
    const R = BRIDGE_REACH_M / 111000, Rl = R / Math.max(0.2, Math.cos(tl * Math.PI / 180));
    let budget = 2;
    for (const s of this.segs) {
      const [la0, la1, lo0, lo1] = s.box;
      if (la1 < tl - R || la0 > tl + R || lo1 < tn - Rl || lo0 > tn + Rl) continue;
      const have = this.bridges.get(s.id);
      // (re)examined once the ground along it is known finely
      const level = g.demLevelAt(...along(s, s.len / 2));
      if (have && have.level >= Math.min(13, level)) continue;
      if (level < 12 || budget-- <= 0) continue;
      if (have) this.disposeBridge(have);
      this.bridges.set(s.id, this.bridgesOf(s, level));
    }
  }

  bridgesOf(s, level) {
    const g = this.globe, out = { level, spans: [], built: null };
    // walk the track a few metres at a time, noting where it is over water
    const step = 12, wet = [];
    for (let d = 0; d <= s.len; d += step) wet.push(!g.isLand(...along(s, d)));
    const runs = [];
    for (let i = 0; i < wet.length; i++) {
      if (!wet[i]) continue;
      let j = i;
      while (j + 1 < wet.length && wet[j + 1]) j++;
      runs.push([Math.max(0, (i - 0.5) * step), Math.min(s.len, (j + 0.5) * step)]);
      i = j;
    }
    if (!runs.length) return out;
    const group = new THREE.Group();
    for (const [s0, s1] of runs) {
      const L = s1 - s0;
      if (L > MAX_BRIDGE_M) { out.spans.push([s0, s1, -1]); continue; }          // a ferry crossing: no track over it
      if (L < 8) continue;
      // the deck: above the higher bank, and high enough over the water for the boats of the river
      const bankA = g.heightAt(...along(s, Math.max(0, s0 - 25))), bankB = g.heightAt(...along(s, Math.min(s.len, s1 + 25)));
      const water = Math.min(g.heightAt(...along(s, (s0 + s1) / 2)), bankA, bankB);
      const clear = L > 300 ? 22 : L > 80 ? 12 : 7;
      const deck = Math.max(bankA, bankB, water + clear) + 0.5;
      out.spans.push([s0, s1, deck]);
      const M = new ModelBuilder();
      bridgeModel(M, L, deck - water, this.year);
      const geo = M.build();
      if (!geo) continue;
      // set on the water at the middle of the run, along the track's bearing there
      const [ml, mn] = along(s, (s0 + s1) / 2), [al, an] = along(s, s0), [bl, bn] = along(s, s1);
      const f = frame(ml, mn);
      const a = dirOf(al, an), b = dirOf(bl, bn);
      const ex = b.clone().sub(a);
      ex.addScaledVector(f.up, -ex.dot(f.up)).normalize();
      const ey = f.up.clone().cross(ex).normalize();
      // the model's z = 0 is the water; scaled up by the relief exaggeration, as the ground is
      const base = f.up.clone().multiplyScalar(1 + water * EXAG * M2R);
      const mesh = new THREE.Mesh(geo, this.modelMat || (this.modelMat = pbrBuildingMaterial(g, { vertexColors: true, glow: 0, roughness: 0.7 })));
      mesh.matrixAutoUpdate = false;
      mesh.matrix.makeBasis(ex.multiplyScalar(M2R), ey.multiplyScalar(M2R), f.up.clone().multiplyScalar(EXAG * M2R)).setPosition(base);
      mesh.castShadow = mesh.receiveShadow = true;
      group.add(mesh);
    }
    this.group.add(group);
    out.built = group;
    return out;
  }

  disposeBridge(b) {
    if (!b.built) return;
    this.group.remove(b.built);
    b.built.traverse(o => { if (o.isMesh) o.geometry.dispose(); });
    b.built = null;
  }

  /** the deck of a bridge under a point of a segment (metres), or null on land; -1 at a ferry */
  deckAt(seg, s) {
    const b = this.bridges.get(seg.id);
    if (!b) return null;
    for (const [s0, s1, deck] of b.spans) if (s >= s0 - 2 && s <= s1 + 2) return deck;
    return null;
  }

  // ------------------------------------------------------------------ stations

  buildStations() {
    if (this.stationGroup) { this.group.remove(this.stationGroup); this.stationGroup.traverse(o => { if (o.isMesh) o.geometry.dispose(); }); }
    if (this.levels && this.levels.length) { this.globe.terrain.removeLevels(this.levels); this.levels = []; }
    this.stationGroup = new THREE.Group();
    this.group.add(this.stationGroup);
    this.stationsPlaced = new Set();
  }

  updateStations(controls, target) {
    if (!this.stations.length) return;
    const near = this.visible && controls.alt < 0.002;
    this.stationGroup.visible = near;
    if (!near) return;
    const g = this.globe;
    let budget = 3;
    if (!this.provById || this.provById.world !== this.world) { this.provById = new Map((this.world ? this.world.provinces : []).map(p => [p.id, p])); this.provById.world = this.world; }
    const prov = this.provById;
    for (const st of this.stations) {
      const key = st.p + ':' + st.b;
      if (this.stationsPlaced.has(key)) continue;
      const d = dirOf(st.ll[0], st.ll[1]);
      if (d.angleTo(target) > 0.003 || g.demLevelAt(st.ll[0], st.ll[1]) < 12 || budget-- <= 0) continue;
      this.stationsPlaced.add(key);
      if (!g.isLand(st.ll[0], st.ll[1])) continue;
      // (a station of a province's other town, on its branch, is a smaller one)
      const p = prov.get(st.p < 0 ? Math.floor(-st.p / 16) : st.p);
      const size = (p ? Math.log10(Math.max(1000, p.pop * (st.p < 0 ? 0.08 : 1))) - 3.4 : 1) + st.n * 0.4;
      // the ground under the station, its platforms and its tracks out to either side levelled for them
      // (cut and filled, blended back: the yard of a station is level, the line runs on at grade): a row of
      // levels along its axis, at the mean height of the ground along it
      const halfL = size < 1.5 ? 75 : size < 3 ? 80 : 140, halfW = size < 1.5 ? 22 : size < 3 ? 30 : 55;
      {
        const f0 = frame(st.ll[0], st.ll[1]);
        const ax = Math.PI / 2 - st.b * Math.PI / 180;
        const ex = Math.cos(ax), ey = Math.sin(ax);
        const at = (u, v) => f0.up.clone().addScaledVector(f0.east, (ex * u - ey * v) * M2R).addScaledVector(f0.north, (ey * u + ex * v) * M2R).normalize();
        let sum = 0, n = 0;
        for (let u = -halfL * 1.4; u <= halfL * 1.4 + 1e-6; u += halfL * 0.35) for (const v of [-halfW, 0, halfW]) {
          const [ql, qn] = latLonOf(at(u, v));
          sum += g.heightAt(ql, qn); n++;
        }
        const h = Math.max(0.5, sum / n);
        const specs = [];
        for (let u = -halfL * 1.4; u <= halfL * 1.4 + 1e-6; u += halfL * 0.35) {
          // (wider about the buildings, narrowing to the tracks' own width out along the line)
          const out = Math.abs(u) > halfL;
          const r0 = (out ? 14 : halfW + 12), r1 = r0 + (out ? 45 : 60);
          specs.push([at(u, 0), r0 * M2R, r1 * M2R, h]);
        }
        const L = g.terrain.addLevels(specs);
        (this.levels || (this.levels = [])).push(...L);
      }
      const M = new ModelBuilder();
      stationModel(M, size, this.year);
      const geo = M.build({ footing: 2.5 });
      const f = frame(st.ll[0], st.ll[1]);
      // the tracks run along the station's x, toward the line: the bearing is from north, clockwise
      const a = Math.PI / 2 - st.b * Math.PI / 180;
      const ex = f.east.clone().multiplyScalar(Math.cos(a)).addScaledVector(f.north, Math.sin(a));
      const ey = f.up.clone().cross(ex).normalize();
      const mesh = new THREE.Mesh(geo, this.modelMat || (this.modelMat = pbrBuildingMaterial(g, { vertexColors: true, glow: 0, roughness: 0.7 })));
      mesh.matrixAutoUpdate = false;
      mesh.matrix.makeBasis(ex.multiplyScalar(M2R), ey.multiplyScalar(M2R), f.up.clone().multiplyScalar(M2R)).setPosition(f.up.clone().multiplyScalar(g.groundAt(st.ll[0], st.ll[1])));
      mesh.castShadow = mesh.receiveShadow = true;
      this.stationGroup.add(mesh);
    }
  }

  // ------------------------------------------------------------------ trains

  buildTrains() {
    for (const c of [...this.group.children]) if (c !== this.stationGroup) { this.group.remove(c); if (c.isInstancedMesh) c.dispose(); }
    this.cars = new THREE.Group();
    this.group.add(this.cars);
    this.trains = [];
    if (!this.routes || !this.routes.length) return;
    const Y = this.year;
    this.polesAt = null;
    const perKm = THREE.MathUtils.clamp((Y - 1830) / 60, 0.2, 1) / 45;     // a train every 45 km by the 1890s
    let seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (const r of this.routes) {
      if (r.len < 2000) continue;
      const n = Math.max(rnd() < r.len / 1000 * perKm ? 1 : 0, Math.floor(r.len / 1000 * perKm));
      for (let k = 0; k < n; k++) this.trains.push({ route: r, s: rnd() * r.len, dir: rnd() < 0.5 ? 1 : -1, cars: 5 + Math.floor(rnd() * 8), speed: 14 + rnd() * 10 });
    }
    const cars = this.trains.reduce((s, t) => s + t.cars, 0);
    if (!this.body) this.body = pbrBuildingMaterial(this.globe, { glow: 0, roughness: 0.55 });
    const body = this.body;
    const mk = (shape, n, colour) => {
      const m = new THREE.InstancedMesh(SHAPES[shape], body, Math.max(1, n));
      m.count = 0; m.frustumCulled = false; m.castShadow = true;
      const c = new THREE.Color(colour);
      for (let i = 0; i < n; i++) m.setColorAt(i, c);
      this.cars.add(m);
      return m;
    };
    const T = this.trains.length;
    this.mesh = {
      boiler: mk('cyl', T, 0x1d1d1f), cab: mk('box', T, 0x2b2a2c), funnel: mk('cyl', T, 0x141414),
      wagon: mk('box', cars, 0x5a3b28), roof: mk('gable', cars, 0x3a3634),
    };
    const pal = [0x5a3b28, 0x6b4a32, 0x4a4f55, 0x7a2e22, 0x3d4a3a];
    let c = new THREE.Color(), w = 0;
    for (const t of this.trains) for (let i = 0; i < t.cars; i++, w++) { c.setHex(pal[(w * 7 + i) % pal.length]); this.mesh.wagon.setColorAt(w, c); }
    for (const m of Object.values(this.mesh)) if (m.instanceColor) m.instanceColor.needsUpdate = true;
    this.smokeMat = smokeMaterial(this.globe, 18 * M2R * EXAG, 9 * M2R * EXAG);
    const sp = new Float32Array(Math.max(1, T) * 8 * 3), seedA = new Float32Array(Math.max(1, T) * 8);
    for (let i = 0; i < T * 8; i++) seedA[i] = (i % 8 + rnd()) / 8;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(sp, 3));
    g.setAttribute('aSeed', new THREE.BufferAttribute(seedA, 1));
    this.smoke = new THREE.Points(g, this.smokeMat);
    this.smoke.frustumCulled = false;
    this.group.add(this.smoke);
  }

  /** a point along a line: lat, lon and the height of the track there (metres; on a bridge, its deck) */
  at(route, s) {
    s = Math.max(0, Math.min(route.len, s));
    const parts = route.parts;
    let lo = 0, hi = parts.length - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (parts[m].at <= s) lo = m; else hi = m - 1; }
    const p = parts[lo];
    const local = p.dir > 0 ? s - p.at : p.seg.len - (s - p.at);
    const [lat, lon] = along(p.seg, local);
    return { lat, lon, deck: this.deckAt(p.seg, local) };
  }

  /** telegraph poles beside the line near the view's centre, with their wires */
  updatePoles(controls, target) {
    const near = this.visible && controls.alt < POLE_ALT && this.segs;
    if (this.poles) this.poles.visible = !!near;
    if (!near) return;
    if (this.polesAt && this.polesAt.angleTo(target) < 600 * M2R) return;
    this.polesAt = target.clone();
    if (this.poles) { this.group.remove(this.poles); this.poles.traverse(o => { if (o.isInstancedMesh) o.dispose(); else if (o.geometry) o.geometry.dispose(); }); }
    const g = this.globe;
    const [tl, tn] = latLonOf(target);
    const R = POLE_REACH_M / 111000, Rl = R / Math.max(0.2, Math.cos(tl * Math.PI / 180));
    const origin = target.clone().multiplyScalar(g.groundAt(tl, tn));
    const pts = [];       // base, along-track, up of each pole
    const wires = [];
    const v = new THREE.Vector3(), w = new THREE.Vector3();
    for (const tr of this.segs) {
      const [la0, la1, lo0, lo1] = tr.box;
      if (la1 < tl - R || la0 > tl + R || lo1 < tn - Rl || lo0 > tn + Rl) continue;
      let prev = null;
      for (let s = 20; s < tr.len - 20; s += POLE_STEP) {
        const q = along(tr, s);
        dirOf(q[0], q[1], v);
        if (v.angleTo(target) > POLE_REACH_M * M2R || this.deckAt(tr, s) !== null) { prev = null; continue; }
        const ahead = along(tr, s + 5);
        dirOf(ahead[0], ahead[1], w);
        const fwd = w.clone().sub(v); fwd.addScaledVector(v, -fwd.dot(v)).normalize();
        const side = new THREE.Vector3().crossVectors(v, fwd).normalize();
        // five metres to the side of the line
        const base = v.clone().addScaledVector(side, 5.5 * M2R).normalize();
        const [bl, bn] = latLonOf(base);
        if (!g.isLand(bl, bn)) { prev = null; continue; }
        const p = base.clone().multiplyScalar(g.groundAt(bl, bn) - 0.5 * M2R);
        pts.push(p, fwd, base);
        const top = p.clone().addScaledVector(base, 7.2 * M2R);
        if (prev) wires.push(prev, top);
        prev = top;
      }
    }
    this.poles = new THREE.Group();
    this.poles.position.copy(origin);
    const n = pts.length / 3;
    if (n) {
      const mk = () => { const m = new THREE.InstancedMesh(SHAPES.box, this.body, n); m.castShadow = true; return m; };
      const post = mk(), bar = mk();
      const m4 = new THREE.Matrix4(), col = new THREE.Color(0x4a3a2c);
      for (let i = 0; i < n; i++) {
        const p = pts[i * 3], f = pts[i * 3 + 1], u = pts[i * 3 + 2];
        const sd = new THREE.Vector3().crossVectors(u, f).normalize();
        m4.makeBasis(f.clone().multiplyScalar(0.22 * M2R), sd.clone().multiplyScalar(0.22 * M2R), u.clone().multiplyScalar(7.8 * M2R)).setPosition(p.clone().sub(origin));
        post.setMatrixAt(i, m4); post.setColorAt(i, col);
        const bp = p.clone().addScaledVector(u, 7.0 * M2R).sub(origin);
        m4.makeBasis(f.clone().multiplyScalar(0.12 * M2R), sd.clone().multiplyScalar(1.4 * M2R), u.clone().multiplyScalar(0.12 * M2R)).setPosition(bp);
        bar.setMatrixAt(i, m4); bar.setColorAt(i, col);
      }
      for (const m of [post, bar]) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; this.poles.add(m); }
      if (wires.length) {
        const a = new Float32Array(wires.length * 3);
        wires.forEach((q, i) => { a[i * 3] = q.x - origin.x; a[i * 3 + 1] = q.y - origin.y; a[i * 3 + 2] = q.z - origin.z; });
        const wg = new THREE.BufferGeometry();
        wg.setAttribute('position', new THREE.BufferAttribute(a, 3));
        const wl = new THREE.LineSegments(wg, new THREE.LineBasicMaterial({ color: 0x2a2826, transparent: true, opacity: 0.7 }));
        wl.frustumCulled = false;
        this.poles.add(wl);
      }
    }
    this.group.add(this.poles);
  }

  update(controls, dt) {
    this.time += dt || 0;
    if (!this.mesh) return;
    const show = this.visible && controls.alt < TRAIN_ALT;
    this.group.visible = show;
    const target = controls.target.clone().normalize();
    if (show) {
      this.updatePoles(controls, target);
      this.updateBridges(controls, target);
      this.updateStations(controls, target);
    }
    if (this.smokeMat) {
      this.smokeMat.uniforms.uTime.value = this.time * 3;
      this.smokeMat.uniforms.uPx.value = this.globe.renderer.domElement.height / (2 * Math.tan(this.globe.camera.fov * Math.PI / 360));
    }
    if (!show) return;
    const reach = Math.max(0.004, controls.alt * 4);
    const M = this.mesh, m4 = new THREE.Matrix4();
    const origin = target.clone().multiplyScalar(this.globe.groundAt(...latLonOf(target)));
    this.cars.position.copy(origin);
    this.cars.updateMatrixWorld();
    let nt = 0, nw = 0;
    const smokePos = this.smoke.geometry.getAttribute('position');
    const S = 1.4 * M2R;   // a little larger than life
    const place = (mesh, i, p, east, north, up, ox, oz, sx, sy, sz) => {
      const pos = p.clone().addScaledVector(east, ox * S).addScaledVector(up, oz * S).sub(origin);
      m4.makeBasis(east.clone().multiplyScalar(sx * S), north.clone().multiplyScalar(sy * S), up.clone().multiplyScalar(sz * S)).setPosition(pos);
      mesh.setMatrixAt(i, m4);
    };
    /** the track's height under a point: the ground, or on a bridge its deck */
    const trackR = q => q.deck != null && q.deck >= 0 ? 1 + q.deck * EXAG * M2R : this.globe.groundAt(q.lat, q.lon);
    for (const t of this.trains) {
      t.s += t.dir * t.speed * dt * 3;
      if (t.s > t.route.len || t.s < 0) { t.dir = -t.dir; t.s = Math.max(0, Math.min(t.route.len, t.s)); }
      // a train whose whole line is far from the view is not looked at further
      const rt = t.route;
      if (!rt.mid) { const m = this.at(rt, rt.len / 2); rt.mid = dirOf(m.lat, m.lon); }
      if (rt.mid.angleTo(target) > reach + rt.len / 2 * M2R) continue;
      const head = this.at(t.route, t.s);
      const hv = dirOf(head.lat, head.lon);
      if (hv.angleTo(target) > reach) continue;
      // locomotive, then wagons behind it; none on the water of a ferry crossing
      const units = [];
      for (let i = -1; i < t.cars; i++) {
        const back = i < 0 ? 0 : 16 + i * 12;
        const q = this.at(t.route, t.s - t.dir * back * 1.4);
        const ahead = this.at(t.route, t.s - t.dir * (back - 6) * 1.4);
        units.push([q, ahead]);
      }
      units.forEach(([q, ahead], i) => {
        if (q.deck === -1) return;
        const up = dirOf(q.lat, q.lon);
        const p = up.clone().multiplyScalar(trackR(q) + 0.3 * M2R);
        const fwd = dirOf(ahead.lat, ahead.lon).sub(up);
        fwd.addScaledVector(up, -fwd.dot(up));
        if (fwd.lengthSq() < 1e-20) fwd.copy(frame(q.lat, q.lon).east);
        fwd.normalize();
        const side = new THREE.Vector3().crossVectors(up, fwd).normalize();
        if (i === 0) {
          const pos = p.clone().addScaledVector(up, 2.3 * S);
          m4.makeBasis(side.clone().multiplyScalar(2.2 * S), up.clone().multiplyScalar(2.2 * S), fwd.clone().multiplyScalar(-9 * S)).setPosition(pos.clone().addScaledVector(fwd, 4.5 * S).sub(origin));
          M.boiler.setMatrixAt(nt, m4);
          place(M.cab, nt, p, fwd, side, up, -3, 0, 3.6, 2.8, 3.8);
          place(M.funnel, nt, p, fwd, side, up, 3.2, 3.2, 0.7, 0.7, 1.4);
          const top = p.clone().addScaledVector(fwd, 3.2 * S).addScaledVector(up, 4.8 * S);
          for (let k = 0; k < 8; k++) smokePos.setXYZ(nt * 8 + k, top.x, top.y, top.z);
          nt++;
        } else {
          place(M.wagon, nw, p, fwd, side, up, 0, 0.6, 10, 2.8, 2.8);
          place(M.roof, nw, p, fwd, side, up, 0, 3.4, 10.2, 3.0, 0.5);
          nw++;
        }
      });
    }
    M.boiler.count = M.cab.count = M.funnel.count = nt;
    M.wagon.count = M.roof.count = nw;
    for (const m of Object.values(M)) m.instanceMatrix.needsUpdate = true;
    smokePos.needsUpdate = true;
    this.smoke.geometry.setDrawRange(0, nt * 8);
  }

  /** the train under a screen point */
  pick(x, y) {
    if (!this.group.visible || !this.trains.length) return null;
    const cam = this.globe.camera, w = window.innerWidth, h = window.innerHeight;
    const v = new THREE.Vector3();
    let best = null, bestD = 18;
    for (const t of this.trains) {
      const q = this.at(t.route, t.s);
      dirOf(q.lat, q.lon, v).multiplyScalar(this.globe.groundAt(q.lat, q.lon));
      if (v.dot(cam.position) < v.lengthSq()) continue;
      v.project(cam);
      if (v.z > 1) continue;
      const d = Math.hypot((v.x + 1) / 2 * w - x, (1 - v.y) / 2 * h - y);
      if (d < bestD) { bestD = d; best = t; }
    }
    if (!best || !this.world) return null;
    // (a province's other town, on its branch: -(province * 16 + its place among the province's towns))
    const name = id => {
      const p = this.world.provinces.find(q => q.id === (id < 0 ? Math.floor(-id / 16) : id));
      if (p && id < 0) { const t = (p.towns || [])[(-id % 16) - 1]; return t ? t[0] : p.name; }
      return p ? p.name : '?';
    };
    const [from, to] = best.dir > 0 ? [best.route.a, best.route.b] : [best.route.b, best.route.a];
    return { title: 'A train, ' + best.cars + ' wagons', text: name(from) + ' to ' + name(to) + ' · ' + Math.round(best.route.len / 1000) + ' km of line' };
  }
}
