"""v3: blocks, parcels (strips per house), gardens, clipped fields."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np, model
from shapely.geometry import Polygon, Point, LineString, MultiLineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from collections import Counter
OUT='/home/claude/plan-mista/'
M=pickle.load(open(OUT+'v3/model.pkl','rb')); S=pickle.load(open(OUT+'v3/streets.pkl','rb'))
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb')); F=pickle.load(open(OUT+'work/final.pkl','rb'))
B=[b['g'] for b in M['buildings']]; SU=M['SU']; SUn=M['SUn']; water=M['water']
f=model.build('tps',0.03)
frame=Polygon(f(np.array([[0,0],[2204,0],[2204,2117],[0,2117]])))
log=Counter()
blocks=frame.difference(SUn.buffer(0.01)).difference(water)
blocks=[b for b in (blocks.geoms if blocks.geom_type=='MultiPolygon' else [blocks]) if b.area>300]
btree=STRtree(B)
town=[]
for bl in blocks:
    idx=[i for i in btree.query(bl) if bl.contains(B[i].centroid)]
    if idx: town.append((bl,idx))
log['кварталів з будинками']=len(town)
parcel_lines=[]; gardens=[]; backyards=[]; strips=[]
massU=unary_union([g['_g'] for g in F['gardens']]+[g for p,g in pickle.load(open(OUT+'work/final_build_stage1.pkl','rb'))['mer']])
def tangent(ring,u):
    a=np.array(ring.interpolate(max(0,u-3)).coords[0]); b=np.array(ring.interpolate(min(ring.length,u+3)).coords[0]); t=b-a; return t/(np.linalg.norm(t)+1e-9)
for bl,idx in town:
    ring=bl.exterior
    front=ring.intersection(SUn.buffer(1.0))
    if front.is_empty: continue
    items=[]
    for i in idx:
        g=B[i]; c=g.centroid
        if ring.distance(g)>22: continue
        u=ring.project(c); q=np.array(ring.interpolate(u).coords[0])
        if not front.buffer(1.5).contains(Point(q)): continue
        t=tangent(ring,u); xy=np.array(g.exterior.coords)[:-1]
        proj=(xy-q)@t
        xy4=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
        e1=xy4[1]-xy4[0]; e2=xy4[2]-xy4[1]; ax_=e1 if np.linalg.norm(e1)>=np.linalg.norm(e2) else e2; ax_=ax_/np.linalg.norm(ax_)
        items.append((u,u+proj.min(),u+proj.max(),i,ax_))
    if len(items)<1: continue
    items.sort()
    cuts=[]
    for a,b in zip(items[:-1],items[1:]):
        gap0,gap1=a[2],b[1]
        if gap1-gap0>60:   # long gap: cut near each house
            cuts+= [a[2]+6, b[1]-6]
        else: cuts.append((gap0+gap1)/2)
    cuts=[items[0][1]-6]+cuts+[items[-1][2]+6]
    axes=[it[4] for it in items]; us=np.array([it[0] for it in items])
    prev=None
    for u in cuts:
        u=u%ring.length; P=np.array(ring.interpolate(u).coords[0])
        if not front.buffer(1.5).contains(Point(P)): continue
        t=tangent(ring,u); n=np.array([-t[1],t[0]])
        if not bl.contains(Point(P+n*1.0)): n=-n
        if not bl.contains(Point(P+n*1.0)): continue
        k=int(np.argmin(np.abs(us-u))); ax_=axes[k]
        if abs(ax_@n)>np.cos(np.radians(50)): n=ax_ if ax_@n>0 else -ax_   # follow strip direction of the houses
        ray=LineString([P,P+n*140]); inter=ray.intersection(bl)
        seg=None
        for gpart in (inter.geoms if hasattr(inter,'geoms') else [inter]):
            if gpart.geom_type=='LineString' and gpart.distance(Point(P))<0.5: seg=gpart; break
        if seg is None: continue
        D=seg.length; far=Point(seg.coords[-1])
        L=D/2 if far.distance(SUn)<2 else D
        L=min(L,75)
        if L<8: continue
        ln=LineString([P+n*0.3,P+n*L]); parcel_lines.append(ln); log['межі ділянок']+=1
        if prev is not None and prev[0] is bl and abs(u-prev[1])<70:
            q=Polygon([prev[2].coords[0],prev[2].coords[1],ln.coords[1],ln.coords[0]]).buffer(0)
            if q.is_valid and q.area>60: strips.append((bl,q))
        prev=(bl,u,ln)
PM=pickle.load(open(OUT+'work/prob_meta.pkl','rb')); T=PM['T']
import cv2
PH=np.load(OUT+'work/photo_crop.npy').astype(np.float32)
g_=cv2.GaussianBlur(PH,(0,0),1.5); mu=cv2.blur(g_,(61,61)); dark=(g_<mu-18).astype(np.float32)
from rasterio.features import rasterize
from rasterio.transform import Affine
Bu=unary_union(B)
for bl,q in strips:
    back=q.difference(SUn.buffer(14)).difference(Bu.buffer(1.2)).buffer(-1.2)
    if back.is_empty or back.area<60: continue
    x0,y0,x1,y1=back.bounds
    c0=int((x0-T.c)/T.a); c1=int((x1-T.c)/T.a)+1; r0=int((T.f-y1)/T.a); r1=int((T.f-y0)/T.a)+1
    if c0<0 or r0<0 or c1>PM['W'] or r1>PM['H']: continue
    m=rasterize([(back,1)],out_shape=(r1-r0,c1-c0),transform=Affine(T.a,0,T.c+c0*T.a,0,T.e,T.f+r0*T.e)).astype(bool)
    if not m.any(): continue
    fr=float(dark[r0:r1,c0:c1][m].mean())
    if fr>0.22:
        for p in (back.geoms if hasattr(back,'geoms') else [back]):
            if p.geom_type=='Polygon' and p.area>60: gardens.append(p.simplify(0.5))
log['смуг ділянок']=len(strips)
log['садів']=len(gardens)
# clip parcel lines: stop at earlier lines and at buildings
clean=[]; Bt=STRtree(B)
for ln in sorted(parcel_lines,key=lambda l:-l.length):
    P0=Point(ln.coords[0]); cut=ln.length
    for o in clean:
        x=ln.intersection(o)
        if not x.is_empty and x.geom_type=='Point': cut=min(cut,ln.project(x)-0.5)
    for j in Bt.query(ln):
        x=ln.intersection(B[j].buffer(0.8))
        if not x.is_empty: cut=min(cut,ln.project(Point(x.coords[0]) if x.geom_type=='LineString' else x.centroid))
    if cut>=8:
        from shapely.ops import substring
        clean.append(substring(ln,0,cut))
log['межі ділянок після обрізання']=len(clean)
parcel_lines=clean
townU=unary_union([q for bl,q in strips]+[b.buffer(10,join_style=2) for b in B]+gardens).buffer(6,join_style=2).buffer(-6,join_style=2).simplify(2)
fields=[]
for g in G:
    if g['layer']=='Поля' and g['tag']=='path':
        p=unary_union([Polygon(r).buffer(0) for r,c in zip(g['rings_utm'],g['closed']) if c and len(r)>2])
        q=p.difference(townU).difference(SU.buffer(1.5)).buffer(-1,join_style=2).buffer(1,join_style=2)
        if not q.is_empty: fields.append((g['id'],q))
meadows=[]
for g in G:
    if g['layer']=='Зелені ділянки біля річок, і тд.' and g['tag']=='path':
        p=unary_union([Polygon(r).buffer(0) for r,c in zip(g['rings_utm'],g['closed']) if c and len(r)>2])
        if p.area<5000: continue
        q=p.difference(townU).difference(SU.buffer(1.0)).difference(water)
        if not q.is_empty: meadows.append(q)
pickle.dump(dict(blocks=blocks,town=[t[0] for t in town],parcel_lines=parcel_lines,gardens=gardens,fields=fields,meadows=meadows,frame=frame),open(OUT+'v3/parcels.pkl','wb'))
print(dict(log), 'fields',len(fields),'meadows',len(meadows))
