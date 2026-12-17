module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  await p.click('.navgroup[data-g="0"]'); await p.click('#tab-geo'); await p.waitForTimeout(800);
  console.log(await ev(() => ({h: document.getElementById('geobody').scrollHeight, nodes: document.querySelectorAll('.geo-node').length, edges: document.querySelectorAll('.geo-edge').length, txt: document.getElementById('geobody').innerText.slice(0, 260).replace(/\n+/g, ' | ')})));
  await shot('_geo_a');
  await ev(() => { geo.span = 15; geo.date = '1855.1.1'; geo.tag = 'ENG'; geoDraw(); });
  await p.waitForTimeout(600);
  console.log(await ev(() => ({nodes: document.querySelectorAll('.geo-node').length, edges: document.querySelectorAll('.geo-edge').length, side: document.querySelector('.geo-side').innerText.slice(0, 300).replace(/\n+/g, ' | ')})));
  await shot('_geo_b');
  await ev(() => { geo.span = -1; geo.date = '1873.1.1'; geo.tag = null; geo.show = 'all'; geoDraw(); });
  await p.waitForTimeout(800);
  console.log(await ev(() => ({nodes: document.querySelectorAll('.geo-node').length, edges: document.querySelectorAll('.geo-edge').length})));
  await shot('_geo_c');
};
