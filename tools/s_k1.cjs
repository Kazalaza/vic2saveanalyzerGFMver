// usage: node s_k1.cjs REPORT OUTPREFIX  -- opens Countries + the new Military views, logs errors, screenshots
const { chromium } = require('playwright');
(async () => {
  const [report, out] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1500, height: 950}});
  p.on('pageerror', e => console.log('PE', e.message.slice(0, 400)));
  p.on('console', m => { if (m.type() === 'error') console.log('CE', m.text().slice(0, 300)); });
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(4000);
  const shot = async n => { await p.waitForTimeout(900); await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({path: out + n + '.png', fullPage: false}); };
  await p.click('#tab-country'); await shot('_country');
  await p.screenshot({path: out + '_country_full.png', fullPage: true});
  await p.click('#tab-military'); await p.click('#mkviews [data-v=rank]'); await shot('_rank_army');
  await p.click('#rkchart [data-c=comp]'); await shot('_rank_comp');
  await p.click('#rkbranch [data-b=navy]'); await shot('_rank_navy');
  await p.click('#mkviews [data-v=cmd]'); await shot('_cmd');
  await p.click('#mkviews [data-v=tech]'); await shot('_tech');
  await b.close();
})();
