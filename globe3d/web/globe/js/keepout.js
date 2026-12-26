// Where things stand, so that nothing is built through anything else: each layer that puts something
// on the ground (towns, camps, works, fields, landmarks) tells this registry the circles it takes, and
// the railways their lines; trees, camps and herds then keep clear of them all.
import * as THREE from 'three';
import { dirOf, M2R } from './earth/geo.js';

export class KeepOut {
  constructor() {
    this.providers = [];          // (centre, radius) => [{dir, r}] (radians)
    this.lineProviders = [];      // (centre, radius) => [{a: Vector3, b: Vector3, w: metres}]
  }

  /** kind: what the provider keeps (town, landmark, camp, rgo, station, rail), so a tester can leave some out */
  register(fn, kind = 'other') { this.providers.push([fn, kind]); }
  registerLines(fn, kind = 'rail') { this.lineProviders.push([fn, kind]); }

  /** the circles taken near a place (unit vector), within `radius` radians (only of the kinds given, if any) */
  near(centre, radius, kinds = null) {
    const out = [];
    for (const [f, k] of this.providers) if (!kinds || kinds.includes(k)) for (const c of f(centre, radius) || []) out.push(c);
    return out;
  }

  /** the lines (tracks, roads) near a place, as segments of unit vectors with their half-widths in metres */
  linesNear(centre, radius, kinds = null) {
    const out = [];
    for (const [f, k] of this.lineProviders) if (!kinds || kinds.includes(k)) for (const l of f(centre, radius) || []) out.push(l);
    return out;
  }

  /**
   * A fast test for many points in one area: builds a grid over the circles and lines near `centre`
   * and returns blocked(v) for unit vectors v (true if v falls in a circle, or within a line's width).
   */
  tester(centre, radius, extraM = 0, kinds = null) {
    const circles = this.near(centre, radius, kinds), lines = this.linesNear(centre, radius, kinds);
    if (!circles.length && !lines.length) return () => false;
    const tmp = new THREE.Vector3(), ab = new THREE.Vector3();
    const extra = extraM * M2R;
    return v => {
      for (const c of circles) if (c.dir.angleTo(v) < c.r + extra) return true;
      for (const l of lines) {
        // distance from v to the chord a-b (the segments are short: the chord is the arc)
        ab.subVectors(l.b, l.a);
        const t = THREE.MathUtils.clamp(tmp.subVectors(v, l.a).dot(ab) / Math.max(1e-30, ab.lengthSq()), 0, 1);
        tmp.copy(l.a).addScaledVector(ab, t);
        if (tmp.distanceTo(v) < l.w * M2R + extra) return true;
      }
      return false;
    };
  }
}

export function circleAt(lat, lon, metres) { return { dir: dirOf(lat, lon), r: metres * M2R }; }
