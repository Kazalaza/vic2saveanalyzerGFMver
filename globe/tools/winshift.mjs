// does the game's coast, as the fit draws it, sit shifted against the real coast in local windows?  chamfer cost over translations
import fs from 'fs'; import zlib from 'zlib';
import {makeFit} from '../src/geo.js';
import {realCoast, gameCoast} from './fitlib.mjs';
const doc = JSON.parse(zlib.gunzipSync(fs.readFileSync('data/campaign.vic2globe'))), map = doc.map, D = Math.PI / 180;
const fo = await makeFit(doc.fit, map.w, map.h), rc = await realCoast(), {pts} = await gameCoast(map, doc.fit, 2);
const ll = [0, 0], P = pts.map(p => { fo.lonLat(p[0], p[1], ll); return [ll[0] / D, ll[1] / D]; });
console.log('game coast pts', P.length);
const CAP = 45;
const cost = (win, tx, ty) => { let s = 0; for (const p of win) { const lat = p[1] + ty / 110.57, lon = p[0] + tx / (111.32 * Math.cos(p[1] * D)); const n = rc.nearest(lon, lat, CAP); s += n ? n[2] : CAP; } return s / win.length; };
const best = win => { let b = [1e9, 0, 0]; for (let ty = -56; ty <= 56; ty += 7) for (let tx = -56; tx <= 56; tx += 7) { const c = cost(win, tx, ty); if (c < b[0]) b = [c, tx, ty]; } return b; };
const W = +(process.env.WIN || 2), rows = [];
const only = process.env.ONLY ? process.env.ONLY.split(',').map(Number) : null;   // lon0,lon1,lat0,lat1
if (only) {
  const win = P.filter(p => p[0] >= only[0] && p[0] <= only[1] && p[1] >= only[2] && p[1] <= only[3]);
  const c0 = cost(win, 0, 0), b = best(win); console.log('window pts', win.length, 'cost at 0:', c0.toFixed(1), 'best', b.map(v => v.toFixed(1)).join(' '));
  // split test: blocks of 20 points alternate between train and test
  const tr = [], te = []; win.forEach((p, i) => ((i / 20 | 0) % 2 ? te : tr).push(p));
  const bt = best(tr); console.log('train best shift', bt[1], bt[2], '| test cost at 0', cost(te, 0, 0).toFixed(1), 'at train shift', cost(te, bt[1], bt[2]).toFixed(1));
  process.exit(0);
}
for (let lat0 = -60; lat0 < 75; lat0 += W) for (let lon0 = -180; lon0 < 180; lon0 += W) {
  const win = P.filter(p => p[0] >= lon0 && p[0] < lon0 + W && p[1] >= lat0 && p[1] < lat0 + W); if (win.length < 40) continue;
  const c0 = cost(win, 0, 0); if (c0 < 4) continue; const b = best(win);
  rows.push({lon0, lat0, n: win.length, c0, c1: b[0], tx: b[1], ty: b[2]});
}
fs.writeFileSync('/tmp/claude-0/winshift.json', JSON.stringify(rows));
const g = rows.filter(r => r.c1 < r.c0 * 0.75 && Math.hypot(r.tx, r.ty) >= 10);
console.log('windows', rows.length, 'with a clear shift', g.length); for (const r of g.slice(0, 40)) console.log(r.lon0, r.lat0, 'n', r.n, 'cost', r.c0.toFixed(1), '->', r.c1.toFixed(1), 'shift', r.tx, r.ty);
