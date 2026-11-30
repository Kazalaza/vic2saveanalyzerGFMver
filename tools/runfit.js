// usage: node runfit.js REPORT TAG [cfgJSON] [hold]   -> out/anch_TAG.json
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [report, tag, cfg, hold] = process.argv.slice(2);
  const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle']});
  const p = await b.newPage({viewport:{width:1200,height:700}});
  p.on('pageerror', e => console.log('PE', e.message));
  p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|ERR_FAILED/.test(m.text())) console.log('CE', m.text()); });
  await p.addInitScript(([cfg, hold]) => { if (cfg) window.__ANCH = JSON.parse(cfg); if (hold) window.__ANCH_HOLD = true; }, [cfg || '', hold || '']);
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(2000); await p.click('#tab-globe');
  const t0 = Date.now(); let st;
  for (let i = 0; i < 1200; i++) { await p.waitForTimeout(500); st = await p.evaluate(() => { const g = __globeDebug(); return {done: g.fit.done, used: g.warpUsed, score: g.fit.score, before: g.fit.before, anchors: g.fit.anchors, S: g.S}; }); if (st.done && st.used) break; }
  const secs = (Date.now() - t0) / 1000;
  await p.waitForTimeout(3000);
  fs.mkdirSync('out', {recursive: true});
  const A = await p.evaluate(() => __globeDebug().anchors(4, 150));
  fs.writeFileSync('out/anch_' + tag + '.json', JSON.stringify({st, secs, A}));
  const dump = await p.evaluate(() => { const g = __globeDebug(); return Array.from(g.warp.slice(0)).length; });
  console.log(tag, 'secs', secs.toFixed(1), 'score', st.score && st.score.toFixed(4), 'before', st.before && st.before.toFixed(4), 'anchors', JSON.stringify(st.anchors), 'S', JSON.stringify({lat0: st.S.lat0, lat1: st.S.lat1, lon: st.S.lon, proj: st.S.proj}));
  await b.close();
})();
