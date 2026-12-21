import sys, json, shapely.affinity, math, numpy as np
from lib import *
from render import loc
from shapely.geometry import Polygon
from shapely.strtree import STRtree
h,D,t=load(sys.argv[1])
S=loc(to_m(D['streets'])); SB=S.boundary
fs=D['buildings']['features']
G=[loc(to_m(f['geometry'])) for f in fs]; A=np.array([g.area for g in G]); C=np.array([[g.centroid.x,g.centroid.y] for g in G])
def frame(g):
    mr=g.minimum_rotated_rectangle; cs=np.array(mr.exterior.coords)[:4]
    e1=cs[1]-cs[0]; e2=cs[2]-cs[1]
    if np.linalg.norm(e1)<np.linalg.norm(e2): cs=np.roll(cs,-1,0); e1=cs[1]-cs[0]; e2=cs[2]-cs[1]
    L=np.linalg.norm(e1); W=np.linalg.norm(e2); return cs[0],e1/L,e2/W,L,W
def shrink(g,Ln,Wn):
    o,a,b,L,W=frame(g)
    from shapely.ops import nearest_points
    q=np.array(nearest_points(g,SB)[0].coords[0])
    qa=(q-o)@a; qb=(q-o)@b
    a0=0 if qa<L/2 else L-Ln; b0=0 if qb<W/2 else W-Wn
    P=[o+a*(a0+x)+b*(b0+y) for x,y in [(0,0),(Ln,0),(Ln,Wn),(0,Wn)]]
    return Polygon(P)
log=[]
big=[]
TT=STRtree(G)
for i,f in enumerate(fs):
    p=f['properties']
    if p.get('special') or p.get('num') or p['id'] in ('path181',) or p['origin']=='план-спогад ринку': continue
    d=np.hypot(*(C-C[i]).T); idx=np.argsort(d)[1:11]; med=np.median(A[idx]); r=A[i]/med
    disk=G[i].centroid.buffer(60); dens=sum(G[j].intersection(disk).area for j in TT.query(disk))/disk.area
    if A[i]>=600 or (A[i]>=400 and r>=4.9) or (dens<0.15 and A[i]>=330 and r>=3.0): big.append(i)
for i in big:
    o,a,b,L,W=frame(G[i]); Ln=min(L,20.0); Wn=min(W,10.0)
    if Ln<W: Ln=min(L,max(Wn,Ln))
    n=shrink(G[i],Ln,Wn)
    k=0
    while n.intersection(S.buffer(0.5)).area>0.01 and k<40:
        from shapely.ops import nearest_points
        q=np.array(nearest_points(n,SB)[1].coords[0]); cc=np.array(n.centroid.coords[0]); v=(cc-q)/np.linalg.norm(cc-q)
        n=shapely.affinity.translate(n,*(v*0.5)); k+=1
    log.append((fs[i]['properties']['id'],round(A[i]),round(n.area))); G[i]=n
row=['sk-v3-034','sk-v3-035','sk-v3-036','sk-v3-037']
for i,f in enumerate(fs):
    if f['properties']['id'] in row:
        o,a,b,L,W=frame(G[i]); n=shrink(G[i],L*0.72,W*0.75); log.append((f['properties']['id'],round(A[i]),round(n.area))); G[i]=n
changed={x[0] for x in log}
def from_local(g): return shapely.transform(g, lambda c: np.column_stack([c[:,0]+X0, Y1-c[:,1]]))
for i,f in enumerate(fs):
    if f['properties']['id'] in changed:
        g=G[i]; f['geometry']=to_ll(from_local(g)); p=f['properties']
        o,a,b,L,W=frame(g); p['area_m2']=round(g.area,1); p['length_m']=round(L,1); p['width_m']=round(W,1)
        p['note']='зменшено у v10d (на плані власника була завелика фігура)' if f['properties']['id'] not in row else 'зменшено у v10d на прохання власника'
# overlap check
T=STRtree(G)
for i,f in enumerate(fs):
    if f['properties']['id'] in changed:
        for j in T.query(G[i]):
            if j!=i and G[i].intersection(G[j]).area>0.1: print('overlap',f['properties']['id'],fs[j]['properties']['id'],round(G[i].intersection(G[j]).area,1))
        if G[i].intersection(S).area>0.1: print('on street',f['properties']['id'])
json.dump(log,open('shrink_log.json','w'),ensure_ascii=False)
for x in log: print(x)
save(h,D,t,sys.argv[2])
