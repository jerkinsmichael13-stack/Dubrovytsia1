"""render a UTM window: photo | plan (v3 state) side by side"""
import sys, pickle, numpy as np, rasterio, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from shapely.geometry import Polygon
OUT='/home/claude/plan-mista/'
def show(ax,x0,y0,s,what):
    S=pickle.load(open(OUT+'v3/streets.pkl','rb'))
    if 'photo' in what:
        with rasterio.open(OUT+'photo_georef.tif') as ds: a=ds.read(1,window=from_bounds(x0,y0,x0+s,y0+s,ds.transform),boundless=True)
        ax.imshow(a,cmap='gray',extent=(x0,x0+s,y0,y0+s),vmin=0,vmax=255)
    for o in S['lines']:
        L=o['L'].buffer(S['W'][o['cls']]/2)
        for g in ([L] if L.geom_type=='Polygon' else L.geoms):
            x,y=g.exterior.xy; ax.plot(x,y,color={'main':'r','ordinary':'orange','lane':'yellow','road':'cyan','field':'lime'}[o['cls']],lw=.8)
    try:
        B=pickle.load(open(OUT+'v3/model.pkl','rb'))
        for b in B['buildings']:
            x,y=b['g'].exterior.xy; ax.plot(x,y,'m',lw=.8)
    except FileNotFoundError: pass
    ax.set_xlim(x0,x0+s); ax.set_ylim(y0,y0+s); ax.set_xticks([]); ax.set_yticks([])
if __name__=='__main__':
    x0,y0,s=map(float,sys.argv[1:4]); fn=sys.argv[4]
    fig,ax=plt.subplots(figsize=(12,12),dpi=80); show(ax,x0,y0,s,'photo'); plt.tight_layout(); plt.savefig(OUT+'work/'+fn)
