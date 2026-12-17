import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, drawplan, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
F=pickle.load(open('/home/claude/plan-mista/work/feats.pkl','rb')); O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb'))
P=np.load('/home/claude/plan-mista/work/rough_affine.npy'); M=P[:2]; t=P[2]; Mi=np.linalg.inv(M); inv=lambda g:(np.atleast_2d(g)-t)@Mi
PJ=np.load('/home/claude/plan-mista/work/plan_junctions.npy'); OJ=pickle.load(open('/home/claude/plan-mista/work/osm_junc.pkl','rb'))
SK=np.load('/home/claude/plan-mista/work/skel.npy')
x0,x1,y0,y1=map(float,sys.argv[1:5]); name=sys.argv[5]
fig,ax=plt.subplots(figsize=(15,15*(y1-y0)/(x1-x0)),dpi=75)
drawplan.draw(ax,F,layers=['Будинки','Вулиці','Вода','Релігійні споруди','Польові дороги і дороги','Мости','Заліззні дороги'],alpha=0.45)
s=SK[(SK[:,0]>x0)&(SK[:,0]<x1)&(SK[:,1]>y0)&(SK[:,1]<y1)]; ax.plot(s[:,0],s[:,1],',',color='navy',ms=1)
for o in O:
    tg=o['tags']
    for g in o['geoms']:
        G=inv(g)
        if 'highway' in tg: ax.plot(G[:,0],G[:,1],'m',lw=0.9)
        elif 'waterway' in tg or tg.get('natural')=='water': ax.plot(G[:,0],G[:,1],'c',lw=1)
        elif 'railway' in tg: ax.plot(G[:,0],G[:,1],'lime',lw=2)
        elif 'building' in tg: ax.plot(G[:,0],G[:,1],'k',lw=0.4)
    if 'highway' in tg and tg.get('name') and o['geoms']:
        G=inv(o['geoms'][0]); m=len(G)//2
        if x0<G[m,0]<x1 and y0<G[m,1]<y1: ax.text(G[m,0],G[m,1],tg['name'].replace('вулиця','').replace('провулок','пр.').strip(),fontsize=7,color='purple',clip_on=True)
for i,p in enumerate(PJ):
    if x0<p[0]<x1 and y0<p[1]<y1: ax.plot(*p,'bo',ms=4); ax.text(p[0]+1,p[1]-1,f'P{i}',color='blue',fontsize=9,weight='bold')
for i,(k,n) in enumerate(OJ):
    q=inv(np.array(k))[0]
    if x0<q[0]<x1 and y0<q[1]<y1: ax.plot(*q,'rs',ms=4); ax.text(q[0]+1,q[1]+3,f'O{i}',color='red',fontsize=9)
ax.set_aspect('equal'); ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.grid(True,alpha=.3)
plt.savefig(f'/home/claude/plan-mista/work/{name}.png',bbox_inches='tight')
