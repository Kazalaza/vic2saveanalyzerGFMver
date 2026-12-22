/* ======================================================================================================
   Atlas plate, part 2: lettering.
   Names on an atlas follow the shape of what they name: spaced capitals bent along the long axis of a state, italics along a
   sea. A shape is a cloud of pixels; its long axis comes from the pixels' covariance, its spine from the middle of the cloud
   cut in slices along that axis, and a name goes where the spine is long and thick enough for it, where nothing else is.
   ====================================================================================================== */
let ATL_SERIF = "'Playfair Display','Cormorant Garamond',Georgia,'Times New Roman',serif";
let ATL_ITALIC = "Georgia,'Palatino Linotype','Times New Roman','Playfair Display',serif";
let ATL_INK = '#2c2219';
const atlWidths = new Map();
/* the width of `text` in a font, in em: measured once at 100px. `tpl` is a font with {} where the size goes */
function atlEm(ctx, text, tpl) {
  const key = tpl + '|' + text;
  let w = atlWidths.get(key);
  if (w === undefined) {
    ctx.save(); ctx.font = tpl.replace('{}', '100'); w = ctx.measureText(text).width / 100; ctx.restore();
    atlWidths.set(key, w);
  }
  return w;
}
const atlFace = (tpl, px) => tpl.replace('{}', px.toFixed(2));
const atlTextEm = (ctx, text, tpl, tr) => {
  let w = 0;
  for (const ch of text) w += atlEm(ctx, ch, tpl);
  return w + tr * Math.max(0, [...text].length - 1);
};

/* A grid that remembers where ink has gone, so two names (or a name and a symbol) never sit on one another. */
function atlOccupancy(W, H, cell) {
  const gw = Math.ceil(W / cell) + 1, gh = Math.ceil(H / cell) + 1, g = new Uint8Array(gw * gh);
  const span = (x0, y0, x1, y1) => [Math.max(0, Math.floor(x0 / cell)), Math.max(0, Math.floor(y0 / cell)),
    Math.min(gw - 1, Math.floor(x1 / cell)), Math.min(gh - 1, Math.floor(y1 / cell))];
  return {
    hit(x0, y0, x1, y1) {
      const [a, b, c, d] = span(x0, y0, x1, y1);
      for (let y = b; y <= d; y++) for (let x = a; x <= c; x++) if (g[y * gw + x]) return true;
      return false;
    },
    mark(x0, y0, x1, y1) {
      const [a, b, c, d] = span(x0, y0, x1, y1);
      for (let y = b; y <= d; y++) for (let x = a; x <= c; x++) g[y * gw + x] = 1;
    }
  };
}

/* The shape of a cloud of points (x[], y[] in picture pixels). Returns its long axis `u` (always reading left to right, or
   upwards for a vertical one), the extent along it, a quadratic spine s(t) through the middle of the slices, and the
   thickness across it at any t. null for a cloud too small to name. */
function atlShape(xs, ys) {
  const n = xs.length;
  if (n < 12) return null;
  let mx = 0, my = 0;
  for (let i = 0; i < n; i++) { mx += xs[i]; my += ys[i]; }
  mx /= n; my /= n;
  let sxx = 0, sxy = 0, syy = 0;
  for (let i = 0; i < n; i++) { const dx = xs[i] - mx, dy = ys[i] - my; sxx += dx * dx; sxy += dx * dy; syy += dy * dy; }
  const root = Math.sqrt((sxx - syy) * (sxx - syy) + 4 * sxy * sxy);
  const l1 = (sxx + syy + root) / 2, l2 = (sxx + syy - root) / 2;
  let th = .5 * Math.atan2(2 * sxy, sxx - syy);
  if (l1 < l2 * 1.35) th = 0;                       // nearly round: write it straight
  let ux = Math.cos(th), uy = Math.sin(th);
  if (ux < -1e-6 || (Math.abs(ux) <= 1e-6 && uy > 0)) { ux = -ux; uy = -uy; }
  let tmin = Infinity, tmax = -Infinity;
  const T = new Float32Array(n), Sx = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const dx = xs[i] - mx, dy = ys[i] - my, t = dx * ux + dy * uy;
    T[i] = t; Sx[i] = -dx * uy + dy * ux;
    if (t < tmin) tmin = t; if (t > tmax) tmax = t;
  }
  const B = 24, bw = (tmax - tmin) / B || 1;
  const cnt = new Float32Array(B), lo = new Float32Array(B).fill(Infinity), hi = new Float32Array(B).fill(-Infinity);
  for (let i = 0; i < n; i++) {
    const b = Math.min(B - 1, ((T[i] - tmin) / bw) | 0);
    cnt[b]++; if (Sx[i] < lo[b]) lo[b] = Sx[i]; if (Sx[i] > hi[b]) hi[b] = Sx[i];
  }
  // spine: weighted least squares of the slice middles
  let s0 = 0, s1 = 0, s2 = 0, s3 = 0, s4 = 0, r0 = 0, r1 = 0, r2 = 0;
  const mid = new Float32Array(B), thick = new Float32Array(B), tc = new Float32Array(B);
  for (let b = 0; b < B; b++) {
    tc[b] = tmin + (b + .5) * bw;
    if (cnt[b] < 2) { thick[b] = 0; mid[b] = NaN; continue; }
    const m = (lo[b] + hi[b]) / 2, w = Math.sqrt(cnt[b]);
    mid[b] = m; thick[b] = hi[b] - lo[b];
    const t = tc[b];
    s0 += w; s1 += w * t; s2 += w * t * t; s3 += w * t * t * t; s4 += w * t * t * t * t;
    r0 += w * m; r1 += w * m * t; r2 += w * m * t * t;
  }
  // normal equations for s = a t^2 + b t + c
  const M3 = [[s4, s3, s2], [s3, s2, s1], [s2, s1, s0]], v3 = [r2, r1, r0];
  const det3 = m => m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
  const D = det3(M3);
  let a = 0, b = 0, c = r0 / (s0 || 1);
  if (Math.abs(D) > 1e-6 * (s4 * s2 * s0 + 1)) {
    const rep = k => M3.map((row, i) => row.map((x, j) => j === k ? v3[i] : x));
    a = det3(rep(0)) / D; b = det3(rep(1)) / D; c = det3(rep(2)) / D;
    // never bend more than the shape is thick: a gentle arc, not a hook
    const sag = Math.abs(a) * (tmax - tmin) * (tmax - tmin) / 4;
    if (sag > .22 * (tmax - tmin)) { const f = .22 * (tmax - tmin) / sag; a *= f; b *= f; }
  }
  return {mx, my, ux, uy, tmin, tmax, a, b, c, B, bw, tc, thick, cnt, n,
    thickAt(t) {
      if (t <= tmin || t >= tmax) return 0;
      const f = (t - tmin) / bw - .5, i = Math.max(0, Math.min(B - 1, Math.floor(f))), j = Math.min(B - 1, i + 1), q = Math.max(0, Math.min(1, f - i));
      return thick[i] * (1 - q) + thick[j] * q;
    },
    at(t, off) {
      const s = a * t * t + b * t + c + (off || 0);
      return [mx + t * ux - s * uy, my + t * uy + s * ux];
    },
    along() { return Math.hypot(ux, uy); }
  };
}

/* Where on a shape a name of `lenEm` ems (spaced capitals included) fits, as large as it can be up to `Fcap` pixels:
   {F, t0, t1} along the spine, or null. `need` is how many times the type size the shape must be thick; `free(x, y, r)`
   tells whether a spot is clear of other ink. */
function atlFitLabel(sh, lenEm, o) {
  if (!sh) return null;
  const span = sh.tmax - sh.tmin;
  let best = null;
  for (const frac of [0, .1, -.1, .2, -.2, .3, -.3, .4, -.4]) {
    const tc = (sh.tmin + sh.tmax) / 2 + frac * span, half = Math.min(tc - sh.tmin, sh.tmax - tc);
    let F = Math.min(o.Fcap, (2 * half * (o.fill || .92)) / lenEm);
    for (; F >= o.Fmin; F *= .94) {
      const L = F * lenEm, t0 = tc - L / 2, t1 = tc + L / 2;
      if (t0 < sh.tmin || t1 > sh.tmax) continue;
      let th = Infinity;
      for (let q = 0; q <= 8; q++) th = Math.min(th, sh.thickAt(t0 + (t1 - t0) * q / 8));
      if (th < F * (o.need || 1.5)) continue;
      if (o.free) {
        let ok = true;
        const steps = Math.max(4, Math.ceil(L / (F * .8)));
        for (let q = 0; q <= steps && ok; q++) {
          const [x, y] = sh.at(t0 + (t1 - t0) * q / steps, 0);
          if (!o.free(x, y, F * .6, o.lines || 1)) ok = false;
        }
        if (!ok) continue;
      }
      if (!best || F > best.F * 1.05) best = {F, t0, t1, tc};
      break;
    }
  }
  return best;
}

/* Letters one by one along a spine, from t0 to t1, at `off` pixels to the side of it (positive is below). `style`:
   {tpl, tr (em), fill, halo, haloW (px), alpha}. */
function atlDrawSpine(ctx, sh, fit, text, style, off) {
  const chars = [...text], tpl = style.tpl, F = fit.F, tr = style.tr;
  const adv = chars.map(ch => atlEm(ctx, ch, tpl) * F);
  const total = adv.reduce((s, v) => s + v, 0) + tr * F * Math.max(0, chars.length - 1);
  // sample the spine and measure its length
  const N = 48, P = [];
  let len = 0;
  for (let i = 0; i <= N; i++) {
    const p = sh.at(fit.t0 + (fit.t1 - fit.t0) * i / N, off);
    if (i) len += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]);
    P.push([p[0], p[1], len]);
  }
  const place = d => {
    let i = 1;
    while (i < N && P[i][2] < d) i++;
    const a = P[i - 1], b = P[i], f = b[2] > a[2] ? (d - a[2]) / (b[2] - a[2]) : 0;
    return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, Math.atan2(b[1] - a[1], b[0] - a[0])];
  };
  ctx.save();
  ctx.font = atlFace(tpl, F); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.globalAlpha = style.alpha === undefined ? 1 : style.alpha;
  let pos = (len - total) / 2;
  for (let i = 0; i < chars.length; i++) {
    const c = pos + adv[i] / 2;
    pos += adv[i] + tr * F;
    if (chars[i] === ' ') continue;
    const [x, y, ang] = place(Math.max(0, Math.min(len, c)));
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    if (style.halo) { ctx.lineWidth = style.haloW || F * (style.haloK || .22); ctx.strokeStyle = style.halo; ctx.strokeText(chars[i], 0, 0); }
    ctx.fillStyle = style.fill; ctx.fillText(chars[i], 0, 0);
    ctx.restore();
  }
  ctx.restore();
}
/* The same box test for the pieces of a label: marks every sample along a placed name as taken. */
function atlMarkSpine(sh, fit, occ, lines, F) {
  const L = fit.t1 - fit.t0, steps = Math.max(4, Math.ceil(L / (F * .6)));
  for (let q = 0; q <= steps; q++) {
    const [x, y] = sh.at(fit.t0 + L * q / steps, 0), r = F * .62 * (lines || 1);
    occ.mark(x - r, y - r, x + r, y + r);
  }
}

/* ======================================================================================================
   Placing a name by the room there is for it.
   A name goes where a band of its own height fits inside the thing it names, all along its length. The room is measured, not
   guessed from the outline: every cell of the region knows how far it is from the nearest cell that is not the region (land
   of another state, water, the edge of the plate), and a name may stand only where that distance stays at least half the
   band's height from one end to the other. Among the places that qualify the best is the biggest, then the flattest, then the
   one in the middle of the most room.
   ====================================================================================================== */

/* The region as cells of `wc` picture pixels over [bx0,bx1] x [by0,by1]. `inside(x, y)` says whether a picture point belongs
   to it; `clip` = [x0,y0,x1,y1] is where the picture lets a name stand. Returns {x0,y0,wc,gw,gh,d,maxD,pole} with `d` the
   distance in pixels from each cell to the nearest cell outside (0 outside), or null when nothing of the region is left. */
function atlRoom(inside, bx0, by0, bx1, by1, wc, clip) {
  const gw = Math.ceil((bx1 - bx0) / wc) + 2, gh = Math.ceil((by1 - by0) / wc) + 2;
  if (gw < 4 || gh < 4 || gw * gh > 6e6) return null;
  const d = new Float32Array(gw * gh);
  let any = false;
  for (let j = 1; j < gh - 1; j++) {
    const y = by0 + (j - .5) * wc;
    if (y < clip[1] || y > clip[3]) continue;
    for (let i = 1; i < gw - 1; i++) {
      const x = bx0 + (i - .5) * wc;
      if (x >= clip[0] && x <= clip[2] && inside(x, y)) { d[j * gw + i] = 1e9; any = true; }
    }
  }
  if (!any) return null;
  const A = 1, B = 1.4142;
  for (let j = 1; j < gh - 1; j++) {
    for (let i = 1; i < gw - 1; i++) {
      const q = j * gw + i;
      if (d[q] === 0) continue;
      d[q] = Math.min(d[q], d[q - 1] + A, d[q - gw] + A, d[q - gw - 1] + B, d[q - gw + 1] + B);
    }
  }
  for (let j = gh - 2; j >= 1; j--) {
    for (let i = gw - 2; i >= 1; i--) {
      const q = j * gw + i;
      if (d[q] === 0) continue;
      d[q] = Math.min(d[q], d[q + 1] + A, d[q + gw] + A, d[q + gw + 1] + B, d[q + gw - 1] + B);
    }
  }
  // cells to pixels: the distance from a cell's middle to the edge of the region
  let maxD = 0, pole = 0;
  for (let q = 0; q < d.length; q++) {
    if (d[q] === 0) continue;
    const v = Math.max(0, (d[q] - .5) * wc);
    d[q] = v;
    if (v > maxD) { maxD = v; pole = q; }
  }
  const pi = pole % gw, pj = (pole - pi) / gw;
  return {x0: bx0, y0: by0, wc, gw, gh, d, maxD, pole: [bx0 + (pi - .5) * wc, by0 + (pj - .5) * wc], span: Math.max(bx1 - bx0, by1 - by0)};
}

/* The line a name is written along: through (cx, cy), reading in direction (ux, uy), bowed so that its two ends lie
   `bow * length` to the side of its middle. Same interface as atlShape's spine, so atlDrawSpine can use it. */
function atlLine(cx, cy, ux, uy, bow, L) {
  const a = L > 0 ? 4 * bow / L : 0;
  return {
    at(t, off) {
      const s = a * t * t + (off || 0);
      return [cx + t * ux - s * uy, cy + t * uy + s * ux];
    }
  };
}

/* The best place for one name in a room, or null.
   o = { text: tr => width of the name in ems at that tracking, trs: trackings to try (widest first), Fcap, Fmin (pixels),
         half: half the band's height in type sizes, lines: how many lines of type the occupancy box covers,
         angles (degrees; reading up the page is negative), bows, tiltW, bowW, trW, occ (or null) }
   Returns {F, tr, L, line, cx, cy, deg, bow, score}. */
function atlPlaceName(room, o) {
  if (!room) return null;
  const {d, gw, gh, wc, x0, y0} = room, half = o.half, lines = o.lines || 1;
  const dtAt = (x, y) => {
    const i = Math.floor((x - x0) / wc) + 1, j = Math.floor((y - y0) / wc) + 1;
    return (i < 1 || j < 1 || i >= gw - 1 || j >= gh - 1) ? 0 : d[j * gw + i];
  };
  const FtopRoom = room.maxD / half;
  if (FtopRoom < o.Fmin) return null;
  // candidate middles: a sparse grid over the room, where the room is at least big enough for the smallest type
  const need0 = half * o.Fmin, cand = [];
  const sg = Math.max(1, Math.ceil(Math.sqrt(gw * gh / (o.cands || 1100))));
  for (let j = 1; j < gh - 1; j += sg) for (let i = 1; i < gw - 1; i += sg) {
    const v = d[j * gw + i];
    if (v >= need0) cand.push([x0 + (i - .5) * wc, y0 + (j - .5) * wc, v]);
  }
  cand.push([room.pole[0], room.pole[1], room.maxD]);
  if (!cand.length) return null;
  const angles = o.angles, bows = o.bows, trs = o.trs, occ = o.occ, soft = o.soft;
  const trMax = Math.max(...trs, 1e-6);
  let best = null;
  const rad = d2r => d2r * Math.PI / 180;
  const dirs = angles.map(a => { const r = rad(a); return [Math.cos(r), Math.sin(r), a]; });
  for (let F = Math.min(o.Fcap, FtopRoom); F >= o.Fmin; F *= .94) {
    if (best && F / o.Fcap + .2 < best.score) break;
    const hf = half * F, rr = F * .55 * lines;
    const here = cand.filter(c => c[2] >= hf);
    if (!here.length) continue;
    for (const tr of trs) {
      const L = F * o.text(tr), ext = L / 2 + .2 * F, dl = Math.max(.5 * F, wc * 1.5), n = Math.max(2, Math.ceil(2 * ext / dl));
      for (const c of here) {
        for (const [ux, uy, deg] of dirs) {
          for (const bow of bows) {
            const a = 4 * bow / L;
            let ok = true, clear = 0, crossed = 0;
            // the two ends and the middle first: most places fail there
            for (const t of [-ext, ext, 0]) {
              const s = a * t * t, x = c[0] + t * ux - s * uy, y = c[1] + t * uy + s * ux;
              if (dtAt(x, y) < hf) { ok = false; break; }
            }
            if (!ok) continue;
            for (let q = 0; q <= n && ok; q++) {
              const t = -ext + 2 * ext * q / n, s = a * t * t, x = c[0] + t * ux - s * uy, y = c[1] + t * uy + s * ux, v = dtAt(x, y);
              if (v < hf) { ok = false; break; }
              if (occ && occ.hit(x - rr, y - rr, x + rr, y + rr)) { ok = false; break; }
              if (soft && soft.hit(x - rr * .5, y - rr * .5, x + rr * .5, y + rr * .5)) crossed++;
              clear += Math.min(v / hf, 2.5);
            }
            if (!ok) continue;
            clear /= (n + 1);
            const dist = Math.hypot(c[0] - room.pole[0], c[1] - room.pole[1]) / (room.span || 1);
            const score = F / o.Fcap - o.tiltW * Math.pow(Math.abs(deg) / 90, .8) - o.bowW * Math.abs(bow)
              + .12 * (clear - 1) / 1.5 + o.trW * (tr / trMax) - .1 * dist - .3 * crossed / (n + 1);
            if (!best || score > best.score) best = {F, tr, L, cx: c[0], cy: c[1], ux, uy, deg, bow, score};
          }
        }
      }
    }
  }
  if (best) best.line = atlLine(best.cx, best.cy, best.ux, best.uy, best.bow, best.L);
  return best;
}
