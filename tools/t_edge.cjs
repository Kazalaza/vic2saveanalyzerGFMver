module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  const run = async (label, setup) => {
    const r = await ev(`(() => { try { ${setup}; ch.built = null; const out = []; for (const v of ['overview','timeline','history']) { ch.view = v; chDraw(); out.push(v + ':' + document.getElementById('chbody').innerText.length); } return out.join(' '); } catch (e) { return 'ERR ' + e.message + ' @ ' + (e.stack||'').split('\\n')[1]; } })()`);
    console.log(label, '→', r);
  };
  await p.click('#tab-chronicle'); await p.waitForTimeout(800);
  await run('no player', 'PLAYER_TAGS.splice(0)');
  await run('4 saves', 'window.__d = DATA.dates; DATA.dates = DATA.dates.slice(0, 4)');
  await run('2 saves', 'DATA.dates = window.__d.slice(0, 2)');
  await run('1 save', 'DATA.dates = window.__d.slice(0, 1)');
  await ev('DATA.dates = window.__d; ch.built = null;');
  await run('restored', 'ch.find = ""');
  // search + category toggles
  await p.click('#chbar button[data-k="timeline"]'); await p.waitForTimeout(400);
  await p.fill('#chbody input[type=search]', 'germany'); await p.waitForTimeout(400);
  console.log('search germany rows', await ev(() => document.querySelectorAll('.ch-list .ch-ev').length));
  await p.fill('#chbody input[type=search]', ''); await p.waitForTimeout(300);
  await p.click('#chbody .geo-key:nth-child(1)'); await p.waitForTimeout(300);
  console.log('gp off rows', await ev(() => document.querySelectorAll('.ch-list .ch-ev').length));
  await p.uncheck('#chbody .ch-check input'); await p.waitForTimeout(400);
  console.log('all events rows', await ev(() => document.querySelectorAll('.ch-list .ch-ev').length));
};
