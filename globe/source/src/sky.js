/* Our own star field: Cesium's default sky box is a set of images that are not carried in a single file, so six canvases are drawn. */
import {SkyBox} from "@cesium/engine";

export function starBox(N = 5200, size = 1024) {
  const faces = ['positiveX', 'negativeX', 'positiveY', 'negativeY', 'positiveZ', 'negativeZ'].map(() => {
    const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'); g.fillStyle = '#02030a'; g.fillRect(0, 0, size, size); return {c, g};
  });
  let seed = 12345; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  // a faint galactic band: stars and haze concentrated along a tilted great circle
  const nrm = (() => { const a = 1.05, b = 0.6; return [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)]; })();
  const face = (x, y, z) => {          // direction -> [face index, u, v] in 0..1 (Cesium's cube map layout)
    const ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
    let f, u, v;
    if (ax >= ay && ax >= az) { f = x > 0 ? 0 : 1; const m = ax; u = x > 0 ? -z / m : z / m; v = -y / m; }
    else if (ay >= az) { f = y > 0 ? 2 : 3; const m = ay; u = x / m; v = y > 0 ? z / m : -z / m; }
    else { f = z > 0 ? 4 : 5; const m = az; u = z > 0 ? x / m : -x / m; v = -y / m; }
    return [f, (u + 1) / 2, (v + 1) / 2];
  };
  const put = (x, y, z, r, col, a) => {
    const [f, u, v] = face(x, y, z), g = faces[f].g, px = u * size, py = v * size;
    const gr = g.createRadialGradient(px, py, 0, px, py, r); gr.addColorStop(0, `rgba(${col},${a})`); gr.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = gr; g.fillRect(px - r, py - r, 2 * r, 2 * r);
  };
  for (let i = 0; i < N; i++) {
    let x = rnd() * 2 - 1, y = rnd() * 2 - 1, z = rnd() * 2 - 1, l = Math.hypot(x, y, z);
    if (l > 1 || l < 0.1) { i--; continue; }
    x /= l; y /= l; z /= l;
    const band = Math.exp(-Math.pow(x * nrm[0] + y * nrm[1] + z * nrm[2], 2) * 14);
    if (rnd() > 0.35 + 0.65 * band && i > N * 0.35) { continue; }
    const m = Math.pow(rnd(), 3.2), r = 0.7 + m * 1.6, tint = rnd();
    const col = tint < 0.2 ? '255,214,180' : tint > 0.8 ? '190,210,255' : '255,255,255';
    put(x, y, z, r, col, 0.35 + 0.65 * m);
  }
  for (let i = 0; i < 700; i++) {          // the haze of the band
    let x = rnd() * 2 - 1, y = rnd() * 2 - 1, z = rnd() * 2 - 1, l = Math.hypot(x, y, z);
    if (l > 1 || l < 0.1) { i--; continue; }
    x /= l; y /= l; z /= l;
    const band = Math.exp(-Math.pow(x * nrm[0] + y * nrm[1] + z * nrm[2], 2) * 30);
    if (rnd() > band) continue;
    put(x, y, z, 30 + rnd() * 50, '120,130,170', 0.035);
  }
  const s = {}; ['positiveX', 'negativeX', 'positiveY', 'negativeY', 'positiveZ', 'negativeZ'].forEach((k, i) => s[k] = faces[i].c);
  return new SkyBox({sources: s});
}
