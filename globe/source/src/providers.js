/* Imagery and terrain providers for Cesium, all drawn here: canvas tiles from vectors and elevation. */
import {Rectangle, WebMercatorTilingScheme, HeightmapTerrainData, Ellipsoid} from "@cesium/engine";
import {Event as CEvent} from "@cesium/core";
import {getDem, demAbsent, sampleFrom, DEM_SIZE} from './dem.js';
import {loadCoast, coastPath} from './coast.js';
import {shadeTile, sunAt} from './shade.js';
import {makePool} from './pool.js';
import {seaCore} from './sea.js';
const runSea = makePool(seaCore, 2);

/** Tiles drawn on a canvas by `draw(ctx, z, x, y, size)` (may return a promise). */
export class CanvasProvider {
  constructor({size = 512, maxLevel = 18, draw, credit}) {
    this.tilingScheme = new WebMercatorTilingScheme();
    this.rectangle = this.tilingScheme.rectangle;
    this.tileWidth = size; this.tileHeight = size; this.maximumLevel = maxLevel; this.minimumLevel = 0;
    this.tileDiscardPolicy = undefined; this.errorEvent = new CEvent(); this.credit = credit; this.proxy = undefined;
    this.hasAlphaChannel = true; this.ready = true;
    this._draw = draw; this._size = size;
    this.errorEvent.addEventListener(e => { if (e.timesRetried < 4) e.retry = true; });      // a tile whose data did not load is asked for again (a few times)
  }
  getTileCredits() { return []; }
  pickFeatures() { return undefined; }
  requestImage(x, y, level) {
    const c = document.createElement('canvas'); c.width = c.height = this._size;
    const r = this._draw(c.getContext('2d'), level, x, y, this._size);
    return r && r.then ? r.then(() => c) : Promise.resolve(c);
  }
}

/* ---- the sea: colour by depth, cut at the real coast (Natural Earth), lakes as water ---- */
const RAMP = [   // depth (m, negative) -> colour
  [0, [66, 158, 168]], [-30, [48, 138, 160]], [-150, [31, 106, 148]], [-600, [22, 80, 130]], [-2000, [16, 58, 105]], [-4500, [11, 40, 80]], [-8000, [7, 27, 58]],
];
function seaColour(h, out) {
  if (h >= 0) { out[0] = RAMP[0][1][0]; out[1] = RAMP[0][1][1]; out[2] = RAMP[0][1][2]; return; }
  let i = 1; while (i < RAMP.length - 1 && h < RAMP[i][0]) i++;
  const [d0, c0] = RAMP[i - 1], [d1, c1] = RAMP[i], t = Math.max(0, Math.min(1, (h - d0) / (d1 - d0)));
  out[0] = c0[0] + (c1[0] - c0[0]) * t; out[1] = c0[1] + (c1[1] - c0[1]) * t; out[2] = c0[2] + (c1[2] - c0[2]) * t;
}
export function oceanProvider(detail = true) {
  const rgb = [0, 0, 0];
  return new CanvasProvider({size: 512, draw: async (ctx, z, x, y, size) => {
    const coast = await loadCoast();
    const zd = Math.min(z, 7), dx = x >> (z - zd), dy = y >> (z - zd);
    const dem = await getDem(zd, dx, dy);
    if (!dem && !demAbsent(zd, dx, dy)) throw new Error('elevation tile did not load');       // not a hole in the data: try again
    const land = coastPath(coast.land, z, x, y, size);
    const lake = coastPath(coast.lake, z, x, y, size);
    // a tile that is wholly land: nothing to paint
    if (dem) {
      const N = size, K = N / 4, n = 1 << z, grid = new Float32Array((K + 1) * (K + 1) * 3);      // depth colour at the corners of 4 x 4 pixel cells (the elevation tiles are coarser than that)
      for (let j = 0; j <= K; j++) {
        const fy = (y + Math.min(j * 4 + 0.5, N) / N) / n;
        for (let i = 0; i <= K; i++) {
          seaColour(sampleFrom(dem, zd, dx, dy, (x + Math.min(i * 4 + 0.5, N) / N) / n, fy), rgb);
          const o = (j * (K + 1) + i) * 3; grid[o] = rgb[0]; grid[o + 1] = rgb[1]; grid[o + 2] = rgb[2];
        }
      }
      let mask = null;
      const waves = detail && z >= 5;
      if (waves && land && z >= 7) {                                  // the shore as a soft mask: strokes of growing width, each adding a little
        const mc = document.createElement('canvas'); mc.width = mc.height = N; const mg = mc.getContext('2d', {willReadFrequently: true});
        const pxM = 40075016.686 / (N * (1 << z)) * Math.cos(Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + 0.5) / (1 << z)))));
        mg.lineJoin = 'round'; mg.strokeStyle = '#fff'; mg.globalAlpha = 0.26;
        [[6, 1.0], [14, 2.0], [30, 3.4], [60, 5.5], [110, 8]].forEach(([metres, minPx]) => { mg.lineWidth = Math.max(metres / pxM, minPx * N / 512) * 2; mg.stroke(land); });
        try { mask = mg.getImageData(0, 0, N, N).data; } catch (e) { mask = null; }
      }
      const msg = {grid, K, size: N, z, x, y, waves, mask};
      const tr = [grid.buffer]; if (mask) tr.push(mask.buffer);
      const pix = await runSea(msg, tr);
      ctx.putImageData(new ImageData(pix, N, N), 0, 0);
    } else { ctx.fillStyle = 'rgb(16,58,105)'; ctx.fillRect(0, 0, size, size); }
    if (land) {
      ctx.save(); ctx.globalCompositeOperation = 'destination-out'; ctx.fill(land, 'evenodd'); ctx.restore();
      if (lake) { ctx.fillStyle = 'rgb(56,112,150)'; ctx.fill(lake, 'evenodd'); }
      // a faint light edge where the water meets the land
      ctx.strokeStyle = 'rgba(235,245,250,0.35)'; ctx.lineWidth = Math.max(0.6, Math.min(1.6, (z - 2) * 0.25)) * size / 256; ctx.lineJoin = 'round'; ctx.stroke(land);
    }
  }});
}

/* ---- relief shading from the elevation tiles, lit by the sun (see shade.js); `sun` is its ECEF direction or null for a default light ---- */
export function hillshadeProvider(sun, ve = 1.8, id = 0) {
  return new CanvasProvider({size: 512, maxLevel: 18, draw: async (ctx, z, x, y, size) => {
    const zd = Math.min(z, 12), sh = z - zd, dx = x >> sh, dy = y >> sh, n = 1 << zd;
    const lon = ((dx + 0.5) / n * 2 - 1) * Math.PI, lat = Math.atan(Math.sinh(Math.PI * (1 - 2 * (dy + 0.5) / n)));
    const sa = sun ? sunAt(sun, lon, lat) : {az: 135 * Math.PI / 180, el: 40 * Math.PI / 180};
    const cv = await shadeTile(zd, dx, dy, sa.az, sa.el, ve, id);
    if (!cv) { if (!demAbsent(zd, dx, dy)) throw new Error('elevation tile did not load'); return; }
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    if (sh === 0) ctx.drawImage(cv, 0, 0, size, size);
    else { const w = DEM_SIZE >> sh || 1, sx = (x - (dx << sh)) * w, sy = (y - (dy << sh)) * w; ctx.drawImage(cv, sx, sy, w, w, 0, 0, size, size); }
  }});
}

/* ---- terrain: heights from the same tiles, 129 x 129 per mesh tile; the sea is held flat at 0 ---- */
export class TerrariumTerrain {
  constructor(maxLevel = 12) {
    this.tilingScheme = new WebMercatorTilingScheme();
    this.ready = true; this.readyEvent = new CEvent(); this.errorEvent = new CEvent();
    this.hasWaterMask = false; this.hasVertexNormals = false; this.credit = undefined; this.availability = undefined;
    this._max = maxLevel; this.W = 129;
    this.errorEvent.addEventListener(e => { if (e.timesRetried < 4) e.retry = true; });
  }
  getLevelMaximumGeometricError(level) { return Ellipsoid.WGS84.maximumRadius * 2 * Math.PI * 0.25 / (this.W * (1 << level)); }
  getTileDataAvailable(x, y, level) { return level <= this._max; }
  loadTileDataAvailability() { return undefined; }
  async requestTileGeometry(x, y, level) {
    const W = this.W, h = new Float32Array(W * W);
    const dem = level <= this._max ? await getDem(level, x, y) : null;
    if (!dem && level <= this._max && !demAbsent(level, x, y)) throw new Error('elevation tile did not load');   // not flat ground: ask again
    if (dem) {
      const S = DEM_SIZE, step = (S - 1) / (W - 1);
      for (let j = 0; j < W; j++) {
        const v = j * step, j0 = Math.min(S - 2, Math.floor(v)), ay = v - j0;
        for (let i = 0; i < W; i++) {
          const u = i * step, i0 = Math.min(S - 2, Math.floor(u)), ax = u - i0;
          const a = dem[j0 * S + i0], b = dem[j0 * S + i0 + 1], c = dem[(j0 + 1) * S + i0], d = dem[(j0 + 1) * S + i0 + 1];
          const e = (a * (1 - ax) + b * ax) * (1 - ay) + (c * (1 - ax) + d * ax) * ay;
          h[j * W + i] = e > 0 ? e : 0;
        }
      }
    }
    return new HeightmapTerrainData({buffer: h, width: W, height: W, childTileMask: 15,
      structure: {heightScale: 1, heightOffset: 0, elementsPerHeight: 1, stride: 1, elementMultiplier: 256, isBigEndian: false}});
  }
}
