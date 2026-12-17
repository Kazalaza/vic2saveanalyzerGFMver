/* Night lights.  The places that were lit are the towns the save lists, and how brightly depends on three honest things the save knows:
   how many people live in the province (cities, not the countryside), how industrial it is (the state's factories and the province's
   railroad level: where the power and the money were), and the date -- a few gaslit capitals in the 1830s, electric lighting
   spreading from the 1880s.  So the lit patches grow with the century, brightest where the biggest, most industrial towns are.  Drawn per tile as small warm cores with a tight halo; a layer that is
   only visible on the night side (nightAlpha). */
import {LIGHTS_Y0} from './clouds.js';
import {mercX, mercY} from './geo.js';
import {cityPoint} from './rails.js';

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
/** how lit the world is, by year: gas and early arc lamps make the biggest towns glow a little from the 1830s, electric lighting spreads from
    the 1880s and is common by the 1920s (a stylised curve: the glow of a town is a fraction of what it will be in the 1930s) */
export function electrification(year) {
  const t = clamp((year - 1830) / 106), s = t * t * (3 - 2 * t);
  return 0.18 + 0.82 * Math.pow(s, 1.2);
}

/** pts for one date. Ly = decoded layers, or null for a file without them (then `pops` = [pid, people, ...]) */
export function buildLights(map, Ly, date, pops, geo, year) {
  const pts = [], ll = [0, 0], el = electrification(year);
  const row = Ly ? Ly.byDate[date] : null, popOf = new Map();
  if (!row && pops) for (let i = 0; i < pops.length; i += 2) popOf.set(pops[i], pops[i + 1]);
  for (const pid of Object.keys(map.cities)) {
    let pop = 0, fac = 0, rail = 0;
    if (row) { const i = Ly.idx.get(+pid); if (i === undefined) continue; pop = row.pop[i] * 4; fac = row.fac[i]; rail = row.rail[i]; }
    else { pop = popOf.get(+pid) || 0; }
    if (pop <= 0) continue;
    const u = clamp((Math.log10(pop) - 3.7) / 2.5), ind = clamp(0.55 * Math.min(fac, 12) / 12 + 0.45 * Math.min(rail, 5) / 5);
    const I = clamp(1.15 * Math.pow(el * Math.pow(u, 1.1) * (0.45 + 0.75 * ind), 0.6));   // eased: a small light still shows, a big one saturates
    if (I < 0.02) continue;
    if (!cityPoint(geo, map, +pid, ll)) continue;
    pts.push({fx: mercX(ll[0]), fy: mercY(ll[1]), lat: ll[1], pop, I});
  }
  pts.sort((a, b) => a.I - b.I);                           // the brightest on top
  return pts;
}

/** paint the lights into the night-lights texture (see clouds.js): additive warm blobs on black */
export function paintLights(T, pts) {
  const {ctx, W, H} = T;
  ctx.globalCompositeOperation = 'source-over'; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'lighter';
  for (const p of pts) {
    const x = p.fx * W, y = (p.fy - LIGHTS_Y0) * W; if (y < 0 || y > H) continue;
    const mPerPx = 40075016.686 * Math.cos(p.lat) / W;                    // ground metres in one pixel at this latitude
    const R = Math.max(3, (14000 + 46000 * p.I + 3.0 * Math.sqrt(p.pop) * 8) / mPerPx);
    const g = ctx.createRadialGradient(x, y, 0, x, y, R);
    g.addColorStop(0, `rgba(255,236,196,${Math.min(1, p.I * 1.25)})`); g.addColorStop(0.18, `rgba(255,196,120,${0.62 * p.I})`);
    g.addColorStop(0.5, `rgba(255,150,64,${0.16 * p.I})`); g.addColorStop(1, 'rgba(255,120,40,0)');
    ctx.fillStyle = g; ctx.fillRect(x - R, y - R, 2 * R, 2 * R);
  }
  T.upload();
}
