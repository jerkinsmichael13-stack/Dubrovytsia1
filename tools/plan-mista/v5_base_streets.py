"""v3: rebuild street network: snap/merge centrelines, prune spurs, photo-offset correction, DP + Chaikin, constant widths."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, csv, numpy as np
from shapely.geometry import LineString, Point, MultiLineString
from shapely.ops import linemerge, unary_union, snap, nearest_points
OUT='/home/claude/plan-mista/'
import sys
DST=sys.argv[1] if len(sys.argv)>1 else OUT+'v3/streets.pkl'
from shapely.geometry import Polygon
from shapely.ops import unary_union as _uu
_G0=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
OWNB=_uu([Polygon(r).buffer(0) for g in _G0 if g['layer']=='Будинки' and g['id']!='path204' for r in g['rings_utm'] if len(r)>2 and Polygon(r).buffer(0).area<2000])
C=pickle.load(open(OUT+'work/centrelines.pkl','rb'))
chk={r['id']:r for r in csv.DictReader(open(OUT+'work/street_check.csv'))}
MAIN={'bb017','bb021','bb018','path927','path917'}
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
from shapely.geometry import Polygon
def pw(src):
    gr=[g for g in G if g['id']==src]
    if not gr: return 0
    ps=[Polygon(r).buffer(0) for r,c in zip(gr[0]['rings_utm'],gr[0]['closed']) if c and len(r)>2]
    L=sum(LineString(c['utm']).length for c in C if c['src_id']==src)
    return sum(p.area for p in ps)/L if L else 0
lines=[]
for k,c in enumerate(C):
    L=LineString(c['utm'])
    if c['kind']=='street': cl='main' if c['src_id'] in MAIN else ('ordinary' if pw(c['src_id'])>=8 else 'lane')
    else: cl='road' if pw(c['src_id'])>=7 else 'field'
    # photo correction: shift along normal by consistent photo offset
    r=chk.get(f'cl{k}'); sh=0.0
    if r and cl!='field':
        off=float(r['photo_off_med']); mad=float(r['photo_off_mad']); n=int(r['n_photo'])
        if abs(off)>=5 and mad<=2.5 and n>=5: sh=float(np.clip(off,-15,15))
    if sh:
        Ls=L.offset_curve(sh,join_style=2) if hasattr(L,'offset_curve') else L.parallel_offset(sh,'left')
        if Ls.geom_type=='LineString' and abs(Ls.length-L.length)<0.3*L.length:
            hw=4.5
            if Ls.buffer(hw).intersection(OWNB).area<=L.buffer(hw).intersection(OWNB).area+5: L=Ls
            else: sh=0
    lines.append(dict(L=L,cls=cl,src=c['src_id'],label=c['plan_label'],k=k,shift=sh))
print('shifted',sum(1 for l in lines if l['shift']), [ (l['k'],l['shift']) for l in lines if l['shift']])
# --- snapping: endpoints to nearby endpoints (cluster 7 m) and to lines (T, 10 m)
def ends():
    return [(i,j,np.array(l['L'].coords[j])) for i,l in enumerate(lines) for j in (0,-1)]
E_=ends(); P=np.array([e[2] for e in E_])
from scipy.cluster.hierarchy import fcluster, linkage
Z=linkage(P,'single'); lab=fcluster(Z,7,'distance')
cent={c:P[lab==c].mean(0) for c in set(lab)}
for (i,j,p),c in zip(E_,lab):
    cs=list(lines[i]['L'].coords); cs[j]=tuple(cent[c]); lines[i]['L']=LineString(cs)
for it in range(2):
    for i,l in enumerate(lines):
        cs=list(l['L'].coords)
        for j in (0,-1):
            p=Point(cs[j]); best=None
            for m,o in enumerate(lines):
                if m==i: continue
                d=o['L'].distance(p)
                if d<10 and (best is None or d<best[0]): best=(d,m)
            if best and best[0]>0.01:
                q=nearest_points(lines[best[1]]['L'],p)[0]; cs[j]=(q.x,q.y)
        l['L']=LineString(cs)
# --- prune dangling short spurs (skeleton artifacts)
def degree(p,excl):
    return sum(1 for m,o in enumerate(lines) if m!=excl and o['L'].distance(Point(p))<0.5)
keep=[]
for i,l in enumerate(lines):
    a,b=l['L'].coords[0],l['L'].coords[-1]
    da,db=degree(a,i),degree(b,i)
    if l['L'].length<22 and (da==0 or db==0) and l['cls'] in('lane','ordinary','main','road'): continue
    if l['L'].length<8: continue
    keep.append(l)
lines=keep
# --- merge per class through degree-2 joins
out=[]
for cl in ['main','ordinary','lane','road','field']:
    ls=[l for l in lines if l['cls']==cl]
    m=linemerge(MultiLineString([l['L'] for l in ls])) if ls else None
    if m is None: continue
    for g in ([m] if m.geom_type=='LineString' else list(m.geoms)):
        lab=None
        for l in ls:
            if l['label'] and l['L'].buffer(2).intersection(g).length>0.5*l['L'].length: lab=l['label']
        out.append(dict(L=g,cls=cl,label=lab))
def chaikin(a,n=3):
    for _ in range(n):
        q=[a[0]]
        for p0,p1 in zip(a[:-1],a[1:]): q+=[0.75*p0+0.25*p1,0.25*p0+0.75*p1]
        q.append(a[-1]); a=np.array(q)
    return a
for o in out:
    tol=3.0 if o['cls'] in('main','ordinary','road') else 2.2
    s=o['L'].simplify(tol)
    a=np.array(s.coords)
    o['L']=LineString(chaikin(a,3)) if len(a)>2 else s
out=[o for o in out if not (o['L'].length<70 and Point(o['L'].coords[0]).distance(Point(o['L'].coords[-1]))<4)]
W={'main':12.0,'ordinary':9.0,'lane':6.0,'road':7.0,'field':3.5}
pickle.dump(dict(lines=out,W=W),open(DST,'wb'))
from collections import Counter; print(Counter(o['cls'] for o in out), len(out))
