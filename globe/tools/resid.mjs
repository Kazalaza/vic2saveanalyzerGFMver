import {gunzipSync} from 'zlib'; import fs from 'fs';
import {makeFit} from '../src/geo.js';
const doc = JSON.parse(gunzipSync(fs.readFileSync('data/campaign.vic2globe')).toString());
const M = doc.map, fit = await makeFit(doc.fit, M.w, M.h), T = JSON.parse(fs.readFileSync('towns.json'));
const RAD = Math.PI / 180, out = [0, 0], p = [0, 0], rows = [];
for (const k of Object.keys(M.cities)) {
  const c = M.cities[k], t = T[k]; if (!t) continue;
  fit.lonLat(c[0], c[1], out); const fl = out[0] / RAD, fb = out[1] / RAD;
  const dx = (t[0] - fl) * Math.cos(fb * RAD) * 111.32, dy = (t[1] - fb) * 110.57, d = Math.hypot(dx, dy);
  fit.pixelOf(t[0] * RAD, t[1] * RAD, p);
  rows.push({pid: +k, name: M.names[k], lon: t[0], lat: t[1], fl, fb, dx, dy, d, cu: (c[0] - p[0]), cv: (c[1] - p[1]), sx: c[0], sy: c[1]});
}
fs.writeFileSync('/tmp/claude-0/resid.json', JSON.stringify(rows));
const m = rows.filter(r => r.d > 0.5).sort((a, b) => a.d - b.d);
console.log('all', rows.length, 'moved', m.length, 'median', m[m.length >> 1].d.toFixed(1), 'p90', m[Math.floor(m.length * 0.9)].d.toFixed(1));
for (const n of ['Macao', 'Hong Kong', 'Victoria', 'Canton', 'Rio de Janeiro', 'Singapore', 'Shanghai']) { const r = rows.find(r => r.name === n); if (r) console.log(n, r.pid, r.d.toFixed(1), 'km', r.dx.toFixed(1), r.dy.toFixed(1), 'real', r.lon.toFixed(3), r.lat.toFixed(3), 'fit', r.fl.toFixed(3), r.fb.toFixed(3)); }
