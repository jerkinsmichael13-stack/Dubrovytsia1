import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import numpy as np, model
def ev(path,kind,sm,weighted=True):
    S,D,rows=model.load(path); Q=np.array([r['quality'] for r in rows])
    f=model.build(kind,sm,path=path,weighted=weighted); fit=np.linalg.norm(f(S)-D,axis=1); loo=[]
    for i,r in enumerate(rows):
        g=model.build(kind,sm,excl=(r['id'],),path=path,weighted=weighted); loo.append(np.linalg.norm(g(S[i:i+1])[0]-D[i]))
    loo=np.array(loo); return Q,fit,loo,rows
def st(x): return f'{np.sqrt((x**2).mean()):5.1f}/{np.median(x):5.1f}' if len(x) else '-'
for path,lab in [('/home/claude/plan-mista/work/control_points_v1.csv','v1(47)'),('/home/claude/plan-mista/control_points.csv','v2(53)')]:
    for kind,sm,w in [('affine',0,True),('poly2',0,True),('tps',0.1,False),('tps',0.03,True),('tps',0.05,True),('tps',0.1,True),('tps',0.2,True)]:
        Q,fit,loo,rows=ev(path,kind,sm,w)
        core=np.isin(Q,['A','B']); A=Q=='A'; old=~np.isin(Q,['D'])
        print(f'{lab} {kind:6s} sm={sm:<5} w={w!s:5} fit all {st(fit)} | LOO all {st(loo)} | LOO A+B {st(loo[core])} | LOO A {st(loo[A])} | LOO D {st(loo[Q=="D"])}')
