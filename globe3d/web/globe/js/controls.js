// Globe camera: the view centres on a point (lat, lon) on the ground, seen from an altitude above it;
// dragging turns the globe, the wheel zooms toward the cursor, right-drag (or shift-drag) turns and
// tilts the view, and near the ground the camera leans toward the horizon so the land stands up.
// The camera never goes below the terrain.
import * as THREE from 'three';
import { dirOf, latLonOf, frame } from './earth/geo.js';

export const MIN_ALT = 0.00005, MAX_ALT = 5.2;      // in globe radii above the ground (320 m to 33,000 km)

export class GlobeControls {
  constructor(camera, dom) {
    this.camera = camera;
    this.dom = dom;
    this.lat = 30; this.lon = 15; this.alt = 2.6;
    this.heading = 0;            // radians, 0 = north up
    this.extraTilt = 0;          // user tilt on top of the automatic one
    this.vel = { lat: 0, lon: 0 };
    this.fly = null;
    this.dragging = null;
    this.listeners = [];
    this.groundAt = () => 1;     // the radius of the ground at a place (set by the globe)
    dom.addEventListener('pointerdown', e => this.down(e));
    window.addEventListener('pointermove', e => this.move(e));
    window.addEventListener('pointerup', e => this.up(e));
    dom.addEventListener('wheel', e => this.wheel(e), { passive: false });
    dom.addEventListener('contextmenu', e => e.preventDefault());
    window.addEventListener('keydown', e => this.key(e));
    this.update(0);
  }

  onChange(f) { this.listeners.push(f); }

  /** automatic tilt: none from afar, up to about 72 degrees near the ground */
  tilt() {
    const t = THREE.MathUtils.clamp((Math.log(this.alt) - Math.log(0.3)) / (Math.log(MIN_ALT) - Math.log(0.3)), 0, 1);
    return THREE.MathUtils.clamp(Math.pow(t, 1.3) * 1.25 + this.extraTilt, 0, 1.42);
  }

  down(e) {
    if (e.target !== this.dom) return;
    this.fly = null;
    this.dragging = { x: e.clientX, y: e.clientY, rotate: e.button === 2 || e.shiftKey, moved: 0, t: performance.now() };
    this.vel.lat = this.vel.lon = 0;
    this.dom.setPointerCapture?.(e.pointerId);
  }

  move(e) {
    if (!this.dragging) return;
    const dx = e.clientX - this.dragging.x, dy = e.clientY - this.dragging.y;
    this.dragging.x = e.clientX; this.dragging.y = e.clientY;
    this.dragging.moved += Math.abs(dx) + Math.abs(dy);
    if (this.dragging.rotate) {
      this.heading += dx * 0.005;
      this.extraTilt = THREE.MathUtils.clamp(this.extraTilt + dy * 0.004, -0.5, 0.5);
    } else {
      // degrees per pixel at this altitude (looking straight down; tilted views stretch the far ground)
      const k = Math.min(this.alt, 2.5) * 38 / this.dom.clientHeight * 1.05 * (1 + Math.sin(this.tilt()) * 0.6);
      const c = Math.cos(this.heading), s = Math.sin(this.heading);
      const dLat = (dy * c + dx * s) * k, dLon = (-dx * c + dy * s) * k / Math.max(0.2, Math.cos(this.lat * Math.PI / 180));
      this.lat = THREE.MathUtils.clamp(this.lat + dLat, -85, 85);
      this.lon += dLon;
      this.vel.lat = dLat * 60; this.vel.lon = dLon * 60;
    }
    this.changed();
  }

  up() {
    if (!this.dragging) return;
    const d = this.dragging;
    this.dragging = null;
    if (performance.now() - d.t > 60 && d.moved > 3) return;
    this.vel.lat = this.vel.lon = 0;
  }

  wheel(e) {
    e.preventDefault();
    this.fly = null;
    const f = Math.exp(Math.sign(e.deltaY) * Math.min(Math.abs(e.deltaY), 120) * 0.0022);
    const before = this.alt;
    this.alt = THREE.MathUtils.clamp(this.alt * f, MIN_ALT, MAX_ALT);
    // zoom toward the cursor: move the centre part of the way to the point under it
    if (f < 1 && this.pickLatLon) {
      const p = this.pickLatLon(e.clientX, e.clientY);
      if (p) {
        const w = 1 - this.alt / before;
        this.lat += (p[0] - this.lat) * w * 0.9;
        let dl = p[1] - this.lon;
        dl = ((dl + 540) % 360) - 180;
        this.lon += dl * w * 0.9;
      }
    }
    this.changed();
  }

  key(e) {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
    const step = Math.min(this.alt, 2) * 8;
    if (e.key === 'ArrowLeft') this.lon -= step;
    else if (e.key === 'ArrowRight') this.lon += step;
    else if (e.key === 'ArrowUp') this.lat = Math.min(85, this.lat + step);
    else if (e.key === 'ArrowDown') this.lat = Math.max(-85, this.lat - step);
    else if (e.key === '+' || e.key === '=') this.alt = Math.max(MIN_ALT, this.alt * 0.8);
    else if (e.key === '-') this.alt = Math.min(MAX_ALT, this.alt * 1.25);
    else if (e.key === 'q') this.heading -= 0.1;
    else if (e.key === 'e') this.heading += 0.1;
    else return;
    this.changed();
  }

  zoomBy(f) { this.flyTo(this.lat, this.lon, THREE.MathUtils.clamp(this.alt * f, MIN_ALT, MAX_ALT), 0.6); }

  /** Smoothly flies to a place. */
  flyTo(lat, lon, alt = this.alt, seconds = 1.6) {
    let dl = lon - this.lon;
    dl = ((dl + 540) % 360) - 180;
    const arc = Math.hypot(lat - this.lat, dl);
    const peak = Math.max(alt, this.alt, Math.min(2.2, arc / 40));
    this.fly = { t: 0, d: seconds, from: [this.lat, this.lon, this.alt], to: [lat, this.lon + dl, alt], peak };
    this.vel.lat = this.vel.lon = 0;
  }

  changed() { for (const f of this.listeners) f(); }

  update(dt) {
    if (this.fly) {
      const f = this.fly;
      f.t += dt / f.d;
      const t = Math.min(1, f.t), s = t * t * (3 - 2 * t);
      this.lat = f.from[0] + (f.to[0] - f.from[0]) * s;
      this.lon = f.from[1] + (f.to[1] - f.from[1]) * s;
      // rise toward the peak altitude mid-flight, then descend (in log space)
      const la = Math.log(f.from[2]) + (Math.log(f.to[2]) - Math.log(f.from[2])) * s;
      const lift = Math.sin(Math.PI * s) * Math.max(0, Math.log(f.peak) - Math.max(Math.log(f.from[2]), Math.log(f.to[2])));
      this.alt = Math.exp(la + lift);
      if (t >= 1) this.fly = null;
      this.changed();
    } else if (!this.dragging && (Math.abs(this.vel.lat) + Math.abs(this.vel.lon)) > 1e-5) {
      this.lat = THREE.MathUtils.clamp(this.lat + this.vel.lat * dt, -85, 85);
      this.lon += this.vel.lon * dt;
      const damp = Math.exp(-dt * 3.2);
      this.vel.lat *= damp; this.vel.lon *= damp;
      this.changed();
    }
    this.lon = ((this.lon + 540) % 360) - 180;
    // place the camera: above the ground at the target, leaning back along the heading
    const { up, north, east } = frame(this.lat, this.lon);
    const ahead = north.clone().multiplyScalar(Math.cos(this.heading)).add(east.clone().multiplyScalar(Math.sin(this.heading)));
    const tilt = this.tilt();
    const g = this.groundAt(this.lat, this.lon);
    const target = up.clone().multiplyScalar(g);
    const pos = target.clone().addScaledVector(up, Math.cos(tilt) * this.alt).addScaledVector(ahead, -Math.sin(tilt) * this.alt);
    // keep above the ground under the camera itself
    const [cl, co] = latLonOf(pos);
    const floor = this.groundAt(cl, co) + Math.max(this.alt * 0.25, 25 / 6371000);
    if (pos.length() < floor) pos.setLength(floor);
    this.camera.position.copy(pos);
    this.camera.up.copy(up.clone().multiplyScalar(Math.sin(tilt)).add(ahead.clone().multiplyScalar(Math.cos(tilt))).normalize());
    this.camera.lookAt(target);
    const camAlt = Math.max(pos.length() - this.groundAt(cl, co), 1e-6);
    // the far plane at the horizon of the air (the ground, the sky's shell and what stands on them all lie
    // within it), so that the depth buffer's precision goes to what is in view
    const D = pos.length();
    this.camera.near = Math.max(2e-7, camAlt * 0.06);
    this.camera.far = Math.sqrt(Math.max(0, D * D - 1)) + 0.19 + Math.min(D, 4) * 0.02;
    this.camera.updateProjectionMatrix();
    this.camera.updateMatrixWorld();   // so labels placed this frame use this frame's view
    this.target = target;
  }

  get center() { return [this.lat, this.lon]; }
}

/** The point of a sphere under a screen position, as [lat, lon], or null. */
export function pickSphere(camera, dom, clientX, clientY, radius = 1) {
  const rect = dom.getBoundingClientRect();
  const ndc = new THREE.Vector2(((clientX - rect.left) / rect.width) * 2 - 1, -((clientY - rect.top) / rect.height) * 2 + 1);
  const ray = new THREE.Raycaster();
  ray.setFromCamera(ndc, camera);
  const o = ray.ray.origin, d = ray.ray.direction;
  const b = o.dot(d), c = o.dot(o) - radius * radius;
  const disc = b * b - c;
  if (disc < 0) return null;
  const t = -b - Math.sqrt(disc);
  if (t < 0) return null;
  return latLonOf(o.clone().add(d.clone().multiplyScalar(t)));
}

export { dirOf };
