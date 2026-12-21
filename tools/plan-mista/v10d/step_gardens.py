import pickle, sys, math, numpy as np, shapely
from lib import *
from shapely.ops import unary_union
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
R=pickle.load(open('rears.pkl','rb')); st=pickle.load(open('gstats.pkl','rb'))
h,D,t=load(sys.argv[1])
orch=[]; kit=[]; nc=0
for i,g in R['rears'].items():
    dens,mu,dk=st[i]
    if dens>0.15: nc+=1; continue
    nv=R['info'][i][2]
    if dk is not None and dk>=float(__import__('os').environ.get('ORCH','0.35')): orch.append(g)
    else:
        a=round(math.degrees(math.atan2(nv[1],nv[0]))/5)*5%180
        kit.append((a,g))
D['gardens']['features'][0]['geometry']=to_ll(from_local(unary_union(orch)))
D['kitchen']={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'a':a},'geometry':to_ll(from_local(g))} for a,g in kit]}
print('centre skipped',nc,'orchards',len(orch),'kitchen',len(kit))
save(h,D,t,sys.argv[2])
