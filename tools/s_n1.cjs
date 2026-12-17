const { chromium } = require('playwright');
(async () => {
  const [report, out, ...rest] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1500, height: 950}});
  p.on('pageerror', e => console.log('PE', e.message.slice(0, 500)));
  p.on('console', m => { if (m.type() === 'error') console.log('CE', m.text().slice(0, 300)); });
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(4500);
  global.p = p; global.out = out;
  const shot = async n => { await p.waitForTimeout(700); await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({path: out + n + '.png'}); };
  const script = require(rest[0]);
  await script(p, shot);
  await b.close();
})();
