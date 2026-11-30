// usage: node shot3.js REPORT OUT.png lon lat dist [layer] [date] [WxH]   env VEC=0 -> atlas coast only (no vector windows)
// like shot2.js, but with the tile hosts answered by tools/faketiles.py on 127.0.0.1:8765
const { chromium } = require('playwright');
(async () => {
  const [report, out, lon, lat, d, layer, date, size] = process.argv.slice(2);
  const [vw, vh] = (size || '1300x800').split('x').map(Number);
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:vw,height:vh}, deviceScaleFactor: 1});
  p.on('pageerror', e => console.log('PE', e.message)); p.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) console.log('CE', m.text()); });
  await p.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
  const hdr = {'access-control-allow-origin': '*', 'content-type': 'image/png'};
  const cnt = {ok: 0, bad: 0, abort: 0}; const serve = async (r, path) => { try { const q = await fetch('http://127.0.0.1:8765' + path); const body = Buffer.from(await q.arrayBuffer()); if (q.status !== 200) { cnt.bad++; return r.abort(); } cnt.ok++; r.fulfill({status: 200, headers: hdr, body}); } catch (e) { cnt.abort++; try { r.abort(); } catch (e2) {} } };
  await p.route(/tiles\.maps\.eox\.at/, r => { const u = new URL(r.request().url()); serve(r, `/sat/${u.searchParams.get('TileMatrix')}/${u.searchParams.get('TileCol')}/${u.searchParams.get('TileRow')}`); });
  await p.route(/elevation-tiles-prod\/terrarium/, r => { const m = r.request().url().match(/terrarium\/(\d+)\/(\d+)\/(\d+)\.png/); serve(r, `/ter/${m[1]}/${m[2]}/${m[3]}`); });
  await p.goto('file://' + report); await p.waitForTimeout(1500);
  if (process.env.VEC === '0') await p.evaluate(() => { const g = __globeDebug(); g.CO.failed = true; g.CO.p = Promise.resolve(false); });
  await p.click('#tab-globe');
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); if (await p.evaluate(() => { const g = __globeDebug(); return g.fit.done && g.warpUsed; })) break; }
  await p.evaluate(([layer, date]) => {
    const dn = document.getElementById('g-dn'); if (dn && dn.checked) dn.click();
    for (const id of ['g-nn', 'g-pn', 'g-ct', 'g-rail']) { const c = document.getElementById(id); if (c && c.checked) c.click(); }
    const t = document.getElementById('g-tint'); t.value = 85; t.dispatchEvent(new Event('input', {bubbles: true}));
    if (date) { const s = document.getElementById('globesave'); s.value = date; s.dispatchEvent(new Event('change')); }
    if (layer) { const s = document.getElementById('g-layer'); s.value = layer; s.dispatchEvent(new Event('change')); }
  }, [layer || '', date || '']);
  await p.evaluate(([lon, lat, d]) => { const g = __globeDebug(), R = Math.PI / 180; g.cam.n = g.vecOf(lon * R, lat * R); g.cam.d = d; g.cam.head = 0; g.cam.tilt = 0; g.redraw(); }, [+lon, +lat, +d || 0.9]);
  // wait for the base level and both windows
  let info = null;
  for (let i = 0; i < +(process.env.WAIT || 240); i++) {
    await p.waitForTimeout(1000);
    info = await p.evaluate(() => { const g = __globeDebug(); return {base: g.tiles.baseReady, win: g.tiles.win && [g.tiles.win.z, g.tiles.win.cst], mid: g.tiles.mid && [g.tiles.mid.z, g.tiles.mid.cst], busy: g.tiles.busy}; });
    if (info.base && info.win && info.mid && !info.busy) break;
    if (info.base && +d >= 0.5 && !info.busy) break;
  }
  await p.evaluate(() => { const g = __globeDebug(); g.cam.d *= 1.0001; g.redraw(); }); await p.waitForTimeout(2500);
  console.log('tiles', JSON.stringify(cnt), JSON.stringify(info), await p.evaluate(() => ({status: document.getElementById('g-status').textContent, d: __globeDebug().cam.d, sat: __globeDebug().S.sat, fails: __globeDebug().tiles.failed, co: !!__globeDebug().CO.land, coFailed: __globeDebug().CO.failed, ms: JSON.stringify(__globeDebug().CO.ms)})));
  await p.screenshot({path: out});
  await b.close();
})();
