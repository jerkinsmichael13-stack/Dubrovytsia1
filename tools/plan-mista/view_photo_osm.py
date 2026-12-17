import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np, cv2, model, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb')); OJ=pickle.load(open('/home/claude/plan-mista/work/osm_junc.pkl','rb'))
ph=cv2.imread('/home/claude/plan-mista/work/photo_planmm_2px.png',0)
f=model.build('tps',0.03); fi=model.build_inverse(f)
x0,x1,y0,y1=map(float,sys.argv[1:5]); name=sys.argv[5]; step=float(sys.argv[6]) if len(sys.argv)>6 else 50
fig,ax=plt.subplots(figsize=(14,14*(y1-y0)/(x1-x0)),dpi=75)
ax.imshow(ph,cmap='gray',extent=(0,ph.shape[1]/2,ph.shape[0]/2,0))
for o in O:
    t=o['tags']
    for g in o['geoms']:
        if len(g)<2: continue
        e=np.c_[g[:,0],g[:,1]]
        bb=fi(e[[0,-1,len(e)//2]])
        if (bb[:,0].max()<x0-300) or bb[:,0].min()>x1+300 or bb[:,1].max()<y0-300 or bb[:,1].min()>y1+300: continue
        G=fi(e)
        if 'highway' in t: ax.plot(G[:,0],G[:,1],color='m',lw=0.8,alpha=.8)
        elif 'waterway' in t or t.get('natural')=='water': ax.plot(G[:,0],G[:,1],color='c',lw=0.8)
        elif 'railway' in t: ax.plot(G[:,0],G[:,1],color='lime',lw=1)
OX=np.array([k for k,n in OJ]); Q=fi(OX)
for i,q in enumerate(Q):
    if x0<q[0]<x1 and y0<q[1]<y1: ax.plot(*q,'rs',ms=3); ax.text(q[0]+2,q[1]-2,f'O{i}',color='red',fontsize=8)
ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_xticks(np.arange(x0,x1+1,step)); ax.set_yticks(np.arange(y0,y1+1,step)); ax.grid(True,color='y',alpha=.35); ax.tick_params(labelsize=7)
plt.savefig(f'/home/claude/plan-mista/work/{name}.jpg',bbox_inches='tight')
