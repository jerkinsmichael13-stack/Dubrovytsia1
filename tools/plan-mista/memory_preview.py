import pickle, numpy as np, rasterio, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from PIL import Image
OUT='/home/claude/plan-mista/'
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb')); Mm=pickle.load(open(OUT+'work/memory.pkl','rb'))
im=np.array(Image.open('/mnt/user-data/uploads/03565f55-image.jpg').convert('L').resize((2330,3000)))
fig,axs=plt.subplots(1,3,figsize=(27,11),dpi=80,gridspec_kw=dict(width_ratios=[0.75,1,1]))
axs[0].imshow(im,cmap='gray',extent=(0,1165,1500,0)); axs[0].set_xlim(280,900); axs[0].set_ylim(1000,230); axs[0].set_title('План з пам\'яті (Sefer Dombrovitsa), фрагмент')
x0,x1,y0,y1=469550,470250,5712900,5713720
with rasterio.open(OUT+'photo_georef.tif') as ds: a=ds.read(1,window=from_bounds(x0,y0,x1,y1,ds.transform))
axs[2].imshow(a,cmap='gray',extent=(x0,x1,y0,y1))
for ax in axs[1:]:
    for gg in G:
        L=gg['layer']
        for r,c in zip(gg['rings_utm'],gg['closed']):
            if L=='Вулиці' and c: ax.fill(r[:,0],r[:,1],color='#ffffff' if ax is axs[1] else 'none',ec='#999',lw=.4)
            if L=='Будинки' and c and ax is axs[1]: ax.fill(r[:,0],r[:,1],color='#b5543a',lw=0,alpha=.7)
            if L=='Релігійні споруди' and c and ax is axs[1]: ax.fill(r[:,0],r[:,1],color='#d4a017',lw=0,alpha=.6)
    for p in Mm['polys']:
        x,y=p['_g'].exterior.xy; ax.fill(x,y,color={'ринок':'#f2d16b','крамниця':'#7b3f00','сквер':'#7fbf7f','сад':'#4f9f4f','будівля':'#5070c0'}.get(p['kind'],'#999'),alpha=.65,ec='k',lw=.6)
    for l in Mm['lines']:
        x,y=l['_g'].xy; ax.plot(x,y,color='#c00',lw=2,ls='--')
    for p in Mm['pts']:
        u=p['_u']
        if x0<u[0]<x1 and y0<u[1]<y1:
            ax.plot(*u,'o',color='#003399',ms=4); ax.text(u[0]+4,u[1]+3,p['name'].split(' (')[0].replace('Будівля ',''),fontsize=7,color='#003399',clip_on=True)
    ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.ticklabel_format(useOffset=False,style='plain'); ax.tick_params(labelsize=6)
axs[1].set_title('Прив\'язаний план + шар «Ринок і центр — за планом з пам\'яті (орієнтовно)»'); axs[2].set_title('Те саме поверх аерофото; червоний пунктир — межа гетто (орієнтовно)')
plt.tight_layout(); plt.savefig(OUT+'previews/memory_plan_vs_georef.jpg')
