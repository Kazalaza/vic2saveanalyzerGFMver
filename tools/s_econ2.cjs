module.exports = async (p, out) => {
  await p.click('#tab-economy'); await p.waitForTimeout(1200);
  await p.click('#econunits button[data-unit=game]'); await p.waitForTimeout(500);
  await p.screenshot({path: out + '_game_table.png'});
  await p.click('#econviews button[data-view=bars]'); await p.waitForTimeout(500);
  await p.selectOption('#econmetric', 'pc'); await p.waitForTimeout(600);
  await p.screenshot({path: out + '_game_bars_pc.png'});
  await p.click('#econunits button[data-unit=usd]'); await p.click('#econviews button[data-view=table]'); await p.waitForTimeout(500);
  await p.click('#econtable tbody tr.strength-row'); await p.waitForTimeout(1200);
  await p.screenshot({path: out + '_country.png', fullPage: true});
  const txt = await p.evaluate(() => document.getElementById('econhowbody').innerHTML);
  console.log('howbody:', txt.slice(0,400));
};
