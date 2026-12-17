/* Map modes: what the people, the land and the economy of every province looked like on every date, painted as province colours.

   decodeLayers() undoes the file's delta coding once (all dates, all columns, aligned to one list of province ids).  modeColours() turns
   one date and one mode into "which colour group is every province in" + the colours + a legend; ProvinceArt paints that (one path per
   colour group, so neighbouring provinces of one colour have no seams between them). */

export const OUT_Q = 48;                                   // output is stored as round(ln(1+x) * OUT_Q)
const COLS = ['cw', 'rw', 'pop', 'lit', 'cs', 'rs', 'rail', 'fort', 'fac', 'made', 'out'];

export function decodeLayers(doc) {
  const L = doc.layers; if (!L || !L.pids || !L.pids.length) return null;
  const P = L.pids.length, cum = {}, byDate = {};
  for (const n of COLS) cum[n] = new Int32Array(P);
  for (const date of doc.dates) {
    const f = L.f[date], o = {};
    for (const n of COLS) { const a = cum[n], d = f ? f[n] : null; if (d) for (let i = 0; i < P; i++) a[i] += d[i]; o[n] = a.slice(); }
    byDate[date] = o;
  }
  const idx = new Map(); L.pids.forEach((p, i) => idx.set(p, i));
  delete L.f;                                       // the coded form is no longer needed
  return {pids: L.pids, idx, P, byDate, words: L.words || [], cultureColours: L.cultureColours || {}, cultureNames: L.cultureNames || {},
          religionNames: L.religionNames || {}, regions: L.regions || {}, stateNames: L.stateNames || {}, cache: new Map(), ranks: {}};
}

/* ---- colours ---- */
function hsl(h, s, l) {
  s /= 100; l /= 100;
  const a = s * Math.min(l, 1 - l), f = n => { const k = (n + h / 30) % 12; return l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)); };
  return [Math.round(f(0) * 255), Math.round(f(8) * 255), Math.round(f(4) * 255)];
}
const hex = h => [1, 3, 5].map(k => parseInt(h.slice(k, k + 2), 16));
const CAT = [[222, 166, 60], [82, 150, 214], [206, 88, 76], [104, 188, 118], [166, 124, 208], [226, 212, 92], [56, 178, 172], [216, 132, 168], [150, 160, 62], [196, 122, 64], [128, 146, 170]];
for (let i = 0; CAT.length < 40; i++) CAT.push(hsl((i * 137.508 + 20) % 360, [60, 46, 72][i % 3], [58, 68, 46][(i >> 1) % 3]));
const OTHER = [150, 146, 136], DIM = [38, 44, 52];
const REL_FAMILIES = [
  [/catholic|protestant|orthodox|christian|coptic|anglican|lutheran|reformed|calvin|monophys|nestor|armenian|uniate|copt/, 214, 56],
  [/sunni|shia|shiite|ibad|islam|muslim|druze|alevi|sufi|ahmad|wahhab|zaydi|ismaili/, 138, 52],
  [/hindu|sikh|jain|vaishn|shaiv|brahman/, 28, 78], [/buddh|mahayana|theravada|gelug|vajrayana|lamaist|tibet|zen/, 47, 82],
  [/shinto|confuc|tao|folk|ancestor/, 352, 62], [/jew|judais|hebrew|samarit/, 278, 46], [/animis|pagan|tribal|shaman|fetish|totem|voodoo|polythe|spirit/, 24, 34]];
const REL_FIXED = {
  catholic: '#F2C230', protestant: '#3F7FE0', reformed: '#1B3F9A', anglican: '#8EC3F2', lutheran: '#62A8D6', orthodox: '#8E3FBF', miaphysite: '#C2338F',
  coptic: '#C2338F', nestorian: '#2BB6A3', moravian: '#7FD0E0', sunni: '#2E8B3E', shiite: '#A5D63F', ibadi: '#1F6B5A', yazidi: '#8C7A2F', druze: '#6FBF8E',
  hindu: '#F07F1E', jain: '#FFB066', sikh: '#E0A030', mahayana: '#D2691E', theravada: '#B8860B', gelugpa: '#8B4513', vajrayana: '#A0522D',
  confucian: '#D9534F', shinto: '#FF9EB5', tengri: '#6FA8A0', animist: '#A68A64', fetishist: '#5C4A32', jewish: '#F5F5F5', zoroastrian: '#FF4500'};
const REL_SHADES = {catholic: 48, protestant: 66, orthodox: 36, sunni: 40, shiite: 60, ibadi: 52};

/* every culture / religion that leads a province somewhere, the one that leads the most (over all dates) first; each keeps one colour */
function categories(Ly, field) {
  if (Ly.ranks[field]) return Ly.ranks[field];
  const key = field === 'culture' ? 'cw' : 'rw', led = new Map();
  for (const d of Object.values(Ly.byDate)) { const a = d[key], p = d.pop; for (let i = 0; i < Ly.P; i++) if (p[i] > 0 && a[i]) led.set(a[i], (led.get(a[i]) || 0) + 1); }
  const ranked = [...led.entries()].sort((a, b) => b[1] - a[1]).map(e => e[0]), colour = new Map();
  if (field === 'religion') {
    const used = new Array(REL_FAMILIES.length).fill(0); let other = 0;
    for (const w of ranked) {
      const raw = String(Ly.words[w] || '').toLowerCase(), fixed = REL_FIXED[raw];
      if (fixed) { colour.set(w, hex(fixed)); continue; }
      const fi = REL_FAMILIES.findIndex(f => f[0].test(raw));
      if (fi < 0) { colour.set(w, hsl((other++ * 137.508 + 300) % 360, 40, [58, 70, 46][other % 3])); continue; }
      const n = used[fi]++, shade = REL_SHADES[raw], light = shade || [52, 40, 64, 46, 58, 34, 70][n % 7];
      colour.set(w, hsl((REL_FAMILIES[fi][1] + ((n % 5) - 2) * (shade ? 0 : 26) + 360) % 360, REL_FAMILIES[fi][2], light));
    }
  } else {
    ranked.forEach((w, i) => {
      const given = Ly.cultureColours[String(Ly.words[w] || '')];
      colour.set(w, given ? hex(given) : CAT[i % CAT.length]);
    });
  }
  return (Ly.ranks[field] = {colour, ranked});
}
const titleCase = s => s.replace(/_/g, ' ').replace(/(^|\s)(\S)/g, (_m, a, b) => a + b.toUpperCase());
export function wordName(Ly, w, field) {
  const raw = Ly.words[w] || '', known = (field === 'religion' ? Ly.religionNames : Ly.cultureNames)[raw];
  return known || (raw ? titleCase(raw) : 'Unknown');
}

const RAMP = [[116, 26, 38], [190, 84, 50], [218, 186, 76], [122, 178, 86], [28, 112, 62]];
function ramp(t) {
  t = Math.max(0, Math.min(1, t));
  const x = t * (RAMP.length - 1), i = Math.min(RAMP.length - 2, Math.floor(x)), f = x - i, a = RAMP[i], b = RAMP[i + 1];
  return [0, 1, 2].map(k => Math.round(a[k] + (b[k] - a[k]) * f));
}
export const RAMP_CSS = 'linear-gradient(90deg,' + RAMP.map((c, i) => `rgb(${c}) ${i * 25}%`).join(',') + ')';
const css = c => `rgb(${c[0]},${c[1]},${c[2]})`;

export const MODES = [
  {key: 'pol', label: 'Political', hint: 'Countries as the game paints them'},
  {key: 'culture', label: 'Culture', hint: 'The culture with most people in each province', cat: 'culture'},
  {key: 'religion', label: 'Religion', hint: 'The religion with most people in each province', cat: 'religion'},
  {key: 'pop', label: 'Population', hint: 'People per province', scale: 'log', fmt: 'count'},
  {key: 'lit', label: 'Literacy', hint: 'Share of the people who can read', scale: 'lin', fmt: 'pct'},
  {key: 'fac', label: 'Industry', hint: 'Factory levels of the state', scale: 'log', fmt: 'count'},
  {key: 'out', label: 'Output', hint: 'What the state’s land and factories made in a day', scale: 'log', fmt: 'count'},
  {key: 'outpc', label: 'Output per head', hint: 'Output per 1,000 people', scale: 'lin', fmt: 'count'},
  {key: 'rail', label: 'Railroads', hint: 'Railroad level of the province', scale: 'lin', fmt: 'count'},
];
export const modeDef = key => MODES.find(m => m.key === key);

export const fmtCount = v => v >= 1e9 ? (v / 1e9).toFixed(1) + 'B' : v >= 1e6 ? (v / 1e6).toFixed(v >= 1e7 ? 0 : 1) + 'M' : v >= 1e3 ? (v / 1e3).toFixed(v >= 1e4 ? 0 : 1) + 'k' : v >= 10 ? String(Math.round(v)) : (Math.round(v * 10) / 10) + '';
export const fmtPct = v => Math.round(v) + '%';

/* output of every state (owner + region): its provinces' RGOs and artisans, plus its factories (the state's biggest figure) */
export function stateOutput(Ly, date, own) {
  const d = Ly.byDate[date], g = new Float64Array(Ly.P), pc = new Float64Array(Ly.P), states = new Map();
  for (let i = 0; i < Ly.P; i++) {
    const pid = Ly.pids[i], o = own.get(pid); if (o === undefined) continue;
    const key = o + '|' + (Ly.regions[pid] || pid);
    let s = states.get(key); if (!s) states.set(key, s = {made: 0, fac: 0, pop: 0, ix: []});
    s.made += Math.expm1(d.made[i] / OUT_Q); s.fac = Math.max(s.fac, Math.expm1(d.out[i] / OUT_Q)); s.pop += d.pop[i] * 4; s.ix.push(i);
  }
  for (const s of states.values()) { const v = s.made + s.fac, p = s.pop > 0 ? v / s.pop * 1000 : 0; for (const i of s.ix) { g[i] = v; pc[i] = p; } }
  return {g, pc};
}

/** colours for one mode on one date.  own: Map province -> tag index (only owned provinces are painted).
    Returns {fg: Int32Array(maxId+1) group per province, fcol: css colour per group, legend, hasData} */
export function modeColours(Ly, mode, date, own, maxId, focus = 0) {
  const def = modeDef(mode), d = Ly.byDate[date];
  const fg = new Int32Array(maxId + 1), fcol = [''], gOf = new Map();
  const group = rgb => { const k = (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]; let g = gOf.get(k); if (!g) { g = fcol.length; fcol.push(css(rgb)); gOf.set(k, g); } return g; };
  const put = (i, rgb) => { const pid = Ly.pids[i]; if (pid <= maxId && own.has(pid)) fg[pid] = group(rgb); };
  const legend = {title: def.label, hint: def.hint};
  if (def.cat) {
    const cats = categories(Ly, def.cat), A = def.cat === 'culture' ? d.cw : d.rw, S = def.cat === 'culture' ? d.cs : d.rs, count = new Map();
    for (let i = 0; i < Ly.P; i++) {
      const pid = Ly.pids[i]; if (d.pop[i] <= 0 || !own.has(pid)) continue;
      const w = A[i]; let base = cats.colour.get(w) || OTHER;
      if (focus) base = w === focus ? base : DIM;
      const s = S[i] / 100, k = focus && w !== focus ? 1 : Math.round((0.5 + 0.5 * Math.max(0, Math.min(1, (s - 0.34) / 0.66))) * 5) / 5;
      put(i, [0, 1, 2].map(j => Math.round(96 + (base[j] - 96) * k)));
      count.set(w, (count.get(w) || 0) + 1);
    }
    const total = [...count.values()].reduce((a, b) => a + b, 0) || 1;
    legend.rows = [...count.entries()].sort((a, b) => b[1] - a[1]).map(([w, n]) => ({word: w, name: w ? wordName(Ly, w, def.cat) : 'Unknown', rgb: cats.colour.get(w) || OTHER, frac: n / total}));
    legend.focus = focus;
    return {fg, fcol, legend, hasData: count.size > 0};
  }
  // numeric modes
  let vals = new Float64Array(Ly.P), has = new Uint8Array(Ly.P);
  if (mode === 'out' || mode === 'outpc') { const so = stateOutput(Ly, date, own), a = mode === 'out' ? so.g : so.pc; for (let i = 0; i < Ly.P; i++) { vals[i] = a[i]; has[i] = own.has(Ly.pids[i]) ? 1 : 0; } }
  else if (mode === 'pop') { for (let i = 0; i < Ly.P; i++) { vals[i] = d.pop[i] * 4; has[i] = d.pop[i] > 0 && own.has(Ly.pids[i]) ? 1 : 0; } }
  else if (mode === 'lit') { for (let i = 0; i < Ly.P; i++) { vals[i] = d.lit[i]; has[i] = d.pop[i] > 0 && own.has(Ly.pids[i]) ? 1 : 0; } }
  else { const a = d[mode]; for (let i = 0; i < Ly.P; i++) { vals[i] = a[i]; has[i] = own.has(Ly.pids[i]) ? 1 : 0; } }
  const sorted = []; for (let i = 0; i < Ly.P; i++) if (has[i]) sorted.push(vals[i]);
  sorted.sort((a, b) => a - b);
  if (!sorted.length) return {fg, fcol, legend, hasData: false};
  const at = q => sorted[Math.min(sorted.length - 1, Math.max(0, Math.round(q * (sorted.length - 1))))];
  const min = sorted[0], max = sorted[sorted.length - 1], log = def.scale === 'log';
  let lo = at(0.02), hi = log ? max : at(0.98);
  if (hi <= lo) { lo = min; hi = max; }
  const f = log ? v => Math.log(1 + Math.max(0, v)) : v => v, flo = f(lo), fhi = f(hi);
  for (let i = 0; i < Ly.P; i++) if (has[i]) put(i, ramp(Math.round((fhi > flo ? (f(vals[i]) - flo) / (fhi - flo) : 0.5) * 40) / 40));
  const fmt = def.fmt === 'pct' ? fmtPct : fmtCount;
  legend.ramp = {lo: fmt(lo), hi: fmt(hi), log, at: v => Math.max(0, Math.min(1, fhi > flo ? (f(Math.max(0, v)) - flo) / (fhi - flo) : 0.5))};
  return {fg, fcol, legend, hasData: true};
}
