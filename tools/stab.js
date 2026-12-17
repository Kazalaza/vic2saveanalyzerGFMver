/* =============== STABILITY: an estimated index of how settled each nation is =============== */
const stb = {date: null, view: 'rank', order: 'volatile', tag: null, find: '', nat: '', sorts: {}};
const ST_VIEWS = [['rank', 'Nations', 'Every nation, least stable first'], ['nation', 'One nation', 'One nation’s stability through the campaign'],
  ['states', 'Volatile states', 'Which states are most politically volatile']];
/* weight = points of stability a nation loses when that factor is at its worst; scale(x) turns the raw figure into 0..1 */
const ST_PARTS = [
  {k: 'mil', label: 'Militancy', w: 30, w2: 26, colour: '#D9694A', scale: r => s5Clamp((r.mil || 0) / 4, 0, 1), raw: r => s5Dec(r.mil, 2), what: 'average militancy of the people (0–10); 4 or more counts as the worst'},
  {k: 'con', label: 'Consciousness', w: 10, w2: 8, colour: '#B88AD6', scale: r => s5Clamp((r.con || 0) / 5, 0, 1), raw: r => s5Dec(r.con, 2), what: 'average consciousness (0–10); 5 or more counts as the worst'},
  {k: 'life', label: 'Life needs unmet', w: 10, w2: 8, colour: '#D9A24A', scale: r => s5Clamp(((r.life || 0) - 30) / 70, 0, 1), raw: r => s5Pct(r.life, 0), what: 'share of people short of life needs; below 30% costs nothing, 100% is the worst'},
  {k: 'starv', label: 'Starvation', w: 15, w2: 13, colour: '#A07040', scale: r => s5Clamp((r.starv || 0) / 10, 0, 1), raw: r => s5Pct(r.starv, 1), what: 'share of people starving; 10% or more is the worst'},
  {k: 'minor', label: 'Minorities', w: 10, w2: 8, colour: '#5FA8B8', scale: r => s5Clamp((100 - (r.acc == null ? 100 : r.acc)) / 60, 0, 1), raw: r => s5Pct(r.acc == null ? null : 100 - r.acc, 0), what: 'share of people whose culture the state does not accept; 60% or more is the worst'},
  {k: 'rad', label: 'Radical ideologies', w: 20, w2: 18, colour: '#C8506E', scale: r => s5Clamp((r.rad || 0) / 30, 0, 1), raw: r => s5Pct(r.rad, 1), what: 'share of people who are socialists, communists or radicals; 30% or more is the worst', needsMap: true},
  {k: 'war', label: 'At war', w: 5, w2: 3, colour: '#7A7A9A', scale: r => r.atWar ? 1 : 0, raw: r => r.atWar ? 'yes' : 'no', what: 'a party to a war at this save'},
  {k: 'plur', label: 'Low plurality', w: 0, w2: 8, colour: '#4E7FD1', needs: true, scale: r => s5Clamp((50 - (r.plur || 0)) / 50, 0, 1), raw: r => s5Dec(r.plur, 0), what: 'the nation’s plurality (0–100); 50 or more costs nothing, 0 is the worst'},
  {k: 'wexh', label: 'War exhaustion', w: 0, w2: 8, colour: '#9A8C6A', needs: true, scale: r => s5Clamp((r.wexh || 0) / 20, 0, 1), raw: r => s5Dec(r.wexh, 1), what: 'war exhaustion (0–100); 20 or more counts as the worst'}];
/* plurality and war exhaustion are in reports built by a scanner that exports them; older reports go on with the weights they had */
let ST_NEW = false;
const stNew = () => (DATA.metrics || []).some(m => m.key === 'plurality') && (DATA.metrics || []).some(m => m.key === 'war_exhaustion');
const stParts = () => ST_PARTS.filter(p => !p.needs || ST_NEW);
const stW = p => ST_NEW && p.w2 != null ? p.w2 : p.w;
const ST_BANDS = [[75, 'Stable', '#6FB787'], [60, 'Uneasy', '#D9C25A'], [45, 'Restless', '#E0914A'], [0, 'Volatile', '#D9534F']];
const stBand = v => ST_BANDS.find(b => v >= b[0]) || ST_BANDS[ST_BANDS.length - 1];

const s5RadCache = new Map();
/* Share of each nation's people who hold a radical ideology (socialist, communist, radical), from the province ideology layer. */
function s5Radical(date) {
  if (s5RadCache.has(date)) return s5RadCache.get(date);
  if (MAP) mapDecoded();
  const flat = (MAP && MAP.provinceIdeology || {})[date], n = (MAP && MAP.ideologyCount) || 0, d = MAP ? mapProvinceData(date) : null;
  let out = null;
  if (flat && flat.length && n >= 8 && d) {
    const own = (mapOwners[date] || {own: new Map()}).own, acc = new Map();
    for (let i = 0; i + n < flat.length; i += n + 1) {
      const pid = flat[i], o = own.get(pid); if (o === undefined) continue;
      const j = d.at.get(pid), w = j === undefined ? 1 : d.size[j];
      const sh = (flat[i + 1] + flat[i + 2] + flat[i + 5] + flat[i + 6] + flat[i + 8]) / 1000;
      const tag = MAP.tags[o], a = acc.get(tag) || [0, 0]; a[0] += sh * w; a[1] += w; acc.set(tag, a);
    }
    out = new Map([...acc].map(([t, a]) => [t, a[1] > 0 ? a[0] / a[1] * 100 : null]));
  }
  s5RadCache.set(date, out);
  return out;
}
const s5WarCache = new Map();
/* the tags that are party to a war at a save (a war counts from its start to its end) */
function s5AtWar(date) {
  if (s5WarCache.has(date)) return s5WarCache.get(date);
  const k = mkDK(date), set = new Set();
  for (const w of (DATA.wars || [])) {
    if (mkDK(w.start) > k || (w.end && mkDK(w.end) < k)) continue;
    (w.attackers || []).concat(w.defenders || []).forEach(t => set.add(t));
  }
  s5WarCache.set(date, set);
  return set;
}
const s5StabCache = new Map();
function s5Stability(date) {
  if (s5StabCache.has(date)) return s5StabCache.get(date);
  ST_NEW = stNew();
  const rad = s5Radical(date), war = s5AtWar(date), rows = [];
  for (const r0 of s5Rows(date).rows) {
    if (r0.pop < S5_MIN_POP) continue;
    const r = {tag: r0.tag, name: r0.name, pop: r0.pop, date, mil: r0.mil, con: r0.con, life: r0.life, starv: r0.starv, acc: r0.acc,
      rad: rad ? (rad.get(r0.tag) == null ? null : rad.get(r0.tag)) : null, atWar: war.has(r0.tag), gp: false,
      plur: ST_NEW ? s5Ser(r0.tag, 'plurality', date) : null, wexh: ST_NEW ? s5Ser(r0.tag, 'war_exhaustion', date) : null};
    let wsum = 0, lost = 0; r.lost = {}; r.stress = {};
    for (const p of stParts()) {
      if (p.k === 'rad' && r.rad == null) continue;
      if (p.k !== 'war' && p.k !== 'rad' && r[p.k === 'minor' ? 'acc' : p.k] == null) continue;
      const s = p.scale(r), w = stW(p); r.stress[p.k] = s; wsum += w; r.lost[p.k] = s * w; lost += s * w;
    }
    // a missing factor does not count for or against: the others are scaled up to a full 100
    const k = wsum > 0 ? 100 / wsum : 1;
    for (const key in r.lost) r.lost[key] *= k;
    r.idx = s5Clamp(100 - lost * k, 0, 100);
    r.band = stBand(r.idx);
    r.partial = wsum < 100;
    rows.push(r);
  }
  const gp = new Set(ctGP(date));
  rows.forEach(r => { r.gp = gp.has(r.tag); });
  rows.sort((a, b) => a.idx - b.idx);
  const out = {rows, byTag: new Map(rows.map(r => [r.tag, r])), haveRad: !!rad};
  s5StabCache.set(date, out);
  return out;
}

function stInit() {
  stb.date = DATA.lastDate;
  const bar = mkId('stbar');
  s5DateBar(bar, stb, 'stsave', () => stDraw());
  bar.append(s5Segs(ST_VIEWS, stb.view, v => { stb.view = v; stb.find = ''; stDraw(); }, 'Stability views'));
  stb.tag = (typeof PLAYER_TAGS !== 'undefined' && PLAYER_TAGS.find(t => (s5Ser(t, 'provinces', stb.date) || 0) > 0)) || ctGP(stb.date)[0] || DATA.tags[0];
  stDraw();
}
function stDraw() {
  const body = mkId('stbody'); body.replaceChildren();
  mkId('stwho').textContent = (ST_VIEWS.find(v => v[0] === stb.view) || [])[1] + ' · ' + stb.date;
  if (stb.sync) stb.sync();
  if (!DATA.facts[stb.date]) { body.append(s5Note('No data for this save.')); return; }
  ({rank: stRank, nation: stNation, states: stStates})[stb.view](body);
}
function stMissing() {
  ST_NEW = stNew();
  if (ST_NEW) return s5Missing('Not in the index yet: ruling party, political and social reforms and rebel activity.',
    'The report does not carry them. The save does (each country block has ruling_party and its reform values, and the rebels sit in the province data), so once the scanner reads them they can be added as further factors. The index counts militancy, consciousness, unmet needs, starvation, minorities, radical ideologies, war, plurality and war exhaustion.');
  return s5Missing('Not in the index yet: plurality, war exhaustion, ruling party, reforms and rebel activity.',
    'This report was built by a scanner that does not export them. The save has them all, and the newer scanner carries plurality and war exhaustion into the report, so building it again adds those two as factors. Until then the index counts militancy, consciousness, unmet needs, starvation, minorities, radical ideologies and war.');
}
const stHow = () => s5Note('How the index is worked out (this report’s own estimate, not a game figure): start from 100 and take off, for each factor, its weight times how bad it is on a 0–1 scale: ' +
  stParts().map(p => `${p.label} (up to ${stW(p)} points: ${p.what})`).join('; ') + '. 75 and over is Stable, 60–75 Uneasy, 45–60 Restless, under 45 Volatile. Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out. Where a factor is missing (no map for radical ideologies, no figure for a nation) it is dropped and the rest scaled up to a full 100.');
function stOpen(r) { stb.tag = r.tag; stb.view = 'nation'; stbBarSync(); stDraw(); window.scrollTo(0, 0); }
function stbBarSync() { document.querySelectorAll('#stbar .segments [data-k]').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === stb.view)); }

function stRank(body) {
  const date = stb.date, sx = s5Stability(date), rows = sx.rows;
  if (!rows.length) { body.append(s5Note('Nothing to rank in this save.')); return; }
  const cnt = ST_BANDS.map(b => [b[1], rows.filter(r => r.band[1] === b[1]).length]);
  const avg = rows.reduce((s, r) => s + r.idx * r.pop, 0) / rows.reduce((s, r) => s + r.pop, 0);
  const big = rows.filter(r => r.pop >= 5e6);
  const worstBig = [...big].sort((a, b) => a.idx - b.idx)[0], gpRows = rows.filter(r => r.gp);
  body.append(s5Tiles([
    ['World, weighted by people', avg.toFixed(0), stBand(avg)[1]],
    ['Least stable nation', rows[0].name, rows[0].idx.toFixed(0) + ' · ' + rows[0].band[1]],
    ['Least stable of 5 million or more', worstBig ? worstBig.name : '—', worstBig ? worstBig.idx.toFixed(0) + ' · ' + worstBig.band[1] : ''],
    ['Great Powers', gpRows.length ? (gpRows.reduce((s, r) => s + r.idx, 0) / gpRows.length).toFixed(0) : '—', gpRows.length ? 'average · least stable: ' + [...gpRows].sort((a, b) => a.idx - b.idx)[0].name : ''],
    ['By band', cnt.map(c => c[1]).join(' / '), cnt.map(c => c[0]).join(' / ')]]));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Chart'}),
    s5Select([['volatile', 'Least stable first'], ['stable', 'Most stable first'], ['big', 'Least stable of the big (5 million or more)'], ['gp', 'Great Powers']], stb.order, v => { stb.order = v; stDraw(); }, 'Order'),
    s5Find(v => { stb.find = v; drawTable(); }, 'filter the table', stb.find)));
  let list = [...rows];
  if (stb.order === 'stable') list.reverse(); else if (stb.order === 'big') list = list.filter(r => r.pop >= 5e6); else if (stb.order === 'gp') list = list.filter(r => r.gp);
  list = list.slice(0, 22);
  const defs = stParts().map(p => ({label: p.label, colour: p.colour}));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Stability index and what costs it points'});
  body.append(econH('figure', null, svg));
  // bars show the points LOST, so a longer bar is a less stable nation; the label gives the index
  s5Stack(svg, list.map(r => ({label: r.name, tag: r.tag, date, key: r.tag, total: 100 - r.idx, idx: r.idx, parts: stParts().map(p => r.lost[p.k] || 0)})), defs, v => (100 - v).toFixed(0), r => stOpen({tag: r.key}));
  body.append(s5Legend(defs));
  body.append(s5Note('Each bar is the points a nation has lost from a perfect 100, cut into the factors that took them; the number at its end is its stability index. Click a nation to follow it through the campaign.'));
  body.append(stMissing(), stHow());
  const th = econH('div', {id: 'sttable'}); body.append(th);
  const st = indSort('st', {key: 'idx', dir: 1});
  const cols = [{key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)},
    {key: 'idx', label: 'Stability', num: true, cell: r => { const s = econH('span', {text: r.idx.toFixed(0) + ' · ' + r.band[1]}); s.style.color = r.band[2]; return s; }},
    ...stParts().map(p => ({key: p.k === 'minor' ? 'acc' : p.k, label: p.label, num: true, title: p.what,
      cell: r => econH('span', {text: p.k === 'rad' && r.rad == null ? '—' : p.raw(r)})})),
    {key: 'pop', label: 'People', num: true, fmt: s5Int}];
  function drawTable() {
    const f = stb.find, l = f ? rows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, l, st, stOpen, drawTable, 300);
  }
  drawTable();
}

function stNation(body) {
  const date = stb.date, sx = s5Stability(date);
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, stb.tag, v => { stb.tag = v; stDraw(); })));
  const r = sx.byTag.get(stb.tag);
  const trend = [], world = [];
  DATA.dates.forEach(d => {
    const s = s5Stability(d), me = s.byTag.get(stb.tag);
    if (me) trend.push({x: s5Yr(d), y: me.idx, d, r: me});
    if (s.rows.length) world.push({x: s5Yr(d), y: s.rows.reduce((a, q) => a + q.idx * q.pop, 0) / s.rows.reduce((a, q) => a + q.pop, 0), d});
  });
  if (!r) {
    body.append(s5Note(nameOf(stb.tag, date) + ' is not in this save, or has under ' + (S5_MIN_POP / 1000) + ',000 people.' + (trend.length ? ' It is in the index between ' + trend[0].d + ' and ' + trend[trend.length - 1].d + '.' : '')));
    if (trend.length) body.append(econH('button', {type: 'button', text: 'Go to ' + trend[trend.length - 1].d, onclick: () => { stb.date = trend[trend.length - 1].d; stDraw(); }}));
    return;
  }
  const place = sx.rows.findIndex(q => q.tag === stb.tag) + 1;
  const flag = nationFlag(stb.tag); flag.classList.add('ct-flag');
  body.append(econH('div', {class: 'ct-head'}, flag, econH('div', {class: 'ct-title'}, econH('h2', {text: nameOf(stb.tag, date)}),
    econH('p', {class: 'econ-sub', text: `Stability ${r.idx.toFixed(0)} · ${r.band[1]} · ${s5Ord(place)} least stable of ${sx.rows.length}`}))));
  body.append(s5Tiles(stParts().map(p => [p.label, p.k === 'rad' && r.rad == null ? '—' : p.raw(r), p.k === 'rad' && r.rad == null ? 'needs the map' : '-' + (r.lost[p.k] || 0).toFixed(0) + ' points'])));
  const defs = stParts().map(p => ({label: p.label, colour: p.colour}));
  const svg = el('svg', {viewBox: '0 0 1000 120', class: 'ct-svg', role: 'img', 'aria-label': 'Where the points went'});
  const mix = econH('div', {class: 's5-mix'});
  stParts().forEach(p => { const v = r.lost[p.k] || 0; if (v <= 0) return; const s = econH('span', {title: p.label + ' −' + v.toFixed(1), text: v >= 6 ? p.label : ''}); s.style.width = v + '%'; s.style.background = p.colour; mix.append(s); });
  const kept = econH('span', {title: 'Kept: ' + r.idx.toFixed(0), text: 'Stability ' + r.idx.toFixed(0)}); kept.style.width = r.idx + '%'; kept.style.background = r.band[2]; mix.append(kept);
  body.append(econH('h3', {class: 's5-h3', text: 'Where the points went'}), mix, s5Legend(defs));
  if (trend.length > 1) {
    body.append(econH('h3', {class: 's5-h3', text: 'Through the campaign'}));
    body.append(s5Lines([{name: nameOf(stb.tag, date), colour: colourFor(stb.tag), pts: trend, w: 2.6}, {name: 'World', colour: '#9AA7B5', pts: world, w: 1.6}],
      {min: 0, max: 100, fmt: v => String(Math.round(v)), mark: s5Yr(date), label: 'Stability index', onPoint: (s, p) => { stb.date = p.d; stDraw(); }}));
    // what moved it
    const sl = stParts().map(p => ({name: p.label, colour: p.colour, pts: trend.map(t => ({x: t.x, y: t.r.lost[p.k] || 0, d: t.d}))}));
    body.append(econH('h3', {class: 's5-h3', text: 'Points lost, by factor'}));
    body.append(s5Lines(sl.filter(s => s.pts.some(p => p.y > 0.5)), {min: 0, fmt: v => v.toFixed(0), mark: s5Yr(date), label: 'Points lost by factor', onPoint: (s, p) => { stb.date = p.d; stDraw(); }}));
  }
  const sts = s5StatesOf(date, stb.tag).filter(g => g.rad != null).sort((a, b) => b.rad - a.rad).slice(0, 8);
  if (sts.length) {
    body.append(econH('h3', {class: 's5-h3', text: 'Its most volatile states'}));
    const th = econH('div'); body.append(th);
    const st = indSort('stn', {key: 'rad', dir: -1});
    const rows = sts.map(g => ({name: g.name, rad: g.rad * 100, pop: g.pop, lit: indLit(g.lit), lead: g.lead ? (MAP_IDEOLOGY[g.lead] || ['?'])[0] : '—'}));
    const draw = () => s5Table(th, [{key: 'name', label: 'State'}, {key: 'rad', label: 'Radical share', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'lead', label: 'Largest ideology'},
      {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)}], rows, st, null, draw);
    draw();
  }
  body.append(econH('div', {class: 'ct-actions'}, econH('button', {type: 'button', text: 'Country page →', onclick: () => openCountry(stb.tag, date)})));
  body.append(stMissing(), stHow());
}

function stStates(body) {
  const date = stb.date, sx = s5States(date);
  if (!sx.haveLayers || !sx.haveIdeo) { body.append(s5Missing('No ideology map in this report.', 'The most volatile states are found from what each state’s people believe, which the scanner stores with the map. Build the report with the mod folder and this view fills in.')); return; }
  const all = sx.states.filter(g => g.rad != null && g.pop >= 20000);
  const rows = all.map(g => ({g, name: g.name, owner: g.owner, tag: g.owner, nation: nameOf(g.owner, date), rad: g.rad * 100, soc: ((g.shares[4] || 0)) * 100, com: (g.shares[5] || 0) * 100, radi: (g.shares[7] || 0) * 100,
    lead: g.lead ? (MAP_IDEOLOGY[g.lead] || ['?'])[0] : '—', pop: g.pop, lit: indLit(g.lit), minority: (1 - g.cultureShare) * 100, perK: g.perK}));
  const worst = [...rows].sort((a, b) => b.rad - a.rad)[0];
  const radPeople = rows.reduce((s, r) => s + r.rad / 100 * r.pop, 0), people = rows.reduce((s, r) => s + r.pop, 0);
  body.append(s5Tiles([
    ['Most radical state', worst ? worst.name : '—', worst ? worst.nation + ' · ' + worst.rad.toFixed(0) + '% radical' : ''],
    ['Radical people in the world', s5Big(radPeople), s5Pct(people ? radPeople / people * 100 : null) + ' of those counted'],
    ['States over a quarter radical', String(rows.filter(r => r.rad >= 25).length), 'of ' + rows.length + ' states with 20,000 people or more']]));
  const owners = [...new Set(rows.map(r => r.owner))].sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5Select([['', 'All nations'], ...owners.map(t => [t, nameOf(t, date)])], stb.nat, v => { stb.nat = v; stDraw(); }, 'Nation'),
    s5Find(v => { stb.find = v; drawTable(); }, 'filter by state or nation', stb.find),
    econH('button', {type: 'button', text: 'Ideology on the world map', onclick: () => s5ShowOnMap('p:ideology', date)})));
  body.append(s5Note('The report has militancy for whole nations, not for provinces, so volatility here is read from what a state’s people believe: the share who are socialists, communists or radicals, the pops that rebel and push for reforms. Rebel strength per province is not in the report.'));
  const th = econH('div', {id: 'sttable'}); body.append(th);
  const st = indSort('sts', {key: 'rad', dir: -1});
  const cols = [{key: 'name', label: 'State'}, {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'rad', label: 'Radical share', num: true, fmt: v => v.toFixed(1) + '%', title: 'Socialists, communists and radicals together'},
    {key: 'soc', label: 'Socialist', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'com', label: 'Communist', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'radi', label: 'Radical', num: true, fmt: v => v.toFixed(1) + '%'},
    {key: 'lead', label: 'Largest ideology'}, {key: 'minority', label: 'Outside main culture', num: true, fmt: v => v.toFixed(0) + '%', title: 'Share of the state’s people not of its largest culture'},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)}];
  function drawTable() {
    const f = stb.find;
    let l = rows.filter(r => !stb.nat || r.owner === stb.nat);
    if (f) l = l.filter(r => r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f));
    s5Table(th, cols, l, st, r => openCountry(r.owner, date), drawTable, 250);
  }
  drawTable();
}
