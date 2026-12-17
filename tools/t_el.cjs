module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1500, height: 1100});
  await p.evaluate(() => document.getElementById('tab-country').click()); await p.waitForTimeout(1200);
  const tags = (process.env.TAGS || 'ENG,CAN,USA,RUS,LAN').split(',');
  for (const tag of tags) {
    const ok = await p.evaluate(t => { const o = window.__ev(`ct.tag=${JSON.stringify(t)}; (DATA.tags||[]).includes(ct.tag)`); if (o) { window.__ev('ctSync&&ctSync()'); window.__ev('ctRender()'); } return o; }, tag);
    if (!ok) { console.log('no', tag); continue; }
    await p.waitForTimeout(500);
    const txt = await p.evaluate(() => { const b = [...document.querySelectorAll('#ctpage .econ-box')].find(x => /Electorate/.test(x.textContent)); return b ? b.innerText : 'NO CARD'; });
    console.log('=====', tag, '\n' + txt);
    const box = await p.$('#ctpage .econ-box:nth-child(2)');
    const el = await p.evaluateHandle(() => [...document.querySelectorAll('#ctpage .econ-box')].find(x => /Electorate/.test(x.textContent)));
    try { await el.asElement().screenshot({path: out + '_card_' + tag + '.png'}); } catch (e) { console.log('shot fail', e.message.slice(0, 80)); }
  }
};
