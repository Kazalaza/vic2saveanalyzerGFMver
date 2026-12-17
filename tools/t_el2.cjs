const fs = require('fs');
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1100});
  const pol = JSON.parse(fs.readFileSync('/tmp/pol.json', 'utf8')).pol;
  const info = await p.evaluate(P => window.__ev(`(() => { const last = DATA.dates[DATA.dates.length-1]; const P = ${JSON.stringify(P)}; const old = Object.keys(P.rows)[0]; P.rows[last] = P.rows[old]; if (last !== old) delete P.rows[old]; DATA.politics = P; for (const k in elMemo) delete elMemo[k]; return JSON.stringify({last, tags: DATA.tags.slice(0,8), people: elPeople('USA', last)}); })()`), pol);
  console.log(info);
  await p.evaluate(() => document.getElementById('tab-country').click()); await p.waitForTimeout(800);
  for (const tag of (process.env.TAGS || 'USA').split(',')) {
    await p.evaluate(t => { window.__ev(`ct.tag=${JSON.stringify(t)}; ctSync&&ctSync(); ctRender()`); }, tag);
    await p.waitForTimeout(500);
    const el = await p.evaluateHandle(() => [...document.querySelectorAll('#ctpage .econ-box')].find(x => /Electorate/.test(x.textContent)));
    await el.asElement().screenshot({path: out + '_c2_' + tag + '.png'});
  }
  // the plate
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  for (const tag of (process.env.PLATES || 'USA').split(',')) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 120000}), p.evaluate(() => document.getElementById('popexport').click())]);
    await dl.saveAs(out + '_plate_' + tag + '.png');
    console.log(tag, 'plate saved', await p.evaluate(() => JSON.stringify(window.__lastAtlas || null)));
  }
};
