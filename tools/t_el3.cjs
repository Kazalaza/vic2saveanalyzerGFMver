const fs = require('fs');
const dim = f => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1100});
  const exp = async name => { const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 120000}), p.evaluate(() => document.getElementById('popexport').click())]); await dl.saveAs(out + name); return dim(out + name); };
  // 1. an old report: no politics at all
  await p.evaluate(() => document.getElementById('tab-country').click()); await p.waitForTimeout(600);
  await p.evaluate(() => window.__ev(`ct.tag='USA'; ctSync&&ctSync(); ctRender()`)); await p.waitForTimeout(400);
  console.log('old report card:', await p.evaluate(() => { const b = [...document.querySelectorAll('#ctpage .econ-box')].find(x => /Electorate/.test(x.textContent)); return b ? b.innerText.replace(/\n/g, ' | ') : 'NO CARD'; }));
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  await p.selectOption('#popcountry', 'USA'); await p.waitForTimeout(2200);
  console.log('old report plate', JSON.stringify(await exp('_old.png')));
  // 2. politics present
  const pol = JSON.parse(fs.readFileSync('/tmp/pol.json', 'utf8')).pol;
  await p.evaluate(P => window.__ev(`(() => { const last = DATA.dates[DATA.dates.length-1]; const P = ${JSON.stringify(P)}; const old = Object.keys(P.rows)[0]; P.rows[last] = P.rows[old]; if (last !== old) delete P.rows[old]; DATA.politics = P; })()`), pol);
  console.log('vote on  ', JSON.stringify(await exp('_on.png')));
  await p.click('#popvote'); await p.waitForTimeout(1500);
  console.log('switch', await p.evaluate(() => document.getElementById('popvote').getAttribute('aria-pressed') + ' ' + localStorage.getItem('popVote')));
  console.log('vote off ', JSON.stringify(await exp('_off.png')));
  await p.click('#popvote'); await p.waitForTimeout(1500);
  // 3. a nation the politics rows do not hold
  await p.selectOption('#popcountry', 'LUX'); await p.waitForTimeout(2200);
  const has = await p.evaluate(() => window.__ev(`!!elFor('LUX', DATA.dates[DATA.dates.length-1])`));
  console.log('LUX has politics row:', has, JSON.stringify(await exp('_lux.png')));
};
