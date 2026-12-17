import {readDoc, ownerTables, colourOf} from './data.js';
import {build, ProvinceArt} from './political.js';
window.ptest = {
  async load(file) {
    const t0 = performance.now(); const doc = await readDoc(file); const t1 = performance.now();
    const geo = await build(doc.map, doc.fit); const t2 = performance.now();
    this.doc = doc; this.geo = geo; this.tables = ownerTables(doc.map);
    this.art = new ProvinceArt(geo);
    return {read: t1 - t0, build: t2 - t1, stats: geo.stats, dates: doc.dates.length};
  },
  setDate(date) {
    const m = this.doc.map; const tb = this.tables[date];
    this.art.setOwners(tb.own, t => colourOf(m, m.tags[t], date), m.tags.length);
  },
  /** draw a window of tiles at zoom z centred on lon/lat into the page canvas */
  render(lon, lat, z, cols, rows, size, borders = true, fills = true) {
    const cv = document.getElementById('cv'); cv.width = cols * size; cv.height = rows * size;
    const g = cv.getContext('2d'); g.fillStyle = '#1b2a3a'; g.fillRect(0, 0, cv.width, cv.height);
    const n = 1 << z, wx = (lon + 180) / 360 * n, s = Math.sin(lat * Math.PI / 180), wy = (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * n;
    const tx0 = Math.floor(wx - cols / 2), ty0 = Math.floor(wy - rows / 2);
    const t0 = performance.now(); let tiles = 0;
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const t = document.createElement('canvas'); t.width = t.height = size; const c = t.getContext('2d');
      if (fills) this.art.fillTile(c, z, tx0 + i, ty0 + j, size);
      const f = document.createElement('canvas'); f.width = f.height = size;
      if (borders) this.art.borderTile(f.getContext('2d'), z, tx0 + i, ty0 + j, size);
      g.globalAlpha = 0.9; g.drawImage(t, i * size, j * size); g.globalAlpha = 1; g.drawImage(f, i * size, j * size); tiles++;
    }
    return {ms: performance.now() - t0, tiles};
  },
};
