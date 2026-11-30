/* =============== COUNTRIES: one page for each nation =============== */
const ct = {tag: null, date: null};
const ctIdx = date => DATA.dates.indexOf(date);
const ctFact = (tag, date) => (DATA.facts[date] || {})[tag] || {};
const ctGP = date => ((DATA.greatPowers || {})[date] || []).map(e => Array.isArray(e) ? e[0] : e);
const ctRank = (rows, key, tag) => econPlaces(rows, key).get(tag);

/* the saves a nation holds land in, first to last */
function ctSpan(tag) {
  let a = null, b = null;
  for (const d of DATA.dates) if ((ctFact(tag, d).provinces || 0) > 0) { if (!a) a = d; b = d; }
  return a ? [a, b] : null;
}
function ctNearest(tag, date) {
  const here = (ctFact(tag, date).provinces || 0) > 0;
  if (here) return date;
  const at = ctIdx(date); let best = null;
  DATA.dates.forEach((d, i) => { if ((ctFact(tag, d).provinces || 0) > 0 && (best === null || Math.abs(i - at) < Math.abs(best - at))) best = i; });
  return best === null ? date : DATA.dates[best];
}

/* a small line chart of one figure across every save, with the chosen save marked; click to move there */
function ctChart(title, getter, fmt, colour) {
  const pts = [];
  DATA.dates.forEach((d, i) => { const v = getter(d, i); if (typeof v === 'number' && isFinite(v)) pts.push({d, i, y: +DATA.years[i], v}); });
  const box = econH('div', {class: 'ib econ-box ct-chart'});
  const now = pts.find(p => p.d === ct.date);
  box.append(econH('div', {class: 'ibtitle', text: title + (now ? ' · ' + fmt(now.v) : '')}));
  if (pts.length < 2) { box.append(econH('p', {class: 'note ct-pad', text: 'Not enough saves to draw a line.'})); return box; }
  const W2 = 420, H2 = 130, L = 10, R = 10, T = 16, B = 22;
  const y0 = pts[0].y, y1 = pts[pts.length - 1].y;
  let lo = Math.min(...pts.map(p => p.v)), hi = Math.max(...pts.map(p => p.v));
  if (lo > 0 && lo < hi * 0.6) lo = 0;
  if (hi === lo) hi = lo + 1;
  const X = y => L + (y1 === y0 ? .5 : (y - y0) / (y1 - y0)) * (W2 - L - R), Y = v => T + (1 - (v - lo) / (hi - lo)) * (H2 - T - B);
  const svg = el('svg', {viewBox: `0 0 ${W2} ${H2}`, class: 'ct-svg', role: 'img', 'aria-label': title});
  const line = pts.map((p, k) => (k ? 'L' : 'M') + X(p.y).toFixed(1) + ' ' + Y(p.v).toFixed(1)).join('');
  svg.append(el('path', {d: line + `L${X(y1).toFixed(1)} ${H2 - B}L${X(y0).toFixed(1)} ${H2 - B}Z`, fill: colour, opacity: .16}));
  svg.append(el('path', {d: line, fill: 'none', stroke: colour, 'stroke-width': 1.8}));
  svg.append(el('line', {x1: L, x2: W2 - R, y1: H2 - B, y2: H2 - B, class: 'ct-axis'}));
  const t1 = el('text', {x: L, y: H2 - 6, class: 'ct-dim', 'font-size': 11}); t1.textContent = String(Math.floor(y0)); svg.append(t1);
  const t2 = el('text', {x: W2 - R, y: H2 - 6, class: 'ct-dim', 'font-size': 11, 'text-anchor': 'end'}); t2.textContent = String(Math.floor(y1)); svg.append(t2);
  const t3 = el('text', {x: L, y: 11, class: 'ct-dim', 'font-size': 11}); t3.textContent = 'peak ' + fmt(Math.max(...pts.map(p => p.v))); svg.append(t3);
  if (now) {
    svg.append(el('line', {x1: X(now.y), x2: X(now.y), y1: T - 4, y2: H2 - B, class: 'ct-now'}));
    svg.append(el('circle', {cx: X(now.y), cy: Y(now.v), r: 3.5, fill: colour, stroke: '#fff', 'stroke-width': 1}));
  }
  const step = (W2 - L - R) / Math.max(1, pts.length - 1);
  pts.forEach(p => {
    const hit = el('rect', {x: X(p.y) - step / 2, y: T - 4, width: step, height: H2 - T - B + 4, fill: 'transparent', class: 'ct-hit'});
    const tt = el('title'); tt.textContent = `${p.d} · ${fmt(p.v)}`; hit.append(tt);
    hit.onclick = () => { ct.date = p.d; ctSync(); ctRender(); };
    svg.append(hit);
  });
  box.append(svg);
  return box;
}

function ctTile(label, value, sub, cls) {
  return econH('div', null, econH('div', {class: 'tb-label', text: label}),
    econH('div', {class: 'military-stat ' + (cls || ''), text: value == null ? '—' : value}),
    sub ? econH('div', {class: 'ct-sub', text: sub}) : null);
}
const ctPlace = (n, of) => n ? '#' + n + ' of ' + of : null;
const ctBarRow = (label, v, total, colour, extra) => {
  const row = econH('div', {class: 'ct-barrow'}, econH('span', {class: 'ct-bl', text: label}),
    econH('span', {class: 'ct-bt'}, econH('i')), econH('span', {class: 'ct-bv', text: extra}));
  row.querySelector('i').style.cssText = `width:${total > 0 ? Math.max(.5, v / total * 100) : 0}%;background:${colour}`;
  return row;
};
const ctBox = (title, ...kids) => econSection(title, ...kids);
const ctDl = rows => econDl(rows.filter(r => r[1] != null && r[1] !== ''));
const ctLink = (text, fn) => econH('button', {type: 'button', class: 'ct-link', text, onclick: fn});

/* ---- the jumps to the other tabs ---- */
function ctGoEconomy(tag, date) {
  const s = mkId('econsave'); s.value = date; econ.date = date; econ.page = 0; econ.stack = [];
  selectTab('tab-economy'); econRender(); econOpen('country', tag);
}
function ctGoMilitary(tag, date) {
  mkSetView('ledger');
  fleetSave.value = date; milPicker.refresh();
  militaryCountry = tag; overviewBranch = 'army';
  milPicker.set([...new Set([...milTags, tag])]);
  document.getElementById('overview-army').click();
  selectTab('tab-military'); refreshMilitaryCountry();
}
function ctGoTech(tag, date) {
  const ts = mkId('techsave'), tt = mkId('techtag'); if (!ts || !tt) return;
  ts.value = date; if (ts.onchange) ts.onchange();
  tt.value = tag; if (tt.onchange) tt.onchange();
  selectTab('tab-tech');
}
function ctGoPopulation(tag, date) {
  if ([...popSave.options].some(o => o.value === date)) popSave.value = date;
  selectTab('tab-pops'); drawPopTable(); openPopulationCountry(tag);
}
function ctGoRank(tag, date, branch) {
  mkId('rksave').value = date; mk.branch = branch; mk.st = {key: branch === 'army' ? 'men' : 'ships', dir: -1}; mk.last = {...mk.st};
  mk.metric = MK_METRICS[branch][0][0]; mk.q = ''; mkId('rkfind').value = '';
  selectTab('tab-military'); mkSetView('rank');
}

/* ---- the page ---- */
function ctRender() {
  const host = mkId('ctpage'); host.replaceChildren();
  const tag = ct.tag, date = ct.date, i = ctIdx(date), f = ctFact(tag, date);
  const eco = econData(date), r = eco.byTag.get(tag), world = eco.world;
  const S = key => ctSerOf(tag, key, i);
  const prev = i > 0 ? ctSerOf(tag, 'total_pop', i - 1) : null;
  const present = (f.provinces || 0) > 0 && r;
  const span = ctSpan(tag);
  mkId('ctwho').textContent = nameOf(tag, date);
  const head = econH('div', {class: 'ct-head'});
  const flag = nationFlag(tag); flag.classList.add('ct-flag');
  const title = econH('div', {class: 'ct-title'});
  const h = econH('h2', {text: nameOf(tag, date)}); h.style.color = colourFor(tag);
  const gov = econGovernment(tag, date), pc = f.primary_culture;
  const sub = econH('div', {class: 'econ-sub'});
  sub.innerHTML = [gov ? `<b>${gov}</b>` : '', pc ? `${cultureName(pc)} nation` : '', tag, date].filter(Boolean).join(' &middot; ');
  title.append(h, sub);
  head.append(flag, title);
  // badges
  const badges = econH('div', {class: 'ct-badges'});
  const gps = ctGP(date), gpAt = gps.indexOf(tag);
  if (gpAt >= 0) badges.append(econH('span', {class: 'ct-badge gp', text: 'Great Power · #' + (gpAt + 1)}));
  else if (present) badges.append(econH('span', {class: 'ct-badge', text: 'Not a Great Power'}));
  if (isPlayer(tag) && f.is_player) badges.append(econH('span', {class: 'ct-badge', text: 'Player nation'}));
  const rel = present && MAP && MAP.subjects ? ctRelations(tag, date) : {over: null, subjects: []};
  if (rel.over) badges.append(econH('span', {class: 'ct-badge', text: POP_SUBJECT_KINDS[rel.over.kind] + ' of ' + nameOf(rel.over.tag, date)}));
  else if (present) badges.append(econH('span', {class: 'ct-badge', text: 'Independent'}));
  if (rel.subjects.length) badges.append(econH('span', {class: 'ct-badge', text: rel.subjects.length + (rel.subjects.length === 1 ? ' subject' : ' subjects')}));
  if (f.is_mobilized) badges.append(econH('span', {class: 'ct-badge war', text: 'Mobilized'}));
  title.append(badges);
  head.append(econH('div', {class: 'ct-jumps'},
    ctLink('Economy', () => ctGoEconomy(tag, date)), ctLink('Military', () => ctGoMilitary(tag, date)),
    ctLink('Technology', () => ctGoTech(tag, date)), ctLink('Population map', () => ctGoPopulation(tag, date)),
    ctLink('Trends', () => { nationsPicker.set([tag]); selectTab('tab-compare'); showCompareView('trends'); })));
  host.append(head);
  if (!present) {
    const near = ctNearest(tag, date);
    host.append(econH('p', {class: 'note', text: nameOf(tag, date) + ' holds no land in the ' + date + ' save.' + (span ? ` It does between ${span[0]} and ${span[1]}.` : ' It holds none in any save.')}));
    if (span && near !== date) host.append(ctLink('Go to the ' + near + ' save', () => { ct.date = near; ctSync(); ctRender(); }));
    return;
  }
  const army = mkRows(date), mr = army.rows.find(x => x.tag === tag) || {};
  const n = eco.rows.length, N = army.rows.length;
  // tiles
  const lit = r.literacy == null ? null : r.literacy * 100;
  const litRank = ctRank(eco.rows.filter(x => x.literacy != null), 'literacy', tag);
  host.append(econH('div', {class: 'military-strength-strip econ-strip ct-tiles'},
    ctTile('Population', econNum(r.pop), ctPlace(ctRank(eco.rows, 'pop', tag), n)),
    ctTile('Literacy', lit == null ? null : lit.toFixed(1) + '%', ctPlace(litRank, n)),
    ctTile('Prestige', econNum(r.prestige), ctPlace(ctRank(eco.rows, 'prestige', tag), n)),
    ctTile('GDP · estimated', econMoney(r.gdp), ctPlace(ctRank(eco.rows, 'gdp', tag), n)),
    ctTile('GDP per capita', econMoneyPc(r.gdppc), ctPlace(ctRank(eco.rows.filter(x => x.pop >= 250000), 'gdppc', tag), n) ),
    ctTile('Industry', econNum(f.factory_levels || 0) + ' levels', ctPlace(ctRank(eco.rows.map(x => ({tag: x.tag, v: (ctFact(x.tag, date).factory_levels || 0)})), 'v', tag), n)),
    ctTile('Soldiers', mkInt(mr.men), ctPlace(mr.men > 0 ? ctRank(army.rows, 'men', tag) : null, N)),
    ctTile('Fleet', mkInt(mr.ships) + ' ships', ctPlace(mr.ships > 0 ? ctRank(army.rows, 'ships', tag) : null, N)),
    ctTile('Technologies', econNum(r.techs), ctPlace(ctRank(eco.rows, 'techs', tag), n))));
  /* government and standing */
  const govRows = [['Government', gov || null], ['Great Power status', gpAt >= 0 ? 'Great Power, rank ' + (gpAt + 1) : 'Not among the eight Great Powers'],
    ['Primary culture', pc ? cultureName(pc) : null], ['Accepted cultures', f.accepted_pct == null ? null : f.accepted_pct.toFixed(1) + '% of people'],
    ['Prestige', econNum(r.prestige)], ['Infamy', S('infamy') == null ? null : S('infamy').toFixed(1)],
    ['Average militancy', f.avg_militancy == null ? null : f.avg_militancy.toFixed(2)], ['Average consciousness', f.avg_consciousness == null ? null : f.avg_consciousness.toFixed(2)],
    ['Provinces', econNum(f.provinces || 0)], ['In saves', span ? span[0] + ' – ' + span[1] : null]];
  const changes = ctGovHistory(tag), gpRuns = ctGPHistory(tag);
  const govBox = ctBox('Government and standing', ctDl(govRows),
    changes.length > 1 ? econH('div', null, econH('h3', {class: 'mk-h', text: 'Governments through the campaign'}),
      econH('ul', {class: 'ct-list'}, ...changes.slice(-10).map(c => econH('li', null, econH('b', {text: c.date.split('.')[0]}), ' ' + c.name)))) : null,
    gpRuns ? econH('p', {class: 'note', text: gpRuns}) : null,
    ctNames(tag),
    econH('p', {class: 'note', text: 'Ruling party and the reforms passed are not stored in this report yet.'}));
  /* population */
  const cultures = ((DATA.cultures[tag] || {})[date] || []).slice(0, 8), poptot = r.pop;
  const types = Object.entries((DATA.pops[tag] || {})[date] || {}).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, 8);
  const strata = [['Poor', S('pop_poor'), '#B5473A'], ['Middle', S('pop_middle'), '#E7C464'], ['Rich', S('pop_rich'), '#7FB069']].filter(s => s[1] > 0);
  const stTot = strata.reduce((s, x) => s + x[1], 0);
  const popBox = ctBox('Population', ctDl([['People', econNum(r.pop)], ['Without colonies', f.pop_noncolonial == null ? null : econNum(f.pop_noncolonial)],
    ['Literacy', lit == null ? null : lit.toFixed(1) + '%'], ['Starving', f.starving_pct == null ? null : f.starving_pct.toFixed(2) + '%'],
    ['Life needs unmet', f.life_unmet_pct == null ? null : f.life_unmet_pct.toFixed(1) + '%'], ['Since the previous save', prev ? ((r.pop - prev) >= 0 ? '+' : '−') + econNum(Math.abs(r.pop - prev)) + ' (' + ((r.pop / prev - 1) * 100).toFixed(2) + '%)' : null]]),
    cultures.length ? econH('h3', {class: 'mk-h', text: 'Cultures'}) : null,
    ...cultures.map(c => ctBarRow(cultureName(c[0]) + (c[2] ? ' ✓' : ''), c[1], poptot, c[2] ? '#7FB069' : '#B08D3F', `${econNum(c[1])} · ${(c[1] / poptot * 100).toFixed(1)}%`)),
    cultures.length ? econH('p', {class: 'note', text: '✓ marks an accepted culture.'}) : null,
    types.length ? econH('h3', {class: 'mk-h', text: 'Occupations'}) : null,
    ...types.map(([t, v]) => ctBarRow(gameName(t), v, poptot, seriesColour(DATA.popTypes.indexOf(t)), `${econNum(v)} · ${(v / poptot * 100).toFixed(1)}%`)),
    stTot > 0 ? econH('h3', {class: 'mk-h', text: 'Wealth'}) : null,
    ...strata.map(s => ctBarRow(s[0], s[1], stTot, s[2], `${(s[1] / stTot * 100).toFixed(1)}%`)));
  /* economy */
  const fi = r.output > 0 ? r.factory / r.output * 100 : 0;
  const split = econH('div', {class: 'econ-split'}, econH('span'), econH('span'));
  split.children[0].style.cssText = `width:${fi}%;background:#E7C464`; split.children[1].style.cssText = `width:${r.output > 0 ? 100 - fi : 0}%;background:#7FB069`;
  const ecoBox = ctBox('Economy', ctDl([['GDP (estimated, 1990 $)', econMoney(r.gdp)], ['GDP per capita', econMoneyPc(r.gdppc)],
    ['Share of world GDP', r.gdpShare.toFixed(2) + '%'], ['Game output', econNum(r.output)], ['Output per capita', r.pc.toFixed(3)],
    ['Treasury', econNum(r.treasury)], ['Daily income', econNum(r.income)], ['Daily expenses', econNum(r.expenses)],
    ['Daily balance', econSigned(r.balance), r.balance > 0 ? 'up' : r.balance < 0 ? 'down' : ''],
    ['Factories', econNum(r.factories) + ' (' + econNum(f.factory_levels || 0) + ' levels)'], ['Railways', S('railroad_levels') == null ? null : econNum(S('railroad_levels')) + ' levels']]),
    econH('h3', {class: 'mk-h', text: 'Where the output comes from'}), split,
    econH('div', {class: 'econ-splitrow'}, econH('span', {text: 'Industrial (factories)'}), econH('span', {class: 'mono', text: `${econNum(r.factory)} · ${fi.toFixed(1)}%`})),
    econH('div', {class: 'econ-splitrow'}, econH('span', {text: 'Agricultural (RGOs)'}), econH('span', {class: 'mono', text: `${econNum(r.rgo)} · ${(r.output > 0 ? 100 - fi : 0).toFixed(1)}%`})),
    econH('p', {class: 'note', text: 'Dollar figures are an estimate in 1990 international dollars (see the Economy tab).'}));
  /* military */
  const types2 = Object.entries(mr.types || {}).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  const ships = Object.entries(mr.counts || {}).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  const cmds = mkCommanders(date).filter(c => c.tag === tag).sort((a, b) => b.battles - a.battles).slice(0, 5);
  const milBox = ctBox('Military', ctDl([['Soldiers under arms', mkInt(mr.men)], ['Brigades', mkInt(mr.brigades)], ['Average strength', mr.strength == null ? null : mkPct(mr.strength, 0)],
    ['Soldiers per 1,000 people', mkOne(mr.per1000)], ['Mobilizable population', mkInt(mr.pool)], ['Potential soldiers', mkInt(mr.potential)],
    ['Ships', mkInt(mr.ships)], ['Naval bases', mr.bases == null ? null : econNum(mr.bases) + ' levels, ' + econNum(S('ports') || 0) + ' ports'], ['Fleet power', mr.power == null ? null : fmtPower(mr.power)],
    ['Army / naval techs', (mr.armyTechs == null ? '—' : mr.armyTechs) + ' / ' + (mr.navyTechs == null ? '—' : mr.navyTechs)]]),
    types2.length ? econH('h3', {class: 'mk-h', text: 'Army by unit type'}) : null,
    ...types2.map(([t, v]) => ctBarRow(gameName(t), v, mr.men, mkTypeColourFor('army', t), `${mkInt(v)} · ${(v / mr.men * 100).toFixed(1)}%`)),
    ships.length ? econH('h3', {class: 'mk-h', text: 'Fleet'}) : null,
    ...ships.map(([t, v]) => ctBarRow(gameName(t), v, mr.ships, mkTypeColourFor('navy', t), mkInt(v))),
    cmds.length ? econH('h3', {class: 'mk-h', text: 'Commanders on record'}) : null,
    cmds.length ? econH('ul', {class: 'ct-list'}, ...cmds.map(c => econH('li', null, econH('b', {text: c.name}), ` ${c.sea ? 'admiral' : 'general'} · ${c.battles} battle${c.battles === 1 ? '' : 's'}, ${c.wins} won`))) : null,
    econH('div', {class: 'ct-actions'}, ctLink('Military dossier', () => ctGoMilitary(tag, date)), ctLink('Rank against the world', () => ctGoRank(tag, date, 'army'))));
  /* technology */
  const have = techResearched(tag, date);
  const cats = TECH ? Object.keys(TECH.tree) : [];
  const techRows = cats.map(cat => {
    const list = TECH.tree[cat].flatMap(g => g.techs).filter(t => mkTechKeyIdx.has(t.key));
    return [(TECH.categories || {})[cat] || econTitle(cat), list.filter(t => have.has(t.key)).length, list.length, cat];
  });
  const recent = [];
  if (TECH) {
    const first = mkTechFirst(tag), since = i - 4;                  // about two years of saves
    for (const [idx, d] of first) { const k = ctIdx(d); if (k > since && k <= i && k > 0) recent.push([DATA.techOrder[idx], d]); }
  }
  const nameOfTech = key => { for (const cat of cats) for (const g of TECH.tree[cat]) { const t = g.techs.find(x => x.key === key); if (t) return t.name || gameName(key); } return gameName(key); };
  const techBox = ctBox('Technology', ctDl([['Technologies', econNum(r.techs)], ['Army', mr.armyTechs == null ? null : String(mr.armyTechs)], ['Navy', mr.navyTechs == null ? null : String(mr.navyTechs)]]),
    ...techRows.map(([label, n2, tot, cat]) => ctBarRow(label, n2, tot, seriesColour(cats.indexOf(cat)), `${n2}/${tot}`)),
    recent.length ? econH('h3', {class: 'mk-h', text: 'Learned in the last two years'}) : null,
    recent.length ? econH('ul', {class: 'ct-list'}, ...recent.slice(0, 10).map(([k, d]) => econH('li', null, econH('b', {text: d.split('.').slice(0, 2).join('.')}), ' ' + nameOfTech(k)))) : null,
    econH('div', {class: 'ct-actions'}, ctLink('Open the technology tree', () => ctGoTech(tag, date))));
  /* diplomacy and wars */
  const wars = ctWars(tag, date);
  const succ = (DATA.succession || {})[tag];
  const dipBox = ctBox('Diplomacy and wars',
    ctDl([['Standing', rel.over ? POP_SUBJECT_KINDS[rel.over.kind] + ' of ' + nameOf(rel.over.tag, date) : 'Independent'],
      ['Subjects', rel.subjects.length ? String(rel.subjects.length) : 'None'], ['At war now', wars.now.length ? String(wars.now.length) : 'No'],
      ['Wars so far', String(wars.all.length)]]),
    rel.over ? econH('p', {class: 'note'}, ctTagButton(rel.over.tag, date), ' holds this nation as a ' + POP_SUBJECT_KINDS[rel.over.kind] + '.') : null,
    rel.subjects.length ? econH('h3', {class: 'mk-h', text: 'Subjects'}) : null,
    rel.subjects.length ? econH('ul', {class: 'ct-list'}, ...rel.subjects.map(s => econH('li', null, ctTagButton(s.tag, date), ' · ' + POP_SUBJECT_KINDS[s.kind]))) : null,
    succ ? econH('p', {class: 'note', text: `Formed ${succ.date} from ${succ.from.map(([t, sh]) => nameOf(t, succ.date) + ' (' + Math.round(sh * 100) + '%)').join(', ')}.`}) : null,
    wars.all.length ? econH('h3', {class: 'mk-h', text: wars.now.length ? 'At war' : 'Recent wars'}) : null,
    wars.all.length ? ctWarTable(tag, date, wars.now.length ? wars.now : wars.all.slice(-6).reverse()) : null,
    econH('p', {class: 'note', text: 'Alliances, guarantees and spheres of influence are not stored in this report yet.'}));
  host.append(econH('div', {class: 'ct-grid'}, govBox, popBox, ecoBox, milBox, techBox, dipBox));
  /* over time */
  const gdpAt = (d) => { const row = econData(d).byTag.get(tag); return row ? row.gdp : null; };
  host.append(econH('h2', {class: 'ct-h2', text: 'Over the campaign'}),
    econH('p', {class: 'note ct-nomargin', text: 'Click a line to move the page to that save.'}),
    econH('div', {class: 'ct-charts'},
      ctChart('Population', (d, k) => ctSerOf(tag, 'total_pop', k), econNum, '#E7C464'),
      ctChart('GDP · estimated', gdpAt, econMoney, '#7FB069'),
      ctChart('Literacy', (d, k) => { const v = ctSerOf(tag, 'avg_literacy', k); return v == null ? null : v * 100; }, v => v.toFixed(1) + '%', '#6FA8DC'),
      ctChart('Prestige', (d, k) => ctSerOf(tag, 'prestige', k), econNum, '#D98F4E'),
      ctChart('Brigades', (d, k) => ctSerOf(tag, 'brigades', k), econNum, '#B5473A'),
      ctChart('Ships', (d, k) => ctSerOf(tag, 'ships', k), econNum, '#6C8EBF')));
}
const ctSerOf = (tag, key, i) => econSer(tag, key, i);
const mkTypeColourFor = (branch, t) => seriesColour((branch === 'army' ? DATA.regimentTypes : DATA.shipTypes).indexOf(t));
const ctTagButton = (tag, date) => econH('button', {type: 'button', class: 'ct-tagbtn', text: nameOf(tag, date), onclick: () => openCountry(tag, date)});

/* puppets, unions and substates of a nation, and who holds it */
function ctRelations(tag, date) {
  const idx = MAP.tags.indexOf(tag), rows = (MAP.subjects || {})[date] || [];
  const out = {over: null, subjects: []};
  for (const [o, s, k] of rows) {
    if (s === idx && !out.over) out.over = {tag: MAP.tags[o], kind: k};
    if (o === idx) out.subjects.push({tag: MAP.tags[s], kind: k});
  }
  out.subjects.sort((a, b) => nameOf(a.tag, date).localeCompare(nameOf(b.tag, date)));
  return out;
}
function ctGovHistory(tag) {
  const out = []; let last = null;
  for (const d of DATA.dates) {
    if (!(ctFact(tag, d).provinces > 0)) continue;
    const g = econGovernment(tag, d); if (g && g !== last) { out.push({date: d, name: g}); last = g; }
  }
  return out;
}
function ctGPHistory(tag) {
  const years = DATA.dates.filter(d => ctGP(d).includes(tag));
  if (!years.length) return '';
  const best = DATA.dates.reduce((m, d) => { const k = ctGP(d).indexOf(tag); return k >= 0 && (m === null || k < m.k) ? {k, d} : m; }, null);
  return `A Great Power in ${years.length} of ${DATA.dates.length} saves (${years[0].split('.')[0]}–${years[years.length - 1].split('.')[0]}); highest rank ${best.k + 1} in ${best.d.split('.')[0]}.`;
}
function ctNames(tag) {
  const h = (DATA.nameHistory || {})[tag]; if (!h) return null;
  const seq = []; let last = null;
  for (const d of DATA.dates) { const nm = h[d]; if (nm && nm !== last) { seq.push([d.split('.')[0], nm]); last = nm; } }
  if (seq.length < 2) return null;
  return econH('p', {class: 'note', text: 'Names: ' + seq.map(([y, nm]) => `${nm} (${y})`).join(' → ')});
}
/* the wars a nation was in, up to a save */
function ctWars(tag, date) {
  const cutK = mkDK(date), all = [], now = [];
  for (const w of (DATA.wars || [])) {
    const att = (w.attackers || []).includes(tag), def = (w.defenders || []).includes(tag);
    if (!att && !def) continue;
    if (mkDK(w.start) > cutK) continue;
    const row = {w, att};
    all.push(row);
    if (!w.end || mkDK(w.end) >= cutK) now.push(row);
  }
  all.sort((a, b) => mkDK(a.w.start) - mkDK(b.w.start));
  return {all, now};
}
function ctWarTable(tag, date, rows) {
  const tbl = econH('table', {class: 'strength-ledger econ-ledger mini-wars'});
  tbl.append(econH('thead', null, econH('tr', null, ...['War', 'Against', 'Years'].map(h => econH('th', {text: h})))));
  const body = econH('tbody');
  rows.forEach(({w, att}) => {
    const foes = (att ? w.defenders : w.attackers) || [];
    const end = w.end ? w.end.split('.')[0] : 'now';
    body.append(econH('tr', null,
      econH('td', null, econH('span', {text: (w.name || '').trim()}), econH('span', {class: 'military-delta', text: att ? 'attacker' : 'defender'})),
      econH('td', {text: foes.slice(0, 3).map(t => nameOf(t, date)).join(', ') + (foes.length > 3 ? ' +' + (foes.length - 3) : '')}),
      econH('td', {text: w.start.split('.')[0] === end ? end : w.start.split('.')[0] + '–' + end})));
  });
  tbl.append(body);
  return econH('div', {class: 'tablewrap econ-wrap'}, tbl);
}

/* ---- the toolbar ---- */
function ctSync() {
  const sel = mkId('cttag'), dt = mkId('ctsave');
  dt.value = ct.date;
  sel.replaceChildren(...[...DATA.tags].sort((a, b) => nameOf(a, ct.date).localeCompare(nameOf(b, ct.date)))
    .map(t => { const o = new Option((nameOf(t, ct.date) === t ? t : `${nameOf(t, ct.date)} · ${t}`) + ((ctFact(t, ct.date).provinces || 0) > 0 ? '' : '  (not in this save)'), t); return o; }));
  sel.value = ct.tag;
  const k = ctIdx(ct.date);
  mkId('ctprev').disabled = k <= 0; mkId('ctnext').disabled = k >= DATA.dates.length - 1;
}
function openCountry(tag, date) {
  ct.tag = tag; if (date) ct.date = date;
  const near = ctNearest(tag, ct.date); if (near !== ct.date && date == null) ct.date = near;
  selectTab('tab-country'); ctSync(); ctRender();
  const tabEl = mkId('tab-country'); if (tabEl && tabEl.scrollIntoView) tabEl.scrollIntoView({block: 'start'});
}
function ctInit() {
  const dt = mkId('ctsave'); DATA.dates.forEach(d => dt.append(new Option(d, d)));
  ct.date = DATA.lastDate;
  const gp = ctGP(ct.date);
  ct.tag = PLAYER_TAGS.find(t => (ctFact(t, ct.date).provinces || 0) > 0) || gp[0] || largestBy('total_pop');
  dt.onchange = () => { ct.date = dt.value; ctSync(); ctRender(); };
  mkId('cttag').onchange = () => { ct.tag = mkId('cttag').value; ctRender(); };
  mkId('ctprev').onclick = () => { const k = ctIdx(ct.date); if (k > 0) { ct.date = DATA.dates[k - 1]; ctSync(); ctRender(); } };
  mkId('ctnext').onclick = () => { const k = ctIdx(ct.date); if (k < DATA.dates.length - 1) { ct.date = DATA.dates[k + 1]; ctSync(); ctRender(); } };
  searchSelect(mkId('cttag'), 'search nations');
  ctSync();
  ctRender();
}
