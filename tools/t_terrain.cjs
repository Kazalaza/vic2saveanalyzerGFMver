const fs = require('fs');
const dim = f => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  // synthetic relief and rivers: this report has none (the sandbox has no game files), so this tests the drawing, not the look of real ground
  await p.evaluate(() => window.__ev(`(() => {
    let seed = 12345; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
    const hw = 1404, hh = 540, d = new Uint8Array(hw * hh);
    const oct = [[8, .5], [16, .27], [40, .15], [90, .08]];
    const grids = oct.map(([n, a]) => { const g = new Float32Array((n + 2) * (n + 2)); for (let i = 0; i < g.length; i++) g[i] = rnd(); return [n, a, g]; });
    const val = (n, g, u, v) => { const x = u * n, y = v * n, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, W = n + 2, s = t => t * t * (3 - 2 * t); const a = g[y0 * W + x0], b = g[y0 * W + x0 + 1], c = g[(y0 + 1) * W + x0], e = g[(y0 + 1) * W + x0 + 1]; return (a * (1 - s(fx)) + b * s(fx)) * (1 - s(fy)) + (c * (1 - s(fx)) + e * s(fx)) * s(fy); };
    for (let y = 0; y < hh; y++) for (let x = 0; x < hw; x++) { let v = 0; for (const [n, a, g] of grids) v += a * val(n, g, x / hw * .999, y / hh * .999); d[y * hw + x] = Math.max(0, Math.min(255, Math.round((v - .25) * 420))); }
    const b64 = a => { let s = ''; for (let i = 0; i < a.length; i += 8192) s += String.fromCharCode.apply(null, a.subarray(i, i + 8192)); return btoa(s); };
    MAP.heights = {w: hw, h: hh, data: b64(d)};
    // rivers: persistent random walks, wider downstream
    const pts = [], W = MAP.w, H = MAP.h;
    for (let r = 0; r < 700; r++) {
      let x = rnd() * W, y = rnd() * H, a = rnd() * 6.28; const n = 60 + Math.floor(rnd() * 200);
      for (let i = 0; i < n; i++) { a += (rnd() - .5) * .5; x += Math.cos(a); y += Math.sin(a); if (x < 0 || y < 0 || x >= W || y >= H) break; pts.push([Math.round(x), Math.round(y), 3 + Math.min(8, Math.floor(i / 25))]); }
    }
    const buf = new Uint8Array(pts.length * 5);
    pts.forEach(([x, y, c], i) => { buf.set([x & 255, x >> 8, y & 255, y >> 8, c], i * 5); });
    MAP.rivers = {w: W, h: H, data: b64(buf)};
    atlTerrainMemo = null;
    document.getElementById('popterrain').disabled = false;
    return pts.length;
  })()`));
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const sw = (process.env.SW || '').split(',').filter(Boolean);
  await p.selectOption('#popcountry', (process.env.PLATES || 'USA').split(',')[0]); await p.waitForTimeout(2200);
  for (const id of sw) await p.click('#' + id);
  for (const tag of (process.env.PLATES || 'USA').split(',')) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const t0 = Date.now();
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 180000}), p.evaluate(() => document.getElementById('popexport').click())]);
    await dl.saveAs(out + '_' + tag + '.png');
    console.log(tag, (Date.now() - t0) + 'ms', JSON.stringify(dim(out + '_' + tag + '.png')), 'off:', sw.join(',') || 'none');
  }
};
