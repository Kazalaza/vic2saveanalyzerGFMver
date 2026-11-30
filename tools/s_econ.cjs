module.exports = async (p, out) => {
  await p.click('#tab-economy'); await p.waitForTimeout(1500);
  await p.screenshot({path: out + '_econ_table.png'});
  await p.click('#econviews button[data-view=bars]'); await p.waitForTimeout(800);
  await p.screenshot({path: out + '_econ_bars.png', fullPage: false});
  await p.selectOption('#econmetric', 'pc'); await p.waitForTimeout(800);
  await p.screenshot({path: out + '_econ_bars_pc.png'});
  await p.click('#econviews button[data-view=pie]'); await p.waitForTimeout(800);
  await p.screenshot({path: out + '_econ_pie_pc.png'});
  await p.click('#econviews button[data-view=table]'); await p.waitForTimeout(500);
  await p.screenshot({path: out + '_econ_table_pc.png'});
};
