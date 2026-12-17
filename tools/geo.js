/* =============== GEOPOLITICS: who is tied to whom, by overlordship and by war =============== */
const geo = {date: null, span: 5, show: 'all', tag: null, kinds: {sub: true, ally: true, enemy: true}, pos: new Map(), sync: null};
const GEO_COL = {sub: '#5B9BE6', ally: '#5CBF7A', enemy: '#E0574F'};
const GEO_SPANS = [[0, 'at this save'], [5, 'in the last 5 years'], [15, 'in the last 15 years'], [-1, 'in the whole campaign so far']];
const GEO_SUBKIND = ['puppet', 'personal union', 'substate'];

function geoInit() {
  geo.date = DATA.lastDate;
  const bar = mkId('geobar');
  s5DateBar(bar, geo, 'geosave', () => geoDraw());
  bar.append(econH('label', {class: 'tb-label', style: 'margin:0 0 0 8px', text: 'Wars'}),
    s5Select(GEO_SPANS, geo.span, v => { geo.span = +v; geoDraw(); }, 'How far back wars count'),
    s5Select([['all', 'Every nation with a tie'], ['gp', 'Great Powers and their ties']], geo.show, v => { geo.show = v; geoDraw(); }, 'Which nations to show'));
  geo.tag = (typeof PLAYER_TAGS !== 'undefined' && PLAYER_TAGS.find(t => (s5Ser(t, 'provinces', geo.date) || 0) > 0)) || null;
  geoDraw();
}
/* who was in a war on each side at a save */
function geoSides(w, date, ever) {
  const k = mkDK(date), side = ps => (ps || []).filter(p => !p.joined || mkDK(p.joined) <= k).filter(p => ever || !p.left || mkDK(p.left) > k).map(p => p.tag);
  let a = side(w.attacker_parties), d = side(w.defender_parties);
  if (!(w.attacker_parties || []).length) a = w.attackers || [];
  if (!(w.defender_parties || []).length) d = w.defenders || [];
  return {a, d};
}
const s5GeoCache = new Map();
function geoEdges(date, span) {
  const ck = date + '|' + span;
  if (s5GeoCache.has(ck)) return s5GeoCache.get(ck);
  const k = mkDK(date), y = s5Yr(date), edges = new Map(), alive = new Set(tagsAt(date));
  const edge = (a, b) => { const key = a < b ? a + '|' + b : b + '|' + a; let e = edges.get(key); if (!e) edges.set(key, e = {a: a < b ? a : b, b: a < b ? b : a, sub: null, ally: 0, enemy: 0, wars: new Set(), subOf: null, lead: false}); return e; };
  // overlord and subject
  mapDecoded();
  const subs = (MAP.subjects || {})[date] || [];
  subs.forEach(([o, s, kind]) => { const a = MAP.tags[o], b = MAP.tags[s]; if (!a || !b) return; const e = edge(a, b); e.sub = kind; e.subOf = a; });
  // wars that were on in the window
  const lo = span === 0 ? k : span < 0 ? 0 : mkDK(DATA.dates.reduce((best, d) => (s5Yr(d) <= y - span ? d : best), DATA.dates[0]));
  (DATA.wars || []).forEach((w, wi) => {
    const start = mkDK(w.start), end = w.end ? mkDK(w.end) : 99999999;
    if (start > k || end < lo) return;
    const sd = geoSides(w, date, span !== 0);
    const A = sd.a, D = sd.d;
    const A2 = A.filter(t => t), D2 = D.filter(t => t);
    const lead = (parties, list) => { const L = new Set((parties || []).filter(p => p.leads).map(p => p.tag)); if (!L.size && list.length) L.add(list[0]); return L; };
    const LA = lead(w.attacker_parties, A2), LD = lead(w.defender_parties, D2);
    for (let i = 0; i < A2.length; i++) {
      for (let j = i + 1; j < A2.length; j++) { const e = edge(A2[i], A2[j]); e.ally++; e.wars.add(wi); if (LA.has(A2[i]) || LA.has(A2[j])) e.lead = true; }
      for (const t of D2) if (t !== A2[i]) { const e = edge(A2[i], t); e.enemy++; e.wars.add(wi); if (LA.has(A2[i]) || LD.has(t)) e.lead = true; }
    }
    for (let i = 0; i < D2.length; i++) for (let j = i + 1; j < D2.length; j++) { const e = edge(D2[i], D2[j]); e.ally++; e.wars.add(wi); if (LD.has(D2[i]) || LD.has(D2[j])) e.lead = true; }
  });
  const list = [...edges.values()].filter(e => alive.has(e.a) && alive.has(e.b));
  const res = {list, lo, k};
  s5GeoCache.set(ck, res);
  return res;
}
/* a simple force layout (Fruchterman and Reingold), warm-started from where the nodes already were */
function geoLayout(nodes, links, warm) {
  const W = 1000, H = 640, N = nodes.length, idx = new Map(nodes.map((n, i) => [n.tag, i]));
  const x = new Float64Array(N), y = new Float64Array(N);
  const hash = s => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 100003; return h / 100003; };
  nodes.forEach((n, i) => {
    const p = geo.pos.get(n.tag);
    if (p) { x[i] = p[0]; y[i] = p[1]; } else { const a = hash(n.tag) * 6.2832, r = 80 + hash(n.tag + 'r') * 200; x[i] = W / 2 + Math.cos(a) * r; y[i] = H / 2 + Math.sin(a) * r * .7; }
  });
  const kk = Math.sqrt(W * H / Math.max(1, N)) * 0.8, iters = warm ? 140 : 320;
  const ed = links.map(l => ({a: idx.get(l.a), b: idx.get(l.b), s: l.sub != null ? 2.4 : l.ally ? 1.1 : 0.35})).filter(e => e.a !== undefined && e.b !== undefined);
  const dx = new Float64Array(N), dy = new Float64Array(N);
  for (let it = 0; it < iters; it++) {
    const t = (warm ? 14 : 60) * (1 - it / iters) + 0.6;
    dx.fill(0); dy.fill(0);
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      let ex = x[i] - x[j], ey = y[i] - y[j], d2 = ex * ex + ey * ey; if (d2 < 0.01) { ex = Math.random() - .5; ey = Math.random() - .5; d2 = 0.5; }
      const d = Math.sqrt(d2), f = kk * kk / d2 * (1 + (nodes[i].r + nodes[j].r) / 20);
      dx[i] += ex * f; dy[i] += ey * f; dx[j] -= ex * f; dy[j] -= ey * f;
    }
    for (const e of ed) {
      const ex = x[e.a] - x[e.b], ey = y[e.a] - y[e.b], d = Math.sqrt(ex * ex + ey * ey) + 0.01, f = d / kk * e.s;
      dx[e.a] -= ex * f; dy[e.a] -= ey * f; dx[e.b] += ex * f; dy[e.b] += ey * f;
    }
    for (let i = 0; i < N; i++) {
      dx[i] -= (x[i] - W / 2) * 0.03; dy[i] -= (y[i] - H / 2) * 0.05;
      const d = Math.sqrt(dx[i] * dx[i] + dy[i] * dy[i]) + 0.0001, m = Math.min(d, t);
      x[i] = s5Clamp(x[i] + dx[i] / d * m, 30, W - 30); y[i] = s5Clamp(y[i] + dy[i] / d * m, 30, H - 30);
    }
  }
  for (let pass = 0; pass < 40; pass++) {            // nudge overlapping circles apart
    let moved = false;
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      const ex = x[i] - x[j], ey = y[i] - y[j], d = Math.hypot(ex, ey) || 0.01, need = nodes[i].r + nodes[j].r + 7;
      if (d < need) { const m = (need - d) / 2 / d; x[i] += ex * m; y[i] += ey * m; x[j] -= ex * m; y[j] -= ey * m; moved = true; }
    }
    for (let i = 0; i < N; i++) { x[i] = s5Clamp(x[i], 34, W - 34); y[i] = s5Clamp(y[i], 34, H - 34); }
    if (!moved) break;
  }
  nodes.forEach((n, i) => { geo.pos.set(n.tag, [x[i], y[i]]); });
}
/* one nation in the middle, its overlord, subjects, enemies and companions in arcs around it */
function geoEgo(sel, nodes, links) {
  const W = 1000, H = 640, cx = W / 2, cy = H / 2, role = new Map();
  links.forEach(e => {
    if (e.a !== sel && e.b !== sel) return;
    const o = e.a === sel ? e.b : e.a, str = e.ally + e.enemy + (e.sub != null ? 6 : 0);
    const r = e.sub != null ? (e.subOf === sel ? 'sub' : 'over') : e.enemy ? 'enemy' : 'ally';
    const cur = role.get(o); if (!cur || (r === 'over' ? 9 : r === 'sub' ? 8 : r === 'enemy' ? 5 : 1) > cur.p) role.set(o, {r, p: r === 'over' ? 9 : r === 'sub' ? 8 : r === 'enemy' ? 5 : 1, str});
  });
  const groups = {over: [], sub: [], enemy: [], ally: []};
  nodes.forEach(n => { if (n.tag === sel) return; const r = role.get(n.tag); (groups[r ? r.r : 'ally']).push(n); });
  Object.values(groups).forEach(g => g.sort((a, b) => ((role.get(b.tag) || {}).str || 0) - ((role.get(a.tag) || {}).str || 0) || b.r - a.r));
  geo.pos.set(sel, [cx, cy]);
  const sector = {over: [-100, -80], sub: [80, 100], enemy: [-72, 72], ally: [108, 252]};
  // a sector wide enough for the group: subjects fall back to the whole lower half when there are many
  const place = (list, a0, a1, r0) => {
    let i = 0, ring = 0;
    while (i < list.length) {
      const R = r0 + ring * 66, span = (a1 - a0) * Math.PI / 180, cap = Math.max(1, Math.min(list.length - i, Math.floor(span * R / 52) + 1));
      for (let k = 0; k < cap; k++, i++) {
        const a = (cap === 1 ? (a0 + a1) / 2 * Math.PI / 180 : a0 * Math.PI / 180 + span * k / (cap - 1));
        geo.pos.set(list[i].tag, [cx + Math.cos(a) * R * 1.35, cy + Math.sin(a) * R * 0.92]);
      }
      ring++;
    }
  };
  if (groups.sub.length > 12) { sector.sub = [20, 160]; sector.enemy = [-70, 18]; sector.ally = [162, 250]; }
  place(groups.over, ...sector.over, 175); place(groups.sub, ...sector.sub, 150); place(groups.enemy, ...sector.enemy, 175); place(groups.ally, ...sector.ally, 175);
  return role;
}

function geoDraw() {
  const body = mkId('geobody'); body.replaceChildren();
  mkId('geowho').textContent = geo.date;
  if (geo.sync) geo.sync();
  const date = geo.date;
  if (!DATA.facts[date]) { body.append(s5Note('No data for this save.')); return; }
  const ge = geoEdges(date, geo.span), rows = s5Rows(date), gp = new Set(ctGP(date));
  const kinds = geo.kinds;
  const wanted = e => (e.sub != null && kinds.sub) || (e.ally && kinds.ally) || (e.enemy && kinds.enemy);
  const usable = ge.list.filter(wanted);
  const popOf = t => (rows.byTag.get(t) || {pop: 0}).pop;
  const sel0 = geo.tag, ego = !!sel0 && usable.some(e => e.a === sel0 || e.b === sel0);
  // whole map: overlord ties and the ties that run through a war's leaders; one nation: all of its own ties
  const draw = ego ? usable : usable.filter(e => e.sub != null || e.lead);
  const degree = new Map();
  draw.forEach(e => { degree.set(e.a, (degree.get(e.a) || 0) + 1); degree.set(e.b, (degree.get(e.b) || 0) + 1); });
  let tags = [...degree.keys()], total;
  if (ego) {
    const mine = usable.filter(e => e.a === sel0 || e.b === sel0), str = e => e.ally + e.enemy + (e.sub != null ? 6 : 0);
    const nb = mine.map(e => ({t: e.a === sel0 ? e.b : e.a, s: str(e)})).sort((a, b) => b.s - a.s || popOf(b.t) - popOf(a.t));
    total = nb.length + 1;
    tags = [sel0, ...nb.slice(0, 60).map(x => x.t)];
  } else {
    if (geo.show === 'gp') {
      const near = new Set(gp); draw.forEach(e => { if (gp.has(e.a)) near.add(e.b); if (gp.has(e.b)) near.add(e.a); });
      tags = tags.filter(t => near.has(t));
    }
    total = tags.length;
    if (tags.length > 70) tags = [...tags].sort((a, b) => (gp.has(b) - gp.has(a)) || (degree.get(b) * Math.sqrt(popOf(b) + 1) - degree.get(a) * Math.sqrt(popOf(a) + 1))).slice(0, 70);
  }
  const tagSet = new Set(tags), links = draw.filter(e => tagSet.has(e.a) && tagSet.has(e.b) && (!ego || e.a === sel0 || e.b === sel0 || e.sub != null));
  const nodes = tags.map(t => ({tag: t, r: s5Clamp(5 + Math.sqrt(popOf(t) / 1e6) * 1.7, 5, 24), deg: degree.get(t) || 0, gp: gp.has(t)}));
  // the bar's nation picker and legend toggles
  const spanTxt = (GEO_SPANS.find(s => s[0] === geo.span) || [0, ''])[1];
  const alive = rows.rows.filter(r => r.pop > 0).map(r => r.tag).sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  const tools = econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Look at'}),
    s5Select([['', 'Nobody selected'], ...alive.map(t => [t, nameOf(t, date)])], geo.tag || '', v => { geo.tag = v || null; geoDraw(); }, 'Nation'));
  [['sub', 'Overlord and subject'], ['ally', 'Fought on the same side'], ['enemy', 'Fought against each other']].forEach(([k, l]) => {
    const b = econH('button', {type: 'button', class: 'geo-key', 'aria-pressed': !!kinds[k]}, econH('i'), l);
    b.firstChild.style.background = GEO_COL[k]; b.onclick = () => { kinds[k] = !kinds[k]; geoDraw(); }; tools.append(b);
  });
  body.append(tools);
  body.append(s5Tiles([
    ['Nations tied together', String(total), total > nodes.length ? 'showing the ' + nodes.length + (ego ? ' it is tied to most' : ' that matter most') : 'wars ' + spanTxt],
    ['Overlord and subject', String(ge.list.filter(e => e.sub != null).length), 'at this save'],
    ['Wars counted', String(new Set(ge.list.flatMap(e => [...e.wars])).size), spanTxt],
    ['Most tied nation', (() => { const t = [...degree.entries()].sort((a, b) => b[1] - a[1])[0]; return t ? nameOf(t[0], date) : '—'; })(), (() => { const t = [...degree.entries()].sort((a, b) => b[1] - a[1])[0]; return t ? t[1] + ' ties' : ''; })()]]));
  if (!nodes.length) { body.append(s5Note('No ties to draw with these settings. Try a longer span of wars, or turn the lines back on.')); geoMissing(body); return; }
  const wrap = econH('div', {class: 'geo-grid'}), side = econH('div', {class: 'geo-side'});
  const svg = el('svg', {viewBox: '0 0 1000 640', class: 'geo-svg ct-svg', role: 'img', 'aria-label': 'Network of nations'});
  wrap.append(econH('figure', {class: 'geo-fig'}, svg), side);
  body.append(wrap);
  if (ego) geoEgo(sel0, nodes, links);
  else geoLayout(nodes, links, nodes.filter(n => geo.pos.has(n.tag)).length >= nodes.length * 0.8);
  const P = t => geo.pos.get(t), sel = ego ? sel0 : null, nbr = new Set();
  if (sel) links.forEach(e => { if (e.a === sel) nbr.add(e.b); if (e.b === sel) nbr.add(e.a); });
  const lineEls = [];
  const draw1 = (e, kind, off) => {
    const a = P(e.a), b = P(e.b); if (!a || !b) return;
    const w = kind === 'sub' ? 2.6 : 1 + Math.min(3, Math.log2((kind === 'ally' ? e.ally : e.enemy) + 1) * 1.1);
    const hot = sel && (e.a === sel || e.b === sel);
    const path = el('path', {fill: 'none', stroke: GEO_COL[kind], 'stroke-width': hot ? w + 1.2 : w, opacity: sel ? (hot ? .9 : .14) : .5, class: 'geo-edge'});
    if (kind === 'enemy') path.setAttribute('stroke-dasharray', '1 0');
    const tt = el('title'); tt.textContent = nameOf(e.a, date) + ' – ' + nameOf(e.b, date) + ': ' + (kind === 'sub' ? (e.subOf === e.a ? nameOf(e.a, date) + ' is overlord (' + GEO_SUBKIND[e.sub] + ')' : nameOf(e.b, date) + ' is overlord (' + GEO_SUBKIND[e.sub] + ')') : kind === 'ally' ? e.ally + (e.ally === 1 ? ' war' : ' wars') + ' on the same side' : e.enemy + (e.enemy === 1 ? ' war' : ' wars') + ' against each other');
    path.append(tt); svg.append(path);
    lineEls.push({e, path, off});
  };
  links.forEach(e => { let off = 0; if (e.sub != null && kinds.sub) draw1(e, 'sub', off); if (e.ally && kinds.ally) draw1(e, 'ally', off += 14); if (e.enemy && kinds.enemy) draw1(e, 'enemy', off += 14); });
  const setPaths = () => lineEls.forEach(({e, path, off}) => {
    const a = P(e.a), b = P(e.b), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
    path.setAttribute('d', off ? `M${a[0]} ${a[1]} Q${mx - dy / d * off} ${my + dx / d * off} ${b[0]} ${b[1]}` : `M${a[0]} ${a[1]} L${b[0]} ${b[1]}`);
  });
  setPaths();
  const nodeEls = [], labelled = new Set([...nodes].sort((a, b) => ((b.gp ? 1e4 : 0) + b.deg * b.r) - ((a.gp ? 1e4 : 0) + a.deg * a.r)).slice(0, 24).map(n => n.tag));
  nodes.sort((a, b) => b.r - a.r).forEach(n => {
    const g = el('g', {class: 'geo-node', tabindex: 0, role: 'button', 'aria-label': nameOf(n.tag, date)});
    g.setAttribute('opacity', 1);
    const c = el('circle', {r: n.r, fill: colourFor(n.tag), stroke: n.tag === sel ? '#fff' : n.gp ? '#E7C464' : 'rgba(255,255,255,.55)', 'stroke-width': n.tag === sel ? 3 : n.gp ? 2.4 : 1.2});
    const tt = el('title'); tt.textContent = nameOf(n.tag, date) + ' · ' + n.deg + ' ties' + (n.gp ? ' · Great Power' : ''); c.append(tt); g.append(c);
    const showName = n.tag === sel || (sel ? (nbr.has(n.tag) && (n.r > 8 || nodes.length < 25)) : labelled.has(n.tag));
    if (showName) {
      const t = el('text', {x: 0, y: n.r + 12, 'text-anchor': 'middle', 'font-size': 11.5, class: 'geo-label'}); t.textContent = nameOf(n.tag, date); g.append(t);
    }
    svg.append(g); nodeEls.push({n, g});
    const place = () => g.setAttribute('transform', `translate(${P(n.tag)[0]} ${P(n.tag)[1]})`); place();
    let drag = null;
    g.addEventListener('pointerdown', ev => { drag = {x: ev.clientX, y: ev.clientY, moved: false}; g.setPointerCapture(ev.pointerId); });
    g.addEventListener('pointermove', ev => {
      if (!drag) return;
      const r = svg.getBoundingClientRect(), sx = 1000 / r.width, sy = 640 / r.height;
      if (Math.abs(ev.clientX - drag.x) + Math.abs(ev.clientY - drag.y) > 4) drag.moved = true;
      if (drag.moved) { geo.pos.set(n.tag, [s5Clamp((ev.clientX - r.left) * sx, 20, 980), s5Clamp((ev.clientY - r.top) * sy, 20, 620)]); place(); setPaths(); }
    });
    g.addEventListener('pointerup', () => { if (drag && !drag.moved) { geo.tag = geo.tag === n.tag ? null : n.tag; geoDraw(); } drag = null; });
    g.addEventListener('keydown', ev => { if (ev.key === 'Enter') { geo.tag = geo.tag === n.tag ? null : n.tag; geoDraw(); } });
  });
  geoSide(side, ge, date, rows);
  geoMissing(body);
}
function geoMissing(body) {
  body.append(s5Missing('Alliances, guarantees, spheres of influence and rivalries are not in the report yet.', 'The save’s diplomacy block lists every alliance, guarantee, military access, sphere and vassal relation, and each country block lists its rivals and opinions of others. The scanner does not read them, so the graph uses what the report holds: who is overlord of whom, and who fought on which side. “Fought on the same side” is the nearest thing to an alliance and “fought against each other” the nearest to a rivalry. Once the scanner reads the diplomacy block the green, red and blue lines can be the real ones.'));
}
function geoSide(side, ge, date, rows) {
  side.replaceChildren();
  const nm = t => nameOf(t, date), btn = t => { const b = s5Nation(t, date); b.onclick = e => { e.stopPropagation(); geo.tag = t; geoDraw(); window.scrollTo(0, 0); }; return b; };
  const sel = geo.tag;
  if (!sel) {
    side.append(econH('h3', {class: 's5-h3', style: 'margin-top:0', text: 'Click a nation'}), s5Note('Selecting a nation shows its whole network: overlord, subjects, who it has fought beside and against. Drag a nation to move it.'));
    const top = (key, n) => ge.list.filter(e => e[key] > 0).sort((a, b) => b[key] - a[key] || (b.wars.size - a.wars.size)).slice(0, n);
    const ul = (items, fmt, sep) => econH('ul', {class: 'geo-list geo-pairs'}, ...items.map(e => econH('li', null, btn(e.a), econH('span', {class: 'ct-dim', text: ' ' + sep + ' '}), btn(e.b), econH('span', {class: 'ct-dim', text: ' · ' + fmt(e)}))));
    side.append(econH('h3', {class: 's5-h3', text: 'Most often against each other'}), ul(top('enemy', 8), e => e.enemy + (e.enemy === 1 ? ' war' : ' wars'), 'vs'));
    side.append(econH('h3', {class: 's5-h3', text: 'Most often on the same side'}), ul(top('ally', 8), e => e.ally + (e.ally === 1 ? ' war' : ' wars'), '+'));
    return;
  }
  const mine = ge.list.filter(e => e.a === sel || e.b === sel), other = e => e.a === sel ? e.b : e.a;
  const over = mine.find(e => e.sub != null && e.subOf !== sel), subs = mine.filter(e => e.sub != null && e.subOf === sel);
  const foes = mine.filter(e => e.enemy).sort((a, b) => b.enemy - a.enemy), friends = mine.filter(e => e.ally).sort((a, b) => b.ally - a.ally);
  const row = rows.byTag.get(sel);
  const flag = nationFlag(sel); flag.classList.add('ct-flag');
  side.append(econH('div', {class: 'geo-selhead'}, flag, econH('div', null, econH('h3', {class: 's5-h3', style: 'margin:0', text: nm(sel)}),
    econH('p', {class: 'note', style: 'margin:2px 0 0', text: row ? s5Big(row.pop) + ' people · ' + mine.length + ' ties' : mine.length + ' ties'}))));
  const sect = (title, items) => { if (!items.length) return; side.append(econH('h4', {class: 'geo-h4', text: title}), econH('ul', {class: 'geo-list'}, ...items)); };
  if (over) sect('Overlord', [econH('li', null, btn(other(over)), econH('span', {class: 'ct-dim', text: ' ' + GEO_SUBKIND[over.sub]}))]);
  sect('Subjects (' + subs.length + ')', subs.map(e => econH('li', null, btn(other(e)), econH('span', {class: 'ct-dim', text: ' ' + GEO_SUBKIND[e.sub]}))));
  const wnames = e => [...e.wars].slice(0, 2).map(i => DATA.wars[i].name).join('; ');
  sect('Fought against (' + foes.length + ')', foes.slice(0, 14).map(e => econH('li', null, btn(other(e)), econH('span', {class: 'ct-dim', text: ' ' + e.enemy + (e.enemy === 1 ? ' war' : ' wars') + (e.wars.size ? ' · ' + wnames(e) : '')}))));
  sect('Fought beside (' + friends.length + ')', friends.slice(0, 14).map(e => econH('li', null, btn(other(e)), econH('span', {class: 'ct-dim', text: ' ' + e.ally + (e.ally === 1 ? ' war' : ' wars')}))));
  if (!mine.length) side.append(s5Note('No ties for this nation with the current settings.'));
  side.append(econH('div', {class: 'ct-actions'}, econH('button', {type: 'button', text: 'Country page →', onclick: () => openCountry(sel, date)})));
}
