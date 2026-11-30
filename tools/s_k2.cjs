const { chromium } = require('playwright');
(async () => {
  const [report, out] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1500, height: 950}});
  const errs = [];
  p.on('pageerror', e => errs.push('PE ' + e.message.slice(0, 400)));
  p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push('CE ' + m.text().slice(0, 300)); });
  await p.route(/fonts\.(googleapis|gstatic)|tiles\.maps\.eox|elevation-tiles/, r => r.abort());
  await p.goto('file://' + report); await p.waitForTimeout(4000);
  const shot = async (n, full) => { await p.waitForTimeout(700); await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({path: out + n + '.png', fullPage: !!full}); };
  const T = async (label, fn) => { try { const r = await fn(); console.log('OK ', label, r === undefined ? '' : JSON.stringify(r)); } catch (e) { console.log('ERR', label, e.message.slice(0, 200)); } };
  // 1 countries: switch nation, date, not-present
  await p.click('#tab-country');
  await T('pick UK', async () => { await p.selectOption('#cttag', 'ENG'); await p.waitForTimeout(500); return await p.evaluate(() => [document.querySelector('#ctpage h2').textContent, document.querySelectorAll('#ctpage .ib').length, document.querySelector('.ct-badges').textContent]); });
  await shot('_uk', true);
  await T('step to previous save', async () => { await p.click('#ctprev'); await p.waitForTimeout(400); return await p.evaluate(() => document.getElementById('ctsave').value); });
  await T('pick date 1840.1.1', async () => { await p.selectOption('#ctsave', '1840.1.1'); await p.waitForTimeout(400); return await p.evaluate(() => document.querySelector('#ctpage .ct-tiles').textContent.slice(0, 200)); });
  await T('nation absent at date', async () => { await p.selectOption('#cttag', 'GER'); await p.waitForTimeout(400); return await p.evaluate(() => document.getElementById('ctpage').textContent.slice(0, 300)); });
  await T('click a chart', async () => { await p.selectOption('#cttag', 'FRA'); await p.waitForTimeout(300); await p.evaluate(() => { const r = document.querySelectorAll('.ct-hit'); r[r.length - 3].dispatchEvent(new MouseEvent('click', {bubbles: true})); }); return await p.evaluate(() => document.getElementById('ctsave').value); });
  await T('jump: economy', async () => { await p.evaluate(() => [...document.querySelectorAll('.ct-jumps button')].find(b => b.textContent === 'Economy').click()); await p.waitForTimeout(800); return await p.evaluate(() => [document.querySelector('#panel-economy h2, #econpage h2')?.textContent, document.querySelector('.military-country-header h2')?.textContent]); });
  await shot('_jump_econ');
  await T('econ back-link to country page', async () => { await p.evaluate(() => [...document.querySelectorAll('.military-country-header button')].find(b => /Country page/.test(b.textContent)).click()); await p.waitForTimeout(500); return await p.evaluate(() => document.getElementById('ctwho').textContent); });
  await T('jump: military dossier', async () => { await p.evaluate(() => [...document.querySelectorAll('.ct-jumps button')].find(b => b.textContent === 'Military').click()); await p.waitForTimeout(800); return await p.evaluate(() => [document.querySelector('#military-country h2')?.textContent, !document.getElementById('military-country').hidden]); });
  await shot('_jump_mil');
  await T('mil dossier back-link', async () => { await p.evaluate(() => [...document.querySelectorAll('#military-country button')].find(b => /Country page/.test(b.textContent)).click()); await p.waitForTimeout(400); return await p.evaluate(() => document.getElementById('ctwho').textContent); });
  await T('jump: tech', async () => { await p.evaluate(() => [...document.querySelectorAll('.ct-jumps button')].find(b => b.textContent === 'Technology').click()); await p.waitForTimeout(800); return await p.evaluate(() => [document.getElementById('techtag').value, document.getElementById('techsave').value]); });
  await T('jump: population', async () => { await p.click('#tab-country'); await p.evaluate(() => [...document.querySelectorAll('.ct-jumps button')].find(b => b.textContent === 'Population map').click()); await p.waitForTimeout(1500); return await p.evaluate(() => document.getElementById('tab-pops').getAttribute('aria-selected')); });
  await T('jump: trends', async () => { await p.click('#tab-country'); await p.evaluate(() => [...document.querySelectorAll('.ct-jumps button')].find(b => b.textContent === 'Trends').click()); await p.waitForTimeout(800); return await p.evaluate(() => document.getElementById('tab-compare').getAttribute('aria-selected')); });
  // 2 military
  await p.click('#tab-military');
  await T('ledger still there', async () => { await p.click('#mkviews [data-v=ledger]'); return await p.evaluate(() => !document.getElementById('miloverview').hidden && document.querySelectorAll('#miltable tbody tr').length); });
  await p.click('#mkviews [data-v=rank]');
  for (const m of ['men', 'brigades', 'per1000', 'pool', 'poolShare', 'potential', 'strength', 'armyTechs'])
    await T('metric ' + m, async () => { await p.selectOption('#rkmetric', m); return await p.evaluate(() => document.querySelectorAll('#rkchartsvg g').length + ' bars; first: ' + (document.querySelector('#rkchartsvg g text:last-child')?.textContent)); });
  await T('sort by per1000 then # flips', async () => {
    await p.evaluate(() => { const b = [...document.querySelectorAll('#rktable th button')].find(x => /Soldiers per 1,000/.test(x.textContent)); b.click(); });
    const a = await p.evaluate(() => [...document.querySelectorAll('#rktable tbody tr')].slice(0, 3).map(r => r.cells[0].textContent + ' ' + r.cells[1].textContent.trim().slice(0, 16)));
    await p.evaluate(() => [...document.querySelectorAll('#rktable th button')].find(x => x.textContent.trim().startsWith('#')).click());
    const b2 = await p.evaluate(() => [...document.querySelectorAll('#rktable tbody tr')].slice(0, 3).map(r => r.cells[0].textContent + ' ' + r.cells[1].textContent.trim().slice(0, 16)));
    return {a, b2}; });
  await T('filter', async () => { await p.fill('#rkfind', 'prus'); await p.waitForTimeout(300); const n = await p.evaluate(() => document.querySelectorAll('#rktable tbody tr').length); await p.fill('#rkfind', ''); return n; });
  await p.click('#rkchart [data-c=comp]');
  await T('share toggle', async () => { await p.click('#rkshare [data-s=share]'); await p.waitForTimeout(300); return await p.evaluate(() => document.getElementById('rklegend').children.length + ' legend chips'); });
  await shot('_comp_share', true);
  await p.click('#rkchart [data-c=bars]'); await p.click('#rkbranch [data-b=navy]');
  for (const m of ['ships', 'power', 'design', 'heavy', 'shipsPerM', 'bases', 'navyTechs'])
    await T('navy metric ' + m, async () => { await p.selectOption('#rkmetric', m); return await p.evaluate(() => document.querySelectorAll('#rkchartsvg g').length + ' bars'); });
  await p.selectOption('#rkmetric', 'power'); await shot('_navy_power');
  await p.click('#rkchart [data-c=comp]'); await shot('_navy_comp');
  await T('save change', async () => { await p.selectOption('#rksave', '1850.1.1'); await p.waitForTimeout(400); return await p.evaluate(() => document.getElementById('rkstrip').textContent.slice(0, 120)); });
  // commanders
  await p.click('#mkviews [data-v=cmd]');
  await T('admirals', async () => { await p.click('#cmbranch [data-b=sea]'); await p.waitForTimeout(300); return await p.evaluate(() => document.querySelectorAll('#cmtable tbody tr').length + ' admirals'); });
  await T('nation filter', async () => { await p.click('#cmbranch [data-b=land]'); await p.selectOption('#cmsave', '1873.1.1'); await p.selectOption('#cmtag', 'USA'); await p.waitForTimeout(300); return await p.evaluate(() => document.querySelectorAll('#cmtable tbody tr').length); });
  await T('open commander', async () => { await p.evaluate(() => document.querySelector('#cmtable tbody tr').click()); await p.waitForTimeout(400); return await p.evaluate(() => document.querySelectorAll('#cmdetail tbody tr').length + ' battles'); });
  await shot('_cmd_open', true);
  // tech
  await p.click('#mkviews [data-v=tech]');
  await T('navy techs', async () => { await p.click('#tcbranch [data-b=navy]'); await p.waitForTimeout(300); return await p.evaluate(() => document.querySelector('#tcsummary table tbody tr:last-child').textContent.slice(0, 100)); });
  await shot('_tech_navy', true);
  await T('tech save change', async () => { await p.selectOption('#tcsave', '1850.1.1'); await p.waitForTimeout(400); return await p.evaluate(() => document.querySelectorAll('#tcmatrix tbody tr').length); });
  console.log('page errors:', errs.length ? errs : 'none');
  await b.close();
})();
