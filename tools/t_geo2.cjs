module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), code);
  await p.click('.navgroup[data-g="0"]'); await p.click('#tab-geo'); await p.waitForTimeout(500);
  await ev("geo.span = -1; geo.date = '1873.1.1'; geo.tag = null; geoDraw();");
  await p.waitForTimeout(700);
  await p.evaluate(() => document.querySelector('.geo-fig').scrollIntoView({block: 'start'}));
  await p.waitForTimeout(300); await p.screenshot({path: '/tmp/n1_geo_full.png'});
};
