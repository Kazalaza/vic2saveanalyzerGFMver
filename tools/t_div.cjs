module.exports = async (p, shot) => {
  const ev = code => p.evaluate(c => window.__ev(c), typeof code === 'function' ? '(' + code.toString() + ')()' : code);
  console.log(JSON.stringify(await ev(() => {
    const out = {};
    for (const d of ['1840.1.1', '1860.1.1', '1873.1.1']) {
      const v = s5Diversity(d).rows.filter(r => r.pop >= 1e6).map(r => r.eff).sort((a, b) => a - b);
      const q = f => v.length ? +v[Math.floor(v.length * f)].toFixed(1) : null;
      out[d] = {n: v.length, q10: q(.1), q25: q(.25), q50: q(.5), q75: q(.75), q90: q(.9), max: v.length ? +v[v.length - 1].toFixed(1) : null};
    }
    return out;
  })));
};
