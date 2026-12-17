module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  console.log('groups', await ev(() => [...document.querySelectorAll('.navgroup')].map(b => b.textContent + ':' + b.getAttribute('aria-pressed'))));
  await p.click('.navgroup[data-g="2"]');
  console.log('tabs visible after Economy', await ev(() => [...document.querySelectorAll('.tab')].filter(t => getComputedStyle(t).display !== 'none').map(t => t.textContent)));
  await p.click('#tab-industry');
  // consistency checks
  console.log('check', JSON.stringify(await ev(() => {
    const d = DATA.lastDate, sx = s5States(d), r = s5Rows(d);
    const byNat = {}; sx.states.forEach(g => byNat[g.owner] = (byNat[g.owner] || 0) + g.fl);
    let bad = 0, n = 0, worst = [];
    r.rows.forEach(x => { if (x.fl > 0) { n++; const a = byNat[x.tag] || 0; if (Math.abs(a - x.fl) > 0.5) { bad++; worst.push([x.tag, x.fl, a]); } } });
    return {date: d, states: sx.states.length, provs: sx.provs.length, haveExtra: sx.haveExtra, haveOut: sx.haveOut, haveIdeo: sx.haveIdeo, nations: r.rows.length, flWorld: r.world.fl, nWithFl: n, bad, worst: worst.slice(0, 6),
      litSample: r.rows[0].lit, accSample: r.rows[0].acc, milSample: r.rows[0].mil, top: r.rows.slice(0, 5).map(x => [x.tag, +x.ipower.toFixed(1)])};
  })));
  for (const v of ['power', 'revolution', 'states', 'concentration', 'rgo', 'diversity', 'infra', 'work']) {
    await p.click(`#indbar [data-k="${v}"]`);
    await p.waitForTimeout(500);
    console.log(v, await ev(() => ({h: document.getElementById('indbody').scrollHeight, rows: document.querySelectorAll('#indbody tbody tr').length, txt: document.getElementById('indbody').innerText.slice(0, 260).replace(/\n+/g, ' | ')})));
    await shot('_ind_' + v);
  }
};
