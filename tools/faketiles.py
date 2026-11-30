"""A stand-in tile server for tests where the real hosts cannot be reached: 'satellite' and Terrarium tiles drawn from the
Natural Earth 10 m land and lakes (so the picture has the coast the vector window should hit), flat land and sea.
usage: python3 faketiles.py [port]   GET /sat/z/x/y  and  /ter/z/x/y"""
import json, sys, io, math, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageDraw
G = '/home/claude/work/ne/natural-earth-vector/geojson/'
def load(n): return json.load(open(G + n))['features']
def polys(fs):
    out = []
    for f in fs:
        g = f['geometry']
        if not g: continue
        ps = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
        out.extend(ps)
    return out
LIM = 85.0511287798
import numpy as np
def prep(ps):
    out = []
    for p in ps:
        rings = []
        for r in p:
            a = np.asarray(r, float)[:, :2]
            lat = np.clip(a[:, 1], -LIM, LIM)
            X = (a[:, 0] + 180) / 360
            Y = (1 - np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) / np.pi) / 2
            rings.append((X, Y))
        X0, Y0 = rings[0]
        out.append(((X0.min(), X0.max(), Y0.min(), Y0.max()), rings))
    return out
LAND = prep(polys(load('ne_10m_land.geojson') + load('ne_10m_minor_islands.geojson')))
LAKE = prep(polys(load('ne_10m_lakes.geojson')))
SS = 4
from functools import lru_cache
@lru_cache(maxsize=512)
def mask(z, tx, ty):
    n = 2 ** z; S = 256 * SS
    x0 = tx / n; x1 = (tx + 1) / n; y0 = ty / n; y1 = (ty + 1) / n
    def layer(items):
        im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
        for (bx0, bx1, by0, by1), rings in items:
            if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1: continue
            for ri, (X, Y) in enumerate(rings):
                pts = list(zip(((X - x0) * n * S).tolist(), ((Y - y0) * n * S).tolist()))
                d.polygon(pts, fill=255 if ri == 0 else 0)
        return im.resize((256, 256), Image.BOX)
    return layer(LAND), layer(LAKE)
def sat(z, x, y):
    land, lake = mask(z, x, y)
    a = Image.new('RGB', (256, 256), (22, 52, 92)); l = Image.new('RGB', (256, 256), (104, 124, 78)); w = Image.new('RGB', (256, 256), (40, 90, 140))
    out = Image.composite(l, a, land); out = Image.composite(w, out, lake)
    return out
def ter(z, x, y):
    land, lake = mask(z, x, y)
    h = Image.new('RGB', (256, 256), (127, 156, 0)); hl = Image.new('RGB', (256, 256), (128, 100, 0))
    return Image.composite(hl, h, land)
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        try:
            _, kind, z, x, y = self.path.split('/')
            z, x, y = int(z), int(x), int(y)
            im = (sat if kind == 'sat' else ter)(z, x, y)
            b = io.BytesIO(); im.save(b, 'PNG'); b = b.getvalue()
            self.send_response(200); self.send_header('Content-Type', 'image/png'); self.send_header('Content-Length', str(len(b))); self.send_header('Access-Control-Allow-Origin', '*'); self.end_headers(); self.wfile.write(b)
        except Exception as e:
            self.send_response(500); self.end_headers(); self.wfile.write(str(e).encode())
if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    ThreadingHTTPServer.request_queue_size = 512
    ThreadingHTTPServer.daemon_threads = True
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
