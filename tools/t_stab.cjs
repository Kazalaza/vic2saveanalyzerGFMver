module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  console.log('groups', await ev(() => [...document.querySelectorAll('.navgroup')].map(b => b.textContent)));
  await p.click('.navgroup[data-g="1"]'); await p.click('#tab-stability');
  console.log(JSON.stringify(await ev(() => {
    const out = {};
    for (const d of ['1840.1.1', '1860.1.1', '1873.1.1']) {
      const s = s5Stability(d);
      const bands = {}; s.rows.forEach(r => bands[r.band[1]] = (bands[r.band[1]] || 0) + 1);
      out[d] = {n: s.rows.length, haveRad: s.haveRad, bands, lo: s.rows.slice(0, 4).map(r => [r.tag, +r.idx.toFixed(0)]), hi: s.rows.slice(-3).map(r => [r.tag, +r.idx.toFixed(0)]), gp: s.rows.filter(r => r.gp).map(r => [r.tag, +r.idx.toFixed(0)])};
    }
    return out;
  })));
  for (const v of ['rank', 'nation', 'states']) {
    await p.click(`#stbar [data-k="${v}"]`); await p.waitForTimeout(600);
    console.log(v, await ev(() => ({h: document.getElementById('stbody').scrollHeight, rows: document.querySelectorAll('#stbody tbody tr').length, txt: document.getElementById('stbody').innerText.slice(0, 300).replace(/\n+/g, ' | ')})));
    await shot('_st_' + v);
  }
};
