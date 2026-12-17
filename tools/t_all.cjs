module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  const tabs = await ev(() => [...document.querySelectorAll('.tab')].map(t => t.id));
  const bars = {'tab-industry': 'indbar', 'tab-stability': 'stbar', 'tab-geo': 'geobar', 'tab-chronicle': 'chbar'};
  for (const look of ['dark', 'classic']) {
    if (look === 'classic') { await p.click('text=Classic look'); await p.waitForTimeout(500); }
    for (const id of tabs) {
      await ev(`selectTab(${JSON.stringify(id)})`); await p.waitForTimeout(500);
      const views = bars[id] ? await ev(`[...document.querySelectorAll('#${bars[id]} .segments button')].map(b => b.dataset.k)`) : [null];
      for (const v of views) {
        if (v) { await p.click(`#${bars[id]} .segments button[data-k="${v}"]`); await p.waitForTimeout(450); }
        const info = await ev(`(() => { const a = document.querySelector('.tab[aria-selected="true"]'); const pn = document.getElementById(a.getAttribute('aria-controls')); return {len: pn.innerText.length, vis: !pn.hidden}; })()`);
        if (!info.vis || info.len < 60) console.log('THIN', look, id, v, JSON.stringify(info));
      }
      console.log(look, id, views.join(','), 'ok');
    }
  }
};
