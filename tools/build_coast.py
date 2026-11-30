"""Natural Earth 10 m land (+minor islands) and lakes -> compact vector blobs for the globe's zoomed coast.
Quantised to 1/1000 degree (about 110 m, a tenth of the data's own accuracy), each ring as zig-zag varint steps, then gzip.
usage: python3 build_coast.py  ->  globe/coast_data.js"""
import json, gzip, base64, sys
G = '/home/claude/work/ne/natural-earth-vector/geojson/'
Q = 1000
def load(n): return json.load(open(G + n))['features']
def polys(feats):
    out = []
    for f in feats:
        g = f['geometry']
        if not g: continue
        ps = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
        out.extend(ps)
    return out
def zz(v): return (v << 1) ^ (v >> 63) if v < 0 else v << 1
def put(buf, v):
    while v >= 128: buf.append((v & 127) | 128); v >>= 7
    buf.append(v)
def encode(ps):
    buf = bytearray(); put(buf, len(ps)); px = py = 0; npts = 0; nr = 0
    for p in ps:
        rings = []
        for r in p:
            pts = []
            for c in r:
                q = (round(c[0] * Q), round(c[1] * Q))
                if not pts or q != pts[-1]: pts.append(q)
            if len(pts) > 1 and pts[0] == pts[-1]: pts.pop()
            if len(pts) >= 3: rings.append(pts)
        if not rings: put(buf, 0); continue
        put(buf, len(rings))
        for pts in rings:
            put(buf, len(pts)); nr += 1; npts += len(pts)
            for k, (x, y) in enumerate(pts):
                put(buf, zz(x - px)); put(buf, zz(y - py)); px, py = x, y
    return bytes(buf), npts, nr
land = polys(load('ne_10m_land.geojson') + load('ne_10m_minor_islands.geojson'))
lake = polys(load('ne_10m_lakes.geojson'))
out = {}
tot = 0
for name, ps in (('land', land), ('lake', lake)):
    raw, npts, nr = encode(ps)
    gz = gzip.compress(raw, 9)
    out[name] = base64.b64encode(gz).decode()
    tot += len(out[name])
    print(name, 'polygons', len(ps), 'rings', nr, 'points', npts, 'raw', len(raw), 'gzip', len(gz), flush=True)
js = ('/* Earth coast for the zoomed windows: Natural Earth 10 m (public domain) land, minor islands and lakes as vectors,\n'
      '   1/%d degree, each ring as zig-zag varint steps from the one before, then gzip. */\n' % Q)
js += 'const GLOBE_COAST = ' + json.dumps({'q': Q, 'land': out['land'], 'lake': out['lake']}) + ';\n'
open('/home/claude/work/globe/coast_data.js', 'w').write(js)
print('coast_data.js bytes', len(js))
