/* ======================================================================================================
   Atlas plate, part 1: geometry.
   The province map is a raster. An atlas wants lines. Everything here turns the part of the raster a picture shows
   into shared boundary arcs (every boundary between two provinces is one arc, traced once, smoothed once), which the
   drawing then fills, strokes and merges into countries, states and coasts without a gap or an overlap anywhere.
   Pure functions: nothing here touches the page except through the arguments.
   ====================================================================================================== */

/* The labels of a part of the map: the province in each pixel, 0 for water (every sea and lake province is one label),
   and the raw province numbers kept beside them for the names of seas. */
let atlSeaFlag = null;
function atlSeaFlags() {
  if (!atlSeaFlag) {
    const top = Math.max(populationProvinceTop(), 0);
    atlSeaFlag = new Uint8Array(top + 2);
    mapSea.forEach(p => { if (p >= 0 && p <= top) atlSeaFlag[p] = 1; });
  }
  return atlSeaFlag;
}
function atlCrop(frame, margin, st) {
  mapDecoded();
  st = st || 1;
  const x0 = Math.max(0, Math.floor(frame.x0) - margin), y0 = Math.max(0, Math.floor(frame.y0) - margin);
  const x1 = Math.min(MAP.w, Math.ceil(frame.x0 + frame.width) + margin), y1 = Math.min(MAP.h, Math.ceil(frame.y0 + frame.height) + margin);
  const w = Math.max(1, Math.ceil((x1 - x0) / st)), h = Math.max(1, Math.ceil((y1 - y0) / st)), L = new Int32Array(w * h), raw = new Int32Array(w * h), sea = atlSeaFlags();
  for (let y = 0; y < h; y++) {
    const sy = Math.min(MAP.h - 1, y0 + y * st + (st >> 1)) * MAP.w;
    let b = y * w;
    for (let x = 0; x < w; x++, b++) {
      const p = mapProv[sy + Math.min(MAP.w - 1, x0 + x * st + (st >> 1))];
      raw[b] = p;
      L[b] = (p <= 0 || p >= sea.length || sea[p]) ? 0 : p;
    }
  }
  return {x0, y0, w, h, L, raw, st};
}

/* Connected pieces of the pixels `pred` picks, each handed to `cb(queue, length, touchesEdge)`. */
function atlPieces(L, w, h, pred, cb) {
  const n = w * h, seen = new Uint8Array(n), q = new Int32Array(n);
  for (let s = 0; s < n; s++) {
    if (seen[s] || !pred(L[s])) continue;
    let head = 0, tail = 0, edge = false;
    q[tail++] = s; seen[s] = 1;
    while (head < tail) {
      const i = q[head++], x = i % w, y = (i - x) / w;
      if (x === 0 || y === 0 || x === w - 1 || y === h - 1) edge = true;
      if (x > 0 && !seen[i - 1] && pred(L[i - 1])) { seen[i - 1] = 1; q[tail++] = i - 1; }
      if (x < w - 1 && !seen[i + 1] && pred(L[i + 1])) { seen[i + 1] = 1; q[tail++] = i + 1; }
      if (y > 0 && !seen[i - w] && pred(L[i - w])) { seen[i - w] = 1; q[tail++] = i - w; }
      if (y < h - 1 && !seen[i + w] && pred(L[i + w])) { seen[i + w] = 1; q[tail++] = i + w; }
    }
    cb(q, tail, edge);
  }
}
/* The game marks every pond and every one-pixel rock as a province of its own. A pond wholly inside the land and smaller than
   `lake` pixels becomes the land around it (the province most of its shore belongs to); a rock smaller than `rock` pixels
   becomes water. Anything bigger stays: a lake an atlas would draw, an island it would name. */
function atlTidy(c, lake, rock) {
  const {w, h, L} = c;
  atlPieces(L, w, h, v => v === 0, (q, n, edge) => {
    if (edge || n >= lake) return;
    const votes = new Map();
    for (let k = 0; k < n; k++) {
      const i = q[k], x = i % w, y = (i - x) / w;
      for (const j of [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, y > 0 ? i - w : -1, y < h - 1 ? i + w : -1]) {
        if (j >= 0 && L[j] > 0) votes.set(L[j], (votes.get(L[j]) || 0) + 1);
      }
    }
    let best = 0, most = 0;
    votes.forEach((v, l) => { if (v > most) { most = v; best = l; } });
    if (best) for (let k = 0; k < n; k++) L[q[k]] = best;
  });
  atlPieces(L, w, h, v => v > 0, (q, n) => { if (n < rock) for (let k = 0; k < n; k++) L[q[k]] = 0; });
}

/* The arcs. A boundary edge lies between two pixels of different label, on the lattice of pixel corners. Walking from every
   corner where other than two edges meet (a junction, or a line meeting the edge of the picture) along its edges until the
   next such corner gives one arc, with the two labels it keeps apart; what is left after that is rings with no junction.
   The picture is padded with label -1, so what the picture cuts off still has an arc along its edge to close a shape with.
   Coordinates come back in map pixels (a pixel (i, j) covers [i, i + 1] x [j, j + 1]). */
function atlArcs(c) {
  const {L, w, h} = c, Wp = w + 2, Hp = h + 2, S = Wp + 1, N = S * (Hp + 1);
  const H = new Uint8Array(N), V = new Uint8Array(N), D = new Uint8Array(N);
  const px = (x, y) => (x < 1 || y < 1 || x > w || y > h) ? -1 : L[(y - 1) * w + (x - 1)];
  for (let y = 0; y <= Hp; y++) {
    for (let x = 0; x <= Wp; x++) {
      const v = y * S + x;
      if (x < Wp && px(x, y - 1) !== px(x, y)) H[v] = 1;
      if (y < Hp && px(x - 1, y) !== px(x, y)) V[v] = 1;
    }
  }
  for (let y = 0; y <= Hp; y++) {
    for (let x = 0; x <= Wp; x++) {
      const v = y * S + x;
      D[v] = H[v] + (x > 0 ? H[v - 1] : 0) + V[v] + (y > 0 ? V[v - S] : 0);
    }
  }
  const edge = (v, d) => d === 0 ? H[v] : d === 1 ? V[v] : d === 2 ? (v % S > 0 ? H[v - 1] : 0) : (v >= S ? V[v - S] : 0);
  const mark = (v, d) => { if (d === 0) H[v] = 2; else if (d === 1) V[v] = 2; else if (d === 2) H[v - 1] = 2; else V[v - S] = 2; };
  const step = (v, d) => d === 0 ? v + 1 : d === 1 ? v + S : d === 2 ? v - 1 : v - S;
  const labelsOf = (v, d) => {
    const x = v % S, y = (v - x) / S;
    if (d === 0) return [px(x, y - 1), px(x, y)];
    if (d === 2) return [px(x - 1, y - 1), px(x - 1, y)];
    if (d === 1) return [px(x - 1, y), px(x, y)];
    return [px(x - 1, y - 1), px(x, y - 1)];
  };
  const arcs = [];
  const trace = (v0, d0) => {
    const ab = labelsOf(v0, d0), ids = [v0];
    let v = v0, d = d0;
    for (;;) {
      mark(v, d); v = step(v, d); ids.push(v);
      if (D[v] !== 2 || v === v0) break;
      const back = (d + 2) & 3;
      let nd = -1;
      for (let k = 0; k < 4; k++) if (k !== back && edge(v, k) === 1) { nd = k; break; }
      if (nd < 0) break;
      d = nd;
    }
    const n = ids.length, pts = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { const x = ids[i] % S; pts[2 * i] = c.x0 + (x - 1) * c.st; pts[2 * i + 1] = c.y0 + ((ids[i] - x) / S - 1) * c.st; }
    arcs.push({a: ab[0], b: ab[1], v0: ids[0], v1: ids[n - 1], pts, closed: ids[0] === ids[n - 1]});
  };
  for (let v = 0; v < N; v++) {
    if (D[v] === 0 || D[v] === 2) continue;
    for (let d = 0; d < 4; d++) if (edge(v, d) === 1) trace(v, d);
  }
  for (let v = 0; v < N; v++) {
    if (D[v] !== 2) continue;
    for (let d = 0; d < 4; d++) if (edge(v, d) === 1) trace(v, d);
  }
  return arcs;
}

/* Rounds off the staircase of a pixel boundary without shrinking it: alternate a step towards the middle of each point's two
   neighbours with a slightly longer step back (Taubin's smoothing). The ends of an open arc stay where they are, so arcs still
   meet at their junctions; a ring turns freely. */
function atlSmooth(P, closed, pairs) {
  let n = P.length / 2;
  if (closed) n -= 1;
  if (n < (closed ? 3 : 4)) return P;
  let A = new Float32Array(n * 2), B = new Float32Array(n * 2);
  for (let i = 0; i < n * 2; i++) A[i] = P[i];
  const pass = (src, dst, f) => {
    for (let i = 0; i < n; i++) {
      if (!closed && (i === 0 || i === n - 1)) { dst[2 * i] = src[2 * i]; dst[2 * i + 1] = src[2 * i + 1]; continue; }
      const a = closed ? (i + n - 1) % n : i - 1, b = closed ? (i + 1) % n : i + 1;
      dst[2 * i] = src[2 * i] + f * ((src[2 * a] + src[2 * b]) / 2 - src[2 * i]);
      dst[2 * i + 1] = src[2 * i + 1] + f * ((src[2 * a + 1] + src[2 * b + 1]) / 2 - src[2 * i + 1]);
    }
  };
  for (let k = 0; k < pairs; k++) { pass(A, B, .5); pass(B, A, -.53); }
  if (!closed) return A;
  const out = new Float32Array(n * 2 + 2);
  out.set(A); out[n * 2] = A[0]; out[n * 2 + 1] = A[1];
  return out;
}

/* Shapes from arcs. `pick(arc)` says whether an arc belongs to the outline; the arcs picked are joined end to end into rings
   (where more than two meet at a corner the pairing is arbitrary, which the even-odd rule does not mind) and returned as one
   Path2D in map pixels, to be filled with 'evenodd'. */
function atlRings(list) {
  const path = new Path2D(), at = new Map();
  const put = (v, i) => { const a = at.get(v); if (a) a.push(i); else at.set(v, [i]); };
  list.forEach((a, i) => { put(a.v0, i); if (a.v1 !== a.v0) put(a.v1, i); });
  const used = new Uint8Array(list.length);
  for (let i = 0; i < list.length; i++) {
    if (used[i]) continue;
    used[i] = 1;
    const a = list[i], p = a.pts;
    path.moveTo(p[0], p[1]);
    for (let k = 2; k < p.length; k += 2) path.lineTo(p[k], p[k + 1]);
    let end = a.v1;
    const start = a.v0;
    while (end !== start) {
      const cand = at.get(end);
      let j = -1;
      if (cand) for (const k of cand) if (!used[k]) { j = k; break; }
      if (j < 0) break;
      used[j] = 1;
      const b = list[j], q = b.pts, forward = b.v0 === end;
      if (forward) for (let k = 2; k < q.length; k += 2) path.lineTo(q[k], q[k + 1]);
      else for (let k = q.length - 4; k >= 0; k -= 2) path.lineTo(q[k], q[k + 1]);
      end = forward ? b.v1 : b.v0;
    }
    path.closePath();
  }
  return path;
}
/* The same arcs as open lines, for stroking. */
function atlLines(list) {
  const path = new Path2D();
  for (const a of list) {
    const p = a.pts;
    path.moveTo(p[0], p[1]);
    for (let k = 2; k < p.length; k += 2) path.lineTo(p[k], p[k + 1]);
  }
  return path;
}
