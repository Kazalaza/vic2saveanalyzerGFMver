const fs = require('fs');
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  for (const tag of (process.env.PLATES || 'BEL').split(',')) {
    await p.selectOption('#popcountry', tag); await p.waitForTimeout(2200);
    const r = await p.evaluate(async () => {
      const cv = await window.__ev('atlasExportDraw(3.2)');
      const g = cv.getContext('2d'); const d = g.getImageData(0, 0, cv.width, cv.height).data;
      let h1 = 2166136261, h2 = 0;
      for (let i = 0; i < d.length; i += 1) { h1 = Math.imul(h1 ^ d[i], 16777619) >>> 0; h2 = (h2 + d[i] * (i % 251 + 1)) % 4294967291; }
      return [cv.width, cv.height, h1, h2];
    });
    console.log('HASH', tag, JSON.stringify(r));
  }
};
