// usage: node shot.js REPORT OUT.png lon lat dist [date]  -> screenshot of the globe canvas looking at lon,lat
const { chromium } = require('playwright');
(async () => {
  const [report, out, lon, lat, d] = process.argv.slice(2);
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:1300,height:800}, deviceScaleFactor: 1});
  p.on('pageerror', e => console.log('PE', e.message));
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(2000); await p.click('#tab-globe');
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); if (await p.evaluate(() => { const g = __globeDebug(); return g.fit.done && g.warpUsed; })) break; }
  await p.evaluate(([lon, lat, d]) => { const g = __globeDebug(), R = Math.PI / 180; g.cam.n = g.vecOf(lon * R, lat * R); g.cam.d = d; g.cam.head = 0; g.cam.tilt = 0; g.redraw(); }, [+lon, +lat, +d || 0.9]);
  await p.evaluate(() => { const c = document.getElementById('g-dn'); if (c && c.checked) c.click(); const t = document.getElementById('g-tint'); t.value = 85; t.dispatchEvent(new Event('input', {bubbles: true})); }); await p.waitForTimeout(4000);
  await p.screenshot({path: out});
  await b.close();
})();
