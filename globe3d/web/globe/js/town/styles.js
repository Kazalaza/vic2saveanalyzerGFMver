// How the towns were built, by people, place and period: the style of a town (from its people's
// religion and culture and where it stands, its terrain and its year) and, for each style, the houses
// of each class of its people: the shanties and hovels of the slums, the poor quarters (cottages, and in
// the great industrial towns after mid-century the tenements), the working streets, the middle-class
// terraces and town houses, the well-to-do squares, the villas and mansions of the rich.
import { pick, lerp } from './kit.js';

export const CLASSES = ['slum', 'poor', 'working', 'middle', 'upper', 'rich'];
/** ground taken per person by each class, relative to the working streets */
export const AREA_PER_HEAD = [0.45, 0.7, 1, 1.45, 2.3, 3.8];

const box = (lat, lon, la0, la1, lo0, lo1) => lat >= la0 && lat <= la1 && lon >= lo0 && lon <= lo1;

/**
 * The style of a town: from its people's religion, where it stands (lat, lon), its terrain and its year.
 */
export function styleOf(p, lat, lon, religionGroup) {
  const rel = p.religion || '', grp = religionGroup || '';
  const christian = grp === 'christian' || /catholic|protestant|reformed|anglican|orthodox|mormon|coptic|miaphysite|nestorian/.test(rel);
  const muslim = grp === 'muslim' || /sunni|shiite|ibadi|druze|yazidi/.test(rel);
  const terrain = String(p.terrain || '');
  const highland = /mountain|hills|highland|alp/i.test(terrain);
  const desert = /desert|dry|arid|steppe|badland|dune/i.test(terrain);
  let id;
  if (rel === 'gelugpa' || box(lat, lon, 27.5, 36, 77, 104) && !muslim && rel !== 'hindu') id = 'tibetan';
  else if (box(lat, lon, 26.3, 30.5, 80, 88.3) && !muslim) id = 'newar';
  else if (rel === 'shinto' || box(lat, lon, 30, 46, 129, 146.5)) id = 'japanese';
  else if (box(lat, lon, 33, 43.2, 124.5, 131) && !christian) id = 'korean';
  else if (/confucian|mahayana|taiping/.test(rel) && box(lat, lon, 18, 54, 97, 135)) id = 'chinese';
  else if (rel === 'theravada' || box(lat, lon, -11, 23, 92, 141) && !christian) id = muslim ? 'malay' : 'seasian';
  else if (/hindu|jain|sikh/.test(rel) || muslim && box(lat, lon, 6, 35.5, 66, 93)) id = 'indic';
  else if (muslim && lat > 36.6 && lon > 12 && lon < 46) id = 'ottoman';
  else if (muslim && box(lat, lon, 24, 42, 44, 75) || rel === 'shiite' && lon > 44) id = 'persian';
  else if (muslim && box(lat, lon, 4, 20, -18, 24)) id = 'sahel';
  else if (muslim || rel === 'zoroastrian') id = 'arab';
  else if (/coptic|miaphysite|nestorian/.test(rel)) id = box(lat, lon, 3, 18, 33, 48) ? 'tribal' : 'levant';
  else if (rel === 'orthodox') id = lat < 46.5 && lon < 30 ? 'balkan' : 'russian';
  else if (christian && lon < -30) id = lat >= 25 && lon < -52 || lat >= 40 ? 'american' : 'colonial';
  else if (christian && (lat < -10 && lon > 110 || lat < -22 && lon > 10 && lon < 35)) id = 'antipodes';
  else if (christian && box(lat, lon, 54.5, 71.5, 4, 32) && !box(lat, lon, 54.5, 57.8, 7, 13)) id = 'nordic';
  else if (christian && (box(lat, lon, 49.8, 61, -11, 2) || box(lat, lon, 50.7, 57.8, 2.5, 15.5))) id = 'brick';
  else if (christian && box(lat, lon, 42.3, 51.2, -5, 7.3)) id = lat < 44.3 && lon > 2 ? 'mediterranean' : 'french';
  else if (christian && lat < 45.5 && lon < 28) id = 'mediterranean';
  else if (christian && box(lat, lon, 44, 55.5, 5, 30)) id = 'central';
  else if (christian) id = lat < 30 ? 'colonial' : 'central';
  else if (rel === 'tengri' || box(lat, lon, 40, 55, 46, 125) && !christian) id = 'steppe';
  else id = 'tribal';
  return { id, highland, desert, ...STYLES[id] };
}

/**
 * The style a town of so many townspeople is built in: a great port or market town of South-East Asia is
 * a town of shophouses (two and three storeys of stucco over a five-foot way, under clay tiles: Singapore,
 * Penang, Batavia, Bangkok's Sampeng), its kampongs on stilts left to its poorest; a large town of the
 * peoples who in the country live in round huts is one of rectangular compounds round their yards (Lagos,
 * Ibadan, Kumasi), not a field of huts.
 */
export function townStyle(style, urban) {
  if ((style.id === 'malay' || style.id === 'seasian') && urban >= 6000) return { ...style, id: 'straits', ...STYLES.straits };
  if (style.id === 'tribal' && urban >= 8000) return { ...style, id: 'compound', ...STYLES.compound };
  return style;
}

// ---------------------------------------------------------------------------- the palettes

const BRICK = ['#9c5f4a', '#8f5a45', '#a46a52', '#8a4b3a', '#7e4a3c', '#a05a44', '#93604c'];
const SOOT = ['#6e5d52', '#5e5048', '#6a5a50'];
const STUCCO = ['#ddd5c4', '#e8dcc0', '#d8c8a4', '#e6d8b8', '#cfc0a0', '#efe6d2', '#d9cbb0'];
const STONE = ['#c9c0ae', '#bfb39e', '#d0c6b2', '#b8ad98', '#c4b8a2'];
const SLATE = ['#4b5058', '#56595f', '#5a5d62', '#4f4943', '#62666b'];
const TILE = ['#9c4a34', '#a85c44', '#b0654a', '#a85a40', '#bc7458', '#9c5640', '#8a4a38'];
const TIMBER = ['#8a7a66', '#9c8c78', '#7a6a58', '#a89880', '#6e6050'];
const WOOD = ['#8c7458', '#7c6448', '#9a8064', '#6c5a44', '#a08a6c'];
const MUD = ['#c9a878', '#bf9c6c', '#d2b088', '#b8925e', '#c4a272'];
const WHITE = ['#f1ece0', '#ece6d8', '#e8e0d0', '#f4f0e6'];
const THATCH = ['#a8905a', '#b8a070', '#9a8450', '#a89060'];
const IRON = ['#5d7a64', '#6a6f72', '#58705e', '#6e7478', '#8c4a3a'];
const GREYTILE = ['#3e3f45', '#4a4846', '#45403c', '#3b3d42', '#46484c'];

/**
 * Each style: its kind of plan (rows along the streets, detached houses, courtyards, clusters), the
 * colours of each class's walls and roofs, their storeys, frontages and depths, and its blocks' size.
 * cls arrays run slum, poor, working, middle, upper, rich.
 */
const STYLES = {
  brick: { kind: 'rows', roof: 'gable', walls: [SOOT, BRICK, BRICK, [...BRICK, ...STUCCO.slice(0, 2)], STUCCO, STONE], roofs: [SLATE, SLATE, SLATE, SLATE, SLATE, SLATE],
    storeys: [[1, 2], [2, 2], [2, 3], [3, 4], [4, 5], [2, 3]], block: [55, 110], tenement: 1860 },
  french: { kind: 'rows', roof: 'gable', walls: [TIMBER, STONE, STONE, STUCCO, STUCCO, STONE], roofs: [TILE, SLATE, SLATE, SLATE, SLATE, SLATE],
    storeys: [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [2, 3]], block: [60, 120], mansard: 1855, tenement: 1855 },
  central: { kind: 'rows', roof: 'gable', walls: [TIMBER, [...STUCCO, ...TIMBER], STUCCO, STUCCO, STUCCO, STONE], roofs: [TILE, TILE, TILE, [...TILE, ...SLATE], SLATE, IRON],
    storeys: [[1, 2], [2, 3], [3, 4], [3, 4], [4, 5], [2, 3]], block: [55, 110], tenement: 1865 },
  mediterranean: { kind: 'rows', roof: 'hip', walls: [MUD, STUCCO, STUCCO, [...STUCCO, '#e0b080', '#d89a6a'], STUCCO, STONE], roofs: [TILE, TILE, TILE, TILE, TILE, TILE],
    storeys: [[1, 2], [2, 3], [3, 4], [3, 5], [4, 5], [2, 3]], block: [40, 90], tenement: 1875 },
  nordic: { kind: 'detached', roof: 'gable', walls: [WOOD, ['#a8483a', '#b8503e', '#9c4436', '#e0d6c0'], ['#a8483a', '#e8dcc0', '#d8c890', '#9c4436'], STUCCO, STUCCO, STONE],
    roofs: [THATCH, ['#5a4a3e', ...TILE], TILE, SLATE, SLATE, SLATE], storeys: [[1, 1], [1, 2], [2, 2], [2, 3], [3, 4], [2, 3]], block: [60, 110], tenement: 1880 },
  russian: { kind: 'detached', roof: 'gable', walls: [WOOD, WOOD, [...WOOD, '#d8c8a4'], ['#e8d8a8', '#e8c8a8', '#d8d0c0', '#f0e4c8', '#e0c890'], ['#e8d090', '#f0e4c8', '#e8c0a0', '#d8e0d0'], ['#f0e6c8', '#e8d090']],
    roofs: [['#5a5048', '#6a5a4a'], ['#5a5048', ...IRON], IRON, IRON, IRON, IRON], storeys: [[1, 1], [1, 1], [1, 2], [2, 3], [3, 4], [2, 3]], block: [70, 140], rowsAbove: 3, tenement: 1880 },
  balkan: { kind: 'rows', roof: 'hip', walls: [MUD, [...MUD, ...STUCCO], STUCCO, [...STUCCO, ...TIMBER], STUCCO, STONE], roofs: [TILE, TILE, TILE, TILE, TILE, TILE],
    storeys: [[1, 1], [1, 2], [2, 2], [2, 3], [2, 3], [2, 3]], block: [45, 85], overhang: 1.1 },
  ottoman: { kind: 'rows', roof: 'hip', walls: [MUD, [...TIMBER, ...MUD], ['#d8c8a8', '#c9b08a', '#e6dccb', '#b89a78', '#a8865e'], ['#e8e0d0', '#d8c8a8', '#c9b08a'], WHITE, WHITE],
    roofs: [TILE, TILE, TILE, TILE, TILE, TILE], storeys: [[1, 1], [1, 2], [2, 2], [2, 3], [2, 3], [2, 3]], block: [40, 80], overhang: 1.12 },
  american: { kind: 'detached', roof: 'gable', walls: [WOOD, ['#d8d0c0', '#c8c0b0', '#e0dccc', '#b8b0a0'], ['#e8e4d8', '#d8c8a8', '#c8d0c8', '#e0d0c0', ...BRICK.slice(0, 2)], [...BRICK, '#e8e4d8'], [...BRICK, ...STONE], STONE],
    roofs: [['#4a4440', '#5a5450'], SLATE, SLATE, SLATE, SLATE, SLATE], storeys: [[1, 1], [1, 2], [2, 2], [2, 3], [3, 4], [2, 3]], block: [70, 120], grid: true, rowsAbove: 3, tenement: 1870 },
  colonial: { kind: 'courtyard', roof: 'hip', walls: [MUD, [...MUD, ...WHITE], ['#f0e8d8', '#e8c8a0', '#d8e0e8', '#f0d8c0', '#e0e8d0', '#f4e4b0'], ['#f0e8d8', '#e8c8a0', '#d8a888', '#f4e4b0'], WHITE, WHITE],
    roofs: [THATCH, TILE, TILE, TILE, TILE, TILE], storeys: [[1, 1], [1, 1], [1, 1], [1, 2], [2, 2], [1, 2]], block: [80, 110], grid: true },
  antipodes: { kind: 'detached', roof: 'hip', walls: [WOOD, ['#d8d0c0', '#c8c0b0'], ['#e8e4d8', '#d8c8a8', ...BRICK.slice(0, 2)], [...BRICK, ...STUCCO], STUCCO, STONE],
    roofs: [['#6a6a6a', '#5a5a5a'], ['#7a7a7a', '#8a3a2a'], ['#8a3a2a', '#6a6a6a'], SLATE, SLATE, SLATE], storeys: [[1, 1], [1, 1], [1, 1], [1, 2], [2, 3], [1, 2]], block: [80, 120], grid: true },
  arab: { kind: 'courtyard', roof: 'flat', walls: [MUD, MUD, ['#e8dcc0', '#ddc9a2', '#d8c8a8'], ['#e8dcc0', '#f1ece0', '#e0d0b0'], WHITE, WHITE],
    storeys: [[1, 1], [1, 2], [2, 2], [2, 3], [2, 3], [2, 3]], block: [40, 75] },
  persian: { kind: 'courtyard', roof: 'flat', walls: [MUD, MUD, MUD, ['#d8c098', '#e0c8a0', '#c8b088'], ['#e0d0b0', '#d8c098'], ['#e8dcc0', '#d8c098']],
    storeys: [[1, 1], [1, 1], [1, 2], [1, 2], [2, 2], [2, 2]], block: [45, 85], domes: true, windTowers: true },
  sahel: { kind: 'courtyard', roof: 'flat', walls: [MUD, MUD, MUD, MUD, MUD, MUD], storeys: [[1, 1], [1, 1], [1, 2], [1, 2], [2, 2], [2, 2]], block: [40, 70] },
  levant: { kind: 'courtyard', roof: 'flat', walls: [MUD, ['#e8dcc0', '#ddc9a2'], ['#e8dcc0', '#d8c8a8', '#cdb48a'], STONE, STONE, WHITE], storeys: [[1, 1], [1, 2], [2, 2], [2, 3], [2, 3], [2, 3]], block: [45, 80], domes: true },
  indic: { kind: 'courtyard', roof: 'flat', walls: [MUD, ['#c9a878', '#d8b080', '#c8a070'], ['#e0c49a', '#d9a57a', '#e8d8c0', '#c98f6a'], ['#f0e6d6', '#d4b48c', '#e8c8a0', '#d89a70'], ['#f0e6d6', '#e8c8a0', '#c87a5a'], ['#e8d8c0', '#c8603c']],
    roofs: [THATCH, THATCH, TILE, TILE, TILE, TILE], storeys: [[1, 1], [1, 1], [1, 2], [2, 3], [3, 4], [3, 4]], block: [40, 75], jharokha: true },
  newar: { kind: 'courtyard', roof: 'gable', walls: [MUD, ['#9c5a44', '#a8644c'], ['#8c4a38', '#9c5a44', '#a05a40'], ['#8c4a38', '#9c5a44', '#b06a50'], ['#9c5a44', '#8c4a38'], ['#a05a40', '#b06a50']],
    roofs: [THATCH, ['#6a5040', ...TILE], TILE, TILE, TILE, TILE], storeys: [[1, 2], [2, 3], [3, 4], [3, 5], [4, 5], [3, 5]], block: [35, 65], overhang: 1.22 },
  tibetan: { kind: 'courtyard', roof: 'flat', walls: [MUD, WHITE, WHITE, WHITE, WHITE, WHITE], storeys: [[1, 1], [1, 2], [2, 3], [2, 3], [3, 4], [3, 4]], block: [40, 70], parapet: '#7a2a20' },
  chinese: { kind: 'halls', roof: 'hip', walls: [MUD, ['#9c8c78', '#a89880'], ['#b8a88f', '#9c8c78', '#c8bba6', '#8f7f6e'], ['#b8a88f', '#c8bba6', '#a89880'], ['#b8a88f', '#a33a2a'], ['#c8bba6', '#a33a2a']],
    roofs: [THATCH, GREYTILE, GREYTILE, GREYTILE, GREYTILE, ['#3e3f45', '#2e5a4a', '#c8a040']], storeys: [[1, 1], [1, 1], [1, 1], [1, 2], [1, 2], [1, 2]], block: [70, 120], grid: true, overhang: 1.28 },
  korean: { kind: 'halls', roof: 'hip', walls: [MUD, ['#c8bba6', '#b8a88f'], ['#e0d8c8', '#c8bba6'], ['#e0d8c8', '#d0c4b0'], ['#e0d8c8'], ['#e8e0d0']],
    roofs: [THATCH, THATCH, GREYTILE, GREYTILE, GREYTILE, GREYTILE], storeys: [[1, 1], [1, 1], [1, 1], [1, 1], [1, 2], [1, 2]], block: [60, 100], overhang: 1.3 },
  japanese: { kind: 'rows', roof: 'gable', walls: [['#8a7a66', '#7a6a58'], ['#9c8c78', '#8a7a66'], ['#c8b89a', '#b4a488', '#9c8c78'], ['#d6cbb4', '#c8b89a', '#e8e0d0'], ['#e8e0d0', '#f0ece0'], ['#f0ece0']],
    roofs: [THATCH, GREYTILE, GREYTILE, GREYTILE, GREYTILE, GREYTILE], storeys: [[1, 1], [1, 1], [1, 2], [2, 2], [2, 2], [1, 2]], block: [50, 90], grid: true, overhang: 1.2 },
  seasian: { kind: 'stilts', roof: 'gable', walls: [WOOD, WOOD, ['#a88866', '#9a7a5a', '#b89a78'], ['#b89a78', '#d8c8a8', '#e8dcc0'], ['#e8dcc0', '#f0e8d8'], WHITE],
    roofs: [THATCH, THATCH, ['#8a3c2a', '#6b4a32', ...THATCH], ['#8a3c2a', '#7a5a3a'], ['#8a3c2a', '#a85a40'], ['#8a3c2a']], storeys: [[1, 1], [1, 1], [1, 1], [1, 2], [2, 2], [2, 2]], block: [50, 90], overhang: 1.25 },
  malay: { kind: 'stilts', roof: 'gable', walls: [WOOD, WOOD, ['#a88866', '#9a7a5a'], ['#c8a878', '#e8dcc0'], WHITE, WHITE],
    roofs: [THATCH, THATCH, THATCH, ['#8a3c2a', ...THATCH], ['#8a3c2a'], ['#8a3c2a']], storeys: [[1, 1], [1, 1], [1, 1], [1, 2], [1, 2], [2, 2]], block: [50, 90], overhang: 1.25 },
  straits: { kind: 'rows', roof: 'hip', walls: [WOOD, ['#d8c8a8', '#c8b898', '#a88866', '#b89a78'], ['#e8dcc0', '#d8e0d0', '#f0d8b0', '#e0c8a8', '#c8d8d8', '#f0e0c8', '#e8c8b8'], ['#f0e8d8', '#e8d8b8', '#d8e8e0', '#f4e4c0', '#f0d0c0'], WHITE, WHITE],
    roofs: [THATCH, ['#8a3c2a', ...TILE], TILE, TILE, TILE, TILE], storeys: [[1, 1], [1, 2], [2, 2], [2, 3], [2, 3], [1, 2]], block: [45, 85], slum: 'stilts', overhang: 1.12 },
  compound: { kind: 'courtyard', roof: 'hip', walls: [MUD, MUD, MUD, ['#c9a878', '#d8c098', '#e0d0b0'], ['#e8dcc0', '#d8c098'], WHITE],
    roofs: [THATCH, THATCH, ['#7a7068', '#8a8078', ...THATCH], ['#7a7068', '#8a8078', '#9c4a34'], TILE, TILE], storeys: [[1, 1], [1, 1], [1, 1], [1, 2], [1, 2], [2, 2]], block: [45, 80] },
  tribal: { kind: 'clusters', roof: 'cone', walls: [MUD, MUD, MUD, MUD, MUD, MUD], roofs: [THATCH, THATCH, THATCH, THATCH, THATCH, THATCH], storeys: [[1, 1], [1, 1], [1, 1], [1, 1], [1, 1], [1, 1]], block: [45, 70] },
  steppe: { kind: 'clusters', roof: 'yurt', walls: [['#e6e0d0', '#dcd4c0', '#cfc6b0'], ['#e6e0d0'], ['#e6e0d0'], ['#f0ece0'], ['#f0ece0'], ['#f0ece0']],
    roofs: [['#d8d0c0', '#c8bea8'], ['#d8d0c0'], ['#d8d0c0'], ['#e0d8c8'], ['#e0d8c8'], ['#e8e0d0']], storeys: [[1, 1], [1, 1], [1, 1], [1, 1], [1, 1], [1, 1]], block: [45, 70] },
};

/** what a class of a style lives in, given the town's size, wealth and year */
export function plan(style, cls, big, wealth, year) {
  const k = CLASSES.indexOf(cls);
  const [s0, s1] = style.storeys[k];
  // the tenements of the great industrial towns: tall plain blocks round their courts, for the poor and the working
  const tenement = style.tenement && year >= style.tenement && big > 0.45 && (k === 1 || k === 2);
  // in the detached styles, the middle classes and above build in rows in the larger towns
  const rows = style.kind === 'rows' || style.kind === 'detached' && style.rowsAbove != null && k >= style.rowsAbove && big > 0.3;
  return { k, s0, s1: s1 + (big > 0.6 && k >= 2 && k <= 4 ? 1 : 0), tenement, rows: rows && k < 5 || tenement, wealth };
}

export const palette = (style, k) => ({ walls: style.walls[k], roofs: (style.roofs || style.walls)[k] });
export { pick, lerp };
