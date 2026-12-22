/* ======================================================================================================
   The world as an online map: a tab of its own. The whole world drawn the way the plate's web look draws a country (flat
   colours, grey lettering, purple dashed borders, a railway as a grey line with white dashes), panned and zoomed like one.
   What is on screen is a picture of the view with a margin around it; a pan inside the margin only slides the picture, and
   a zoom stretches it until the real one (re-lettered for the new scale, as an online map does) replaces it.
   ====================================================================================================== */
const WM = {
  date: null, layer: '', zoom: 1, ox: 0, oy: 0, cssW: 0, cssH: 0, k: 1, canvas: null,
  img: null, timer: 0, drag: null, pinned: null, ms: 0,
  show: {names: true, cities: true, rails: true, provs: true, seas: true, values: true}, ready: false
};
const WM_OVER = .18, WM_MAXZ = 40;
const wmFit = () => WM.cssW / MAP.w;                   // CSS pixels to a map pixel with the whole world across the panel
const wmScale = () => wmFit() * WM.zoom;
function wmFrame() { const sc = wmScale(); return {x0: WM.ox, y0: WM.oy, width: WM.cssW / sc, height: WM.cssH / sc}; }
function wmClamp() {
  const sc = wmScale(), vw = WM.cssW / sc, vh = WM.cssH / sc;
  WM.ox = vw >= MAP.w ? (MAP.w - vw) / 2 : Math.min(Math.max(WM.ox, 0), MAP.w - vw);
  WM.oy = vh >= MAP.h ? (MAP.h - vh) / 2 : Math.min(Math.max(WM.oy, 0), MAP.h - vh);
}

/* The plate's switches are the plate's own variables: hold them to this tab's for the length of one drawing (it is all
   synchronous), then put the page's back. */
function wmWith(fn) {
  const keep = [popLayer, popShowValues, popScaleCountry, popGrayOthers, popShowStates, popShowCountryName, popShowSeas, popShowRails,
    popShowProvs, popShowCities, popShowBorders, mapShowNames, popInsets, mapLayer, mapLayerFocus];
  popLayer = WM.layer; popShowValues = WM.show.values; popScaleCountry = false; popGrayOthers = false; popShowStates = false;
  popShowCountryName = false; popShowSeas = WM.show.seas; popShowRails = WM.show.rails; popShowProvs = WM.show.provs;
  popShowCities = WM.show.cities; popShowBorders = false; mapShowNames = WM.show.names; popInsets = false; mapLayer = WM.layer; mapLayerFocus = 0;
  atlUseLook(true);
  try { return fn(); }
  finally {
    atlUseLook(false);
    [popLayer, popShowValues, popScaleCountry, popGrayOthers, popShowStates, popShowCountryName, popShowSeas, popShowRails,
      popShowProvs, popShowCities, popShowBorders, mapShowNames, popInsets, mapLayer, mapLayerFocus] = keep;
  }
}

/* What the picture needs to know about the world at one save: who owns what, and the fill of each province. */
function wmScene(date, layer) {
  mapDecoded(); populationGeometry(date);
  const owners = mapOwners[date].own;
  const P = layer && mapLayerIsProvince(layer) && mapProvinceData(date) ? mapProvLayerInfo(date, layer, 0, undefined) : null;
  const L = layer && !mapLayerIsProvince(layer) ? mapLayerInfo(date, layer) : null;
  const colours = new Map();
  const colourOf = o => {
    let c = colours.get(o);
    if (!c) { c = atlHex(mapColourOf(MAP.tags[o], date)) || [150, 146, 136]; colours.set(o, c); }
    return c;
  };
  const S = {tag: '', date, owners, index: -2, subj: new Map(), base: [150, 140, 120], P, L, colourOf, region: 0, world: true};
  S.nationFill = ATL_PAPER; S.subjectFill = ATL_PAPER;
  S.fillOf = p => {
    const o = owners.get(p);
    if (o === undefined) return {key: 'U', rgb: ATL_UNOWNED};
    if (P) { const c = P.colour.get(p); return c === undefined ? {key: 'Cx', rgb: ATL_NODATA} : {key: 'C' + c, rgb: atlMix(atlInt(c), ATL_PAPER, .12)}; }
    if (L) { const c = L.colour.get(o); return c === undefined ? {key: 'Cx', rgb: ATL_NODATA} : {key: 'L' + o, rgb: atlMix(atlInt(c), ATL_PAPER, .12)}; }
    return {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_PAPER, .5)};
  };
  /* along a country's border, a band of its own colour inside its land, as the plate draws its subject's */
  S.ribbonOf = o => (P || L) ? null : atlMix(colourOf(o), ATL_PAPER, .26);
  return S;
}

/* The cities of a view, fewer when it is far out and more as it closes in: capitals first, then the most populous provinces.
   `sc` is CSS pixels to a map pixel. Returns what atlDrawCities and atlRails read. */
function wmCities(S, frame, sc) {
  const d = mapProvinceData(S.date), out = {list: [], all: [], byOwner: new Map(), mineCount: 0};
  if (!d) return out;
  const zz = sc / .25;                                 // 1 at the whole world on a panel of about 1400 pixels
  const wantCap = Math.round(16 * Math.pow(zz, 1.3)), wantCity = Math.round(14 * Math.pow(zz, 1.7));
  const x1 = frame.x0 + frame.width, y1 = frame.y0 + frame.height, m = frame.width * .004;
  const capOf = new Map();
  const caps = (MAP.capitals || {})[S.date] || {};
  for (const t in caps) capOf.set(Number(caps[t]), t);
  const caprows = [], rows = [];
  for (let i = 0; i < d.n; i++) {
    const pid = d.pid[i], ow = S.owners.get(pid);
    if (ow === undefined || d.size[i] <= 0) continue;
    const pos = atlProvincePos(pid);
    if (!pos || pos[0] < frame.x0 + m || pos[0] > x1 - m || pos[1] < frame.y0 + m || pos[1] > y1 - m) continue;
    const row = {pid, pop: d.size[i], x: pos[0], y: pos[1], mine: true, owner: ow, capital: capOf.get(pid) === MAP.tags[ow], rank: 0};
    (row.capital ? caprows : rows).push(row);
    let l = out.byOwner.get(ow); if (!l) { l = []; out.byOwner.set(ow, l); } l.push(row);
  }
  caprows.sort((a, b) => b.pop - a.pop); rows.sort((a, b) => b.pop - a.pop);
  for (const l of out.byOwner.values()) l.sort((a, b) => b.pop - a.pop);
  const list = caprows.slice(0, wantCap);
  rows.slice(0, wantCity).forEach((r, i) => { r.mine = i < wantCity * .4; list.push(r); });
  list.forEach((r, i) => { r.rank = i; });
  out.list = list; out.all = rows; out.mineCount = list.length;
  return out;
}

/* The figure of the layer shown for each country (by owner index), or null for the plain map. */
function wmCountryFigures(date, layer) {
  if (!layer) return null;
  if (mapLayerIsProvince(layer)) return populationStateFigures(date, null, layer, true);
  const L = mapLayerInfo(date, layer);
  if (!L || !L.value) return null;
  const out = new Map();
  for (const [tag, v] of L.value) { const i = MAP.tags.indexOf(tag); if (i >= 0) out.set(i, mapLayerFormat(L, v)); }
  return out;
}

/* The picture of `frame` (map pixels) as a canvas `cssW` x `cssH` CSS pixels at `k` device pixels to each. */
function wmPaint(frame, cssW, cssH, k, o = {}) {
  return wmWith(() => {
    const W = Math.round(cssW * k), H = Math.round(cssH * k);
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const g = cv.getContext('2d');
    const S = wmScene(WM.date, WM.layer);
    const s = W / frame.width, sc = cssW / frame.width;
    const geo = atlGround(g, {x: 0, y: 0, w: W, h: H}, frame, S, {k, provLines: WM.show.provs && sc >= .8, st: Math.max(1, Math.floor(.9 / s)), ribbonK: Math.max(.3, Math.min(1, .2 + .2 * Math.pow(sc / .25, .8))), smooth: 2});
    const cityInfo = wmCities(S, frame, sc);
    // the railways: only where the picture is close enough for a line to be a line
    let rails = [];
    if (WM.show.rails && sc >= .45) {
      const near = [...cityInfo.byOwner].filter(([, l]) => l.length >= 3).sort((a, b) => b[1].length - a[1].length).slice(0, 16);
      for (const [ow, l] of near) rails.push(...atlRails(geo, S, {all: l, mineCount: l.length}, ow));
    }
    atlDrawRails(g, geo, rails, {k});
    const railOcc = atlOccupancy(W, H, Math.round(5 * k / 3.2));
    for (const ch of rails) {
      for (let i = 1; i < ch.pts.length; i++) {
        const ax = (ch.pts[i - 1][0] - frame.x0) * geo.s, ay = (ch.pts[i - 1][1] - frame.y0) * geo.s;
        const bx = (ch.pts[i][0] - frame.x0) * geo.s, by = (ch.pts[i][1] - frame.y0) * geo.s;
        const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / (3 * k)));
        for (let q = 0; q <= n; q++) { const x = ax + (bx - ax) * q / n, y = ay + (by - ay) * q / n; railOcc.mark(x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k); }
      }
    }
    const occ = atlOccupancy(W, H, Math.round(5 * k / 3.2));
    const cityNames = WM.show.cities ? atlDrawCities(g, geo, S, cityInfo, {k}, occ) : [];
    const figs = WM.show.values ? wmCountryFigures(WM.date, WM.layer) : null;
    const lettered = atlLetter(g, geo, S, {k, world: true, stateOwners: [], soft: railOcc, countryFigs: figs, nCap: 26 * k, nMin: 8 * k,
      nameArea: .0009, seaMax: 24, seaCap: 20 * k, seaWc: 2.4}, occ, null);
    cv.__wm = {rails: rails.length, cities: cityNames.length, labels: lettered.length, lettered, st: geo.st};
    return cv;
  });
}

/* ---------------- the screen ---------------- */
const wmKey = () => [WM.date, WM.layer, mapRampName, ...Object.values(WM.show)].join('|');
function wmNeeds() {
  const im = WM.img;
  if (!im || im.key !== wmKey() || Math.abs(im.zoom - WM.zoom) > 1e-6) return true;
  const f = wmFrame(), t = Math.max(f.width, f.height) * .002;
  return f.x0 < im.frame.x0 - t || f.y0 < im.frame.y0 - t || f.x0 + f.width > im.frame.x0 + im.frame.width + t || f.y0 + f.height > im.frame.y0 + im.frame.height + t;
}
function wmBlit() {
  const cv = WM.canvas; if (!cv) return;
  const g = cv.getContext('2d'), k = WM.k;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = atlCss(ATL_LOOKS.web.SEA); g.fillRect(0, 0, cv.width, cv.height);
  const im = WM.img; if (!im) return;
  const sc = wmScale(), r = sc * k / im.px;          // the picture has im.px device pixels to a map pixel, the screen sc * k
  g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
  g.drawImage(im.cv, (im.frame.x0 - WM.ox) * sc * k, (im.frame.y0 - WM.oy) * sc * k, im.cv.width * r, im.cv.height * r);
}
function wmRenderNow() {
  clearTimeout(WM.timer); WM.timer = 0;
  const panel = document.getElementById('panel-webmap');
  if (!WM.ready || !panel || panel.hidden) return;
  const busy = document.getElementById('wmbusy');
  const sc = wmScale(), vf = wmFrame();
  const mx = vf.width * WM_OVER, my = vf.height * WM_OVER;
  const frame = {x0: vf.x0 - mx, y0: vf.y0 - my, width: vf.width + 2 * mx, height: vf.height + 2 * my};
  const cssW = frame.width * sc, cssH = frame.height * sc;
  let k = WM.k;
  while (cssW * cssH * k * k > 40e6 && k > 1) k = Math.max(1, k - .25);
  const t0 = performance.now();
  try {
    const cv = wmPaint(frame, cssW, cssH, k);
    WM.img = {cv, frame, px: cv.width / frame.width, zoom: WM.zoom, key: wmKey()};
  } catch (e) { console.error('world map', e); }
  WM.ms = performance.now() - t0;
  if (busy) busy.hidden = true;
  wmBlit();
  wmLegend();
}
function wmSchedule(delay) {
  clearTimeout(WM.timer);
  WM.timer = setTimeout(() => {
    const busy = document.getElementById('wmbusy'); if (busy) busy.hidden = false;
    requestAnimationFrame(() => setTimeout(wmRenderNow, 0));
  }, delay);
}
function wmSetView(zoom, ox, oy, now) {
  WM.zoom = Math.min(WM_MAXZ, Math.max(1, zoom)); WM.ox = ox; WM.oy = oy;
  wmClamp(); wmBlit();
  if (now) { if (wmNeeds()) wmRenderNow(); } else if (wmNeeds()) wmSchedule(190);
}
function wmZoomAt(factor, x, y, now) {
  const before = wmScale(), mx = WM.ox + x / before, my = WM.oy + y / before;
  const z = Math.min(WM_MAXZ, Math.max(1, WM.zoom * factor)), after = wmFit() * z;
  wmSetView(z, mx - x / after, my - y / after, now);
}

/* ---------------- the key ---------------- */
function wmLegendData() {
  const layer = WM.layer, date = WM.date;
  if (!layer) return null;
  const R = mapRampStops(), bar = R.map((c, i) => [i / (R.length - 1), `rgb(${c.join(',')})`]);
  if (mapLayerIsProvince(layer)) {
    const P = mapProvLayerInfo(date, layer, 0, undefined);
    if (!P) return null;
    if (P.cat) return {name: P.def.label, rows: P.rows.slice(0, 10).map(r => ({colour: `rgb(${r.rgb.join(',')})`, text: r.name})), note: P.rows.length > 10 ? (P.rows.length - 10) + ' more' : ''};
    const fmt = v => P.def.kind === 'pct' ? (v * 100).toFixed(0) + '%' : mapLayerFormat({def: P.def}, v);
    return {name: P.def.label, bar, ends: [(P.lo > P.min ? '≤ ' : '') + fmt(P.lo), fmt(P.hi)], note: (P.log ? 'log scale · ' : '') + P.count + ' provinces'};
  }
  const L = mapLayerInfo(date, layer);
  if (!L) return null;
  return {name: L.def.label, bar, ends: [(L.lo > L.min ? '≤ ' : '') + mapLayerFormat(L, L.lo), mapLayerFormat(L, L.hi)], note: (L.log ? 'log scale · ' : '') + L.count + ' countries'};
}
function wmLegend() {
  const box = document.getElementById('wmlegend'); if (!box) return;
  const L = wmLegendData();
  if (!L) { box.hidden = true; box.replaceChildren(); return; }
  box.hidden = false;
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  let h = `<div class="lg-name">${esc(L.name)}</div>`;
  if (L.bar) h += `<div class="lg-bar" style="background:linear-gradient(90deg,${L.bar.map(([p, c]) => c + ' ' + Math.round(p * 100) + '%').join(',')})"></div><div class="lg-ends"><span>${esc(L.ends[0])}</span><span>${esc(L.ends[1])}</span></div>`;
  else h += L.rows.map(r => `<div class="lg-row"><i style="background:${r.colour}"></i>${esc(r.text)}</div>`).join('');
  if (L.note) h += `<div class="lg-note">${esc(L.note)}</div>`;
  box.innerHTML = h;
}

/* ---------------- what is under the pointer ---------------- */
function wmProvinceAt(x, y) {
  const sc = wmScale(), mx = Math.floor(WM.ox + x / sc), my = Math.floor(WM.oy + y / sc);
  if (mx < 0 || my < 0 || mx >= MAP.w || my >= MAP.h) return null;
  mapDecoded();
  return {pid: mapProv[my * MAP.w + mx], mx, my};
}
function wmFacts(pid) {
  const date = WM.date, owner = mapOwners[date].own.get(pid);
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const name = mapProvinceName(pid, date) || ('Province ' + pid);
  if (mapSea.has(pid)) return {title: name, tag: '', html: '<span class="rk">Sea</span>'};
  if (owner === undefined) return {title: name, tag: '', html: '<span class="rk">Unclaimed land</span>'};
  const tag = MAP.tags[owner], region = populationRegionOf(pid);
  let html = `<span><span class="rk">Country</span> <b>${esc(nameOf(tag, date))}</b></span>`;
  if (region) html += `<span><span class="rk">State</span> <b>${esc(populationRegionName(region))}</b></span>`;
  if (WM.layer && !mapLayerIsProvince(WM.layer)) {
    const L = mapLayerInfo(date, WM.layer), v = L && L.value ? L.value.get(tag) : null;
    if (v !== null && v !== undefined) html += `<span><span class="rk">${esc(L.def.label)}</span> <b>${esc(mapLayerFormat(L, v))}</b></span>`;
    html += mapProvinceFigure(date, pid, 'p:pop');
  } else html += mapProvinceFigure(date, pid, WM.layer || 'p:pop');
  return {title: name, tag, html};
}
function wmTip(x, y) {
  const tip = document.getElementById('wmtip'), box = document.getElementById('wmbox');
  if (!tip || !box) return;
  const at = wmProvinceAt(x, y);
  if (!at) { tip.hidden = true; return; }
  const f = wmFacts(at.pid);
  tip.innerHTML = `<span class="tip-name">${f.title.replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'}[c]))}</span>${f.html}`;
  tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.left = Math.max(4, Math.min(box.clientWidth - w - 4, x + 16)) + 'px';
  tip.style.top = Math.max(4, Math.min(box.clientHeight - h - 4, y + 16)) + 'px';
}
function wmReadout() {
  const out = document.getElementById('wmreadout'); if (!out) return;
  const sel = WM.pinned;
  if (!sel) { out.textContent = 'Click the map for the province, its state and country. Scroll to zoom, drag to move.'; return; }
  const f = wmFacts(sel.pid);
  out.replaceChildren();
  if (f.tag) {
    const src = flagSrc(f.tag, WM.date);
    if (src) { const im = document.createElement('img'); im.src = src; im.alt = ''; im.className = 'wm-flag'; out.append(im); }
  }
  const box = document.createElement('div'); box.className = 'wm-facts';
  box.innerHTML = `<div class="wm-title">${f.title.replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'}[c]))}</div>${f.html}`;
  out.append(box);
  if (f.tag) {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = 'Open this country';
    b.title = 'Its page on the Population tab, at this save';
    b.onclick = () => { selectTab('tab-pops'); const ps = document.getElementById('popsave'); if (ps && ps.value !== WM.date) { ps.value = WM.date; ps.dispatchEvent(new Event('change')); } openPopulationCountry(f.tag); };
    out.append(b);
  }
}

/* ---------------- export ---------------- */
/* The view on screen at the largest size the browser will draw: lettering and lines as on screen, only sharper. */
async function wmExportDraw(k) {
  const frame = wmFrame();
  const cv = wmPaint(frame, WM.cssW, WM.cssH, k);
  const g = cv.getContext('2d');
  wmWith(() => {
    // an information card on the map and the key under it, as the plate has them
    const L = wmLegendData(), pad = 12 * k;
    const d = WM.date.split('.').map(Number), when = `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
    const title = 'The world', sub = 'As of ' + when + (L ? '  ·  ' + L.name : '');
    g.save();
    g.font = atlFace('500 {}px ' + ATL_SERIF, 20 * k);
    const f2 = atlFace('400 {}px ' + ATL_SERIF, 12 * k);
    g.font = f2; const sw = g.measureText(sub).width;
    g.font = atlFace('500 {}px ' + ATL_SERIF, 20 * k); const tw = g.measureText(title).width;
    const cw = Math.max(tw, sw) + 2 * pad, ch = 58 * k;
    g.shadowColor = 'rgba(60,64,67,.35)'; g.shadowBlur = 8 * k; g.fillStyle = 'rgba(255,255,255,.96)';
    g.fillRect(14 * k, 14 * k, cw, ch); g.shadowColor = 'transparent';
    g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = '#202124';
    g.font = atlFace('500 {}px ' + ATL_SERIF, 20 * k); g.fillText(title, 14 * k + pad, 14 * k + 26 * k);
    g.fillStyle = '#5f6368'; g.font = f2; g.fillText(sub, 14 * k + pad, 14 * k + 46 * k);
    if (L) {
      const lw = 230 * k, rows = L.rows ? L.rows.length : 0, lh = (L.bar ? 64 : 26 + rows * 16) * k + (L.note ? 14 * k : 0);
      const lx = cv.width - 14 * k - lw, ly = cv.height - 14 * k - lh - 22 * k;
      g.shadowColor = 'rgba(60,64,67,.35)'; g.shadowBlur = 8 * k; g.fillStyle = 'rgba(255,255,255,.96)'; g.fillRect(lx, ly, lw, lh); g.shadowColor = 'transparent';
      g.fillStyle = '#202124'; g.font = atlFace('500 {}px ' + ATL_SERIF, 12 * k); g.fillText(L.name, lx + 10 * k, ly + 18 * k);
      g.font = atlFace('400 {}px ' + ATL_SERIF, 11 * k);
      if (L.bar) {
        const gr = g.createLinearGradient(lx + 10 * k, 0, lx + lw - 10 * k, 0);
        for (const [p, c] of L.bar) gr.addColorStop(p, c);
        g.fillStyle = gr; g.fillRect(lx + 10 * k, ly + 28 * k, lw - 20 * k, 11 * k);
        g.fillStyle = '#5f6368'; g.textAlign = 'left'; g.fillText(L.ends[0], lx + 10 * k, ly + 54 * k);
        g.textAlign = 'right'; g.fillText(L.ends[1], lx + lw - 10 * k, ly + 54 * k); g.textAlign = 'left';
      } else L.rows.forEach((r, i) => {
        g.fillStyle = r.colour; g.fillRect(lx + 10 * k, ly + 28 * k + i * 16 * k - 7 * k, 11 * k, 10 * k);
        g.fillStyle = '#3c4043'; g.fillText(r.text, lx + 26 * k, ly + 28 * k + i * 16 * k + 2 * k);
      });
      if (L.note) { g.fillStyle = '#80868b'; g.font = atlFace('400 {}px ' + ATL_SERIF, 10 * k); g.fillText(L.note, lx + 10 * k, ly + lh - 7 * k); }
    }
    g.fillStyle = 'rgba(255,255,255,.85)'; const at = 'Victoria II campaign returns  ·  boundaries and names as they stand in the save';
    g.font = atlFace('400 {}px ' + ATL_SERIF, 10 * k); const aw = g.measureText(at).width;
    g.fillRect(cv.width - aw - 18 * k, cv.height - 18 * k, aw + 18 * k, 18 * k);
    g.fillStyle = '#5f6368'; g.textAlign = 'right'; g.fillText(at, cv.width - 8 * k, cv.height - 5 * k);
    g.restore();
  });
  return cv;
}
async function wmExport(btn) {
  const label = btn.textContent;
  btn.disabled = true; btn.textContent = 'Drawing…';
  try {
    await new Promise(r => setTimeout(r, 40));
    const top = Math.max(2, Math.floor(Math.min(ATL_KMAX, Math.sqrt(ATL_MAXPX / (WM.cssW * WM.cssH)), ATL_MAXSIDE / Math.max(WM.cssW, WM.cssH)) * .98 * 10) / 10);
    const ladder = [top, top * .75, 6, 4, 3, 2].filter((k, i, a) => k <= top + 1e-9 && a.findIndex(j => Math.abs(j - k) < k * .08) === i);
    let blob = null, last = null;
    for (const k of ladder) {
      try {
        const cv = await wmExportDraw(k);
        blob = await new Promise(res => cv.toBlob(res, 'image/png'));
        if (blob && blob.size) break;
        blob = null; last = new Error('the browser could not save a ' + cv.width + ' x ' + cv.height + ' picture');
      } catch (e) { last = e; console.warn('world map at ' + k + ' failed', e); }
      await new Promise(r => setTimeout(r, 80));
    }
    if (!blob) throw last || new Error('the map could not be drawn');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = ('World ' + WM.date + (WM.layer ? ' ' + WM.layer.replace(/^\w:/, '') : '')).replace(/[^\w.-]+/g, '-').replace(/-+/g, '-') + '-map.png';
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  } catch (e) { console.error(e); btn.title = 'The map could not be drawn: ' + e.message; }
  finally { btn.disabled = false; btn.textContent = label; }
}

/* ---------------- the tab ---------------- */
function wmSize() {
  const box = document.getElementById('wmbox'), cv = document.getElementById('wmcanvas');
  if (!box || !cv) return false;
  const w = Math.round(box.clientWidth) || 1000, h = Math.round(Math.max(440, Math.min(820, window.innerHeight - 250, w * .46)));
  const k = Math.min(2, window.devicePixelRatio || 1);
  if (w === WM.cssW && h === WM.cssH && k === WM.k) return false;
  const old = WM.cssW ? wmFrame() : null;
  WM.cssW = w; WM.cssH = h; WM.k = k;
  box.style.height = h + 'px';
  cv.width = Math.round(w * k); cv.height = Math.round(h * k);
  cv.style.width = w + 'px'; cv.style.height = h + 'px';
  if (old) { WM.ox = old.x0 + old.width / 2 - WM.cssW / wmScale() / 2; WM.oy = old.y0 + old.height / 2 - WM.cssH / wmScale() / 2; }
  wmClamp();
  return true;
}
function wmShow() {
  if (!WM.ready) return;
  wmSize();
  document.getElementById('wmdate').textContent = WM.date;
  if (wmNeeds()) { wmBlit(); wmSchedule(20); } else wmBlit();
  wmLegend(); wmReadout();
}
function wmInit() {
  const tab = document.getElementById('tab-webmap'), panel = document.getElementById('panel-webmap');
  if (!tab || !panel) return;
  if (!MAP) { tab.hidden = true; panel.querySelectorAll(':scope > section').forEach(s => { s.hidden = true; }); return; }
  mapDecoded();
  const save = document.getElementById('wmsave'), layer = document.getElementById('wmlayer');
  DATA.dates.forEach(d => save.add(new Option(d, d)));
  WM.date = DATA.lastDate; save.value = WM.date;
  // the same statistics the world map offers
  const src = document.getElementById('maplayer');
  if (src) for (const n of [...src.children]) layer.append(n.cloneNode(true));
  layer.value = '';
  WM.canvas = document.getElementById('wmcanvas');
  WM.ready = true;
  save.onchange = () => { WM.date = save.value; WM.pinned = null; wmReadout(); document.getElementById('wmdate').textContent = WM.date; wmSchedule(10); };
  layer.onchange = () => { WM.layer = layer.value; wmSchedule(10); };
  for (const [id, key] of [['wmnames', 'names'], ['wmcities', 'cities'], ['wmrails', 'rails'], ['wmprovs', 'provs'], ['wmseas', 'seas'], ['wmvalues', 'values']]) {
    const b = document.getElementById(id);
    b.onclick = () => { WM.show[key] = !WM.show[key]; b.setAttribute('aria-pressed', WM.show[key]); wmSchedule(10); };
  }
  document.getElementById('wmexport').onclick = e => wmExport(e.currentTarget);
  const cv = WM.canvas, box = document.getElementById('wmbox');
  const at = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('wheel', e => {
    e.preventDefault();
    const [x, y] = at(e);
    wmZoomAt(Math.exp(-Math.max(-200, Math.min(200, e.deltaY)) * .0016), x, y);
  }, {passive: false});
  cv.addEventListener('pointerdown', e => {
    if (e.button !== 0) return;
    cv.setPointerCapture(e.pointerId);
    WM.drag = {x: e.clientX, y: e.clientY, ox: WM.ox, oy: WM.oy, moved: false};
    document.getElementById('wmtip').hidden = true;
  });
  cv.addEventListener('pointermove', e => {
    const d = WM.drag;
    if (d) {
      const dx = e.clientX - d.x, dy = e.clientY - d.y;
      if (!d.moved && Math.hypot(dx, dy) < 4) return;
      d.moved = true; cv.classList.add('dragging');
      const sc = wmScale();
      wmSetView(WM.zoom, d.ox - dx / sc, d.oy - dy / sc);
      return;
    }
    const [x, y] = at(e); wmTip(x, y);
  });
  const up = e => {
    const d = WM.drag; WM.drag = null; cv.classList.remove('dragging');
    if (!d) return;
    if (!d.moved) { const [x, y] = at(e), p = wmProvinceAt(x, y); WM.pinned = p; wmReadout(); }
    else if (wmNeeds()) wmSchedule(30);
  };
  cv.addEventListener('pointerup', up);
  cv.addEventListener('pointercancel', up);
  cv.addEventListener('pointerleave', () => { document.getElementById('wmtip').hidden = true; });
  cv.addEventListener('dblclick', e => { const [x, y] = at(e); wmZoomAt(2, x, y); });
  document.getElementById('wmzoomin').onclick = () => wmZoomAt(1.8, WM.cssW / 2, WM.cssH / 2);
  document.getElementById('wmzoomout').onclick = () => wmZoomAt(1 / 1.8, WM.cssW / 2, WM.cssH / 2);
  document.getElementById('wmzoomreset').onclick = () => wmSetView(1, 0, 0);
  window.addEventListener('resize', () => { if (!panel.hidden && wmSize()) { wmBlit(); wmSchedule(200); } });
  wmReadout();
}
