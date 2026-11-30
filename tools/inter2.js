// usage: node inter2.js REPORT - with fake tiles: drag and zoom across windows; the coast windows must follow, no page errors
const { chromium } = require('playwright');
(async () => {
  const report = process.argv[2];
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:1100,height:700}});
  const errs = []; p.on('pageerror', e => errs.push('PE ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push('CE ' + m.text()); });
  await p.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
  const hdr = {'access-control-allow-origin': '*', 'content-type': 'image/png'};
  const serve = async (r, path) => { try { const q = await fetch('http://127.0.0.1:8765' + path); r.fulfill({status: 200, headers: hdr, body: Buffer.from(await q.arrayBuffer())}); } catch (e) { try { r.abort(); } catch (e2) {} } };
  await p.route(/tiles\.maps\.eox\.at/, r => { const u = new URL(r.request().url()); serve(r, `/sat/${u.searchParams.get('TileMatrix')}/${u.searchParams.get('TileCol')}/${u.searchParams.get('TileRow')}`); });
  await p.route(/elevation-tiles-prod\/terrarium/, r => { const m = r.request().url().match(/terrarium\/(\d+)\/(\d+)\/(\d+)\.png/); serve(r, `/ter/${m[1]}/${m[2]}/${m[3]}`); });
  await p.goto('file://' + report); await p.waitForTimeout(1500); await p.click('#tab-globe');
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); if (await p.evaluate(() => { const g = __globeDebug(); return g.fit.done && g.warpUsed; })) break; }
  const st = () => p.evaluate(() => { const g = __globeDebug(); return {win: g.tiles.win && [g.tiles.win.z, +g.tiles.win.x0.toFixed(3), g.tiles.win.cst], mid: g.tiles.mid && [g.tiles.mid.z, g.tiles.mid.cst], ms: g.CO.ms, d: +g.cam.d.toFixed(3)}; });
  const waitWin = async (n) => { for (let i = 0; i < n; i++) { await p.waitForTimeout(1000); const s = await st(); if (s.win && s.mid && s.win[0] === s.mid[0] + 1) return s; } return await st(); };
  await p.evaluate(() => { const g = __globeDebug(), R = Math.PI / 180; g.cam.n = g.vecOf(5.3 * R, 60.4 * R); g.cam.d = 0.03; g.cam.head = 0; g.cam.tilt = 0; g.redraw(); });
  console.log('start', JSON.stringify(await waitWin(120)));
  // drag far enough to leave the window
  const box = [100, 230, 900, 450];
  await p.mouse.move(box[0] + 500, box[1] + 200); await p.mouse.down();
  for (let i = 0; i < 40; i++) await p.mouse.move(box[0] + 500 - i * 12, box[1] + 200 + i * 2);
  await p.mouse.up(); await p.waitForTimeout(4000);
  console.log('after drag', JSON.stringify(await waitWin(120)));
  // wheel zoom out and in
  await p.mouse.move(600, 450);
  for (let i = 0; i < 6; i++) { await p.mouse.wheel(0, 240); await p.waitForTimeout(300); }
  await p.waitForTimeout(5000); console.log('zoomed out', JSON.stringify(await waitWin(120)));
  for (let i = 0; i < 12; i++) { await p.mouse.wheel(0, -240); await p.waitForTimeout(300); }
  await p.waitForTimeout(5000); console.log('zoomed in', JSON.stringify(await waitWin(120)));
  // sat off, then on
  await p.click('#g-sat'); await p.waitForTimeout(2000); console.log('sat off', JSON.stringify(await st()));
  await p.click('#g-sat'); await p.waitForTimeout(4000); console.log('sat on', JSON.stringify(await waitWin(60)));
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
