import pickle, sys, numpy as np, rasterio, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from shapely.geometry import Polygon
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'v5/build.pkl','rb')); G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
own_st=[Polygon(r) for g in G if g['layer'] in('Вулиці','Польові дороги і дороги') for r in g['rings_utm'] if len(r)>2]
ids=sys.argv[2].split(','); s=float(sys.argv[3]) if len(sys.argv)>3 else 60
n=len(ids); cols=min(6,n); rows=(n+cols-1)//cols
fig,axs=plt.subplots(rows,cols,figsize=(cols*5,rows*5),dpi=55,squeeze=False)
ds=rasterio.open(OUT+'photo_georef.tif')
for ax in axs.ravel(): ax.axis('off')
for ax,k in zip(axs.ravel(),ids):
    if ',' in k or k.replace('.','').isdigit(): pass
    c=B['out'][k]['orig'].centroid
    a=ds.read(1,window=from_bounds(c.x-s,c.y-s,c.x+s,c.y+s,ds.transform),boundless=True); ax.imshow(a,cmap='gray',extent=(c.x-s,c.x+s,c.y-s,c.y+s)); ax.axis('on')
    for p in own_st:
        if p.distance(c)<s*1.5: x,y=p.exterior.xy; ax.plot(x,y,'y',lw=.6,ls=':')
    for q in ([B['SU']] if B['SU'].geom_type=='Polygon' else B['SU'].geoms):
        if q.distance(c)<s*2:
            x,y=q.exterior.xy; ax.plot(x,y,'c',lw=1.2)
            for h in q.interiors: x,y=h.xy; ax.plot(x,y,'c',lw=1.2)
    for kk,d in B['out'].items():
        if d['g'].distance(c)<s*1.5:
            x,y=d['orig'].exterior.xy; ax.plot(x,y,'orange',lw=.7,ls='--'); x,y=d['g'].exterior.xy; ax.plot(x,y,'r',lw=1.3)
    ax.set_xlim(c.x-s,c.x+s); ax.set_ylim(c.y-s,c.y+s); ax.set_title(k); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.savefig(OUT+'work/'+sys.argv[1])
