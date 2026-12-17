module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), code);
  await p.evaluate(() => document.getElementById('tab-industry').click()); await p.waitForTimeout(1200);
  const res = await ev(`(() => { const date = DATA.lastDate, jobs = indJobsAt(date), {rows} = s5Rows(date), out = {};
    for (const t of ['ENG','GER','FRA','USA','RUS','FGC','TUR']) { const r = rows.find(x => x.tag === t); if (!r) continue; const u = indUnemp(r, jobs);
      out[t] = {pop: u.pop, un: u.un, rows: u.rows.map(x => [x.type, x.pop, x.rgo, x.fac, x.un])}; }
    return out; })()`);
  console.log(JSON.stringify(res));
};
