import sys; sys.path.insert(0,'/home/claude/v10d')
import numpy as np, cv2, cairo, shapely, math, os
from lib import *
from render import loc
h,D,t=load(os.environ.get('DATA','/home/claude/dubrovytsia1/plan-mista-data.js'))
import os
BOX=tuple(map(float,os.environ.get("BOX","2700,2060,3290,2470").split(","))); PPM=float(os.environ.get("PPM","2.8"))
X0b,Y0b,X1b,Y1b=BOX; W=int((X1b-X0b)*PPM); H=int((Y1b-Y0b)*PPM)
from shapely.geometry import box as sbox
CLIP=sbox(X0b-30,Y0b-30,X1b+30,Y1b+30)
def feats(key):
    v=D.get(key)
    if v is None: return []
    if v.get('type')=='FeatureCollection':
        out=[]
        for f in v['features']:
            g=loc(to_m(f['geometry']))
            if g.intersects(CLIP): out.append((f['properties'],shapely.make_valid(g).intersection(CLIP)))
        return out
    g=loc(to_m(v)); return [({},shapely.make_valid(g).intersection(CLIP))]
def polys(g):
    return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon']
def lines(g):
    out=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='LineString': out.append(p)
        elif p.geom_type=='Polygon': out.append(p.exterior); out+=list(p.interiors)
    return out
def P(x,y): return ((x-X0b)*PPM,(y-Y0b)*PPM)
def path(c,g):
    for p in polys(g):
        if p.is_empty: continue
        for r in [p.exterior]+list(p.interiors):
            cs=np.array(r.coords)
            if len(cs)<3: continue
            c.move_to(*P(*cs[0]))
            for q in cs[1:]: c.line_to(*P(*q))
            c.close_path()
def lpath(c,g):
    for l in lines(g):
        cs=np.array(l.coords)
        if len(cs)<2: continue
        c.move_to(*P(*cs[0]))
        for q in cs[1:]: c.line_to(*P(*q))
def mask_of(geoms,blur=0):
    S=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(S)
    for g in geoms: path(c,g)
    c.set_source_rgba(0,0,0,1); c.fill()
    a=np.ndarray((H,S.get_stride()),np.uint8,S.get_data())[:, :W].astype(np.float32)/255
    if blur: a=cv2.GaussianBlur(a,(0,0),blur)
    return a
def noise(scale,oct=5,seed=0):
    rng=np.random.default_rng(seed); out=np.zeros((H,W),np.float32); amp=1; tot=0
    for o in range(oct):
        s=max(2,int(scale/(2**o)))
        n=rng.random((H//s+2,W//s+2)).astype(np.float32)
        out+=amp*cv2.resize(n,(W+2*s,H+2*s),interpolation=cv2.INTER_CUBIC)[s:s+H,s:s+W]; tot+=amp; amp*=0.5
    out/=tot; return (out-out.min())/(out.max()-out.min()+1e-6)
def to_surface(rgb):
    buf=np.zeros((H,W,4),np.uint8); buf[...,0]=rgb[...,2]; buf[...,1]=rgb[...,1]; buf[...,2]=rgb[...,0]; buf[...,3]=255
    return cairo.ImageSurface.create_for_data(memoryview(np.ascontiguousarray(buf)),cairo.FORMAT_ARGB32,W,H), buf
def from_surface(S):
    a=np.ndarray((H,S.get_stride()//4,4),np.uint8,S.get_data())[:, :W]
    return a[...,[2,1,0]].astype(np.float32)
L={k:feats(k) for k in ['streets','fieldpaths','plots','masses','gardens','kitchen','parcels','fields','meadows','water','religious','market','park','halls','buildings','squares','mound','street_lines','river_line']}
print('ok',W,H)
