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
import zlib, pickle
from shapely.geometry import LineString as LS
DEPTH=45.0; CAP=14.0
HARD=unary_union([OBST.difference(S.buffer(0.5))]).buffer(0)   # fields/meadows yield to lots
def exit_dist(p0,nv,P,maxd):
    seg=LS([p0+nv*0.3,p0+nv*maxd]); hd=maxd; bd=maxd
    h_=seg.intersection(HARD)
    if not h_.is_empty: hd=min(Point(p0).distance(g) for g in getattr(h_,'geoms',[h_]))
    o=seg.difference(P.buffer(0.3))
    if not o.is_empty: bd=min(Point(p0).distance(g) for g in getattr(o,'geoms',[o]))
    return hd,bd
LOT={}; INFO={}; RUNS=[]
for k,lst in seeds.items():
    r,P=rings[k]; Lr=r.length; lst=sorted(lst)
    def extent(s,i):
        q,tv,_=inward(r,P,s); cs=np.array(B[i][1].exterior.coords); ps=(cs-q)@tv; return (float(ps.min()),float(ps.max()))
    # drop houses standing behind another on the same frontage
    ch=True
    while ch and len(lst)>1:
        ch=False
        for a_ in range(len(lst)):
            b_=(a_+1)%len(lst)
            if a_==b_: break
            (sa,ia),(sb,ib)=lst[a_],lst[b_]; ea,eb=extent(sa,ia),extent(sb,ib)
            A0,A1=sa+ea[0],sa+ea[1]; B0,B1=sb+eb[0],sb+eb[1]
            if b_==0: B0+=Lr; B1+=Lr
            if min(A1,B1)-max(A0,B0)>0.5*min(A1-A0,B1-B0):
                drop=ia if B[ia][1].distance(r)>B[ib][1].distance(r) else ib
                lst=[x for x in lst if x[1]!=drop]; ch=True; break
    n=len(lst); ext=[extent(s,i) for s,i in lst]
    def nrm(sv):
        acc=np.zeros(2)
        for d in (-12,-6,0,6,12): acc+=inward(r,P,sv+d)[2]
        return acc/np.linalg.norm(acc)
    lots=[]
    for j,(s,i) in enumerate(lst):
        lo=s+ext[j][0]-CAP; hi=s+ext[j][1]+CAP
        if n>1:
            sp,_=lst[j-1]; sn,_=lst[(j+1)%n]
            dp=(s-sp)%Lr or Lr; dn=(sn-s)%Lr or Lr
            lo=max(lo,((s+ext[j][0])+(s-dp+ext[j-1][1]))/2); hi=min(hi,((s+ext[j][1])+(s+dn+ext[(j+1)%n][0]))/2)
        if hi-lo<3: continue
        lots.append(dict(i=i,s=s,lo=lo,hi=hi,e0=s+ext[j][0],e1=s+ext[j][1]))
    # move each shared side line inside the gap between two houses so it crosses no building
    def crossings(m):
        q=pt(r,m); nv=nrm(m); ln=LS([q-nv*2,q+nv*DEPTH])
        return sum(1 for jj in BT.query(ln) if B[jj][1].intersects(ln))
    for a_,b_ in zip(lots[:-1],lots[1:]):
        if abs(a_['hi']-b_['lo'])>0.01: continue
        lo_g=a_['e1']+0.6; hi_g=b_['e0']-0.6
        if hi_g<=lo_g: continue
        mid=(lo_g+hi_g)/2; best=(crossings(mid),0,mid)
        if best[0]>0:
            for m in np.arange(lo_g,hi_g+0.01,0.5):
                c_=crossings(m)
                if (c_,abs(m-mid))<(best[0],best[1]): best=(c_,abs(m-mid),m)
        a_['hi']=b_['lo']=best[2]
    lots2=[]
    for L0 in lots:
        i,lo,hi=L0['i'],L0['lo'],L0['hi']
        pa,pb=pt(r,lo),pt(r,hi); na,nb=nrm(lo),nrm(hi); nm=(na+nb)/np.linalg.norm(na+nb)
        if na@nb<math.cos(math.radians(25)): na=nb=nm
        hc=np.array(B[i][1].exterior.coords); hback=((hc-(pa+pb)/2)@nm).max()
        ee=[exit_dist(x,nm,P,DEPTH*2.2) for x in (pa+(pb-pa)*0.15,(pa+pb)/2,pb+(pa-pb)*0.15)]
        allow=min(min(e[0] for e in ee), min(e[1] for e in ee)/2 if min(e[1] for e in ee)<2*DEPTH else DEPTH)
        lots2.append(dict(i=i,lo=lo,hi=hi,pa=pa,pb=pb,na=na,nb=nb,nm=nm,hback=hback,allow=allow,P=P,r=r))
    # runs: contiguous lots with similar normals
    cur=[]
    for L_ in lots2:
        if cur and (L_['nm']@cur[-1]['nm']>math.cos(math.radians(20))) and abs(L_['lo']-cur[-1]['hi'])<1.0: cur.append(L_)
        else:
            if cur: RUNS.append(cur)
            cur=[L_]
    if cur: RUNS.append(cur)
# one depth per run: through-blocks split in half, max DEPTH; never shallower than house+8
for run in RUNS:
    lim=[min(DEPTH,L_['allow']) for L_ in run]
    DD=math.floor(float(np.median(lim)))
    need=max(L_['hback']+8 for L_ in run)
    if need<=max(lim)+0.01: DD=max(DD,math.ceil(need))      # one depth for the whole row
    for L_,lm in zip(run,lim):
        L_['D']=max(min(DD,lm), L_['hback']+8) if lm<DD-0.5 else DD
RUNS.sort(key=lambda run:-sum(L_['hi']-L_['lo'] for L_ in run))
taken=None; placed=0; shortened=0; dropped=0; WHY={}
for run in RUNS:
    for L_ in run:
        pa,pb,na,nb,nm,P=L_['pa'],L_['pb'],L_['na'],L_['nb'],L_['nm'],L_['P']
        DD=L_['D']; ok=None; why='depth'
        while DD>=L_['hback']+6:
            quad=Polygon([pa-na*6,pb-nb*6,pb+nb*DD/(nb@nm),pa+na*DD/(na@nm)])
            if not quad.is_valid: why='invalid'; break
            g=quad.intersection(P).difference(HARD)
            g=shapely.make_valid(g); parts=[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.intersects(B[L_['i']][1])]
            if not parts: why='nohouse'; break
            g=max(parts,key=lambda p:p.area)
            if taken is None or g.intersection(taken).area<0.5: ok=g; break
            DD-=1.0
        if ok is None and taken is not None and why=='depth':
            # narrow the lot to the house (+3 m each side) and try again
            r_=L_['r']; i_=L_['i']; P_=L_['P']
            hc_=np.array(B[i_][1].exterior.coords); s_=r_.project(B[i_][1].centroid)
            q_,tv_,_=inward(r_,P_,s_); ps_=(hc_-q_)@tv_
            lo2=max(L_['lo'],s_+ps_.min()-3); hi2=min(L_['hi'],s_+ps_.max()+3)
            pa2,pb2=pt(r_,lo2),pt(r_,hi2); DD=L_['D']
            while DD>=L_['hback']+5:
                quad=Polygon([pa2-nm*6,pb2-nm*6,pb2+nm*DD,pa2+nm*DD])
                g=shapely.make_valid(quad.intersection(P).difference(HARD)); parts=[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.intersects(B[i_][1])]
                if not parts: break
                g=max(parts,key=lambda p:p.area)
                if g.intersection(taken).area<0.5: ok=g; pa,pb=pa2,pb2; why='narrow'; break
                DD-=1.0
        if ok is None and taken is not None and why=='depth':
            # corner: overlap stays even at the shortest depth -> cut it off if the rest is still a clean rectangle
            DD=L_['D']
            quad=Polygon([pa-na*6,pb-nb*6,pb+nb*DD/(nb@nm),pa+na*DD/(na@nm)])
            g=shapely.make_valid(quad.intersection(P).difference(HARD).difference(taken))
            parts=[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.intersects(B[L_['i']][1])]
            if parts:
                g=max(parts,key=lambda p:p.area)
                if g.area/g.minimum_rotated_rectangle.area>=0.9 and g.intersection(B[L_['i']][1]).area>0.9*B[L_['i']][1].area: ok=g; why='cut'
        if ok is not None and why in ('depth',):
            for _ in range(3):
                cut=[B[jj][1] for jj in BT.query(ok) if 0.3<B[jj][1].intersection(ok).area<0.97*B[jj][1].area]
                deep=[g_ for g_ in cut if ((np.array(g_.exterior.coords)-(pa+pb)/2)@nm).min()>DD-15]
                if not deep: break
                DD2=max(((np.array(g_.exterior.coords)-(pa+pb)/2)@nm).max() for g_ in deep)+3
                if DD2>DEPTH+20: break
                quad=Polygon([pa-na*6,pb-nb*6,pb+nb*DD2/(nb@nm),pa+na*DD2/(na@nm)])
                g=shapely.make_valid(quad.intersection(P).difference(HARD)); parts=[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.intersects(B[L_['i']][1])]
                if not parts: break
                g=max(parts,key=lambda p:p.area)
                if taken is not None and g.intersection(taken).area>=0.5: break
                ok=g; DD=DD2
        if ok is None: dropped+=1; WHY[why]=WHY.get(why,0)+1; continue
        if DD<L_['D']: shortened+=1
        ok=shapely.set_precision(ok,0.01)
        if taken is not None: ok=shapely.set_precision(ok.difference(taken),0.01)
        LOT[L_['i']]=ok; INFO[L_['i']]=(pa,pb,nm,DD); placed+=1
        taken=ok if taken is None else shapely.set_precision(taken.union(ok),0.01)
# last step: no lot boundary may cut a building; the lot holding most of it takes it whole (with 1.5 m around), others give it up
ids=list(LOT); LT=STRtree([LOT[i] for i in ids]); fixed=0
for jj,(p_,g_) in enumerate(B):
    hits=[ids[k] for k in LT.query(g_) if LOT[ids[k]].intersection(g_).area>0.05]
    if not hits: continue
    if len(hits)==1 and LOT[hits[0]].intersection(g_).area>=0.97*g_.area: continue
    zone=g_.minimum_rotated_rectangle.buffer(1.5,join_style=2)
    main=max(hits,key=lambda i:LOT[i].intersection(g_).area)
    if LOT[main].intersection(g_).area<0.5*g_.area: main=None
    for i in hits:
        if i==main: LOT[i]=shapely.make_valid(LOT[i].union(zone.intersection(Z)))
        else: LOT[i]=shapely.make_valid(LOT[i].difference(zone))
        ps=[q for q in getattr(LOT[i],'geoms',[LOT[i]]) if q.geom_type=='Polygon' and q.intersects(B[i][1])]
        if ps: LOT[i]=max(ps,key=lambda q:q.area)
    fixed+=1
# resolve any overlap created by the union
ord_=sorted(LOT,key=lambda i:-LOT[i].area); taken2=None
for i in ord_:
    if taken2 is not None: LOT[i]=shapely.make_valid(LOT[i].difference(taken2))
    ps=[q for q in getattr(LOT[i],'geoms',[LOT[i]]) if q.geom_type=='Polygon' and q.intersects(B[i][1])]
    if not ps: del LOT[i]; continue
    LOT[i]=max(ps,key=lambda q:q.area); taken2=LOT[i] if taken2 is None else taken2.union(LOT[i])
print('buildings freed from boundaries',fixed)
print('runs',len(RUNS),'lots',len(LOT),'shortened at corners',shortened,'dropped',dropped,WHY)
# yards and gardens (straight across the lot)
rears={}; info={}
for i,L in LOT.items():
    pa,pb,nm,DD=INFO[i]; q=(pa+pb)/2; tv=(pb-pa)/np.linalg.norm(pb-pa)
    inl=[B[j][1] for j in BT.query(L) if L.buffer(0.3).contains(B[j][1].centroid)]+[B[i][1]]
    yb=max(((np.array(g.exterior.coords)-q)@nm).max()+(5 if g is B[i][1] else 3) for g in inl)
    cut=Polygon([q+tv*500-nm*50,q-tv*500-nm*50,q-tv*500+nm*yb,q+tv*500+nm*yb])
    rear=L.difference(cut)
    rear=shapely.make_valid(rear); parts=[p for p in getattr(rear,'geoms',[rear]) if p.geom_type=='Polygon' and p.area>=50]
    if parts:
        p=max(parts,key=lambda p:p.area)
        if p.intersection(BU).area<0.5: rears[i]=p
    info[i]=(q,tv,nm)
pickle.dump(dict(rears=rears,final=LOT,info=info,B=[b[0]['id'] for b in B]),open('rears.pkl','wb'))
lines=unary_union([L.boundary for L in LOT.values()]).difference(ROAD.buffer(0.6))
LOTS=unary_union(list(LOT.values()))
def fill_empty_holes(geom):
    out=[]
    for p in getattr(geom,'geoms',[geom]):
        keep=[rr for rr in p.interiors if Polygon(rr).area>1500 or Polygon(rr).intersects(BU) or Polygon(rr).intersection(OBST).area>1]
        out.append(Polygon(p.exterior,keep))
    return unary_union(out)
FLD=[loc(to_m(f['geometry'])) for f in D['fields']['features']]
FU=unary_union(FLD)
PLOTREG=unary_union(FC('plots')+FC('masses'))
strips=[]
for i_,(pa_,pb_,nm_,DD_) in INFO.items():
    if i_ not in LOT: continue
    st=Polygon([pa_+nm_*(DD_-0.5),pb_+nm_*(DD_-0.5),pb_+nm_*(DD_+12),pa_+nm_*(DD_+12)])
    strips.append(st)
gap=unary_union(strips).difference(LOTS).difference(FU).difference(ROAD.buffer(1)).difference(OBST).difference(BU.buffer(3))
gparts=[p for p in getattr(gap,'geoms',[gap]) if p.geom_type=='Polygon' and p.area>2 and p.distance(FU)<0.5]
nfill=0
for k_,f in enumerate(D['fields']['features']):
    add=[p for p in gparts if p.distance(FLD[k_])<0.5 and p.distance(LOTS)<0.5]
    if add: FLD[k_]=unary_union([FLD[k_]]+[p.buffer(0.3) for p in add]); nfill+=len(add)
print('paper gaps between lots and fields filled:',nfill)
for k_,f in enumerate(D['fields']['features']):
    g=FLD[k_]; g=fill_empty_holes(g).difference(LOTS).difference(BU.buffer(1.0)).difference(ROAD).buffer(-0.2).buffer(0.2)
    f['geometry']=to_ll(from_local(g))
ME2=fill_empty_holes(ME).difference(LOTS).difference(BU.buffer(1.0)).difference(ROAD).buffer(-0.2).buffer(0.2)
D['meadows']['features'][0]['geometry']=to_ll(from_local(ME2))
D['parcels']['features'][0]['geometry']=to_ll(from_local(lines))
save(h,D,t,sys.argv[2])
