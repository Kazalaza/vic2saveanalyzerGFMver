const fs = require('fs');
module.exports = async (p, shot) => {
  await p.setViewportSize({width: 1700, height: 1000});
  const S = await p.evaluate(() => { const s = window.__ev('MAP.slope'); return s ? {w: s.w, h: s.h, data: s.data} : null; });
  fs.writeFileSync('/tmp/slope.json', JSON.stringify(S));
  console.log('slope', S ? S.w + 'x' + S.h : 'none');
  console.log(await p.evaluate(() => ['popcities','poprails','popprovs','popterrain','popsat'].map(i => { const b = document.getElementById(i); return i + ': disabled=' + b.disabled + (b.disabled ? ' title=' + b.title.slice(0, 300) : ''); }).join('\n')));
};
