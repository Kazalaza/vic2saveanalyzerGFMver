#!/usr/bin/env python3
"""Builds the gazetteer the globe uses to pin the inland of the map to the Earth (GLOBE_GAZ in template.py).

  places   name -> real positions of towns and cities of that name (Natural Earth populated places, all Latin-script
           name variants; plus GeoNames cities whose name occurs among the report's province names)
  regions  name -> position and area of real states / provinces / countries of that name (Natural Earth admin-1, admin-0),
           only for names the report uses

The globe turns names into keys the same way nameKey() in globe.js does (accents stripped, lower case, a-z 0-9 only),
so the match is by key.  Positions are whole 1/100 degrees, areas whole 100 km^2.

Usage:
  python3 build_gaz.py NAMES.json NATURAL_EARTH_GEOJSON_DIR GEONAMES_CITIES_JSON OUT.js
NAMES.json comes from the open report: in the browser console run
  copy(JSON.stringify((m => ({names: m.names, provinceNameChanges: m.provinceNameChanges, stateNames: m.stateNames,
    stateNameChanges: m.stateNameChanges}))(__globeDebug().MAP)))
and paste into a file.  Data: Natural Earth (public domain), GeoNames cities (CC BY 4.0, via github.com/lutangar/cities.json).
"""
import json, math, re, sys, unicodedata
from collections import defaultdict
from shapely.geometry import shape


def key(s):
    if not s:
        return ''
    s = unicodedata.normalize('NFKD', str(s))
    s = ''.join(c for c in s if not ('̀' <= c <= 'ͯ'))
    return re.sub(r'[^a-z0-9]', '', s.lower())


def report_keys(names):
    out = set()
    def add(v):
        k = key(v)
        if len(k) >= 3:
            out.add(k)
    for v in (names.get('names') or {}).values():
        add(v)
    for v in (names.get('stateNames') or {}).values():
        add(v)
    for tab in ('provinceNameChanges', 'stateNameChanges'):
        for lst in (names.get(tab) or {}).values():
            for _, n in lst:
                add(n)
    return out


def name_fields(props, prefixes):
    seen = []
    for k, v in props.items():
        if not v or not isinstance(v, str):
            continue
        kl = k.lower()
        if any(kl == p or kl.startswith(p + '_') for p in prefixes):
            if kl.endswith(('_ar', '_bn', '_el', '_hi', '_ja', '_ko', '_ru', '_zh', '_zht', '_fa', '_he', '_uk', '_ur')):
                continue                                    # scripts that carry no Latin letters
            for part in re.split(r'[;|]', v):
                seen.append(part.strip())
    return seen


def centroid_area(geom):
    """Centroid (lon, lat) and area in km^2 of a lon/lat polygon, with longitudes scaled by cos(latitude)."""
    parts = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]
    parts = [p for p in parts if p.area > 0]
    if not parts:
        return None
    # the Americas' and Eurasia's far-east pieces sit at -180..-170: put them with the main body for the centroid
    sx = sy = a_tot = 0.0
    big = max(parts, key=lambda p: p.area)
    ref = big.centroid.x
    for p in parts:
        c = p.centroid
        lon = c.x
        if lon - ref > 180: lon -= 360
        if lon - ref < -180: lon += 360
        k = math.cos(math.radians(c.y))
        a = p.area * k * 111.32 * 110.57
        sx += lon * a; sy += c.y * a; a_tot += a
    lon = sx / a_tot
    lon = (lon + 180) % 360 - 180
    return lon, sy / a_tot, a_tot


def main(names_path, ne_dir, cities_path, out_path):
    names = json.load(open(names_path, encoding='utf8'))
    K = report_keys(names)
    print('report name keys', len(K))
    places = defaultdict(list)                      # key -> [(lon, lat)]
    def put(table, k, v):
        if len(k) < 3:
            return
        for w in table[k]:
            if abs(w[0] - v[0]) <= 0.06 and abs(w[1] - v[1]) <= 0.06:
                return
        table[k].append(v)
    # Natural Earth populated places, every Latin-script name
    pp = json.load(open(f'{ne_dir}/ne_10m_populated_places.geojson', encoding='utf8'))
    for f in pp['features']:
        p = f['properties']; lon, lat = f['geometry']['coordinates'][:2]
        for n in name_fields(p, ['name', 'namealt', 'nameascii', 'namepar']):
            put(places, key(n), (lon, lat))
    n_ne = sum(len(v) for v in places.values())
    # GeoNames cities, only the names the report uses
    for c in json.load(open(cities_path, encoding='utf8')):
        k = key(c['name'])
        if k in K:
            put(places, k, (float(c['lng']), float(c['lat'])))
    print('places: keys', len(places), 'positions', sum(len(v) for v in places.values()), '(Natural Earth', n_ne, ')')
    regions = defaultdict(list)                     # key -> [(lon, lat, area)]
    def rput(k, v):
        if len(k) < 3:
            return
        for w in regions[k]:
            if abs(w[0] - v[0]) <= 0.3 and abs(w[1] - v[1]) <= 0.3:
                return
        regions[k].append(v)
    a1 = json.load(open(f'{ne_dir}/ne_10m_admin_1_states_provinces.geojson', encoding='utf8'))
    for f in a1['features']:
        ks = {key(n) for n in name_fields(f['properties'], ['name', 'name_alt', 'name_local'])} & K
        ca = centroid_area(shape(f['geometry'])) if ks else None
        for k in ks:
            rput(k, ca)
    a0 = json.load(open(f'{ne_dir}/ne_10m_admin_0_countries.geojson', encoding='utf8'))
    for f in a0['features']:
        ks = {key(n) for n in name_fields(f['properties'], ['name', 'name_long', 'formal_en', 'name_sort'])} & K
        ca = centroid_area(shape(f['geometry'])) if ks else None
        for k in ks:
            rput(k, ca)
    print('regions: keys', len(regions), 'positions', sum(len(v) for v in regions.values()))
    P = {k: [int(round(x)) for lon, lat in v for x in (lon * 100, lat * 100)] for k, v in sorted(places.items())}
    R = {k: [int(round(x)) for lon, lat, a in v for x in (lon * 100, lat * 100, max(1, a / 100))] for k, v in sorted(regions.items())}
    js = ('/* Place gazetteer for pinning the inland of the map to the Earth. Natural Earth (public domain) populated places,\n'
          '   admin-1 and admin-0 areas; GeoNames cities (CC BY 4.0). p: name key -> lon, lat (1/100 degree)...; '
          'r: name key -> lon, lat (1/100 degree), area (100 km2)... */\n'
          'const GLOBE_GAZ = ' + json.dumps({'p': P, 'r': R}, separators=(',', ':'), ensure_ascii=True) + ';\n')
    open(out_path, 'w', encoding='utf8').write(js)
    print('wrote', out_path, len(js), 'bytes')


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
