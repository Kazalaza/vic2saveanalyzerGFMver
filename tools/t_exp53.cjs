module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const info = await p.evaluate(() => ({title: document.getElementById('popexport').title, label: document.getElementById('popexport').textContent.trim(), hasAtlas: 1}));
  console.log('button', JSON.stringify(info));
  // 1. the real flow
  for (const tag of ['USA', 'LUX']) {
    const has = await p.evaluate(t => [...document.querySelectorAll('#popcountry option')].some(o => o.value === t), tag);
    if (!has) { console.log('no', tag); continue; }
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const t0 = Date.now();
    const labels = [];
    const poll = setInterval(() => p.evaluate(() => document.getElementById('popexport').textContent.trim()).then(l => { if (!labels.length || labels[labels.length - 1] !== l) labels.push(l); }).catch(() => {}), 60);
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 90000}), p.evaluate(() => document.getElementById('popexport').click())]);
    clearInterval(poll);
    await dl.saveAs(out + '_dl_' + tag + '.png');
    await p.waitForTimeout(400);
    const after = await p.evaluate(() => ({l: document.getElementById('popexport').textContent.trim(), dis: document.getElementById('popexport').disabled}));
    console.log(tag, 'name:', dl.suggestedFilename(), (Date.now() - t0) + 'ms', 'labels:', JSON.stringify(labels), 'after:', JSON.stringify(after));
  }
  // 2. the fallback: the atlas throws, the old exporter must still deliver (uniform colour)
  console.log('typeof atlas', await p.evaluate(() => window.__ev('typeof atlasExportDraw')));
  await p.evaluate(() => window.__ev('atlasExportDraw = function () { throw new Error("forced"); }'));
  await p.selectOption('#popcountry', 'USA'); await p.waitForTimeout(1500);
  const [dl2] = await Promise.all([p.waitForEvent('download', {timeout: 90000}), p.evaluate(() => document.getElementById('popexport').click())]);
  await dl2.saveAs(out + '_fallback.png');
  console.log('fallback name:', dl2.suggestedFilename());
};
