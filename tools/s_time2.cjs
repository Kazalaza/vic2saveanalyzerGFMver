module.exports = async (p, out) => {
  await p.click('#tab-pops'); await p.waitForTimeout(500);
  await p.selectOption('#popcountry', 'GER'); await p.waitForTimeout(2500);
  for (let i = 0; i < 3; i++) {
    const t2 = await p.evaluate(() => new Promise(r => { const t0 = performance.now(); document.getElementById('popzoomreset').click(); requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0))); }));
    console.log('GER pop reset ms', t2.toFixed(0));
  }
  await p.click('#tab-nations'); await p.waitForTimeout(1000);
  const box = await p.locator('#mapcanvas').boundingBox();
  await p.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.3);
  for (let i = 0; i < 10; i++) { await p.mouse.wheel(0, -300); await p.waitForTimeout(30); }
  await p.waitForTimeout(800);
  for (let i = 0; i < 2; i++) {
    const t = await p.evaluate(() => new Promise(r => { const t0 = performance.now(); window.dispatchEvent(new Event('resize')); requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now() - t0))); }));
    console.log('zoomed world frame ms', t.toFixed(0));
  }
};
