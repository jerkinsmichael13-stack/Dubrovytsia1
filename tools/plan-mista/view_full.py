import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np, cv2, model, photo_map as pm, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
x0,x1,y0,y1=map(float,sys.argv[1:5]); name=sys.argv[5]; k=float(sys.argv[6]) if len(sys.argv)>6 else 4
osm=len(sys.argv)<=7 or sys.argv[7]!='noosm'
# load full-res crop
c=pm.plan_to_jpg(np.array([[x0,y0],[x1,y0],[x0,y1],[x1,y1]]))
u0,v0=np.floor(c.min(0)).astype(int)-5; u1,v1=np.ceil(c.max(0)).astype(int)+5
im=Image.open('/mnt/user-data/uploads/Аерофотознімки Дубровиця/GX140-A SK frame 111 (2).jpg').crop((u0,v0,u1,v1)); a=np.array(im).astype(np.float32)
# map plan grid -> jpg crop
xs=np.arange(x0,x1,1/k); ys=np.arange(y0,y1,1/k); X,Y=np.meshgrid(xs,ys)
uv=pm.plan_to_jpg(np.c_[X.ravel(),Y.ravel()])
mx=(uv[:,0]-u0).reshape(X.shape).astype(np.float32); my=(uv[:,1]-v0).reshape(X.shape).astype(np.float32)
out=cv2.remap(a,mx,my,cv2.INTER_LINEAR)
fig,ax=plt.subplots(figsize=(14,14*(y1-y0)/(x1-x0)),dpi=80)
ax.imshow(out,cmap='gray',extent=(x0,x1,y1,y0))
if osm:
    O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb')); OJ=pickle.load(open('/home/claude/plan-mista/work/osm_junc.pkl','rb'))
    f=model.build('tps',0.03); fi=model.build_inverse(f)
    for o in O:
        t=o['tags']
        if not('highway' in t or 'railway' in t or 'waterway' in t): continue
        for g in o['geoms']:
            if len(g)<2: continue
            G=fi(g)
            if G[:,0].max()<x0 or G[:,0].min()>x1 or G[:,1].max()<y0 or G[:,1].min()>y1: continue
            ax.plot(G[:,0],G[:,1],color='lime' if 'railway' in t else ('c' if 'waterway' in t else 'm'),lw=0.8,alpha=.7)
    Q=fi(np.array([k_ for k_,n in OJ]))
    for i,q in enumerate(Q):
        if x0<q[0]<x1 and y0<q[1]<y1: ax.plot(*q,'rs',ms=3); ax.text(q[0]+1,q[1]-1,f'O{i}',color='red',fontsize=8)
ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.grid(True,color='y',alpha=.3); ax.tick_params(labelsize=7)
plt.savefig(f'/home/claude/plan-mista/work/{name}.jpg',bbox_inches='tight')
