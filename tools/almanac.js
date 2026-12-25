/* =============== ALMANAC: trade, peoples and provinces =============== */
/* The trade estimate follows the method of The Great Analyzer (github.com/factrealidad/thegreatanalyzer,
   public domain). A save says what every nation made, asked for and sold at home, but not who sold to whom.
   So: what is left over after home use is for sale; a sphere's owner buys from its members first (they keep
   part of their goods for the open market) and then sells to them first; the rest is pooled, and every
   buyer takes from every seller in proportion to what each has on offer. */
const TRADE_CACHE = new Map();
const tradeBlank = () => ({made: 0, asked: 0, home: 0, exports: 0, imports: 0, exportValue: 0, importValue: 0});
const tradePrice = (date, good) => {
  const s = ((DATA.snapshot || {})[date] || {})[good];
  return s && s.price > 0 ? s.price : ((DATA.basePrices || {})[good] || 0);
};
function tradeAt(date) {
  if (TRADE_CACHE.has(date)) return TRADE_CACHE.get(date);
  const T = DATA.trade, rows = T && T.rows[date];
  if (!rows) { TRADE_CACHE.set(date, null); return null; }
  const civ = new Map(), spheres = new Map(), nat = new Map(), routes = new Map(), goods = new Map();
  for (const [tag, c, sphere, flat] of rows) {
    civ.set(tag, !!c);
    if (sphere.length) spheres.set(tag, sphere);
    const by = new Map();
    for (let i = 0; i + 3 < flat.length; i += 4) {
      const g = tradeBlank();
      g.made = flat[i + 1] / 100; g.asked = flat[i + 2] / 100; g.home = Math.min(g.made, flat[i + 3] / 100);
      by.set(T.goods[flat[i]], g);
    }
    nat.set(tag, by);
  }
  // the eight great powers and the secondary powers after them keep different shares back
  const great = new Set(ctGP(date).slice(0, 8));
  const secondary = new Set([...civ.keys()].filter(t => civ.get(t) && !great.has(t))
    .sort((a, b) => (ctFact(b, date).prestige || 0) - (ctFact(a, date).prestige || 0)).slice(0, 8));
  const share = t => !civ.get(t) ? 1 : secondary.has(t) ? 0.5 : 0.75;
  let world = 0, within = 0;
  const route = (from, to) => {
    const k = from + '|' + to;
    let r = routes.get(k);
    if (!r) { r = {from, to, value: 0, sphereValue: 0, goods: new Map()}; routes.set(k, r); }
    return r;
  };
  for (const good of T.goods) {
    if (good === 'precious_metal') continue;
    const price = tradePrice(date, good), out = new Map(), need = new Map();
    let E = 0, I = 0;
    for (const [tag, by] of nat) {
      const g = by.get(good);
      if (!g) continue;
      const spare = g.made - g.home, short = spare > 0 ? 0 : Math.max(0, g.asked - g.home);
      if (spare > 0) { out.set(tag, spare); E += spare; }
      if (short > 0) { need.set(tag, short); I += short; }
    }
    if (E <= 0 || I <= 0) continue;
    const ke = Math.min(1, I / E), ki = Math.min(1, E / I);
    for (const [t, v] of out) { out.set(t, v * ke); const g = nat.get(t).get(good); g.exports = v * ke; g.exportValue = v * ke * price; }
    for (const [t, v] of need) { need.set(t, v * ki); const g = nat.get(t).get(good); g.imports = v * ki; g.importValue = v * ki * price; }
    const inSphere = [];
    const move = (from, to, units) => {
      if (!(units > 0)) return;
      out.set(from, out.get(from) - units);
      need.set(to, need.get(to) - units);
      inSphere.push([from, to, units]);
    };
    for (const [owner, members] of spheres) {                 // the owner buys from its members
      const want = need.get(owner) || 0;
      if (want <= 0) continue;
      const offer = members.map(m => [m, (out.get(m) || 0) * share(m)]).filter(o => o[1] > 0);
      const total = offer.reduce((s, o) => s + o[1], 0);
      for (const [m, v] of offer) move(m, owner, Math.min(want, total) * v / total);
    }
    for (const [owner, members] of spheres) {                 // and sells to them
      const have = out.get(owner) || 0;
      if (have <= 0) continue;
      const wants = members.map(m => [m, need.get(m) || 0]).filter(o => o[1] > 0);
      const total = wants.reduce((s, o) => s + o[1], 0);
      for (const [m, v] of wants) move(owner, m, Math.min(have, total) * v / total);
    }
    const flows = [];
    const add = (from, to, units, sphere) => {
      const value = units * price;
      if (value < 1e-6) return;
      const r = route(from, to);
      r.value += value;
      if (sphere) { r.sphereValue += value; within += value; }
      r.goods.set(good, (r.goods.get(good) || 0) + value);
      flows.push({from, to, units, value});
    };
    inSphere.forEach(([f, t, u]) => add(f, t, u, true));
    const sellers = [...out].filter(o => o[1] > 1e-9), buyers = [...need].filter(o => o[1] > 1e-9);
    const pool = sellers.reduce((s, o) => s + o[1], 0);
    for (const [f, e] of sellers) for (const [t, n] of buyers) if (f !== t) add(f, t, e * n / pool, false);
    const value = Math.min(E, I) * price;
    world += value;
    goods.set(good, {good, price, offered: E, wanted: I, traded: Math.min(E, I), value, flows});
  }
  const total = new Map([...nat.keys()].map(t => [t, {tag: t, exports: 0, imports: 0}]));
  for (const [tag, by] of nat) for (const g of by.values()) { total.get(tag).exports += g.exportValue; total.get(tag).imports += g.importValue; }
  const res = {date, nat, total, routes: [...routes.values()], goods, spheres, world, within};
  TRADE_CACHE.set(date, res);
  return res;
}

const trade = {date: null, view: 'nations', tag: '', good: '', sorts: {}};
const tradeMoney = v => '£' + econNum(+v.toFixed(v >= 100 ? 0 : 1));
const tradeSort = (name, key) => trade.sorts[name] || (trade.sorts[name] = {key, dir: -1});
const tradeTop = (map, n) => [...map].sort((a, b) => b[1] - a[1]).slice(0, n);
function tradeBars(title, items, note) {
  const box = econH('div', {class: 'al-card'}, econH('h3', {class: 's5-h3', text: title}));
  const max = Math.max(1e-9, ...items.map(x => x.value));
  for (const x of items) box.append(econH('div', {class: 'al-bar'}, x.label,
    econH('span', {class: 'al-track'}, econH('i', {style: `width:${x.value / max * 100}%`})), econH('span', {class: 'al-num', text: tradeMoney(x.value)})));
  if (!items.length) box.append(s5Note('None.'));
  if (note) box.append(s5Note(note));
  return box;
}
function tradeOpen(tag) { trade.view = 'nation'; trade.tag = tag; tradeDraw(); }
const tradeName = (tag, date) => {
  const b = s5Nation(tag, date);
  b.title = 'Open its trade ledger';
  b.onclick = e => { e.stopPropagation(); tradeOpen(tag); };
  return b;
};
function tradeDraw() {
  const body = document.getElementById('tradebody');
  body.replaceChildren();
  const date = trade.date, T = tradeAt(date);
  if (!T) {
    body.append(s5Missing('No trade figures for this save.', 'Build the report again with the scanner that comes with this version; reports made by an older one do not hold what each nation makes and asks for.'));
    return;
  }
  const best = key => [...T.total.values()].sort((a, b) => b[key] - a[key])[0];
  const members = [...T.spheres.values()].reduce((s, m) => s + m.length, 0);
  body.append(s5Tiles([
    ['World trade a day', tradeMoney(T.world)], ['Within spheres', s5Pct(T.world ? T.within / T.world * 100 : 0)],
    ['Spheres of influence', String(T.spheres.size), s5Pl(members, 'member')],
    ['Largest exporter', best('exports') ? nameOf(best('exports').tag, date) : '—'],
    ['Largest importer', best('imports') ? nameOf(best('imports').tag, date) : '—']]));
  body.append(econH('div', {class: 'controls ledger-toolbar'},
    s5Segs([['nations', 'Nations'], ['nation', 'One nation'], ['routes', 'Trade routes'], ['goods', 'Goods'], ['spheres', 'Spheres']],
      trade.view, v => { trade.view = v; tradeDraw(); }, 'Trade view'),
    trade.view === 'nation' ? s5NationSelect(date, trade.tag, v => { trade.tag = v; tradeDraw(); }, 'Nation') : null));
  const host = econH('div');
  body.append(host);
  ({nations: tradeNations, nation: tradeNation, routes: tradeRoutes, goods: tradeGoods, spheres: tradeSpheres})[trade.view](host, T);
  body.append(s5Note('Saves do not record who sold to whom. These flows are an estimate from what each nation made, asked for and sold at home, with sphere members and their owner served first.'));
}
function tradeNations(host, T) {
  const date = T.date;
  const ownerOf = new Map([...T.spheres].flatMap(([o, m]) => m.map(t => [t, o])));
  const rows = [...T.total.values()].filter(r => r.exports + r.imports > 0).map(r => ({
    tag: r.tag, name: nameOf(r.tag, date), exports: r.exports, imports: r.imports, balance: r.exports - r.imports,
    share: T.world ? r.exports / T.world * 100 : 0, sphere: ownerOf.has(r.tag) ? nameOf(ownerOf.get(r.tag), date) : '—'}));
  const draw = () => s5Table(host, [{key: 'name', label: 'Nation', cell: r => tradeName(r.tag, date)},
    {key: 'exports', label: 'Exports a day', num: true, fmt: tradeMoney}, {key: 'imports', label: 'Imports a day', num: true, fmt: tradeMoney},
    {key: 'balance', label: 'Balance', num: true, fmt: v => (v < 0 ? '−' : '') + tradeMoney(Math.abs(v))},
    {key: 'share', label: 'Share of world trade', num: true, fmt: s5Pct}, {key: 'sphere', label: 'In the sphere of'}],
    rows, tradeSort('nations', 'exports'), r => tradeOpen(r.tag), draw, 250);
  draw();
}
function tradeNation(host, T) {
  const date = T.date, tags = [...T.total.values()].sort((a, b) => b.exports - a.exports);
  if (!T.total.has(trade.tag)) { trade.tag = tags[0] ? tags[0].tag : ''; tradeDraw(); return; }
  const tag = trade.tag, mine = T.total.get(tag), customers = new Map(), suppliers = new Map(), mainTo = new Map(), mainFrom = new Map();
  for (const r of T.routes) {
    if (r.from !== tag && r.to !== tag) continue;
    const sells = r.from === tag, other = sells ? r.to : r.from;
    (sells ? customers : suppliers).set(other, r.value);
    for (const [g, v] of r.goods) {
      const m = sells ? mainTo : mainFrom, held = m.get(g);
      if (!held || v > held[1]) m.set(g, [other, v]);
    }
  }
  const members = T.spheres.get(tag) || [];
  const owner = [...T.spheres].find(([, m]) => m.includes(tag));
  host.append(econH('h3', {class: 's5-h3'}, nationFlag(tag), ' ', nameOf(tag, date)), s5Tiles([
    ['Exports a day', tradeMoney(mine.exports)], ['Imports a day', tradeMoney(mine.imports)],
    ['Balance', (mine.exports < mine.imports ? '−' : '') + tradeMoney(Math.abs(mine.exports - mine.imports))],
    ['Share of world trade', s5Pct(T.world ? mine.exports / T.world * 100 : 0, 2)],
    members.length ? ['Its sphere', s5Pl(members.length, 'member')] : ['In the sphere of', owner ? nameOf(owner[0], date) : 'nobody']]));
  const side = (map, title, note) => tradeBars(title, tradeTop(map, 12).map(([t, v]) => ({label: tradeName(t, date), value: v})), note);
  host.append(econH('div', {class: 'al-pair'}, side(customers, 'Customers', 'bought from ' + nameOf(tag, date) + ' in a day'),
    side(suppliers, 'Suppliers', 'sold to ' + nameOf(tag, date) + ' in a day')));
  if (members.length) host.append(econH('h3', {class: 's5-h3', text: 'Sphere of influence'}),
    econH('div', {class: 'al-flags'}, ...members.map(t => tradeName(t, date))));
  const rows = [...T.nat.get(tag)].map(([good, g]) => ({good, name: gameName(good), made: g.made, asked: g.asked, home: g.home,
    exports: g.exports, exportValue: g.exportValue, imports: g.imports, importValue: g.importValue,
    customer: mainTo.has(good) ? nameOf(mainTo.get(good)[0], date) : '', supplier: mainFrom.has(good) ? nameOf(mainFrom.get(good)[0], date) : ''}));
  const th = econH('div');
  host.append(econH('h3', {class: 's5-h3', text: 'Trade by good'}), th);
  const n1 = v => v.toFixed(1);
  const draw = () => s5Table(th, [{key: 'name', label: 'Good', cell: r => econGoodCell(r.good)},
    {key: 'made', label: 'Made', num: true, fmt: n1}, {key: 'asked', label: 'Asked for', num: true, fmt: n1},
    {key: 'home', label: 'Sold at home', num: true, fmt: n1}, {key: 'exports', label: 'Exports', num: true, fmt: n1},
    {key: 'exportValue', label: 'Exports £', num: true, fmt: tradeMoney}, {key: 'imports', label: 'Imports', num: true, fmt: n1},
    {key: 'importValue', label: 'Imports £', num: true, fmt: tradeMoney}, {key: 'customer', label: 'Main customer'},
    {key: 'supplier', label: 'Main supplier'}], rows, tradeSort('bygood', 'exportValue'), null, draw);
  draw();
}
function tradeRoutes(host, T) {
  const date = T.date;
  const rows = [...T.routes].sort((a, b) => b.value - a.value).slice(0, 400).map(r => ({
    from: r.from, to: r.to, fromName: nameOf(r.from, date), toName: nameOf(r.to, date), value: r.value,
    share: T.world ? r.value / T.world * 100 : 0, within: r.value ? r.sphereValue / r.value * 100 : 0,
    chief: tradeTop(r.goods, 3).map(([g, v]) => gameName(g) + ' ' + tradeMoney(v)).join(', ')}));
  const draw = () => s5Table(host, [{key: 'fromName', label: 'From', cell: r => tradeName(r.from, date)},
    {key: 'toName', label: 'To', cell: r => tradeName(r.to, date)}, {key: 'value', label: '£ a day', num: true, fmt: tradeMoney},
    {key: 'share', label: 'Share of world trade', num: true, fmt: v => s5Pct(v, 2)}, {key: 'within', label: 'Within a sphere', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'chief', label: 'Chief goods'}], rows, tradeSort('routes', 'value'), r => tradeOpen(r.from), draw, 400);
  draw();
}
function tradeGoods(host, T) {
  const date = T.date, list = [...T.goods.values()].sort((a, b) => b.value - a.value);
  if (!T.goods.has(trade.good)) trade.good = list[0] ? list[0].good : '';
  const rows = list.map(g => ({good: g.good, name: gameName(g.good), price: g.price, offered: g.offered, wanted: g.wanted, traded: g.traded, value: g.value}));
  const th = econH('div'), under = econH('div');
  host.append(th, under);
  const draw = () => s5Table(th, [{key: 'name', label: 'Good', cell: r => econGoodCell(r.good)},
    {key: 'price', label: 'Price', num: true, fmt: v => '£' + v.toFixed(2)}, {key: 'offered', label: 'On offer', num: true, fmt: v => v.toFixed(1)},
    {key: 'wanted', label: 'Wanted', num: true, fmt: v => v.toFixed(1)}, {key: 'traded', label: 'Traded', num: true, fmt: v => v.toFixed(1)},
    {key: 'value', label: '£ a day', num: true, fmt: tradeMoney}], rows, tradeSort('goods', 'value'), r => { trade.good = r.good; tradeDraw(); }, draw);
  draw();
  const g = T.goods.get(trade.good);
  if (!g) return;
  const by = key => { const m = new Map(); g.flows.forEach(f => m.set(f[key], (m.get(f[key]) || 0) + f.value)); return m; };
  const side = (m, title) => tradeBars(title, tradeTop(m, 10).map(([t, v]) => ({label: tradeName(t, date), value: v})));
  under.append(econH('h3', {class: 's5-h3', text: gameName(g.good) + ': who trades it (click a good above)'}),
    econH('div', {class: 'al-pair'}, side(by('from'), 'Sellers'), side(by('to'), 'Buyers')));
}
function tradeSpheres(host, T) {
  const date = T.date;
  if (!T.spheres.size) { host.append(s5Note('No nation has another in its sphere at this save.')); return; }
  const made = new Map(T.routes.map(r => [r.from + '|' + r.to, r.value]));
  const rows = [...T.spheres].map(([owner, members]) => ({tag: owner, name: nameOf(owner, date), count: members.length,
    pop: members.reduce((s, t) => s + (ctFact(t, date).total_pop || 0), 0),
    trade: members.reduce((s, t) => s + (made.get(owner + '|' + t) || 0) + (made.get(t + '|' + owner) || 0), 0), members}));
  const draw = () => s5Table(host, [{key: 'name', label: 'Great power', cell: r => tradeName(r.tag, date)},
    {key: 'count', label: 'Members', num: true, fmt: String}, {key: 'pop', label: 'Their people', num: true, fmt: s5Int},
    {key: 'trade', label: 'Trade with them a day', num: true, fmt: tradeMoney},
    {key: 'members', label: 'Sphere', cell: r => econH('div', {class: 'al-flags'}, ...r.members.map(t => tradeName(t, date)))}],
    rows, tradeSort('spheres', 'count'), null, draw);
  draw();
}

/* ---------------- peoples ---------------- */
const peoples = {date: null, view: 'culture', pick: '', sorts: {}};
function peoplesAt(date) {
  const sx = s5States(date), d = sx.haveLayers ? mapProvinceData(date) : null, W = (MAP && MAP.layerWords) || [];
  const out = {culture: new Map(), religion: new Map(), total: 0};
  const at = (m, k) => {
    let r = m.get(k);
    if (!r) { r = {key: k, size: 0, nations: new Map(), homes: 0, provinces: [], lit: 0, litPop: 0}; m.set(k, r); }
    return r;
  };
  for (const tag in DATA.cultures) for (const [c, n, accepted] of DATA.cultures[tag][date] || []) {
    const r = at(out.culture, c);
    r.size += n; out.total += n;
    r.nations.set(tag, {size: n, accepted: !!accepted});
    if (accepted) r.homes++;
  }
  if (d) for (const p of sx.provs) {
    const i = p.i, c = W[d.cw[i]], f = W[d.rw[i]];
    if (c && out.culture.has(c)) {
      const r = out.culture.get(c);
      r.provinces.push([p, d.cs[i]]); r.lit += p.lit * p.pop * d.cs[i]; r.litPop += p.pop * d.cs[i];
    }
    if (f) {                                        // a province only names its largest faith, and its share
      const r = at(out.religion, f), n = p.pop * d.rs[i];
      r.size += n; r.provinces.push([p, d.rs[i]]); r.lit += p.lit * n; r.litPop += n;
      const held = r.nations.get(p.owner) || {size: 0};
      held.size += n; r.nations.set(p.owner, held);
    }
  }
  return out;
}
function peoplesDraw() {
  const body = document.getElementById('peoplesbody');
  body.replaceChildren();
  const date = peoples.date, P = peoplesAt(date), view = peoples.view, map = P[view];
  const cult = view === 'culture';
  const named = k => cult ? cultureName(k) : gameName(k);
  body.append(econH('div', {class: 'controls ledger-toolbar'},
    s5Segs([['culture', 'Cultures'], ['religion', 'Religions']], view, v => { peoples.view = v; peoples.pick = ''; peoplesDraw(); }, 'Peoples view')));
  if (!map.size) { body.append(s5Missing('Nothing to show for this save.', cult ? 'No culture figures.' : 'Religions come from the province data, which this report was built without.')); return; }
  const list = [...map.values()].sort((a, b) => b.size - a.size);
  if (!map.has(peoples.pick)) peoples.pick = list[0].key;
  const all = list.reduce((s, r) => s + r.size, 0);
  const rows = list.map(r => ({key: r.key, name: named(r.key), size: r.size, share: all ? r.size / all * 100 : 0, nations: r.nations.size,
    homes: r.homes, provinces: r.provinces.length, lit: r.litPop ? indLit(r.lit / r.litPop) : null}));
  const cols = [{key: 'name', label: cult ? 'Culture' : 'Religion'}, {key: 'size', label: 'People', num: true, fmt: s5Int},
    {key: 'share', label: cult ? 'Share of the world' : 'Share of those counted', num: true, fmt: v => s5Pct(v, 2)},
    {key: 'nations', label: 'Nations where present', num: true, fmt: String}];
  if (cult) cols.push({key: 'homes', label: 'Primary or accepted in', num: true, fmt: String});
  cols.push({key: 'provinces', label: 'Provinces where largest', num: true, fmt: String},
    {key: 'lit', label: 'Literacy there', num: true, fmt: v => s5Pct(v, 1), title: 'Literacy of the provinces where it is the largest, weighted by how much of each it makes up'});
  const th = econH('div', {class: 'al-scroll'}), under = econH('div');
  body.append(th, under);
  const st = peoples.sorts[view] || (peoples.sorts[view] = {key: 'size', dir: -1});
  const draw = () => s5Table(th, cols, rows, st, r => { peoples.pick = r.key; peoplesDraw(); }, draw);
  draw();
  if (!cult) body.insertBefore(s5Note('A report holds each province’s largest faith and its share, so these counts leave out minority faiths inside a province.'), th);
  const one = map.get(peoples.pick);
  const nat = [...one.nations].sort((a, b) => b[1].size - a[1].size);
  const nrows = nat.map(([tag, x]) => ({tag, name: nameOf(tag, date), size: x.size, of: one.size ? x.size / one.size * 100 : 0,
    status: !cult ? '' : x.accepted ? 'Primary or accepted' : 'Not accepted'}));
  const nt = econH('div'), pt = econH('div');
  under.append(econH('h3', {class: 's5-h3', text: named(one.key) + ' by nation'}), nt, econH('h3', {class: 's5-h3', text: 'Provinces where ' + named(one.key) + ' is largest'}), pt);
  const nst = peoples.sorts.nat || (peoples.sorts.nat = {key: 'size', dir: -1});
  const ncols = [{key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)}, {key: 'size', label: 'People', num: true, fmt: s5Int},
    {key: 'of', label: cult ? 'Share of the culture' : 'Share of the faithful', num: true, fmt: v => s5Pct(v, 2)}];
  if (cult) ncols.push({key: 'status', label: 'Status'});
  const ndraw = () => s5Table(nt, ncols, nrows, nst, r => openCountry(r.tag, date), ndraw, 40);
  ndraw();
  const prows = one.provinces.map(([p, s]) => ({name: mapProvinceName(p.pid, date), tag: p.owner, nation: nameOf(p.owner, date), pop: p.pop, share: s * 100, lit: indLit(p.lit)}));
  const pst = peoples.sorts.prov || (peoples.sorts.prov = {key: 'pop', dir: -1});
  const pdraw = () => s5Table(pt, [{key: 'name', label: 'Province'}, {key: 'nation', label: 'Nation', cell: r => s5Nation(r.tag, date)},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'share', label: 'Its share', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)}], prows, pst, null, pdraw, 40);
  pdraw();
}

/* ---------------- the provinces ledger ---------------- */
const atlasp = {date: null, find: '', nat: '', st: {key: 'pop', dir: -1}};
function provincesDraw() {
  const body = document.getElementById('provbody');
  body.replaceChildren();
  const date = atlasp.date, sx = s5States(date);
  if (!sx.haveLayers) { body.append(s5Missing('No province data in this report.', 'Build the report with the mod folder, so the map is included.')); return; }
  const d = mapProvinceData(date), W = MAP.layerWords || [], rg = indRgoAt(date);
  const occ = (mapOwners[date] || {}).occ || new Map();
  const rows = sx.provs.map(p => {
    const j = rg && rg.get(p.pid), c = occ.get(p.pid);
    return {name: mapProvinceName(p.pid, date), state: p.g.name, tag: p.owner, nation: nameOf(p.owner, date),
      held: c === undefined ? '' : MAP.tags[c], pop: p.pop, culture: W[d.cw[p.i]] ? cultureName(W[d.cw[p.i]]) : '—',
      religion: W[d.rw[p.i]] ? gameName(W[d.rw[p.i]]) : '—', lit: indLit(p.lit), good: j ? j.good : '',
      goodName: j ? gameName(j.good) : '', workers: j ? j.workers : null, made: p.made, rail: p.rail, fort: p.fort};
  });
  const bar = econH('div', {class: 'controls ledger-toolbar'},
    s5Select([['', 'All nations'], ...[...new Set(rows.map(r => r.tag))].sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date))).map(t => [t, nameOf(t, date)])],
      atlasp.nat, v => { atlasp.nat = v; drawTable(); }, 'Nation'),
    s5Find(v => { atlasp.find = v; drawTable(); }, 'filter by province, state, culture or good', atlasp.find));
  const th = econH('div', {class: 'al-wide'});
  body.append(bar, th);
  const cols = [{key: 'name', label: 'Province'}, {key: 'state', label: 'State'}, {key: 'nation', label: 'Owner', cell: r => s5Nation(r.tag, date)},
    {key: 'held', label: 'Occupied by', cell: r => r.held ? s5Nation(r.held, date) : econH('span', {text: '—'})},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'culture', label: 'Culture'}, {key: 'religion', label: 'Religion'},
    {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'goodName', label: 'Resource', cell: r => r.good ? econGoodCell(r.good) : econH('span', {text: '—'})},
    {key: 'workers', label: 'Workers', num: true, fmt: s5Int}, {key: 'made', label: 'Output', num: true, fmt: econNum},
    {key: 'rail', label: 'Rail', num: true, fmt: String}, {key: 'fort', label: 'Fort', num: true, fmt: String}];
  function drawTable() {
    const f = atlasp.find;
    const l = rows.filter(r => (!atlasp.nat || r.tag === atlasp.nat)
      && (!f || [r.name, r.state, r.culture, r.goodName, r.nation].some(x => x.toLowerCase().includes(f))));
    s5Table(th, cols, l, atlasp.st, null, drawTable, 250);
  }
  drawTable();
}

/* ---------------- showing them ---------------- */
const ALMANAC = {
  'tab-trade': {state: trade, id: 'tradesave', draw: tradeDraw},
  'tab-peoples': {state: peoples, id: 'peoplessave', draw: peoplesDraw},
  'tab-provinces': {state: atlasp, id: 'provsave', draw: provincesDraw},
};
function almanacShow(tab) {
  const v = ALMANAC[tab], head = document.getElementById(v.id + 'bar');
  if (!v.state.sync) {
    v.state.date = DATA.lastDate;
    s5DateBar(head, v.state, v.id, v.draw);
  }
  v.state.sync();
  v.draw();
}
