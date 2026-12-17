const fs = require('fs');
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  const first = (process.env.PLATES || 'RUS').split(',')[0];
  await p.selectOption('#popcountry', first); await p.waitForTimeout(2200);
  const sw = (process.env.SW || '').split(',').filter(Boolean);
  for (const id of sw) await p.click('#' + id);
  const K = Number(process.env.K || 3.2);
  for (const tag of (process.env.PLATES || 'RUS').split(',')) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const t0 = Date.now();
    const r = await p.evaluate(async ([K]) => {
      const cv = await window.__ev("atlasExportDraw(" + K + ")");
      const blob = await new Promise(res => cv.toBlob(res, 'image/png'));
      const buf = new Uint8Array(await blob.arrayBuffer());
      let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768));
      return {b64: btoa(s), w: cv.width, h: cv.height, meta: JSON.stringify({...cv.__atlas, lettered: (cv.__atlas.lettered || []).map(l => l.kind + ':' + l.text).join('|')})};
    }, [K]);
    fs.writeFileSync(out + '_' + tag + '.png', Buffer.from(r.b64, 'base64'));
    console.log(tag, (Date.now() - t0) + 'ms', r.w + 'x' + r.h, r.meta.slice(0, 400), 'switches:', sw.join(',') || 'none');
  }
};
