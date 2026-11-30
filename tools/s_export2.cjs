module.exports = async (p, out) => {
  await p.setViewportSize({width: 1700, height: 1000});
  await p.click('#tab-pops'); await p.waitForTimeout(800);
  for (const [tag, opts] of [['USA', ['#popcities', '#popstatenames']], ['HOL', ['#popcities']], ['ENG', []]]) {
    const has = await p.evaluate(t => [...document.querySelectorAll('#popcountry option')].some(o => o.value === t), tag);
    if (!has) { console.log('no', tag); continue; }
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    for (const o of opts) { if ((await p.getAttribute(o, 'aria-pressed')) !== 'true') await p.click(o); }
    await p.waitForTimeout(800);
    const t0 = Date.now();
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 60000}), p.click('#popexport')]);
    await dl.saveAs(out + '_exp_' + tag + '.png');
    console.log(tag, Date.now() - t0, 'ms');
  }
};
