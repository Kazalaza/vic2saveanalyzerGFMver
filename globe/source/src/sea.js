/* The open sea of one tile, worked out per pixel: colour by depth (from a coarse grid, interpolated), swell and chop as shading (waves of
   900, 260, 70 and 22 m, each only while a pixel is much smaller than it), and surf along the coast: a pale shallows fringe and breaking lines that
   follow the shore.  Everything is a function of metres on the ground, so it is the same from any tile and any zoom.
   `seaCore` runs in a worker (so it has to be self-contained: no outside names).
   m: {grid: Float32Array((K+1)^2 * 3) colours at the corners of K x K cells, K, size, z, x, y, waves: bool, mask: Uint8ClampedArray RGBA or null (alpha 0 at open sea, 1 on the shore)} */
export function seaCore(m) {
  const N = m.size, K = m.K, G = m.grid, d = new Uint8ClampedArray(N * N * 4), z = m.z, x = m.x, y = m.y, mk = m.mask;
  // lookup tables: sine, and the value-noise lattice (repeats every 64 units)
  const T = 4096, SIN = new Float32Array(T + 1); for (let i = 0; i <= T; i++) SIN[i] = Math.sin(i / T * 6.283185307179586);
  const sinp = ph => { let t = ph * (T / 6.283185307179586); t -= Math.floor(t / T) * T; const i = t | 0, f = t - i; return SIN[i] + (SIN[i + 1] - SIN[i]) * f; };
  const NZ = new Float32Array(4096); { let sd = 12345; for (let i = 0; i < 4096; i++) { sd = (Math.imul(sd, 1664525) + 1013904223) >>> 0; NZ[i] = sd / 4294967296; } }
  const nzv = (X, Y) => {
    const ix = Math.floor(X), iy = Math.floor(Y); let fx = X - ix, fy = Y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    const x0 = ix & 63, x1 = (ix + 1) & 63, y0 = iy & 63, y1 = (iy + 1) & 63, a = NZ[y0 * 64 + x0], b = NZ[y0 * 64 + x1], c = NZ[y1 * 64 + x0], e = NZ[y1 * 64 + x1];
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + e) * fx * fy;
  };
  const clampf = (v, a, b) => v < a ? a : v > b ? b : v, sst = (a, b, v) => { const t = clampf((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const WAVES = [[900, 0.0, 0.50], [260, 0.55, 0.75], [70, -0.7, 0.9], [22, 1.15, 0.85]];
  const R = 6378137, CW = 2 * Math.PI * R, n2 = Math.pow(2, z), pxM = CW / (N * n2), foamFade = sst(5, 9, z);
  const fade = WAVES.map(w => clampf((w[0] / pxM - 2.5) / 4, 0, 1)), kAct = [];
  if (m.waves) for (let k = 0; k < 4; k++) if (fade[k] > 0) kAct.push(k);
  const trig = kAct.map(k => { const th = WAVES[k][1] + 0.35; return [Math.cos(th), Math.sin(th)]; });
  const cell = N / K, base = new Float32Array(3);
  for (let j = 0; j < N; j++) {
    const gy = (j + 0.5) / cell - 0.5, gj = clampf(Math.floor(gy), 0, K - 1), ty = clampf(gy - gj, 0, 1);
    const Y = (y + (j + 0.5) / N) / n2 * CW;
    for (let i = 0; i < N; i++) {
      const gx = (i + 0.5) / cell - 0.5, gi = clampf(Math.floor(gx), 0, K - 1), tx = clampf(gx - gi, 0, 1);
      const a = (gj * (K + 1) + gi) * 3, b = a + 3, c = a + (K + 1) * 3, e = c + 3, w00 = (1 - tx) * (1 - ty), w10 = tx * (1 - ty), w01 = (1 - tx) * ty, w11 = tx * ty;
      let r = G[a] * w00 + G[b] * w10 + G[c] * w01 + G[e] * w11, g = G[a + 1] * w00 + G[b + 1] * w10 + G[c + 1] * w01 + G[e + 1] * w11, bl = G[a + 2] * w00 + G[b + 2] * w10 + G[c + 2] * w01 + G[e + 2] * w11;
      const o = (j * N + i) * 4;
      if (m.waves) {
        const X = (x + (i + 0.5) / N) / n2 * CW;
        let slope = 0, crest = 0;
        for (let q = 0; q < kAct.length; q++) {
          const k = kAct[q], lam = WAVES[k][0], cs = trig[q][0], sn = trig[q][1];
          const warp = 5.2 * (nzv(X / (lam * 2.3) + k * 7.3, Y / (lam * 2.3) + k * 3.1) - 0.5), env = 0.25 + 0.75 * sst(0.25, 0.75, nzv(X / (lam * 7) + k * 5.7, Y / (lam * 7) - k * 2.9));
          const ph = 6.283185307179586 * (X * cs + Y * sn) / lam + warp + k * 2.1;
          slope += WAVES[k][2] * fade[k] * env * sinp(ph + 1.5707963267948966); const s = sinp(ph) - 0.78; if (s > 0) crest += fade[k] * env * s * WAVES[k][2];
        }
        slope += 0.9 * (nzv(X / 2600, Y / 2600) - 0.5);
        const f = 1 + 0.05 * slope + 0.11 * crest;
        if (mk) {
          const al = mk[o + 3] / 255 * foamFade;
          if (al > 0.02) {
            const sh = sst(0.12, 0.7, al);
            r += (110 - r) * sh * 0.30; g += (196 - g) * sh * 0.34; bl += (190 - bl) * sh * 0.30;               // shallows
            const band = 0.5 + 0.5 * Math.sin(al * 17 - 5.5 + 2.4 * Math.sin(X * 0.043 + 1.3 * Math.sin(Y * 0.029)) + 1.8 * Math.sin(Y * 0.057 - X * 0.021));
            const foam = sst(0.58, 0.9, band) * sst(0.18, 0.6, al) * (0.55 + 0.45 * Math.sin(X * 0.083 + Y * 0.071));
            const fa = clampf(foam * 0.62 + sst(0.78, 1.0, al) * 0.28, 0, 0.8);
            r += (238 - r) * fa; g += (246 - g) * fa; bl += (247 - bl) * fa;
          }
        }
        r *= f; g *= f; bl *= f;
      }
      d[o] = r; d[o + 1] = g; d[o + 2] = bl; d[o + 3] = 255;
    }
  }
  return {data: d};
}
