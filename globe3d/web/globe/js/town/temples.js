// The places of worship of each faith, in the manner of their lands, and the palaces of the
// capitals. Each is written in its own frame (u, v metres about its middle, z up) at a scale of one
// (a parish church some forty metres long), and is given its whole block, scaled to fit it, so that it
// never stands in the houses round it. foot(kind) is the plan each takes at scale one.
import { pick } from './kit.js';

const STONE = ['#cfc8b8', '#bfb39e', '#a99a86', '#c4b8a4', '#d6cdb8'];
const SLATE = '#4b5058', LEAD = '#7c8284', COPPER = '#6fa08e', GOLD = '#d4a83a', WHITE = '#efebe2', RED = '#a8382a';

/** the kind of temple a faith builds in a style's lands */
export function templeKind(religion, styleId, lat, lon) {
  switch (religion) {
    case 'catholic': return styleId === 'mediterranean' || styleId === 'colonial' ? 'baroque' : 'gothic';
    case 'protestant': case 'reformed': case 'mormon': return 'steeple';
    case 'anglican': return 'steeple';
    case 'orthodox': return styleId === 'russian' ? 'onion' : 'byzantine';
    case 'coptic': case 'miaphysite': case 'nestorian': return lat > 37 && lon > 40 ? 'armenian' : 'byzantine';
    case 'sunni': case 'shiite': case 'ibadi': case 'druze': case 'yazidi':
      return styleId === 'ottoman' || styleId === 'balkan' ? 'ottomanMosque' : styleId === 'persian' ? 'persianMosque' : styleId === 'indic' ? 'mughalMosque'
        : styleId === 'sahel' || styleId === 'tribal' ? 'mudMosque' : styleId === 'malay' || styleId === 'seasian' ? 'tieredMosque' : styleId === 'chinese' ? 'hall' : 'arabMosque';
    case 'zoroastrian': return 'fireTemple';
    case 'hindu': case 'jain': return styleId === 'newar' ? 'nyatapola' : lat < 15.5 ? 'gopuram' : 'shikhara';
    case 'sikh': return 'gurdwara';
    case 'confucian': case 'taiping': return 'hall';
    case 'mahayana': return styleId === 'newar' ? 'nyatapola' : styleId === 'japanese' ? 'japanesePagoda' : styleId === 'tibetan' ? 'gompa' : 'pagoda';
    case 'shinto': return 'shrine';
    case 'theravada': return lon < 100 && lat > 15 ? 'zedi' : 'wat';
    case 'gelugpa': return 'gompa';
    case 'jewish': return 'synagogue';
    case 'tengri': case 'animist': case 'fetishist': return 'shrineHut';
    default: return styleId === 'arab' || styleId === 'persian' ? 'arabMosque' : 'gothic';
  }
}

/** the plan [along u, along v] of a temple at scale one, in metres */
export function foot(kind) {
  return {
    gothic: [72, 32], baroque: [64, 36], steeple: [46, 22], onion: [40, 40], byzantine: [34, 34], armenian: [24, 18],
    ottomanMosque: [64, 64], persianMosque: [70, 60], mughalMosque: [70, 42], arabMosque: [52, 52], mudMosque: [40, 34], tieredMosque: [30, 30],
    fireTemple: [20, 20], shikhara: [30, 22], gopuram: [60, 60], gurdwara: [30, 30], hall: [46, 40], pagoda: [44, 36], japanesePagoda: [40, 40],
    shrine: [30, 40], wat: [44, 26], zedi: [40, 40], gompa: [44, 34], synagogue: [30, 22], shrineHut: [14, 14], nyatapola: [26, 26],
  }[kind] || [40, 30];
}

/** builds a temple of a kind at the frame's middle, scaled by k */
export function temple(F, kind, k, R, year) {
  const put = (shape, u, v, z, sx, sy, sz, c, rot = 0) => F.put(shape, u * k, v * k, z * k, sx * k, sy * k, sz * k, c, rot);
  const stone = pick(R, STONE);
  switch (kind) {
    case 'gothic': {
      // nave and aisles, a transept, a choir's apse; two towers at the west front, a spire at the crossing
      put('box', 4, 0, 0, 56, 16, 24, stone); put('gable', 4, 0, 24, 57, 17, 9, SLATE);
      put('box', 4, 0, 0, 52, 30, 12, stone); put('shed', 4, 11, 12, 52, 8, 4, SLATE); put('shed', 4, -11, 12, 52, 8, 4, SLATE, Math.PI);
      put('box', 12, 0, 0, 12, 40, 22, stone); put('gable', 12, 0, 22, 41, 13, 8, SLATE, Math.PI / 2);
      put('cyl', 33, 0, 0, 16, 16, 20, stone);
      for (const v of [-9, 9]) { put('box', -27, v, 0, 12, 12, 52, stone); put('pyramid', -27, v, 52, 12, 12, 16, SLATE); }
      put('box', 12, 0, 24, 6, 6, 10, stone); put('cone', 12, 0, 34, 5, 5, 26, LEAD);
      break;
    }
    case 'baroque': {
      // a basilica under a dome on a drum, a front of two bell towers
      put('box', 6, 0, 0, 48, 22, 22, stone); put('gable', 6, 0, 22, 49, 23, 7, '#a85c44');
      put('box', 14, 0, 0, 14, 36, 20, stone);
      put('cyl', 14, 0, 22, 15, 15, 9, stone); put('dome', 14, 0, 31, 16, 16, 10, LEAD); put('cyl', 14, 0, 41, 3, 3, 5, stone); put('cone', 14, 0, 46, 3.4, 3.4, 4, GOLD);
      for (const v of [-11, 11]) { put('box', -22, v, 0, 10, 10, 36, stone); put('dome', -22, v, 36, 8, 8, 6, LEAD); }
      put('box', -22, 0, 0, 6, 14, 26, stone);
      break;
    }
    case 'steeple': {
      // a hall church under one tall spire (the Protestant north, the English and American towns)
      put('box', 4, 0, 0, 34, 16, 14, stone); put('gable', 4, 0, 14, 35, 17, 7, SLATE);
      put('box', -16, 0, 0, 9, 9, 28, stone); put('box', -16, 0, 28, 7, 7, 6, WHITE); put('cone', -16, 0, 34, 6.5, 6.5, 26, year > 1800 ? LEAD : SLATE);
      break;
    }
    case 'onion': {
      // the Russian church: a cube under five onion domes on drums, its bell tower to the west
      const wall = pick(R, [WHITE, '#f0e4c8', '#e8d0c0', '#f2e0a0']), dome = pick(R, [GOLD, '#3c6a9a', '#4c8a5a', GOLD, '#2c4a7a']);
      put('box', 4, 0, 0, 26, 26, 16, wall); put('box', 4, 0, 16, 26, 26, 1.2, '#6a8a74');
      put('cyl', 4, 0, 17, 9, 9, 7, wall); put('onion', 4, 0, 24, 10, 10, 11, dome); put('cone', 4, 0, 35, 0.8, 0.8, 4, GOLD);
      for (const [u, v] of [[-4, -8], [12, -8], [-4, 8], [12, 8]]) { put('cyl', u, v, 17, 4.5, 4.5, 4.5, wall); put('onion', u, v, 21.5, 5, 5, 6, dome); }
      put('box', -16, 0, 0, 8, 8, 24, wall); put('box', -16, 0, 24, 6, 6, 6, wall); put('pyramid', -16, 0, 30, 6.4, 6.4, 3, '#4c6a5a'); put('cyl', -16, 0, 33, 1.5, 1.5, 3, wall); put('onion', -16, 0, 36, 2.6, 2.6, 4, dome);
      break;
    }
    case 'byzantine': {
      // a cross-in-square under a low dome (the Balkans, Greece, the Levant's Christians)
      const wall = pick(R, ['#d8c8a8', '#e8dcc0', '#cdb48a']);
      put('box', 0, 0, 0, 28, 20, 11, wall); put('box', 0, 0, 0, 14, 32, 11, wall);
      put('gable', 0, 0, 11, 29, 21, 4, '#a85a40'); put('gable', 0, 0, 11, 33, 15, 4, '#a85a40', Math.PI / 2);
      put('cyl', 0, 0, 13, 9, 9, 5, wall); put('dome', 0, 0, 18, 9.4, 9.4, 4.5, '#a85a40');
      put('box', -18, 0, 0, 6, 6, 18, wall); put('pyramid', -18, 0, 18, 6.4, 6.4, 3, '#a85a40');
      break;
    }
    case 'armenian': {
      const wall = '#c8a888';
      put('box', 0, 0, 0, 20, 14, 12, wall); put('gable', 0, 0, 12, 21, 15, 3, wall);
      put('cyl', 0, 0, 13, 7, 7, 7, wall); put('cone', 0, 0, 20, 7.6, 7.6, 6, '#8a7a66');
      break;
    }
    case 'ottomanMosque': {
      // a great dome over a square prayer hall, half domes, a court, and pencil minarets
      const wall = pick(R, ['#e8dcc0', '#d8c8a8', '#efe6d4']), dome = '#8a9a9c';
      put('box', 8, 0, 0, 34, 34, 15, wall); put('cyl', 8, 0, 15, 26, 26, 4, wall); put('dome', 8, 0, 19, 28, 28, 12, dome);
      for (const [u, v] of [[-9, 0], [25, 0]]) put('dome', u, v, 15, 14, 14, 6, dome);
      for (const [u, v] of [[-4, -12], [20, -12], [-4, 12], [20, 12]]) put('dome', u, v, 15, 8, 8, 3.5, dome);
      put('box', -20, 0, 0, 22, 34, 7, wall);
      const n = R() < 0.4 ? 4 : 2;
      for (const [u, v] of [[-9, -17], [-9, 17], [25, -17], [25, 17]].slice(0, n)) {
        put('cyl', u, v, 0, 2.6, 2.6, 44, wall); put('cyl', u, v, 34, 3.6, 3.6, 1, wall); put('cone', u, v, 44, 2.8, 2.8, 9, '#6a7a7c');
      }
      break;
    }
    case 'persianMosque': {
      // a court with a great iwan on each side, a turquoise dome behind the qibla iwan, two minarets
      const wall = '#d8c098', tile = '#3c8a9a';
      put('box', 0, 0, 0, 64, 54, 9, wall);
      put('box', 22, 0, 0, 10, 24, 22, wall); put('box', 22, 0, 22, 10, 18, 1, tile);
      put('cyl', 32, 0, 0, 22, 22, 18, wall); put('dome', 32, 0, 18, 22, 22, 12, tile);
      put('box', -28, 0, 0, 8, 20, 16, wall);
      for (const v of [-8, 8]) { put('cyl', 18, v, 0, 3, 3, 36, wall); put('cyl', 18, v, 33, 3.8, 3.8, 1.2, tile); }
      break;
    }
    case 'mughalMosque': {
      // three bulbous domes over the prayer hall in red sandstone and white marble, minarets at the ends
      const red = '#b8603c', marble = WHITE;
      put('box', 10, 0, 0, 22, 60, 16, red);
      put('cyl', 10, 0, 16, 14, 14, 4, marble); put('onion', 10, 0, 20, 16, 16, 15, marble);
      for (const v of [-18, 18]) { put('cyl', 10, v, 16, 9, 9, 3, marble); put('onion', 10, v, 19, 10, 10, 10, marble); }
      put('box', -16, 0, 0, 30, 60, 3, red);
      for (const v of [-30, 30]) { put('cyl', 20, v, 0, 4, 4, 38, red); put('dome', 20, v, 38, 4.6, 4.6, 3, marble); }
      break;
    }
    case 'arabMosque': {
      // a hypostyle hall round a court, a square minaret (the Maghreb, Egypt, Arabia)
      const wall = pick(R, ['#e8dcc0', '#f1ece0', '#d8c8a0']);
      put('box', 0, 0, 0, 50, 50, 9, wall); put('box', 12, 0, 9, 26, 50, 1.2, wall);
      put('dome', 10, 0, 9, 10, 10, 6, pick(R, ['#7fa7b5', '#d8d0c0', '#6c9aa8']));
      put('box', -22, -22, 0, 7, 7, 32, wall); put('box', -22, -22, 32, 4, 4, 5, wall); put('dome', -22, -22, 37, 3.8, 3.8, 2.5, '#7fa7b5');
      break;
    }
    case 'mudMosque': {
      // the mud mosques of the Sahel: buttressed walls, towers bristling with the palm beams of their scaffolding
      const mud = '#b88a5a';
      put('box', 0, 0, 0, 38, 32, 9, mud);
      for (let i = 0; i < 3; i++) { put('box', 15, -10 + i * 10, 0, 6, 6, 17, mud); put('cone', 15, -10 + i * 10, 17, 4, 4, 3, mud); }
      for (let u = -16; u <= 16; u += 4) put('box', u, 16.5, 0, 1.4, 1.2, 10, mud);
      break;
    }
    case 'tieredMosque': {
      // the mosques of Java and Malaya: a square hall under a roof of three tiers
      put('box', 0, 0, 0, 24, 24, 5, '#e8dcc0');
      put('pyramid', 0, 0, 5, 30, 30, 4, '#6a4a32'); put('box', 0, 0, 9, 12, 12, 2, '#e8dcc0'); put('pyramid', 0, 0, 11, 18, 18, 3.5, '#6a4a32');
      put('box', 0, 0, 14.5, 6, 6, 1.5, '#e8dcc0'); put('pyramid', 0, 0, 16, 9, 9, 4, '#6a4a32');
      break;
    }
    case 'fireTemple': put('box', 0, 0, 0, 16, 16, 7, '#d8c8a8'); put('dome', 0, 0, 7, 10, 10, 5, '#c8b898'); break;
    case 'shikhara': {
      // a north Indian temple: its porch and hall, and the curved tower over the sanctum
      const st = pick(R, ['#c98f6a', '#d8b08a', '#e0d0b8', '#b87850']);
      put('box', 0, 0, 0, 28, 18, 2, st);
      put('box', 6, 0, 2, 12, 12, 7, st); put('pyramid', 6, 0, 9, 13, 13, 5, st);
      put('bell', -6, 0, 2, 12, 12, 26, st); put('pyramid', -6, 0, 2, 13, 13, 17, st); put('cone', -6, 0, 27, 2, 2, 3, GOLD);
      break;
    }
    case 'gopuram': {
      // a south Indian temple: a walled court and the stepped tower of its gate
      const st = '#d8c098';
      for (let q = 0; q < 4; q++) { const a = q * Math.PI / 2; put('box', -Math.sin(a) * 29, Math.cos(a) * 29, 0, 58, 2, 6, st, a); }
      for (let t = 0; t < 7; t++) put('box', -29, 0, t * 6, 18 - t * 1.8, 12 - t * 1.1, 6, st);
      put('gable', -29, 0, 42, 7, 5, 4, st);
      put('box', 6, 0, 0, 14, 14, 8, st); put('pyramid', 6, 0, 8, 14, 14, 10, st);
      break;
    }
    case 'nyatapola': {
      // the Newar temple of Nepal: tiers of roofs on a stepped plinth
      const brick = '#9c5a44', wood = '#4a3020', tile = '#8a4a38';
      for (let t = 0; t < 4; t++) put('box', 0, 0, t * 2, 24 - t * 3, 24 - t * 3, 2, '#b8a890');
      let w = 11, z = 8;
      for (let t = 0; t < 4; t++) { put('box', 0, 0, z, w, w, 3.4, t ? wood : brick); put('pyramid', 0, 0, z + 3.4, w * 1.8, w * 1.8, 2, tile); z += 5.4; w *= 0.78; }
      put('cone', 0, 0, z, 1.2, 1.2, 4, GOLD);
      break;
    }
    case 'gurdwara': put('box', 0, 0, 0, 24, 24, 10, WHITE); put('onion', 0, 0, 10, 12, 12, 12, GOLD); for (const [u, v] of [[-10, -10], [10, -10], [-10, 10], [10, 10]]) put('onion', u, v, 10, 3, 3, 4, GOLD); break;
    case 'hall': {
      // a Chinese temple: a gate, a court and a great hall under a double hipped roof of glazed tile
      const red = pick(R, ['#a33a2a', '#8c3a2c', '#b04a32']), tile = pick(R, ['#3e3f45', '#c8a040', '#2e5a4a']);
      put('box', 0, 0, 0, 44, 38, 1.5, '#c8c0b0');
      put('box', 8, 0, 1.5, 22, 16, 8, red); put('hip', 8, 0, 9.5, 30, 22, 4, tile); put('box', 8, 0, 13.5, 16, 10, 2.5, red); put('hip', 8, 0, 16, 22, 14, 3.5, tile);
      put('box', -16, 0, 1.5, 6, 14, 6, red); put('hip', -16, 0, 7.5, 9, 18, 2.5, tile);
      break;
    }
    case 'pagoda': {
      const red = pick(R, ['#a33a2a', '#8c3a2c', '#b04a32']), tile = '#3e3f45';
      put('box', 12, 0, 0, 20, 14, 7, red); put('hip', 12, 0, 7, 26, 20, 4, pick(R, ['#3e3f45', '#c8a040']));
      let w = 11;
      for (let t = 0; t < 7; t++) { put('box', -12, 0, t * 6, w, w, 4.4, '#d8d0c0'); put('pyramid', -12, 0, t * 6 + 4.2, w * 1.6, w * 1.6, 1.8, tile); w *= 0.88; }
      put('cone', -12, 0, 42, 1, 1, 5, GOLD);
      break;
    }
    case 'japanesePagoda': {
      const tile = '#3b3d42', wood = '#8c3a2c';
      put('box', 10, 0, 0, 18, 14, 6, wood); put('gable', 10, 0, 6, 22, 18, 5, tile);
      let w = 9;
      for (let t = 0; t < 5; t++) { put('box', -10, 0, t * 6, w, w, 4, wood); put('pyramid', -10, 0, t * 6 + 3.8, w * 2, w * 2, 1.6, tile); w *= 0.9; }
      put('cone', -10, 0, 30, 0.8, 0.8, 8, '#5a5a5a');
      break;
    }
    case 'shrine': {
      put('box', 0, 6, 0, 14, 10, 5, '#b8a080'); put('gable', 0, 6, 5, 18, 14, 4.5, '#3b3d42');
      for (const u of [-3, 3]) put('cyl', u, -14, 0, 0.9, 0.9, 7, RED);
      put('box', 0, -14, 6.4, 10, 0.9, 0.7, RED); put('box', 0, -14, 7.2, 12, 1.1, 0.5, '#2a2a2a');
      break;
    }
    case 'wat': {
      // a Siamese temple hall: steep roofs in three tiers, finials, a stupa behind
      put('box', 0, 0, 0, 34, 16, 2, WHITE); put('box', 0, 0, 2, 30, 13, 6, WHITE);
      put('gable', 0, 0, 8, 34, 17, 8, '#a83a2a'); put('gable', 0, 0, 12, 24, 13, 7, '#2e6a4a');
      put('bell', -22, 0, 0, 10, 10, 24, WHITE); put('cone', -22, 0, 23, 1, 1, 6, GOLD);
      break;
    }
    case 'zedi': put('box', 0, 0, 0, 36, 36, 3, '#c8b898'); put('box', 0, 0, 3, 28, 28, 3, '#c8b898'); put('bell', 0, 0, 6, 24, 24, 40, GOLD); break;
    case 'gompa': {
      // a Tibetan monastery hall: white walls battered inward, a band of red beneath the roof, gilt roofs
      put('box', 0, 0, 0, 40, 36, 14, WHITE); put('box', 0, 0, 14, 36, 30, 2.4, '#7a2a20');
      put('box', 0, 0, 16.4, 34, 28, 0.6, '#3a3632'); put('pyramid', 0, 0, 17, 14, 14, 5, GOLD);
      put('bell', -24, 0, 0, 10, 10, 14, WHITE);
      break;
    }
    case 'synagogue': {
      // the synagogues of the century: from plain halls to the Moorish revival of the 1850s, twin towers and domes
      put('box', 0, 0, 0, 26, 18, 14, pick(R, ['#c8b8a0', '#d8b8a0', '#b8a088']));
      if (year > 1850) for (const v of [-7, 7]) { put('box', -12, v, 0, 5, 5, 22, '#c8a080'); put('onion', -12, v, 22, 4, 4, 5, COPPER); }
      put('dome', 2, 0, 14, 10, 10, 6, COPPER);
      break;
    }
    case 'shrineHut': put('cyl', 0, 0, 0, 10, 10, 3, '#8a6a48'); put('cone', 0, 0, 3, 13, 13, 6, '#a8905a'); break;
    default: put('box', 0, 0, 0, 30, 20, 12, stone); put('gable', 0, 0, 12, 31, 21, 5, SLATE);
  }
}

/** the palace of a capital, in the manner of its lands, fitted to a block of w x h metres */
export function palace(F, styleId, w, h, R, year) {
  const k = Math.min(w / 120, h / 90, 2.2);
  const put = (shape, u, v, z, sx, sy, sz, c, rot = 0) => F.put(shape, u * k, v * k, z * k, sx * k, sy * k, sz * k, c, rot);
  if (styleId === 'chinese' || styleId === 'korean') {
    const red = '#a33a2a', gold = styleId === 'chinese' ? '#d0a440' : '#3e3f45';
    put('box', 0, 0, 0, 110, 80, 2.5, '#c8c0b0');
    put('box', 0, 10, 2.5, 60, 26, 12, red); put('hip', 0, 10, 14.5, 74, 38, 6, gold); put('box', 0, 10, 20.5, 46, 18, 4, red); put('hip', 0, 10, 24.5, 56, 26, 5, gold);
    for (const u of [-44, 44]) { put('box', u, -10, 2.5, 18, 40, 8, red); put('hip', u, -10, 10.5, 24, 46, 4, gold); }
    for (let q = 0; q < 4; q++) { const a = q * Math.PI / 2, off = q % 2 ? 55 : 40; put('box', -Math.sin(a) * off, Math.cos(a) * off, 0, q % 2 ? 80 : 110, 3, 7, red, a); }
  } else if (styleId === 'japanese') {
    // a castle keep on its stone base
    put('box', 0, 0, 0, 60, 44, 14, '#8a8478');
    let ww = 36, dd = 26, z = 14;
    for (let t = 0; t < 4; t++) { put('box', 0, 0, z, ww, dd, 6, WHITE); put('hip', 0, 0, z + 6, ww * 1.25, dd * 1.25, 4, '#3b3d42'); z += 9; ww *= 0.8; dd *= 0.8; }
  } else if (styleId === 'newar') {
    // a durbar of the Newars: wings of brick round two courtyards under tiled roofs, a tower of four
    // storeys, and the temple of the royal goddess, its three gilded roofs on a plinth of four steps
    const brick = '#9a4632', tile = '#5e4436', gilt = '#c29a48';
    const wing = (u, v, len, d, rot) => { put('box', u, v, 0, len, d, 6.5, brick, rot); put('hip', u, v, 6.5, len + 2, d + 3, 2.2, tile, rot); };
    for (const [cu, cv, cw, cd] of [[-28, 12, 52, 46], [26, 16, 40, 38]]) {
      wing(cu, cv + cd / 2 - 4, cw, 8, 0); wing(cu, cv - cd / 2 + 4, cw, 8, 0);
      wing(cu - cw / 2 + 4, cv, cd - 16, 8, Math.PI / 2); wing(cu + cw / 2 - 4, cv, cd - 16, 8, Math.PI / 2);
    }
    let tw = 13, tz = 0;
    for (let q = 0; q < 4; q++) {
      const th = q ? 3 : 6;
      put('box', 32, -24, tz, tw, tw, th, brick); put('pyramid', 32, -24, tz + th, tw + 5, tw + 5, 1.8, tile);
      tz += th + 1.1; tw *= 0.8;
    }
    put('cone', 32, -24, tz + 0.4, 0.8, 0.8, 1.8, gilt);
    for (let q = 0; q < 4; q++) put('box', -30, -32, q * 1.6, 26 - q * 4, 26 - q * 4, 1.6, '#b8a890');
    let w2 = 9, z2 = 6.4;
    for (let q = 0; q < 3; q++) {
      const th = q ? 2.2 : 3.5;
      put('box', -30, -32, z2, w2, w2, th, brick); z2 += th; put('pyramid', -30, -32, z2, w2 + 6, w2 + 6, 1.6, gilt); z2 += 1; w2 *= 0.78;
    }
    put('cone', -30, -32, z2 + 0.6, 0.7, 0.7, 2.2, gilt);
  } else if (styleId === 'tibetan') {
    // a palace-fortress: battered walls whitewashed, the red upper storeys of the inner palace, gilt roofs
    put('box', 0, 0, 0, 100, 60, 10, WHITE); put('box', 0, 0, 10, 86, 50, 8, WHITE);
    for (const [u, v] of [[-50, -30], [50, -30], [-50, 30], [50, 30]]) put('box', u, v, 0, 12, 12, 16, WHITE);
    put('box', 0, 0, 18, 46, 30, 8, '#8c2a2a'); put('box', 0, 0, 26, 47, 31, 0.8, '#3a2a22');
    for (const u of [-14, 14]) put('pyramid', u, 0, 26.8, 10, 10, 4, '#d0a440');
  } else if (styleId === 'indic' || styleId === 'persian' || styleId === 'arab' || styleId === 'levant' || styleId === 'ottoman' || styleId === 'sahel') {
    const wall = styleId === 'indic' ? '#b8603c' : '#e0d0b0';
    put('box', 0, 0, 0, 100, 70, 15, wall); put('box', 0, 0, 15, 100, 70, 1, wall);
    for (const u of [-24, 24]) put('dome', u, 0, 16, 22, 22, 15, WHITE);
    for (const [u, v] of [[-50, -35], [50, -35], [-50, 35], [50, 35]]) { put('cyl', u, v, 0, 9, 9, 24, wall); put('dome', u, v, 24, 10, 10, 7, WHITE); }
  } else if (styleId === 'tribal' || styleId === 'steppe') {
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; put('cyl', Math.cos(a) * 26, Math.sin(a) * 26, 0, 14, 14, 4, '#8a6a48'); put('cone', Math.cos(a) * 26, Math.sin(a) * 26, 4, 17, 17, 9, '#a8905a'); }
    put('cyl', 0, 0, 0, 22, 22, 5, '#8a6a48'); put('cone', 0, 0, 5, 27, 27, 13, '#a8905a');
  } else {
    // a European palace: a main block with a dome over the middle, two wings forward round its court
    const wall = styleId === 'russian' ? pick(R, ['#e8d090', '#f0e4c8', '#d8e0d0']) : pick(R, ['#e2d8c2', '#d8c8a8', '#efe6d4']), roofC = styleId === 'russian' ? '#5e7d6e' : SLATE;
    put('box', 0, 20, 0, 116, 28, 20, wall); put('hip', 0, 20, 20, 118, 30, 7, roofC);
    for (const u of [-48, 48]) { put('box', u, -12, 0, 20, 40, 20, wall); put('hip', u, -12, 20, 22, 42, 7, roofC); }
    put('cyl', 0, 20, 20, 18, 18, 8, wall); put('dome', 0, 20, 28, 20, 20, 14, roofC);
    put('box', 0, 5, 0, 30, 4, 18, '#f0e8d8');
  }
}
