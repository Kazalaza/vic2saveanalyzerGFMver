// The factories of the save, each in the manner of its trade and grown with its level: a textile mill
// of many storeys and windows, a steel works of blast furnaces and sheds, the bottle kilns of a cement
// or glass works, a saw mill and its timber yard, a distillery's kilns, a chemical works, an arsenal
// within its wall, a shipyard's slips on the water, and from the 1880s the great sawtooth-roofed halls
// of the new industries. A higher level adds buildings and chimneys: a works of level one is a single
// mill; of level six, a district of its own. Written in a frame about the works' middle (u, v metres).
import { pick } from './kit.js';

const BRICK = ['#8a4b3a', '#7a4a3c', '#8c5a44', '#93553f', '#7e4636'], SOOT = ['#5e5048', '#6e5d52', '#4e4640'];
const SLATE = '#4b5058', IRON = '#4a4e54', ROOFS = ['#5a5550', '#4e4a46', '#62605c'];

/** the family of works a building belongs to */
export function worksKind(building, good) {
  const b = (building || '') + ' ' + (good || '');
  if (/shipyard|clipper|steamer|convoy/.test(b)) return 'shipyard';
  if (/steel|iron/.test(b)) return 'steel';
  if (/cement/.test(b)) return 'kilns';
  if (/glass/.test(b)) return 'glass';
  if (/lumber|timber/.test(b)) return 'sawmill';
  if (/textile|fabric|cloth|cotton|wool|silk/.test(b)) return 'mill';
  if (/liquor|distill|winery|wine|brew|beer/.test(b)) return 'distillery';
  if (/fertili|explosive|dye|chemical|sulphur/.test(b)) return 'chemical';
  if (/small_arms|artillery|ammunition|arms/.test(b)) return 'arsenal';
  if (/fuel|refinery|oil/.test(b)) return 'refinery';
  if (/machine|electric|telephone|radio|automobile|aeroplane|engine/.test(b)) return 'hall';
  if (/canned|cannery|food|sugar|tea|coffee|tobacco/.test(b)) return 'sheds';
  if (/paper/.test(b)) return 'paper';
  return 'workshop';
}

/** the radius (metres) a works of a kind and level takes */
export function worksRadius(kind, level) {
  const base = { shipyard: 140, steel: 150, kilns: 90, glass: 80, sawmill: 90, mill: 90, distillery: 70, chemical: 100, arsenal: 130, refinery: 120, hall: 110, sheds: 80, paper: 80, workshop: 60 }[kind] || 70;
  return base * (0.75 + 0.25 * Math.sqrt(Math.max(1, level)));
}

/**
 * Builds a works in frame F (its middle at 0, 0; the river or the sea, for a shipyard, toward +v).
 * Returns the chimney tops (for their smoke) as [u, v, z].
 */
export function works(F, kind, level, R, year, idle) {
  const L = Math.max(1, Math.min(8, level));
  const brick = pick(R, BRICK), stacks = [];
  const late = year >= 1885;
  const chimney = (u, v, h) => { F.put('cyl', u, v, 0, 5, 5, h, pick(R, ['#7a3e30', '#6a3a2e', '#5a3a30'])); F.put('cyl', u, v, h, 5.6, 5.6, 1.2, '#2a2422'); stacks.push([u, v, h + 1.2]); };
  const stackH = (36 + R() * 18) * (1 + 0.4 * Math.max(0, Math.min(1, (year - 1860) / 50)));
  // the buildings of the complex: one more for each level, laid out in a row of bays
  const n = Math.max(1, Math.round(1 + (L - 1) * 0.8));
  const cols = Math.ceil(Math.sqrt(n)), rows = Math.ceil(n / cols);
  const r = worksRadius(kind, L);
  const cell = r * 1.25 / Math.max(cols, rows);
  for (let q = 0; q < n; q++) {
    const i = q % cols, j = Math.floor(q / cols);
    const u = (i - (cols - 1) / 2) * cell, v = (j - (rows - 1) / 2) * cell;
    const w = cell * 0.82, d = cell * 0.62;
    switch (kind) {
      case 'mill': {
        // a mill of five or six storeys, long, with its engine house and stair tower
        const s = 4 + (L > 3 ? 2 : R() < 0.5 ? 1 : 0), h = s * 4.2;
        F.put('box', u, v, 0, w, d * 0.55, h, brick); F.put('gable', u, v, h, w * 1.01, d * 0.57, 4, SLATE);
        F.put('box', u + w * 0.5, v, 0, 6, 6, h + 6, brick); F.put('pyramid', u + w * 0.5, v, h + 6, 6.5, 6.5, 3, SLATE);
        F.put('box', u - w * 0.45, v + d * 0.4, 0, 12, 10, 12, brick); F.put('gable', u - w * 0.45, v + d * 0.4, 12, 12.4, 10.4, 3, SLATE);
        if (q === 0 || q % 2 === 1) chimney(u - w * 0.45, v + d * 0.62, stackH);
        break;
      }
      case 'steel': {
        // blast furnaces, their stoves, the casting house and the rolling mill's long shed
        if (q % 2 === 0) {
          for (let k = 0; k < 2; k++) { F.put('cyl', u - w * 0.2 + k * 14, v, 0, 9, 9, 22, IRON); F.put('cyl', u - w * 0.2 + k * 14, v, 22, 5, 5, 8, '#3a3a3c'); }
          for (let k = 0; k < 3; k++) F.put('cyl', u + w * 0.25, v - 10 + k * 10, 0, 7, 7, 26, '#6a5a4a');
          F.put('box', u, v + d * 0.3, 0, w * 0.7, 14, 9, brick); F.put('gable', u, v + d * 0.3, 9, w * 0.72, 14.5, 4, ROOFS[0]);
          chimney(u + w * 0.42, v + d * 0.35, stackH);
        } else {
          F.put('box', u, v, 0, w, d * 0.5, 14, brick); F.put('gable', u, v, 14, w * 1.01, d * 0.52, 6, ROOFS[1]);
          chimney(u - w * 0.4, v + d * 0.32, stackH * 0.9);
        }
        break;
      }
      case 'kilns': case 'glass': {
        // the bottle kilns (and the glass cones) between their sheds
        const cone = kind === 'glass';
        for (let k = 0; k < (cone ? 1 : 3); k++) {
          const ku = u - w * 0.3 + k * w * 0.3;
          F.put('cyl', ku, v, 0, cone ? 20 : 10, cone ? 20 : 10, cone ? 6 : 8, brick);
          F.put('cone', ku, v, cone ? 6 : 8, cone ? 20 : 10, cone ? 20 : 10, cone ? 26 : 10, brick);
          stacks.push([ku, v, cone ? 30 : 17]);
        }
        F.put('box', u, v + d * 0.35, 0, w * 0.9, 10, 7, brick); F.put('gable', u, v + d * 0.35, 7, w * 0.92, 10.5, 3, SLATE);
        if (kind === 'kilns' && late) { F.put('cyl', u + w * 0.42, v - d * 0.2, 0, 8, 8, 18, '#a8a49c'); F.put('cyl', u + w * 0.3, v - d * 0.2, 0, 8, 8, 18, '#a8a49c'); }
        break;
      }
      case 'sawmill': {
        // the mill shed on the water, its stacks of sawn timber, the piles of logs
        F.put('box', u, v, 0, w * 0.6, d * 0.4, 8, '#6a5038'); F.put('gable', u, v, 8, w * 0.62, d * 0.42, 3.5, '#4e4a46');
        for (let k = 0; k < 6; k++) F.put('box', u - w * 0.4 + (k % 3) * 9, v + d * 0.3 + Math.floor(k / 3) * 7, 0, 7, 5, 2.4 + R() * 1.5, pick(R, ['#c8a878', '#b8986a', '#d0b080']));
        for (let k = 0; k < 4; k++) F.put('box', u + w * 0.3, v - d * 0.3 + k * 1.3, 0, 10, 1.2, 1.2 + (k % 2) * 1.1, '#7a5a3a');
        if (q === 0) chimney(u - w * 0.3, v - d * 0.2, stackH * 0.6);
        break;
      }
      case 'distillery': {
        // warehouses of stone, the malt kilns under their pagoda roofs
        F.put('box', u, v, 0, w * 0.8, d * 0.45, 12, pick(R, ['#c8bfae', '#b8ad98', brick])); F.put('gable', u, v, 12, w * 0.82, d * 0.47, 4, SLATE);
        F.put('box', u + w * 0.3, v + d * 0.32, 0, 9, 9, 13, brick); F.put('pyramid', u + w * 0.3, v + d * 0.32, 13, 9, 9, 7, SLATE); F.put('box', u + w * 0.3, v + d * 0.32, 20, 2, 2, 3, SLATE);
        if (q === 0) chimney(u - w * 0.35, v + d * 0.3, stackH * 0.75);
        break;
      }
      case 'chemical': case 'refinery': {
        // sheds, towers and round tanks
        F.put('box', u, v, 0, w * 0.6, d * 0.4, 10, brick); F.put('gable', u, v, 10, w * 0.62, d * 0.42, 4, ROOFS[2]);
        for (let k = 0; k < (kind === 'refinery' ? 4 : 2); k++) F.put('cyl', u + w * 0.35 - (k % 2) * 16, v - d * 0.3 + Math.floor(k / 2) * 16, 0, 13, 13, 9, '#8a8a84');
        if (kind === 'refinery') { F.put('cyl', u - w * 0.3, v + d * 0.3, 0, 4, 4, 30, IRON); stacks.push([u - w * 0.3, v + d * 0.3, 30]); }
        else chimney(u - w * 0.35, v + d * 0.32, stackH);
        break;
      }
      case 'arsenal': {
        // long workshops and stores behind a wall
        for (let k = 0; k < 2; k++) { F.put('box', u, v - d * 0.2 + k * d * 0.4, 0, w * 0.9, d * 0.22, 9, brick); F.put('gable', u, v - d * 0.2 + k * d * 0.4, 9, w * 0.92, d * 0.24, 3.5, SLATE); }
        if (q === 0) chimney(u + w * 0.45, v, stackH * 0.8);
        break;
      }
      case 'hall': {
        // the halls of the new industries: sawtooth roofs facing north, an office block in front
        const h = 10;
        F.put('box', u, v, 0, w, d * 0.7, h, late ? pick(R, ['#a07060', brick]) : brick);
        const teeth = Math.max(3, Math.round(w / 12));
        for (let k = 0; k < teeth; k++) F.put('shed', u - w / 2 + (k + 0.5) * w / teeth, v, h, w / teeth, d * 0.7, 4, late ? '#7a8a90' : ROOFS[0], Math.PI / 2);
        F.put('box', u, v - d * 0.42, 0, w * 0.6, 10, 12, '#c8bfae');
        if (q % 2 === 0) chimney(u + w * 0.45, v + d * 0.3, stackH);
        break;
      }
      case 'shipyard': {
        // the slipways running down into the water (toward +v), a ship in frame on one, the sheds and the sheer legs
        for (let k = 0; k < 2; k++) {
          const su = u - w * 0.25 + k * w * 0.5;
          F.put('box', su, v + d * 0.1, 0, 14, d * 0.9, 1.2, '#8a7a66');
          if (R() < 0.7) { F.put('box', su, v + d * 0.1, 1.2, 10, d * 0.6, 7, '#5a4a3c'); }
        }
        F.put('box', u, v - d * 0.42, 0, w * 0.9, 16, 12, brick); F.put('gable', u, v - d * 0.42, 12, w * 0.92, 16.5, 4.5, SLATE);
        F.put('box', u + w * 0.45, v + d * 0.45, 0, 1.5, 1.5, 34, IRON);
        if (q === 0) chimney(u - w * 0.45, v - d * 0.42, stackH * 0.7);
        break;
      }
      case 'paper': case 'sheds': default: {
        F.put('box', u, v, 0, w * 0.85, d * 0.5, 9 + R() * 3, brick); F.put('gable', u, v, 11, w * 0.86, d * 0.52, 3.5, pick(R, ROOFS));
        F.put('box', u + w * 0.3, v + d * 0.35, 0, w * 0.3, d * 0.25, 7, brick);
        if (q === 0) chimney(u - w * 0.38, v + d * 0.3, stackH * 0.85);
      }
    }
  }
  // the yard's wall and its gate
  const half = r * 0.82;
  for (let q = 0; q < 4; q++) {
    const a = q * Math.PI / 2;
    F.put('box', -Math.sin(a) * half, Math.cos(a) * half, 0, half * 2, 0.7, 2.6, '#7a6a5a', a);
  }
  return idle ? [] : stacks;
}

export const WORKS_NAMES = {
  mill: 'Textile mill', steel: 'Steel works', kilns: 'Cement works', glass: 'Glassworks', sawmill: 'Saw mill', distillery: 'Distillery',
  chemical: 'Chemical works', arsenal: 'Arsenal', refinery: 'Refinery', hall: 'Works', shipyard: 'Shipyard', sheds: 'Works', paper: 'Paper mill', workshop: 'Works',
};
