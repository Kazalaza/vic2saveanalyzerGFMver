/* =====================================================================================================================
   Atlas plate, part 5: the terrain. Shaded relief from the game's relief bitmap (MAP.heights: a grey grid, higher is
   lighter) and the rivers from its rivers bitmap (MAP.rivers: one entry per river pixel, with a width class), both put in
   by the scanner (step 56). A report scanned without them draws the plate as before.
   ===================================================================================================================== */
let atlTerrainMemo = null;
function atlTerrain() {
  if (atlTerrainMemo !== null) return atlTerrainMemo || null;
  const T = {h: null, r: null, s: null};
  const bytes = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; };
  try {
    const H = MAP && MAP.heights;
    if (H && H.data && H.w > 2 && H.h > 2) {
      const d = bytes(H.data);
      if (d.length >= H.w * H.h) T.h = {w: H.w, h: H.h, d};
    }
  } catch (e) { T.h = null; }
  try {                                       // no relief bitmap: the lean of the ground from the game's normal map (two bytes a cell)
    const S = MAP && MAP.slope;
    if (!T.h && S && S.data && S.w > 2 && S.h > 2) {
      const d = bytes(S.data);
      if (d.length >= S.w * S.h * 2) T.s = {w: S.w, h: S.h, d};
    }
  } catch (e) { T.s = null; }
  try {
    const R = MAP && MAP.rivers;
    if (R && R.data && R.w > 0 && R.h > 0) {
      const d = bytes(R.data), n = Math.floor(d.length / 5), x = new Uint16Array(n), y = new Uint16Array(n), c = new Uint8Array(n);
      for (let i = 0, p = 0; i < n; i++, p += 5) { x[i] = d[p] | d[p + 1] << 8; y[i] = d[p + 2] | d[p + 3] << 8; c[i] = d[p + 4]; }
      T.r = {w: R.w, h: R.h, n, x, y, c};
    }
  } catch (e) { T.r = null; }
  atlTerrainMemo = T.h || T.r || T.s ? T : false;
  return atlTerrainMemo || null;
}

/* Shaded relief, as a transparent overlay of the picture's size: light and shadow with the light from the north-west. The
   grid is sampled between its points and lit at a third of the picture's resolution, then stretched, which the soft
   relief does not mind. The strength is set by the slopes of the picture itself (the 92nd percentile of them is full
   strength), so it is as strong over the Alps as over the Great Plains' hills, whatever the bitmap's scale. */
function atlReliefOverlay(area, frame, s, k, soft) {
  const T = atlTerrain();
  if (!T || !(T.h || T.s)) return null;
  const G = T.h || T.s, hw = G.w, hh = G.h, d = G.d;
  const cell = 3, gw = Math.ceil(area.w / cell), gh = Math.ceil(area.h / cell);
  const kx = hw / MAP.w, ky = hh / MAP.h;
  const at = (x, y) => {                       // bilinear, in grid cells (centres at half cells)
    x -= .5; y -= .5;
    const x0 = Math.max(0, Math.min(hw - 2, Math.floor(x))), y0 = Math.max(0, Math.min(hh - 2, Math.floor(y)));
    const fx = Math.max(0, Math.min(1, x - x0)), fy = Math.max(0, Math.min(1, y - y0)), i = y0 * hw + x0;
    return (d[i] * (1 - fx) + d[i + 1] * fx) * (1 - fy) + (d[i + hw] * (1 - fx) + d[i + hw + 1] * fx) * fy;
  };
  // the lean grid: the x and y gradients are two bytes a cell, 128 for flat
  const atS = (x, y, o) => {
    x -= .5; y -= .5;
    const x0 = Math.max(0, Math.min(hw - 2, Math.floor(x))), y0 = Math.max(0, Math.min(hh - 2, Math.floor(y)));
    const fx = Math.max(0, Math.min(1, x - x0)), fy = Math.max(0, Math.min(1, y - y0)), i = (y0 * hw + x0) * 2 + o;
    return (d[i] * (1 - fx) + d[i + 2] * fx) * (1 - fy) + (d[i + hw * 2] * (1 - fx) + d[i + hw * 2 + 2] * fx) * fy - 128;
  };
  const dz = new Float32Array(gw * gh), ht = new Float32Array(gw * gh), mag = new Float32Array(gw * gh);
  for (let j = 0; j < gh; j++) {
    const my = frame.y0 + (j * cell + cell / 2) / s, gy = my * ky;
    for (let i = 0; i < gw; i++) {
      const mx = frame.x0 + (i * cell + cell / 2) / s, gx = mx * kx, n = j * gw + i;
      if (T.h) {
        const e = at(gx + 1.2, gy) - at(gx - 1.2, gy), g = at(gx, gy + 1.2) - at(gx, gy - 1.2);
        dz[n] = e + g;                        // light from the north-west: slopes that rise towards the south-east are lit
        mag[n] = Math.hypot(e, g);
        ht[n] = at(gx, gy);
      } else {
        const e = atS(gx, gy, 0) * .35, g = atS(gx, gy, 1) * .35;
        dz[n] = e + g;
        mag[n] = Math.hypot(e, g);
        ht[n] = mag[n] > .5 ? 60 : 0;         // no heights: land is where the ground leans at all, and none is "high"
      }
    }
  }
  // the strength: the slope that most of the steep ground stays under
  const hist = new Uint32Array(512);
  let top = 1e-6;
  for (let n = 0; n < mag.length; n++) if (mag[n] > top) top = mag[n];
  for (let n = 0; n < mag.length; n++) if (ht[n] > 3) hist[Math.min(511, Math.floor(mag[n] / top * 511))]++;
  let total = 0; for (let b = 0; b < 512; b++) total += hist[b];
  let ref = top, run = 0;
  for (let b = 0; b < 512 && total > 0; b++) { run += hist[b]; if (run >= total * .92) { ref = (b + 1) / 512 * top; break; } }
  ref = Math.max(ref, 6);                     // a flat country is not made mountainous
  soft = soft || 1;
  const small = document.createElement('canvas'); small.width = gw; small.height = gh;
  const sg = small.getContext('2d'), img = sg.createImageData(gw, gh), px = img.data;
  for (let n = 0; n < gw * gh; n++) {
    const sh = Math.max(-1, Math.min(1, dz[n] * .7 / ref)), o = n * 4;
    const high = Math.max(0, Math.min(1, (ht[n] - 70) / 150));      // the higher ground a little darker and greyer
    if (sh > 0) { px[o] = 255; px[o + 1] = 250; px[o + 2] = 228; px[o + 3] = Math.round(sh * 255 * .3 * soft); }
    else { px[o] = 54; px[o + 1] = 38; px[o + 2] = 24; px[o + 3] = Math.round(Math.min(1, -sh * .42 + high * .08) * 255 * soft); }
    if (sh > 0 && high > 0) { px[o + 3] = Math.round(px[o + 3] * (1 - high * .4)); }
  }
  sg.putImageData(img, 0, 0);
  const big = document.createElement('canvas'); big.width = area.w; big.height = area.h;
  const bg = big.getContext('2d');
  bg.imageSmoothingEnabled = true; bg.imageSmoothingQuality = 'high';
  bg.drawImage(small, 0, 0, gw, gh, 0, 0, gw * cell, gh * cell);
  return big;
}

/* The rivers inside a box of the picture, as chains of points in map pixels with a width class each: runs of river
   pixels from end or junction to the next, thinned to the points that matter. */
function atlRiverChains(frame, margin) {
  const T = atlTerrain();
  if (!T || !T.r) return [];
  const R = T.r, W = R.w, sx = MAP.w / R.w, sy = MAP.h / R.h;
  const x0 = Math.floor((frame.x0 - margin) / sx), x1 = Math.ceil((frame.x0 + frame.width + margin) / sx);
  const y0 = Math.floor((frame.y0 - margin) / sy), y1 = Math.ceil((frame.y0 + frame.height + margin) / sy);
  const cls = new Map();
  for (let i = 0; i < R.n; i++) { const x = R.x[i], y = R.y[i]; if (x >= x0 && x <= x1 && y >= y0 && y <= y1) cls.set(y * W + x, R.c[i]); }
  if (!cls.size) return [];
  const nbr = new Map();
  const D = [[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [-1, -1], [1, -1]];
  for (const key of cls.keys()) {
    const x = key % W, y = (key - x) / W, l = [];
    for (const [dx, dy] of D) {
      const nk = (y + dy) * W + x + dx;
      if (!cls.has(nk) || x + dx < 0 || x + dx >= W) continue;
      if (dx && dy && (cls.has(y * W + x + dx) || cls.has((y + dy) * W + x))) continue;     // the square corner already joins them
      l.push(nk);
    }
    nbr.set(key, l);
  }
  const used = new Set(), ek = (a, b) => a < b ? a * 13000000 + b : b * 13000000 + a;
  const chains = [];
  const walk = (a, b) => {
    const keys = [a];
    let prev = a, cur = b;
    used.add(ek(a, b));
    for (;;) {
      keys.push(cur);
      const l = nbr.get(cur);
      if (l.length !== 2) break;
      const next = l[0] === prev ? l[1] : l[0];
      if (used.has(ek(cur, next))) break;
      used.add(ek(cur, next));
      prev = cur; cur = next;
    }
    chains.push(keys);
  };
  for (const [key, l] of nbr) { if (l.length === 2) continue; for (const n of l) if (!used.has(ek(key, n))) walk(key, n); }
  for (const [key, l] of nbr) for (const n of l) if (!used.has(ek(key, n))) walk(key, n);      // loops with no end
  const rdp = (p, eps) => {
    if (p.length < 3) return p;
    const keep = new Uint8Array(p.length); keep[0] = keep[p.length - 1] = 1;
    const stack = [[0, p.length - 1]];
    while (stack.length) {
      const [a, b] = stack.pop();
      let far = -1, best = eps;
      const dx = p[b][0] - p[a][0], dy = p[b][1] - p[a][1], len = Math.hypot(dx, dy) || 1;
      for (let i = a + 1; i < b; i++) {
        const dd = Math.abs((p[i][0] - p[a][0]) * dy - (p[i][1] - p[a][1]) * dx) / len;
        if (dd > best) { best = dd; far = i; }
      }
      if (far >= 0) { keep[far] = 1; stack.push([a, far], [far, b]); }
    }
    return p.filter((_, i) => keep[i]);
  };
  return chains.map(keys => {
    let c = 0;
    const pts = keys.map(key => { const x = key % W, y = (key - x) / W; c = Math.max(c, cls.get(key)); return [(x + .5) * sx, (y + .5) * sy]; });
    const thin = rdp(pts, .75);
    let len = 0;
    for (let i = 1; i < thin.length; i++) len += Math.hypot(thin[i][0] - thin[i - 1][0], thin[i][1] - thin[i - 1][1]);
    return {pts: thin, c, len, a: keys[0], b: keys[keys.length - 1]};
  }).filter(ch => ch.pts.length >= 2);
}

/* Only the major rivers. A mod can paint a river for every brook (GFM has thousands), which buries a plate, and the
   bitmap has no flag for "major", but it has the width: the game widens a river where others join it. So the rivers
   are ranked by width, and among those of one width by the length of the unbroken run of that width (a long stream
   against a stub), and taken in that order until they would cover more of the plate than `budget` (the length of
   river, in picture pixels, a plate carries comfortably). Where there are fewer rivers than that, which is what the
   game's own map has, nothing is left out. */
function atlMajorRivers(chains, s, budget) {
  let total = 0;
  for (const ch of chains) total += ch.len * s;
  if (total <= budget) return chains;
  // runs of one width: chains that meet at an end and share a class
  const up = chains.map((_, i) => i);
  const root = i => { while (up[i] !== i) { up[i] = up[up[i]]; i = up[i]; } return i; };
  const at = new Map();
  chains.forEach((ch, i) => {
    for (const key of [ch.a, ch.b]) {
      const id = ch.c + ':' + key, j = at.get(id);
      if (j === undefined) at.set(id, i); else up[root(i)] = root(j);
    }
  });
  const run = new Map();
  chains.forEach((ch, i) => { const r = root(i); run.set(r, (run.get(r) || 0) + ch.len); });
  const order = chains.map((ch, i) => ({ch, run: run.get(root(i))}));
  order.sort((p, q) => q.ch.c - p.ch.c || q.run - p.run || q.ch.len - p.ch.len);
  const kept = [];
  let used = 0;
  for (const {ch} of order) {
    const l = ch.len * s;
    if (used + l > budget && kept.length) { if (used > budget * .9) break; continue; }     // a long run that does not fit leaves room for short ones
    used += l; kept.push(ch);
  }
  return kept;
}

/* Draw the terrain into the ground of a plate, over the land and under the ribbons and lines: `groups` are the land's
   shapes (one per fill), which cut it out so that nothing runs into the sea. Called by atlGround with the map transform
   set; leaves it as it was. */
function atlTerrainDraw(ctx, area, frame, s, groups, k, ku, soft) {
  const T = atlTerrain();
  if (!T) return false;
  const mask = document.createElement('canvas'); mask.width = area.w; mask.height = area.h;
  const mg = mask.getContext('2d');
  mg.setTransform(s, 0, 0, s, -frame.x0 * s, -frame.y0 * s);
  mg.fillStyle = '#000';
  for (const g of groups) if (g.arcs.length) mg.fill(atlRings(g.arcs), 'evenodd');
  const put = layer => {
    const lg = layer.getContext('2d');
    lg.globalCompositeOperation = 'destination-in'; lg.setTransform(1, 0, 0, 1, 0, 0); lg.drawImage(mask, 0, 0);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(layer, area.x, area.y); ctx.restore();
  };
  let drew = false;
  const relief = atlReliefOverlay(area, frame, s, k, soft);
  if (relief) { put(relief); drew = true; }
  const chains = atlMajorRivers(atlRiverChains(frame, 6), s, area.w * area.h / 250);
  if (chains.length) {
    const rv = document.createElement('canvas'); rv.width = area.w; rv.height = area.h;
    const rg = rv.getContext('2d');
    rg.setTransform(s, 0, 0, s, -frame.x0 * s, -frame.y0 * s);
    rg.lineJoin = 'round'; rg.lineCap = 'round';
    const by = new Map();
    for (const ch of chains) { let p = by.get(ch.c); if (!p) { p = new Path2D(); by.set(ch.c, p); } atlSpline(p, ch.pts); }
    const wd = c => (.75 + .17 * Math.min(9, c)) * ku / s;
    for (const [c, p] of by) { rg.strokeStyle = 'rgba(247,241,222,.55)'; rg.lineWidth = wd(c) + 1.7 * ku / s; rg.stroke(p); }
    for (const [c, p] of by) { rg.strokeStyle = 'rgba(78,130,158,.95)'; rg.lineWidth = wd(c); rg.stroke(p); }
    put(rv); drew = true;
  }
  return drew;
}

/* The satellite view: the game's own world colour image (MAP.sat, a JPEG the scanner made of map/terrain/colormap_*),
   laid over the land of the plate under a wash of the political colours, so that the owners still read. The image spans
   the whole map, so a plate takes the part of it that its frame covers. */
let atlSatMemo;
function atlSatHave() { return !!(typeof MAP !== 'undefined' && MAP && MAP.sat && MAP.sat.jpg); }
async function atlSatLoad() {
  if (atlSatMemo !== undefined) return atlSatMemo;
  atlSatMemo = null;
  try {
    if (atlSatHave()) {
      const im = await new Promise(res => {
        const i = new Image();
        i.onload = () => res(i); i.onerror = () => res(null);
        i.src = 'data:image/jpeg;base64,' + MAP.sat.jpg;
        setTimeout(() => res(null), 10000);
      });
      if (im && im.naturalWidth > 0) atlSatMemo = im;
    }
  } catch (e) { atlSatMemo = null; }
  return atlSatMemo;
}
function atlSatDraw(ctx, area, frame, s, groups, k, alpha) {
  const im = atlSatMemo;
  if (!im) return false;
  const kx = im.naturalWidth / MAP.w, ky = im.naturalHeight / MAP.h;
  const layer = document.createElement('canvas'); layer.width = area.w; layer.height = area.h;
  const lg = layer.getContext('2d');
  lg.imageSmoothingEnabled = true; lg.imageSmoothingQuality = 'high';
  // the part of the image the frame covers, kept inside the image
  let sx = frame.x0 * kx, sy = frame.y0 * ky, sw = frame.width * kx, sh = frame.height * ky, dx = 0, dy = 0, dw = area.w, dh = area.h;
  if (sx < 0) { const f = -sx / sw; dx = dw * f; dw -= dx; sw += sx; sx = 0; }
  if (sy < 0) { const f = -sy / sh; dy = dh * f; dh -= dy; sh += sy; sy = 0; }
  if (sx + sw > im.naturalWidth) { const f = (sx + sw - im.naturalWidth) / sw; dw -= dw * f; sw = im.naturalWidth - sx; }
  if (sy + sh > im.naturalHeight) { const f = (sy + sh - im.naturalHeight) / sh; dh -= dh * f; sh = im.naturalHeight - sy; }
  if (sw <= 0 || sh <= 0) return false;
  lg.drawImage(im, sx, sy, sw, sh, dx, dy, dw, dh);
  // a pale wash, so that the lettering and the lines keep their ground
  lg.fillStyle = 'rgba(246,238,214,.14)'; lg.fillRect(0, 0, area.w, area.h);
  const mask = document.createElement('canvas'); mask.width = area.w; mask.height = area.h;
  const mg = mask.getContext('2d');
  mg.setTransform(s, 0, 0, s, -frame.x0 * s, -frame.y0 * s);
  mg.fillStyle = '#000';
  for (const g of groups) if (g.arcs.length) mg.fill(atlRings(g.arcs), 'evenodd');
  lg.globalCompositeOperation = 'destination-in'; lg.setTransform(1, 0, 0, 1, 0, 0); lg.drawImage(mask, 0, 0);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = alpha; ctx.drawImage(layer, area.x, area.y); ctx.restore();
  return true;
}
