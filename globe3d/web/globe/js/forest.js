// Woods in three dimensions near the ground: where the imagery under the view shows woodland (dark,
// green, and not a town), trees stand on the terrain, about one to every 100 square metres, broadleaf
// crowns in the lowlands and conifers in the north and in the hills, each coloured from the imagery
// under it so that the wood keeps its look from above, and each casting its shadow. They are planted
// tile by tile as the camera comes down, and cleared as it leaves.
import * as THREE from 'three';
import { dirOf, frame, latLonOf, tileLat, tileLon, M2R, R_M } from './earth/geo.js';
import { pbrBuildingMaterial } from './buildings.js';
import { LOW } from './globe.js';

let SHOW_ALT = 0.0016;                   // below 10 km
let REACH_M = LOW ? 1200 : 1500;         // tiles this close to the view's centre are planted (more from higher up)
let REACH_MAX_M = LOW ? 2400 : 6500;
const PER_M2 = 1 / 110;                  // trees per square metre of woodland (the crowns are broad)
const MAX_PER_TILE = LOW ? 6000 : 9000;
let FADE_NEAR_M = 4500, FADE_FAR_M = 9500;
/** the reach of the woods, scaled by the draw distance setting */
export function setWoodsReach(k) { SHOW_ALT = 0.0016 * Math.max(1, k); REACH_M = (LOW ? 1200 : 1500) * k; REACH_MAX_M = (LOW ? 2400 : 6500) * k; FADE_NEAR_M = 4500 * k; FADE_FAR_M = 9500 * k; }   // the trees give way to the imagery between these distances from the camera

let canvas = null;
function pixelsOf(bmp) {
  if (!canvas) canvas = new OffscreenCanvas(256, 256);
  const g = canvas.getContext('2d', { willReadFrequently: true });
  g.clearRect(0, 0, 256, 256);
  g.drawImage(bmp, 0, 0, 256, 256);
  return g.getImageData(0, 0, 256, 256).data;
}

// the woods thin out towards the edge of the planted ground, each tree sinking into the ground at a
// distance of its own between the inner and the outer radius, so that the wood ends raggedly over the
// country rather than along the edges of the tiles it was planted from; and far from the camera, where a
// tree would be a pixel or two, the imagery's own woods take over from the trees in the same way (the
// same in their shadows, which is why the camera's place is a uniform of its own)
function fadeTrees(mat, u, key) {
  const base = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, r) => {
    if (base) base.call(mat, sh, r);
    sh.uniforms.uFadeC = u.uFadeC;
    sh.uniforms.uFadeR = u.uFadeR;
    sh.uniforms.uFadeCam = u.uFadeCam;
    sh.uniforms.uFadeD = u.uFadeD;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nuniform vec3 uFadeC, uFadeCam; uniform vec2 uFadeR, uFadeD;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
  #ifdef USE_INSTANCING
  {
    vec3 tO = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
    float tJ = fract(sin(float(gl_InstanceID) * 0.7193 + dot(modelMatrix[3].xyz, vec3(311.7, 183.3, 271.9))) * 43758.5453);
    float tT = mix(uFadeR.x, uFadeR.y, tJ);
    float tC = mix(uFadeD.x, uFadeD.y, fract(tJ * 7.31));
    transformed *= (1.0 - smoothstep(tT - 0.05 * (uFadeR.y - uFadeR.x), tT, distance(tO, uFadeC)))
      * (1.0 - smoothstep(tC * 0.93, tC, distance(tO, uFadeCam)));
  }
  #endif`);
  };
  mat.customProgramCacheKey = () => key;
}

function crownGeometry() {
  // a broadleaf crown: a squashed, slightly lumpy ball on a short trunk, shaded smooth (its normals
  // those of the ball, so that the few facets do not show)
  const g = new THREE.IcosahedronGeometry(0.5, 1);
  const p = g.getAttribute('position'), nrm = g.getAttribute('normal');
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const len = Math.hypot(x, y, z) || 1;
    nrm.setXYZ(i, x / len, y / len, z / len * 1.15);
    const k = 1 + 0.1 * Math.sin(x * 9.1 + y * 5.3) * Math.cos(z * 7.7);
    p.setXYZ(i, x * k, y * k, z * k * 0.85 + 0.55);
  }
  const trunk = new THREE.CylinderGeometry(0.035, 0.05, 0.3, 5).rotateX(Math.PI / 2).translate(0, 0, 0.15);
  return merge(g, trunk, [1, 1, 1], [0.35, 0.27, 0.2]);
}

function coniferGeometry() {
  const cone = new THREE.ConeGeometry(0.5, 1, 9, 1).rotateX(Math.PI / 2).translate(0, 0, 0.62);
  const trunk = new THREE.CylinderGeometry(0.03, 0.04, 0.14, 5).rotateX(Math.PI / 2).translate(0, 0, 0.07);
  return merge(cone, trunk, [1, 1, 1], [0.33, 0.25, 0.18]);
}

/** two geometries in one, the first coloured by the instance, the second (the trunk) fixed */
function merge(a, b, ca, cb) {
  const out = new THREE.BufferGeometry();
  const A = a.index ? a.toNonIndexed() : a, B = b.index ? b.toNonIndexed() : b;
  const na = A.getAttribute('position').count, nb = B.getAttribute('position').count;
  const pos = new Float32Array((na + nb) * 3), nor = new Float32Array((na + nb) * 3), col = new Float32Array((na + nb) * 3);
  pos.set(A.getAttribute('position').array, 0); pos.set(B.getAttribute('position').array, na * 3);
  nor.set(A.getAttribute('normal').array, 0); nor.set(B.getAttribute('normal').array, na * 3);
  for (let i = 0; i < na; i++) col.set(ca, i * 3);
  for (let i = 0; i < nb; i++) col.set(cb, (na + i) * 3);
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  out.setAttribute('color', new THREE.BufferAttribute(col, 3));
  out.computeBoundingSphere();
  return out;
}

export class Forest {
  constructor(globe) {
    this.globe = globe;
    this.visible = true;
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.planted = new Map();      // tile key -> { group, centre }
    this.geoms = { broad: crownGeometry(), conifer: coniferGeometry() };
    this.mat = pbrBuildingMaterial(globe, { vertexColors: true, glow: 0, roughness: 0.92 });
    this.fade = { uFadeC: { value: new THREE.Vector3() }, uFadeR: { value: new THREE.Vector2(1, 2) },
      uFadeCam: { value: new THREE.Vector3() }, uFadeD: { value: new THREE.Vector2(FADE_NEAR_M * M2R, FADE_FAR_M * M2R) } };
    fadeTrees(this.mat, this.fade, 'tga-forest-1');
    this.depthMat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
    fadeTrees(this.depthMat, this.fade, 'tga-forest-depth-1');
    this.keepOut = null;            // what stands on the ground (towns, camps, landmarks, the railways)
    this.pending = 0;
    globe.terrain.onTileDisposed = globe.terrain.onTileDisposed || [];
    globe.terrain.onTileDisposed.push(t => this.clearTile(t.key));
  }

  idle() { return this.pending === 0; }

  /** clears the woods planted near a place, to be planted again (when something is built there) */
  invalidate(dir, r) {
    for (const [key, p] of [...this.planted]) if (!dir || p.centre.angleTo(dir) < r + p.radius) this.clearTile(key);
  }

  clearTile(key) {
    const p = this.planted.get(key);
    if (!p) return;
    this.group.remove(p.group);
    p.group.traverse(o => { if (o.isInstancedMesh) o.dispose(); });
    this.planted.delete(key);
  }

  update(controls) {
    this.pending = 0;
    const show = this.visible && controls.alt < SHOW_ALT;
    this.group.visible = show;
    if (!show) return;
    const T = this.globe.terrain;
    const target = controls.target.clone().normalize();
    // from higher up more of the country is planted, the wood thinning out over its outer half
    const reachM = Math.min(REACH_MAX_M, Math.max(REACH_M, controls.alt * R_M * 0.55));
    const reach = reachM * M2R;
    const [tLat, tLon] = latLonOf(target);
    this.fade.uFadeC.value.copy(target).multiplyScalar(this.globe.groundAt(tLat, tLon));
    this.fade.uFadeR.value.set(reach * 0.55, reach);
    this.fade.uFadeCam.value.copy(this.globe.camera.position);
    this.fade.uFadeD.value.set(FADE_NEAR_M * M2R, FADE_FAR_M * M2R);
    // the tiles with imagery of their own (zoom 13 or 14) under the view's centre
    const want = new Map();
    for (const t of T.visible) {
      let s = t;
      while (s && (s.z > 14 || !s.img)) s = s.parent;
      if (!s || s.z < 13) continue;
      if (s.centre.angleTo(target) - s.geoRadius > reach) continue;
      want.set(s.key, s);
    }
    for (const key of [...this.planted.keys()]) if (!want.has(key)) this.clearTile(key);
    // planting is spread over frames: a few milliseconds of each while the camera moves, more when still
    // (what is left of the frame's time for building once the towns have had theirs, and at least a little)
    const t0 = performance.now(), until = Math.max(t0 + 1.5, this.globe.workUntil || t0 + 5);
    for (const [key, s] of want) {
      if (this.planted.has(key)) continue;
      if (performance.now() > until) { this.pending++; continue; }
      this.plant(s);
    }
  }

  plant(t) {
    const g = this.globe;
    const px = pixelsOf(t.img);
    const z = t.z, n = 1 << z;
    const pixelM = 2 * Math.PI * R_M * Math.cos(tileLat(t.y + 0.5, z) * Math.PI / 180) / n / 256;
    const p = Math.min(4, pixelM * pixelM * PER_M2);
    const f = frame(tileLat(t.y + 0.5, z), tileLon(t.x + 0.5, z));
    const origin = f.up.clone().multiplyScalar(g.groundAt(tileLat(t.y + 0.5, z), tileLon(t.x + 0.5, z)));
    let seed = (t.x * 73856093) ^ (t.y * 19349663) ^ z;
    const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
    // nothing stands in a town, on a railway or in a camp; the crowns keep a few metres off them
    const blocked = this.keepOut ? this.keepOut.tester(t.centre, t.geoRadius * 1.1, 6) : () => false;
    // the water of this tile (or of its ancestor that has it), to keep every crown off rivers and lakes
    let ws = t, k = 0;
    while (ws && !ws.landA) { ws = ws.parent; k++; }
    const sub = 1 << k, wx = ws ? (t.x - (ws.x << k)) / sub : 0, wy = ws ? (t.y - (ws.y << k)) / sub : 0;
    const dry = (u, v) => {
      if (!ws) return true;
      const i = Math.min(255, Math.max(0, Math.floor((wx + u / sub) * 256))), j = Math.min(255, Math.max(0, Math.floor((wy + v / sub) * 256)));
      return ws.landA[j * 256 + i] > 140;
    };
    const lists = { broad: [], conifer: [] };
    const v = new THREE.Vector3();
    // woodland: darker than the tile's other green land, and green; first find it, then plant it evenly
    const greens = [];
    for (let q = 0; q < 256 * 256; q += 7) {
      const r = px[q * 4], gr = px[q * 4 + 1], b = px[q * 4 + 2];
      if (gr > r + 3 && gr >= b) greens.push((r + gr + b) / 3);
    }
    greens.sort((a, b) => a - b);
    const median = greens.length ? greens[greens.length >> 1] : 60;
    const darkest = Math.min(50, median * 0.86);
    const woods = [];
    for (let q = 0; q < 256 * 256; q++) {
      const r = px[q * 4], gr = px[q * 4 + 1], b = px[q * 4 + 2];
      const lum = (r + gr + b) / 3;
      if (lum < darkest && lum > 10 && gr > r + 4 && gr >= b) woods.push(q);
    }
    const share = Math.min(1, MAX_PER_TILE / Math.max(1, woods.length * p));
    let count = 0;
    for (const q of woods) {
      if (count >= MAX_PER_TILE) break;
      const i = q & 255, j = q >> 8, o = q * 4;
      const r = px[o], gr = px[o + 1], b = px[o + 2];
      let k = p * share;
      while (k > 0 && count < MAX_PER_TILE) {
        if (rnd() >= k) break;
        k -= 1;
        const u = (i + rnd()) / 256, vv = (j + rnd()) / 256;
        const lat = tileLat(t.y + vv, z), lon = tileLon(t.x + u, z);
        dirOf(lat, lon, v);
        if (blocked(v)) continue;
        const h = g.heightAt(lat, lon);
        const conifer = Math.abs(lat) > 57 || h > 900 || (Math.abs(lat) > 45 && rnd() < 0.3 + h / 1500);
        const H = conifer ? 16 + rnd() * 14 : 12 + rnd() * 12;
        const W = conifer ? H * (0.3 + rnd() * 0.1) : H * (0.55 + rnd() * 0.25);
        // the whole crown on dry land: its middle and four points round its edge
        const du = W * 0.6 / pixelM / 256;
        if (!dry(u, vv) || !dry(u + du, vv) || !dry(u - du, vv) || !dry(u, vv + du) || !dry(u, vv - du)) continue;
        // the crown takes the colour of the imagery under it, a little lighter
        // (lifted well above the imagery's own colour: the crowns shade one another, as a wood does)
        const lift = 2.3 + rnd() * 0.6;
        lists[conifer ? 'conifer' : 'broad'].push(v.x, v.y, v.z, g.groundAt(lat, lon), H, W, rnd() * Math.PI * 2,
          Math.min(1, (r / 255) ** 2.2 * lift * 1.05), Math.min(1, (gr / 255) ** 2.2 * lift * 1.15), Math.min(1, (b / 255) ** 2.2 * lift * 0.9));
        count++;
      }
    }
    const group = new THREE.Group();
    group.position.copy(origin);
    const m = new THREE.Matrix4(), e = new THREE.Vector3(), nn = new THREE.Vector3(), u = new THREE.Vector3(), c = new THREE.Color();
    for (const [kind, L] of Object.entries(lists)) {
      const N = L.length / 10;
      if (!N) continue;
      const mesh = new THREE.InstancedMesh(this.geoms[kind], this.mat, N);
      for (let q = 0; q < N; q++) {
        const o = q * 10;
        u.set(L[o], L[o + 1], L[o + 2]);
        const rr = L[o + 3], H = L[o + 4], W = L[o + 5], a = L[o + 6];
        const ca = Math.cos(a), sa = Math.sin(a);
        e.copy(f.east).multiplyScalar(ca).addScaledVector(f.north, sa).multiplyScalar(W * M2R);
        nn.copy(f.north).multiplyScalar(ca).addScaledVector(f.east, -sa).multiplyScalar(W * M2R);
        const pos = u.clone().multiplyScalar(rr - 1.5 * M2R).sub(origin);
        m.makeBasis(e, nn, u.clone().multiplyScalar(H * M2R)).setPosition(pos);
        mesh.setMatrixAt(q, m);
        mesh.setColorAt(q, c.setRGB(L[o + 7], L[o + 8], L[o + 9]));
      }
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.customDepthMaterial = this.depthMat;
      mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(), t.geoRadius * 1.3);
      group.add(mesh);
    }
    this.group.add(group);
    this.planted.set(t.key, { group, centre: t.centre.clone(), radius: t.geoRadius });
  }
}
