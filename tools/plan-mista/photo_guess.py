import sys, pickle, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
F=pickle.load(open('/home/claude/plan-mista/work/feats.pkl','rb'))
r=np.array(Image.open('/home/claude/plan-mista/work/photo_small_rot.png'))
s,ox,oy=map(float,sys.argv[1:4]); rot=float(sys.argv[4]) if len(sys.argv)>4 else 0
th=np.radians(rot); R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])
X=lambda p:(p@R.T)*s+[ox,oy]
fig,ax=plt.subplots(figsize=(14,14),dpi=70); ax.imshow(r,cmap='gray')
for f in F:
    if f['layer'] in('Вулиці','Вода','Заліззні дороги','Релігійні споруди'):
        for q in f['rings']: P=X(q); ax.plot(P[:,0],P[:,1],{'Вулиці':'r','Вода':'c','Заліззні дороги':'lime','Релігійні споруди':'y'}[f['layer']],lw=0.6)
c=X(np.array([[0,0],[2204,0],[2204,2117],[0,2117],[0,0]])); ax.plot(c[:,0],c[:,1],'y--')
ax.set_xlim(700,1826); ax.set_ylim(1886,800)
plt.savefig('/home/claude/plan-mista/work/photo_guess.jpg',bbox_inches='tight')
