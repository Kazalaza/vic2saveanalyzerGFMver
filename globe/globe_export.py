#!/usr/bin/env python3
"""Write the data file the Vic2 globe app opens (.vic2globe) from a finished report.

    python3 globe_export.py report.html out.vic2globe [--fit fit.json]

The report already carries everything the globe needs, packed as base64 gzip JSON in `const PACKED`
(or in the file named by PACKED_URL, with --split).  This script lifts the map's part out of it, so it needs
nothing of the analyzer's internals and can be called from the analyzer later on the same data.

The file is gzip-compressed JSON ("vic2globe", version 2):

  dates        the saves' dates, in order
  map          w, h        the province raster's size
               runs        the raster, run-length coded: "id.len id id.len ..." (base 36), row by row
               tags        country tags; owners/capitals/subjects refer to them by index
               colours     tag -> #rrggbb;  govColours  date -> tag -> colour for those that differ
               sea         ids of the sea provinces
               owners      deltas, one per date: {date, base, set:"pid:tagidx,..", clear:"pid,..", occ:"pid:tagidx,.."}
               capitals    date -> tag -> province id;  subjects  date -> [[overlord, subject, kind], ...]  (tag indices)
               cities      province id -> [x, y] in map pixels;  spots  likewise (inland label points)
               names       province id -> name
               townLL      province id -> [lon, lat] of the real town (towns.json, the map's own, optional)
  tagNames     tag -> name;  nameHistory  as the report has it
  layers       the data behind the map modes (version 2):  pids = every province id that appears; words / cultureColours /
               cultureNames / religionNames = what culture and religion numbers mean; regions = province -> state;
               f = date -> {cw, rw, pop, lit, cs, rs, rail, fort, fac, made, out}: one number per province in `pids`,
               each coded as the change since the previous date (the first date as it is).  pop is pops (x4 = people),
               lit / cs / rs are percentages (literacy, share of the leading culture / religion); rail, fort, fac are levels
               (fac is the state's factory levels); made / out are the province's and its state's factories' daily
               output, as round(ln(1+x)*OUT_Q) -- plenty for a colour ramp.
  fit          how the map's pixels sit on the real Earth: lat0, lat1, lon, proj (1 = Mercator rows) and `warp`,
               a table of nudges (ww x wh cells, two values each, in fractions of the map) = int16 / q, delta-coded along
               each row, zlib, base64.  The fit belongs to the MAP, not to the save: every save of one mod shares it.
               Without --fit the file has none and the app falls back to a plain even projection.
"""
import argparse, base64, gzip, json, re, sys, time, zlib
from pathlib import Path

import numpy as np

POP_SCALE = 4          # one Victoria II pop stands for this many people (the report's own constant)
OUT_Q = 48             # output is stored as round(ln(1+x) * OUT_Q)


def load_report(path):
    text = Path(path).read_text(encoding='utf-8')
    m = re.search(r'const PACKED = "([^"]*)";', text)
    packed = m.group(1) if m else ''
    if packed:
        raw = gzip.decompress(base64.b64decode(packed))
    else:
        u = re.search(r'const PACKED_URL = "([^"]*)";', text)
        if not u or not u.group(1):
            sys.exit('this does not look like a report: no packed data in it')
        raw = gzip.decompress((Path(path).parent / u.group(1)).read_bytes())
    return json.loads(raw)


def pack_warp(raw, q=32768):
    w = np.frombuffer(base64.b64decode(raw['f32']), dtype='<f4').reshape(raw['wh'], raw['ww'], 2)
    qv = np.clip(np.round(w * q), -32768, 32767).astype('<i2')
    d = qv.copy()
    d[:, 1:, :] = qv[:, 1:, :] - qv[:, :-1, :]
    return {'lat0': raw['lat0'], 'lat1': raw['lat1'], 'lon': raw['lon'], 'proj': raw['proj'],
            'ww': raw['ww'], 'wh': raw['wh'], 'q': q,
            'warp': base64.b64encode(zlib.compress(d.astype('<i2').tobytes(), 9)).decode('ascii')}


def pack_layers(d):
    """the province layers of every save as columns aligned to one list of province ids, delta-coded by date"""
    M = d['map']
    PL, PE, PO = M.get('provinceLayers') or {}, M.get('provinceExtra') or {}, M.get('provinceOutput') or {}
    ids = set()
    for src, stride in ((PL, 5), (PE, 4), (PO, 3)):
        for flat in src.values():
            ids.update(flat[i] for i in range(0, len(flat), stride))
    pids = sorted(ids)
    if not pids:
        return None
    at = {p: i for i, p in enumerate(pids)}
    P = len(pids)
    names = ('cw', 'rw', 'pop', 'lit', 'cs', 'rs', 'rail', 'fort', 'fac', 'made', 'out')
    prev = {n: np.zeros(P, dtype=np.int64) for n in names}
    f = {}
    for date in d['dates']:
        cur = {n: np.zeros(P, dtype=np.int64) for n in names}
        fl = PL.get(date)
        if fl:
            a = np.asarray(fl, dtype=np.int64).reshape(-1, 5)
            ix = np.fromiter((at[p] for p in a[:, 0]), dtype=np.int64, count=len(a))
            low = a[:, 4]
            cur['cw'][ix] = a[:, 1]; cur['rw'][ix] = a[:, 2]; cur['pop'][ix] = a[:, 3]
            cur['lit'][ix] = np.round(((low >> 20) & 1023) / 10.0)
            cur['cs'][ix] = np.round(((low >> 10) & 1023) / 10.0)
            cur['rs'][ix] = np.round((low & 1023) / 10.0)
        fx = PE.get(date)
        if fx:
            a = np.asarray(fx, dtype=np.int64).reshape(-1, 4)
            ix = np.fromiter((at[p] for p in a[:, 0]), dtype=np.int64, count=len(a))
            cur['rail'][ix] = a[:, 1]; cur['fort'][ix] = a[:, 2]; cur['fac'][ix] = a[:, 3]
        fo = PO.get(date)
        if fo:
            a = np.asarray(fo, dtype=np.int64).reshape(-1, 3)
            ix = np.fromiter((at[p] for p in a[:, 0]), dtype=np.int64, count=len(a))
            cur['made'][ix] = np.round(np.log1p(a[:, 1] / 100.0) * OUT_Q)
            cur['out'][ix] = np.round(np.log1p(a[:, 2] / 100.0) * OUT_Q)
        f[date] = {n: (cur[n] - prev[n]).tolist() for n in names}
        prev = cur
    return {'pids': pids, 'words': M.get('layerWords', []), 'cultureColours': M.get('cultureColours', {}),
            'cultureNames': d.get('cultureNames', {}), 'religionNames': d.get('names', {}),
            'regions': M.get('provinceRegions', {}), 'stateNames': M.get('stateNames', {}), 'f': f}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('report', help='the finished report .html (the full path, or a path relative to where you run this)')
    ap.add_argument('out', nargs='?', help='the .vic2globe file to write (default: next to the report, same name)')
    ap.add_argument('--fit', help='fit.json, the map-to-Earth fit (default: the fit.json next to this script)')
    ap.add_argument('--towns', help='towns.json, where the map\'s towns really stand (default: the towns.json next to this script, if any)')
    a = ap.parse_args()
    t0 = time.time()
    here = Path(__file__).resolve().parent
    if not Path(a.report).is_file():
        sys.exit('Cannot find the report: %s\n(run from: %s)\nGive the real path of the report .html your analyzer made, e.g.\n  python globe_export.py "C:\\path\\to\\my_report.html"'
                 % (a.report, Path.cwd()))
    if not a.out: a.out = str(Path(a.report).with_suffix('.vic2globe'))
    if not a.fit and (here / 'fit.json').is_file(): a.fit = str(here / 'fit.json')
    if a.fit and not Path(a.fit).is_file(): sys.exit('Cannot find the fit file: ' + a.fit)
    if not a.towns and (here / 'towns.json').is_file(): a.towns = str(here / 'towns.json')
    if a.towns and not Path(a.towns).is_file(): sys.exit('Cannot find the towns file: ' + a.towns)
    d = load_report(a.report)
    M = d['map']
    keep = ['w', 'h', 'runs', 'tags', 'colours', 'govColours', 'sea', 'owners', 'capitals', 'subjects', 'cities', 'spots', 'names']
    keep += [k for k in ('provinceNameChanges', 'stateNameChanges') if k in M]      # GFM renames provinces and states by who holds them
    doc = {'format': 'vic2globe', 'version': 2, 'made': time.strftime('%Y-%m-%d'),
           'dates': d['dates'], 'map': {k: M[k] for k in keep},
           'tagNames': d.get('tagNames', {}), 'nameHistory': d.get('nameHistory', {}), 'layers': pack_layers(d)}
    if a.fit:
        doc['fit'] = pack_warp(json.loads(Path(a.fit).read_text()))
    if a.towns:                                                                      # the real places of the towns, [lon, lat] by province id
        T = json.loads(Path(a.towns).read_text())
        doc['map']['townLL'] = {k: v[:2] for k, v in T.items() if k in M['cities']}
    else:
        print('note: towns.json was not found next to this script, so the file has no real town places; the viewer then uses its built-in table for this map.')
    blob = gzip.compress(json.dumps(doc, separators=(',', ':'), ensure_ascii=False).encode('utf-8'), 9)
    Path(a.out).write_bytes(blob)
    print('wrote %s: %.2f MB (%d dates, %d provinces with a city, layers %s, fit %s, real town places %s) in %.1f s'
          % (a.out, len(blob) / 1e6, len(doc['dates']), len(M['cities']), 'yes' if doc['layers'] else 'no', 'yes' if a.fit else 'no',
             len(doc['map'].get('townLL', {})) or 'no', time.time() - t0))


if __name__ == '__main__':
    main()
