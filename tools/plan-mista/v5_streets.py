"""v5 streets: v3 centrelines + closing gaps at dead ends (checked against owner's street layer), Нова joined to the bridge."""
import pickle, numpy as np
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union, nearest_points
from collections import Counter
OUT='/home/claude/plan-mista/'
St=pickle.load(open(OUT+'v5/streets_base.pkl','rb')); G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
lines=[dict(o) for o in St['lines']]
ownst=unary_union([Polygon(r).buffer(0) for g in G if g['layer'] in('Вулиці','Польові дороги і дороги') for r in g['rings_utm'] if len(r)>2]).buffer(2.5)
ownb=unary_union([Polygon(r).buffer(0) for g in G if g['layer']=='Будинки' and g['id']!='path204' for r in g['rings_utm'] if len(r)>2])
log=[]
def dead_ends():
    out=[]
    for i,o in enumerate(lines):
        for j in (0,-1):
            p=Point(o['L'].coords[j])
            if all(q['L'].distance(p)>=1.0 for k,q in enumerate(lines) if k!=i): out.append((i,j,p))
    return out
def chaikin(a,n=2):
    a=np.array(a)
    for _ in range(n):
        q=[a[0]]
        for p0,p1 in zip(a[:-1],a[1:]): q+=[0.75*p0+0.25*p1,0.25*p0+0.75*p1]
        q.append(a[-1]); a=np.array(q)
    return a
def join_end(L,j,target,trim):
    # trim `trim` metres from end j, connect to target, smooth the joint
    from shapely.ops import substring
    trim=min(trim,L.length*0.4)
    core=substring(L,trim,L.length) if j==0 else substring(L,0,L.length-trim)
    cs=list(core.coords)
    cs=[tuple(target)]+cs if j==0 else cs+[tuple(target)]
    a=np.array(cs); k=min(6,len(a)-1)
    if j==0: a=np.vstack([chaikin(a[:k+1],3)[:-1],a[k:]])
    else: a=np.vstack([a[:-k-1],chaikin(a[-k-1:],3)])
    return LineString(a)
def cover(seg): return seg.intersection(ownst).length/max(seg.length,1e-6)
DE=dead_ends(); used=set()
# 1) pairs of dead ends facing each other
for a in range(len(DE)):
    for b in range(a+1,len(DE)):
        i,j,p=DE[a]; k,m,q=DE[b]
        if i==k or a in used or b in used: continue
        d=p.distance(q)
        if d<=22:
            seg=LineString([p,q])
            if cover(seg)>=0.7 and not seg.intersects(ownb):
                mid=((np.array(p.coords[0])+np.array(q.coords[0]))/2)
                lines[i]['L']=join_end(lines[i]['L'],j,mid,30)
                lines[k]['L']=join_end(lines[k]['L'],m,mid,30); used|={a,b}; log.append(('пара кінців',lines[i]['cls'],round(d,1),tuple(np.round(p.coords[0]))))
# 2) dead end -> nearest point of another line
for a,(i,j,p) in enumerate(DE):
    if a in used: continue
    best=None
    for k,o in enumerate(lines):
        if k==i: continue
        d=o['L'].distance(p)
        if best is None or d<best[0]: best=(d,k)
    d,k=best
    if d<1.0 or d>35: continue
    q=nearest_points(lines[k]['L'],p)[0]; seg=LineString([p,q])
    cs0=np.array(lines[i]['L'].coords); a0=cs0[j]; b0=cs0[1] if j==0 else cs0[-2]; tdir=(a0-b0)/np.linalg.norm(a0-b0)
    v=np.array(q.coords[0])-a0; ang=np.degrees(np.arccos(np.clip(v@tdir/max(np.linalg.norm(v),1e-6),-1,1)))
    if (d<=6 or cover(seg)>=0.7 or (d<=25 and ang<35)) and not seg.buffer(1).intersects(ownb):
        lines[i]['L']=join_end(lines[i]['L'],j,q.coords[0],min(10,d+4)); used.add(a); log.append(('до вулиці',lines[i]['cls'],round(d,1),tuple(np.round(p.coords[0]))))
# 3) Нова -> міст: extend the street along the bridge axis (bridge drawn on top)
br=[Polygon(g['rings_utm'][0]).buffer(0) for g in G if g['id']=='path4'][0]
xy=np.array(br.minimum_rotated_rectangle.exterior.coords)[:4]
e=[(np.linalg.norm(xy[(t+1)%4]-xy[t]),t) for t in range(4)]; t=max(e)[1]
mids=[(xy[(t+1)%4]+xy[(t+2)%4])/2,(xy[t]+xy[(t+3)%4])/2]
west,east=sorted(mids,key=lambda m:m[0])
for i,o in enumerate(lines):
    for j in (0,-1):
        p=np.array(o['L'].coords[j])
        if np.linalg.norm(p-west)<15:
            L2=join_end(o['L'],j,west,25); cs=list(L2.coords); cs=[tuple(east)]+cs if j==0 else cs+[tuple(east)]
            lines[i]['L']=LineString(cs); log.append(('Нова — через міст',o['cls'],round(float(np.linalg.norm(p-west)),1),tuple(np.round(p))))
pickle.dump(dict(lines=lines,W=St['W'],log=log,bridge=(west,east)),open(OUT+'v5/streets.pkl','wb'))
print(len(log),Counter(l[0] for l in log))
for l in log: print(l)
