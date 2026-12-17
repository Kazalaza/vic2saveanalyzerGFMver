/* ---- Chronicle: the three views, and the written history ---- */
function chInit() {
  const bar = mkId('chbar');
  bar.append(s5Segs(CH_VIEWS, ch.view, v => { ch.view = v; chDraw(); }, 'Chronicle views'));
  mkId('chbody').append(s5Note('Reading the campaign…'));
}
let chShown = false;
function chShow() { if (chShown) return; chShown = true; setTimeout(chDraw, 20); }
function chDraw() {
  const body = mkId('chbody'); body.replaceChildren();
  mkId('chwho').textContent = (CH_VIEWS.find(v => v[0] === ch.view) || [])[1] + ' · ' + DATA.dates[0] + ' – ' + DATA.lastDate;
  let B;
  try { B = chBuild(); } catch (e) { body.append(s5Note('The chronicle could not be built from this report: ' + e.message)); throw e; }
  if (B.N < 2) { body.append(s5Note('A chronicle needs at least two saves.')); return; }
  ({overview: chOverview, timeline: chTimeline, history: chHistory})[ch.view](body, B);
}
const chCap = s => s ? s[0].toUpperCase() + s.slice(1) : s;
const chLow = s => s.replace(/^The /, 'the ');
const CH_HOLD = [['gdp', 'the largest economy'], ['pop', 'the most people'], ['ipower', 'the strongest industry'], ['army', 'the largest army']];
/* "the Qing Empire had the largest economy and the most people; the United Kingdom had the strongest industry" */
function chHolders(B, i, specs) {
  const d = B.dates[i], by = new Map();
  specs.forEach(([k, w]) => { const t = B.top[k][i][0]; if (t) by.set(t, (by.get(t) || []).concat(w)); });
  return [...by.entries()].map(([t, ws]) => `${chN(t, d)} had ${s5Join(ws)}`).join('; ');
}
/* who held something at the start, at the end, or all along */
function chHeld(B, k, phrase) {
  const a = B.top[k][0][0], z = B.top[k][B.last][0], d0 = B.dates[0], d1 = B.dates[B.last];
  if (!a || !z) return '';
  if (B.top[k].every(x => x[0] && chN(x[0], d1) === chN(z, d1))) return `${chCap(chN(z, d1))} held ${phrase} throughout.`;
  if (chN(a, d0) === chN(z, d1)) return `${chCap(chN(z, d1))} held ${phrase} at the start and at the end of the record.`;
  return `${chCap(chN(a, d0))} had ${phrase} in ${s5Year(d0)}; by ${s5Year(d1)} it was ${chN(z, d1)}.`;
}
const chEvBtn = (e, B, hideYear) => {
  const t = e.tags[0], b = econH('button', {type: 'button', class: 'ch-ev', title: 'Open ' + (t ? nameOf(t, e.d) : 'the world map') + ' at ' + e.d});
  b.append(econH('span', {class: 'ch-year', text: hideYear ? '' : s5Year(e.d)}), econH('span', {class: 'ch-text'}, econH('span', {text: e.text + '.'}), econH('span', {class: 'ch-meta', text: ' ' + chMonth(e.d) + ' · ' + (CH_CATS.find(c => c[0] === e.cat) || [0, ''])[1] + (e.player ? ' · your nation' : '')})));
  if (e.player) b.classList.add('ch-player');
  b.onclick = () => { if (t) openCountry(t, e.d); };
  return b;
};
function chOverview(body, B) {
  const {dates, last, R, ev, gp} = B;
  const heads = chHeadlines(B, 16), nWars = B.warsIn.length, born = ev.filter(e => e.kind === 'born').length, gone = ev.filter(e => e.kind === 'gone' || e.kind === 'merge').length;
  body.append(s5Tiles([
    ['Span', s5Year(dates[0]) + ' – ' + s5Year(dates[last]), B.N + ' saves'],
    ['Events found', s5Int(ev.length), heads.length + ' headlines below'],
    ['Wars', s5Int(nWars), s5Big(B.warsIn.reduce((s, x) => s + x.loss, 0)) + ' recorded losses'],
    ['Great Powers', gp[0].length + ' → ' + gp[last].length, s5Int(ev.filter(e => e.kind === 'gpin').length) + ' joined · ' + s5Int(ev.filter(e => e.kind === 'gpout').length) + ' fell out'],
    ['Nations', R[0].rows.length + ' → ' + R[last].rows.length, born + ' new · ' + gone + ' gone']]));
  body.append(econH('h3', {class: 's5-h3', text: 'Campaign overview'}));
  body.append(s5Note('Generated from the saves: the moments where a ranking changed hands, a Great Power rose or fell, a state appeared or vanished, or a war left its mark. Click one to open the nation it is about.'));
  const list = econH('div', {class: 'ch-list'});
  list.append(econH('div', {class: 'ch-ev ch-frame'}, econH('span', {class: 'ch-year', text: s5Year(dates[0])}), econH('span', {class: 'ch-text', text: chOpening(B, 0).replace(/^\d+: /, '')})));
  heads.forEach(e => list.append(chEvBtn(e, B)));
  list.append(econH('div', {class: 'ch-ev ch-frame'}, econH('span', {class: 'ch-year', text: s5Year(dates[last])}), econH('span', {class: 'ch-text', text: chOpening(B, last).replace(/^\d+: /, '')})));
  body.append(list);
  // then and now
  body.append(econH('h3', {class: 's5-h3', text: 'Then and now'}));
  const grid = econH('div', {class: 'ch-then'});
  [['gdp', 'Largest economies', v => econMoney(v)], ['pop', 'Most people', v => s5Big(v)], ['ipower', 'Industrial power', v => v.toFixed(1) + '%'], ['army', 'Largest armies', v => s5Int(v) + ' brigades']].forEach(([k, title, fmt]) => {
    const m = CH_METRICS.find(x => x.k === k), tb = econH('table', {class: 'ch-table'});
    tb.append(econH('caption', {text: title}), econH('thead', null, econH('tr', null, econH('th', {text: '#'}), econH('th', {text: s5Year(dates[0])}), econH('th', {text: s5Year(dates[last])}))));
    const tbody = econH('tbody');
    for (let r = 0; r < 6; r++) {
      const cell = i => { const t = B.top[k][i][r]; if (!t) return econH('td', {text: '—'}); const row = R[i].byTag.get(t), td = econH('td'); const b = s5Nation(t, dates[i]); td.append(b, econH('span', {class: 'ct-dim', text: ' ' + fmt(m.pick(row))})); return td; };
      tbody.append(econH('tr', null, econH('td', {class: 'ct-dim', text: String(r + 1)}), cell(0), cell(last)));
    }
    tb.append(tbody); grid.append(tb);
  });
  body.append(grid);
  // shares over time
  body.append(econH('h3', {class: 's5-h3', text: 'Who rose and who fell'}));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Share of the world’s'}),
    s5Select([['gdp', 'estimated GDP'], ['pop', 'people'], ['ipower', 'industrial power'], ['fl', 'factory levels'], ['brig', 'brigades']], ch.metric, v => { ch.metric = v; chDraw(); }, 'Figure')));
  const key = ch.metric, val = r => key === 'ipower' ? r.ipower : r[key] || 0;
  const tot = i => key === 'ipower' ? 100 : R[i].rows.reduce((s, r) => s + (r[key] || 0), 0);
  const cand = new Set(); [0, Math.floor(last / 2), last].forEach(i => [...R[i].rows].sort((a, b) => val(b) - val(a)).slice(0, key === 'ipower' ? 4 : 3).forEach(r => cand.add(r.tag)));
  const tags = [...cand].slice(0, 8);
  const series = tags.map(t => ({name: nameOf(t, dates[last]) === t ? nameOf(t, dates[0]) : nameOf(t, dates[last]), colour: colourFor(t),
    pts: dates.map((d, i) => { const r = R[i].byTag.get(t); return r ? {x: s5Yr(d), y: tot(i) > 0 ? val(r) / tot(i) * 100 : 0, d} : null; }).filter(Boolean)}));
  body.append(s5Lines(series.filter(s => s.pts.length > 1), {min: 0, fmt: v => v.toFixed(0) + '%', label: 'Share of the world over the campaign'}));
}
function chTimeline(body, B) {
  const chips = econH('div', {class: 'controls ledger-toolbar'});
  CH_CATS.forEach(([k, l]) => { const b = econH('button', {type: 'button', class: 'geo-key', 'aria-pressed': ch.cats.has(k), text: l}); b.onclick = () => { if (ch.cats.has(k)) ch.cats.delete(k); else ch.cats.add(k); chDraw(); }; chips.append(b); });
  const cb = econH('label', {class: 'ch-check'}, econH('input', {type: 'checkbox'}), ' major events only');
  cb.firstChild.checked = ch.major; cb.firstChild.onchange = () => { ch.major = cb.firstChild.checked; chDraw(); };
  chips.append(cb, s5Find(v => { ch.find = v; drawList(); }, 'search the events', ch.find));
  body.append(chips);
  const host = econH('div', {class: 'ch-list'}); body.append(host);
  function drawList() {
    host.replaceChildren();
    const f = ch.find, list = B.ev.filter(e => ch.cats.has(e.cat) && (!ch.major || e.score >= B.majorCut || e.player) && (!f || e.text.toLowerCase().includes(f)));
    let yr = null;
    list.forEach(e => { const y = s5Year(e.d); host.append(chEvBtn(e, B, y === yr)); yr = y; });
    if (!list.length) host.append(s5Note('No events match.'));
    host.prepend(s5Note(list.length + ' of ' + B.ev.length + ' events.'));
  }
  drawList();
}

/* ---------------- the written history ---------------- */
const chPct = (a, b) => a > 0 ? (b / a - 1) * 100 : null;
function chEras(B) {
  const y0 = Math.floor(s5Yr(B.dates[0])), y1 = Math.floor(s5Yr(B.dates[B.last])), span = y1 - y0;
  const step = span >= 24 ? 10 : span >= 10 ? 5 : span + 1, out = [];
  let start = step === 10 ? y0 : y0;
  for (let s = step === 10 ? Math.floor(y0 / 10) * 10 : y0; s <= y1; s += step) {
    const a = Math.max(s, y0), b = Math.min(s + step - 1, y1);
    const ia = B.dates.findIndex(d => s5Yr(d) >= a), ibAll = B.dates.map((d, i) => s5Yr(d) < b + 1 ? i : -1).filter(i => i >= 0), ib = ibAll.length ? ibAll[ibAll.length - 1] : -1;
    if (ia >= 0 && ib >= ia) out.push({a, b, ia, ib, label: a === b ? String(a) : (step === 10 && a % 10 === 0 && b - a >= 9 ? 'The ' + a + 's' : a + '–' + b)});
  }
  return out;
}
function chArticle(B) {
  const {dates, N, last, R, ev, gp, warsIn: wars} = B, d0 = dates[0], d1 = dates[last], y0 = s5Year(d0), y1 = s5Year(d1);
  const top = (k, i, n) => B.top[k][i].slice(0, n), nm = (t, i, cap) => t ? chN(t, dates[i], cap) : 'no one';
  const lst = (tags, i) => chNames(tags, dates[i]);
  const blocks = [], P = t => blocks.push({t: 'p', text: t}), H2 = t => blocks.push({t: 'h2', text: t}), H3 = t => blocks.push({t: 'h3', text: t});
  const UL = items => items.length && blocks.push({t: 'ul', items}), TB = (cols, rows) => rows.length && blocks.push({t: 'table', cols, rows});
  const pl = B.players.size ? [...B.players][0] : null;
  const w0 = R[0].world, w1 = R[last].world;
  const nWars = wars.length, lossAll = wars.reduce((s, x) => s + x.loss, 0);
  const born = ev.filter(e => e.kind === 'born'), gone = ev.filter(e => e.kind === 'gone' || e.kind === 'merge');
  /* infobox */
  const info = [
    ['Period', chWhen(d0) + ' – ' + chWhen(d1)], ['Snapshots', String(N)],
    ['Nations holding land', R[0].rows.length + ' → ' + R[last].rows.length],
    ['Great Powers at the end', lst(gp[last], last)],
    ['Largest economy', nm(top('gdp', 0, 1)[0], 0, 1) + ' → ' + nm(top('gdp', last, 1)[0], last, 1)],
    ['Most populous', nm(top('pop', 0, 1)[0], 0, 1) + ' → ' + nm(top('pop', last, 1)[0], last, 1)],
    ['Leading industrial power', nm(top('ipower', 0, 1)[0], 0, 1) + ' → ' + nm(top('ipower', last, 1)[0], last, 1)],
    ['World population', s5Big(w0.pop) + ' → ' + s5Big(w1.pop)], ['Wars', nWars + ' (' + s5Big(lossAll) + ' recorded losses)']];
  if (pl) info.push(['Player nation', nameOf(pl, R[last].byTag.has(pl) ? d1 : d0)]);
  /* lead */
  P(`This is a history of an alternate world, written by the save analyser from ${N} saved games between ${chWhen(d0)} and ${chWhen(d1)}. Every date, ranking and figure comes from the saves; nothing in it is typed by hand, so it records what the campaign shows and only what it shows.`);
  const g0 = gp[0], g1 = gp[last];
  P(`In ${y0} the Great Powers were ${lst(g0, 0)}, led by ${nm(g0[0], 0)}. ${chCap(chHolders(B, 0, CH_HOLD))}.`);
  P(`By ${y1} they were ${lst(g1, last)}, led by ${nm(g1[0], last)}. ${chCap(chHolders(B, last, CH_HOLD))}.`);
  P(`In between the world changed shape: ${nWars} wars were fought, ${born.length} states of note came into being, ${gone.length} disappeared or were absorbed, and the world’s population went from ${s5Big(w0.pop)} to ${s5Big(w1.pop)}.`);
  /* eras */
  const eras = chEras(B);
  H2('Chronology');
  eras.forEach(E => {
    H3(E.label);
    const inEra = ev.filter(e => e.i >= E.ia && e.i <= E.ib), gpA = gp[E.ia], gpB = gp[E.ib];
    const namesA = new Set(gpA.map(t => nameOf(t, dates[E.ia]))), namesB = new Set(gpB.map(t => nameOf(t, dates[E.ib])));
    const same = gpA.length === gpB.length && gpB.every(t => namesA.has(nameOf(t, dates[E.ib])));
    const lines = [];
    if (E.ia === 0) lines.push(`The record opens with ${lst(gpA, E.ia)} as the Great Powers.`);
    else if (same) lines.push(`The Great Powers were unchanged.`);
    const e0 = top('gdp', E.ib, 1)[0], p0 = top('gdp', E.ia, 1)[0];
    if (e0 && p0 && chN(e0, dates[E.ib]) !== chN(p0, dates[E.ia])) lines.push(`The largest economy passed from ${nm(p0, E.ia)} to ${nm(e0, E.ib)}.`);
    if (lines.length) P(lines.join(' '));
    const pickEv = inEra.filter(e => e.kind !== 'warend' && e.score >= 50).sort((a, b) => b.score - a.score).slice(0, 9).sort((a, b) => a.i - b.i || b.score - a.score);
    if (pickEv.length) {
      let lastYear = null, para = [];
      const flush = () => { if (para.length) { P(para.join(' ')); para = []; } };
      pickEv.forEach((e, k) => {
        const y = s5Year(e.d), pre = y !== lastYear ? `In ${chWhen(e.d)},` : (k % 2 ? `In ${chMonth(e.d)},` : `That ${['winter', 'winter', 'spring', 'spring', 'spring', 'summer', 'summer', 'summer', 'autumn', 'autumn', 'autumn', 'winter'][(+e.d.split('.')[1] || 1) - 1]},`);
        para.push(`${pre} ${chLow(e.past)}.`); lastYear = y;
        if (para.length === 3) { flush(); lastYear = null; }
      });
      flush();
    }
    const wIn = wars.filter(x => x.i >= E.ia && x.i <= E.ib && x.loss > 0).sort((a, b) => b.loss - a.loss);
    const nW = wars.filter(x => !x.pre && x.i >= E.ia && x.i <= E.ib).length;
    if (nW) P(`${nW === 1 ? 'One war' : s5Int(nW) + ' wars'} broke out in these years` + (wIn.length ? `; the bloodiest was ${chLow(wIn[0].w.name)}, which cost ${s5Int(wIn[0].loss)} recorded casualties.` : '.'));
  });
  /* great powers */
  H2('The Great Powers');
  const gpEv = ev.filter(e => e.cat === 'gp');
  P(`The ranking of Great Powers began as ${lst(gp[0], 0)} and ended as ${lst(gp[last], last)}.` + (gpEv.length ? ` It changed ${gpEv.length} times in between:` : ' It did not change.'));
  UL(gpEv.map(e => `${chWhen(e.d)}: ${e.past}`));
  const tenure = new Map(); gp.forEach(g => g.forEach(t => tenure.set(t, (tenure.get(t) || 0) + 1)));
  const always = [...tenure.entries()].filter(x => x[1] === N).map(x => x[0]);
  if (always.length) P(`${chCap(chNames(always, d1))} ${always.length > 1 ? 'were' : 'was'} among the Great Powers in every save.`);
  /* wars */
  H2('Wars');
  const allWars = wars.map(x => x.w), battles = allWars.reduce((s, w) => s + (typeof w.battles === 'number' ? w.battles : (w.battles || []).length), 0);
  P(`The saves record ${allWars.length} wars and ${s5Int(battles)} battles, with ${s5Big(lossAll)} casualties on the recorded battlefields (the game’s own figures, not scaled).`);
  const big = wars.filter(x => x.loss > 0).sort((a, b) => b.loss - a.loss).slice(0, 10);
  TB(['War', 'Years', 'Sides', 'Recorded casualties', 'Result'], big.map(x => {
    const w = x.w, la = x.la || chLeaders(w.attacker_parties, x.A), ld = x.ld || chLeaders(w.defender_parties, x.D);
    const winner = x.res.side === 'attackers' ? la : x.res.side === 'defenders' ? ld : null;
    return [w.name, s5Year(w.start) + (w.end ? (s5Year(w.end) !== s5Year(w.start) ? '–' + s5Year(w.end) : '') : '–'), chCap(`${chNames(la, w.start)}${x.A.length > la.length ? ' +' + (x.A.length - la.length) : ''} v ${chNames(ld, w.start)}${x.D.length > ld.length ? ' +' + (x.D.length - ld.length) : ''}`),
      s5Int(x.loss), winner ? chCap(chNames(winner, w.end || d1)) + ' took its war goals' : w.end ? 'Outcome not recorded' : 'Still under way'];
  }));
  const most = new Map(); allWars.forEach(w => (w.attackers || []).concat(w.defenders || []).forEach(t => most.set(t, (most.get(t) || 0) + 1)));
  const busiest = [...most.entries()].sort((a, b) => b[1] - a[1]).slice(0, 3);
  if (busiest.length) P(`${chCap(chNames(busiest.map(x => x[0]), last))} fought in the most wars (${busiest.map(x => x[1]).join(', ')} respectively).`);
  /* economy */
  H2('Economy and industry');
  const gpp0 = w0.gdp / w0.pop, gpp1 = w1.gdp / w1.pop;
  P(`On the report’s dollar estimate, world output grew from ${econMoney(w0.gdp)} to ${econMoney(w1.gdp)} (${s5Signed(chPct(w0.gdp, w1.gdp), 0)}%), from ${econMoneyPc(gpp0)} to ${econMoneyPc(gpp1)} a head. Factory levels in the world went from ${s5Int(w0.fl)} to ${s5Int(w1.fl)}.`);
  const ip = top('ipower', last, 3);
  if (ip.length) P(`At the end, ${lst(ip, last)} held ${s5Join(ip.map(t => R[last].byTag.get(t).ipower.toFixed(0) + '%'))} of the world’s industrial power, measured as the average of their shares of its factory levels, factory output, industrial workers and railroads. ` + chHeld(B, 'ipower', 'the largest share'));
  const rev = s5Revolution(d1, 0);
  if (rev && rev.list.length) {
    const fl = [...rev.list].sort((a, b) => b.dFl - a.dFl).slice(0, 4), ix = rev.list.slice(0, 4);
    P(`Across the whole campaign the nations that added the most factory levels were ${lst(fl.map(x => x.tag), last)} (${fl.map(x => '+' + s5Int(x.dFl)).join(', ')}). By the industrialisation index, which also weighs the industrial workforce, literacy and railroads, ${lst(ix.map(x => x.tag), last)} industrialised hardest.`);
  }
  TB(['', 'Largest economies in ' + y0, 'Largest economies in ' + y1], [0, 1, 2, 3, 4].map(r => [String(r + 1),
    B.top.gdp[0][r] ? nm(B.top.gdp[0][r], 0, 1) + ' (' + econMoney(R[0].byTag.get(B.top.gdp[0][r]).gdp) + ')' : '—', B.top.gdp[last][r] ? nm(B.top.gdp[last][r], last, 1) + ' (' + econMoney(R[last].byTag.get(B.top.gdp[last][r]).gdp) + ')' : '—']));
  /* people */
  H2('People');
  const grow = R[last].rows.filter(r => { const b = R[0].byTag.get(r.tag); return b && b.pop >= 2e6 && Math.abs(r.provinces - b.provinces) <= b.provinces * .25; })
    .map(r => ({t: r.tag, g: chPct(R[0].byTag.get(r.tag).pop, r.pop)})).sort((a, b) => b.g - a.g);
  P(`The world’s population rose from ${s5Big(w0.pop)} to ${s5Big(w1.pop)} (${s5Signed(chPct(w0.pop, w1.pop), 0)}%). ${chHeld(B, 'pop', 'the largest population')}`
    + (grow.length > 2 ? ` Among nations of two million or more whose borders hardly moved, ${lst(grow.slice(0, 3).map(x => x.t), last)} grew fastest (${grow.slice(0, 3).map(x => s5Signed(x.g, 0) + '%').join(', ')}) and ${lst(grow.slice(-2).map(x => x.t), last)} slowest (${grow.slice(-2).map(x => s5Signed(x.g, 0) + '%').join(', ')}).` : ''));
  const hard = ev.filter(e => e.kind === 'famine' || e.kind === 'loss');
  if (hard.length) { P('Hunger and sudden losses of population stand out:'); UL(hard.sort((a, b) => b.score - a.score).slice(0, 10).sort((a, b) => a.i - b.i).map(e => `${chWhen(e.d)}: ${e.past}`)); }
  /* nations and politics */
  H2('Nations and politics');
  if (born.length) { P('New states of note:'); UL([...born].sort((a, b) => b.score - a.score).slice(0, 12).sort((a, b) => a.i - b.i).map(e => `${chWhen(e.d)}: ${e.past}`)); }
  if (gone.length) { P('States that were absorbed or broken up:'); UL(gone.sort((a, b) => b.score - a.score).slice(0, 12).sort((a, b) => a.i - b.i).map(e => `${chWhen(e.d)}: ${e.past}`)); }
  const gov = ev.filter(e => e.kind === 'gov').sort((a, b) => b.score - a.score).slice(0, 10).sort((a, b) => a.i - b.i);
  if (gov.length) { P('Changes of government in the larger states:'); UL(gov.map(e => `${chWhen(e.d)}: ${e.past}`)); }
  /* military and technology */
  H2('Armed forces and technology');
  P(`${chHeld(B, 'army', 'the largest army')} ${chHeld(B, 'navy', 'the largest navy')}`);
  const tl = chHeld(B, 'techs', 'the lead in technology');
  if (tl) P(`${tl} At the end the leader had ${R[last].byTag.get(top('techs', last, 1)[0]).techs} techs.`);
  /* the player */
  if (pl) {
    H2('The player’s nation');
    const a = R[0].byTag.get(pl), b = R[last].byTag.get(pl);
    if (a && b) {
      const rk = (key, i) => { const row = R[i].byTag.get(pl); if (!row) return null; const all = R[i].rows.filter(r => r.pop >= S5_MIN_POP); return [all.filter(r => (r[key] || 0) > (row[key] || 0)).length + 1, all.length]; };
      const mv = (key, what) => { const x = rk(key, 0), y = rk(key, last); return x && y ? `${what} went from ${s5Ord(x[0])} of ${x[1]} nations to ${s5Ord(y[0])} of ${y[1]}` : ''; };
      P(`${nm(pl, last, 1)} began the record with ${s5Big(a.pop)} people and ended with ${s5Big(b.pop)}. ${chCap(mv('gdp', 'its rank by estimated GDP') || 'its GDP rank is not available')}; ${mv('ipower', 'its rank by industrial power') || 'its industrial rank is not available'}. It ${gp[last].includes(pl) ? 'finished as a Great Power' : 'did not finish as a Great Power'}.`);
    } else if (a && !b) P(`${nm(pl, 0, 1)} was on the map in ${y0} but had gone by ${y1}.`);
    else if (!a && b) P(`${nm(pl, last, 1)} came into being during the campaign and had ${s5Big(b.pop)} people by ${y1}.`);
    const mine = ev.filter(e => e.player && e.kind !== 'warend').sort((a, b) => b.score - a.score).slice(0, 10).sort((a, b) => a.i - b.i);
    if (mine.length) { P('Events that involved it:'); UL(mine.map(e => `${chWhen(e.d)}: ${e.past}`)); }
  }
  H2(`The world in ${y1}`);
  UL(gp[last].map((t, k) => `${s5Ord(k + 1)} Great Power: ${nm(t, last, 1)} (${s5Big(R[last].byTag.get(t).pop)} people, ${econMoney(R[last].byTag.get(t).gdp)} estimated GDP)`));
  return {title: 'History of the world, ' + y0 + '–' + y1, info, blocks};
}
function chRenderArticle(art) {
  const wrap = econH('article', {class: 'ch-article'}), side = econH('table', {class: 'ch-info'}), main = econH('div', {class: 'ch-main'});
  side.append(econH('caption', {text: art.title}), ...art.info.map(([k, v]) => econH('tr', null, econH('th', {text: k}), econH('td', {text: v}))));
  main.append(econH('h2', {class: 'ch-title', text: art.title}), econH('p', {class: 'ch-sub', text: 'From the saved games of this campaign'}));
  art.blocks.forEach(b => {
    if (b.t === 'p') main.append(econH('p', {text: b.text}));
    else if (b.t === 'h2') main.append(econH('h3', {class: 'ch-h2', text: b.text}));
    else if (b.t === 'h3') main.append(econH('h4', {class: 'ch-h3', text: b.text}));
    else if (b.t === 'ul') main.append(econH('ul', null, ...b.items.map(x => econH('li', {text: x}))));
    else if (b.t === 'table') { const t = econH('table', {class: 'ch-table ch-wide'}); t.append(econH('thead', null, econH('tr', null, ...b.cols.map(c => econH('th', {text: c})))), econH('tbody', null, ...b.rows.map(r => econH('tr', null, ...r.map(c => econH('td', {text: c})))))); main.append(t); }
  });
  wrap.append(side, main);
  return wrap;
}
function chMarkdown(art) {
  const out = ['# ' + art.title, ''];
  out.push('| | |', '|---|---|', ...art.info.map(([k, v]) => `| **${k}** | ${v} |`), '');
  art.blocks.forEach(b => {
    if (b.t === 'p') out.push(b.text, '');
    else if (b.t === 'h2') out.push('## ' + b.text, '');
    else if (b.t === 'h3') out.push('### ' + b.text, '');
    else if (b.t === 'ul') out.push(...b.items.map(x => '- ' + x), '');
    else if (b.t === 'table') out.push('| ' + b.cols.join(' | ') + ' |', '|' + b.cols.map(() => '---').join('|') + '|', ...b.rows.map(r => '| ' + r.join(' | ') + ' |'), '');
  });
  return out.join('\n');
}
function chHistory(body, B) {
  const art = chArticle(B), md = chMarkdown(art);
  const copy = econH('button', {type: 'button', text: 'Copy as text'}), dl = econH('button', {type: 'button', text: 'Download (.md)'}), pr = econH('button', {type: 'button', text: 'Print'});
  copy.onclick = async () => { try { await navigator.clipboard.writeText(md); copy.textContent = 'Copied'; } catch (e) { const t = econH('textarea'); t.value = md; document.body.append(t); t.select(); try { document.execCommand('copy'); copy.textContent = 'Copied'; } catch (e2) { copy.textContent = 'Could not copy'; } t.remove(); } setTimeout(() => { copy.textContent = 'Copy as text'; }, 1800); };
  dl.onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([md], {type: 'text/markdown'})); a.download = 'history-of-the-world.md'; document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); };
  pr.onclick = () => window.print();
  body.append(econH('div', {class: 'controls ledger-toolbar'}, copy, dl, pr));
  body.append(chRenderArticle(art));
}
