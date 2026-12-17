/* What the save knows about a province on one date, as the lines of the info box: name (GFM renames provinces and states by who holds
   them, so the names come from the file's change tables), state, owner and occupier, and the figures of the map modes. */
import {OUT_Q, wordName, fmtCount, stateOutput} from './layers.js';
import {colourOf} from './data.js';

const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const num = v => Math.round(v).toLocaleString('en-US');
const money = v => '£' + fmtCount(v);

/** the name in force on a date from a change table {pid: [[date, name], ...]} (dates in order); null when there is none */
export function makeNamer(doc) {
  const map = doc.map;
  // dates compare as numbers (year, month, day), so a change dated between two of the file's dates still counts from the next date on
  const key = d => { const m = /^(\d+)\.(\d+)\.(\d+)/.exec(String(d)); return m ? +m[1] * 10000 + +m[2] * 100 + +m[3] : NaN; };
  const dk = doc.dates.map(key);
  const pick = (table, pid, di) => {
    const list = table && table[pid]; if (!list) return null;
    const now = dk[di]; let found = null;
    for (const [d, n] of list) { const k = key(d); if (k <= now || (k !== k && now !== now)) found = n; else if (k === k) break; }
    return found;
  };
  const provinceName = (pid, di) => pick(map.provinceNameChanges, pid, di) || (map.names && map.names[pid]) || ('Province ' + pid);
  const stateName = (pid, di) => {
    const c = pick(map.stateNameChanges, pid, di); if (c) return c;
    const r = (map.provinceRegions || {})[pid] || (doc.layers && doc.layers.regions && doc.layers.regions[pid]);
    return r ? ((map.stateNames || {})[r] || (doc.layers && doc.layers.stateNames && doc.layers.stateNames[r]) || '') : '';
  };
  const country = (tag, date) => { const h = doc.nameHistory && doc.nameHistory[tag]; return (h && h[date]) || (doc.tagNames && doc.tagNames[tag]) || tag; };
  return {provinceName, stateName, country};
}

/** everything the info box shows for one province.  S = the app's state (doc, date, dateIndex, tables, Ly, namer) */
export function describe(S, pid) {
  const doc = S.doc, map = doc.map, date = S.date, di = S.dateIndex, tb = S.tables[date];
  const out = {pid, name: S.namer.provinceName(pid, di), state: S.namer.stateName(pid, di), owner: null, occupier: null, rows: [], cityName: null};
  if (out.state === out.name) out.state = '';
  const o = tb.own.get(pid);
  if (o !== undefined) { const tag = map.tags[o]; out.owner = {tag, name: S.namer.country(tag, date), colour: colourOf(map, tag, date)}; }
  const oc = tb.occ && tb.occ.get(pid);
  if (oc !== undefined) { const tag = map.tags[oc]; out.occupier = {tag, name: S.namer.country(tag, date), colour: colourOf(map, tag, date)}; }
  const Ly = S.Ly, i = Ly ? Ly.idx.get(pid) : undefined;
  if (Ly && i !== undefined && o !== undefined) {
    const d = Ly.byDate[date], R = out.rows, people = d.pop[i] * 4;
    if (people > 0) {
      R.push({key: 'pop', label: 'People', value: num(people)});
      R.push({key: 'culture', label: 'Culture', value: esc(wordName(Ly, d.cw[i], 'culture')), note: d.cs[i] + '%'});
      R.push({key: 'religion', label: 'Religion', value: esc(wordName(Ly, d.rw[i], 'religion')), note: d.rs[i] + '%'});
      R.push({key: 'lit', label: 'Literacy', value: d.lit[i] + '%'});
    }
    R.push({key: 'rail', label: 'Railroad', value: d.rail[i] > 0 ? 'level ' + d.rail[i] : 'none'});
    if (d.fort[i] > 0) R.push({key: 'fort', label: 'Fort', value: 'level ' + d.fort[i]});
    R.push({key: 'fac', label: 'Factories in the state', value: d.fac[i] > 0 ? d.fac[i] + (d.fac[i] === 1 ? ' level' : ' levels') : 'none'});
    const made = Math.expm1(d.made[i] / OUT_Q);
    if (made >= 0.5) R.push({key: 'made', label: 'Land and artisans', value: money(made) + ' a day'});
    const key = date; let so = Ly.cache.get('so|' + key);
    if (!so) { so = stateOutput(Ly, date, tb.own); Ly.cache.set('so|' + key, so); }
    out.vals = {pop: people, lit: d.lit[i], fac: d.fac[i], rail: d.rail[i], out: so.g[i], outpc: so.pc[i]}; out.words = {culture: d.cw[i], religion: d.rw[i]};
    if (so.g[i] > 0) {
      R.push({key: 'out', label: 'Output of the state', value: money(so.g[i]) + ' a day'});
      R.push({key: 'outpc', label: 'Per 1,000 people', value: money(so.pc[i])});
    }
  } else if (S.doc.pops && S.doc.pops[date]) {
    const a = S.doc.pops[date]; for (let k = 0; k < a.length; k += 2) if (a[k] === pid) { out.rows.push({key: 'pop', label: 'People', value: num(a[k + 1])}); break; }
  }
  return out;
}

/** the info box as HTML; `mode` is the map mode on show, whose row is lit.  `brief`: only the name, state and owner (what hovering shows) */
export function infoHtml(info, mode, brief) {
  const sw = c => `<i style="background:${esc(c)}"></i>`;
  let h = `<div class="t-name">${esc(info.name)}</div>`;
  if (info.state) h += `<div class="t-sub">${esc(info.state)}</div>`;
  if (info.owner) h += `<div class="t-own">${sw(info.owner.colour)}<span>${esc(info.owner.name)}</span></div>`;
  else h += '<div class="t-own none">Unclaimed land</div>';
  if (info.occupier && (!info.owner || info.occupier.tag !== info.owner.tag)) h += `<div class="t-own occ">${sw(info.occupier.colour)}<span>held by ${esc(info.occupier.name)}</span></div>`;
  if (brief) return h + '<div class="t-hint">click for details</div>';
  if (info.rows.length) {
    h += '<table>';
    for (const r of info.rows) h += `<tr class="${r.key === mode ? 'cur' : ''}"><th>${r.label}</th><td>${r.value}${r.note ? ` <em>${r.note}</em>` : ''}</td></tr>`;
    h += '</table>';
  }
  return h;
}
