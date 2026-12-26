// Trade as it moved: each of the largest flows between nations, routed by the analyzer over the real
// Earth, is carried by convoys of merchant ships along its sea lanes (sailing ships in the early years,
// steamers taking over from the 1850s), by camel caravans across deserts and steppes, by trains of ox
// wagons on other overland roads, and by freight trains where the railways run. Close up they are
// drawn at their true size; seen from higher up they are drawn larger, so that a convoy still reads.
// From far above, each flow is a faint lane in the exporter's colour, its dashes running toward the
// importer.
import * as THREE from 'three';
import { dirOf, latLonOf, frame, provinceAt, M2R, R_M } from './earth/geo.js';
import { ModelBuilder, pbrBuildingMaterial } from './buildings.js';
import { merchantSail, merchantSteam, SHIP_SIZE, WhiteWater } from './ships.js';

const SHOW_ALT = 0.08;          // convoys are drawn below this altitude (510 km)
const SPEED = { sea: 7, land: 1.2, rail: 12 };                // metres a second
const SPACING_KM = { sea: 700, land: 260, rail: 220 };

// ---------------------------------------------------------------------------- the vehicles (metres: x forward, y to port, z up)

function camel(M) {
  const hide = '#b08a5a';
  M.add('box', 0, 0, 1.25, 2.0, 0.75, 0.85, hide);
  M.add('dome', -0.1, 0, 1.95, 0.9, 0.7, 0.5, hide);
  M.beam([0.85, 0, 1.75], [1.35, 0, 2.45], 0.32, hide);
  M.add('box', 1.55, 0, 2.3, 0.62, 0.3, 0.3, hide);
  for (const [x, y] of [[0.75, 0.22], [0.75, -0.22], [-0.75, 0.22], [-0.75, -0.22]]) M.add('box', x, y, 0, 0.18, 0.18, 1.3, '#9a7650');
  M.add('box', 0.1, 0.5, 1.35, 1.1, 0.35, 0.65, '#8a5a3a');     // packs
  M.add('box', 0.1, -0.5, 1.35, 1.1, 0.35, 0.65, '#c8b890');
}

function wagon(M) {
  const wood = '#6a4a30';
  M.add('box', 0, 0, 0.9, 4.0, 1.7, 0.55, wood);
  M.add('dome', 0, 0, 1.45, 4.3, 1.9, 1.5, '#e8e2d0');         // the canvas tilt
  for (const x of [-1.4, 1.4]) for (const y of [0.95, -0.8]) M.add('cyl', x, y, 0.7, 1.35, 1.35, 0.15, '#3a2a1e', 0, Math.PI / 2);
  M.beam([2.0, 0, 0.9], [3.6, 0, 0.9], 0.15, wood);
  for (const [x, y] of [[4.6, 0.45], [4.6, -0.45], [6.9, 0.45], [6.9, -0.45]]) {      // two yoke of oxen
    M.add('box', x, y, 0.75, 1.8, 0.65, 0.75, y > 0 ? '#5a4030' : '#7a6048');
    M.add('box', x + 1.05, y, 1.0, 0.45, 0.4, 0.45, '#4a3428');
    for (const [dx, dy] of [[0.6, 0.18], [0.6, -0.18], [-0.6, 0.18], [-0.6, -0.18]]) M.add('box', x + dx, y + dy, 0, 0.15, 0.15, 0.8, '#3a2a20');
  }
}

function locomotive(M) {
  const black = '#1c1c1e';
  M.add('box', 0, 0, 0.9, 12, 2.6, 0.6, '#202022');
  M.add('cyl', -2.4, 0, 2.5, 1.9, 1.9, 8.2, black, 0, 0, Math.PI / 2);
  M.add('box', -4.2, 0, 1.5, 3.0, 2.8, 2.7, '#2b3a2e');         // the cab
  M.add('box', -4.2, 0, 4.2, 3.4, 3.0, 0.2, '#1a1a1a');
  M.add('cyl', 4.8, 0, 3.3, 0.7, 0.7, 1.5, black);              // the funnel
  M.add('cyl', 1.2, 0, 3.3, 0.9, 0.9, 0.5, '#8a6a30');          // the dome, in brass
  M.add('dome', 1.2, 0, 3.8, 0.9, 0.9, 0.35, '#8a6a30');
  for (const x of [-2.6, -0.6, 1.4]) for (const y of [1.3, -1.1]) M.add('cyl', x, y, 0.85, 1.6, 1.6, 0.2, '#7a2a20', 0, Math.PI / 2);
  M.add('box', -9.0, 0, 0.9, 5.2, 2.6, 2.1, black);              // the tender
  M.add('box', -9.0, 0, 3.0, 4.6, 2.2, 0.5, '#111111');
}

function goodsWagon(M, open) {
  M.add('box', 0, 0, 0.6, 7.6, 2.5, 0.35, '#2a2624');
  for (const x of [-2.6, 2.6]) for (const y of [1.15, -1.0]) M.add('cyl', x, y, 0.5, 0.95, 0.95, 0.15, '#1a1a1a', 0, Math.PI / 2);
  if (open) {
    M.add('box', 0, 0, 0.95, 7.4, 2.5, 1.1, '#5a3b28');
    M.add('box', 0, 0, 1.6, 6.8, 2.1, 0.7, '#1e1c1a');            // a load of coal
  } else {
    M.add('box', 0, 0, 0.95, 7.4, 2.6, 2.3, '#6b4a32');
    M.add('gable', 0, 0, 3.25, 7.6, 2.8, 0.45, '#3a3634');
  }
}

/** the vehicle geometries, each merged with its colours */
function vehicleGeometries(year) {
  const mk = (f, ...a) => { const M = new ModelBuilder(); f(M, ...a); return M.build(); };
  return {
    sail: mk(merchantSail), steam: mk(merchantSteam, year), camel: mk(camel), wagon: mk(wagon),
    loco: mk(locomotive), van: mk(goodsWagon, false), open: mk(goodsWagon, true),
  };
}

const LANE_VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
attribute float aS; attribute vec3 aCol;
uniform vec3 uCamPos;
varying float vS, vVis; varying vec3 vCol;
void main() {
  vS = aS; vCol = aCol;
  vVis = dot(uCamPos - position, normalize(position)) > 0.0 ? 1.0 : 0.0;
  gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0);
  #include <logdepthbuf_vertex>
}`;
const LANE_FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
uniform float uTime, uAlpha, uDash;
varying float vS, vVis; varying vec3 vCol;
void main() {
  if (vVis < 0.5) discard;
  float d = fract(vS / uDash - uTime * 0.25);
  float a = uAlpha * (0.35 + 0.65 * smoothstep(0.0, 0.15, d) * smoothstep(0.6, 0.45, d));
  gl_FragColor = vec4(vCol * a, a);
  #include <logdepthbuf_fragment>
}`;

// ---------------------------------------------------------------------------- the layer

export class Convoys {
  constructor(globe) {
    this.globe = globe;
    this.visible = true;
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.routes = [];
    this.time = 0;
    this.offset = { sea: 0, land: 0, rail: 0 };
    this.frozen = false;          // the render tests hold the convoys still
  }

  /** where the first convoy of a kind (sail, steam, camel, wagon, freight) is now, as [lat, lon] */
  find(kind) {
    for (const r of this.routes) for (const L of r.legs) for (const c of L.convoys) {
      if (c.kind !== kind) continue;
      const s = ((c.phase * L.len + this.offset[L.mode]) % L.len + L.len) % L.len;
      const a = this.at(L, s);
      return [a.lat, a.lon];
    }
    return null;
  }

  setVisible(on) { this.visible = on; }
  idle() { return true; }

  setData(routes, world) {
    this.clear();
    this.world = world;
    const Y = this.year = (world && world.meta.year) || 1836;
    this.steamShare = THREE.MathUtils.clamp((Y - 1850) / 40, 0, 1);
    const prov = new Map((world ? world.provinces : []).map(p => [p.id, p]));
    const aridAt = (lat, lon) => {
      const p = prov.get(provinceAt(lat, lon, true));
      const t = p && p.terrain ? String(p.terrain) : '';
      if (t) return /desert|steppe|dry|arid|badland|dune/i.test(t);
      return (lat > 12 && lat < 46 && lon > -18 && lon < 75) || (lat > 36 && lat < 50 && lon > 75 && lon < 120);
    };
    let seed = 11;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (const r of routes) {
      const route = { from: r.from, to: r.to, value: r.value, sphere: r.sphere, goods: r.goods, kind: r.kind, legs: [] };
      for (const leg of r.legs || []) {
        if (!leg.path || leg.path.length < 2) continue;
        const mode = leg.mode === 'sea' ? 'sea' : leg.mode === 'rail' ? 'rail' : 'land';
        const pts = leg.path.map(([la, lo]) => dirOf(la, lo));
        const cum = [0];
        for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i - 1].angleTo(pts[i]) * R_M);
        const len = cum[cum.length - 1];
        if (len < 2000) continue;
        const L = { mode, ll: leg.path, pts, cum, len, convoys: [] };
        // more convoys on the richer flows
        const per = SPACING_KM[mode] * 1000 / THREE.MathUtils.clamp(Math.sqrt(r.value / 400), 0.6, 2.2);
        const n = Math.max(1, Math.round(len / per));
        for (let i = 0; i < n; i++) {
          const phase = (i + rnd() * 0.6) / n;
          let kind;
          if (mode === 'sea') kind = rnd() < this.steamShare ? 'steam' : 'sail';
          else if (mode === 'rail') kind = 'freight';
          else {
            const at = this.at(L, phase * len);
            kind = aridAt(at.lat, at.lon) ? 'camel' : 'wagon';
          }
          const size = mode === 'sea' ? 1 + Math.floor(rnd() * 3) + (r.value > 2000 ? 1 : 0)
            : mode === 'land' ? (kind === 'camel' ? 8 + Math.floor(rnd() * 8) : 4 + Math.floor(rnd() * 4)) : 10 + Math.floor(rnd() * 10);
          L.convoys.push({ phase, kind, size, route });
        }
        route.legs.push(L);
      }
      if (route.legs.length) this.routes.push(route);
    }
    this.buildMeshes();
    this.buildLanes();
  }

  clear() {
    for (const c of [...this.group.children]) {
      this.group.remove(c);
      if (c.isInstancedMesh) c.dispose();
      else if (c.geometry) c.geometry.dispose();
      for (const k of c.children || []) if (k.isInstancedMesh) k.dispose();
    }
    this.routes = [];
    this.meshes = null;
  }

  buildMeshes() {
    if (this.geoms) for (const g of Object.values(this.geoms)) g.dispose();
    this.geoms = vehicleGeometries(this.year);
    if (!this.mat) this.mat = pbrBuildingMaterial(this.globe, { vertexColors: true, glow: 0, roughness: 0.75 });
    const caps = { sail: 0, steam: 0, camel: 0, wagon: 0, loco: 0, van: 0, open: 0 };
    for (const r of this.routes) for (const L of r.legs) for (const c of L.convoys) {
      if (c.kind === 'freight') { caps.loco++; caps.van += c.size; caps.open += c.size; }
      else caps[c.kind] += c.size;
    }
    this.vehicles = new THREE.Group();
    this.group.add(this.vehicles);
    this.water = new WhiteWater(this.globe, caps.sail + caps.steam);
    this.vehicles.add(this.water.wakes, this.water.rings);
    this.meshes = {};
    for (const [k, n] of Object.entries(caps)) {
      const m = new THREE.InstancedMesh(this.geoms[k], this.mat, Math.max(1, Math.min(n, 6000)));
      m.count = 0;
      m.frustumCulled = false;
      m.castShadow = true;
      this.vehicles.add(m);
      this.meshes[k] = m;
    }
  }

  buildLanes() {
    const pos = [], s = [], col = [], idx = [];
    const c = new THREE.Color();
    for (const r of this.routes) {
      const n = this.world && this.world.nations[r.from];
      const rgb = n && n.colour;
      if (Array.isArray(rgb)) c.setRGB(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, THREE.SRGBColorSpace); else c.set('#e8d8a0');
      c.lerp(new THREE.Color(1, 0.95, 0.8), 0.2);
      let acc = 0;
      for (const L of r.legs) {
        const base = pos.length / 3;
        L.pts.forEach((p, i) => {
          const lift = L.mode === 'sea' ? 400 : 4000;
          const v = p.clone().multiplyScalar(1 + lift * M2R);
          pos.push(v.x, v.y, v.z);
          s.push((acc + L.cum[i]) / 1000);
          col.push(c.r, c.g, c.b);
          if (i > 0) idx.push(base + i - 1, base + i);
        });
        acc += L.len;
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('aS', new THREE.Float32BufferAttribute(s, 1));
    g.setAttribute('aCol', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    this.laneUniforms = { uCamPos: this.globe.shared.uCamPos, uTime: { value: 0 }, uAlpha: { value: 0.5 }, uDash: { value: 120 } };
    const m = new THREE.ShaderMaterial({ vertexShader: LANE_VERT, fragmentShader: LANE_FRAG, uniforms: this.laneUniforms,
      transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending });
    this.lanes = new THREE.LineSegments(g, m);
    this.lanes.frustumCulled = false;
    this.lanes.renderOrder = 5;
    this.group.add(this.lanes);
  }

  /** the place a distance s (metres) along a leg: the unit vector there, the way ahead, lat and lon */
  at(L, s) {
    const { pts, cum } = L;
    s = Math.max(0, Math.min(L.len, s));
    let lo = 0, hi = cum.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; }
    const f = (s - cum[lo]) / Math.max(1e-6, cum[hi] - cum[lo]);
    const v = pts[lo].clone().lerp(pts[hi], f).normalize();
    const fwd = pts[hi].clone().sub(pts[lo]);
    const [lat, lon] = latLonOf(v);
    return { v, fwd, lat, lon };
  }

  update(controls, dt) {
    dt = dt || 0;
    this.time += dt;
    if (!this.meshes) return;
    const g = this.globe, alt = controls.alt;
    this.group.visible = this.visible;
    // the lanes, from high up
    const laneA = THREE.MathUtils.smoothstep(alt, 0.02, 0.09) * (alt > 1.2 ? 0.2 : 0.38);
    this.lanes.visible = this.visible && laneA > 0.01;
    this.laneUniforms.uAlpha.value = laneA;
    this.laneUniforms.uTime.value = this.time;
    this.laneUniforms.uDash.value = THREE.MathUtils.clamp(alt * R_M / 1000 * 0.12, 20, 600);
    const show = this.visible && alt < SHOW_ALT;
    this.vehicles.visible = show;
    this.screen = [];
    if (!show) return;
    // drawn larger from higher up, so that a convoy keeps a size on the screen
    const S = THREE.MathUtils.clamp(alt * R_M / 1500, 1, 120);
    // from high up a convoy is drawn with fewer of its ships, beasts or wagons, so that it keeps a sensible length
    const shown = n => Math.max(1, Math.min(n, Math.round(n / (1 + S / 10))));
    const pace = 1 + 2 * (S - 1);
    if (!this.frozen) for (const k of Object.keys(this.offset)) this.offset[k] += dt * pace * SPEED[k];
    const target = controls.target.clone().normalize();
    const reach = Math.max(0.01, alt * 2.6);
    const cam = g.camera.position;
    // instance positions are kept relative to an origin under the view, for precision
    const origin = target.clone().multiplyScalar(g.groundAt(...latLonOf(target)));
    this.vehicles.position.copy(origin);
    this.vehicles.updateMatrixWorld();
    const count = {};
    for (const k of Object.keys(this.meshes)) count[k] = 0;
    const m4 = new THREE.Matrix4(), side = new THREE.Vector3(), fw = new THREE.Vector3(), up = new THREE.Vector3(), tmp = new THREE.Vector3();
    const put = (kind, pos, f, u, scale) => {
      const mesh = this.meshes[kind];
      if (count[kind] >= mesh.instanceMatrix.count) return;
      side.crossVectors(u, f).normalize();
      m4.makeBasis(fw.copy(f).multiplyScalar(scale * M2R), side.multiplyScalar(scale * M2R), tmp.copy(u).multiplyScalar(scale * M2R));
      m4.setPosition(pos.x - origin.x, pos.y - origin.y, pos.z - origin.z);
      mesh.setMatrixAt(count[kind]++, m4);
    };
    this.water.begin(this.time);
    const rel = new THREE.Vector3(), rf = new THREE.Vector3(), ru = new THREE.Vector3(), rs = new THREE.Vector3();
    /** a ship in the water: rolling and pitching a little on the swell, its white water about it */
    const ship = (kind, pos, f, u, scale, seed) => {
      const t = this.time;
      const roll = 0.035 * Math.sin(t * 0.9 + seed * 7.1), pitch = 0.018 * Math.sin(t * 0.63 + seed * 3.3);
      rs.crossVectors(u, f).normalize();
      ru.copy(u).addScaledVector(rs, roll).addScaledVector(f, -pitch).normalize();
      rf.copy(f).addScaledVector(u, pitch).normalize();
      put(kind, pos, rf, ru, scale);
      const [L, B] = SHIP_SIZE[kind];
      this.water.add(rel.copy(pos).sub(origin), f, u, L, B, scale, kind === 'steam' ? 0.9 : 0.75, seed);
    };
    /** whether a ship of this kind lies wholly on the water, bow, stern and both sides */
    const afloat = (kind, pos, f, u, scale) => {
      const [L, B] = SHIP_SIZE[kind];
      rs.crossVectors(u, f).normalize();
      for (const [a, b] of [[0.5, 0], [-0.5, 0], [0, 0.6], [0, -0.6], [0.25, 0.5], [-0.25, -0.5]]) {
        tmp.copy(pos).addScaledVector(f, a * L * scale * M2R).addScaledVector(rs, b * B * scale * M2R);
        const [la, lo] = latLonOf(tmp);
        if (g.isLand(la, lo)) return false;
      }
      return true;
    };
    /** the ground frame at distance s along a leg: position (on land on the ground, at sea on the water), forward, up */
    const placeAt = (L, s, sea) => {
      const a = this.at(L, s);
      up.copy(a.v);
      const f = a.fwd.addScaledVector(up, -a.fwd.dot(up));
      if (f.lengthSq() < 1e-24) f.copy(frame(a.lat, a.lon).east);
      f.normalize();
      // at sea the ship floats at its waterline (its model's z = 0) on the water's surface
      // (the water as drawn: over the flats of an estuary a few metres above the sea's level)
      const r = sea ? g.groundAt(a.lat, a.lon) : g.groundAt(a.lat, a.lon) + 0.05 * M2R;
      return { pos: a.v.clone().multiplyScalar(r), f: f.clone(), u: up.clone(), a };
    };
    for (const r of this.routes) for (const L of r.legs) {
      // skip legs nowhere near the view
      const span = reach + L.len * M2R;
      if (L.pts[0].angleTo(target) > span && L.pts[L.pts.length - 1].angleTo(target) > span) continue;
      const travel = this.offset[L.mode];
      for (const c of L.convoys) {
        const s = ((c.phase * L.len + travel) % L.len + L.len) % L.len;
        const lead = this.at(L, s);
        if (lead.v.angleTo(target) > reach) continue;
        if (tmp.copy(cam).sub(lead.v).dot(lead.v) < 0) continue;            // beyond the horizon
        if (L.mode === 'sea') {
          // a convoy: its ships in two columns astern of the leader; none over land near the ports
          const L0 = c.kind === 'steam' ? 85 : 48;
          const nShips = S > 30 ? Math.min(c.size, 2) : c.size;
          for (let k = 0; k < nShips; k++) {
            const back = k === 0 ? 0 : Math.ceil(k / 2) * L0 * 1.9;
            const lateral = k === 0 ? 0 : (k % 2 ? 1 : -1) * L0 * 0.9;
            const q = placeAt(L, s - back * S, true);
            if (k === 0) this.screen.push([c, q.pos.clone()]);
            q.pos.addScaledVector(new THREE.Vector3().crossVectors(q.u, q.f).normalize(), lateral * S * M2R);
            // never a ship on land: near the coasts a ship that would touch it is left out
            if (!afloat(c.kind, q.pos, q.f, q.u, S)) continue;
            ship(c.kind, q.pos, q.f, q.u, S, (c.phase * 977 + k * 13.7) % 1);
          }
        } else if (L.mode === 'land') {
          const gap = c.kind === 'camel' ? 3.4 : 10;
          const nBeasts = shown(c.size);
          for (let k = 0; k < nBeasts; k++) {
            const q = placeAt(L, s - k * gap * S, false);
            put(c.kind, q.pos, q.f, q.u, S);
            if (k === 0) this.screen.push([c, q.pos]);
          }
        } else {
          // a freight train: the engine, then its wagons
          const q0 = placeAt(L, s, false);
          put('loco', q0.pos, q0.f, q0.u, S);
          this.screen.push([c, q0.pos]);
          const nWagons = shown(c.size);
          for (let k = 0; k < nWagons; k++) {
            const q = placeAt(L, s - (12 + k * 8) * S, false);
            put(k % 3 === 1 ? 'van' : 'open', q.pos, q.f, q.u, S);
          }
        }
      }
    }
    for (const [k, m] of Object.entries(this.meshes)) { m.count = count[k]; m.instanceMatrix.needsUpdate = true; }
    this.water.end();
  }

  /** the trade flow under a screen point: a convoy close up, a lane from high up */
  pick(x, y) {
    if (!this.visible || !this.routes.length) return null;
    const cam = this.globe.camera, w = window.innerWidth, h = window.innerHeight;
    const v = new THREE.Vector3();
    let best = null, bestD = 18;
    for (const [c, pos] of this.screen || []) {
      v.copy(pos).project(cam);
      if (v.z > 1) continue;
      const d = Math.hypot((v.x + 1) / 2 * w - x, (1 - v.y) / 2 * h - y);
      if (d < bestD) { bestD = d; best = c.route; }
    }
    if (!best && this.lanes && this.lanes.visible) {
      bestD = 7;
      for (const r of this.routes) for (const L of r.legs) for (const q of L.pts) {
        if (v.copy(cam.position).sub(q).dot(q) < 0) continue;
        v.copy(q).project(cam);
        if (v.z > 1) continue;
        const d = Math.hypot((v.x + 1) / 2 * w - x, (1 - v.y) / 2 * h - y);
        if (d < bestD) { bestD = d; best = r; }
      }
    }
    if (!best) return null;
    const how = { sea: 'By sea', land: 'Overland by caravan', rail: 'By rail' }[best.kind] || best.kind;
    return { from: best.from, to: best.to, value: best.value, sphere: best.sphere, goods: best.goods, kind: how };
  }
}
