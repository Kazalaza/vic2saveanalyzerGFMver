// The POPs' migration over the next month, as the analyzer projects it from the game's own rules and
// scripts: each flow an arc from the province people leave to the province they settle in, as wide as
// the people moving and coloured by its kind (within the nation, to its colonies, abroad), with motes
// running along it towards where they go. Hovering an arc names the POPs that make it up; with a
// province selected, its own flows stand out and the rest fade.
import * as THREE from 'three';
import { dirOf, M2R, EXAG } from './earth/geo.js';

export const KIND_COLOUR = { internal: 0xf0b44c, colonial: 0x86d06c, external: 0x5cc0f0 };
const SEG = 40;

const VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec3 aPrev; attribute vec3 aNext;
attribute float aSide; attribute float aT; attribute float aWidth; attribute vec3 aColour;
attribute float aMotes; attribute float aSeed; attribute float aFlow; attribute vec2 aEnds; attribute float aWeight;
uniform float uPixel; uniform float uMinN;
varying float vT; varying vec3 vColour; varying float vMotes; varying float vSeed; varying float vSide;
varying float vFlow; varying vec2 vEnds; varying float vShow;
void main() {
  vT = aT; vColour = aColour; vMotes = aMotes; vSeed = aSeed; vSide = aSide; vFlow = aFlow; vEnds = aEnds;
  // from far out, only the larger moves within nations (all moves abroad and to colonies stay)
  vShow = smoothstep(uMinN * 0.6, uMinN, aWeight);
  // a ribbon turned to the camera: offset across the arc, square to it and to the line of sight,
  // by its width in pixels at the distance it lies
  vec3 along = aNext - aPrev;
  vec3 toCam = cameraPosition - position;
  vec3 across = cross(along, toCam);
  float l = length(across);
  across = l > 1e-12 ? across / l : vec3(0.0, 1.0, 0.0);
  float px = length(toCam) * uPixel;
  vec3 pos = position + across * aSide * aWidth * 0.5 * px;
  gl_Position = projectionMatrix * viewMatrix * vec4(pos, 1.0);
  #include <logdepthbuf_vertex>
}`;

const FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
uniform float uTime; uniform float uOpacity; uniform float uHot; uniform float uSel;
varying float vT; varying vec3 vColour; varying float vMotes; varying float vSeed; varying float vSide;
varying float vFlow; varying vec2 vEnds; varying float vShow;
void main() {
  float edge = 1.0 - smoothstep(0.55, 1.0, abs(vSide));
  // motes running from the start to the end: a bright head with a fading tail
  float ph = fract(vT * vMotes - uTime * 0.35 + vSeed);
  float mote = pow(ph, 7.0);
  float ends = smoothstep(0.0, 0.03, vT) * smoothstep(1.0, 0.97, vT);
  float a = (0.30 + 0.85 * mote) * edge * ends;
  vec3 col = mix(vColour * 0.85, vec3(1.0, 0.98, 0.9), mote * 0.55);
  float hot = abs(vFlow - uHot) < 0.5 ? 1.0 : 0.0;
  bool mine = uSel < 0.0 || abs(vEnds.x - uSel) < 0.5 || abs(vEnds.y - uSel) < 0.5;
  a *= mine ? 1.0 : 0.1;
  // a province's own flows always show when it is selected
  a *= uSel >= 0.0 && mine ? 1.0 : vShow;
  a = mix(a, min(1.0, a * 1.8 + 0.25 * edge * ends), hot);
  a *= uOpacity;
  if (a < 0.004) discard;
  gl_FragColor = vec4(col, a);
  #include <logdepthbuf_fragment>
}`;

export class MigrationLayer {
  constructor(globe) {
    this.globe = globe;
    this.visible = false;
    this.data = null;
    this.loading = null;
    this.mesh = null;
    this.flows = [];
    this.time = 0;
    this.hot = -1;
    this.selected = -1;
    this.revision = -1;
    this.onLoad = null;
  }

  setWorld(world, prov, revision) {
    this.world = world;
    this.prov = prov;
    if (revision !== this.revision) {
      this.revision = revision;
      this.data = null;
      this.loading = null;
      this.clear();
    }
    if (this.visible) this.load();
  }

  setVisible(on) {
    this.visible = on;
    if (on) this.load();
    if (this.mesh) this.mesh.visible = on;
  }

  /** the projection, fetched once per save (the analyzer works it out on first asking) */
  load() {
    if (this.data || this.loading || !this.world) return this.loading;
    this.loading = fetch('api/migration?revision=' + this.revision).then(r => {
      if (!r.ok) throw new Error('migration ' + r.status);
      return r.json();
    }).then(d => {
      this.data = d;
      this.build();
      if (this.onLoad) this.onLoad(d);
      return d;
    }).catch(e => { console.warn('migration', e); this.loading = null; });
    return this.loading;
  }

  clear() {
    if (this.mesh) {
      this.globe.scene.remove(this.mesh);
      this.mesh.geometry.dispose();
      this.mesh.material.dispose();
      this.mesh = null;
    }
    this.flows = [];
  }

  /** the province's totals: [leaving within, to colonies, abroad, arriving within, from the motherland, from abroad] */
  totalsOf(id) {
    return this.data && this.data.provinces ? this.data.provinces[id] || null : null;
  }

  build() {
    this.clear();
    if (!this.data) return;
    const flows = [];
    for (const f of this.data.flows) {
      const a = this.prov.get(f.from), b = this.prov.get(f.to);
      const la = a && (a.rc || a.rcen), lb = b && (b.rc || b.rcen);
      if (!la || !lb) continue;
      flows.push({ ...f, la, lb });
    }
    const n = flows.length;
    if (!n) return;
    const verts = n * (SEG + 1) * 2;
    const pos = new Float32Array(verts * 3), prev = new Float32Array(verts * 3), next = new Float32Array(verts * 3);
    const side = new Float32Array(verts), tt = new Float32Array(verts), width = new Float32Array(verts);
    const colour = new Float32Array(verts * 3), motes = new Float32Array(verts), seed = new Float32Array(verts);
    const flowIx = new Float32Array(verts), ends = new Float32Array(verts * 2), weight = new Float32Array(verts);
    const index = new Uint32Array(n * SEG * 6);
    const A = new THREE.Vector3(), B = new THREE.Vector3(), P = new THREE.Vector3(), axis = new THREE.Vector3();
    const col = new THREE.Color();
    const g = this.globe;
    let v = 0, ix = 0;
    flows.forEach((f, k) => {
      dirOf(f.la[0], f.la[1], A);
      dirOf(f.lb[0], f.lb[1], B);
      const ang = Math.max(1e-5, A.angleTo(B));
      axis.crossVectors(A, B);
      if (axis.lengthSq() < 1e-14) axis.set(0, 1, 0);
      axis.normalize();
      // the arc's rise: a fifth of its span, at least 25 km and at most 1100 km, above the higher end;
      // and never lower than the relief along the way (with a margin for peaks the coarse elevation smooths)
      const rise = THREE.MathUtils.clamp(0.2 * ang, 25000 * M2R, 1100000 * M2R);
      const hA = g.heightAt(f.la[0], f.la[1]), hB = g.heightAt(f.lb[0], f.lb[1]);
      const pts = [];
      for (let i = 0; i <= SEG; i++) {
        const t = i / SEG;
        P.copy(A).applyAxisAngle(axis, ang * t);
        const lat = Math.asin(THREE.MathUtils.clamp(P.y, -1, 1)) * 180 / Math.PI, lon = Math.atan2(P.x, P.z) * 180 / Math.PI;
        const ground = g.heightAt(lat, lon) * 1.35 + 1800;
        const base = (hA + (hB - hA) * t) * EXAG * M2R + 600 * M2R;
        const r = 1 + Math.max(base + rise * Math.sin(Math.PI * t), (i === 0 || i === SEG ? 0 : ground * EXAG * M2R));
        pts.push(P.clone().multiplyScalar(r));
      }
      f.pts = pts;
      f.index = k;
      col.setHex(KIND_COLOUR[f.kind] || 0xffffff);
      const w = THREE.MathUtils.clamp(1.2 + 1.6 * Math.log10(Math.max(1, f.n / 8)), 1.2, 9);
      f.width = w;
      const count = THREE.MathUtils.clamp(Math.round(ang * 90), 2, 36);
      const s = (k * 0.618034) % 1;
      const base0 = v;
      for (let i = 0; i <= SEG; i++) {
        const p = pts[i], pp = pts[Math.max(0, i - 1)], pn = pts[Math.min(SEG, i + 1)];
        for (const sd of [-1, 1]) {
          pos.set([p.x, p.y, p.z], v * 3);
          prev.set([pp.x, pp.y, pp.z], v * 3);
          next.set([pn.x, pn.y, pn.z], v * 3);
          side[v] = sd; tt[v] = i / SEG; width[v] = w;
          colour.set([col.r, col.g, col.b], v * 3);
          motes[v] = count; seed[v] = s; flowIx[v] = k;
          ends[v * 2] = f.from; ends[v * 2 + 1] = f.to;
          weight[v] = f.kind === 'internal' ? f.n : 1e6;
          v++;
        }
      }
      for (let i = 0; i < SEG; i++) {
        const a0 = base0 + i * 2, b0 = a0 + 2;
        index.set([a0, a0 + 1, b0, b0, a0 + 1, b0 + 1], ix);
        ix += 6;
      }
    });
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('aPrev', new THREE.BufferAttribute(prev, 3));
    geo.setAttribute('aNext', new THREE.BufferAttribute(next, 3));
    geo.setAttribute('aSide', new THREE.BufferAttribute(side, 1));
    geo.setAttribute('aT', new THREE.BufferAttribute(tt, 1));
    geo.setAttribute('aWidth', new THREE.BufferAttribute(width, 1));
    geo.setAttribute('aColour', new THREE.BufferAttribute(colour, 3));
    geo.setAttribute('aMotes', new THREE.BufferAttribute(motes, 1));
    geo.setAttribute('aSeed', new THREE.BufferAttribute(seed, 1));
    geo.setAttribute('aFlow', new THREE.BufferAttribute(flowIx, 1));
    geo.setAttribute('aEnds', new THREE.BufferAttribute(ends, 2));
    geo.setAttribute('aWeight', new THREE.BufferAttribute(weight, 1));
    geo.setIndex(new THREE.BufferAttribute(index, 1));
    geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1.3);
    const mat = new THREE.ShaderMaterial({
      // (a ribbon turned to the screen: its triangles may face either way)
      vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      uniforms: {
        uPixel: { value: 0.001 }, uMinN: { value: 0 },
        uTime: { value: 0 }, uOpacity: { value: 1 }, uHot: { value: -1 }, uSel: { value: -1 },
      },
    });
    this.mesh = new THREE.Mesh(geo, mat);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 6;
    this.mesh.visible = this.visible;
    this.globe.scene.add(this.mesh);
    this.flows = flows;
  }

  update(controls, dt) {
    if (!this.mesh || !this.visible) return;
    this.time += dt;
    const u = this.mesh.material.uniforms;
    const el = this.globe.renderer.domElement, cam = this.globe.camera;
    // the size of a pixel at unit distance, in world units
    u.uPixel.value = 2 * Math.tan(cam.fov * Math.PI / 360) / Math.max(1, el.clientHeight || 1);
    u.uTime.value = this.time;
    u.uHot.value = this.hot;
    u.uSel.value = this.selected;
    // overhead, close to the ground, the arcs give way to the land
    u.uOpacity.value = THREE.MathUtils.smoothstep(controls.alt, 0.0012, 0.006);
    // the smaller moves within nations appear as the camera comes closer
    u.uMinN.value = THREE.MathUtils.clamp((controls.alt - 0.25) * 110, 0, 160);
  }

  /** the flow under the cursor, if any */
  pick(x, y) {
    if (!this.mesh || !this.visible || this.mesh.material.uniforms.uOpacity.value < 0.2) { this.hot = -1; return null; }
    const cam = this.globe.camera, el = this.globe.renderer.domElement;
    const rect = el.getBoundingClientRect();
    const m = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).elements;
    const cp = cam.position;
    let best = null, bestD = 1e9;
    const W = rect.width, H = rect.height, px = x - rect.left, py = y - rect.top;
    const minN = this.mesh.material.uniforms.uMinN.value * 0.8;
    for (const f of this.flows) {
      if (this.selected >= 0 && f.from !== this.selected && f.to !== this.selected) continue;
      if (this.selected < 0 && f.kind === 'internal' && f.n < minN) continue;
      let lx = null, ly = null;
      for (let i = 0; i <= SEG; i += 2) {
        const p = f.pts[i];
        // hidden behind the Earth: the line of sight meets the sphere before the point
        const dx = p.x - cp.x, dy = p.y - cp.y, dz = p.z - cp.z;
        const a = dx * dx + dy * dy + dz * dz, b = 2 * (cp.x * dx + cp.y * dy + cp.z * dz), c = cp.x * cp.x + cp.y * cp.y + cp.z * cp.z - 1;
        const disc = b * b - 4 * a * c;
        if (disc > 0) { const t = (-b - Math.sqrt(disc)) / (2 * a); if (t > 0 && t < 0.999) { lx = null; continue; } }
        const w = m[3] * p.x + m[7] * p.y + m[11] * p.z + m[15];
        if (w <= 0) { lx = null; continue; }
        const sx = ((m[0] * p.x + m[4] * p.y + m[8] * p.z + m[12]) / w * 0.5 + 0.5) * W;
        const sy = (0.5 - (m[1] * p.x + m[5] * p.y + m[9] * p.z + m[13]) / w * 0.5) * H;
        if (lx != null) {
          const dx = sx - lx, dy = sy - ly, L2 = dx * dx + dy * dy;
          const t = L2 > 0 ? Math.max(0, Math.min(1, ((px - lx) * dx + (py - ly) * dy) / L2)) : 0;
          const d = Math.hypot(px - lx - dx * t, py - ly - dy * t) - f.width / 2;
          if (d < bestD) { bestD = d; best = f; }
        }
        lx = sx; ly = sy;
      }
    }
    if (!best || bestD > 5) { this.hot = -1; return null; }
    this.hot = best.index;
    return best;
  }

  idle() { return !this.visible || !!this.data; }
}
