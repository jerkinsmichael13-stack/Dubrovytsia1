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
lots={}; fr={}; DBG=[]; PRI={}
DEPTH=50; CAP=14
from shapely.geometry import LineString as LS
def ray_depth(p0,nv,P,maxd):
    seg=LS([p0+nv*0.3,p0+nv*maxd])
    hit=seg.intersection(BAD)
    d=maxd
    if not hit.is_empty:
        d=min(d, min(Point(p0).distance(g) for g in getattr(hit,'geoms',[hit])))
    far=LS([p0+nv*0.3,p0+nv*maxd*2.2]).difference(P.buffer(0.3))
    if not far.is_empty:
        through=min(Point(p0).distance(g) for g in getattr(far,'geoms',[far]))
        d=min(d, through/2 if through<2*maxd else maxd)
    return d
BAD=unary_union([OBST.difference(S.buffer(0.5)), FM.difference(NEARROAD)]).buffer(0)
for k,lst in seeds.items():
    r,P=rings[k]; Lr=r.length; lst.sort()
    def extent(s,i):
        q,tv,_=inward(r,P,s); cs=np.array(B[i][1].exterior.coords); ps=(cs-q)@tv
        return (float(ps.min()),float(ps.max()))
    changed=True
    while changed and len(lst)>1:
        changed=False
        for a_ in range(len(lst)):
            b_=(a_+1)%len(lst)
            if a_==b_: break
            (sa,ia),(sb,ib)=lst[a_],lst[b_]
            ea,eb=extent(sa,ia),extent(sb,ib)
            A0,A1=sa+ea[0],sa+ea[1]; B0,B1=sb+eb[0],sb+eb[1]
            if b_==0: B0+=Lr; B1+=Lr
            ov=min(A1,B1)-max(A0,B0)
            if ov>0.5*min(A1-A0,B1-B0):
                drop=ia if B[ia][1].distance(r)>B[ib][1].distance(r) else ib
                lst=[x for x in lst if x[1]!=drop]; front.discard(drop); changed=True; break
    n=len(lst); ext=[extent(s,i) for s,i in lst]
    # smoothed inward normal along the ring (window +-12 m) so neighbouring side lines run parallel
    def nrm(sv):
        acc=np.zeros(2)
        for d in (-12,-6,0,6,12):
            _,_,nv=inward(r,P,sv+d); acc+=nv
        return acc/np.linalg.norm(acc)
    bounds=[]
    for j,(s,i) in enumerate(lst):
        lo=s+ext[j][0]-CAP; hi=s+ext[j][1]+CAP
        if n>1:
            sp,_=lst[j-1]; sn,_=lst[(j+1)%n]
            dp=(s-sp)%Lr or Lr; dn=(sn-s)%Lr or Lr
            pe=s-dp+ext[j-1][1]; ne=s+dn+ext[(j+1)%n][0]
            lo=max(lo,((s+ext[j][0])+pe)/2); hi=min(hi,((s+ext[j][1])+ne)/2)
        bounds.append((lo,hi))
    for j,(s,i) in enumerate(lst):
        lo,hi=bounds[j]
        if hi-lo<3: DBG.append(('narrow',B[i][0]['id'])); continue
        pa,pb=pt(r,lo),pt(r,hi); na,nb=nrm(lo),nrm(hi)
        nm=(na+nb); nm/=np.linalg.norm(nm)
        if na@nb<math.cos(math.radians(30)):
            na=nb=nm
        pm=(pa+pb)/2
        dd=min(ray_depth(pa+(pb-pa)*0.1,nm,P,DEPTH),ray_depth(pm,nm,P,DEPTH),ray_depth(pb+(pa-pb)*0.1,nm,P,DEPTH))
        hb=((np.array(B[i][1].exterior.coords)-pa)@nm).max()+3
        dd=max(dd,min(hb,DEPTH)); dd=max(12,math.floor(dd))
        poly=Polygon([pa-na*6,pb-nb*6,pb+nb*dd/(nb@nm),pa+na*dd/(na@nm)])
        if not poly.is_valid:
            tm_=(pb-pa)/np.linalg.norm(pb-pa); nn=np.array([-tm_[1],tm_[0]])
            if nn@nm<0: nn=-nn
            poly=Polygon([pa-nn*6,pb-nn*6,pb+nn*dd,pa+nn*dd])
        RAW=poly
        poly=poly.intersection(P).difference(OBST.buffer(0.01))
        poly=shapely.make_valid(poly)
        parts=[p for p in getattr(poly,'geoms',[poly]) if p.geom_type=='Polygon' and p.area>1]
        if not parts: DBG.append(('empty',B[i][0]['id'])); continue
        poly=shapely.set_precision(unary_union(parts),0.01)
        qm,tm,_=inward(r,P,(lo+hi)/2)
        lots[i]=poly; fr[i]=(qm,tm,nm,r,lo,hi); PRI[i]=(k,j,nm)
        if not poly.intersects(B[i][1]): DBG.append(('nohit',B[i][0]['id'],RAW.is_valid,round(RAW.area),round(RAW.buffer(0).intersection(B[i][1]).area,1),round(lo,1),round(hi,1),round(Lr,1),round(B[i][1].intersection(OBST).area/B[i][1].area,2),round(B[i][1].intersection(P).area/B[i][1].area,2),round(dd,1),round(hb,1),round(B[i][1].distance(Polygon([pa,pb,pb+nb*dd/(nb@nm),pa+na*dd/(na@nm)])),1),round(float(nm@(np.array(B[i][1].centroid.coords[0])-pm)),1)))
# runs: consecutive lots on the same ring whose normals differ < 20 deg
run={}
byring={}
for i,(k,j,nm) in PRI.items(): byring.setdefault(k,[]).append((j,i,nm))
for k,lst2 in byring.items():
    lst2.sort(); cur=[lst2[0]]
    groups=[]
    for x in lst2[1:]:
        if x[2]@cur[-1][2]>math.cos(math.radians(20)): cur.append(x)
        else: groups.append(cur); cur=[x]
    groups.append(cur)
    if len(groups)>1 and groups[0][0][2]@groups[-1][-1][2]>math.cos(math.radians(20)):
        groups[0]=groups[-1]+groups[0]; groups.pop()
    for g in groups:
        ln=sum(fr[i][5]-fr[i][4] for _,i,_ in g)
        for _,i,_ in g: run[i]=ln
taken=None
for i in sorted(lots,key=lambda i:-run.get(i,0)):
    L=lots[i] if taken is None else shapely.set_precision(lots[i].difference(taken),0.01)
    lots[i]=L
    taken=L if taken is None else shapely.set_precision(taken.union(L),0.01)
final={}
for i,L in lots.items():
    L=L.buffer(-0.05).buffer(0.05)
    parts=[p for p in getattr(L,'geoms',[L]) if p.geom_type=='Polygon' and p.intersects(B[i][1])]
    if parts: final[i]=parts[0]
from collections import Counter; print(Counter(x[0] for x in DBG)); print(DBG[:25])
# rectify irregular lots: largest clean rectangle around the house inside the lot
nrect=0
for i,L in list(final.items()):
    if L.area/L.minimum_rotated_rectangle.area>=0.8: continue
    qm,tm,nm,r,lo,hi=fr[i]
    hc=np.array(B[i][1].exterior.coords); ht=(hc-qm)@tm; hn=(hc-qm)@nm
    lc=np.array(L.exterior.coords); lt=(lc-qm)@tm; ln=(lc-qm)@nm
    best=None
    for m in (8,6,4,2.5,1.5,0.8):
        for back in np.arange(ln.max(),hn.max()+1.5,-2.0):
            t0,t1=ht.min()-m,ht.max()+m; n0=min(hn.min(),0)-6; n1=back
            Rr=Polygon([qm+tm*t0+nm*n0,qm+tm*t1+nm*n0,qm+tm*t1+nm*n1,qm+tm*t0+nm*n1])
            cnd=Rr.intersection(L)
            if Rr.difference(L).difference(ROAD.buffer(0.5)).area<0.03*Rr.area+1:
                if best is None or cnd.area>best.area: best=cnd
                break
        if best is not None: break
    if best is not None and best.area>40:
        best=shapely.make_valid(best); parts=[p for p in getattr(best,'geoms',[best]) if p.geom_type=='Polygon' and p.intersects(B[i][1])]
        if parts: final[i]=max(parts,key=lambda p:p.area); nrect+=1
drop=[i for i,L in final.items() if L.area/L.minimum_rotated_rectangle.area<0.72]
for i in drop: del final[i]
others_u=unary_union(list(final.values()))
small=0
for i in drop:
    qm,tm,nm,r,lo,hi=fr[i]
    hc=np.array(B[i][1].exterior.coords); ht=(hc-qm)@tm; hn=(hc-qm)@nm
    for m,bk in ((4,12),(3,8),(2,5),(1,3)):
        Rr=Polygon([qm+tm*(ht.min()-m)+nm*(min(hn.min(),0)-6),qm+tm*(ht.max()+m)+nm*(min(hn.min(),0)-6),qm+tm*(ht.max()+m)+nm*(hn.max()+bk),qm+tm*(ht.min()-m)+nm*(hn.max()+bk)])
        c=Rr.difference(ROAD).difference(OBST).difference(others_u)
        c=shapely.make_valid(c); parts=[p for p in getattr(c,'geoms',[c]) if p.geom_type=='Polygon' and p.intersects(B[i][1])]
        if parts:
            p=max(parts,key=lambda p:p.area)
            if p.area/p.minimum_rotated_rectangle.area>=0.85 and p.buffer(0.2).contains(B[i][1]):
                final[i]=p; others_u=others_u.union(p); small+=1; break
print('small rect lots',small)
# remaining uncovered houses near a street: house-aligned yard inside its Voronoi cell
cents=[B[i][1].centroid for i in range(len(B))]
VOR=shapely.voronoi_polygons(MultiPoint([(c.x,c.y) for c in cents]),extend_to=FRAME.buffer(200))
VC=list(VOR.geoms); VT=STRtree(VC)
cover=unary_union(list(final.values())); extra=0
for i in cand:
    g=B[i][1]
    if g.distance(S)>20 or g.intersection(cover).area>0.5*g.area: continue
    cell=[VC[j] for j in VT.query(cents[i]) if VC[j].contains(cents[i])]
    if not cell: continue
    Rr=g.minimum_rotated_rectangle.buffer(6,join_style=2)
    c=Rr.intersection(cell[0]).intersection(Z).difference(cover)
    c=shapely.make_valid(c); parts=[p for p in getattr(c,'geoms',[c]) if p.geom_type=='Polygon' and p.intersects(g)]
    if not parts: continue
    p=max(parts,key=lambda p:p.area)
    if p.area/p.minimum_rotated_rectangle.area<0.8:
        p=shapely.make_valid(p.minimum_rotated_rectangle.intersection(c)); p=max([q for q in getattr(p,'geoms',[p]) if q.geom_type=='Polygon'] or [p],key=lambda q:q.area)
    if p.geom_type=='Polygon' and p.area>=60 and p.area/p.minimum_rotated_rectangle.area>=0.75:
        final[i]=p; cover=cover.union(p); extra+=1
        if i not in fr:
            q0=np.array(nearest_points(g,S)[1].coords[0]); cc=np.array(g.centroid.coords[0]); nv_=(cc-q0)/max(np.linalg.norm(cc-q0),1e-6); tv_=np.array([nv_[1],-nv_[0]])
            fr[i]=(q0,tv_,nv_,None,0,0)
print('house-aligned yards',extra)
print('rectified',nrect,'dropped irregular',len(drop))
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
