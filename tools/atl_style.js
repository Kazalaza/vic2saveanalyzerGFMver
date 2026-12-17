/* ======================================================================================================
   Atlas plate, part 5: two looks.
   The atlas (aged paper, serif lettering, shore lines, a frame) is the plate. The web look draws the same ground, names and symbols
   the way an online map does: flat water and land, sans-serif names with white halos, thin grey railways, purple dashed
   boundaries, an information card laid on the map. Which one is drawn is read once, at the start of an export.
   ====================================================================================================== */
let ATL_WEB = false;
/* how big the cities and the railways are drawn, against the size they had at first (1): both looks draw them lighter now */
let ATL_SYM = .72;
const ATL_WEBFONT = "Roboto,'Segoe UI','Helvetica Neue',Arial,'Liberation Sans',sans-serif";
const ATL_LOOKS = {
  atlas: {PAPER: ATL_PAPER, SEA: ATL_SEA, UNOWNED: ATL_UNOWNED, QUIET: ATL_QUIET, NODATA: ATL_NODATA, HILITE: ATL_HILITE, SERIF: ATL_SERIF, ITALIC: ATL_ITALIC, INK: ATL_INK, SYM: .72},
  web: {PAPER: [242, 239, 233], SEA: [170, 211, 223], UNOWNED: [231, 228, 220], QUIET: [238, 235, 229], NODATA: [228, 225, 217], HILITE: [255, 214, 102], SERIF: ATL_WEBFONT, ITALIC: ATL_WEBFONT, INK: '#3c4043', SYM: .72}
};
function atlUseLook(web) {
  const L = ATL_LOOKS[web ? 'web' : 'atlas'];
  ATL_WEB = !!web;
  ATL_PAPER = L.PAPER; ATL_SEA = L.SEA; ATL_UNOWNED = L.UNOWNED; ATL_QUIET = L.QUIET; ATL_NODATA = L.NODATA; ATL_HILITE = L.HILITE;
  ATL_SERIF = L.SERIF; ATL_ITALIC = L.ITALIC; ATL_INK = L.INK; ATL_SYM = L.SYM;
}
/* the pale of a symbol's centre and of the lettering's halo */
/* a muted line or small print: brown ink on the atlas, grey on the web look */
const atlTone = (c, a) => ATL_WEB ? 'rgba(95,99,104,' + a + ')' : c;
const atlCase = t => ATL_WEB ? t : t.toUpperCase();
const atlPale = () => ATL_WEB ? '#ffffff' : 'rgba(250,244,226,.95)';

/* How each kind of name is lettered: {font with {} for the size, letter spacing in em, fill, halo}. */
function atlTx(kind, sub) {
  if (!ATL_WEB) {
    switch (kind) {
      case 'state': return {tpl: '600 {}px ' + ATL_SERIF, tr: .16, fill: 'rgba(52,34,22,.82)', halo: 'rgba(244,236,214,.55)'};
      case 'figure': return {tpl: '500 {}px ' + ATL_SERIF, tr: .04, fill: 'rgba(34,22,12,.95)', halo: 'rgba(244,236,214,.7)'};
      case 'nation': return {tpl: '700 {}px ' + ATL_SERIF, tr: .34, fill: 'rgba(40,24,14,.82)', halo: 'rgba(244,236,214,.45)'};
      case 'neighbour': return {tpl: '600 {}px ' + ATL_SERIF, tr: .26, fill: sub ? 'rgba(58,38,24,.74)' : 'rgba(70,56,44,.6)', halo: 'rgba(244,236,214,.4)', haloK: .14};
      case 'sea': return {tpl: 'italic 500 {}px ' + ATL_ITALIC, tr: .2, fill: 'rgba(52,98,124,.82)', halo: 'rgba(206,226,232,.45)'};
    }
  }
  switch (kind) {
    case 'state': return {tpl: '500 {}px ' + ATL_SERIF, tr: .12, fill: 'rgba(95,99,104,.95)', halo: 'rgba(255,255,255,.9)'};
    case 'figure': return {tpl: '500 {}px ' + ATL_SERIF, tr: .02, fill: 'rgba(32,33,36,.95)', halo: 'rgba(255,255,255,.9)'};
    case 'nation': return {tpl: '700 {}px ' + ATL_SERIF, tr: .3, fill: 'rgba(60,64,67,.78)', halo: 'rgba(255,255,255,.7)'};
    case 'neighbour': return {tpl: '500 {}px ' + ATL_SERIF, tr: .22, fill: sub ? 'rgba(80,84,88,.9)' : 'rgba(112,117,122,.9)', halo: 'rgba(255,255,255,.85)'};
    case 'sea': return {tpl: 'italic 400 {}px ' + ATL_ITALIC, tr: .16, fill: 'rgba(66,122,156,.95)', halo: 'rgba(170,211,223,.9)'};
  }
}

/* A rounded rectangle path (arcTo, so that older browsers draw it too). */
function atlRR(g, x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2);
  g.beginPath(); g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r);
  g.closePath();
}
/* A white card with a soft shadow. */
function atlCard(g, x, y, w, h, k, r) {
  g.save();
  g.shadowColor = 'rgba(60,64,67,.32)'; g.shadowBlur = 7 * k; g.shadowOffsetY = 1.6 * k;
  g.fillStyle = '#fff'; atlRR(g, x, y, w, h, (r === undefined ? 8 : r) * k); g.fill();
  g.restore();
}

/* The title and the facts under it, as the header and the information card both say them. */
function atlHeadBits(S) {
  const d = S.date.split('.').map(Number), when = `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
  const er = econData(S.date).byTag.get(S.tag);
  const bits = [`As of ${when}`];
  if (er && er.pop) bits.push((er.pop * ECON_PEOPLE).toLocaleString('en-US') + ' inhabitants');
  if (populationRegion) bits.push(populationRegionName(populationRegion));
  if (S.P) bits.push('shaded by ' + S.P.def.label.toLowerCase().replace(/\bgdp\b/g, 'GDP'));
  return {title: nameOf(S.tag, S.date), bits};
}

/* What the web look lays on the map: an information card (top left), a compass button and zoom buttons (bottom right) and the
   attribution (the bottom edge). Sizes in CSS pixels; `g` only measures. The rectangles are what lettering keeps off. */
function atlWebCards(g, S, k, cssW, cssH, hasFlag, flip) {
  const hb = atlHeadBits(S), pad = 12, fw = hasFlag ? 54 : 0, ph = 14;
  const sub = hb.bits.join('   ·   ');
  const room = cssW * .62 - 2 * ph - (fw ? fw + 12 : 0);
  let ts = 22;
  g.save();
  g.font = atlFace('700 {}px ' + ATL_SERIF, 100); const t100 = g.measureText(hb.title).width / 100;
  while (t100 * ts > room && ts > 13) ts -= 1;
  g.font = atlFace('400 {}px ' + ATL_SERIF, 100); const s100 = g.measureText(sub).width / 100;
  let ss = 12.5;
  while (s100 * ss > room && ss > 9) ss -= .5;
  const att = 'Victoria II campaign returns  ·  boundaries and names as they stand in the save';
  g.font = atlFace('400 {}px ' + ATL_SERIF, 100); const a100 = g.measureText(att).width / 100;
  g.restore();
  const textW = Math.max(t100 * ts, s100 * ss);
  const iw = 2 * ph + (fw ? fw + 12 : 0) + textW;
  const info = {x: flip ? cssW - pad - iw : pad, y: pad, w: iw, h: 64};
  const attrW = a100 * 10 + 14, attr = {x: flip ? 0 : cssW - attrW, y: cssH - 17, w: attrW, h: 17};
  const bw = 40, bx = flip ? pad : cssW - pad - bw;
  const zoom = {x: bx, y: attr.y - 12 - 2 * bw, w: bw, h: 2 * bw};
  const compass = {x: bx, y: zoom.y - 12 - bw, w: bw, h: bw};
  return {info, attr, zoom, compass, title: hb.title, sub, ts, ss, fw, ph, att, rects: [info, attr, zoom, compass]};
}
/* ... and draws them. `flag` is the flag image or null. */
function atlWebDraw(g, c, k, flag) {
  const css = v => v * k;
  atlCard(g, css(c.info.x), css(c.info.y), css(c.info.w), css(c.info.h), k);
  let tx = c.info.x + c.ph;
  if (c.fw && flag) {
    const fh = c.fw * 2 / 3, fy = c.info.y + (c.info.h - fh) / 2;
    g.drawImage(flag, css(tx), css(fy), css(c.fw), css(fh));
    g.strokeStyle = 'rgba(0,0,0,.28)'; g.lineWidth = .8 * k; g.strokeRect(css(tx), css(fy), css(c.fw), css(fh));
    tx += c.fw + 12;
  }
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  g.font = atlFace('700 {}px ' + ATL_SERIF, c.ts * k); g.fillStyle = '#202124'; g.fillText(c.title, css(tx), css(c.info.y + 29));
  g.font = atlFace('400 {}px ' + ATL_SERIF, c.ss * k); g.fillStyle = '#5f6368'; g.fillText(c.sub, css(tx), css(c.info.y + 49));
  // compass button: a needle, red towards the north
  const cb = c.compass, ccx = css(cb.x + cb.w / 2), ccy = css(cb.y + cb.h / 2);
  g.save(); g.shadowColor = 'rgba(60,64,67,.32)'; g.shadowBlur = 7 * k; g.shadowOffsetY = 1.6 * k;
  g.fillStyle = '#fff'; g.beginPath(); g.arc(ccx, ccy, css(cb.w / 2), 0, Math.PI * 2); g.fill(); g.restore();
  g.fillStyle = '#d93025'; g.beginPath(); g.moveTo(ccx, ccy - 12 * k); g.lineTo(ccx + 5 * k, ccy); g.lineTo(ccx - 5 * k, ccy); g.closePath(); g.fill();
  g.fillStyle = '#9aa0a6'; g.beginPath(); g.moveTo(ccx, ccy + 12 * k); g.lineTo(ccx + 5 * k, ccy); g.lineTo(ccx - 5 * k, ccy); g.closePath(); g.fill();
  // zoom buttons
  const z = c.zoom;
  atlCard(g, css(z.x), css(z.y), css(z.w), css(z.h), k, 8);
  g.strokeStyle = '#e8eaed'; g.lineWidth = 1 * k; g.beginPath(); g.moveTo(css(z.x + 6), css(z.y + z.h / 2)); g.lineTo(css(z.x + z.w - 6), css(z.y + z.h / 2)); g.stroke();
  g.strokeStyle = '#5f6368'; g.lineWidth = 1.8 * k; g.lineCap = 'butt';
  const px = css(z.x + z.w / 2), py1 = css(z.y + z.h / 4), py2 = css(z.y + 3 * z.h / 4), a = 7 * k;
  g.beginPath(); g.moveTo(px - a, py1); g.lineTo(px + a, py1); g.moveTo(px, py1 - a); g.lineTo(px, py1 + a); g.moveTo(px - a, py2); g.lineTo(px + a, py2); g.stroke();
  // attribution, as the corner of a web map has it
  const at = c.attr;
  g.fillStyle = 'rgba(255,255,255,.78)'; g.fillRect(css(at.x), css(at.y), css(at.w), css(at.h));
  g.font = atlFace('400 {}px ' + ATL_SERIF, 10 * k); g.fillStyle = '#5f6368'; g.textBaseline = 'middle'; g.textAlign = 'right';
  g.fillText(c.att, css(at.x + at.w - 7), css(at.y + at.h / 2 + .5));
}

/* The page of the web look: the map as it is, and under it a white panel with the windows, the key and the vote. */
function atlWebPage(o) {
  const {mapCv, W, H, k, cssW, S, plan, stripRects, layerKey, sub, cityNames, rails, geo, lettered, cornerRects} = o;
  const pad = 16, keyH = atlKey(null, {layer: layerKey, k, items: []});
  const voteData = popShowVote && typeof elPlateData === 'function' ? elPlateData(S.tag, S.date) : null;
  const voteH = voteData ? elPanel(null, {k}) + 14 : 0;
  const stripH = stripRects.length ? plan.ih + 16 : 0;
  const footH = 12 + stripH + keyH + 8 + voteH + 10;
  const out = document.createElement('canvas');
  out.width = W; out.height = H + Math.round(footH * k);
  const g = out.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, out.width, out.height);
  g.drawImage(mapCv, 0, 0);
  g.fillStyle = 'rgba(60,64,67,.22)'; g.fillRect(0, H, W, Math.max(1, Math.round(k)));
  if (stripRects.length) {
    const n = stripRects.length, rowW = (n * plan.iw + (n - 1) * plan.between) * k;
    stripRects.forEach(r => { r.x = (W - rowW) / 2 + r.i * (plan.iw + plan.between) * k; r.y = H + 12 * k; atlDrawInset(g, r, S, k); });
  }
  const ky = H + (12 + stripH) * k, items = atlKeyItems(S, sub, cityNames, rails, geo);
  atlKey(g, {x: pad * k, y: ky, w: (cssW - 2 * pad) * k, k, items, layer: layerKey});
  if (voteData) {
    const vy = ky + (keyH + 8) * k;
    g.fillStyle = '#e8eaed'; g.fillRect(pad * k, vy, (cssW - 2 * pad) * k, Math.max(1, Math.round(k)));
    elPanel(g, {x: pad * k, y: vy + 6 * k, w: (cssW - 2 * pad) * k, k, data: voteData});
  }
  out.__atlas = {vote: !!voteData, rails: rails.length, cities: cityNames.length, labels: lettered.length, lettered, st: geo.st, strip: stripRects.length, corner: cornerRects.length, web: true};
  return out;
}
