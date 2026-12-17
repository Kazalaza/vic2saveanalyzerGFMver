// node extractfit.js REPORT OUT.json  -> the map-to-Earth fit the old globe engine found for this report's map
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [report, out] = process.argv.slice(2);
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:1200,height:700}});
  p.on('pageerror', e => console.log('PE', e.message));
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(2000); await p.click('#tab-globe');
  const t0 = Date.now(); let st;
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); st = await p.evaluate(() => { const g = __globeDebug(); return {done: g.fit.done, used: g.warpUsed, score: g.fit.score}; }); if (st.done && st.used) break; }
  console.log('fit after', ((Date.now() - t0) / 1000).toFixed(1), 's', JSON.stringify(st));
  await p.waitForTimeout(2000);
  const o = await p.evaluate(() => {
    const g = __globeDebug(), w = g.warp, S = g.S;
    const u8 = new Uint8Array(w.buffer, w.byteOffset, w.byteLength);
    let s = ''; for (let i = 0; i < u8.length; i += 8192) s += String.fromCharCode.apply(null, u8.subarray(i, i + 8192));
    return {lat0: S.lat0, lat1: S.lat1, lon: S.lon, proj: S.proj, ww: 1440, wh: 720, w: g.MAP.w, h: g.MAP.h, padT: 0.10, padB: 0.12, f32: btoa(s)};
  });
  fs.writeFileSync(out, JSON.stringify(o)); console.log('wrote', out, o.f32.length, JSON.stringify({lat0: o.lat0, lat1: o.lat1, lon: o.lon, proj: o.proj}));
  await b.close();
})();
