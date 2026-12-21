import pickle, numpy as np, json, sys
from shapely.geometry import Polygon
from lib import *
d=pickle.load(open('mkt.pkl','rb')); uv=pickle.load(open('uv.pkl','rb')); U,V=uv['U'],uv['V']
blk,pk,p181=d['blk'],d['pk'],d['p181']
def R(u0,u1,v0,v1):  # local metres polygon from uv box
    pts=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    return Polygon([tuple(u*U+v*V) for u,v in pts])
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
halls=[]; blds=[]
def cells(name,u0,u1,v0,v1,rows,cell):
    vs=np.linspace(v0,v1,rows+1); n=max(1,round((u0-u1)/cell)); us=np.linspace(u0,u1,n+1)
    for r in range(rows):
        for k in range(n):
            halls.append(({'name':'Торгові ряди','part':name,'note':'ряд крамниць-яток; розташування рядів — за аерофото й планом-спогадом ринку («Hale»), поділ на ятки умовний'},R(us[k],us[k+1],vs[r],vs[r+1])))
# column 1 (west)
cells('Торгові ряди (північно-західні)',-1226,-1268,3476,3490,2,5.0)
cells('Торгові ряди (південно-західні)',-1302,-1342,3476,3490,2,5.0)
# column 2 north
cells('Торгові ряди (північні)',-1224,-1268,3495,3515,2,5.5)
# KINO block (column 2 south)
K=dict(v0=3495,v1=3515)
blds.append(({'id':'mk-kino','name':'Кіно','num':''},R(-1302,-1315,K['v0'],K['v1'])))
blds.append(({'id':'mk-23','num':'23'},R(-1316,-1324,K['v0'],K['v1'])))
vm=(K['v0']+K['v1'])/2
blds.append(({'id':'mk-22','num':'22'},R(-1324,-1333,K['v0'],vm)))
blds.append(({'id':'mk-21','num':'21'},R(-1324,-1333,vm,K['v1'])))
blds.append(({'id':'mk-20','num':'20'},R(-1333,-1342,K['v0'],K['v1'])))
market=blk.difference(pk)
# checks
allg=[g for _,g in halls]+[g for _,g in blds]
for g in allg:
    assert market.buffer(-1).contains(g) or market.contains(g), 'outside market'
    assert g.intersection(p181).area<0.01
print('cells',len(halls),'bld',len(blds),'market',round(market.area))
pickle.dump(dict(halls=[(p,from_local(g)) for p,g in halls],blds=[(p,from_local(g)) for p,g in blds],market=from_local(market)),open('market_out.pkl','wb'))
