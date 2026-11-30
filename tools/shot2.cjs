// usage: node shot2.cjs REPORT OUT script.js  -- runs a JS file of steps: exports async (p) => {...}
const { chromium } = require('playwright');
(async () => {
  const [report, out, script] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1500, height: 950}, deviceScaleFactor: 1});
  p.on('pageerror', e => console.log('PE', e.message.slice(0, 300)));
  p.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) console.log('CE', m.text().slice(0, 200)); });
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(3000);
  await require(script)(p, out);
  await b.close();
})();
