const { chromium } = require('playwright');
(async () => {
  const [report, out] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1500, height: 950}});
  const errs = [];
  p.on('pageerror', e => errs.push('PE ' + e.message.slice(0, 400)));
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(4000);
  for (const t of ['nations', 'country', 'compare', 'pops', 'military', 'wars', 'tech', 'economy', 'market']) {
    await p.click('#tab-' + t); await p.waitForTimeout(1200);
    const vis = await p.evaluate(t => { const pn = document.querySelector('[role=tabpanel]:not([hidden])'); return pn ? pn.id + ' ' + pn.getBoundingClientRect().height : 'none'; }, t);
    console.log(t, vis);
  }
  await p.click('#tab-country'); await p.selectOption('#cttag', 'QNG'); await p.waitForTimeout(500);
  await p.screenshot({path: out + '_qng.png'});
  await p.evaluate(() => document.querySelector('.mini-wars')?.scrollIntoView({block: 'center'})); await p.waitForTimeout(300);
  await p.screenshot({path: out + '_wars.png'});
  await p.click('#tab-military'); await p.click('#mkviews [data-v=tech]'); await p.click('#tcbranch [data-b=navy]'); await p.waitForTimeout(500);
  await p.evaluate(() => document.getElementById('tcmatrix').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + '_techmatrix.png'});
  console.log('errors', errs.length ? errs : 'none');
  await b.close();
})();
