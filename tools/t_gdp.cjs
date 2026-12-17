const fs = require('fs');
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  const lay = await p.evaluate(() => [...document.querySelectorAll('#maplayer option')].map(o => o.textContent));
  console.log('world map layers:', lay.filter(x => /utput|GDP/.test(x)).join(' | '));
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  await p.selectOption('#popcountry', 'USA'); await p.waitForTimeout(2200);
  const pl = await p.evaluate(() => [...document.querySelectorAll('#poplayer option')].map(o => o.value + '=' + o.textContent));
  console.log('country map layers with GDP/output:', pl.filter(x => /utput|GDP/.test(x)).join(' | '));
  for (const key of ['p:gdp', 'p:gdppc']) {
    await p.selectOption('#poplayer', key); await p.waitForTimeout(1800);
    const info = await p.evaluate(() => { const l = document.getElementById('popmaplegend'); return l ? l.innerText.replace(/\n+/g, ' | ').slice(0, 300) : 'no legend'; });
    console.log(key, 'legend:', info);
    await p.locator('#popmapbox').screenshot({path: out + '_' + key.replace(':', '') + '.png'});
    const chk = await p.evaluate(k => window.__ev(`(() => { const d = DATA.dates[DATA.dates.length-1]; const so = mapStateOutput(d); const eco = econData(d); const sums = new Map(); const seen = new Set(); for (const e of so.values()) { if (seen.has(e)) continue; seen.add(e); } let usa = 0, ppl = 0; const own = mapOwners[d].own, idx = MAP.tags.indexOf('USA'); const states = new Set(); for (const [pid, e] of so) if (own.get(pid) === idx) states.add(e); for (const e of states) { usa += e.gdp; ppl += e.pop; } const r = eco.byTag.get('USA'); return JSON.stringify({sumStates: Math.round(usa), nation: Math.round(r.gdp), peopleStates: ppl, peopleNation: r.pop, ratio: usa / r.gdp}); })()`), key);
    console.log(key, 'consistency:', chk);
  }
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 180000}), p.evaluate(() => document.getElementById('popexport').click())]);
  await dl.saveAs(out + '_plate_gdppc.png'); console.log('plate saved');
};
