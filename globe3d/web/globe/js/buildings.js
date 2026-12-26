// Shared pieces for the 3D settlements and landmarks: unit shapes (base at z = 0, z up, a unit
// footprint), the building material (sunlit by day, dark with lit windows by night), smoke, and a
// builder that merges many coloured parts into one mesh.
import * as THREE from 'three';
import { mergeGeometries } from './vendor/BufferGeometryUtils.js';

function zUp(g) { g.rotateX(Math.PI / 2); return g; }

function gableGeometry() {
  // ridge along x; cross-section a triangle across y
  const p = [
    -0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0, 1, -0.5, -0.5, 0, 0.5, 0, 1, -0.5, 0, 1,      // south slope
    0.5, 0.5, 0, -0.5, 0.5, 0, -0.5, 0, 1, 0.5, 0.5, 0, -0.5, 0, 1, 0.5, 0, 1,         // north slope
    -0.5, 0.5, 0, -0.5, -0.5, 0, -0.5, 0, 1,                                          // west gable
    0.5, -0.5, 0, 0.5, 0.5, 0, 0.5, 0, 1,                                             // east gable
  ];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return g;
}

function onionGeometry(seg = 14) {
  const pts = [[0.0, 0], [0.30, 0.0], [0.42, 0.10], [0.50, 0.26], [0.47, 0.42], [0.34, 0.60], [0.18, 0.76], [0.07, 0.88], [0.02, 0.96], [0.0, 1.0]]
    .map(([r, z]) => new THREE.Vector2(r, z));
  return zUp(new THREE.LatheGeometry(pts, seg));
}

function bellGeometry(seg = 16) {
  // a stupa's bell, rising into a spire
  const pts = [[0.0, 0], [0.5, 0.0], [0.5, 0.08], [0.44, 0.12], [0.42, 0.28], [0.32, 0.42], [0.16, 0.52], [0.10, 0.58], [0.06, 0.80], [0.015, 1.0], [0.0, 1.0]]
    .map(([r, z]) => new THREE.Vector2(r, z));
  return zUp(new THREE.LatheGeometry(pts, seg));
}

function hipGeometry() {
  // a hipped roof on a rectangle: its ridge along x, half the length, the ends sloping down too
  const A = [-0.5, -0.5, 0], B = [0.5, -0.5, 0], C = [0.5, 0.5, 0], D = [-0.5, 0.5, 0], E = [-0.25, 0, 1], F = [0.25, 0, 1];
  const p = [...A, ...B, ...F, ...A, ...F, ...E, ...C, ...D, ...E, ...C, ...E, ...F, ...B, ...C, ...F, ...D, ...A, ...E];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return g;
}

function shedGeometry() {
  // a lean-to (mono-pitch) roof: high along y = +0.5, low along y = -0.5
  const p = [
    -0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 1, -0.5, -0.5, 0, 0.5, 0.5, 1, -0.5, 0.5, 1,      // the slope
    -0.5, 0.5, 0, -0.5, 0.5, 1, 0.5, 0.5, 1, -0.5, 0.5, 0, 0.5, 0.5, 1, 0.5, 0.5, 0,          // the high wall
    -0.5, -0.5, 0, -0.5, 0.5, 1, -0.5, 0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, 0.5, 0.5, 1,        // the ends
  ];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return g;
}

function barrelGeometry(seg = 10) {
  // a barrel vault along x (a train shed, a market hall): half a cylinder, its springing at z = 0
  const g = new THREE.CylinderGeometry(0.5, 0.5, 1, seg * 2, 1, false, 0, Math.PI);
  g.rotateZ(Math.PI / 2);          // axis along x
  g.rotateX(Math.PI / 2);          // the curve up
  g.scale(1, 1, 2);
  return g;
}

function rampartGeometry() {
  // an earthwork along x: its sides sloping in to two fifths of its width at its crest
  const g = new THREE.BoxGeometry(1, 1, 1).translate(0, 0, 0.5);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) if (p.getZ(i) > 0.75) p.setY(i, p.getY(i) * 0.4);
  g.computeVertexNormals();
  return g;
}

/** the unit shapes, each with its base on z = 0 */
export const SHAPES = {
  hip: hipGeometry(),
  shed: shedGeometry(),
  barrel: barrelGeometry(),
  box: new THREE.BoxGeometry(1, 1, 1).translate(0, 0, 0.5),
  gable: gableGeometry(),
  pyramid: zUp(new THREE.ConeGeometry(Math.SQRT1_2, 1, 4, 1).translate(0, 0.5, 0)).rotateZ(Math.PI / 4),
  cone: zUp(new THREE.ConeGeometry(0.5, 1, 12, 1).translate(0, 0.5, 0)),
  cyl: zUp(new THREE.CylinderGeometry(0.5, 0.5, 1, 12, 1).translate(0, 0.5, 0)),
  // a cone cut off at three fifths of its radius: a glacis, a mound
  frustum: zUp(new THREE.CylinderGeometry(0.3, 0.5, 1, 20, 1).translate(0, 0.5, 0)),
  rampart: rampartGeometry(),
  // a box drawn without windows (a wall, a quay, a ditch, a dock)
  slab: new THREE.BoxGeometry(1, 1, 1).translate(0, 0, 0.5),
  dome: zUp(new THREE.SphereGeometry(0.5, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2)).scale(1, 1, 2),
  onion: onionGeometry(),
  bell: bellGeometry(),
};
export const SHAPE_NAMES = Object.keys(SHAPES);

const BUILD_VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
uniform vec3 uSunDir;
uniform float uNightOn;
varying vec3 vN, vCol;
varying float vDay, vSeed, vWall, vH, vS;
void main() {
  mat4 m = modelMatrix;
  #ifdef USE_INSTANCING
  m = m * instanceMatrix;
  #endif
  vec4 wp = m * vec4(position, 1.0);
  vN = normalize(mat3(m) * normal);
  vec3 origin = (m * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
  vec3 up = length(origin) > 0.5 ? normalize(origin) : normalize(wp.xyz);   // meshes placed in world space have no origin of their own
  vDay = uNightOn > 0.5 ? smoothstep(-0.10, 0.20, dot(up, uSunDir)) : 1.0;
  vCol = vec3(1.0);
  #ifdef USE_INSTANCING_COLOR
  vCol *= instanceColor;
  #endif
  #ifdef USE_COLOR
  vCol *= color.rgb;
  #endif
  vec3 d = wp.xyz - origin;
  vec3 east = normalize(cross(vec3(0.0, 1.0, 0.0), up) + vec3(1e-6));
  vec3 north = cross(up, east);
  vH = dot(d, up);
  vS = dot(d, east) + dot(d, north);
  vSeed = fract(sin(dot(origin * 4096.0, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
  vWall = 1.0 - abs(dot(vN, up));
  gl_Position = projectionMatrix * viewMatrix * wp;
  #include <logdepthbuf_vertex>
}`;

const BUILD_FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
uniform vec3 uSunDir, uWindow;
uniform float uGlow, uFloor;
varying vec3 vN, vCol;
varying float vDay, vSeed, vWall, vH, vS;
void main() {
  vec3 N = normalize(vN);
  float diff = max(dot(N, uSunDir), 0.0);
  float sky = 0.30 + 0.10 * (1.0 - vWall);
  vec3 lit = vCol * (sky + 0.92 * diff);
  float win = 0.0;
  if (uGlow > 0.0 && vWall > 0.75 && vDay < 0.99) {
    float row = floor(vH / uFloor), col = floor(vS / (uFloor * 1.3));
    float pane = step(0.35, fract(vH / uFloor)) * step(0.3, fract(vS / (uFloor * 1.3)));
    float on = step(0.45, fract(sin(row * 17.13 + col * 3.71 + vSeed * 91.7) * 4375.85));
    win = pane * on * step(0.0, vH);
  }
  vec3 night = vCol * 0.035 + uWindow * win * uGlow;
  gl_FragColor = vec4(mix(night, lit, vDay), 1.0);
  #include <logdepthbuf_fragment>
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/** the material for buildings and landmarks; uFloor is a storey's height in globe radii */
export function buildingMaterial(globe, { vertexColors = false, glow = 1, floor = 4e-6, year = 1836 } = {}) {
  // gas light before the 1880s, then electric light, whiter
  const t = THREE.MathUtils.clamp((year - 1880) / 30, 0, 1);
  const win = new THREE.Color().setRGB(1.0, 0.62 + 0.2 * t, 0.30 + 0.35 * t).multiplyScalar(0.9);
  return new THREE.ShaderMaterial({
    vertexShader: BUILD_VERT, fragmentShader: BUILD_FRAG, vertexColors,
    uniforms: { uSunDir: { value: globe.sunDir }, uNightOn: globe.uniforms.uNightOn, uWindow: { value: win }, uGlow: { value: glow }, uFloor: { value: floor } },
  });
}

const SMOKE_VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
attribute float aSeed;
uniform float uTime, uRise, uSize, uPx;
uniform vec3 uSunDir;
uniform float uNightOn;
varying float vA, vDay;
void main() {
  float t = fract(uTime * 0.05 + aSeed);
  vec3 up = normalize(position);
  vec3 east = normalize(cross(vec3(0.0, 1.0, 0.0), up) + vec3(1e-6));
  vec3 north = cross(up, east);
  vec3 p = position + up * t * uRise + (east * 0.8 + north * 0.3) * t * t * uRise * 1.4;
  vec4 mv = viewMatrix * modelMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = clamp(uSize * (0.35 + 1.9 * t) * uPx / max(-mv.z, 1e-6), 1.0, 96.0);
  vA = (1.0 - t) * smoothstep(0.0, 0.1, t);
  vDay = uNightOn > 0.5 ? smoothstep(-0.1, 0.2, dot(up, uSunDir)) : 1.0;
  #include <logdepthbuf_vertex>
}`;
const SMOKE_FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
varying float vA, vDay;
void main() {
  vec2 c = gl_PointCoord - 0.5;
  float r = dot(c, c) * 4.0;
  float a = exp(-r * 3.0) * vA * 0.55;
  if (a < 0.01) discard;
  vec3 col = mix(vec3(0.05), vec3(0.62, 0.60, 0.57), vDay);
  gl_FragColor = vec4(col, a);
  #include <logdepthbuf_fragment>
  #include <colorspace_fragment>
}`;

export function smokeMaterial(globe, rise, size) {
  return new THREE.ShaderMaterial({
    vertexShader: SMOKE_VERT, fragmentShader: SMOKE_FRAG, transparent: true, depthWrite: false,
    uniforms: { uTime: { value: 0 }, uRise: { value: rise }, uSize: { value: size }, uPx: { value: 800 },
      uSunDir: { value: globe.sunDir }, uNightOn: globe.uniforms.uNightOn },
  });
}

/**
 * A physically based material for buildings (sunlight, sky light, shadows), with storeys of windows
 * on the walls: dark glass by day, lamp-lit by night (gas-amber before the 1880s, whiter after).
 * uFloor is a storey's height in globe radii.
 */
export function pbrBuildingMaterial(globe, { vertexColors = false, glow = 1, floor = 3.6 / 6371000, year = 1836, roughness = 0.85 } = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness, metalness: 0, vertexColors });
  const t = THREE.MathUtils.clamp((year - 1880) / 30, 0, 1);
  const u = {
    uWindow: { value: new THREE.Color().setRGB(1.0, 0.6 + 0.22 * t, 0.28 + 0.38 * t).multiplyScalar(1.6) },
    uGlow: { value: glow }, uFloor: { value: floor },
    uSunDir: globe.shared.uSunDir, uNightOn: globe.shared.uNightOn,
  };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vBD, vBO;')
      .replace('#include <project_vertex>', `#include <project_vertex>
  // the point relative to the part's own origin, worked out without the Earth's radius in it (for precision)
  #ifdef USE_INSTANCING
    vBD = mat3(modelMatrix) * (mat3(instanceMatrix) * transformed);
    vBO = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
  #else
    vBD = mat3(modelMatrix) * transformed;
    vBO = (modelMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
  #endif`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
varying vec3 vBD, vBO;
uniform vec3 uWindow, uSunDir; uniform float uGlow, uFloor, uNightOn;
float bHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
  vec3 bUp = normalize(vBO);
  vec3 bN = normalize(cross(dFdx(vBD), dFdy(vBD)));
  float bWall = 1.0 - abs(dot(bN, bUp));
  vec3 bEast = normalize(cross(vec3(0.0, 1.0, 0.0), bUp) + vec3(1e-6, 0.0, 0.0));
  vec3 bNorth = cross(bUp, bEast);
  vec3 bd = vBD;
  float bH = dot(bd, bUp), bS = dot(bd, bEast) + dot(bd, bNorth);
  float bRow = floor(bH / uFloor), bCol = floor(bS / (uFloor * 0.9));
  float bFy = fract(bH / uFloor), bFx = fract(bS / (uFloor * 0.9));
  float bPane = step(0.32, bFy) * step(bFy, 0.8) * step(0.3, bFx) * step(bFx, 0.72);
  // far off, where a pane would be smaller than a pixel, the wall takes the panes' average darkening instead
  float bFine = 1.0 - smoothstep(0.25, 0.6, max(fwidth(bH / uFloor), fwidth(bS / (uFloor * 0.9))));
  bPane = mix(0.2, bPane, bFine);
  bPane *= step(0.75, bWall) * step(uFloor * 0.6, bH) * uGlow;
  float bLit = step(0.5, bHash(vec2(bRow, bCol) + floor(vBO.xz * 1e6)));
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.06, 0.07, 0.09), bPane * 0.75);
  float bDay = mix(1.0, smoothstep(-0.10, 0.20, dot(bUp, uSunDir)), uNightOn);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  totalEmissiveRadiance += uWindow * bPane * bLit * (1.0 - bDay);`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  reflectedLight.indirectDiffuse *= 0.04 + 0.96 * bDay;
  reflectedLight.indirectSpecular *= 0.02 + 0.98 * bDay;`);
  };
  m.customProgramCacheKey = () => 'tga-building3-' + (vertexColors ? 'v' : 'i');
  return m;
}

const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(), tmpE = new THREE.Euler(), tmpS = new THREE.Vector3(), tmpP = new THREE.Vector3();

/**
 * Builds a landmark from parts in metres (x east, y north, z up), merged into one geometry with
 * vertex colours. Every method takes the part's base centre (x, y, z), its size and a colour.
 */
export class ModelBuilder {
  constructor() { this.parts = []; this.flats = []; this.z0 = 0; }

  add(shape, x, y, z, sx, sy, sz, colour, rz = 0, rx = 0, ry = 0) {
    z += this.z0;
    tmpE.set(rx, ry, rz, 'ZXY');
    tmpQ.setFromEuler(tmpE);
    tmpM.compose(tmpP.set(x, y, z), tmpQ, tmpS.set(sx, sy, sz));
    const g = (typeof shape === 'string' ? SHAPES[shape] : shape).clone();
    g.applyMatrix4(tmpM);
    this.parts.push({ g: g.index ? g.toNonIndexed() : g, colour, x, y, z });
    return this;
  }
  box(x, y, z, w, d, h, c, rz = 0) {
    // thin slabs on the ground (lawns, water, paving) are left to the ground's own imagery
    if (h <= 2.5 && z + this.z0 <= 1.5) { this.flats.push({ x, y, w, d, c, rz }); return this; }
    return this.add('box', x, y, z, w, d, h, c, rz);
  }
  gable(x, y, z, w, d, h, c, rz = 0) { return this.add('gable', x, y, z, w, d, h, c, rz); }
  pyr(x, y, z, w, d, h, c, rz = 0) { return this.add('pyramid', x, y, z, w, d, h, c, rz); }
  /** a hipped roof, its ridge along x (half the length) */
  hip(x, y, z, w, d, h, c, rz = 0) { return this.add('hip', x, y, z, w, d, h, c, rz); }
  cone(x, y, z, r, h, c) { return this.add('cone', x, y, z, 2 * r, 2 * r, h, c); }
  cyl(x, y, z, r, h, c) { return this.add('cyl', x, y, z, 2 * r, 2 * r, h, c); }
  dome(x, y, z, r, h, c) { return this.add('dome', x, y, z, 2 * r, 2 * r, h, c); }
  onion(x, y, z, r, h, c) { return this.add('onion', x, y, z, 2 * r, 2 * r, h, c); }
  bell(x, y, z, r, h, c) { return this.add('bell', x, y, z, 2 * r, 2 * r, h, c); }
  /** a square frustum, from width w at the base to wt at the top */
  frustum(x, y, z, w, wt, h, c, rz = 0) {
    const g = new THREE.CylinderGeometry(wt * Math.SQRT1_2, w * Math.SQRT1_2, 1, 4, 1).translate(0, 0.5, 0);
    zUp(g).rotateZ(Math.PI / 4);
    return this.add(g, x, y, z, 1, 1, h, c, rz);
  }
  /** a round frustum */
  taper(x, y, z, r, rt, h, c, seg = 12) {
    const g = zUp(new THREE.CylinderGeometry(rt, r, 1, seg, 1).translate(0, 0.5, 0));
    return this.add(g, x, y, z, 1, 1, h, c);
  }
  /** a straight beam between two points, of square section t */
  beam(a, b, t, c) {
    const z0 = this.z0;
    const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
    const len = d.length();
    const g = SHAPES.box.clone().translate(0, 0, -0.5).scale(t, t, len);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), d.clone().normalize());
    g.applyQuaternion(q).translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + z0);
    this.parts.push({ g: g.index ? g.toNonIndexed() : g, colour: c, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, z: Math.min(a[2], b[2]) + z0 });
    return this;
  }
  /** walls along a closed or open polyline */
  wall(points, h, t, c, closed = true, towers = 0, towerColour = c) {
    const n = points.length;
    for (let i = 0; i < (closed ? n : n - 1); i++) {
      const [x0, y0] = points[i], [x1, y1] = points[(i + 1) % n];
      const len = Math.hypot(x1 - x0, y1 - y0);
      this.box((x0 + x1) / 2, (y0 + y1) / 2, 0, len + t, t, h, c, Math.atan2(y1 - y0, x1 - x0));
      if (towers) this.cyl(x0, y0, 0, towers, h * 1.35, towerColour).cone(x0, y0, h * 1.35, towers * 1.15, towers * 2.2, towerColour);
    }
    return this;
  }
  /** a ring of n wall segments around an ellipse */
  ring(cx, cy, z, rx, ry, t, h, c, n = 24, heights) {
    for (let i = 0; i < n; i++) {
      const a0 = i / n * Math.PI * 2, a1 = (i + 1) / n * Math.PI * 2, am = (a0 + a1) / 2;
      const x0 = cx + Math.cos(a0) * rx, y0 = cy + Math.sin(a0) * ry, x1 = cx + Math.cos(a1) * rx, y1 = cy + Math.sin(a1) * ry;
      const hh = heights ? heights(am) : h;
      if (hh > 0) this.box(cx + Math.cos(am) * rx, cy + Math.sin(am) * ry, z, Math.hypot(x1 - x0, y1 - y0) * 1.04, t, hh, c, Math.atan2(y1 - y0, x1 - x0));
    }
    return this;
  }
  /** a row of columns */
  columns(x0, y0, x1, y1, n, r, h, z, c) {
    for (let i = 0; i < n; i++) {
      const t = n === 1 ? 0.5 : i / (n - 1);
      this.cyl(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, r, h, c);
    }
    return this;
  }

  /**
   * Merges the parts. footing: metres by which the parts standing on the ground reach down into it
   * (so that nothing floats where the ground falls away); ground(x, y): the ground's height there
   * relative to the origin, in metres, when each part should stand on its own ground (a long wall
   * over hills).
   */
  build({ footing = 0, ground = null } = {}) {
    const geoms = [];
    const col = new THREE.Color();
    for (const { g: g0, colour, x, y, z } of this.parts) {
      const g = footing || ground ? g0.clone() : g0;
      if (g.getAttribute('uv')) g.deleteAttribute('uv');
      if (!g.getAttribute('normal')) g.computeVertexNormals();
      const pos = g.getAttribute('position');
      if (footing && z != null && z <= 0.5)
        for (let i = 0; i < pos.count; i++) if (pos.getZ(i) <= z + 0.05) pos.setZ(i, z - footing);
      if (ground && x != null) {
        const dz = ground(x, y);
        for (let i = 0; i < pos.count; i++) pos.setZ(i, pos.getZ(i) + dz);
      }
      col.set(colour);
      const n = pos.count, c = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { c[i * 3] = col.r; c[i * 3 + 1] = col.g; c[i * 3 + 2] = col.b; }
      g.setAttribute('color', new THREE.BufferAttribute(c, 3));
      geoms.push(g);
    }
    if (!geoms.length) return null;
    const merged = mergeGeometries(geoms, false);
    merged.computeBoundingSphere();
    if (footing || ground) for (const g of geoms) g.dispose();
    return merged;
  }
}

/** a seeded random number generator (mulberry32) */
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
