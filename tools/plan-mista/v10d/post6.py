import pickle, numpy as np, shapely, sys
from lib import *
from render import loc
from shapely.ops import unary_union
from shapely.geometry import Polygon
from shapely.strtree import STRtree
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
h,D,t=load(sys.argv[1]); R=pickle.load(open('rears.pkl','rb'))
S=loc(to_m(D['streets'])); FP=loc(to_m(D['fieldpaths'])); ROAD=unary_union([S,FP])
B=[(f['properties']['id'],loc(to_m(f['geometry']))) for f in D['buildings']['features']]
ids=list(R['final']); n=0
for _ in range(2):
    T=STRtree([R['final'][i] for i in ids])
    for bid,g in B:
        for k in T.query(g):
            i=ids[k]; L=R['final'][i]; a=L.intersection(g).area
            if not (0.3<a<0.97*g.area): continue
            q,tv,nm=R['info'][i]
            gc=np.array(g.exterior.coords); gt=(gc-q)@tv
            # cut a full-depth strip at the side where the building sits, keeping the lot rectangular
            lc=np.array(L.exterior.coords); lt=(lc-q)@tv
            hc=np.array(B[R['B'].index(R['B'][i])][1].exterior.coords) if False else None
            own=[gg for bb,gg in B if bb==R['B'][i]][0]; ot=(np.array(own.exterior.coords)-q)@tv
            gn=(gc-q)@nm; ln_=(lc-q)@nm
            cuts=[Polygon([q+tv*(gt.min()-1)-nm*200,q+tv*(lt.max()+50)-nm*200,q+tv*(lt.max()+50)+nm*200,q+tv*(gt.min()-1)+nm*200]),
                  Polygon([q+tv*(lt.min()-50)-nm*200,q+tv*(gt.max()+1)-nm*200,q+tv*(gt.max()+1)+nm*200,q+tv*(lt.min()-50)+nm*200]),
                  Polygon([q+tv*(lt.min()-50)+nm*(gn.min()-1),q+tv*(lt.max()+50)+nm*(gn.min()-1),q+tv*(lt.max()+50)+nm*(ln_.max()+50),q+tv*(lt.min()-50)+nm*(ln_.max()+50)])]
            best=None
            for cut in cuts:
                nl=shapely.make_valid(L.difference(cut)); ps=[p for p in getattr(nl,'geoms',[nl]) if p.geom_type=='Polygon' and p.intersects(own)]
                if not ps: continue
                p=max(ps,key=lambda p:p.area)
                if p.intersection(own).area>=0.97*own.area and p.intersection(g).area<0.3 and (best is None or p.area>best[0].area): best=(p,cut)
            if best is None:
                # take the whole building into the lot: bounding rectangle in the lot frame
                U=L.union(g.buffer(1.0,join_style=2)); uc=np.array(U.convex_hull.exterior.coords); ut=(uc-q)@tv; un=(uc-q)@nm
                Rr=Polygon([q+tv*ut.min()+nm*un.min(),q+tv*ut.max()+nm*un.min(),q+tv*ut.max()+nm*un.max(),q+tv*ut.min()+nm*un.max()])
                others=unary_union([R['final'][j] for j in ids if j!=i and R['final'][j].distance(Rr)<1] or [Polygon()])
                p=shapely.make_valid(Rr.difference(ROAD).difference(others)); ps=[x for x in getattr(p,'geoms',[p]) if x.geom_type=='Polygon' and x.intersects(own)]
                if ps:
                    p=max(ps,key=lambda x:x.area)
                    if p.intersection(g).area>=0.97*g.area and p.intersection(own).area>=0.97*own.area: R['final'][i]=p; n+=1
                continue
            R['final'][i]=best[0]; cut=best[1]
            if i in R['rears']:
                rr=shapely.make_valid(R['rears'][i].difference(cut).difference(g.buffer(1))); ps2=[p for p in getattr(rr,'geoms',[rr]) if p.geom_type=='Polygon' and p.area>=50]
                if ps2: R['rears'][i]=max(ps2,key=lambda p:p.area)
                else: del R['rears'][i]
            n+=1
print('strip cuts',n)
pickle.dump(R,open('rears.pkl','wb'))
lines=unary_union([L.boundary for L in R['final'].values()]).difference(ROAD.buffer(0.6))
D['parcels']['features'][0]['geometry']=to_ll(from_local(lines))
save(h,D,t,sys.argv[2])
