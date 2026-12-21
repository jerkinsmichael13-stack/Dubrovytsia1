import pickle, numpy as np, rasterio, cv2
from rasterio.features import rasterize
from lib import *
from render import loc
from shapely.ops import unary_union
from shapely.strtree import STRtree
R=pickle.load(open('rears.pkl','rb')); rears=R['rears']
h,D,t=load('work3.js')
BG=[loc(to_m(f['geometry'])) for f in D['buildings']['features']]; T=STRtree(BG)
PH=rasterio.open('/home/claude/plan-mista/photo_georef.tif'); A=PH.read(1)
tr=PH.transform
out={}
for i,g in rears.items():
    c=g.centroid; disk=c.buffer(60)
    dens=sum(BG[j].intersection(disk).area for j in T.query(disk))/disk.area
    gu=shapely.transform(g, lambda cc: np.column_stack([cc[:,0]+X0, Y1-cc[:,1]]))
    r0,c0=~tr*(gu.bounds[0],gu.bounds[3]); r1,c1=~tr*(gu.bounds[2],gu.bounds[1])
    x0,y0,x1,y1=int(r0)-1,int(c0)-1,int(r1)+2,int(c1)+2
    if x0<0 or y0<0 or x1>A.shape[1] or y1>A.shape[0]: out[i]=(dens,None,None); continue
    import rasterio.transform as RT
    sub=A[y0:y1,x0:x1]; t2=RT.Affine(tr.a,0,tr.c+x0*tr.a,0,tr.e,tr.f+y0*tr.e)
    m=rasterize([(gu,1)],out_shape=sub.shape,transform=t2).astype(bool)
    px=sub[m]
    if px.size<20: out[i]=(dens,None,None); continue
    out[i]=(dens,float(px.mean()),float((px<105).mean()))
pickle.dump(out,open('gstats.pkl','wb'))
d=np.array([v[0] for v in out.values()]); mu=np.array([v[1] for v in out.values() if v[1] is not None]); dk=np.array([v[2] for v in out.values() if v[2] is not None])
print('n',len(out),'dens pct',np.percentile(d,[10,50,75,90,95]).round(3))
print('mean pct',np.percentile(mu,[10,25,50,75,90]).round(1),'dark pct',np.percentile(dk,[10,25,50,75,90]).round(2))
