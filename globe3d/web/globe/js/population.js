// Population centres: a glow at each province's town, larger and brighter with its POPs (urban POPs
// most of all), warm on the night side and nearly invisible by day; gas-lit amber before the 1880s,
// whiter once electric light spreads.
import * as THREE from 'three';
import { dirOf } from './earth/geo.js';
import { urbanOf } from './cities.js';

const LIGHT_VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec3 aCentre; attribute float aSize; attribute float aBright;
uniform float uScale;
uniform vec3 uCamPos;
varying vec2 vUv; varying float vBright; varying vec3 vN;
void main() {
  vUv = uv; vBright = aBright; vN = normalize(aCentre);
  vec3 up = vN;
  vec3 east = normalize(cross(vec3(0.0, 1.0, 0.0), up) + vec3(1e-5));
  vec3 north = cross(up, east);
  vec3 p = aCentre * 1.00002 + (east * position.x + north * position.y) * aSize * uScale;
  // beyond the horizon, nothing
  if (dot(uCamPos - aCentre, up) < 0.0) vBright = 0.0;
  gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(p, 1.0);
  #include <logdepthbuf_vertex>
}`;
const LIGHT_FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
varying vec2 vUv; varying float vBright; varying vec3 vN;
uniform vec3 uSunDir, uWarm; uniform float uNightOn, uDay;
void main() {
  float r = length(vUv - 0.5) * 2.0;
  float core = exp(-r * r * 7.0), halo = exp(-r * r * 2.0) * 0.45;
  float night = uNightOn > 0.5 ? smoothstep(0.08, -0.16, dot(vN, uSunDir)) : 0.0;
  float a = (core + halo) * vBright * mix(uDay, 1.4, night);
  if (a < 0.003) discard;
  vec3 col = mix(uWarm, vec3(1.0, 0.95, 0.82), core);
  gl_FragColor = vec4(col * a, a);
  #include <logdepthbuf_fragment>
}`;

export class Population {
  constructor(globe) {
    this.globe = globe;
    this.scene = globe.scene;
    this.lights = null;
    this.showLights = true;
  }

  setWorld(world) {
    if (this.lights) { this.scene.remove(this.lights); this.lights.geometry.dispose(); }
    const towns = world.provinces.filter(p => !p.sea && p.pop > 0 && p.rc);
    const maxPop = Math.max(...towns.map(p => p.pop)), maxUrban = Math.max(...towns.map(urbanOf));
    const n = towns.length;
    const base = new THREE.PlaneGeometry(1, 1);
    const g = new THREE.InstancedBufferGeometry();
    g.index = base.index;
    g.setAttribute('position', base.getAttribute('position'));
    g.setAttribute('uv', base.getAttribute('uv'));
    const centre = new Float32Array(n * 3), size = new Float32Array(n), bright = new Float32Array(n);
    const v = new THREE.Vector3();
    towns.forEach((p, i) => {
      dirOf(p.rc[0], p.rc[1], v);
      centre.set([v.x, v.y, v.z], i * 3);
      size[i] = 0.003 + 0.02 * Math.sqrt(p.pop / maxPop);
      bright[i] = Math.min(1.6, 0.25 + 1.9 * Math.sqrt(urbanOf(p) / maxUrban));
    });
    g.setAttribute('aCentre', new THREE.InstancedBufferAttribute(centre, 3));
    g.setAttribute('aSize', new THREE.InstancedBufferAttribute(size, 1));
    g.setAttribute('aBright', new THREE.InstancedBufferAttribute(bright, 1));
    g.instanceCount = n;
    const year = world.meta.year || 1836, t = THREE.MathUtils.clamp((year - 1880) / 40, 0, 1);
    this.uniforms = {
      uSunDir: this.globe.shared.uSunDir, uNightOn: this.globe.shared.uNightOn, uCamPos: this.globe.shared.uCamPos,
      uDay: { value: 0 }, uScale: { value: 1 }, uWarm: { value: new THREE.Color(1.0, 0.62 + 0.18 * t, 0.3 + 0.32 * t) },
    };
    const m = new THREE.ShaderMaterial({
      vertexShader: LIGHT_VERT, fragmentShader: LIGHT_FRAG, uniforms: this.uniforms,
      transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending,
    });
    this.lights = new THREE.Mesh(g, m);
    this.lights.frustumCulled = false;
    this.lights.renderOrder = 6;
    this.scene.add(this.lights);
  }

  update(controls) {
    if (!this.lights) return;
    const alt = controls.alt;
    this.lights.visible = this.showLights && alt > 0.0015;
    // the glow shrinks toward the towns as the camera comes down, and gives way to their own windows
    this.uniforms.uScale.value = THREE.MathUtils.clamp(Math.pow(alt / 1.2, 0.85), 0.012, 1.6);
    this.uniforms.uDay.value = THREE.MathUtils.clamp(0.12 - alt * 0.03, 0.0, 0.12) * (alt > 0.01 ? 1 : alt / 0.01);
  }
}
