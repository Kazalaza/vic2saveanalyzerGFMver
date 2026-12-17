/* The game's map -> the Earth.

   The fit comes with the data file (it belongs to the map, not to a save): a base projection (rows spread evenly in latitude or in
   Mercator between two latitudes, columns across the full circle from a longitude shift) plus a table of nudges, in fractions of the
   map, on a quarter-degree grid, which absorbs everything the game's mapmakers squeezed or stretched.  These are the same sums the
   report's own globe does; the table was found there once and is shipped, so nothing has to be fitted here. */

const PI = Math.PI, TAU = 2 * PI, RAD = PI / 180;
const merc = lat => Math.log(Math.tan(PI / 4 + Math.max(-1.5, Math.min(1.5, lat)) / 2));

export async function inflate(bytes) {
  const s = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'));
  return new Uint8Array(await new Response(s).arrayBuffer());
}

export async function makeFit(fit, mapW, mapH) {
  let F;
  if (fit) {
    const bin = atob(fit.warp), z = new Uint8Array(bin.length);
    for (let i = 0; i < z.length; i++) z[i] = bin.charCodeAt(i);
    const raw = await inflate(z), q = new Int16Array(raw.buffer, raw.byteOffset, raw.byteLength >> 1);
    const ww = fit.ww, wh = fit.wh, warp = new Float32Array(ww * wh * 2);
    // delta along each row: undo it (int16 wrap-around arithmetic)
    for (let y = 0; y < wh; y++) {
      let a = 0, b = 0;
      for (let x = 0; x < ww; x++) {
        const i = (y * ww + x) * 2;
        a = (a + q[i]) << 16 >> 16; b = (b + q[i + 1]) << 16 >> 16;
        warp[i] = a / fit.q; warp[i + 1] = b / fit.q;
      }
    }
    F = {lat0: fit.lat0, lat1: fit.lat1, lon: fit.lon, proj: fit.proj, ww, wh, warp};
  } else {
    const span = mapH / mapW * 360;            // no fit shipped: rows spread evenly, centred on 14 N
    F = {lat0: Math.min(90, 14 + span / 2), lat1: Math.max(-90, 14 - span / 2), lon: 0, proj: 0, ww: 0, wh: 0, warp: null};
  }
  const l0 = F.lat0 * RAD, l1 = F.lat1 * RAD, m0 = merc(l0), m1 = merc(l1);
  const warpAt = (lon, lat, out) => {
    if (!F.warp) { out[0] = 0; out[1] = 0; return; }
    const {ww, wh, warp} = F;
    const fx = (lon + PI) / TAU * ww - 0.5, fy = Math.max(0, Math.min(wh - 1, (PI / 2 - lat) / PI * wh - 0.5));
    const x0 = Math.floor(fx), ax = fx - x0, y0 = Math.floor(fy), ay = fy - y0, y1 = Math.min(wh - 1, y0 + 1);
    const xa = ((x0 % ww) + ww) % ww, xb = (xa + 1) % ww;
    for (let c = 0; c < 2; c++) {
      const g = (x, y) => warp[(y * ww + x) * 2 + c];
      out[c] = (g(xa, y0) * (1 - ax) + g(xb, y0) * ax) * (1 - ay) + (g(xa, y1) * (1 - ax) + g(xb, y1) * ax) * ay;
    }
  };
  const base = (u, v, out) => {
    const lat = F.proj ? 2 * Math.atan(Math.exp(m0 - v * (m0 - m1))) - PI / 2 : l0 - v * (l0 - l1);
    out[0] = u * TAU - PI + F.lon * RAD; out[1] = Math.max(-PI / 2, Math.min(PI / 2, lat));
  };
  const tmp = [0, 0], d = [0, 0];
  /* a map position in pixels (corner coordinates) -> [lon, lat] in radians */
  const lonLat = (x, y, out) => {
    const u = x / mapW, v = y / mapH;
    base(u, v, tmp);
    if (F.warp) for (let i = 0; i < 12; i++) { warpAt(tmp[0], tmp[1], d); base(u - d[0], v - d[1], tmp); }
    out[0] = tmp[0]; out[1] = tmp[1];
  };
  /* the other way: [lon, lat] in radians -> a map position in pixels.  lonLat() finds the point where base(u - warp(point)) lands on the
     given spot, so the inverse is direct: take the base position of the spot and add the warp there. */
  const pixelOf = (lon, lat, out) => {
    let u0 = (lon - F.lon * RAD + PI) / TAU; u0 -= Math.floor(u0);
    const v0 = F.proj ? (m0 - merc(lat)) / (m0 - m1) : (l0 - lat) / (l0 - l1);
    warpAt(lon, lat, d);
    let u = u0 + d[0]; u -= Math.floor(u);
    let x = u * mapW, y = (v0 + d[1]) * mapH;
    // lonLat() stops after a few rounds, so what it draws can differ a little from this direct inverse: nudge until the two agree
    const e = [0, 0];
    for (let k = 0; k < 4; k++) {
      lonLat(x, y, e);
      let dl = lon - e[0]; dl -= TAU * Math.round(dl / TAU);
      const dv = F.proj ? (merc(lat) - merc(e[1])) / (m1 - m0) : (lat - e[1]) / (l1 - l0);
      if (Math.abs(dl) < 1e-7 && Math.abs(dv) < 1e-7) break;
      x += dl / TAU * mapW; y += dv * mapH;
    }
    out[0] = ((x % mapW) + mapW) % mapW; out[1] = y;
  };
  return {fit: F, lonLat, pixelOf};
}

/* Web Mercator world fractions: x and y in 0..1 over the whole world, y down from the north. */
export const mercX = lon => (lon + PI) / TAU;
export const mercY = lat => 0.5 - Math.log(Math.tan(PI / 4 + Math.max(-1.4844, Math.min(1.4844, lat)) / 2)) / TAU;
