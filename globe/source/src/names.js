/* Nation names, set the way a map-maker sets them: in capitals of a period face, spaced out over the land they name, as level as the
   land allows and gently curved with it, in two lines where one would be cramped.

   A nation is named on each stretch of its land (a territory: provinces of one owner that touch), colonies included.  The lettering is laid
   ONCE per date, on the ground: each name has fixed places for its letters (on the Earth), a size in metres, and a shape fitted to the territory.
   Nothing is worked out again while the view moves; each frame only projects the letters and draws them, so a name stays where it is, grows
   as you come closer and fades when it is too small to read or too big to be a label.  Where two names would meet on the ground the bigger
   territory keeps its size and the other one is set smaller, or waits until the bigger one has faded out. */
import {Cartesian3, Ellipsoid, Matrix4} from "@cesium/engine";
import {SERIF, onFontsReady} from './fonts.js';

const E = Ellipsoid.WGS84, EPS = 1e-4, DEG = Math.PI / 180;
const sstep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;

function shortName(n) {
  n = (n || '').replace(/^The /, '');
  if (n.length > 17) { const i = n.lastIndexOf(' of '); if (i > 0) n = n.slice(i + 4); }
  return n;
}

/** which provinces touch which (from the arcs of the borders), once per save */
function adjacency(geo) {
  if (geo._adj) return geo._adj;
  const S = geo.S, adj = new Map();
  for (let a = 0; a < S.left.length; a++) {
    const l = S.left[a], r = S.right[a]; if (!(l > 0 && r > 0) || l === r) continue;
    let x = adj.get(l); if (!x) adj.set(l, x = new Set()); x.add(r);
    let y = adj.get(r); if (!y) adj.set(r, y = new Set()); y.add(l);
  }
  return geo._adj = adj;
}

/** the territories of one date: per stretch of one nation's land, its name and its provinces' places (on the Earth), sizes and areas */
export function nationTerritories(doc, geo, own, date) {
  const map = doc.map, cen = geo.cen, adj = adjacency(geo), ll = [0, 0], seen = new Set(), out = [];
  const px = p => cen.x[p] / cen.n[p], py = p => cen.y[p] / cen.n[p], t1 = new Cartesian3(), t2 = new Cartesian3();
  for (const [p0, t] of own) {
    if (seen.has(p0) || !(cen.n[p0] > 0)) continue;
    const comp = [p0]; seen.add(p0);
    for (let i = 0; i < comp.length; i++) for (const q of adj.get(comp[i]) || []) if (!seen.has(q) && own.get(q) === t && cen.n[q] > 0) { seen.add(q); comp.push(q); }
    let total = 0; for (const p of comp) total += cen.n[p];
    if (total < 14) continue;                                                     // a speck of an island
    const n = comp.length, xyz = new Float64Array(n * 3), up = new Float64Array(n * 3), w = new Float32Array(n), r = new Float32Array(n);
    comp.forEach((p, i) => {
      geo.lonLat(px(p), py(p), ll);
      Cartesian3.fromRadians(ll[0], ll[1], 0, E, t1); E.geodeticSurfaceNormal(t1, t2);
      xyz[i * 3] = t1.x; xyz[i * 3 + 1] = t1.y; xyz[i * 3 + 2] = t1.z; up[i * 3] = t2.x; up[i * 3 + 1] = t2.y; up[i * 3 + 2] = t2.z;
      w[i] = cen.n[p]; r[i] = Math.sqrt(cen.n[p] / Math.PI) * 7136 * Math.cos(ll[1]);       // area in map pixels, radius in metres
    });
    const tag = map.tags[t], hist = doc.nameHistory[tag];
    out.push({tag, name: shortName((hist && hist[date]) || doc.tagNames[tag] || tag), n, xyz, up, w, r, weight: total});
  }
  out.sort((a, b) => b.weight - a.weight);
  return out;
}

const R_EARTH = 6371000;
const SCALES = [1, 0.86, 0.74, 0.64, 0.55];
const F_SHOW = [7.5, 11], F_BIG = [95, 160];                       // on-screen letter height (px) where a name fades in, and where it fades out

const dot3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm3 = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };

/** the fixed frame of a territory: centre on the globe, the tangent plane there, the direction and bend of its lettering, and its extent in metres */
function territoryFrame(T) {
  const n = T.n, U = new Float64Array(n * 3);
  let cx = 0, cy = 0, cz = 0;
  for (let i = 0; i < n; i++) {
    const x = T.xyz[i * 3], y = T.xyz[i * 3 + 1], z = T.xyz[i * 3 + 2], l = Math.hypot(x, y, z);
    U[i * 3] = x / l; U[i * 3 + 1] = y / l; U[i * 3 + 2] = z / l; const w = T.w[i]; cx += w * U[i * 3]; cy += w * U[i * 3 + 1]; cz += w * U[i * 3 + 2];
  }
  const c = norm3([cx, cy, cz]);
  let e = [-c[1], c[0], 0]; if (Math.hypot(e[0], e[1]) < 1e-6) e = [1, 0, 0]; e = norm3(e);
  const nn = [c[1] * e[2] - c[2] * e[1], c[2] * e[0] - c[0] * e[2], c[0] * e[1] - c[1] * e[0]];
  // the provinces in the tangent plane (azimuthal equidistant, metres)
  const X = new Float64Array(n), Y = new Float64Array(n);
  let M = 0;
  for (let i = 0; i < n; i++) {
    const u = [U[i * 3], U[i * 3 + 1], U[i * 3 + 2]], th = Math.acos(clamp(dot3(u, c), -1, 1)), a = dot3(u, e), b = dot3(u, nn), sl = Math.hypot(a, b);
    if (sl > 1e-12) { X[i] = R_EARTH * th * a / sl; Y[i] = R_EARTH * th * b / sl; }
    M += T.w[i];
  }
  let mx = 0, my = 0; for (let i = 0; i < n; i++) { mx += T.w[i] * X[i]; my += T.w[i] * Y[i]; } mx /= M; my /= M;
  let sxx = 0, sxy = 0, syy = 0;
  for (let i = 0; i < n; i++) { const dx = X[i] - mx, dy = Y[i] - my, w = T.w[i], r2 = T.r[i] * T.r[i] / 4; sxx += w * (dx * dx + r2); sxy += w * dx * dy; syy += w * (dy * dy + r2); }
  sxx /= M; sxy /= M; syy /= M;
  const tr = sxx + syy, df = Math.sqrt(((sxx - syy) / 2) ** 2 + sxy * sxy), l1 = tr / 2 + df, l2 = Math.max(1, tr / 2 - df);
  const maxTilt = (l2 / l1 < 0.3 ? 48 : 30) * DEG, th = clamp(0.5 * Math.atan2(2 * sxy, sxx - syy), -maxTilt, maxTilt);
  const cs = Math.cos(th), sn = Math.sin(th);
  const varU = sxx * cs * cs + 2 * sxy * cs * sn + syy * sn * sn, varV = sxx * sn * sn - 2 * sxy * cs * sn + syy * cs * cs;
  const L = Math.sqrt(12 * Math.max(varU, 1)), Tn = Math.sqrt(12 * Math.max(varV, 1));
  // the base line: a gentle curve through the land (v = a0 + a1 u + a2 u^2 in the frame of the text)
  let a0 = 0, a1 = 0, a2 = 0;
  if (n >= 3) {
    const s = L / 2 || 1; let S0 = 0, S1 = 0, S2 = 0, S3 = 0, S4 = 0, T0 = 0, T1 = 0, T2 = 0;
    for (let i = 0; i < n; i++) {
      const dx = X[i] - mx, dy = Y[i] - my, w = T.w[i], u = (dx * cs + dy * sn) / s, v = -dx * sn + dy * cs;
      S0 += w; S1 += w * u; S2 += w * u * u; S3 += w * u ** 3; S4 += w * u ** 4; T0 += w * v; T1 += w * u * v; T2 += w * u * u * v;
    }
    const det = S0 * (S2 * S4 - S3 * S3) - S1 * (S1 * S4 - S3 * S2) + S2 * (S1 * S3 - S2 * S2);
    if (Math.abs(det) > 1e-9 * S0 * S0 * S0) {
      const b0 = (T0 * (S2 * S4 - S3 * S3) - S1 * (T1 * S4 - S3 * T2) + S2 * (T1 * S3 - S2 * T2)) / det;
      const b1 = (S0 * (T1 * S4 - S3 * T2) - T0 * (S1 * S4 - S3 * S2) + S2 * (S1 * T2 - T1 * S2)) / det;
      const b2 = (S0 * (S2 * T2 - T1 * S3) - S1 * (S1 * T2 - T1 * S2) + T0 * (S1 * S3 - S2 * S2)) / det;
      a0 = clamp(b0, -0.22 * Tn, 0.22 * Tn); a1 = clamp(b1 / s, -0.45, 0.45); a2 = clamp(0.8 * b2 / (s * s), -0.6 / L, 0.6 / L);
    }
  }
  return {c, e, nn, mx, my, cs, sn, L, Tn, a0, a1, a2, cu: [c[0] + 0, c[1], c[2]]};
}

/** a point of the text frame (u along the text, v across, metres; origin at the centre of mass) on the Earth: ECEF at the surface */
function framePoint(F, u, v, out) {
  const X = F.mx + u * F.cs - v * F.sn, Y = F.my + u * F.sn + v * F.cs, d = Math.hypot(X, Y), ang = d / R_EARTH;
  let dx, dy, dz;
  if (d < 1e-3) { dx = F.c[0]; dy = F.c[1]; dz = F.c[2]; }
  else { const ca = Math.cos(ang), sa = Math.sin(ang) / d; dx = F.c[0] * ca + (F.e[0] * X + F.nn[0] * Y) * sa; dy = F.c[1] * ca + (F.e[1] * X + F.nn[1] * Y) * sa; dz = F.c[2] * ca + (F.e[2] * X + F.nn[2] * Y) * sa; }
  const p = E.scaleToGeodeticSurface(new Cartesian3(dx * 6.4e6, dy * 6.4e6, dz * 6.4e6), new Cartesian3());
  out[0] = p.x; out[1] = p.y; out[2] = p.z; return out;
}

export class Names {
  constructor(scene, host) {
    this.scene = scene;
    this.cv = document.createElement('canvas'); this.cv.className = 'names'; host.appendChild(this.cv);
    this.cv.style.opacity = '0.7';                                  // the lettering lies over the land a little transparent
    this.ctx = this.cv.getContext('2d'); this.terr = []; this.labels = []; this.on = true; this.last = ''; this.em = new Map(); this.sprites = new Map();
    this._VP = new Matrix4();
    scene.postRender.addEventListener(() => this.draw());
    onFontsReady(() => { this.em.clear(); this.sprites.clear(); this.layout(); this.last = ''; if (scene.requestRender) scene.requestRender(); });
  }
  set(terr) { this.terr = terr; this.layout(); this.last = ''; }

  /** the width of a text in capitals, in ems, in the lettering face */
  emw(text) {
    let w = this.em.get(text); if (w !== undefined) return w;
    const g = this.ctx; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.font = `700 100px ${SERIF}`; w = g.measureText(text).width / 100; g.restore();
    if (this.em.size > 3000) this.em.clear();
    this.em.set(text, w); return w;
  }

  /** the letters of one name at one scale: for each of the two readings (as is, and turned half round for when the globe is seen upside down)
      the places of the letters on the Earth and the direction the line runs there */
  place(T, F, scale) {
    const name = T.name.toUpperCase(), words = name.split(' '), W1 = this.emw(name), nch = name.length;
    let lines = [name], f = Math.min(0.62 * F.Tn, 0.92 * F.L / (W1 + 0.06 * (nch - 1)));
    if (words.length > 1 && nch > 9) {
      const a = splitName(name), wmax = Math.max(...a.map(q => this.emw(q))), nmax = Math.max(...a.map(q => q.length));
      const fit2 = Math.min(0.40 * F.Tn, 0.92 * F.L / (wmax + 0.06 * (nmax - 1)));
      if (fit2 > f * 1.25) { lines = a; f = fit2; }
    }
    f *= scale;
    const lh = f * 1.02, nl = lines.length, tmp = [0, 0, 0], tmp2 = [0, 0, 0], res = [[], []];
    let reach = 0;
    for (let li = 0; li < nl; li++) {
      const chars = Array.from(lines[li]), adv = chars.map(q => q === ' ' ? 0.3 : this.emw(q)), sum = adv.reduce((p, q) => p + q, 0);
      const t = clamp(((0.9 * F.L * scale) / f - sum) / Math.max(1, chars.length - 1), 0.06, 0.6);
      const Wt = f * (sum + t * (chars.length - 1)), half = Wt * 0.62 + f;
      const steps = 48, us = [0], ss = [0]; let s = 0, pu = 0;                                    // arc length along the curve from the middle
      for (let k = 1; k <= steps; k++) { const u = half * k / steps, mid = (pu + u) / 2; s += Math.sqrt(1 + (F.a1 + 2 * F.a2 * mid) ** 2) * (u - pu); us.push(u); ss.push(s); pu = u; }
      const uOf = sArc => { const sg = Math.sign(sArc), sa = Math.abs(sArc); let k = 1; while (k < ss.length - 1 && ss[k] < sa) k++; const f1 = (sa - ss[k - 1]) / Math.max(1e-9, ss[k] - ss[k - 1]); return sg * (us[k - 1] + f1 * (us[k] - us[k - 1])); };
      let pos = -Wt / 2;
      for (let i = 0; i < chars.length; i++) {
        const aw = f * adv[i], sA = pos + aw / 2; pos += aw + f * t;
        if (chars[i] === ' ') continue;
        for (let variant = 0; variant < 2; variant++) {
          const dir = variant ? -1 : 1, u = uOf(dir * sA), slope = F.a1 + 2 * F.a2 * u, curve = F.a0 + F.a1 * u + F.a2 * u * u;
          const v = curve + (variant ? (li - (nl - 1) / 2) : ((nl - 1) / 2 - li)) * lh, nrm = Math.hypot(1, slope), du = dir / nrm * 0.25 * f, dv = dir * slope / nrm * 0.25 * f;
          framePoint(F, u, v, tmp); framePoint(F, u + du, v + dv, tmp2);
          const tx = tmp2[0] - tmp[0], ty = tmp2[1] - tmp[1], tz = tmp2[2] - tmp[2], tl = Math.hypot(tx, ty, tz) || 1;
          res[variant].push({ch: chars[i], x: tmp[0], y: tmp[1], z: tmp[2], tx: tx / tl, ty: ty / tl, tz: tz / tl, li});
          if (!variant) reach = Math.max(reach, Math.hypot(u, v) + f);
        }
      }
    }
    return {f, A: res[0], B: res[1], lines: nl, reach};
  }

  /** all the names of the date, laid on the ground once (see the top of the file) */
  layout() {
    const labels = [];
    for (const T of this.terr) {
      let F; try { F = territoryFrame(T); } catch (e) { continue; }
      if (!(F.L > 0) || !(F.Tn > 0)) continue;
      labels.push({T, F, cx: F.c[0], cy: F.c[1], cz: F.c[2], flip: false, alpha: 0, blockers: [], lay: null});
    }
    // bigger territories first; each takes its place on the ground, the next ones are set smaller where they would meet it
    const done = [];
    for (let li = 0; li < labels.length; li++) {
      const L = labels[li], F = L.F; let lay = null, hits = [];
      for (const sc of SCALES) {
        lay = this.place(L.T, F, sc); hits = [];
        for (let qi = 0; qi < done.length; qi++) {
          const Q = labels[done[qi]], q = Q.lay;
          const d = R_EARTH * Math.acos(clamp(L.cx * Q.cx + L.cy * Q.cy + L.cz * Q.cz, -1, 1));
          if (d > lay.reach + q.reach) continue;
          let hit = false; const rr = 0.52 * (lay.f + q.f);
          for (const a of lay.A) { for (const b of q.A) { const dx = a.x - b.x, dy = a.y - b.y, dz = a.z - b.z; if (dx * dx + dy * dy + dz * dz < rr * rr) { hit = true; break; } } if (hit) break; }
          if (hit) hits.push(done[qi]);
        }
        if (!hits.length) break;
      }
      L.lay = lay; L.blockers = hits; done.push(li);
    }
    this.labels = labels;
  }

  /** a letter drawn once at a size and kept: letter, strokes and all */
  sprite(ch, fb, dpr) {
    const key = ch + '|' + fb + '|' + dpr; let sp = this.sprites.get(key); if (sp) return sp;
    const lw = Math.max(1.5, fb * 0.1), pad = Math.ceil(lw) + 2, w = Math.ceil(fb * 1.1 + 2 * pad), h = Math.ceil(fb * 1.3 + 2 * pad);
    const cv = document.createElement('canvas'); cv.width = Math.ceil(w * dpr); cv.height = Math.ceil(h * dpr);
    const g = cv.getContext('2d'); g.scale(dpr, dpr); g.font = `700 ${fb}px ${SERIF}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    g.lineWidth = lw; g.strokeStyle = 'rgba(26,16,8,0.8)'; g.strokeText(ch, w / 2, h / 2); g.fillStyle = '#f5ead0'; g.fillText(ch, w / 2, h / 2);
    sp = {cv, w, h}; if (this.sprites.size > 1500) this.sprites.clear(); this.sprites.set(key, sp); return sp;
  }

  draw() {
    const sc = this.scene, cv = this.cv, dpr = window.devicePixelRatio || 1;
    const W = sc.canvas.clientWidth, H = sc.canvas.clientHeight;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + 'px'; cv.style.height = H + 'px'; this.last = ''; }
    const cam = sc.camera, c = cam.positionWC, d = cam.directionWC;
    const key = [c.x, c.y, c.z, d.x, d.y, d.z, W, H, this.labels.length, this.on].map(v => typeof v === 'number' ? Math.round(v) : v).join('|');
    if (key === this.last) return;
    this.last = key;
    const g = this.ctx; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    if (!this.on || !this.labels.length) return;
    const m = Matrix4.multiply(cam.frustum.projectionMatrix, cam.viewMatrix, this._VP);
    const focal = (H / 2) / Math.tan((cam.frustum.fovy || 1) / 2), cl = Math.hypot(c.x, c.y, c.z);
    const proj = (x, y, z, out) => {
      const cw = m[3] * x + m[7] * y + m[11] * z + m[15]; if (cw < EPS) return false;
      out[0] = ((m[0] * x + m[4] * y + m[8] * z + m[12]) / cw * 0.5 + 0.5) * W; out[1] = (1 - ((m[1] * x + m[5] * y + m[9] * z + m[13]) / cw * 0.5 + 0.5)) * H; return true;
    };
    const p0 = [0, 0], p1 = [0, 0], labels = this.labels;
    for (const L of labels) {
      L.alpha = 0;
      // too small to read, too big to be a label, or turned away?
      const dx = c.x - L.cx * R_EARTH, dy = c.y - L.cy * R_EARTH, dz = c.z - L.cz * R_EARTH, dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
      const facing = (L.cx * dx + L.cy * dy + L.cz * dz) / dist; if (facing < 0.1) continue;
      const fs = L.lay.f * focal / dist;
      const a = clamp((fs - F_SHOW[0]) / (F_SHOW[1] - F_SHOW[0]), 0, 1) * (1 - clamp((fs - F_BIG[0]) / (F_BIG[1] - F_BIG[0]), 0, 1)) * clamp((facing - 0.1) / 0.25, 0, 1);
      if (a <= 0.01) continue;
      for (const b of L.blockers) if (labels[b].alpha > 0.05) { L.alpha = -1; break; }                // a bigger name that is in view has the place
      if (L.alpha < 0) { L.alpha = 0; continue; }
      L.alpha = a;
      // the reading that is the right way up on the screen: from the first letter to the last of the longest line
      let first = null, last = null; const A = L.lay.A;
      for (const l of A) { if (l.li === 0) { if (!first) first = l; last = l; } }
      if (first && last && first !== last && proj(first.x, first.y, first.z, p0) && proj(last.x, last.y, last.z, p1)) {
        const vx = p1[0] - p0[0], len = Math.hypot(vx, p1[1] - p0[1]);
        if (vx < -0.12 * len) L.flip = true; else if (vx > 0.12 * len) L.flip = false;
      }
      const list = L.flip ? L.lay.B : A, fb = Math.max(6, Math.round(Math.pow(1.12, Math.round(Math.log(Math.max(fs, 6)) / Math.log(1.12))) * 2) / 2), k = fs / fb, step = 0.25 * L.lay.f;
      g.globalAlpha = a * 0.95;
      for (const l of list) {
        if (!proj(l.x, l.y, l.z, p0)) continue;
        if (p0[0] < -fs * 2 || p0[0] > W + fs * 2 || p0[1] < -fs * 2 || p0[1] > H + fs * 2) continue;
        if (!proj(l.x + l.tx * step, l.y + l.ty * step, l.z + l.tz * step, p1)) continue;
        const ang = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]);
        const sp = this.sprite(l.ch, fb, dpr);
        g.setTransform(dpr * Math.cos(ang) * k, dpr * Math.sin(ang) * k, -dpr * Math.sin(ang) * k, dpr * Math.cos(ang) * k, dpr * p0[0], dpr * p0[1]);
        g.drawImage(sp.cv, -sp.w / 2, -sp.h / 2, sp.w, sp.h);
      }
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    g.globalAlpha = 1;
  }
}

function splitName(s) {
  const w = s.split(' '); let best = 1, bd = 1e9;
  for (let i = 1; i < w.length; i++) { const d = Math.abs(w.slice(0, i).join(' ').length - w.slice(i).join(' ').length); if (d < bd) { bd = d; best = i; } }
  return [w.slice(0, best).join(' '), w.slice(best).join(' ')];
}
