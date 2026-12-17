/* The .vic2globe file: gzip JSON (see globe_export.py).  Ownership is shipped as one delta per save; replay them once. */
export async function readDoc(file) {
  const stream = file.stream().pipeThrough(new DecompressionStream('gzip'));
  const doc = JSON.parse(await new Response(stream).text());
  if (doc.format !== 'vic2globe') throw new Error('this is not a .vic2globe file');
  if (doc.version > 2) throw new Error('this file is newer than this viewer understands');
  return doc;
}

export function ownerTables(map) {
  const out = {};
  let cur = new Map();
  for (const step of map.owners) {
    if (step.base) cur = new Map();
    if (step.clear) for (const p of step.clear.split(',')) cur.delete(+p);
    if (step.set) for (const pair of step.set.split(',')) { const c = pair.indexOf(':'); cur.set(+pair.slice(0, c), +pair.slice(c + 1)); }
    const occ = new Map();
    if (step.occ) for (const pair of step.occ.split(',')) { const c = pair.indexOf(':'); occ.set(+pair.slice(0, c), +pair.slice(c + 1)); }
    out[step.date] = {own: new Map(cur), occ};
  }
  return out;
}

/** a country's colour on a date: the mod gives some governments a colour of their own */
export function colourOf(map, tag, date) {
  const g = map.govColours && map.govColours[date];
  return (g && g[tag]) || map.colours[tag] || '#808080';
}
