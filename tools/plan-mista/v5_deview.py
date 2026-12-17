import pickle, numpy as np, rasterio, matplotlib, sys; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from shapely.geometry import Polygon
OUT='/home/claude/plan-mista/'
de=pickle.load(open(OUT+'v4/deadends.pkl','rb')); St=pickle.load(open(OUT+(sys.argv[1] if len(sys.argv)>1 else 'v3/streets.pkl'),'rb')); G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
sel=[d for d in de if d[3]<60 and d[3]>2]
own=[Polygon(r) for g in G if g['layer'] in('Вулиці','Польові дороги і дороги') for r in g['rings_utm'] if len(r)>2]
ds=rasterio.open(OUT+'photo_georef.tif'); n=len(sel); cols=6; rows=(n+cols-1)//cols
fig,axs=plt.subplots(rows,cols,figsize=(cols*4,rows*4),dpi=60)
for ax in axs.ravel(): ax.axis('off')
for ax,d in zip(axs.ravel(),sel):
    x,y=d[6]; s=70
    a=ds.read(1,window=from_bounds(x-s,y-s,x+s,y+s,ds.transform),boundless=True); ax.imshow(a,cmap='gray',extent=(x-s,x+s,y-s,y+s))
    for p in own:
        if p.distance(__import__('shapely').geometry.Point(x,y))<s*1.5: xx,yy=p.exterior.xy; ax.plot(xx,yy,'y',lw=.7)
    for o in St['lines']:
        xx,yy=o['L'].xy; ax.plot(xx,yy,'r' if o['cls']!='field' else 'c',lw=1.2)
    ax.plot(x,y,'mo'); ax.set_xlim(x-s,x+s); ax.set_ylim(y-s,y+s); ax.set_title(f"{d[0]}{d[1]} {d[2]} gap{d[3]}",fontsize=9); ax.axis('on'); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.savefig(OUT+'work/deadends.jpg')
