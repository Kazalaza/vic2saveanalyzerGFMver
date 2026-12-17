/* =============== INDUSTRY: economic analysis beyond the Economy tab =============== */
const ind = {date: null, view: 'power', metric: 'ipower', win: 10, tag: null, nat: '', find: '', sorts: {}, type: '', good: '', state: null};
const IND_VIEWS = [
  ['power', 'Power', 'Industrial power broken into its parts, nation by nation'],
  ['revolution', 'Industrialisation', 'Who is really industrialising: growth, not size'],
  ['states', 'Factories by state', 'Every state with factories, with its levels and output'],
  ['concentration', 'Concentration', 'How much of a nation’s industry sits in its biggest states'],
  ['rgo', 'Resources', 'Output by province, and what the world digs and grows'],
  ['diversity', 'Diversification', 'How dependent a nation is on a few goods'],
  ['infra', 'Infrastructure', 'Railroads and the most developed regions'],
  ['work', 'Workforce', 'What a nation’s people do for a living']];
const IND_PARTS = [
  {label: 'Factory levels', colour: '#E7C464'}, {label: 'Factory output', colour: '#D98C5F'},
  {label: 'Craftsmen and clerks', colour: '#6FB7A8'}, {label: 'Railroad levels', colour: '#7A9CD6'}];
const indBody = () => mkId('indbody');
const indSort = (k, dflt) => ind.sorts[k] || (ind.sorts[k] = dflt ? {...dflt} : {});
const indLit = v => v == null ? null : (v <= 1.0001 ? v * 100 : v);

function indInit() {
  ind.date = DATA.lastDate;
  const bar = mkId('indbar');
  s5DateBar(bar, ind, 'indsave', () => indDraw());
  bar.append(s5Segs(IND_VIEWS, ind.view, v => { ind.view = v; ind.find = ''; ind.state = null; indDraw(); }, 'Industry views'));
  const top = [...s5Rows(ind.date).rows].sort((a, b) => b.fl - a.fl)[0];
  ind.tag = (typeof PLAYER_TAGS !== 'undefined' && PLAYER_TAGS.find(t => (s5Ser(t, 'provinces', ind.date) || 0) > 0)) || (top && top.tag);
  indDraw();
}
function indDraw() {
  const body = indBody(); body.replaceChildren();
  mkId('indwho').textContent = (IND_VIEWS.find(v => v[0] === ind.view) || [])[1] + ' · ' + ind.date;
  if (ind.sync) ind.sync();
  if (!(DATA.facts[ind.date])) { body.append(s5Note('No data for this save.')); return; }
  ({power: indPower, revolution: indRevolution, states: indStates, concentration: indConcentration, rgo: indRgo,
    diversity: indDiversity, infra: indInfra, work: indWork})[ind.view](body);
}
const indOpen = r => openCountry(r.tag, ind.date);
const indPlaceList = (rows, key) => econPlaces(rows, key);

/* ---------------- Power ---------------- */
const IND_METRICS = [
  ['ipower', 'Industrial power (share of world industry)', v => v.toFixed(2) + '%'],
  ['fl', 'Factory levels', s5Int], ['fc', 'Factories', s5Int], ['fout', 'Factory output', econNum],
  ['indShare', 'Industry as a share of the nation’s output', v => v.toFixed(1) + '%'],
  ['avgLevel', 'Average factory level', v => v.toFixed(2)], ['flPerM', 'Factory levels per million people', v => v.toFixed(2)],
  ['workers', 'Craftsmen and clerks', s5Int], ['workShare', 'Craftsmen and clerks as a share of the people', v => v.toFixed(2) + '%'],
  ['rail', 'Railroad levels', s5Int], ['railPer', 'Railroad levels per province', v => v.toFixed(2)],
  ['output', 'Output (game units)', econNum], ['gdp', 'GDP (estimated, 1990 $)', econMoney], ['gdppc', 'GDP per capita (estimated, 1990 $)', econMoneyPc]];
const IND_PERHEAD = new Set(['flPerM', 'workShare', 'railPer', 'gdppc', 'indShare', 'avgLevel']);
function indPower(body) {
  const date = ind.date, {rows, world} = s5Rows(date);
  const m = IND_METRICS.find(x => x[0] === ind.metric) || IND_METRICS[0];
  const top = rows[0], top3 = rows.slice(0, 3).reduce((s, r) => s + r.ipower, 0);
  body.append(s5Tiles([
    ['Factory levels in the world', s5Int(world.fl), s5Int(world.fc) + ' factories'],
    ['Industry in the world’s output', world.output > 0 ? s5Pct(world.fout / world.output * 100) : '—', 'factories against farms, mines and artisans'],
    ['Leading industrial power', top ? nameOf(top.tag, date) : '—', top ? top.ipower.toFixed(1) + '% of world industry' : ''],
    ['The top three hold', s5Pct(top3), rows.slice(0, 3).map(r => nameOf(r.tag, date)).join(', ')],
    ['Nations with factories', s5Int(rows.filter(r => r.fl > 0).length), 'of ' + rows.length + ' holding land']]));
  const tools = econH('div', {class: 'controls ledger-toolbar'},
    econH('label', {class: 'tb-label', style: 'margin:0', text: 'Chart'}),
    s5Select(IND_METRICS.map(x => [x[0], x[1]]), ind.metric, v => { ind.metric = v; indDraw(); }, 'Figure charted'),
    s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find));
  body.append(tools);
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': m[1]});
  const fig = econH('figure', null, svg);
  body.append(fig);
  let list = rows.filter(r => r[m[0]] != null && (!IND_PERHEAD.has(m[0]) || r.pop >= S5_MIN_POP) && (m[0] === 'ipower' || r[m[0]] > 0));
  list = [...list].sort((a, b) => b[m[0]] - a[m[0]]).slice(0, 25);
  if (m[0] === 'ipower') {
    s5Stack(svg, list.map(r => ({label: r.name, tag: r.tag, date, key: r.tag, total: r.ipower,
      parts: [r.sFl, r.sFout, r.sWork, r.sRail].map(v => v * 25)})), IND_PARTS, v => v.toFixed(2) + '%', r => indOpen({tag: r.key}));
    fig.append(s5Legend(IND_PARTS));
    body.append(s5Note('Industrial power is this report’s own measure, not a number from the game: the average of a nation’s share of the world’s factory levels, factory output, craftsmen and clerks, and railroad levels. Each coloured block is one quarter of the score, so you can see why a nation ranks where it does.'));
  } else {
    s5Bars(svg, list.map(r => ({label: r.name, tag: r.tag, date, value: r[m[0]]})), m[2], r => indOpen(r));
    if (IND_PERHEAD.has(m[0])) body.append(s5Note('Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out of per-head and average charts; the table keeps them.'));
  }
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('power', {key: 'ipower', dir: -1});
  const cols = [
    {key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)},
    {key: 'ipower', label: 'Industrial power', num: true, fmt: v => v.toFixed(2) + '%', title: 'Average of the four world shares to its right'},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'fc', label: 'Factories', num: true, fmt: s5Int},
    {key: 'avgLevel', label: 'Avg level', num: true, fmt: v => v.toFixed(2), title: 'Factory levels per factory'},
    {key: 'fout', label: 'Factory output', num: true, fmt: econNum},
    {key: 'indShare', label: 'Industry share of output', num: true, fmt: v => v.toFixed(1) + '%'},
    {key: 'workers', label: 'Craftsmen + clerks', num: true, fmt: s5Int},
    {key: 'rail', label: 'Railroad levels', num: true, fmt: s5Int},
    {key: 'railPer', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(indLit(v), 0)},
    {key: 'gdppc', label: 'GDP per head', num: true, fmt: econMoneyPc}];
  function drawTable() {
    const f = ind.find, list2 = f ? rows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, list2, st, indOpen, drawTable, 400);
  }
  drawTable();
}

/* ---------------- Industrialisation tracker ---------------- */
const IND_REV_PARTS = [
  {label: 'Factory growth', colour: '#E7C464'}, {label: 'Industrial workforce', colour: '#6FB7A8'},
  {label: 'Literacy', colour: '#9C7FD0'}, {label: 'Railroad growth', colour: '#7A9CD6'}];
const s5RevCache = new Map();
/* Each nation's gain over `win` years (0 = since the first save) in four things, each turned into a place among
   its peers (0 to 100); the index is their average. */
function s5Revolution(date, win) {
  const ck = date + '|' + win;
  if (s5RevCache.has(ck)) return s5RevCache.get(ck);
  const base = s5Before(date, win);
  let out = null;
  if (base !== date) {
    const now = s5Rows(date), then = s5Rows(base), list = [], moved = [];
    for (const r of now.rows) {
      const b = then.byTag.get(r.tag);
      if (!b || r.pop < S5_MIN_POP || b.pop < S5_MIN_POP * 0.4 || r.lit == null || b.lit == null) continue;
      const grew = r.provinces / Math.max(1, b.provinces);
      if (grew > 1.6 || grew < 0.6) { moved.push({tag: r.tag, name: r.name, was: b.provinces, now: r.provinces}); continue; }
      list.push({tag: r.tag, name: r.name, r, b,
        dFl: r.fl - b.fl, dFlM: (r.fl - b.fl) / (r.pop / 1e6),
        dWork: (r.workShare || 0) - (b.workShare || 0), dLit: indLit(r.lit) - indLit(b.lit),
        dRail: (r.rail - b.rail) / Math.max(1, r.provinces)});
    }
    const place = key => {
      const v = list.map(x => x[key]).sort((a, b) => a - b);
      list.forEach(x => {
        let lo = 0, hi = 0; for (const y of v) { if (y < x[key]) lo++; else if (y === x[key]) hi++; }
        x['p_' + key] = (lo + Math.max(0, hi - 1) / 2) / Math.max(1, v.length - 1) * 100;
      });
    };
    ['dFlM', 'dWork', 'dLit', 'dRail'].forEach(place);
    list.forEach(x => { x.idx = (x.p_dFlM + x.p_dWork + x.p_dLit + x.p_dRail) / 4; });
    list.sort((a, b) => b.idx - a.idx);
    out = {base, list, moved, byTag: new Map(list.map(x => [x.tag, x]))};
  }
  s5RevCache.set(ck, out);
  return out;
}
function indRevolution(body) {
  const date = ind.date, rev = s5Revolution(date, ind.win);
  const winOpts = [[5, 'the last 5 years'], [10, 'the last 10 years'], [20, 'the last 20 years'], [0, 'the whole campaign']];
  body.append(econH('div', {class: 'controls ledger-toolbar'},
    econH('label', {class: 'tb-label', style: 'margin:0', text: 'Measured over'}),
    s5Select(winOpts, ind.win, v => { ind.win = +v; indDraw(); }, 'Window'),
    s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find)));
  if (!rev) { body.append(s5Note('This is the first save: there is nothing earlier to measure growth against. Pick a later save.')); return; }
  const list = rev.list;
  const top = list[0];
  body.append(s5Tiles([
    ['Leading industrialiser', top ? nameOf(top.tag, date) : '—', top ? 'index ' + top.idx.toFixed(0) + ' of 100' : ''],
    ['Compared with', rev.base, s5Dec(s5Yr(date) - s5Yr(rev.base), 1) + ' years earlier'],
    ['Most factory levels added', (() => { const x = [...list].sort((a, b) => b.dFl - a.dFl)[0]; return x ? nameOf(x.tag, date) : '—'; })(),
      (() => { const x = [...list].sort((a, b) => b.dFl - a.dFl)[0]; return x ? '+' + s5Int(x.dFl) + ' levels' : ''; })()],
    ['Biggest literacy gain', (() => { const x = [...list].sort((a, b) => b.dLit - a.dLit)[0]; return x ? nameOf(x.tag, date) : '—'; })(),
      (() => { const x = [...list].sort((a, b) => b.dLit - a.dLit)[0]; return x ? s5Signed(x.dLit, 1) + ' points' : ''; })()],
    ['Nations ranked', String(list.length), 'with at least ' + (S5_MIN_POP / 1000) + ',000 people']]));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Industrialisation index'});
  const fig = econH('figure', null, svg, s5Legend(IND_REV_PARTS));
  body.append(fig);
  s5Stack(svg, list.slice(0, 20).map(x => ({label: x.name, tag: x.tag, date, key: x.tag, total: x.idx,
    parts: [x.p_dFlM, x.p_dWork, x.p_dLit, x.p_dRail].map(v => v / 4)})), IND_REV_PARTS, v => v.toFixed(0), r => indOpen({tag: r.key}));
  if (rev.moved.length) body.append(s5Note('Not ranked, because their borders changed too much to compare: ' + rev.moved.sort((a, b) => b.now - a.now).slice(0, 12).map(m => m.name + ' (' + m.was + ' → ' + m.now + ' provinces)').join(', ') + (rev.moved.length > 12 ? ' and ' + (rev.moved.length - 12) + ' more' : '') + '.'));
  body.append(s5Note('The index is this report’s own measure. For each nation it takes four gains since the earlier save: factory levels added per million people, the rise in the craftsmen-and-clerks share of the people, literacy points gained, and railroad levels added per province. Each gain is turned into the nation’s place among its peers (0 to 100) and the four are averaged, so a small state that doubles its factories can outrank a giant that adds a few. Nations whose number of provinces changed by more than half are left out, since a union or a conquest would otherwise read as growth.'));
  // the leaders' index through the campaign
  const lead = list.slice(0, 8).map(x => x.tag);
  const series = lead.map(tag => ({name: nameOf(tag, date), colour: colourFor(tag), pts: []}));
  DATA.dates.forEach(d => {
    const rv = s5Revolution(d, ind.win); if (!rv) return;
    lead.forEach((tag, k) => { const x = rv.byTag.get(tag); if (x) series[k].pts.push({x: s5Yr(d), y: x.idx, d}); });
  });
  body.append(econH('h3', {class: 's5-h3', text: 'How the leaders’ index moved'}));
  body.append(s5Lines(series.filter(s => s.pts.length > 1), {min: 0, max: 100, fmt: v => String(Math.round(v)), mark: s5Yr(date),
    label: 'Industrialisation index of the leaders', onPoint: (s, p) => { ind.date = p.d; indDraw(); }}));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('rev', {key: 'idx', dir: -1});
  const cols = [
    {key: 'name', label: 'Nation', cell: x => s5Nation(x.tag, date)},
    {key: 'idx', label: 'Index', num: true, fmt: v => v.toFixed(0)},
    {key: 'dFl', label: 'Factory levels', num: true, cell: x => econH('span', {text: s5Int(x.r.fl) + ' (' + s5Signed(x.dFl, 0) + ')'}), title: 'Now, with the change'},
    {key: 'dFlM', label: 'Added per million', num: true, fmt: v => s5Signed(v, 2)},
    {key: 'dWork', label: 'Workforce share', num: true, cell: x => econH('span', {text: s5Pct(x.r.workShare, 2) + ' (' + s5Signed(x.dWork, 2) + ')'}), title: 'Craftsmen and clerks as a share of the people, with the change in points'},
    {key: 'dLit', label: 'Literacy', num: true, cell: x => econH('span', {text: s5Pct(indLit(x.r.lit), 0) + ' (' + s5Signed(x.dLit, 1) + ')'})},
    {key: 'dRail', label: 'Rail per province', num: true, cell: x => econH('span', {text: s5Dec(x.r.railPer, 2) + ' (' + s5Signed(x.dRail, 2) + ')'}), title: 'Railroad levels per province, with the change'}];
  function drawTable() {
    const f = ind.find, l2 = f ? list.filter(x => x.name.toLowerCase().includes(f) || x.tag.toLowerCase() === f) : list;
    s5Table(th, cols, l2, st, x => indOpen(x), drawTable, 300);
  }
  drawTable();
}

/* ---------------- Factories by state ---------------- */
function indNatFilter(rowsOfStates, label) {
  const date = ind.date, owners = [...new Set(rowsOfStates.map(g => g.owner))].sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  return s5Select([['', 'All nations'], ...owners.map(t => [t, nameOf(t, date)])], ind.nat, v => { ind.nat = v; indDraw(); }, label || 'Nation');
}
function indNeedMap(body) {
  const sx = s5States(ind.date);
  if (!sx.haveLayers) { body.append(s5Missing('No province data in this report.', 'This view reads the map data the scanner stores with each save. Build the report with the mod folder (so the map is included) and it appears.')); return null; }
  return sx;
}
function indStates(body) {
  const date = ind.date, sx = indNeedMap(body); if (!sx) return;
  const plants = indPlantsAt(date);
  if (plants && plants.length) return indStatesFull(body, sx, plants);
  const all = sx.states.filter(g => g.fl > 0), natTotal = new Map();
  all.forEach(g => natTotal.set(g.owner, (natTotal.get(g.owner) || 0) + g.fl));
  const rowsAll = all.map(g => ({g, key: g.key, name: g.name, owner: g.owner, nation: nameOf(g.owner, date), fl: g.fl, share: natTotal.get(g.owner) ? g.fl / natTotal.get(g.owner) * 100 : 0,
    fout: g.fout, pop: g.pop, lit: indLit(g.lit), rail: g.railPer, made: g.made, perK: g.perK, n: g.n, tag: g.owner}));
  const total = all.reduce((s, g) => s + g.fl, 0), big = [...rowsAll].sort((a, b) => b.fl - a.fl)[0];
  body.append(s5Tiles([
    ['States with factories', s5Int(all.length), 'of ' + sx.states.length + ' states'],
    ['Factory levels in them', s5Int(total), 'world total in the facts: ' + s5Int(s5Rows(date).world.fl)],
    ['Biggest industrial state', big ? big.name : '—', big ? big.nation + ' · ' + s5Int(big.fl) + ' levels' : ''],
    ['Average per state', all.length ? (total / all.length).toFixed(1) : '—', 'levels in a state that has any']]));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}), indNatFilter(all),
    s5Find(v => { ind.find = v; drawTable(); }, 'filter by state or nation', ind.find)));
  body.append(s5Missing('Single factories are not in this report.', 'This report was built by a scanner version that did not store the factories inside each state (which type, which level, how many workers), so the state is the finest grain here. Rebuild the report with the current scanner and every factory appears, with a filter by type.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('states', {key: 'fl', dir: -1});
  const cols = [
    {key: 'name', label: 'State', cell: r => econH('span', {text: r.name || '—'})},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int},
    {key: 'share', label: 'Of the nation’s', num: true, fmt: v => v.toFixed(1) + '%', title: 'Share of the nation’s factory levels'},
    {key: 'fout', label: 'Factory output', num: true, fmt: econNum},
    {key: 'pop', label: 'People', num: true, fmt: s5Int},
    {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'rail', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'made', label: 'Farm, mine and artisan output', num: true, fmt: econNum}];
  function drawTable() {
    const f = ind.find;
    let l = rowsAll.filter(r => !ind.nat || r.owner === ind.nat);
    if (f) l = l.filter(r => r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f));
    s5Table(th, cols, l, st, r => openCountry(r.owner, date), drawTable, 300);
  }
  drawTable();
}

/* ---------------- Concentration ---------------- */
function indConc(states) {
  const list = states.filter(g => g.fl > 0).sort((a, b) => b.fl - a.fl), tot = list.reduce((s, g) => s + g.fl, 0);
  const totOut = list.reduce((s, g) => s + g.fout, 0);
  let cum = 0, half = 0;
  list.forEach((g, i) => { cum += g.fl; g.cum = tot ? cum / tot * 100 : 0; if (!half && tot && cum >= tot / 2) half = i + 1; });
  const top = k => list.slice(0, k).reduce((s, g) => s + g.fl, 0) / (tot || 1) * 100;
  const hhi = list.reduce((s, g) => s + Math.pow(g.fl / (tot || 1), 2), 0);
  const outTop = k => [...list].sort((a, b) => b.fout - a.fout).slice(0, k).reduce((s, g) => s + g.fout, 0) / (totOut || 1) * 100;
  return {list, tot, half, top1: top(1), top2: top(2), top3: top(3), hhi, eff: hhi > 0 ? 1 / hhi : 0, outTop3: outTop(3), n: list.length};
}
function indConcSentence(tag, c, date, nStates) {
  if (!c.tot) return nameOf(tag, date) + ' has no factories in this save.';
  const k = c.top2 >= 50 ? 2 : 3;
  const names = c.list.slice(0, k).map(g => g.name || 'a state');
  const share = k === 2 ? c.top2 : c.top3;
  return `${share.toFixed(0)}% of ${nameOf(tag, date)}’s factory levels are in ${k === 2 ? 'just two' : 'three'} of its ${nStates} states: ${s5Join(names)}.`
    + (c.half === 1 ? ` One state alone holds more than half.` : ` Half of the industry sits in ${c.half === 2 ? 'two' : String(c.half)} states.`);
}
function indConcentration(body) {
  const date = ind.date, sx = indNeedMap(body); if (!sx) return;
  if (!sx.haveExtra) { body.append(s5Missing('No factory data per state in this save.', 'The report has no railroad / factory layer for this save.')); return; }
  const byNat = new Map();
  sx.states.forEach(g => { let a = byNat.get(g.owner); if (!a) byNat.set(g.owner, a = []); a.push(g); });
  const ranks = [];
  for (const [tag, sts] of byNat) { const c = indConc(sts); if (c.tot >= 5 && c.n >= 2) ranks.push({tag, nation: nameOf(tag, date), c, states: sts.length, tot: c.tot, top1: c.top1, top3: c.top3, eff: c.eff, outTop3: c.outTop3, lead: c.list.slice(0, 3).map(g => g.name).join(', ')}); }
  if (!ind.tag || !byNat.has(ind.tag)) ind.tag = (ranks.sort((a, b) => b.tot - a.tot)[0] || {}).tag;
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, ind.tag, v => { ind.tag = v; indDraw(); })));
  const sts = byNat.get(ind.tag) || [], c = indConc(sts);
  body.append(econH('p', {class: 's5-lead', text: indConcSentence(ind.tag, c, date, sts.length)}));
  body.append(s5Tiles([
    ['Biggest state', c.list[0] ? c.list[0].name : '—', c.list[0] ? c.top1.toFixed(0) + '% of the levels' : ''],
    ['Top three states', c.tot ? c.top3.toFixed(0) + '%' : '—', 'of factory levels'],
    ['Equivalent number of states', c.tot ? c.eff.toFixed(1) : '—', 'if industry were spread evenly'],
    ['Industrial states', String(c.n), 'of ' + sts.length + ' states'],
    ['Top three by output', c.tot ? c.outTop3.toFixed(0) + '%' : '—', 'of factory output']]));
  if (c.tot) {
    const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Factory levels by state'});
    body.append(econH('figure', null, svg));
    s5Bars(svg, c.list.slice(0, 15).map(g => ({label: g.name || 'state', value: g.fl, colour: colourFor(ind.tag), sub: (g.fl / c.tot * 100).toFixed(1) + '% · ' + g.cum.toFixed(0) + '% cumulative'})), v => s5Pl(v, 'level'));
    const th = econH('div', {id: 'indtable'}); body.append(th);
    const rows = c.list.map(g => ({name: g.name || '—', fl: g.fl, share: g.fl / c.tot * 100, cum: g.cum, fout: g.fout, pop: g.pop, popShare: 0, lit: indLit(g.lit), n: g.n}));
    const popTot = sts.reduce((s, g) => s + g.pop, 0); rows.forEach(r => { r.popShare = popTot ? r.pop / popTot * 100 : 0; });
    const st = indSort('conc', {key: 'fl', dir: -1});
    const cols = [{key: 'name', label: 'State'}, {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int},
      {key: 'share', label: 'Share', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'cum', label: 'Cumulative', num: true, fmt: v => v.toFixed(0) + '%', title: 'Running share from the biggest state down'},
      {key: 'fout', label: 'Factory output', num: true, fmt: econNum}, {key: 'popShare', label: 'Share of people', num: true, fmt: v => v.toFixed(1) + '%'},
      {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)}, {key: 'n', label: 'Provinces', num: true, fmt: String}];
    const draw = () => s5Table(th, cols, rows, st, null, draw);
    draw();
  }
  body.append(econH('h3', {class: 's5-h3', text: 'Which nations keep their industry in a few places'}));
  body.append(s5Note('Nations with at least five factory levels in two or more states, most concentrated first. Click a nation to look at it above.'));
  const th2 = econH('div', {id: 'indtable2'}); body.append(th2);
  const st2 = indSort('concw', {key: 'top3', dir: -1});
  const cols2 = [{key: 'nation', label: 'Nation', cell: r => { const b = s5Nation(r.tag, date); b.onclick = e => { e.stopPropagation(); ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }; return b; }},
    {key: 'tot', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'states', label: 'States', num: true, fmt: String},
    {key: 'top1', label: 'Biggest state', num: true, fmt: v => v.toFixed(0) + '%'}, {key: 'top3', label: 'Top three', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'eff', label: 'Equivalent states', num: true, fmt: v => v.toFixed(1), title: '1 divided by the sum of squared shares'},
    {key: 'outTop3', label: 'Top three by output', num: true, fmt: v => v.toFixed(0) + '%'}, {key: 'lead', label: 'Leading states'}];
  const draw2 = () => s5Table(th2, cols2, ranks, st2, r => { ind.tag = r.tag; indDraw(); }, draw2, 100);
  draw2();
}

/* ---------------- Resources: provinces and goods ---------------- */
function indRgo(body) {
  const date = ind.date, sx = indNeedMap(body); if (!sx) return;
  if (!sx.haveOut) { body.append(s5Missing('No output per province in this save.', 'The report has no province output layer for this save.')); return; }
  const rg = indRgoAt(date);
  const provs = sx.provs.filter(p => p.made > 0 || (rg && rg.has(p.pid)));
  const rowsAll = provs.map(p => { const j = rg && rg.get(p.pid);
    return {pid: p.pid, name: mapProvinceName(p.pid, date), state: p.g.name, owner: p.owner, nation: nameOf(p.owner, date), tag: p.owner,
      pop: p.pop, lit: indLit(p.lit), made: p.made, perK: p.pop > 0 ? p.made / p.pop * 1000 : 0, culture: p.g.culture, rail: p.rail,
      good: j ? j.good : '', goodName: j ? gameName(j.good) : '', workers: j ? j.workers : null,
      workShare: j && p.pop > 0 ? j.workers / p.pop * 100 : null}; });
  if (ind.good && !(rg && rowsAll.some(r => r.good === ind.good))) ind.good = '';
  const totMade = rowsAll.reduce((s, r) => s + r.made, 0), best = [...rowsAll].sort((a, b) => b.made - a.made)[0];
  const tiles = [
    ['Provinces producing', s5Int(rowsAll.length)], ['Their daily output', econNum(totMade), 'farms, mines, plantations and artisans'],
    ['Richest province', best ? best.name : '—', best ? best.nation + ' · ' + econNum(best.made) : '']];
  if (!rg) tiles.push(['Output per 1,000 people', rowsAll.length ? (totMade / rowsAll.reduce((s, r) => s + r.pop, 0) * 1000).toFixed(2) : '—', 'world average']);
  if (rg) {
    const byGood = indGoodWorkers(rowsAll, true), lead = byGood[0], wk = byGood.reduce((s, x) => s + x.workers, 0);
    tiles.push(['People working RGOs', s5Big(wk), byGood.length + ' different resources']);
    if (lead) tiles.push(['Most-worked resource', gameName(lead.good), s5Pct(wk ? lead.workers / wk * 100 : 0, 0) + ' of RGO workers · ' + s5Int(lead.n) + ' provinces']);
  }
  body.append(s5Tiles(tiles));
  const bar = econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    indNatFilter(provs.map(p => ({owner: p.owner}))));
  if (rg) {
    const gl = indGoodWorkers(rowsAll, true);
    bar.append(econH('label', {class: 'tb-label', style: 'margin:0', text: 'Resource'}),
      s5Select([['', 'All resources'], ...gl.map(x => [x.good, gameName(x.good)])], ind.good, v => { ind.good = v; indDraw(); }, 'Resource'));
  }
  bar.append(s5Find(v => { ind.find = v; drawTable(); }, 'filter by province, state or nation', ind.find));
  body.append(bar);
  if (rg) { indCheckNote(body, date); indRgoWorkersChart(body, rowsAll); }
  else body.append(s5Missing('Which resource a province produces, and how many work it, is not in this report.', 'Each province in the save names its resource (grain, coal, cotton …) and lists the pops employed in it. This report was built by a scanner version that did not store that, so the table below ranks provinces by total output only. Rebuild the report with the current scanner and the resource and its workers appear here.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort(rg ? 'rgo2' : 'rgo', {key: 'made', dir: -1});
  const cols = [
    {key: 'name', label: 'Province'}, {key: 'state', label: 'State'},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)}];
  if (rg) cols.push({key: 'goodName', label: 'Resource', cell: r => r.good ? econGoodCell(r.good) : econH('span', {text: '—'}), title: 'The good the province’s RGO makes'},
    {key: 'workers', label: 'Workers', num: true, fmt: s5Int, title: 'People employed in the province’s RGO'},
    {key: 'workShare', label: 'Of its people', num: true, fmt: v => v.toFixed(0) + '%', title: 'RGO workers as a share of the province’s people'});
  cols.push({key: 'made', label: 'Output', num: true, fmt: econNum, title: 'What the province’s RGO and artisans made in a day, in game units'},
    {key: 'perK', label: 'Per 1,000 people', num: true, fmt: v => v.toFixed(2)},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'culture', label: 'Main culture', fmt: v => v ? cultureName(v) : '—'});
  function drawTable() {
    const f = ind.find;
    let l = rowsAll.filter(r => (!ind.nat || r.owner === ind.nat) && (!ind.good || r.good === ind.good));
    if (f) l = l.filter(r => r.name.toLowerCase().includes(f) || r.state.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f) || r.goodName.toLowerCase().includes(f));
    s5Table(th, cols, l, st, r => openCountry(r.owner, date), drawTable, 250);
  }
  drawTable();
  indGoodsRgo(body);
}
function indGoodsRgo(body) {
  const date = ind.date, gdate = econGoodsDate(date), by = gdate ? DATA.econ[gdate] : null;
  body.append(econH('h3', {class: 's5-h3', text: 'What the world’s RGOs produce' + (gdate ? ' · ' + gdate : '')}));
  if (!by) { body.append(s5Note('No per-good figures in this report.')); return; }
  const goods = new Map();
  for (const tag in by) for (const g in by[tag]) {
    const v = by[tag][g][2]; if (!(v > 0)) continue;
    let o = goods.get(g); if (!o) goods.set(g, o = {good: g, name: gameName(g), cat: DATA.categoryLabels[DATA.goodCategory[g]] || '', total: 0, list: []});
    o.total += v; o.list.push({tag, v});
  }
  const world = [...goods.values()].reduce((s, o) => s + o.total, 0);
  const rows = [...goods.values()].map(o => {
    o.list.sort((a, b) => b.v - a.v);
    return {...o, producers: o.list.length, share: world ? o.total / world * 100 : 0,
      top: o.list.slice(0, 3).map(x => nameOf(x.tag, date) + ' ' + (x.v / o.total * 100).toFixed(0) + '%').join(' · '), lead: o.list[0].tag,
      leadShare: o.list[0].v / o.total * 100};
  });
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5Select([['', 'The world'], ...tagsAt(date).filter(t => by[t]).sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date))).map(t => [t, nameOf(t, date)])], ind.rgoNat || '', v => { ind.rgoNat = v; indDraw(); window.scrollTo(0, document.body.scrollHeight); }, 'Nation')));
  const t = ind.rgoNat;
  if (t && by[t]) {
    const mine = Object.keys(by[t]).map(g => ({label: gameName(g), value: by[t][g][2], colour: goodColour(g), sub: world ? (by[t][g][2] / (goods.get(g) || {total: 1}).total * 100).toFixed(0) + '% of the world’s' : ''})).filter(x => x.value > 0).sort((a, b) => b.value - a.value).slice(0, 14);
    const tot = mine.reduce((s, x) => s + x.value, 0);
    body.append(s5Note(nameOf(t, date) + '’s RGOs: ' + econNum(tot) + ' output in all. The note beside each bar is its share of the world’s output of that good.'));
    const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'RGO output by good'});
    body.append(econH('figure', null, svg)); s5Bars(svg, mine, econNum, null);
    return;
  }
  const th = econH('div', {id: 'indtable3'}); body.append(th);
  const st = indSort('goods', {key: 'total', dir: -1});
  const cols = [{key: 'name', label: 'Good', cell: r => econGoodCell(r.good)}, {key: 'cat', label: 'Kind'},
    {key: 'total', label: 'RGO output', num: true, fmt: econNum}, {key: 'share', label: 'Of all RGO output', num: true, fmt: v => v.toFixed(1) + '%'},
    {key: 'producers', label: 'Producers', num: true, fmt: String}, {key: 'leadShare', label: 'Top producer’s share', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'top', label: 'Leading producers'}];
  const draw = () => s5Table(th, cols, rows, st, r => { selectTab('tab-economy'); econOpen('good', r.good); }, draw);
  draw();
}

/* ---------------- Diversification ---------------- */
const s5DivCache = new Map();
/* a nation's output by good at the world price, as shares; the equivalent number of goods is 1 / sum of squared shares */
function s5Diversity(date) {
  const gdate = econGoodsDate(date), ck = gdate + '|' + date;
  if (s5DivCache.has(ck)) return s5DivCache.get(ck);
  const by = gdate ? DATA.econ[gdate] : null, out = [];
  if (by) for (const tag in by) {
    const rowNow = s5Rows(date).byTag.get(tag); if (!rowNow) continue;
    const parts = []; let tot = 0; const cats = {};
    for (const g in by[tag]) {
      const price = econPrice(g, gdate), q = by[tag][g][0];
      if (price == null || !(q > 0)) continue;
      const v = q * price; parts.push({good: g, v}); tot += v;
      const c = DATA.goodCategory[g] || 'other'; cats[c] = (cats[c] || 0) + v;
    }
    if (!(tot > 0) || parts.length < 1) continue;
    parts.sort((a, b) => b.v - a.v);
    const hhi = parts.reduce((s, p) => s + Math.pow(p.v / tot, 2), 0);
    const r = {tag, name: rowNow.name, pop: rowNow.pop, tot, parts, cats, n: parts.length, hhi, eff: 1 / hhi, top1: parts[0].v / tot * 100,
      top3: parts.slice(0, 3).reduce((s, p) => s + p.v, 0) / tot * 100, lead: parts[0].good, raw: (cats.raw || 0) / tot * 100,
      rgoShare: rowNow.output > 0 ? rowNow.rgo / rowNow.output * 100 : null};
    r.band = r.eff < 4 ? 'Concentrated' : r.eff < 8 ? 'Narrow' : r.eff < 14 ? 'Balanced' : 'Diversified';
    out.push(r);
  }
  const res = {gdate, rows: out, byTag: new Map(out.map(r => [r.tag, r]))};
  s5DivCache.set(ck, res);
  return res;
}
const IND_CATCOL = {raw: '#8FB569', industrial: '#7A9CD6', consumer: '#D98C5F', military: '#C86B6B', other: '#B9A36A'};
function indDiversity(body) {
  const date = ind.date, dv = s5Diversity(date);
  if (!dv.rows.length) { body.append(s5Note('This report has no per-good output to measure diversification with.')); return; }
  const rows = dv.rows.filter(r => r.pop >= S5_MIN_POP);
  if (!ind.tag || !dv.byTag.has(ind.tag)) ind.tag = [...rows].sort((a, b) => b.tot - a.tot)[0].tag;
  const narrow = [...rows].filter(r => r.tot > 0).sort((a, b) => a.eff - b.eff)[0], wide = [...rows].sort((a, b) => b.eff - a.eff)[0];
  body.append(s5Tiles([
    ['Most dependent on a few goods', narrow ? nameOf(narrow.tag, date) : '—', narrow ? gameName(narrow.lead) + ' is ' + narrow.top1.toFixed(0) + '% of its output' : ''],
    ['Most diversified', wide ? nameOf(wide.tag, date) : '—', wide ? wide.eff.toFixed(1) + ' equivalent goods' : ''],
    ['Median equivalent goods', rows.length ? [...rows].sort((a, b) => a.eff - b.eff)[Math.floor(rows.length / 2)].eff.toFixed(1) : '—', rows.length + ' nations'],
    ['Goods measured at', dv.gdate, 'the nearest save that has per-good figures']]));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, ind.tag, v => { ind.tag = v; indDraw(); }), s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find)));
  const r = dv.byTag.get(ind.tag);
  if (r) {
    body.append(econH('p', {class: 's5-lead', text: `${nameOf(ind.tag, date)} makes ${r.n} goods; ${gameName(r.lead)} is ${r.top1.toFixed(0)}% of the value and the top three are ${r.top3.toFixed(0)}%. It behaves like a nation with ${r.eff.toFixed(1)} equally big industries (${r.band.toLowerCase()}); ${r.raw.toFixed(0)}% of its output is raw materials.`}));
    const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Output by good'});
    body.append(econH('figure', null, svg));
    s5Bars(svg, r.parts.slice(0, 14).map(p => ({label: gameName(p.good), value: p.v, colour: goodColour(p.good), sub: (p.v / r.tot * 100).toFixed(1) + '%'})), econNum);
    const cdefs = Object.keys(IND_CATCOL).map(k => ({label: DATA.categoryLabels[k] || k, colour: IND_CATCOL[k], k}));
    const mix = econH('div', {class: 's5-mix'});
    cdefs.forEach(d => { const w = (r.cats[d.k] || 0) / r.tot * 100; if (w > 0) { const s = econH('span', {title: d.label + ' ' + w.toFixed(1) + '%', text: w >= 7 ? d.label + ' ' + w.toFixed(0) + '%' : ''}); s.style.width = w + '%'; s.style.background = d.colour; mix.append(s); } });
    body.append(econH('h3', {class: 's5-h3', text: 'What kind of goods it makes'}), mix, s5Legend(cdefs));
  }
  body.append(s5Note('Output by good is the quantity made times the world price at that save. The “equivalent number of goods” is 1 divided by the sum of squared shares: a nation whose output is split evenly between ten goods scores 10, one that lives off a single good scores 1. Under 4 is concentrated, 4–8 narrow, 8–14 balanced, above that diversified. Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('div', {key: 'eff', dir: 1});
  const cols = [{key: 'name', label: 'Nation', cell: x => s5Nation(x.tag, date)}, {key: 'eff', label: 'Equivalent goods', num: true, fmt: v => v.toFixed(1)},
    {key: 'band', label: 'Dependence'}, {key: 'n', label: 'Goods made', num: true, fmt: String},
    {key: 'lead', label: 'Main good', fmt: v => gameName(v)}, {key: 'top1', label: 'Main good’s share', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'top3', label: 'Top three', num: true, fmt: v => v.toFixed(0) + '%'}, {key: 'raw', label: 'Raw materials', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'rgoShare', label: 'Farms and mines in output', num: true, fmt: v => v.toFixed(0) + '%', title: 'RGO output as a share of the nation’s farm, mine and factory output'}];
  function drawTable() {
    const f = ind.find, l = f ? rows.filter(x => x.name.toLowerCase().includes(f) || x.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, l, st, x => { ind.tag = x.tag; indDraw(); window.scrollTo(0, 0); }, drawTable, 300);
  }
  drawTable();
}

/* ---------------- Infrastructure ---------------- */
function indInfra(body) {
  const date = ind.date, {rows, world} = s5Rows(date), sx = s5States(date);
  const withRail = rows.filter(r => r.provinces >= 4);
  const best = [...withRail].sort((a, b) => b.railPer - a.railPer)[0];
  const bestSt = sx.haveExtra ? [...sx.states].filter(g => g.n >= 2).sort((a, b) => b.railPer - a.railPer)[0] : null;
  body.append(s5Tiles([
    ['Railroad levels in the world', s5Int(world.rail), (world.provinces ? (world.rail / world.provinces).toFixed(2) : '—') + ' per province'],
    ['Best-connected nation', best ? nameOf(best.tag, date) : '—', best ? best.railPer.toFixed(2) + ' levels per province' : ''],
    ['Best-connected state', bestSt ? bestSt.name : '—', bestSt ? nameOf(bestSt.owner, date) + ' · ' + bestSt.railPer.toFixed(2) + ' per province' : 'needs the map data'],
    ['Nations with railroads', s5Int(rows.filter(r => r.rail > 0).length), 'of ' + rows.length]]));
  body.append(econH('div', {class: 'controls ledger-toolbar'},
    econH('button', {type: 'button', text: 'Railroads on the world map', onclick: () => s5ShowOnMap('p:railroad', date)}),
    econH('button', {type: 'button', text: 'Factory levels on the world map', onclick: () => s5ShowOnMap('p:factories', date)}),
    econH('button', {type: 'button', text: 'Forts on the world map', onclick: () => s5ShowOnMap('p:fort', date)}),
    s5Find(v => { ind.find = v; drawNations(); drawRegions && drawRegions(); }, 'filter by nation or state', ind.find)));
  body.append(econH('h3', {class: 's5-h3', text: 'Nations by railroads'}));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Railroad levels per province'});
  body.append(econH('figure', null, svg));
  s5Bars(svg, [...withRail].filter(r => r.railPer > 0).sort((a, b) => b.railPer - a.railPer).slice(0, 25).map(r => ({label: r.name, tag: r.tag, date, key: r.tag, value: r.railPer, sub: s5Int(r.rail) + ' levels'})), v => v.toFixed(2) + ' per province', r => openCountry(r.key, date));
  body.append(s5Note('Railroad levels per province, for nations with at least four provinces.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('infra', {key: 'railPer', dir: -1});
  const cols = [{key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)}, {key: 'rail', label: 'Railroad levels', num: true, fmt: s5Int},
    {key: 'railPer', label: 'Per province', num: true, fmt: v => v.toFixed(2)}, {key: 'sRail', label: 'Share of world', num: true, fmt: v => (v * 100).toFixed(1) + '%'},
    {key: 'railM', label: 'Per million people', num: true, fmt: v => v.toFixed(2)}, {key: 'provinces', label: 'Provinces', num: true, fmt: String},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(indLit(v), 0)}];
  rows.forEach(r => { r.railM = r.pop >= S5_MIN_POP ? r.rail / (r.pop / 1e6) : null; });
  function drawNations() {
    const f = ind.find, l = f ? rows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, l, st, r => openCountry(r.tag, date), drawNations, 120);
  }
  drawNations();
  let drawRegions = null;
  body.append(econH('h3', {class: 's5-h3', text: 'The most developed regions'}));
  if (!sx.haveExtra) { body.append(s5Missing('Region figures need the map data.', 'This report has no province layer for this save.')); return; }
  const pool = sx.states.filter(g => g.pop >= 100000 && g.n >= 1);
  const place = key => { const v = pool.map(g => g[key] || 0).sort((a, b) => a - b); pool.forEach(g => { const x = g[key] || 0; let lo = 0, eq = 0; for (const y of v) { if (y < x) lo++; else if (y === x) eq++; } g['p_' + key] = (lo + Math.max(0, eq - 1) / 2) / Math.max(1, v.length - 1) * 100; }); };
  pool.forEach(g => { g.flPer = g.n ? g.fl / g.n : 0; g.litP = indLit(g.lit) || 0; });
  ['railPer', 'flPer', 'litP', 'perK'].forEach(place);
  pool.forEach(g => { g.dev = (g.p_railPer + g.p_flPer + g.p_litP + g.p_perK) / 4; });
  body.append(s5Note('Development score (0–100) is this report’s own measure: the average of the state’s place among all states in railroad levels per province, factory levels per province, literacy and output per 1,000 people. States under 100,000 people are left out.'));
  const th2 = econH('div', {id: 'indtable2'}); body.append(th2);
  const st2 = indSort('region', {key: 'dev', dir: -1});
  const rrows = pool.map(g => ({key: g.key, name: g.name, owner: g.owner, tag: g.owner, nation: nameOf(g.owner, date), dev: g.dev, railPer: g.railPer, flPer: g.flPer, fl: g.fl, lit: g.litP, perK: g.perK, pop: g.pop}));
  const cols2 = [{key: 'name', label: 'State'}, {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'dev', label: 'Score', num: true, fmt: v => v.toFixed(0)}, {key: 'railPer', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'perK', label: 'Output per 1,000', num: true, fmt: v => v.toFixed(2)}, {key: 'pop', label: 'People', num: true, fmt: s5Int}];
  drawRegions = () => {
    const f = ind.find, l = f ? rrows.filter(r => r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f)) : rrows;
    s5Table(th2, cols2, l, st2, r => openCountry(r.owner, date), drawRegions, 60);
  };
  drawRegions();
}

/* ---------------- Workforce ---------------- */
const IND_OCC = [['farmers', 'Farmers', '#8FB569'], ['labourers', 'Labourers', '#B9A36A'], ['serfs', 'Serfs', '#9A8466'], ['slaves', 'Slaves', '#8A5A5A'],
  ['craftsmen', 'Craftsmen', '#E7C464'], ['clerks', 'Clerks', '#6FB7A8'], ['artisans', 'Artisans', '#D98C5F'], ['soldiers', 'Soldiers', '#C86B6B'],
  ['upper', 'Aristocrats, capitalists, bureaucrats, clergy, officers', '#9C7FD0']];
function indOccOf(r) {
  const p = r.po || {}, o = {};
  ['farmers', 'labourers', 'serfs', 'slaves', 'craftsmen', 'clerks', 'artisans', 'soldiers'].forEach(k => { o[k] = p[k] || 0; });
  o.upper = (p.aristocrats || 0) + (p.capitalists || 0) + (p.bureaucrats || 0) + (p.clergymen || 0) + (p.officers || 0);
  return o;
}
function indWork(body) {
  const date = ind.date, {rows} = s5Rows(date), have = rows.filter(r => r.pop > 0 && Object.keys(r.po || {}).length);
  if (!have.length) { body.append(s5Note('No pop-type figures in this save.')); return; }
  if (!ind.tag || !have.some(r => r.tag === ind.tag)) ind.tag = [...have].sort((a, b) => b.pop - a.pop)[0].tag;
  const world = {}; IND_OCC.forEach(o => { world[o[0]] = 0; });
  have.forEach(r => { const o = indOccOf(r); for (const k in o) world[k] += o[k]; });
  const wp = have.reduce((s, r) => s + r.pop, 0);
  const jobs = indJobsAt(date);
  const tiles = [
    ['People in the world', s5Big(wp), have.length + ' nations'],
    ['On the land', s5Pct((world.farmers + world.labourers + world.serfs + world.slaves) / wp * 100), 'farmers, labourers, serfs and slaves'],
    ['In industry', s5Pct((world.craftsmen + world.clerks) / wp * 100, 2), 'craftsmen and clerks'],
    ['Artisans', s5Pct(world.artisans / wp * 100), 'working at home'],
    ['Soldiers', s5Pct(world.soldiers / wp * 100, 2)]];
  if (jobs) {
    let pop = 0, un = 0; have.forEach(r => { const u = indUnemp(r, jobs); pop += u.pop; un += u.un; });
    tiles.pop(); tiles[3][2] = 'working at home · soldiers ' + s5Pct(world.soldiers / wp * 100, 1);
    tiles.push(['Without work', s5Big(un), s5Pct(pop ? un / pop * 100 : 0, 1) + ' of ' + s5Join(jobs.types.map(t => indOccLabel(t).toLowerCase()))]);
  }
  body.append(s5Tiles(tiles));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, ind.tag, v => { ind.tag = v; indDraw(); }), s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find)));
  const me = have.find(r => r.tag === ind.tag);
  if (me) {
    const o = indOccOf(me), parts = IND_OCC.map(x => ({k: x[0], label: x[1], colour: x[2], v: o[x[0]]})).filter(x => x.v > 0).sort((a, b) => b.v - a.v);
    body.append(econH('h3', {class: 's5-h3', text: nameOf(me.tag, date) + ': ' + s5Big(me.pop) + ' people'}));
    const mix = econH('div', {class: 's5-mix'});
    parts.forEach(p => { const w = p.v / me.pop * 100; const s = econH('span', {title: p.label + ' ' + w.toFixed(1) + '% · ' + s5Int(p.v), text: w >= 6 ? p.label.split(',')[0] + ' ' + w.toFixed(0) + '%' : ''}); s.style.width = w + '%'; s.style.background = p.colour; mix.append(s); });
    body.append(mix, s5Legend(parts.map(p => ({label: p.label + ' · ' + s5Int(p.v), colour: p.colour}))));
    body.append(econH('p', {class: 's5-lead', text: `${nameOf(me.tag, date)} has ${s5Int(me.workers)} craftsmen and clerks for ${s5Int(me.fl)} factory levels` + (me.fl > 0 ? ` (${(me.workers / me.fl).toFixed(0)} for each level)` : '') + `, against ${s5Int(o.farmers + o.labourers + o.serfs + o.slaves)} people on the land.`}));
  }
  if (jobs) indUnemployment(body, have, jobs, me);
  else body.append(s5Missing('Unemployment is not in this report.', 'The game works out who has a job (farm and mine workers in each province, factory staff in each state). This report was built by a scanner version that did not store it, so the figures here are the occupations themselves. Rebuild the report with the current scanner and the unemployed craftsmen, clerks, labourers and farmers of every nation appear here.'));
  body.append(econH('h3', {class: 's5-h3', text: 'What people do, nation by nation'}));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('work', {key: 'pop', dir: -1});
  const trows = have.map(r => { const o = indOccOf(r); const p = k => r.pop > 0 ? o[k] / r.pop * 100 : 0;
    return {tag: r.tag, name: r.name, pop: r.pop, farm: p('farmers'), lab: p('labourers'), dep: p('serfs') + p('slaves'), craft: p('craftsmen'), clerk: p('clerks'), art: p('artisans'), sold: p('soldiers'), upper: p('upper'),
      perLevel: r.fl > 0 ? r.workers / r.fl : null}; });
  const pc = v => v.toFixed(1) + '%';
  const cols = [{key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)}, {key: 'pop', label: 'People', num: true, fmt: s5Int},
    {key: 'farm', label: 'Farmers', num: true, fmt: pc}, {key: 'lab', label: 'Labourers', num: true, fmt: pc}, {key: 'dep', label: 'Serfs and slaves', num: true, fmt: pc},
    {key: 'craft', label: 'Craftsmen', num: true, fmt: pc}, {key: 'clerk', label: 'Clerks', num: true, fmt: pc}, {key: 'art', label: 'Artisans', num: true, fmt: pc},
    {key: 'sold', label: 'Soldiers', num: true, fmt: pc}, {key: 'upper', label: 'Upper classes', num: true, fmt: pc, title: 'Aristocrats, capitalists, bureaucrats, clergy and officers'},
    {key: 'perLevel', label: 'Craftsmen + clerks per factory level', num: true, fmt: v => v.toFixed(0)}];
  function drawTable() {
    const f = ind.find, l = f ? trows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : trows;
    s5Table(th, cols, l, st, r => { ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }, drawTable, 300);
  }
  drawTable();
}

/* =============== Single factories, resources and jobs: DATA.industry (scanner step 52) =============== */
const indX = () => (typeof DATA !== 'undefined' && DATA.industry) || null;
const indCap = k => k ? k.charAt(0).toUpperCase() + k.slice(1) : k;
const indBld = k => (DATA.names || {})[k] || indCap((k || '').replace(/_/g, ' '));
const indXCache = new Map();
/* The scanner counts workers in the game's pop sizes, like every other count in the report; the page shows people (POP_SCALE per pop-size unit),
   so workers are scaled here, where they come in, and everything below compares like with like. */
/* every factory of a save: where, whose, what, how big, how many work in it, what it made in a day */
function indPlantsAt(date) {
  const X = indX(), a = X && X.plants && X.plants[date];
  if (!a || !a.length) return null;
  const ck = 'p|' + date; if (indXCache.has(ck)) return indXCache.get(ck);
  const sx = s5States(date), out = [];
  for (let i = 0; i + 6 < a.length; i += 7) {
    const pid = a[i], owner = X.owners[a[i + 1]], pr = sx.byProv ? sx.byProv.get(pid) : null, g = pr ? pr.g : null;
    const state = (g && g.name) || (typeof mapStateName === 'function' && mapStateName(pid, date)) || ('Province ' + pid);
    out.push({pid, owner, tag: owner, nation: nameOf(owner, date), type: X.buildings[a[i + 2]], typeName: indBld(X.buildings[a[i + 2]]),
      level: a[i + 3], workers: a[i + 4] * POP_SCALE, income: a[i + 5] / 100, sub: a[i + 6] === 1, g, state, skey: g ? g.key : 'p' + pid,
      perLevel: a[i + 3] > 0 ? a[i + 4] * POP_SCALE / a[i + 3] : null});
  }
  indXCache.set(ck, out);
  return out;
}
/* province -> {good, workers} for every RGO that names a good */
function indRgoAt(date) {
  const X = indX(), a = X && X.rgo && X.rgo[date];
  if (!a || !a.length) return null;
  const ck = 'r|' + date; if (indXCache.has(ck)) return indXCache.get(ck);
  const m = new Map();
  for (let i = 0; i + 2 < a.length; i += 3) m.set(a[i], {good: X.goods[a[i + 1]], workers: a[i + 2] * POP_SCALE});
  indXCache.set(ck, m);
  return m;
}
/* {types, byTag: tag -> type -> {rgo, fac}}: who works where, by pop type; types = the kinds that have jobs at all */
function indJobsAt(date) {
  const X = indX(), a = X && X.jobs && X.jobs[date];
  if (!a || !a.length) return null;
  const ck = 'j|' + date; if (indXCache.has(ck)) return indXCache.get(ck);
  const byTag = new Map(), seen = new Set();
  for (let i = 0; i + 3 < a.length; i += 4) {
    const tag = X.owners[a[i]], t = X.popTypes[a[i + 1]];
    let m = byTag.get(tag); if (!m) byTag.set(tag, m = new Map());
    const j = m.get(t) || {rgo: 0, fac: 0}; j.rgo += a[i + 2] * POP_SCALE; j.fac += a[i + 3] * POP_SCALE; m.set(t, j);
    if (a[i + 2] + a[i + 3] > 0) seen.add(t);
  }
  const order = IND_OCC.map(o => o[0]);
  const types = [...seen].sort((x, y) => (order.indexOf(x) < 0 ? 99 : order.indexOf(x)) - (order.indexOf(y) < 0 ? 99 : order.indexOf(y)));
  const res = {types, byTag};
  indXCache.set(ck, res);
  return res;
}
const indOccLabel = t => { const o = IND_OCC.find(x => x[0] === t); return o ? o[1] : indCap(t); };
/* a worker record that names a pop the province lacks says the pop types were numbered wrongly (the mod's pop types were not read) */
function indCheckNote(body, date) {
  const X = indX(), c = X && X.check && X.check[date];
  if (c && c[1] > 0.01 * (c[0] + c[1]))
    body.append(s5Missing('Worker figures may be off.', s5Int(c[1]) + ' of ' + s5Int(c[0] + c[1]) + ' employment records in this save did not fit the province’s people. That happens when the scanner was run without the mod that adds pop types (serfs, say), so the game’s pop-type numbers were read in the wrong order. Run it with the mod folder and the figures are right.'));
}

/* ---------------- Factories by state, with single factories ---------------- */
function indStatesFull(body, sx, plants) {
  const date = ind.date;
  const groups = new Map();
  for (const p of plants) {
    let g = groups.get(p.skey);
    if (!g) groups.set(p.skey, g = {key: p.skey, name: p.state, owner: p.owner, tag: p.owner, nation: p.nation, plants: [],
      pop: p.g ? p.g.pop : null, lit: p.g ? indLit(p.g.lit) : null, rail: p.g ? p.g.railPer : null, made: p.g ? p.g.made : null});
    g.plants.push(p);
  }
  const glist = [...groups.values()];
  if (ind.state && !groups.has(ind.state)) ind.state = null;
  const inNat = p => !ind.nat || p.owner === ind.nat;
  const scope = plants.filter(inNat);
  const types = new Map();
  for (const p of scope) {
    let t = types.get(p.type); if (!t) types.set(p.type, t = {type: p.type, n: 0, levels: 0, workers: 0, income: 0});
    t.n++; t.levels += p.level; t.workers += p.workers; t.income += p.income;
  }
  const allTypes = new Map(); plants.forEach(p => allTypes.set(p.type, (allTypes.get(p.type) || 0) + p.level));
  if (ind.type && !allTypes.has(ind.type)) ind.type = '';
  const tlist = [...types.values()].sort((a, b) => b.levels - a.levels);
  const levels = scope.reduce((s, p) => s + p.level, 0), workers = scope.reduce((s, p) => s + p.workers, 0);
  const subs = scope.filter(p => p.sub).length;
  const stateN = new Set(scope.map(p => p.skey)).size;
  body.append(s5Tiles([
    ['Factories', s5Int(scope.length), s5Int(levels) + ' levels' + (ind.nat ? ' · ' + nameOf(ind.nat, date) : ' in the world')],
    ['People working in them', s5Big(workers), levels > 0 ? s5Int(workers / levels) + ' for each level' : ''],
    ['Most built', tlist[0] ? indBld(tlist[0].type) : '—', tlist[0] ? s5Int(tlist[0].n) + ' factories · ' + s5Int(tlist[0].levels) + ' levels' : ''],
    ['States with factories', s5Int(stateN), 'of ' + sx.states.length + ' states'],
    ['Subsidised', scope.length ? s5Pct(subs / scope.length * 100, 0) : '—', s5Int(subs) + ' factories kept going by the state']]));
  const bar = econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}), indNatFilter(glist),
    econH('label', {class: 'tb-label', style: 'margin:0', text: 'Factory type'}),
    s5Select([['', 'All types'], ...[...allTypes.entries()].sort((a, b) => b[1] - a[1]).map(([k]) => [k, indBld(k)])], ind.type, v => { ind.type = v; indDraw(); }, 'Factory type'),
    s5Find(v => { ind.find = v; drawStates(); drawPlants(); }, 'filter by state, nation or type', ind.find));
  body.append(bar);
  body.append(econH('h3', {class: 's5-h3', text: 'What is built' + (ind.nat ? ' in ' + nameOf(ind.nat, date) : ' in the world')}));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Factory levels by type'});
  body.append(econH('figure', null, svg));
  s5Bars(svg, tlist.slice(0, 20).map(t => ({label: indBld(t.type), key: t.type, value: t.levels, colour: t.type === ind.type ? 'var(--ember, #D98C5F)' : undefined,
    sub: s5Int(t.n) + ' factories · ' + s5Big(t.workers) + ' workers'})), v => s5Pl(v, 'level'),
    r => { ind.type = ind.type === r.key ? '' : r.key; indDraw(); });
  body.append(s5Note('Bars are factory levels by type; click one to look at that type only (click again to clear). A factory’s output is what it made in its last day, in game units.'));
  body.append(econH('h3', {class: 's5-h3', text: 'States' + (ind.type ? ' · ' + indBld(ind.type) : '')}));
  const th = econH('div', {class: 'ind-states'}); body.append(th);
  const info = econH('div', {class: 'ind-sel'});
  body.append(econH('h3', {class: 's5-h3', text: 'Factories'}), info);
  const tp = econH('div', {class: 'ind-plants'}); body.append(tp);
  const st = indSort('states2', {key: 'levels', dir: -1}), sp = indSort('plants', {key: 'workers', dir: -1});
  const rowsAll = glist.map(g => ({g, key: g.key, name: g.name, owner: g.owner, tag: g.owner, nation: g.nation, pop: g.pop, lit: g.lit, rail: g.rail, made: g.made}));
  const natLevels = new Map();
  function stateRows() {
    const f = ind.find; natLevels.clear();
    const out = [];
    for (const r of rowsAll) {
      if (ind.nat && r.owner !== ind.nat) continue;
      const ps = r.g.plants.filter(p => !ind.type || p.type === ind.type);
      if (!ps.length) continue;
      if (f && !(r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f) || ps.some(p => p.typeName.toLowerCase().includes(f)))) continue;
      const lv = ps.reduce((s, p) => s + p.level, 0), bt = new Map(); ps.forEach(p => bt.set(p.type, (bt.get(p.type) || 0) + p.level));
      const main = [...bt.entries()].sort((a, b) => b[1] - a[1])[0];
      natLevels.set(r.owner, (natLevels.get(r.owner) || 0) + lv);
      out.push({...r, n: ps.length, levels: lv, workers: ps.reduce((s, p) => s + p.workers, 0), income: ps.reduce((s, p) => s + p.income, 0),
        nTypes: bt.size, main: indBld(main[0]), perLevel: lv > 0 ? ps.reduce((s, p) => s + p.workers, 0) / lv : null});
    }
    out.forEach(r => { r.share = natLevels.get(r.owner) ? r.levels / natLevels.get(r.owner) * 100 : 0; });
    return out;
  }
  const colsS = [
    {key: 'name', label: 'State', cell: r => econH('span', {text: r.name || '—'}), cls: r => r.key === ind.state ? 'is-picked' : ''},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'n', label: 'Factories', num: true, fmt: s5Int},
    {key: 'levels', label: 'Levels', num: true, fmt: s5Int, title: 'Factory levels' + (ind.type ? ' of the chosen type' : '')},
    {key: 'share', label: 'Of the nation’s', num: true, fmt: v => v.toFixed(1) + '%', title: 'Share of the nation’s factory levels'},
    {key: 'workers', label: 'Workers', num: true, fmt: s5Int},
    {key: 'perLevel', label: 'Per level', num: true, fmt: v => v.toFixed(0), title: 'Workers for each factory level'},
    {key: 'income', label: 'Output a day', num: true, fmt: econNum, title: 'What these factories made in their last day, in game units'},
    {key: 'main', label: 'Main type', title: 'The type with the most levels in the state'},
    {key: 'nTypes', label: 'Types', num: true, fmt: String},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'rail', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'made', label: 'Farm, mine and artisan output', num: true, fmt: econNum}];
  function drawStates() {
    s5Table(th, colsS, stateRows(), st, r => { ind.state = ind.state === r.key ? null : r.key; drawStates(); drawPlants(); }, drawStates, 200);
  }
  const colsP = [
    {key: 'typeName', label: 'Factory'}, {key: 'state', label: 'State'},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'level', label: 'Level', num: true, fmt: s5Int}, {key: 'workers', label: 'Workers', num: true, fmt: s5Int},
    {key: 'perLevel', label: 'Per level', num: true, fmt: v => v.toFixed(0)},
    {key: 'income', label: 'Output a day', num: true, fmt: econNum, title: 'What it made in its last day, in game units'},
    {key: 'subText', label: 'Subsidised', title: 'Kept going by money from the state'}];
  function drawPlants() {
    const f = ind.find, ch = ind.state ? groups.get(ind.state) : null;
    let l = plants.filter(p => inNat(p) && (!ind.type || p.type === ind.type) && (!ch || p.skey === ch.key));
    if (f && !ch) l = l.filter(p => p.state.toLowerCase().includes(f) || p.nation.toLowerCase().includes(f) || p.typeName.toLowerCase().includes(f));
    l.forEach(p => { p.subText = p.sub ? 'Yes' : ''; });
    info.replaceChildren();
    if (ch) info.append(econH('p', {class: 'note'}, 'Only ' + ch.name + ' (' + ch.nation + '). ', econH('button', {type: 'button', text: 'Show all states', onclick: () => { ind.state = null; drawStates(); drawPlants(); }})));
    else info.append(s5Note('Click a state above to list only its factories.'));
    s5Table(tp, colsP, l, sp, r => openCountry(r.owner, date), drawPlants, 250);
  }
  drawStates(); drawPlants();
}

/* ---------------- Resources: who works what ---------------- */
function indGoodWorkers(rows, world) {
  const m = new Map();
  for (const r of rows) {
    if (!r.good || (!world && ind.nat && r.owner !== ind.nat)) continue;
    let o = m.get(r.good); if (!o) m.set(r.good, o = {good: r.good, n: 0, workers: 0, made: 0});
    o.n++; o.workers += r.workers || 0; o.made += r.made || 0;
  }
  const list = [...m.values()];
  return list.sort((a, b) => b.workers - a.workers);
}
function indRgoWorkersChart(body, rows) {
  const list = indGoodWorkers(rows), tot = list.reduce((s, x) => s + x.workers, 0);
  body.append(econH('h3', {class: 's5-h3', text: 'Who works the land and the mines' + (ind.nat ? ' · ' + nameOf(ind.nat, ind.date) : '')}));
  if (!list.length) { body.append(s5Note('No RGO workers recorded for this selection.')); return; }
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'RGO workers by good'});
  body.append(econH('figure', null, svg));
  s5Bars(svg, list.slice(0, 20).map(x => ({label: gameName(x.good), key: x.good, value: x.workers, colour: goodColour(x.good),
    sub: s5Pct(tot ? x.workers / tot * 100 : 0, 1) + ' · ' + s5Int(x.n) + ' provinces'})), s5Big,
    r => { ind.good = ind.good === r.key ? '' : r.key; indDraw(); });
  body.append(s5Note('People employed in RGOs, by the good the province makes. Click a bar to list only those provinces below.'));
}

/* ---------------- Workforce: who has a job ---------------- */
/* a nation's people of the kinds that have jobs, split into those at work in RGOs, in factories, and the rest */
function indUnemp(r, jobs) {
  const m = jobs.byTag.get(r.tag), po = r.po || {}, rows = [];
  let pop = 0, un = 0;
  for (const t of jobs.types) {
    const n = po[t] || 0, j = (m && m.get(t)) || {rgo: 0, fac: 0}, u = Math.max(0, n - j.rgo - j.fac);
    rows.push({type: t, label: indOccLabel(t), pop: n, rgo: j.rgo, fac: j.fac, un: u, rate: n > 0 ? u / n * 100 : null});
    pop += n; un += u;
  }
  return {pop, un, emp: pop - un, rate: pop > 0 ? un / pop * 100 : null, rows};
}
function indUnemployment(body, have, jobs, me) {
  const date = ind.date;
  indCheckNote(body, date);
  const names = s5Join(jobs.types.map(t => indOccLabel(t).toLowerCase()));
  body.append(econH('h3', {class: 's5-h3', text: 'Who has work' + (me ? ' · ' + nameOf(me.tag, date) : '')}));
  if (me) {
    const u = indUnemp(me, jobs), live = u.rows.filter(x => x.pop > 0);
    if (u.pop > 0) {
      const worst = [...live].filter(x => x.pop >= 1000).sort((a, b) => b.rate - a.rate)[0];
      body.append(econH('p', {class: 's5-lead', text: `${nameOf(me.tag, date)} has ${s5Int(u.un)} people without work, ${s5Pct(u.rate, 1)} of its ${names}.`
        + (worst && worst.rate > 0 ? ` ${worst.label} are worst off: ${s5Pct(worst.rate, 1)} of them (${s5Int(worst.un)}) have no job.` : ' Everyone who can work has a job.')}));
      const defs = [{label: 'Working farms and mines', colour: '#8FB569'}, {label: 'Working in factories', colour: '#E7C464'}, {label: 'Without work', colour: '#C86B6B'}];
      const svg = el('svg', {viewBox: '0 0 1000 200', class: 'ct-svg', role: 'img', 'aria-label': 'Jobs by kind of pop'});
      body.append(econH('figure', null, svg));
      s5Stack(svg, live.map(x => ({label: x.label, total: x.rgo + x.fac + x.un, parts: [x.rgo, x.fac, x.un]})), defs, s5Int);
      body.append(s5Legend(defs));
      const th = econH('div', {class: 'ind-jobs'}); body.append(th);
      const st = indSort('jobtype', {key: 'pop', dir: -1});
      const cols = [{key: 'label', label: 'Kind of pop'}, {key: 'pop', label: 'People', num: true, fmt: s5Int},
        {key: 'rgo', label: 'In farms and mines', num: true, fmt: s5Int}, {key: 'fac', label: 'In factories', num: true, fmt: s5Int},
        {key: 'un', label: 'Without work', num: true, fmt: s5Int}, {key: 'rate', label: 'Share without work', num: true, fmt: v => v.toFixed(1) + '%'}];
      const draw = () => s5Table(th, cols, live, st, null, draw);
      draw();
    } else body.append(s5Note(nameOf(me.tag, date) + ' has none of the kinds of pop that take jobs (' + names + ').'));
  }
  body.append(econH('h3', {class: 's5-h3', text: 'Unemployment, nation by nation'}));
  body.append(s5Note('Without work = the people of a kind that have jobs (' + names + ') minus those the save lists as employed in an RGO or a factory. Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out. Click a nation to look at it above.'));
  const trs = have.filter(r => r.pop >= S5_MIN_POP).map(r => { const u = indUnemp(r, jobs), o = {tag: r.tag, name: r.name, pop: u.pop, emp: u.emp, un: u.un, rate: u.rate};
    u.rows.forEach(x => { o['r_' + x.type] = x.rate; }); return o; }).filter(o => o.pop > 0);
  const th2 = econH('div', {class: 'ind-unemp'}); body.append(th2);
  const st2 = indSort('unemp', {key: 'rate', dir: -1});
  const cols2 = [{key: 'name', label: 'Nation', cell: r => { const b = s5Nation(r.tag, date); b.onclick = e => { e.stopPropagation(); ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }; return b; }},
    {key: 'pop', label: 'Working kinds', num: true, fmt: s5Int, title: 'People of the kinds that take jobs'}, {key: 'emp', label: 'At work', num: true, fmt: s5Int},
    {key: 'un', label: 'Without work', num: true, fmt: s5Int}, {key: 'rate', label: 'Share', num: true, fmt: v => v.toFixed(1) + '%'},
    ...jobs.types.map(t => ({key: 'r_' + t, label: indOccLabel(t), num: true, fmt: v => v.toFixed(1) + '%', title: 'Share of its ' + t + ' without work'}))];
  const draw2 = () => s5Table(th2, cols2, trs, st2, r => { ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }, draw2, 100);
  draw2();
}
