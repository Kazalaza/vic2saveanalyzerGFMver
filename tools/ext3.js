const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:1200,height:700}});
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(2000); await p.click('#tab-globe');
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); if (await p.evaluate(() => { const g = __globeDebug(); return g.fit.done && g.warpUsed; })) break; }
  await p.waitForTimeout(1500);
  const R = await p.evaluate(() => { const g = __globeDebug(), M = g.MAP, W = M.w, H = M.h, RAD = Math.PI / 180; const land = (x, y) => { const q = g.mapProv[y * W + x] & 65535; return q > 0 && !g.mapSea.has(q); };
    const T = [['Nordkapp', 71.17, 25.8, 3, 'N'], ['Cape Agulhas', -34.8, 20, 2.5, 'S'], ['Tasmania S', -43.6, 146.5, 2, 'S'], ['Cape Horn island', -55.9, -67.3, 1.2, 'S'], ['Iceland N', 66.5, -18, 3, 'N'],
      ['Cape Farewell', 59.8, -43.9, 1.5, 'S'], ['Kamchatka Lopatka', 50.9, 156.7, 1.5, 'S'], ['Stewart Island S', -47.3, 167.5, 1.5, 'S'], ['Wilsons Prom', -39.1, 146.4, 1, 'S'], ['Cape Reinga', -34.4, 172.7, 1, 'N'], ['Cape Prince of Wales', 65.6, -168.1, 1.2, 'N'], ['Kola N (Teriberka)', 69.2, 35.1, 2, 'N'], ['Sicily S (Cape Passero)', 36.7, 15.1, 1, 'S'], ['Crete S', 34.9, 24.7, 1.5, 'S'], ['Cape Finisterre', 43.0, -9.3, 1.2, 'N'], ['Skagen', 57.7, 10.6, 1, 'N']].filter(t => t[4] !== 'X');
    return T.map(([n, lat, lon, hw, dir]) => { const x0 = Math.round((lon - hw + 180) / 360 * W), x1 = Math.round((lon + hw + 180) / 360 * W); let best = null;
      if (dir === 'N') { for (let y = 0; y < H && !best; y++) for (let x = x0; x <= x1; x++) if (land(x, y)) { best = [x, y]; break; } } else { for (let y = H - 1; y >= 0 && !best; y--) for (let x = x0; x <= x1; x++) if (land(x, y)) { best = [x, y]; break; } }
      const [lo, la] = g.mapLonLat(best[0], best[1]); return [n, lat, lon, best, la / RAD, lo / RAD]; }); });
  for (const r of R) console.log(r[0].padEnd(18), 'true', r[1], '@', r[2], '| map pixel', r[3].join(','), '-> fitted lat', r[4].toFixed(2), 'lon', r[5].toFixed(2), '| lat error', (r[4] - r[1]).toFixed(2));
  await b.close();
})();
