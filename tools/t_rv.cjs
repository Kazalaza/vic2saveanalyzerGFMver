module.exports = async (p, shot) => {
  await p.setViewportSize({width: 1700, height: 1000});
  console.log(JSON.stringify(await p.evaluate(() => { const T = window.__ev('atlTerrain()'); const m = window.__ev('({w: MAP.w, h: MAP.h, rv: MAP.rivers && [MAP.rivers.w, MAP.rivers.h]})'); return {r: T && T.r && T.r.n, h: !!(T && T.h), s: !!(T && T.s), m}; })));
};
