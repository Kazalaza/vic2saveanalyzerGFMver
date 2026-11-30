// usage: node shot2.js REPORT OUT.png lon lat dist [layer] [date] [wxh]
const { chromium } = require('playwright');
(async () => {
  const [report, out, lon, lat, d, layer, date, size] = process.argv.slice(2);
  const [vw, vh] = (size || '1300x800').split('x').map(Number);
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:vw,height:vh}, deviceScaleFactor: 1});
  p.on('pageerror', e => console.log('PE', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('CE', m.text()); });
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(2000); await p.click('#tab-globe');
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); if (await p.evaluate(() => { const g = __globeDebug(); return g.fit.done && g.warpUsed; })) break; }
  await p.evaluate(([layer, date]) => {
    const dn = document.getElementById('g-dn'); if (dn && dn.checked) dn.click();
    const t = document.getElementById('g-tint'); t.value = 85; t.dispatchEvent(new Event('input', {bubbles: true}));
    if (date) { const s = document.getElementById('globesave'); s.value = date; s.dispatchEvent(new Event('change')); }
    if (layer) { const s = document.getElementById('g-layer'); s.value = layer; s.dispatchEvent(new Event('change')); }
  }, [layer || '', date || '']);
  await p.evaluate(([lon, lat, d]) => { const g = __globeDebug(), R = Math.PI / 180; g.cam.n = g.vecOf(lon * R, lat * R); g.cam.d = d; g.cam.head = 0; g.cam.tilt = 0; g.redraw(); }, [+lon, +lat, +d || 0.9]);
  await p.waitForTimeout(2500);
  await p.evaluate(() => { const g = __globeDebug(); g.cam.d *= 1.0001; g.redraw(); }); await p.waitForTimeout(1800);
  await p.screenshot({path: out});
  await b.close();
})();
