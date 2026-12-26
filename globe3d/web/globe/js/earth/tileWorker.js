// Decodes the ground's tiles off the main thread: an elevation tile into its heights and its normal
// map (with the height coded in alpha), a land-and-water tile into its pixels and its land mask, so
// that the view keeps its frame rate while dozens of tiles arrive at once.
const R_M = 6371000, EXAG = 1.7;
let canvas = null;

function tileLon(x, z) { return x / (1 << z) * 360 - 180; }
function tileLat(y, z) { const n = Math.PI * (1 - 2 * y / (1 << z)); return Math.atan(Math.sinh(n)) * 180 / Math.PI; }

const controllers = new Map();

async function fetchBitmap(url, id) {
  // a tile that has not come in half a minute is given up (and asked for again later)
  const ac = new AbortController();
  controllers.set(id, ac);
  const timer = setTimeout(() => ac.abort('timeout'), 30000);
  let r;
  try { r = await fetch(url, { signal: ac.signal }); } finally { clearTimeout(timer); }
  if (r.status === 204) return { status: 204 };
  if (!r.ok) return { status: r.status };
  const fallback = r.headers.get('X-Fallback') === '1';
  const blob = await r.blob();
  controllers.delete(id);
  const bmp = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  return { status: 200, bmp, fallback };
}

function pixelsOf(bmp) {
  if (!canvas) canvas = new OffscreenCanvas(256, 256);
  const g = canvas.getContext('2d', { willReadFrequently: true });
  g.clearRect(0, 0, 256, 256);
  g.drawImage(bmp, 0, 0, 256, 256);
  return g.getImageData(0, 0, 256, 256).data;
}

function demOf(bmp, z, x, y) {
  const p = pixelsOf(bmp);
  const h = new Float32Array(256 * 256);
  for (let i = 0; i < 256 * 256; i++) h[i] = p[i * 4] * 256 + p[i * 4 + 1] + p[i * 4 + 2] / 256 - 32768;
  let sum = 0, cnt = 0;
  for (let i = 0; i < h.length; i += 97) { sum += Math.max(0, h[i]); cnt++; }
  // an object-space normal map, the height (coded, +-256 m) in alpha
  const out = new Uint8Array(256 * 256 * 4);
  const n = 1 << z;
  const sinLo = new Float32Array(256), cosLo = new Float32Array(256);
  for (let i = 0; i < 256; i++) {
    const lo = tileLon(x + (i + 0.5) / 256, z) * Math.PI / 180;
    sinLo[i] = Math.sin(lo); cosLo[i] = Math.cos(lo);
  }
  for (let j = 0; j < 256; j++) {
    const la = tileLat(y + (j + 0.5) / 256, z) * Math.PI / 180;
    const sla = Math.sin(la), cla = Math.cos(la);
    const texelM = 2 * Math.PI * R_M * cla / n / 256;
    const jm = Math.max(0, j - 1), jp = Math.min(255, j + 1);
    for (let i = 0; i < 256; i++) {
      const im = Math.max(0, i - 1), ip = Math.min(255, i + 1);
      const dx = (Math.max(h[j * 256 + ip], 0) - Math.max(h[j * 256 + im], 0)) / ((ip - im) * texelM) * EXAG;
      const dy = (Math.max(h[jm * 256 + i], 0) - Math.max(h[jp * 256 + i], 0)) / ((jp - jm) * texelM) * EXAG;
      const sl = sinLo[i], cl = cosLo[i];
      let vx = cla * sl - cl * dx + sla * sl * dy;
      let vy = sla - cla * dy;
      let vz = cla * cl + sl * dx + sla * cl * dy;
      const len = Math.hypot(vx, vy, vz);
      vx /= len; vy /= len; vz /= len;
      const o = (j * 256 + i) * 4;
      out[o] = Math.round((vx * 0.5 + 0.5) * 255);
      out[o + 1] = Math.round((vy * 0.5 + 0.5) * 255);
      out[o + 2] = Math.round((vz * 0.5 + 0.5) * 255);
      out[o + 3] = Math.max(0, Math.min(255, Math.round(128 + h[j * 256 + i] / 2)));
    }
  }
  return { heights: h, normals: out, hMean: cnt ? sum / cnt : 0 };
}

self.onmessage = async (e) => {
  // a tile no longer wanted (the view moved on): its request is dropped, freeing its connection
  if (e.data.abort) { const c = controllers.get(e.data.abort); if (c) c.abort('cancelled'); return; }
  const { id, kind, url, z, x, y } = e.data;
  try {
    const r = await fetchBitmap(url, id);
    controllers.delete(id);
    if (r.status !== 200) { self.postMessage({ id, status: r.status }); return; }
    if (kind === 'dem') {
      const d = demOf(r.bmp, z, x, y);
      r.bmp.close();
      self.postMessage({ id, status: 200, fallback: r.fallback, heights: d.heights, normals: d.normals, hMean: d.hMean }, [d.heights.buffer, d.normals.buffer]);
    } else if (kind === 'water') {
      const p = pixelsOf(r.bmp);
      r.bmp.close();
      const rgba = new Uint8Array(p.buffer.slice(0));
      const landA = new Uint8Array(256 * 256), seaLand = new Uint8Array(256 * 256);
      // (red: the sea mask's land, so that water there is a river, a lake or a reservoir, not the sea)
      for (let i = 0; i < 256 * 256; i++) { landA[i] = rgba[i * 4 + 3]; seaLand[i] = rgba[i * 4]; }
      self.postMessage({ id, status: 200, fallback: r.fallback, rgba, landA, seaLand }, [rgba.buffer, landA.buffer, seaLand.buffer]);
    } else {
      self.postMessage({ id, status: 200, fallback: r.fallback, bmp: r.bmp }, [r.bmp]);
    }
  } catch (err) {
    const c = controllers.get(id);
    controllers.delete(id);
    const why = c && c.signal.aborted ? String(c.signal.reason) : '';
    self.postMessage({ id, status: why === 'cancelled' ? -2 : -1, error: why || String(err && err.message || err) });
  }
};
