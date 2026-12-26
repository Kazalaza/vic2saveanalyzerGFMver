// Ships for the globe's seas: hulls lofted from their sections (a fine bow, a full stern, the sheer of
// the deck), with masts, yards and sails or funnels and turrets as the years go, set in the water at
// their draught, rolling and pitching a little, each with the white water of its passage: the foam
// along its waterline and the wake streaming astern in the Kelvin wedge. Shared by the trade convoys,
// the fleets and the harbours. Model space: metres, x forward, y to port, z up, the waterline at z = 0.
import * as THREE from 'three';
import { ModelBuilder } from './buildings.js';

// ---------------------------------------------------------------------------- the hull

/**
 * A hull of length L, beam B and depth D (keel to deck at the middle), of which `draft` below the
 * water: sections every few metres, round-bilged, pointed at the bow, fuller at the stern, the deck
 * rising fore and aft. Returns a closed geometry (sides, deck and bottom).
 */
export function hullGeometry(L, B, D, draft, { bow = 0.18, stern = 0.12, sheer = 0.06, tumble = 0.08 } = {}) {
  const NS = 22, NR = 7;                       // sections along, points down each side
  const pos = [];
  const sec = [];
  for (let i = 0; i <= NS; i++) {
    const t = i / NS;                           // 0 stern .. 1 bow
    const x = (t - 0.5) * L;
    // half-beam along the length: full amidships, drawn in to a point at the bow, a transom aft
    let w;
    if (t > 1 - bow) { const k = (1 - t) / bow; w = Math.sin(k * Math.PI / 2) ** 0.85; }
    else if (t < stern) { const k = t / stern; w = 0.55 + 0.45 * Math.sin(k * Math.PI / 2); }
    else w = 1;
    const half = B / 2 * w;
    // the deck rises towards the ends (sheer); the keel rises at the bow (the forefoot)
    const deck = D - draft + sheer * D * (2 * (t - 0.5)) ** 2 * (t > 0.5 ? 1.4 : 1);
    const keel = -draft * (t > 0.88 ? Math.max(0.15, (1 - t) / 0.12) : 1);
    const pts = [];
    for (let k = 0; k <= NR; k++) {
      const a = k / NR;                         // 0 deck edge .. 1 keel
      const z = deck + (keel - deck) * a;
      // the section: straight sides, a round bilge, tumbled in a little at the deck
      const bilge = a > 0.55 ? Math.cos((a - 0.55) / 0.45 * Math.PI / 2) : 1;
      const tum = a < 0.25 ? 1 - tumble * (0.25 - a) / 0.25 : 1;
      pts.push([x, half * bilge * tum, z]);
    }
    sec.push(pts);
  }
  const tri = (a, b, c) => pos.push(...a, ...b, ...c);
  for (let i = 0; i < NS; i++) {
    const s0 = sec[i], s1 = sec[i + 1];
    for (let k = 0; k < NR; k++) {
      for (const side of [1, -1]) {
        const a = [s0[k][0], s0[k][1] * side, s0[k][2]], b = [s1[k][0], s1[k][1] * side, s1[k][2]];
        const c = [s1[k + 1][0], s1[k + 1][1] * side, s1[k + 1][2]], d = [s0[k + 1][0], s0[k + 1][1] * side, s0[k + 1][2]];
        if (side > 0) { tri(a, d, b); tri(b, d, c); } else { tri(a, b, d); tri(b, c, d); }
      }
    }
    // the deck
    const p0 = s0[0], p1 = s1[0];
    tri([p0[0], -p0[1], p0[2]], [p1[0], p1[1], p1[2]], [p0[0], p0[1], p0[2]]);
    tri([p0[0], -p0[1], p0[2]], [p1[0], -p1[1], p1[2]], [p1[0], p1[1], p1[2]]);
  }
  // the transom
  const st = sec[0];
  for (let k = 0; k < NR; k++) {
    tri([st[k][0], st[k][1], st[k][2]], [st[k + 1][0], st[k + 1][1], st[k + 1][2]], [st[k][0], -st[k][1], st[k][2]]);
    tri([st[k][0], -st[k][1], st[k][2]], [st[k + 1][0], st[k + 1][1], st[k + 1][2]], [st[k + 1][0], -st[k + 1][1], st[k + 1][2]]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return smoothNormals(g, 55);
}

/**
 * Shades a faceted geometry smooth: each vertex takes the mean normal of the faces meeting at its
 * place whose normals lie within `angle` degrees of its own face's (so the edges of the deck stay sharp).
 */
export function smoothNormals(g, angle = 50) {
  const p = g.getAttribute('position'), n = g.getAttribute('normal');
  const cos = Math.cos(angle * Math.PI / 180);
  const at = new Map();
  const key = i => Math.round(p.getX(i) * 100) + ',' + Math.round(p.getY(i) * 100) + ',' + Math.round(p.getZ(i) * 100);
  for (let i = 0; i < p.count; i++) { const k = key(i); let l = at.get(k); if (!l) at.set(k, l = []); l.push(i); }
  const out = new Float32Array(p.count * 3);
  for (const l of at.values())
    for (const i of l) {
      let x = 0, y = 0, z = 0;
      const nx = n.getX(i), ny = n.getY(i), nz = n.getZ(i);
      for (const j of l) {
        const mx = n.getX(j), my = n.getY(j), mz = n.getZ(j);
        if (nx * mx + ny * my + nz * mz >= cos) { x += mx; y += my; z += mz; }
      }
      const len = Math.hypot(x, y, z) || 1;
      out[i * 3] = x / len; out[i * 3 + 1] = y / len; out[i * 3 + 2] = z / len;
    }
  g.setAttribute('normal', new THREE.BufferAttribute(out, 3));
  return g;
}

/** a sail: a square sail bellied forward a little, of width w and height h, its middle at (x, z) */
function sailGeometry(w, h, belly = 0.12) {
  const g = new THREE.PlaneGeometry(1, 1, 6, 4);
  const p = g.getAttribute('position');
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i), v = p.getY(i);
    const bulge = belly * (1 - (2 * u) ** 2) * (1 - (2 * v) ** 2 * 0.6);
    p.setXYZ(i, bulge * w, u * w, v * h);
  }
  g.computeVertexNormals();
  return g;
}

/** paints a part of a hull: everything below z0 in one colour (the bottom), the rest in another */
function hullPart(M, geom, top, bottom, line) {
  const below = geom.clone(), above = geom.clone();
  // two copies, each with its own colour (the builder colours by part): the bottom is the copy whose
  // upper vertices are pressed down to the boot-top line, the topsides the copy pressed up to it
  const pb = below.getAttribute('position'), pa = above.getAttribute('position');
  for (let i = 0; i < pb.count; i++) { if (pb.getZ(i) > line) pb.setZ(i, line); if (pa.getZ(i) < line) pa.setZ(i, line); }
  below.computeVertexNormals(); above.computeVertexNormals();
  smoothNormals(below, 55); smoothNormals(above, 55);
  M.add(below, 0, 0, 0, 1, 1, 1, bottom);
  M.add(above, 0, 0, 0, 1, 1, 1, top);
}

// ---------------------------------------------------------------------------- the ships

const CANVAS = '#ece6d6', TAR = '#2c2420', MAST = '#3a2a20';

function rig(M, x, deckZ, h, yard, courses, sail = CANVAS) {
  M.add('cyl', x, 0, deckZ, 0.6, 0.6, h, MAST);
  let z = deckZ + h * 0.2, w = yard;
  for (let k = 0; k < courses; k++) {
    const sh = h * (k === 0 ? 0.24 : 0.2);
    M.add('box', x, 0, z + sh * 0.98, 0.35, w * 1.04, 0.35, MAST);                        // the yard
    M.add(sailGeometry(w, sh * 0.92), x + 0.4, 0, z + sh * 0.5, 1, 1, 1, sail);
    z += sh + 0.4; w *= 0.78;
  }
}

/** a merchant ship under sail: a barque of some forty metres */
export function merchantSail(M) {
  hullPart(M, hullGeometry(40, 10, 7, 3, { bow: 0.22, stern: 0.14 }), '#2e2620', '#5b4230', -0.2);
  M.add('box', 0, 0, 3.8, 39, 10.2, 0.6, '#cfc3a8');                                  // the painted band
  M.add('box', -16, 0, 4.0, 7, 8.4, 2.2, '#4a3426');                                  // the poop
  M.beam([20, 0, 4.4], [29, 0, 8.5], 0.55, MAST);                                     // the bowsprit
  rig(M, 11, 4.2, 30, 16, 3);
  rig(M, -1, 4.2, 33, 17, 3);
  M.add('cyl', -12, 0, 4.2, 0.55, 0.55, 24, MAST);
  M.add(sailGeometry(1, 1, 0.05).rotateZ(Math.PI / 2).scale(9, 1, 9), -15.5, 0, 12, 1, 1, 1, CANVAS);      // the spanker
}

/** a steamer: an iron screw steamer with a tall funnel (auxiliary sails before the 1880s) */
export function merchantSteam(M, year) {
  hullPart(M, hullGeometry(78, 11.5, 9, 4, { bow: 0.16, stern: 0.1, sheer: 0.04 }), '#1d1d20', '#7a2a20', 0.2);
  M.add('box', -4, 0, 5.0, 30, 8.6, 3.0, '#e6dfcf');                                    // the deckhouse
  M.add('box', -4, 0, 8.0, 14, 6.8, 2.0, '#e6dfcf');
  M.add('box', 2.5, 0, 10.0, 3.5, 11, 1.4, '#d8d0c0');                                  // the bridge
  M.add('cyl', -2, 0, 8.0, 3.6, 3.6, 11, '#c8602a');                                    // the funnel, a black top
  M.add('cyl', -2, 0, 19.0, 3.7, 3.7, 2.0, '#151515');
  M.add('cyl', 24, 0, 5.0, 0.6, 0.6, 24, MAST);
  M.add('cyl', -28, 0, 5.0, 0.6, 0.6, 20, MAST);
  if (year < 1885) { rig(M, 24, 5, 24, 12, 2); rig(M, -28, 5, 20, 10, 1); }
}

/** a ship of the line: a two-decker of the sailing navy */
export function shipOfTheLine(M) {
  hullPart(M, hullGeometry(56, 15, 12, 6, { bow: 0.2, stern: 0.16, tumble: 0.18 }), '#2a2220', '#5b4230', -0.3);
  M.add('box', 0, 0, 1.0, 54, 15.2, 1.0, '#d8b860');                                   // the gun decks' bands
  M.add('box', 0, 0, 3.8, 53, 14.6, 0.9, '#d8b860');
  M.add('box', -23, 0, 6.0, 9, 12.4, 3.8, '#2a2220');                                   // the quarterdeck
  M.beam([28, 0, 6.5], [40, 0, 12], 0.8, MAST);
  rig(M, 16, 6, 44, 22, 3);
  rig(M, 0, 6, 50, 24, 3);
  rig(M, -15, 6, 38, 18, 3);
}

/** an ironclad of the 1860s and 1870s: a broadside or turret ship, still masted */
export function ironclad(M, year) {
  hullPart(M, hullGeometry(95, 18, 10, 7, { bow: 0.12, stern: 0.08, sheer: 0.02, tumble: 0.05 }), '#4e5258', '#6a2a20', -0.4);
  M.add('box', 0, 0, 3.0, 52, 14, 3.6, '#5e6268');                                       // the battery
  M.add('cyl', 18, 0, 3.0, 5, 5, 3.6, '#44484e');
  M.add('cyl', -18, 0, 3.0, 5, 5, 3.6, '#44484e');
  M.add('cyl', 4, 0, 6.6, 2.2, 2.2, 9, '#3a3a3c');
  M.add('cyl', -6, 0, 6.6, 2.2, 2.2, 9, '#3a3a3c');
  if (year < 1880) { rig(M, 30, 3, 30, 14, 2); rig(M, -32, 3, 26, 12, 1); }
  else M.add('cyl', 0, 0, 6.6, 0.8, 0.8, 22, '#3a3a3c');
}

/** a battleship of the 1890s and after: turrets fore and aft, two funnels, fighting tops */
export function battleship(M, year) {
  const L = year >= 1906 ? 160 : 120, B = L * 0.16;
  hullPart(M, hullGeometry(L, B, 13, 8, { bow: 0.12, stern: 0.08, sheer: 0.03 }), '#6c7177', '#5a2620', -0.3);
  M.add('box', 0, 0, 5.0, L * 0.45, B * 0.62, 5, '#787d83');                             // the superstructure
  M.add('box', L * 0.18, 0, 10.0, 10, B * 0.4, 4, '#8a8f95');                            // the bridge
  for (const x of year >= 1906 ? [0.36, 0.22, -0.26, -0.38] : [0.34, -0.34]) {
    M.add('cyl', x * L, 0, 5.0, B * 0.19, B * 0.19, 3.2, '#5c6167');                       // a turret
    M.add('box', x * L + Math.sign(x) * B * 0.3, 0, 6.6, B * 0.45, 0.8, 0.8, '#3e4246');   // its guns
  }
  for (const x of [0.06, -0.08]) M.add('cyl', x * L, 0, 10, 5.2, 5.2, 13, '#4a4e54');
  M.add('cyl', L * 0.2, 0, 14, 0.8, 0.8, 26, '#3a3a3c').cyl(-L * 0.2, 0, 10, 0.4, 24, '#3a3a3c');
}

/** a frigate: a single-decked sailing warship, lighter and faster than a ship of the line */
export function frigate(M) {
  hullPart(M, hullGeometry(48, 12.5, 9.5, 5, { bow: 0.22, stern: 0.15, tumble: 0.12 }), '#22201e', '#5b4230', -0.3);
  M.add('box', 0, 0, 2.6, 46, 12.7, 0.9, '#d8c070');                                    // the single gun deck's band
  M.add('box', -20, 0, 4.6, 7, 10.4, 2.4, '#22201e');
  M.beam([24, 0, 5], [35, 0, 10], 0.7, MAST);
  rig(M, 13, 4.6, 38, 19, 3);
  rig(M, 0, 4.6, 42, 20, 3);
  rig(M, -12, 4.6, 32, 15, 2);
}

/** a monitor: an armoured raft barely above the water, one or two turrets, a little pilot house and a stack */
export function monitor(M, year) {
  const L = year >= 1880 ? 80 : 60;
  hullPart(M, hullGeometry(L, 15, 4.5, 3.8, { bow: 0.08, stern: 0.06, sheer: 0.0, tumble: 0.0 }), '#3c4046', '#3c4046', 0.2);
  for (const x of year >= 1880 ? [0.24, -0.24] : [0.02]) {
    M.add('cyl', x * L, 0, 0.7, 6.4, 6.4, 3.4, '#2e3236');                                // the revolving turret
    M.add('box', x * L + Math.sign(x || 1) * 6, 0, 2.2, 5, 0.9, 0.9, '#1e2022');            // its two guns
    M.add('box', x * L + Math.sign(x || 1) * 6, 1.6, 2.2, 5, 0.9, 0.9, '#1e2022');
  }
  M.add('box', L * 0.12, 0, 0.7, 2.6, 2.6, 2.2, '#2e3236');                                 // the pilot house
  M.add('cyl', -L * 0.12, 0, 0.7, 1.4, 1.4, 4.5, '#1e2022');                                // the stack
}

/** a commerce raider or a cruiser: a long, fine-lined steam warship, two raked funnels, light guns, schooner masts */
export function cruiser(M, year) {
  const L = year >= 1890 ? 110 : 85, B = L * 0.13;
  hullPart(M, hullGeometry(L, B, 9, 5.5, { bow: 0.16, stern: 0.1, sheer: 0.03 }), year >= 1890 ? '#8a8f95' : '#1f2124', '#6a2a20', -0.2);
  M.add('box', 0, 0, 3.6, L * 0.32, B * 0.6, 3, year >= 1890 ? '#9aa0a6' : '#e2dccd');
  M.add('box', L * 0.2, 0, 6.6, 6, B * 0.5, 2.4, '#d8d2c4');                                  // the bridge
  for (const x of [0.06, -0.08]) M.add('cyl', x * L, 0, 6.6, 2.4, 2.4, 10, '#2a2a2c');
  for (const x of [0.3, -0.3]) M.add('cyl', x * L, 0, 3.6, 1.6, 1.6, 1.8, '#5c6167').add('box', x * L + Math.sign(x) * 3, 0, 4.4, 4.5, 0.5, 0.5, '#3e4246');
  for (const sd of [1, -1]) for (const x of [0.14, -0.18]) M.add('box', x * L, sd * B * 0.42, 3.8, 3.2, 0.5, 0.5, '#3e4246');
  M.add('cyl', L * 0.26, 0, 3.6, 0.6, 0.6, year >= 1890 ? 20 : 26, MAST).add('cyl', -L * 0.24, 0, 3.6, 0.6, 0.6, year >= 1890 ? 17 : 23, MAST);
  if (year < 1885) rig(M, L * 0.26, 3.6, 24, 11, 2);
}

/** a dreadnought: the all-big-gun battleship, five twin turrets on the centre line, tripod masts */
export function dreadnought(M) {
  const L = 160, B = 26;
  hullPart(M, hullGeometry(L, B, 14, 8.5, { bow: 0.12, stern: 0.08, sheer: 0.03 }), '#6c7177', '#5a2620', -0.3);
  M.add('box', 0, 0, 5.5, L * 0.42, B * 0.56, 5, '#787d83');
  M.add('box', L * 0.2, 0, 10.5, 12, B * 0.42, 5, '#8a8f95');
  for (const x of [0.38, 0.25, 0.02, -0.25, -0.38]) {
    M.add('cyl', x * L, 0, 5.5, B * 0.2, B * 0.2, 3.6, '#5c6167');
    for (const sd of [-0.9, 0.9]) M.add('box', x * L + Math.sign(x || 1) * B * 0.34, sd, 7.4, B * 0.5, 0.8, 0.8, '#3e4246');
  }
  for (const x of [0.1, -0.1]) M.add('cyl', x * L, 0, 10.5, 5.6, 5.6, 14, '#4a4e54');
  // the tripod masts with their spotting tops
  for (const x of [0.15, -0.16]) {
    for (const [dx, dy] of [[0, 0], [-4, 3], [-4, -3]]) M.beam([x * L + dx, dy, 10], [x * L, 0, 38], 0.8, '#3a3a3c');
    M.add('box', x * L, 0, 37, 5, 5, 3, '#5a5e64');
  }
}

/** a small coastal craft: a fishing smack or a lighter */
export function smallCraft(M) {
  hullPart(M, hullGeometry(14, 4.5, 2.6, 1.3, { bow: 0.3, stern: 0.2 }), '#3a2e26', '#6a4a30', 0);
  M.add('cyl', 1.5, 0, 1.3, 0.25, 0.25, 11, MAST);
  M.add(sailGeometry(5, 7, 0.08), 0.5, 0, 5.8, 1, 1, 1, '#c8b898');
}

const MODELS = { sail: merchantSail, steam: merchantSteam, line: shipOfTheLine, iron: ironclad, battle: battleship, smack: smallCraft,
  frigate, monitor, cruiser, dread: dreadnought };
/** length and beam of each ship (for its wake and for keeping it off the land) */
export const SHIP_SIZE = { sail: [44, 10], steam: [82, 11.5], line: [62, 15], iron: [98, 18], battle: [140, 24], smack: [15, 4.5],
  frigate: [52, 12.5], monitor: [70, 15], cruiser: [100, 13], dread: [164, 26] };

/**
 * The model of a ship of the save by its unit type (the game's and the mods' names): a man-of-war is a
 * ship of the line, a frigate a frigate, an ironclad, a monitor, a commerce raider or cruiser, a
 * battleship, a dreadnought, and the transports a clipper or a steamer.
 */
export function shipKindOf(type, year) {
  const t = String(type || '').toLowerCase();
  if (/dread/.test(t)) return 'dread';
  if (/battleship|pre_?dread/.test(t)) return 'battle';
  if (/monitor/.test(t)) return 'monitor';
  if (/ironclad/.test(t)) return 'iron';
  if (/raider|cruiser|corvette/.test(t)) return 'cruiser';
  if (/frigate/.test(t)) return 'frigate';
  if (/man_?o_?war|manowar|line/.test(t)) return 'line';
  if (/clipper|sail/.test(t)) return 'sail';
  if (/steamer|transport|steam/.test(t)) return 'steam';
  return warshipOf(year);
}

export function shipGeometries(year) {
  const out = {};
  for (const [k, f] of Object.entries(MODELS)) { const M = new ModelBuilder(); f(M, year); out[k] = M.build(); }
  if (year >= 1906) SHIP_SIZE.battle = [164, 26];
  return out;
}

/** the warship of a year */
export function warshipOf(year) { return year >= 1890 ? 'battle' : year >= 1860 ? 'iron' : 'line'; }

// ---------------------------------------------------------------------------- white water

const WAKE_VERT = /* glsl */`
#include <common>
#include <logdepthbuf_pars_vertex>
attribute vec4 aWake;            // speed (0..1), phase, length factor, kind (0 wake, 1 waterline foam)
varying vec2 vUv; varying vec4 vW;
void main() {
  vUv = uv; vW = aWake;
  vec4 wp = modelMatrix * instanceMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * viewMatrix * wp;
  #include <logdepthbuf_vertex>
}`;
const WAKE_FRAG = /* glsl */`
#include <common>
#include <logdepthbuf_pars_fragment>
uniform float uTime;
varying vec2 vUv; varying vec4 vW;
float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
void main() {
  float a;
  vec2 fw = fwidth(vUv);
  float fine = 1.0 - smoothstep(0.02, 0.08, max(fw.x, fw.y));
  if (vW.w > 0.5) {
    // the foam along the waterline: a ring round the hull, thicker at the bow
    vec2 q = vUv * 2.0 - 1.0;
    float r = length(q);
    float bow = smoothstep(-0.2, 1.0, q.x);
    float ring = smoothstep(0.62, 0.8, r) * (1.0 - smoothstep(0.86 + 0.1 * bow, 1.0, r));
    float n = mix(0.6, vn(vUv * vec2(34.0, 10.0) + vec2(uTime * 0.8, vW.y)), fine);
    // (at anchor in still water hardly any: a faint line where the hull meets it)
    a = ring * (0.35 + 0.65 * bow) * (0.45 + 0.55 * n) * (0.1 + 0.9 * vW.x);
  } else {
    // astern: the churned water of the screw or the rudder, and the two arms of the Kelvin wedge
    float u = vUv.x, v = vUv.y * 2.0 - 1.0;          // u: 0 at the stern, 1 far astern
    float fade = (1.0 - smoothstep(0.15, 1.0, u)) * smoothstep(0.0, 0.03, u);
    float spread = 0.08 + 0.92 * u;                   // the wedge widens astern
    float core = exp(-pow(v / (0.06 + 0.22 * u), 2.0));
    float arms = exp(-pow((abs(v) - spread * 0.92) / (0.035 + 0.05 * u), 2.0));
    float n = mix(0.55, vn(vec2(u * 60.0 - uTime * 0.6, v * 7.0) + vW.y), fine);
    float chevrons = mix(0.6, 0.5 + 0.5 * sin((u * 90.0 - abs(v) * 30.0) - uTime * 2.0), fine);
    a = fade * (core * (0.55 + 0.45 * n) + arms * 0.5 * chevrons * n) * vW.x;
  }
  if (a < 0.01) discard;
  gl_FragColor = vec4(vec3(0.93, 0.96, 0.97), clamp(a, 0.0, 0.85));
  #include <logdepthbuf_fragment>
}`;

/** the white water of ships: one mesh for the wakes, one for the foam at their waterlines */
export class WhiteWater {
  constructor(globe, capacity) {
    this.globe = globe;
    this.mat = new THREE.ShaderMaterial({ vertexShader: WAKE_VERT, fragmentShader: WAKE_FRAG, transparent: true, depthWrite: false,
      uniforms: { uTime: { value: 0 } } });
    // a wake: a strip from the stern (x = 0) astern (x = -1), across y in [-0.5, 0.5]; uv x = astern
    const wake = new THREE.PlaneGeometry(1, 1, 1, 1).translate(-0.5, 0, 0);
    const wu = wake.getAttribute('uv');
    for (let i = 0; i < wu.count; i++) { const p = wake.getAttribute('position'); wu.setXY(i, -p.getX(i), p.getY(i) + 0.5); }
    this.cap = Math.max(1, capacity);
    this.wakes = this.mesh(wake);
    this.rings = this.mesh(new THREE.PlaneGeometry(1, 1, 1, 1));
    this.m4 = new THREE.Matrix4();
  }

  mesh(g) {
    const attr = new THREE.InstancedBufferAttribute(new Float32Array(this.cap * 4), 4);
    g.setAttribute('aWake', attr);
    const m = new THREE.InstancedMesh(g, this.mat, this.cap);
    m.count = 0;
    m.frustumCulled = false;
    m.renderOrder = 2;
    m.userData.attr = attr;
    return m;
  }

  begin(time) { this.nw = 0; this.nr = 0; this.mat.uniforms.uTime.value = time; }

  /**
   * a ship's white water: pos (relative to the meshes' parent), forward and up (unit), its length,
   * beam and scale, and how fast it goes (0 moored .. 1 under way)
   */
  add(pos, fwd, up, L, B, scale, speed, seed) {
    const side = new THREE.Vector3().crossVectors(up, fwd).normalize();
    const lift = 0.12 * scale / 6371000;
    const m4 = this.m4, s = scale / 6371000;
    if (speed > 0.05 && this.nw < this.cap) {
      const len = L * (4 + 6 * speed), wid = len * 0.72;
      const stern = pos.clone().addScaledVector(fwd, -L * 0.45 * s).addScaledVector(up, lift);
      m4.makeBasis(fwd.clone().multiplyScalar(len * s), side.clone().multiplyScalar(wid * s), up.clone().multiplyScalar(s)).setPosition(stern);
      this.wakes.setMatrixAt(this.nw, m4);
      this.wakes.userData.attr.setXYZW(this.nw++, speed, seed, 1, 0);
    }
    if (this.nr < this.cap) {
      const c = pos.clone().addScaledVector(fwd, L * 0.04 * s).addScaledVector(up, lift * 1.3);
      m4.makeBasis(fwd.clone().multiplyScalar(L * 1.25 * s), side.clone().multiplyScalar(B * 2.1 * s), up.clone().multiplyScalar(s)).setPosition(c);
      this.rings.setMatrixAt(this.nr, m4);
      this.rings.userData.attr.setXYZW(this.nr++, Math.max(0, speed), seed, 1, 1);
    }
  }

  end() {
    for (const [m, n] of [[this.wakes, this.nw], [this.rings, this.nr]]) {
      m.count = n;
      m.instanceMatrix.needsUpdate = true;
      m.userData.attr.needsUpdate = true;
    }
  }
}
