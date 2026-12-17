module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  await p.click('#tab-chronicle'); await p.waitForTimeout(2500);
  console.log(JSON.stringify(await ev(() => {
    const B = chBuild();
    const byKind = {}; B.ev.forEach(e => byKind[e.kind] = (byKind[e.kind] || 0) + 1);
    return {n: B.ev.length, byKind, warsIn: B.warsIn.length, heads: chHeadlines(B, 16).length,
      body: document.getElementById('chbody').innerText.length, who: document.getElementById('chwho').textContent};
  })));
  await shot('ch_overview');
  console.log(await ev(() => document.getElementById('chbody').innerText.slice(0, 3800)));
  await p.click('#chbar button[data-k="timeline"]'); await p.waitForTimeout(800); await shot('ch_timeline');
  console.log(await ev(() => document.querySelectorAll('.ch-ev').length + ' timeline rows'));
  await p.click('#chbar button[data-k="history"]'); await p.waitForTimeout(1200); await shot('ch_history');
  console.log(await ev(() => document.querySelector('.ch-article').innerText));
};
