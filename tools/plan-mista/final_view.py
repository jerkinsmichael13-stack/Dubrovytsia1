import pickle, sys, numpy as np, rasterio, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
OUT='/home/claude/plan-mista/'
d=pickle.load(open(OUT+'work/final.pkl','rb'))
x0,y0=float(sys.argv[1]),float(sys.argv[2]); s=float(sys.argv[3]); fn=sys.argv[4]
x1,y1=x0+s,y0+s
with rasterio.open(OUT+'photo_georef.tif') as ds: a=ds.read(1,window=from_bounds(x0,y0,x1,y1,ds.transform))
fig,axs=plt.subplots(1,2,figsize=(20,10),dpi=80)
for ax in axs: ax.imshow(a,cmap='gray',extent=(x0,x1,y0,y1),vmin=0,vmax=255)
C={'план власника':'yellow','за аерофото (шаблон)':'cyan','за аерофото':'lime','вставлено вздовж вулиці':'cyan','план власника (велика будівля)':'orange','план власника (особлива будівля)':'magenta'}
for g in d['gardens']:
    q=g['_g']; x,y=q.exterior.xy; axs[1].fill(x,y,color='green',alpha=.15)
for b in d['buildings']:
    x,y=b['_g'].exterior.xy; axs[1].plot(x,y,color=C[b['origin']],lw=1)
    if b['area_m2']>350: axs[1].text(*b['_g'].centroid.coords[0],str(int(b['area_m2'])),color='red',fontsize=7)
for ax in axs: ax.set_xlim(x0,x1); ax.set_ylim(y0,y1)
plt.tight_layout(); plt.savefig(OUT+'work/'+fn)
