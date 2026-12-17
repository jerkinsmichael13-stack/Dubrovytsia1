"""v3: regularised buildings against rebuilt streets."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, nearest_points
from shapely.strtree import STRtree
from shapely import affinity
from collections import Counter, defaultdict
OUT='/home/claude/plan-mista/'
S=pickle.load(open(OUT+'v3/streets.pkl','rb')); W=S['W']
S1=pickle.load(open(OUT+'work/final_build_stage1.pkl','rb'))
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb')); Mm=pickle.load(open(OUT+'work/memory.pkl','rb'))
prob=np.load(OUT+'work/prob.npy').astype(np.float32); PM=pickle.load(open(OUT+'work/prob_meta.pkl','rb')); T=PM['T']
def roofp(g):
    x0,y0,x1,y1=g.bounds
    c0=int((x0-T.c)/T.a); c1=int((x1-T.c)/T.a)+1; r0=int((T.f-y1)/T.a); r1=int((T.f-y0)/T.a)+1
    if c0<0 or r0<0 or c1>PM['W'] or r1>PM['H']: return None
    from rasterio.features import rasterize
    from rasterio.transform import Affine
    m=rasterize([(g,1)],out_shape=(r1-r0,c1-c0),transform=Affine(T.a,0,T.c+c0*T.a,0,T.e,T.f+r0*T.e)).astype(bool)
    return float(prob[r0:r1,c0:c1][m].mean()) if m.any() else None
# street space
mk=[p for p in Mm['polys'] if p['kind']=='ринок'][0]['_g']
street_polys=[o['L'].buffer(W[o['cls']]/2,cap_style=1,join_style=1) for o in S['lines']]
SU=unary_union(street_polys+[mk.buffer(0)]).buffer(3,join_style=1).buffer(-3,join_style=1)  # fillets at junctions
SUn=unary_union([o['L'].buffer(W[o['cls']]/2) for o in S['lines'] if o['cls']!='field']+[mk]).buffer(3).buffer(-3)  # for frontages (field paths excluded)
water=unary_union([Polygon(r).buffer(0) for g in G if g['layer']=='Вода' for r,c in zip(g['rings_utm'],g['closed']) if c and len(r)>2])
edge=SUn.boundary
log=Counter()
def mrr(P):
    xy=np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]
    e1=np.linalg.norm(xy[1]-xy[0]); e2=np.linalg.norm(xy[2]-xy[1])
    v=(xy[1]-xy[0]) if e1>=e2 else (xy[2]-xy[1])
    return max(e1,e2),min(e1,e2),np.degrees(np.arctan2(v[1],v[0]))
def tangent_at(pt):
    # boundary component containing nearest point
    q=nearest_points(edge,pt)[0]
    comps=[edge] if edge.geom_type=='LineString' else list(edge.geoms)
    L=min(comps,key=lambda c:c.distance(q)); u=L.project(q)
    a=np.array(L.interpolate(max(0,u-5)).coords[0]); b=np.array(L.interpolate(min(L.length,u+5)).coords[0])
    t=b-a; t/=np.linalg.norm(t)+1e-9
    return np.array(q.coords[0]),t
def rect(c,t,along,depth):
    n=np.array([-t[1],t[0]])
    pts=[c+t*along/2+n*depth/2,c-t*along/2+n*depth/2,c-t*along/2-n*depth/2,c+t*along/2-n*depth/2]
    return Polygon(pts)
cands=[]
for p,g in S1['own']:
    for q in ([g] if g.geom_type=='Polygon' else list(g.geoms)): cands.append(dict(g=q,origin='план власника',prio=2,src=p['id']))
for p,g in S1['big_keep']:
    q=g if g.geom_type=='Polygon' else max(g.geoms,key=lambda z:z.area); r=roofp(q)
    if r is not None and r>=0.45: cands.append(dict(g=q,origin='план власника (велика будівля)',prio=1,src=p['id'],large=True))
    else: log['мала маса без даху → сад']+=1
massU=unary_union([g for p,g in S1['mer']]).buffer(3)
import v3_bright
from rasterio.features import rasterize as _rz
_reg=_rz([(massU.difference(SU.buffer(0.7)),1)],out_shape=(PM['H'],PM['W']),transform=T).astype(np.uint8)
BR=v3_bright.detect(0.8,_reg)
for d in BR:
    R=d['R']
    if not massU.contains(R.centroid): continue
    if d['z']<1.1 or d['L']/d['W']<1.6 or d['fill']<0.58: log['яскравий дах: слабкий']+=1; continue
    if R.intersects(SUn): log['яскравий дах: на вулиці']+=1; continue
    q,t=tangent_at(R.centroid); dist=R.distance(SUn)
    L,Wd,ang=mrr(R); tang=np.degrees(np.arctan2(t[1],t[0])); dev=abs(((ang-tang)+45)%90-45)
    if dist>25:
        log['яскравий дах: далеко від вулиці або косо']+=1; continue
    cands.append(dict(g=R,origin='за аерофото',prio=3,src='bright',score=d['z'],photo=True))
    log['яскравий дах: кандидат']+=1
rel={g['id']:g for g in G if g['layer']=='Релігійні споруди'}
specials=[]
for gid,nm in [('path1','Костел'),('path3','Миколаївська церква'),('bb010','Велика синагога'),('bb008','Дім священника')]:
    specials.append(dict(g=Polygon(rel[gid]['rings_utm'][0]).buffer(0),origin='план власника (особлива будівля)',prio=0,src=gid,special=nm))
for c in cands:
    if c['src']=='path150': c['special']='Церква Різдва Пресвятої Богородиці'; c['prio']=0; c['large']=True
# regularise
placed=[]
def ok(R,others):
    if R.intersects(SU.buffer(0.4)) or R.intersects(water): return False
    return not any(R.intersects(o.buffer(0.6)) for o in others)
tree_geoms=[]
setb=defaultdict(list)
# pass 1: measure setbacks of owner houses per frontage key
for c in cands:
    if c['origin']!='план власника': continue
    q,t=tangent_at(c['g'].centroid); L,Wd,ang=mrr(c['g'])
    d=c['g'].distance(SUn)
    if d<20: setb[(round(q[0]/60),round(q[1]/60))].append(d)
def setback_at(q):
    k=(round(q[0]/60),round(q[1]/60)); v=[x for dx in(-1,0,1) for dy in(-1,0,1) for x in setb.get((k[0]+dx,k[1]+dy),[])]
    return float(np.clip(np.median(v),0.5,3.0)) if len(v)>=3 else 1.5
out=[]
for s in specials:
    g=s['g']
    if g.intersects(SU): g=g.difference(SU.buffer(0.5)); log['особлива: обрізано по вулиці']+=1
    s['g']=g; out.append(s)
_br=[c['g'].centroid for c in cands if c.get('photo')]
_n=len(cands)
cands=[c for c in cands if not (c['origin']=='план власника (велика будівля)' and any(c['g'].contains(p) for p in _br))]
log['мала маса замінена дахами з фото']+=_n-len(cands)
for c in cands:
    if c['origin']=='план власника (велика будівля)': c['large']=False
cands.sort(key=lambda c:(c['prio'],-c['g'].area))
for c in cands:
    g=c['g']; L,Wd,ang=mrr(g); ctr=np.array(g.centroid.coords[0])
    q,t=tangent_at(g.centroid)
    d=g.centroid.distance(SUn)
    tang=np.degrees(np.arctan2(t[1],t[0]))
    dd=abs(((ang-tang)+90)%180-90)
    eaves=dd<=45
    large=c.get('large') or (c['origin'].startswith('план') and g.area>=220)
    if c.get('special'):
        Lc,Wc=L,Wd
    elif large:
        Lc,Wc=min(L,40),min(Wd,22)
    elif c.get('photo'):
        Lc,Wc=float(np.clip(L,8,24)),float(np.clip(Wd*1.6,5.5,8.5))
    else:
        Lc,Wc=float(np.clip(L,8,15)),float(np.clip(Wd,5.5,9.5))
        if Wc>Lc: Lc,Wc=Wc,Lc
    along,depth=(Lc,Wc) if eaves else (Wc,Lc)
    n_in=(ctr-q); nn=np.linalg.norm(n_in)
    if nn<1e-6: log['центр на вулиці → відкинуто']+=1; continue
    n_in/=nn
    if g.centroid.within(SUn): n_in=-n_in  # centroid inside street: flip
    front=d-depth/2
    dev90=abs(((ang-tang)+45)%90-45)
    if dev90>20 and not c.get('special'):
        # keep own axis (houses aligned to parcel strips, not to a diagonal street)
        t=np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))]); along,depth=Lc,Wc
        n_in=np.array([-t[1],t[0]])
        R=rect(ctr,t,along,depth); kind='власна вісь'
        done=False
        for sh in (0,1,-1,2,-2,3,-3):
            for pu in (0,1.5,3,-1.5,-3):
                R2=affinity.translate(R,*(t*sh+n_in*pu))
                if ok(R2,[o['g'] for o in out if o['g'].distance(R2)<40]): R=R2; done=True; break
            if done: break
        if not done: log[f"відкинуто: перекриття ({c['origin']})"]+=1; continue
        log[f"{kind}: {c['origin']}"]+=1
        out.append(dict(g=R,origin=c['origin'],src=c['src'],special=c.get('special'),score=c.get('score'),kind=kind,large=large)); continue
    if front<=20:
        s=setback_at(q); pos=q+n_in*(s+depth/2); kind='фасад'
    else:
        pos=ctr; kind='двір'
        if not large: 
            along,depth=(min(along,12),min(depth,12))
    R=rect(pos,t,along,depth)
    done=False
    for shift in (0,1,-1,2,-2,3,-3):
        for push in (0,1.5,3):
            R2=affinity.translate(R,*(t*shift+n_in*push))
            if ok(R2,[o['g'] for o in out if o['g'].distance(R2)<40]):
                R=R2; done=True; break
        if done: break
    if not done:
        log[f"відкинуто: перекриття ({c['origin']})"]+=1; continue
    log[f"{kind}: {c['origin']}"]+=1
    out.append(dict(g=R,origin=c['origin'],src=c['src'],special=c.get('special'),score=c.get('score'),kind=kind,large=large))
pickle.dump(dict(buildings=out,SU=SU,SUn=SUn,water=water),open(OUT+'v3/model.pkl','wb'))
for k,v in sorted(log.items()): print(k,v)
print('total',len(out))
