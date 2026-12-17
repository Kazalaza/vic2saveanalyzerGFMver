module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  const t0 = Date.now();
  await p.click('#tab-chronicle'); await p.waitForTimeout(300);
  console.log('first draw ms', await ev(() => { const t = performance.now(); ch.built = null; chBuild(); return Math.round(performance.now() - t); }));
  // click a headline
  await p.click('.ch-list .ch-ev:nth-child(3)'); await p.waitForTimeout(900);
  console.log('after click, active tab:', await ev(() => document.querySelector('.tab[aria-selected="true"]').id));
  await shot('ch_click');
  await p.click('.navgroup:has-text("World")'); await p.waitForTimeout(300); await p.click('#tab-chronicle'); await p.waitForTimeout(600);
  await p.click('#chbar button[data-k="history"]'); await p.waitForTimeout(900);
  await p.evaluate(() => document.querySelector('.ch-info').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + 'ch_info.png'});
  await p.evaluate(() => document.querySelectorAll('.ch-h2')[2].scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + 'ch_wars.png'});
  // download
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 4000}).catch(() => null), p.click('text=Download (.md)')]);
  console.log('download', dl ? dl.suggestedFilename() : 'none');
  console.log('md length', await ev(() => chMarkdown(chArticle(chBuild())).length));
  // classic look
  await p.click('text=Classic look'); await p.waitForTimeout(600);
  await p.evaluate(() => window.scrollTo(0, 0)); await p.screenshot({path: out + 'ch_classic.png'});
  await p.click('#chbar button[data-k="overview"]'); await p.waitForTimeout(600);
  await p.evaluate(() => document.querySelector('.ch-then').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + 'ch_classic2.png'});
  // overview metric select
  await p.evaluate(() => document.querySelector('.s5-lines').scrollIntoView()); await p.waitForTimeout(300);
  await p.screenshot({path: out + 'ch_lines.png'});
  await p.selectOption('#chbody select', 'ipower'); await p.waitForTimeout(500);
  console.log('lines svg', await ev(() => document.querySelectorAll('.s5-lines path').length));
};
