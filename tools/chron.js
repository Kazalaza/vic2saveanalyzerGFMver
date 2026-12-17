/* =============== CHRONICLE: the campaign read back from its saves =============== */
const ch = {view: 'overview', cats: new Set(['gp', 'rank', 'war', 'nation', 'society']), major: true, find: '', metric: 'gdp', built: null};
const CH_VIEWS = [['overview', 'Overview', 'The turning points of the campaign'], ['timeline', 'Timeline', 'Every event the analyser found'], ['history', 'History', 'A written history of this world']];
const CH_CATS = [['gp', 'Great Powers'], ['rank', 'Rankings'], ['war', 'Wars'], ['nation', 'Nations and politics'], ['society', 'Society and economy']];
const CH_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const chMonth = d => CH_MONTHS[(+String(d).split('.')[1] || 1) - 1];
const chWhen = d => chMonth(d) + ' ' + s5Year(d);
/* a nation's name inside a sentence ("the French Republic") or at its start ("The French Republic") */
const chSave = d => { let b = DATA.dates[0]; for (const x of DATA.dates) { if (mkDK(x) <= mkDK(d)) b = x; else break; } return b; };
const chN = (t, d, cap) => { const n = nameOf(t, chSave(d)); return /^The /.test(n) ? (cap ? n : 'the ' + n.slice(4)) : n; };
const chNames = (tags, d, and) => s5Join(tags.map(t => chN(t, d)), and || 'and');

/* the figures a ranking can be made of; each says how to word a lead change, a place in the top three, and an overtake */
const CH_METRICS = [
  {k: 'gdp', pick: r => r.gdp, lead: 'the world’s largest economy', rank: ['', 'the second-largest economy', 'the third-largest economy'], over: 'in economic size', w: 1, cat: 'rank'},
  {k: 'pop', pick: r => r.pop, min: 1e6, lead: 'the world’s most populous nation', rank: ['', 'the second most populous nation', 'the third most populous nation'], over: 'in population', w: 1, cat: 'rank'},
  {k: 'ipower', pick: r => r.ipower, lead: 'the world’s leading industrial power', rank: ['', 'the second industrial power', 'the third industrial power'], over: 'in industrial power', w: 1, cat: 'rank'},
  {k: 'army', pick: r => r.brig, lead: 'the world’s largest army', rank: ['', 'the second-largest army', 'the third-largest army'], over: 'in army size', w: .75, cat: 'rank'},
  {k: 'navy', pick: r => r.ships, lead: 'the world’s largest navy', rank: ['', 'the second-largest navy', 'the third-largest navy'], over: 'in ships', w: .7, cat: 'rank'},
  {k: 'techs', pick: r => r.techs, lead: 'the world’s technological leader', rank: ['', 'the second most advanced nation in technology', 'the third most advanced nation in technology'], over: 'in technology', w: .6, cat: 'rank', min: 1e6},
  {k: 'land', pick: r => r.provinces, lead: 'the world’s largest state by territory', rank: ['', 'the second-largest state by territory', 'the third-largest state by territory'], over: 'in territory', w: .6, cat: 'rank'},
  {k: 'lit', pick: r => r.lit, min: 2e6, lead: 'the most literate of the large nations', rank: ['', 'the second most literate large nation', 'the third most literate large nation'], over: 'in literacy', w: .5, cat: 'rank'}];

function chResult(w) {
  const A = new Set(w.attackers || []), D = new Set(w.defenders || []);
  let ta = 0, td = 0;
  (w.goals || []).forEach(g => { if (g.took > 0 || g.met) { if (A.has(g.actor)) ta += Math.max(1, g.took); else if (D.has(g.actor)) td += Math.max(1, g.took); } });
  let ma = 0, md = 0;
  (w.transfers || []).forEach(t => { if (A.has(t[3])) ma++; else if (D.has(t[3])) md++; });
  const a = ta + ma * .01, d = td + md * .01;
  return {side: a > d ? 'attackers' : d > a ? 'defenders' : '', moved: (w.transfers || []).length, ta, td};
}
const chLoss = w => ((w.losses || w.side_losses || []).slice(0, 2)).reduce((s, v) => s + (v || 0), 0);
const chLeaders = (parties, fallback, d) => { const L = (parties || []).filter(p => p.leads).map(p => p.tag); return (L.length ? L : (fallback || []).slice(0, 1)); };

/* everything the chronicle needs, worked out once from the report */
function chBuild() {
  if (ch.built) return ch.built;
  const dates = DATA.dates, N = dates.length, last = N - 1, R = dates.map(d => s5Rows(d));
  const ev = [], players = new Set(PLAYER_TAGS);
  const add = (i, cat, kind, tags, text, past, score) => ev.push({i, d: dates[i], y: s5Yr(dates[i]), cat, kind, tags, text, past: past || text, score, player: tags.some(t => players.has(t))});
  /* --- rankings --- */
  const top = {}, place = {};
  CH_METRICS.forEach(m => {
    top[m.k] = []; place[m.k] = [];
    for (let i = 0; i < N; i++) {
      const rows = R[i].rows.filter(r => r.pop >= (m.min || S5_MIN_POP)).map(r => [r.tag, m.pick(r)]).filter(x => x[1] != null && x[1] > 0).sort((a, b) => b[1] - a[1]);
      top[m.k].push(rows.slice(0, 12).map(x => x[0]));
      const pl = new Map(); rows.slice(0, 12).forEach((x, k) => pl.set(x[0], k + 1)); place[m.k].push(pl);
    }
    const seen = new Map();
    const fresh = (key, i) => { const v = seen.get(key); if (v !== undefined && s5Yr(dates[i]) - v < 3) return false; seen.set(key, s5Yr(dates[i])); return true; };
    const lbl = (t, i) => nameOf(t, dates[i]);
    /* the leader, with spells shorter than two years folded into the leader they interrupt */
    const runs = [];
    top[m.k].forEach((a, i) => {
      const t = a[0]; if (!t) return; const L = runs[runs.length - 1];
      if (L && lbl(L.t, L.to) === lbl(t, i)) { L.to = i; L.t = t; } else runs.push({t, from: i, to: i});
    });
    for (let again = true; again;) {
      again = false;
      for (let r = 1; r < runs.length - 1; r++) {
        const dur = s5Yr(dates[Math.min(last, runs[r].to + 1)]) - s5Yr(dates[runs[r].from]);
        if (dur < 2) {
          runs[r - 1].to = runs[r].to; runs.splice(r, 1);
          if (runs[r] && lbl(runs[r].t, runs[r].from) === lbl(runs[r - 1].t, runs[r - 1].to)) { runs[r - 1].to = runs[r].to; runs.splice(r, 1); }
          again = true; break;
        }
      }
    }
    const leadAt = new Map(); runs.forEach((run, r) => { if (r) leadAt.set(run.from, {now: run.t, was: runs[r - 1].t}); });
    for (let i = 1; i < N; i++) {
      const hold = (t, rk) => { if (i === last) return true; for (let j = i + 1; j < N && s5Yr(dates[j]) - s5Yr(dates[i]) <= 1.5; j++) if ((place[m.k][j].get(t) || 99) > rk) return false; return true; };
      const now = top[m.k][i][0], L = leadAt.get(i);
      if (L) {
        const live = R[i].byTag.has(L.was);
        add(i, 'rank', 'lead', [L.now, L.was], live ? `${chN(L.now, dates[i], 1)} overtakes ${chN(L.was, dates[i])} as ${m.lead}` : `${chN(L.now, dates[i], 1)} becomes ${m.lead}`,
          live ? `${chN(L.now, dates[i], 1)} overtook ${chN(L.was, dates[i])} as ${m.lead}` : `${chN(L.now, dates[i], 1)} became ${m.lead}`, 78 * m.w + (m.k === 'gdp' || m.k === 'pop' ? 12 : 0));
        continue;
      }
      for (const rk of [2, 3]) {
        const t = top[m.k][i][rk - 1], prevRank = t ? (place[m.k][i - 1].get(t) || 99) : 99;
        if (t && prevRank > rk && prevRank > 3 && hold(t, 3) && fresh(m.k + '|top|' + t, i)) {
          add(i, 'rank', 'top', [t], `${chN(t, dates[i], 1)} becomes ${m.rank[rk - 1]}`, `${chN(t, dates[i], 1)} became ${m.rank[rk - 1]}`, 50 * m.w + (rk === 2 ? 8 : 0));
        }
      }
      // overtaking a nation just above it among the top six
      for (let a = 1; a < 6; a++) {
        const A = top[m.k][i][a]; if (!A) continue;
        const pa = place[m.k][i - 1].get(A); if (!pa || pa > 6) continue;
        const B = top[m.k][i][a + 1]; if (!B) continue;
        const pb = place[m.k][i - 1].get(B);
        if (pb && pb < pa && pb <= 6 && A !== now && hold(A, a + 1) && pa > 3 && lbl(A, i) !== lbl(B, i) && fresh(m.k + '|over|' + A + B, i)) {
          add(i, 'rank', 'over', [A, B], `${chN(A, dates[i], 1)} surpasses ${chN(B, dates[i])} ${m.over}`, `${chN(A, dates[i], 1)} surpassed ${chN(B, dates[i])} ${m.over}`, 36 * m.w);
        }
      }
    }
  });
  /* --- Great Powers --- */
  const gp = dates.map(d => ctGP(d));
  const gnm = (t, i) => nameOf(t, dates[i]);
  for (let i = 1; i < N; i++) {
    const was = new Set(gp[i - 1]), now = new Set(gp[i]);
    const joined = gp[i].filter(t => !was.has(t)), left = gp[i - 1].filter(t => !now.has(t));
    const jn = new Set(joined.map(t => gnm(t, i))), ln = new Set(left.map(t => gnm(t, i - 1)));
    joined.forEach(t => { if (ln.has(gnm(t, i))) return; if (i === last || (gp[i + 1] || []).includes(t)) add(i, 'gp', 'gpin', [t], `${chN(t, dates[i], 1)} becomes a Great Power`, `${chN(t, dates[i], 1)} was recognised as a Great Power`, 88); });
    left.forEach(t => { if (jn.has(gnm(t, i - 1))) return; if (i === last || !(gp[i + 1] || []).includes(t)) add(i, 'gp', 'gpout', [t], `${chN(t, dates[i - 1], 1)} loses its Great Power status`, `${chN(t, dates[i - 1], 1)} lost its Great Power status`, R[i].byTag.has(t) ? 86 : 70); });
    if (gp[i][0] && gp[i - 1][0] && gp[i][0] !== gp[i - 1][0] && gnm(gp[i][0], i) !== gnm(gp[i - 1][0], i - 1) && (i === last || gp[i + 1][0] === gp[i][0]))
      add(i, 'gp', 'gplead', [gp[i][0], gp[i - 1][0]], `${chN(gp[i][0], dates[i], 1)} replaces ${chN(gp[i - 1][0], dates[i])} as the leading Great Power`, `${chN(gp[i][0], dates[i], 1)} replaced ${chN(gp[i - 1][0], dates[i])} as the leading Great Power`, 84);
  }
  /* --- nations that appear and disappear: who took the land --- */
  mapDecoded();
  const ownAt = d => (mapOwners[d] || {own: new Map()}).own;
  const first = new Map(), lastSeen = new Map();
  R.forEach((rw, i) => rw.rows.forEach(r => { if (!first.has(r.tag)) first.set(r.tag, i); lastSeen.set(r.tag, i); }));
  const moves = (i) => { // provinces that changed owner between save i-1 and i: 'from>to' -> count
    const a = ownAt(dates[i - 1]), b = ownAt(dates[i]), m = new Map();
    for (const [pid, o] of b) { const p = a.get(pid); if (p !== undefined && p !== o) { const k = MAP.tags[p] + '>' + MAP.tags[o]; m.set(k, (m.get(k) || 0) + 1); } }
    return m;
  };
  const moved = [null]; for (let i = 1; i < N; i++) moved.push(moves(i));
  const sizeOf = (t, i) => { const r = R[i].byTag.get(t); return r ? r.pop : 0; };
  const provOf = (t, i) => { const r = R[i].byTag.get(t); return r ? r.provinces : 0; };
  const succ = DATA.succession || {};
  const cont = new Map(), bornAt = new Set();   // cont: a tag that is the same state as one that vanished at the same save
  const listN = (tags, d) => { const sh = tags.slice(0, 4).map(t => chN(t, d)); if (tags.length > 4) sh.push((tags.length - 4) + ' other states'); return s5Join(sh); };
  for (const [t, i] of first) {
    if (i === 0) continue;
    const seenBig = Math.max(...R.slice(i).map(rw => (rw.byTag.get(t) || {pop: 0}).pop));
    if (seenBig < 1e6 && !gp.some(g => g.includes(t))) continue;
    const src = new Map(); (moved[i] || new Map()).forEach((n, k) => { const [f, to] = k.split('>'); if (to === t && f !== t) src.set(f, (src.get(f) || 0) + n); });
    const s = [...src.entries()].sort((a, b) => b[1] - a[1]), tot = s.reduce((x, y) => x + y[1], 0), sc = succ[t];
    let text, past;
    const from = sc && sc.from.length ? sc.from.map(x => x[0]) : s.filter(x => x[1] >= Math.max(1, tot * .25)).map(x => x[0]);
    let score = 55 + Math.min(30, Math.log10(Math.max(1, seenBig / 1e5)) * 14) + (gp.some(g => g.includes(t)) ? 12 : 0);
    const shareOf = sc && sc.from.length ? sc.from[0][1] : (tot ? (s[0] ? s[0][1] / tot : 0) : 0);
    if (from.length === 1 && shareOf >= .9 && provOf(from[0], i - 1) > 0 && provOf(t, i) / provOf(from[0], i - 1) >= .75 && provOf(t, i) / provOf(from[0], i - 1) <= 1.34) {
      cont.set(t, from[0]);
      if (nameOf(t, dates[i]) === nameOf(from[0], dates[i - 1])) continue;
      text = `${chN(from[0], dates[i - 1], 1)} is reorganised as ${chN(t, dates[i])}`; past = `${chN(from[0], dates[i - 1], 1)} was reorganised as ${chN(t, dates[i])}`; score -= 12;
    }
    else if (from.length >= 2) { text = `${chN(t, dates[i], 1)} is formed from ${listN(from, dates[i - 1])}`; past = `${chN(t, dates[i], 1)} was formed from ${listN(from, dates[i - 1])}`; }
    else if (from.length === 1) { text = `${chN(t, dates[i], 1)} emerges from ${chN(from[0], dates[i - 1])}`; past = `${chN(t, dates[i], 1)} emerged from ${chN(from[0], dates[i - 1])}`; }
    else { text = `${chN(t, dates[i], 1)} appears on the map`; past = `${chN(t, dates[i], 1)} appeared on the map`; }
    bornAt.add(t + '|' + i);
    add(i, 'nation', 'born', [t, ...from], text, past, score);
  }
  const gone = new Map();
  for (const [t, i] of lastSeen) {
    if (i === last) continue;
    const at = i + 1, prevPop = sizeOf(t, i), prevProv = provOf(t, i);
    if (prevPop < 600000 && prevProv < 6 && !gp.some(g => g.includes(t))) continue;
    const dest = new Map(); (moved[at] || new Map()).forEach((n, k) => { const [f, to] = k.split('>'); if (f === t && to !== t) dest.set(to, (dest.get(to) || 0) + n); });
    const s = [...dest.entries()].sort((a, b) => b[1] - a[1]), tot = s.reduce((x, y) => x + y[1], 0);
    if (s[0] && (cont.get(s[0][0]) === t || nameOf(s[0][0], dates[at]) === nameOf(t, dates[i]))) continue;
    const key = at + '|' + (s[0] ? s[0][0] : '');
    let g = gone.get(key); if (!g) gone.set(key, g = {at, to: s[0] ? s[0][0] : null, share: s[0] && tot ? s[0][1] / tot : 0, list: [], pop: 0, parts: s.slice(0, 3).map(x => x[0])});
    g.list.push(t); g.pop += prevPop; if (!(s[0] && tot && s[0][1] / tot >= .55)) g.part = true;
  }
  for (const g of gone.values()) {
    if (g.to && bornAt.has(g.to + '|' + g.at)) continue;   // the state formed from them already says so
    const d0 = dates[g.at - 1], d1 = dates[g.at], big = g.list.some(t => gp.some(x => x.includes(t)));
    const sc = 52 + Math.min(34, Math.log10(Math.max(1, g.pop / 1e5)) * 15) + (big ? 14 : 0);
    if (g.to && !g.part && g.list.length >= 3) {
      add(g.at, 'nation', 'merge', [g.to, ...g.list], `${chN(g.to, d1, 1)} absorbs ${listN(g.list, d0)}`, `${chN(g.to, d1, 1)} absorbed ${listN(g.list, d0)}`, sc + 8);
    } else g.list.forEach(t => {
      if (g.to && !g.part) add(g.at, 'nation', 'gone', [g.to, t], `${chN(t, d0, 1)} is absorbed by ${chN(g.to, d1)}`, `${chN(t, d0, 1)} was absorbed by ${chN(g.to, d1)}`, sc);
      else if (g.parts.length > 1) add(g.at, 'nation', 'gone', [...g.parts, t], `${chN(t, d0, 1)} is broken up between ${chNames(g.parts, d1)}`, `${chN(t, d0, 1)} was broken up between ${chNames(g.parts, d1)}`, sc);
      else add(g.at, 'nation', 'gone', [t], `${chN(t, d0, 1)} disappears from the map`, `${chN(t, d0, 1)} disappeared from the map`, sc - 10);
    });
  }
  /* --- government changes in the larger nations --- */
  const govAt = (t, i) => econGovernment(t, dates[i]);
  for (const t of DATA.tags) {
    let prev = null, prevI = -1;
    for (let i = 0; i < N; i++) {
      const r = R[i].byTag.get(t); if (!r) { prev = null; continue; }
      const g = govAt(t, i);
      if (prev && g && g !== prev && prevI === i - 1 && (r.pop >= 5e6 || gp[i].includes(t)) && (i === last || govAt(t, i + 1) === g)) {
        add(i, 'nation', 'gov', [t], `${chN(t, dates[i], 1)} changes its government from ${prev} to ${g}`, `${chN(t, dates[i], 1)} changed its government from ${prev} to ${g}`, 46 + (gp[i].includes(t) ? 22 : 0) + Math.min(10, r.pop / 3e7));
      }
      prev = g || prev; prevI = i;
    }
  }
  /* --- wars --- */
  const wars = (DATA.wars || []).map((w, k) => {
    const loss = chLoss(w), A = w.attackers || [], D = w.defenders || [], res = chResult(w);
    const involved = A.concat(D), gpIn = involved.filter(t => gp.some(g => g.includes(t))).length;
    const i0 = dates.findIndex(d => mkDK(d) >= mkDK(w.start)), pre = mkDK(w.start) < mkDK(dates[0]);
    return {k, w, loss, A, D, res, gpIn, pre, over: pre && !!w.end && mkDK(w.end) < mkDK(dates[0]), i: i0 < 0 ? last : i0};
  });
  const warsIn = wars.filter(x => !x.over);
  const lossSorted = warsIn.map(x => x.loss).sort((a, b) => a - b), p90 = lossSorted[Math.floor(lossSorted.length * .88)] || 0;
  warsIn.forEach(x => {
    const w = x.w, i = x.i;
    const la = chLeaders(w.attacker_parties, x.A), ld = chLeaders(w.defender_parties, x.D);
    if (!la.length || !ld.length) return;
    x.la = la; x.ld = ld;
    const magnitude = (x.loss >= p90 && x.loss > 0) || x.gpIn >= 2, mine = players.has(la[0]) || players.has(ld[0]);
    if (!magnitude && !mine) return;
    const sc = 40 + Math.min(30, Math.log10(Math.max(10, x.loss)) * 5) + Math.min(14, x.gpIn * 5) + Math.min(6, (x.A.length + x.D.length) / 4) + (mine ? 14 : 0);
    const sideTxt = `${chNames(la, w.start)}${x.A.length > la.length ? ' and ' + (x.A.length - la.length) + ' ' + (x.A.length - la.length === 1 ? 'ally' : 'allies') : ''} against ${chNames(ld, w.start)}${x.D.length > ld.length ? ' and ' + (x.D.length - ld.length) + ' ' + (x.D.length - ld.length === 1 ? 'ally' : 'allies') : ''}`;
    x.sideTxt = sideTxt;
    if (!x.pre) add(i, 'war', 'war', [la[0], ld[0]], `${w.name} begins: ${sideTxt}`, `${w.name} broke out, setting ${sideTxt}`, sc);
    if (w.end && x.loss >= p90 && x.loss > 0) {
      const j = Math.min(last, dates.findIndex(d => mkDK(d) >= mkDK(w.end)) < 0 ? last : dates.findIndex(d => mkDK(d) >= mkDK(w.end)));
      const winner = x.res.side === 'attackers' ? la : x.res.side === 'defenders' ? ld : null;
      add(j, 'war', 'warend', winner ? [winner[0]] : [la[0], ld[0]],
        winner ? `${w.name} ends in victory for ${chNames(winner, w.end)}` : `${w.name} ends without a clear winner`,
        winner ? `${w.name} ended in victory for ${chNames(winner, w.end)}` : `${w.name} ended without a clear winner`, sc - 10);
    }
  });
  /* --- people, hunger and milestones --- */
  const famine = new Map();
  for (let i = 0; i < N; i++) R[i].rows.forEach(r => {
    if (r.pop >= 2e6 && r.starv != null && r.starv >= 12 && (first.get(r.tag) === 0 || i - first.get(r.tag) >= 2)) {
      const prev = famine.get(r.tag);
      if (prev === undefined || s5Yr(dates[i]) - prev >= 6) { famine.set(r.tag, s5Yr(dates[i])); add(i, 'society', 'famine', [r.tag], `Famine grips ${chN(r.tag, dates[i])}: ${r.starv.toFixed(0)}% of its people are starving`, `Famine gripped ${chN(r.tag, dates[i])}, with ${r.starv.toFixed(0)}% of its people starving`, 40 + Math.min(18, r.starv * .35) + Math.min(8, r.pop / 1e7)); }
    }
    const b = i > 0 ? R[i - 1].byTag.get(r.tag) : null;
    if (b && r.pop >= 2e6 && b.pop > 0 && r.pop / b.pop < .88 && Math.abs(r.provinces - b.provinces) <= Math.max(1, b.provinces * .05)) {
      add(i, 'society', 'loss', [r.tag], `${chN(r.tag, dates[i], 1)} loses ${Math.round((1 - r.pop / b.pop) * 100)}% of its people (${s5Big(b.pop - r.pop)}) in one save interval`,
        `${chN(r.tag, dates[i], 1)} lost ${Math.round((1 - r.pop / b.pop) * 100)}% of its people (${s5Big(b.pop - r.pop)}) between ${dates[i - 1]} and ${dates[i]}`, 54 + Math.min(16, (b.pop - r.pop) / 2e6));
    }
  });
  const crossed = (key, fmt, thresholds, cat, score, wording) => {
    const done = new Set();
    for (let i = 1; i < N; i++) R[i].rows.forEach(r => {
      const b = R[i - 1].byTag.get(r.tag), v = r[key], vb = b ? b[key] : null;
      if (vb == null || v == null) return;
      thresholds.forEach(th => {
        const id = r.tag + '|' + key + '|' + th;
        if (vb < th && v >= th && !done.has(id) && Math.abs(r.provinces - b.provinces) <= Math.max(1, b.provinces * .08) && (gp[i].includes(r.tag) || (place.pop[i].get(r.tag) || 99) <= 8 || (place.gdp[i].get(r.tag) || 99) <= 8)) {
          done.add(id); add(i, 'society', 'mile', [r.tag], wording(r.tag, dates[i], th, true), wording(r.tag, dates[i], th, false), score);
        }
      });
    });
  };
  crossed('pop', null, [10e6, 25e6, 50e6, 100e6, 200e6], 'society', 38, (t, d, th, pres) => `${chN(t, d, 1)}’s population ${pres ? 'passes' : 'passed'} ${s5Big(th)}`);
  crossed('fl', null, [50, 100, 200, 400], 'society', 40, (t, d, th, pres) => `${chN(t, d, 1)}’s factories ${pres ? 'reach' : 'reached'} ${th} levels`);
  crossed('gdp', null, [100e9, 250e9, 500e9, 1e12], 'society', 40, (t, d, th, pres) => `${chN(t, d, 1)}’s economy ${pres ? 'passes' : 'passed'} $${th >= 1e12 ? (th / 1e12) + ' trillion' : (th / 1e9) + ' billion'} (estimated)`);
  for (const th of [1e9, 1.5e9, 2e9]) {
    for (let i = 1; i < N; i++) if (R[i - 1].world.pop < th && R[i].world.pop >= th) { add(i, 'society', 'mile', [], `The world’s population passes ${s5Big(th)}`, `The world’s population passed ${s5Big(th)}`, 58); break; }
  }
  ev.sort((a, b) => a.i - b.i || b.score - a.score);
  const scs = ev.map(e => e.score).sort((a, b) => a - b), majorCut = Math.max(58, scs[Math.floor(scs.length * .66)] || 0);
  ch.built = {dates, N, last, R, ev, top, place, gp, wars, warsIn, players, moved, majorCut};
  return ch.built;
}

/* the headline picks: the best-scoring events, spread over the years and over the kinds of event */
function chHeadlines(B, max = 16) {
  const picked = [], pool = B.ev.filter(e => e.score >= 45 && e.kind !== 'warend');
  const per = (arr, f) => arr.filter(f).length;
  while (picked.length < max) {
    let best = null, bs = -1;
    for (const e of pool) {
      if (picked.includes(e)) continue;
      const near = per(picked, p => Math.abs(p.y - e.y) < 2.5), sameCat = per(picked, p => p.cat === e.cat), sameTag = per(picked, p => p.tags[0] && p.tags[0] === e.tags[0]);
      const sameDay = per(picked, p => p.d === e.d);
      const adj = e.score - 18 * near - 4 * sameCat - 14 * sameTag - 30 * sameDay + (e.player ? 12 : 0);
      if (adj > bs) { bs = adj; best = e; }
    }
    if (!best || bs < 28) break;
    picked.push(best);
  }
  return picked.sort((a, b) => a.i - b.i || b.score - a.score);
}
/* how the world looked at a save, in a sentence */
function chOpening(B, i) {
  const d = B.dates[i], lead = B.gp[i][0], t = k => B.top[k][i][0];
  const by = new Map();
  [['the largest economy', t('gdp')], ['the most populous nation', t('pop')], ['the leading industrial power', t('ipower')], ['the largest army', t('army')]].forEach(([w, x]) => { if (x) by.set(x, (by.get(x) || []).concat(w)); });
  const parts = [];
  if (lead) parts.push(`${chN(lead, d)} is ${s5Join(['the leading Great Power'].concat(by.get(lead) || []))}`);
  by.forEach((ws, x) => { if (x !== lead) parts.push(`${chN(x, d)} is ${s5Join(ws)}`); });
  const txt = parts.join('; ');
  return s5Year(d) + ': ' + (txt ? txt[0].toUpperCase() + txt.slice(1) : 'the record begins') + '.';
}
