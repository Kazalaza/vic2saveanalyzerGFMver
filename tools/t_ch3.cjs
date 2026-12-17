module.exports = async (p, shot) => {
  await p.click('#tab-chronicle'); await p.waitForTimeout(1500);
  await p.evaluate(() => document.querySelector('.ch-then').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + 'ch_then.png'});
  await p.click('#chbar button[data-k="history"]'); await p.waitForTimeout(900);
  await p.evaluate(() => document.querySelectorAll('.ch-h2')[2].scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + 'ch_wars2.png'});
  await p.click('text=Classic look'); await p.waitForTimeout(600);
  await p.click('#chbar button[data-k="overview"]'); await p.waitForTimeout(600);
  await p.evaluate(() => document.querySelector('.ch-then').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + 'ch_then_classic.png'});
};
