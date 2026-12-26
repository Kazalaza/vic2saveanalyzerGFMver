// The sky: single-scattering Rayleigh and Mie atmosphere, ray-marched per pixel on a shell 100 km
// above the ground (blue sky and haze from below, the thin blue limb and sunset bands from space),
// an environment map for the sky's light on water and buildings, and the stars: the real night sky,
// NASA's Deep Star Map (1.7 billion stars of Hipparcos-2, Tycho-2 and Gaia DR2, with the Milky Way),
// set in celestial coordinates and turned with the Earth by the sidereal time of the scene's sun.
import * as THREE from 'three';

const ATMO_VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
varying vec3 vWorld;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
  #include <logdepthbuf_vertex>
}`;

const ATMO_FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
varying vec3 vWorld;
uniform vec3 uCamPos, uSunDir;
uniform float uNightOn;
uniform int uSteps, uLightSteps;
const float RP = 6371e3, RA = 6471e3;
const vec3 BR = vec3(5.5e-6, 13.0e-6, 22.4e-6);
const float BM = 21e-6, HR = 8e3, HM = 1.2e3, G = 0.758;
vec2 sphere(vec3 ro, vec3 rd, float r) {
  float b = dot(ro, rd), c = dot(ro, ro) - r * r, d = b * b - c;
  if (d < 0.0) return vec2(1e9, -1e9);
  d = sqrt(d);
  return vec2(-b - d, -b + d);
}
vec3 scatter(vec3 ro, vec3 rd, vec3 sun) {
  vec2 a = sphere(ro, rd, RA);
  if (a.x > a.y || a.y < 0.0) return vec3(0.0);
  vec2 p = sphere(ro, rd, RP);
  float t0 = max(a.x, 0.0), t1 = a.y;
  if (p.x < p.y && p.x > 0.0) t1 = min(t1, p.x);
  float ds = (t1 - t0) / float(uSteps);
  float mu = dot(rd, sun);
  float pr = 3.0 / (16.0 * PI) * (1.0 + mu * mu);
  float pm = 3.0 / (8.0 * PI) * ((1.0 - G * G) * (1.0 + mu * mu)) / ((2.0 + G * G) * pow(1.0 + G * G - 2.0 * G * mu, 1.5));
  vec3 sumR = vec3(0.0), sumM = vec3(0.0);
  float odR = 0.0, odM = 0.0;
  for (int i = 0; i < 24; i++) {
    if (i >= uSteps) break;
    vec3 x = ro + rd * (t0 + ds * (float(i) + 0.5));
    float h = length(x) - RP;
    float dr = exp(-h / HR) * ds, dm = exp(-h / HM) * ds;
    odR += dr; odM += dm;
    vec2 l = sphere(x, sun, RA);
    float dl = l.y / float(uLightSteps);
    float lR = 0.0, lM = 0.0;
    bool lit = true;
    for (int j = 0; j < 8; j++) {
      if (j >= uLightSteps) break;
      vec3 y = x + sun * dl * (float(j) + 0.5);
      float hy = length(y) - RP;
      if (hy < 0.0) { lit = false; break; }
      lR += exp(-hy / HR) * dl; lM += exp(-hy / HM) * dl;
    }
    if (lit) {
      vec3 att = exp(-(BR * (odR + lR) + BM * 1.1 * (odM + lM)));
      sumR += dr * att; sumM += dm * att;
    }
  }
  return 22.0 * (sumR * BR * pr + sumM * BM * pm);
}
void main() {
  vec3 ro = uCamPos * RP;
  vec3 rd = normalize(vWorld - uCamPos);
  vec3 sun = uNightOn > 0.5 ? uSunDir : normalize(uCamPos);
  vec3 c = scatter(ro, rd, sun);
  // a faint airglow so the night limb is not lost entirely
  vec2 a = sphere(ro, rd, RA);
  float path = max(0.0, a.y - max(a.x, 0.0)) / 2.0e6;
  c += vec3(0.02, 0.035, 0.07) * path * 0.15;
  float alpha = clamp(max(c.r, max(c.g, c.b)) * 1.6, 0.0, 1.0);
  gl_FragColor = vec4(c, alpha);
  #include <logdepthbuf_fragment>
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const SKY_VERT = /* glsl */`
varying vec3 vDir;
void main() {
  vDir = position;
  vec4 p = projectionMatrix * viewMatrix * vec4(position + cameraPosition, 1.0);
  // on the far plane, whatever its distance (the stars are drawn first, behind everything)
  gl_Position = vec4(p.xy, p.w * 0.99999, p.w);
}`;

const SKY_FRAG = /* glsl */`
uniform sampler2D tSky;
uniform float uGmst, uBright;
varying vec3 vDir;
const float PI = 3.141592653589793;
void main() {
  vec3 d = normalize(vDir);
  // the Earth-fixed direction as declination and right ascension (= longitude + sidereal time)
  float dec = asin(clamp(d.y, -1.0, 1.0));
  float ra = atan(d.x, d.z) + uGmst;
  // the map is centred on 0h, right ascension growing to the left
  float u = 0.5 - ra / (2.0 * PI), v = 0.5 + dec / PI;
  // the seam at 12h: take the gradients of whichever of two wrappings is continuous here
  float uA = fract(u), uB = fract(u + 0.5) - 0.5;
  vec2 gA = vec2(dFdx(uA), dFdy(uA)), gB = vec2(dFdx(uB), dFdy(uB));
  bool b = dot(gB, gB) < dot(gA, gA);
  vec2 uv = vec2(b ? uB : uA, v);
  vec2 dx = vec2(b ? gB.x : gA.x, dFdx(v)), dy = vec2(b ? gB.y : gA.y, dFdy(v));
  vec3 c = textureGrad(tSky, uv, dx, dy).rgb;
  gl_FragColor = vec4(c * uBright, 1.0);
}`;

export class Atmosphere {
  constructor(globe) {
    this.globe = globe;
    this.uniforms = {
      uCamPos: globe.shared.uCamPos, uSunDir: globe.shared.uSunDir, uNightOn: globe.shared.uNightOn,
      uSteps: { value: globe.low ? 10 : 16 }, uLightSteps: { value: globe.low ? 4 : 6 },
    };
    const m = new THREE.ShaderMaterial({
      vertexShader: ATMO_VERT, fragmentShader: ATMO_FRAG, uniforms: this.uniforms,
      side: THREE.BackSide, transparent: true, depthWrite: false,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    });
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(6471 / 6371, 160, 80), m);
    this.mesh.renderOrder = 10;
    this.mesh.frustumCulled = false;
    globe.scene.add(this.mesh);
    this.addStars();
    this.makeEnvironment();
  }

  /** the night sky: a sphere around the camera, behind everything else */
  addStars() {
    const tex = new THREE.TextureLoader().load(this.globe.low ? '/earth/sky_4k.jpg' : '/earth/sky.jpg');
    // the map holds display colours (sRGB), written out as they are
    tex.colorSpace = THREE.NoColorSpace;
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.anisotropy = this.globe.maxAniso;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    this.skyUniforms = { tSky: { value: tex }, uGmst: { value: 0 }, uBright: { value: 1 } };
    const m = new THREE.ShaderMaterial({
      vertexShader: SKY_VERT, fragmentShader: SKY_FRAG, uniforms: this.skyUniforms,
      side: THREE.BackSide, depthTest: false, depthWrite: false,
    });
    this.stars = new THREE.Mesh(new THREE.SphereGeometry(150, 96, 48), m);
    this.stars.frustumCulled = false;
    this.stars.renderOrder = -100;
    this.globe.scene.add(this.stars);
  }

  /** the sky's turn: Greenwich sidereal time, in radians */
  setSidereal(gmst) { this.skyUniforms.uGmst.value = gmst; }

  /** a soft sky for image-based light (reflections on water, light on walls); dimmed by night in the materials */
  makeEnvironment() {
    const scene = new THREE.Scene();
    const g = new THREE.SphereGeometry(10, 64, 32);
    const m = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `varying vec3 vP; void main(){ float y = normalize(vP).y;
        vec3 zen = vec3(0.10, 0.25, 0.60), hor = vec3(0.62, 0.74, 0.88), gnd = vec3(0.16, 0.15, 0.13);
        vec3 c = y > 0.0 ? mix(hor, zen, pow(y, 0.6)) : mix(hor * 0.6, gnd, smoothstep(0.0, 0.25, -y));
        gl_FragColor = vec4(c, 1.0); }`,
    });
    scene.add(new THREE.Mesh(g, m));
    const pm = new THREE.PMREMGenerator(this.globe.renderer);
    this.envTarget = pm.fromScene(scene, 0.02);
    this.globe.scene.environment = this.envTarget.texture;
    this.globe.scene.environmentIntensity = 0.85;
    pm.dispose();
  }

  update() {
    // the stars fade in daylight from below
    const cam = this.globe.camera.position, alt = cam.length() - 1;
    const sunUp = cam.clone().normalize().dot(this.globe.shared.uSunDir.value);
    const inAir = Math.max(0, 1 - alt / 0.02);
    this.skyUniforms.uBright.value = THREE.MathUtils.clamp(1 - inAir * THREE.MathUtils.smoothstep(sunUp, -0.15, 0.1), 0, 1);
  }
}
