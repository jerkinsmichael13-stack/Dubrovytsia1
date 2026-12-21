import sys, pickle, numpy as np, shapely
from lib import *
from render import loc
from shapely.ops import unary_union
from shapely.strtree import STRtree
h,D,t=load(sys.argv[1]); R=pickle.load(open('rears.pkl','rb'))
FC=lambda k:[shapely.make_valid(loc(to_m(f['geometry']))) for f in D[k]['features']]
S=loc(to_m(D['streets'])); OB=unary_union([S]+FC('water')+FC('religious')+FC('market')+FC('park'))
B=[(f['properties'],loc(to_m(f['geometry']))) for f in D['buildings']['features']]; BU=unary_union([g for _,g in B])
L=[]
for l in R['final'].values():
    ps=[p for p in getattr(l,'geoms',[l]) if p.geom_type=='Polygon']
    if ps: L.append(max(ps,key=lambda p:p.area))
T=STRtree(L); LU=unary_union(L)
rc=np.array([l.area/l.minimum_rotated_rectangle.area for l in L])
res={}
res['садиб']=len(L)
res['перекриття садиб']=sum(1 for i in range(len(L)) for j in T.query(L[i]) if j>i and L[i].intersection(L[j]).area>1)
res['садиби на вулицях/воді/храмах/ринку/парку >1 м²']=sum(1 for l in L if l.intersection(OB).area>1)
res['садиби неправильної форми (<0.85 описаного прямокутника)']=int((rc<0.85).sum())
res['  з них дуже неправильні (<0.7)']=int((rc<0.7).sum())
res['будівлі, через які проходить межа садиби']=sum(1 for p,g in B if any(0.3<L[j].intersection(g).area<0.97*g.area for j in T.query(g)))
fr=[(p,g) for p,g in B if g.distance(S)<=12 and not p.get('special') and p['origin']!='план-спогад ринку']
res['будинки біля вулиці без садиби']=sum(1 for p,g in fr if g.intersection(LU).area<0.5*g.area)
res['будинки біля вулиці всього']=len(fr)
GA=shapely.make_valid(loc(to_m(D['gardens']['features'][0]['geometry']))); K=unary_union(FC('kitchen'))
res['сади/городи на будинках, м²']=round(GA.intersection(BU).area+K.intersection(BU).area,2)
res['сади/городи поза садибами, м²']=round(GA.difference(LU.buffer(0.3)).area+K.difference(LU.buffer(0.3)).area,1)
FU=unary_union(FC('fields')); res['поля на садибах, м²']=round(FU.intersection(LU).area,1); res['поля на будинках, м²']=round(FU.intersection(BU).area,1)
G=[g for _,g in B]; BT=STRtree(G)
res['перекриття будинків']=[(B[i][0]['id'],B[j][0]['id']) for i in range(len(G)) for j in BT.query(G[i]) if j>i and G[i].intersection(G[j]).area>0.05]
res['будинки на вулицях']=[p['id'] for p,g in B if g.intersection(S).area>0.05]
for k,v in res.items(): print(f'{k}: {v}')
bad=[(i,round(r,2)) for i,r in enumerate(rc) if r<0.85]
pickle.dump(dict(bad=[L[i] for i,_ in bad]),open('bad_lots.pkl','wb'))
