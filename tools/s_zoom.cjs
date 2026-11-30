module.exports = async (p, out) => {
  await p.click('#tab-nations'); await p.waitForTimeout(1500);
  const box = await p.locator('#mapcanvas').boundingBox();
  // zoom in over Europe (roughly the middle-left of the canvas)
  await p.mouse.move(box.x + box.width * 0.52, box.y + box.height * 0.28);
  for (let i = 0; i < 9; i++) { await p.mouse.wheel(0, -300); await p.waitForTimeout(40); }
  await p.screenshot({path: out + '_zoom_moving.png'});
  await p.waitForTimeout(900);
  await p.screenshot({path: out + '_zoom_settled.png'});
  const t = await p.evaluate(() => { const c = document.getElementById('mapcanvas'); return [c.width, c.height]; });
  console.log('canvas', t);
};
