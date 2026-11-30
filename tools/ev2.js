// usage: node ev2.js REPORT 'expr' [lon lat d date layer]  - like ev.js, after moving the camera
const { chromium } = require('playwright');
(async () => {
  const [report, expr, lon, lat, d, date, layer] = process.argv.slice(2);
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:1300,height:800}});
  p.on('pageerror', e => console.log('PE', e.message));
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(2000); await p.click('#tab-globe');
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); if (await p.evaluate(() => { const g = __globeDebug(); return g.fit.done && g.warpUsed; })) break; }
  await p.evaluate(([lon, lat, d, date, layer]) => { const g = __globeDebug(), R = Math.PI / 180;
    if (date) { const s = document.getElementById('globesave'); s.value = date; s.dispatchEvent(new Event('change')); }
    if (layer) { const s = document.getElementById('g-layer'); s.value = layer; s.dispatchEvent(new Event('change')); }
    if (lon !== '') { g.cam.n = g.vecOf(+lon * R, +lat * R); g.cam.d = +d; g.cam.head = 0; g.cam.tilt = 0; } g.redraw(); }, [lon || '', lat, d, date || '', layer || '']);
  await p.waitForTimeout(3000);
  console.log(JSON.stringify(await p.evaluate(expr), null, 1));
  await b.close();
})();
