// Map modes: each gives every province a colour and an overlay strength, plus a legend.
export const RAMP = ['#f3e9d2', '#e6cf8f', '#d29a45', '#a9502a', '#6e1f1a', '#2e0a08'];

export function hex(c) { return '#' + (c >>> 0).toString(16).padStart(6, '0').slice(-6); }
function rgbOf(c) { return [(c >> 16) & 255, (c >> 8) & 255, c & 255]; }
function rampAt(t) {
  t = Math.max(0, Math.min(1, t)) * (RAMP.length - 1);
  const i = Math.min(RAMP.length - 2, Math.floor(t)), f = t - i;
  const a = parseInt(RAMP[i].slice(1), 16), b = parseInt(RAMP[i + 1].slice(1), 16);
  const [ar, ag, ab] = rgbOf(a), [br, bg, bb] = rgbOf(b);
  return [ar + (br - ar) * f, ag + (bg - ag) * f, ab + (bb - ab) * f];
}
/** from losing people (red) through none (pale) to gaining them (blue) */
export const DIVERGE = ['#7d1d17', '#c4553a', '#e8b98e', '#efe6cf', '#a8c6d8', '#4d86b3', '#1b3c6a'];
function divergeAt(x) {
  const t = (Math.max(-1, Math.min(1, x)) + 1) / 2 * (DIVERGE.length - 1);
  const i = Math.min(DIVERGE.length - 2, Math.floor(t)), f = t - i;
  const [ar, ag, ab] = rgbOf(parseInt(DIVERGE[i].slice(1), 16)), [br, bg, bb] = rgbOf(parseInt(DIVERGE[i + 1].slice(1), 16));
  return [ar + (br - ar) * f, ag + (bg - ag) * f, ab + (bb - ab) * f];
}
function desaturate([r, g, b], k) {
  const l = 0.3 * r + 0.59 * g + 0.11 * b;
  return [r + (l - r) * k, g + (l - g) * k, b + (l - b) * k];
}

export const MODES = [
  { id: 'political', label: 'Political' },
  { id: 'spheres', label: 'Spheres of influence' },
  { id: 'occupation', label: 'Wars and occupation' },
  { id: 'density', label: 'Population density' },
  { id: 'population', label: 'Population' },
  { id: 'cultures', label: 'Cultures' },
  { id: 'religions', label: 'Religions' },
  { id: 'wealth', label: 'Wealth (GDP per head)' },
  { id: 'literacy', label: 'Literacy' },
  { id: 'militancy', label: 'Militancy' },
  { id: 'railways', label: 'Railways' },
  { id: 'migration', label: 'Migration (projected)' },
  { id: 'terrain', label: 'Terrain only' },
];

/**
 * Fills the per-province colour array (RGBA, alpha = overlay strength) for a mode and returns its legend.
 */
export function paint(mode, world, out, nationIndex) {
  out.fill(0);
  const N = world.nations;
  const provinces = world.provinces;
  const set = (id, rgb, a) => { const o = id * 4; out[o] = rgb[0]; out[o + 1] = rgb[1]; out[o + 2] = rgb[2]; out[o + 3] = Math.round(a * 255); };
  const ownerColour = p => (p.owner && N[p.owner]) ? rgbOf(N[p.owner].colour) : [150, 140, 120];
  let legend = null;
  const ramp = (value, lo, hi, log, title, fmt) => {
    for (const p of provinces) {
      if (p.sea || p.pop == null) continue;
      const v = value(p);
      if (v == null || isNaN(v)) { set(p.id, [170, 160, 140], 0.25); continue; }
      const t = log ? (Math.log(Math.max(v, lo)) - Math.log(lo)) / (Math.log(hi) - Math.log(lo)) : (v - lo) / (hi - lo);
      set(p.id, rampAt(t), 0.86);
    }
    legend = { title, ramp: RAMP, lo: fmt(lo), hi: fmt(hi) };
  };
  const quantile = (vals, q) => { const s = vals.filter(v => v > 0 && isFinite(v)).sort((a, b) => a - b); return s.length ? s[Math.floor((s.length - 1) * q)] : 1; };
  switch (mode) {
    case 'political':
      for (const p of provinces) if (!p.sea && p.pop != null) set(p.id, ownerColour(p), p.owner ? 0.80 : 0.3);
      legend = { title: 'Political', text: 'Each nation in its own colour. Occupied provinces are hatched in the occupier\'s colour.' };
      break;
    case 'spheres': {
      const keys = new Map();
      for (const p of provinces) {
        if (p.sea || p.pop == null || !p.owner) continue;
        const n = N[p.owner];
        const leader = n && n.sphereLeader ? n.sphereLeader : null;
        const isLeader = Object.values(N).some(x => x.sphereLeader === p.owner);
        if (leader && N[leader]) { set(p.id, rgbOf(N[leader].colour), 0.62); keys.set(leader, N[leader]); }
        else if (isLeader) { set(p.id, rgbOf(n.colour), 0.92); keys.set(p.owner, n); }
        else set(p.id, desaturate(ownerColour(p), 0.85), 0.35);
      }
      legend = { title: 'Spheres of influence', keys: [...keys].map(([t, n]) => [hex(n.colour), n.name]) };
      break;
    }
    case 'occupation': {
      const atWar = new Set(world.wars.flatMap(w => [...w.attackers, ...w.defenders]));
      for (const p of provinces) {
        if (p.sea || p.pop == null) continue;
        const c = ownerColour(p);
        set(p.id, atWar.has(p.owner) ? c : desaturate(c, 0.9), atWar.has(p.owner) ? 0.85 : 0.3);
      }
      legend = { title: 'Wars and occupation', text: world.wars.length
          ? world.wars.length + ' wars in progress. Nations at war are in full colour; occupied provinces are hatched in the occupier\'s colour.'
          : 'No war is being fought.' };
      break;
    }
    case 'density': {
      const v = p => p.area ? p.pop / p.area : null;
      const vals = provinces.filter(p => !p.sea && p.pop).map(v);
      ramp(v, quantile(vals, 0.02), quantile(vals, 0.995), true, 'POP members per map pixel', x => x.toFixed(x < 10 ? 1 : 0));
      break;
    }
    case 'population': {
      const vals = provinces.filter(p => !p.sea && p.pop).map(p => p.pop);
      ramp(p => p.pop, quantile(vals, 0.02), quantile(vals, 0.995), true, 'POP size of the province', fmtInt);
      break;
    }
    case 'cultures':
    case 'religions': {
      const book = mode === 'cultures' ? world.peoples.cultures : world.peoples.religions;
      const field = mode === 'cultures' ? 'culture' : 'religion';
      const many = mode === 'cultures' ? 'cultures' : 'religions';
      const seen = new Map();
      for (const p of provinces) {
        if (p.sea || !p.pop) continue;
        const k = p[field];
        const e = book[k];
        const share = p[many] && p[many][k] ? p[many][k] / p.pop : 1;
        set(p.id, e ? rgbOf(e.colour) : [160, 150, 130], 0.45 + 0.45 * share);
        seen.set(k, (seen.get(k) || 0) + p.pop);
      }
      const top = [...seen].sort((a, b) => b[1] - a[1]).slice(0, 14);
      legend = { title: mode === 'cultures' ? 'Largest culture of each province' : 'Largest religion of each province',
        keys: top.map(([k]) => [hex(book[k] ? book[k].colour : 0xa09682), pretty(k)]) };
      break;
    }
    case 'wealth': {
      const v = p => p.pop ? p.gdp / p.pop * 100000 : null;
      const vals = provinces.filter(p => !p.sea && p.pop).map(v);
      ramp(v, quantile(vals, 0.03), quantile(vals, 0.99), true, 'GDP per 100,000 POP members (£)', fmtInt);
      break;
    }
    case 'literacy':
      ramp(p => p.literacy, 0, 1, false, 'Literacy', x => Math.round(x * 100) + '%');
      break;
    case 'militancy':
      ramp(p => p.militancy, 0, 6, false, 'Militancy', x => x.toFixed(0));
      break;
    case 'railways':
      ramp(p => p.railroad, 0, 6, false, 'Railway level', x => x.toFixed(0));
      break;
    case 'terrain':
      legend = { title: 'Terrain', text: 'The land as it lies, without political colour.' };
      break;
    case 'migration': {
      const m = world.migration;
      if (!m) {
        legend = { title: 'Migration', text: 'Working out the migration of the coming month from the game\'s rules…' };
        break;
      }
      for (const p of provinces) {
        if (p.sea || p.pop == null) continue;
        const t = m.provinces[p.id];
        if (!t || !p.pop) { set(p.id, [205, 196, 178], 0.4); continue; }
        const net = t[3] + t[4] + t[5] - t[0] - t[1] - t[2];
        const rate = net / p.pop * 1000;
        set(p.id, divergeAt(Math.sign(rate) * Math.sqrt(Math.min(1, Math.abs(rate) / 6))), 0.86);
      }
      legend = { title: 'Net migration in the coming month, per 1,000 people', ramp: DIVERGE, lo: '6 leaving', hi: '6 arriving',
        text: fmtInt(m.internal) + ' moving within their nations, ' + fmtInt(m.colonial) + ' to colonies, ' + fmtInt(m.external) + ' abroad'
          + (m.scripted ? ' (by the game\'s own migration scripts)' : ' (approximated: the game\'s pop types were not found)') };
      break;
    }
  }
  return legend;
}

/** owner and controller nation indices (for borders and hatching), and controller colours */
export function paintInfo(world, info, ctrl, nationIndex) {
  info.fill(0); ctrl.fill(0);
  for (const p of world.provinces) {
    if (p.sea || p.pop == null) continue;
    const o = nationIndex.get(p.owner) || 0, c = nationIndex.get(p.controller) || 0;
    const i = p.id * 4;
    info[i] = o & 255; info[i + 1] = o >> 8; info[i + 2] = c & 255; info[i + 3] = c >> 8;
    const n = world.nations[p.controller];
    const rgb = n ? rgbOf(n.colour) : (p.controller === 'REB' ? [40, 40, 40] : [120, 110, 100]);
    ctrl[i] = rgb[0]; ctrl[i + 1] = rgb[1]; ctrl[i + 2] = rgb[2]; ctrl[i + 3] = 255;
  }
}

export function pretty(k) { if (!k) return ''; const s = String(k).replace(/_/g, ' '); return s.charAt(0).toUpperCase() + s.slice(1); }
export function fmtInt(v) { return v == null || isNaN(v) ? 'n/a' : Math.round(v).toLocaleString('en-GB'); }
export function fmtMoney(v) {
  if (v == null || isNaN(v)) return 'n/a';
  const a = Math.abs(v), s = v < 0 ? '-£' : '£';
  if (a >= 1e6) return s + (a / 1e6).toFixed(2) + ' M';
  if (a >= 1e3) return s + (a / 1e3).toFixed(2) + ' K';
  return s + a.toFixed(1);
}
export function fmtPct(v) { return v == null || isNaN(v) ? 'n/a' : v.toFixed(2) + '%'; }
