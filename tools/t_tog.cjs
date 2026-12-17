module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const st = () => p.evaluate(() => ['popstatenames', 'popcname', 'popnames', 'popseas', 'popcities'].map(i => i + '=' + document.getElementById(i).getAttribute('aria-pressed')).join(' '));
  console.log('defaults', await st());
  const dl = async (tag, name) => {
    const [d] = await Promise.all([p.waitForEvent('download', {timeout: 120000}), p.evaluate(() => document.getElementById('popexport').click())]);
    await d.saveAs(out + '_' + name + '.png');
    console.log(tag, name, d.suggestedFilename(), await p.evaluate(() => JSON.stringify(window.__atlasKinds || null)));
  };
  for (const tag of ['LUX', 'CHL']) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    await dl(tag, tag + '_all_on');
    // everything off but the sea names
    for (const id of ['popstatenames', 'popcname', 'popnames']) await p.evaluate(i => document.getElementById(i).click(), id);
    await p.waitForTimeout(800);
    console.log(tag, 'after clicks', await st());
    await dl(tag, tag + '_seas_only');
    await p.evaluate(() => document.getElementById('popseas').click());
    await p.waitForTimeout(500);
    await dl(tag, tag + '_none');
    // restore
    for (const id of ['popstatenames', 'popcname', 'popnames', 'popseas']) await p.evaluate(i => { const b = document.getElementById(i); if (b.getAttribute('aria-pressed') !== 'true') b.click(); }, id);
    await p.waitForTimeout(500);
    console.log(tag, 'restored', await st());
  }
};
