/* The political layers: province fills and borders painted per map tile, from vectors, at any zoom.

   build() turns the data file's raster into georeferenced vector arcs and rings (trace.js + geo.js).  ProvinceArt then paints a tile
   of the Web Mercator pyramid from them: fills as one path per nation (so neighbouring provinces of one nation are one shape and
   have no seams), nation borders and province borders as strokes.  Coastal fills are widened a little, because the game's coast
   and the real coast differ by a pixel or two of the game's map; the ocean layer, drawn above, cuts everything at the real coast. */
import {SEA, decodeRuns, traceArcs, smoothArcs, buildRings, addVertexKeys} from './trace.js';
import {makeFit, mercX, mercY} from './geo.js';
import {smoothCurve} from './curves.js';

/* Long straight segments are split so that the warp (which bends the map a little between its end points) is followed. */
function subdivide(S, maxLen) {
  const X = [], Y = [], start = [0], n = S.left.length;
  for (let a = 0; a < n; a++) {
    const s = S.start[a], e = S.start[a + 1];
    X.push(S.px[s]); Y.push(S.py[s]);
    for (let i = s + 1; i < e; i++) {
      const x0 = S.px[i - 1], y0 = S.py[i - 1], x1 = S.px[i], y1 = S.py[i];
      const k = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / maxLen);
      for (let j = 1; j < k; j++) { X.push(x0 + (x1 - x0) * j / k); Y.push(y0 + (y1 - y0) * j / k); }
      X.push(x1); Y.push(y1);
    }
    start.push(X.length);
  }
  return {px: Float32Array.from(X), py: Float32Array.from(Y), start: Int32Array.from(start), left: S.left, right: S.right, closed: S.closed};
}

export async function build(map, fitDoc, progress = () => {}) {
  const tick = async (msg) => { progress(msg); await new Promise(r => setTimeout(r, 0)); };
  await tick('reading the province raster');
  const grid = decodeRuns(map.runs, map.w, map.h);
  let gmax = 0; for (let i = 0; i < grid.length; i++) if (grid[i] > gmax) gmax = grid[i];
  const sx = new Float64Array(gmax + 1), sy = new Float64Array(gmax + 1), sn = new Float64Array(gmax + 1);   // province areas and centres
  for (let y = 0, i = 0; y < map.h; y++) for (let x = 0; x < map.w; x++, i++) { const g = grid[i]; sx[g] += x + 0.5; sy[g] += y + 0.5; sn[g]++; }
  const sea = new Set(map.sea), cls = new Int32Array(grid.length);
  const ids = Uint16Array.from(grid);                         // kept: which province lies under a pixel (hovering)
  for (let i = 0; i < grid.length; i++) cls[i] = sea.has(grid[i]) ? SEA : grid[i];
  await tick('tracing borders');
  const T = traceArcs(cls, map.w, map.h);
  await tick('smoothing borders');
  let S = smoothArcs(T, 1.7, 0.1);
  S = subdivide(S, 10);
  addVertexKeys(S, map.w);
  await tick('joining provinces');
  const rings = buildRings(S);
  await tick('placing the map on the Earth');
  const fit = await makeFit(fitDoc, map.w, map.h);
  const n = S.px.length, mx = new Float64Array(n), my = new Float64Array(n), ll = [0, 0];
  for (let i = 0; i < n; i++) { fit.lonLat(S.px[i], S.py[i], ll); mx[i] = mercX(ll[0]); my[i] = mercY(ll[1]); }
  const na = S.left.length, abox = new Float64Array(na * 4);
  for (let a = 0; a < na; a++) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let i = S.start[a]; i < S.start[a + 1]; i++) { const x = mx[i], y = my[i]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    abox.set([x0, y0, x1, y1], a * 4);
  }
  const classes = [], classRings = [], cbox = [];
  for (const [c, rs] of rings) {
    if (c <= 0) continue;                      // 0 is "no province"; SEA has no fill
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const r of rs) for (const ref of r) { const a = Math.abs(ref) - 1; x0 = Math.min(x0, abox[a * 4]); y0 = Math.min(y0, abox[a * 4 + 1]); x1 = Math.max(x1, abox[a * 4 + 2]); y1 = Math.max(y1, abox[a * 4 + 3]); }
    classes.push(c); classRings.push(rs); cbox.push(x0, y0, x1, y1);
  }
  const maxId = classes.reduce((m, c) => Math.max(m, c), 0);
  const coast = [];                            // arcs that border the sea, and the province on the land side
  for (let a = 0; a < na; a++) {
    const l = S.left[a], r = S.right[a];
    const open = c => c === SEA || c === 0;      // water, or a pixel that belongs to no province: the neighbours grow into it
    if (open(l) && r > 0) coast.push(a); else if (open(r) && l > 0) coast.push(a);
  }
  const cen = {x: sx, y: sy, n: sn};
  const classOf = new Int32Array(maxId + 1).fill(-1); classes.forEach((c, k) => { classOf[c] = k; });
  return {cen, S, mx, my, abox, classes, classRings, cbox: Float64Array.from(cbox), maxId, coast, fit, mapW: map.w, mapH: map.h, ids, sea, classOf,
          lonLat: fit.lonLat, pixelOf: fit.pixelOf, stats: {arcs: na, verts: n, provinces: classes.length}};
}

export class ProvinceArt {
  constructor(geo) {
    this.g = geo;
    this.owner = new Int32Array(geo.maxId + 1);   // 0 = nobody, else tag index + 1
    this.colour = [];                              // by owner value
    this.fg = this.owner; this.fcol = this.colour;  // what the fills use: a colour group per province (the owner, or a map mode's)
    this.ever = new Uint8Array(geo.maxId + 1);     // provinces some country owns on some date: they get province lines
    this.showProv = true;
  }
  /** own: Map province id -> tag index;  colourOf(tagIndex) -> css colour */
  setOwners(own, colourOf, tagCount) {
    this.owner.fill(0);
    own.forEach((t, p) => { if (p <= this.g.maxId) this.owner[p] = t + 1; });
    this.colour = new Array(tagCount + 1);
    for (let t = 0; t < tagCount; t++) this.colour[t + 1] = colourOf(t);
    this.fg = this.owner; this.fcol = this.colour;
  }
  /** a map mode: fg[province] = colour group, fcol[group] = css colour (group 0 = not painted) */
  setFill(fg, fcol) { this.fg = fg; this.fcol = fcol; }
  /** the provinces that get lines: every province owned on any date */
  setEver(ownerTables) { this.ever.fill(0); for (const t of Object.values(ownerTables)) t.own.forEach((_o, p) => { if (p <= this.g.maxId) this.ever[p] = 1; }); }
  /* One arc into a path, in screen pixels.  Vertices closer than `thr` (squared) are dropped; where the vertices are far apart on
     screen (zoomed in) the arc is drawn as a smooth curve through them (a cubic Hermite with chord-length tangents) so that a border
     stays a curve however far in you go, instead of showing the corners of the stored polyline. */
  _ctxPath(path, ref, move, sc, x0, y0, thr) {
    const {S, mx, my} = this.g;
    const a = Math.abs(ref) - 1, s = S.start[a], e = S.start[a + 1] - 1, loop = S.closed[a] === 1;
    let bx = this._bx, by = this._by;
    if (!bx || bx.length < e - s + 2) { bx = this._bx = new Float64Array(2 * (e - s + 2)); by = this._by = new Float64Array(2 * (e - s + 2)); }
    let n = 0, lx = 0, ly = 0, far = false;
    for (let i = s; i <= e; i++) {
      const x = mx[i] * sc - x0, y = my[i] * sc - y0;
      if (n && i < e && (x - lx) * (x - lx) + (y - ly) * (y - ly) < thr) continue;
      if (n && (x - lx) * (x - lx) + (y - ly) * (y - ly) > 196) far = true;      // FAR_PX squared
      bx[n] = x; by[n++] = y; lx = x; ly = y;
    }
    let ox = bx, oy = by, m = n;
    if (far && n >= 3) {
      const cx = this._cx || (this._cx = []), cy = this._cy || (this._cy = []);
      m = smoothCurve(bx, by, n, loop, cx, cy); ox = cx; oy = cy;
    }
    if (ref > 0) {
      if (move) path.moveTo(ox[0], oy[0]);
      for (let i = 1; i < m; i++) path.lineTo(ox[i], oy[i]);
    } else {
      if (move) path.moveTo(ox[m - 1], oy[m - 1]);
      for (let i = m - 2; i >= 0; i--) path.lineTo(ox[i], oy[i]);
    }
  }
  _bounds(z, tx, ty, size, pad) {
    const sc = size * (1 << z), x0 = tx * size, y0 = ty * size;
    return {sc, x0, y0, fx0: (x0 - pad) / sc, fy0: (y0 - pad) / sc, fx1: (x0 + size + pad) / sc, fy1: (y0 + size + pad) / sc};
  }
  /** opaque fills: every province in its owner's colour */
  fillTile(ctx, z, tx, ty, size) {
    const g = this.g, B = this._bounds(z, tx, ty, size, 8), thr = 0.36, byOwner = new Map();
    const {classes, classRings, cbox} = g;
    let any = false;
    for (let k = 0; k < classes.length; k++) {
      const o = this.fg[classes[k]];
      if (!o) continue;
      if (cbox[k * 4] > B.fx1 || cbox[k * 4 + 2] < B.fx0 || cbox[k * 4 + 1] > B.fy1 || cbox[k * 4 + 3] < B.fy0) continue;
      if ((cbox[k * 4 + 2] - cbox[k * 4]) * B.sc < 0.4 && (cbox[k * 4 + 3] - cbox[k * 4 + 1]) * B.sc < 0.4) continue;
      let p = byOwner.get(o); if (!p) byOwner.set(o, p = new Path2D());
      for (const ring of classRings[k]) {
        for (let i = 0; i < ring.length; i++) this._ctxPath(p, ring[i], i === 0, B.sc, B.x0, B.y0, thr);
        p.closePath();
      }
      any = true;
    }
    if (!any) return false;
    ctx.save();
    for (const [o, p] of byOwner) { ctx.fillStyle = this.fcol[o]; ctx.fill(p, 'nonzero'); }
    // the coast of the game's map is a pixel or two from the real one: widen the fill where the land meets the sea
    ctx.globalCompositeOperation = 'destination-over';
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.lineWidth = Math.max(1.5, 2 * 1.6 / 5616 * B.sc);
    const cp = new Map();
    for (const a of g.coast) {
      const bx = g.abox;
      if (bx[a * 4] > B.fx1 || bx[a * 4 + 2] < B.fx0 || bx[a * 4 + 1] > B.fy1 || bx[a * 4 + 3] < B.fy0) continue;
      const land = g.S.left[a] > 0 ? g.S.left[a] : g.S.right[a], o = this.fg[land];
      if (!o) continue;
      let p = cp.get(o); if (!p) cp.set(o, p = new Path2D());
      this._ctxPath(p, a + 1, true, B.sc, B.x0, B.y0, thr);
    }
    for (const [o, p] of cp) { ctx.strokeStyle = this.fcol[o]; ctx.stroke(p); }
    ctx.restore();
    return true;
  }
  /** province lines: the same on every date, so the layer is made once */
  provTile(ctx, z, tx, ty, size) {
    if (z < 4) return false;
    const g = this.g, B = this._bounds(z, tx, ty, size, 8), thr = 0.36, u = size / 256, prov = new Path2D(), {S, abox} = g;
    let np = 0;
    for (let a = 0; a < S.left.length; a++) {
      if (abox[a * 4] > B.fx1 || abox[a * 4 + 2] < B.fx0 || abox[a * 4 + 1] > B.fy1 || abox[a * 4 + 3] < B.fy0) continue;
      const l = S.left[a], r = S.right[a];
      if (l <= 0 || r <= 0 || l === r || !this.ever[l] || !this.ever[r]) continue;
      this._ctxPath(prov, a + 1, true, B.sc, B.x0, B.y0, thr); np++;
    }
    if (!np) return false;
    ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const zt = Math.max(0, Math.min(1, (z - 3) / 6));
    ctx.strokeStyle = `rgba(20,20,30,${0.10 + 0.30 * Math.min(1, (z - 3) / 5)})`; ctx.lineWidth = (0.45 + 0.5 * zt) * u; ctx.stroke(prov);
    ctx.restore();
    return true;
  }
  /** nation borders: where the owner changes */
  borderTile(ctx, z, tx, ty, size) {
    const g = this.g, B = this._bounds(z, tx, ty, size, 8), thr = 0.36, u = size / 256, nat = new Path2D(), {S, abox} = g;
    let nn = 0;
    for (let a = 0; a < S.left.length; a++) {
      if (abox[a * 4] > B.fx1 || abox[a * 4 + 2] < B.fx0 || abox[a * 4 + 1] > B.fy1 || abox[a * 4 + 3] < B.fy0) continue;
      const l = S.left[a], r = S.right[a];
      if (l <= 0 || r <= 0 || l === r || this.owner[l] === this.owner[r]) continue;     // the coast, the map's edge and pixels of no province carry no line
      this._ctxPath(nat, a + 1, true, B.sc, B.x0, B.y0, thr); nn++;
    }
    if (!nn) return false;
    ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const zt = Math.max(0, Math.min(1, (z - 3) / 6));
    ctx.strokeStyle = 'rgba(255,255,255,' + (0.10 + 0.20 * zt) + ')'; ctx.lineWidth = (1.5 + 1.8 * zt) * u; ctx.stroke(nat);
    ctx.strokeStyle = 'rgba(18,18,28,0.85)'; ctx.lineWidth = (0.65 + 1.0 * zt) * u; ctx.stroke(nat);
    ctx.restore();
    return true;
  }
}
