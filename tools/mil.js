/* =============== MILITARY: rankings, commanders, technology =============== */
/* Everything here is read from what the report already holds: the stacks drawn on the map (real strength, not
   brigades x 3000), the per-save facts, the fleets, the tech tree and the battle records of the wars. */
const MK_MEN = (MAP && MAP.regimentSize) || 3000;          // men in a brigade at full strength
const mkInt = v => v == null ? '—' : Math.round(v).toLocaleString('en-US');
const mkPct = (v, d = 1) => v == null ? '—' : v.toFixed(d) + '%';
const mkOne = v => v == null ? '—' : v.toFixed(1);
const mkId = id => document.getElementById(id);
const mkFlagBox = tag => { const b = econH('span', {class: 'mk-flag'}); b.append(nationFlag(tag)); return b; };

/* Men under arms by nation at one save: {tag: {men, brigades, types: {type: men}}}. A headcount is multiplied
   like the population is (one game pop = POP_SCALE people), so a soldier share compares like with like. */
const mkArmyCache = new Map();
function mkArmy(date) {
  if (mkArmyCache.has(date)) return mkArmyCache.get(date);
  const out = new Map(), at = MAP && MAP.armies && MAP.armies[date];
  if (at) for (const prov in at) for (const a of at[prov]) {
    const tag = MAP.tags[a[0]]; if (!tag) continue;
    let o = out.get(tag); if (!o) out.set(tag, o = {men: 0, brigades: 0, types: {}});
    o.men += a[3] * POP_SCALE; o.brigades += a[1];
    if (a[4]) for (const part of String(a[4]).split(';')) {
      const [t, n] = part.split(':'); if (t) o.types[t] = (o.types[t] || 0) + (+n || 0) * POP_SCALE;
    }
  }
  mkArmyCache.set(date, out); return out;
}

/* One row per nation that exists at the save. */
const mkRowCache = new Map();
function mkRows(date) {
  if (mkRowCache.has(date)) return mkRowCache.get(date);
  const facts = DATA.facts[date] || {}, army = mkArmy(date), haveMap = army.size > 0;
  const rows = tagsAt(date).map(tag => {
    const f = facts[tag] || {}, a = army.get(tag);
    const brigades = f.brigades || 0, pop = f.total_pop || 0;
    const full = MK_MEN * POP_SCALE;
    let men, types;
    if (haveMap) { men = a ? a.men : 0; types = a ? a.types : {}; }
    else {                                                 // no map in this report: brigades at full strength
      men = brigades * full; types = {};
      const b = (DATA.brigades[tag] || {})[date] || {};
      for (const t in b) types[t] = b[t] * full;
    }
    const counts = (DATA.ships[tag] || {})[date] || {};
    const ships = Object.values(counts).reduce((s, n) => s + n, 0);
    const stats = navalStats(tag, date);
    const known = !!stats && Object.keys(counts).every(t => stats[t]);
    const potential = ((f.brigade_cap || 0) + (f.mobilization_brigades || 0)) * full;
    return {
      tag, name: nameOf(tag, date), pop, men, types, brigades,
      strength: haveMap && brigades > 0 ? Math.min(100, men / (brigades * full) * 100) : null,
      pool: f.mobilization_pool == null ? null : f.mobilization_pool,
      potential: potential || null,
      per1000: pop > 0 ? men / pop * 1000 : null,
      poolShare: pop > 0 && f.mobilization_pool != null ? f.mobilization_pool / pop * 100 : null,
      armyTechs: f.army_techs == null ? null : f.army_techs,
      navyTechs: f.navy_techs == null ? null : f.navy_techs,
      counts, ships,
      heavy: stats ? Object.keys(counts).reduce((s, t) => s + (stats[t] && stats[t].heavy ? counts[t] : 0), 0) : null,
      power: known && ships ? fleetPower([tag], date, false, true) : (ships ? null : 0),
      design: known && ships ? fleetPower([tag], date, false, false) : (ships ? null : 0),
      shipsPerM: pop > 0 ? ships / (pop / 1e6) : null,
      bases: econSer(tag, 'naval_base_levels', ctIdx(date)),
      mobilised: !!f.is_mobilized,
    };
  });
  mkRowCache.set(date, {rows, haveMap});
  return mkRowCache.get(date);
}
/* the place of each nation by one figure, 1 = most, equal figures sharing a place */
function mkPlaces(rows, key) { return econPlaces(rows, key); }

const mk = {view: 'ledger', branch: 'army', chart: 'bars', metric: 'men', share: false, q: '', st: {key: 'men', dir: -1}, last: {key: 'men', dir: -1}};
const MK_METRICS = {
  army: [['men', 'Active soldiers', mkInt], ['brigades', 'Fielded brigades', mkInt], ['per1000', 'Soldiers per 1,000 people', mkOne],
    ['pool', 'Mobilizable population', mkInt], ['poolShare', 'Mobilizable share of population', v => mkPct(v)],
    ['potential', 'Potential soldiers (estimate)', mkInt], ['strength', 'Average brigade strength', v => mkPct(v, 0)], ['armyTechs', 'Army technologies', mkInt]],
  navy: [['ships', 'Ships', mkInt], ['power', 'Fleet power (current)', fmtPower], ['design', 'Fleet power (full strength)', fmtPower],
    ['heavy', 'Heavy hulls', mkInt], ['shipsPerM', 'Ships per million people', mkOne], ['bases', 'Naval base levels', mkInt], ['navyTechs', 'Naval technologies', mkInt]],
};
const MK_PERHEAD = new Set(['per1000', 'poolShare', 'shipsPerM']);
const mkMetric = () => (MK_METRICS[mk.branch].find(m => m[0] === mk.metric) || MK_METRICS[mk.branch][0]);
const mkTypes = () => mk.branch === 'army' ? DATA.regimentTypes : DATA.shipTypes;
const mkTypeColour = t => seriesColour(mkTypes().indexOf(t));

function mkSetView(v) {
  mk.view = v;
  document.querySelectorAll('#mkviews button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === v));
  mkId('miloverview').hidden = v !== 'ledger';
  mkId('mkrank').hidden = v !== 'rank';
  mkId('mkcmd').hidden = v !== 'cmd';
  mkId('mktech').hidden = v !== 'tech';
  if (v === 'rank') mkRankDraw(); else if (v === 'cmd') mkCmdDraw(); else if (v === 'tech') mkTechDraw();
}

/* ---------- rankings ---------- */
function mkCols() {
  const num = (key, label, fmt, title) => ({key, label, num: true, fmt, title});
  const head = [{key: 'rank', label: '#', num: true, fmt: v => String(v), title: 'Place among all nations by the column the table is sorted on, largest first. Click to reverse the order.'},
    {key: 'name', label: 'Nation', cell: r => econNationCell(r.tag)}];
  return mk.branch === 'army' ? [...head,
    num('men', 'Active soldiers', mkInt, 'Men in the army stacks at their real strength'),
    num('brigades', 'Brigades', mkInt),
    num('strength', 'Avg strength', v => mkPct(v, 0), 'Men in the field against full-strength brigades'),
    num('pool', 'Mobilizable pop.', mkInt, 'People who could be called up'),
    num('potential', 'Potential soldiers', mkInt, 'Professional brigade cap plus mobilization ceiling, at full strength'),
    num('per1000', 'Soldiers per 1,000', mkOne, 'Active soldiers per thousand people (army-to-population ratio)'),
    num('poolShare', 'Mobilizable share', v => mkPct(v), 'Mobilizable population as a share of all people'),
    num('armyTechs', 'Army techs', mkInt)]
  : [...head,
    num('ships', 'Ships', mkInt), num('heavy', 'Heavy hulls', mkInt),
    num('power', 'Fleet power', fmtPower, 'Current estimate: gun power x hull, at the fleet’s strength'),
    num('design', 'Full-strength power', fmtPower),
    num('shipsPerM', 'Ships per million', mkOne), num('bases', 'Naval base levels', mkInt), num('navyTechs', 'Naval techs', mkInt)];
}

function mkBars(svg, items, fmt, open) {
  svg.textContent = '';
  const rowH = 28, X0 = 318, MAXW = 500, peak = items[0].value;
  svg.setAttribute('viewBox', `0 0 1000 ${items.length * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: 0, role: 'link', 'aria-label': `${r.name}: ${fmt(r.value)}`});
    svg.append(g);
    const tt = el('title'); tt.textContent = `${r.name}: ${fmt(r.value)}`; g.append(tt);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    const src = flagSrc(r.tag, r.date);
    if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
    else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
    const nm = el('text', {x: 70, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.name; g.append(nm);
    econFit(nm, X0 - 70 - 12, 13);
    const w = Math.max(1, r.value / peak * MAXW);
    g.append(el('rect', {x: X0, y: y + 3, width: w, height: 18, fill: colourFor(r.tag), opacity: .9}));
    const v = el('text', {x: X0 + w + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'});
    v.textContent = fmt(r.value) + (r.side ? ' · ' + r.side : ''); g.append(v);
    g.onclick = () => open(r.tag); g.onkeydown = e => { if (e.key === 'Enter') open(r.tag); };
  });
}
function mkStack(svg, items, keys, share, open) {
  svg.textContent = '';
  const rowH = 28, X0 = 318, MAXW = 500, peak = Math.max(...items.map(r => r.total));
  svg.setAttribute('viewBox', `0 0 1000 ${items.length * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: 0, role: 'link', 'aria-label': r.name}); svg.append(g);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    const src = flagSrc(r.tag, r.date);
    if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
    else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
    const nm = el('text', {x: 70, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.name; g.append(nm);
    econFit(nm, X0 - 70 - 12, 13);
    const scale = share ? MAXW / r.total : MAXW / peak;
    let x = X0;
    keys.forEach(t => {
      const v = r.parts[t]; if (!(v > 0)) return;
      const w = v * scale;
      const seg = el('rect', {x, y: y + 3, width: Math.max(.5, w), height: 18, fill: mkTypeColour(t)});
      const tt = el('title'); tt.textContent = `${r.name} · ${gameName(t)}: ${mkInt(v)} (${(v / r.total * 100).toFixed(1)}%)`; seg.append(tt);
      g.append(seg); x += w;
    });
    const lead = keys.reduce((m, t) => (r.parts[t] || 0) > (r.parts[m] || 0) ? t : m, keys[0]);
    const lab = el('text', {x: x + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'});
    lab.textContent = mkInt(r.total) + (share ? ' · ' + gameName(lead) + ' ' + Math.round(r.parts[lead] / r.total * 100) + '%' : '');
    g.append(lab);
    g.onclick = () => open(r.tag); g.onkeydown = e => { if (e.key === 'Enter') open(r.tag); };
  });
}

function mkRankDraw() {
  const date = mkId('rksave').value, army = mk.branch === 'army';
  const {rows, haveMap} = mkRows(date);
  const open = tag => openCountry(tag, date);
  // toolbar
  document.querySelectorAll('#rkbranch button').forEach(b => b.setAttribute('aria-pressed', b.dataset.b === mk.branch));
  document.querySelectorAll('#rkchart button').forEach(b => b.setAttribute('aria-pressed', b.dataset.c === mk.chart));
  document.querySelectorAll('#rkshare button').forEach(b => b.setAttribute('aria-pressed', (b.dataset.s === 'share') === mk.share));
  const sel = mkId('rkmetric');
  if (sel.dataset.branch !== mk.branch) {
    sel.replaceChildren(...MK_METRICS[mk.branch].map(m => new Option(m[1], m[0])));
    sel.dataset.branch = mk.branch;
    if (!MK_METRICS[mk.branch].some(m => m[0] === mk.metric)) mk.metric = MK_METRICS[mk.branch][0][0];
  }
  sel.value = mk.metric;
  sel.hidden = mk.chart !== 'bars'; mkId('rkshare').hidden = mk.chart !== 'comp';
  // the world in one line
  const world = rows.reduce((w, r) => { w.men += r.men; w.brigades += r.brigades; w.ships += r.ships; w.heavy += r.heavy || 0;
    w.pop += r.pop; w.pool += r.pool || 0; if (r.men > 0) w.armies++; if (r.ships > 0) w.fleets++; return w; },
    {men: 0, brigades: 0, ships: 0, heavy: 0, pop: 0, pool: 0, armies: 0, fleets: 0});
  const top = [...rows].sort((a, b) => army ? b.men - a.men : (b.power || 0) - (a.power || 0))[0];
  const strip = mkId('rkstrip'); strip.replaceChildren(...(army ? [
    econTile('Soldiers under arms', mkInt(world.men)), econTile('Brigades', mkInt(world.brigades)),
    econTile('Soldiers per 1,000 people', mkOne(world.pop > 0 ? world.men / world.pop * 1000 : null)),
    econTile('Mobilizable population', mkInt(world.pool)), econTile('Largest army', top && top.men > 0 ? top.name : null)]
    : [econTile('Ships afloat', mkInt(world.ships)), econTile('Heavy hulls', mkInt(world.heavy)),
    econTile('Nations with a fleet', mkInt(world.fleets)), econTile('Fleet power, all nations', fmtPower(rows.reduce((s, r) => s + (r.power || 0), 0))),
    econTile('Strongest fleet', top && top.power > 0 ? top.name : null)]));
  // the chart
  const svg = mkId('rkchartsvg'), legend = mkId('rklegend'), note = mkId('rknote');
  legend.replaceChildren();
  if (mk.chart === 'bars') {
    const m = mkMetric(), key = m[0], fmt = m[2];
    let list = rows.filter(r => r[key] > 0);
    const left = MK_PERHEAD.has(key) ? list.filter(r => r.pop < 250000).length : 0;
    if (MK_PERHEAD.has(key)) list = list.filter(r => r.pop >= 250000);
    list = list.sort((a, b) => b[key] - a[key]).slice(0, 25).map(r => ({tag: r.tag, name: r.name, value: r[key], date}));
    if (!list.length) { svg.textContent = ''; svg.setAttribute('viewBox', '0 0 1000 80'); const t = el('text', {x: 500, y: 44, 'text-anchor': 'middle', class: 'ct-dim', 'font-size': 14}); t.textContent = 'Nothing to chart at this save.'; svg.append(t); }
    else mkBars(svg, list, fmt, open);
    note.textContent = `${m[1]}, the largest 25. Click a bar to open the nation.` + (left ? ` ${left} nation${left === 1 ? '' : 's'} under 250,000 people left out of a per-person figure.` : '')
      + (army && !haveMap ? ' This report has no map, so soldiers are brigades at full strength.' : '');
  } else {
    const keys = mkTypes().filter(t => rows.some(r => (army ? r.types[t] : r.counts[t]) > 0));
    const items = rows.map(r => {
      const parts = {}; let total = 0;
      for (const t of keys) { const v = (army ? r.types[t] : r.counts[t]) || 0; if (v > 0) { parts[t] = v; total += v; } }
      return {tag: r.tag, name: r.name, parts, total, date};
    }).filter(r => r.total > 0).sort((a, b) => b.total - a.total).slice(0, 18);
    keys.sort((a, b) => rows.reduce((s, r) => s + ((army ? r.types[b] : r.counts[b]) || 0) - ((army ? r.types[a] : r.counts[a]) || 0), 0));
    if (items.length) mkStack(svg, items, keys, mk.share, open); else svg.textContent = '';
    keys.forEach(t => {
      const tot = rows.reduce((s, r) => s + ((army ? r.types[t] : r.counts[t]) || 0), 0);
      const chip = econH('span', {class: 'mk-chip'}, econH('i'), econH('span', {text: `${gameName(t)} · ${mkInt(tot)}`}));
      chip.firstChild.style.background = mkTypeColour(t); legend.append(chip);
    });
    note.textContent = (army ? 'Soldiers' : 'Ships') + ' by ' + (army ? 'unit' : 'hull') + ' type, the 18 largest ' + (army ? 'armies' : 'fleets')
      + (mk.share ? ', each drawn full width to show its mix. ' : ', drawn to a common scale. ') + 'The legend shows world totals.';
  }
  // the table
  const rank = new Map(), basisKey = (() => { const c = mkCols().find(c => c.key === mk.st.key); return c && c.num && c.key !== 'rank' ? c.key : (army ? 'men' : 'ships'); })();
  const q = mk.q.trim().toLowerCase();
  const shown = rows.filter(r => !q || r.name.toLowerCase().includes(q) || r.tag.toLowerCase().includes(q));
  const places = mkPlaces(rows, basisKey);
  shown.forEach(r => { r.rank = places.get(r.tag) || null; });
  rows.forEach(r => { if (!shown.includes(r)) r.rank = places.get(r.tag) || null; });
  econTable(mkId('rktable'), mkCols(), shown, mk.st, r => open(r.tag), () => {
    if (mk.st.key === 'rank') { mk.st.key = mk.last.key; mk.st.dir = -mk.last.dir; }
    mk.last = {key: mk.st.key, dir: mk.st.dir}; mkRankDraw();
  });
  mkId('rkfoot').textContent = army
    ? 'Soldiers are counted in people, the way the population is (one game pop is ' + POP_SCALE + ' people), at the strength the stacks really have, so a half-strength brigade counts as half. '
      + 'Mobilizable population is everyone who could be called up; potential soldiers are the professional cap plus the mobilization ceiling, in brigades of ' + mkInt(MK_MEN * POP_SCALE) + '. '
      + 'Ratios divide by total population; the chart leaves out nations under 250,000 people for a per-person figure, the table keeps them. Equal figures share a place.'
    : 'Fleet power is gun power times hull over (1 − evasion), summed over every hull and weighted by the fleet’s strength and experience; it needs the mod’s unit files, and is blank without them. Heavy hulls are ironclads and bigger.';
}

/* ---------- commanders ---------- */
const mkDK = s => { const p = String(s || '').split('.').map(Number); return (p[0] || 0) * 10000 + (p[1] || 0) * 100 + (p[2] || 0); };
const mkUnits = s => String(s || '').split(';').reduce((n, p) => n + (+p.split(':')[1] || 0), 0);
const mkCmd = {branch: 'land', q: '', open: null, st: {key: 'battles', dir: -1}, last: {key: 'battles', dir: -1}};
/* Every named commander in the battle records up to a save. The saves list only the battles of each war, so this is
   who has led an army into one, not the whole officer corps. */
function mkCommanders(cut) {
  const cutK = mkDK(cut), map = new Map();
  for (const w of (DATA.wars || [])) for (const b of (w.battles || [])) {
    if (!b.date || mkDK(b.date) > cutK) continue;
    for (const att of [true, false]) {
      const mine = att ? b.a : b.d, foe = att ? b.d : b.a;
      if (!mine || !mine[1]) continue;
      const key = mine[0] + '|' + mine[1] + '|' + (b.sea ? 1 : 0);
      let c = map.get(key);
      if (!c) map.set(key, c = {key, tag: mine[0], name: mine[1], sea: !!b.sea, battles: 0, wins: 0, lost: 0, inflicted: 0, men: 0, first: b.date, last: b.date, list: []});
      const won = att ? !!b.won : !b.won, force = mkUnits(mine[3]);
      c.battles++; if (won) c.wins++;
      c.lost += mine[2] || 0; c.inflicted += foe ? (foe[2] || 0) : 0; c.men += force;
      if (mkDK(b.date) < mkDK(c.first)) c.first = b.date;
      if (mkDK(b.date) > mkDK(c.last)) c.last = b.date;
      c.list.push({date: b.date, war: w.name, place: b.name, foe: foe ? foe[0] : '', foeLeader: foe ? foe[1] : '', won, force, lost: mine[2] || 0, inflicted: foe ? (foe[2] || 0) : 0});
    }
  }
  const out = [...map.values()];
  out.forEach(c => { c.rate = c.wins / c.battles * 100; c.avg = c.men / c.battles; c.ratio = c.lost > 0 ? c.inflicted / c.lost : null; c.list.sort((a, b) => mkDK(b.date) - mkDK(a.date)); });
  return out;
}
function mkCmdDraw() {
  const date = mkId('cmsave').value, sea = mkCmd.branch === 'sea';
  document.querySelectorAll('#cmbranch button').forEach(b => b.setAttribute('aria-pressed', b.dataset.b === mkCmd.branch));
  const all = mkCommanders(date).filter(c => c.sea === sea);
  const tsel = mkId('cmtag');
  const tags = [...new Set(all.map(c => c.tag))].sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  const keep = tsel.value;
  tsel.replaceChildren(new Option('All nations', ''), ...tags.map(t => new Option(nameOf(t, date) + ' (' + t + ')', t)));
  tsel.value = tags.includes(keep) ? keep : '';
  const q = mkCmd.q.trim().toLowerCase();
  const rows = all.filter(c => (!tsel.value || c.tag === tsel.value) && (!q || c.name.toLowerCase().includes(q)));
  const best = [...rows].filter(c => c.battles >= 3).sort((a, b) => b.rate - a.rate || b.battles - a.battles)[0];
  const busiest = [...rows].sort((a, b) => b.battles - a.battles)[0], deadliest = [...rows].sort((a, b) => b.inflicted - a.inflicted)[0];
  mkId('cmstrip').replaceChildren(
    econTile(sea ? 'Admirals on record' : 'Generals on record', mkInt(rows.length)),
    econTile('Battles led', mkInt(rows.reduce((s, c) => s + c.battles, 0))),
    econTile('Most battles', busiest ? busiest.name + ' · ' + busiest.battles : null),
    econTile('Best record (3+ battles)', best ? best.name + ' · ' + best.rate.toFixed(0) + '%' : null),
    econTile(sea ? 'Most ships sunk' : 'Most enemy casualties', deadliest ? deadliest.name + ' · ' + mkInt(deadliest.inflicted) : null));
  const unit = sea ? 'ships' : 'men';
  const cols = [
    {key: 'rank', label: '#', num: true, fmt: String, title: 'Place by the column the table is sorted on. Click to reverse.'},
    {key: 'name', label: sea ? 'Admiral' : 'General'},
    {key: 'tag', label: 'Nation', cell: c => econNationCell(c.tag)},
    {key: 'battles', label: 'Battles', num: true, fmt: mkInt}, {key: 'wins', label: 'Won', num: true, fmt: mkInt},
    {key: 'rate', label: 'Win rate', num: true, fmt: v => mkPct(v, 0)},
    {key: 'avg', label: 'Avg ' + unit + ' led', num: true, fmt: mkInt, title: 'Average size of the force he commanded, as the game counts it'},
    {key: 'lost', label: sea ? 'Ships lost' : 'Own casualties', num: true, fmt: mkInt},
    {key: 'inflicted', label: sea ? 'Enemy ships lost' : 'Enemy casualties', num: true, fmt: mkInt},
    {key: 'ratio', label: 'Inflicted : suffered', num: true, fmt: v => v.toFixed(2)},
    {key: 'last', label: 'Last battle', fmt: s => s, cell: c => document.createTextNode(c.last)}];
  const basis = (() => { const c = cols.find(c => c.key === mkCmd.st.key); return c && c.num && c.key !== 'rank' ? c.key : 'battles'; })();
  // econPlaces keys by nation, and a nation has many commanders, so work the places out here
  const sorted = [...rows].sort((a, b) => b[basis] - a[basis]); let place = 0, prev = null;
  sorted.forEach((c, k) => { if (c[basis] !== prev) { place = k + 1; prev = c[basis]; } c.rank = place; });
  econTable(mkId('cmtable'), cols, rows, mkCmd.st, c => { mkCmd.open = mkCmd.open === c.key ? null : c.key; mkCmdDraw(); }, () => {
    if (mkCmd.st.key === 'rank') { mkCmd.st.key = mkCmd.last.key; mkCmd.st.dir = -mkCmd.last.dir; }
    mkCmd.last = {key: mkCmd.st.key, dir: mkCmd.st.dir}; mkCmdDraw();
  });
  const det = mkId('cmdetail'); det.replaceChildren();
  const c = rows.find(x => x.key === mkCmd.open);
  if (c) {
    const head = econH('div', {class: 'military-country-header'}, nationFlag(c.tag), econH('h2', {text: c.name}),
      econH('span', {class: 'note', text: nameOf(c.tag, date) + ' · ' + c.first + ' – ' + c.last}),
      econH('button', {type: 'button', text: nameOf(c.tag, date) + ' →', onclick: () => openCountry(c.tag, date)}));
    head.querySelector('h2').style.color = colourFor(c.tag);
    const tbl = econH('table', {class: 'strength-ledger econ-ledger'});
    tbl.append(econH('thead', null, econH('tr', null, ...['Date', 'War', 'Battle', 'Against', 'Result', sea ? 'Ships led' : 'Men led', sea ? 'Lost' : 'Casualties', 'Enemy lost']
      .map((h, i) => econH('th', {text: h, class: i > 4 ? 'num' : ''})))));
    const body = econH('tbody');
    c.list.forEach(b => body.append(econH('tr', null,
      econH('td', {text: b.date}), econH('td', {text: b.war}), econH('td', {text: b.place || '—'}),
      econH('td', {text: (b.foe ? nameOf(b.foe, b.date) : '—') + (b.foeLeader ? ' · ' + b.foeLeader : '')}),
      econH('td', {text: b.won ? 'Victory' : 'Defeat', class: b.won ? 'up' : 'down'}),
      econH('td', {class: 'num', text: mkInt(b.force)}), econH('td', {class: 'num', text: mkInt(b.lost)}), econH('td', {class: 'num', text: mkInt(b.inflicted)}))));
    tbl.append(body);
    det.append(econH('div', {class: 'military-country-page'}, head, econH('div', {class: 'tablewrap econ-wrap'}, tbl)));
  }
  mkId('cmfoot').textContent = 'Click a commander for the battles behind the row. These are the commanders who appear in the war records of the saves, '
    + 'so a general who never fought a recorded battle is not listed, and battles are counted once per side. Figures are the game’s own men and ships, as on the Wars tab, '
    + 'and are not multiplied for population scale. A battle with no named commander is left out.';
}

/* ---------- military technology ---------- */
const mkTech = {area: 'army', tags: []};
const mkFirstCache = new Map();
/* the first save in which each tech shows up for a nation: when it was learned, to within a save */
function mkTechFirst(tag) {
  if (mkFirstCache.has(tag)) return mkFirstCache.get(tag);
  const seen = new Map(), by = DATA.techsBy[tag] || {};
  for (const d of DATA.dates) for (const i of (by[d] || [])) if (!seen.has(i)) seen.set(i, d);
  mkFirstCache.set(tag, seen); return seen;
}
const mkTechKeyIdx = new Map((DATA.techOrder || []).map((k, i) => [k, i]));
function mkTechGroups(area) {
  const tree = TECH && TECH.tree && TECH.tree[area] || [];
  // only techs some save has seen: the tree also lists the 1900s ones nobody in a campaign of this span reaches
  return tree.map(g => {
    const techs = g.techs.filter(t => mkTechKeyIdx.has(t.key));
    const label = techs.length ? (DATA.techMeta[mkTechKeyIdx.get(techs[0].key)] || [])[1] : null;
    return {label: label || gameName(g.area), techs};
  }).filter(g => g.techs.length);
}
const mkNumFx = v => { const n = parseFloat(v); return Number.isFinite(n) && /^[-+]?[0-9.]+%?$/.test(String(v).trim()) ? n : null; };
function mkTechDraw() {
  const date = mkId('tcsave').value, area = mkTech.area, tags = mkTech.tags.filter(t => tagsAt(date).includes(t));
  document.querySelectorAll('#tcbranch button').forEach(b => b.setAttribute('aria-pressed', b.dataset.b === area));
  const sum = mkId('tcsummary'), mat = mkId('tcmatrix'); sum.replaceChildren(); mat.replaceChildren();
  if (!TECH) { sum.append(econH('p', {class: 'note', text: 'This report has no technology tree.'})); return; }
  if (!tags.length) { sum.append(econH('p', {class: 'note', text: 'Pick two or more nations to compare.'})); return; }
  const groups = mkTechGroups(area), have = new Map(tags.map(t => [t, techResearched(t, date)]));
  const headRow = () => econH('tr', null, econH('th', {text: ''}), ...tags.map(t => { const th = econH('th', {class: 'num'}, econNationCell(t)); th.firstChild.onclick = () => openCountry(t, date); return th; }));
  // group totals
  const total = groups.reduce((s, g) => s + g.techs.length, 0);
  const t1 = econH('table', {class: 'strength-ledger econ-ledger mk-tech'});
  t1.append(econH('thead', null, headRow()));
  const b1 = econH('tbody');
  groups.forEach(g => b1.append(econH('tr', null, econH('td', {text: g.label}), ...tags.map(t => {
    const n = g.techs.filter(x => have.get(t).has(x.key)).length;
    const td = econH('td', {class: 'num'}, econH('span', {class: 'mk-meter'}, econH('i')), econH('b', {text: n + '/' + g.techs.length}));
    td.querySelector('i').style.width = (n / g.techs.length * 100) + '%'; return td; }))));
  const all = econH('tr', {class: 'mk-total'}, econH('td', {text: area === 'army' ? 'Army technologies' : 'Naval technologies'}),
    ...tags.map(t => { const n = groups.reduce((s, g) => s + g.techs.filter(x => have.get(t).has(x.key)).length, 0); return econH('td', {class: 'num', text: n + '/' + total}); }));
  b1.append(all); t1.append(b1);
  // what the researched techs add up to
  const fx = new Map(), unlocks = new Map(tags.map(t => [t, []]));
  const sums = new Map(tags.map(t => [t, new Map()]));
  groups.forEach(g => g.techs.forEach(x => (x.effects || []).forEach(([label, value]) => {
    const n = mkNumFx(value);
    if (n == null) { if (/^(Activate|Unit)/.test(label)) tags.forEach(t => { if (have.get(t).has(x.key)) unlocks.get(t).push(gameName(value)); }); return; }
    if (!fx.has(label)) fx.set(label, /%$/.test(String(value)) ? '%' : '');
    tags.forEach(t => { if (have.get(t).has(x.key)) sums.get(t).set(label, (sums.get(t).get(label) || 0) + n); });
  })));
  const t2 = econH('table', {class: 'strength-ledger econ-ledger mk-tech'});
  t2.append(econH('thead', null, headRow()));
  const b2 = econH('tbody');
  [...fx.keys()].sort().forEach(label => {
    const vals = tags.map(t => sums.get(t).get(label) || 0), max = Math.max(...vals), min = Math.min(...vals);
    b2.append(econH('tr', null, econH('td', {text: label}), ...tags.map((t, k) => {
      const v = vals[k], td = econH('td', {class: 'num' + (tags.length > 1 && max !== min && v === max ? ' mk-best' : ''), text: (v > 0 ? '+' : '') + (Math.round(v * 100) / 100) + fx.get(label)});
      return td; })));
  });
  b2.append(econH('tr', null, econH('td', {text: 'Unlocks'}), ...tags.map(t => econH('td', {class: 'mk-unlock', text: [...new Set(unlocks.get(t))].join(', ') || '—'}))));
  t2.append(b2);
  sum.append(econH('h3', {class: 'mk-h', text: 'Researched, by field'}), econH('div', {class: 'tablewrap econ-wrap'}, t1),
    econH('h3', {class: 'mk-h', text: 'What those technologies add up to'}), econH('div', {class: 'tablewrap econ-wrap'}, t2),
    econH('p', {class: 'note', text: 'Effects are the researched techs’ own modifiers added together as the game lists them (a supply or organisation figure is the sum of the steps, not a percentage of anything). Inventions are rolled separately and are not counted. The best figure in a row is marked.'}));
  // every tech
  const t3 = econH('table', {class: 'strength-ledger econ-ledger mk-tech mk-matrix'});
  t3.append(econH('thead', null, econH('tr', null, econH('th', {text: 'Technology'}), econH('th', {class: 'num', text: 'Year'}), ...tags.map(t => econH('th', {class: 'num', text: nameOf(t, date)})))));
  const b3 = econH('tbody');
  groups.forEach(g => {
    b3.append(econH('tr', {class: 'mk-group'}, econH('td', {colspan: 2 + tags.length, text: g.label})));
    g.techs.forEach(x => b3.append(econH('tr', null, econH('td', {text: x.name || gameName(x.key)}), econH('td', {class: 'num', text: x.year || '—'}),
      ...tags.map(t => {
        const on = have.get(t).has(x.key), d = on ? mkTechFirst(t).get(mkTechKeyIdx.get(x.key)) : null;
        const yr = d ? parseInt(d, 10) : null;
        return econH('td', {class: 'num ' + (on ? 'mk-yes' : 'mk-no'), text: on ? (yr && d !== (ctSpan(t) || [])[0] ? '✓ ' + yr : '✓') : '·', title: on && d ? 'First seen in the ' + d + ' save' : ''});
      }))));
  });
  t3.append(b3);
  mat.append(econH('h3', {class: 'mk-h', text: 'Technology by technology'}), econH('div', {class: 'tablewrap econ-wrap'}, t3),
    econH('p', {class: 'note', text: 'A tick is a technology the nation has at the chosen save; the year beside it is the first save that showed it, accurate to about half a year. There is no year where the nation already had it when it first appeared.'}));
}

function mkInit() {
  const fill = id => { const s = mkId(id); DATA.dates.forEach(d => s.append(new Option(d, d))); s.value = DATA.lastDate; return s; };
  const rk = fill('rksave'), cm = fill('cmsave'), tc = fill('tcsave');
  document.querySelectorAll('#mkviews button').forEach(b => b.onclick = () => mkSetView(b.dataset.v));
  // a report with no battles or no tech tree has nothing behind those two views
  if (!(DATA.wars || []).some(w => (w.battles || []).length)) document.querySelector('#mkviews [data-v=cmd]').hidden = true;
  if (!TECH) document.querySelector('#mkviews [data-v=tech]').hidden = true;
  rk.onchange = () => mkRankDraw();
  document.querySelectorAll('#rkbranch button').forEach(b => b.onclick = () => {
    mk.branch = b.dataset.b; mk.st = {key: mk.branch === 'army' ? 'men' : 'ships', dir: -1}; mk.last = {...mk.st};
    mk.metric = MK_METRICS[mk.branch][0][0]; mkRankDraw(); });
  document.querySelectorAll('#rkchart button').forEach(b => b.onclick = () => { mk.chart = b.dataset.c; mkRankDraw(); });
  document.querySelectorAll('#rkshare button').forEach(b => b.onclick = () => { mk.share = b.dataset.s === 'share'; mkRankDraw(); });
  mkId('rkmetric').onchange = e => { mk.metric = e.target.value; mkRankDraw(); };
  mkId('rkfind').oninput = e => { mk.q = e.target.value; mkRankDraw(); };
  cm.onchange = () => mkCmdDraw();
  document.querySelectorAll('#cmbranch button').forEach(b => b.onclick = () => { mkCmd.branch = b.dataset.b; mkCmd.open = null; mkCmdDraw(); });
  mkId('cmtag').onchange = () => mkCmdDraw();
  mkId('cmfind').oninput = e => { mkCmd.q = e.target.value; mkCmdDraw(); };
  tc.onchange = () => { mkTechPicker.refresh(); mkTechDraw(); };
  document.querySelectorAll('#tcbranch button').forEach(b => b.onclick = () => { mkTech.area = b.dataset.b; mkTechDraw(); });
  mkTech.tags = biggestAt(DATA.lastDate, 'army_techs', 5);
  mkTechPicker = makePicker(mkId('pick-mktech'), tagPickerCfg(mkTech.tags, sel => { mkTech.tags = sel; if (mk.view === 'tech') mkTechDraw(); }, () => tc.value));
}
let mkTechPicker = null;
