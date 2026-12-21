import sys, pickle, numpy as np, shapely
from lib import *
from render import loc
from shapely.ops import unary_union
from shapely.strtree import STRtree
h,D,t=load(sys.argv[1]); h0,D0,t0=load('/home/claude/dubrovytsia1/plan-mista-data.js')
FC=lambda k:[loc(to_m(f['geometry'])) for f in D[k]['features']]
S=loc(to_m(D['streets'])); FP=loc(to_m(D['fieldpaths'])); W=unary_union(FC('water'))
B=[(f['properties'],loc(to_m(f['geometry']))) for f in D['buildings']['features']]
G=[g for _,g in B]; T=STRtree(G)
ov=[(B[i][0]['id'],B[j][0]['id'],round(G[i].intersection(G[j]).area,2)) for i in range(len(G)) for j in T.query(G[i]) if j>i and G[i].intersection(G[j]).area>0.05]
print('1. перекриття будинків:',ov)
print('   на вулицях:',[p['id'] for p,g in B if g.intersection(S).area>0.05],' на польових дорогах:',[p['id'] for p,g in B if g.intersection(FP).area>0.05],' у воді:',[p['id'] for p,g in B if g.intersection(W).area>0.05])
R=pickle.load(open('rears.pkl','rb')); L=list(R['final'].values())
LT=STRtree(L); lov=sum(1 for i in range(len(L)) for j in LT.query(L[i]) if j>i and L[i].intersection(L[j]).area>1)
OB=unary_union([S]+FC('water')+FC('religious')+FC('market')+FC('park'))
print('2. ділянок',len(L),' перекриваються пар:',lov,' ділянок, що заходять на вулиці/воду/храми/ринок/парк >1 м²:',sum(1 for l in L if l.intersection(OB).area>1))
BU=unary_union(G); GA=shapely.make_valid(loc(to_m(D['gardens']['features'][0]['geometry']))); K=unary_union([shapely.make_valid(x) for x in FC('kitchen')])
print('3. сади/городи на будинках, м²:',round(GA.intersection(BU).area,2),round(K.intersection(BU).area,2),' сади на вулицях:',round(GA.intersection(S).area+K.intersection(S).area,2))
mk=FC('market')[0]; print('4. гали поза ринком, м²:',round(sum(h.difference(mk).area for h in FC('halls')),2))
fields=unary_union([shapely.make_valid(x) for x in FC('fields')]); print('5. поля на будинках м²:',round(fields.intersection(BU).area,2),' поля на ділянках м²:',round(fields.intersection(unary_union(L)).area,2))
old={f['properties']['id']:f for f in D0['buildings']['features']}
new={p['id']:g for p,g in B}
moved=[k for k in new if k in old and loc(to_m(old[k]['geometry'])).symmetric_difference(new[k]).area>0.5]
added=[k for k in new if k not in old]; removed=[k for k in old if k not in new]
print('6. будинки: змінено',len(moved),' додано',added,' вилучено',removed)
fr=[p['id'] for p,g in B if g.distance(S)<=12 and not p.get('special') and p['origin']!='план-спогад ринку']
withlot={R['B'][i] for i in R['final']}
LU=unary_union(L)
nolot=[k for k in fr if new[k].intersection(LU).area<0.5*new[k].area]
print('7. будинків біля вулиці (≤12 м) без ділянки:',len(nolot),'з',len(fr), nolot[:30])
big=[(p['id'],round(g.area)) for p,g in B if g.area>=450 and not p.get('special') and not p.get('num') and p['id']!='path181']
print('8. будинки ≥450 м² (без особливих):',big)
disk=lambda g:g.centroid.buffer(60)
sub=[]
for k in nolot:
    g=new[k]; dk=disk(g); dens=sum(G[j].intersection(dk).area for j in T.query(dk))/dk.area
    if dens<0.15: sub.append((k,round(g.centroid.x),round(g.centroid.y),round(dens,2)))
print('   з них не в центрі:',len(sub),sub)
