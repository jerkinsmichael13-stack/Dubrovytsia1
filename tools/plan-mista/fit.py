import numpy as np, csv, sys, json
from scipy.interpolate import RBFInterpolator
rows=list(csv.DictReader(open('/home/claude/plan-mista/control_points.csv')))
excl=set(sys.argv[1].split(',')) if len(sys.argv)>1 and sys.argv[1] else set()
rows=[r for r in rows if r['id'] not in excl]
S=np.array([[float(r['svg_x']),float(r['svg_y'])] for r in rows]); D=np.array([[float(r['utm_e']),float(r['utm_n'])] for r in rows])
ids=[r['id'] for r in rows]; Q=[r['quality'] for r in rows]
c0=S.mean(0); sc=1000.0
def feat(s,order):
    x,y=((s-c0)/sc).T
    cols=[np.ones_like(x),x,y]
    if order>=2: cols+=[x*x,x*y,y*y]
    if order>=3: cols+=[x**3,x*x*y,x*y*y,y**3]
    return np.c_[tuple(cols)]
def mk_poly(order):
    def fit(s,d):
        C=np.linalg.lstsq(feat(s,order),d,rcond=None)[0]; return lambda q:feat(np.atleast_2d(q),order)@C
    return fit
def mk_tps(smooth,deg=1):
    def fit(s,d):
        f=RBFInterpolator((s-c0)/sc,d,kernel='thin_plate_spline',smoothing=smooth,degree=deg); return lambda q:f((np.atleast_2d(q)-c0)/sc)
    return fit
models={'affine':mk_poly(1),'poly2':mk_poly(2),'poly3':mk_poly(3)}
for sm in [0,1e-3,1e-2,3e-2,1e-1,0.3]: models[f'tps_s{sm}']=mk_tps(sm)
for sm in [1e-2,3e-2,1e-1,0.3,1]: models[f'p2tps_s{sm}']=mk_tps(sm,2)
out={}
for name,fit in models.items():
    f=fit(S,D); r=np.linalg.norm(f(S)-D,axis=1)
    loo=[]
    for i in range(len(S)):
        m=np.ones(len(S),bool); m[i]=False
        g=fit(S[m],D[m]); loo.append(np.linalg.norm(g(S[i:i+1])[0]-D[i]))
    loo=np.array(loo); out[name]=loo
    core=np.array([q in('A','B') for q in Q])
    print(f'{name:12s} core(A/B) LOO RMS {np.sqrt((loo[core]**2).mean()):5.1f} med {np.median(loo[core]):5.1f} |', end=' ')
    print(f'{name:12s} fit RMS {np.sqrt((r**2).mean()):6.2f} m | LOO RMS {np.sqrt((loo**2).mean()):6.2f} m, median {np.median(loo):6.2f}, max {loo.max():6.1f} ({ids[loo.argmax()]})')
best=sys.argv[2] if len(sys.argv)>2 else None
if best:
    loo=out[best]; f=models[best](S,D); r=np.linalg.norm(f(S)-D,axis=1)
    for i in np.argsort(-loo): print(f'  {ids[i]:16s} {Q[i]} fit {r[i]:6.1f}  LOO {loo[i]:6.1f}')
