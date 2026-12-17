import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, drawplan, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
F=pickle.load(open('/home/claude/plan-mista/work/feats.pkl','rb')); O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb'))
P=np.load('/home/claude/plan-mista/work/rough_affine.npy'); M=P[:2]; t=P[2]; Mi=np.linalg.inv(M)
inv=lambda g:(g-t)@Mi
x0,x1,y0,y1,name=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
step=int(sys.argv[6]) if len(sys.argv)>6 else 25
fig,ax=plt.subplots(figsize=(16,16*(y1-y0)/(x1-x0)),dpi=70)
drawplan.draw(ax,F,layers=['Будинки','Вулиці','Вода','Релігійні споруди','Польові дороги і дороги','Мости','Заліззні дороги'],alpha=0.6)
for o in O:
    tg=o['tags']
    for g in o['geoms']:
        G=inv(g)
        if 'highway' in tg: ax.plot(G[:,0],G[:,1],'m',lw=1)
        elif 'waterway' in tg or tg.get('natural')=='water': ax.plot(G[:,0],G[:,1],'c',lw=1.2)
        elif 'railway' in tg: ax.plot(G[:,0],G[:,1],'lime',lw=2)
        elif 'building' in tg: ax.plot(G[:,0],G[:,1],'k',lw=0.5)
    if 'highway' in tg and tg.get('name') and o['geoms']:
        G=inv(o['geoms'][0]); m=len(G)//2
        if x0<G[m,0]<x1 and y0<G[m,1]<y1: ax.text(G[m,0],G[m,1],tg['name'].replace('вулиця','').replace('провулок','пр.').strip(),fontsize=7,color='purple',clip_on=True)
ax.set_aspect('equal'); ax.set_xlim(x0,x1); ax.set_ylim(y1,y0)
ax.set_xticks(np.arange(x0,x1+1,step)); ax.set_yticks(np.arange(y0,y1+1,step)); ax.grid(True,alpha=.4); ax.tick_params(labelsize=7)
plt.savefig(f'/home/claude/plan-mista/work/{name}.png',bbox_inches='tight')
