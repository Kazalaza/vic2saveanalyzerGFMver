const fs = require('fs');
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const tags = (process.env.TAGS || 'ENG').split(',');
  for (const tag of tags) {
    const has = await p.evaluate(t => [...document.querySelectorAll('#popcountry option')].some(o => o.value === t), tag);
    if (!has) { console.log('no', tag); continue; }
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const t0 = Date.now();
    const r = await p.evaluate(async () => {
      const t = performance.now();
      try {
        const c = await window.__ev('atlasExportDraw()');
        const info = c.__atlas;
        window.__cv = c;
        return {ms: Math.round(performance.now() - t), w: c.width, h: c.height, info: JSON.stringify({rails: info.rails, cities: info.cities, labels: info.labels, st: info.st, kinds: info.lettered.reduce((a, l) => (a[l.kind] = (a[l.kind] || 0) + 1, a), {})})};
      } catch (e) { return {err: e.message + '\n' + (e.stack || '').split('\n').slice(0, 5).join('\n')}; }
    });
    console.log(tag, JSON.stringify(r));
    if (r.err) continue;
    const data = await p.evaluate(() => window.__cv.toDataURL('image/png').split(',')[1]);
    fs.writeFileSync(out + '_' + tag + '.png', Buffer.from(data, 'base64'));
    console.log('saved', out + '_' + tag + '.png', Math.round(data.length * .75 / 1024), 'KB', 'wall', Date.now() - t0);
  }
};
