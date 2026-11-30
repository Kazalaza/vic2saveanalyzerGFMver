// usage: node shot.cjs REPORT OUT_PREFIX tab[,tab...]   (tabs: nations pops economy ...)
const { chromium } = require('playwright');
(async () => {
  const [report, out, tabs] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1500, height: 950}});
  p.on('pageerror', e => console.log('PE', e.message.slice(0, 300)));
  p.on('console', m => { if (m.type() === 'error') console.log('CE', m.text().slice(0, 200)); });
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(3500);
  for (const t of tabs.split(',')) { await p.click('#tab-' + t); await p.waitForTimeout(2500); await p.screenshot({path: out + '_' + t + '.png'}); }
  await b.close();
})();
