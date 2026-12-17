/* =====================================================================================================================
   Electorate (scanner step 55): DATA.politics holds, per save and nation, the voting laws, the upper house the
   last election gave, and the nation's people counted by pop type and culture class (0 the primary culture, 1 an
   accepted culture, 2 any other). Who may vote follows from the laws and is an ESTIMATE: a save does not list its
   voters, so they are counted from the franchise (which strata vote, and with what weight) and the citizens' rights
   (which cultures count). Used by the Countries tab (ctElectorate) and the exported plate (elPanel).
   ===================================================================================================================== */
const EL_IDEO = {
  reactionary: ['Reactionary', [92, 134, 150]], conservative: ['Conservative', [62, 111, 217]], liberal: ['Liberal', [227, 195, 43]],
  radical: ['Radical', [232, 132, 42]], socialist: ['Socialist', [217, 69, 59]], communist: ['Communist', [140, 29, 47]],
  fascist: ['Fascist', [104, 72, 52]]};
const EL_IDEO_ORDER = ['reactionary', 'conservative', 'liberal', 'radical', 'socialist', 'communist', 'fascist'];
// law word -> [name, what it means]
const EL_FRANCHISE = {
  none_voting: ['No voting', 'Nobody votes.'],
  landed_voting: ['Landed voting', 'Only the rich vote.'],
  wealth_voting: ['Wealth voting', 'The rich and the middle class vote, equally.'],
  wealth_weighted_voting: ['Weighted wealth voting', 'The rich and the middle class vote; a rich vote counts twice.'],
  universal_weighted_voting: ['Weighted universal voting', 'Everyone votes; a rich vote counts 3, a middle-class vote 2, a poor vote 1.'],
  universal_voting: ['Universal voting', 'Everyone votes, equally.']};
const EL_WEIGHT = {
  none_voting: {}, landed_voting: {rich: 1}, wealth_voting: {rich: 1, middle: 1}, wealth_weighted_voting: {rich: 2, middle: 1},
  universal_weighted_voting: {rich: 3, middle: 2, poor: 1}, universal_voting: {rich: 1, middle: 1, poor: 1}};
const EL_RIGHTS = {
  primary_culture_only: ['Primary culture only', [0]],
  culture_voting_only: ['Primary and accepted cultures', [0, 1]],
  all_voting_pops: ['All cultures', [0, 1, 2]]};
const EL_COMPOSITION = {appointed: 'Appointed', population_equal_weight: 'Seats by population', state_equal_weight: 'Seats equal for every state', party_appointed: 'Appointed by the ruling party'};
const EL_SYSTEM = {first_past_the_post: 'First past the post', proportional_representation: 'Proportional representation', jefferson_method: 'Jefferson method'};
const EL_BALLOTS = {secret_ballots: 'Secret ballots', non_secret_ballots: 'Open ballots', harassment: 'Opposition harassed', underground_parties: 'Parties banned', gerrymandering: 'Gerrymandered districts'};
const EL_STRATA = [['rich', 'Rich'], ['middle', 'Middle class'], ['poor', 'Poor']];
const elWord = (table, w) => w == null ? null : (table[w] ? (Array.isArray(table[w]) ? table[w][0] : table[w]) : String(w).replace(/_/g, ' '));
const elCss = c => 'rgb(' + c.join(',') + ')';
const elIdeoName = k => (EL_IDEO[k] || [k.charAt(0).toUpperCase() + k.slice(1)])[0];
const elIdeoColour = k => (EL_IDEO[k] || [0, [140, 140, 130]])[1];
function elDate(s) {
  const d = String(s || '').split('.').map(Number);
  if (!d[0] || d[0] < 1) return null;
  return `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
}
const elX = () => (typeof DATA !== 'undefined' && DATA.politics && DATA.politics.rows) || null;

/* the rows of one save, decoded once: Map tag -> {tag, election, franchise, citizens, composition, system, ballots, upper, pops} */
const elMemo = {};
function elRows(date) {
  if (elMemo[date]) return elMemo[date];
  const P = DATA.politics, raw = P && P.rows && P.rows[date];
  if (!raw) return null;
  const W = P.words, strata = P.strata || [], out = new Map();
  for (const r of raw) {
    const upper = [];
    for (let i = 0; i + 1 < r[9].length; i += 2) upper.push([P.ideologies[r[9][i]], r[9][i + 1] / 10000]);
    const pops = [];
    for (let i = 0; i + 2 < r[10].length; i += 3) pops.push({kind: P.kinds[r[10][i]], stratum: strata[r[10][i]] || 'poor', cls: r[10][i + 1], size: r[10][i + 2] * POP_SCALE});
    out.set(r[0], {tag: r[0], ruling: r[1], election: W[r[2]], franchise: W[r[3]], citizens: W[r[4]], composition: W[r[5]], system: W[r[6]], ballots: W[r[7]], active: r[8], upper, pops});
  }
  return (elMemo[date] = out);
}
function elFor(tag, date) { const m = elX() && elRows(date); return m ? m.get(tag) || null : null; }

/* A pop is four people (POP_SCALE): a man, a woman and two children, and the children never vote, so half of every pop is
   of voting age. Everything the electorate counts (who may vote, the classes, the cultures) is counted in adults. */
const EL_ADULTS = .5;

/* Who may vote under the laws this save has, from the nation's people. `size` is in people, as the page's own population
   figures are (the scanner's pop sizes times POP_SCALE); the counts that come back are adults, except `total`, which is
   everyone. Returns null when the laws are not known. */
function elVoters(e) {
  const weight = EL_WEIGHT[e.franchise], rights = (EL_RIGHTS[e.citizens] || [null, [0, 1, 2]])[1];
  if (!weight) return null;
  const mk = () => ({pop: 0, may: 0, w: 0});
  const strata = {rich: mk(), middle: mk(), poor: mk()}, cls = [mk(), mk(), mk()];
  let slaves = 0, total = 0, adults = 0, may = 0, votes = 0;
  for (const p of e.pops) {
    const n = p.size * EL_ADULTS;
    total += p.size; adults += n;
    if (p.kind === 'slaves') { slaves += n; continue; }
    const s = strata[p.stratum] || strata.poor, c = cls[p.cls] || cls[2];
    s.pop += n; c.pop += n;
    const w = weight[strata[p.stratum] ? p.stratum : 'poor'];
    if (w && rights.includes(p.cls)) { s.may += n; c.may += n; s.w += n * w; c.w += n * w; may += n; votes += n * w; }
  }
  return {strata, cls, slaves, total, adults, may, votes, weight, rights};
}

/* The words both views use. */
function elWords(e, v) {
  const f = EL_FRANCHISE[e.franchise];
  return {
    franchise: elWord(EL_FRANCHISE, e.franchise), rule: f ? f[1] : '', citizens: elWord(EL_RIGHTS, e.citizens),
    system: elWord(EL_SYSTEM, e.system), composition: elWord(EL_COMPOSITION, e.composition), ballots: elWord(EL_BALLOTS, e.ballots),
    election: e.franchise === 'none_voting' ? null : /^(1830|1836)\.1\.1$/.test(e.election || '') ? 'none since the game began' : elDate(e.election), voters: v ? v.may : null,
    share: v && v.adults > 0 ? v.may / v.adults * 100 : null, shareAll: v && v.total > 0 ? v.may / v.total * 100 : null};
}
const elBig = n => n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 1 : 2) + ' million' : n >= 1e3 ? Math.round(n / 1e3).toLocaleString('en-US') + ' thousand' : String(Math.round(n));
const elSorted = e => e.upper.filter(([, s]) => s > 0).sort((a, b) => EL_IDEO_ORDER.indexOf(a[0]) - EL_IDEO_ORDER.indexOf(b[0]) || b[1] - a[1]);

/* The people's own ideology, for the comparison: the shares of every ideology among all the nation's people (voters or not),
   from the map's per-province figures, or null. */
function elPeople(tag, date) {
  try {
    if (!(MAP && MAP.ideologyCount > 0 && (MAP.provinceIdeology || {})[date])) return null;
    mapDecoded();
    const flat = MAP.provinceIdeology[date], n = MAP.ideologyCount, own = mapOwners[date].own, index = MAP.tags.indexOf(tag), pd = mapProvinceData(date);
    if (index < 0) return null;
    const sum = new Map(); let tot = 0;
    for (let i = 0; i + n < flat.length; i += n + 1) {
      if (own.get(flat[i]) !== index) continue;
      const j = pd && pd.at.get(flat[i]), w = j === undefined || j === null ? 0 : pd.size[j];
      for (let k = 0; k < n; k++) { const v = flat[i + 1 + k] / 1000 * w; if (v > 0) { const nm = (MAP_IDEOLOGY[k + 1] || ['Unknown'])[0].toLowerCase(); sum.set(nm, (sum.get(nm) || 0) + v); tot += v; } }
    }
    if (!(tot > 0)) return null;
    return [...sum.entries()].map(([k, v]) => [k, v / tot]);
  } catch (err) { return null; }
}

/* ---------------------------------------- the Countries tab ---------------------------------------- */
function elBar(parts, label) {
  const bar = econH('div', {class: 'el-bar', role: 'img', 'aria-label': label});
  for (const [k, s] of parts) {
    const seg = econH('i', {title: elIdeoName(k) + ' ' + (s * 100).toFixed(1) + '%'});
    seg.style.cssText = `width:${(s * 100).toFixed(3)}%;background:${elCss(elIdeoColour(k))}`;
    bar.append(seg);
  }
  return bar;
}
function ctElectorate(tag, date) {
  const e = elFor(tag, date);
  if (!e) {
    return ctBox('Electorate and upper house', econH('p', {class: 'note', text: elX()
      ? 'This save holds no voting data for this nation.'
      : 'Voting laws and the upper house are not in this report: scan the saves again with the newest scanner to add them.'}));
  }
  const v = elVoters(e), w = elWords(e, v), up = elSorted(e), people = elPeople(tag, date);
  const kids = [];
  kids.push(ctDl([['Voting franchise', w.franchise], ['Who counts as a citizen', w.citizens], ['Voting system', w.system], ['Upper house seats', w.composition],
    ['Ballots', w.ballots], ['Last election', w.election || 'None held']]));
  kids.push(econH('h3', {class: 'mk-h', text: 'Upper house'}));
  if (up.length) {
    kids.push(elBar(up, 'Upper house by ideology'));
    for (const [k, s] of up) kids.push(ctBarRow(elIdeoName(k), s, 1, elCss(elIdeoColour(k)), (s * 100).toFixed(1) + '%'));
    if (people && people.length) {
      const pp = people.filter(([, s]) => s > 0).sort((a, b) => EL_IDEO_ORDER.indexOf(a[0]) - EL_IDEO_ORDER.indexOf(b[0]));
      kids.push(econH('h3', {class: 'mk-h', text: 'All the people, voters or not'}), elBar(pp, 'All the people by ideology'));
      kids.push(econH('p', {class: 'note', text: 'The same colours: the upper house is what voters chose, the bar above is what everyone believes.'}));
    }
  } else kids.push(econH('p', {class: 'note', text: 'No upper house is recorded for this nation.'}));
  kids.push(econH('h3', {class: 'mk-h', text: 'Who can vote · estimate'}));
  if (!v) kids.push(econH('p', {class: 'note', text: 'The voting law of this save is not one this report knows.'}));
  else {
    kids.push(econH('p', {class: 'note el-rule', text: w.rule}));
    if (v.may > 0) kids.push(econH('p', {class: 'el-big'}, econH('b', {text: '≈ ' + elBig(v.may)}), ` may vote: ${w.share.toFixed(1)}% of the adults, ${w.shareAll.toFixed(1)}% of all ${elBig(v.total)} people.`));
    const rows = EL_STRATA.map(([k, name]) => {
      const s = v.strata[k], wt = v.weight[k];
      return [name, s.pop, wt ? (s.may >= s.pop - .5 ? 'all' : s.may > 0 ? elBig(s.may) : 'none (cultures)') : 'no', wt ? '×' + wt : '—'];
    });
    const tbl = econH('table', {class: 'strength-ledger econ-ledger el-table'});
    tbl.append(econH('thead', null, econH('tr', null, ...['Class', 'Adults', 'May vote', 'Votes each'].map(h => econH('th', {text: h})))));
    const body = econH('tbody');
    rows.forEach(r => body.append(econH('tr', null, econH('td', {text: r[0]}), econH('td', {text: elBig(r[1])}), econH('td', {text: r[2]}), econH('td', {text: r[3]}))));
    if (v.slaves > 0) body.append(econH('tr', null, econH('td', {text: 'Slaves'}), econH('td', {text: elBig(v.slaves)}), econH('td', {text: 'never'}), econH('td', {text: '—'})));
    tbl.append(body);
    kids.push(econH('div', {class: 'tablewrap econ-wrap'}, tbl));
    if (v.votes > 0 && Object.keys(v.weight).length > 1) {
      const sh = EL_STRATA.filter(([k]) => v.strata[k].w > 0).map(([k, name]) => `${name.replace(' class', '').toLowerCase()} ${(v.strata[k].w / v.votes * 100).toFixed(0)}%`);
      kids.push(econH('p', {class: 'note', text: 'Share of all the votes cast: ' + sh.join(' · ') + '.'}));
    }
    if (v.rights.length < 3) {
      const gone = [['primary culture', 0], ['accepted cultures', 1], ['other cultures', 2]].filter(([, i]) => !v.rights.includes(i) && v.cls[i].pop > 0);
      if (gone.length) kids.push(econH('p', {class: 'note', text: `Citizens’ rights admit ${w.citizens.toLowerCase()} only: ${elBig(gone.reduce((a, [, i]) => a + v.cls[i].pop, 0))} adults of ${gone.map(g => g[0]).join(' and ')} cannot vote whatever their class.`}));
    }
    kids.push(econH('p', {class: 'note', text: 'Adults only: a pop is four people, a man, a woman and two children, and the children never vote, so every count here is half of the pop’s people. An estimate: a save does not list its voters, so they are counted from the law and the people’s class and culture.'}));
  }
  return ctBox('Electorate and upper house', ...kids);
}

/* ---------------------------------------- the exported plate ---------------------------------------- */
/* What the plate's band says, or null when this save has nothing for the nation. */
function elPlateData(tag, date) {
  const e = elFor(tag, date);
  if (!e) return null;
  const v = elVoters(e), up = elSorted(e);
  if (!up.length && !v) return null;
  return {e, v, w: elWords(e, v), up};
}
const EL_PANEL_H = 112;
function elPanel(g, o) {
  const {x, y, w, k, data} = o;
  if (!g) return EL_PANEL_H;
  const {e, v, w: t, up} = data;
  g.save(); g.textBaseline = 'middle'; g.textAlign = 'left';
  const split = x + w * .575;
  const head = (txt, px, py) => { g.font = atlFace('700 {}px ' + ATL_SERIF, 11.5 * k); g.fillStyle = ATL_INK; let cx = px; for (const ch of txt) { g.fillText(ch, cx, py); cx += g.measureText(ch).width + 1.6 * k; } };
  const small = (txt, px, py, size, style, maxW) => {
    g.font = atlFace((style || '500') + ' {}px ' + ATL_SERIF, size * k); g.fillStyle = ATL_INK;
    if (maxW) { let s = txt; while (s.length > 4 && g.measureText(s).width > maxW) s = s.slice(0, -2); if (s !== txt) s = s.replace(/\s*$/, '') + '…'; txt = s; }
    g.fillText(txt, px, py);
  };
  // left: the upper house
  const lw = split - x - 26 * k;
  head('THE UPPER HOUSE', x + 6 * k, y + 12 * k);
  const sub = [t.system, t.election ? 'last election ' + t.election : null, t.composition && t.composition !== 'Seats by population' ? t.composition.toLowerCase() : null].filter(Boolean).join('  ·  ');
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 11 * k); g.fillStyle = atlTone('rgba(52,38,26,.92)', .92); g.fillText(sub, x + 6 * k, y + 29 * k, lw);
  if (up.length) {
    const bx = x + 6 * k, by = y + 40 * k, bh = 17 * k;
    let px = bx;
    for (const [id, s] of up) { const sw = lw * s; g.fillStyle = elCss(elIdeoColour(id)); g.fillRect(px, by, sw, bh); px += sw; }
    px = bx;
    g.strokeStyle = ATL_INK; g.lineWidth = .6 * k;
    for (const [, s] of up) { px += lw * s; if (px < bx + lw - 1) { g.beginPath(); g.moveTo(px, by); g.lineTo(px, by + bh); g.stroke(); } }
    g.lineWidth = .9 * k; g.strokeRect(bx, by, lw, bh);
    // the legend, in rows
    let lx = bx, ly = by + bh + 14 * k;
    g.font = atlFace('500 {}px ' + ATL_SERIF, 10.5 * k);
    for (const [id, s] of up) {
      const txt = `${elIdeoName(id)} ${(s * 100).toFixed(s < .1 ? 1 : 0)}%`, need = 15 * k + g.measureText(txt).width + 14 * k;
      if (lx + need > bx + lw && lx > bx) { lx = bx; ly += 15 * k; }
      g.fillStyle = elCss(elIdeoColour(id)); g.fillRect(lx, ly - 5 * k, 10 * k, 10 * k);
      g.strokeStyle = ATL_INK; g.lineWidth = .6 * k; g.strokeRect(lx, ly - 5 * k, 10 * k, 10 * k);
      g.fillStyle = ATL_INK; g.fillText(txt, lx + 14 * k, ly + .5 * k);
      lx += need;
    }
  } else small('No upper house in this save.', x + 6 * k, y + 48 * k, 11, 'italic 500');
  // the rule between the two halves
  g.strokeStyle = atlTone('rgba(52,38,26,.55)', .55); g.lineWidth = .7 * k; g.beginPath(); g.moveTo(split - 13 * k, y + 4 * k); g.lineTo(split - 13 * k, y + (EL_PANEL_H - 12) * k); g.stroke();
  // right: who may vote
  const rx = split, rw = x + w - split - 6 * k;
  head('WHO MAY VOTE', rx, y + 12 * k);
  small(t.franchise || '—', rx, y + 30 * k, 14, '700', rw);
  let ry = y + 48 * k;
  const wrap = (txt, size, style, lines) => {
    g.font = atlFace((style || '500') + ' {}px ' + ATL_SERIF, size * k); g.fillStyle = ATL_INK;
    const words = String(txt).split(' '); let line = '', n = 0;
    for (const wd of words) {
      const tryLine = line ? line + ' ' + wd : wd;
      if (g.measureText(tryLine).width > rw && line) { g.fillText(line, rx, ry); ry += (size + 3.5) * k; line = wd; if (++n >= lines) return; } else line = tryLine;
    }
    if (line) { g.fillText(line, rx, ry); ry += (size + 3.5) * k; }
  };
  if (t.rule) wrap(t.rule, 11, '500', 2);
  if (v && v.may > 0) {
    ry += 2 * k;
    wrap(`About ${elBig(v.may)} may vote, ${t.share.toFixed(1)}% of the adults.`, 11.5, '700', 2);
    if (t.citizens && v.rights.length < 3) wrap('Citizens: ' + t.citizens.toLowerCase() + '.', 10.5, 'italic 500', 1);
  } else if (v) wrap('No elections are held.', 11.5, '700', 1);
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 9.5 * k); g.fillStyle = atlTone('rgba(70,52,36,.8)', .8);
  g.fillText('adults only, estimated from the law; the save lists none', rx, y + (EL_PANEL_H - 8) * k, rw);
  g.restore();
  return EL_PANEL_H;
}
