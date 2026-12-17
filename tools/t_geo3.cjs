module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  await p.click('.navgroup:has-text("World")'); await p.click('#tab-geo'); await p.waitForTimeout(900);
  const sel = await ev(() => [...document.querySelectorAll('#geobar select')].map(s => ({opts: [...s.options].map(o => o.value + '=' + o.text).slice(0, 5), n: s.options.length})));
  console.log(JSON.stringify(sel));
  await ev("geo.date = '1860.1.1'; geoDraw();"); await p.waitForTimeout(600);
  const counts = async () => ev(() => ({nodes: document.querySelectorAll('.geo-node').length, edges: document.querySelectorAll('.geo-edge').length}));
  // all four spans
  const spanSel = await p.$('#geobar select[aria-label="How far back wars count"]');
  for (const v of ['0', '5', '15', '-1']) { await spanSel.selectOption(v); await p.waitForTimeout(700); console.log('span', v, JSON.stringify(await counts())); }
  // legend toggles
  const keys = await p.$$('.geo-key');
  console.log('legend buttons', keys.length);
  for (let i = 0; i < keys.length; i++) { await (await p.$$('.geo-key'))[i].click(); await p.waitForTimeout(400); console.log('toggle', i, 'off', JSON.stringify(await counts())); await (await p.$$('.geo-key'))[i].click(); await p.waitForTimeout(400); }
  // select a nation by clicking a node
  const node = await p.$('.geo-node'); const box = await node.boundingBox();
  await p.mouse.click(box.x + box.width / 2, box.y + box.height / 2); await p.waitForTimeout(800);
  console.log('after click', JSON.stringify(await counts()), await ev(() => (document.querySelector('.geo-selhead h3') || {}).textContent));
  await shot('_geo_sel');
  // drag a node
  const n2 = await p.$('.geo-node'); const b2 = await n2.boundingBox();
  const before = await ev(() => { const n = document.querySelector('.geo-node'); return n.getAttribute('transform') || (n.querySelector('circle') || {}).getAttribute && n.querySelector('circle').getAttribute('cx'); });
  await p.mouse.move(b2.x + b2.width / 2, b2.y + b2.height / 2); await p.mouse.down(); await p.mouse.move(b2.x + 120, b2.y + 80, {steps: 6}); await p.mouse.up(); await p.waitForTimeout(400);
  const after = await ev(() => { const n = document.querySelector('.geo-node'); return n.getAttribute('transform') || (n.querySelector('circle') || {}).getAttribute && n.querySelector('circle').getAttribute('cx'); });
  console.log('drag moved:', before !== after, before, '->', after);
};
