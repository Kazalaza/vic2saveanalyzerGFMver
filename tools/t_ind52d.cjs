module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), code);
  await p.evaluate(() => document.getElementById('tab-industry').click()); await p.waitForTimeout(1200);
  console.log('check', await ev('JSON.stringify(DATA.industry.check)'));
  for (const k of ['rgo', 'work']) {
    await p.click(`#indbar .segments button[data-k="${k}"]`); await p.waitForTimeout(800);
    console.log(k, 'warning:', await ev("[...document.querySelectorAll('#indbody .s5-missing')].map(e=>e.innerText.slice(0,160)).join(' | ')"));
  }
};
