/* Province raster -> shared-edge vector borders.

   The game's map is a raster, one id per pixel.  Everything the globe draws is vector, so the borders are traced out of it:

   1. every pixel corner where the ids around it differ gets a 4-bit mask of the edges that leave it;
   2. corners with three or more edges are junctions; the chains of edges between them are ARCS, each with the id on its
      left and on its right, so a border between two provinces exists exactly once and both of them draw the same line;
   3. an arc is smoothed along its length (a Gaussian over the staircase, ends held fixed) and thinned, so a diagonal border
      is a clean line and not a flight of steps;
   4. a province's RING is its arcs chained end to end, with the province on the left of each.

   All the sea provinces count as one class (SEA): the borders between sea zones are not wanted.

   Nothing here touches the DOM: it runs in a browser and in node. */

export const SEA = -2;          // class of every sea province
const OUT = -1;                 // outside the raster

export function decodeRuns(runs, w, h) {
  const grid = new Int32Array(w * h);
  let at = 0;
  const n = runs.length;
  let i = 0;
  while (i < n) {
    let j = runs.indexOf(' ', i); if (j < 0) j = n;
    if (j > i) {
      const tok = runs.slice(i, j), dot = tok.indexOf('.');
      const pid = parseInt(dot < 0 ? tok : tok.slice(0, dot), 36);
      const run = dot < 0 ? 1 : parseInt(tok.slice(dot + 1), 36);
      grid.fill(pid, at, at + run); at += run;
    }
    i = j + 1;
  }
  return grid;
}

/* Trace.  `cls` is the raster with sea provinces already folded into SEA.
   Returns {px, py (Float32 vertex lists in raster pixels), start (arc i uses vertices start[i]..start[i+1]-1),
            left, right (class ids), closed (1 when the arc is a loop with no junction)} */
export function traceArcs(cls, w, h) {
  const W1 = w + 1;
  const P = (x, y) => (x < 0 || y < 0 || x >= w || y >= h) ? OUT : cls[y * w + x];
  const mask = new Uint8Array(W1 * (h + 1));            // E=1 S=2 W=4 N=8
  for (let y = 0; y <= h; y++) {
    for (let x = 0; x <= w; x++) {
      const a = P(x - 1, y - 1), b = P(x, y - 1), c = P(x - 1, y), d = P(x, y);
      let m = 0;
      if (b !== d) m |= 1;
      if (c !== d) m |= 2;
      if (a !== c) m |= 4;
      if (a !== b) m |= 8;
      mask[y * W1 + x] = m;
    }
  }
  const DX = [1, 0, -1, 0], DY = [0, 1, 0, -1], BIT = [1, 2, 4, 8];   // E S W N
  const pop = m => (m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1) + ((m >> 3) & 1);
  const used = new Uint8Array(W1 * (h + 1));            // same bits: which outgoing edges of a corner are consumed
  // growing outputs
  let cap = 1 << 20, px = new Float32Array(cap), py = new Float32Array(cap), np = 0;
  const starts = [], L = [], R = [], closed = [];
  const push = (x, y) => { if (np === cap) { cap *= 2; const a = new Float32Array(cap); a.set(px); px = a; const b = new Float32Array(cap); b.set(py); py = b; } px[np] = x; py[np++] = y; };
  const sides = (x, y, d) => {                          // [left, right] ids for the edge leaving corner (x,y) in direction d
    if (d === 0) return [P(x, y - 1), P(x, y)];         // east: north side is on the left
    if (d === 2) return [P(x - 1, y), P(x - 1, y - 1)]; // west: south side on the left
    if (d === 1) return [P(x, y), P(x - 1, y)];         // south: east side on the left
    return [P(x - 1, y - 1), P(x, y - 1)];              // north: west side on the left
  };
  const walk = (x0, y0, d0) => {
    const [l, r] = sides(x0, y0, d0);
    starts.push(np); L.push(l); R.push(r);
    let x = x0, y = y0, d = d0;
    push(x, y);
    for (;;) {
      used[y * W1 + x] |= BIT[d];
      x += DX[d]; y += DY[d];
      used[y * W1 + x] |= BIT[(d + 2) & 3];             // the edge is consumed from both ends
      push(x, y);
      const m = mask[y * W1 + x];
      if (pop(m) >= 3) { closed.push(0); return; }
      if (x === x0 && y === y0) { closed.push(1); return; }
      // degree 2: leave by the edge that is not the one we came in by
      const back = (d + 2) & 3;
      let nd = -1;
      for (let k = 0; k < 4; k++) if (k !== back && (m & BIT[k])) { nd = k; break; }
      if (nd < 0) { closed.push(0); return; }
      d = nd;
    }
  };
  // arcs that start at junctions
  for (let y = 0; y <= h; y++) {
    for (let x = 0; x <= w; x++) {
      const m = mask[y * W1 + x];
      if (!m || pop(m) < 3) continue;
      for (let d = 0; d < 4; d++) if ((m & BIT[d]) && !(used[y * W1 + x] & BIT[d])) walk(x, y, d);
    }
  }
  // loops that have no junction on them (an island province, a hole)
  for (let y = 0; y <= h; y++) {
    for (let x = 0; x <= w; x++) {
      const m = mask[y * W1 + x];
      if (!m) continue;
      for (let d = 0; d < 4; d++) if ((m & BIT[d]) && !(used[y * W1 + x] & BIT[d])) walk(x, y, d);
    }
  }
  starts.push(np);
  return {px: px.slice(0, np), py: py.slice(0, np), start: Int32Array.from(starts), left: Int32Array.from(L), right: Int32Array.from(R), closed: Uint8Array.from(closed)};
}

/* Smooth every arc along its length and thin it.  sigma is in raster pixels; tol is the thinning tolerance. */
export function smoothArcs(T, sigma = 1.7, tol = 0.1) {
  const n = T.left.length;
  const half = Math.max(1, Math.ceil(sigma * 2.5));
  const ker = new Float64Array(2 * half + 1);
  let ks = 0;
  for (let k = -half; k <= half; k++) { const v = Math.exp(-k * k / (2 * sigma * sigma)); ker[k + half] = v; ks += v; }
  for (let k = 0; k < ker.length; k++) ker[k] /= ks;
  const outX = [], outY = [], start = [0];
  const tx = [], ty = [];
  for (let a = 0; a < n; a++) {
    const s = T.start[a], e = T.start[a + 1], m = e - s;          // m points; closed arcs repeat the first point last
    const closed = T.closed[a] === 1;
    let X, Y, A0 = 0;
    if (closed) {                                                   // small islands and holes: an octagon of the same area; bigger loops keep their area
      const cnt = m - 1; let cx = 0, cy = 0;
      for (let i = 0; i < cnt; i++) { const j = i + 1; A0 += T.px[s + i] * T.py[s + j] - T.px[s + j] * T.py[s + i]; cx += T.px[s + i]; cy += T.py[s + i]; }
      A0 /= 2; cx /= cnt; cy /= cnt;
      if (cnt <= 8) {
        const r = Math.sqrt(Math.abs(A0) / (2 * Math.SQRT2)), sg = A0 < 0 ? -1 : 1;
        for (let k = 0; k <= 8; k++) { const ang = sg * (k % 8) * Math.PI / 4 + Math.PI / 8; outX.push(cx + r * Math.cos(ang)); outY.push(cy + r * Math.sin(ang)); }
        start.push(outX.length); continue;
      }
    }
    if (m < 3 && !closed) { X = [T.px[s], T.px[e - 1]]; Y = [T.py[s], T.py[e - 1]]; }
    else {
      const cnt = closed ? m - 1 : m;
      const get = (i, ax) => {
        const A = ax ? T.py : T.px;
        if (closed) return A[s + (((i % cnt) + cnt) % cnt)];
        if (i < 0) return 2 * A[s] - A[s - i];                 // reflect through the end point
        if (i >= m) return 2 * A[e - 1] - A[e - 1 - (i - (m - 1))];
        return A[s + i];
      };
      X = new Array(cnt); Y = new Array(cnt);
      const hk = Math.min(half, closed ? cnt : m - 1);
      for (let i = 0; i < cnt; i++) {
        if (!closed && (i === 0 || i === m - 1)) { X[i] = T.px[s + i]; Y[i] = T.py[s + i]; continue; }
        let sx = 0, sy = 0, ws = 0;
        for (let k = -hk; k <= hk; k++) { const wgt = ker[k + half]; sx += wgt * get(i + k, 0); sy += wgt * get(i + k, 1); ws += wgt; }
        X[i] = sx / ws; Y[i] = sy / ws;
      }
      if (closed) {
        let A1 = 0, cx = 0, cy = 0; const cnt = X.length;
        for (let i = 0; i < cnt; i++) { const j = (i + 1) % cnt; A1 += X[i] * Y[j] - X[j] * Y[i]; cx += X[i]; cy += Y[i]; }
        A1 /= 2; cx /= cnt; cy /= cnt;
        if (Math.abs(A1) > 0.5 && A1 * A0 > 0) { const k = Math.sqrt(Math.abs(A0 / A1)); for (let i = 0; i < cnt; i++) { X[i] = cx + (X[i] - cx) * k; Y[i] = cy + (Y[i] - cy) * k; } }
        X.push(X[0]); Y.push(Y[0]);
      }
    }
    // thin: Douglas-Peucker with a stack
    const N = X.length, keep = new Uint8Array(N);
    keep[0] = 1; keep[N - 1] = 1;
    if (closed && N > 8) { // a loop needs a second anchor: the point farthest from the start
      let bi = 1, bd = -1;
      for (let i = 1; i < N - 1; i++) { const d = (X[i] - X[0]) ** 2 + (Y[i] - Y[0]) ** 2; if (d > bd) { bd = d; bi = i; } }
      keep[bi] = 1;
    }
    const stack = [];
    let last = 0;
    for (let i = 1; i < N; i++) if (keep[i]) { stack.push([last, i]); last = i; }
    while (stack.length) {
      const [i0, i1] = stack.pop();
      if (i1 - i0 < 2) continue;
      const dx = X[i1] - X[i0], dy = Y[i1] - Y[i0], dl = Math.hypot(dx, dy);
      let bi = -1, bd = tol;
      for (let i = i0 + 1; i < i1; i++) {
        const d = dl < 1e-9 ? Math.hypot(X[i] - X[i0], Y[i] - Y[i0]) : Math.abs((X[i] - X[i0]) * dy - (Y[i] - Y[i0]) * dx) / dl;
        if (d > bd) { bd = d; bi = i; }
      }
      if (bi >= 0) { keep[bi] = 1; stack.push([i0, bi], [bi, i1]); }
    }
    for (let i = 0; i < N; i++) if (keep[i]) { outX.push(X[i]); outY.push(Y[i]); }
    start.push(outX.length);
  }
  return {px: Float32Array.from(outX), py: Float32Array.from(outY), start: Int32Array.from(start), left: T.left, right: T.right, closed: T.closed};
}

/* Province rings: per class id, a list of rings, each a list of signed arc references (arc index + 1, negative when the arc
   is walked backwards).  The class is on the left of every reference's direction. */
export function buildRings(T) {
  const n = T.left.length, W = null;
  const first = new Map();     // class -> array of {a, rev}
  const add = (c, a, rev) => { if (c < 0 && c !== SEA) return; let l = first.get(c); if (!l) first.set(c, l = []); l.push(rev ? -(a + 1) : a + 1); };
  for (let a = 0; a < n; a++) { add(T.left[a], a, false); add(T.right[a], a, true); }
  const ends = (ref) => {      // start and end vertex index of a directed arc
    const a = Math.abs(ref) - 1, s = T.start[a], e = T.start[a + 1] - 1;
    return ref > 0 ? [s, e] : [e, s];
  };
  const out = new Map();
  for (const [c, refs] of first) {
    const byStart = new Map();
    for (const r of refs) { const [s] = ends(r); const key = T.vkey[s]; let l = byStart.get(key); if (!l) byStart.set(key, l = []); l.push(r); }
    const used = new Set(), rings = [];
    for (const r0 of refs) {
      if (used.has(r0)) continue;
      const ring = [r0]; used.add(r0);
      let [, e] = ends(r0), key = T.vkey[e], guard = 0;
      const startKey = T.vkey[ends(r0)[0]];
      while (key !== startKey && guard++ < 100000) {
        const l = byStart.get(key);
        let nxt = 0;
        if (l) for (const r of l) if (!used.has(r)) { nxt = r; break; }
        if (!nxt) break;
        used.add(nxt); ring.push(nxt);
        key = T.vkey[ends(nxt)[1]];
      }
      rings.push(ring);
    }
    out.set(c, rings);
  }
  return out;
}

/* A corner's identity, kept from before smoothing (smoothed vertices are not on the grid): arcs meet at their end points, which
   smoothing does not move, so end points are matched by their raster position. */
export function addVertexKeys(T, w) {
  const vk = new Float64Array(T.px.length);
  for (let i = 0; i < vk.length; i++) vk[i] = Math.round(T.py[i]) * (w + 1) + Math.round(T.px[i]);
  T.vkey = vk;
  return T;
}
