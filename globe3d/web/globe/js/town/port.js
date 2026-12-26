// Naval bases and merchant harbours laid along the shore as it runs. The coast near the chosen shore
// point is traced (the land's last firm ground, every 20 m along it); the quays follow it, in short
// lengths, each standing on the ground at its own place with its stone face down into the water; the
// yards (storehouses, workshops, ropewalks, dry docks, slips) stand behind on ground level enough for
// them, each on its own ground, from its highest corner, its foundations down to its lowest, never over
// the water or across a slope; piers run out where there is open water before them, moorings lie out on
// the water clear of the shore. Nothing is placed where its ground is not.
import { pick, FOOTING } from './kit.js';
import { M2R } from '../earth/geo.js';

const STONE = ['#a69a88', '#b4a894', '#9c907e'], SLATE = '#4b5058', BRICK = '#8a5a44';
const WARE = ['#8a5a44', '#9c6a50', '#7e5240', '#a89a86', '#8e7a62'];

/**
 * The coast near a shore point (x, y facing ang, toward the water): runs of points on the land's edge,
 * step metres apart along it, each with its seaward normal; a run breaks where the coast turns away or
 * another water lies behind it.
 */
export function traceShore(site, x0, y0, ang, span, step = 20) {
  const nx = Math.cos(ang), ny = Math.sin(ang), tx = -ny, ty = nx;
  const raw = [];
  for (let s = -span; s <= span + 1e-6; s += step) {
    const px = x0 + tx * s, py = y0 + ty * s;
    let found = null;
    if (site.dry(px - nx * 260, py - ny * 260)) {
      let last = -260;
      for (let k = -250; k <= 320; k += 10) {
        if (site.dry(px + nx * k, py + ny * k)) { last = k; continue; }
        // water: open water beyond (not a ditch or a pond)
        if (!site.dry(px + nx * (k + 30), py + ny * (k + 30)) && !site.dry(px + nx * (k + 60), py + ny * (k + 60))) found = last;
        break;
      }
    }
    raw.push(found === null ? null : { x: px + nx * found, y: py + ny * found, k: found });
  }
  const runs = [];
  let cur = [];
  for (let i = 0; i < raw.length; i++) {
    const p = raw[i];
    if (!p || cur.length && Math.abs(p.k - cur[cur.length - 1].k) > step * 1.6) { if (cur.length >= 2) runs.push(cur); cur = p ? [p] : []; continue; }
    cur.push(p);
  }
  if (cur.length >= 2) runs.push(cur);
  // each point's seaward normal, from the coast's run about it
  for (const run of runs) {
    for (let i = 0; i < run.length; i++) {
      const a = run[Math.max(0, i - 1)], b = run[Math.min(run.length - 1, i + 1)];
      let dx = b.x - a.x, dy = b.y - a.y;
      const l = Math.hypot(dx, dy) || 1;
      dx /= l; dy /= l;
      let qx = dy, qy = -dx;
      if (qx * nx + qy * ny < 0) { qx = -qx; qy = -qy; }
      run[i].nx = qx; run[i].ny = qy; run[i].tx = dx; run[i].ty = dy;
    }
  }
  return runs;
}

/**
 * The ground for a building of w by d metres at (x, y) turned rot: null unless all of it stands on firm,
 * clear land no steeper than maxRise metres across; else its base (at its highest corner, so that no
 * slope rises through it) and the footing that reaches down to its lowest corner.
 */
export function groundFor(ctx, x, y, w, d, rot, maxRise = 5) {
  const { site } = ctx;
  const c = Math.cos(rot), s = Math.sin(rot);
  let lo = Infinity, hi = -Infinity, hiB = null;
  for (const [u, v] of [[0, 0], [0.5, 0.5], [-0.5, 0.5], [0.5, -0.5], [-0.5, -0.5], [0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5]]) {
    const px = x + c * u * w - s * v * d, py = y + s * u * w + c * v * d;
    if (!site.dry(px, py)) return null;
    const b = site.place(px, py);
    if (!b || !ctx.free(b)) return null;
    if (b.r < lo) lo = b.r;
    if (b.r > hi) { hi = b.r; hiB = b; }
  }
  if ((hi - lo) / M2R > maxRise) return null;
  if (!ctx.clear(x, y, Math.hypot(w, d) * 0.5)) return null;
  const b = site.place(x, y);
  return { b: { ...b, r: hi }, footing: FOOTING + (hi - lo) / M2R };
}

/** a building put on the ground found for it */
function building(ctx, x, y, w, d, h, rot, wall, roofKind, roofH, roofC, maxRise) {
  const g = groundFor(ctx, x, y, w, d, rot, maxRise);
  if (!g) return false;
  const { site, batch } = ctx;
  site.put(batch, 'box', g.b, x - g.b.x, y - g.b.y, 0, w, d, h, rot, wall, g.footing);
  if (roofKind) site.put(batch, roofKind, g.b, x - g.b.x, y - g.b.y, h, w * 1.02, d * 1.04, roofH, rot, roofC);
  ctx.taken.push([x, y, Math.hypot(w, d) * 0.5]);
  return true;
}

/** the quays along a run of the coast: short lengths on the ground at their places, their stone faces down to the water */
function quays(ctx, run, from, to, stone, width = 10) {
  const { site, batch } = ctx;
  let n = 0;
  for (let i = from; i < to && i + 1 < run.length; i++) {
    const a = run[i], b = run[i + 1];
    const mx = (a.x + b.x) / 2 - a.nx * width * 0.4, my = (a.y + b.y) / 2 - a.ny * width * 0.4;
    const g = site.place(mx, my);
    if (!g || !ctx.free(g)) continue;
    const len = Math.hypot(b.x - a.x, b.y - a.y) + 1.5, rot = Math.atan2(b.y - a.y, b.x - a.x);
    // (its face reaches down below the water beside it)
    const drop = Math.max(0, (g.r - ctx.waterR) / M2R) + 3;
    site.put(batch, 'slab', g, 0, 0, 0, len, width, 0.4, rot, stone, drop);
    n++;
  }
  return n;
}

/** whether open water lies at (x, y), with room about it */
function wetAt(site, x, y, room = 0) {
  if (site.dry(x, y)) return false;
  if (room > 0) for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; if (site.dry(x + Math.cos(a) * room, y + Math.sin(a) * room)) return false; }
  return true;
}

/** the longest run of the coast, and the middle of it nearest the shore point */
function mainRun(runs) {
  let best = null;
  for (const r of runs) if (!best || r.length > best.length) best = r;
  return best;
}

/**
 * A naval base of a level by the shore point sh ({x, y, ang}): quays along the coast, its yards behind,
 * its warships at moorings off the quays. ctx: {site, batch, rnd, year, free, clear, taken, waterR}.
 * Returns {moorings: [[x, y, heading]], spots: [[x, y, r]], tip: [x, y, r]} or null when the coast there
 * will not take it.
 */
export function navalBase(ctx, sh, level) {
  const { site, batch, rnd: R, year } = ctx;
  const L = Math.max(1, Math.min(8, level));
  const span = 160 + 70 * L;
  const runs = traceShore(site, sh.x, sh.y, sh.ang, span);
  const run = mainRun(runs);
  if (!run || run.length < 4) return null;
  const stone = pick(R, STONE);
  quays(ctx, run, 0, run.length - 1, stone, 12);
  const spots = [];
  // the yards behind the quays: dry docks and slips at the waterside, storehouses and workshops behind,
  // a ropewalk further back where the ground runs long and level
  const mid = Math.floor(run.length / 2);
  const order = run.map((p, i) => i).sort((a, b) => Math.abs(a - mid) - Math.abs(b - mid));
  let docks = Math.max(1, Math.round(L / 2)), slips = Math.min(4, 1 + Math.floor(L / 2)), stores = 2 + L;
  for (const i of order) {
    const p = run[i], rot = Math.atan2(p.ty, p.tx), back = Math.atan2(-p.ny, -p.nx);
    if (docks > 0 && i % 3 === 0) {
      // a dry dock: a long stone pit into the land from the quay, its gate at the water
      const x = p.x - p.nx * 70, y = p.y - p.ny * 70;
      const g = groundFor(ctx, x, y, 26, 120, back + Math.PI / 2, 4);
      if (g) {
        site.put(batch, 'slab', g.b, x - g.b.x, y - g.b.y, 0, 26, 120, 0.6, back + Math.PI / 2, '#5a5650', g.footing);
        site.put(batch, 'slab', g.b, x - g.b.x, y - g.b.y, 0.6, 18, 110, 0.05, back + Math.PI / 2, '#2a3238');
        ctx.taken.push([x, y, 62]);
        docks--;
        continue;
      }
    }
    if (slips > 0 && i % 3 === 1) {
      // a slip: the ways up from the water with a hull in frame on them
      const x = p.x - p.nx * 45, y = p.y - p.ny * 45;
      const g = groundFor(ctx, x, y, 18, 70, back + Math.PI / 2, 5);
      if (g) {
        site.put(batch, 'slab', g.b, x - g.b.x, y - g.b.y, 0, 18, 70, 1.2, back + Math.PI / 2, '#8a7a66', g.footing);
        site.put(batch, 'slab', g.b, x - g.b.x, y - g.b.y, 1.2, 11, 58, 6 + R() * 4, back + Math.PI / 2, year >= 1870 ? '#4a4846' : '#5a4a3a');
        ctx.taken.push([x, y, 40]);
        slips--;
        continue;
      }
    }
    if (stores > 0) {
      const dist = 40 + (i % 2) * 48;
      const x = p.x - p.nx * (dist + 14), y = p.y - p.ny * (dist + 14);
      if (ctx.taken.some(([tx, ty, tr]) => Math.hypot(tx - x, ty - y) < tr + 34)) continue;
      if (building(ctx, x, y, 54, 24, 13, rot, BRICK, 'gable', 5, SLATE, 5)) stores--;
    }
  }
  // the ropewalk: a quarter of a mile under one roof, behind the yards
  if (L >= 2) {
    const p = run[mid], rot = Math.atan2(p.ty, p.tx);
    building(ctx, p.x - p.nx * 190, p.y - p.ny * 190, Math.min(run.length * 20, 360), 10, 6, rot, BRICK, 'gable', 2.5, SLATE, 6);
  }
  // sheer legs and coal at the quays
  for (let k = 0; k < Math.min(run.length, 2 + L); k += 3) {
    const p = run[k];
    const g = site.place(p.x - p.nx * 6, p.y - p.ny * 6);
    if (g && ctx.free(g)) site.put(batch, 'slab', g, 0, 0, 0, 1.4, 1.4, 34, Math.atan2(p.ty, p.tx), '#4a4e54');
  }
  // the warships, in a row off the quays, each with room about it on the water
  const moorings = [];
  const ships = Math.min(16, 2 + Math.round(L * 1.6));
  for (const off of [110, 210, 310]) {
    for (let i = 1; i < run.length - 1 && moorings.length < ships; i += 4) {
      const p = run[i];
      const x = p.x + p.nx * off, y = p.y + p.ny * off;
      if (!wetAt(site, x, y, 55)) continue;
      // (apart by more than a ship's length: a dreadnought is 160 m long)
      if (moorings.some(([mx, my]) => Math.hypot(mx - x, my - y) < Math.max(90, (ctx.shipL || 100) * 1.15))) continue;
      moorings.push([x, y, Math.atan2(p.ty, p.tx)]);
    }
  }
  const p = run[mid];
  spots.push([p.x - p.nx * 110, p.y - p.ny * 110, Math.max(140, run.length * 9)]);
  return { moorings, spots, tip: [p.x - p.nx * 60, p.y - p.ny * 60, Math.max(160, run.length * 10)] };
}

/**
 * A merchant harbour by the shore point sh: quays and warehouses, piers out where open water lies before
 * them, ships alongside. Returns as navalBase does.
 */
export function harbour(ctx, sh, size) {
  const { site, batch, rnd: R, year } = ctx;
  const span = 120 + size * 160;
  const runs = traceShore(site, sh.x, sh.y, sh.ang, span);
  const run = mainRun(runs);
  if (!run || run.length < 3) return null;
  const stone = pick(R, STONE);
  quays(ctx, run, 0, run.length - 1, stone, 10);
  const moorings = [];
  const piers = Math.max(1, Math.min(8, Math.round(1 + size * 3)));
  let laid = 0;
  for (let i = 1; i < run.length - 1 && laid < piers; i += 3) {
    const p = run[i];
    const len = 70 + R() * 60;
    // a pier only where all of it stands over open water
    let ok = true;
    for (let s = 15; s <= len + 15; s += 15) if (!wetAt(site, p.x + p.nx * s, p.y + p.ny * s, 12)) { ok = false; break; }
    if (!ok) continue;
    const cx = p.x + p.nx * (len / 2 + 4), cy = p.y + p.ny * (len / 2 + 4), rot = Math.atan2(p.ny, p.nx);
    const deck = { dir: site.dirAt(cx, cy), r: ctx.waterR, sea: true, x: cx, y: cy };
    site.put(batch, 'slab', deck, 0, 0, -3, len, 9, 5.4, rot, '#6a5a48');
    laid++;
    for (const side of [-1, 1]) {
      const sx = p.x + p.nx * len * 0.55 + p.tx * side * 17, sy = p.y + p.ny * len * 0.55 + p.ty * side * 17;
      if (R() < 0.8 && wetAt(site, sx, sy, 12) && wetAt(site, sx + p.nx * 30, sy + p.ny * 30, 8)) moorings.push([sx, sy, rot]);
    }
  }
  // warehouses behind the quays, cranes at the waterside
  for (let i = 0; i < run.length; i += 2) {
    const p = run[i], rot = Math.atan2(p.ty, p.tx);
    const x = p.x - p.nx * 30, y = p.y - p.ny * 30;
    if (ctx.taken.some(([tx, ty, tr]) => Math.hypot(tx - x, ty - y) < tr + 22)) continue;
    const h = 9 + R() * 7;
    building(ctx, x, y, 34, 20, h, rot, pick(R, WARE), 'gable', 4, SLATE, 4);
    if (year >= 1850 && R() < 0.4) {
      const g = site.place(p.x - p.nx * 4, p.y - p.ny * 4);
      if (g && ctx.free(g)) site.put(batch, 'slab', g, 0, 0, 0, 1.2, 1.2, 16, rot, '#3a3c40');
    }
  }
  // a light at the harbour's end, on the land
  const end = run[run.length - 1];
  const g = site.place(end.x - end.nx * 6, end.y - end.ny * 6);
  if (g && ctx.free(g)) { site.put(batch, 'cyl', g, 0, 0, 0, 7, 7, 20, 0, '#f0ece0'); site.put(batch, 'cyl', g, 0, 0, 20, 4, 4, 4, 0, '#c8a040'); }
  const mid = run[Math.floor(run.length / 2)];
  return { moorings, spots: [[mid.x - mid.nx * 40, mid.y - mid.ny * 40, Math.max(90, run.length * 9)]], tip: null };
}
