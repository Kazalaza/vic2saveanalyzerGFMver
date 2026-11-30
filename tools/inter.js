// usage: node inter.js REPORT  - legend focus, hover tip, drag, narrow viewport; prints results and page errors
const { chromium } = require('playwright');
(async () => {
  const report = process.argv[2];
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:1300,height:800}});
  const errs = [];
  p.on('pageerror', e => errs.push('PE ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push('CE ' + m.text()); });
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(2000); await p.click('#tab-globe');
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); if (await p.evaluate(() => { const g = __globeDebug(); return g.fit.done && g.warpUsed; })) break; }
  const out = {};
  await p.evaluate(() => { const g = __globeDebug(), R = Math.PI / 180; const s = document.getElementById('g-layer'); s.value = 'p:religion'; s.dispatchEvent(new Event('change')); g.cam.n = g.vecOf(15 * R, 48 * R); g.cam.d = 0.5; g.cam.head = 0; g.cam.tilt = 0; g.redraw(); });
  await p.waitForTimeout(2500);
  // legend focus
  out.legendRows = await p.evaluate(() => document.querySelectorAll('#globelegend .lg-row[data-w]').length);
  await p.click('#globelegend .lg-row[data-w]');
  await p.waitForTimeout(1200);
  out.focusAfterClick = await p.evaluate(() => [__globeDebug().S.focus, document.querySelectorAll('#globelegend .lg-row.on').length]);
  await p.screenshot({path: 'out/chk/focus.png'});
  await p.click('#globelegend .lg-row.on'); await p.waitForTimeout(800);
  out.focusAfterSecond = await p.evaluate(() => __globeDebug().S.focus);
  // hover tip: find a screen position of Vienna-ish and move the mouse there
  const box = await p.evaluate(() => { const r = document.getElementById('globewrap')?.getBoundingClientRect() || document.querySelector('#globeover').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; });
  out.wrapBox = box;
  await p.mouse.move(box[0] + box[2] * 0.55, box[1] + box[3] * 0.5); await p.mouse.move(box[0] + box[2] * 0.56, box[1] + box[3] * 0.51); await p.waitForTimeout(600);
  out.tip = await p.evaluate(() => { const t = document.getElementById('globetip'); return t.hidden ? null : t.innerText; });
  // drag
  const times = [];
  await p.mouse.move(box[0] + box[2] * 0.5, box[1] + box[3] * 0.5); await p.mouse.down();
  for (let i = 0; i < 20; i++) { const t0 = Date.now(); await p.mouse.move(box[0] + box[2] * 0.5 + i * 12, box[1] + box[3] * 0.5 + i * 4); times.push(Date.now() - t0); }
  await p.mouse.up(); await p.waitForTimeout(2500);
  out.dragMsAvg = Math.round(times.reduce((a, b) => a + b, 0) / times.length);
  out.camAfterDrag = await p.evaluate(() => __globeDebug().cam.n.map(x => +x.toFixed(3)));
  console.error('drag done', Date.now()); await p.screenshot({path: 'out/chk/afterdrag.png', timeout: 120000}); console.error('shot afterdrag ok', Date.now());
  // narrow viewport
  await p.setViewportSize({width: 760, height: 640}); await p.waitForTimeout(2500);
  out.overlaySize = await p.evaluate(() => { const o = document.getElementById('globeover'); return [o.width, o.height, o.clientWidth, o.clientHeight]; });
  console.error('narrow', Date.now()); await p.screenshot({path: 'out/chk/narrow.png', timeout: 120000}); console.error('shot narrow ok', Date.now());
  out.errs = errs;
  console.log(JSON.stringify(out, null, 1));
  await b.close();
})();
