module.exports = async (p, shot) => {
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  console.log(await p.evaluate(() => [...document.getElementById('popcountry').options].map(o => o.value).slice(0, 60).join(' ')));
};
