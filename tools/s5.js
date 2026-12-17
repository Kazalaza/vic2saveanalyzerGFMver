/* =============== STEP 50 · shared pieces for Industry, Stability, Geopolitics and Chronicle =============== */
const S5_MIN_POP = 250000;                       // per-head and index rankings leave out nations smaller than this
const s5I = d => DATA.dates.indexOf(d);
const s5Ser = (tag, key, d) => { const v = econSer(tag, key, s5I(d)); return typeof v === 'number' && isFinite(v) ? v : null; };
const s5Yr = d => { const i = s5I(d); return i >= 0 ? +DATA.years[i] : parseFloat(d); };
const s5Ok = v => typeof v === 'number' && isFinite(v);
const s5Pct = (v, d = 1) => s5Ok(v) ? v.toFixed(d) + '%' : '—';
const s5Int = v => s5Ok(v) ? Math.round(v).toLocaleString('en-US') : '—';
const s5Dec = (v, d = 1) => s5Ok(v) ? v.toFixed(d) : '—';
const s5Signed = (v, d = 1) => s5Ok(v) ? (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d) : '—';
const s5Clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const s5Year = d => String(d || '').split('.')[0];
const s5Join = (list, and = 'and') => list.length < 2 ? (list[0] || '') : list.length === 2 ? list[0] + ' ' + and + ' ' + list[1] : list.slice(0, -1).join(', ') + ', ' + and + ' ' + list[list.length - 1];
const s5Ord = n => { const s = ['th', 'st', 'nd', 'rd'], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); };
const s5Pl = (n, one, many) => s5Int(n) + ' ' + (Math.round(n) === 1 ? one : (many || one + 's'));
const s5Dim = (n) => ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'][n] || String(n);
const s5Big = v => !s5Ok(v) ? '—' : v >= 1e9 ? (v / 1e9).toFixed(2) + ' billion' : v >= 1e6 ? (v / 1e6).toFixed(v >= 1e7 ? 1 : 2) + ' million' : v >= 1e3 ? Math.round(v / 1e3) + ' thousand' : String(Math.round(v));

/* One nation's name as a button that opens its country page */
function s5Nation(tag, date) {
  const b = econH('button', {class: 'nation-toggle', type: 'button', title: 'Open the country page'}, nationFlag(tag));
  const n = econH('span', {text: nameOf(tag, date)}); n.style.color = colourFor(tag);
  b.append(n);
  b.onclick = e => { e.stopPropagation(); openCountry(tag, date); };
  return b;
}
/* A save selector with arrows. `st.date` is the state; `st.sync()` re-reads it. */
function s5DateBar(host, st, id, onChange) {
  const sel = econH('select', {id, 'aria-label': 'Save'});
  DATA.dates.forEach(d => sel.append(new Option(d, d)));
  const prev = econH('button', {type: 'button', title: 'Previous save', 'aria-label': 'Previous save', text: '◀'});
  const next = econH('button', {type: 'button', title: 'Next save', 'aria-label': 'Next save', text: '▶'});
  const upd = () => { sel.value = st.date; const k = s5I(st.date); prev.disabled = k <= 0; next.disabled = k >= DATA.dates.length - 1; };
  const go = d => { st.date = d; upd(); onChange(); };
  sel.onchange = () => go(sel.value);
  prev.onclick = () => { const k = s5I(st.date); if (k > 0) go(DATA.dates[k - 1]); };
  next.onclick = () => { const k = s5I(st.date); if (k < DATA.dates.length - 1) go(DATA.dates[k + 1]); };
  host.append(econH('label', {class: 'tb-label', for: id, style: 'margin:0', text: 'Save'}), prev, sel, next);
  st.sync = upd; upd();
}
/* A segmented switch: items [[key, label], ...] */
function s5Segs(items, cur, onPick, label) {
  const box = econH('div', {class: 'segments', role: 'group', 'aria-label': label || 'View'});
  items.forEach(([k, l, tip]) => {
    const b = econH('button', {type: 'button', 'data-k': k, text: l, title: tip || '', 'aria-pressed': k === cur});
    b.onclick = () => { box.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); onPick(k); };
    box.append(b);
  });
  return box;
}
function s5Select(items, cur, onPick, label) {
  const s = econH('select', {'aria-label': label || '', title: label || ''});
  items.forEach(([k, l]) => s.append(new Option(l, k)));
  s.value = cur; s.onchange = () => onPick(s.value);
  return s;
}
function s5NationSelect(date, cur, onPick, label) {
  const s = econH('select', {'aria-label': label || 'Nation', title: label || 'Nation'});
  const tags = tagsAt(date).sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  tags.forEach(t => s.append(new Option(nameOf(t, date) === t ? t : nameOf(t, date) + ' · ' + t, t)));
  if (tags.includes(cur)) s.value = cur;
  s.onchange = () => onPick(s.value);
  setTimeout(() => { try { searchSelect(s, 'search nations'); } catch (e) {} }, 0);
  return s;
}
function s5Find(onInput, ph, val) {
  const i = econH('input', {type: 'search', class: 'selsearch', style: 'width:200px', placeholder: ph || 'filter', 'aria-label': ph || 'filter'});
  i.value = val || ''; i.oninput = () => onInput(i.value.trim().toLowerCase());
  return i;
}
function s5Tiles(items) {
  return econH('div', {class: 'military-strength-strip econ-strip ct-tiles'}, ...items.map(([l, v, sub]) =>
    econH('div', null, econH('div', {class: 'tb-label', text: l}), econH('div', {class: 'military-stat', text: v == null ? '—' : v}),
      sub ? econH('div', {class: 'ct-sub', text: sub}) : null)));
}
function s5Note(text, cls) { return econH('p', {class: 'note ' + (cls || ''), text}); }
function s5Missing(title, text) {
  return econH('div', {class: 's5-missing'}, econH('b', {text: title}), ' ', text);
}
function s5Head(kicker, title, sub) {
  return econH('div', {class: 'ledger-heading'}, econH('div', null, econH('p', {class: 'tb-label', text: kicker}), econH('h2', {text: title})),
    sub ? econH('p', {class: 'note', text: sub}) : null);
}

/* A table with a "#" column that follows the sort; clicking "#" reverses. cols as in econTable. */
function s5Table(host, cols, rows, st, onClick, redraw, max) {
  const col = k => cols.find(c => c.key === k);
  if (!st.key) { st.key = (cols.find(c => c.num) || cols[0]).key; st.dir = col(st.key).num ? -1 : 1; }
  if (st.key !== '_n') st.base = st.key;
  const bc = col(st.base) || cols[0];
  const placed = [...rows].sort(econCmp(st.base, bc.num ? -1 : 1));
  placed.forEach((r, i) => { r._n = i + 1; });
  const sorted = [...rows].sort(econCmp(st.key, st.dir));
  const shown = max ? sorted.slice(0, max) : sorted;
  econTable(host, [{key: '_n', label: '#', num: true, fmt: String, title: 'Place by the column the table is sorted on; click to reverse'}, ...cols], shown, st, onClick, redraw);
  if (max && sorted.length > max) host.append(s5Note(`Showing the first ${max} of ${sorted.length}; use the filter to find the rest.`));
}

/* ---- charts ---- */
/* Horizontal bars. items: [{label, value, colour, tag?, sub?, key?}] already in the order wanted. */
function s5Bars(svg, items, fmt, open, opts = {}) {
  svg.textContent = '';
  const rowH = 28, X0 = opts.x0 || 318, MAXW = 1000 - X0 - (items.some(r => r.sub) ? 380 : 170), peak = Math.max(1e-9, ...items.map(r => r.value));
  svg.setAttribute('viewBox', `0 0 1000 ${Math.max(1, items.length) * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: open ? 0 : -1, role: open ? 'link' : 'img', 'aria-label': `${r.label}: ${fmt(r.value)}`});
    svg.append(g);
    const tt = el('title'); tt.textContent = `${r.label}: ${fmt(r.value)}${r.sub ? ' · ' + r.sub : ''}`; g.append(tt);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    let lx = 32;
    if (r.tag) {
      const src = flagSrc(r.tag, r.date);
      if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
      else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
      lx = 70;
    }
    const nm = el('text', {x: lx, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.label; g.append(nm);
    econFit(nm, X0 - lx - 12, 13);
    const w = Math.max(1, Math.max(0, r.value) / peak * MAXW);
    g.append(el('rect', {x: X0, y: y + 3, width: w, height: 18, fill: r.colour || (r.tag ? colourFor(r.tag) : 'var(--brass)'), opacity: .9}));
    const v = el('text', {x: X0 + w + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'});
    v.textContent = fmt(r.value) + (r.sub ? ' · ' + r.sub : ''); g.append(v);
    if (open) { g.onclick = () => open(r); g.onkeydown = e => { if (e.key === 'Enter') open(r); }; }
  });
}
/* Stacked bars: items [{label, tag?, parts: [v,...], total}], parts described by `defs` [{label, colour}] */
function s5Stack(svg, items, defs, fmt, open) {
  svg.textContent = '';
  const rowH = 28, X0 = 318, MAXW = 500, peak = Math.max(1e-9, ...items.map(r => r.total));
  svg.setAttribute('viewBox', `0 0 1000 ${Math.max(1, items.length) * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: open ? 0 : -1, role: open ? 'link' : 'img', 'aria-label': r.label}); svg.append(g);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    let lx = 32;
    if (r.tag) {
      const src = flagSrc(r.tag, r.date);
      if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
      else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
      lx = 70;
    }
    const nm = el('text', {x: lx, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.label; g.append(nm);
    econFit(nm, X0 - lx - 12, 13);
    let x = X0;
    defs.forEach((df, j) => {
      const v = r.parts[j]; if (!(v > 0)) return;
      const w = v / peak * MAXW;
      const seg = el('rect', {x, y: y + 3, width: Math.max(.5, w), height: 18, fill: df.colour});
      const tt = el('title'); tt.textContent = `${r.label} · ${df.label}: ${fmt(v)}`; seg.append(tt);
      g.append(seg); x += w;
    });
    const lab = el('text', {x: x + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'}); lab.textContent = fmt(r.total); g.append(lab);
    if (open) { g.onclick = () => open(r); g.onkeydown = e => { if (e.key === 'Enter') open(r); }; }
  });
}
function s5Legend(defs) {
  return econH('div', {class: 'stackwrap'}, ...defs.map(d => {
    const dot = econH('i'); dot.style.background = d.colour;
    return econH('span', {class: 'slegend'}, dot, d.label);
  }));
}
/* A line chart with the lines named at their right-hand ends. series: [{name, colour, pts: [{x, y, d}]}] */
function s5Lines(series, opts = {}) {
  const W2 = 1000, H2 = opts.h || 380, L = 54, R = 170, T = 14, B = 30;
  const all = series.flatMap(s => s.pts);
  const box = econH('div', {class: 's5-lines'});
  if (all.length < 2) { box.append(s5Note('Not enough saves to draw lines.')); return box; }
  let x0 = Math.min(...all.map(p => p.x)), x1 = Math.max(...all.map(p => p.x));
  let lo = opts.min != null ? opts.min : Math.min(...all.map(p => p.y)), hi = opts.max != null ? opts.max : Math.max(...all.map(p => p.y));
  if (hi <= lo) hi = lo + 1;
  const X = v => L + (x1 === x0 ? .5 : (v - x0) / (x1 - x0)) * (W2 - L - R), Y = v => T + (1 - (v - lo) / (hi - lo)) * (H2 - T - B);
  const svg = el('svg', {viewBox: `0 0 ${W2} ${H2}`, class: 'ct-svg', role: 'img', 'aria-label': opts.label || 'Lines'});
  const fmt = opts.fmt || (v => String(Math.round(v)));
  for (let k = 0; k <= 4; k++) {
    const v = lo + (hi - lo) * k / 4, y = Y(v);
    svg.append(el('line', {x1: L, x2: W2 - R, y1: y, y2: y, class: 'ct-axis', opacity: .6}));
    const t = el('text', {x: L - 6, y: y + 4, class: 'ct-dim', 'font-size': 11, 'text-anchor': 'end'}); t.textContent = fmt(v); svg.append(t);
  }
  const span = x1 - x0, step = span > 60 ? 20 : span > 28 ? 10 : span > 12 ? 5 : 2;
  for (let yr = Math.ceil(x0 / step) * step; yr <= x1; yr += step) {
    const t = el('text', {x: X(yr), y: H2 - 10, class: 'ct-dim', 'font-size': 11, 'text-anchor': 'middle'}); t.textContent = String(yr); svg.append(t);
    svg.append(el('line', {x1: X(yr), x2: X(yr), y1: H2 - B, y2: H2 - B + 4, class: 'ct-axis'}));
  }
  if (opts.mark != null && opts.mark >= x0 && opts.mark <= x1) svg.append(el('line', {x1: X(opts.mark), x2: X(opts.mark), y1: T, y2: H2 - B, class: 'ct-now'}));
  const ends = [];
  series.forEach(s => {
    if (s.pts.length < 1) return;
    const d = s.pts.map((p, k) => (k ? 'L' : 'M') + X(p.x).toFixed(1) + ' ' + Y(p.y).toFixed(1)).join('');
    const pth = el('path', {d, fill: 'none', stroke: s.colour, 'stroke-width': s.w || 2, 'stroke-linejoin': 'round'});
    const tt = el('title'); tt.textContent = s.name; pth.append(tt); svg.append(pth);
    const last = s.pts[s.pts.length - 1];
    ends.push({s, y: Y(last.y), x: X(last.x)});
    s.pts.forEach(p => {
      const hit = el('circle', {cx: X(p.x), cy: Y(p.y), r: 6, fill: 'transparent', class: 'ct-hit-dot'});
      const t2 = el('title'); t2.textContent = `${s.name} · ${p.d || p.x} · ${fmt(p.y)}`; hit.append(t2);
      if (opts.onPoint) { hit.style.cursor = 'pointer'; hit.onclick = () => opts.onPoint(s, p); }
      svg.append(hit);
    });
  });
  ends.sort((a, b) => a.y - b.y);
  let prev = -99;
  ends.forEach(e => { e.ly = Math.max(e.y, prev + 14); prev = e.ly; });
  ends.forEach(e => {
    const t = el('text', {x: e.x + 8, y: e.ly + 4, 'font-size': 12, fill: e.s.colour, class: 's5-endlabel'}); t.textContent = e.s.name;
    econFit(t, R - 14, 12); svg.append(t);
  });
  box.append(svg);
  return box;
}

/* ---- the numbers by save ---- */
const S5_POPKEYS = ['farmers', 'labourers', 'serfs', 'slaves', 'craftsmen', 'clerks', 'artisans', 'soldiers', 'officers', 'clergymen', 'bureaucrats', 'aristocrats', 'capitalists'];
const s5RowCache = new Map();
/* every nation holding land at a save, with what the report knows of it, and its share of the world's industry */
function s5Rows(date) {
  if (s5RowCache.has(date)) return s5RowCache.get(date);
  const rows = [], eco = econData(date);
  for (const tag of DATA.tags) {
    const prov = s5Ser(tag, 'provinces', date);
    if (!(prov > 0)) continue;
    const po = (DATA.pops[tag] || {})[date] || {};
    const pop = s5Ser(tag, 'total_pop', date) || 0;
    const e = eco.byTag.get(tag) || {};
    const r = {tag, date, name: nameOf(tag, date), pop, provinces: prov, states: s5Ser(tag, 'states', date) || 0,
      fl: s5Ser(tag, 'factory_levels', date) || 0, fc: s5Ser(tag, 'factory_count', date) || 0,
      fout: s5Ser(tag, 'factory_output', date) || 0, rgo: s5Ser(tag, 'rgo_output', date) || 0, art: s5Ser(tag, 'artisan_output', date) || 0,
      output: s5Ser(tag, 'output', date) || 0, rail: s5Ser(tag, 'railroad_levels', date) || 0,
      lit: s5Ser(tag, 'avg_literacy', date), techs: s5Ser(tag, 'techs', date) || 0, prestige: s5Ser(tag, 'prestige', date) || 0,
      mil: s5Ser(tag, 'avg_militancy', date), con: s5Ser(tag, 'avg_consciousness', date),
      life: s5Ser(tag, 'life_unmet_pct', date), starv: s5Ser(tag, 'starving_pct', date), acc: s5Ser(tag, 'accepted_pct', date),
      brig: s5Ser(tag, 'brigades', date) || 0, ships: s5Ser(tag, 'ships', date) || 0,
      gdp: e.gdp || 0, gdppc: e.gdppc || 0, po};
    r.workers = (po.craftsmen || 0) + (po.clerks || 0);
    r.workShare = pop > 0 ? r.workers / pop * 100 : null;
    r.avgLevel = r.fc > 0 ? r.fl / r.fc : null;
    r.indShare = r.output > 0 ? r.fout / r.output * 100 : null;
    r.railPer = prov > 0 ? r.rail / prov : null;
    r.flPerM = pop > 0 ? r.fl / (pop / 1e6) : null;
    rows.push(r);
  }
  const sum = k => rows.reduce((s, r) => s + (r[k] || 0), 0);
  const world = {fl: sum('fl'), fc: sum('fc'), fout: sum('fout'), rgo: sum('rgo'), art: sum('art'), output: sum('output'), rail: sum('rail'),
    workers: sum('workers'), pop: sum('pop'), gdp: sum('gdp'), provinces: sum('provinces')};
  const sh = (v, w) => w > 0 ? v / w : 0;
  rows.forEach(r => {
    r.sFl = sh(r.fl, world.fl); r.sFout = sh(r.fout, world.fout); r.sWork = sh(r.workers, world.workers); r.sRail = sh(r.rail, world.rail);
    r.ipower = (r.sFl + r.sFout + r.sWork + r.sRail) / 4 * 100;
  });
  rows.sort((a, b) => b.ipower - a.ipower);
  rows.forEach((r, k) => { r.iRank = k + 1; });
  const out = {rows, world, byTag: new Map(rows.map(r => [r.tag, r]))};
  s5RowCache.set(date, out);
  return out;
}
/* a nation's first and last save holding land */
function s5Span(tag) { return typeof ctSpan === 'function' ? ctSpan(tag) : null; }
/* the save a given number of years before `date` (or the first save when there is none that far back) */
function s5Before(date, years) {
  const y = s5Yr(date); let base = null;
  if (years <= 0) return DATA.dates[0];
  for (const d of DATA.dates) if (s5Yr(d) <= y - years + 0.01) base = d;
  return base || DATA.dates[0];
}

/* ---- states: provinces grouped the way the game groups them, for each owner ---- */
const s5StCache = new Map();
function s5States(date) {
  if (s5StCache.has(date)) return s5StCache.get(date);
  mapDecoded();
  const d = mapProvinceData(date), ex = mapProvinceExtra(date), flatO = (MAP.provinceOutput || {})[date];
  const res = {date, states: [], provs: [], byProv: new Map(), haveLayers: !!d, haveExtra: !!ex, haveOut: !!(flatO && flatO.length), haveIdeo: false};
  if (!d) { s5StCache.set(date, res); return res; }
  const own = (mapOwners[date] || {own: new Map()}).own;
  const outAt = new Map();
  if (flatO) for (let i = 0; i + 2 < flatO.length; i += 3) outAt.set(flatO[i], [flatO[i + 1] / 100, flatO[i + 2] / 100]);
  const ideo = typeof mapIdeologyStates === 'function' ? mapIdeologyStates(date, d) : null;
  res.haveIdeo = !!ideo;
  const groups = new Map();
  for (let i = 0; i < d.n; i++) {
    const pid = d.pid[i], o = own.get(pid);
    if (o === undefined) continue;
    const reg = populationRegionOf(pid), key = o + '|' + reg;
    let g = groups.get(key);
    if (!g) { g = {key, owner: MAP.tags[o], region: reg, pids: [], pop: 0, litW: 0, made: 0, fl: 0, fout: 0, rail: 0, fort: 0, cult: new Map(), radW: 0, ideoW: 0}; groups.set(key, g); }
    const p = {pid, owner: g.owner, region: reg, i, pop: d.size[i], lit: d.lit[i], made: 0, rail: 0, fort: 0, fl: 0, key};
    const oa = outAt.get(pid); if (oa) { p.made = oa[0]; g.fout = Math.max(g.fout, oa[1]); }
    const e = ex && ex.get(pid); if (e) { p.rail = e[0]; p.fort = e[1]; p.fl = e[2]; g.fl = Math.max(g.fl, e[2]); }
    g.pids.push(pid); g.pop += p.pop; g.litW += p.lit * p.pop; g.made += p.made; g.rail += p.rail; g.fort += p.fort;
    g.cult.set(d.cw[i], (g.cult.get(d.cw[i]) || 0) + p.pop);
    res.provs.push(p); res.byProv.set(pid, p); p.g = g;
  }
  for (const g of groups.values()) {
    g.n = g.pids.length;
    g.name = mapStateName(g.pids[0], date) || populationDefaultName(g.region);
    g.lit = g.pop > 0 ? g.litW / g.pop : null;
    g.railPer = g.n ? g.rail / g.n : 0;
    let best = null, bw = -1; for (const [w, v] of g.cult) if (v > bw) { bw = v; best = w; }
    g.culture = best != null && MAP.layerWords ? (MAP.layerWords[best] || '') : '';
    g.cultureShare = g.pop > 0 ? bw / g.pop : 0;
    if (ideo) {
      const sh = ideo.get(g.pids[0]);
      if (sh) { g.shares = sh.shares; g.lead = sh.lead; g.rad = (sh.shares[0] || 0) + (sh.shares[1] || 0) + (sh.shares[4] || 0) + (sh.shares[5] || 0) + (sh.shares[7] || 0); }
    }
    g.total = g.made + g.fout;
    g.perK = g.pop > 0 ? g.total / g.pop * 1000 : 0;
    res.states.push(g);
  }
  s5StCache.set(date, res);
  return res;
}
const s5StatesOf = (date, tag) => s5States(date).states.filter(g => g.owner === tag);

/* ---- jump to the world map with a layer on ---- */
function s5ShowOnMap(layer, date) {
  selectTab('tab-nations');
  const ms = mkId('mapsave');
  if (date && ms && ms.value !== date) { ms.value = date; ms.dispatchEvent(new Event('change')); }
  const ls = mkId('maplayer');
  if (ls && [...ls.options].some(o => o.value === layer)) { ls.value = layer; ls.dispatchEvent(new Event('change')); }
  const t = mkId('tab-nations'); if (t && t.scrollIntoView) t.scrollIntoView({block: 'start'});
}
