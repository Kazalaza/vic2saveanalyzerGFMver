// first open fits and saves, second open (same browser profile) must restore the fit without fitting again
const { chromium } = require('playwright'); const fs = require('fs'); const os = require('os'); const path = require('path');
(async () => {
  const report = process.argv[2], dir = fs.mkdtempSync(path.join(os.tmpdir(), 'prof-'));
  const ctx = await chromium.launchPersistentContext(dir, {args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--use-gl=angle'], viewport:{width:1400,height:800}});
  const errs = [];
  const open = async tag => {
    const p = await ctx.newPage(); p.on('pageerror', e => errs.push(tag + ' ' + e.message));
    await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
    await p.goto('file://' + report); await p.waitForTimeout(2000); await p.click('#tab-globe'); const t0 = Date.now(); let st;
    for (let i = 0; i < 1200; i++) { await p.waitForTimeout(250); st = await p.evaluate(() => { const g = __globeDebug(); return {done: g.fit.done, used: g.warpUsed, anchors: g.fit.anchors, score: g.fit.score}; }); if (st.done && st.used) break; }
    return {p, st, secs: (Date.now() - t0) / 1000};
  };
  const a = await open('first'); await a.p.waitForTimeout(4000);
  const A1 = await a.p.evaluate(() => { const g = __globeDebug(); let s = 0; for (let i = 0; i < g.warp.length; i += 997) s += g.warp[i]; return s; });
  const keys = await a.p.evaluate(() => Object.keys(localStorage).filter(k => /globeFit/.test(k)).map(k => k + ':' + (localStorage.getItem(k) || '').length));
  await a.p.close();
  const b = await open('second');
  const A2 = await b.p.evaluate(() => { const g = __globeDebug(); let s = 0; for (let i = 0; i < g.warp.length; i += 997) s += g.warp[i]; return s; });
  await b.p.screenshot({path: 'out/ui_globe.png'});
  console.log('first fit', a.secs.toFixed(1), 's anchors', JSON.stringify(a.st.anchors), '| stored', keys.join(' '));
  console.log('second open', b.secs.toFixed(1), 's', 'anchors on restore', JSON.stringify(b.st.anchors), '| warp checksum', A1.toFixed(5), A2.toFixed(5), 'diff', Math.abs(A1 - A2).toExponential(2));
  console.log('page errors', JSON.stringify(errs)); await ctx.close();
})();
