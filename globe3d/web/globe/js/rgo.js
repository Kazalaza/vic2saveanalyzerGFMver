// What each province's land yields (its RGO), seen in its country close to the ground: wheat, rye,
// maize or rice in the grain provinces (stooks in the stubble, a windmill in Europe); orchards, vines,
// tea and coffee in their rows; fields of cotton, tobacco, sugar cane, poppies or indigo; herds of
// cattle, of sheep (camels in the deserts, llamas in the Andes, yaks on the Tibetan plateau); elephants
// for ivory in Africa and India, whales off the islands and seals on the Arctic shores; the headframes,
// engine houses and spoil heaps of the mines (black for coal, rust for iron, yellow for sulphur), oil
// derricks, logging camps in the woods, fishing boats off the coast. Each cluster names its good, its
// workers and its income in a tooltip. The fields' crops also tint the farmland in the ground's shader.
import * as THREE from 'three';
import { dirOf, frame, latLonOf, provinceAt, M2R } from './earth/geo.js';
import { ModelBuilder, pbrBuildingMaterial, rng } from './buildings.js';
import { smallCraft } from './ships.js';

let SHOW_ALT = 0.005;              // below 32 km
let REACH_M = 14000;  
/** the reach of the raw goods, scaled by the draw distance setting */
export function setRgoReach(k) { SHOW_ALT = 0.005 * Math.max(1, k); REACH_M = 14000 * k; }             // clusters within 14 km of the view's centre
const pretty = s => String(s || '').replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());

// ---------------------------------------------------------------------------- the models (metres, x forward)

function sheep(M) {
  // a woolly body, the face and legs dark
  M.add('dome', 0, 0, 0.42, 1.15, 0.72, 0.62, '#e6e0d0').add('box', 0.62, 0, 0.72, 0.32, 0.24, 0.3, '#2e2a26');
  for (const [x, y] of [[0.32, 0.18], [0.32, -0.18], [-0.32, 0.18], [-0.32, -0.18]]) M.add('box', x, y, 0, 0.09, 0.09, 0.5, '#2e2a26');
}
function cow(M) {
  // a beef or dairy beast: deep body, head and horns, its four legs, the tail
  M.add('box', 0, 0, 0.72, 2.1, 0.78, 0.82, '#6a4a32').add('box', 0.3, 0, 1.45, 1.3, 0.7, 0.18, '#6a4a32');
  M.add('box', 1.22, 0, 1.18, 0.52, 0.38, 0.44, '#5a3e2a').add('box', 1.52, 0, 1.12, 0.18, 0.3, 0.22, '#d8c8b8');
  M.add('box', 1.12, 0, 1.52, 0.08, 0.8, 0.08, '#e8e0c8');
  for (const [x, y] of [[0.75, 0.27], [0.75, -0.27], [-0.75, 0.27], [-0.75, -0.27]]) M.add('box', x, y, 0, 0.16, 0.16, 0.76, '#3a2a1c');
  M.beam([-1.05, 0, 1.4], [-1.2, 0, 0.7], 0.06, '#3a2a1c');
}
function cowPale(M) {
  // the same, of a paler breed (the herd mixed)
  M.add('box', 0, 0, 0.72, 2.1, 0.78, 0.82, '#d8ccb4').add('box', 0.3, 0, 1.45, 1.3, 0.7, 0.18, '#d8ccb4');
  M.add('box', 1.22, 0, 1.18, 0.52, 0.38, 0.44, '#c8bca4').add('box', 1.52, 0, 1.12, 0.18, 0.3, 0.22, '#e8d8c8');
  M.add('box', 1.12, 0, 1.52, 0.08, 0.8, 0.08, '#e8e0c8');
  for (const [x, y] of [[0.75, 0.27], [0.75, -0.27], [-0.75, 0.27], [-0.75, -0.27]]) M.add('box', x, y, 0, 0.16, 0.16, 0.76, '#5a4a3c');
}
function corral(M) {
  // a paddock of post and rail, forty metres square, its gate open
  for (let k = 0; k < 4; k++) {
    const a = k * Math.PI / 2, cx = Math.cos(a) * 20, cy = Math.sin(a) * 20;
    for (let q = -4; q <= 4; q++) if (!(k === 0 && Math.abs(q) < 1)) M.add('box', cx - Math.sin(a) * q * 5, cy + Math.cos(a) * q * 5, 0, 0.18, 0.18, 1.4, '#6a5440');
    for (const z of [0.6, 1.15]) M.add('box', cx, cy, z, 0.08, 40, 0.1, '#7a6450', a);
  }
}
function barn(M) { M.add('box', 0, 0, 0, 20, 10, 6, '#8a5a40').gable(0, 0, 6, 20.6, 10.6, 4.4, '#5a4c40').add('box', 0, -5.1, 0, 4.5, 0.3, 4.5, '#4a3424'); }
function camel(M) {
  M.add('box', 0, 0, 1.25, 2.0, 0.75, 0.85, '#b08a5a').add('dome', -0.1, 0, 1.95, 0.9, 0.7, 0.5, '#b08a5a');
  M.beam([0.85, 0, 1.75], [1.35, 0, 2.45], 0.32, '#b08a5a'); M.add('box', 1.55, 0, 2.3, 0.62, 0.3, 0.3, '#b08a5a');
  for (const [x, y] of [[0.75, 0.22], [0.75, -0.22], [-0.75, 0.22], [-0.75, -0.22]]) M.add('box', x, y, 0, 0.18, 0.18, 1.3, '#9a7650');
}
function llama(M) { M.add('box', 0, 0, 0.8, 1.3, 0.5, 0.6, '#c8b898').add('box', 0.6, 0, 1.3, 0.22, 0.22, 0.9, '#c8b898'); for (const [x, y] of [[0.45, 0.17], [0.45, -0.17], [-0.45, 0.17], [-0.45, -0.17]]) M.add('box', x, y, 0, 0.1, 0.1, 0.85, '#8a7a60'); }
function yak(M) { M.add('box', 0, 0, 0.7, 2.0, 0.9, 1.0, '#2e2622').add('box', 1.15, 0, 1.05, 0.5, 0.5, 0.5, '#2a221e'); for (const [x, y] of [[0.7, 0.3], [0.7, -0.3], [-0.7, 0.3], [-0.7, -0.3]]) M.add('box', x, y, 0, 0.2, 0.2, 0.72, '#1e1a18'); }
function elephant(M) {
  M.add('box', 0, 0, 1.4, 3.6, 1.7, 1.9, '#7a7670').add('box', 2.0, 0, 2.2, 1.1, 1.3, 1.2, '#7a7670');
  M.beam([2.5, 0, 2.3], [2.9, 0, 0.6], 0.35, '#6e6a64');
  for (const [x, y] of [[1.2, 0.55], [1.2, -0.55], [-1.2, 0.55], [-1.2, -0.55]]) M.add('box', x, y, 0, 0.55, 0.55, 1.45, '#6e6a64');
  M.add('box', 1.9, 0.9, 2.0, 0.9, 0.15, 1.2, '#7e7a74').add('box', 1.9, -0.9, 2.0, 0.9, 0.15, 1.2, '#7e7a74');
}
function whale(M) {
  // its back breaking the water (the waterline at z = 0), its blow above
  M.add('dome', 0, 0, -1.2, 16, 4.2, 1.9, '#2a3034').add('box', -8.5, 0, -0.2, 3, 4.5, 0.4, '#2a3034');
  M.add('cone', 5, 0, 0.6, 1.4, 1.4, 3.5, '#e8eef0');
}
function seal(M) { M.add('dome', 0, 0, 0, 1.6, 0.7, 0.45, '#4a4440').add('dome', 0.75, 0, 0.2, 0.5, 0.45, 0.3, '#4a4440'); }
function stook(M) { M.add('cone', 0, 0, 0, 1.1, 1.1, 1.4, '#c8a858'); }
function haystack(M) { M.add('cyl', 0, 0, 0, 4.5, 4.5, 2.2, '#b89850').add('dome', 0, 0, 2.2, 4.6, 4.6, 1.8, '#b09048'); }
function windmill(M, year) {
  M.taper(0, 0, 0, 1.8, 1.3, 11, '#d8d0c0').add('cone', 0, 0, 11, 3, 3, 2.4, '#5a4a3e');
  for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2 + 0.4; M.beam([2.6, 0, 11], [2.6, Math.cos(a) * 8, 11 + Math.sin(a) * 8], 0.4, '#5a4a3a'); }
  void year;
}
function farmstead(M) { M.add('box', 0, 0, 0, 14, 8, 5, '#c8b898').gable(0, 0, 5, 14.4, 8.4, 3.5, '#8a4a38').add('box', 4, 12, 0, 18, 9, 6, '#7a5a40').gable(4, 12, 6, 18.4, 9.4, 4, '#5a4c40'); }
function tree(M) { M.add('cyl', 0, 0, 0, 0.4, 0.4, 1.6, '#4a3a2a').add('dome', 0, 0, 1.2, 3.6, 3.6, 2.4, '#4a6a34'); }
function palm(M) { M.add('cyl', 0, 0, 0, 0.45, 0.45, 8, '#6a5a40').add('cone', 0, 0, 7.4, 6, 6, 1.8, '#4a7034'); }
function bush(M) { M.add('dome', 0, 0, 0, 1.4, 1.4, 1.2, '#2e4a26'); }
function vine(M) { M.add('box', 0, 0, 0, 6, 0.7, 1.3, '#4a6a30').add('box', 3, 0, 0, 0.12, 0.12, 1.6, '#5a4a3a'); }
// a row of each crop, six metres of it (fields are laid as these rows end to end, side by side)
function cane(M) {
  // sugar cane: clumps of tall jointed stalks, their long leaves arching out at the top
  for (let k = 0; k < 6; k++) {
    const x = -2.5 + k, h = 3.2 + ((k * 7) % 5) * 0.12;
    M.taper(x, 0, 0, 0.32, 0.14, h, k % 2 ? '#8aa84e' : '#7c9c46', 6);
    for (const [dy, tilt] of [[0.45, 0.8], [-0.45, -0.8], [0.25, 0.45], [-0.3, -0.5]]) M.add('box', x + (dy > 0 ? 0.15 : -0.15), dy, h - 0.9, 0.12, 1.5, 0.05, '#5f8f38', 0, tilt);
    M.cone(x, 0, h - 0.2, 0.35, 0.9, '#6e9e42');
  }
}
function cotton(M) {
  // cotton: low bushes, their bolls burst white
  for (let k = 0; k < 8; k++) {
    const x = -2.6 + k * 0.75;
    M.dome(x, 0, 0, 0.42, 0.95, '#4f6e34');
    for (const [dx, dy, dz] of [[0.1, 0.2, 0.75], [-0.15, -0.15, 0.62], [0.2, -0.25, 0.5], [-0.2, 0.25, 0.55]]) M.add('box', x + dx, dy, dz, 0.2, 0.2, 0.18, '#f2eee4');
  }
}
function poppy(M) {
  // the poppy fields: grey-green stems in flower, red and white
  M.add('box', 0, 0, 0, 6, 0.5, 0.55, '#6a8a5a');
  for (let k = 0; k < 14; k++) M.add('box', -2.8 + k * 0.42, ((k * 5) % 3 - 1) * 0.15, 0.6 + (k % 3) * 0.08, 0.16, 0.16, 0.1, k % 4 === 0 ? '#ece6e0' : '#c83a3a');
}
function tobaccoRow(M) {
  // tobacco: a stem each, broad leaves spreading at every height, a pink flower head
  for (let k = 0; k < 6; k++) {
    const x = -2.5 + k;
    M.cyl(x, 0, 0, 0.05, 1.6, '#5a7a32');
    for (let j = 0; j < 4; j++) {
      const a = j * 1.6 + k, z = 0.35 + j * 0.3;
      M.add('box', x + Math.cos(a) * 0.32, Math.sin(a) * 0.32, z, 0.75 - j * 0.1, 0.36, 0.04, '#6a9236', a, 0.25, 0);
    }
    M.add('box', x, 0, 1.6, 0.16, 0.16, 0.14, '#d88aa0');
  }
}
function indigo(M) {
  // indigo: knee-high bushy shrubs, a bluish green
  for (let k = 0; k < 7; k++) M.dome(-2.6 + k * 0.86, 0, 0, 0.45, 1.0, k % 2 ? '#3e6248' : '#46684a');
}
function teaRow(M) {
  // tea: a clipped hedge, waist-high and flat-topped, the pickers' paths between
  M.add('dome', 0, 0, 0, 6.1, 1.25, 1.1, '#355e2a');
  M.add('box', 0, 0, 0.9, 6.0, 1.0, 0.2, '#4a7a34');
}
function coffeeRow(M) {
  // coffee: bushes taller than a man, their cherries red among the leaves
  for (let k = 0; k < 3; k++) {
    const x = -2 + k * 2;
    M.cyl(x, 0, 0, 0.08, 0.6, '#5a4632').dome(x, 0, 0.4, 0.9, 2.1, '#2e5226');
    for (const [dx, dy, dz] of [[0.6, 0.3, 1.2], [-0.5, 0.5, 1.6], [0.3, -0.6, 1.0], [-0.4, -0.4, 1.9]]) M.add('box', x + dx, dy, dz, 0.16, 0.16, 0.16, '#b02a24');
  }
}
function vineRow(M) {
  // vines on their stakes and wires, the leaves hanging in a low hedge
  for (const x of [-2.8, 0, 2.8]) M.cyl(x, 0, 0, 0.05, 1.6, '#5a4a3a');
  M.add('box', 0, 0, 1.5, 6, 0.03, 0.03, '#3a3a38');
  M.add('dome', 0, 0, 0.5, 5.8, 0.8, 1.1, '#4e7232');
}
function estate(M) {
  // the planter's house: two storeys under a hipped roof, a deep veranda on its columns all along the front
  M.add('box', 0, 0, 0, 18, 12, 7.2, '#ece4d0').hip(0, 0, 7.2, 19.5, 13.5, 4, '#7a4e3c');
  M.add('box', 0, -7.6, 3.4, 18.5, 3.4, 0.3, '#ece4d0').add('box', 0, -7.6, 3.7, 19, 3.8, 0.4, '#6a4436');
  for (let k = 0; k < 7; k++) M.cyl(-8.4 + k * 2.8, -9, 0, 0.18, 3.4, '#f2eee4');
  M.add('box', 5, 1, 11, 1.1, 1.1, 2.4, '#8a5a44');
  // the kitchen house and a store behind
  M.add('box', -12, 9, 0, 6, 5, 3.2, '#d8ccb0').gable(-12, 9, 3.2, 6.4, 5.4, 2, '#6a4436');
}
function sugarMill(M) {
  // the sugar works: the cattle mill under its round roof, the boiling house with its tall chimney,
  // the curing house where the sugar drained
  M.cyl(-14, 0, 0, 5.5, 3.2, '#b8a888').cone(-14, 0, 3.2, 6.4, 3.4, '#6a4a3a');
  M.add('box', 2, 0, 0, 24, 10, 6.5, '#c8b898').gable(2, 0, 6.5, 24.6, 10.6, 3.2, '#7a5444');
  M.cyl(15, 3, 0, 1.3, 19, '#8a5a44').cyl(15, 3, 19, 1.5, 1, '#3a2a24');
  M.add('box', 4, 13, 0, 16, 8, 5, '#d4c4a4').gable(4, 13, 5, 16.4, 8.4, 2.6, '#7a5444');
  for (let k = 0; k < 3; k++) M.cyl(-4 + k * 4, -7.5, 0, 0.7, 1.2, '#5a4632');           // the hogsheads in the yard
}
function quarters(M) {
  // the labourers' cabins, a row of them along a track
  for (let k = 0; k < 6; k++) M.add('box', -12.5 + k * 5, 0, 0, 4, 3.4, 2.4, k % 2 ? '#a89070' : '#9a8264').gable(-12.5 + k * 5, 0, 2.4, 4.3, 3.7, 1.6, '#6a5a44');
}
function cart(M) {
  // an ox cart loaded with the crop, its pair of oxen yoked before it
  M.add('box', 0, 0, 0.9, 3.2, 1.7, 0.4, '#6a4a30').add('box', 0, 0, 1.3, 3.0, 1.5, 0.9, '#8aa84e');
  for (const y of [0.95, -0.95]) M.add('cyl', -0.3, y, 0.75, 1.5, 1.5, 0.14, '#3a2a1e', 0, Math.PI / 2);
  for (const y of [0.45, -0.45]) { M.add('box', 3.2, y, 0.8, 1.9, 0.6, 0.7, '#8a7a68').add('box', 4.3, y, 1.1, 0.4, 0.35, 0.35, '#7a6a58'); for (const x of [2.6, 3.8]) M.add('box', x, y, 0, 0.14, 0.14, 0.8, '#4a3a2a'); }
}
function dryingBarn(M) { M.add('box', 0, 0, 0, 16, 8, 7, '#6a5038').gable(0, 0, 7, 16.4, 8.4, 3.5, '#4a4038'); }
function headframe(M, year) {
  const iron = year >= 1870;
  M.add('box', 0, 0, 0, 7, 7, iron ? 24 : 16, iron ? '#4a4e54' : '#5a4632').add('box', 0, 0, iron ? 24 : 16, 8, 1.2, 1.2, '#3a3a3a');
  M.add('box', 10, 0, 0, 12, 9, 9, '#8a5a44').gable(10, 0, 9, 12.4, 9.4, 3, '#4b5058');
  M.add('cyl', 16, 3, 0, 2.6, 2.6, 22, '#7a3e30');
}
function spoil(M) { M.add('cone', 0, 0, 0, 40, 40, 13, '#3a3634'); }
function derrick(M) { M.add('pyramid', 0, 0, 0, 6, 6, 22, '#5a4632').add('box', 6, 0, 0, 6, 5, 4, '#6a5a4a'); }
function tank(M) { M.add('cyl', 0, 0, 0, 12, 12, 8, '#8a8a84'); }
function logs(M) { for (let k = 0; k < 5; k++) M.add('box', 0, (k - 2) * 1.3, 0, 9, 1.2, 1.2 + (k % 2) * 1.1, '#7a5a3a'); }
function hut(M) { M.add('box', 0, 0, 0, 6, 4.5, 3, '#6a5038').gable(0, 0, 3, 6.4, 4.9, 1.8, '#4a4038'); }
function rack(M) { for (let k = 0; k < 3; k++) M.add('box', 0, k * 2, 0, 8, 0.15, 2.2, '#5a4a3a'); }
function vats(M) { for (let k = 0; k < 3; k++) M.add('cyl', k * 7, 0, 0, 6, 6, 1.2, '#2e3a5a'); }

const MODELS = { sheep, cow, cowPale, corral, barn, camel, llama, yak, elephant, whale, seal, stook, haystack, windmill, farmstead, tree, palm, bush, vine, vineRow, cane, cotton, poppy, tobaccoRow, indigo, teaRow, coffeeRow, estate, sugarMill, quarters, cart, dryingBarn, headframe, spoil, derrick, tank, logs, hut, rack, vats, boat: smallCraft };

// ---------------------------------------------------------------------------- what each good looks like

/** the crops' colours for the ground's shader: the class index of each good (0 none) and its colour */
export const CROP = { grain: 1, cotton: 2, tobacco: 3, sugar: 4, opium: 5, dye: 6, tea: 7, coffee: 8, fruit: 9, silk: 10, rubber: 11 };

/** the kind of grain of a place: rice in monsoon Asia, maize in the Americas and Africa, rye in the north and east of Europe, wheat elsewhere */
export function grainOf(lat, lon) {
  if (lon > 68 && lon < 150 && lat > -12 && lat < 38) return 'rice';
  if (lon < -30 || lat < 12 && lon > -20 && lon < 52) return 'maize';
  if (lat > 52.5 || lat > 49 && lon > 22 && lon < 60) return 'rye';
  return 'wheat';
}

/** the herd of a wool province: camels in the deserts, llamas in the Andes, yaks in Tibet, else sheep */
function woolBeast(p, lat, lon) {
  const t = String(p.terrain || '');
  if (lon < -60 && lat < 5 && /mountain|hills|highland/i.test(t)) return 'llama';
  if (lat > 27 && lat < 37 && lon > 78 && lon < 103) return 'yak';
  if (/desert|dry|arid|steppe|dune/i.test(t) || lat > 12 && lat < 34 && lon > -18 && lon < 60) return 'camel';
  return 'sheep';
}

/** the ivory of a province: whales off the islands, seals on Arctic shores, elephants in Africa and India */
function ivoryKind(p, lat) {
  if (Math.abs(lat) > 55) return 'seal';
  if ((p.km2 || 5000) < 4000 && p.coastal) return 'whale';
  return 'elephant';
}

/** the parts of one cluster of a good: [model, count, spread (m), on water] */
function clusterOf(good, p, lat, lon, year, R) {
  switch (good) {
    case 'grain': {
      const kind = grainOf(lat, lon), out = [['farmstead', 1, 40]];
      if (kind !== 'rice') out.push(['stook', 60 + Math.floor(R() * 60), 160], ['haystack', 3, 120]);
      if (kind === 'wheat' || kind === 'rye') if (lat > 35 && lon > -12 && lon < 45 && R() < 0.6) out.push(['windmill', 1, 60]);
      return { parts: out, field: kind };
    }
    case 'cattle': return { parts: [['cow', 18 + Math.floor(R() * 20), 140], ['cowPale', 10 + Math.floor(R() * 14), 140], ['corral', 1, 60], ['barn', 1, 40], ['farmstead', 1, 30]] };
    case 'wool': { const b = woolBeast(p, lat, lon); return { parts: [[b, b === 'sheep' ? 70 + Math.floor(R() * 60) : 20 + Math.floor(R() * 25), b === 'sheep' ? 120 : 160], ['hut', 1, 30], ...(b === 'sheep' ? [['corral', 1, 50]] : [])] }; }
    case 'ivory': { const k = ivoryKind(p, lat); return { parts: [[k, k === 'whale' ? 3 + Math.floor(R() * 4) : k === 'seal' ? 30 : 8 + Math.floor(R() * 8), k === 'whale' ? 900 : k === 'seal' ? 60 : 200, k === 'whale']], water: k === 'whale', shore: k === 'seal' }; }
    case 'fish': case 'pearls': return { parts: [['boat', 4 + Math.floor(R() * 5), 700, true]], water: true, alsoShore: [['rack', 3, 40], ['hut', 2, 40]] };
    // the plantations: fields of the crop in rows (a field: [model, rows, row length in segments, gap]),
    // the planter's house, the works of the crop, the labourers' cabins, a cart on the track
    case 'fruit': return { fields: [[lat < 23 && lat > -23 ? 'palm' : 'tree', 7, 9, 7]], parts: [['farmstead', 1, 30]] };
    case 'rubber': return { fields: [['palm', 7, 10, 7]], parts: [['quarters', 1, 40]] };
    case 'silk': return { fields: [['tree', 7, 9, 6]], parts: [['hut', 2, 40], ['dryingBarn', 1, 40]] };
    case 'tea': return { fields: [['teaRow', 26, 16, 1.7], ['teaRow', 20, 12, 1.7]], parts: [['dryingBarn', 1, 40], ['quarters', 1, 50]] };
    case 'coffee': return { fields: [['coffeeRow', 20, 14, 2.6], ['tree', 4, 7, 14]], parts: [['estate', 1, 40], ['dryingBarn', 1, 40], ['quarters', 1, 50]] };
    case 'cotton': return { fields: [['cotton', 40, 18, 1.3], ['cotton', 30, 14, 1.3]], parts: [['estate', 1, 40], ['dryingBarn', 1, 40], ['quarters', 1, 50], ['cart', 2, 60]], field: 'cotton' };
    case 'tobacco': return { fields: [['tobaccoRow', 36, 16, 1.3]], parts: [['dryingBarn', 3, 50], ['farmstead', 1, 30], ['cart', 1, 50]], field: 'tobacco' };
    case 'sugar': return { fields: [['cane', 44, 24, 1.8], ['cane', 34, 20, 1.8], ['cane', 26, 14, 1.8]], parts: [['estate', 1, 40], ['sugarMill', 1, 40], ['quarters', 2, 60], ['cart', 3, 70]], field: 'sugar' };
    case 'opium': return { fields: [['poppy', 50, 14, 1.0]], parts: [['hut', 3, 40]], field: 'opium' };
    case 'dye': return { fields: [['indigo', 40, 14, 1.2]], parts: [['vats', 2, 40], ['hut', 2, 40]], field: 'dye' };
    case 'timber': case 'tropical_wood': return { parts: [['logs', 6, 90], ['hut', 2, 40], ...(good === 'tropical_wood' && lon > 70 && lat < 25 ? [['elephant', 2, 60]] : [])] };
    case 'coal': case 'iron': case 'sulphur': case 'gold': case 'precious_metal': case 'gems': case 'mercury':
      return { parts: [['headframe', 1, 10], ['spoil', 1 + Math.floor(R() * 2), 90], ['hut', 3, 60]], spoil: { coal: '#2e2a28', iron: '#7a4a32', sulphur: '#c8b040', gold: '#a89070', precious_metal: '#8a8a84', gems: '#8a7a6a', mercury: '#9a3a2a' }[good] };
    case 'oil': return { parts: [['derrick', 6 + Math.floor(R() * 6), 160], ['tank', 2, 60]] };
    default: return { parts: [['hut', 3, 50], ['farmstead', 1, 30]] };
  }
}

// ---------------------------------------------------------------------------- the layer

export class RgoLayer {
  constructor(globe) {
    this.globe = globe;
    this.visible = true;
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.clusters = [];
    this.keepOut = null;
    this.lastAt = null;
    this.tips = [];
  }

  setWorld(world) {
    this.world = world;
    this.year = world.meta.year || 1836;
    this.prov = new Map(world.provinces.map(p => [p.id, p]));
    if (!this.geoms) {
      this.geoms = {};
      for (const [k, f] of Object.entries(MODELS)) { const M = new ModelBuilder(); f(M, this.year); this.geoms[k] = M.build({ footing: k === 'whale' || k === 'boat' ? 0 : 0.4 }); }
      this.mat = pbrBuildingMaterial(this.globe, { vertexColors: true, glow: 0, roughness: 0.85 });
    }
    this.clear();
  }

  clear() {
    for (const c of this.clusters) { this.group.remove(c.group); c.group.traverse(o => { if (o.isInstancedMesh) o.dispose(); }); }
    this.clusters = [];
    this.lastAt = null;
  }

  setVisible(on) { this.visible = on; this.group.visible = on; }

  /** the ground the clusters take, for everything else to keep clear of */
  keepOutNear(c, r) {
    const out = [];
    for (const k of this.clusters) if (!k.water && k.dir.angleTo(c) < r + k.r * M2R) out.push({ dir: k.dir, r: k.r * M2R });
    return out;
  }

  update(controls) {
    const show = this.visible && controls.alt < SHOW_ALT && !!this.world;
    this.group.visible = show;
    if (!show) return;
    const target = controls.target.clone().normalize();
    // the clusters waiting to be laid, a few milliseconds' worth a frame (so that the view keeps its pace)
    if (this.waiting && this.waiting.length) {
      const t0 = performance.now(), until = Math.max(t0 + 1.5, Math.min(t0 + 6, this.globe.workUntil || t0 + 6));
      while (this.waiting.length && performance.now() < until) {
        const job = this.waiting.shift();
        if (this.clusters.some(c => c.key === job.key)) continue;
        const c = this.build(job.spec, job.p, job.v, job.la, job.lo, job.cr, job.blocked, job.key);
        if (c) this.clusters.push(c);
      }
    }
    if (this.lastAt && this.lastAt.angleTo(target) < 1800 * M2R) return;
    const g = this.globe;
    const [tl, tn] = latLonOf(target);
    if (g.demLevelAt(tl, tn) < 12) return;
    this.lastAt = target.clone();
    this.waiting = [];
    // the clusters out of reach go; new ones are laid round the view's centre
    for (const c of [...this.clusters]) if (c.dir.angleTo(target) > REACH_M * 1.6 * M2R) {
      this.group.remove(c.group); c.group.traverse(o => { if (o.isInstancedMesh) o.dispose(); });
      this.clusters.splice(this.clusters.indexOf(c), 1);
    }
    const f = frame(tl, tn);
    const blocked = this.keepOut ? this.keepOut.tester(target, (REACH_M + 2000) * M2R, 30) : () => false;
    const R = rng(Math.floor(tl * 1000) * 7919 + Math.floor(tn * 1000));
    const v = new THREE.Vector3();
    // a lattice of candidate places some 2.5 km apart round the view's centre
    const step = 2500;
    const span = Math.ceil(REACH_M / step);
    const cands = [];
    for (let i = -span; i <= span; i++) for (let j = -span; j <= span; j++) {
      // the lattice is fixed on the Earth, so a cluster keeps its place as the view moves
      const gx = Math.round((tn * 111195 * Math.cos(tl * Math.PI / 180)) / step) + i, gy = Math.round(tl * 111195 / step) + j;
      const cr = rng(gx * 92821 + gy * 68917);
      const x = gx * step + (cr() - 0.5) * step * 0.6 - tn * 111195 * Math.cos(tl * Math.PI / 180), y = gy * step + (cr() - 0.5) * step * 0.6 - tl * 111195;
      if (Math.hypot(x, y) > REACH_M) continue;
      const key = gx + ',' + gy;
      if (this.clusters.some(c => c.key === key)) continue;
      v.copy(f.up).addScaledVector(f.east, x * M2R).addScaledVector(f.north, y * M2R).normalize();
      const [la, lo] = latLonOf(v);
      const pid = provinceAt(la, lo, true);
      const p = this.prov.get(pid);
      if (!p || p.sea || !p.rgo || !(p.rgoWorkers > 0)) continue;
      // fewer clusters where fewer work the land
      if (cr() > Math.min(1, 0.25 + p.rgoWorkers / 40000)) continue;
      const spec = clusterOf(p.rgo, p, la, lo, this.year, cr);
      cands.push({ spec, p, v: v.clone(), la, lo, cr, blocked, key, d: Math.hypot(x, y) });
    }
    // nearest first
    this.waiting = cands.sort((a, b) => a.d - b.d);
  }

  idle() { return !this.waiting || !this.waiting.length; }

  /** lays one cluster: its parts within its spread, each on open ground (or on the water), none on another */
  build(spec, p, dir, lat, lon, R, blocked, key) {
    const g = this.globe;
    const f = frame(lat, lon);
    const isLand = (x, y) => { const [la, lo] = latLonOf(f.up.clone().addScaledVector(f.east, x * M2R).addScaledVector(f.north, y * M2R)); return g.isLand(la, lo); };
    // a cluster on the water (whales, the fishing boats) needs open water; on land, open land
    const wet = !!spec.water;
    if (wet ? isLand(0, 0) : !isLand(0, 0) || blocked(dir)) return null;
    const origin = f.up.clone().multiplyScalar(wet ? 1 : g.groundAt(lat, lon));
    const group = new THREE.Group();
    group.position.copy(origin);
    const m4 = new THREE.Matrix4(), e = new THREE.Vector3(), n = new THREE.Vector3(), v = new THREE.Vector3();
    const taken = [];
    const rowAng = R() * Math.PI;
    let reach = 60;
    // the fields: each its rows of the crop end to end (six-metre lengths), side by side, a track between
    // fields; laid first, so that the house, the works and the cabins stand beside them
    const fieldRects = [];
    const ca = Math.cos(rowAng), sa = Math.sin(rowAng);
    const fields = spec.fields || [];
    const across = fields.reduce((a, [, rows, , gap]) => a + rows * gap, 0) + 8 * Math.max(0, fields.length - 1);
    let start = -across / 2;
    for (const [model, rows, segs, gap] of fields) {
      const geo = this.geoms[model];
      const width = rows * gap, len = segs * 6;
      const w0 = start + width / 2;
      start += width + 8;
      if (!geo) continue;
      const list = [];
      for (let r = 0; r < rows; r++) for (let c = 0; c < segs; c++) {
        const u = (c - (segs - 1) / 2) * 6, w = w0 + (r - (rows - 1) / 2) * gap;
        const x = ca * u - sa * w, y = sa * u + ca * w;
        v.copy(f.up).addScaledVector(f.east, x * M2R).addScaledVector(f.north, y * M2R).normalize();
        const [la, lo] = latLonOf(v);
        if (!g.isLand(la, lo) || blocked(v)) continue;
        e.copy(f.east).multiplyScalar(ca).addScaledVector(f.north, sa);
        e.addScaledVector(v, -e.dot(v)).normalize();
        n.crossVectors(v, e);
        m4.makeBasis(e.clone().multiplyScalar(M2R), n.clone().multiplyScalar(M2R), v.clone().multiplyScalar(M2R)).setPosition(v.clone().multiplyScalar(g.groundAt(la, lo)).sub(origin));
        list.push(m4.clone());
        reach = Math.max(reach, Math.hypot(x, y) + 6);
      }
      fieldRects.push([w0, width / 2 + 3, len / 2 + 3]);
      if (!list.length) continue;
      const mesh = new THREE.InstancedMesh(geo, this.mat, list.length);
      list.forEach((mm, i) => mesh.setMatrixAt(i, mm));
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(), (reach + 200) * M2R);
      group.add(mesh);
    }
    const inField = (x, y, pad) => fieldRects.some(([wc, hw, hl]) => {
      const u = x * ca + y * sa, w = -x * sa + y * ca;
      return Math.abs(u) < hl + pad && Math.abs(w - wc) < hw + pad;
    });
    for (const [model, count, spread, onWater] of spec.parts) {
      if (!count) continue;
      const geo = this.geoms[model];
      if (!geo) continue;
      const list = [];
      const size = { whale: 18, elephant: 5, boat: 16, spoil: 40, farmstead: 26, headframe: 20, estate: 30, sugarMill: 40, quarters: 32, corral: 44, barn: 22, dryingBarn: 18, cart: 8 }[model] || 4;
      const spots = [];
      if (spec.rows && !onWater) {
        // in rows across the field, on its own bearing
        const cols = Math.ceil(Math.sqrt(count * 2.2)), lines = Math.ceil(count / cols);
        for (let k = 0; k < count; k++) {
          const i = k % cols, j = Math.floor(k / cols);
          const u = (i - (cols - 1) / 2) * (spread * 2 / cols), w = (j - (lines - 1) / 2) * 4.2;
          spots.push([Math.cos(rowAng) * u - Math.sin(rowAng) * w, Math.sin(rowAng) * u + Math.cos(rowAng) * w]);
        }
      } else {
        const sp = fieldRects.length ? Math.max(spread, across * 0.75 + 40) : spread;
        for (let tries = 0; tries < count * 6 && spots.length < count; tries++) {
          const a = R() * Math.PI * 2, d = Math.sqrt(R()) * sp;
          const x = Math.cos(a) * d, y = Math.sin(a) * d;
          // each kept clear of the others (and of what is already laid in the cluster)
          if (taken.some(([qx, qy, qr]) => Math.hypot(qx - x, qy - y) < qr + size * 0.5)) continue;
          if (inField(x, y, size * 0.5)) continue;
          if (spots.some(([qx, qy]) => Math.hypot(qx - x, qy - y) < size)) continue;
          spots.push([x, y]);
        }
      }
      for (const [x, y] of spots) {
        const here = isLand(x, y);
        if (onWater ? here : !here) continue;
        v.copy(f.up).addScaledVector(f.east, x * M2R).addScaledVector(f.north, y * M2R).normalize();
        if (!onWater && blocked(v)) continue;
        const [la, lo] = latLonOf(v);
        const r = g.groundAt(la, lo);          // (on the water as drawn, over flats a little above sea level)
        const ang = spec.rows ? rowAng : R() * Math.PI * 2;
        e.copy(f.east).multiplyScalar(Math.cos(ang)).addScaledVector(f.north, Math.sin(ang));
        e.addScaledVector(v, -e.dot(v)).normalize();
        n.crossVectors(v, e);
        m4.makeBasis(e.clone().multiplyScalar(M2R), n.clone().multiplyScalar(M2R), v.clone().multiplyScalar(M2R)).setPosition(v.clone().multiplyScalar(r).sub(origin));
        list.push(m4.clone());
        taken.push([x, y, spec.rows ? 2 : size * 0.5]);
        reach = Math.max(reach, Math.hypot(x, y) + size);
      }
      if (!list.length) continue;
      const mesh = new THREE.InstancedMesh(geo, this.mat, list.length);
      list.forEach((mm, i) => mesh.setMatrixAt(i, mm));
      if (model === 'spoil' && spec.spoil) { const col = new THREE.Color(spec.spoil); for (let i = 0; i < list.length; i++) mesh.setColorAt(i, col); }
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(), (reach + 200) * M2R);
      group.add(mesh);
    }
    if (!group.children.length) return null;
    this.group.add(group);
    const tipPos = dir.clone().multiplyScalar((wet ? 1 : g.groundAt(lat, lon)) + 15 * M2R);
    return { key, group, dir, r: reach, water: wet, p, good: p.rgo, field: spec.field, pos: tipPos, models: (spec.parts || []).map(q => q[0]) };
  }

  /** the cluster under a screen point: its province's raw good, workers and income */
  pick(x, y, ground) { const r = this.pickAt(x, y, ground); return r ? r.item : null; }

  /** the raw goods under the cursor (see Cities.pickAt): { item, score } */
  pickAt(x, y, ground) {
    if (!this.visible || !this.group.visible) return null;
    const cam = this.globe.camera, w = window.innerWidth, h = window.innerHeight;
    const pxPerRad = h / (2 * Math.tan(cam.fov * Math.PI / 360));
    const v = new THREE.Vector3();
    let best = null, bestD = 1;
    for (const c of this.clusters) {
      let sc = ground ? c.dir.angleTo(ground) / (c.r * M2R) : 9;
      v.copy(c.pos);
      if (v.dot(cam.position) >= v.lengthSq()) {
        const dist = cam.position.distanceTo(c.pos);
        v.project(cam);
        if (v.z <= 1) {
          const sx = (v.x + 1) / 2 * w, sy = (1 - v.y) / 2 * h;
          sc = Math.min(sc, Math.hypot(sx - x, sy - y) / Math.max(16, c.r * M2R / dist * pxPerRad));
        }
      }
      if (sc < bestD) { bestD = sc; best = c; }
    }
    if (!best) return null;
    const p = best.p;
    const what = best.field && best.good === 'grain' ? ' (' + best.field + ')' : '';
    return { score: bestD, item: { kind: 'rgo', html: '<div class="t">' + pretty(best.good) + what + '</div>The raw goods of ' + p.name + ' (its RGO)<br>'
      + Math.round(p.rgoWorkers).toLocaleString('en-GB') + ' workers' + (p.rgoIncome ? ' · £' + Math.round(p.rgoIncome).toLocaleString('en-GB') + ' a day' : '') } };
  }
}
