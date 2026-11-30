module.exports = async (p, out) => {
  await p.setViewportSize({width: 1700, height: 1000});
  await p.click('#tab-pops'); await p.waitForTimeout(1200);
  for (const [tag, name] of [['GER','ger'],['USA','usa']]) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(3000);
    await p.evaluate(() => document.getElementById('popcountrymap').scrollIntoView({block: 'center'}));
    await p.waitForTimeout(500);
    await p.screenshot({path: out + '_pop_' + name + '.png'});
  }
};
