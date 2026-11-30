import json, sys, numpy as np
from PIL import Image, ImageDraw
G='/tmp/claude-0/-home-claude/0269f623-8702-5dd5-91ad-80690c67b165/scratchpad/ne/natural-earth-vector/geojson/'
W,H=5760,2880; SS=4; BAND=90   # atlas px; supersample; rows per band
def load(n): return json.load(open(G+n))['features']
def polys(feats):
    out=[]
    for f in feats:
        g=f['geometry']
        if not g: continue
        ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else []
        for p in ps: out.append(p)
    return out
def lines(feats):
    out=[]
    for f in feats:
        g=f['geometry']
        if not g: continue
        ls=[g['coordinates']] if g['type']=='LineString' else g['coordinates'] if g['type']=='MultiLineString' else []
        out.extend(ls)
    return out
def toPx(c): 
    a=np.asarray(c,float)[:,:2]; return np.stack([(a[:,0]+180)/360*W*SS,(90-a[:,1])/180*H*SS],1)
land=[[toPx(r) for r in p] for p in polys(load('ne_10m_land.geojson')+load('ne_10m_minor_islands.geojson'))]
lake=[[toPx(r) for r in p] for p in polys(load('ne_10m_lakes.geojson'))]
riv=[toPx(l) for n in ('ne_10m_rivers_lake_centerlines.geojson','ne_10m_rivers_europe.geojson','ne_10m_rivers_north_america.geojson','ne_10m_rivers_australia.geojson') for l in lines(load(n))]
print(len(land),len(lake),len(riv),flush=True)
def bbox(pr): 
    a=np.concatenate(pr if isinstance(pr,list) else [pr]); return a[:,1].min(),a[:,1].max()
lb=[bbox(p) for p in land]; kb=[bbox(p) for p in lake]; rb=[bbox(p) for p in riv]
R=np.zeros((H,W),np.uint8); Gc=np.zeros((H,W),np.uint8); B=np.zeros((H,W),np.uint8)
for b0 in range(0,H,BAND):
    y0=b0*SS; hh=BAND*SS
    def draw_polys(plist,bbs,val):
        im=Image.new('L',(W*SS,hh),0); d=ImageDraw.Draw(im)
        for p,(lo,hi) in zip(plist,bbs):
            if hi<y0 or lo>y0+hh: continue
            d.polygon([(x,y-y0) for x,y in p[0]],fill=255)
            for r in p[1:]: d.polygon([(x,y-y0) for x,y in r],fill=0)
        return np.asarray(im,dtype=np.float32).reshape(BAND,SS,W,SS).mean(axis=(1,3))
    R[b0:b0+BAND]=np.round(draw_polys(land,lb,255)).astype(np.uint8)
    Gc[b0:b0+BAND]=np.round(draw_polys(lake,kb,255)).astype(np.uint8)
    im=Image.new('L',(W*SS,hh),0); d=ImageDraw.Draw(im)
    for l,(lo,hi) in zip(riv,rb):
        if hi<y0-4 or lo>y0+hh+4: continue
        d.line([(x,y-y0) for x,y in l],fill=255,width=SS)
    B[b0:b0+BAND]=np.round(np.asarray(im,dtype=np.float32).reshape(BAND,SS,W,SS).mean(axis=(1,3))).astype(np.uint8)
    print('band',b0,flush=True)
Gc=np.minimum(Gc,R)   # lakes only where land polygon says land (some lakes overlap coast)
np.savez_compressed('atlas_raw.npz',R=R,G=Gc,B=B)
print('land %.3f lake %.4f river %.4f'%((R>127).mean(),(Gc>127).mean(),(B>40).mean()))
