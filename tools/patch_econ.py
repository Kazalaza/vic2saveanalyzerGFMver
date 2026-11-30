import re, sys
P = '/home/claude/an/template.py'
s = open(P, encoding='utf8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print('MISMATCH', n, 'for', old[:90].replace('\n', '\\n')); sys.exit(1)
    s = s.replace(old, new)

# ---------------------------------------------------------------- CSS
rep("""#econtable td:first-child{color:var(--ink-dim)}""",
"""#econtable td:first-child{color:var(--ink-dim)}
#econmetric{max-width:220px}
.econ-how{margin:2px 2px 10px;font-size:13px;color:var(--ink-dim)}
.econ-how>summary{cursor:pointer;color:var(--brass);width:max-content}
.econ-how>div{margin-top:6px;max-width:78ch;line-height:1.5}
.econ-how b{color:var(--ink)}""")

# ---------------------------------------------------------------- HTML
s, n = re.subn(r'<p class="note">Countries ranked by share of world output.*?</p>',
  '<p class="note" id="econnote"></p>\n      <details class="econ-how" id="econhow"><summary>How the dollars are estimated</summary><div id="econhowbody"></div></details>', s, count=1, flags=re.S)
assert n == 1

rep("""              <button type="button" data-view="pie" aria-pressed="false">Pie</button>
            </span>""",
"""              <button type="button" data-view="pie" aria-pressed="false">Pie</button>
            </span>
            <select id="econmetric" aria-label="What the chart shows" hidden></select>
            <span class="segments" id="econunits" role="group" aria-label="Units">
              <button type="button" data-unit="usd" aria-pressed="true" title="Estimated GDP in 1990 international dollars">Dollars</button>
              <button type="button" data-unit="game" aria-pressed="false" title="The game's own output figures">Game units</button>
            </span>
            <span class="segments" id="econlabels" role="group" aria-label="Chart labels" hidden>
              <button type="button" data-labels="both" aria-pressed="true" title="Amount and share">Both</button>
              <button type="button" data-labels="amount" aria-pressed="false">Amount</button>
              <button type="button" data-labels="pct" aria-pressed="false">Share</button>
            </span>""")

# ---------------------------------------------------------------- the estimate and the columns
rep("""const ECON_COLS = [
  {key: 'rank', label: '#', fixed: true, num: true, fmt: v => String(v)},""",
"""/* Dollars. Victoria II has no money that compares with a real economy, so the report builds an estimate in
   1990 international dollars, the unit economic historians use to set one era beside another:
     world GDP per person for the year (Maddison's long-run series, interpolated between his benchmark years)
       = a floor every person gets (subsistence farming, services, all that the game does not simulate)
       + the rest, shared out by each nation's part of the world's factory and RGO output.
   So a nation with no industry still has people who eat, and one with a great deal has its share of the surplus. */
const ECON_WORLD_PC = [[1000, 450], [1500, 566], [1600, 596], [1700, 616], [1820, 667], [1870, 873], [1913, 1526], [1950, 2113]];
const ECON_FLOOR = 400;
function econWorldPc(year) {
  const a = ECON_WORLD_PC, last = a.length - 1;
  if (!(year > a[0][0])) return a[0][1];
  let i = 1; while (i < last && year > a[i][0]) i++;
  const [y0, v0] = a[i - 1], [y1, v1] = a[i];
  return v0 * Math.pow(v1 / v0, (year - y0) / (y1 - y0));     // steady growth between benchmarks; the last stretch's pace after 1950
}
const econMoney = v => {
  const a = Math.abs(v);
  return (v < 0 ? '−$' : '$') + (a >= 1e12 ? (a / 1e12).toFixed(2) + 'tn' : fmtCount(a));
};
const econMoneyPc = v => '$' + Math.round(v).toLocaleString('en-US');

const ECON_COLS = [
  {key: 'rank', label: '#', fixed: true, num: true, fmt: v => String(v),
   title: 'Place among all nations by the column the table is sorted on, largest first'},""")

rep("""  {key: 'artisan', label: 'Artisans', num: true, add: true, off: true, fmt: econNum,
   title: 'Artisan production income. Not counted in output.'},""",
"""  {key: 'artisan', label: 'Artisans', num: true, add: true, off: true, fmt: econNum,
   title: 'Artisan production income. Not counted in output.'},
  {key: 'other', label: 'Subsistence & services', num: true, add: true, off: true, usdOnly: true, fmt: econMoney,
   title: 'The part of the estimate that is not factories or RGOs: a floor for every person'},""")

rep("""const econColOf = key => ECON_COLS.find(c => c.key === key);""",
"""const ECON_USD = {      // what a column shows when the table is in dollars: the figure it reads, its name and format
  share: {dkey: 'gdpShare', label: 'Share of world GDP', fmt: v => v.toFixed(2) + '%',
          title: 'Estimated GDP as a share of every nation’s combined GDP at this save'},
  output: {dkey: 'gdp', label: 'GDP', fmt: econMoney,
           title: 'Estimated GDP: a floor for every person plus the nation’s share of the world’s factory and RGO output'},
  factory: {dkey: 'gdpF', label: 'Industrial', fmt: econMoney, title: 'Dollars from factories'},
  rgo: {dkey: 'gdpR', label: 'Agricultural', fmt: econMoney, title: 'Dollars from RGOs: farms, mines and plantations'},
  artisan: {dkey: 'gdpA', label: 'Artisans', fmt: econMoney, title: 'Artisan production, valued like factory output. Already part of the floor, not added to GDP.'},
  other: {dkey: 'gdpO', label: 'Subsistence & services', fmt: econMoney},
  pc: {dkey: 'gdppc', label: 'GDP per capita', fmt: econMoneyPc, title: 'Estimated GDP divided by people (pop sizes × 4), in 1990 international dollars'},
};
const econColOf = key => ECON_COLS.find(c => c.key === key);
const econEff = c => (econ.unit === 'usd' && ECON_USD[c.key]) ? Object.assign({}, c, ECON_USD[c.key]) : c;
const econDK = c => c.dkey || c.key;""")

rep("""  key: 'share', dir: -1, q: '', page: 0, size: 25,""",
    """  key: 'share', dir: -1, q: '', page: 0, size: 25,
  unit: 'usd',                  // usd | game
  labels: 'both',               // chart labels: both | amount | pct""")

rep("""    if ([10, 25, 50, 100, 0].includes(p.size)) econ.size = p.size;
  }""",
"""    if ([10, 25, 50, 100, 0].includes(p.size)) econ.size = p.size;
    if (p.unit === 'usd' || p.unit === 'game') econ.unit = p.unit;
    if (['both', 'amount', 'pct'].includes(p.labels)) econ.labels = p.labels;
    if (!(p.seen || []).includes('other')) econ.hidden.add('other');
  }""")
rep("""JSON.stringify({order: econ.order, hidden: [...econ.hidden], size: econ.size})""",
    """JSON.stringify({order: econ.order, hidden: [...econ.hidden], size: econ.size, unit: econ.unit, labels: econ.labels, seen: ['other']})""")

# ---------------------------------------------------------------- the data
rep("""  const people = world.pop * ECON_PEOPLE;
  world.pc = people > 0 ? world.output / people : 0;""",
"""  const people = world.pop * ECON_PEOPLE;
  world.pc = people > 0 ? world.output / people : 0;
  // the dollar estimate (see the note above ECON_WORLD_PC)
  const yr = Number(DATA.years[i]) || parseInt(date, 10) || 1836;
  const wpc = econWorldPc(yr), floor = Math.min(ECON_FLOOR, wpc * 0.7);
  const k = world.output > 0 ? (wpc - floor) * people / world.output : 0;       // dollars for each unit of game output
  const usd = r => {
    const p = r.pop * ECON_PEOPLE;
    r.gdpO = floor * p; r.gdpF = k * r.factory; r.gdpR = k * r.rgo; r.gdpA = k * r.artisan;
    r.gdp = r.gdpO + k * r.output; r.gdppc = p > 0 ? r.gdp / p : 0;
  };
  rows.forEach(usd); usd(world);
  rows.forEach(r => { r.gdpShare = world.gdp > 0 ? r.gdp / world.gdp * 100 : 0; });
  world.gdpShare = 100;""")
rep("""  const out = {rows, world};
  econRowCache.set(date, out);""",
"""  const out = {rows, world, k, floor, wpc, year: yr, byTag: new Map(rows.map(r => [r.tag, r]))};
  econRowCache.set(date, out);""")

# ---------------------------------------------------------------- the countries table
rep("""  return ['rank', 'name', ...econ.order.filter(k => !econ.hidden.has(k))].map(econColOf);
}""",
"""  return ['rank', 'name', ...econ.order.filter(k => !econ.hidden.has(k))].map(econColOf)
    .filter(c => econ.unit === 'usd' || !c.usdOnly).map(econEff);
}
/* the place of every nation at a save by one figure, 1 = largest, equal figures sharing a place */
function econPlaces(rows, dk) {
  const m = new Map(), list = rows.filter(r => typeof r[dk] === 'number').sort((a, b) => b[dk] - a[dk]);
  let place = 0, prev = null;
  list.forEach((r, k) => { if (r[dk] !== prev) { place = k + 1; prev = r[dk]; } m.set(r.tag, place); });
  return m;
}
/* the figure the table is sorted on, for the place column: a text column falls back to output */
function econSortDK() {
  const c = econColOf(econ.key);
  return econDK(econEff(c && c.num && c.key !== 'rank' ? c : econColOf('output')));
}
function econSyncToolbar() {
  document.querySelectorAll('#econunits button').forEach(b => b.setAttribute('aria-pressed', b.dataset.unit === econ.unit));
  document.querySelectorAll('#econlabels button').forEach(b => b.setAttribute('aria-pressed', b.dataset.labels === econ.labels));
  document.querySelectorAll('#econviews button').forEach(b => b.setAttribute('aria-pressed', b.dataset.view === econ.view));
  const chart = econ.view !== 'table';
  document.getElementById('econlabels').hidden = !chart;
  const mt = document.getElementById('econmetric');
  mt.hidden = !chart;
  if (chart) {
    const cols = ECON_COLS.filter(c => c.num && c.key !== 'rank' && c.key !== 'share' && (econ.unit === 'usd' || !c.usdOnly));
    const want = econChartCol().key;
    if (mt.dataset.unit !== econ.unit || !mt.options.length) {
      mt.replaceChildren(...cols.map(c => econH('option', {value: c.key, text: econEff(c).label})));
      mt.dataset.unit = econ.unit;
    }
    mt.value = want;
  }
}
function econNoteHtml(d) {
  if (econ.unit !== 'usd')
    return ['Countries ranked by share of world output &mdash; the factory and RGO income of their provinces over the world total &mdash; with output per capita beside it. These are the game&rsquo;s own figures; switch to Dollars for an estimate in real money. Click a heading to sort, drag a heading to move its column, click a row to open it.', ''];
  return ['Countries ranked by <b>estimated GDP</b> in 1990 international dollars. Victoria II has no GDP, so the report estimates one from the world&rsquo;s real output for the year and each nation&rsquo;s part of it. Click a heading to sort, drag a heading to move its column, click a row to open it.',
    `Real world GDP per person at this save (${d.year < 1820 ? 'Maddison&rsquo;s long-run estimates' : 'Maddison&rsquo;s long-run estimates, steady growth between his benchmark years'}) is about <b>${econMoneyPc(d.wpc)}</b>. Of that, <b>${econMoneyPc(d.floor)}</b> a person is a floor every nation gets for the subsistence farming, services and trade the game does not simulate. The rest, ${econMoneyPc(d.wpc - d.floor)} a person across the world, is shared out by each nation&rsquo;s part of the world&rsquo;s factory and RGO output, so one unit of the game&rsquo;s output is worth about <b>${d.k >= 100 ? Math.round(d.k).toLocaleString('en-US') : d.k.toFixed(d.k >= 1 ? 2 : 4)}</b> dollars at this save. A nation&rsquo;s GDP is its floor plus its share of that rest. Because the world total follows history while the shares follow your campaign, the figures are estimates of the right size, not measurements. Artisans are not counted, as before.`];
}""")

rep("""  document.getElementById('econtable').closest('#econ-table-view').hidden = econ.view !== 'table';
  document.getElementById('econ-chart-view').hidden = econ.view === 'table';
  document.querySelectorAll('#econviews button').forEach(b =>
    b.setAttribute('aria-pressed', b.dataset.view === econ.view));""",
"""  document.getElementById('econtable').closest('#econ-table-view').hidden = econ.view !== 'table';
  document.getElementById('econ-chart-view').hidden = econ.view === 'table';
  econSyncToolbar();
  const places = econPlaces(rows, econSortDK()), dData = econData(econ.date);
  const [noteTxt, howTxt] = econNoteHtml(dData);
  document.getElementById('econnote').innerHTML = noteTxt;
  document.getElementById('econhow').hidden = !howTxt;
  document.getElementById('econhowbody').innerHTML = howTxt;""")

rep("""    th.append(econH('button', {text: c.label, type: 'button', onclick: () => {
      econ.dir = econ.key === c.key ? -econ.dir : (c.key === 'rank' || c.key === 'name' ? 1 : -1);
      econ.key = c.key; econ.page = 0; econDrawCountries();""",
"""    th.append(econH('button', {text: c.label, type: 'button', onclick: () => {
      if (c.key === 'rank') econ.dir = -econ.dir;          // the place column turns the list over; the figure it follows stays
      else {
        econ.dir = econ.key === c.key ? -econ.dir : (c.key === 'name' ? 1 : -1);
        econ.key = c.key;
      }
      econ.page = 0; econDrawCountries();""")

rep("""    } else if (c.key === 'rank') td.textContent = r.rank == null ? '' : String(r.rank);
    else {
      const v = r[c.key];""",
"""    } else if (c.key === 'rank') td.textContent = r.tag && places.has(r.tag) ? String(places.get(r.tag)) : '';
    else {
      const v = r[econDK(c)];""")

rep("""  const col = econColOf(econ.key) || econColOf('share');
  return list.sort(econCmp(col.key, econ.dir));""",
"""  const col = econEff(econColOf(econ.key) || econColOf('share'));
  return list.sort(econCmp(econDK(col), econ.dir));""")

rep("""  document.getElementById('econfoot').textContent =
    `${rows.length} nations · world output ${econNum(world.output)} (industrial ${econNum(world.factory)}, agricultural ${econNum(world.rgo)}) · per capita ${world.pc.toFixed(3)}`;""",
"""  document.getElementById('econfoot').textContent = econ.unit === 'usd'
    ? `${rows.length} nations · world GDP ${econMoney(world.gdp)} (industrial ${econMoney(world.gdpF)}, agricultural ${econMoney(world.gdpR)}, subsistence & services ${econMoney(world.gdpO)}) · per capita ${econMoneyPc(world.gdppc)} · 1990 international dollars`
    : `${rows.length} nations · world output ${econNum(world.output)} (industrial ${econNum(world.factory)}, agricultural ${econNum(world.rgo)}) · per capita ${world.pc.toFixed(3)}`;""")

# the column menu names follow the unit
rep("""  econ.order.forEach((key, idx) => {
    const col = econColOf(key);""",
"""  econ.order.forEach((key, idx) => {
    const col = econEff(econColOf(key));
    if (col.usdOnly && econ.unit !== 'usd') return;""")

# ---------------------------------------------------------------- bars and pie
i0 = s.index("/* ---------- bar and pie views ---------- */")
i1 = s.index("/* ---------- goods list ---------- */")
chart = r'''/* ---------- bar and pie views ---------- */
/* the column the charts draw: the one the list is sorted on (a share is charted as the output it is a share of) */
function econChartCol() {
  let c = econColOf(econ.key);
  if (!c || !c.num || c.key === 'rank' || (c.usdOnly && econ.unit !== 'usd')) c = econColOf('share');
  return c.key === 'share' ? econColOf('output') : c;
}
/* Fit a label that is already in the page into `maxW`: a little smaller first, then cut with an ellipsis, so a long
   name never runs on under whatever sits beside it. */
function econFit(t, maxW, size) {
  const full = t.textContent;
  const width = () => { try { return t.getComputedTextLength() || full.length * 6.6 * (+t.getAttribute('font-size') / 13); } catch (e) { return full.length * 6.6 * (+t.getAttribute('font-size') / 13); } };
  let fs = size; t.setAttribute('font-size', fs);
  while (width() > maxW && fs > size - 2.5) { fs -= 0.5; t.setAttribute('font-size', fs); }
  if (width() > maxW) {
    let n = full.length;
    while (n > 2 && width() > maxW) { n--; t.textContent = full.slice(0, n).trimEnd() + '…'; }
  }
}
function econDrawChart(shown) {
  const svg = document.getElementById('econchart');
  svg.textContent = '';
  const {world} = econData(econ.date);
  const vc = econEff(econChartCol()), dk = econDK(vc), add = !!vc.add, searching = !!econ.q.trim();
  const list = shown.filter(r => r[dk] > 0).sort((a, b) => b[dk] - a[dk]);
  const total = list.reduce((s, r) => s + r[dk], 0);
  const wv = typeof world[dk] === 'number' && world[dk] > 0 ? world[dk] : null;
  const pctOf = v => (v / total * 100).toFixed(1) + '%';
  const side = (v, pie) => pie || add ? pctOf(v) : wv ? (v / wv).toFixed(2) + '× world' : null;
  const label = (v, pie) => {
    const sd = side(v, pie);
    if (econ.labels === 'amount' || !sd) return vc.fmt(v);
    return econ.labels === 'pct' ? sd : `${vc.fmt(v)} · ${sd}`;
  };
  const what = add ? (searching ? 'percentages are of the nations listed' : 'percentages are of the world total')
    : wv ? 'each figure is shown against the world average' : 'only nations with a figure above zero are drawn';
  document.getElementById('econchartnote').textContent =
    `${vc.label} · ${what}.` + (!add && econ.view === 'pie' ? ' A pie of a per-person or rate figure compares nations with each other; the slices are not parts of a whole.' : '') +
    ' Pick another figure above, or click a nation to open its page.';
  if (!list.length) {
    const t = el('text', {x: 500, y: 200, 'text-anchor': 'middle', fill: '#C9AC80', 'font-size': 14});
    t.textContent = 'Nothing to chart.'; svg.append(t); return;
  }
  const mono = 'IBM Plex Mono, monospace';
  if (econ.view === 'bars') {
    const top = list.slice(0, Math.min(econ.size || 25, 50)), peak = top[0][dk], rowH = 28, X0 = 318, MAXW = 500;
    svg.setAttribute('viewBox', `0 0 1000 ${top.length * rowH + 20}`);
    top.forEach((r, k) => {
      const y = 10 + k * rowH;
      const g = el('g', {class: 'econ-bar', tabindex: 0, role: 'link', 'aria-label': `${r.name}: ${label(r[dk])}`});
      svg.append(g);
      const tt = el('title'); tt.textContent = `${r.name}: ${vc.fmt(r[dk])}`; g.append(tt);
      const nr = el('text', {x: 24, y: y + 17, fill: '#C9AC80', 'font-size': 12, 'text-anchor': 'end', 'font-family': mono}); nr.textContent = String(k + 1); g.append(nr);
      const src = flagSrc(r.tag);
      if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
      else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
      const nm = el('text', {x: 70, y: y + 17, fill: '#F4E7CC', 'font-size': 13}); nm.textContent = r.name; g.append(nm);
      econFit(nm, X0 - 70 - 12, 13);
      const w = Math.max(1, r[dk] / peak * MAXW);
      g.append(el('rect', {x: X0, y: y + 3, width: w, height: 18, fill: colourFor(r.tag), opacity: .9}));
      const v = el('text', {x: X0 + w + 8, y: y + 17, fill: '#C9AC80', 'font-size': 12, 'font-family': mono});
      v.textContent = label(r[dk]); g.append(v);
      g.onclick = () => econOpen('country', r.tag);
      g.onkeydown = e => { if (e.key === 'Enter') econOpen('country', r.tag); };
    });
  } else {
    svg.setAttribute('viewBox', '0 0 1000 440');
    const top = list.slice(0, 11);
    const rest = total - top.reduce((s, r) => s + r[dk], 0);
    const slices = top.map(r => ({label: r.name, value: r[dk], colour: colourFor(r.tag), tag: r.tag}));
    if (rest > 0) slices.push({label: 'Other (' + (list.length - top.length) + ')', value: rest, colour: '#8A7A5A', tag: null});
    let a0 = -Math.PI / 2;
    const cx = 220, cy = 220, rad = 190;
    slices.forEach((s, k) => {
      const frac = s.value / total, a1 = a0 + frac * Math.PI * 2;
      let d;
      if (frac > .9999) d = `M${cx - rad} ${cy}A${rad} ${rad} 0 1 1 ${cx + rad} ${cy}A${rad} ${rad} 0 1 1 ${cx - rad} ${cy}Z`;
      else {
        const x0 = cx + rad * Math.cos(a0), y0 = cy + rad * Math.sin(a0), x1 = cx + rad * Math.cos(a1), y1 = cy + rad * Math.sin(a1);
        d = `M${cx} ${cy}L${x0} ${y0}A${rad} ${rad} 0 ${frac > .5 ? 1 : 0} 1 ${x1} ${y1}Z`;
      }
      const path = el('path', {d, fill: s.colour, stroke: '#2A0F17', 'stroke-width': 1.5, class: 'econ-slice',
        tabindex: s.tag ? 0 : -1, 'aria-label': `${s.label}: ${(frac * 100).toFixed(1)}%`});
      if (s.tag) { path.onclick = () => econOpen('country', s.tag); path.onkeydown = e => { if (e.key === 'Enter') econOpen('country', s.tag); }; }
      const tip = el('title'); tip.textContent = `${s.label}: ${vc.fmt(s.value)} (${(frac * 100).toFixed(1)}%)`; path.append(tip);
      svg.append(path);
      const ly = 40 + k * 29;
      svg.append(el('rect', {x: 470, y: ly - 11, width: 16, height: 16, fill: s.colour}));
      const t = el('text', {x: 496, y: ly + 2, fill: '#F4E7CC', 'font-size': 14}); t.textContent = s.label; svg.append(t);
      const p = el('text', {x: 985, y: ly + 2, fill: '#C9AC80', 'font-size': 13, 'text-anchor': 'end', 'font-family': mono});
      p.textContent = label(s.value, true); svg.append(p);
      let pw = 0; try { pw = p.getComputedTextLength(); } catch (e) { /* not drawn yet */ }
      econFit(t, 985 - 496 - (pw || 150) - 16, 14);
      a0 = a1;
    });
  }
}

'''
s = s[:i0] + chart + s[i1:]

# ---------------------------------------------------------------- country page
rep("""  const pcRank = [...rows].sort((a, b) => b.pc - a.pc).findIndex(x => x.tag === tag) + 1;
  const strip = econH('div', {class: 'military-strength-strip econ-strip'},
    econTile('World rank', '#' + r.rank + ' of ' + rows.length),
    econTile('Share of world output', r.share.toFixed(2) + '%'),
    econTile('Output', econNum(r.output)),
    econTile('Output per capita', r.pc.toFixed(3)),
    econTile('Per capita rank', '#' + pcRank),""",
"""  const usdOn = econ.unit === 'usd';
  const pcRank = econPlaces(rows, usdOn ? 'gdppc' : 'pc').get(tag), wRank = econPlaces(rows, usdOn ? 'gdp' : 'output').get(tag);
  const strip = econH('div', {class: 'military-strength-strip econ-strip'},
    econTile('World rank', '#' + wRank + ' of ' + rows.length),
    ...(usdOn ? [
      econTile('Share of world GDP', r.gdpShare.toFixed(2) + '%'),
      econTile('GDP (estimated)', econMoney(r.gdp)),
      econTile('GDP per capita', econMoneyPc(r.gdppc)),
      econTile('Per capita rank', '#' + pcRank),
      econTile('Game output', econNum(r.output)),
    ] : [
      econTile('Share of world output', r.share.toFixed(2) + '%'),
      econTile('Output', econNum(r.output)),
      econTile('Output per capita', r.pc.toFixed(3)),
      econTile('Per capita rank', '#' + pcRank),
    ]),""")

rep("""    econH('span', {text: label}), econH('span', {class: 'mono', text: `${econNum(v)} · ${r.output > 0""",
    """    econH('span', {text: label}), econH('span', {class: 'mono', text: `${usdOn ? econMoney(v * econData(econ.date).k) : econNum(v)} · ${r.output > 0""")

rep("""    econH('p', {class: 'note', text: `Artisans made a further ${econNum(r.artisan)}; they are not counted in output. Output per capita is ${world.pc > 0 ? (r.pc / world.pc).toFixed(2) + '× the world average' : 'not comparable'}.`}));""",
"""    econH('p', {class: 'note', text: usdOn
      ? `The estimate adds ${econMoney(r.gdpO)} for subsistence and services (${econMoneyPc(econData(econ.date).floor)} for each of its people), which makes its GDP per capita ${world.gdppc > 0 ? (r.gdppc / world.gdppc).toFixed(2) + '× the world average' : 'not comparable'}. Artisans made a further ${econMoney(r.gdpA)}, not counted.`
      : `Artisans made a further ${econNum(r.artisan)}; they are not counted in output. Output per capita is ${world.pc > 0 ? (r.pc / world.pc).toFixed(2) + '× the world average' : 'not comparable'}.`}));""")

# ---------------------------------------------------------------- history
rep("""const ECON_HIST = [
  ['share', 'Share of world output', v => v.toFixed(2) + '%'],""",
"""const ECON_HIST = [
  ['gdp', 'GDP (estimated, 1990 $)', econMoney],
  ['gdppc', 'GDP per capita (estimated, 1990 $)', econMoneyPc],
  ['share', 'Share of world output', v => v.toFixed(2) + '%'],""")
rep("""    const pts = DATA.dates.map((d, i) => {
      const v = econSer(tag, sel.value === 'share' ? 'output' : sel.value, i);""",
"""    const usdKey = sel.value === 'gdp' || sel.value === 'gdppc';
    const pts = DATA.dates.map((d, i) => {
      if (usdKey) { const row = econData(d).byTag.get(tag); return row ? [years[i], row[sel.value]] : null; }
      const v = econSer(tag, sel.value === 'share' ? 'output' : sel.value, i);""")
rep("""      zeroFloor: sel.value !== 'balance', readout,""", """      zeroFloor: sel.value !== 'balance', readout,""")
rep("""  histKey: 'share',""", """  histKey: 'gdp',""")

# ---------------------------------------------------------------- wiring
rep("""  document.querySelectorAll('#econmodes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === econ.mode));
  document.getElementById('econ-countries').hidden""",
"""  document.querySelectorAll('#econmodes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === econ.mode));
  econSyncToolbar();
  document.getElementById('econ-countries').hidden""")
rep("""  document.querySelectorAll('#econviews button').forEach(b => b.onclick = () => { econ.view = b.dataset.view; econDrawCountries(); });""",
"""  document.querySelectorAll('#econviews button').forEach(b => b.onclick = () => { econ.view = b.dataset.view; econDrawCountries(); });
  document.querySelectorAll('#econunits button').forEach(b => b.onclick = () => {
    econ.unit = b.dataset.unit; econSavePrefs(); econDrawColMenu(); econRender();
  });
  document.querySelectorAll('#econlabels button').forEach(b => b.onclick = () => { econ.labels = b.dataset.labels; econSavePrefs(); econDrawCountries(); });
  document.getElementById('econmetric').onchange = e => { econ.key = e.target.value; econ.dir = -1; econ.page = 0; econDrawCountries(); };""")

open(P, 'w', encoding='utf8').write(s)
print('ok', len(s))
