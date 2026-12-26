// The houses of the towns, written once in a building's own frame (u along its street front, v into
// its lot, z up; the front on v = 0) and set down by a Frame onto each lot's own ground. Each block is
// filled lot by lot, so that no two buildings ever stand in one another: rows of houses along its
// streets (the corners turned, back wings and sheds within), detached houses in their gardens,
// courtyard houses packed lot to lot, or the huts and shanties of a cluster, each kept clear of the next.
import { Frame, pick, lerp } from './kit.js';
import { CLASSES, palette } from './styles.js';

const CHIMNEY = '#6a4a3e', DARK = '#3a3430', SHOP = '#4a3c30', GLASS = '#2c3238', GREEN = ['#3c5a2c', '#476a34', '#36502a', '#52703c'];

/** a roof of a kind over a w x d plan (w along u), its eaves at z */
export function roof(F, kind, u, v, z, w, d, h, colour, over = 1.04, rot = 0) {
  switch (kind) {
    case 'flat':
      // a parapet round a flat roof
      F.put('box', u, v, z, w, d, 0.9, colour, rot);
      return;
    case 'hip': F.put('hip', u, v, z, w * over, d * over, h, colour, rot); return;
    case 'pyramid': F.put('pyramid', u, v, z, w * over, d * over, h, colour, rot); return;
    case 'mansard':
      F.put('box', u, v, z, w * 0.995, d * 0.86, 2.9, '#5f6770', rot);
      F.put('hip', u, v, z + 2.9, w * 0.96, d * 0.86, 1.5, '#5a626a', rot);
      return;
    case 'cone': F.put('cone', u, v, z, w * over, d * over, h, colour, rot); return;
    case 'yurt': F.put('dome', u, v, z, w * 1.02, d * 1.02, h * 0.55, colour, rot); return;
    default: F.put('gable', u, v, z, w * over, d * 1.04, h, colour, rot);
  }
}

/** storeys of a house: between the class's limits, more toward the middle of a great town */
function storeysOf(P, R, centre) {
  return Math.max(1, Math.round(lerp(P.s0, P.s1, R()) + centre * (P.s1 - P.s0 + 0.6)));
}

// ---------------------------------------------------------------------------- rows along the streets

/**
 * A house in a row: frontage f on the street, depth d. Returns its height to the eaves.
 * ctx: { style, P (the class's plan), R, centre (0..1), main (on a main street), year, roofKind }
 */
export function rowHouse(F, u, f, d, H, wall, roofC, ctx) {
  const { style, P, R, year } = ctx;
  const k = P.k;
  F.put('box', u, d / 2, 0, f * 0.995, d, H, wall);
  const roofKind = ctx.mansard ? 'mansard' : style.roof === 'flat' ? 'flat' : style.roof === 'hip' ? 'hip' : k >= 4 && style.id !== 'brick' ? 'hip' : 'gable';
  const rh = roofKind === 'flat' ? 0 : d * (style.id === 'japanese' ? 0.28 : style.roof === 'hip' ? 0.26 : 0.33) * (ctx.highland && roofKind !== 'flat' ? 1.35 : 1);
  roof(F, roofKind, u, d / 2, H, f, d, rh, roofC, style.overhang || 1.02);
  // the upper floor jettied out over the street (Ottoman and Balkan towns, the timber towns of the Rhine)
  if (style.overhang && style.overhang > 1.05 && H > 5 && (style.id === 'ottoman' || style.id === 'balkan'))
    F.put('box', u, d / 2 - 0.4, H - 3.2, f * 0.995, d + 0.8, 3.0, wall);
  // a shop on the ground floor of a main street
  if (ctx.main && k >= 1 && k <= 4 && R() < 0.75) F.put('box', u, 0.15, 0, f * 0.92, 0.35, 3.4, SHOP);
  // the cornice of a better house
  if (k >= 3 && roofKind !== 'flat') F.put('box', u, d / 2, H - 0.5, f * 0.998, d + 0.5, 0.5, '#d8d0c0');
  // a bay window on the street (the English and American towns after the 1860s)
  if ((style.id === 'brick' || style.id === 'american' || style.id === 'antipodes') && year > 1860 && k >= 2 && k <= 4 && R() < 0.6)
    F.put('box', u, -0.55, 0, Math.min(2.8, f * 0.55), 1.1, H > 7 ? 6.4 : 3.2, wall);
  // a balcony (the Mediterranean towns, the better houses)
  if ((style.id === 'mediterranean' || style.id === 'french' || style.id === 'colonial') && k >= 3 && H > 7 && R() < 0.7)
    for (let z = 4; z < H - 2; z += 3.4) F.put('box', u, -0.45, z, f * 0.7, 0.9, 0.18, DARK);
  // a chimney stack on the party wall (the cold and temperate north)
  if (ctx.chimneys && roofKind !== 'flat' && R() < 0.8) F.put('box', u - f / 2, d * 0.38, H, 0.9, 2.4, rh + 1.4, CHIMNEY);
  // dormers in the roof of a French or central town house
  if ((roofKind === 'mansard' || style.id === 'central' && k >= 3) && f > 6 && R() < 0.8)
    for (let x = -f / 2 + 2; x < f / 2 - 1; x += 3) F.put('gable', u + x, 1.6, H + 0.6, 1.4, 1.6, 1.2, '#5a626a', Math.PI / 2);
  return { H, rh };
}

/**
 * Fills a block with rows of houses along its four streets. blk: {w, h, ang} (w along u of side 0);
 * the corners belong to the long sides. Returns the depth of the rows (for the yards).
 */
export function fillRows(site, batch, blk, ctx, sides = [0, 1, 2, 3]) {
  const { style, P, R } = ctx;
  const k = P.k;
  const pal = palette(style, k);
  const depth = (k === 0 ? 7 : k === 1 ? 8.5 : k === 2 ? 10.5 : k === 3 ? 13 : 15) * (style.id === 'japanese' ? 1.4 : 1) + R() * 2.5;
  const front = [3.8, 4.6, 5.6, 7.2, 9.5, 14][k] * (style.id === 'japanese' ? 0.8 : 1);
  for (const side of sides) {
    // the edge of town: only the streets facing in toward it are built up (a row, or two meeting at a
    // corner), never a block with a side or two broken off
    if (blk.edge && k <= 2) {
      const a = blk.ang + side * Math.PI / 2;
      const ox = -Math.sin(a), oy = Math.cos(a), r = Math.hypot(blk.x, blk.y) || 1;
      if ((ox * -blk.x + oy * -blk.y) / r < 0.2) continue;
    }
    const a = blk.ang + side * Math.PI / 2;
    const L = (side % 2 ? blk.h - 2 * depth : blk.w);
    const off = (side % 2 ? blk.w : blk.h) / 2;
    if (L < 4) continue;
    // the frame of this side: u along the street, v inward from its edge
    const ex = -Math.sin(a) * off, ey = Math.cos(a) * off;
    const F = new Frame(site, batch, blk.b, blk.x + ex, blk.y + ey, a + Math.PI);
    const uniform = R() < (k >= 3 ? 0.6 : 0.45);                     // a speculative row of one design, or a street of odd houses
    const baseN = storeysOf(P, R, ctx.centre);
    const wall0 = pick(R, pal.walls), roof0 = pick(R, pal.roofs);
    let pos = -L / 2;
    while (pos < L / 2 - 2) {
      let f = front * (0.85 + R() * 0.35);
      if (pos + f > L / 2 - 2) f = L / 2 - pos;
      if (f < 2.5) break;
      const u = pos + f / 2;
      const n = uniform ? baseN : storeysOf(P, R, ctx.centre);
      const H = n * 3.4 + 0.8;
      const wall = uniform ? wall0 : pick(R, pal.walls);
      const roofC = uniform ? roof0 : pick(R, pal.roofs);
      // each house on its own ground
      const [gx, gy] = F.at(u, depth / 2);
      const b = site.place(gx, gy);
      if (b && ctx.free(b)) {
        const Fh = new Frame(site, batch, b, F.x, F.y, F.rot);
        rowHouse(Fh, u, f, depth, H, wall, roofC, ctx);
        // the back wing into the yard, and in the slums a shed or a court of hovels behind
        const inner = (side % 2 ? blk.w : blk.h) / 2 - depth;
        if (inner > 5 && R() < (k === 0 ? 0.8 : k <= 2 ? 0.5 : 0.35)) {
          const wd = Math.min(inner * 0.75, depth * (k === 0 ? 0.5 : 0.62));
          const wh = k === 0 ? 3 : Math.max(3.4, H * 0.6);
          Fh.put('box', u + (R() - 0.5) * f * 0.3, depth + wd / 2, 0, f * (k === 0 ? 0.8 : 0.5), wd, wh, wall);
          Fh.put(k === 0 ? 'shed' : 'gable', u, depth + wd / 2, wh, f * 0.52, wd, k === 0 ? 0.8 : 1.8, k === 0 ? '#4a4440' : roofC, k === 0 ? 0 : Math.PI / 2);
        }
      }
      pos += f;
    }
  }
  return depth;
}

/** a tenement block: tall plain ranges round a court, the whole block (the poor and working quarters of the great towns) */
export function fillTenement(site, batch, blk, ctx) {
  const { style, P, R } = ctx;
  const pal = palette(style, P.k);
  const n = Math.max(4, Math.min(6, Math.round(lerp(4, 6, R()) + ctx.centre)));
  const H = n * 3.3 + 0.6, d = 12 + R() * 2;
  const roofKind = style.roof === 'flat' ? 'flat' : style.id === 'french' ? 'mansard' : 'gable';
  for (let side = 0; side < 4; side++) {
    const a = blk.ang + side * Math.PI / 2;
    const L = (side % 2 ? blk.h - 2 * d : blk.w);
    const off = (side % 2 ? blk.w : blk.h) / 2;
    if (L < 6) continue;
    const ex = -Math.sin(a) * off, ey = Math.cos(a) * off;
    const F0 = new Frame(site, batch, blk.b, blk.x + ex, blk.y + ey, a + Math.PI);
    const segs = Math.max(1, Math.round(L / 22));
    for (let s = 0; s < segs; s++) {
      const f = L / segs, u = -L / 2 + f * (s + 0.5);
      const [gx, gy] = F0.at(u, d / 2);
      const b = site.place(gx, gy);
      if (!b || !ctx.free(b)) continue;
      const F = new Frame(site, batch, b, F0.x, F0.y, F0.rot);
      const wall = pick(R, pal.walls);
      F.put('box', u, d / 2, 0, f * 0.998, d, H, wall);
      roof(F, roofKind, u, d / 2, H, f, d, d * 0.3, pick(R, pal.roofs));
      if (ctx.chimneys && roofKind !== 'flat') F.put('box', u - f / 2 + 1, d * 0.4, H, 1.0, 3.0, d * 0.3 + 1.5, CHIMNEY);
      if (ctx.main && R() < 0.7) F.put('box', u, 0.15, 0, f * 0.94, 0.35, 3.4, SHOP);
    }
  }
}

// ---------------------------------------------------------------------------- detached houses in their gardens

/** fills a block with lots, each a house in its garden (frame houses, izbas, villas and mansions) */
export function fillLots(site, batch, blk, ctx) {
  const { style, P, R } = ctx;
  const k = P.k;
  const pal = palette(style, k);
  // the lot: wider and deeper up the classes
  const lw = [10, 14, 16, 20, 28, 46][k] * (style.id === 'russian' ? 1.3 : 1), ld = [16, 22, 28, 32, 40, 62][k];
  const nx = Math.max(1, Math.floor(blk.w / lw)), ny = Math.max(1, Math.floor(blk.h / ld));
  const c = Math.cos(blk.ang), s = Math.sin(blk.ang);
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    if (R() < (blk.rr > 1 ? 0.35 : 0.06)) continue;
    const w = blk.w / nx, d = blk.h / ny;
    const lx = (i - (nx - 1) / 2) * w, ly = (j - (ny - 1) / 2) * d;
    const x = blk.x + c * lx - s * ly, y = blk.y + s * lx + c * ly;
    const b = site.place(x, y);
    if (!b || !ctx.free(b)) continue;
    // the house faces the nearer long street
    const faces = j < ny / 2 ? Math.PI : 0;
    const F = new Frame(site, batch, b, x, y, blk.ang + faces);
    const hw = Math.min(w - 3, lw * (k >= 4 ? 0.62 : 0.58)), hd = Math.min(d * 0.55, ld * (k >= 4 ? 0.42 : 0.4));
    const n = storeysOf(P, R, 0);
    const H = n * 3.2 + 0.6;
    const wall = pick(R, pal.walls), roofC = pick(R, pal.roofs);
    const v0 = -d / 2 + (k >= 4 ? d * 0.18 : 2.5);                 // set back from the street
    F.put('box', 0, v0 + hd / 2, 0, hw, hd, H, wall);
    const kind = style.roof === 'flat' ? 'flat' : k >= 4 || style.roof === 'hip' ? 'hip' : 'gable';
    roof(F, kind, 0, v0 + hd / 2, H, hw, hd, hd * (style.id === 'nordic' || style.id === 'russian' ? 0.5 : 0.36) * (ctx.highland ? 1.3 : 1), roofC, 1.08);
    // a porch (American and colonial houses), a wing (the villas), the stove's chimney
    if ((style.id === 'american' || style.id === 'antipodes') && k <= 3 && R() < 0.7) F.put('box', 0, v0 - 1.2, 0, hw * 0.8, 2.4, 2.8, '#d8d0c0');
    if (k >= 4) { F.put('box', hw * 0.45, v0 + hd * 0.9, 0, hw * 0.4, hd * 0.6, H * 0.75, wall); roof(F, 'hip', hw * 0.45, v0 + hd * 0.9, H * 0.75, hw * 0.4, hd * 0.6, 2.5, roofC); }
    if (ctx.chimneys && kind !== 'flat') F.put('box', hw * 0.25, v0 + hd * 0.5, H, 0.8, 0.8, 3.2, CHIMNEY);
    // the yard: a shed or barn (the poorer), the garden's trees (the richer)
    if (k <= 2 && R() < 0.6) { F.put('box', -w * 0.25, d * 0.3, 0, 4, 3.5, 2.6, pick(R, ['#7a6448', '#6c5a44', '#8a7458'])); F.put('shed', -w * 0.25, d * 0.3, 2.6, 4.2, 3.6, 0.7, '#5a4c40'); }
    const trees = k >= 4 ? 3 + Math.floor(R() * 4) : R() < 0.4 ? 1 : 0;
    for (let t = 0; t < trees; t++) tree(F, (R() - 0.5) * (w - 6), d * 0.15 + R() * d * 0.3, R);
  }
}

export function tree(F, u, v, R, big = 1) {
  const h = (8 + R() * 8) * big, w = h * (0.6 + R() * 0.25);
  F.put('cyl', u, v, 0, 0.7, 0.7, h * 0.45, '#4a3a2a');
  F.put('dome', u, v, h * 0.3, w, w, h * 0.38, pick(R, GREEN));
}

// ---------------------------------------------------------------------------- courtyard houses

/**
 * Fills a block with courtyard houses, lot to lot (the Islamic world, India, the Levant, the colonial
 * towns of Spain and Portugal, Tibet and the Newar towns of Nepal): each a ring of rooms round its court.
 */
export function fillCourtyards(site, batch, blk, ctx) {
  const { style, P, R } = ctx;
  const k = P.k;
  const pal = palette(style, k);
  const lot = [9, 12, 15, 19, 26, 36][k] * (style.id === 'colonial' ? 1.25 : 1);
  const nx = Math.max(1, Math.round(blk.w / lot)), ny = Math.max(1, Math.round(blk.h / lot));
  const c = Math.cos(blk.ang), s = Math.sin(blk.ang);
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    if (R() < (blk.rr > 1 ? 0.5 : 0.04)) continue;
    const w = blk.w / nx * 0.985, d = blk.h / ny * 0.985;
    const lx = (i - (nx - 1) / 2) * blk.w / nx, ly = (j - (ny - 1) / 2) * blk.h / ny;
    const x = blk.x + c * lx - s * ly, y = blk.y + s * lx + c * ly;
    const b = site.place(x, y);
    if (!b || !ctx.free(b)) continue;
    const F = new Frame(site, batch, b, x, y, blk.ang);
    const n = storeysOf(P, R, ctx.centre);
    const H = n * (style.id === 'newar' ? 2.9 : 3.3) + 0.4;
    const wall = pick(R, pal.walls), roofC = pick(R, pal.roofs);
    if (k === 0 || w < 9) {
      // the poorest: one or two rooms and a yard
      F.put('box', 0, -d * 0.18, 0, w * 0.86, d * 0.5, H, wall);
      roof(F, style.roof === 'flat' ? 'flat' : 'gable', 0, -d * 0.18, H, w * 0.86, d * 0.5, 1.6, roofC);
      continue;
    }
    const t = Math.min(w, d) * (k >= 4 ? 0.28 : 0.34);
    const kind = style.roof === 'flat' ? 'flat' : style.roof === 'gable' ? 'gable' : 'hip';
    for (const [u, v, rw, rd, rh, rot] of [[0, d / 2 - t / 2, w, t, H, 0], [0, -d / 2 + t / 2, w, t, H * (k >= 3 ? 1 : 0.85), 0],
      [w / 2 - t / 2, 0, d - 2 * t, t, H * 0.9, Math.PI / 2], [-w / 2 + t / 2, 0, d - 2 * t, t, H * 0.9, Math.PI / 2]]) {
      F.put('box', u, v, 0, rw, rd, rh, wall, rot);
      if (kind === 'flat') {
        F.put('box', u, v, rh, rw, rd, 0.8, style.parapet || wall, rot);
      } else roof(F, kind, u, v, rh, rw, rd, rd * 0.3, roofC, style.overhang || 1.05, rot);
    }
    // the details of the style: domes (Persia, the Levant), wind towers, carved projecting windows (India),
    // the red band under the roof (Tibet), the carved windows of the Newar
    if (style.domes && R() < (k >= 3 ? 0.5 : 0.2)) F.put('dome', w * 0.25, d / 2 - t / 2, H + 0.8, t * 0.8, t * 0.8, t * 0.45, wall);
    if (style.windTowers && k >= 2 && R() < 0.4) F.put('box', -w / 2 + t / 2, d / 2 - t / 2, H, 2.6, 2.6, 5.5, wall);
    if (style.jharokha && k >= 3 && H > 6) F.put('box', 0, -d / 2 - 0.5, H * 0.45, w * 0.3, 1.0, 2.4, wall);
    if (style.id === 'newar' && H > 6) F.put('box', 0, -d / 2 + 0.05, 3.2, w * 0.55, 0.3, H - 4.5, '#4a3020');
    if (style.id === 'colonial' && k >= 3 && n > 1) F.put('box', 0, -d / 2 - 0.5, 3.6, w * 0.8, 1.0, 0.2, DARK);
    if (k >= 4 && R() < 0.7) tree(F, 0, 0, R, 0.8);
  }
}

/**
 * Chinese and Korean courtyard houses (siheyuan): each lot a walled square with its main hall on the
 * north side, side halls east and west, a gate range on the south, under hipped tile roofs with deep eaves.
 */
export function fillHalls(site, batch, blk, ctx) {
  const { style, P, R } = ctx;
  const k = P.k;
  const pal = palette(style, k);
  const lot = [12, 16, 22, 26, 34, 48][k];
  const nx = Math.max(1, Math.round(blk.w / lot)), ny = Math.max(1, Math.round(blk.h / (lot * 1.2)));
  const c = Math.cos(blk.ang), s = Math.sin(blk.ang);
  const over = style.overhang || 1.25;
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    if (R() < 0.05) continue;
    const w = blk.w / nx * 0.97, d = blk.h / ny * 0.97;
    const lx = (i - (nx - 1) / 2) * blk.w / nx, ly = (j - (ny - 1) / 2) * blk.h / ny;
    const x = blk.x + c * lx - s * ly, y = blk.y + s * lx + c * ly;
    const b = site.place(x, y);
    if (!b || !ctx.free(b)) continue;
    const F = new Frame(site, batch, b, x, y, blk.ang);
    const wall = pick(R, pal.walls), roofC = pick(R, pal.roofs);
    const h = (k >= 4 ? 4.6 : 3.8) * (P.s1 > 1 && R() < 0.2 ? 1.8 : 1);
    const t = Math.min(w, d) * 0.24;
    if (k <= 1) {
      // the poor: one hall to a lot, a wall and a yard
      F.put('box', 0, d * 0.22, 0, w * 0.86, t * 1.1, h, wall);
      roof(F, 'hip', 0, d * 0.22, h, w * 0.86, t * 1.1, t * 0.5, roofC, over);
    } else {
      for (const [u, v, rw, rd, rh, rot] of [[0, d / 2 - t * 0.6, w * 0.86, t * 1.15, h * 1.15, 0], [0, -d / 2 + t / 2, w * 0.8, t * 0.8, h * 0.85, 0],
        [w / 2 - t / 2, 0, d - 2.5 * t, t * 0.9, h, Math.PI / 2], [-w / 2 + t / 2, 0, d - 2.5 * t, t * 0.9, h, Math.PI / 2]]) {
        F.put('box', u, v, 0, rw, rd, rh, wall, rot);
        roof(F, 'hip', u, v, rh, rw, rd, Math.min(rw, rd) * 0.5, roofC, over, rot);
      }
      if (k >= 5) {
        // a rich family's second court and garden
        F.put('box', 0, d * 0.05, 0, w * 0.5, t, h * 1.05, wall);
        roof(F, 'hip', 0, d * 0.05, h * 1.05, w * 0.5, t, t * 0.5, roofC, over);
        tree(F, w * 0.25, -d * 0.2, R, 0.8);
      }
    }
    // the lot's grey wall
    for (let q = 0; q < 4; q++) {
      const a = q * Math.PI / 2, off = (q % 2 ? w : d) / 2;
      F.put('box', -Math.sin(a) * off, Math.cos(a) * off, 0, (q % 2 ? d : w), 0.6, 2.4, pal.walls[1] || wall, a);
    }
  }
}

/** houses raised on posts (South-East Asia), in their own lots with palms between */
export function fillStilts(site, batch, blk, ctx) {
  const { style, P, R } = ctx;
  const k = P.k;
  const pal = palette(style, k);
  const lot = [9, 12, 14, 18, 24, 30][k];
  const nx = Math.max(1, Math.round(blk.w / lot)), ny = Math.max(1, Math.round(blk.h / lot));
  const c = Math.cos(blk.ang), s = Math.sin(blk.ang);
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    if (R() < (blk.rr > 1 ? 0.45 : 0.12)) continue;
    const w = blk.w / nx, d = blk.h / ny;
    const lx = (i - (nx - 1) / 2) * w + (R() - 0.5) * w * 0.15, ly = (j - (ny - 1) / 2) * d + (R() - 0.5) * d * 0.15;
    const x = blk.x + c * lx - s * ly, y = blk.y + s * lx + c * ly;
    const b = site.place(x, y);
    if (!b || !ctx.free(b)) continue;
    const F = new Frame(site, batch, b, x, y, blk.ang + (R() - 0.5) * 0.3);
    const hw = w * 0.6, hd = d * 0.5, lift = 1.8 + R() * 0.8, H = 3 * (k >= 3 && R() < 0.4 ? 2 : 1);
    for (const [pu, pv] of [[-hw / 2 + 0.3, -hd / 2 + 0.3], [hw / 2 - 0.3, -hd / 2 + 0.3], [-hw / 2 + 0.3, hd / 2 - 0.3], [hw / 2 - 0.3, hd / 2 - 0.3]])
      F.put('box', pu, pv, 0, 0.3, 0.3, lift, '#4a3a2a');
    F.put('box', 0, 0, lift, hw, hd, H, pick(R, pal.walls));
    roof(F, 'gable', 0, 0, lift + H, hw, hd, hd * 0.6, pick(R, pal.roofs), style.overhang || 1.25);
    if (R() < 0.5) { F.put('cyl', w * 0.35, d * 0.3, 0, 0.5, 0.5, 9, '#6a5a40'); F.put('cone', w * 0.35, d * 0.3, 8, 5, 5, 2.2, pick(R, GREEN)); }
  }
}

/**
 * A cluster of huts, yurts or shanties within a block, each kept clear of the others (a simple dart
 * throwing: a place is taken only if it clears everything already placed).
 */
export function fillClusters(site, batch, blk, ctx, shanty = false) {
  const { style, P, R } = ctx;
  const k = P.k;
  const pal = palette(style, k);
  const placed = [];
  const c = Math.cos(blk.ang), s = Math.sin(blk.ang);
  const target = Math.max(3, Math.round(blk.w * blk.h / (shanty ? 55 : 260)));
  for (let tries = 0; tries < target * 4 && placed.length < target; tries++) {
    const lx = (R() - 0.5) * (blk.w - 6), ly = (R() - 0.5) * (blk.h - 6);
    const r = shanty ? 2 + R() * 1.6 : 3 + R() * 2.4 + (k >= 4 ? 2 : 0);
    if (placed.some(([qx, qy, qr]) => Math.hypot(qx - lx, qy - ly) < qr + r + (shanty ? 0.8 : 2.5))) continue;
    placed.push([lx, ly, r]);
    const x = blk.x + c * lx - s * ly, y = blk.y + s * lx + c * ly;
    const b = site.place(x, y);
    if (!b || !ctx.free(b)) continue;
    const F = new Frame(site, batch, b, x, y, blk.ang + R() * (shanty ? 0.6 : 6.28));
    if (shanty) {
      // a shanty: boards and a lean-to roof of tin or tarred felt
      const w = r * 1.6, d = r * 1.3, h = 2.3 + R() * 0.6;
      F.put('box', 0, 0, 0, w, d, h, pick(R, ['#6e6458', '#7a6e60', '#5e564c', '#8a7e6c', ...pal.walls]));
      F.put('shed', 0, 0, h, w * 1.05, d * 1.08, 0.7, pick(R, ['#5a5650', '#6a6660', '#4a4640', '#7a7068']));
    } else if (style.roof === 'yurt') {
      const h = 2.2;
      F.put('cyl', 0, 0, 0, r * 2, r * 2, h, pick(R, pal.walls));
      F.put('dome', 0, 0, h, r * 2.02, r * 2.02, r * 0.8, pick(R, pal.roofs));
    } else {
      const h = 2.2 + R() * 0.8;
      F.put('cyl', 0, 0, 0, r * 2, r * 2, h, pick(R, pal.walls));
      F.put('cone', 0, 0, h, r * 2.5, r * 2.5, r * 1.5, pick(R, pal.roofs));
    }
  }
  // the compound's fence round a chief's or a rich family's huts
  if (k >= 4 && !shanty) for (let q = 0; q < 4; q++) {
    const a = blk.ang + q * Math.PI / 2, off = (q % 2 ? blk.w : blk.h) / 2 - 1;
    const b = site.place(blk.x - Math.sin(a) * off, blk.y + Math.cos(a) * off);
    if (b && ctx.free(b)) site.put(batch, 'box', b, 0, 0, 0, (q % 2 ? blk.h : blk.w) - 2, 0.5, 1.8, a, '#6a5038');
  }
}

/** the slum of a town of rows: courts of hovels and shanties, crowded, behind a broken front of cottages */
export function fillSlum(site, batch, blk, ctx) {
  const depth = fillRows(site, batch, blk, ctx, [0, 2]);
  const inner = { ...blk, h: Math.max(8, blk.h - 2 * depth - 2), w: blk.w * 0.92 };
  fillClusters(site, batch, inner, ctx, true);
}

export function className(k) { return CLASSES[k]; }
