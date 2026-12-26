// Forts. Before the 1860s (and at the lower levels after) a fort is a bastioned trace: stone curtains
// between arrow-headed bastions, a wet ditch close round them following the trace in and out, barracks,
// magazine and flag within. From the 1860s the higher levels are polygonal forts: a continuous rampart
// of grassed earth with sloping faces on every side, a dry ditch round it with caponiers at its corners,
// casemated barracks along the gorge, guns on the crest. The ground it stands on is levelled by the town
// for it (cut and filled, and blended back to the land about it, as a glacis is), so that the land's
// own grass and earth show about and within it: nothing is laid on it but the works themselves. Written
// in a frame (u, v metres about its middle). The naval bases and harbours are in port.js.
import { pick } from './kit.js';

const STONE = ['#a69a88', '#b4a894', '#9c907e'], SLATE = '#4b5058', BRICK = '#8a5a44', WATER = '#2e4a58';
// grassed earth as the period's photographs show it, darker and browner than a lawn
const TURF = ['#57603f', '#5b6242', '#535b3c'], DITCH = '#3b4033';

export const fortRadius = level => 110 + 45 * Math.min(8, Math.max(1, level));
export const navalRadius = level => 220 + 90 * Math.min(8, Math.max(1, level));

/** the corners of a regular polygon of n sides, radius r, turned rot0 */
const polygon = (n, r, rot0) => Array.from({ length: n }, (_, i) => { const a = rot0 + i / n * Math.PI * 2; return [Math.cos(a) * r, Math.sin(a) * r]; });

/** a straight piece from a to b (each [u, v]) of width w and height h, its ends overlapping by ext */
function piece(F, kind, a, b, z, w, h, c, ext = 0) {
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
  F.put(kind, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z, len + ext, w, h, c, Math.atan2(b[1] - a[1], b[0] - a[0]));
}

/** a fort of a level (its works of the style of its year), centred in frame F */
export function fort(F, level, R, year) {
  const r = fortRadius(level);
  const modern = year >= 1860 && level >= 3;
  const rot0 = R() * Math.PI;
  if (modern) polygonal(F, level, R, r, rot0);
  else bastioned(F, level, R, r, rot0);
  return r;
}

function polygonal(F, level, R, r, rot0) {
  const n = level >= 6 ? 6 : 5;
  const turf = pick(R, TURF);
  const rr = r * 0.66;                                    // the rampart's line
  const pts = polygon(n, rr, rot0);
  const ap = rr * Math.cos(Math.PI / n);
  // the rampart, round every side, its corners closed
  for (let i = 0; i < n; i++) piece(F, 'rampart', pts[i], pts[(i + 1) % n], 0, 30, 7, turf, 22);
  // the dry ditch outside it, and a caponier of stone in the ditch at each corner
  const dr = (ap + 15 + 10) / Math.cos(Math.PI / n);
  const dp = polygon(n, dr, rot0);
  for (let i = 0; i < n; i++) piece(F, 'slab', dp[i], dp[(i + 1) % n], 0.03, 18, 0.12, DITCH, 14);
  for (const [x, y] of dp) F.put('slab', x, y, 0, 12, 12, 3.5, '#8e8676', Math.atan2(y, x));
  // guns on the crest, two to a side
  for (let i = 0; i < n; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[(i + 1) % n];
    for (const f of [0.33, 0.67]) F.put('cyl', ax + (bx - ax) * f, ay + (by - ay) * f, 7, 3, 3, 1.6, '#4c4c4a');
  }
  // the casemated barracks along the gorge (the side toward the town), earth over their roofs; the
  // magazine; the flag
  const g = rot0 + Math.PI / n;                           // the middle of the first side
  const gx = Math.cos(g) * ap * 0.62, gy = Math.sin(g) * ap * 0.62;
  F.put('slab', gx, gy, 0, ap * 0.9, 16, 6, BRICK, g + Math.PI / 2);
  F.put('rampart', gx, gy, 6, ap * 0.92, 18, 1.4, turf, g + Math.PI / 2);
  F.put('slab', -gx * 0.4, -gy * 0.4, 0, 14, 10, 4, '#8e8676', g);
  F.put('cyl', 0, 0, 0, 0.5, 0.5, 20, '#3a3a3a');
}

function bastioned(F, level, R, r, rot0) {
  const n = 4 + Math.min(2, Math.floor(level / 2));
  const wall = pick(R, STONE);
  const rr = r * 0.62;
  const pts = polygon(n, rr, rot0);
  const bs = r * 0.2;                                     // a bastion's face
  // each bastion: two faces meeting at its point (out beyond the corner), joined by its flanks to the
  // curtains on either side; the trace as one closed line of wall
  const trace = [];
  for (let i = 0; i < n; i++) {
    const [x, y] = pts[i], out = Math.atan2(y, x);
    const prev = pts[(i + n - 1) % n], next = pts[(i + 1) % n];
    const toward = (p, d) => { const dx = p[0] - x, dy = p[1] - y, l = Math.hypot(dx, dy); return [x + dx / l * d, y + dy / l * d]; };
    const sP = toward(prev, bs * 0.75), sN = toward(next, bs * 0.75);             // the shoulders on the curtains
    const fP = [sP[0] + Math.cos(out) * bs * 0.35, sP[1] + Math.sin(out) * bs * 0.35];   // the flanks out from them
    const fN = [sN[0] + Math.cos(out) * bs * 0.35, sN[1] + Math.sin(out) * bs * 0.35];
    const tip = [x + Math.cos(out) * bs * 1.25, y + Math.sin(out) * bs * 1.25];
    trace.push(sP, fP, tip, fN, sN);
  }
  for (let i = 0; i < trace.length; i++) piece(F, 'slab', trace[i], trace[(i + 1) % trace.length], 0, 9, 9, wall, 4);
  // the parapet's coping along it
  for (let i = 0; i < trace.length; i++) piece(F, 'slab', trace[i], trace[(i + 1) % trace.length], 9, 10, 0.8, '#8a8070', 4);
  // the wet ditch a little outside, following the trace (each point pushed out from the middle)
  const ditch = trace.map(([x, y]) => { const l = Math.hypot(x, y); return [x / l * (l + 20), y / l * (l + 20)]; });
  for (let i = 0; i < ditch.length; i++) piece(F, 'slab', ditch[i], ditch[(i + 1) % ditch.length], 0.03, 16, 0.12, WATER, 10);
  // within: barracks round the parade, the magazine, the commandant's house, the flag
  const inner = r * 0.34;
  const k = 2 + Math.min(3, level);
  for (let j = 0; j < k; j++) {
    const a = rot0 + j / k * Math.PI * 2;
    F.put('box', Math.cos(a) * inner, Math.sin(a) * inner, 0, inner * 0.8, 11, 8, wall, a + Math.PI / 2);
    F.put('gable', Math.cos(a) * inner, Math.sin(a) * inner, 8, inner * 0.82, 11.5, 3.5, SLATE, a + Math.PI / 2);
  }
  F.put('slab', 0, -inner * 0.4, 0, 9, 7, 5, wall); F.put('gable', 0, -inner * 0.4, 5, 9.4, 7.4, 2, SLATE);
  F.put('cyl', 0, 0, 0, 0.5, 0.5, 20, '#3a3a3a');
}
