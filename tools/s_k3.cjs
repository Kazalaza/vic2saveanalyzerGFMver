const { chromium } = require('playwright');
(async () => {
  const [report, out] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1500, height: 950}});
  const errs = [];
  p.on('pageerror', e => errs.push('PE ' + e.message.slice(0, 400)));
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(4000);
  const shot = async (n, full) => { await p.waitForTimeout(700); await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({path: out + n + '.png', fullPage: !!full}); };
  await p.click('#tab-military'); await p.click('#mkviews [data-v=cmd]'); await p.selectOption('#cmtag', 'USA');
  await p.evaluate(() => document.querySelector('#cmtable tbody tr').click()); await p.waitForTimeout(400);
  await p.evaluate(() => document.getElementById('cmdetail').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + '_cmd_detail.png'});
  await p.click('#mkviews [data-v=tech]'); await p.click('#tcbranch [data-b=navy]'); await shot('_tech_navy', true);
  // classic look
  await p.click('#themebtn');
  await p.click('#tab-country'); await shot('_classic_country', true);
  await p.click('#tab-military'); await p.click('#mkviews [data-v=rank]'); await shot('_classic_rank');
  console.log('errors', errs.length ? errs : 'none');
  await b.close();
})();
