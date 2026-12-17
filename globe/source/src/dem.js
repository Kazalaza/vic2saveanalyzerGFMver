/* Terrarium elevation tiles (SRTM, GMTED, ETOPO1; AWS "elevation-tiles-prod", open data): fetched once, decoded to metres, shared by
   the terrain mesh, the hillshade and the sea-floor colours. */
const URL = (z, x, y) => ((typeof window !== 'undefined' && window.TILE_HOSTS && window.TILE_HOSTS.ter) || 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png').replace('{z}', z).replace('{x}', x).replace('{y}', y);
const cache = new Map();           // key -> Promise<Float32Array | null>
let active = 0; const queue = [];
const pump = () => { while (active < 12 && queue.length) { active++; queue.shift()(); } };

export const DEM_SIZE = 256;
export let demOverride = null;      // tests may hand in their own source: (z,x,y) -> Promise<Float32Array|null>
export function setDemSource(f) { demOverride = f; cache.clear(); absent.clear(); }

const absent = new Set();           // tiles the server says do not exist (a hole in the data): those are final, a failed fetch is not
const sleep = ms => new Promise(r => setTimeout(r, ms));
/** is the missing tile really missing (or off the map), as opposed to one that did not load? */
export function demAbsent(z, x, y) { const n = 1 << z; if (y < 0 || y >= n) return true; return absent.has(z + '/' + (((x % n) + n) % n) + '/' + y); }

async function fetchDem(z, x, y) {
  if (demOverride) return demOverride(z, x, y);
  const ctl = typeof AbortController !== 'undefined' ? new AbortController() : null, timer = ctl && setTimeout(() => ctl.abort(), 20000);
  let res; try { res = await fetch(URL(z, x, y), {mode: 'cors', signal: ctl && ctl.signal}); } finally { if (timer) clearTimeout(timer); }
  if (res.status === 404 || res.status === 403) return null;             // S3 answers 403 for a tile that is not there
  if (!res.ok) throw new Error('HTTP ' + res.status);                    // busy, or a hiccup: try again
  const bmp = await createImageBitmap(await res.blob());
  const cv = new OffscreenCanvas(DEM_SIZE, DEM_SIZE), c = cv.getContext('2d', {willReadFrequently: true});
  c.drawImage(bmp, 0, 0); bmp.close();
  const d = c.getImageData(0, 0, DEM_SIZE, DEM_SIZE).data, out = new Float32Array(DEM_SIZE * DEM_SIZE);
  for (let i = 0; i < out.length; i++) out[i] = d[i * 4] * 256 + d[i * 4 + 1] + d[i * 4 + 2] / 256 - 32768;
  return out;
}
/** a tile that did not come is asked for again a few times, with growing pauses; only then is it given up (and not remembered as missing) */
async function fetchRetry(z, x, y) {
  for (let k = 0; ; k++) {
    try { return await fetchDem(z, x, y); }
    catch (e) { if (k >= 5) throw e; await sleep(350 * 2 ** k * (0.8 + 0.4 * Math.random())); }
  }
}

/** Elevation tile as metres: a Float32Array; null when there is none.  null with demAbsent() true is final; otherwise the tile did not load
    and is asked for again the next time it is wanted. */
export function getDem(z, x, y) {
  const n = 1 << z;
  if (y < 0 || y >= n) return Promise.resolve(null);
  x = ((x % n) + n) % n;
  const key = z + '/' + x + '/' + y;
  let p = cache.get(key);
  if (p) { cache.delete(key); cache.set(key, p); return p; }
  p = new Promise(resolve => {
    queue.push(() => {
      fetchRetry(z, x, y).then(v => { if (v === null) absent.add(key); return v; }, () => { if (cache.get(key) === p) cache.delete(key); return null; })
        .then(v => { active--; pump(); resolve(v); });
    });
    pump();
  });
  cache.set(key, p);
  if (cache.size > 400) cache.delete(cache.keys().next().value);
  return p;
}

/** Elevation at world fraction (fx, fy) from the tile pyramid at level z (bilinear), or NaN where there is no tile. */
export function sampleFrom(tile, z, tx, ty, fx, fy) {
  const n = 1 << z, u = (fx * n - tx) * DEM_SIZE - 0.5, v = (fy * n - ty) * DEM_SIZE - 0.5;
  const x0 = Math.max(0, Math.min(DEM_SIZE - 1, Math.floor(u))), y0 = Math.max(0, Math.min(DEM_SIZE - 1, Math.floor(v)));
  const x1 = Math.min(DEM_SIZE - 1, x0 + 1), y1 = Math.min(DEM_SIZE - 1, y0 + 1);
  const ax = Math.max(0, Math.min(1, u - x0)), ay = Math.max(0, Math.min(1, v - y0));
  const g = (x, y) => tile[y * DEM_SIZE + x];
  return (g(x0, y0) * (1 - ax) + g(x1, y0) * ax) * (1 - ay) + (g(x0, y1) * (1 - ax) + g(x1, y1) * ax) * ay;
}
