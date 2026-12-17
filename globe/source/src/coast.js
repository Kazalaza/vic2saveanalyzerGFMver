/* Natural Earth 10 m land, minor islands and lakes (public domain), as vectors: the real coast at any zoom.
   Embedded at 1/1000 degree (about 110 m), zig-zag varint steps, gzip, base64.  Decoded once into Web Mercator world fractions. */
import {GLOBE_COAST} from './coast_data.js';
import {smoothCurve, FAR_PX} from './curves.js';

const PI = Math.PI, RAD = PI / 180, LIM = 85.0511287798 * RAD;

async function gunzip(b64) {
  const bin = atob(b64), u = new Uint8Array(bin.length);
  for (let i = 0; i < u.length; i++) u[i] = bin.charCodeAt(i);
  const s = new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(s).arrayBuffer());
}

function read(u8, q) {
  let pos = 0;
  const rd = () => { let v = 0, sh = 0, b; do { b = u8[pos++]; v += (b & 127) * Math.pow(2, sh); sh += 7; } while (b & 128); return v; };
  const un = v => (v % 2 === 0) ? v / 2 : -(v + 1) / 2;
  const nPoly = rd();
  let cap = 1 << 19, mx = new Float64Array(cap), my = new Float64Array(cap), n = 0;
  const ring = [0], poly = [0], bb = new Float64Array(nPoly * 4);
  let px = 0, py = 0;
  for (let p = 0; p < nPoly; p++) {
    const nr = rd();
    let x0 = 9, y0 = 9, x1 = -9, y1 = -9;
    for (let r = 0; r < nr; r++) {
      const np = rd();
      if (n + np > cap) { cap = Math.max(cap * 2, n + np); const a = new Float64Array(cap), b = new Float64Array(cap); a.set(mx.subarray(0, n)); b.set(my.subarray(0, n)); mx = a; my = b; }
      for (let k = 0; k < np; k++) {
        px += un(rd()); py += un(rd());
        const lon = px / q, lat = Math.max(-LIM, Math.min(LIM, py / q * RAD));
        const X = (lon + 180) / 360, Y = (1 - Math.log(Math.tan(PI / 4 + lat / 2)) / PI) / 2;
        mx[n] = X; my[n] = Y; n++;
        if (r === 0) { if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y; if (Y > y1) y1 = Y; }
      }
      ring.push(n);
    }
    poly.push(ring.length - 1);
    bb[p * 4] = x0; bb[p * 4 + 1] = y0; bb[p * 4 + 2] = x1; bb[p * 4 + 3] = y1;
  }
  return {nPoly, mx, my, ring: Uint32Array.from(ring), poly: Uint32Array.from(poly), bb};
}

let cached = null, loaded = null;
export function loadCoast() {
  if (!cached) cached = (async () => {
    const q = GLOBE_COAST.q;
    return loaded = {land: read(await gunzip(GLOBE_COAST.land), q), lake: read(await gunzip(GLOBE_COAST.lake), q)};
  })();
  return cached;
}

/** the coast once it has loaded (null before) */
export const coastNow = () => loaded;
/** the coast segments (ax, ay, bx, by in Web Mercator fractions) with an end inside the box, for finding the nearest shore */
export function coastNear(set, x0, y0, x1, y1) {
  const {nPoly, mx, my, ring, poly, bb} = set, out = [];
  for (let p = 0; p < nPoly; p++) {
    if (bb[p * 4] > x1 || bb[p * 4 + 2] < x0 || bb[p * 4 + 1] > y1 || bb[p * 4 + 3] < y0) continue;
    for (let r = poly[p]; r < poly[p + 1]; r++) {
      const s = ring[r], e = ring[r + 1]; if (e - s < 3) continue;
      for (let i = s; i < e; i++) {
        const j = i + 1 < e ? i + 1 : s, ax = mx[i], ay = my[i], bx = mx[j], by = my[j];
        if ((ax < x0 && bx < x0) || (ax > x1 && bx > x1) || (ay < y0 && by < y0) || (ay > y1 && by > y1)) continue;
        if (ax === bx && ay === by) continue;
        out.push(ax, ay, bx, by);
      }
    }
  }
  return out;
}

const bufX = [], bufY = [], outX = [], outY = [];
/** put the polyline in bufX/bufY on the path, smoothed (a span's curve depends on its own vertices and one more at each end, so a piece cut out of a ring
    comes out the same as the ring would), joined to what is already there by a straight chord */
function emitPiece(path, loop, started) {
  const n = bufX.length; if (n < 2) { bufX.length = 0; bufY.length = 0; return started; }
  let X = bufX, Y = bufY, m = n;
  if (n >= 3) { m = smoothCurve(bufX, bufY, n, loop, outX, outY); X = outX; Y = outY; }
  if (!started) path.moveTo(X[0], Y[0]); else path.lineTo(X[0], Y[0]);
  for (let i = 1; i < m; i++) path.lineTo(X[i], Y[i]);
  bufX.length = 0; bufY.length = 0; return true;
}
/** All polygons of `set` that touch the tile, as one evenodd path in tile pixels.
    A coast ring can have a hundred thousand points while the tile shows a few hundred of them, so the points far outside the tile are left out:
    a run of points that all lie in the same outside region (left of the tile, above it, in a corner...) is replaced by one straight chord,
    which stays inside that region (it is convex), so what the path encloses inside the tile does not change.  Two points are kept at each end
    of such a run, so the curves near the tile are the same as when the whole ring is drawn.  `margin` is how far out is "outside"
    (wide enough for the widest stroke anyone draws with the path). */
export function coastPath(set, z, tx, ty, size, margin = 64) {
  const sc = size * (1 << z), x0 = tx * size, y0 = ty * size, pad = 6;
  const fx0 = (x0 - pad) / sc, fy0 = (y0 - pad) / sc, fx1 = (x0 + size + pad) / sc, fy1 = (y0 + size + pad) / sc;
  const path = new Path2D(), thr = 0.3, LO = -margin, HI = size + margin;
  const code = (x, y) => (x < LO ? 1 : x > HI ? 2 : 0) | (y < LO ? 4 : y > HI ? 8 : 0);
  const cd = new Int8Array(5);                       // codes of the points i-2 .. i+2 (-1 beyond the ring's ends)
  let any = false;
  const {nPoly, mx, my, ring, poly, bb} = set;
  for (let p = 0; p < nPoly; p++) {
    if (bb[p * 4] > fx1 || bb[p * 4 + 2] < fx0 || bb[p * 4 + 1] > fy1 || bb[p * 4 + 3] < fy0) continue;
    if ((bb[p * 4 + 2] - bb[p * 4]) * sc < 0.3 && (bb[p * 4 + 3] - bb[p * 4 + 1]) * sc < 0.3) continue;
    for (let r = poly[p]; r < poly[p + 1]; r++) {
      const s = ring[r], e = ring[r + 1]; if (e - s < 3) continue;
      bufX.length = 0; bufY.length = 0;
      const cAt = i => i < s || i >= e ? -1 : code(mx[i] * sc - x0, my[i] * sc - y0);
      cd[0] = -1; cd[1] = -1; cd[2] = cAt(s); cd[3] = cAt(s + 1); cd[4] = cAt(s + 2);
      let started = false, cut = false, lx = 0, ly = 0, kept = 0;
      for (let i = s; i < e; i++) {
        const c = cd[2];
        if (c > 0 && cd[0] === c && cd[1] === c && cd[3] === c && cd[4] === c) { if (bufX.length) { started = emitPiece(path, false, started); } cut = true; }
        else {
          const x = mx[i] * sc - x0, y = my[i] * sc - y0, d2 = (x - lx) * (x - lx) + (y - ly) * (y - ly);
          if (!(bufX.length && i < e - 1 && d2 < thr)) { bufX.push(x); bufY.push(y); lx = x; ly = y; kept++; }
        }
        cd[0] = cd[1]; cd[1] = cd[2]; cd[2] = cd[3]; cd[3] = cd[4]; cd[4] = cAt(i + 3);
      }
      started = emitPiece(path, !cut, started);
      if (started && kept >= 3) { path.closePath(); any = true; }
    }
  }
  return any ? path : null;
}
