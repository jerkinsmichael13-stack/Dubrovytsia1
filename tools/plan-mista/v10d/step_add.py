import sys, numpy as np, shapely
from lib import *
from render import loc
from shapely.geometry import Polygon
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
h,D,t=load(sys.argv[1])
tv=np.array([73.,8.]); tv/=np.linalg.norm(tv); nv=np.array([-tv[1],tv[0]])
def rect(c,L,W): c=np.array(c); return Polygon([c+tv*L/2+nv*W/2,c-tv*L/2+nv*W/2,c-tv*L/2-nv*W/2,c+tv*L/2-nv*W/2])
new=[('v10d-001',rect((2836,1186),36,9)),('v10d-002',rect((2869,1207),16,7))]
m=[loc(to_m(f['geometry'])) for f in D['masses']['features'] if f['properties']['id']=='path224'][0]
for i,g in new:
    assert m.contains(g), i
    D['buildings']['features'].append({'type':'Feature','properties':{'id':i,'origin':'за аерофото','special':'','area_m2':round(g.area,1),'length_m':round(max(36 if i.endswith('1') else 16,0),1),'width_m':9.0 if i.endswith('1') else 7.0,'street':'','confidence':'низька','note':'додано на прохання власника: на його ділянці в полі (контур path224) не було будівлі; положення й розмір — за темною смугою на аерофото, імовірно господарська будівля'},'geometry':to_ll(from_local(g))})
save(h,D,t,sys.argv[2]); print('ok')
