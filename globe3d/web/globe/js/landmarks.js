// Historic landmarks of the period, dated, at their true places and true size: each stands only in
// the years it stood (Westminster rises from the 1840s, the Eiffel Tower from 1889, the Porcelain Tower
// of Nanking falls in 1856, St Mark's Campanile is missing from 1902 to 1912, Christ the Saviour is
// pulled down in 1931), several change with the years (the Capitol's dome, the Washington Monument's
// stub, Cologne's towers), and each stands on the real ground: the Acropolis on its rock, Edinburgh
// Castle on Castle Rock, the Potala on the Red Hill. The canals are hidden from the ground before they
// were dug. Each is modelled from simple solids, lit like the towns, labelled close up and can be picked.
import * as THREE from 'three';
import { frame, latLonOf, dirOf, M2R, R_M, provinceAt } from './earth/geo.js';
import { ModelBuilder, pbrBuildingMaterial } from './buildings.js';

let SHOW_ALT = 0.016, LABEL_ALT = 0.0045, BUILD_REACH = 0.016;
/** the reach of the landmarks, scaled by the draw distance setting */
export function setLandmarkReach(k) { SHOW_ALT = 0.016 * Math.max(1, k); BUILD_REACH = 0.016 * k; }

/**
 * The ground a landmark stands on, as capsules in its own frame ([x0, y0, x1, y1, r] metres): each
 * part standing on the ground covered along its length by a capsule as wide as it is, so that a long
 * wall keeps a strip of land under it rather than a great disc over the water beside it.
 */
function footprintCapsules(M) {
  const out = [];
  for (const part of M.parts) {
    if (part.z > 1.5) continue;
    const a = part.g.getAttribute('position');
    if (!a || !a.count) continue;
    let mx = 0, my = 0;
    for (let i = 0; i < a.count; i++) { mx += a.getX(i); my += a.getY(i); }
    mx /= a.count; my /= a.count;
    let sxx = 0, syy = 0, sxy = 0;
    for (let i = 0; i < a.count; i++) { const dx = a.getX(i) - mx, dy = a.getY(i) - my; sxx += dx * dx; syy += dy * dy; sxy += dx * dy; }
    const ang = 0.5 * Math.atan2(2 * sxy, sxx - syy), ux = Math.cos(ang), uy = Math.sin(ang);
    let u0 = Infinity, u1 = -Infinity, w = 0;
    for (let i = 0; i < a.count; i++) {
      const dx = a.getX(i) - mx, dy = a.getY(i) - my;
      const u = dx * ux + dy * uy, v = -dx * uy + dy * ux;
      u0 = Math.min(u0, u); u1 = Math.max(u1, u); w = Math.max(w, Math.abs(v));
    }
    const r = w + 4;
    if (u1 - u0 > 2 * w) out.push([mx + ux * (u0 + w), my + uy * (u0 + w), mx + ux * (u1 - w), my + uy * (u1 - w), r]);
    else out.push([mx, my, mx, my, Math.max((u1 - u0) / 2, w) + 4]);
  }
  // the largest first (if there are more than the shader holds, the small ones are left out)
  return out.sort((p, q) => (Math.hypot(q[2] - q[0], q[3] - q[1]) + 2 * q[4]) * q[4] - (Math.hypot(p[2] - p[0], p[3] - p[1]) + 2 * p[4]) * p[4]);
}

/**
 * The trace of a bastioned fort: tips are the points of its bastions (in metres); from each, the
 * bastion's faces run back to its shoulders and its flanks to the curtains (s along the curtain,
 * f the flank's depth, d from the tip back to the corner of the enceinte). A closed polyline.
 */
function bastionedTrace(tips, s, f, d) {
  const n = tips.length;
  let cx = 0, cy = 0;
  for (const [x, y] of tips) { cx += x / n; cy += y / n; }
  // the corners of the enceinte, d behind each tip toward the middle
  const V = tips.map(([x, y]) => { const l = Math.hypot(x - cx, y - cy) || 1; return [x - (x - cx) / l * d, y - (y - cy) / l * d]; });
  const out = [];
  for (let i = 0; i < n; i++) {
    const [vx, vy] = V[i], [px, py] = V[(i + n - 1) % n], [nx, ny] = V[(i + 1) % n];
    let ax = px - vx, ay = py - vy, la = Math.hypot(ax, ay); ax /= la; ay /= la;
    let bx = nx - vx, by = ny - vy, lb = Math.hypot(bx, by); bx /= lb; by /= lb;
    const [tx, ty] = tips[i];
    let ox = tx - vx, oy = ty - vy; const lo = Math.hypot(ox, oy); ox /= lo; oy /= lo;
    out.push([vx + ax * s, vy + ay * s], [vx + ax * s + ox * f, vy + ay * s + oy * f], [tx, ty],
      [vx + bx * s + ox * f, vy + by * s + oy * f], [vx + bx * s, vy + by * s]);
  }
  return out;
}

const STONE = '#d6cdb8', PORTLAND = '#e4dccb', SAND = '#d9c08a', MARBLE = '#eeeae0', BRICK = '#9b3b2f', GOLD = '#d4a83a',
  SLATE = '#4b5058', COPPER = '#6fa08e', IRON = '#6b5a44', GREENROOF = '#5e7d6e', WHITE = '#f2efe8', LEAD = '#7c8284',
  WATER = '#3f7590', LAWN = '#5f7f4a', RED = '#a8382a', TERRACOTTA = '#b5563a', GRANITE = '#b8ae9c', DARK = '#3a3632';

const clamp01 = x => Math.max(0, Math.min(1, x));

// ---------------------------------------------------------------------------- shared forms

function gothicNave(M, x, y, len, wid, h, wall, roof, rz = 0) {
  M.box(x, y, 0, len, wid, h, wall, rz).gable(x, y, h, len, wid, h * 0.32, roof, rz);
}
function domeOnDrum(M, x, y, z, r, drumH, domeH, wall, dome, lantern = 0) {
  M.cyl(x, y, z, r * 1.05, drumH, wall).dome(x, y, z + drumH, r, domeH, dome);
  if (lantern) M.cyl(x, y, z + drumH + domeH * 0.92, r * 0.16, lantern, wall).cone(x, y, z + drumH + domeH * 0.92 + lantern, r * 0.17, lantern * 0.8, dome);
}
function minaret(M, x, y, h, c, cap = LEAD, r = 2.4) {
  M.cyl(x, y, 0, r, h, c).cyl(x, y, h * 0.78, r * 1.45, 1.5, c).cone(x, y, h, r * 1.15, h * 0.16, cap);
}
function stepPyramid(M, x, y, base, top, h, tiers, c) {
  for (let i = 0; i < tiers; i++) {
    const w = base - (base - top) * i / tiers;
    M.box(x, y, h * i / tiers, w, w, h / tiers, c);
  }
}
function quadrangle(M, x, y, w, d, t, h, wall, roof) {
  M.box(x, y + d / 2 - t / 2, 0, w, t, h, wall).box(x, y - d / 2 + t / 2, 0, w, t, h, wall)
    .box(x - w / 2 + t / 2, y, 0, t, d - 2 * t, h, wall).box(x + w / 2 - t / 2, y, 0, t, d - 2 * t, h, wall);
  if (roof) {
    M.gable(x, y + d / 2 - t / 2, h, w, t, t * 0.35, roof).gable(x, y - d / 2 + t / 2, h, w, t, t * 0.35, roof)
      .gable(x - w / 2 + t / 2, y, h, d - 2 * t, t, t * 0.35, roof, Math.PI / 2).gable(x + w / 2 - t / 2, y, h, d - 2 * t, t, t * 0.35, roof, Math.PI / 2);
  }
}
// a hall of the Chinese kind: walls and columns under one or two hipped roofs of glazed tiles whose eaves
// reach well out; w along x before the turn rz
function chineseHall(M, x, y, z, w, d, h, roofs, wall, roof, rz = 0) {
  M.box(x, y, z, w, d, h, wall, rz);
  const o = Math.min(w, d) * 0.14 + 1;
  if (roofs > 1) {
    // the lower eaves, the upper storey rising out of them, and the upper roof
    M.hip(x, y, z + h - 0.3, w + 2 * o, d + 2 * o, (d + 2 * o) * 0.2, roof, rz);
    const uw = w * 0.8, ud = d * 0.7, uh = h * 0.42, uz = z + h + (d + 2 * o) * 0.05;
    M.box(x, y, uz - 0.5, uw, ud, uh + 0.5, wall, rz);
    M.hip(x, y, uz + uh - 0.3, uw + 2 * o, ud + 2 * o, (ud + 2 * o) * 0.36, roof, rz);
  } else M.hip(x, y, z + h - 0.3, w + 2 * o, d + 2 * o, (d + 2 * o) * 0.34, roof, rz);
}
function pagoda(M, x, y, storeys, w0, storeyH, wall, roof, shrink = 0.88, seg8 = false) {
  let w = w0;
  for (let k = 0; k < storeys; k++) {
    const z = k * storeyH;
    if (seg8) M.cyl(x, y, z, w / 2, storeyH * 0.8, wall); else M.box(x, y, z, w, w, storeyH * 0.8, wall);
    M.pyr(x, y, z + storeyH * 0.75, w * 1.5, w * 1.5, storeyH * 0.3, roof);
    w *= shrink;
  }
  M.cone(x, y, storeys * storeyH, w * 0.12, storeyH * 1.6, GOLD);
}

// ---------------------------------------------------------------------------- the catalogue
// at: [[province name, km east, km north], ...] tried in order (display names, then file names);
// palace: the seat of a ruler (the town it stands in then raises no palace of its own).
// ll: the true position, used to choose between provinces of the same name (and, in the Old
// World, to place a landmark when no name matches). start / from / to: construction begun,
// complete, gone. absent: [from, to) years it is missing. model(M, year, stage 0..1).

export const CATALOGUE = [
  { name: 'Palace of Westminster', at: [['London', -1.3, -0.7]], ll: [51.4995, -0.1248], start: 1840, from: 1852, built: 'Rebuilt 1840 to 1870 after the fire of 1834',
    note: 'The Houses of Parliament, rebuilt by Barry and Pugin; the clock tower (Big Ben) was finished in 1859 and the Victoria Tower in 1860.',
    model(M, Y, s) {
      const k = Y < 1852 ? 0.5 + 0.5 * s : 1;
      M.box(0, 0, 0, 100, 265, 25 * k, PORTLAND).gable(0, 0, 25 * k, 265, 60, 10, SLATE, Math.PI / 2);
      M.box(-35, -40, 0, 30, 120, 22 * k, PORTLAND);
      M.cyl(0, 5, 25 * k, 9, 45 * k, PORTLAND).cone(0, 5, 25 * k + 45 * k, 9, 21, SLATE);
      const vt = Y >= 1860 ? 1 : clamp01((Y - 1843) / 17) * 0.8;
      M.box(-20, -120, 0, 22, 22, 98 * vt, PORTLAND);
      if (vt === 1) for (const [x, y] of [[-9, -9], [9, -9], [-9, 9], [9, 9]]) M.cone(-20 + x, -120 + y, 98, 2, 8, GOLD);
      if (Y >= 1859) {
        M.box(30, 128, 0, 12, 12, 55, PORTLAND).box(30, 128, 55, 13.5, 13.5, 12, '#cbb88e').box(30, 128, 67, 10, 10, 9, PORTLAND)
          .pyr(30, 128, 76, 11, 11, 20, SLATE).cone(30, 128, 95, 0.8, 4, GOLD);
      }
      // Westminster Abbey beyond
      gothicNave(M, -190, -40, 30, 100, 31, '#cfc3ab', SLATE, Math.PI / 2);
      M.box(-190, -95, 0, 12, 10, 69, '#cfc3ab').box(-190, -85, 0, 12, 10, 69, '#cfc3ab');
    } },
  { name: "St Paul's Cathedral", at: [['London', 0.8, 0.3]], ll: [51.5138, -0.0984], built: 'Completed 1710', note: "Wren's cathedral, its dome the tallest point of London until 1962.",
    model(M) {
      gothicNave(M, 0, 0, 155, 37, 30, PORTLAND, LEAD);
      gothicNave(M, 15, 0, 75, 37, 30, PORTLAND, LEAD, Math.PI / 2);
      M.cyl(15, 0, 30, 19, 22, PORTLAND).dome(15, 0, 52, 17, 32, LEAD).cyl(15, 0, 82, 3, 12, PORTLAND).cone(15, 0, 94, 3, 14, GOLD);
      for (const y of [-14, 14]) M.box(-70, y, 0, 10, 10, 58, PORTLAND).dome(-70, y, 58, 4.5, 9, LEAD);
    } },
  { name: 'Tower of London', at: [['London', 2.2, 0.0]], ll: [51.5081, -0.0759], built: 'Begun 1078', note: "The White Tower of William the Conqueror within its curtain walls; it held the Crown Jewels and the Royal Armouries.",
    model(M) {
      M.wall([[-65, -60], [60, -62], [62, 60], [-62, 64]], 12, 5, '#c8bca8', true, 6);
      M.wall([[-45, -40], [42, -42], [44, 42], [-42, 44]], 16, 4, '#c8bca8', true, 5);
      M.box(0, 0, 0, 36, 32, 27, '#e2dccb');
      for (const [x, y] of [[-17, -15], [17, -15], [-17, 15], [17, 15]]) M.cyl(x, y, 0, 3, 33, '#e2dccb').dome(x, y, 33, 3.2, 5, LEAD);
    } },
  { name: 'Tower Bridge', at: [['London', 2.1, -0.5]], ll: [51.5055, -0.0754], start: 1886, from: 1894, built: 'Built 1886 to 1894',
    note: 'A bascule and suspension bridge over the Thames below the Tower; its high walkways were closed in 1910.',
    model(M, Y, s) {
      const k = Y >= 1894 ? 1 : s;
      for (const y of [-61, 61]) {
        M.box(0, y, 0, 18, 18, 65 * k, '#d4cbb5');
        if (k === 1) { M.pyr(0, y, 65, 14, 14, 10, SLATE); for (const [a, b] of [[-8, -8], [8, -8], [-8, 8], [8, 8]]) M.cone(a, y + b, 65, 2, 9, SLATE); }
      }
      if (k === 1) {
        M.box(0, 0, 43, 6, 104, 5, '#4f7fa0').box(0, 0, 8, 12, 300, 3, '#4f7fa0');
        for (const sgn of [-1, 1]) M.beam([0, sgn * 70, 40], [0, sgn * 140, 12], 2.5, '#4f7fa0');
      }
    } },
  { name: 'The Crystal Palace, Hyde Park', at: [['London', -2.8, 0.7]], ll: [51.5027, -0.1695], from: 1851, to: 1852, built: 'Built 1851 for the Great Exhibition',
    note: "Paxton's palace of iron and glass, home to the Great Exhibition; taken down in 1852 and rebuilt at Sydenham.",
    model(M) { M.box(0, 0, 0, 563, 124, 20, '#bcd4dc').add('dome', 0, 0, 20, 45, 124, 21, '#cfe2e8').box(0, 0, 0, 220, 70, 30, '#bcd4dc'); } },
  { name: 'The Crystal Palace, Sydenham', at: [['London', 0.9, -5.2]], ll: [51.4226, -0.0756], from: 1854, to: 1936, built: 'Rebuilt at Sydenham 1852 to 1854',
    note: "Paxton's glass palace re-erected on Sydenham Hill, larger than before, with Brunel's water towers (1856); it burned down on 30 November 1936.",
    model(M, Y) {
      M.box(0, 0, 0, 490, 95, 25, '#bcd4dc').add('dome', 0, 0, 25, 60, 120, 40, '#cfe2e8');
      for (const x of [-180, 180]) M.add('dome', x, 0, 25, 30, 95, 18, '#cfe2e8');
      if (Y >= 1856) for (const x of [-290, 290]) M.taper(x, -40, 0, 8, 6, 78, '#b8b0a4').cyl(x, -40, 78, 7, 6, '#9a948a');
      M.box(0, -170, 0, 460, 200, 1, LAWN);
    } },
  { name: 'Royal Albert Hall', at: [['London', -3.3, 0.2]], ll: [51.5009, -0.1774], start: 1867, from: 1871, built: 'Opened 1871',
    note: 'The concert hall raised in memory of Prince Albert, opened by Queen Victoria in 1871.',
    model(M, Y, s) { M.add('cyl', 0, 0, 0, 83, 72, 26 * (Y >= 1871 ? 1 : s), '#a05a42'); if (Y >= 1871) M.add('dome', 0, 0, 26, 80, 69, 16, '#8a948e'); } },

  { name: 'Eiffel Tower', at: [['Paris', -1.4, -0.2]], ll: [48.8584, 2.2945], start: 1887, from: 1889, built: 'Built 1887 to 1889',
    note: "Gustave Eiffel's iron tower for the Exposition Universelle of 1889; at 300 m the tallest structure in the world until 1930.",
    model(M, Y, s) {
      const k = Y >= 1889 ? 1 : s;
      for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) M.beam([a * 62, b * 62, 0], [a * 23, b * 23, 57], 15, IRON);
      for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) M.beam([a ? a * 50 : -40, b ? b * 50 : -40, 20], [a ? a * 50 : 40, b ? b * 50 : 40, 20], 3, IRON);
      if (k > 0.35) M.box(0, 0, 57, 70, 70, 6, IRON).frustum(0, 0, 63, 46, 28, 53, IRON);
      if (k > 0.7) M.box(0, 0, 116, 32, 32, 4, IRON).frustum(0, 0, 120, 26, 7, 150 * (k === 1 ? 1 : 0.6), IRON);
      if (k === 1) M.cyl(0, 0, 270, 3.5, 20, IRON).cone(0, 0, 290, 2, 10, IRON);
    } },
  { name: 'Notre-Dame de Paris', at: [['Paris', 0.3, 0.0]], ll: [48.853, 2.3499], built: 'Completed 1345; restored 1844 to 1864',
    note: "The Gothic cathedral on the Île de la Cité; Viollet-le-Duc's restoration gave it a new spire in 1859.",
    model(M, Y) {
      gothicNave(M, 0, 0, 128, 40, 33, '#cfc6ae', LEAD);
      gothicNave(M, 15, 0, 48, 14, 33, '#cfc6ae', LEAD, Math.PI / 2);
      for (const y of [-14, 14]) M.box(-57, y, 0, 15, 15, 69, '#cfc6ae');
      M.box(-57, 0, 0, 12, 14, 45, '#cfc6ae');
      if (Y >= 1859) M.cyl(15, 0, 33, 4, 10, LEAD).cone(15, 0, 43, 3.5, 50, LEAD);
    } },
  { name: 'Arc de Triomphe', at: [['Paris', -1.8, 0.6]], ll: [48.8738, 2.295], built: 'Completed 1836', note: "Napoleon's triumphal arch at the head of the Champs-Élysées, inaugurated in 1836.",
    model(M) { M.box(0, 0, 0, 45, 22, 50, '#e0d8c4').box(0, 0, 0, 14.6, 22.6, 29, '#4a4438').box(0, 0, 0, 45.6, 8, 18, '#4a4438'); } },
  { name: 'Sacré-Cœur', at: [['Paris', 0.3, 1.6]], ll: [48.8867, 2.3431], start: 1875, from: 1914, built: 'Built 1875 to 1914',
    note: 'The white basilica on the summit of Montmartre, of Château-Landon stone that whitens with rain.',
    model(M, Y, s) {
      const k = Y >= 1914 ? 1 : 0.3 + 0.7 * s;
      M.frustum(0, 0, 0, 180, 120, 25, LAWN);
      M.box(0, 0, 25, 85, 35, 30 * k, WHITE).box(0, 0, 25, 35, 70, 30 * k, WHITE);
      if (k > 0.8) { domeOnDrum(M, 0, 0, 55, 12, 18, 24, WHITE, WHITE, 8); for (const [x, y] of [[-20, -15], [20, -15], [-20, 15], [20, 15]]) domeOnDrum(M, x, y, 55, 4, 5, 7, WHITE, WHITE); }
      if (Y >= 1912) M.box(42, 0, 25, 12, 12, 84, WHITE).dome(42, 0, 109, 5, 8, WHITE);
    } },
  { name: 'Palace of Versailles', at: [['Versailles', 0, 0], ['Paris', -17, -3]], ll: [48.8049, 2.1204], scale: 0.6, built: 'Completed 1710', note: 'The palace of the Bourbon kings, a museum of French history since 1837.',
    model(M) {
      M.box(0, 0, 0, 400, 30, 22, '#e6dccb').box(0, 0, 22, 400, 30, 6, SLATE);
      for (const x of [-60, 60]) M.box(x, 70, 0, 30, 140, 22, '#e6dccb').box(x, 70, 22, 30, 140, 6, SLATE);
      M.box(0, -420, 0, 520, 780, 1, LAWN).box(0, -470, 1, 60, 560, 0.6, WATER).box(0, -700, 1, 380, 60, 0.6, WATER);
    } },

  { name: "St Peter's Basilica", at: [['Roma', -0.9, 0.3], ['Rome', -0.9, 0.3]], ll: [41.9022, 12.4539], built: 'Completed 1626', note: "Michelangelo's dome over the tomb of Saint Peter, with Bernini's colonnade embracing the piazza.",
    model(M) {
      gothicNave(M, 0, 0, 190, 60, 45, '#e8dfcb', LEAD);
      gothicNave(M, 30, 0, 140, 60, 45, '#e8dfcb', LEAD, Math.PI / 2);
      M.cyl(30, 0, 45, 25, 25, '#e8dfcb').dome(30, 0, 70, 21, 48, '#8a9ea0').cyl(30, 0, 115, 4, 10, '#e8dfcb').cone(30, 0, 125, 4, 11, LEAD);
      M.ring(-200, 0, 0, 120, 100, 18, 19, '#e8dfcb', 36, a => (Math.cos(a) > 0.8 || Math.cos(a) < -0.85 ? 0 : 19));
      M.cyl(-200, 0, 0, 1.5, 25, '#e8dfcb');
    } },
  { name: 'Colosseum', at: [['Roma', 0.7, -0.3], ['Rome', 0.7, -0.3]], ll: [41.8902, 12.4922], built: 'Completed 80 AD', note: 'The Flavian amphitheatre, its southern outer ring fallen in the earthquakes of the Middle Ages.',
    model(M) {
      M.ring(0, 0, 0, 94, 78, 22, 48, '#cbb89a', 40, a => (Math.sin(a) < -0.25 ? 30 : 48));
      M.ring(0, 0, 0, 70, 55, 14, 30, '#bba888', 32);
      M.box(0, 0, 0, 86, 54, 2, '#b8a07a');
    } },
  { name: 'Leaning Tower of Pisa', at: [['Pisa', 0, 0], ['Livorno', 5, 18], ['Leghorn', 5, 18], ['Lucca', -10, -8]], ll: [43.723, 10.3966], scale: 1.6, built: 'Completed 1372', note: 'The bell tower of Pisa Cathedral, leaning some five degrees since its building.',
    model(M) {
      M.add('cyl', 60, 40, 0, 16, 16, 56, MARBLE, 0, 0.09).add('cyl', 60, 45, 52, 12, 12, 7, MARBLE, 0, 0.09);
      gothicNave(M, 0, 0, 95, 30, 32, MARBLE, LEAD);
      M.dome(10, 0, 32, 9, 14, LEAD).cyl(-110, 0, 0, 17, 30, MARBLE).dome(-110, 0, 30, 17, 25, '#cfc8b8');
    } },
  { name: "St Mark's Basilica and Campanile", at: [['Venezia', 0.5, -0.4], ['Venice', 0.5, -0.4]], ll: [45.4345, 12.3397], built: 'Basilica 1092; campanile 1514',
    note: "The basilica of the Doges and its brick bell tower, which collapsed on 14 July 1902 and was rebuilt exactly as before by 1912.",
    model(M, Y) {
      M.box(0, 0, 0, 76, 62, 25, '#d8c8b0');
      for (const [x, y] of [[0, 0], [-25, 0], [25, 0], [0, -20], [0, 20]]) M.cyl(x, y, 25, 7, 5, LEAD).dome(x, y, 30, 7.5, 13, LEAD).cone(x, y, 43, 1, 4, GOLD);
      M.box(10, -70, 0, 70, 75, 25, '#e9d9c4');
      if (Y < 1902 || Y >= 1912) M.box(-45, -40, 0, 12, 12, 50, '#a35a42').box(-45, -40, 50, 12.5, 12.5, 12, WHITE).box(-45, -40, 62, 11, 11, 8, '#a35a42').pyr(-45, -40, 70, 12, 12, 26, '#5e8a6a').cone(-45, -40, 96, 0.8, 3, GOLD);
    } },
  { name: 'Florence Cathedral', at: [['Firenze', 0.2, 0.1], ['Florence', 0.2, 0.1]], ll: [43.7731, 11.256], built: 'Dome 1436; façade 1887',
    note: "Brunelleschi's great dome over Santa Maria del Fiore; the marble façade was only completed in 1887.",
    model(M, Y) {
      gothicNave(M, 0, 0, 153, 40, 43, Y >= 1887 ? '#e8e2d6' : '#d8cdb8', TERRACOTTA);
      M.cyl(60, 0, 43, 22, 18, '#e8e2d6').dome(60, 0, 61, 22, 46, TERRACOTTA).cyl(60, 0, 105, 3, 10, MARBLE).cone(60, 0, 115, 2.5, 6, GOLD);
      M.box(-60, -32, 0, 15, 15, 85, '#e8e2d6');
      M.cyl(-120, 0, 0, 13, 25, '#e8e2d6').pyr(-120, 0, 25, 24, 24, 9, '#ddd6c8');
    } },
  { name: 'Milan Cathedral', at: [['Milano', 0.1, 0.1], ['Milan', 0.1, 0.1]], ll: [45.4641, 9.1919], built: 'Façade completed 1813', note: 'The Duomo, a forest of marble spires crowned by the gilded Madonnina.',
    model(M) {
      gothicNave(M, 0, 0, 158, 66, 45, '#f0ece2', '#e0dcd2');
      gothicNave(M, 25, 0, 93, 40, 45, '#f0ece2', '#e0dcd2', Math.PI / 2);
      for (let i = 0; i < 12; i++) for (const y of [-33, 33]) M.cone(-70 + i * 13, y, 45, 1.6, 14, '#f0ece2');
      M.cyl(25, 0, 45, 7, 33, '#f0ece2').cone(25, 0, 78, 3, 26, '#f0ece2').cone(25, 0, 104, 0.8, 4, GOLD);
    } },
  { name: 'The Acropolis', at: [['Athína', 0.2, -0.4], ['Athens', 0.2, -0.4]], ll: [37.9715, 23.7257], built: 'The Parthenon, 432 BC', note: 'The Parthenon, a ruin since the explosion of 1687, on its rock above Athens.',
    model(M) {
      M.z0 = -60;
      M.box(0, 0, 60, 72, 33, 3, MARBLE);
      M.columns(-33, -14, 33, -14, 17, 1.0, 10.4, 63, MARBLE).columns(-33, 14, 33, 14, 17, 1.0, 10.4, 63, MARBLE);
      M.columns(-33, -8, -33, 8, 6, 1.0, 10.4, 63, MARBLE).columns(33, -8, 33, 8, 6, 1.0, 10.4, 63, MARBLE);
      M.box(-28, 0, 73.4, 16, 31, 3, MARBLE).box(28, 0, 73.4, 16, 31, 3, MARBLE).gable(-28, 0, 76.4, 31, 16, 5, MARBLE, Math.PI / 2);
      M.box(-55, 50, 60, 24, 12, 8, MARBLE).box(-110, -10, 60, 30, 20, 10, MARBLE);
    } },

  { name: 'Hagia Sophia', at: [['Tsargrad', 0.6, -0.4], ['Istanbul', 0.6, -0.4], ['Constantinople', 0.6, -0.4]], ll: [41.0086, 28.9802], built: 'Completed 537',
    note: "Justinian's church of Holy Wisdom, a mosque since 1453, with the minarets the Ottomans added.",
    // in the hands of a Christian power the church again, its minarets taken down
    variant: c => c.christian ? { note: "Justinian's church of Holy Wisdom, a church again under " + c.ruler + ", the Ottomans' minarets taken down." } : null,
    model(M, Y, s, c) {
      M.box(0, 0, 0, 82, 72, 30, '#cf9f86');
      for (const x of [-22, 22]) M.add('dome', x, 0, 30, 30, 30, 18, '#8e9497');
      M.cyl(0, 0, 30, 17, 9, '#cf9f86').dome(0, 0, 39, 16, 17, '#8e9497');
      if (c && c.christian) M.cone(0, 0, 56, 0.6, 5, '#d4b04a');
      else for (const [x, y] of [[-46, -40], [46, -40], [-46, 40], [46, 40]]) minaret(M, x, y, 58, '#e0d6c8');
    } },
  { name: 'Sultan Ahmed Mosque', at: [['Tsargrad', 0.2, -0.9], ['Istanbul', 0.2, -0.9], ['Constantinople', 0.2, -0.9]], ll: [41.0054, 28.9768], built: 'Completed 1616', note: 'The Blue Mosque, with its cascade of domes and six minarets.',
    // under a Christian power: consecrated as a church of St Andrew, the city's apostle, its minarets down
    variant: c => c.christian ? { name: "St. Andrew's Basilica", note: 'The Blue Mosque consecrated as the basilica of St Andrew under ' + c.ruler + ', its six minarets taken down and a cross upon its dome.' } : null,
    model(M, Y, s, c) {
      M.box(0, 0, 0, 64, 72, 24, '#d9d2c4');
      for (const [x, y] of [[-17, 0], [17, 0], [0, -19], [0, 19]]) M.add('dome', x, y, 24, 22, 22, 12, LEAD);
      M.cyl(0, 0, 24, 12.5, 7, '#d9d2c4').dome(0, 0, 31, 12, 13, LEAD);
      for (const [x, y] of [[-26, -30], [26, -30], [-26, 30], [26, 30]]) M.dome(x, y, 24, 5, 6, LEAD);
      M.box(-66, 0, 0, 64, 64, 9, '#d9d2c4');
      if (c && c.christian) { M.box(0, 0, 44, 0.5, 0.5, 5, '#d4b04a').box(0, 0, 47, 0.5, 2.6, 0.5, '#d4b04a'); }
      else for (const [x, y] of [[-34, -36], [34, -36], [-34, 36], [34, 36], [-98, -32], [-98, 32]]) minaret(M, x, y, 64, '#e8e2d6', LEAD, 2.1);
    } },
  { name: 'Galata Tower', at: [['Tsargrad', 0.6, 1.0], ['Istanbul', 0.6, 1.0], ['Constantinople', 0.6, 1.0]], ll: [41.0256, 28.9742], scale: 1.5, built: 'Completed 1348', note: 'The Genoese tower above the Golden Horn, a fire-watch post in Ottoman times.',
    model(M) { M.cyl(0, 0, 0, 8.5, 51, '#b8ac98').cyl(0, 0, 51, 9.5, 2, '#b8ac98').cone(0, 0, 53, 9, 14, LEAD); } },

  { name: "The Kremlin and St Basil's", at: [['Moskva', 0.2, 0.2], ['Moscow', 0.2, 0.2]], ll: [55.752, 37.6175], scale: 0.7, built: 'Walls 1495; St Basil’s 1561; Grand Palace 1849',
    note: "The fortress of the tsars with the bell tower of Ivan the Great, and St Basil's Cathedral on Red Square.",
    model(M, Y) {
      M.wall([[-330, -80], [220, -180], [260, 110], [70, 260], [-250, 170]], 19, 6, BRICK, true, 8);
      M.taper(0, 0, 0, 8, 6, 60, WHITE).cyl(0, 0, 60, 5, 10, WHITE).onion(0, 0, 70, 5.5, 12, GOLD);
      M.box(60, 40, 0, 26, 35, 20, WHITE);
      for (const [x, y] of [[60, 40], [52, 32], [68, 32], [52, 48], [68, 48]]) M.cyl(x, y, 20, 3, 6, WHITE).onion(x, y, 26, 3.6, 8, GOLD);
      if (Y >= 1849) M.box(-120, 40, 0, 125, 65, 25, '#e9dfc9').pyr(-120, 40, 25, 127, 67, 9, GREENROOF);
      if (Y >= 1930) stepPyramid(M, 300, 30, 24, 10, 12, 4, '#5a2a2a');
      const cols = [RED, '#3c7a4a', '#2c5a9a', GOLD, '#c84a3a', '#4a8a6a', '#d8a040', '#3a6aa0'];
      M.cyl(390, 80, 0, 7, 32, '#b8483a').cone(390, 80, 32, 7, 17, '#c8a050');
      for (let i = 0; i < 8; i++) {
        const a = i / 8 * Math.PI * 2, x = 390 + Math.cos(a) * 17, y = 80 + Math.sin(a) * 17;
        M.cyl(x, y, 0, i % 2 ? 4 : 5, i % 2 ? 16 : 20, '#b8483a').onion(x, y, i % 2 ? 16 : 20, i % 2 ? 4.5 : 5.5, 11, cols[i]);
      }
    } },
  { name: 'Cathedral of Christ the Saviour', at: [['Moskva', -2.4, -1.8], ['Moscow', -2.4, -1.8]], ll: [55.7446, 37.6055], start: 1839, from: 1883, to: 1931, built: 'Built 1839 to 1883',
    note: "The great cathedral of thanksgiving for the defeat of Napoleon, consecrated in 1883 and blown up by the Soviet government on 5 December 1931.",
    model(M, Y, s) {
      const k = Y >= 1883 ? 1 : 0.25 + 0.75 * s;
      M.box(0, 0, 0, 85, 45, 40 * k, WHITE).box(0, 0, 0, 45, 85, 40 * k, WHITE);
      if (k > 0.85) {
        M.cyl(0, 0, 40, 14, 18, WHITE).onion(0, 0, 58, 15, 38, GOLD).cone(0, 0, 96, 0.8, 7, GOLD);
        for (const [x, y] of [[-30, -30], [30, -30], [-30, 30], [30, 30]]) M.cyl(x, y, 40, 4.5, 9, WHITE).onion(x, y, 49, 5, 10, GOLD);
      }
    } },
  { name: 'Winter Palace', palace: true, at: [['St Petersburg', 0.3, 0.5], ['Sankt-Peterburg', 0.3, 0.5]], ll: [59.9399, 30.3146], absent: [1838, 1839], built: 'Built 1754 to 1762, rebuilt 1839',
    note: "The tsars' winter residence on the Neva embankment, gutted by fire in December 1837 and rebuilt by 1839.",
    model(M, Y) {
      // ochre until the 1880s, then the dark red it kept until after the Second World War
      const wall = Y < 1884 ? '#d6b98a' : '#9c4c3e';
      quadrangle(M, 0, 0, 210, 160, 32, 22, wall, '#6f7a74');
      M.box(0, -95, 0, 120, 10, 24, wall).box(0, 95, 0, 150, 10, 24, wall);
      for (const x of [-100, -50, 0, 50, 100]) M.box(x, -80, 22, 6, 6, 4, '#e8dcc0');
    } },
  { name: 'Peter and Paul Fortress', at: [['St Petersburg', 0, 1.6], ['Sankt-Peterburg', 0, 1.6]], ll: [59.9500, 30.3165], built: 'Founded 1703; walls rebuilt in stone 1706 to 1740',
    note: 'The fortress on Hare Island where the city was founded, its six bastions in granite, and within them the cathedral of Saints Peter and Paul, the burial place of the tsars, under its gilded spire.',
    model(M) {
      // an elongated hexagon of six bastions, some 700 by 300 metres
      const pts = [[-345, 0], [-200, 135], [170, 140], [330, 10], [190, -125], [-210, -120]];
      const wallC = '#a69a88';
      // one unbroken trace: each bastion's two faces meeting in its point, its flanks, and the
      // curtains between, walled all round
      M.wall(bastionedTrace(pts, 50, 24, 58), 11, 14, wallC, true);
      // the cathedral, its bell tower and spire (122 m) at the west end
      M.box(0, 0, 0, 62, 30, 18, '#e9d9b0').gable(0, 0, 18, 63, 31, 7, '#6f8a7a');
      M.box(-40, 0, 0, 18, 18, 42, '#e9d9b0').box(-40, 0, 42, 12, 12, 14, '#e9d9b0').box(-40, 0, 56, 8, 8, 10, GOLD);
      M.cone(-40, 0, 66, 3.6, 56, GOLD);
      M.dome(22, 0, 18, 7, 9, '#6f8a7a');
    } },
  { name: 'Admiralty', at: [['St Petersburg', 0, 0], ['Sankt-Peterburg', 0, 0]], ll: [59.9375, 30.3086], built: 'Rebuilt by Zakharov 1806 to 1823',
    note: "Zakharov's Admiralty, its golden spire with the little ship on top marking the point where the city's three great avenues meet.",
    model(M) {
      M.box(0, 0, 0, 400, 30, 20, '#e8d080').gable(0, 0, 20, 402, 32, 6, '#6f7a74');
      for (const x of [-185, 185]) M.box(x, -80, 0, 30, 160, 20, '#e8d080');
      M.box(0, -5, 0, 40, 40, 34, '#e8d080').box(0, -5, 34, 22, 22, 14, '#f0e8d0').box(0, -5, 48, 14, 14, 6, GOLD).cone(0, -5, 54, 3.2, 18, GOLD);
    } },
  { name: "St Isaac's Cathedral", at: [['St Petersburg', -0.6, -0.2], ['Sankt-Peterburg', -0.6, -0.2]], ll: [59.9341, 30.3061], start: 1818, from: 1858, built: 'Built 1818 to 1858',
    note: "Montferrand's cathedral, forty years in the building, under a dome gilded with a hundred kilograms of gold.",
    model(M, Y, s) {
      const k = Y >= 1858 ? 1 : 0.4 + 0.6 * s;
      M.box(0, 0, 0, 111, 97, 40 * k, '#c9bfae');
      for (const [x, y, w, d] of [[-58, 0, 12, 50], [58, 0, 12, 50], [0, -50, 50, 12], [0, 50, 50, 12]]) M.box(x, y, 0, w, d, 30 * k, '#c9bfae');
      if (k > 0.9) { domeOnDrum(M, 0, 0, 40, 21, 25, 32, '#c9bfae', GOLD, 10); for (const [x, y] of [[-35, -35], [35, -35], [-35, 35], [35, 35]]) domeOnDrum(M, x, y, 40, 5, 8, 8, '#c9bfae', GOLD); }
    } },
  { name: 'Fort Alexander I, Kronstadt', at: [['St Petersburg', -33, 5.5], ['Sankt-Peterburg', -33, 5.5]], ll: [59.9896, 29.7178], start: 1838, from: 1845, built: 'Built 1838 to 1845',
    note: 'The oval sea fort of granite on the southern channel past Kotlin island and Kronstadt, the base of the Baltic Fleet: three storeys of casemates with over a hundred gun ports, more guns on its roof; later a laboratory where the plague was studied.',
    model(M, Y, s) {
      const k = Y >= 1845 ? 1 : 0.35 + 0.65 * s;
      // its island of granite, the ring of casemates round the courtyard, the parapet, the landing stage
      M.add('cyl', 0, 0, -1.5, 100, 70, 4.1, '#8a867e');
      M.ring(0, 0, 2.6, 38, 23, 14, 17 * k, '#9a968c', 32);
      if (k === 1) M.ring(0, 0, 19.6, 44.3, 29.3, 1.4, 1.4, '#7e7a72', 32);
      M.box(54, 0, 0, 12, 10, 2.8, '#8a867e');
    } },
  { name: 'Kiev Pechersk Lavra', at: [['Kiev', 1.6, -1.6], ['Kyiv', 1.6, -1.6]], ll: [50.4347, 30.5572], built: 'Founded 1051; bell tower 1745', note: "The Monastery of the Caves, under its great bell tower and the gilded domes of the Dormition.",
    model(M) {
      M.taper(0, 0, 0, 14, 8, 82, WHITE).cyl(0, 0, 82, 5, 6, WHITE).onion(0, 0, 88, 5.5, 10, GOLD);
      M.box(80, 30, 0, 40, 30, 22, WHITE);
      for (const [x, y] of [[80, 30], [68, 22], [92, 22], [68, 38], [92, 38], [80, 18], [80, 42]]) M.cyl(x, y, 22, 3, 5, WHITE).onion(x, y, 27, 3.5, 9, GOLD);
      M.wall([[-60, -60], [160, -60], [160, 110], [-60, 110]], 8, 3, WHITE, true, 0);
    } },

  { name: 'Brandenburg Gate', at: [['Berlin', -0.9, 0.2]], ll: [52.5163, 13.3777], scale: 1.4, built: 'Completed 1791', note: 'The neoclassical gate of Berlin, crowned by the Quadriga.',
    model(M) {
      M.box(0, 0, 0, 65, 11, 3, '#d8c8a4').box(0, 0, 15, 65, 11, 6, '#d8c8a4');
      for (const x of [-30, -18, -6, 6, 18, 30]) for (const y of [-4, 4]) M.cyl(x, y, 3, 0.9, 12, '#d8c8a4');
      M.box(0, 0, 21, 8, 5, 5, COPPER);
    } },
  { name: 'Reichstag', at: [['Berlin', -0.7, 0.7]], ll: [52.5186, 13.3762], start: 1884, from: 1894, built: 'Built 1884 to 1894', note: "Wallot's house of the German parliament; it burned on 27 February 1933.",
    model(M, Y, s) {
      const k = Y >= 1894 ? 1 : 0.3 + 0.7 * s;
      M.box(0, 0, 0, 137, 97, 25 * k, '#d8cfbd');
      for (const [x, y] of [[-62, -42], [62, -42], [-62, 42], [62, 42]]) M.box(x, y, 0, 16, 16, 40 * k, '#d8cfbd');
      if (k === 1) M.frustum(0, 0, 25, 40, 28, 12, Y >= 1933 ? '#4a4c4e' : '#8aa0a6').dome(0, 0, 37, 14, 24, Y >= 1933 ? '#4a4c4e' : '#8aa0a6');
    } },
  { name: 'Berlin Cathedral', at: [['Berlin', 0.3, 0.1]], ll: [52.5192, 13.4011], from: 1836, built: 'The new cathedral, 1894 to 1905', note: 'The old cathedral was pulled down in 1893 and replaced by Raschdorff’s domed cathedral, completed in 1905.',
    model(M, Y) {
      if (Y < 1893) { M.box(0, 0, 0, 70, 40, 18, '#e0d8c8').gable(0, 0, 18, 70, 40, 8, SLATE).cyl(0, 0, 18, 7, 8, '#e0d8c8').dome(0, 0, 26, 7, 10, COPPER); return; }
      const k = Y >= 1905 ? 1 : clamp01((Y - 1893) / 12);
      M.box(0, 0, 0, 114, 73, 40 * Math.max(0.2, k), '#c8bca8');
      if (k === 1) { domeOnDrum(M, 0, 0, 40, 19, 22, 40, '#c8bca8', COPPER, 10); for (const [x, y] of [[-48, -28], [48, -28], [-48, 28], [48, 28]]) M.box(x, y, 40, 10, 10, 20, '#c8bca8').dome(x, y, 60, 5, 12, COPPER); }
    } },
  { name: 'Victory Column', at: [['Berlin', -2.4, 0.4]], ll: [52.5145, 13.3501], from: 1873, scale: 1.5, built: 'Unveiled 1873', note: 'The Siegessäule, raised for the victories over Denmark, Austria and France, crowned by gilded Victoria.',
    model(M) { M.box(0, 0, 0, 20, 20, 8, GRANITE).cyl(0, 0, 8, 5.5, 8, GRANITE).taper(0, 0, 16, 3.2, 2.6, 34, '#c8bca8').cyl(0, 0, 50, 3.5, 3, GOLD).cone(0, 0, 53, 2.2, 14, GOLD); } },
  { name: 'Cologne Cathedral', at: [['Köln', 0.2, 0.2], ['Cologne', 0.2, 0.2]], ll: [50.9413, 6.9583], built: 'Begun 1248, completed 1880',
    note: "Left unfinished for four centuries, with a medieval crane on the stump of its south tower; work resumed in 1842 and the twin 157 m spires were completed in 1880.",
    model(M, Y) {
      const stone = '#8c8478';
      gothicNave(M, 45, 0, 50, 44, 43, stone, SLATE);
      const naveH = Y >= 1863 ? 43 : Y >= 1842 ? 20 : 13;
      gothicNave(M, -10, 0, 70, 44, naveH, stone, SLATE);
      gothicNave(M, 15, 0, 86, 40, naveH, stone, SLATE, Math.PI / 2);
      let south = 59, north = 18, spire = 0;
      if (Y >= 1880) { south = north = 100; spire = 57; } else if (Y >= 1868) { const t = (Y - 1868) / 12; south = 59 + 41 * t; north = 18 + 82 * t; }
      M.box(-60, -17, 0, 22, 22, south, stone).box(-60, 17, 0, 22, 22, north, stone);
      if (spire) for (const y of [-17, 17]) M.frustum(-60, y, 100, 18, 1, spire, stone);
      if (Y < 1868) M.box(-60, -17, 59, 2.5, 2.5, 14, '#5a4a3a').beam([-60, -17, 72], [-50, -10, 72], 1.5, '#5a4a3a');
    } },
  { name: 'Neuschwanstein Castle', at: [['Füssen', 0, 0], ['Kempten', 30, -12], ['Augsburg', 2, -95], ['München', -70, -88], ['Munich', -70, -88]], ll: [47.5576, 10.7498], start: 1869, from: 1884, built: 'Built 1869 to 1886, never finished',
    note: "The fairy-tale castle of King Ludwig II of Bavaria, opened to the public weeks after his death in 1886.",
    model(M, Y, s) {
      M.frustum(0, 0, 0, 230, 120, 70, '#5f7a48');
      M.box(-20, 0, 70, 30, 60, 10, '#b06a4a');
      const k = Y >= 1884 ? 1 : s;
      if (k > 0.4) M.box(25, 0, 70, 22, 70, 35, '#f0ece4').gable(25, 0, 105, 70, 22, 9, '#4b5a70', Math.PI / 2);
      if (k > 0.7) for (const [x, y, h] of [[30, 30, 50], [12, -30, 40], [40, -10, 62]]) M.cyl(x, y, 70, 5, h, '#f0ece4').cone(x, y, 70 + h, 6, 15, '#4b5a70');
    } },
  { name: 'Schönbrunn Palace', palace: true, at: [['Wien', -4.5, -1.5], ['Vienna', -4.5, -1.5]], ll: [48.1845, 16.3122], scale: 0.7, built: 'Completed 1749', note: 'The summer palace of the Habsburgs, with the Gloriette on the hill above its gardens.',
    model(M) {
      M.box(0, 0, 0, 175, 55, 25, '#e8c458').pyr(0, 0, 25, 177, 57, 8, '#7a7470');
      for (const x of [-100, 100]) M.box(x, 60, 0, 30, 120, 18, '#e8c458');
      M.box(0, -420, 0, 420, 720, 1, LAWN).box(0, -800, 0, 90, 12, 18, '#e8e0cc');
    } },
  { name: "St Stephen's Cathedral", at: [['Wien', 0.2, 0.0], ['Vienna', 0.2, 0.0]], ll: [48.2085, 16.3731], built: 'South tower 1433', note: 'The Stephansdom, with its 136 m south tower and roof of glazed tiles.',
    model(M) { gothicNave(M, 0, 0, 107, 39, 32, '#b8ac98', '#6c7a5a'); M.frustum(-20, -22, 0, 15, 2, 136, '#b8ac98').box(-50, 20, 0, 12, 12, 60, '#b8ac98').dome(-50, 20, 60, 6, 8, LEAD); } },
  { name: 'Hungarian Parliament', at: [['Pest', -0.7, 0.6], ['Budapest', -0.7, 0.6]], ll: [47.507, 19.0456], start: 1885, from: 1896, built: 'Built 1885 to 1904; inaugurated 1896',
    note: "Steindl's Gothic Revival parliament on the Danube, the largest building in Hungary.",
    model(M, Y, s) {
      const k = Y >= 1896 ? 1 : 0.3 + 0.7 * s;
      M.box(0, 0, 0, 123, 268, 28 * k, '#ece6d8').gable(0, 0, 28 * k, 268, 50, 12, '#a5523a', Math.PI / 2);
      M.box(-20, 0, 0, 60, 120, 32 * k, '#ece6d8');
      if (k === 1) {
        M.cyl(-20, 0, 32, 14, 28, '#ece6d8').taper(-20, 0, 60, 14, 4, 30, '#a5523a').cone(-20, 0, 90, 2.5, 6, '#ece6d8');
        for (let i = 0; i < 9; i++) for (const x of [-60, 60]) M.cone(x, -120 + i * 30, 28, 1.6, 14, '#ece6d8');
      }
    } },
  { name: 'Prague Castle and St Vitus Cathedral', palace: true, at: [['Prag', -0.8, 0.5], ['Praha', -0.8, 0.5], ['Prague', -0.8, 0.5]], ll: [50.0909, 14.4005], scale: 0.85, built: 'Cathedral begun 1344, completed 1929',
    note: "The castle of the Bohemian kings; the cathedral's nave and twin western towers were completed in 1929, almost six centuries after its founding.",
    model(M, Y) {
      M.box(0, -60, 0, 420, 40, 20, '#ece4d2').gable(0, -60, 20, 420, 40, 8, GREENROOF).box(0, 60, 0, 420, 40, 20, '#ece4d2');
      gothicNave(M, 60, 0, 60, 40, 39, '#9a9284', '#5a7a6a');
      M.box(50, -24, 0, 18, 18, 75, '#9a9284').dome(50, -24, 75, 9, 21, GREENROOF);
      const k = Y >= 1929 ? 1 : clamp01((Y - 1873) / 56);
      if (k > 0) { gothicNave(M, -5, 0, 70 * k, 40, 39, '#a8a092', '#5a7a6a'); for (const y of [-12, 12]) M.box(-40 * k, y, 0, 12, 12, 50 * k, '#a8a092'); if (k === 1) for (const y of [-12, 12]) M.frustum(-40, y, 50, 11, 1, 32, '#5a6a6a'); }
    } },
  { name: 'Charles Bridge', at: [['Prag', 0.2, 0.3], ['Praha', 0.2, 0.3], ['Prague', 0.2, 0.3]], ll: [50.0865, 14.4114], scale: 0.9, built: 'Completed 1402', note: 'The stone bridge over the Vltava, lined with Baroque statues.',
    model(M) { M.box(0, 0, 0, 516, 10, 13, '#a89c88'); for (const x of [-258, 258]) M.box(x, 0, 0, 14, 14, 40, '#7a7064').pyr(x, 0, 40, 15, 15, 12, SLATE); } },
  { name: 'The Alhambra', at: [['Granada', 0.8, 0.4]], ll: [37.176, -3.5881], scale: 0.7, built: 'Nasrid palaces, 14th century', note: 'The red fortress-palace of the Nasrid emirs above Granada.',
    model(M) {
      M.box(0, 0, 0, 720, 210, 25, '#9a8a6a');
      M.wall([[-340, -80], [-100, -100], [200, -90], [340, -40], [330, 60], [100, 95], [-200, 90], [-345, 60]], 14, 4, '#b5654a', true, 0);
      for (const [x, y] of [[-300, 0], [-150, 70], [80, -60], [260, 30]]) M.box(x, y, 25, 18, 18, 22, '#b5654a');
      M.box(-60, 20, 25, 90, 60, 12, '#c8a080').box(40, 20, 25, 63, 63, 16, '#d8c8a8');
    } },
  { name: 'Sagrada Família', at: [['Barcelona', 0.8, 1.2]], ll: [41.4036, 2.1744], start: 1882, from: 1882, built: 'Begun 1882; still building',
    note: "Gaudí's basilica of the Holy Family; the first bell tower of the Nativity façade was finished in 1925 and the other three by 1930.",
    model(M, Y) {
      M.box(10, 0, 0, 45, 35, Y >= 1893 ? 32 : 12, '#b8a888');
      const towers = Y >= 1930 ? 4 : Y >= 1925 ? 1 : 0;
      for (let i = 0; i < towers; i++) M.taper(-22, -18 + i * 12, 0, 4.5, 1.5, 98, '#b8a888').cone(-22, -18 + i * 12, 98, 1.6, 9, '#d8c8a0');
    } },
  { name: 'El Escorial', at: [['Madrid', -42, 18]], ll: [40.589, -4.1474], scale: 0.8, built: 'Completed 1584', note: 'The royal monastery-palace of Philip II in the Guadarrama foothills.',
    model(M) { quadrangle(M, 0, 0, 207, 161, 25, 20, '#b8b0a0', SLATE); for (const [x, y] of [[-103, -80], [103, -80], [-103, 80], [103, 80]]) M.box(x, y, 0, 11, 11, 55, '#b8b0a0').pyr(x, y, 55, 11, 11, 14, SLATE); M.box(0, 0, 0, 60, 60, 35, '#b8b0a0'); domeOnDrum(M, 0, 0, 35, 15, 14, 28, '#b8b0a0', SLATE, 9); } },
  { name: 'Royal Palace of Madrid', palace: true, at: [['Madrid', -0.8, 0.2]], ll: [40.418, -3.7143], scale: 0.9, built: 'Completed 1755', note: 'The Palacio Real, official residence of the Spanish kings.',
    model(M) { quadrangle(M, 0, 0, 131, 131, 32, 33, '#ece8de', null); M.box(0, -95, 0, 160, 50, 4, GRANITE); } },
  { name: 'Belém Tower and the Jerónimos Monastery', at: [['Lisboa', -6, -1], ['Lisbon', -6, -1]], ll: [38.6916, -9.216], scale: 1.0, built: 'Completed 1519 and 1601', note: 'The Manueline tower guarding the Tagus and the monastery of the navigators.',
    model(M) { M.box(0, -120, 0, 14, 14, 30, '#e8e0cc').box(0, -105, 0, 24, 20, 10, '#e8e0cc'); for (const [x, y] of [[-7, -127], [7, -127]]) M.cyl(x, y, 25, 1.5, 7, '#e8e0cc'); M.box(250, 150, 0, 300, 45, 22, '#e2d6bc').gable(250, 150, 22, 300, 45, 8, TERRACOTTA).box(120, 150, 0, 14, 14, 45, '#e2d6bc'); } },
  { name: 'Mont-Saint-Michel', at: [['Avranches', -9, -9], ['Saint-Malo', 35, -15]], ll: [48.636, -1.511], scale: 1.2, built: 'Abbey 13th century; spire 1897',
    note: 'The abbey on its tidal island, a prison until 1863; the neo-Gothic spire and its gilded Saint Michael were added in 1897.',
    model(M, Y) {
      M.z0 = -70;
      M.box(0, 0, 70, 80, 22, 18, '#9a9080').gable(0, 0, 88, 80, 22, 8, SLATE).box(0, 0, 88, 12, 12, 14, '#9a9080');
      if (Y >= 1897) M.cone(0, 0, 102, 3, 32, '#6a6e72').cone(0, 0, 134, 0.6, 4, GOLD); else M.pyr(0, 0, 102, 12, 12, 8, SLATE);
    } },
  { name: 'Edinburgh Castle', at: [['Edinburgh', -0.5, 0.1]], ll: [55.9486, -3.1999], scale: 1.0, built: '12th century onward', note: 'The fortress on Castle Rock, a volcanic plug above the Old Town.',
    model(M) { M.wall([[-70, -40], [70, -45], [75, 40], [-65, 45]], 12, 4, '#9c9488', true, 4); M.z0 = -80; M.box(-20, 0, 80, 50, 25, 18, '#9c9488').gable(-20, 0, 98, 50, 25, 7, SLATE).box(30, 10, 80, 25, 20, 14, '#9c9488'); } },
  { name: 'Stonehenge', at: [['Salisbury', -3.5, 13]], ll: [51.1789, -1.8262], scale: 3, built: 'About 2500 BC', note: 'The prehistoric circle of sarsens and bluestones on Salisbury Plain, many of its stones fallen.',
    model(M) {
      for (let i = 0; i < 30; i++) { if (i % 7 === 3) continue; const a = i / 30 * Math.PI * 2; M.box(Math.cos(a) * 16.5, Math.sin(a) * 16.5, 0, 2.1, 1.1, 4.1, '#8a8a80', a); if (i % 2 === 0 && i < 20) M.box(Math.cos(a + 0.1) * 16.5, Math.sin(a + 0.1) * 16.5, 4.1, 3.6, 1.0, 0.8, '#8a8a80', a + Math.PI / 2); }
      for (let i = 0; i < 5; i++) { const a = Math.PI * (0.2 + i * 0.3); M.box(Math.cos(a) * 9, Math.sin(a) * 6, 0, 2.2, 1.2, 7, '#8a8a80', a).box(Math.cos(a) * 9, Math.sin(a) * 6, 7, 4.5, 1.1, 1, '#8a8a80', a + Math.PI / 2); }
      M.ring(0, 0, 0, 50, 50, 3, 0.6, '#6f8a58', 24);
    } },
  { name: 'Brussels Palace of Justice', at: [['Brussel', -0.4, -0.5], ['Brussels', -0.4, -0.5]], ll: [50.8366, 4.3517], start: 1866, from: 1883, built: 'Built 1866 to 1883',
    note: "Poelaert's colossal law courts, the largest building raised in the nineteenth century.",
    model(M, Y, s) { const k = Y >= 1883 ? 1 : 0.3 + 0.7 * s; M.box(0, 0, 0, 160, 150, 45 * k, '#c8bca8'); if (k === 1) { M.box(0, 0, 45, 50, 50, 15, '#c8bca8'); domeOnDrum(M, 0, 0, 60, 18, 15, 25, '#c8bca8', '#8a9294', 10); } } },
  { name: 'Stockholm Palace and Riddarholmen Church', palace: true, at: [['Stockholm', 0.2, -0.2]], ll: [59.3268, 18.0717], built: 'Palace 1754; cast-iron spire 1841', note: 'The royal palace on Stadsholmen and the burial church of the Swedish kings.',
    model(M) { quadrangle(M, 0, 0, 120, 115, 30, 30, '#c8b088', null); gothicNave(M, -160, -80, 60, 20, 22, '#9b4a3a', SLATE); M.box(-195, -80, 0, 12, 12, 40, '#9b4a3a').frustum(-195, -80, 40, 10, 1, 50, '#4a4e52'); } },

  { name: 'Pyramids of Giza and the Great Sphinx', at: [['Giza', -4, -1], ['Gizeh', -4, -1], ['al-Qahirah', -12, -3], ['Cairo', -12, -3]], ll: [29.9792, 31.1342], scale: 0.9, built: 'About 2560 BC',
    note: 'The pyramids of Khufu, Khafre and Menkaure, the only wonder of the ancient world still standing.',
    model(M) {
      M.pyr(0, 0, 0, 230, 230, 139, SAND).pyr(-320, -380, 0, 215, 215, 136, '#d2b882').pyr(-560, -780, 0, 103, 103, 62, '#ccb07a');
      for (let i = 0; i < 3; i++) M.pyr(190, -90 + i * 60, 0, 45, 45, 28, '#cdb27e');
      M.box(330, -300, 0, 57, 8, 14, '#c8a878').box(350, -300, 14, 9, 7, 8, '#c8a878');
    } },
  { name: 'Karnak and Luxor Temples', at: [['al-Uqsur', 0.5, 0.8], ['Luxor', 0.5, 0.8]], ll: [25.7188, 32.6573], scale: 0.9, built: 'About 2000 to 1300 BC', note: "Thebes' temples of Amun, with the hypostyle hall's forest of columns; one of Luxor's obelisks stands in Paris since 1836.",
    model(M) {
      M.frustum(-150, 0, 0, 113, 105, 43, '#c8b088');
      for (let i = 0; i < 8; i++) for (let j = 0; j < 12; j++) M.cyl(-90 + i * 12, -66 + j * 12, 0, 2.2, i > 2 && i < 5 ? 21 : 13, '#c8b088');
      M.box(80, 0, 0, 120, 70, 10, '#c8b088').taper(-125, 30, 0, 1.6, 1.0, 30, '#d8c098').cone(-125, 30, 30, 1, 2, GOLD);
    } },
  { name: 'Muhammad Ali Mosque and the Citadel', at: [['al-Qahirah', 1.2, -1.0], ['Cairo', 1.2, -1.0]], ll: [30.0287, 31.2599], start: 1830, from: 1848, built: 'Built 1830 to 1848',
    note: 'The Ottoman-style mosque of Muhammad Ali Pasha above Cairo in the Citadel of Saladin.',
    model(M, Y, s) {
      M.frustum(0, 0, 0, 500, 420, 40, '#b8a07a');
      M.wall([[-200, -150], [200, -160], [210, 150], [-190, 160]], 14, 6, '#c8b088', true, 7);
      const k = Y >= 1848 ? 1 : 0.4 + 0.6 * s;
      M.box(0, 0, 40, 41, 41, 22 * k, '#e8e2d6').box(-50, 0, 40, 50, 50, 10, '#e8e2d6');
      if (k === 1) {
        for (const [x, y] of [[-15, 0], [15, 0], [0, -15], [0, 15]]) M.add('dome', x, y, 62, 18, 18, 9, LEAD);
        M.cyl(0, 0, 62, 11, 6, '#e8e2d6').dome(0, 0, 68, 10.5, 18, LEAD);
        for (const y of [-22, 22]) minaret(M, -25, y, 122, '#e8e2d6', LEAD, 1.6);
      }
    } },
  { name: 'Suez Canal', at: [['Suez', 0, 0]], ll: [29.97, 32.55], start: 1859, from: 1869, built: 'Dug 1859 to 1869', kind: 'path',
    path: [[29.94, 32.56], [30.12, 32.57], [30.33, 32.38], [30.47, 32.35], [30.59, 32.28], [30.86, 32.31], [31.08, 32.30], [31.26, 32.31]], width: 320,
    note: "De Lesseps' canal between the Mediterranean and the Red Sea, opened on 17 November 1869; Britain bought Egypt's shares in 1875." },
  { name: 'Panama Canal', at: [['Ciudad de Panamá', 0, 0], ['Panama City', 0, 0], ['Panama', 0, 0], ['Balboa', 2, 6]], ll: [8.98, -79.52], start: 1881, from: 1914, kind: 'path', built: 'French works 1881 to 1889; built by the United States 1904 to 1914',
    path: [[9.36, -79.90], [9.27, -79.92], [9.20, -79.80], [9.10, -79.70], [9.05, -79.66], [8.99, -79.59], [8.95, -79.56]], width: 300,
    pause: [1889, 1904], note: 'The canal across the Isthmus of Panama, abandoned by the French in 1889 and completed by the United States; opened on 15 August 1914.' },

  { name: 'Taj Mahal', at: [['Agra', 1.6, 0.4]], ll: [27.1751, 78.0421], built: 'Completed 1653', note: "Shah Jahan's white marble tomb for Mumtaz Mahal on the bank of the Yamuna.",
    model(M) {
      M.box(0, 0, 0, 95, 95, 7, '#f2ede3');
      M.box(0, 0, 7, 57, 57, 30, '#f2ede3').add('box', 0, 0, 7, 50, 50, 30, '#f2ede3', Math.PI / 4);
      M.cyl(0, 0, 37, 13, 8, '#f2ede3').onion(0, 0, 45, 18, 26, '#f4f0e8').cone(0, 0, 71, 0.8, 4, GOLD);
      for (const [x, y] of [[-18, -18], [18, -18], [-18, 18], [18, 18]]) M.cyl(x, y, 37, 3.2, 5, '#f2ede3').dome(x, y, 42, 3.6, 4.5, '#f2ede3');
      for (const [x, y] of [[-44, -44], [44, -44], [-44, 44], [44, 44]]) M.taper(x, y, 7, 3, 2.4, 36, '#f2ede3').dome(x, y, 43, 2.8, 4, '#f2ede3');
      for (const x of [-120, 120]) M.box(x, 0, 0, 20, 56, 18, '#a85a3c').dome(x, 0, 18, 7, 7, '#f2ede3');
      M.box(0, -210, 0, 290, 300, 0.6, LAWN).box(0, -210, 0.6, 6, 290, 0.5, WATER).box(0, -380, 0, 60, 20, 24, '#a85a3c');
    } },
  { name: 'The Red Fort and the Jama Masjid', palace: true, at: [['Delhi', 0.6, 0.6]], ll: [28.6562, 77.241],
    built: 'Completed 1648 and 1656', note: "Shah Jahan's fortress-palace of red sandstone and the great mosque of Delhi; after 1857 the fort held a British garrison.",
    // the fort's walls and the mosque's plinth, not the town between them
    keep: [[0, 0, 540], [-740, -610, 95]],
    model(M, Y) {
      const SAND_RED = '#a8503a', PALE = '#f0ece4';
      // the walls, with the Lahori Gate (west) and the Delhi Gate (south) and their barbicans
      M.wall([[-260, -450], [240, -460], [300, 0], [250, 460], [-250, 450], [-300, 0]], 24, 10, SAND_RED, true, 12);
      M.box(-300, 40, 0, 34, 64, 34, SAND_RED).box(-300, 40, 34, 22, 40, 6, SAND_RED);
      for (const y of [16, 64]) M.cyl(-306, y, 34, 5, 6, PALE).dome(-306, y, 40, 5, 6, PALE);
      M.box(0, -460, 0, 60, 30, 34, SAND_RED).box(-360, 40, 0, 40, 70, 12, SAND_RED);
      // within: the Chhatta Chowk bazaar, the Naubat Khana and the Diwan-i-Am, the hall of public audience
      M.box(-220, 40, 0, 120, 14, 7, SAND_RED).gable(-220, 40, 7, 120, 14, 3, '#8a3a2a');
      M.box(-130, 40, 0, 26, 40, 16, SAND_RED);
      M.box(-60, 40, 0, 90, 260, 0.4, '#b9a98c');
      M.box(-30, 40, 0, 26, 62, 13, SAND_RED).box(-30, 40, 13, 30, 66, 1.5, PALE);
      for (const y of [12, 68]) M.cyl(-30, y, 14.5, 3, 4, PALE).dome(-30, y, 18.5, 3, 4, PALE);
      // along the river wall, the marble pavilions: Mumtaz Mahal, Rang Mahal, Khas Mahal, Diwan-i-Khas, the baths
      for (const [y, l, h] of [[-120, 40, 9], [-30, 70, 10], [60, 40, 10], [130, 45, 11], [205, 30, 9]]) {
        M.box(215, y, 0, 34, l, h, MARBLE).box(215, y, h, 37, l + 3, 1.2, MARBLE);
        for (const yy of [y - l / 2 + 4, y + l / 2 - 4]) M.cyl(232, yy, h, 2.6, 3.5, MARBLE).dome(232, yy, h + 3.5, 2.6, 3, GOLD);
      }
      // the water channel of paradise through them, and the Hayat Bakhsh garden with its pavilions and the Moti Masjid
      M.box(196, 40, 0.5, 3, 360, 0.3, WATER);
      M.box(110, 290, 0, 150, 150, 0.35, LAWN).box(110, 290, 0.4, 150, 4, 0.2, WATER).box(110, 290, 0.4, 4, 150, 0.2, WATER);
      for (const [x, y] of [[40, 290], [180, 290]]) M.box(x, y, 0, 16, 16, 7, MARBLE);
      M.box(150, 380, 0, 30, 24, 9, MARBLE);
      for (const x of [140, 150, 160]) M.dome(x, 386, 9, 3.4, 5, MARBLE);
      // after 1857, the barracks of the British garrison where palace courts had stood
      if (Y >= 1858) for (const [x, y] of [[-150, 250], [-150, 330], [-60, 250], [-60, 330], [-150, -250], [-60, -250]]) M.box(x, y, 0, 70, 20, 11, '#e6dccb').gable(x, y, 11, 70, 20, 4, SLATE);
      // the Jama Masjid on its plinth to the south-west, with its gates, prayer hall, domes and minarets
      const mx = -740, my = -610;
      M.box(mx, my, 0, 150, 150, 9, SAND_RED);
      M.wall([[mx - 70, my - 70], [mx + 70, my - 70], [mx + 70, my + 70], [mx - 70, my + 70]], 6, 4, SAND_RED, true, 0);
      for (const [x, y] of [[mx + 75, my], [mx, my - 75], [mx, my + 75]]) M.box(x, y, 9, 22, 22, 18, SAND_RED);
      M.box(mx - 52, my, 9, 30, 90, 16, SAND_RED).box(mx - 52, my, 25, 32, 92, 1.5, PALE);
      for (const [y, r] of [[-26, 9], [0, 12], [26, 9]]) M.cyl(mx - 52, my + y, 26.5, r * 0.8, 4, PALE).onion(mx - 52, my + y, 30.5, r, r * 1.5, PALE);
      for (const y of [-48, 48]) minaret(M, mx - 40, my + y, 50, '#c8806a', PALE, 2.8);
      M.box(mx + 10, my, 9.1, 18, 18, 0.4, WATER);
    } },
  { name: 'The Golden Temple', at: [['Amritsar', 0.2, 0.1]], ll: [31.62, 74.8765], scale: 1.6, built: 'Gilded 1830', note: 'The Harmandir Sahib of the Sikhs, in the middle of its sacred pool, gilded under Ranjit Singh.',
    model(M) { M.box(0, 0, 0, 150, 150, 0.8, WATER).box(0, -40, 0, 6, 70, 1.5, MARBLE).box(0, 0, 0, 20, 20, 12, GOLD).onion(0, 0, 12, 7, 11, GOLD); M.ring(0, 0, 0, 82, 82, 10, 10, WHITE, 24); } },
  { name: 'Mysore Palace', palace: true, at: [['Mysore', 0.3, 0.2]], ll: [12.3052, 76.6552], absent: [1897, 1912], built: 'The old palace burned in 1897; rebuilt 1897 to 1912',
    note: 'The palace of the Wodeyar maharajas; the wooden palace burned in 1897 and the present Indo-Saracenic palace was completed in 1912.',
    model(M, Y) {
      if (Y < 1897) { M.box(0, 0, 0, 80, 50, 14, '#9a7a5a').gable(0, 0, 14, 80, 50, 8, '#6a4a32'); return; }
      M.box(0, 0, 0, 75, 47, 25, '#c8bca8');
      M.cyl(0, 0, 25, 8, 10, '#c8bca8').onion(0, 0, 35, 9.5, 14, '#d88a8a').cone(0, 0, 49, 0.8, 4, GOLD);
      for (const [x, y] of [[-34, -20], [34, -20], [-34, 20], [34, 20]]) M.cyl(x, y, 25, 3, 6, '#c8bca8').onion(x, y, 31, 3.5, 6, '#d88a8a');
    } },
  { name: 'Victoria Terminus', at: [['Bombay', 0.3, 0.4], ['Mumbai', 0.3, 0.4]], ll: [18.9398, 72.8355], start: 1878, from: 1888, built: 'Built 1878 to 1888', note: "Stevens' Gothic railway station, headquarters of the Great Indian Peninsula Railway.",
    model(M, Y, s) { const k = Y >= 1888 ? 1 : 0.3 + 0.7 * s; M.box(0, 0, 0, 100, 30, 24 * k, '#c8a87a').box(0, 30, 0, 30, 60, 24 * k, '#c8a87a'); if (k === 1) { M.gable(0, 0, 24, 100, 30, 8, '#6a5a4a'); M.cyl(0, 0, 24, 9, 10, '#c8a87a').dome(0, 0, 34, 9, 16, '#9a8a6a'); } } },
  { name: 'Shwedagon Pagoda', at: [['Rangoon', 0.3, 1.0], ['Yangon', 0.3, 1.0]], ll: [16.7983, 96.1497], built: 'Gilded stupa, rebuilt 1769', note: 'The great gilded stupa on Singuttara Hill, holiest of the pagodas of Burma.',
    model(M) { M.z0 = -45; M.box(0, 0, 45, 220, 220, 3, '#e0d8c8'); M.bell(0, 0, 48, 32, 99, GOLD); for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; M.bell(Math.cos(a) * 70, Math.sin(a) * 70, 48, 4, 16, GOLD); } } },
  { name: 'Temple of the Tooth', at: [['Kandy', 0.2, 0.1]], ll: [7.2936, 80.6413], scale: 2.0, built: 'Completed 1782', note: 'The temple of the Sacred Tooth Relic of the Buddha in the royal palace of Kandy.',
    model(M) { M.box(0, 0, 0, 60, 40, 10, WHITE).gable(0, 0, 10, 60, 40, 8, TERRACOTTA).cyl(-36, 0, 0, 7, 12, WHITE).cone(-36, 0, 12, 8, 6, TERRACOTTA).box(0, -50, 0, 90, 40, 0.5, WATER); } },
  { name: 'Angkor Wat', at: [['Siem Reap', 3, 6], ['Batdâmbâng', 72, 34], ['Battambang', 72, 34]], ll: [13.4125, 103.867], scale: 0.4, built: 'Completed about 1150',
    note: "The temple-mountain of Suryavarman II in its moat; the French explorer Henri Mouhot's account of 1860 made it famous in Europe.",
    model(M) {
      quadrangle(M, 0, 0, 1500, 1300, 190, 0.8, WATER, null);
      M.box(0, 0, 0, 1300, 1120, 0.6, '#5f7f4a');
      quadrangle(M, 0, 0, 1025, 800, 8, 5, '#8c867a', null);
      M.box(0, 0, 0, 215, 187, 13, '#8c867a').box(0, 0, 13, 115, 100, 13, '#8c867a').box(0, 0, 26, 75, 75, 13, '#8c867a');
      M.bell(0, 0, 39, 15, 26, '#8c867a');
      for (const [x, y] of [[-30, -30], [30, -30], [-30, 30], [30, 30]]) M.bell(x, y, 26, 10, 24, '#8c867a');
      M.box(0, -560, 0, 12, 340, 2, '#8c867a');
    } },
  { name: 'Wat Arun and the Grand Palace', palace: true, at: [['Bangkok', -0.4, 0.0]], ll: [13.7437, 100.4889], scale: 1.0, built: 'Prang completed 1851', note: 'The Temple of Dawn on the Chao Phraya and, across the river, the Grand Palace of the Chakri kings.',
    model(M) {
      M.taper(0, 0, 0, 26, 3, 70, '#d8d0c0').cone(0, 0, 70, 2, 12, GOLD);
      for (const [x, y] of [[-35, -35], [35, -35], [-35, 35], [35, 35]]) M.taper(x, y, 0, 8, 1, 30, '#d8d0c0');
      M.wall([[200, -150], [550, -150], [550, 200], [200, 200]], 8, 4, WHITE, true, 0);
      for (const [x, y] of [[300, 0], [420, 60], [460, -60]]) M.box(x, y, 0, 50, 24, 12, WHITE).gable(x, y, 12, 54, 28, 16, '#c85a2a');
      M.bell(380, -100, 0, 14, 38, GOLD);
    } },

  { name: 'The Forbidden City', palace: true, at: [['Peking', 0.0, 0.3], ['Beijing', 0.0, 0.3]], ll: [39.9163, 116.3972], scale: 0.45, built: 'Completed 1420',
    note: 'The palace of the Ming and Qing emperors behind its red walls and moat: the Meridian Gate, the three great halls of the outer court on their terrace of white marble, the palaces of the inner court, the Six Eastern and Six Western Palaces, the Imperial Garden; the Gate of Heavenly Peace before it and Jingshan behind.',
    // the palace within its moat (a grid of circles), the avenue to the Gate of Heavenly Peace, Jingshan
    keep: [[-287, -400, 196], [0, -400, 196], [287, -400, 196], [-287, -133, 196], [0, -133, 196], [287, -133, 196],
      [-287, 133, 196], [0, 133, 196], [287, 133, 196], [-287, 400, 196], [0, 400, 196], [287, 400, 196],
      [0, -585, 75], [0, -680, 75], [0, -775, 75], [0, -855, 90], [0, 700, 150]],
    model(M) {
      const R = '#a33a2a', Y = GOLD, W = MARBLE, GREEN = '#4f7a52';
      // the walls with their coping of yellow tiles, the corner towers with their crossed roofs
      quadrangle(M, 0, 0, 753, 961, 9, 10, R, Y);
      for (const [x, y] of [[-376, -480], [376, -480], [-376, 480], [376, 480]]) {
        M.box(x, y, 10, 20, 20, 9, R).hip(x, y, 18.7, 32, 18, 6, Y).hip(x, y, 18.7, 32, 18, 6, Y, Math.PI / 2)
          .box(x, y, 21, 12, 12, 4, R).pyr(x, y, 24.7, 20, 20, 7, Y);
      }
      // the Meridian Gate: its wings reaching south, the hall above, a pavilion at each end of the wings
      // (the platforms stand a little above the walls' coping, which runs on inside them)
      M.box(0, -480, 0, 126, 36, 13.4, R);
      for (const s of [-1, 1]) {
        M.box(s * 50, -546, 0, 26, 96, 13.4, R);
        M.box(s * 50, -546, 13, 10, 70, 5, R).hip(s * 50, -546, 17.7, 74, 14, 3.5, Y, Math.PI / 2);
        for (const y of [-506, -586]) M.box(s * 50, y, 13, 16, 16, 7, R).pyr(s * 50, y, 19.7, 24, 24, 8, Y);
      }
      chineseHall(M, 0, -478, 13, 60, 25, 11, 2, R, Y);
      // the Gate of Supreme Harmony, and the long galleries about the court before the great halls
      M.box(0, -330, 0, 64, 32, 3, W);
      chineseHall(M, 0, -330, 3, 50, 22, 11, 2, R, Y);
      for (const s of [-1, 1]) {
        M.box(s * 105, -240, 0, 10, 140, 6, R).hip(s * 105, -240, 5.7, 144, 14, 3.5, Y, Math.PI / 2);
        chineseHall(M, s * 105, -240, 0, 30, 18, 10, 2, R, Y, Math.PI / 2);
      }
      // the terrace of three tiers, and on it the halls of Supreme, Central and Preserving Harmony
      for (let i = 0; i < 3; i++) M.box(0, -95, i * 2.7, 130 - i * 8, 230 - i * 8, 2.7, W);
      chineseHall(M, 0, -150, 8.1, 64, 37, 14, 2, R, Y);
      M.box(0, -105, 8.1, 24, 24, 9, R).pyr(0, -105, 16.8, 32, 32, 9, Y).cone(0, -105, 25.6, 1.4, 2.2, Y);
      chineseHall(M, 0, -60, 8.1, 46, 24, 11, 2, R, Y);
      // the inner court within its own walls: the Gate of Heavenly Purity, the Palace of Heavenly Purity,
      // the Hall of Union, the Palace of Earthly Tranquillity
      quadrangle(M, 0, 135, 120, 190, 3, 7, R, Y);
      M.box(0, 40, 0, 56, 26, 2.6, W);
      chineseHall(M, 0, 40, 2.6, 48, 18, 10, 1, R, Y);
      M.box(0, 142, 0, 90, 130, 2.6, W);
      chineseHall(M, 0, 105, 2.6, 46, 22, 12, 2, R, Y);
      M.box(0, 145, 2.6, 16, 16, 8, R).pyr(0, 145, 10.3, 22, 22, 7, Y);
      chineseHall(M, 0, 182, 2.6, 46, 18, 11, 2, R, Y);
      // the Imperial Garden: the Hall of Imperial Peace, four pavilions, the Hill of Accumulated Elegance
      quadrangle(M, 0, 300, 130, 90, 2, 6, R, Y);
      chineseHall(M, 0, 305, 0, 30, 16, 9, 1, R, Y);
      for (const [x, y] of [[-45, 278], [45, 278], [-45, 325], [45, 325]]) M.box(x, y, 0, 9, 9, 5, R).pyr(x, y, 4.7, 14, 14, 6, GREEN);
      M.frustum(-25, 330, 0, 20, 8, 11, '#8a8274').box(-25, 330, 11, 5, 5, 3.5, R).pyr(-25, 330, 14.2, 8, 8, 3.5, Y);
      // the Gate of Divine Prowess in the north wall, the East and West Glorious Gates
      M.box(0, 480, 0, 76, 26, 13.4, R);
      chineseHall(M, 0, 480, 13.4, 44, 18, 10, 2, R, Y);
      for (const s of [-1, 1]) {
        M.box(s * 376, -360, 0, 26, 40, 13.4, R);
        chineseHall(M, s * 376, -360, 13.4, 34, 16, 9, 2, R, Y, Math.PI / 2);
      }
      for (const s of [-1, 1]) {
        // the Halls of Literary Glory (east) and of Military Eminence (west), each in its walled court
        quadrangle(M, s * 230, -300, 120, 150, 2, 6, R, Y);
        chineseHall(M, s * 230, -325, 0, 36, 18, 10, 1, R, Y);
        chineseHall(M, s * 230, -270, 0, 30, 16, 9, 1, R, Y);
        // the Six Palaces of each side: two rows of three walled courts, each with its front and rear halls
        for (let i = 0; i < 2; i++) for (let j = 0; j < 3; j++) {
          const cx = s * (95 + i * 55), cy = 75 + j * 58;
          quadrangle(M, cx, cy, 50, 52, 1.5, 5, R, Y);
          chineseHall(M, cx, cy + 9, 0, 26, 13, 7, 1, R, Y);
          chineseHall(M, cx, cy - 13, 0, 20, 10, 6, 1, R, Y);
        }
        // the Hall of Mental Cultivation (west), where the emperors lived from 1723, and the Hall of
        // Ancestral Worship (east)
        quadrangle(M, s * 110, 10, 70, 50, 1.5, 5, R, Y);
        chineseHall(M, s * 110, 14, 0, 34, 14, 8, 1, R, Y);
      }
      // the Palace of Tranquil Longevity in the east, with its Nine Dragon Screen
      quadrangle(M, 300, 245, 110, 370, 2, 6, R, Y);
      M.box(300, 82, 0, 30, 3, 6, '#3d6a8a');
      chineseHall(M, 300, 120, 0, 40, 18, 10, 2, R, Y);
      chineseHall(M, 300, 165, 0, 34, 16, 9, 1, R, Y);
      chineseHall(M, 300, 240, 0, 30, 14, 8, 1, R, Y);
      chineseHall(M, 300, 340, 0, 30, 14, 8, 1, R, Y);
      // the princes' Southern Three Places under green tiles; the Palace of Compassion and Tranquillity
      // and the courts of the west
      quadrangle(M, 300, -120, 100, 120, 2, 5, R, GREEN);
      for (const y of [-150, -120, -90]) chineseHall(M, 300, y, 0, 30, 12, 6, 1, R, GREEN);
      quadrangle(M, -300, -40, 100, 140, 2, 6, R, Y);
      chineseHall(M, -300, -25, 0, 36, 18, 10, 2, R, Y);
      chineseHall(M, -300, -75, 0, 26, 12, 7, 1, R, Y);
      quadrangle(M, -300, 260, 110, 220, 2, 6, R, Y);
      for (const y of [190, 250, 310]) chineseHall(M, -300, y, 0, 32, 14, 8, 1, R, Y);
      // Jingshan behind the moat, the pavilion of Everlasting Spring on its top
      M.frustum(0, 700, 0, 260, 60, 45, '#5f7a48');
      M.box(0, 700, 45, 10, 10, 6, R).pyr(0, 700, 50.7, 15, 15, 5, Y).box(0, 700, 55, 6, 6, 2, R).pyr(0, 700, 56.7, 9, 9, 4, Y);
      // before the palace: the Gate of Uprightness and the Gate of Heavenly Peace on their red platforms,
      // the avenue between them walled, the two columns of white marble before the gate
      M.box(0, -700, 0, 110, 36, 12, R);
      chineseHall(M, 0, -700, 12, 58, 24, 11, 2, R, Y);
      for (const s of [-1, 1]) M.box(s * 60, -640, 0, 3, 82, 6, R).box(s * 60, -771.5, 0, 3, 105, 6, R);
      M.box(0, -845, 0, 120, 40, 13, R);
      chineseHall(M, 0, -845, 13, 60, 26, 12, 2, R, Y);
      for (const s of [-1, 1]) M.cyl(s * 40, -885, 0, 0.7, 9.6, W).cyl(s * 40, -885, 9.6, 1.4, 0.6, W);
    } },
  { name: 'Temple of Heaven', at: [['Peking', 1.3, -2.9], ['Beijing', 1.3, -2.9]], ll: [39.8822, 116.4066], scale: 1.0, built: 'Completed 1420', note: 'The Hall of Prayer for Good Harvests, where the emperors prayed each winter; lightning burned it in 1889 and it was rebuilt.',
    model(M) {
      for (let i = 0; i < 3; i++) M.cyl(0, 0, i * 2, 45 - i * 8, 2, MARBLE);
      M.cyl(0, 0, 6, 16, 9, '#a33a2a').cone(0, 0, 15, 20, 5, '#2c4a8a').cyl(0, 0, 18, 13, 5, '#a33a2a').cone(0, 0, 23, 16, 5, '#2c4a8a').cyl(0, 0, 26, 10, 4, '#a33a2a').cone(0, 0, 30, 12, 7, '#2c4a8a').cone(0, 0, 37, 1, 3, GOLD);
      M.box(0, -250, 0, 10, 400, 3, MARBLE);
      M.cyl(0, -480, 0, 30, 2, MARBLE).cyl(0, -480, 2, 7, 6, '#a33a2a').cone(0, -480, 8, 9, 5, '#2c4a8a');
    } },
  { name: 'The Great Wall at Badaling', at: [['Peking', -45, 50], ['Beijing', -45, 50]], ll: [40.3588, 116.0204], drape: true, scale: 2.2, built: 'Ming wall, 1505', note: 'The Ming Great Wall crossing the hills north of Peking, guarding the pass of Juyongguan.',
    model(M) {
      const pts = [[-1000, -200], [-760, -60], [-560, -160], [-380, 30], [-180, -40], [0, 120], [200, 40], [380, 200], [560, 120], [760, 260], [980, 180]];
      M.wall(pts, 8, 6, '#8c8274', false, 0);
      for (const [x, y] of pts) M.box(x, y, 0, 12, 12, 13, '#8c8274').pyr(x, y, 13, 9, 9, 4, '#5a5048');
    } },
  { name: 'The Porcelain Tower of Nanking', at: [['Nanking', 0.6, -1.1], ['Nanjing', 0.6, -1.1]], ll: [32.0037, 118.7787], to: 1856, scale: 1.4, built: 'Completed 1431; destroyed 1856',
    note: 'The nine-storey pagoda of white porcelain bricks at the Bao’en Temple, counted among the wonders of the medieval world; destroyed in the Taiping war in 1856.',
    model(M) { pagoda(M, 0, 0, 9, 20, 8.4, '#f4f2ec', '#4a8a5a', 0.93, true); } },
  { name: 'Potala Palace', palace: true, at: [['Lhasa', -0.6, 0.2]], ll: [29.6578, 91.1169], scale: 0.9, built: 'Completed 1694', note: 'The winter palace of the Dalai Lamas on the Red Hill of Lhasa.',
    model(M) { M.z0 = -20; M.box(0, 0, 20, 320, 70, 60, '#f0ece2').box(0, 0, 80, 100, 50, 35, '#8c2a2a'); for (const x of [-30, 0, 30]) M.pyr(x, 0, 115, 14, 14, 8, GOLD); } },
  { name: 'Kyoto: Tō-ji and Kinkaku-ji', at: [['Kyoto', 0.2, -0.6]], ll: [34.9806, 135.7477], scale: 1.6, built: 'Pagoda rebuilt 1644', note: 'The five-storey pagoda of Tō-ji, tallest in Japan, and the Golden Pavilion in the north of the city.',
    model(M) { pagoda(M, 0, 0, 5, 14, 10.5, '#8a5a3a', '#3b3d42', 0.88); M.box(200, 900, 0, 60, 60, 0.6, WATER).box(200, 900, 0, 15, 12, 12, GOLD).pyr(200, 900, 12, 18, 15, 4, '#5a4a32'); } },
  { name: 'Edo Castle', palace: true, at: [['Edo', 0.0, 0.3], ['Tokyo', 0.0, 0.3]], ll: [35.6852, 139.7528], scale: 0.6, built: 'Completed 1636', rename: [[1868, 'The Imperial Palace, Tokyo']],
    note: "The seat of the Tokugawa shoguns; the emperor moved here in 1868 and it became the Imperial Palace, rebuilt as the Meiji Palace in 1888.",
    model(M, Y) {
      quadrangle(M, 0, 0, 1120, 1000, 60, 0.8, WATER, null);
      M.wall([[-480, -420], [480, -420], [480, 420], [-480, 420]], 14, 10, '#8a8478', true, 0);
      if (Y >= 1888) { M.box(0, 0, 0, 120, 70, 14, '#d8ccb4').pyr(0, 0, 14, 140, 90, 18, '#3b3d42'); }
      else { M.box(0, 0, 0, 90, 60, 10, '#d8ccb4').gable(0, 0, 10, 100, 70, 14, '#3b3d42'); }
      M.box(-300, 200, 14, 30, 30, 12, WHITE).pyr(-300, 200, 26, 40, 40, 10, '#3b3d42');
    } },

  { name: 'The Kaaba and the Masjid al-Haram', at: [['Mecca', 0.0, 0.0], ['Makkah', 0, 0]], ll: [21.4225, 39.8262], scale: 1.2, built: 'Ottoman arcades 1577', note: 'The holiest site of Islam, the Kaaba within the Ottoman arcades of the Great Mosque.',
    model(M) {
      M.ring(0, 0, 0, 120, 95, 14, 10, '#e8e2d6', 28);
      for (let i = 0; i < 28; i++) { const a = (i + 0.5) / 28 * Math.PI * 2; M.dome(Math.cos(a) * 120, Math.sin(a) * 95, 10, 4, 5, '#d8d0c0'); }
      M.box(0, 0, 0, 12, 10, 13, '#1a1a1a').box(0, 0, 9, 12.2, 10.2, 1, '#b08a3a');
      for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; minaret(M, Math.cos(a) * 132, Math.sin(a) * 106, 40, '#e8e2d6', '#d8d0c0', 2); }
    } },
  { name: 'The Dome of the Rock', at: [['Kudüs', 0.3, 0.0], ['Jerusalem', 0.3, 0.0], ['al-Quds', 0.3, 0]], ll: [31.778, 35.2354], scale: 1.4, built: 'Completed 691', note: 'The shrine on the Temple Mount; in this age its great dome was sheathed in lead, gilded only in the 1960s.',
    model(M, Y) {
      M.box(0, 0, 0, 300, 480, 4, '#d8ccb0');
      M.add('cyl', 0, 60, 4, 52, 52, 11, '#3f6f9a').cyl(0, 60, 15, 11.5, 9, '#3f6f9a').dome(0, 60, 24, 11, 12, Y >= 1960 ? GOLD : '#5f6260');
      M.box(0, -190, 4, 80, 55, 12, '#d8ccb0').dome(0, -170, 16, 6, 8, '#5f6260');
    } },
  { name: 'Naqsh-e Jahan Square and the Shah Mosque', at: [['Esfahan', 0.2, 0.0], ['Isfahan', 0.2, 0.0]], ll: [32.6575, 51.6777], scale: 0.9, built: 'Completed 1629', note: "Shah Abbas' great square, with the Shah Mosque, the Sheikh Lotfollah Mosque and the Ali Qapu palace.",
    model(M) {
      quadrangle(M, 0, 0, 165, 512, 12, 12, '#c8a878', null);
      M.box(0, 0, 0, 140, 480, 0.6, '#d8c8a0').box(0, 0, 0.6, 30, 200, 0.4, WATER);
      M.box(0, -275, 0, 30, 10, 33, '#c8a878').box(0, -320, 0, 90, 90, 22, '#c8a878').cyl(0, -320, 22, 18, 10, '#3a8aa8').dome(0, -320, 32, 18, 28, '#3a8aa8');
      for (const x of [-12, 12]) minaret(M, x, -280, 42, '#3a8aa8', '#3a8aa8', 2);
      M.box(-90, 40, 0, 30, 30, 15, '#c8a878').cyl(-95, 40, 15, 11, 5, '#d8c09a').dome(-95, 40, 20, 11, 14, '#d8c09a');
      M.box(90, -30, 0, 30, 40, 38, '#c8a878');
    } },
  { name: 'The Registan', at: [['Samarkand', 0.2, 0.1]], ll: [39.6548, 66.9757], scale: 1.0, built: 'Completed 1660', note: 'The three madrasas of Samarkand around its public square, Ulugh Beg’s, Sher-Dor and Tilya-Kori.',
    model(M) {
      for (const [x, y, rz] of [[-70, 0, 0], [70, 0, Math.PI], [0, 70, -Math.PI / 2]]) {
        M.add('box', x, y, 0, 55, 60, 18, '#c8b088', rz);
        const fx = x * 0.62, fy = y * 0.62;
        M.add('box', fx, fy, 0, 8, 34, 34, '#2f7a9a', rz);
        M.cyl(x * 1.05, y * 1.05, 18, 8, 6, '#2f7a9a').dome(x * 1.05, y * 1.05, 24, 8, 12, '#2f7a9a');
        for (const s of [-1, 1]) { const ox = rz === 0 || rz === Math.PI ? 0 : s * 30, oy = rz === 0 || rz === Math.PI ? s * 30 : 0; M.cyl(fx + ox, fy + oy, 0, 3, 33, '#c8b088'); }
      }
      M.box(0, 0, 0, 90, 90, 0.5, '#b8a080');
    } },
  { name: 'Kalyan Minaret', at: [['Bukhoro', 0.1, 0.1], ['Bukhara', 0.1, 0.1]], ll: [39.7757, 64.4141], scale: 1.6, built: 'Completed 1127', note: 'The Tower of Death of Bukhara, beside the Kalyan Mosque, spared by Genghis Khan.',
    model(M) { M.taper(0, 0, 0, 4.6, 3.0, 44, '#c8a878').cyl(0, 0, 44, 3.6, 5, '#c8a878').box(60, 0, 0, 127, 78, 12, '#c8a878').cyl(100, 0, 12, 9, 4, '#2f7a9a').dome(100, 0, 16, 9, 14, '#2f7a9a'); } },
  { name: 'Djinguereber Mosque', at: [['Timbuktu', 0.1, 0.0], ['Tombouctou', 0.1, 0]], ll: [16.7703, -3.0091], scale: 1.8, built: 'Completed 1327', note: 'The great mud-brick mosque of Timbuktu, built for Mansa Musa of Mali.',
    model(M) { M.box(0, 0, 0, 70, 45, 8, '#b08a5a'); M.frustum(-30, 0, 0, 9, 5, 16, '#b08a5a').frustum(30, -10, 0, 7, 4, 12, '#b08a5a'); for (let i = 0; i < 6; i++) M.box(-30, -4 + i * 1.6, 4 + i * 2, 12, 0.5, 0.5, '#6a4a2a'); } },
  { name: 'Castle of Good Hope', at: [['Cape Town', 0.3, 0.1], ['Kaapstad', 0.3, 0.1]], ll: [-33.9258, 18.4276], scale: 1.6, built: 'Completed 1679', note: 'The pentagonal fort of the Dutch East India Company at the Cape.',
    model(M) { const pts = []; for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2 + 0.3; pts.push([Math.cos(a) * 90, Math.sin(a) * 90]); } M.wall(pts, 10, 8, '#c8b088', true, 0); for (const [x, y] of pts) M.add('box', x, y, 0, 28, 28, 10, '#c8b088', Math.atan2(y, x) + Math.PI / 4); M.box(0, 0, 0, 60, 14, 12, '#e8dcc0'); } },

  { name: 'Statue of Liberty', at: [['New York', -3.2, -5.0]], ll: [40.6892, -74.0445], start: 1884, from: 1886, built: 'Dedicated 28 October 1886', scale: 1.4,
    note: "Liberty Enlightening the World, Bartholdi's gift of the French people, raised on Fort Wood on Bedloe's Island.",
    model(M, Y, s) {
      M.add('box', 0, 0, 0, 90, 90, 6, '#a89c88', 0).add('box', 0, 0, 0, 90, 90, 6, '#a89c88', Math.PI / 4);
      M.frustum(0, 0, 6, 20, 16, 41 * (Y >= 1886 ? 1 : s), GRANITE);
      if (Y >= 1886) {
        M.taper(0, 0, 47, 6.5, 3.6, 26, '#5f9e8f').dome(0, 0, 73, 2.6, 5, '#5f9e8f').cone(0, 0, 76, 3.2, 2, '#5f9e8f');
        M.beam([2.5, 0, 66], [4.5, 0, 84], 2.2, '#5f9e8f').cone(4.6, 0, 84, 1.6, 4, GOLD);
      }
    } },
  { name: 'Brooklyn Bridge', at: [['New York', 1.4, -0.6]], ll: [40.7061, -73.9969], start: 1869, from: 1883, rot: 30, built: 'Built 1869 to 1883',
    note: "Roebling's steel-wire suspension bridge over the East River, the longest in the world when it opened on 24 May 1883.",
    model(M, Y) {
      const towerH = Y >= 1876 ? 84 : 84 * clamp01((Y - 1869) / 7);
      for (const x of [-243, 243]) { M.box(x, 0, 0, 20, 40, towerH, '#b8a88e'); if (towerH === 84) M.box(x, 0, 30, 21, 10, 36, '#4a4438'); }
      if (Y >= 1877) for (const y of [-12, 12]) {
        M.beam([-243, y, 82], [0, y, 46], 1.6, DARK).beam([0, y, 46], [243, y, 82], 1.6, DARK);
        M.beam([-243, y, 82], [-520, y, 41], 1.6, DARK).beam([243, y, 82], [520, y, 41], 1.6, DARK);
      }
      if (Y >= 1883) M.box(0, 0, 40, 1100, 26, 3, '#6c5a48');
    } },
  { name: 'Woolworth Building', at: [['New York', 0.4, 0.3]], ll: [40.7124, -74.0083], from: 1913, built: 'Completed 1913', note: "Cass Gilbert's 'Cathedral of Commerce', the tallest building in the world from 1913 to 1930.",
    model(M) { M.box(0, 0, 0, 60, 45, 120, '#e0d8c8').box(0, 0, 120, 28, 28, 70, '#e0d8c8').pyr(0, 0, 190, 28, 28, 40, COPPER).cone(0, 0, 230, 1.2, 11, GOLD); } },
  { name: 'Chrysler Building', at: [['New York', 1.0, 4.2]], ll: [40.7516, -73.9755], from: 1930, built: 'Completed 1930', note: "Van Alen's Art Deco tower, briefly the tallest building in the world, with its stainless-steel crown.",
    model(M) { M.box(0, 0, 0, 60, 60, 60, '#c8c0b0').box(0, 0, 60, 46, 46, 140, '#c8c0b0').box(0, 0, 200, 28, 28, 40, '#c8c0b0').frustum(0, 0, 240, 22, 6, 40, '#c8ccd0').cone(0, 0, 280, 1.8, 39, '#c8ccd0'); } },
  { name: 'Empire State Building', at: [['New York', 0.4, 3.4]], ll: [40.7484, -73.9857], from: 1931, built: 'Completed 1931', note: 'The 102-storey tower raised in 410 days, the tallest building in the world for forty years.',
    model(M) { M.box(0, 0, 0, 130, 60, 25, '#b8b0a4').box(0, 0, 25, 64, 44, 240, '#b8b0a4').box(0, 0, 265, 40, 30, 50, '#b8b0a4').cyl(0, 0, 315, 7, 50, '#a8a49c').cone(0, 0, 365, 2.5, 78, '#a8a49c'); } },
  { name: 'United States Capitol', at: [['Washington D.C.', 0, 0], ['Annapolis', -40, -5], ['Washington', 0, 0]], ll: [38.8899, -77.0091], built: 'Old dome 1824; extension 1851 to 1868; new dome 1855 to 1866',
    note: "The seat of Congress; Walter's extension doubled its length and the cast-iron dome, built through the Civil War, was completed in 1866.",
    model(M, Y) {
      M.box(0, 0, 0, 110, 70, 25, '#efece4');
      if (Y >= 1857) for (const x of [-110, 110]) M.box(x, 0, 0, Y >= 1859 ? 70 : 50, 100, 22, '#efece4');
      else for (const x of [-70, 70]) M.box(x, 0, 0, 40, 50, 20, '#efece4');
      if (Y < 1856) M.cyl(0, 0, 25, 16, 6, '#efece4').dome(0, 0, 31, 16, 14, '#7a8a80');
      else if (Y < 1866) M.cyl(0, 0, 25, 22, 20 * clamp01((Y - 1855) / 8), '#efece4');
      else M.cyl(0, 0, 25, 23, 22, '#efece4').dome(0, 0, 47, 20, 32, '#efece4').cyl(0, 0, 78, 4, 7, '#efece4').cone(0, 0, 85, 1.5, 6, '#6a6e62');
    } },
  { name: 'Washington Monument', at: [['Washington D.C.', -2.2, 0], ['Annapolis', -42.2, -5], ['Washington', -2.2, 0]], ll: [38.8895, -77.0353], start: 1848, from: 1848, built: 'Begun 1848; halted at 46 m in 1854; resumed 1879; completed 1884',
    note: "The obelisk to George Washington; work stopped for want of money and war at 152 feet, and the marble of the upper shaft is a slightly different shade.",
    model(M, Y) {
      const h = Y < 1854 ? 46 * (Y - 1847) / 7 : Y < 1879 ? 46 : Y < 1884 ? 46 + 106 * (Y - 1879) / 5 : 152;
      const w = 16.8 - 6.3 * (h / 152);
      M.frustum(0, 0, 0, 16.8, Math.min(16.8, 16.8 - 6.3 * Math.min(h, 46) / 152), Math.min(h, 46), '#e6dfd0');
      if (h > 46) M.frustum(0, 0, 46, 16.8 - 6.3 * 46 / 152, w, h - 46, '#f2efe6');
      if (Y >= 1884) M.pyr(0, 0, 152, 10.5, 10.5, 17, '#f2efe6');
      if (Y >= 1854 && Y < 1879) M.box(0, 0, 46, 8, 8, 3, '#8a7a60');
    } },
  { name: 'The White House', palace: true, at: [['Washington D.C.', -2.6, 1.0], ['Annapolis', -42.6, -4], ['Washington', -2.6, 1.0]], ll: [38.8977, -77.0365], scale: 1.5, built: 'Completed 1800; rebuilt 1817', note: 'The executive mansion, rebuilt after the British burned it in 1814.',
    model(M) { M.box(0, 0, 0, 52, 26, 21, WHITE).add('cyl', 0, -13, 0, 26, 14, 18, WHITE).box(0, 16, 0, 30, 8, 18, WHITE); } },
  { name: 'Independence Hall', at: [['Philadelphia', 0.2, 0.1]], ll: [39.9489, -75.15], scale: 2.0, built: 'Completed 1753', note: 'Where the Declaration of Independence and the Constitution were debated and signed.',
    model(M) { M.box(0, 0, 0, 33, 15, 12, '#a0523e').gable(0, 0, 12, 33, 15, 5, SLATE).box(0, -11, 0, 9, 8, 26, '#a0523e').cyl(0, -11, 26, 3, 8, WHITE).cone(0, -11, 34, 2, 7, WHITE); } },
  { name: 'Parliament Hill', at: [['Ottawa', 0.2, 0.3]], ll: [45.4236, -75.7009], start: 1859, from: 1866, built: 'Centre Block 1859 to 1866; burned 1916; rebuilt 1916 to 1922; Peace Tower 1927',
    note: "The Gothic Revival parliament of Canada; the Centre Block burned on 3 February 1916 and was rebuilt, with the Peace Tower, by 1927.",
    model(M, Y, s) {
      const k = Y >= 1866 ? 1 : 0.3 + 0.7 * s, wall = '#c8b890', roof = COPPER;
      for (const x of [-150, 150]) M.box(x, -80, 0, 50, 90, 18 * k, wall).gable(x, -80, 18 * k, 90, 50, 8, roof, Math.PI / 2);
      if (Y >= 1916 && Y < 1920) { M.box(0, 0, 0, 145, 45, 8, '#6a5e4a'); return; }
      M.box(0, 0, 0, 145, 45, 20 * k, wall).gable(0, 0, 20 * k, 145, 45, 9, roof);
      if (Y < 1916 && k === 1) M.box(0, -26, 0, 12, 12, 55, wall).pyr(0, -26, 55, 12, 12, 25, roof);
      if (Y >= 1920) { const t = Y >= 1927 ? 1 : 0.5; M.box(0, -26, 0, 12, 12, 75 * t, wall); if (t === 1) M.pyr(0, -26, 75, 12, 12, 17, roof); }
      M.cyl(0, 40, 0, 15, 18 * k, wall).cone(0, 40, 18 * k, 16, 20, roof);
    } },
  { name: 'Château Frontenac', at: [['Quebec City', 0.2, 0.1], ['Québec', 0.2, 0.1], ['Quebec', 0.2, 0.1]], ll: [46.8118, -71.2054], from: 1893, scale: 1.4, built: 'Opened 1893', note: "The Canadian Pacific Railway's château-style hotel above the St Lawrence.",
    model(M, Y) { M.box(0, 0, 0, 60, 40, 30, '#8a4a3a').pyr(0, 0, 30, 60, 40, 20, COPPER); for (const [x, y] of [[-30, -20], [30, -20], [-30, 20]]) M.cyl(x, y, 0, 6, 34, '#8a4a3a').cone(x, y, 34, 7, 16, COPPER); if (Y >= 1924) M.box(10, 30, 0, 22, 22, 70, '#8a4a3a').pyr(10, 30, 70, 22, 22, 22, COPPER); } },
  { name: 'Metropolitan Cathedral of Mexico City', at: [['Ciudad de México', 0.1, 0.1], ['Mexico City', 0.1, 0.1], ['México', 0.1, 0.1]], ll: [19.4346, -99.1332], built: 'Completed 1813', note: 'The cathedral on the Zócalo, built over the ruins of the Templo Mayor of Tenochtitlan.',
    model(M) { gothicNave(M, 0, 0, 110, 55, 30, '#b8a890', '#8a8070'); for (const y of [-22, 22]) M.box(-55, y, 0, 15, 15, 55, '#b8a890').add('bell', -55, y, 55, 12, 12, 12, '#b8a890'); M.cyl(20, 0, 30, 10, 10, '#b8a890').dome(20, 0, 40, 10, 16, '#d8c8a0'); } },
  { name: 'Teotihuacan', at: [['Ciudad de México', 38, 30], ['Mexico City', 38, 30], ['México', 38, 30]], ll: [19.6925, -98.8438], scale: 0.7, built: 'About 200 AD', note: 'The ruined city of the Pyramids of the Sun and the Moon, on the Avenue of the Dead.',
    model(M) { stepPyramid(M, 0, 0, 225, 50, 65, 5, '#9a8a70'); stepPyramid(M, -60, 800, 145, 40, 43, 4, '#9a8a70'); M.box(-30, 300, 0, 40, 1300, 1, '#a89878'); } },
  { name: 'Chichén Itzá', at: [['Mérida', 110, -50], ['Merida', 110, -50], ['Yucatán', 60, -20]], ll: [20.6843, -88.5678], scale: 1.6, built: 'About 1000 AD', note: 'El Castillo, the step pyramid of Kukulcán, amid the ruins of the Maya city in the forest.',
    model(M) { stepPyramid(M, 0, 0, 55, 19, 24, 9, '#c8bca0'); M.box(0, 0, 24, 13, 13, 6, '#c8bca0'); M.box(0, 0, 0, 260, 260, 0.6, '#9a9a78'); } },
  { name: 'Machu Picchu', at: [['Cusco', -75, 35], ['Cuzco', -75, 35]], ll: [-13.1631, -72.545], scale: 1.0, built: 'About 1450; brought to the world in 1911', note: 'The Inca citadel on its ridge above the Urubamba, made known to the world by Hiram Bingham in 1911.',
    model(M) { M.z0 = -120; for (let i = 0; i < 4; i++) M.box(-40 + i * 6, 0, 120 - i * 6, 180, 70 + i * 10, 2, '#8a9a68'); for (let i = 0; i < 12; i++) M.box(-60 + (i % 4) * 30, -20 + Math.floor(i / 4) * 25, 120, 16, 12, 4, '#8a8478'); } },
  { name: 'Christ the Redeemer', at: [['Rio de Janeiro', -3.2, 0.5]], ll: [-22.9519, -43.2105], start: 1922, from: 1931, built: 'Built 1922 to 1931', scale: 1.2,
    note: 'The Art Deco statue of Christ atop Corcovado, consecrated on 12 October 1931.',
    model(M, Y) { M.z0 = -140; M.box(0, 0, 140, 8, 8, 8, '#d8d0c0'); if (Y >= 1931) { M.taper(0, 0, 148, 4.2, 2.6, 22, '#ece8e0').box(0, 0, 166, 28, 3, 3, '#ece8e0').dome(0, 0, 170, 1.6, 3.4, '#ece8e0'); } } },
  { name: 'Sydney Harbour Bridge', at: [['Sydney', 0.2, 1.0]], ll: [-33.8523, 151.2108], start: 1924, from: 1932, built: 'Built 1924 to 1932', note: "The steel arch over Sydney Harbour, opened on 19 March 1932.",
    model(M, Y, s) {
      for (const y of [-265, 265]) for (const x of [-15, 15]) M.box(x, y, 0, 14, 22, 89, GRANITE);
      const k = Y >= 1932 ? 1 : clamp01(s * 1.25);
      const n = 20;
      for (const x of [-15, 15]) for (let i = 0; i < n; i++) {
        const t0 = i / n, t1 = (i + 1) / n;
        if (Math.abs(t0 - 0.5) > 0.5 * k && Math.abs(t1 - 0.5) > 0.5 * k) {
          const y0 = -250 + 500 * t0, y1 = -250 + 500 * t1;
          M.beam([x, y0, 134 * (1 - (y0 / 250) ** 2)], [x, y1, 134 * (1 - (y1 / 250) ** 2)], 7, '#6a6e72');
        }
      }
      if (Y >= 1932) M.box(0, 0, 49, 49, 1149, 5, '#6a6e72');
    } },
];

// ---------------------------------------------------------------------------- the layer


export class Landmarks {
  constructor(globe, labelRoot) {
    this.globe = globe;
    this.root = labelRoot;
    this.visible = true;
    this.list = [];
    this.spots = [];
    this.group = new THREE.Group();
    this.group.visible = false;
    globe.scene.add(this.group);
  }

  setWorld(world) {
    for (const lm of this.list) {
      if (lm.mesh) { lm.mesh.geometry.dispose(); this.group.remove(lm.mesh); }
      if (lm.el) lm.el.remove();
    }
    this.list = [];
    this.spots = [];
    const Y = world.meta.year || 1836;
    this.year = Y;
    if (this.mat) this.mat.dispose();
    this.mat = pbrBuildingMaterial(this.globe, { vertexColors: true, year: Y, glow: 0, roughness: 0.8 });
    if (!this.canalMat) this.canalMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
    this.byId = new Map(world.provinces.map(q => [q.id, q]));
    const byName = new Map();
    for (const p of world.provinces) if (!p.sea && p.rc && p.name) {
      const k = p.name.toLowerCase();
      if (!byName.has(k)) byName.set(k, []);
      byName.get(k).push(p);
    }
    for (const L of CATALOGUE) {
      if (L.hidden) continue;
      if (L.to && Y >= L.to) continue;
      if (L.absent && Y >= L.absent[0] && Y < L.absent[1]) continue;
      const start = L.start || L.from || -1e4;
      // a canal not yet begun is still hidden from the ground (the imagery shows it as it is today)
      if (Y < start && L.kind !== 'path') continue;
      try {
        const lm = this.make(L, Y, world, byName);
        if (lm) this.list.push(lm);
      } catch (e) { console.warn('landmark', L.name, e); }
    }
  }

  make(L, Y, world, byName) {
    const [lat, lon] = L.ll;
    const start = L.start || L.from || -1e4;
    const stage = L.from && Y < L.from ? Math.max(0, Math.min(1, (Y - start + 0.5) / (L.from - start))) : 1;
    // the province it stands in: the one under it on the map (whatever the save calls it: Constantinople,
    // Tsargrad, Istanbul), else the nearest town of the names it is known by
    const dir = dirOf(lat, lon);
    let p = null;
    const under = provinceAt(lat, lon, true);
    if (under > 0 && this.byId) { const q = this.byId.get(under); if (q && !q.sea && q.owner) p = q; }
    if (!p) {
      let best = 0.02;
      for (const [name] of L.at || []) for (const q of byName.get(name.toLowerCase()) || []) {
        const d = dirOf(q.rc[0], q.rc[1]).angleTo(dir);
        if (d < best) { best = d; p = q; }
      }
    }
    let name = L.name;
    for (const [y, n] of L.rename || []) if (Y >= y) name = n;
    const nation = p && world.nations[p.owner];
    // who holds it: some landmarks change with their ruler's faith (Constantinople's mosques under a
    // Christian power)
    const religion = nation && nation.religion;
    // (a Christian power of any church: by the save's own religion groups, else by the common names)
    const rels = world.peoples && world.peoples.religions || {};
    const christian = !!religion && (rels[religion] && rels[religion].group ? rels[religion].group === 'christian'
      : /orthodox|catholic|protestant|coptic|gregorian|mormon|anglican|lutheran|calvin|christian/.test(religion));
    const ctx = { ruler: nation ? nation.name.replace(/^The /, 'the ') : '', religion, christian };
    const variant = L.variant ? L.variant(ctx) : null;
    if (variant && variant.name) name = variant.name;
    const building = stage < 1 || (L.pause && Y >= L.pause[0] && Y < L.pause[1]);
    const lm = { L, Y, stage, name, note: variant && variant.note || L.note, ctx, province: p ? p.id : null, lat, lon, dir,
      place: p ? p.name + (nation ? ', ' + nation.name : '') : '',
      dateText: (Y < start ? 'Not yet begun · ' : building ? 'Under construction · ' : '') + (L.built || ''),
      level: -1, foot: 0, height: 0, base: dir.clone(), top: dir.clone() };
    if (L.kind === 'path') {
      lm.foot = 0;
      // the label stands at the canal's middle
      const mid = L.path[Math.floor(L.path.length / 2)];
      lm.lat = mid[0]; lm.lon = mid[1]; lm.dir = dirOf(mid[0], mid[1]);
    } else {
      const M = new ModelBuilder();
      L.model(M, Y, stage, ctx);
      const g = M.build();
      if (!g) return null;
      g.computeBoundingBox();
      const bb = g.boundingBox;
      lm.height = bb.max.z;
      lm.foot = Math.max(-bb.min.x, bb.max.x, -bb.min.y, bb.max.y);
      g.dispose();
      lm.model = M;
      if (L.keep) {
        // the footprints a landmark of several parts declares (x, y and radius in metres, turned with it)
        const f = frame(lat, lon), a = (L.rot || 0) * Math.PI / 180;
        for (const [x, y, r] of L.keep) {
          const ex = x * Math.cos(a) - y * Math.sin(a), ny = x * Math.sin(a) + y * Math.cos(a);
          const d = f.up.clone().addScaledVector(f.east, ex * M2R).addScaledVector(f.north, ny * M2R).normalize();
          this.spots.push({ dir: d, r: (r * 1.05 + 30) * M2R, palace: !!L.palace });
        }
      } else this.spots.push({ dir: dir.clone(), r: (Math.min(lm.foot, 1200) * 1.1 + 40) * M2R });
    }
    const el = document.createElement('div');
    el.className = 'landmark-label lm';
    el.textContent = name;
    el.style.display = 'none';
    this.root.appendChild(el);
    lm.el = el;
    return lm;
  }

  /** sets a landmark on the ground as it is loaded (and again when finer ground arrives) */
  place(lm, level) {
    const g = this.globe, L = lm.L;
    if (lm.mesh) { this.group.remove(lm.mesh); lm.mesh.geometry.dispose(); lm.mesh = null; }
    lm.level = level;
    if (L.kind === 'path') { this.placeCanal(lm); return; }
    const f = frame(lm.lat, lm.lon);
    const a = (L.rot || 0) * Math.PI / 180;
    const ex = f.east.clone().multiplyScalar(Math.cos(a)).addScaledVector(f.north, Math.sin(a));
    const ny = f.north.clone().multiplyScalar(Math.cos(a)).addScaledVector(f.east, -Math.sin(a));
    const groundAtM = (x, y) => {
      const [la, lo] = latLonOf(f.up.clone().addScaledVector(ex, x * M2R).addScaledVector(ny, y * M2R));
      return g.groundAt(la, lo);
    };
    const r0 = g.groundAt(lm.lat, lm.lon);
    let geometry;
    if (L.drape) {
      geometry = lm.model.build({ footing: 6, ground: (x, y) => (groundAtM(x, y) - r0) * R_M });
    } else {
      // where the ground falls away under the footprint, the walls go down to meet it
      let rMin = r0;
      const reach = Math.min(lm.foot, 900) * 0.85;
      for (let k = 0; k < 12; k++) {
        const t = k / 12 * Math.PI * 2;
        for (const s of [0.5, 1]) rMin = Math.min(rMin, groundAtM(Math.cos(t) * reach * s, Math.sin(t) * reach * s));
      }
      geometry = lm.model.build({ footing: Math.min(160, (r0 - rMin) * R_M + 3) });
    }
    const mesh = new THREE.Mesh(geometry, this.mat);
    const pos = f.up.clone().multiplyScalar(r0);
    mesh.matrixAutoUpdate = false;
    mesh.matrix.makeBasis(ex.multiplyScalar(M2R), ny.multiplyScalar(M2R), f.up.clone().multiplyScalar(M2R)).setPosition(pos);
    mesh.matrixWorldNeedsUpdate = true;
    mesh.castShadow = mesh.receiveShadow = true;
    this.group.add(mesh);
    lm.mesh = mesh;
    // how much of it stands in water (for the checks: a landmark should stand on its own ground)
    let wet = 0, all = 0;
    for (const part of lm.model.parts) {
      if (part.z > 1 || part.x == null) continue;
      all++;
      const [la, lo] = latLonOf(f.up.clone().addScaledVector(ex.clone().normalize(), part.x * M2R).addScaledVector(ny.clone().normalize(), part.y * M2R));
      if (!g.isLand(la, lo)) wet++;
    }
    lm.wet = all ? wet / all : 0;
    // the ground under it, which the drawn water may not take (a path, a canal, has none)
    if (!lm.fix) {
      const exn = ex.clone().normalize(), nyn = ny.clone().normalize();
      const at = (x, y) => f.up.clone().addScaledVector(exn, x * M2R).addScaledVector(nyn, y * M2R).normalize();
      lm.fix = footprintCapsules(lm.model).slice(0, 40).map(([x0, y0, x1, y1, r]) => {
        const a = at(x0, y0), b = at(x1, y1);
        return [new THREE.Vector4(a.x, a.y, a.z, r * M2R), new THREE.Vector4(b.x, b.y, b.z, 0)];
      });
    }
    lm.base = pos.clone();
    lm.top = f.up.clone().multiplyScalar(r0 + lm.height * M2R);
  }

  /**
   * A canal: before it is dug, a strip of the desert or forest round it covers the channel the
   * imagery shows; while it is dug, raw earth spreads along it from the north; once open, the
   * imagery's own water shows (with a quay of stone at either end).
   */
  placeCanal(lm) {
    const L = lm.L, g = this.globe, Y = lm.Y;
    const pts = L.path;
    const dense = [];
    for (let i = 0; i < pts.length - 1; i++) for (let k = 0; k < 12; k++) {
      const t = k / 12;
      dense.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t]);
    }
    dense.push(pts[pts.length - 1]);
    const begun = Y >= (L.start || L.from);
    const done = Y >= L.from;
    if (done) { lm.base = dirOf(lm.lat, lm.lon); lm.top = lm.base.clone().multiplyScalar(1 + 300 * M2R); return; }
    const paused = L.pause && Y >= L.pause[0] && Y < L.pause[1];
    const dug = !begun ? 0 : Math.round(dense.length * (paused ? 0.35 : lm.stage));
    const land = new THREE.Color(L.ll[1] > 0 ? '#c9b58c' : '#41603a'), earth = new THREE.Color('#8a6a4a');
    const half = L.width * 0.75 * M2R;
    const pos = [], col = [], nor = [];
    const v = new THREE.Vector3(), w = new THREE.Vector3(), side = new THREE.Vector3(), q = new THREE.Vector3();
    const ring = [];
    for (let i = 0; i < dense.length; i++) {
      const [la, lo] = dense[i];
      dirOf(la, lo, v);
      const j = Math.min(dense.length - 1, i + 1), jp = Math.max(0, i - 1);
      dirOf(dense[j][0], dense[j][1], w).sub(dirOf(dense[jp][0], dense[jp][1], q));
      side.crossVectors(w, v).normalize().multiplyScalar(half);
      const a = v.clone().add(side).normalize(), b = v.clone().sub(side).normalize();
      // the strip lies on the banks, not down in the channel
      const r = Math.max(g.groundAt(...latLonOf(a)), g.groundAt(...latLonOf(b)), 1) + 3 * M2R;
      ring.push([a.multiplyScalar(r), b.multiplyScalar(r), v.clone(), i < dug ? earth : land]);
    }
    for (let i = 0; i < ring.length - 1; i++) {
      const [a0, b0, n0, c0] = ring[i], [a1, b1, n1] = ring[i + 1];
      for (const [p, n] of [[a0, n0], [b0, n0], [a1, n1], [b0, n0], [b1, n1], [a1, n1]]) { pos.push(p.x, p.y, p.z); nor.push(n.x, n.y, n.z); col.push(c0.r, c0.g, c0.b); }
    }
    const geom = new THREE.BufferGeometry();
    // positions relative to the canal's middle, for precision
    const o = ring[Math.floor(ring.length / 2)][0].clone();
    for (let i = 0; i < pos.length; i += 3) { pos[i] -= o.x; pos[i + 1] -= o.y; pos[i + 2] -= o.z; }
    geom.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geom.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    geom.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    geom.computeBoundingSphere();
    const mesh = new THREE.Mesh(geom, this.canalMat);
    mesh.position.copy(o);
    mesh.receiveShadow = true;
    this.group.add(mesh);
    lm.mesh = mesh;
    lm.base = o.clone();
    lm.top = o.clone().normalize().multiplyScalar(o.length() + 60 * M2R);
  }

  idle() { return !this.waiting; }

  /** the landmarks placed so far, with the share of their ground parts that stand in water */
  audit() { return this.list.filter(l => l.level >= 0 && l.L.kind !== 'path').map(l => [l.name, +(l.wet || 0).toFixed(2), l.level]); }

  update(controls, dt, placed) {
    const g = this.globe, alt = controls.alt;
    const show = this.visible && alt < SHOW_ALT;
    this.group.visible = show;
    this.waiting = 0;
    const target = controls.target.clone().normalize();
    if (show) {
      let budget = 3;
      for (const lm of this.list) {
        const reach = BUILD_REACH + (lm.L.kind === 'path' ? 0.03 : 0);
        if (lm.dir.angleTo(target) > Math.max(reach, alt * 2)) continue;
        const level = Math.min(g.demLevelAt(lm.lat, lm.lon), g.waterLevelAt(lm.lat, lm.lon));
        if (level < 11 || level <= lm.level) { if (lm.level < 0) this.waiting++; continue; }
        if (budget-- > 0) this.place(lm, level); else this.waiting++;
      }
    }
    // the ground under the landmarks nearest the view, which the shader keeps dry
    const fixA = g.shared.uLandFix.value, fixB = g.shared.uLandFixB.value;
    let nf = 0;
    if (show && this.visible) {
      const near = [];
      for (const lm of this.list) if (lm.fix && lm.mesh && lm.dir.angleTo(target) < Math.max(0.004, alt * 3)) near.push(lm);
      near.sort((a, b) => a.dir.angleTo(target) - b.dir.angleTo(target));
      for (const lm of near) for (const [a, b] of lm.fix) if (nf < fixA.length) { fixA[nf].copy(a); fixB[nf].copy(b); nf++; }
    }
    g.shared.uLandFixN.value = nf;
    const cam = g.camera, w = window.innerWidth, h = window.innerHeight;
    const camDir = cam.position.clone().normalize();
    const v = new THREE.Vector3();
    this.screen = [];
    for (const lm of this.list) {
      let on = false;
      if (show && lm.level >= 0 && alt < LABEL_ALT && lm.dir.dot(camDir) > Math.cos(Math.max(0.004, alt * 2.2)) && lm.top.dot(cam.position) > lm.top.lengthSq()) {
        v.copy(lm.top).project(cam);
        const x = (v.x + 1) / 2 * w, y = (1 - v.y) / 2 * h;
        if (v.z < 1 && x > 0 && x < w && y > 60 && y < h) {
          const bw = lm.name.length * 6.8 + 10, r = [x - bw / 2, y - 26, x + bw / 2, y - 8];
          if (!(placed || []).some(q => r[0] < q[2] && r[2] > q[0] && r[1] < q[3] && r[3] > q[1])) {
            (placed || []).push(r);
            lm.el.style.left = x + 'px';
            lm.el.style.top = (y - 14) + 'px';
            on = true;
            this.screen.push([lm, x, y, r]);
          }
        }
      }
      lm.el.style.display = on ? '' : 'none';
    }
  }

  /** the landmark under a screen point, if any */
  pick(x, y) {
    if (!this.group.visible) return null;
    for (const [lm, , , r] of this.screen || []) if (x >= r[0] && x <= r[2] && y >= r[1] - 4 && y <= r[3] + 4) return lm;
    const cam = this.globe.camera, w = window.innerWidth, h = window.innerHeight;
    const camDir = cam.position.clone().normalize();
    const a = new THREE.Vector3(), b = new THREE.Vector3();
    let best = null, bestD = 16;
    for (const lm of this.list) {
      if (!lm.mesh || lm.L.kind === 'path' || lm.base.clone().normalize().dot(camDir) < 0.99) continue;
      a.copy(lm.base).project(cam);
      b.copy(lm.top).project(cam);
      if (a.z > 1) continue;
      const ax = (a.x + 1) / 2 * w, ay = (1 - a.y) / 2 * h, bx = (b.x + 1) / 2 * w, by = (1 - b.y) / 2 * h;
      const dx = bx - ax, dy = by - ay, len2 = dx * dx + dy * dy;
      const t = len2 > 0 ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / len2)) : 0;
      const d = Math.hypot(x - (ax + dx * t), y - (ay + dy * t));
      if (d < bestD) { bestD = d; best = lm; }
    }
    return best;
  }
}
