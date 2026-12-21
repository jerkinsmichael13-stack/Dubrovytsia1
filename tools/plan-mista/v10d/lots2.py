import sys, math, numpy as np, shapely, pickle
from lib import *
from render import loc
from shapely.ops import unary_union, nearest_points, substring
from shapely.geometry import Polygon, Point, LineString, MultiPoint
from shapely.strtree import STRtree
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
h,D,t=load(sys.argv[1])
FC=lambda k:[loc(to_m(f['geometry'])) for f in D[k]['features']]
S=loc(to_m(D['streets'])).buffer(0); FP=loc(to_m(D['fieldpaths']))
ROAD=unary_union([S,FP])
rail=unary_union([g.buffer(3) for g in FC('rail_main')+FC('rail_narrow')])
OBST=unary_union([ROAD]+FC('water')+FC('religious')+FC('market')+FC('park')+FC('squares')+FC('mound')+[rail]).buffer(0)
F=unary_union(FC('fields')); ME=unary_union(FC('meadows')); FM=unary_union([F,ME])
FRAME=loc(to_m(D['frame_inner']))
Z=FRAME.difference(OBST)
NEARROAD=ROAD.buffer(32)
fs=D['buildings']['features']
B=[(f['properties'],loc(to_m(f['geometry']))) for f in fs]
BU=unary_union([g for _,g in B]); BT=STRtree([g for _,g in B])
# rings: block holes of S and outer ring
SP=[p for p in getattr(S,'geoms',[S])]
rings=[]
for p in SP:
    for r in p.interiors: rings.append((r, Polygon(r)))
    rings.append((p.exterior, FRAME.difference(Polygon(p.exterior))))
cand=[i for i,(p,g) in enumerate(B) if not p.get('special') and p['origin']!='план-спогад ринку' and not OBST.contains(g.centroid)]
seeds={}  # ring idx -> list of (s, i)
front=set()
for i in cand:
    g=B[i][1]
    if g.distance(S)>20: continue
    best=None
    for k,(r,P) in enumerate(rings):
        if not P.buffer(1).contains(g.centroid): continue
        d=g.distance(r)
        if best is None or d<best[0]: best=(d,k)
    if best is None or best[0]>20: continue
    r=rings[best[1]][0]; s=r.project(g.centroid); seeds.setdefault(best[1],[]).append((s,i)); front.add(i)
others=[i for i in cand if i not in front]
def pt(r,s): return np.array(r.interpolate(s % r.length).coords[0])
def inward(r,P,s):
    a=pt(r,s-2); b=pt(r,s+2); tv=(b-a)/max(np.linalg.norm(b-a),1e-9); nv=np.array([-tv[1],tv[0]])
    q=pt(r,s)
    if not P.contains(Point(q+nv*1.5)): nv=-nv
    return q,tv,nv
lots={}; fr={}
DEPTH=55; CAP=14
for k,lst in seeds.items():
    r,P=rings[k]; Lr=r.length; lst.sort()
    def extent(s,i):
        cs=np.array(B[i][1].exterior.coords); ps=[r.project(Point(c)) for c in cs]
        ps=[(x-s+Lr/2)%Lr-Lr/2 for x in ps]; return (min(ps),max(ps))
    # houses standing behind another one on the same frontage -> not front
    changed=True
    while changed and len(lst)>1:
        changed=False
        for a in range(len(lst)):
            b=(a+1)%len(lst)
            if a==b: break
            (sa,ia),(sb,ib)=lst[a],lst[b]
            ea,eb=extent(sa,ia),extent(sb,ib)
            A0,A1=sa+ea[0],sa+ea[1]; B0,B1=sb+eb[0],sb+eb[1]
            if b==0: B0+=Lr; B1+=Lr
            ov=min(A1,B1)-max(A0,B0)
            if ov>0.5*min(A1-A0,B1-B0):
                drop=ia if B[ia][1].distance(r)>B[ib][1].distance(r) else ib
                lst=[x for x in lst if x[1]!=drop]; front.discard(drop); changed=True; break
    n=len(lst)
    ext=[extent(s,i) for s,i in lst]
    for j,(s,i) in enumerate(lst):
        lo=s+ext[j][0]-CAP; hi=s+ext[j][1]+CAP
        if n>1:
            sp,ip=lst[j-1]; sn,inn=lst[(j+1)%n]
            dp=(s-sp)%Lr if n>1 else Lr; dn=(sn-s)%Lr if n>1 else Lr
            if dp==0: dp=Lr
            if dn==0: dn=Lr
            # neighbour edges
            pe=s-dp+ext[j-1][1]; ne=s+dn+ext[(j+1)%n][0]
            mid_p=( (s+ext[j][0]) + pe )/2; mid_n=((s+ext[j][1])+ne)/2
            lo=max(lo,mid_p); hi=min(hi,mid_n)
        if hi-lo<3: continue
        ss=np.linspace(lo,hi,max(2,int((hi-lo)/2)+1))
        front_pts=[pt(r,x) for x in ss]
        qa,_,na=inward(r,P,lo); qb,_,nb=inward(r,P,hi); qm,tm,nm=inward(r,P,(lo+hi)/2)
        # back line: straight, parallel to chord, at DEPTH
        poly=Polygon(front_pts+[qb+nb*DEPTH, qa+na*DEPTH]).buffer(0)
        poly=poly.intersection(P).intersection(Z)
        poly=poly.difference(FM.difference(NEARROAD))
        poly=shapely.make_valid(poly.buffer(0)); poly=unary_union([p for p in getattr(poly,'geoms',[poly]) if p.geom_type=='Polygon' and p.area>1]) if poly.geom_type!='Polygon' else poly
        if poly.is_empty: continue
        poly=shapely.set_precision(poly,0.01)
        lots[i]=poly; fr[i]=(qm,tm,nm,r,lo,hi)
# resolve overlaps: split by closeness to own frontage (bisector of frontage midpoints)
ids=list(lots); T=STRtree([lots[i] for i in ids])
for a_,i in enumerate(ids):
    Li=lots[i]
    for b_ in T.query(Li):
        j=ids[b_]
        if j==i or j not in lots: continue
        try: inter=Li.intersection(lots[j])
        except Exception: continue
        if inter.area<0.5: continue
        qi=fr[i][0]+fr[i][2]*1; qj=fr[j][0]+fr[j][2]*1
        mid=(qi+qj)/2; dv=(qj-qi); 
        if np.linalg.norm(dv)<1e-6: continue
        dv/=np.linalg.norm(dv); pv=np.array([-dv[1],dv[0]])
        half=Polygon([mid+pv*500, mid-pv*500, mid-pv*500-dv*500, mid+pv*500-dv*500])  # side of i
        Li=shapely.set_precision(Li.difference(inter.difference(half)),0.01); lots[j]=shapely.set_precision(lots[j].difference(inter.intersection(half)),0.01)
    lots[i]=Li
final={}
for i,L in lots.items():
    L=L.buffer(-0.05).buffer(0.05)
    parts=[p for p in getattr(L,'geoms',[L]) if p.geom_type=='Polygon' and p.intersects(B[i][1])]
    if parts: final[i]=parts[0]
print('front',len(front),'lots',len(final),'others',len(others))
# rear (garden candidates): behind rearmost building inside lot
rears={}; info={}
for i,L in final.items():
    qm,tm,nm,r,lo,hi=fr[i]; info[i]=(qm,tm,nm)
    inl=[B[j][1] for j in BT.query(L) if L.buffer(0.5).contains(B[j][1].centroid)]
    hback=max(((np.array(g.exterior.coords)-qm)@nm).max() for g in inl+[B[i][1]])
    cut=Polygon([qm+tm*500-nm*50, qm-tm*500-nm*50, qm-tm*500+nm*(hback+2.5), qm+tm*500+nm*(hback+2.5)])
    rear=L.difference(cut).difference(BU.buffer(1.0)).buffer(-0.4).buffer(0.4)
    parts=[p for p in getattr(rear,'geoms',[rear]) if p.geom_type=='Polygon' and p.area>=60]
    if parts: rears[i]=max(parts,key=lambda p:p.area)
pickle.dump(dict(rears=rears,final=final,info=info,B=[b[0]['id'] for b in B]),open('rears.pkl','wb'))
lines=unary_union([L.boundary for L in final.values()]).difference(ROAD.buffer(0.6))
def fill_empty_holes(geom):
    out=[]
    for p in getattr(geom,'geoms',[geom]):
        keep=[rr for rr in p.interiors if Polygon(rr).area>1500 or Polygon(rr).intersects(BU) or Polygon(rr).intersection(OBST).area>1]
        out.append(Polygon(p.exterior,keep))
    return unary_union(out)
LOTS=unary_union(list(final.values()))
for f in D['fields']['features']:
    g=loc(to_m(f['geometry'])); g=fill_empty_holes(g).difference(LOTS).difference(BU.buffer(1.0)).difference(ROAD).buffer(-0.2).buffer(0.2)
    f['geometry']=to_ll(from_local(g))
ME2=fill_empty_holes(ME).difference(LOTS).difference(BU.buffer(1.0)).difference(ROAD).buffer(-0.2).buffer(0.2)
D['meadows']['features'][0]['geometry']=to_ll(from_local(ME2))
D['parcels']['features'][0]['geometry']=to_ll(from_local(lines))
D.pop('lots',None)
save(h,D,t,sys.argv[2])
