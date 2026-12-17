const fs = require('fs');
const dim = f => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const sw = (process.env.SW || '').split(',').filter(Boolean);       // buttons to click off before exporting
  for (const id of sw) await p.click('#' + id);
  for (const tag of (process.env.PLATES || 'USA').split(',')) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const t0 = Date.now();
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 180000}), p.evaluate(() => document.getElementById('popexport').click())]);
    await dl.saveAs(out + '_' + tag + '.png');
    console.log(tag, (Date.now() - t0) + 'ms', JSON.stringify(dim(out + '_' + tag + '.png')), 'switches off:', sw.join(',') || 'none');
  }
};
