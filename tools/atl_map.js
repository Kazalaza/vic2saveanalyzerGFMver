/* ======================================================================================================
   Atlas plate, part 3: the ground, the railways, the cities, the names.
   ====================================================================================================== */
let ATL_PAPER = [238, 228, 201];
let ATL_SEA = [171, 203, 214];
const ATL_BANDS = [[183, 211, 220], [197, 220, 227], [212, 230, 234], [226, 238, 240]];
const ATL_LINE = [112, 158, 176];
let ATL_UNOWNED = [226, 217, 188];
let ATL_QUIET = [214, 207, 190];
let ATL_NODATA = [219, 211, 192];
let ATL_HILITE = [232, 190, 84];
const atlMix = (a, b, t) => [Math.round(a[0] + (b[0] - a[0]) * t), Math.round(a[1] + (b[1] - a[1]) * t), Math.round(a[2] + (b[2] - a[2]) * t)];
const atlCss = (c, a) => a === undefined ? `rgb(${c[0]},${c[1]},${c[2]})` : `rgba(${c[0]},${c[1]},${c[2]},${a})`;
const atlHex = h => (h && /^#[0-9a-f]{6}$/i.test(h)) ? [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)] : null;
const atlInt = n => [(n >> 16) & 255, (n >> 8) & 255, n & 255];

/* Everything the picture needs to know about the page's state, read once. */
function atlScene() {
  const tag = populationCountry, date = popSave.value;
  populationGeometry(date);
  const owners = mapOwners[date].own, index = MAP.tags.indexOf(tag);
  const subj = populationSubjects ? populationSubjectsOf(date, index) : new Map();
  const base = atlHex(mapColourOf(tag, date)) || [150, 140, 120];
  const P = popLayer && mapProvinceData(date) ? mapProvLayerInfo(date, popLayer, 0, popScaleCountry ? index : undefined) : null;
  const colours = new Map();
  const colourOf = o => {
    let c = colours.get(o);
    if (!c) { c = atlHex(mapColourOf(MAP.tags[o], date)) || [150, 146, 136]; colours.set(o, c); }
    return c;
  };
  const S = {tag, date, owners, index, subj, base, P, colourOf, region: populationRegion};
  S.nationFill = atlMix(base, ATL_PAPER, ATL_WEB ? .46 : .34);
  S.subjectFill = atlMix(base, ATL_PAPER, ATL_WEB ? .72 : .64);
  /* the fill of a province: {key, rgb}; provinces with one key are painted as one shape */
  S.fillOf = p => {
    const o = owners.get(p);
    if (o === undefined) return {key: 'U', rgb: ATL_UNOWNED};
    if (o === index) {
      let key, rgb;
      if (P) {
        const c = P.colour.get(p);
        key = 'C' + (c === undefined ? 'x' : c);
        rgb = c === undefined ? ATL_NODATA : atlMix(atlInt(c), ATL_PAPER, .12);
      } else { key = 'N'; rgb = S.nationFill; }
      if (S.region && populationRegionOf(p) === S.region) { key += 'H'; rgb = atlMix(rgb, ATL_HILITE, .4); }
      return {key, rgb};
    }
    if (subj.has(o) && !P) return {key: 'S', rgb: S.subjectFill};
    if (popGrayOthers) return {key: 'Q', rgb: ATL_QUIET};
    if (ATL_WEB) return P ? {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_QUIET, .85)} : {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_PAPER, .84)};
    return P ? {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_QUIET, .8)} : {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_PAPER, .6)};
  };
  /* the colour of the ribbon along an owner's borders, or null for none */
  S.ribbonOf = o => {
    if (o === index) return base;
    if (subj.has(o)) return atlMix(base, ATL_PAPER, .3);
    if (popGrayOthers || ATL_WEB) return null;
    return atlMix(colourOf(o), ATL_PAPER, .18);
  };
  return S;
}

/* A smooth line through points (Catmull-Rom as Bezier segments). */
function atlSpline(path, pts) {
  if (pts.length < 2) return;
  path.moveTo(pts[0][0], pts[0][1]);
  if (pts.length === 2) { path.lineTo(pts[1][0], pts[1][1]); return; }
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    path.bezierCurveTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1]);
  }
}

/* The ground of a plate: sea with its shore lines, the land by owner, ribbons, boundaries and coasts. `area` is the
   rectangle of the canvas it goes in (device pixels), `frame` the part of the map it shows, o = {k: device pixels per
   CSS pixel, u: scale of lines and ribbons (1 for the plate, smaller for an inset)}. The canvas has the identity transform.
   Returns what the rest of the plate needs: the traced geometry, for rails, cities and names. */
function atlGround(ctx, area, frame, S, o) {
  const s = area.w / frame.width, k = o.k, u = o.u || 1, ku = k * u;
  let st = 1;
  const count = frame.width * frame.height;
  if (count > 5e7) st = Math.ceil(Math.sqrt(count / 5e7));       // the whole map is 12e6: only a far larger one is ever thinned
  if (o.st) st = Math.max(st, o.st);                             // a picture much smaller than the map needs no more than a cell to a pixel
  const margin = Math.ceil(36 * ku / s) + 3 * st;
  const c = atlCrop(frame, margin, st);
  // what is too small to draw is a size in picture pixels, so a larger picture keeps smaller ponds and islands
  atlTidy(c, Math.max(5, Math.pow(14.4 / s, 2) / (st * st)), o.keepRocks ? 0 : Math.max(2, Math.pow(7.4 / s, 2) / (st * st)));
  const arcs = atlArcs(c);
  const passes = Math.max(2, Math.min(40, Math.round((1.2 * s * st + 1) * (o.smooth || 1))));
  for (const a of arcs) a.pts = atlSmooth(a.pts, a.closed, passes);

  // who owns what, by label
  const top = atlSeaFlags().length + 1;
  const own = new Int32Array(top).fill(-1);
  const grp = new Int32Array(top).fill(-1), groups = [], gkey = new Map();
  const seen = new Set();
  for (let i = 0; i < c.L.length; i++) seen.add(c.L[i]);
  for (const p of seen) {
    if (p <= 0 || p >= top) continue;
    const ow = S.owners.get(p);
    own[p] = ow === undefined ? -1 : ow;
    const f = S.fillOf(p);
    let g = gkey.get(f.key);
    if (g === undefined) { g = groups.length; gkey.set(f.key, g); groups.push({rgb: f.rgb, arcs: [], key: f.key}); }
    grp[p] = g;
  }
  const regionOf = p => populationRegionOf(p);
  const ow = l => l > 0 ? own[l] : l === 0 ? -2 : -3;
  const rings = new Map(), lines = new Map();          // by owner
  const coast = [], border = [], state = [], prov = [], fine = [], fineFar = [], adj = new Map();
  const bucket = (m, key) => { let b = m.get(key); if (!b) { b = []; m.set(key, b); } return b; };
  for (const a of arcs) {
    const la = a.a, lb = a.b;
    const ga = la > 0 ? grp[la] : -1, gb = lb > 0 ? grp[lb] : -1;
    if (ga !== gb) { if (ga >= 0) groups[ga].arcs.push(a); if (gb >= 0) groups[gb].arcs.push(a); }
    const oa = ow(la), ob = ow(lb);
    if (oa !== ob) {
      if (oa >= 0 || oa === -1) bucket(rings, oa).push(a);
      if (ob >= 0 || ob === -1) bucket(rings, ob).push(a);
    }
    const landA = la > 0, landB = lb > 0;
    if (landA && landB) {
      if (oa !== ob) {
        border.push(a);
        if (oa >= 0) bucket(lines, oa).push(a);
        if (ob >= 0) bucket(lines, ob).push(a);
      } else if (oa === S.index) {
        if (regionOf(la) !== regionOf(lb)) state.push(a);
        else { if (S.P && ga !== gb) prov.push(a); if (o.provLines) fine.push(a); }
      } else if (o.provLines && oa >= 0) fineFar.push(a);
      const key = la < lb ? la * 65536 + lb : lb * 65536 + la, len = a.pts.length, mid = (len >> 2) << 1;
      const e = adj.get(key);
      if (!e || len > e.len) adj.set(key, {len, mx: a.pts[mid], my: a.pts[mid + 1], a: Math.min(la, lb), b: Math.max(la, lb)});
    } else if ((la === 0 && landB) || (lb === 0 && landA)) coast.push(a);
  }

  ctx.save();
  ctx.beginPath(); ctx.rect(area.x, area.y, area.w, area.h); ctx.clip();
  ctx.setTransform(s, 0, 0, s, area.x - frame.x0 * s, area.y - frame.y0 * s);
  const lw = px => px / s, web = ATL_WEB;
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  ctx.fillStyle = atlCss(ATL_SEA); ctx.fillRect(frame.x0 - 2, frame.y0 - 2, frame.width + 4, frame.height + 4);

  // shore lines: offset curves from the coast, with the sea between them paler towards the land
  const coastPath = atlLines(coast);
  const dists = [34, 21, 12.5, 6];
  if (!web) dists.forEach((d, i) => {
    ctx.strokeStyle = atlCss(ATL_LINE, .75); ctx.lineWidth = lw(2 * d * ku);
    ctx.stroke(coastPath);
    ctx.strokeStyle = atlCss(ATL_BANDS[i]); ctx.lineWidth = lw(2 * d * ku - 1.7 * ku);
    ctx.stroke(coastPath);
  });

  // the land, one shape per fill, each stroked in its own colour so neighbours leave no seam
  const hatch = atlHatch(ctx, k);
  if (hatch && hatch.setTransform) { try { hatch.setTransform(new DOMMatrix().scale(1 / s)); } catch (e) { /* the pattern keeps the picture's scale */ } }   // a pattern follows the transform: keep its cell in picture pixels
  for (const g of groups) {
    if (!g.arcs.length) continue;
    const path = atlRings(g.arcs);
    ctx.fillStyle = atlCss(g.rgb); ctx.fill(path, 'evenodd');
    ctx.strokeStyle = atlCss(g.rgb); ctx.lineWidth = lw(1.1 * k); ctx.stroke(path);
    if (g.key === 'U' && hatch && !web) { ctx.fillStyle = hatch; ctx.fill(path, 'evenodd'); }
  }

  // ribbons: along every border, a band of the owner's own colour inside its land, fading inward
  const wide = web ? [[15, .1], [9, .16], [4.4, .26]] : [[12, .2], [7.5, .26], [4, .36]];
  for (const [owner, ls] of lines) {
    const rgb = S.ribbonOf(owner), rg = rings.get(owner);
    if (!rgb || !rg) continue;
    const lead = owner === S.index;
    ctx.save();
    ctx.clip(atlRings(rg), 'evenodd');
    ctx.strokeStyle = atlCss(rgb);
    const path = atlLines(ls);
    for (const [wd, al] of wide) { ctx.globalAlpha = Math.min(1, al * (lead ? 1.5 : 1)); ctx.lineWidth = lw(wd * ku * (lead ? 1.2 : 1) * (o.ribbonK || 1)); ctx.stroke(path); }
    ctx.restore();
  }
  ctx.globalAlpha = 1;
  const inkOf = rgb => atlMix(rgb, [30, 18, 10], .6);
  if (web) {
    // the lines of an online map: provinces in hairlines, states and countries in purple dashes, the coast in a darker water blue
    if (fineFar.length) { ctx.strokeStyle = 'rgba(112,118,124,.2)'; ctx.lineWidth = lw(.5 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(fineFar)); }
    if (fine.length) { ctx.strokeStyle = 'rgba(112,118,124,.42)'; ctx.lineWidth = lw(.55 * ku); ctx.setLineDash([1.1 * ku / s, 2 * ku / s]); ctx.stroke(atlLines(fine)); ctx.setLineDash([]); }
    if (prov.length) { ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = lw(.8 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(prov)); }
    if (state.length && popShowBorders) {
      ctx.lineCap = 'butt';
      ctx.strokeStyle = 'rgba(158,106,163,.16)'; ctx.lineWidth = lw(3.6 * ku); ctx.stroke(atlLines(state));
      ctx.strokeStyle = 'rgba(158,106,163,.85)'; ctx.lineWidth = lw(.9 * ku);
      ctx.setLineDash([4 * ku / s, 2.6 * ku / s]); ctx.stroke(atlLines(state)); ctx.setLineDash([]);
    }
    if (border.length) {
      ctx.lineCap = 'butt';
      ctx.strokeStyle = 'rgba(158,106,163,.2)'; ctx.lineWidth = lw(5 * ku); ctx.stroke(atlLines(border));
      ctx.strokeStyle = 'rgba(141,97,147,.98)'; ctx.lineWidth = lw(1.5 * ku);
      ctx.setLineDash([7 * ku / s, 2.4 * ku / s, 1.6 * ku / s, 2.4 * ku / s]); ctx.stroke(atlLines(border)); ctx.setLineDash([]);
    }
    ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(104,156,182,.95)'; ctx.lineWidth = lw(1 * ku); ctx.stroke(coastPath);
    ctx.restore();
    return {c, s, frame, area, st, adj, own, grp, groups, arcs, fine: fine.length + fineFar.length};
  }
  if (fineFar.length) { ctx.strokeStyle = 'rgba(60,40,25,.13)'; ctx.lineWidth = lw(.5 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(fineFar)); }
  if (fine.length) { ctx.strokeStyle = 'rgba(60,40,25,.24)'; ctx.lineWidth = lw(.55 * ku); ctx.setLineDash([1.2 * ku / s, 2.2 * ku / s]); ctx.stroke(atlLines(fine)); ctx.setLineDash([]); }
  if (prov.length) { ctx.strokeStyle = 'rgba(60,40,25,.28)'; ctx.lineWidth = lw(.6 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(prov)); }
  if (state.length && popShowBorders) {
    ctx.strokeStyle = atlCss(inkOf(S.base), .85); ctx.lineWidth = lw(.95 * ku); ctx.lineCap = 'butt';
    ctx.setLineDash([5 * ku / s, 2.6 * ku / s]); ctx.stroke(atlLines(state)); ctx.setLineDash([]);
  }
  if (border.length) {
    ctx.strokeStyle = 'rgba(52,36,24,.9)'; ctx.lineWidth = lw(1.25 * ku); ctx.lineCap = 'butt';
    ctx.setLineDash([8 * ku / s, 2.4 * ku / s, 1.4 * ku / s, 2.4 * ku / s]); ctx.stroke(atlLines(border)); ctx.setLineDash([]);
  }
  ctx.lineCap = 'round';
  ctx.strokeStyle = 'rgba(38,66,80,.95)'; ctx.lineWidth = lw(1.15 * ku); ctx.stroke(coastPath);
  ctx.restore();
  return {c, s, frame, area, st, adj, own, grp, groups, arcs, fine: fine.length + fineFar.length};
}
/* a fine diagonal hatch for land nobody has claimed */
let atlHatchPat = null;
function atlHatch(ctx, k) {
  const n = Math.round(7 * k);
  if (atlHatchPat && atlHatchPat.n === n) return atlHatchPat.p;
  const cv = document.createElement('canvas'); cv.width = cv.height = n;
  const g = cv.getContext('2d');
  g.strokeStyle = 'rgba(120,98,62,.32)'; g.lineWidth = Math.max(1, .6 * k);
  g.beginPath(); g.moveTo(-2, n + 2); g.lineTo(n + 2, -2); g.moveTo(-2, 2); g.lineTo(2, -2); g.moveTo(n - 2, n + 2); g.lineTo(n + 2, n - 2); g.stroke();
  atlHatchPat = {n, p: ctx.createPattern(cv, 'repeat')};
  return atlHatchPat.p;
}

/* ---------------- cities ---------------- */
function atlProvincePos(pid) {
  const c = (MAP.cities || {})[pid];
  if (c) return [c[0], c[1]];
  const ps = mapProvinceStats();
  return pid >= 0 && pid <= ps.top && ps.area[pid] ? [ps.sx[pid] / ps.area[pid], ps.sy[pid] / ps.area[pid]] : null;
}
/* The cities an atlas would letter: the capital and the most populous provinces of the country in view, and the biggest
   one or two next door. Each {pid, pop, x, y (map pixels), mine, capital, rank}. */
function atlCities(S, frame) {
  const d = mapProvinceData(S.date);
  const x1 = frame.x0 + frame.width, y1 = frame.y0 + frame.height;
  const capital = Number((((MAP.capitals || {})[S.date] || {})[S.tag]));
  const inView = (pos, m) => pos && pos[0] >= frame.x0 + m && pos[0] <= x1 - m && pos[1] >= frame.y0 + m && pos[1] <= y1 - m;
  const mine = [], others = [], byOwner = new Map();
  if (d) {
    for (let i = 0; i < d.n; i++) {
      const pid = d.pid[i], ow = S.owners.get(pid);
      if (ow === undefined || d.size[i] <= 0) continue;
      const pos = atlProvincePos(pid);
      if (!inView(pos, frame.width * .01)) continue;
      const row = {pid, pop: d.size[i], x: pos[0], y: pos[1], mine: ow === S.index, owner: ow, capital: pid === capital, rank: 0};
      if (ow === S.index) { if (!S.region || populationRegionOf(pid) === S.region) mine.push(row); }
      else { others.push(row); let l = byOwner.get(ow); if (!l) { l = []; byOwner.set(ow, l); } l.push(row); }
    }
  }
  mine.sort((a, b) => b.pop - a.pop);
  const nProv = mine.length;
  const want = S.region ? 10 : Math.max(14, Math.min(64, Math.round(12 + nProv / 4)));
  const out = mine.slice(0, want);
  if (!out.some(r => r.capital)) {
    const cap = mine.find(r => r.capital);
    if (cap) out.push(cap);
  }
  out.forEach((r, i) => { r.rank = i; });
  others.sort((a, b) => b.pop - a.pop);
  const per = new Map();
  let extra = 0;
  for (const r of others) {
    if (extra >= 16) break;
    const n = per.get(r.owner) || 0;
    if (n >= 2) continue;
    per.set(r.owner, n + 1); extra++;
    r.rank = 40 + n;
    out.push(r);
  }
  for (const l of byOwner.values()) l.sort((a, b) => b.pop - a.pop);
  return {list: out, mineCount: Math.min(want, nProv), all: mine, byOwner};
}

/* ---------------- railways ---------------- */
/* Railways between the large cities, from what the save says: which provinces of the country have a railway and how far
   it is developed. A line goes from city to city through the provinces between them, preferring the ones that have rails;
   the network is the shortest connections between neighbouring cities (a relative-neighbourhood graph, so it never doubles
   back on itself), plus the spurs from it to the other well-developed provinces. Returns chains of points in map
   pixels, {pts, heavy}, or [] where the country has no railway to draw. */
function atlRails(geo, S, cityInfo, owner) {
  if (owner === undefined) owner = S.index;
  const foreign = owner !== S.index;
  const ex = mapProvinceExtra(S.date);
  if (!ex) return [];
  const level = p => { const e = ex.get(p); return e ? e[0] : 0; };
  const mineAll = new Set();
  for (const a of geo.adj.values()) {
    for (const p of [a.a, a.b]) {
      if (S.owners.get(p) === owner && (foreign || !S.region || populationRegionOf(p) === S.region)) mineAll.add(p);
    }
  }
  let railed = 0;
  for (const p of mineAll) if (level(p) > 0) railed++;
  if (railed < 2) return [];
  // the graph: provinces of the country, joined where they touch
  const nb = new Map();
  for (const p of mineAll) nb.set(p, []);
  const pos = new Map();
  const at = p => { let q = pos.get(p); if (!q) { q = atlProvincePos(p) || [0, 0]; pos.set(p, q); } return q; };
  for (const e of geo.adj.values()) {
    if (!mineAll.has(e.a) || !mineAll.has(e.b)) continue;
    const A = at(e.a), B = at(e.b);
    const w = Math.hypot(A[0] - e.mx, A[1] - e.my) + Math.hypot(B[0] - e.mx, B[1] - e.my);
    const ok = level(e.a) > 0 && level(e.b) > 0;
    const cost = w * (ok ? 1 : 6);
    nb.get(e.a).push({to: e.b, cost, ok, e});
    nb.get(e.b).push({to: e.a, cost, ok, e});
  }
  const nodes = [...nb.keys()], idx = new Map(nodes.map((p, i) => [p, i])), V = nodes.length;
  const dijkstra = sources => {
    const dist = new Float64Array(V).fill(Infinity), prev = new Int32Array(V).fill(-1), done = new Uint8Array(V);
    for (const p of sources) dist[idx.get(p)] = 0;
    for (;;) {
      let u = -1, best = Infinity;
      for (let i = 0; i < V; i++) if (!done[i] && dist[i] < best) { best = dist[i]; u = i; }
      if (u < 0) break;
      done[u] = 1;
      for (const q of nb.get(nodes[u])) {
        const j = idx.get(q.to), nd = dist[u] + q.cost;
        if (nd < dist[j]) { dist[j] = nd; prev[j] = u; }
      }
    }
    return {dist, prev};
  };
  const share = (prev, j) => {       // how much of the way to j runs over rails on both ends
    let good = 0, total = 0;
    for (let u = j; prev[u] >= 0; u = prev[u]) {
      total++;
      const a = nodes[u], b = nodes[prev[u]];
      if (level(a) > 0 && level(b) > 0) good++;
    }
    return total ? good / total : 0;
  };
  // the cities to join
  const cities = cityInfo.all.slice(0, Math.min(foreign ? 6 : cityInfo.mineCount, 26)).filter(r => idx.has(r.pid));
  const n = cities.length, runs = cities.map(r => dijkstra([r.pid]));
  const used = new Map();              // "a|b" -> {a, b, n, e}
  const addPath = (prev, j, heavy) => {
    for (let u = j; prev[u] >= 0; u = prev[u]) {
      const a = nodes[u], b = nodes[prev[u]], key = a < b ? a + '|' + b : b + '|' + a;
      let r = used.get(key);
      if (!r) { r = {a: Math.min(a, b), b: Math.max(a, b), n: 0, heavy: false}; used.set(key, r); }
      r.n++; if (heavy) r.heavy = true;
    }
  };
  const cost = (i, j) => {
    const d = runs[i].dist[idx.get(cities[j].pid)];
    return isFinite(d) && share(runs[i].prev, idx.get(cities[j].pid)) >= .55 ? d : Infinity;
  };
  const C = [];
  for (let i = 0; i < n; i++) { C.push(new Float64Array(n)); for (let j = 0; j < n; j++) C[i][j] = i === j ? 0 : cost(i, j); }
  const pairs = [];
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    const d = Math.min(C[i][j], C[j][i]);
    if (!isFinite(d)) continue;
    let keep = true;
    for (let m = 0; m < n && keep; m++) {
      if (m === i || m === j) continue;
      if (Math.max(Math.min(C[i][m], C[m][i]), Math.min(C[m][j], C[j][m])) < d * .98) keep = false;
    }
    pairs.push({i, j, d, rng: keep});
  }
  pairs.sort((a, b) => a.d - b.d);
  const uf = Array.from({length: n}, (_, i) => i), find = x => { while (uf[x] !== x) { uf[x] = uf[uf[x]]; x = uf[x]; } return x; };
  for (const pr of pairs) {
    const a = find(pr.i), b = find(pr.j);
    const mst = a !== b;
    if (mst) uf[a] = b;
    if (!mst && !pr.rng) continue;
    const from = C[pr.i][pr.j] <= C[pr.j][pr.i] ? pr.i : pr.j, to = from === pr.i ? pr.j : pr.i;
    addPath(runs[from].prev, idx.get(cities[to].pid), true);
  }
  // spurs: well-developed provinces not yet on a line, joined to the nearest point on one
  if (used.size && !foreign) {       // the neighbours get their trunk lines only, no spurs
    const onNet = new Set();
    for (const r of used.values()) { onNet.add(r.a); onNet.add(r.b); }
    const net = dijkstra([...onNet]);
    const ranked = [...mineAll].map(p => ({p, lv: level(p)})).filter(r => r.lv >= (foreign ? 2 : 1) && !onNet.has(r.p));
    for (const r of ranked) {
      const j = idx.get(r.p);
      if (!isFinite(net.dist[j]) || share(net.prev, j) < .75) continue;
      let steps = 0;
      for (let u = j; net.prev[u] >= 0; u = net.prev[u]) steps++;
      if (steps > (foreign ? 6 : 12)) continue;
      addPath(net.prev, j, false);
    }
  }
  // chains: follow the edges from junction to junction
  const adjE = new Map();
  for (const r of used.values()) {
    for (const [p, q] of [[r.a, r.b], [r.b, r.a]]) { let l = adjE.get(p); if (!l) { l = []; adjE.set(p, l); } l.push({to: q, r}); }
  }
  const classOf = r => r.heavy ? 1 : 0;
  const done = new Set(), chains = [];
  const key = r => r.a + '|' + r.b;
  const edgePts = (from, e) => {
    const m = geo.adj.get(Math.min(e.r.a, e.r.b) * 65536 + Math.max(e.r.a, e.r.b));
    const A = at(from), B = at(e.to);
    return m ? [[m.mx, m.my], B] : [[(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], B];
  };
  const isJoint = (p, cls) => { const l = adjE.get(p); return l.length !== 2 || classOf(l[0].r) !== classOf(l[1].r) || classOf(l[0].r) !== cls; };
  const walk = (start, first) => {
    const cls = classOf(first.r), pts = [at(start)];
    let from = start, e = first;
    for (;;) {
      done.add(key(e.r));
      pts.push(...edgePts(from, e));
      from = e.to;
      if (isJoint(from, cls)) break;
      const l = adjE.get(from), nx = l.find(x => !done.has(key(x.r)));
      if (!nx || classOf(nx.r) !== cls) break;
      e = nx;
    }
    chains.push({pts, heavy: cls === 1, far: foreign});
  };
  for (const [p, l] of adjE) {
    for (const e of l) { if (!done.has(key(e.r)) && isJoint(p, classOf(e.r))) walk(p, e); }
  }
  for (const [p, l] of adjE) for (const e of l) if (!done.has(key(e.r))) walk(p, e);        // loops with no junction
  return chains;
}
function atlDrawRails(ctx, geo, chains, o) {
  if (!chains.length) return;
  const {s, area, frame} = geo, k = o.k, u = o.u || 1, ku = k * u * ATL_SYM;
  ctx.save();
  ctx.beginPath(); ctx.rect(area.x, area.y, area.w, area.h); ctx.clip();
  ctx.setTransform(s, 0, 0, s, area.x - frame.x0 * s, area.y - frame.y0 * s);
  ctx.lineJoin = 'round'; ctx.lineCap = 'butt';
  const heavy = new Path2D(), light = new Path2D(), far = new Path2D();
  for (const ch of chains) atlSpline(ch.far ? far : ch.heavy ? heavy : light, ch.pts);
  const lw = px => px / s;
  const pass = (path, line, tick, ticks, ink) => {
    ctx.setLineDash([]); ctx.strokeStyle = 'rgba(244,236,214,.5)'; ctx.lineWidth = lw((line + 3.2) * ku); ctx.stroke(path);
    ctx.strokeStyle = ink; ctx.lineWidth = lw(line * ku); ctx.stroke(path);
    ctx.setLineDash([lw(ticks[0] * ku), lw(ticks[1] * ku)]); ctx.lineWidth = lw(tick * ku); ctx.stroke(path);
    ctx.setLineDash([]);
  };
  if (ATL_WEB) {
    // a grey line with white dashes laid along it, as an online map draws a railway
    const web = (path, w, ink) => {
      ctx.setLineDash([]); ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = lw((w + 1.6) * ku); ctx.stroke(path);
      ctx.strokeStyle = ink; ctx.lineWidth = lw(w * ku); ctx.stroke(path);
      ctx.setLineDash([lw(w * 2.4 * ku), lw(w * 2.4 * ku)]); ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.lineWidth = lw(w * .5 * ku); ctx.stroke(path);
      ctx.setLineDash([]);
    };
    web(far, 1.3, '#b4b8bc'); web(light, 2, '#8b8f94'); web(heavy, 3, '#757a80');
    ctx.restore();
    return;
  }
  pass(far, .7, 3.1, [.9, 6.2], 'rgba(60,46,34,.42)');
  pass(light, 1.05, 3.8, [1, 6.2], 'rgba(30,22,16,.9)');
  pass(heavy, 1.6, 5.4, [1.35, 7], 'rgba(22,16,11,.96)');
  ctx.restore();
}

/* ---------------- city symbols and names ---------------- */
function atlDrawCities(ctx, geo, S, cityInfo, o, occ) {
  const {s, area, frame} = geo, k = o.k, date = S.date;
  const names = true;
  const sym = r => {
    const x = area.x + (r.x - frame.x0) * s, y = area.y + (r.y - frame.y0) * s;
    return [x, y];
  };
  const list = cityInfo.list.slice().sort((a, b) => (a.mine === b.mine ? (a.capital ? -1 : b.capital ? 1 : a.rank - b.rank) : a.mine ? -1 : 1));
  const f = (css) => css * k;
  const ft = 1 - (1 - ATL_SYM) * .42;       // the names shrink less than the dots: they have to stay readable
  ctx.save();
  ctx.lineJoin = 'round'; ctx.textBaseline = 'middle';
  const placedNames = [];
  for (const r of list) {
    const [x, y] = sym(r);
    if (x < area.x + 4 || y < area.y + 4 || x > area.x + area.w - 4 || y > area.y + area.h - 4) continue;
    let name = mapProvinceName(r.pid, date);
    if (!name) continue;
    let tpl, F, tr = 0, caps = false, rad;
    if (ATL_WEB) {
      if (r.capital) { tpl = '700 {}px ' + ATL_SERIF; F = f(13.5); rad = f(5.4); }
      else if (r.mine && r.rank < 6) { tpl = '500 {}px ' + ATL_SERIF; F = f(11.6); rad = f(3.8); }
      else if (r.mine) { tpl = '400 {}px ' + ATL_SERIF; F = f(10.2); rad = r.rank < 14 ? f(3) : f(2.4); }
      else { tpl = '400 {}px ' + ATL_SERIF; F = f(9.6); rad = f(2.4); }
    }
    else if (r.capital) { tpl = '700 {}px ' + ATL_SERIF; F = f(13); tr = .12; caps = true; rad = f(5.6); }
    else if (r.mine && r.rank < 6) { tpl = '600 {}px ' + ATL_SERIF; F = f(11); tr = .07; caps = true; rad = f(3.7); }
    else if (r.mine) { tpl = '500 {}px ' + ATL_SERIF; F = f(9.8); rad = r.rank < 14 ? f(2.9) : f(2.3); }
    else { tpl = 'italic 500 {}px ' + ATL_ITALIC; F = f(9); rad = f(2.2); }
    F *= ft; rad *= ATL_SYM;
    if (caps) name = name.toUpperCase();
    if (!names && !r.capital) { rad = 0; }
    const w = atlTextEm(ctx, name, tpl, tr) * F, h = F * 1.05, gap = rad + f(2.2);
    const spots = [[gap, 0, 'left'], [-gap, 0, 'right'], [gap * .55, -h * .78, 'left'], [gap * .55, h * .78, 'left'], [-gap * .55, -h * .78, 'right'], [-gap * .55, h * .78, 'right'], [0, -h * 1.05, 'center'], [0, h * 1.05, 'center']];
    const box = (dx, dy, al) => {
      const x0 = al === 'left' ? x + dx : al === 'right' ? x + dx - w : x + dx - w / 2;
      return [x0, y + dy - h / 2, x0 + w, y + dy + h / 2];
    };
    // the symbol first, so nothing is lettered across it
    const symBox = [x - rad - 1, y - rad - 1, x + rad + 1, y + rad + 1];
    if (rad && occ.hit(...symBox) && !r.capital) continue;
    let place = null;
    if (names || r.capital) {
      for (const sp of spots) {
        const b = box(...sp);
        if (b[0] < area.x + 3 || b[2] > area.x + area.w - 3 || b[1] < area.y + 3 || b[3] > area.y + area.h - 3) continue;
        if (!occ.hit(b[0] - 1, b[1], b[2] + 1, b[3])) { place = {sp, b}; break; }
      }
      if (!place && !r.capital && !r.mine) continue;
      if (!place && r.rank > 8 && !r.capital) { if (!names) continue; }
    }
    if (rad && ATL_WEB) {
      occ.mark(...symBox);
      ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2);
      if (r.capital) {
        ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = f(2 * ATL_SYM); ctx.strokeStyle = '#3c4043'; ctx.stroke();
        ctx.beginPath(); ctx.arc(x, y, rad * .42, 0, Math.PI * 2); ctx.fillStyle = '#3c4043'; ctx.fill();
      } else {
        ctx.fillStyle = r.mine ? '#5f6368' : '#9aa0a6'; ctx.fill(); ctx.lineWidth = f(1.4 * ATL_SYM); ctx.strokeStyle = '#fff'; ctx.stroke();
      }
    } else if (rad) {
      occ.mark(...symBox);
      ctx.fillStyle = r.mine ? ATL_INK : 'rgba(44,34,25,.78)';
      if (r.capital) {
        ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fillStyle = 'rgba(250,244,226,.95)'; ctx.fill();
        ctx.lineWidth = f(1.5 * ATL_SYM); ctx.strokeStyle = ATL_INK; ctx.stroke();
        ctx.beginPath(); ctx.arc(x, y, rad * .46, 0, Math.PI * 2); ctx.fillStyle = ATL_INK; ctx.fill();
      } else if (r.mine && r.rank < 14) { ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill(); }
      else {
        ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fillStyle = 'rgba(250,244,226,.9)'; ctx.fill();
        ctx.lineWidth = f(1.1 * ATL_SYM); ctx.strokeStyle = ctx.fillStyle = r.mine ? ATL_INK : 'rgba(44,34,25,.78)'; ctx.stroke();
        ctx.beginPath(); ctx.arc(x, y, rad * .36, 0, Math.PI * 2); ctx.fill();
      }
    }
    if (place) {
      const [dx, dy, al] = place.sp;
      occ.mark(...place.b);
      ctx.font = atlFace(tpl, F); ctx.textAlign = al;
      const chars = [...name];
      const draw = (stroke) => {
        if (!tr) { stroke ? ctx.strokeText(name, x + dx, y + dy) : ctx.fillText(name, x + dx, y + dy); return; }
        // spaced capitals, letter by letter from the left edge of the box
        ctx.textAlign = 'left';
        let px = place.b[0];
        for (const ch of chars) { stroke ? ctx.strokeText(ch, px, y + dy) : ctx.fillText(ch, px, y + dy); px += (atlEm(ctx, ch, tpl) + tr) * F; }
      };
      if (ATL_WEB) {
        ctx.lineWidth = F * .3; ctx.strokeStyle = 'rgba(255,255,255,.92)'; draw(true);
        ctx.fillStyle = r.capital ? '#202124' : r.mine ? '#3c4043' : '#70757a'; draw(false);
      } else {
        ctx.lineWidth = F * .3; ctx.strokeStyle = 'rgba(244,236,214,.82)'; draw(true);
        ctx.fillStyle = r.mine ? ATL_INK : 'rgba(60,46,34,.82)'; draw(false);
      }
      placedNames.push({r, box: place.b});
    }
  }
  ctx.restore();
  return placedNames;
}

/* ---------------- lettering on the land and the sea ---------------- */
/* Pieces of the picture that share a key (a state, a country, a sea), each as the cloud of its pixels in picture
   coordinates. `keyOf(label)` gives the key or -1 for none; a piece stops at the edge of its key. */
function atlPieces2(geo, grid, keyOf, step) {
  const {c, s, frame, area} = geo, w = c.w, h = c.h, n = w * h;
  const seen = new Uint8Array(n), q = new Int32Array(n), out = [];
  const px = i => area.x + (c.x0 + ((i % w) + .5) * c.st - frame.x0) * s, py = i => area.y + (c.y0 + (((i / w) | 0) + .5) * c.st - frame.y0) * s;
  const x0 = area.x + 2, y0 = area.y + 2, x1 = area.x + area.w - 2, y1 = area.y + area.h - 2;
  for (let st0 = 0; st0 < n; st0++) {
    if (seen[st0]) continue;
    const key = keyOf(grid[st0]);
    if (key < 0) { seen[st0] = 1; continue; }
    let head = 0, tail = 0;
    q[tail++] = st0; seen[st0] = 1;
    const xs = [], ys = [];
    let k = 0, count = 0;
    while (head < tail) {
      const i = q[head++];
      count++;
      if (k++ % step === 0) {
        const X = px(i), Y = py(i);
        if (X >= x0 && X <= x1 && Y >= y0 && Y <= y1) { xs.push(X); ys.push(Y); }
      }
      const x = i % w;
      if (x > 0 && !seen[i - 1] && keyOf(grid[i - 1]) === key) { seen[i - 1] = 1; q[tail++] = i - 1; }
      if (x < w - 1 && !seen[i + 1] && keyOf(grid[i + 1]) === key) { seen[i + 1] = 1; q[tail++] = i + 1; }
      if (i >= w && !seen[i - w] && keyOf(grid[i - w]) === key) { seen[i - w] = 1; q[tail++] = i - w; }
      if (i < n - w && !seen[i + w] && keyOf(grid[i + w]) === key) { seen[i + w] = 1; q[tail++] = i + w; }
    }
    out.push({key, count, xs, ys});
  }
  return out;
}

/* All the names that go on the land and the sea. `occ` already holds the cities and anything else in the way.
   Each name is placed by atlPlaceName: where the room measured inside its own state, country or sea is enough for it.
   Returns the list of what was placed, for tests. */
function atlLetter(ctx, geo, S, o, occ, figs) {
  const {s, area, frame, own, c} = geo, k = o.k, date = S.date;
  const placed = [];
  const step = c.w * c.h > 700000 ? 3 : c.w * c.h > 250000 ? 2 : 1;
  const clip = [area.x + 6, area.y + 6, area.x + area.w - 6, area.y + area.h - 6];
  const wc = Math.max(c.st * s, 1.15 * k);
  const cellOf = (G, x, y) => {
    const gx = Math.floor(((x - area.x) / s + frame.x0 - c.x0) / c.st), gy = Math.floor(((y - area.y) / s + frame.y0 - c.y0) / c.st);
    return (gx < 0 || gy < 0 || gx >= c.w || gy >= c.h) ? -1 : G[gy * c.w + gx];
  };
  /* the room inside a piece (the pixels `inside` accepts, around the piece's own points) */
  const roomOf = (p, G, inside, wcx) => {
    let bx0 = Infinity, by0 = Infinity, bx1 = -Infinity, by1 = -Infinity;
    for (let i = 0; i < p.xs.length; i++) {
      if (p.xs[i] < bx0) bx0 = p.xs[i]; if (p.xs[i] > bx1) bx1 = p.xs[i];
      if (p.ys[i] < by0) by0 = p.ys[i]; if (p.ys[i] > by1) by1 = p.ys[i];
    }
    if (!(bx1 >= bx0)) return null;
    const pad = (step + 2) * c.st * s + 3 * wc;
    return atlRoom((x, y) => inside(cellOf(G, x, y)), bx0 - pad, by0 - pad, bx1 + pad, by1 + pad, wcx || wc, clip);
  };
  const trs = a => ATL_WEB ? a.map(v => Math.round(v * 750) / 1000) : a;
  const flat = [0, 6, -6, 13, -13, 21, -21, 30, -30, 42, -42, 56, -56, 72, -72, -90];
  const nationKey = l => l > 0 && own[l] === S.index ? 1 : -1;
  const common = {angles: o.world ? flat.slice(0, 9) : flat, bows: [0], tiltW: .55, bowW: 1, trW: .06, occ, soft: o.soft, cands: o.world ? 450 : 0};

  // 1. states: the name along the state, the figure of a layer under it. A name is written only when the State names switch is on;
  //    the figure of the layer shown stays whenever there is one. The windows of the plate ask for the states of the subjects too
  //    (o.stateOwners), and for the figure alone where the name does not fit (o.figFallback).
  for (const {owner: sOwner, figs: sFigs} of (o.stateOwners || [{owner: S.index, figs}])) {
    const ids = new Map();
    const regions = new Int32Array(own.length).fill(-1);
    for (let l = 1; l < own.length; l++) {
      if (own[l] !== sOwner) continue;
      const r = populationRegionOf(l);
      if (!ids.has(r)) ids.set(r, ids.size);
      regions[l] = ids.get(r);
    }
    if (!ids.size) continue;
    const names = [...ids.keys()];
    const pieces = atlPieces2(geo, c.L, l => l > 0 ? regions[l] : -1, step).filter(p => p.xs.length >= (o.small ? 6 : 12));
    const bestOf = new Map();
    for (const p of pieces) { const b = bestOf.get(p.key); if (!b || p.count > b.count) bestOf.set(p.key, p); }
    const order = [...bestOf.values()].sort((a, b) => b.count - a.count);
    for (const p of order) {
      const reg = names[p.key];
      const nm0 = popShowStates ? (populationRegionName(reg) || '').toUpperCase() : '';
      const fig = sFigs ? sFigs.get(reg) : null;
      if (!nm0 && !fig) continue;
      const room = roomOf(p, c.L, l => l > 0 && regions[l] === p.key);
      let done = false;
      for (const nm of nm0 && fig && o.figFallback ? [nm0, ''] : [nm0]) {
        const lines = (nm ? 1 : 0) + (fig ? 1 : 0);
        if (!lines) continue;
        const st = atlTx('state'), figSt = atlTx('figure');
        const emOf = tr => Math.max(nm ? atlTextEm(ctx, nm, st.tpl, tr) : 0, fig ? atlTextEm(ctx, fig, nm ? figSt.tpl : st.tpl, .04) * (nm ? .86 : 1) : 0);
        const res = atlPlaceName(room, {...common, text: emOf, trs: trs([.16, .06, 0]), Fcap: o.Fcap || 24 * k, Fmin: o.Fmin || 7.4 * k, half: lines === 2 ? 1.08 : .62, lines, tiltW: .7});
        if (!res) continue;
        const F = res.F, sh = res.line;
        st.tr = res.tr;
        if (nm && fig) {
          const lenN = atlTextEm(ctx, nm, st.tpl, st.tr) * F, lenF = atlTextEm(ctx, fig, figSt.tpl, figSt.tr) * F * .86, half = Math.max(lenN, lenF) / 2;
          atlDrawSpine(ctx, sh, {F, t0: -lenN / 2, t1: lenN / 2}, nm, st, -F * .42);
          atlDrawSpine(ctx, sh, {F: F * .86, t0: -lenF / 2, t1: lenF / 2}, fig, figSt, F * .6);
          atlMarkSpine(sh, {t0: -half, t1: half}, occ, 2, F);
        } else {
          const text = nm || fig;
          atlDrawSpine(ctx, sh, {F, t0: -res.L / 2, t1: res.L / 2}, text, st, 0);
          atlMarkSpine(sh, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, F);
        }
        placed.push({kind: 'state', text: nm || fig, fig: !!fig, owner: sOwner, F: F / k, deg: res.deg});
        done = true;
        break;
      }
      // a state too small for its figure (in a window, where the land is far from the scale of the main map): the figure is set
      // beside the state's middle instead, over the neighbouring land if need be, wherever nothing else has been written
      if (!done && fig && o.pointFigs) {
        let mx = 0, my = 0;
        for (let i = 0; i < p.xs.length; i++) { mx += p.xs[i]; my += p.ys[i]; }
        mx /= p.xs.length; my /= p.xs.length;
        let cx = mx, cy = my, bd = Infinity;
        for (let i = 0; i < p.xs.length; i++) { const d = (p.xs[i] - mx) ** 2 + (p.ys[i] - my) ** 2; if (d < bd) { bd = d; cx = p.xs[i]; cy = p.ys[i]; } }
        const st = atlTx('figure'), F = o.pointF || 6.6 * k, len = atlTextEm(ctx, fig, st.tpl, st.tr) * F;
        const dx = len / 2 + F * .3, dy = F * 1.05;
        let bx0 = Infinity, by0 = Infinity, bx1 = -Infinity, by1 = -Infinity;
        for (let i = 0; i < p.xs.length; i++) { bx0 = Math.min(bx0, p.xs[i]); bx1 = Math.max(bx1, p.xs[i]); by0 = Math.min(by0, p.ys[i]); by1 = Math.max(by1, p.ys[i]); }
        // a state smaller than its figure keeps its own colour visible: the figure goes at its side, not on top of it
        const tiny = bx1 - bx0 < len * .7 || by1 - by0 < F * 1.1;
        const mxc = (bx0 + bx1) / 2, myc = (by0 + by1) / 2, sx = (bx1 - bx0) / 2 + len / 2 + F * .3, sy = (by1 - by0) / 2 + F * .75;
        const tries = tiny
          ? [[mxc + sx - cx, myc - F * .2 - cy], [mxc - sx - cx, myc - F * .2 - cy], [mxc - cx, myc - sy - cy], [mxc - cx, myc + sy - cy], [mxc + sx - cx, myc + F * .9 - cy], [mxc - sx - cx, myc + F * .9 - cy]]
          : [[0, 0], [0, -dy], [0, dy], [dx, 0], [-dx, 0], [dx, -dy], [-dx, dy], [dx, dy], [-dx, -dy]];
        for (const [ox, oy] of tries) {
          const x = cx + ox, y = cy + oy;
          if (x - len / 2 < clip[0] || x + len / 2 > clip[2] || y - F * .6 < clip[1] || y + F * .6 > clip[3]) continue;
          if (occ.hit(x - len / 2 - F * .15, y - F * .62, x + len / 2 + F * .15, y + F * .62)) continue;
          const sh = {at: (t, off) => [x + t, y + (off || 0)]};
          atlDrawSpine(ctx, sh, {F, t0: -len / 2, t1: len / 2}, fig, st, 0);
          atlMarkSpine(sh, {t0: -len / 2, t1: len / 2}, occ, 1, F);
          placed.push({kind: 'state', text: fig, fig: true, owner: sOwner, F: F / k, deg: 0, point: true});
          break;
        }
      }
    }
  }
  if (o.onlyStates) return placed;

  // 2. the country itself, spaced across its biggest piece (only with the Country name switch on)
  if (popShowCountryName && !o.world) {
    const pieces = atlPieces2(geo, c.L, l => nationKey(l), step).filter(p => p.xs.length >= 20);
    pieces.sort((a, b) => b.count - a.count);
    const p = pieces[0];
    if (p) {
      const room = roomOf(p, c.L, l => nationKey(l) === 1), text = atlCase(nameOf(S.tag, date));
      const st = atlTx('nation');
      // the header already names the country: on the map it is lettered only where there is open land for it at a size worth reading
      const res = atlPlaceName(room, {...common, text: tr => atlTextEm(ctx, text, st.tpl, tr), trs: trs([.34, .2, .08]), Fcap: 52 * k, Fmin: 22 * k, half: .6, bows: [0, .05, -.05, .1, -.1], bowW: .5, trW: .12});
      if (res) {
        st.tr = res.tr;
        atlDrawSpine(ctx, res.line, {F: res.F, t0: -res.L / 2, t1: res.L / 2}, text, st, 0);
        atlMarkSpine(res.line, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, res.F);
        placed.push({kind: 'nation', text, F: res.F / k, deg: res.deg});
      }
    }
  }

  // 3. the neighbours and the nation's subjects, in plainer capitals
  if (mapShowNames) {
    const areaPx = c.w * c.h;
    const pieces = atlPieces2(geo, c.L, l => l > 0 && own[l] >= 0 && own[l] !== S.index ? own[l] : -1, step)
      .filter(p => p.xs.length >= 30 && p.count > areaPx * (o.nameArea || .0035));
    const bestOf = new Map();
    for (const p of pieces) { const b = bestOf.get(p.key); if (!b || p.count > b.count) bestOf.set(p.key, p); }
    for (const p of [...bestOf.values()].sort((a, b) => b.count - a.count)) {
      const tag = MAP.tags[p.key];
      if (!tag) continue;
      const text = atlCase(nameOf(tag, date));
      const sub = S.subj.has(p.key);
      const st = atlTx('neighbour', sub);
      const room = roomOf(p, c.L, l => l > 0 && own[l] === p.key);
      // on a map of the whole world a country's name carries its figure for the layer shown, when there is room for both
      const cfig = o.countryFigs ? o.countryFigs.get(p.key) : null;
      for (const fg of cfig ? [cfig, null] : [null]) {
        const figSt = atlTx('figure');
        const emOf = tr => Math.max(atlTextEm(ctx, text, st.tpl, tr), fg ? atlTextEm(ctx, fg, figSt.tpl, .04) * .86 : 0);
        const res = atlPlaceName(room, {...common, text: emOf, trs: trs([.26, .12, 0]), Fcap: o.nCap || 30 * k, Fmin: o.nMin || 7 * k, half: fg ? 1.08 : .6, lines: fg ? 2 : 1, bows: [0, .04, -.04], bowW: 1});
        if (!res) continue;
        st.tr = res.tr;
        if (fg) {
          const F = res.F, lenN = atlTextEm(ctx, text, st.tpl, st.tr) * F, lenF = atlTextEm(ctx, fg, figSt.tpl, figSt.tr) * F * .86, half = Math.max(lenN, lenF) / 2;
          atlDrawSpine(ctx, res.line, {F, t0: -lenN / 2, t1: lenN / 2}, text, st, -F * .42);
          atlDrawSpine(ctx, res.line, {F: F * .86, t0: -lenF / 2, t1: lenF / 2}, fg, figSt, F * .6);
          atlMarkSpine(res.line, {t0: -half, t1: half}, occ, 2, F);
        } else {
          atlDrawSpine(ctx, res.line, {F: res.F, t0: -res.L / 2, t1: res.L / 2}, text, st, 0);
          atlMarkSpine(res.line, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, res.F);
        }
        placed.push({kind: 'neighbour', text, fig: !!fg, F: res.F / k, deg: res.deg, owner: p.key});
        break;
      }
    }

  }

  // 4. seas, lakes and straits, in blue italics inside their own water (the Seas switch)
  if (popShowSeas) {
    const seaTop = atlSeaFlags();
    const seaKey = l => (l > 0 && l < seaTop.length && seaTop[l]) ? l : -1;
    const sea = atlPieces2(geo, c.raw, seaKey, step).filter(p => p.xs.length >= 16);
    const bestSea = new Map();
    for (const p of sea) { const b = bestSea.get(p.key); if (!b || p.count > b.count) bestSea.set(p.key, p); }
    let seaNamed = 0;
    for (const p of [...bestSea.values()].sort((a, b) => b.count - a.count)) {
      if (seaNamed >= (o.seaMax || 9)) break;
      const name = mapProvinceName(p.key, date);
      if (!name || /^Province\b/.test(name)) continue;
      const st = atlTx('sea');
      const room = roomOf(p, c.raw, l => l === p.key, o.seaWc ? wc * o.seaWc : 0);
      const res = atlPlaceName(room, {...common, text: tr => atlTextEm(ctx, name, st.tpl, tr), trs: trs([.2, .1, 0]), Fcap: o.seaCap || 17 * k, Fmin: 8 * k, half: .62, bows: [0, .06, -.06, .12, -.12], bowW: .6, tiltW: .3});
      if (!res) continue;
      st.tr = res.tr;
      atlDrawSpine(ctx, res.line, {F: res.F, t0: -res.L / 2, t1: res.L / 2}, name, st, 0);
      atlMarkSpine(res.line, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, res.F);
      seaNamed++;
      placed.push({kind: 'sea', text: name, F: res.F / k, deg: res.deg});
    }
  }
  return placed;
}
