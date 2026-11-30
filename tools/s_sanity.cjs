module.exports = async (p, out) => {
  const errs = [];
  await p.click('#tab-economy'); await p.waitForTimeout(800);
  await p.fill('#econsearch', 'fra').catch(() => {}); await p.waitForTimeout(300);
  const rows1 = await p.evaluate(() => [...document.querySelectorAll('#econtable tbody tr')].slice(0, 3).map(r => r.innerText.replace(/\s+/g, ' ').slice(0, 80)));
  console.log('search fra:', JSON.stringify(rows1));
  await p.fill('#econsearch', '').catch(() => {});
  // sort by name, then by '#' heading flip
  await p.click('#econtable thead th:nth-child(2) button'); await p.waitForTimeout(200);
  const r2 = await p.evaluate(() => [...document.querySelectorAll('#econtable tbody tr')].slice(0, 3).map(r => r.innerText.replace(/\s+/g, ' ').slice(0, 60)));
  console.log('by name:', JSON.stringify(r2));
  await p.click('#econtable thead th:nth-child(1) button'); await p.waitForTimeout(200);
  const r3 = await p.evaluate(() => [...document.querySelectorAll('#econtable tbody tr')].slice(0, 3).map(r => r.innerText.replace(/\s+/g, ' ').slice(0, 60)));
  console.log('# flip:', JSON.stringify(r3));
  // goods mode
  await p.click('#econmodes button[data-mode=goods]').catch(e => console.log('no goods btn', e.message.slice(0, 60))); await p.waitForTimeout(600);
  console.log('goods visible:', await p.evaluate(() => !document.getElementById('econ-goods').hidden));
  await p.click('#econmodes button[data-mode=countries]').catch(() => {}); await p.waitForTimeout(300);
  // classic look
  await p.click('#classictoggle, button:has-text("Classic look")'); await p.waitForTimeout(800);
  await p.screenshot({path: out + '_classic.png'});
  // saves selector in economy: change date
  const opts = await p.evaluate(() => [...document.querySelectorAll('#econdate option')].length);
  console.log('econ date options', opts);
  if (opts > 5) { await p.selectOption('#econdate', {index: 10}); await p.waitForTimeout(800); console.log('note:', await p.evaluate(() => document.getElementById('econhowbody').innerText.slice(0, 200))); }
  await p.click('#econviews button[data-view=bars]'); await p.waitForTimeout(500);
  await p.screenshot({path: out + '_early_bars.png'});
};
