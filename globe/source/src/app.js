import {
  CesiumWidget, Color, Cartesian3, Cartesian2, Math as CMath, SkyAtmosphere, ImageryLayer, UrlTemplateImageryProvider, JulianDate, Resource, Cartographic, Credit, EllipsoidPrimitive, Material
} from "@cesium/engine";
import widgetCss from "@cesium/engine/Source/Widget/CesiumWidget.css";
import {readDoc, ownerTables, colourOf} from './data.js';
import {build, ProvinceArt} from './political.js';
import {decodeLayers, modeColours, MODES, modeDef, RAMP_CSS} from './layers.js';
import {buildRailNet, builtInTowns, railsAt, drawRails, railCol, RAIL_LEVELS} from './rails.js';
import {CanvasProvider, oceanProvider, hillshadeProvider, TerrariumTerrain} from './providers.js';
import {buildLights, paintLights} from './lights.js';
import {starBox} from './sky.js';
import {makeClouds, makeLightsTexture} from './clouds.js';
import {Cartesian3 as C3, Ellipsoid, EllipsoidTerrainProvider} from "@cesium/engine";
import {loadCoast} from './coast.js';
import {Names, nationTerritories} from './names.js';
import {loadFonts, onFontsReady} from './fonts.js';
import {Hover} from './hover.js';
import {SatProvider} from './detail.js';
import {setDemSource} from './dem.js';
import {Cities, cityPlaces, cityList} from './cities.js';
import TOWNS from './towns.json';
import {makeNamer} from './info.js';
import hudCss from './hud.css';

{ const st = document.createElement('style'); st.textContent = widgetCss + '\n' + hudCss; document.head.appendChild(st); }
// Cesium reads three small JSON files with XHR, which a file:// page may not do; they are embedded and handed over here
const loadOrig = Resource._Implementations.loadWithXhr;
Resource._Implementations.loadWithXhr = function (url, responseType, method, data, headers, deferred) {
  const m = /Assets\/(approximateTerrainHeights\.json|IAU2006_XYS\/IAU2006_XYS_\d+\.json)/.exec(String(url));
  if (m && window.EMBED_ASSETS) {
    const txt = window.EMBED_ASSETS[m[1]];
    if (txt == null) deferred.reject(new Error('not embedded: ' + m[1])); else deferred.resolve(responseType === 'json' ? JSON.parse(txt) : txt);
    return;
  }
  return loadOrig.apply(this, arguments);
};

const $ = id => document.getElementById(id);
const SAT_URL = () => (window.TILE_HOSTS && window.TILE_HOSTS.sat) ||
  'https://tiles.maps.eox.at/wmts?layer=s2cloudless-2020_3857&style=default&tilematrixset=g&Service=WMTS&Request=GetTile&Version=1.0.0&Format=image/jpeg&TileMatrix={z}&TileCol={x}&TileRow={y}';

const A = window.atlas = {state: {}, C: {Cartographic, Cartesian2, Cartesian3}, dbg: {setDemSource}};

function boot() {
  const q = new URLSearchParams(location.search);
  const widget = new CesiumWidget($('stage'), {
    baseLayer: false, terrainProvider: q.get('terrain') === '0' ? new EllipsoidTerrainProvider() : new TerrariumTerrain(12), skyBox: starBox(), skyAtmosphere: new SkyAtmosphere(),
    contextOptions: {webgl: {alpha: false, antialias: false}}, msaaSamples: +(q.get('msaa') || 4), useBrowserRecommendedResolution: false,
    creditContainer: document.createElement('div'),
  });
  A.widget = widget;
  if (widget.scene.moon) widget.scene.moon.show = false;       // its texture is a separate file we do not ship; the sky has the stars and the sun
  const scene = widget.scene, globe = scene.globe, layers = widget.imageryLayers;
  globe.baseColor = Color.fromCssColorString('#04070c');
  globe.enableLighting = true; globe.showGroundAtmosphere = true; globe.dynamicAtmosphereLighting = true; globe.dynamicAtmosphereLightingFromSun = false;
  globe.atmosphereLightIntensity = 10; globe.maximumScreenSpaceError = +(q.get('sse') || 1.6); globe.tileCacheSize = 500; globe.depthTestAgainstTerrain = true;
  globe.lightingFadeOutDistance = 1.2e6; globe.lightingFadeInDistance = 3.5e6; globe.nightFadeOutDistance = 1.2e6; globe.nightFadeInDistance = 3.5e6;
  scene.backgroundColor = Color.BLACK; scene.verticalExaggeration = +(q.get('vex') || 1.8);
  scene.fog.enabled = true; scene.fog.density = 0.00012; scene.fog.minimumBrightness = 0.04;
  const ctl = scene.screenSpaceCameraController; ctl.minimumZoomDistance = 120; ctl.maximumZoomDistance = 4.5e7; ctl.enableCollisionDetection = true;
  ctl.inertiaZoom = 0.8; ctl.inertiaSpin = 0.85; ctl.inertiaTranslate = 0.85;
  widget.clock.shouldAnimate = false;
  A.fixedHour = q.get('hour') != null ? +q.get('hour') : null;
  setSky(A.fixedHour != null ? A.fixedHour : 7.0, 1);

  // satellite: the base
  A.detail = q.get('detail') !== '0';
  const sat = new ImageryLayer(new SatProvider({url: SAT_URL(), detail: A.detail, credit: 'Sentinel-2 cloudless by EOX'}), {});
  sat.brightness = 0.97; sat.saturation = 1.08; sat.contrast = 1.05; sat.gamma = 1.0;
  layers.add(sat);
  A.layers = {sat}; A.lit = true; A.show = {rails: true, provb: true}; A.alpha = {pol: 0.58, mode: 0.82}; A.mode = 'pol'; A.focus = 0; A.speed = 2;
  const ocean = new ImageryLayer(oceanProvider(A.detail), {}); layers.add(ocean); A.layers.ocean = ocean;
  const shade = new ImageryLayer(hillshadeProvider(), {alpha: 0.85}); layers.add(shade); A.layers.shade = shade;
  for (const n of Object.keys(A.layers)) applyMode(A.layers[n], n);
  const E = Ellipsoid.WGS84, H = 9000;
  A.clouds = {debug: +(q.get('cdebug') || 0), on: q.get('clouds') !== '0', cover: 0.5, opacity: 0.88, seed: new C3(0.31, 0.57, 0.83), t0: performance.now(), shell: new C3(E.radii.x + H, E.radii.y + H, E.radii.z + H)};
  A.clouds.lit = true;
  A.lights = makeLightsTexture(scene); A.clouds.lightsTexture = A.lights.texture; A.clouds.lightsOn = true;
  A.cloudStage = makeClouds(A.clouds); if (q.get('post') !== '0') scene.postProcessStages.add(A.cloudStage);
  widget.camera.setView({destination: Cartesian3.fromDegrees(14, 33, 16e6)});
  loadCoast();
  A.hover = new Hover(A, $('stage'));
  loadFonts();
  A.names = new Names(scene, $('stage'));
  A.cities = new Cities(scene, $('stage'));
  wire();
  return widget;
}

/* ---- the sun: time of year from the save's date, time of day so that the middle of the view is lit ---- */
let sunHour = null, sunDay = [7, 1];
function setSky(hourUtc, _unused) {
  const [m, d] = sunDay;
  const t = JulianDate.fromDate(new Date(Date.UTC(2000, m - 1, d, 0, 0, 0)));
  JulianDate.addSeconds(t, hourUtc * 3600, t);
  A.widget.clock.currentTime = t; sunHour = hourUtc;
}
/* The globe has a day and a night side at every distance: the same sun lights it from far out and from close in. */
const BASE_LAYERS = ['sat', 'fills', 'borders', 'ocean', 'shade'];
/* how much of each layer shows on the night side of the globe: the political map stays readable, like a dim moonlit chart, the lights on top */
const NIGHT = {sat: 0.2, fills: 0.55, provb: 0.7, borders: 0.85, rails: 0.4, ocean: 0.35, shade: 0.25};
function applyMode(layer, name) {
  if (!layer) return;
  layer.nightAlpha = NIGHT[name] || 0;
}
/* The relief shading is baked for one direction of the sun; once the sun (it follows the view, or the hour slider) has moved a few degrees,
   or the relief height changed, new shading is laid in behind the old and swapped in when the view has been still for a moment. */
let camKey = '', camT = 0;
function updateShade() {
  const sc = A.widget.scene, sd = sc.context.uniformState.sunDirectionWC;
  if (!sd || (!sd.x && !sd.y && !sd.z) || !A.layers.shade) return;
  const c = sc.camera.positionWC, d = sc.camera.directionWC, key = [c.x, c.y, c.z, d.x, d.y, d.z].map(Math.round).join('|'), now = performance.now();
  if (key !== camKey) { camKey = key; camT = now; return; }
  if (now - camT < 400 || pending.shade) return;
  const ve = sc.verticalExaggeration, S = A.shadeSun;
  const ang = S ? Math.acos(Math.max(-1, Math.min(1, sd.x * S.x + sd.y * S.y + sd.z * S.z))) : 9;
  if (ang < 0.07 && Math.abs(ve - A.shadeVe) < 0.05) return;
  A.shadeSun = {x: sd.x, y: sd.y, z: sd.z}; A.shadeVe = ve; A.shadeId = (A.shadeId || 0) + 1;
  swapLayer('shade', hillshadeProvider(A.shadeSun, ve, A.shadeId), {alpha: 0.85});
}
function followSun() {
  const cam = A.widget.camera, c = Cartographic.fromCartesian(cam.positionWC);
  const lon = CMath.toDegrees(c.longitude);
  if (A.fixedHour != null) return;
  const target = ((10.6 - lon / 15) % 24 + 24) % 24;
  if (sunHour === null || Math.abs(((target - sunHour + 36) % 24) - 12) > 0.04) setSky(target, 1);
}

/* ---- political layers ----
   Layers are never torn down and rebuilt in place: a new layer is added with alpha 0 (Cesium still loads its tiles), and when the globe has
   finished loading it, it is switched on and the old one removed in the same frame.  So changing the date or the map mode never leaves
   gaps or a half-painted map, and a quick series of changes just replaces the layer that was still loading. */
const P = A.perfData = {};
function perf(k, t0) { const e = P[k] || (P[k] = {n: 0, ms: 0}); e.n++; e.ms += performance.now() - t0; }
const ORDER = ['sat', 'fills', 'provb', 'borders', 'rails', 'ocean', 'shade'];
const pending = {};
function politicalIndex(name) {
  const L = A.widget.imageryLayers;
  let idx = 0;
  for (const n of ORDER) { if (n === name) break; if (A.layers[n]) idx = L.indexOf(A.layers[n]) + 1; }
  return idx;
}
const kill = layer => { try { A.widget.imageryLayers.remove(layer, true); } catch (e) {} };
function swapLayer(name, provider, opts = {}) {
  const L = A.widget.imageryLayers, old = A.layers[name], target = opts.alpha != null ? opts.alpha : 1;
  if (pending[name]) { kill(pending[name].layer); delete pending[name]; }
  const neu = new ImageryLayer(provider, {...opts, alpha: old ? 0 : target});
  neu._target = target; neu.show = A.show[name] !== false; applyMode(neu, name);
  L.add(neu, old ? L.indexOf(old) + 1 : politicalIndex(name));
  if (!old) { A.layers[name] = neu; return neu; }
  pending[name] = {layer: neu, old, t0: performance.now(), frames: 0};
  return neu;
}
function commit(name) {
  const p = pending[name]; if (!p) return;
  p.layer.alpha = p.layer._target; A.layers[name] = p.layer; delete pending[name];
  kill(p.old);
}
function pump() {
  const g = A.widget.scene.globe, t = performance.now();
  for (const name of Object.keys(pending)) {
    const p = pending[name]; p.frames++;
    if ((p.frames >= 3 && g.tilesLoaded) || t - p.t0 > 6000) commit(name);
  }
}
const settled = () => new Promise(res => { const tick = () => Object.keys(pending).length ? setTimeout(tick, 40) : res(); tick(); });
const tile = (art, fn, size = 512) => new CanvasProvider({size, draw: (c, z, x, y, s) => fn.call(art, c, z, x, y, s)});

function fillAlpha() { return A.mode === 'pol' ? A.alpha.pol : A.alpha.mode; }
function refreshFills() {
  const S = A.state;
  if (A.mode !== 'pol' && S.Ly) {
    const r = modeColours(S.Ly, A.mode, S.date, S.tables[S.date].own, S.geo.maxId, A.focus);
    S.art.setFill(r.fg, r.fcol); showLegend(r.legend, r.hasData);
  } else { S.art.setFill(S.art.owner, S.art.colour); showLegend(null); }
  swapLayer('fills', tile(S.art, S.art.fillTile), {alpha: fillAlpha()});
}
function refreshRails() {
  const S = A.state; if (!S.net || !S.Ly) return;
  const row = S.Ly.byDate[S.date], idx = S.Ly.idx, R = railsAt(S.net, pid => { const i = idx.get(pid); return i === undefined ? 0 : row.rail[i]; }, S.tables[S.date].own);
  swapLayer('rails', new CanvasProvider({size: 512, draw: (c, z, x, y, s) => { drawRails(c, z, x, y, s, R); }}), {});
}
function refreshLights() {
  const S = A.state;
  const year = +S.date.split('.')[0] + (+S.date.split('.')[1] - 1) / 12;
  paintLights(A.lights, buildLights(S.doc.map, S.Ly, S.date, S.doc.pops && S.doc.pops[S.date], S.geo, year));
}
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
function setLabel(i) {
  const date = A.state.doc.dates[i], [y, m, d] = date.split('.').map(Number);
  $('dateLabel').textContent = `${d} ${MONTHS[m - 1]} ${y}`; $('dateRange').value = i;
}
let wanted = -1, applyTimer = 0;
/** go to a date: the label moves at once, the map follows when the hand rests (a drag over the slider does not paint every date on the way) */
function showDate(i, now) {
  wanted = i; setLabel(i);
  clearTimeout(applyTimer);
  if (now) applyDate(i); else applyTimer = setTimeout(() => applyDate(wanted), 70);
}
function applyDate(i) {
  const S = A.state, map = S.doc.map, date = S.doc.dates[i], t0 = performance.now();
  S.date = date; S.dateIndex = i;
  const tb = S.tables[date];
  S.art.setOwners(tb.own, t => colourOf(map, map.tags[t], date), map.tags.length);
  refreshFills();
  swapLayer('borders', tile(S.art, S.art.borderTile), {});
  A.names.set(nationTerritories(S.doc, S.geo, tb.own, date));
  A.cities.set(cityList(S)); A.hover.refresh();
  if (A.show.rails) refreshRails();
  refreshLights();
  const [, mm, dd] = date.split('.').map(Number); sunDay = [mm, dd]; sunHour = null; followSun();
  perf('showDate', t0);
}
function setMode(key) {
  const S = A.state; if (!S.ready || !modeDef(key) || (key !== 'pol' && !S.Ly)) return;
  A.mode = key; A.focus = 0;
  document.querySelectorAll('#modes button').forEach(b => b.classList.toggle('on', b.dataset.mode === key));
  $('opacity').value = fillAlpha(); refreshFills(); A.hover.refresh();
}
function showLegend(lg, hasData) {
  const el = $('legend'); A.legend = lg && hasData ? lg : null;
  if (!lg) { el.classList.remove('on'); el.innerHTML = ''; return; }
  let h = `<h3>${lg.title}</h3><p>${lg.hint}</p>`;
  if (!hasData) h += '<p class="none">No data for this date.</p>';
  else if (lg.ramp) h += `<div class="ramp" style="background:${RAMP_CSS}"><b class="pin"></b></div><div class="ends"><span>${lg.ramp.lo}</span><span>${lg.ramp.log ? 'log scale' : ''}</span><span>${lg.ramp.hi}</span></div>`;
  else if (lg.rows) {
    h += '<ul>' + lg.rows.slice(0, 18).map(r => `<li data-w="${r.word}" class="${lg.focus && lg.focus === r.word ? 'on' : ''}"><i style="background:rgb(${r.rgb})"></i><span>${r.name.replace(/</g, '&lt;')}</span><em>${r.frac >= 0.01 ? Math.round(r.frac * 100) + '%' : '<1%'}</em></li>`).join('') + '</ul>';
    if (lg.rows.length > 18) h += `<p class="more">+ ${lg.rows.length - 18} smaller</p>`;
  }
  el.innerHTML = h; el.classList.add('on');
}

/** the legend shows where the hovered province sits: a tick on the ramp, or the highlighted row */
A.legendPin = info => {
  const el = $('legend'), pin = el.querySelector('.pin'), lg = A.legend;
  el.querySelectorAll('li.hov').forEach(li => li.classList.remove('hov'));
  if (pin) pin.style.display = 'none';
  if (!info || !info.vals || !lg) return;
  if (lg.ramp && pin) { const v = info.vals[A.mode]; if (v !== undefined) { pin.style.left = (lg.ramp.at(v) * 100).toFixed(1) + '%'; pin.style.display = 'block'; } }
  else if (lg.rows && info.words) { const w = info.words[A.mode]; const li = el.querySelector('li[data-w="' + w + '"]'); if (li) li.classList.add('hov'); }
};

async function openFile(file) {
  const S = A.state;
  const say = t => { $('loadmsg').textContent = t; };
  $('drop').classList.remove('gone'); $('drop').classList.add('busy');
  try {
    say('reading ' + file.name);
    const doc = await readDoc(file);
    for (const n of Object.keys(pending)) { kill(pending[n].layer); delete pending[n]; }
    for (const n of ['fills', 'provb', 'borders', 'rails']) if (A.layers[n]) { kill(A.layers[n]); delete A.layers[n]; }
    S.ready = false; S.doc = doc; S.name = file.name;
    S.geo = await build(doc.map, doc.fit, say);
    say('reading the layers');
    S.builtInTowns = builtInTowns(S.geo, doc.map, TOWNS);
    S.tables = ownerTables(doc.map); S.art = new ProvinceArt(S.geo); S.art.setEver(S.tables);
    S.Ly = decodeLayers(doc); S.net = S.Ly ? buildRailNet(S.geo, doc.map) : null;
    S.namer = makeNamer(doc); S.places = cityPlaces(S); A.hover.reset();
    document.querySelectorAll('#modes button').forEach(b => { b.disabled = b.dataset.mode !== 'pol' && !S.Ly; });
    $('dateRange').max = doc.dates.length - 1;
    A.mode = 'pol'; A.focus = 0; document.querySelectorAll('#modes button').forEach(b => b.classList.toggle('on', b.dataset.mode === 'pol'));
    swapLayer('provb', tile(S.art, S.art.provTile), {});
    $('drop').classList.add('gone'); $('hud').classList.add('on');
    const q = new URLSearchParams(location.search), start = q.get('date') != null ? +q.get('date') : doc.dates.length - 1;
    S.ready = true; showDate(start, true);
    if (q.get('mode')) setMode(q.get('mode'));
  } catch (e) {
    say('Could not open this file: ' + (e && e.message || e)); $('drop').classList.remove('busy'); console.error(e);
  }
}
A.openFile = openFile; A.showDate = showDate; A.setMode = setMode; A.settled = settled;
A.view = (lon, lat, h, pitch = -90, heading = 0) => A.widget.camera.setView({destination: Cartesian3.fromDegrees(lon, lat, h), orientation: {heading: CMath.toRadians(heading), pitch: CMath.toRadians(pitch), roll: 0}});

const SPEEDS = [2600, 1500, 850, 450, 220];
function wire() {
  const drop = $('drop');
  const stop = e => { e.preventDefault(); e.stopPropagation(); };
  ['dragenter', 'dragover'].forEach(ev => window.addEventListener(ev, e => { stop(e); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => window.addEventListener(ev, e => { stop(e); drop.classList.remove('over'); }));
  window.addEventListener('drop', e => { const f = e.dataTransfer && e.dataTransfer.files[0]; if (f) openFile(f); });
  $('pick').addEventListener('change', e => { const f = e.target.files[0]; if (f) openFile(f); });
  $('pick2').addEventListener('change', e => { const f = e.target.files[0]; if (f) { $('panel').classList.remove('open'); openFile(f); } });
  $('dateRange').addEventListener('input', e => showDate(+e.target.value));
  // playing: the next date comes when the map has finished loading this one and the pause for the chosen speed has passed
  let playing = false;
  const pips = () => document.querySelectorAll('#pips i').forEach((p, k) => p.classList.toggle('on', k < A.speed));
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  async function playLoop() {
    while (playing) {
      const n = A.state.doc.dates.length; let i = A.state.dateIndex + 1; if (i >= n) i = 0;
      showDate(i, true); await settled(); await sleep(SPEEDS[A.speed - 1]);
    }
  }
  $('play').addEventListener('click', () => {
    playing = !playing; $('play').classList.toggle('on', playing); $('play').innerHTML = playing ? '&#10074;&#10074;' : '&#9654;';
    if (playing) playLoop();
  });
  $('slower').onclick = () => { A.speed = Math.max(1, A.speed - 1); pips(); };
  $('faster').onclick = () => { A.speed = Math.min(5, A.speed + 1); pips(); };
  pips();
  A.widget.scene.preRender.addEventListener(followSun);
  A.widget.scene.postRender.addEventListener(updateShade);
  A.widget.scene.postRender.addEventListener(pump);
  $('gear').addEventListener('click', () => $('panel').classList.toggle('open'));
  $('credits').addEventListener('click', () => $('credits').classList.toggle('open'));
  document.querySelectorAll('#modes button').forEach(b => { b.onclick = () => setMode(b.dataset.mode); });
  $('legend').addEventListener('click', e => { const li = e.target.closest('li[data-w]'); if (!li) return; const w = +li.dataset.w; A.focus = A.focus === w ? 0 : w; refreshFills(); });
  $('opacity').oninput = e => {
    const v = +e.target.value; A.alpha[A.mode === 'pol' ? 'pol' : 'mode'] = v;
    if (A.layers.fills) A.layers.fills.alpha = v; if (pending.fills) pending.fills.layer._target = v;
  };
  $('optDetail').onchange = e => {                       // the satellite and the sea are rebuilt, the new tiles swapped in when loaded
    A.detail = e.target.checked;
    swapLayer('sat', new SatProvider({url: SAT_URL(), detail: A.detail, credit: 'Sentinel-2 cloudless by EOX'}), {brightness: 0.97, saturation: 1.08, contrast: 1.05});
    swapLayer('ocean', oceanProvider(A.detail), {});
  };
  $('optNames').onchange = e => { A.names.on = e.target.checked; A.names.last = ''; };
  $('optClouds').onchange = e => { A.clouds.on = e.target.checked; };
  $('optShade').onchange = e => { A.show.shade = e.target.checked; A.layers.shade.show = e.target.checked; if (pending.shade) pending.shade.layer.show = e.target.checked; };
  $('optLights').onchange = e => { A.clouds.lightsOn = e.target.checked; };
  $('optCities').onchange = e => { A.cities.on = e.target.checked; A.cities.last = ''; };
  $('optHover').onchange = e => { A.hover.on = e.target.checked; if (!e.target.checked) A.hover.set(0); A.hover.last = ''; };
  $('optProv').onchange = e => { A.show.provb = e.target.checked; if (A.layers.provb) A.layers.provb.show = e.target.checked; };
  $('optRails').onchange = e => {
    A.show.rails = e.target.checked;
    if (A.layers.rails) A.layers.rails.show = e.target.checked;
    if (pending.rails) pending.rails.layer.show = e.target.checked;
    if (e.target.checked && !A.layers.rails && A.state.ready) refreshRails();
  };
  $('vex').oninput = e => { A.widget.scene.verticalExaggeration = +e.target.value; };
  $('optFollow').onchange = e => { $('hour').disabled = e.target.checked; if (e.target.checked) { A.fixedHour = null; sunHour = null; followSun(); } else { A.fixedHour = +$('hour').value; setSky(A.fixedHour, 1); } };
  $('hour').oninput = e => { A.fixedHour = +e.target.value; setSky(A.fixedHour, 1); };
}
window.addEventListener('load', boot);
