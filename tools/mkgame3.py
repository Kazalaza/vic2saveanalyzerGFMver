# usage: mkgame3.py DEST SWAP SX SY WITH_HEIGHTMAP
import sys, shutil, os, heapq
import numpy as np
from PIL import Image
dest, swap, sx, sy, with_h = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
src='game2'
if os.path.exists(dest): shutil.rmtree(dest)
shutil.copytree(src, dest)
for f in ['heightmap.bmp','rivers.bmp']:
    os.remove(f'{dest}/map/{f}')
prov=Image.open(f'{src}/map/provinces.bmp').convert('RGB')
K=4
prov4=prov.resize((prov.width*K, prov.height*K), Image.NEAREST)
prov4.save(f'{dest}/map/provinces.bmp')
W,H=prov4.size
# sea: provinces listed as sea in default.map
import re,csv
dm=open(f'{src}/map/default.map').read()
m=re.search(r'sea_starts\s*=\s*\{([^}]*)\}',dm)
sea_ids={int(x) for x in m.group(1).split()}
cols={}
for row in open(f'{src}/map/definition.csv'):
    p=row.strip().split(';')
    if len(p)>=4 and p[0].isdigit(): cols[(int(p[1]),int(p[2]),int(p[3]))]=int(p[0])
a=np.array(prov4)
ids=np.zeros((H,W),int)
flat=a.reshape(-1,3)
keys=(flat[:,0].astype(int)<<16)|(flat[:,1].astype(int)<<8)|flat[:,2].astype(int)
lut={(r<<16)|(g<<8)|b:i for (r,g,b),i in cols.items()}
ids=np.array([lut.get(k,0) for k in keys]).reshape(H,W)
sea=np.isin(ids,list(sea_ids))|(ids==0)
print('sea share',sea.mean())
# distance to the sea (4-neighbour BFS)
from collections import deque
INF=10**9
dist=np.full((H,W),INF,int)
dq=deque()
for y,x in zip(*np.where(sea)):
    dist[y,x]=0; dq.append((y,x))
while dq:
    y,x=dq.popleft(); d=dist[y,x]+1
    for ny,nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
        if 0<=ny<H and 0<=nx<W and dist[ny,nx]==INF:
            dist[ny,nx]=d; dq.append((ny,nx))
dist=np.where(dist==INF,0,dist).astype(float)
# height: rises from the coast, with hills
yy,xx=np.mgrid[0:H,0:W].astype(float)
hills=14*np.sin(xx/37.0)*np.cos(yy/29.0)+8*np.sin(xx/13.0+yy/17.0)+5*np.sin(xx/7.0-yy/9.0)
h=np.where(sea,0.0,np.minimum(dist,60)*1.4+10+hills)
h=np.where(sea,0.0,np.maximum(h,1.0))
# smooth a little
def blur(a,n=2):
    for _ in range(n):
        a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
h=np.where(sea,0.0,blur(h,2))
# rivers by priority flood from the sea
order=[]
recv=np.full((H,W),-1,int)
seen=sea.copy()
pq=[]
for y,x in zip(*np.where(sea)):
    for ny,nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
        if 0<=ny<H and 0<=nx<W and not sea[ny,nx] and not seen[ny,nx]:
            seen[ny,nx]=True; recv[ny,nx]=y*W+x; heapq.heappush(pq,(h[ny,nx],ny,nx))
while pq:
    lv,y,x=heapq.heappop(pq); order.append((y,x))
    for ny,nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
        if 0<=ny<H and 0<=nx<W and not seen[ny,nx]:
            seen[ny,nx]=True; recv[ny,nx]=y*W+x; heapq.heappush(pq,(max(lv,h[ny,nx]),ny,nx))
acc=np.ones((H,W))
for y,x in reversed(order):
    r=recv[y,x]
    if r>=0 and not sea.flat[r]:
        acc.flat[r]+=acc[y,x]
cls=np.zeros((H,W),int)
for c,t in enumerate([120,240,480,900,1700,3200,6000,11000,20000],start=3):
    cls[(acc>=t)&(~sea)]=c
print('river px',(cls>0).sum(), np.bincount(cls.ravel())[3:])
ri=np.full((H,W),255,np.uint8)
ri[cls>0]=cls[cls>0]
rim=Image.fromarray(ri,'P')
pal=[]
for i in range(256):
    pal+= [255,255,255] if i==255 else [0,40+i*10 if i<20 else 0,200]
rim.putpalette(pal[:768])
rim.save(f'{dest}/map/rivers.bmp')
# the normal map: the gradient in array coordinates, written the way the convention says
gx=np.gradient(h,axis=1); gy=np.gradient(h,axis=0)
k=60.0
A=sx*gx*k; B=sy*gy*k
R,G=(B,A) if swap else (A,B)
nm=np.stack([np.clip(128+R,0,255),np.clip(128+G,0,255),np.full((H,W),255.0)],-1).round().astype(np.uint8)
Image.fromarray(nm,'RGB').save(f'{dest}/map/world_normal.bmp')
if with_h:
    Image.fromarray(np.clip(h*2,0,255).astype(np.uint8),'L').save(f'{dest}/map/heightmap.bmp')
np.save(f'{dest}_h.npy',h)
