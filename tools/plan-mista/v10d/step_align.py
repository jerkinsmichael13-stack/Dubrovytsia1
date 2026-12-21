import sys, numpy as np, shapely, shapely.affinity as AF
from lib import *
from render import loc
from shapely.ops import nearest_points
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
h,D,t=load(sys.argv[1]); S=loc(to_m(D['streets']))
F={f['properties']['id']:f for f in D['buildings']['features']}
row=['sk-v3-034','sk-v3-035','sk-v3-036','sk-v3-037']; tgt='sk-v3-038'
d=np.median([loc(to_m(F[k]['geometry'])).distance(S) for k in row])
g=loc(to_m(F[tgt]['geometry'])); q0,q1=nearest_points(S,g); v=np.array(q1.coords[0])-np.array(q0.coords[0]); v/=np.linalg.norm(v)
g2=AF.translate(g,*(-v*(g.distance(S)-d)))
print(tgt,'відступ',round(g.distance(S),1),'->',round(g2.distance(S),1),'(ряд',round(d,1),')')
F[tgt]['geometry']=to_ll(from_local(g2)); F[tgt]['properties']['note']=(F[tgt]['properties'].get('note','')+' ').strip()+'вирівняно з рядом сусідів на прохання власника'
save(h,D,t,sys.argv[2])
