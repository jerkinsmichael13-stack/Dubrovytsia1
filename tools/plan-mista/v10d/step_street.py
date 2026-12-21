import sys, numpy as np, shapely
from lib import *
from render import loc
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
h,D,t=load(sys.argv[1])
FR=loc(to_m(D['frame_inner']))
a=np.array([2244.,4347.]); d=np.array([-225.,484.]); d/=np.linalg.norm(d)
b=a+d*700
ext=LineString([a-d*8,b]).intersection(FR.buffer(-3))
poly=ext.buffer(4.5,cap_style='flat')
S=loc(to_m(D['streets'])).union(poly).buffer(0.3).buffer(-0.3)
D['streets']=to_ll(from_local(S))
# centreline
for f in D['street_lines']['features']:
    if f['properties']['id']=='s2':
        g=loc(to_m(f['geometry'])); cs=list(g.coords)+list(LineString([a,ext.coords[-1]]).coords)[1:]
        f['geometry']=to_ll(from_local(LineString(cs)))
# cut ground layers
for k in ['fields','plots','masses','meadows']:
    for f in D[k]['features']:
        g=loc(to_m(f['geometry']))
        if g.intersects(poly): f['geometry']=to_ll(from_local(g.difference(poly.buffer(0.5)).buffer(0)))
B=[(f['properties']['id'],loc(to_m(f['geometry']))) for f in D['buildings']['features']]
import shapely.affinity as AF
nrm=np.array([-d[1],d[0]])
for f in D['buildings']['features']:
    g=loc(to_m(f['geometry'])); k=0
    if not g.intersects(poly.buffer(1.0)): continue
    c=np.array(g.centroid.coords[0]); s=1 if (c-a)@nrm>0 else -1
    while g.intersects(poly.buffer(1.0)) and k<40: g=AF.translate(g,*(nrm*s*0.5)); k+=1
    f['geometry']=to_ll(from_local(g)); print('moved',f['properties']['id'],k*0.5,'m')
print('ext length',round(ext.length))
save(h,D,t,sys.argv[2])
