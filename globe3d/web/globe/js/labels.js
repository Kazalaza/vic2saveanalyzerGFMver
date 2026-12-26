// Names on the map. Each nation's name is lettered along its own land, as on a printed map, on the
// line the analyzer fitted inside the territory (at any angle, upright to vertical, gently bent to
// follow the land), the letters spaced out along it, each standing square to the line and no taller
// than the land is wide, so that no name ever spills over a coast or a border. They fade in as a
// territory grows large enough on screen to hold them, and out again when the camera is so close
// that they would sprawl. Names of places appear close to the ground.
import * as THREE from 'three';
import { dirOf, frame, latLonOf } from './earth/geo.js';

const ATLAS = 2048, FONT_PX = 64, PAD = 10;

const VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
varying vec2 vUv;
varying float vHidden;
uniform vec3 uCamPos;
void main() {
  vUv = uv;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  // hidden behind the curve of the Earth
  vHidden = dot(uCamPos - wp.xyz, normalize(wp.xyz)) < 0.0 ? 1.0 : 0.0;
  gl_Position = projectionMatrix * viewMatrix * wp;
  #include <logdepthbuf_vertex>
}`;
const FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
uniform sampler2D tAtlas;
uniform float uOpacity, uNight;
varying vec2 vUv;
varying float vHidden;
void main() {
  if (vHidden > 0.5) discard;
  vec2 t = texture2D(tAtlas, vUv).rg;
  vec3 ink = mix(vec3(0.10, 0.06, 0.03), vec3(0.96, 0.91, 0.80), uNight);
  vec3 halo = mix(vec3(0.97, 0.93, 0.84), vec3(0.03, 0.03, 0.05), uNight);
  float a = max(t.r, t.g * 0.5);
  if (a * uOpacity < 0.01) discard;
  vec3 c = mix(halo, ink, clamp(t.r * 1.6, 0.0, 1.0));
  gl_FragColor = vec4(c, a * uOpacity);
  #include <logdepthbuf_fragment>
  #include <colorspace_fragment>
}`;

export class Labels {
  constructor(globe, root) {
    this.globe = globe;
    this.root = root;
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.nations = [];
    this.places = [];
    this.pool = [];
    this.showNations = true;
    this.showProvinces = true;
    this.atlas = null;
  }

  async setWorld(world) {
    const token = (this.token = (this.token || 0) + 1);
    try { await document.fonts.load(FONT_PX + 'px "Fell SC"'); } catch (e) { /* the fallback serif will do */ }
    if (token !== this.token) return;
    for (const n of this.nations) if (n.mesh) { this.group.remove(n.mesh); n.mesh.geometry.dispose(); n.mesh.material.dispose(); }
    if (this.atlas) this.atlas.tex.dispose();
    this.nations = [];
    const fitted = world.labels || [];
    const text = l => (world.nations[l.tag] ? world.nations[l.tag].name : l.name || l.tag).replace(/^The /, '').toUpperCase();
    this.atlas = this.glyphs(new Set(fitted.flatMap(l => [...text(l)])));
    for (const l of fitted) {
      const lab = this.letter(l, text(l));
      if (lab) this.nations.push(lab);
    }
    this.nations.sort((a, b) => b.lenRad - a.lenRad);
    // places: the towns of every province
    this.places = world.provinces.filter(p => !p.sea && p.pop && p.rc && !p.offshore)
      .map(p => ({ id: p.id, name: p.name, v: dirOf(p.rc[0], p.rc[1]), lat: p.rc[0], lon: p.rc[1], pop: p.pop, main: true }))
      .sort((a, b) => b.pop - a.pop);
    this.near = null;
  }

  /** every letter the names use, drawn once into an atlas: ink in red, its halo in green */
  glyphs(chars) {
    const canvas = document.createElement('canvas');
    canvas.width = ATLAS; canvas.height = ATLAS;
    const g = canvas.getContext('2d', { willReadFrequently: true });
    g.font = FONT_PX + 'px "Fell SC", "Old Standard", serif';
    g.textBaseline = 'middle';
    g.lineJoin = 'round';
    const cellH = Math.round(FONT_PX * 1.25) + PAD * 2;
    const map = new Map();
    let x = 0, y = 0;
    for (const ch of chars) {
      if (ch === ' ') { map.set(ch, { adv: g.measureText(' ').width, w: 0 }); continue; }
      const adv = g.measureText(ch).width;
      const w = Math.ceil(adv) + PAD * 2;
      if (x + w > ATLAS) { x = 0; y += cellH; }
      if (y + cellH > ATLAS) break;
      g.strokeStyle = 'rgb(0,255,0)';
      g.lineWidth = 10;
      g.strokeText(ch, x + PAD, y + cellH / 2);
      g.fillStyle = 'rgb(255,0,0)';
      g.fillText(ch, x + PAD, y + cellH / 2);
      map.set(ch, { adv, w, rect: [x / ATLAS, y / ATLAS, w / ATLAS, cellH / ATLAS] });
      x += w + 2;
    }
    const d = g.getImageData(0, 0, ATLAS, ATLAS).data, rg = new Uint8Array(ATLAS * ATLAS * 2);
    for (let i = 0; i < ATLAS * ATLAS; i++) { rg[i * 2] = d[i * 4]; rg[i * 2 + 1] = d[i * 4 + 1]; }
    const tex = new THREE.DataTexture(rg, ATLAS, ATLAS, THREE.RGFormat);
    tex.flipY = false;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.generateMipmaps = true;
    tex.anisotropy = this.globe.maxAniso;
    tex.needsUpdate = true;
    return { tex, map, cellH };
  }

  /**
   * Lays a name's letters along its fitted line (or its two lines, one above the other, for a name the
   * analyzer set in two), spaced to fill it, each square to the line.
   */
  letter(l, text) {
    const words = text.split(' ');
    const lines = l.path2 && l.split > 0 ? [[l.path, words.slice(0, l.split).join(' ')], [l.path2, words.slice(l.split).join(' ')]] : [[l.path, text]];
    const A = this.atlas;
    const advOf = ch => (A.map.get(ch) || { adv: FONT_PX * 0.6 }).adv / FONT_PX;
    const pos = [], uvs = [], idx = [], samples = [];
    let H0 = l.height * Math.PI / 180;                 // the letters' size (the font's em) in radians
    // one size for both lines: the smaller that either needs
    const geo = lines.map(([path, t]) => {
      const pts = path.map(([a, b]) => dirOf(a, b));
      const cum = [0];
      for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i - 1].angleTo(pts[i]));
      const natural = [...t].reduce((s, ch) => s + advOf(ch), 0);
      return { pts, cum, len: cum[cum.length - 1], t, natural };
    });
    for (const g of geo) if (g.len < H0 * g.natural) H0 = g.len / g.natural;
    const H = H0;
    let lenMax = 0, centre = new THREE.Vector3();
    const v = new THREE.Vector3();
    const R = 1.0004;
    for (const g of geo) {
      const { pts, cum, len, t, natural } = g;
      if (pts.length < 2) continue;
      lenMax = Math.max(lenMax, len);
      // the letters fill the line: spaced out evenly (a little), or made smaller to fit
      let gap = t.length > 1 ? (len / H - natural) / (t.length - 1) : 0;
      gap = Math.max(0, Math.min(gap, 0.6));
      const total = (natural + gap * (t.length - 1)) * H;
      let s = (len - total) / 2;
      const s0 = s;
      const at = d => {
        d = Math.max(0, Math.min(len, d));
        let i = 1;
        while (i < cum.length - 1 && cum[i] < d) i++;
        const f = (d - cum[i - 1]) / Math.max(1e-12, cum[i] - cum[i - 1]);
        const p = pts[i - 1].clone().lerp(pts[i], f).normalize();
        const tng = pts[i].clone().sub(pts[i - 1]);
        tng.addScaledVector(p, -tng.dot(p)).normalize();
        return [p, tng];
      };
      for (const ch of t) {
        const gl = A.map.get(ch);
        const adv = advOf(ch) * H;
        if (gl && gl.rect) {
          const [p, tng] = at(s + adv / 2);
          const nrm = new THREE.Vector3().crossVectors(p, tng).normalize();     // across the line, toward the letter's top
          const w = gl.w / FONT_PX * H, h = A.cellH / FONT_PX * H;
          const base = pos.length / 3;
          for (const [du, dv, u, vv] of [[-0.5, 0.5, 0, 0], [0.5, 0.5, 1, 0], [-0.5, -0.5, 0, 1], [0.5, -0.5, 1, 1]]) {
            v.copy(p).addScaledVector(tng, du * w).addScaledVector(nrm, dv * h).normalize().multiplyScalar(R);
            pos.push(v.x, v.y, v.z);
            uvs.push(gl.rect[0] + u * gl.rect[2], gl.rect[1] + vv * gl.rect[3]);
          }
          idx.push(base, base + 2, base + 1, base + 1, base + 2, base + 3);
        }
        s += adv + gap * H;
      }
      centre.add(at(len / 2)[0]);
      for (let i = 0; i <= 6; i++) samples.push(at(s0 + total * i / 6)[0].clone().multiplyScalar(R));
    }
    if (!idx.length) return null;
    centre.normalize();
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    g.setIndex(idx);
    g.computeBoundingSphere();
    const m = new THREE.ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
      uniforms: { tAtlas: { value: A.tex }, uOpacity: { value: 0 }, uNight: { value: 0 }, uCamPos: this.globe.shared.uCamPos },
    });
    const mesh = new THREE.Mesh(g, m);
    mesh.renderOrder = 20;
    mesh.frustumCulled = false;
    mesh.visible = false;
    this.group.add(mesh);
    const [la, lo] = latLonOf(centre);
    return { tag: l.tag, name: text, main: l.main, centre, extent: lenMax / 2 + H, lenRad: lenMax, heightRad: H, mesh, opacity: 0, la, lo, samples };
  }

  /** a town settled elsewhere on the land than the map had it: its name goes with it */
  movePlace(id, lat, lon) {
    for (const p of this.places) if (p.id == id) { p.lat = lat; p.lon = lon; p.v = dirOf(lat, lon); }
  }

  /** more places to name close up (the towns drawn besides each province's own) */
  addPlaces(list) {
    this.places = this.places.concat(list.map(p => ({ ...p, pop: p.pop * 0.6 }))).sort((a, b) => b.pop - a.pop);
    this.near = null;
  }

  placeLabel(i) {
    if (!this.pool[i]) {
      const el = document.createElement('div');
      el.className = 'place-label';
      this.root.appendChild(el);
      this.pool[i] = el;
    }
    return this.pool[i];
  }

  update(controls) {
    const cam = this.globe.camera, w = window.innerWidth, h = window.innerHeight;
    const camPos = cam.position;
    const pxPerRad = h / (2 * Math.tan(cam.fov * Math.PI / 360));
    const sun = this.globe.sunDir, night = this.globe.shared.uNightOn.value > 0.5;
    const placed = [];
    const tmp = new THREE.Vector3();
    // the nations' names: each lies inside its own territory, so no two can meet, and every one that is
    // large enough on the screen is shown (the places' names keep clear of them)
    for (const n of this.nations) {
      let target = 0;
      const dist = tmp.copy(n.centre).sub(camPos).length();
      const facing = n.centre.dot(camPos) > 1;
      if (this.showNations && facing) {
        const px = n.heightRad / dist * pxPerRad;
        target = THREE.MathUtils.smoothstep(px, 5.5, 9) * (1 - THREE.MathUtils.smoothstep(px, 70, 120));
        if (target > 0.05) {
          tmp.copy(n.centre).project(cam);
          const x = (tmp.x + 1) / 2 * w, y = (1 - tmp.y) / 2 * h, half = n.lenRad / dist * pxPerRad / 2;
          if (tmp.z > 1 || x + half < 0 || x - half > w || y + half < 0 || y - half > h) target = 0;
          else for (const q of n.samples) {
            // the letters' places, for the names of places to keep clear of
            tmp.copy(q).project(cam);
            const sx = (tmp.x + 1) / 2 * w, sy = (1 - tmp.y) / 2 * h;
            placed.push([sx - px * 0.8, sy - px * 0.7, sx + px * 0.8, sy + px * 0.7]);
          }
        }
      }
      n.opacity += (target - n.opacity) * 0.25;
      if (target === 0 && n.opacity < 0.02) n.opacity = 0;
      n.mesh.visible = n.opacity > 0.01;
      n.mesh.material.uniforms.uOpacity.value = n.opacity * 0.92;
      n.mesh.material.uniforms.uNight.value = night ? THREE.MathUtils.smoothstep(-n.centre.dot(sun), -0.05, 0.15) : 0;
    }
    // names of places near the ground: the candidates (the largest near the view) are chosen again
    // only when the view has moved, and each one's ground is looked up once in a while
    let used = 0;
    const alt = controls.alt;
    // the provinces' own towns from some 220 km up, the others besides them below 76 km
    if (this.showProvinces && alt < 0.035) {
      const camDir = camPos.clone().normalize();
      const reach = Math.min(0.3, Math.max(0.01, alt * 6));
      const mainsOnly = alt >= 0.012;
      if (!this.near || this.nearAt.angleTo(camDir) > reach * 0.15 || Math.abs(this.nearReach - reach) > reach * 0.25) {
        const c = Math.cos(reach);
        this.near = [];
        for (const p of this.places) if (p.v.dot(camDir) > c && (p.main || !mainsOnly)) { this.near.push(p); if (this.near.length >= 600) break; }
        this.nearAt = camDir; this.nearReach = reach; this.nearMains = mainsOnly;
      }
      if (this.nearMains !== mainsOnly) this.near = null;
      const limit = alt < 0.003 ? 40 : alt < 0.012 ? 60 : 80;
      const frameNo = (this.frameNo = (this.frameNo || 0) + 1);
      for (const p of this.near || []) {
        if (used >= limit) break;
        // the name stands over the town, on the ground as it is drawn
        if (!p.rAt || frameNo - p.rAt > 45) { p.r = this.globe.groundAt(p.lat, p.lon) + 25 / 6371000; p.rAt = frameNo; }
        tmp.copy(p.v).multiplyScalar(p.r);
        if (tmp.dot(camPos) < tmp.lengthSq()) continue;    // over the horizon
        tmp.project(cam);
        if (tmp.z > 1) continue;
        const x = (tmp.x + 1) / 2 * w, y = (1 - tmp.y) / 2 * h;
        if (x < 0 || x > w || y < 60 || y > h) continue;
        const bw = p.name.length * 7 + 8, r = [x - bw / 2, y - 18, x + bw / 2, y];
        if (placed.some(q => r[0] < q[2] && r[2] > q[0] && r[1] < q[3] && r[3] > q[1])) continue;
        placed.push(r);
        const el = this.placeLabel(used++);
        if (el._name !== p.name) { el.textContent = p.name; el._name = p.name; }
        const lx = Math.round(x), ly = Math.round(y - 4);
        if (el._x !== lx || el._y !== ly) { el.style.transform = 'translate(' + lx + 'px,' + ly + 'px) translate(-50%, -100%)'; el._x = lx; el._y = ly; }
        if (el._hidden !== false) { el.style.display = ''; el._hidden = false; }
      }
    }
    for (let i = used; i < this.pool.length; i++) if (this.pool[i]._hidden !== true) { this.pool[i].style.display = 'none'; this.pool[i]._hidden = true; }
    return placed;
  }
}
