// Makes a synthetic "world colour image" that matches the real map's land and sea, as a PNG, for testing the satellite view
const fs = require('fs');
module.exports = async (p, shot) => {
  const out = global.out;
  const dataUrl = await p.evaluate(() => window.__ev(`(() => {
    mapDecoded();
    const W = MAP.w, H = MAP.h, flags = atlSeaFlags();
    let seed = 777; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
    const mkNoise = (n) => { const g = new Float32Array((n + 2) * (n + 2)); for (let i = 0; i < g.length; i++) g[i] = rnd(); return [n, g]; };
    const val = ([n, g], u, v) => { const x = u * n, y = v * n, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, WW = n + 2, s = t => t * t * (3 - 2 * t); const a = g[y0 * WW + x0], b = g[y0 * WW + x0 + 1], c = g[(y0 + 1) * WW + x0], e = g[(y0 + 1) * WW + x0 + 1]; return (a * (1 - s(fx)) + b * s(fx)) * (1 - s(fy)) + (c * (1 - s(fx)) + e * s(fx)) * s(fy); };
    const nm = [mkNoise(6), mkNoise(14), mkNoise(40)], ne = [mkNoise(8), mkNoise(24), mkNoise(70)];
    const fbm = (set, u, v) => val(set[0], u, v) * .55 + val(set[1], u, v) * .3 + val(set[2], u, v) * .15;
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const g = cv.getContext('2d'), img = g.createImageData(W, H), px = img.data;
    const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const u = x / W * .999, v = y / H * .999, pid = mapProv[y * W + x], sea = pid <= 0 || flags[pid];
      let c;
      const m = fbm(nm, u, v), e = fbm(ne, u, v);
      if (sea) c = mix([16, 44, 84], [36, 86, 128], Math.min(1, m * 1.4));
      else {
        c = m > .52 ? mix([84, 118, 56], [52, 92, 44], Math.min(1, (m - .52) * 4)) : mix([186, 168, 118], [112, 132, 70], Math.max(0, Math.min(1, (m - .3) * 4.5)));
        if (e > .56) c = mix(c, [128, 112, 98], Math.min(1, (e - .56) * 6));
        if (e > .68) c = mix(c, [236, 236, 242], Math.min(1, (e - .68) * 9));
      }
      const o = (y * W + x) * 4; px[o] = c[0]; px[o + 1] = c[1]; px[o + 2] = c[2]; px[o + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    return {w: W, h: H, url: cv.toDataURL('image/png')};
  })()`));
  fs.writeFileSync(out + '_world.png', Buffer.from(dataUrl.url.split(',')[1], 'base64'));
  console.log('map', dataUrl.w, dataUrl.h);
};
