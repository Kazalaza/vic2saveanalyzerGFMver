/* ======================================================================================================
   Atlas plate, part 4: the page. A plate with a header, a graduated neatline, insets, a compass, a key and aged paper,
   and the one function the Export button calls.
   ====================================================================================================== */
function atlRand(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/* Anything smooth (a gradient, a stain) is computed on a coarse grid and stretched. A gradient drawn at full size is dithered
   by the browser pixel by pixel, which makes a picture that will not compress; stretched from a grid it stays smooth.
   `fn(x, y)` gives [r, g, b] multipliers (0..1) at a point of the picture; the layer is multiplied over what is drawn. */
function atlSmoothLayer(g, W, H, div, fn) {
  const c = document.createElement('canvas');
  c.width = Math.ceil(W / div) + 1; c.height = Math.ceil(H / div) + 1;
  const cg = c.getContext('2d'), im = cg.createImageData(c.width, c.height), d = im.data;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) {
    const m = fn((x + .5) * div, (y + .5) * div), o = (y * c.width + x) * 4;
    d[o] = Math.round(255 * m[0]); d[o + 1] = Math.round(255 * m[1]); d[o + 2] = Math.round(255 * m[2]); d[o + 3] = 255;
  }
  cg.putImageData(im, 0, 0);
  g.save();
  g.globalCompositeOperation = 'multiply';
  g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
  g.drawImage(c, 0, 0, c.width * div, c.height * div);
  g.restore();
}
/* Paper: mottled, with fibres, a little darker and browner towards the edges. Multiplied over everything. */
function atlPaper(g, W, H, k) {
  const rnd = atlRand(20240611);
  const off = (typeof window !== 'undefined' && window.__atlOff) || '';
  if (!off.includes('mottle')) {
    const blobs = [];
    for (let i = 0; i < 46; i++) blobs.push({x: rnd() * W, y: rnd() * H, r: (60 + rnd() * 240) * k, a: .03 + rnd() * .07 * (rnd() < .3 ? -.6 : 1)});
    const cx = W / 2, cy = H / 2, r0 = Math.min(W, H) * .38, r1 = Math.hypot(W, H) * .56;
    atlSmoothLayer(g, W, H, Math.max(4, Math.round(8 * k / 3.2)), (x, y) => {
      let dk = 0;
      for (const b of blobs) { const q = ((x - b.x) * (x - b.x) + (y - b.y) * (y - b.y)) / (2 * b.r * b.r); if (q < 6) dk += b.a * Math.exp(-q); }
      const v = Math.max(0, Math.min(1, (Math.hypot(x - cx, y - cy) - r0) / (r1 - r0)));
      dk += v * v * (3 - 2 * v) * .42;
      dk = Math.max(-.05, dk);
      return [1 - dk * .16, 1 - dk * .24, 1 - dk * .36];
    });
  }
  g.save();
  g.globalCompositeOperation = 'multiply';
  // grain: coarse specks of a few shades
  const mode = (typeof window !== 'undefined' && window.__atlGrain) || 'blocks';
  if (mode !== 'none') {
    const n = 120, tile = document.createElement('canvas'); tile.width = tile.height = n;
    const tg = tile.getContext('2d'), im = tg.createImageData(n, n), d = im.data;
    for (let i = 0; i < n * n; i++) {
      const v = [249, 253, 255, 255][(rnd() * 4) | 0];
      d[i * 4] = v; d[i * 4 + 1] = v - 2; d[i * 4 + 2] = v - 6; d[i * 4 + 3] = 255;
    }
    tg.putImageData(im, 0, 0);
    const cell = Math.max(2, Math.min(4, Math.round(k * .95)));
    const big = document.createElement('canvas'); big.width = big.height = n * cell;
    const bg = big.getContext('2d'); bg.imageSmoothingEnabled = false; bg.drawImage(tile, 0, 0, big.width, big.height);
    g.globalAlpha = .5; g.fillStyle = g.createPattern(big, 'repeat'); g.fillRect(0, 0, W, H);
    g.globalAlpha = 1;
  }
  // fibres
  g.strokeStyle = 'rgba(150,120,80,.07)'; g.lineWidth = .7 * k;
  for (let i = 0; i < (off.includes('fibre') ? 0 : 520); i++) {
    const x = rnd() * W, y = rnd() * H, a = rnd() * Math.PI * 2, l = (6 + rnd() * 22) * k;
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + .6) * l * .5, y + Math.sin(a + .6) * l * .5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  g.restore();
}

/* The neatline: a band all round the map, alternately black and paper in equal blocks, ruled inside and out, and a plain
   rule a little further out. */
function atlNeatline(g, a, k) {
  const bw = 10 * k, x0 = a.x - bw, y0 = a.y - bw, x1 = a.x + a.w + bw, y1 = a.y + a.h + bw;
  g.save();
  g.fillStyle = 'rgba(244,236,214,.96)';
  g.fillRect(x0, y0, x1 - x0, bw); g.fillRect(x0, a.y + a.h, x1 - x0, bw); g.fillRect(x0, a.y, bw, a.h); g.fillRect(a.x + a.w, a.y, bw, a.h);
  const nx = Math.max(6, Math.round(a.w / (46 * k))), ny = Math.max(4, Math.round(a.h / (46 * k)));
  g.fillStyle = ATL_INK;
  for (let i = 0; i < nx; i += 2) {
    const bx = a.x + a.w * i / nx, bwid = a.w / nx;
    g.fillRect(bx, y0, bwid, bw); g.fillRect(bx, a.y + a.h, bwid, bw);
  }
  for (let j = 0; j < ny; j += 2) {
    const by = a.y + a.h * j / ny, bh = a.h / ny;
    g.fillRect(x0, by, bw, bh); g.fillRect(a.x + a.w, by, bw, bh);
  }
  g.strokeStyle = ATL_INK; g.lineWidth = 1.4 * k;
  g.strokeRect(a.x, a.y, a.w, a.h);
  g.strokeRect(x0, y0, x1 - x0, y1 - y0);
  g.lineWidth = .7 * k; g.strokeRect(x0 - 5 * k, y0 - 5 * k, x1 - x0 + 10 * k, y1 - y0 + 10 * k);
  g.lineWidth = 2.6 * k; g.strokeRect(x0 - 11 * k, y0 - 11 * k, x1 - x0 + 22 * k, y1 - y0 + 22 * k);
  g.restore();
}

function atlCompass(g, cx, cy, r, k) {
  g.save(); g.translate(cx, cy);
  g.beginPath(); g.arc(0, 0, r * 1.36, 0, Math.PI * 2); g.fillStyle = 'rgba(244,236,214,.62)'; g.fill();
  g.strokeStyle = ATL_INK; g.lineWidth = 1.5 * k; g.beginPath(); g.arc(0, 0, r * 1.14, 0, Math.PI * 2); g.stroke();
  g.lineWidth = .8 * k; g.beginPath(); g.arc(0, 0, r * 1.02, 0, Math.PI * 2); g.stroke();
  g.lineWidth = .8 * k;
  for (let i = 0; i < 32; i++) {
    const a = i * Math.PI / 16, l = i % 4 === 0 ? 1.02 : i % 2 === 0 ? 1.07 : 1.1;
    g.beginPath(); g.moveTo(Math.sin(a) * r * l, -Math.cos(a) * r * l); g.lineTo(Math.sin(a) * r * 1.14, -Math.cos(a) * r * 1.14); g.stroke();
  }
  for (let i = 0; i < 8; i++) {
    const card = i % 2 === 0, L = card ? r : r * .62, w = L * (card ? .2 : .16), a = i * Math.PI / 4;
    g.save(); g.rotate(a);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(w, -L * .24); g.lineTo(0, -L); g.closePath(); g.fillStyle = ATL_INK; g.fill();
    g.beginPath(); g.moveTo(0, 0); g.lineTo(-w, -L * .24); g.lineTo(0, -L); g.closePath(); g.fillStyle = 'rgba(250,244,226,.96)'; g.fill();
    g.lineWidth = .9 * k; g.strokeStyle = ATL_INK; g.stroke();
    g.restore();
  }
  g.beginPath(); g.arc(0, 0, r * .09, 0, Math.PI * 2); g.fillStyle = ATL_INK; g.fill();
  g.font = atlFace('700 {}px ' + ATL_SERIF, r * .52); g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.lineWidth = r * .14; g.strokeStyle = 'rgba(244,236,214,.9)'; g.strokeText('N', 0, -r * 1.6);
  g.fillStyle = ATL_INK; g.fillText('N', 0, -r * 1.6);
  g.restore();
}

/* How much of the country's own land (and its subjects') lies in a rectangle of the picture: the compass and the insets
   go where it is least. */
function atlCover(geo, S, rect) {
  const {c, s, frame, area} = geo;
  let n = 0;
  const step = Math.max(1, Math.round(6 / s));
  const mx0 = frame.x0 + (rect.x - area.x) / s, my0 = frame.y0 + (rect.y - area.y) / s, mx1 = mx0 + rect.w / s, my1 = my0 + rect.h / s;
  for (let y = Math.floor(my0); y < my1; y += step) {
    for (let x = Math.floor(mx0); x < mx1; x += step) {
      const i = Math.floor((y - c.y0) / c.st) * c.w + Math.floor((x - c.x0) / c.st);
      if (x < c.x0 || y < c.y0 || i < 0 || i >= c.L.length) continue;
      const l = c.L[i];
      if (l > 0) { const o = S.owners.get(l); if (o === S.index || S.subj.has(o)) n++; }
    }
  }
  return n;
}

/* The same for any land at all. */
function atlLand(geo, rect) {
  const {c, s, frame, area} = geo;
  let n = 0;
  const step = Math.max(1, Math.round(6 / s));
  const mx0 = frame.x0 + (rect.x - area.x) / s, my0 = frame.y0 + (rect.y - area.y) / s, mx1 = mx0 + rect.w / s, my1 = my0 + rect.h / s;
  for (let y = Math.floor(my0); y < my1; y += step) {
    for (let x = Math.floor(mx0); x < mx1; x += step) {
      const i = Math.floor((y - c.y0) / c.st) * c.w + Math.floor((x - c.x0) / c.st);
      if (x < c.x0 || y < c.y0 || i < 0 || i >= c.L.length) continue;
      if (c.L[i] > 0) n++;
    }
  }
  return n;
}
/* The windows of the plate for the country's far land: which parts, in which order, and where. Mirrors the choices of the
   screen map (parts near each other share a window, the most populous win when there is not room for all). */
function atlInsetPlan(S, frame, cssW, cssH) {
  const d = mapProvinceData(S.date), sources = [];
  const box = populationBounds.get(S.index);
  if (box) for (const part of box.parts) sources.push({owner: S.index, part});
  for (const sIdx of S.subj.keys()) { const sb = populationBounds.get(sIdx); if (sb) for (const part of sb.parts) sources.push({owner: sIdx, part}); }
  const fx1 = frame.x0 + frame.width, fy1 = frame.y0 + frame.height, items = [];
  for (const {owner, part} of sources) {
    if (part.x1 >= frame.x0 && part.x0 <= fx1 && part.y1 >= frame.y0 && part.y0 <= fy1) continue;
    let pop = 0;
    if (d) for (const p of part.provinces) { const j = d.at.get(p); if (j !== undefined) pop += d.size[j]; }
    if (!pop && part.area < 24) continue;
    items.push({owner, part, pop: pop || part.area * .001, box: {x0: part.x0, x1: part.x1, y0: part.y0, y1: part.y1}});
  }
  if (!items.length) return null;
  items.sort((a, b) => b.pop - a.pop);
  const near = MAP.w * .045, span = MAP.w * .2, clusters = [];
  const gap = (a, b) => Math.hypot(Math.max(0, a.x0 - b.x1, b.x0 - a.x1), Math.max(0, a.y0 - b.y1, b.y0 - a.y1));
  for (const it of items) {
    let home = null;
    for (const c of clusters) {
      if (gap(c.box, it.box) >= near) continue;
      const m = {x0: Math.min(c.box.x0, it.box.x0), x1: Math.max(c.box.x1, it.box.x1), y0: Math.min(c.box.y0, it.box.y0), y1: Math.max(c.box.y1, it.box.y1)};
      if (m.x1 - m.x0 > span || m.y1 - m.y0 > span * .6) continue;
      home = c; c.box = m; break;
    }
    if (!home) { home = {box: {...it.box}, items: [], pop: 0}; clusters.push(home); }
    home.items.push(it); home.pop += it.pop;
  }
  clusters.sort((a, b) => b.pop - a.pop);
  const iw = Math.min(cssW * .18, 190), ih = iw / POP_INSET_ASPECT, pad = 12, between = 10;
  const fit = Math.max(1, Math.min(4, Math.floor((cssW - 2 * pad + between) / (iw + between))));
  const shown = clusters.slice(0, fit);
  const labelOf = c => {
    const by = new Map();
    for (const it of c.items) {
      let key, label;
      if (it.owner === S.index) {
        let best = null, most = -1;
        for (const p of it.part.provinces) { const j = d && d.at.get(p), w = j === undefined || !d ? 0 : d.size[j]; if (w > most) { most = w; best = p; } }
        const r = best === null ? '' : populationRegionOf(best);
        key = 'r' + r; label = r ? populationRegionName(r) : nameOf(S.tag, S.date);
      } else { key = 'o' + it.owner; label = nameOf(MAP.tags[it.owner], S.date); }
      const e = by.get(key) || {label, w: 0}; e.w += it.pop; by.set(key, e);
    }
    const rows = [...by.values()].sort((a, b) => b.w - a.w);
    return rows[0].label + (rows.length > 1 ? ' & others' : '');
  };
  // two windows never carry one caption: the second one is named for its own largest place
  const used = new Set();
  const placeOf = c => {
    let best = null, most = -1;
    for (const it of c.items) for (const p of it.part.provinces) { const j = d && d.at.get(p), w = j === undefined || !d ? 0 : d.size[j]; if (w > most) { most = w; best = p; } }
    return best === null ? null : mapProvinceName(best, S.date);
  };
  return {iw, ih, pad, between, shown: shown.map(c => {
    let label = labelOf(c);
    if (used.has(label)) { const own = placeOf(c); if (own && !used.has(own)) label = own; }
    used.add(label);
    return {box: c.box, label, owners: [...new Set(c.items.map(it => it.owner))]};
  })};
}

/* The key under the map: the symbols in use, and the page's own key for a statistic when one is on. Returns its height
   in CSS pixels; with `g` null it only measures. */
function atlKey(g, o) {
  const {x, y, w, k, items, layer} = o;
  const rowH = 16;
  let h = 40;
  const rows = layer && layer.rows ? layer.rows.length : 0;
  const cols = rows > 9 ? 3 : rows > 4 ? 2 : 1;
  const layerH = layer ? (layer.bar ? 62 : 26 + Math.ceil(rows / cols) * rowH) : 0;
  h = Math.max(h, layerH + 8);
  if (!g) return h;
  g.save();
  g.textBaseline = 'middle'; g.textAlign = 'left';
  const symW = layer ? w * .62 : w;
  let cx = x + 6 * k, cy = y + 20 * k;
  const label = (t, px) => { g.font = atlFace('500 {}px ' + ATL_SERIF, 11.5 * k); g.fillStyle = ATL_INK; g.fillText(t, px, cy + .5 * k); return px + g.measureText(t).width; };
  let first = true;
  for (const it of items) {
    const need = 40 * k + atlEm(g, it.text, '500 {}px ' + ATL_SERIF) * 11.5 * k + 16 * k;
    if (cx + need > x + symW) { cx = x + 6 * k; cy += 18 * k; }
    it.draw(g, cx, cy, k);
    cx = label(it.text, cx + 36 * k) + 18 * k;
    first = false;
  }
  if (layer) {
    const lx = x + w * .64, lw = w * .36 - 6 * k;
    g.font = atlFace('600 {}px ' + ATL_SERIF, 12 * k); g.fillStyle = ATL_INK; g.textAlign = 'left';
    g.fillText(layer.name, lx, y + 14 * k);
    if (layer.bar) {
      const gr = g.createLinearGradient(lx, 0, lx + lw, 0);
      for (const [p, c] of layer.bar) gr.addColorStop(p, c);
      g.fillStyle = gr; g.fillRect(lx, y + 26 * k, lw, 12 * k);
      g.strokeStyle = ATL_INK; g.lineWidth = .8 * k; g.strokeRect(lx, y + 26 * k, lw, 12 * k);
      g.font = atlFace('500 {}px ' + ATL_SERIF, 10.5 * k);
      if (layer.ends[0]) { g.textAlign = 'left'; g.fillText(layer.ends[0], lx, y + 48 * k); }
      if (layer.ends[1]) { g.textAlign = 'right'; g.fillText(layer.ends[1], lx + lw, y + 48 * k); }
    } else {
      const per = Math.ceil(rows / cols), cw = lw / cols;
      g.font = atlFace('500 {}px ' + ATL_SERIF, 10.5 * k);
      layer.rows.forEach((r, i) => {
        const cx2 = lx + Math.floor(i / per) * cw, cy2 = y + 30 * k + (i % per) * rowH * k;
        g.fillStyle = r.colour; g.fillRect(cx2, cy2 - 5 * k, 11 * k, 10 * k);
        g.strokeStyle = ATL_INK; g.lineWidth = .6 * k; g.strokeRect(cx2, cy2 - 5 * k, 11 * k, 10 * k);
        g.fillStyle = ATL_INK; g.textAlign = 'left'; g.fillText(r.text, cx2 + 16 * k, cy2 + .5 * k);
      });
    }
  }
  g.restore();
  return h;
}
/* The page's own key (#popmaplegend) as data: a gradient with its ends, or a list of swatches. */
function atlLayerKey() {
  const box = document.getElementById('popmaplegend');
  if (!popLayer || !box || box.hidden || !box.firstElementChild) return null;
  const name = box.querySelector('.lg-name'), bar = box.querySelector('.lg-bar'), ends = [...box.querySelectorAll('.lg-ends span')].map(e => e.textContent);
  const out = {name: name ? name.textContent : '', ends, bar: null, rows: []};
  if (bar) {
    const m = /linear-gradient\([^,]+,(.*)\)/.exec(bar.getAttribute('style') || '');
    const stops = m ? m[1].match(/rgb\([^)]+\)\s*\d+%/g) || [] : [];
    out.bar = stops.map(s => { const mm = /(rgb\([^)]+\))\s*(\d+)%/.exec(s); return [+mm[2] / 100, mm[1]]; });
    if (!out.bar.length) out.bar = null;
  }
  for (const r of box.querySelectorAll('.lg-row')) {
    const sw = r.querySelector('i');
    out.rows.push({colour: sw && sw.style.background || '#999', text: r.textContent.replace(/\s+/g, ' ').trim()});
  }
  return out;
}

/* What the plate shows. A view the person has zoomed or moved is kept as it is. The standard view is not: it is a fixed
   fraction of the world for a country with far-flung land, which leaves a small country lost in sea, so the plate is cut
   to the country's own home land (and the next-door land of its subjects) with a margin, in a shape that suits it. */
function atlFrame(S) {
  const screen = {x0: popPainted.x0, y0: popPainted.y0, width: popPainted.width, height: popPainted.height};
  if (populationAllLand && popZoom === 1 && !popPanX && !popPanY) return {x0: 0, y0: 0, width: MAP.w, height: MAP.h};
  if (populationAllLand || populationRegion || popZoom !== 1 || popPanX || popPanY || S.index < 0) return screen;
  const box = populationBounds.get(S.index);
  if (!box) return screen;
  const extra = [];
  for (const si of S.subj.keys()) { const sb = populationBounds.get(si); if (sb) extra.push(...sb.parts); }
  // the home land, as populationHome finds it, but without the specks (a rock in the Channel, a fort on the Strait) that
  // would stretch the plate to take them in
  const capital = Number((((MAP.capitals || {})[S.date] || {})[S.tag]));
  const main = box.parts.find(p => p.provinces.has(capital)) || box.parts.reduce((a, c) => a.area > c.area ? a : c);
  const big = Math.max(...box.parts.map(p => p.area));
  const near = [...box.parts, ...extra].filter(p => p === main || (p.area >= big * .012 && Math.hypot(Math.max(0, main.x0 - p.x1, p.x0 - main.x1), Math.max(0, main.y0 - p.y1, p.y0 - main.y1)) < MAP.w * .055));
  const b = {x0: Math.min(...near.map(p => p.x0)), x1: Math.max(...near.map(p => p.x1)), y0: Math.min(...near.map(p => p.y0)), y1: Math.max(...near.map(p => p.y1))};
  const bw = b.x1 - b.x0 + 1, bh = b.y1 - b.y0 + 1;
  const ar = Math.max(1, Math.min(2.4, bw / bh));
  let width = Math.max(bw * 1.16, bh * 1.16 * ar, MAP.w * .016);
  width = Math.min(width, MAP.w * .7);
  let height = width / ar;
  if (height > MAP.h) { height = MAP.h; width = height * ar; }
  const x0 = Math.max(0, Math.min(MAP.w - width, (b.x0 + b.x1) / 2 - width / 2));
  const y0 = Math.max(0, Math.min(MAP.h - height, (b.y0 + b.y1) / 2 - height / 2));
  return {x0, y0, width, height};
}

/* One window of the plate, at `r` on `g`: a small plate of its own with a caption strip and a double rule. */
/* The state names and the figure of the layer shown, inside a window: the states of the country and of its subjects that the window
   holds. A name goes in only where it fits (otherwise the figure alone does); both follow the State names and Values switches. */
function atlInsetLetters(g, r, S, k, geo, sh) {
  const wantFigs = !!(popShowValues && popLayer);
  if ((!wantFigs && !popShowStates) || !geo || !geo.c || !geo.own) return;
  const cache = S.figsBy || (S.figsBy = new Map());
  const stateOwners = (r.c.owners || [S.index]).filter(o => o >= 0).map(owner => {
    if (wantFigs && !cache.has(owner)) cache.set(owner, populationStateFigures(S.date, owner, popLayer));
    return {owner, figs: wantFigs ? cache.get(owner) : null};
  });
  if (!stateOwners.length) return;
  const occ = atlOccupancy(Math.ceil(r.x + r.w) + 2, Math.ceil(r.y + r.h) + 2, Math.max(2, Math.round(3 * k / 3.2)));
  occ.mark(r.x, r.y, r.x + r.w, r.y + sh);
  g.save();
  g.beginPath(); g.rect(r.x, r.y, r.w, r.h); g.clip();
  try { atlLetter(g, geo, S, {k, small: true, onlyStates: true, stateOwners, figFallback: true, pointFigs: true, Fmin: 5.6 * k, Fcap: 12 * k, pointF: 6.6 * k}, occ, null); }
  finally { g.restore(); }
}
function atlDrawInset(g, r, S, k) {
  const bx = r.c.box, bw = bx.x1 - bx.x0 + 1, bh = bx.y1 - bx.y0 + 1;
  const width = Math.max(bw * 1.5, bh * 1.5 * POP_INSET_ASPECT, MAP.w * .007), height = width / POP_INSET_ASPECT;
  const view = {x0: (bx.x0 + bx.x1) / 2 - width / 2, y0: (bx.y0 + bx.y1) / 2 - height / 2, width, height};
  g.save();
  g.shadowColor = ATL_WEB ? 'rgba(60,64,67,.4)' : 'rgba(40,28,16,.4)'; g.shadowBlur = 8 * k; g.fillStyle = atlCss(ATL_SEA); g.fillRect(r.x, r.y, r.w, r.h); g.restore();
  const geoIn = atlGround(g, {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.w), h: Math.round(r.h)}, view, S, {k, u: .62, keepRocks: true});
  const sh = 15 * k;
  atlInsetLetters(g, r, S, k, geoIn, sh);
  if (ATL_WEB) {
    g.fillStyle = 'rgba(255,255,255,.94)'; g.fillRect(r.x, r.y, r.w, sh);
    g.font = atlFace('500 {}px ' + ATL_SERIF, 10 * k); g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#3c4043';
    let lab = r.c.label;
    while (lab.length > 3 && g.measureText(lab).width > r.w - 10 * k) lab = lab.slice(0, -2);
    g.fillText(lab === r.c.label ? lab : lab.trimEnd() + '…', r.x + 5 * k, r.y + sh / 2 + .5 * k);
    g.strokeStyle = 'rgba(60,64,67,.35)'; g.lineWidth = 1 * k; g.strokeRect(r.x, r.y, r.w, r.h);
    return;
  }
  g.fillStyle = 'rgba(244,236,214,.92)'; g.fillRect(r.x, r.y, r.w, sh);
  g.font = atlFace('italic 600 {}px ' + ATL_ITALIC, 10.5 * k); g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = ATL_INK;
  let label = r.c.label;
  while (label.length > 3 && g.measureText(label).width > r.w - 10 * k) label = label.slice(0, -2);
  g.fillText(label === r.c.label ? label : label.trimEnd() + '…', r.x + 5 * k, r.y + sh / 2 + .5 * k);
  g.strokeStyle = ATL_INK; g.lineWidth = 1.6 * k; g.strokeRect(r.x, r.y, r.w, r.h);
  g.lineWidth = .6 * k; g.strokeRect(r.x - 3 * k, r.y - 3 * k, r.w + 6 * k, r.h + 6 * k);
}

/* What the key under the map lists for what is on this plate. */
function atlKeyItems(S, sub, cityNames, rails, geo) {
  const items = [];
  const sw = rgb => (g2, x, y, kk) => { g2.fillStyle = atlCss(rgb); g2.fillRect(x, y - 6 * kk, 28 * kk, 12 * kk); g2.strokeStyle = ATL_INK; g2.lineWidth = .8 * kk; g2.strokeRect(x, y - 6 * kk, 28 * kk, 12 * kk); };
  const line = (w, dash, col) => (g2, x, y, kk) => { g2.save(); g2.strokeStyle = col; g2.lineWidth = w * kk; g2.setLineDash(dash.map(v => v * kk)); g2.beginPath(); g2.moveTo(x, y); g2.lineTo(x + 28 * kk, y); g2.stroke(); g2.restore(); };
  if (!S.P) items.push({text: nameOf(S.tag, S.date), draw: sw(S.nationFill)});
  if (sub) items.push({text: 'Its subjects', draw: sw(S.subjectFill)});
  if (cityNames.some(r => r.r.capital)) items.push({text: 'Capital', draw: (g2, x, y, kk) => { g2.beginPath(); g2.arc(x + 14 * kk, y, 5.4 * ATL_SYM * kk + .6 * kk, 0, 7); g2.fillStyle = atlPale(); g2.fill(); g2.lineWidth = 1.5 * ATL_SYM * kk; g2.strokeStyle = ATL_INK; g2.stroke(); g2.beginPath(); g2.arc(x + 14 * kk, y, 2.5 * ATL_SYM * kk + .3 * kk, 0, 7); g2.fillStyle = ATL_INK; g2.fill(); }});
  if (cityNames.some(r => r.r.mine && !r.r.capital)) items.push({text: 'City', draw: (g2, x, y, kk) => { g2.beginPath(); g2.arc(x + 14 * kk, y, 3.5 * ATL_SYM * kk + .4 * kk, 0, 7); g2.fillStyle = ATL_INK; g2.fill(); }});
  if (popShowProvs && geo.fine) items.push({text: 'Province boundary', draw: line(.55, [1.2, 2.2], ATL_WEB ? 'rgba(112,118,124,.8)' : 'rgba(60,40,25,.55)')});
  if (rails.length && ATL_WEB) items.push({text: 'Railway', draw: (g2, x, y, kk) => { g2.save(); g2.lineWidth = 3 * ATL_SYM * kk; g2.strokeStyle = '#757a80'; g2.beginPath(); g2.moveTo(x, y); g2.lineTo(x + 28 * kk, y); g2.stroke(); g2.lineWidth = 1.5 * ATL_SYM * kk; g2.strokeStyle = '#fff'; g2.setLineDash([5 * kk, 5 * kk]); g2.stroke(); g2.restore(); }});
  else if (rails.length) items.push({text: 'Railway', draw: (g2, x, y, kk) => { g2.save(); g2.lineWidth = 1.6 * ATL_SYM * kk; g2.strokeStyle = ATL_INK; g2.beginPath(); g2.moveTo(x, y); g2.lineTo(x + 28 * kk, y); g2.stroke(); g2.lineWidth = 5.4 * ATL_SYM * kk; g2.setLineDash([1.35 * ATL_SYM * kk, 5 * kk]); g2.stroke(); g2.restore(); }});
  if (popShowBorders) items.push({text: 'State boundary', draw: line(ATL_WEB ? .9 : .95, ATL_WEB ? [4, 2.6] : [5, 2.6], ATL_WEB ? 'rgba(158,106,163,.95)' : 'rgba(60,34,20,.9)')});
  items.push({text: 'Boundary', draw: line(ATL_WEB ? 1.5 : 1.25, ATL_WEB ? [7, 2.4, 1.6, 2.4] : [8, 2.4, 1.4, 2.4], ATL_WEB ? 'rgba(141,97,147,.98)' : 'rgba(52,36,24,.95)')});
  return items;
}


/* The plate as a canvas, `k` device pixels to a CSS pixel of its 1000-pixel-wide layout: 3.2 is a 3400-pixel picture, 8 an 8500-pixel one,
   13 a 14000-pixel one (atlasExportEncoded picks the size). */
async function atlasExportDraw(k = 3.2) {
  const web = typeof popWebMap !== 'undefined' && !!popWebMap;
  atlUseLook(web);
  try { return await atlasPlateDraw(k, web); } finally { atlUseLook(false); }
}
async function atlasPlateDraw(k, web) {
  const S = atlScene();
  const frame = atlFrame(S);
  const cssW = 1000, cssH = cssW * frame.height / frame.width;
  const W = Math.round(cssW * k), H = Math.round(cssH * k);
  try {
    const wait = (p, ms) => Promise.race([p, new Promise(r => setTimeout(r, ms))]);
    await wait(Promise.all(['700 20px "Playfair Display"', '600 20px "Playfair Display"', '500 20px "Playfair Display"'].map(f => document.fonts.load(f).catch(() => null))), 2500);
    await wait(document.fonts.ready, 1500);
  } catch (e) { /* the fallback faces do */ }
  const sub = S.subj.size > 0 && !S.P;
  const layerKey = atlLayerKey();

  // the map first, on a sheet of its own: where the page puts the windows depends on what the map leaves free
  const mapCv = document.createElement('canvas');
  mapCv.width = W; mapCv.height = H;
  const mg = mapCv.getContext('2d');
  const area0 = {x: 0, y: 0, w: W, h: H};
  const geo = atlGround(mg, area0, frame, S, {k, provLines: popShowProvs});
  const cityInfo = S.index >= 0 && mapProvinceData(S.date) ? atlCities(S, frame) : {list: [], mineCount: 0, all: []};
  let rails = [];
  if (popShowRails && S.index >= 0 && geo.s >= .8) {
    // the neighbours' lines first (they are drawn lighter), then the country's own
    if (cityInfo.byOwner) {
      const near = [...cityInfo.byOwner].filter(([, l]) => l.length >= 3).sort((a, b) => b[1].length - a[1].length).slice(0, 4);
      for (const [o, l] of near) rails.push(...atlRails(geo, S, {all: l, mineCount: l.length}, o));
    }
    rails.push(...atlRails(geo, S, cityInfo));
  }
  atlDrawRails(mg, geo, rails, {k});
  // where the railways run, so that lettering keeps off them where it can
  const railOcc = atlOccupancy(W, H, Math.round(5 * k / 3.2));
  for (const ch of rails) {
    for (let i = 1; i < ch.pts.length; i++) {
      const ax = geo.area.x + (ch.pts[i - 1][0] - frame.x0) * geo.s, ay = geo.area.y + (ch.pts[i - 1][1] - frame.y0) * geo.s;
      const bx = geo.area.x + (ch.pts[i][0] - frame.x0) * geo.s, by = geo.area.y + (ch.pts[i][1] - frame.y0) * geo.s;
      const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / (3 * k)));
      for (let q = 0; q <= n; q++) { const x = ax + (bx - ax) * q / n, y = ay + (by - ay) * q / n; railOcc.mark(x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k); }
    }
  }

  // the windows: in the corner of the map that has the least of the country in it, or, where every corner has some, in a
  // row under the map
  const occ = atlOccupancy(W, H, Math.round(5 * k / 3.2));
  const plan = popInsets && !populationAllLand && !populationRegion ? atlInsetPlan(S, frame, cssW, cssH) : null;
  let cornerRects = [], stripRects = [];
  if (plan) {
    const n = plan.shown.length, rowW = n * plan.iw + (n - 1) * plan.between;
    const spots = [[plan.pad, cssH - plan.pad - plan.ih, 0], [plan.pad, plan.pad, 3], [cssW - plan.pad - rowW, plan.pad, 6], [cssW - plan.pad - rowW, cssH - plan.pad - plan.ih, 9]];
    let best = spots[0], cost = Infinity, landCost = 0;
    for (const sp of spots) {
      const c = atlCover(geo, S, {x: sp[0] * k, y: sp[1] * k, w: rowW * k, h: plan.ih * k});
      if (c + sp[2] < cost) { cost = c + sp[2]; best = sp; landCost = c; }
    }
    if (landCost > 0 || web) stripRects = plan.shown.map((c, i) => ({w: plan.iw * k, h: plan.ih * k, c, i, n}));
    else cornerRects = plan.shown.map((c, i) => ({x: (best[0] + i * (plan.iw + plan.between)) * k, y: best[1] * k, w: plan.iw * k, h: plan.ih * k, c}));
    for (const r of cornerRects) occ.mark(r.x - 4 * k, r.y - 4 * k, r.x + r.w + 4 * k, r.y + r.h + 4 * k);
  }
  // the compass: in the corner with the least land
  const cr = 36, cw = cr * 2.8, ch = cr * 3.35;
  const cornerSpots = [[cssW - cw - 14, 14], [14, 14], [cssW - cw - 14, cssH - ch - 14], [14, cssH - ch - 14]];
  let compass = null, cost = Infinity;
  for (const sp of web ? [] : cornerSpots) {
    const rect = {x: sp[0] * k, y: sp[1] * k, w: cw * k, h: ch * k};
    const hitsInset = cornerRects.some(r => rect.x < r.x + r.w && rect.x + rect.w > r.x && rect.y < r.y + r.h && rect.y + rect.h > r.y);
    const c = atlCover(geo, S, rect) * 4 + atlLand(geo, rect) + (hitsInset ? 1e7 : 0);
    if (c < cost) { cost = c; compass = rect; }
  }
  if (compass) occ.mark(compass.x - 4 * k, compass.y - 4 * k, compass.x + compass.w + 4 * k, compass.y + compass.h + 4 * k);
  // the web look: an information card on one side and the map controls on the other, on whichever side has less of the country under them
  let webc = null, webFlag = null;
  if (web) {
    const src0 = typeof flagSrc === 'function' ? flagSrc(S.tag) : null;
    if (src0) webFlag = await new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src0; setTimeout(() => res(null), 2500); });
    let bestCost = Infinity;
    for (const flip of [false, true]) {
      const cand = atlWebCards(mg, S, k, cssW, cssH, !!webFlag, flip);
      let c = 0;
      for (const r of [cand.info, cand.zoom, cand.compass]) c += atlCover(geo, S, {x: r.x * k, y: r.y * k, w: r.w * k, h: r.h * k});
      if (c < bestCost) { bestCost = c; webc = cand; }
    }
    for (const r of webc.rects) occ.mark((r.x - 6) * k, (r.y - 6) * k, (r.x + r.w + 6) * k, (r.y + r.h + 6) * k);
  }

  // the cities, then the names
  const cityNames = popShowCities ? atlDrawCities(mg, geo, S, cityInfo, {k}, occ) : [];
  const figs = popShowValues && popLayer && S.index >= 0 ? populationStateFigures(S.date, S.index, popLayer) : null;
  const lettered = atlLetter(mg, geo, S, {k, soft: railOcc}, occ, figs);
  for (const r of cornerRects) atlDrawInset(mg, r, S, k);
  if (compass) atlCompass(mg, compass.x + compass.w / 2, compass.y + 1.95 * cr * k, cr * k, k);
  if (web) {
    atlWebDraw(mg, webc, k, webFlag);
    return atlWebPage({mapCv, W, H, k, cssW, S, plan, stripRects, layerKey, sub, cityNames, rails, geo, lettered, cornerRects});
  }

  // the page
  const padX = 34, top = 20, headH = 104, gapT = 24;
  const keyH = atlKey(null, {layer: layerKey, k, items: []});
  const stripH = stripRects.length ? plan.ih + 34 : 0;
  const out = document.createElement('canvas');
  const voteData = popShowVote && typeof elPlateData === 'function' ? elPlateData(S.tag, S.date) : null;
  const voteH = voteData ? elPanel(null, {k}) + 14 : 0;
  const footH = 34 + stripH + keyH + voteH + 26;
  out.width = Math.round((cssW + 2 * padX) * k);
  out.height = Math.round((top + headH + gapT + cssH + footH) * k);
  const g = out.getContext('2d');
  g.fillStyle = atlCss(ATL_PAPER); g.fillRect(0, 0, out.width, out.height);
  atlSmoothLayer(g, out.width, out.height, Math.round(16 * k / 3.2), (x, y) => { const t = y / out.height * .36; return [1 - t * .1, 1 - t * .2, 1 - t * .3]; });
  const area = {x: Math.round(padX * k), y: Math.round((top + headH + gapT) * k), w: W, h: H};
  g.drawImage(mapCv, area.x, area.y);
  atlNeatline(g, area, k);
  if (stripRects.length) {
    const n = stripRects.length, rowW = (n * plan.iw + (n - 1) * plan.between) * k;
    stripRects.forEach(r => {
      r.x = area.x + (W - rowW) / 2 + r.i * (plan.iw + plan.between) * k;
      r.y = area.y + H + 34 * k;
      atlDrawInset(g, r, S, k);
    });
  }

  // header
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const cx0 = padX * k, cx1 = (padX + cssW) * k;
  let tx = cx0;
  const src = typeof flagSrc === 'function' ? flagSrc(S.tag) : null;
  const hy = top * k;
  if (src) {
    const im = await new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src; setTimeout(() => res(null), 2500); });
    if (im) {
      const fw = 118 * k, fh = fw * 2 / 3, fy = hy + 6 * k;
      g.save(); g.shadowColor = 'rgba(40,28,16,.35)'; g.shadowBlur = 5 * k; g.shadowOffsetY = 1.5 * k;
      g.drawImage(im, cx0 + 4 * k, fy, fw, fh); g.restore();
      g.strokeStyle = ATL_INK; g.lineWidth = 1.4 * k; g.strokeRect(cx0 + 4 * k, fy, fw, fh);
      tx = cx0 + fw + 28 * k;
    }
  }
  const d = S.date.split('.').map(Number), when = `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
  const er = econData(S.date).byTag.get(S.tag);
  const bits = [`As of ${when}`];
  if (er && er.pop) bits.push((er.pop * ECON_PEOPLE).toLocaleString('en-US') + ' inhabitants');
  if (populationRegion) bits.push(populationRegionName(populationRegion));
  if (S.P) bits.push('shaded by ' + S.P.def.label.toLowerCase().replace(/\bgdp\b/g, 'GDP'));
  const title = nameOf(S.tag, S.date).toUpperCase();
  const room = cx1 - tx;
  let size = 54;
  const tr = .16;
  const fitTitle = () => atlTextEm(g, title, '700 {}px ' + ATL_SERIF, tr) * size * k;
  while (fitTitle() > room && size > 26) size -= 2;
  const ty = hy + (size + 8) * k;
  g.fillStyle = ATL_INK;
  { let px = tx; g.font = atlFace('700 {}px ' + ATL_SERIF, size * k); for (const chr of title) { g.fillText(chr, px, ty); px += (atlEm(g, chr, '700 {}px ' + ATL_SERIF) + tr) * size * k; } }
  const ry = ty + 11 * k;
  g.strokeStyle = ATL_INK; g.lineWidth = 1.5 * k; g.beginPath(); g.moveTo(tx, ry); g.lineTo(cx1, ry); g.stroke();
  g.lineWidth = .7 * k; g.beginPath(); g.moveTo(tx, ry + 4 * k); g.lineTo(cx1, ry + 4 * k); g.stroke();
  const dm = (cx1 + tx) / 2; g.fillStyle = atlCss(ATL_PAPER); g.fillRect(dm - 14 * k, ry - 3 * k, 28 * k, 10 * k);
  g.fillStyle = ATL_INK; g.beginPath(); g.moveTo(dm, ry - 3 * k); g.lineTo(dm + 6 * k, ry + 2 * k); g.lineTo(dm, ry + 7 * k); g.lineTo(dm - 6 * k, ry + 2 * k); g.closePath(); g.fill();
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 17 * k); g.fillStyle = 'rgba(52,38,26,.92)';
  g.fillText(bits.join('   ·   '), tx, ry + 21 * k);

  // key
  const ky = area.y + H + (34 + stripH) * k, items = atlKeyItems(S, sub, cityNames, rails, geo);
  g.strokeStyle = ATL_INK; g.lineWidth = .8 * k;
  g.beginPath(); g.moveTo(cx0, ky - 5 * k); g.lineTo(cx1, ky - 5 * k); g.stroke();
  atlKey(g, {x: cx0, y: ky, w: cssW * k, k, items, layer: layerKey});
  if (voteData) {
    const vy = ky + (keyH + 8) * k;
    g.strokeStyle = ATL_INK; g.lineWidth = .8 * k; g.beginPath(); g.moveTo(cx0, vy); g.lineTo(cx1, vy); g.stroke();
    elPanel(g, {x: cx0, y: vy + 6 * k, w: cssW * k, k, data: voteData});
  }
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 11 * k); g.fillStyle = 'rgba(70,52,36,.75)'; g.textAlign = 'center';
  g.fillText('Victoria II campaign returns  ·  drawn from the save files  ·  boundaries and names as they stand in the save', out.width / 2, out.height - 12 * k);

  atlPaper(g, out.width, out.height, k);
  out.__atlas = {vote: !!voteData, rails: rails.length, cities: cityNames.length, labels: lettered.length, lettered, st: geo.st, strip: stripRects.length, corner: cornerRects.length};
  return out;
}

/* How large the plate may be drawn: the biggest picture that stays well inside what a browser keeps in one canvas (Chrome stops at
   268 million pixels and 32,767 on a side; this keeps under 200 million and 16,000). How tall the page is depends on the map and on
   what goes under it (key, vote panel, windows), so the plate is drawn once, small, to learn its shape. */
const ATL_MAXPX = 200e6, ATL_MAXSIDE = 16000, ATL_KMAX = 16;
async function atlasExportTop() {
  let top = 8;
  try {
    const small = await atlasExportDraw(1);
    const w = small.width, h = small.height;
    small.width = small.height = 1;
    top = Math.min(ATL_KMAX, Math.sqrt(ATL_MAXPX / (w * h)), ATL_MAXSIDE / Math.max(w, h)) * .98;
  } catch (e) { console.warn('plate size probe failed, using the old size', e); }
  return Math.max(3.2, Math.floor(top * 10) / 10);
}

/* The plate at the largest size this browser will draw and save. A canvas too large for the machine fails in one of two places,
   in the drawing or in the PNG made from it, so each size is tried through to the file, from the largest down. */
async function atlasExportEncoded() {
  let last = null;
  const top = await atlasExportTop();
  const ladder = [top, top * .75, 8, 6, 4.5, 3.2].filter((k, i, a) => k <= top + 1e-9 && k >= 3.2 - 1e-9 && a.findIndex(j => Math.abs(j - k) < k * .08) === i);
  for (const k of ladder) {
    let cv = null;
    try {
      cv = await atlasExportDraw(k);
      if (cv.width * cv.height > 240e6 && k > 3.2) { last = new Error('the plate came out too large (' + cv.width + ' x ' + cv.height + ')'); cv = null; continue; }
      const blob = await new Promise(res => cv.toBlob(res, 'image/png'));
      if (blob && blob.size > 0) return {toBlob: cb => cb(blob), k, width: cv.width, height: cv.height, __atlas: cv.__atlas};
      last = new Error('the browser could not save a ' + cv.width + ' x ' + cv.height + ' picture');
    } catch (e) { last = e; console.warn('plate at ' + k + ' failed', e); }
    cv = null;
    await new Promise(r => setTimeout(r, 80));
  }
  throw last || new Error('the plate could not be drawn');
}
