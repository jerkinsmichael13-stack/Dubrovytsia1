"""v9 (копія v7 для етапу «ескіз власника 2026-12-18»; пише в v9/; v7 (копія скрипта v6 з правками другого аудиту; пише в v7/) — v6 buildings (same rules as v5, against the v6 streets; ≥ 0.5 m clear of the street edge so no house touches the kerb line):
v5 buildings: every owner building kept (same id), straightened (rectangle or right-angled L/T), aligned to the street edge,
moved ≤ 5 m to clear streets and neighbours; streets are never cut."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, nearest_points
from shapely.strtree import STRtree
from shapely import affinity
from collections import Counter
OUT='/home/claude/plan-mista/'
V4=pickle.load(open(OUT+'v4/state.pkl','rb')); S5=pickle.load(open(OUT+'v9/streets.pkl','rb')); G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
W=S5['W']
SU=S5['SU']; FP=S5['FP']
CLR=0.5
ext=V4['ext']; SUm=SU.difference(ext); SUc=SUm.buffer(CLR,join_style=1)            # market stays as in v4
edge=SU.boundary
own=V4['own']
# v9: owner shapes that his sketch of 2026-12-18 replaces (oversized blocks under his house rectangles; v9_place.py decide)
import json as _json, os as _os
_DEC=_json.load(open(OUT+'v9/sketch/decisions.json')) if _os.path.exists(OUT+'v9/sketch/decisions.json') else {'replaced':{}}
REPLACED={k for k,v in _DEC['replaced'].items() if v['kind']=='owner_oversized'}
# (the replaced shapes stay in this step, so their neighbours are resolved exactly as in v8; v9_export leaves them out)
REL={'path1':'Костел','path3':'Миколаївська церква','bb010':'Велика синагога','bb008':'Дім священника'}
rel=[(k,Polygon(g['rings_utm'][0]).buffer(0)) for g in G for k in [g['id']] if k in REL]
def bearing(v): return np.degrees(np.arctan2(v[1],v[0]))
def mrr(p):
    xy=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    e1=xy[1]-xy[0]; e2=xy[2]-xy[1]
    return (np.linalg.norm(e1),np.linalg.norm(e2),bearing(e1)) if np.linalg.norm(e1)>=np.linalg.norm(e2) else (np.linalg.norm(e2),np.linalg.norm(e1),bearing(e2))
def edge_tangent(pt):
    q=nearest_points(edge,pt)[0]
    comps=[edge] if edge.geom_type=='LineString' else list(edge.geoms)
    Lc=min(comps,key=lambda c:c.distance(q)); u=Lc.project(q)
    a=np.array(Lc.interpolate(max(0,u-6)).coords[0]); b=np.array(Lc.interpolate(min(Lc.length,u+6)).coords[0]); t=b-a
    return np.array(q.coords[0]),t/(np.linalg.norm(t)+1e-9)
def rectilinear(p,theta):
    c=p.centroid; q=affinity.rotate(p,-theta,origin=c).simplify(0.6)
    if q.geom_type!='Polygon': return None
    pts=np.array(q.exterior.coords)[:-1]
    for it in range(40):
        n=len(pts)
        if n<4: return None
        d=np.roll(pts,-1,0)-pts; hor=np.abs(d[:,0])>=np.abs(d[:,1])
        keep=np.array([hor[i-1]!=hor[i] for i in range(n)])
        if not keep.all() and keep.sum()>=4: pts=pts[keep]; continue
        new=pts.copy()
        for i in range(n):
            j=(i+1)%n
            if hor[i]: m=(pts[i,1]+pts[j,1])/2; new[i,1]=m; new[j,1]=m
            else: m=(pts[i,0]+pts[j,0])/2; new[i,0]=m; new[j,0]=m
        if np.abs(new-pts).max()<1e-3: pts=new; break
        pts=new
    r=Polygon(pts)
    if not r.is_valid or r.area<=0: return None
    return affinity.rotate(r,theta,origin=c)
def straighten(p):
    L,Wd,ang=mrr(p); rr=p.area/p.minimum_rotated_rectangle.area
    near=p.distance(SU)<25
    theta=ang
    if near:
        q,t=edge_tangent(p.centroid); tb=bearing(t)
        dev=((ang-tb)+45)%90-45
        if abs(dev)<=15: theta=ang-dev
    nv=len(LineString(p.exterior.coords).simplify(0.6).coords)-1
    if rr>=0.85 or nv<=5:
        k=np.sqrt(p.area/(L*Wd))
        R=Polygon([(-L/2,-Wd/2),(L/2,-Wd/2),(L/2,Wd/2),(-L/2,Wd/2)]); R=affinity.scale(R,k,k,origin=(0,0))
        R=affinity.rotate(R,theta,origin=(0,0)); R=affinity.translate(R,p.centroid.x,p.centroid.y); return R,'прямокутник'
    R=rectilinear(p,theta)
    if R is not None and abs(R.area-p.area)/p.area<=0.12 and R.hausdorff_distance(p)<=3.0: return R,'прямі кути (L/T)'
    # fallback: same shape, only rotated to the street direction
    return affinity.rotate(p,theta-ang,origin=p.centroid),'лише поворот'
log=Counter(); out={}
for i,p in own:
    R,meth=straighten(p); out[i]=dict(orig=p,g=R,meth=meth); log[meth]+=1
for k,p in rel: out[k]=dict(orig=p,g=p,meth='без змін (особлива)',special=True); log['особлива']+=1
def need_push(g):
    return g.intersection(SUc).area>0.02 or g.intersection(ext).area>0.05
def push_out(g,orig,maxd=5.0):
    """translate g away from street (and market) along the normal of the nearest street edge, minimal distance"""
    if not need_push(g): return g,0.0
    q,t=edge_tangent(g.centroid); n=np.array([-t[1],t[0]])
    if (np.array(g.centroid.coords[0])-q)@n<0: n=-n
    if SU.contains(g.centroid): 
        # centre inside street: go to the side where the owner's original centroid is
        n2=np.array(orig.centroid.coords[0])-q
        if np.linalg.norm(n2)>1e-6 and n2@n<0: n=-n
    for s in np.arange(0.25,maxd+0.01,0.25):
        g2=affinity.translate(g,*(n*s))
        if not need_push(g2): return g2,s
    return None,None
outl=[]
for k,d in out.items():
    if d.get('special'):
        if need_push(d['g']): outl.append((k,'особлива будівля заходить на вулицю'))
        continue
    g,s=push_out(d['g'],d['orig'])
    if g is None:
        g,s=push_out(d['g'],d['orig'],maxd=8.0)
        if g is not None: d['meth']+=f' + відсунуто на {s} м (більше 5 м: будинок на плані стоїть на вулиці)'; log['відсунуто 5–8 м']+=1
    if g is None:
        # allow trimming the street-side up to 15 % area
        g0,_=push_out(d['g'],d['orig'],maxd=3.0) if False else (d['g'],0)
        trimmed=d['g'].difference(SUc).difference(ext.buffer(0.3))
        if trimmed.geom_type!='Polygon': trimmed=max(getattr(trimmed,'geoms',[trimmed]),key=lambda z:z.area)
        if trimmed.area>=0.85*d['orig'].area:
            d['g']=trimmed.minimum_rotated_rectangle if trimmed.area/trimmed.minimum_rotated_rectangle.area>0.9 else trimmed
            d['g']=d['g'] if not need_push(d['g']) else trimmed
            d['meth']+=' + підрізано з боку вулиці'; log['підрізано з боку вулиці']+=1
        else: outl.append((k,'не вдалося відсунути ≤ 5 м')); log['лишилось на вулиці']+=1
    else:
        d['g']=g
        if s: log['відсунуто від вулиці']+=1
# neighbour overlaps: push the smaller one away (≤ remaining budget), else trim the smaller
def disp(d): return Point(d['orig'].centroid).distance(d['g'].centroid)
for it in range(6):
    keys=list(out); tree=STRtree([out[k]['g'] for k in keys]); moved=0
    for a,ka in enumerate(keys):
        for b in tree.query(out[ka]['g']):
            if b<=a: continue
            kb=keys[b]; ga,gb=out[ka]['g'],out[kb]['g']
            if ga.intersection(gb).area<0.005: continue
            small,big=(ka,kb) if ga.area<=gb.area else (kb,ka)
            if out[small].get('special'): small,big=big,small
            gs,gbg=out[small]['g'],out[big]['g']
            v=np.array(gs.centroid.coords[0])-np.array(gbg.centroid.coords[0]); v=v/(np.linalg.norm(v)+1e-9)
            ok=False
            for s in np.arange(0.1,3.01,0.1):
                g2=affinity.translate(gs,*(v*s))
                if g2.intersection(gbg).area<0.005 and not need_push(g2) and Point(out[small]['orig'].centroid).distance(g2.centroid)<=5.0:
                    out[small]['g']=g2; ok=True; moved+=1; break
            if not ok:
                g2=gs.difference(gbg.buffer(0.3))
                if g2.geom_type!='Polygon': g2=max(getattr(g2,'geoms',[g2]),key=lambda z:z.area)
                if g2.area>=0.85*out[small]['orig'].area: out[small]['g']=g2; out[small]['meth']+=' + обрізано по сусіду'; moved+=1
    log[f'розсунуто сусідів, прохід {it+1}']=moved
    if moved==0: break
# stats
D=[];A=[]
for k,d in out.items():
    D.append((Point(d['orig'].centroid).distance(d['g'].centroid),k)); A.append(abs(d['g'].area-d['orig'].area)/d['orig'].area)
D=np.array([x[0] for x in D]); A=np.array(A)
print(dict(log)); print('displacement median',round(np.median(D),2),'p90',round(np.percentile(D,90),2),'max',round(D.max(),2),'>3m',(D>3).sum(),'area change max',round(A.max()*100,1),'% >15%',(A>0.15).sum())
ov_st=sum(1 for d in out.values() if d['g'].intersection(SUm).area>0.05); ov_bb=0
keys=list(out); tree=STRtree([out[k]['g'] for k in keys])
for a,ka in enumerate(keys):
    for b in tree.query(out[ka]['g']):
        if b>a and out[ka]['g'].intersection(out[keys[b]]['g']).area>0.005: ov_bb+=1
print('remaining: on street',ov_st,'building overlaps',ov_bb,'outliers',outl)
# v9: existing buildings are frozen at their v8 geometry (v7/build.pkl of the v8 run, copied to v9/build_v8.pkl): the rerun above
# can differ by a few cm where a new street changes the order of the street-edge rings used for the tangent; the owner's rule is
# that nothing existing moves. Each frozen building is checked against the new streets.
_REF=pickle.load(open(OUT+'v9/build_v8.pkl','rb'))['out']
_fz=0; _hit=[]
for k,d in out.items():
    if k in _REF:
        if not d['g'].equals_exact(_REF[k]['g'],1e-6): _fz+=1
        d['g']=_REF[k]['g']; d['meth']=_REF[k]['meth']
        if k not in REPLACED and d['g'].intersection(SUm).area>0.05: _hit.append(k)
print('v9: frozen to v8 geometry', _fz, 'buildings that the rerun had changed; existing buildings on the new streets:', _hit)
assert not _hit, _hit
pickle.dump(dict(out=out,SU=SU,SUm=SUm,FP=FP,log=log,outl=outl),open(OUT+'v9/build.pkl','wb'))
