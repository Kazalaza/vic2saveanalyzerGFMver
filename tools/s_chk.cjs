module.exports = async (p, out) => {
  const r = await p.evaluate(() => {
    const d = window.campaign; let bad = 0, good = 0;
    const walk = o => { for (const k in o) { const v = o[k]; if (typeof v === 'string') { if (/[\x80-\x9f]/.test(v)) bad++; if (/[šŠžŽ]/.test(v)) good++; } else if (v && typeof v === 'object') { if (Array.isArray(v) && typeof v[0] === 'number') continue; walk(v); } } };
    walk(d.map); walk(d.names); walk(d.tagNames);
    return {bad, good, sample: d.map.provinceNameChanges[638]};
  });
  console.log(JSON.stringify(r));
};
