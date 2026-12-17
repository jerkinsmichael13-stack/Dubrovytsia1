import sys, pickle, numpy as np, rasterio, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
OUT='/home/claude/plan-mista/'
x0,y0,s=map(float,sys.argv[1:4]); fn=sys.argv[4]
B=pickle.load(open(OUT+'work/buildings.pkl','rb')); M=pickle.load(open(OUT+'v3/model.pkl','rb'))
with rasterio.open(OUT+'photo_georef.tif') as ds: a=ds.read(1,window=from_bounds(x0,y0,x0+s,y0+s,ds.transform),boundless=True)
fig,axs=plt.subplots(1,2,figsize=(20,10),dpi=80)
for ax in axs: ax.imshow(a,cmap='gray',extent=(x0,x0+s,y0,y0+s),vmin=0,vmax=255)
for p,g in B:
    for q in ([g] if g.geom_type=='Polygon' else g.geoms):
        x,y=q.exterior.xy; axs[0].plot(x,y,'r' if p['merged_mass'] else 'yellow',lw=1)
for b in M['buildings']:
    x,y=b['g'].exterior.xy; axs[1].plot(x,y,'yellow' if b['origin'].startswith('план') else 'cyan',lw=1)
for ax in axs: ax.set_xlim(x0,x0+s); ax.set_ylim(y0,y0+s)
plt.tight_layout(); plt.savefig(OUT+'work/'+fn)
