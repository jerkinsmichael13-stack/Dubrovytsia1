"""For owner buildings that still sit in the cleaned street after a ≤5 m move: change the street, not the building.
(a) street end runs into the building -> shorten the street to stop before it; (b) otherwise shift the street line sideways (≤ 8 m) locally."""
import pickle, numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import substring, unary_union
OUT='/home/claude/plan-mista/'
S5=pickle.load(open(OUT+'v5/streets.pkl','rb')); B=pickle.load(open(OUT+'v5/build.pkl','rb')); W=S5['W']
lines=S5['lines']; S5['fixlog']=[]; log=S5['fixlog']
allown=unary_union([d['orig'] for d in B['out'].values()])
for k,why in B['outl']:
    g=B['out'][k]['g']
    for o in lines:
        if o['cls']=='field': continue
        L=o['L']; hw=W[o['cls']]/2
        if not L.buffer(hw).intersects(g): continue
        u0=L.project(g.centroid); da=u0; db=L.length-u0
        def is_dead(pt):
            return all(q['L'].distance(Point(pt))>=1.5 for q in lines if q is not o)
        endA=is_dead(L.coords[0]); endB=is_dead(L.coords[-1])
        if (da<45 and endA) or (db<45 and endB):     # building at a real dead end: stop the street before it
            cut=g.buffer(hw+0.8)
            if (da<45 and endA) and (not (db<45 and endB) or da<db):
                u=max(L.project(Point(c)) for c in cut.exterior.coords if L.project(Point(c))<u0+hw+5)
                o['L']=substring(L,min(u,L.length-1),L.length)
            else:
                u=min(L.project(Point(c)) for c in cut.exterior.coords if L.project(Point(c))>u0-hw-5)
                o['L']=substring(L,0,max(u,1))
            log.append((k,o['cls'],'вулицю вкорочено перед будинком'))
        else:                 # shift the line locally (smooth bump) away from the building
            cs=np.array(L.coords); best=None
            for side in (1,-1):
                for s in np.arange(1,8.01,0.5):
                    new=[]
                    for p in cs:
                        u=L.project(Point(p)); w=np.exp(-((u-u0)/40.0)**2)
                        a=np.array(L.interpolate(max(0,u-2)).coords[0]); b=np.array(L.interpolate(min(L.length,u+2)).coords[0]); t=(b-a)/(np.linalg.norm(b-a)+1e-9)
                        new.append(p+np.array([-t[1],t[0]])*side*s*w)
                    L2=LineString(new)
                    if not L2.buffer(hw).intersects(g.buffer(0.3)):
                        hit=L2.buffer(hw).intersection(allown).area
                        if best is None or (s,hit)<(best[0],best[1]): best=(s,hit,L2,side)
                        break
            if best and best[1]<=L.buffer(hw).intersection(allown).area+1:
                o['L']=best[2]; log.append((k,o['cls'],f'вулицю зсунуто на {best[0]} м'))
            else: log.append((k,o['cls'],'не вдалося'))
pickle.dump(S5,open(OUT+'v5/streets.pkl','wb'))
for l in log: print(l)
