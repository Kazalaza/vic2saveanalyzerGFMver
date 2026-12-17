module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), code);
  const txt = sel => p.evaluate(s => { const e = document.querySelector(s); return e ? e.innerText.replace(/\s+/g, ' ').slice(0, 900) : null; }, sel);
  await p.click('.navgroup:has-text("Nations")').catch(() => {});
  await p.evaluate(() => document.getElementById('tab-industry').click()); await p.waitForTimeout(1500);
  console.log('industry keys', await ev('Object.keys(DATA.industry||{}).join()'), await ev('DATA.lastDate'));
  const seg = async k => { await p.click(`#indbar .segments button[data-k="${k}"]`); await p.waitForTimeout(900); };
  // ---- factories by state
  await seg('states');
  console.log('STATES tiles:', await txt('#indbody .ct-tiles'));
  console.log('states rows:', await ev("document.querySelectorAll('#indbody .ind-states tbody tr').length"), 'plants rows:', await ev("document.querySelectorAll('#indbody .ind-plants tbody tr').length"));
  console.log('first state row:', await txt('#indbody .ind-states tbody tr'));
  console.log('first plant row:', await txt('#indbody .ind-plants tbody tr'));
  await shot('s52_states');
  // type filter
  await ev("(()=>{const s=[...document.querySelectorAll('#indbody select')].find(x=>x.getAttribute('aria-label')==='Factory type'); s.value='steel_factory'; s.onchange();})()");
  await p.waitForTimeout(700);
  console.log('steel: tiles', await txt('#indbody .ct-tiles'), '| states', await ev("document.querySelectorAll('#indbody .ind-states tbody tr').length"), '| plants', await ev("document.querySelectorAll('#indbody .ind-plants tbody tr').length"));
  console.log('steel first state:', await txt('#indbody .ind-states tbody tr'));
  await shot('s52_states_steel');
  // pick a state
  await p.click('#indbody .ind-states tbody tr:nth-child(1) td:nth-child(2)'); await p.waitForTimeout(500);
  console.log('picked:', await txt('#indbody .ind-sel'), '| plants now', await ev("document.querySelectorAll('#indbody .ind-plants tbody tr').length"));
  // nation filter: England
  await ev("(()=>{const s=[...document.querySelectorAll('#indbody select')].find(x=>x.getAttribute('aria-label')==='Nation'); const o=[...s.options].find(o=>/United Kingdom/.test(o.text)); if(o){s.value=o.value; s.onchange();}})()");
  await p.waitForTimeout(700);
  console.log('ENG tiles:', await txt('#indbody .ct-tiles'));
  await ev("ind.type=''; ind.nat=''; ind.state=null; indDraw()");
  // ---- resources
  await seg('rgo');
  console.log('RGO tiles:', await txt('#indbody .ct-tiles'));
  console.log('rgo rows:', await ev("document.querySelectorAll('#indtable tbody tr').length"), 'first:', await txt('#indtable tbody tr'));
  console.log('rgo header:', await txt('#indtable thead'));
  await shot('s52_rgo');
  await ev("(()=>{const s=[...document.querySelectorAll('#indbody select')].find(x=>x.getAttribute('aria-label')==='Resource'); s.value='coal'; s.onchange();})()");
  await p.waitForTimeout(700);
  console.log('coal rows:', await ev("document.querySelectorAll('#indtable tbody tr').length"), await txt('#indtable tbody tr'));
  await ev("ind.good=''; ind.nat=''; indDraw()");
  // ---- workforce
  await seg('work');
  console.log('WORK tiles:', await txt('#indbody .ct-tiles'));
  console.log('lead:', await txt('#indbody .s5-lead'));
  console.log('jobs table:', await txt('#indbody .ind-jobs'));
  console.log('unemp rows:', await ev("document.querySelectorAll('#indbody .ind-unemp tbody tr').length"), 'first:', await txt('#indbody .ind-unemp tbody tr'));
  console.log('check note shown:', await ev("!!document.querySelector('#indbody .s5-missing')"));
  await shot('s52_work');
  // other views still draw
  for (const k of ['power', 'revolution', 'concentration', 'diversity', 'infra']) { await seg(k); console.log(k, (await txt('#indbody') || '').length); }
};
