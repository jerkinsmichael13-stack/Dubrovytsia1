import pickle, csv, numpy as np, rasterio, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from shapely.ops import unary_union
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'work/buildings.pkl','rb')); S=pickle.load(open(OUT+'work/split.pkl','rb'))
zones=list(csv.DictReader(open(OUT+'merged_zones.csv')))
ds=rasterio.open(OUT+'photo_georef.tif')
CC={'висока':'#1a9850','середня':'#fdae61','низька':'#d73027'}
def panel(ext,fn,title):
    x0,x1,y0,y1=ext; a=ds.read(1,window=from_bounds(x0,y0,x1,y1,ds.transform),boundless=True)
    fig,axs=plt.subplots(1,3,figsize=(21,7.6),dpi=90)
    for ax in axs: ax.imshow(a,cmap='gray',extent=(x0,x1,y0,y1),vmin=0,vmax=255)
    for p,g in B:
        gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
        for q in gs:
            x,y=q.exterior.xy
            if p['merged_mass']: axs[1].fill(x,y,color='#e0301e',alpha=.45,lw=1,ec='#900'); axs[2].plot(x,y,color='#e0301e',lw=.6,ls='--')
            else: axs[1].plot(x,y,color='yellow',lw=.6); axs[2].plot(x,y,color='yellow',lw=.6)
    for f in S:
        x,y=f['_g'].exterior.xy; axs[2].fill(x,y,color=CC[f['confidence']],alpha=.55,ec='k',lw=.4)
    axs[0].set_title('Аерофото 1940-х (прив\'язане)'); axs[1].set_title('План: злиті маси (червоне), окремі будинки (жовте)'); axs[2].set_title('Пропозиція поділу: зелене — висока, помаранчеве — середня, червоне — низька')
    for ax in axs: ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.ticklabel_format(useOffset=False,style='plain'); ax.tick_params(labelsize=6)
    fig.suptitle(title); plt.tight_layout(); plt.savefig(fn); plt.close()
files=[]
for z in zones:
    ids=set(z['ids'].split()); g=unary_union([gm for p,gm in B if p['id'] in ids]); x0,y0,x1,y1=g.bounds
    w=max(x1-x0,y1-y0)+60; cx,cy=(x0+x1)/2,(y0+y1)/2
    if w<=450:
        fn=f"{OUT}previews/zones/{z['zone']}.jpg"; panel((cx-w/2*1.0,cx+w/2,cy-w/2,cy+w/2),fn,f"{z['zone']}: {z['n_shapes']} фігур, {z['area_m2']} м²"); files.append(fn)
    else:
        # tile in 400 m windows over the zone
        nx=int(np.ceil((x1-x0+40)/400)); ny=int(np.ceil((y1-y0+40)/400)); t=0
        for i in range(nx):
            for j in range(ny):
                ex=(x0-20+i*400,x0-20+(i+1)*400,y1+20-(j+1)*400,y1+20-j*400)
                from shapely.geometry import box
                if not g.intersects(box(ex[0],ex[2],ex[1],ex[3])): continue
                t+=1; fn=f"{OUT}previews/zones/{z['zone']}_{t:02d}.jpg"; panel(ex,fn,f"{z['zone']} частина {t}"); files.append(fn)
print(len(files)); print('\n'.join(files))
