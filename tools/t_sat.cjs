// Plates with a synthetic satellite image / relief / dendritic rivers injected: tests the drawing, not real ground.
// env: SATJPG=<jpeg path> (inject satellite), RIVERS=dense|vanilla|none, RELIEF=1, SW=<ids to click>, PLATES=<tags>
const fs = require('fs');
const dim = f => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  if (process.env.SATJPG) {
    const jpg = fs.readFileSync(process.env.SATJPG).toString('base64');
    const [w, h] = (process.env.SATSIZE || '1872x720').split('x').map(Number);
    await p.evaluate(({j, w, h}) => { window.__satArg = {w, h, j}; window.__ev(`(() => { MAP.sat = {w: window.__satArg.w, h: window.__satArg.h, jpg: window.__satArg.j}; atlSatMemo = undefined; const b = document.getElementById('popsat'); b.disabled = false; return 1; })()`); }, {j: jpg, w, h});
  }
  const rivers = process.env.RIVERS || 'none', relief = process.env.RELIEF === '1';
  if (relief || rivers !== 'none') {
    const info = await p.evaluate(({rivers, relief}) => window.__ev(`(() => {
      mapDecoded();
      let seed = 12345; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
      const hw = 1404, hh = 540, d = new Uint8Array(hw * hh), flags = atlSeaFlags();
      const oct = [[8, .5], [16, .27], [40, .15], [90, .08]];
      const grids = oct.map(([n, a]) => { const g = new Float32Array((n + 2) * (n + 2)); for (let i = 0; i < g.length; i++) g[i] = rnd(); return [n, a, g]; });
      const val = (n, g, u, v) => { const x = u * n, y = v * n, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, W = n + 2, s = t => t * t * (3 - 2 * t); const a = g[y0 * W + x0], b = g[y0 * W + x0 + 1], c = g[(y0 + 1) * W + x0], e = g[(y0 + 1) * W + x0 + 1]; return (a * (1 - s(fx)) + b * s(fx)) * (1 - s(fy)) + (c * (1 - s(fx)) + e * s(fx)) * s(fy); };
      for (let y = 0; y < hh; y++) for (let x = 0; x < hw; x++) { let v = 0; for (const [n, a, g] of grids) v += a * val(n, g, x / hw * .999, y / hh * .999); d[y * hw + x] = Math.max(0, Math.min(255, Math.round((v - .25) * 420))); }
      const b64 = a => { let s = ''; for (let i = 0; i < a.length; i += 8192) s += String.fromCharCode.apply(null, a.subarray(i, i + 8192)); return btoa(s); };
      let msg = '';
      if (${relief}) { MAP.heights = {w: hw, h: hh, data: b64(d)}; msg += 'relief '; }
      if ('${rivers}' !== 'none') {
        // drainage on the relief by priority flood; the sea and the edges are the outlets; rivers where enough land drains through a cell
        const N = hw * hh, sea = new Uint8Array(N), z = new Float32Array(N), rec = new Int32Array(N).fill(-1), done = new Uint8Array(N);
        for (let y = 0; y < hh; y++) for (let x = 0; x < hw; x++) { const pid = mapProv[Math.min(MAP.h - 1, y * 4 + 2) * MAP.w + Math.min(MAP.w - 1, x * 4 + 2)]; sea[y * hw + x] = pid <= 0 || flags[pid] ? 1 : 0; z[y * hw + x] = d[y * hw + x] + x * .02 + rnd() * .01; }
        // binary heap of [z, idx]
        const hz = [], hi = [];
        const push = (zz, i) => { let k = hz.length; hz.push(zz); hi.push(i); while (k > 0) { const q = (k - 1) >> 1; if (hz[q] <= hz[k]) break; [hz[q], hz[k]] = [hz[k], hz[q]]; [hi[q], hi[k]] = [hi[k], hi[q]]; k = q; } };
        const pop = () => { const r = [hz[0], hi[0]], lz = hz.pop(), li = hi.pop(); if (hz.length) { hz[0] = lz; hi[0] = li; let k = 0; for (;;) { let a = 2 * k + 1, b = a + 1, m = k; if (a < hz.length && hz[a] < hz[m]) m = a; if (b < hz.length && hz[b] < hz[m]) m = b; if (m === k) break; [hz[m], hz[k]] = [hz[k], hz[m]]; [hi[m], hi[k]] = [hi[k], hi[m]]; k = m; } } return r; };
        for (let i = 0; i < N; i++) if (sea[i]) { done[i] = 1; push(-1000, i); }
        const order = [];
        const D = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]];
        while (hz.length) {
          const [zz, c] = pop(); order.push(c);
          const cx = c % hw, cy = (c - cx) / hw;
          for (const [dx, dy] of D) { const nx = cx + dx, ny = cy + dy; if (nx < 0 || ny < 0 || nx >= hw || ny >= hh) continue; const n = ny * hw + nx; if (done[n]) continue; done[n] = 1; rec[n] = c; z[n] = Math.max(z[n], zz + 1e-4); push(z[n], n); }
        }
        const acc = new Float32Array(N).fill(1);
        for (let i = order.length - 1; i >= 0; i--) { const c = order[i]; if (rec[c] >= 0 && !sea[c]) acc[rec[c]] += acc[c]; }
        const T = '${rivers}' === 'dense' ? 7 : 260;
        const cls = a => a < 20 ? 1 : a < 60 ? 2 : a < 200 ? 3 : a < 700 ? 5 : a < 2500 ? 7 : 9;
        const W = MAP.w, H = MAP.h, grid = new Uint8Array(W * H);
        let cnt = 0;
        const put = (x, y, c) => { if (x < 0 || y < 0 || x >= W || y >= H) return; const i = y * W + x; if (!grid[i]) cnt++; if (grid[i] < c) grid[i] = c; };
        for (let c = 0; c < N; c++) {
          if (sea[c] || acc[c] < T || rec[c] < 0) continue;
          const r = rec[c], c1 = cls(acc[c]);
          let x0 = (c % hw) * 4 + 2, y0 = Math.floor(c / hw) * 4 + 2, x1 = (r % hw) * 4 + 2, y1 = Math.floor(r / hw) * 4 + 2;
          const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0));
          for (let t = 0; t <= n; t++) put(Math.round(x0 + (x1 - x0) * t / n), Math.round(y0 + (y1 - y0) * t / n), c1);
        }
        const buf = new Uint8Array(cnt * 5); let o = 0;
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = grid[y * W + x]; if (c) { buf[o] = x & 255; buf[o + 1] = x >> 8; buf[o + 2] = y & 255; buf[o + 3] = y >> 8; buf[o + 4] = c; o += 5; } }
        MAP.rivers = {w: W, h: H, data: b64(buf)};
        msg += 'rivers ' + cnt + ' px';
      }
      atlTerrainMemo = null;
      document.getElementById('popterrain').disabled = false;
      return msg;
    })()`), {rivers, relief});
    console.log('injected', info);
  }
  if (process.env.NOFILTER) await p.evaluate(() => window.__ev('atlMajorRivers = c => c'));
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const sw = (process.env.SW || '').split(',').filter(Boolean);
  await p.selectOption('#popcountry', (process.env.PLATES || 'USA').split(',')[0]); await p.waitForTimeout(2200);
  for (const id of sw) await p.click('#' + id);
  for (const tag of (process.env.PLATES || 'USA').split(',')) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const t0 = Date.now();
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 240000}), p.evaluate(() => document.getElementById('popexport').click())]);
    await dl.saveAs(out + '_' + tag + '.png');
    console.log(tag, (Date.now() - t0) + 'ms', JSON.stringify(dim(out + '_' + tag + '.png')), 'switches:', sw.join(',') || 'none');
  }
};
