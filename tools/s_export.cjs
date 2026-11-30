module.exports = async (p, out) => {
  await p.setViewportSize({width: 1700, height: 1000});
  await p.click('#tab-pops'); await p.waitForTimeout(800);
  await p.selectOption('#popcountry', 'GER'); await p.waitForTimeout(2500);
  const fs = require('fs');
  for (const [name, setup] of [['ger', null], ['ger_layer', async () => { await p.selectOption('#poplayer', {index: 1}); await p.waitForTimeout(1500); }]]) {
    if (setup) await setup();
    const t0 = Date.now();
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 60000}), p.click('#popexport')]);
    await dl.saveAs(out + '_export_' + name + '.png');
    console.log(name, 'export ms', Date.now() - t0, dl.suggestedFilename());
  }
};
