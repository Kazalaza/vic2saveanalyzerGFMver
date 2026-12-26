// The Great Analyzer · Globe: loads the save from the analyzer, lays the game's map over the real
// Earth, builds the layers, and runs the chart-room around it.
import * as THREE from 'three';
import { Globe, LOW } from './globe.js';
import { GlobeControls } from './controls.js';
import { WARP, provinceAt, dirOf, latLonOf, frame as frameAt } from './earth/geo.js';
import { MODES, paint, paintInfo, hex, pretty, fmtInt, fmtMoney, fmtPct } from './modes.js';
import { Labels } from './labels.js';
import { Population } from './population.js';
import { Cities, setTownReach } from './cities.js';
import { Landmarks, setLandmarkReach } from './landmarks.js';
import { Railways, setRailReach } from './rails.js';
import { Roads } from './roads.js';
import { Convoys } from './trade.js';
import { ArmyLayer, setArmyReach } from './armies.js';
import { Forest, setWoodsReach } from './forest.js';
import { Downloads } from './downloads.js';
import { KeepOut } from './keepout.js';
import { RgoLayer, CROP, grainOf, setRgoReach } from './rgo.js';
import { MigrationLayer, KIND_COLOUR } from './migration.js';
import { Ambience } from './audio.js';

const $ = s => document.querySelector(s);
const state = { world: null, mode: 'political', hover: -1, selected: -1, selectedNation: null, nationIndex: new Map(),
  revision: -1, prov: new Map(), legend: null, overlay: 1 };
window.greatAnalyzer = state;   // for inspection in the browser console

function progress(text, frac) {
  $('#loading-text').textContent = text;
  if (frac != null) $('#loading-bar').style.width = Math.round(frac * 100) + '%';
}

async function json(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(await r.text() || r.statusText);
  return r.json();
}

async function bitmap(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error('missing ' + url);
  return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
}

function pixelsOf(bmp) {
  const c = new OffscreenCanvas(bmp.width, bmp.height);
  const g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(bmp, 0, 0);
  return g.getImageData(0, 0, bmp.width, bmp.height).data;
}

async function waitForSave() {
  for (;;) {
    try {
      const s = await json('api/state');
      if (s.error) progress(s.error);
      if (s.loaded) return s;
      progress('Load a save in the analyzer window, and the globe will follow.');
    } catch (e) {
      progress('Waiting for the analyzer…');
    }
    await new Promise(r => setTimeout(r, 1500));
  }
}

const globe = new Globe($('#stage'));
const controls = new GlobeControls(globe.camera, globe.renderer.domElement);
controls.pickLatLon = (x, y) => globe.pick(x, y);
controls.groundAt = (lat, lon) => globe.groundAt(lat, lon);
state.globe = globe;
state.controls = controls;
const ambience = new Ambience(globe, controls, state);
state.ambience = ambience;
// used by the automated render tests
state.view = (v) => {
  if (v.mode) { state.mode = v.mode; applyMode(); }
  if (v.layers) { Object.assign(layerOn, v.layers); syncLayerBoxes(); applyLayers(); }
  if (v.sun != null) document.querySelector('#sun').value = v.sun;
  if (v.overlay != null) state.overlay = v.overlay;
  controls.fly = null;
  if (v.convoy) {
    trade.frozen = true;
    const at = trade.find(v.convoy);
    if (at) { v.lat = at[0] + (v.dlat || 0); v.lon = at[1] + (v.dlon || 0); }
    else console.warn('no convoy', v.convoy);
  }
  if (v.army != null) {
    // the n-th army (or fleet, with v.fleet) of the save, for the render tests
    const list = armies.items.filter(it => !!it.fleet === !!v.fleet && (!v.tag || it.a.tag === v.tag));
    const it = list[Math.min(list.length - 1, v.army)];
    if (it) { const d = it.site ? it.site.dir : it.dir; const [la, lo] = latLonOf(d); v.lat = la + (v.dlat || 0); v.lon = lo + (v.dlon || 0); }
    else console.warn('no army', v.army);
  }
  if (v.landmark) {
    const lm = landmarks.list.find(l => l.name.startsWith(v.landmark));
    if (lm) { v.lat = lm.lat + (v.dlat || 0); v.lon = lm.lon + (v.dlon || 0); }
    else console.warn('no landmark', v.landmark);
  }
  if (!Number.isFinite(v.lat) || !Number.isFinite(v.lon)) { console.warn('view without a place', v.name); return; }
  controls.lat = v.lat; controls.lon = v.lon; controls.alt = v.alt;
  controls.heading = v.heading || 0; controls.extraTilt = v.tilt || 0;
  if (v.select) select(v.select);
};
/** whether everything in view has loaded (for the render tests) */
state.settled = () => globe.terrain && globe.terrain.idle() && (!cities || cities.idle()) && (!rgo || rgo.idle()) && (!landmarks || landmarks.idle()) && (!trade || trade.idle()) && (!forest || forest.idle())
  && (!migration || migration.idle());
let labels, population, cities, landmarks, rails, roads, trade, armies, forest, rgo, migration;

async function start() {
  const s = await waitForSave();
  state.revision = s.revision;
  progress('Reading the save…', 0.08);
  const world = await json('api/world');
  progress('Laying the map onto the Earth… (the first time takes a minute)', 0.25);
  const [provBmp, fillBmp, warpBuf] = await Promise.all([
    bitmap('api/map/provinces.png'), bitmap('api/map/fill.png'),
    fetch('api/earth/warp.bin').then(r => { if (!r.ok) throw new Error('no warp'); return r.arrayBuffer(); }),
  ]);
  progress('Raising the land…', 0.7);
  WARP.data = new Float32Array(warpBuf);
  WARP.ids = pixelsOf(provBmp);
  WARP.fill = pixelsOf(fillBmp);
  WARP.mapW = provBmp.width; WARP.mapH = provBmp.height;
  const dataW = 64, dataH = Math.ceil((world.map.maxProvince + 1) / dataW);
  state.dataW = dataW; state.dataH = dataH;
  globe.build({ provinces: provBmp, fill: fillBmp, warp: WARP.data, dataW, dataH, mapW: provBmp.width, mapH: provBmp.height });
  globe.terrain.setPorts(s.tilePorts);
  let savedDetail = 0;
  try { savedDetail = +localStorage.getItem('tga.detail'); } catch (e) { /* no storage */ }
  if (savedDetail > 0 && !LOW) globe.terrain.setQuality(savedDetail);
  else if (strongMachine()) globe.terrain.setQuality(0.75);
  // a strong machine keeps more of the ground at hand, ready to be shown again
  // (each held tile takes about a megabyte of the graphics card's memory and a third of one of the
  // page's: 1,800 of them are as much as a strong machine keeps without its memory becoming the brake)
  if (strongMachine()) globe.terrain.cap = 1800;
  labels = new Labels(globe, $('#labels'));
  population = new Population(globe);
  landmarks = new Landmarks(globe, $('#labels'));
  cities = new Cities(globe);
  rails = new Railways(globe);
  roads = new Roads(globe);
  cities.setRoads(roads);
  cities.onMoved = (id, lat, lon) => labels.movePlace(id, lat, lon);
  trade = new Convoys(globe);
  armies = new ArmyLayer(globe, $('#labels'));
  forest = new Forest(globe);
  rgo = new RgoLayer(globe);
  migration = new MigrationLayer(globe);
  migration.onLoad = d => {
    state.world.migration = d;
    if (state.mode === 'migration') applyMode();
    if (state.selected > 0) select(state.selected, false);
  };
  state.migration = migration;
  // (for inspection in the browser's console and by the render tests)
  state.layers = { labels, population, landmarks, cities, rails, roads, trade, armies, forest, rgo, migration };
  // what stands on the ground, for everything else to keep clear of
  const keepOut = globe.keepOut = new KeepOut();
  keepOut.register((c, r) => cities.townsNear(c, r), 'town');
  keepOut.register((c, r) => landmarks.spots.filter(s => s.dir.angleTo(c) < r + s.r), 'landmark');
  keepOut.register((c, r) => armies.keepOutNear(c, r), 'camp');
  keepOut.registerLines((c, r) => rails.linesNear(c, r), 'rail');
  keepOut.register((c, r) => rails.keepOutNear(c, r), 'station');
  keepOut.register((c, r) => rgo.keepOutNear(c, r), 'rgo');
  forest.keepOut = keepOut;
  rgo.keepOut = keepOut;
  cities.onBuilt = (dir, r) => forest.invalidate(dir, r);
  armies.setKeepOut(keepOut);
  progress('Raising the cities…', 0.9);
  setWorld(world);
  buildControls();
  controls.flyTo(...homeView(world), 0.01);
  globe.onFrame.push(dt => frame(dt));
  globe.start();
  progress('', 1);
  setTimeout(() => $('#loading').classList.add('done'), 250);
  setInterval(poll, 2500);
  loadRoutes();
}

/**
 * Railways and trade routes, and the roads, are routed over the terrain on the analyzer's side; they
 * arrive when ready (the first time for a save in the age of railways, some minutes, while the analyzer
 * fetches the elevation of every place they run through; then from its cache at once). The globe asks
 * until they come, however long, and says that they are being laid.
 */
let routesGen = 0;
async function loadRoutes() {
  const gen = ++routesGen;
  const note = $('#routes-note');
  const show = text => { if (note) { note.textContent = text; note.classList.toggle('hidden', !text); } };
  let railsDone = false, roadsDone = false, tries = 0;
  const started = performance.now();
  while (!railsDone || !roadsDone) {
    if (gen !== routesGen) return;
    const rev = state.revision;
    try {
      if (!railsDone) {
        const r = await fetch('api/earth/routes.json?revision=' + rev);
        if (r.status === 200) {
          const routes = await r.json();
          rails.setData(routes.rails || [], state.world, routes.railNet);
          forest.invalidate(null, 0);
          cities.invalidate();
          trade.setData(routes.trade || [], state.world);
          state.routesReady = true;
          railsDone = true;
        }
      }
      if (!roadsDone) {
        const r = await fetch('api/earth/roads.bin?revision=' + rev);
        if (r.status === 200) {
          roads.setData(await r.arrayBuffer());
          roadsDone = true;
        }
      }
    } catch (e) { /* not yet */ }
    const secs = (performance.now() - started) / 1000;
    show(railsDone && roadsDone ? '' : secs > 8 ? (!railsDone ? 'Laying the railways' : 'Laying the roads') + ' over the terrain… (the first time for this save takes some minutes)' : '');
    if (railsDone && roadsDone) break;
    await new Promise(r => setTimeout(r, Math.min(10000, 2000 + tries++ * 500)));
  }
  show('');
}

function realOf(p) { return p.rc || p.rcen || null; }

/** a desktop with a discrete graphics card of the last few years and many cores: the ground at its finest by default */
/**
 * The drawing settings: how far everything is drawn (towns, woods, camps and fleets, fields, landmarks,
 * poles and bridges), how far towns are built house by house, the resolution, the shadows, and a frame
 * meter; kept between visits.
 */
function setupDrawing() {
  const saved = k => { try { return localStorage.getItem('tga.' + k); } catch (e) { return null; } };
  const save = (k, v) => { try { localStorage.setItem('tga.' + k, v); } catch (e) { /* no storage */ } };
  const reach = $('#lod-reach'), houses = $('#lod-houses'), res = $('#lod-res'), meter = $('#lod-meter');
  if (saved('reach')) reach.value = saved('reach');
  if (saved('houses')) houses.value = saved('houses');
  if (saved('res')) res.value = saved('res');
  meter.checked = saved('meter') === '1' || new URLSearchParams(location.search).has('meter');
  const apply = () => {
    const k = +reach.value, kh = +houses.value;
    setTownReach(k, kh); setWoodsReach(k); setArmyReach(k); setRgoReach(k); setLandmarkReach(k); setRailReach(k);
    $('#lod-reach-v').textContent = k.toFixed(2) + '×';
    $('#lod-houses-v').textContent = kh.toFixed(2) + '×';
    $('#lod-res-v').textContent = Math.round(+res.value * 100) + '%';
    if (cities) cities.nearAt = null;
  };
  reach.oninput = () => { save('reach', reach.value); apply(); };
  houses.oninput = () => { save('houses', houses.value); apply(); };
  res.onchange = () => { save('res', res.value); globe.setResolution(+res.value); apply(); };
  res.oninput = apply;
  const shadowButtons = document.querySelectorAll('#lod-shadows button');
  const setShadows = v => {
    globe.setShadows(+v);
    for (const b of shadowButtons) b.classList.toggle('on', b.dataset.s === String(v));
  };
  for (const b of shadowButtons) b.onclick = () => { save('shadows', b.dataset.s); setShadows(b.dataset.s); };
  setShadows(saved('shadows') || (LOW ? '2048' : '4096'));
  if (+res.value !== 1) globe.setResolution(+res.value);
  apply();
  const el = $('#meter');
  meter.onchange = () => { save('meter', meter.checked ? '1' : '0'); el.classList.toggle('hidden', !meter.checked); };
  el.classList.toggle('hidden', !meter.checked);
  setInterval(() => {
    const st = globe.stats;
    if (!meter.checked || !st || !st.n) return;
    const T = globe.terrain;
    el.textContent = (1000 / (st.gap / st.n)).toFixed(0) + ' fps · worst frame ' + st.worst.toFixed(0) + ' ms\n'
      + 'page work ' + (st.upd / st.n).toFixed(1) + ' ms · drawing ' + (st.draw / st.n).toFixed(1) + ' ms\n'
      + st.calls + ' draws · ' + (st.tris / 1e6).toFixed(2) + ' M triangles\n'
      + T.visible.length + ' ground tiles · ' + T.loading + ' loading · ' + T.queue.length + ' queued';
    st.n = 0; st.upd = 0; st.draw = 0; st.gap = 0; st.worst = 0;
  }, 500);
}

function strongMachine() {
  if (LOW) return false;
  let gpu = '';
  try {
    const gl = globe.renderer.getContext();
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    gpu = String(gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER) || '');
  } catch (e) { /* unknown */ }
  const discrete = /RTX|GTX 1[6-9]|Radeon RX|RX [5-9]\d{3}|Arc\(TM\) A|Arc A\d|Quadro|Radeon Pro/i.test(gpu);
  return discrete && (navigator.hardwareConcurrency || 4) >= 8;
}

function homeView(world) {
  const tag = world.meta.player;
  const cap = tag && world.nations[tag] ? state.prov.get(world.nations[tag].capital) : null;
  const ll = cap && realOf(cap);
  if (ll) return [Math.max(-50, Math.min(60, ll[0] - 6)), ll[1], 2.3];
  return [30, 15, 2.6];
}

// who is whose puppet, vassal or substate: written beside the page by the analyzer for this save
let overlords = {};
try { overlords = await (await fetch('overlords.json', { cache: 'no-store' })).json(); } catch (e) { /* none */ }
let shownPuppets = false;

/** gives each subject a lighter shade of its overlord's colour, or its own colour back */
function tintPuppets(nations, on) {
  for (const [tag, n] of Object.entries(nations)) {
    if (n.ownColour === undefined) n.ownColour = n.colour;
    n.colour = n.ownColour;
    let top = tag;
    for (let i = 0; on && i < 4 && overlords[top] && nations[overlords[top]]; i++) top = overlords[top];
    if (top === tag) continue;
    const o = nations[top].ownColour === undefined ? nations[top].colour : nations[top].ownColour;
    const light = v => Math.round(v + (255 - v) * 0.35);
    n.colour = (light((o >> 16) & 255) << 16) | (light((o >> 8) & 255) << 8) | light(o & 255);
  }
}

/** paints the nations' colours and borders onto the globe afresh */
function repaint() {
  shownPuppets = !!layerOn.puppets;
  tintPuppets(state.world.nations, shownPuppets);
  const size = state.dataW * state.dataH * 4;
  state.colour = new Uint8Array(size);
  const info = new Uint8Array(size), ctrl = new Uint8Array(size);
  paintInfo(state.world, info, ctrl, state.nationIndex);
  globe.setData(state.colour, info, ctrl);
  applyMode();
}

function setWorld(world) {
  state.world = world;
  state.prov = new Map(world.provinces.map(p => [p.id, p]));
  state.nationIndex = new Map(Object.keys(world.nations).map((t, i) => [t, i + 1]));
  state.nationByIndex = Object.keys(world.nations);
  repaint();
  labels.ready = labels.setWorld(world);
  population.setWorld(world);
  landmarks.setWorld(world);
  cities.setExclusions(landmarks.spots);
  cities.setWorld(world);
  Promise.resolve(labels.ready).then(() => labels.addPlaces(cities.satellitePlaces()));
  armies.setWorld(world, state.prov);
  rgo.setWorld(world);
  migration.setWorld(world, state.prov, state.revision);
  if (migration.data) world.migration = migration.data;
  paintCrops(world);
  ledger(world);
  if (state.selected > 0) select(state.selected, false);
}

/** the crops of each province's farmland, for the ground's shader: class (R), and for grain its kind (G) */
function paintCrops(world) {
  const data = globe.rgoTex.image.data;
  data.fill(0);
  const grainKinds = { wheat: 1, rye: 2, maize: 3, rice: 4 };
  for (const p of world.provinces) {
    if (p.sea || !p.rgo || !CROP[p.rgo]) continue;
    const i = p.id * 4;
    data[i] = CROP[p.rgo];
    const ll = p.rc || p.rcen;
    data[i + 1] = p.rgo === 'grain' && ll ? grainKinds[grainOf(ll[0], ll[1])] : 0;
    data[i + 2] = Math.min(255, Math.round(Math.sqrt((p.rgoWorkers || 0) / Math.max(1, p.km2 || 3000)) * 60));
    data[i + 3] = 255;
  }
  globe.rgoTex.needsUpdate = true;
}

function applyMode() {
  if (state.mode === 'migration' && migration && !migration.data) migration.load();
  const legend = paint(state.mode, state.world, state.colour, state.nationIndex);
  globe.setData(state.colour);
  globe.uniforms.uHatch.value = (state.mode === 'political' || state.mode === 'occupation') ? 1 : 0;
  showLegend(legend);
  for (const b of document.querySelectorAll('#modes button')) b.classList.toggle('on', b.dataset.mode === state.mode);
}

function showLegend(l) {
  const el = $('#legend');
  if (!l) { el.classList.add('hidden'); return; }
  let h = '<div class="title">' + l.title + '</div>';
  if (l.ramp) h += '<div class="ramp" style="background:linear-gradient(90deg,' + l.ramp.join(',') + ')"></div><div class="ends"><span>' + l.lo + '</span><span>' + l.hi + '</span></div>';
  if (l.keys) h += '<div class="keys">' + l.keys.map(([c, n]) => '<div><span class="sw" style="background:' + c + '"></span>' + n + '</div>').join('') + '</div>';
  if (l.text) h += '<div>' + l.text + '</div>';
  el.innerHTML = h;
  el.classList.remove('hidden');
}

function flag(tag, h = 18) { return tag ? '<img src="api/flag/' + tag + '.png" style="height:' + h + 'px" onerror="this.style.display=\'none\'">' : ''; }
function nationName(tag) { const n = state.world.nations[tag]; return n ? n.name : (tag || ''); }

function ledger(world) {
  const m = world.meta;
  $('#ledger').innerHTML = '<span>' + m.date + '</span><span class="sep">·</span>' + flag(m.player) + '<span>' + (m.playerName || '') + '</span>'
    + (m.mod ? '<span class="sep">·</span><span>mod: ' + m.mod + '</span>' : '')
    + '<span class="sep">·</span><span>' + fmtInt(world.provinces.filter(p => !p.sea).length) + ' provinces, '
    + Object.keys(world.nations).length + ' nations</span>';
}

// ------------------------------------------------------------------ controls panel

const LAYERS = [
  ['nationBorders', 'Nation borders', true], ['provinceBorders', 'Province borders', true], ['labels', 'Nation names', true],
  ['provinceNames', 'Place names (close up)', true], ['night', 'Night and day', true],
  ['even', 'Even light (no dark side)', true], ['puppets', "Puppets in overlord's colour", true],
  ['lights', 'City lights', true], ['cities', 'Towns and landmarks', true], ['woods', 'Woods in 3D', true], ['roads', 'Roads', true], ['railways', 'Railways and trains', true],
  ['trade', 'Trade convoys', true], ['armies', 'Armies and fleets', false],
  ['rgo', 'Raw goods in the country', true], ['migration', 'Migration of POPs (projected, next month)', false],
  ['hover', 'Highlight the province under the cursor', true],
];
const layerOn = {};

function buildControls() {
  const modes = $('#modes');
  modes.innerHTML = '';
  for (const m of MODES) {
    const b = document.createElement('button');
    b.textContent = m.label;
    b.dataset.mode = m.id;
    b.onclick = () => { state.mode = m.id; applyMode(); };
    modes.appendChild(b);
  }
  const layers = $('#layers');
  layers.innerHTML = '';
  for (const [id, label, on] of LAYERS) {
    layerOn[id] = on;
    const l = document.createElement('label');
    l.innerHTML = '<input type="checkbox"' + (on ? ' checked' : '') + '> ' + label;
    l.querySelector('input').onchange = e => { layerOn[id] = e.target.checked; applyLayers(); };
    layers.appendChild(l);
  }
  applyLayers();
  for (const b of document.querySelectorAll('#surface button')) {
    b.onclick = () => {
      state.overlay = +b.dataset.overlay;
      for (const x of document.querySelectorAll('#surface button')) x.classList.toggle('on', x === b);
    };
  }
  for (const b of document.querySelectorAll('#detail button')) {
    b.classList.toggle('on', Math.abs(+b.dataset.q - globe.terrain.quality) < 0.01);
    b.onclick = () => {
      globe.terrain.setQuality(+b.dataset.q);
      try { localStorage.setItem('tga.detail', b.dataset.q); } catch (e) { /* no storage */ }
      for (const x of document.querySelectorAll('#detail button')) x.classList.toggle('on', x === b);
    };
  }
  setupDrawing();
  state.downloads = new Downloads(viewBox, () => state.selectedNation);
  setupSound();
  $('#zoom-in').onclick = () => controls.zoomBy(0.5);
  $('#zoom-out').onclick = () => controls.zoomBy(2);
  $('#zoom-home').onclick = () => controls.flyTo(...homeView(state.world));
  $('#info-close').onclick = () => { $('#info').classList.add('hidden'); select(-1); };
  setupSearch();
}

/** the sounds of the place: on and off, the volume (remembered), and their credits */
function setupSound() {
  const on = $('#sound-on'), vol = $('#sound-vol');
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem('tga.sound') || 'null'); } catch (e) { /* no storage */ }
  if (saved) { on.checked = !!saved.on; vol.value = saved.vol; }
  ambience.setVolume(+vol.value / 100);
  const keep = () => { try { localStorage.setItem('tga.sound', JSON.stringify({ on: on.checked, vol: +vol.value })); } catch (e) { /* no storage */ } };
  on.onchange = () => { ambience.setOn(on.checked); keep(); };
  vol.oninput = () => { ambience.setVolume(+vol.value / 100); keep(); };
  // a browser lets sound start only after a click: if it was left on, it comes back with the first one
  if (on.checked) window.addEventListener('pointerdown', () => ambience.setOn(on.checked), { once: true });
  const credits = $('#sound-credits');
  if (credits) credits.onclick = async e => {
    // (the link sits in the checkbox's label: the click is not to switch the sound)
    e.preventDefault();
    e.stopPropagation();
    const text = await fetch('/sound/CREDITS.txt').then(r => r.text()).catch(() => 'The credits could not be read.');
    $('#info').classList.remove('hidden');
    $('#info-body').innerHTML = '<div class="head"><div><div class="name">Sounds of the place</div></div></div>'
      + '<pre class="credits">' + text.replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</pre>';
  };
}

/** the box of the Earth in view: [south, west, north, east] */
function viewBox() {
  const cd = globe.camera.position.clone().normalize();
  let s = 90, n = -90, w = 540, e = -540;
  for (const t of globe.terrain.visible) {
    if (t.centre.dot(cd) < 0.2) continue;
    s = Math.min(s, t.lat1); n = Math.max(n, t.lat0); w = Math.min(w, t.lon0); e = Math.max(e, t.lon1);
  }
  if (s > n) return [-85, -180, 85, 180];
  return [s, w, n, e];
}

function applyLayers() {
  const u = globe.uniforms;
  u.uNationBorders.value = layerOn.nationBorders ? 1 : 0;
  u.uProvBorders.value = layerOn.provinceBorders ? 0.55 : 0;
  u.uEven.value = layerOn.even ? 1 : 0;
  u.uNightOn.value = layerOn.night && !layerOn.even ? 1 : 0;
  if (state.world && shownPuppets !== !!layerOn.puppets) repaint();
  u.uRailOn.value = layerOn.railways ? 1 : 0;
  if (roads) roads.setVisible(layerOn.roads !== false);
  labels.showNations = layerOn.labels;
  labels.showProvinces = layerOn.provinceNames;
  population.showLights = layerOn.lights;
  cities.visible = layerOn.cities;
  landmarks.visible = layerOn.cities;
  forest.visible = layerOn.woods;
  rgo.setVisible(layerOn.rgo !== false);
  globe.uniforms.uCropsOn.value = layerOn.rgo === false ? 0 : 1;
  rails.setVisible(layerOn.railways);
  trade.setVisible(layerOn.trade);
  armies.setVisible(layerOn.armies);
  migration.setVisible(!!layerOn.migration);
  $('#mig-key').classList.toggle('hidden', !layerOn.migration);
}

// ------------------------------------------------------------------ the sun

function sunDirection() {
  const angle = +$('#sun').value;
  if ($('#sun-follow').checked) {
    // a good light for the view: the sun high over the viewer's left shoulder, wherever and whenever
    const up = controls.target.clone().normalize();
    const f = frameAt(controls.lat, controls.lon);
    const h = controls.heading + (angle - 40) * Math.PI / 180;
    const ahead = f.north.clone().multiplyScalar(Math.cos(h)).addScaledVector(f.east, Math.sin(h));
    const right = new THREE.Vector3().crossVectors(ahead, up).normalize();
    const el = 42 * Math.PI / 180, az = -50 * Math.PI / 180;
    const horiz = ahead.clone().multiplyScalar(Math.cos(az)).addScaledVector(right, Math.sin(az));
    return up.multiplyScalar(Math.sin(el)).addScaledVector(horiz, Math.cos(el)).normalize();
  }
  // the season from the save's date: the sun's declination; the slider is the time of day
  const [y, mo, d] = (state.world.meta.date || '1836.1.1').split('.').map(Number);
  const day = (mo - 1) * 30.4 + d;
  const decl = 23.44 * Math.sin(2 * Math.PI * (day - 80) / 365);
  return dirOf(decl, angle - 180);
}

// ------------------------------------------------------------------ frame

/**
 * Greenwich sidereal time (radians) that puts the stars where they stand behind the scene's sun:
 * the sun's right ascension on the save's date, less the longitude it shines straight down on.
 */
function siderealTime(sun) {
  const [, mo, d] = (state.world.meta.date || '1836.1.1').split('.').map(Number);
  const L = 2 * Math.PI * ((mo - 1) * 30.4 + d - 80) / 365.25;
  const eps = 23.44 * Math.PI / 180;
  const raSun = Math.atan2(Math.cos(eps) * Math.sin(L), Math.cos(L));
  return raSun - Math.atan2(sun.x, sun.z);
}

function frame(dt) {
  controls.update(dt);
  const u = globe.uniforms;
  globe.sunDir.copy(sunDirection());
  if (globe.atmosphere) globe.atmosphere.setSidereal(siderealTime(globe.sunDir));
  globe.focus = controls.target;
  u.uHover.value = layerOn.hover === false ? -1 : state.hover;
  u.uSelected.value = state.selected;
  u.uSelectedOwner.value = state.selectedNation ? (state.nationIndex.get(state.selectedNation) || -1) : -1;
  // the map's colours thin out as the camera nears the ground, letting the land show
  // the map's colours are strongest from afar, and give way to the land itself as the camera comes down
  u.uOverlay.value = THREE.MathUtils.clamp(0.06 + (controls.alt - 0.003) * 1.4, 0.06, 0.62) * state.overlay;
  // the sky's light comes from above the place we look at
  const up = controls.target.clone().normalize();
  globe.scene.environmentRotation.setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(up, new THREE.Vector3(0, 1, 0)));
  population.update(controls);
  cities.update(controls, dt);
  forest.update(controls);
  rgo.update(controls);
  rails.update(controls, dt);
  const placed = labels.update(controls);
  landmarks.update(controls, dt, placed);
  trade.update(controls, dt);
  armies.update(controls, dt);
  migration.update(controls, dt);
  ambience.update(dt);
}

// ------------------------------------------------------------------ picking

/** the province under a place on the real Earth (on land; at sea the game's sea province) */
function provinceAtLatLon(lat, lon) {
  const land = globe.isLand(lat, lon);
  return land ? provinceAt(lat, lon, true) : provinceAt(lat, lon, false);
}

function provinceAtScreen(x, y) {
  const ll = globe.pick(x, y);
  return ll ? provinceAtLatLon(ll[0], ll[1]) : 0;
}

const canvas = globe.renderer.domElement;
let downAt = null;
canvas.addEventListener('pointerdown', e => { downAt = [e.clientX, e.clientY]; });
canvas.addEventListener('pointermove', e => {
  const tip = $('#tooltip');
  if (controls.dragging && controls.dragging.moved > 3) { tip.classList.add('hidden'); return; }
  const ll = globe.pick(e.clientX, e.clientY);
  const id = ll ? provinceAtLatLon(ll[0], ll[1]) : 0;
  const p = state.prov.get(id);
  state.hover = p && !p.sea ? id : -1;
  const ground = ll ? dirOf(ll[0], ll[1]) : null;
  const lm = landmarks.pick(e.clientX, e.clientY);
  const army = armies.pick(e.clientX, e.clientY);
  const route = lm || army ? null : trade.pick(e.clientX, e.clientY);
  const train = lm || army || route ? null : rails.pick(e.clientX, e.clientY);
  // the building or the raw goods under the cursor: whichever the cursor is most squarely on
  let work = null;
  if (!lm && !army && !route && !train) {
    const a = cities.pickAt(e.clientX, e.clientY, ground), b = rgo.pickAt(e.clientX, e.clientY, ground);
    work = a && (!b || a.score <= b.score) ? a.item : b ? b.item : null;
  }
  const flow = lm || army || route || train || work ? null : migration.pick(e.clientX, e.clientY);
  if (flow) {
    tip.innerHTML = flowTip(flow);
  } else if (work) {
    tip.innerHTML = worksTip(work);
  } else if (route) {
    tip.innerHTML = '<div class="t">' + flag(route.from, 13) + nationName(route.from) + ' → ' + flag(route.to, 13) + nationName(route.to) + '</div>'
      + route.kind + ' · ' + fmtMoney(route.value) + ' a day' + (route.sphere > 0 ? ' · ' + fmtMoney(route.sphere) + ' through the sphere' : '')
      + '<br>' + (route.goods || []).slice(0, 4).map(([g, v]) => pretty(g) + ' ' + fmtMoney(v)).join(' · ');
  } else if (train) {
    tip.innerHTML = '<div class="t">' + train.title + '</div>' + train.text;
  } else if (lm) {
    tip.innerHTML = '<div class="t">' + lm.name + '</div>' + lm.place + ' · ' + lm.dateText + '<br><i>' + lm.note + '</i>';
  } else if (army) {
    tip.innerHTML = '<div class="t">' + flag(army.tag, 13) + army.name + '</div>' + nationName(army.tag) + '<br>'
      + (army.navy ? army.units + ' ships' : fmtInt(army.men) + ' men in ' + army.units + ' regiments')
      + (army.types ? '<br>' + Object.entries(army.types).sort((a, b) => b[1] - a[1]).map(([t, n]) => n + ' ' + pretty(t)).join(' · ') : '')
      + (army.leader ? '<br>Commander: ' + army.leader : '')
      + (army.lossPerMonth > 0 ? '<br>Attrition: ' + army.attrition.toFixed(1) + '% a month, ' + fmtInt(army.lossPerMonth) + ' men' : '');
  } else if (p && !p.sea && p.pop != null) {
    const occ = p.controller && p.controller !== p.owner;
    tip.innerHTML = '<div class="t">' + flag(p.owner, 13) + p.name + '</div>' + nationName(p.owner)
      + (occ ? ' · occupied by ' + nationName(p.controller) : '') + '<br>' + fmtInt(p.pop) + ' POP members · ' + pretty(p.culture) + ', ' + pretty(p.religion);
  } else if (p && p.sea) {
    tip.innerHTML = '<div class="t">' + (p.name || 'Sea') + '</div>';
  } else { tip.classList.add('hidden'); return; }
  tip.style.left = Math.min(window.innerWidth - 330, e.clientX + 16) + 'px';
  tip.style.top = (e.clientY + 14) + 'px';
  tip.classList.remove('hidden');
});
/** the tooltip of a flow of migrants: where from and to, how many, and the POPs among them */
function flowTip(f) {
  const a = state.prov.get(f.from), b = state.prov.get(f.to);
  const head = f.kind === 'internal' ? 'Moving within ' + nationName(a.owner)
    : f.kind === 'colonial' ? 'Settling the colonies of ' + nationName(a.owner)
    : 'Emigrating from ' + nationName(a.owner) + ' to ' + nationName(b.owner);
  return '<div class="t">' + flag(a.owner, 13) + a.name + ' → ' + (b.owner !== a.owner ? flag(b.owner, 13) : '') + b.name + '</div>'
    + head + '<br>' + fmtInt(f.n) + ' people in the coming month (projected)'
    + '<table class="pops">' + f.pops.map(([type, culture, religion, size, n]) => '<tr><td>' + pretty(type) + '</td><td>'
      + pretty(culture) + ', ' + pretty(religion) + '</td><td class="n">' + fmtInt(n) + ' of ' + fmtInt(size) + '</td></tr>').join('') + '</table>'
    + (f.popCount > f.pops.length ? '<i>and ' + (f.popCount - f.pops.length) + ' more POPs</i>' : '');
}

/** the province's migrants in the information panel */
function migrationHtml(p) {
  if (!migration.data) return '<h2>Migration</h2><div class="note"><a class="link" id="mig-show">Project the migration of the coming month</a></div>';
  const t = migration.totalsOf(p.id);
  const title = '<h2>Migration, coming month (projected)</h2>';
  if (!t) return title + '<div class="note">No one is expected to leave or to settle here.</div>';
  const [oi, oc, oe, ii, ic, ie] = t;
  const out = oi + oc + oe, inn = ii + ic + ie, net = inn - out;
  const parts = (a, b, c, la, lb, lc) => [[a, la], [b, lb], [c, lc]].filter(([v]) => v > 0).map(([v, l]) => fmtInt(v) + ' ' + l).join(', ');
  const flows = migration.data.flows.filter(f => f.from === p.id || f.to === p.id).sort((a, b) => b.n - a.n).slice(0, 6);
  return title + '<table>'
    + row('Leaving', out > 0 ? fmtInt(out) + ' (' + parts(oi, oc, oe, 'within the nation', 'to its colonies', 'abroad') + ')' : 'none')
    + row('Arriving', inn > 0 ? fmtInt(inn) + ' (' + parts(ii, ic, ie, 'from within the nation', 'from the motherland', 'from abroad') + ')' : 'none')
    + row('Net', (net >= 0 ? 'gains ' : 'loses ') + fmtInt(Math.abs(net)) + (p.pop ? ' (' + (Math.abs(net) / p.pop * 1000).toFixed(2) + ' per 1,000)' : ''))
    + '</table>'
    + (flows.length ? '<div class="flows">' + flows.map(f => {
      const other = state.prov.get(f.from === p.id ? f.to : f.from);
      return '<div><span class="sw" style="background:' + hex(KIND_COLOUR[f.kind]) + '"></span>' + (f.from === p.id ? 'to ' : 'from ')
        + (other ? (other.owner !== p.owner ? flag(other.owner, 12) : '') + other.name : '?') + ' · ' + fmtInt(f.n) + '</div>';
    }).join('') + '</div>' : '');
}

/** the tooltip of a factory, a fort or a naval base */
function worksTip(f) {
  if (f.kind === 'works') {
    const pct = Math.round(100 * f.workers / f.capacity);
    return '<div class="t">' + f.name + '</div>' + f.family + ' of level ' + f.level + ' · makes ' + pretty(f.good || 'goods')
      + '<br>' + fmtInt(f.workers) + ' workers (' + fmtInt(f.craftsmen) + ' craftsmen, ' + fmtInt(f.clerks) + ' clerks), ' + pct + '% of its ' + fmtInt(f.capacity) + ' places'
      + '<br>Income ' + fmtMoney(f.income) + ' a day' + (f.idle ? ' · <i>standing idle</i>' : '') + '<br><i>' + f.town + '</i>';
  }
  if (f.kind === 'fort') return '<div class="t">' + f.name + '</div>Fort of level ' + f.level + ' · ' + f.town;
  if (f.kind === 'naval') return '<div class="t">' + f.name + '</div>Naval base of level ' + f.level + ' · ' + f.ships + ' warships at their moorings · ' + f.town;
  if (f.kind === 'rgo') return f.html;
  return '';
}

canvas.addEventListener('pointerleave', () => { state.hover = -1; $('#tooltip').classList.add('hidden'); });
canvas.addEventListener('click', e => {
  if (downAt && Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 5) return;
  const lm = landmarks.pick(e.clientX, e.clientY);
  if (lm) { showLandmark(lm); return; }
  const id = provinceAtScreen(e.clientX, e.clientY);
  const p = state.prov.get(id);
  if (p && !p.sea && p.pop != null) select(id);
  else { select(-1); $('#info').classList.add('hidden'); }
});
canvas.addEventListener('dblclick', e => {
  const ll = globe.pick(e.clientX, e.clientY);
  if (ll) controls.flyTo(ll[0], ll[1], Math.max(0.00008, controls.alt * 0.35), 1.1);
});

// ------------------------------------------------------------------ the information panel

function openRecord(kind, id) { fetch('api/open?kind=' + encodeURIComponent(kind) + '&id=' + encodeURIComponent(id)); }
window.openRecord = openRecord;

function select(id, fly) {
  state.selected = id;
  const p = state.prov.get(id);
  state.selectedNation = p ? p.owner : null;
  if (!p) { if (migration) migration.selected = -1; return; }
  const info = $('#info');
  info.classList.remove('hidden');
  $('#info-body').innerHTML = provinceHtml(p) + migrationHtml(p) + (p.owner ? nationHtml(p.owner) : '');
  wireLinks();
  const show = $('#mig-show');
  if (show) show.onclick = () => { layerOn.migration = true; syncLayerBoxes(); applyLayers(); };
  migration.selected = migration.data && migration.data.flows.some(f => f.from === id || f.to === id) ? id : -1;
}

function syncLayerBoxes() {
  const boxes = document.querySelectorAll('#layers input');
  LAYERS.forEach(([id], i) => { if (boxes[i]) boxes[i].checked = !!layerOn[id]; });
}

function card(v, c) { return '<div class="card"><div class="v">' + v + '</div><div class="c">' + c + '</div></div>'; }
function bars(map, total, book, kind) {
  if (!map) return '';
  return '<div class="bars">' + Object.entries(map).map(([k, v]) => {
    const e = book && book[k];
    return '<div class="bar"><span class="sw" style="background:' + (e ? hex(e.colour) : '#998') + '"></span><span class="n" data-open="' + kind + '" data-id="' + k + '">'
      + pretty(k) + '</span><span class="track"><span class="fill" style="display:block;width:' + (100 * v / total).toFixed(1) + '%"></span></span><span class="p">'
      + (100 * v / total).toFixed(1) + '%</span></div>';
  }).join('') + '</div>';
}
function row(k, v) { return '<tr><td>' + k + '</td><td>' + v + '</td></tr>'; }

function provinceHtml(p) {
  const occ = p.controller && p.controller !== p.owner;
  const types = Object.entries(p.types || {}).sort((a, b) => b[1] - a[1]).slice(0, 6);
  return '<div class="head">' + flag(p.owner, 30) + '<div><div class="name">' + p.name + '</div></div></div>'
    + '<div class="sub">Province ' + p.id + ' of <a class="link" data-open="nation" data-id="' + p.owner + '">' + nationName(p.owner) + '</a>'
    + (occ ? ', occupied by <a class="link" data-open="nation" data-id="' + p.controller + '">' + nationName(p.controller) + '</a>' : '') + '</div>'
    + '<div class="cards">' + card(fmtInt(p.pop), 'POP size') + card(fmtMoney(p.gdp), 'GDP') + card(Math.round((p.literacy || 0) * 100) + '%', 'Literacy')
    + card((p.militancy || 0).toFixed(2), 'Militancy') + '</div>'
    + '<h2>Peoples</h2>' + bars(p.cultures, p.pop, state.world.peoples.cultures, 'culture') + bars(p.religions, p.pop, state.world.peoples.religions, 'religion')
    + '<h2>Occupations</h2><table>' + types.map(([k, v]) => row(pretty(k), fmtInt(v))).join('') + '</table>'
    + '<h2>Land and works</h2><table>'
    + row('Terrain', pretty(p.terrain)) + row('Resource (RGO)', p.rgo ? '<a class="link" data-open="good" data-id="' + p.rgo + '">' + pretty(p.rgo) + '</a> · ' + fmtInt(p.rgoWorkers) + ' workers' : 'none')
    + row('Factories', p.factories && p.factories.length ? p.factories.map(pretty).join(', ') + ' · ' + fmtInt(p.factoryWorkers) + ' workers' : 'none')
    + row('Artisans', fmtInt(p.artisans)) + row('Life rating', p.lifeRating) + row('Railway · fort · naval base', p.railroad + ' · ' + p.fort + ' · ' + p.navalBase)
    + row('Consciousness', (p.consciousness || 0).toFixed(2)) + row('Cores', (p.cores || []).map(nationName).join(', '))
    + row('Battles fought here', p.battles) + row('Last change of control', p.lastControllerChange || '') + '</table>'
    + '<div class="actions"></div>';
}

function nationHtml(tag) {
  const n = state.world.nations[tag];
  if (!n) return '';
  const members = Object.entries(state.world.nations).filter(([, x]) => x.sphereLeader === tag).map(([t]) => t);
  const wars = state.world.wars.filter(w => w.attackers.includes(tag) || w.defenders.includes(tag));
  return '<h2 style="margin-top:16px">The nation</h2><div class="head">' + flag(tag, 38) + '<div><div class="name">' + n.name + '</div>'
    + '<div class="sub" style="margin:0">' + pretty(n.government) + (n.civilized ? '' : ' · uncivilised') + '</div></div></div>'
    + '<div class="cards">' + card('#' + n.gdpRank, 'GDP rank') + card(fmtMoney(n.gdp), 'GDP · ' + fmtPct(n.gdpShare) + ' of world')
    + card(fmtInt(n.pop), 'POP size') + card(fmtInt(n.provinces), 'Provinces')
    + card(fmtInt(n.men), 'Men under arms') + card(fmtInt(n.ships), 'Ships')
    + card(fmtMoney(n.exports), 'Exports a day') + card(fmtMoney(n.imports), 'Imports a day') + '</div><table>'
    + row('Primary culture', '<a class="link" data-open="culture" data-id="' + n.primaryCulture + '">' + pretty(n.primaryCulture) + '</a>')
    + row('Accepted', (n.acceptedCultures || []).map(pretty).join(', ') || 'none')
    + row('State religion', '<a class="link" data-open="religion" data-id="' + n.religion + '">' + pretty(n.religion) + '</a>')
    + row('Prestige · treasury', n.prestige.toFixed(1) + ' · ' + fmtMoney(n.treasury))
    + row('GDP per capita', n.gdpPerCapita.toFixed(2)) + row('Army quality', n.quality ? n.quality.toFixed(2) : 'n/a')
    + row('Attrition now', fmtInt(n.attrition) + ' men a month') + row('Tariff', Math.round(n.tariffs * 100) + '%')
    + (n.sphereLeader ? row('In the sphere of', '<a class="link" data-open="nation" data-id="' + n.sphereLeader + '">' + nationName(n.sphereLeader) + '</a>') : '')
    + (members.length ? row('Sphere', members.length + ' nations') : '') + '</table>'
    + (wars.length ? '<h2>At war</h2>' + wars.map(w => '<div><a class="link" data-open="war" data-id="' + w.name + '">' + w.name + '</a> · since ' + w.start + '</div>').join('') : '')
    + '<div class="actions">'
    + '<button class="brass" data-fly-nation="' + tag + '">Show its lands</button></div>';
}

function wireLinks() {
  for (const el of document.querySelectorAll('#info [data-open]'))
    el.onclick = () => openRecord(el.dataset.open, el.dataset.id);
  for (const el of document.querySelectorAll('#info [data-fly-nation]'))
    el.onclick = () => flyToNation(el.dataset.flyNation);
}

function flyToNation(tag) {
  const l = labels.nations.find(n => n.tag === tag && n.main);
  if (!l) return;
  const [lat, lon] = latLonOf(l.centre);
  controls.flyTo(lat, lon, THREE.MathUtils.clamp(l.extent * 3.2, 0.03, 2.4));
}

function showLandmark(lm) {
  $('#info').classList.remove('hidden');
  $('#info-body').innerHTML = '<div class="head"><div><div class="name">' + lm.name + '</div></div></div><div class="sub">' + lm.place + ' · ' + lm.dateText + '</div>'
    + '<p>' + lm.note + '</p>' + (lm.province ? '<div class="actions"><button class="brass" data-open="province" data-id="' + lm.province + '">Province record</button></div>' : '');
  wireLinks();
  controls.flyTo(lm.lat, lm.lon, 0.00025, 1.4);
}

// ------------------------------------------------------------------ search

function setupSearch() {
  const input = $('#search'), out = $('#search-results');
  let items = [], active = 0;
  const go = it => { out.classList.remove('open'); input.value = ''; it.go(); };
  input.oninput = () => {
    const q = input.value.trim().toLowerCase();
    if (q.length < 2) { out.classList.remove('open'); return; }
    const w = state.world;
    items = [];
    for (const [t, n] of Object.entries(w.nations))
      if (n.name.toLowerCase().includes(q) || t.toLowerCase() === q)
        items.push({ html: flag(t, 14) + n.name + '<span class="kind">nation</span>', score: n.pop, go: () => { flyToNation(t); select(n.capital); } });
    for (const p of w.provinces)
      if (!p.sea && p.name && p.name.toLowerCase().includes(q))
        items.push({ html: p.name + '<span class="kind">province, ' + nationName(p.owner) + '</span>', score: p.pop / 10, go: () => {
          const ll = realOf(p);
          if (ll) controls.flyTo(ll[0], ll[1], 0.004);
          select(p.id);
        } });
    for (const lm of landmarks.list)
      if (lm.name.toLowerCase().includes(q))
        items.push({ html: lm.name + '<span class="kind">landmark</span>', score: 1e9, go: () => showLandmark(lm) });
    for (const kind of ['cultures', 'religions'])
      for (const [k, e] of Object.entries(w.peoples[kind]))
        if (pretty(k).toLowerCase().includes(q))
          items.push({ html: '<span style="display:inline-block;width:10px;height:10px;background:' + hex(e.colour) + '"></span>' + pretty(k)
              + '<span class="kind">' + kind.slice(0, -1) + '</span>', score: e.size / 100, go: () => { state.mode = kind; applyMode(); openRecord(kind.slice(0, -1), k); } });
    items.sort((a, b) => b.score - a.score);
    items = items.slice(0, 14);
    active = 0;
    out.innerHTML = items.map((it, i) => '<div class="item' + (i === 0 ? ' active' : '') + '" data-i="' + i + '">' + it.html + '</div>').join('');
    out.classList.toggle('open', items.length > 0);
    for (const el of out.querySelectorAll('.item')) el.onclick = () => go(items[+el.dataset.i]);
  };
  input.onkeydown = e => {
    if (!items.length) return;
    if (e.key === 'ArrowDown') active = Math.min(items.length - 1, active + 1);
    else if (e.key === 'ArrowUp') active = Math.max(0, active - 1);
    else if (e.key === 'Enter') { go(items[active]); return; }
    else if (e.key === 'Escape') { out.classList.remove('open'); return; }
    else return;
    e.preventDefault();
    out.querySelectorAll('.item').forEach((el, i) => el.classList.toggle('active', i === active));
  };
  input.onblur = () => setTimeout(() => out.classList.remove('open'), 200);
}

// ------------------------------------------------------------------ following the analyzer

async function poll() {
  try {
    const s = await json('api/state');
    if (s.loaded && s.revision !== state.revision) {
      state.revision = s.revision;
      const world = await json('api/world');
      setWorld(world);
      loadRoutes();
    }
  } catch (e) { /* the analyzer may be busy loading */ }
}

start().catch(e => { progress('The globe could not start: ' + e.message); console.error(e); });
