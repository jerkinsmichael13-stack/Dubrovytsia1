import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('/home/claude/plan-mista/scripts/objtrain.py').read().split("print('candidates'")[0])
d=pickle.load(open(OUT+'work/objclf.pkl','rb')); oofp=d['oofp']
fp=[i for i in range(len(items)) if oofp[i]>=0.7 and items[i]['y']==0]
rng=np.random.default_rng(1); sel=rng.choice(fp,24,replace=False)
fig,axs=plt.subplots(4,6,figsize=(18,12),dpi=70)
for ax,i in zip(axs.ravel(),sel):
    R=items[i]['R']; c=R.centroid; x0,x1,y0,y1=c.x-30,c.x+30,c.y-30,c.y+30
    c0=int((x0-T.c)/T.a); c1=int((x1-T.c)/T.a); r0=int((T.f-y1)/T.a); r1=int((T.f-y0)/T.a)
    ax.imshow(PH[r0:r1,c0:c1],cmap='gray',extent=(x0,x1,y0,y1),vmin=0,vmax=255)
    x,y=R.exterior.xy; ax.plot(x,y,'r',lw=1.2)
    for g in gt:
        if g.distance(c)<40: gx,gy=g.exterior.xy; ax.plot(gx,gy,'y',lw=.8)
    ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.axis('off'); ax.set_title(f"{oofp[i]:.2f}",fontsize=8)
plt.tight_layout(); plt.savefig(OUT+'work/fp_sample.jpg')
