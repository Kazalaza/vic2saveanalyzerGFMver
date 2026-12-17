const fs = require('fs');
const dim = f => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
module.exports = async (p, shot) => {
  const out = global.out;
  await p.setViewportSize({width: 1700, height: 1000});
  await p.evaluate(() => document.getElementById('tab-pops').click()); await p.waitForTimeout(1500);
  // a browser that cannot save a picture wider than LIMIT: toBlob gives null, as Chrome does for a canvas it cannot encode
  const LIM = +(process.env.LIMIT || 6000);
  await p.evaluate(lim => {
    const orig = HTMLCanvasElement.prototype.toBlob;
    HTMLCanvasElement.prototype.toBlob = function (cb, ...a) { if (this.width > lim) return setTimeout(() => cb(null), 0); return orig.call(this, cb, ...a); };
  }, LIM);
  await p.selectOption('#popcountry', 'BEL'); await p.waitForTimeout(2200);
  const t0 = Date.now();
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 240000}), p.evaluate(() => document.getElementById('popexport').click())]);
  await dl.saveAs(out + '_BEL.png');
  console.log('limit', LIM, (Date.now() - t0) + 'ms', JSON.stringify(dim(out + '_BEL.png')));
};
