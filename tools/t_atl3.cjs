const fs = require('fs');
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const scen = JSON.parse(process.env.SCEN);
  for (const sc of scen) {
    // reset
    await p.evaluate(() => { window.__ev("populationAllLand=false;populationRegion='';popLayer='';popResetView()"); });
    await p.selectOption('#popcountry', sc.tag); await p.waitForTimeout(1800);
    if (sc.date) { await p.evaluate(d => { const s = document.getElementById('popsave'); const o = [...s.options].find(x => x.value === d || x.textContent.includes(d)); if (o) { s.value = o.value; s.dispatchEvent(new Event('change')); } }, sc.date); await p.waitForTimeout(1500); }
    if (sc.layer !== undefined) {
      const vals = await p.evaluate(() => [...document.getElementById('poplayer').options].map(o => o.value));
      if (sc.layer === 'list') console.log('layers', vals.join(','));
      else { await p.selectOption('#poplayer', sc.layer); await p.waitForTimeout(1200); }
    }
    if (sc.region) { await p.selectOption('#popregion', {index: sc.region}); await p.waitForTimeout(1500); }
    if (sc.allland) { await p.evaluate(() => window.__ev('populationAllLand=true;populationRegion="";popResetView();refreshPopulation()')); await p.waitForTimeout(2500); }
    if (sc.zoom) { await p.evaluate(z => window.__ev('popSetView(' + z + ',0,0,true)'), sc.zoom); await p.waitForTimeout(1200); }
    const info = await p.evaluate(() => window.__ev('popSave.value+" zoom="+popZoom+" layer="+popLayer+" region="+populationRegion+" all="+populationAllLand'));
    const r = await p.evaluate(async () => {
      const t = performance.now();
      try {
        const c = await window.__ev('atlasExportDraw()');
        window.__cv = c; const i = c.__atlas;
        return {ms: Math.round(performance.now() - t), w: c.width, h: c.height, rails: i.rails, cities: i.cities, labels: i.labels, st: i.st, strip: i.strip, corner: i.corner};
      } catch (e) { return {err: e.message + '\n' + (e.stack || '').split('\n').slice(0, 6).join('\n')}; }
    });
    console.log(sc.name, info, JSON.stringify(r));
    if (r.err) continue;
    const data = await p.evaluate(() => window.__cv.toDataURL('image/png').split(',')[1]);
    fs.writeFileSync(out + '_' + sc.name + '.png', Buffer.from(data, 'base64'));
  }
};
