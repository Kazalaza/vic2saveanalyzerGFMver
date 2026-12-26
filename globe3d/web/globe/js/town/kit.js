// The kit the towns are built with: batches of instanced unit shapes (a column-major matrix and a
// colour each), and a site: a town's frame on the ground, in metres east and north of its middle, that
// sets every part on its own ground, reaching down into it so that nothing floats where the land falls.
import * as THREE from 'three';
import { frame, latLonOf, M2R } from '../earth/geo.js';
import { SHAPE_NAMES } from '../buildings.js';

export const FOOTING = 6.8;          // metres of foundation below the ground (two storeys: the windows keep to the floors)

export const pick = (R, a) => a[Math.floor(R() * a.length) % a.length];
export const lerp = (a, b, t) => a + (b - a) * t;

/** growable arrays of instances of one shape */
export class Parts {
  constructor() { this.m = new Float32Array(128 * 16); this.c = new Float32Array(128 * 3); this.n = 0; }
  grow() {
    const m = new Float32Array(this.m.length * 2); m.set(this.m); this.m = m;
    const c = new Float32Array(this.c.length * 2); c.set(this.c); this.c = c;
  }
}

export class Batch {
  constructor() { this.parts = {}; for (const k of SHAPE_NAMES) this.parts[k] = new Parts(); this.smoke = []; this.extra = []; }
  get count() { let n = 0; for (const k of SHAPE_NAMES) n += this.parts[k].n; return n; }
}

/** one town's frame on the ground, in metres; parts are placed relative to its origin (for precision) */
export class Site {
  constructor(lat, lon, globe) {
    const f = frame(lat, lon);
    this.lat = lat; this.lon = lon;
    this.up = f.up; this.E = f.east; this.N = f.north;
    this.globe = globe;
    this.origin = this.up.clone().multiplyScalar(globe.groundAt(lat, lon));
    this.col = new THREE.Color();
    this.v = new THREE.Vector3();
  }
  /** the unit vector at (dx, dy) metres east and north */
  dirAt(dx, dy, out = new THREE.Vector3()) {
    return out.copy(this.up).addScaledVector(this.E, dx * M2R).addScaledVector(this.N, dy * M2R).normalize();
  }
  /** the ground at (dx, dy): its direction, radius and whether it is water; null over water unless allowed */
  place(dx, dy, allowSea = false) {
    const dir = this.dirAt(dx, dy);
    const [lat, lon] = latLonOf(dir);
    const g = this.globe;
    const sea = !g.isLand(lat, lon);
    if (sea && !allowSea) return null;
    // (on the water as drawn, which over the flats of an estuary lies a little above the sea's level)
    return { dir, r: g.groundAt(lat, lon), sea, lat, lon, x: dx, y: dy };
  }
  /** whether the ground at (dx, dy) is land */
  dry(dx, dy) {
    const [lat, lon] = latLonOf(this.dirAt(dx, dy, this.v));
    return this.globe.isFirmLand(lat, lon);
  }
  /** the ground's height (metres) at (dx, dy) */
  height(dx, dy) {
    const [lat, lon] = latLonOf(this.dirAt(dx, dy, this.v));
    return this.globe.heightAt(lat, lon);
  }
  /**
   * A part at base b, offset (ox, oy) metres from it, raised z metres, sized (sx, sy, sz), turned rot.
   * A part standing on the ground (z = 0) reaches `footing` metres down into it.
   */
  put(batch, kind, b, ox, oy, z, sx, sy, sz, rot, colour, footing = FOOTING) {
    const P = batch.parts[kind];
    if (P.n * 16 >= P.m.length) P.grow();
    const c = Math.cos(rot), s = Math.sin(rot);
    const E = this.E, N = this.N, U = b.dir, O = this.origin;
    const ex = (E.x * c + N.x * s) * M2R, ey = (E.y * c + N.y * s) * M2R, ez = (E.z * c + N.z * s) * M2R;
    const nx = (N.x * c - E.x * s) * M2R, ny = (N.y * c - E.y * s) * M2R, nz = (N.z * c - E.z * s) * M2R;
    const foot = z === 0 && !b.sea ? footing : 0;
    const base = b.r + (z - foot) * M2R;
    const h = (sz + foot) * M2R;
    const m = P.m, o = P.n * 16;
    m[o] = ex * sx; m[o + 1] = ey * sx; m[o + 2] = ez * sx; m[o + 3] = 0;
    m[o + 4] = nx * sy; m[o + 5] = ny * sy; m[o + 6] = nz * sy; m[o + 7] = 0;
    m[o + 8] = U.x * h; m[o + 9] = U.y * h; m[o + 10] = U.z * h; m[o + 11] = 0;
    m[o + 12] = U.x * base + (E.x * ox + N.x * oy) * M2R - O.x;
    m[o + 13] = U.y * base + (E.y * ox + N.y * oy) * M2R - O.y;
    m[o + 14] = U.z * base + (E.z * ox + N.z * oy) * M2R - O.z;
    m[o + 15] = 1;
    this.col.set(colour);
    P.c[P.n * 3] = this.col.r; P.c[P.n * 3 + 1] = this.col.g; P.c[P.n * 3 + 2] = this.col.b;
    P.n++;
  }
  /** smoke from a chimney top (in world coordinates: the smoke shader finds "up" from them) */
  smoke(batch, b, ox, oy, z, R, n = 7) {
    const base = b.r + z * M2R;
    const p = b.dir.clone().multiplyScalar(base).addScaledVector(this.E, ox * M2R).addScaledVector(this.N, oy * M2R);
    for (let i = 0; i < n; i++) batch.smoke.push(p.x, p.y, p.z, (i + R()) / n);
  }
}

/**
 * A local frame within a site: a building's own axes (u along its front, v into it), turned rot about
 * (x, y). Its `put` takes the part's offset in the building's frame, so a house is written once.
 */
export class Frame {
  constructor(site, batch, b, x, y, rot, footing = FOOTING) {
    this.site = site; this.batch = batch; this.b = b; this.x = x; this.y = y; this.rot = rot;
    this.c = Math.cos(rot); this.s = Math.sin(rot); this.footing = footing;
  }
  at(u, v) { return [this.x + this.c * u - this.s * v, this.y + this.s * u + this.c * v]; }
  put(kind, u, v, z, sx, sy, sz, colour, drot = 0) {
    const [ox, oy] = this.at(u, v);
    this.site.put(this.batch, kind, this.b, ox - this.b.x, oy - this.b.y, z, sx, sy, sz, this.rot + drot, colour, this.footing);
  }
  smoke(u, v, z, R) { const [ox, oy] = this.at(u, v); this.site.smoke(this.batch, this.b, ox - this.b.x, oy - this.b.y, z, R); }
}

/**
 * A frame for a large complex (a fort, a works, a naval base's yards): each part is set on the ground
 * at its own place rather than at the middle's, so that across a slope nothing is buried in the rise
 * or left standing out over the fall (parts stacked at one place share its ground).
 */
export class GroundFrame extends Frame {
  constructor(site, batch, b, x, y, rot, footing = FOOTING) {
    super(site, batch, b, x, y, rot, footing);
    this.cache = new Map();
  }
  baseAt(ox, oy) {
    const k = Math.round(ox * 2) + ',' + Math.round(oy * 2);
    let b = this.cache.get(k);
    if (b === undefined) { b = this.site.place(ox, oy); this.cache.set(k, b); }
    return b;
  }
  put(kind, u, v, z, sx, sy, sz, colour, drot = 0) {
    const [ox, oy] = this.at(u, v);
    const b = this.baseAt(ox, oy);
    // a part over the water (a quay's edge) keeps the frame's own ground, if the frame allows it
    if (!b) { if (this.overWater) this.site.put(this.batch, kind, this.b, ox - this.b.x, oy - this.b.y, z, sx, sy, sz, this.rot + drot, colour, this.footing); return; }
    this.site.put(this.batch, kind, b, 0, 0, z, sx, sy, sz, this.rot + drot, colour, this.footing);
  }
}
