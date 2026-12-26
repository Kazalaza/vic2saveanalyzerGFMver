// The real Earth: a sphere of radius 1 (= 6371 km), with relief raised EXAG times, Web Mercator
// tiles, and the warp between real places and the game's map (from the server's warp.bin).
import * as THREE from 'three';

export const R_M = 6371000;           // metres per globe radius
export const EXAG = 1.7;              // relief exaggeration
export const M2R = 1 / R_M;
export const MERC_MAX = 85.0511287798;
const DEG = Math.PI / 180;

/** radius of the surface at height h metres */
export const radiusAt = h => 1 + Math.max(h, 0) * EXAG * M2R;

/** unit-sphere direction for [lat, lon]; lon 0 faces +z, north is +y */
export function dirOf(lat, lon, out = new THREE.Vector3()) {
  const la = lat * DEG, lo = lon * DEG;
  return out.set(Math.cos(la) * Math.sin(lo), Math.sin(la), Math.cos(la) * Math.cos(lo));
}
export function latLonOf(v) {
  const l = v.length();
  return [Math.asin(Math.max(-1, Math.min(1, v.y / l))) / DEG, Math.atan2(v.x, v.z) / DEG];
}
/** local east / north / up at a place */
export function frame(lat, lon) {
  const up = dirOf(lat, lon);
  const north = new THREE.Vector3(0, 1, 0).sub(up.clone().multiplyScalar(up.y));
  if (north.lengthSq() < 1e-12) north.set(0, 0, -1);
  north.normalize();
  const east = new THREE.Vector3().crossVectors(north, up).normalize();
  return { up, north, east };
}
/** [lat, lon] moved dx metres east and dy metres north */
export function offsetLL(lat, lon, dx, dy) {
  return [lat + dy / 111195, lon + dx / (111195 * Math.max(0.05, Math.cos(lat * DEG)))];
}
/** great-circle distance in metres */
export function distanceM(a, b) {
  const p1 = a[0] * DEG, p2 = b[0] * DEG, dl = (b[1] - a[1]) * DEG;
  const c = Math.sin(p1) * Math.sin(p2) + Math.cos(p1) * Math.cos(p2) * Math.cos(dl);
  return Math.acos(Math.max(-1, Math.min(1, c))) * R_M;
}

// ---------------------------------------------------------------- Web Mercator tiles

export function tileLon(x, z) { return x / (1 << z) * 360 - 180; }
export function tileLat(y, z) { const n = Math.PI * (1 - 2 * y / (1 << z)); return Math.atan(Math.sinh(n)) / DEG; }
/** fractional tile coordinates of a place at zoom z */
export function tileXY(lat, lon, z) {
  const n = 1 << z, la = Math.max(-MERC_MAX, Math.min(MERC_MAX, lat)) * DEG;
  return [(lon + 180) / 360 * n, (1 - Math.log(Math.tan(la) + 1 / Math.cos(la)) / Math.PI) / 2 * n];
}
/** a tile's width in metres at its centre */
export function tileSizeM(z, y) {
  const lat = tileLat(y + 0.5, z);
  return 2 * Math.PI * R_M * Math.cos(lat * DEG) / (1 << z);
}

// ---------------------------------------------------------------- the warp

export const WARP = { w: 1440, h: 720, data: null, mapW: 5616, mapH: 2160, ids: null, fill: null };

/** real [lat, lon] -> game map pixel [x, y from the south], or null where the game's map does not reach */
export function realToGame(lat, lon) {
  const d = WARP.data;
  if (!d) return null;
  const { w, h } = WARP;
  let r = (90 - lat) / 180 * h - 0.5, c = (lon + 180) / 360 * w - 0.5;
  r = Math.max(0, Math.min(h - 1.001, r));
  const r0 = Math.floor(r), c0 = Math.floor(c), fr = r - r0, fc = c - c0;
  const ca = ((c0 % w) + w) % w, cb = (ca + 1) % w;
  const at = (rr, cc, k) => d[(rr * w + cc) * 2 + k];
  const fix = (a, ref) => a - Math.round((a - ref) / WARP.mapW) * WARP.mapW;   // continuity across the seam
  const x00 = at(r0, ca, 0), x01 = fix(at(r0, cb, 0), x00), x10 = fix(at(r0 + 1, ca, 0), x00), x11 = fix(at(r0 + 1, cb, 0), x00);
  const x = (x00 * (1 - fc) + x01 * fc) * (1 - fr) + (x10 * (1 - fc) + x11 * fc) * fr;
  const y = (at(r0, ca, 1) * (1 - fc) + at(r0, cb, 1) * fc) * (1 - fr) + (at(r0 + 1, ca, 1) * (1 - fc) + at(r0 + 1, cb, 1) * fc) * fr;
  if (y < 0 || y >= WARP.mapH) return null;
  return [((x % WARP.mapW) + WARP.mapW) % WARP.mapW, y];
}

/** the game province under a real place: its own if the game has land there, else the nearest land (fill) */
export function provinceAt(lat, lon, realLand = true) {
  const g = realToGame(lat, lon);
  if (!g || !WARP.ids) return 0;
  const i = (Math.floor(g[1]) * WARP.mapW + Math.floor(g[0])) * 4;
  const own = WARP.ids[i] + 256 * WARP.ids[i + 1], sea = WARP.ids[i + 2] > 127 || own === 0;
  if (!realLand) return own;
  if (!sea) return own;
  return WARP.fill ? WARP.fill[i] + 256 * WARP.fill[i + 1] : 0;
}
