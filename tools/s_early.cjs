module.exports = async (p, out) => {
  await p.click('#tab-economy'); await p.waitForTimeout(800);
  const n = await p.evaluate(() => document.querySelectorAll('#econsave option').length);
  console.log('save options', n);
  await p.selectOption('#econsave', {index: 0}); await p.waitForTimeout(900);
  console.log('note:', (await p.evaluate(() => document.getElementById('econhowbody').textContent)).slice(0, 330));
  await p.screenshot({path: out + '_early_table.png'});
  await p.click('#econviews button[data-view=pie]'); await p.waitForTimeout(600);
  await p.screenshot({path: out + '_early_pie.png'});
};
