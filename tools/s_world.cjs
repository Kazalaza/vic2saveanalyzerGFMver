module.exports = async (p, out) => {
  await p.click('#tab-nations'); await p.waitForTimeout(1500);
  const opts = await p.evaluate(() => [...document.querySelectorAll('#maplayer option')].map(o => o.value + '=' + o.textContent).slice(0, 12));
  console.log(opts.join(' | '));
  await p.selectOption('#maplayer', 'e:gdp'); await p.waitForTimeout(2500);
  await p.screenshot({path: out + '_world_gdp.png'});
  await p.selectOption('#maplayer', 'e:gdppc'); await p.waitForTimeout(2500);
  await p.screenshot({path: out + '_world_gdppc.png'});
};
