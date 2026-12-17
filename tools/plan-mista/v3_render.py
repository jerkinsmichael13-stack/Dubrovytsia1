"""matplotlib preview of v3 cartography (audit). render(ax, x0,y0,x1,y1)"""
import pickle, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from shapely.geometry import box
OUT='/home/claude/plan-mista/'
M=pickle.load(open(OUT+'v3/model.pkl','rb')); P=pickle.load(open(OUT+'v3/parcels.pkl','rb')); S=pickle.load(open(OUT+'v3/streets.pkl','rb'))
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
from shapely.geometry import Polygon
from shapely.ops import unary_union
water=M['water']; fieldpaths=unary_union([o['L'].buffer(S['W']['field']/2) for o in S['lines'] if o['cls']=='field'])
rel=[(g['label'],unary_union([Polygon(r).buffer(0) for r in g['rings_utm'] if len(r)>2])) for g in G if g['layer']=='Релігійні споруди' and g['label'] and 'Територ' in g['label'] or (g['layer']=='Релігійні споруди' and g['label'] and 'кладовищ' in g['label'])]
def patch(ax,geom,clip,**kw):
    g=geom.intersection(clip)
    if g.is_empty: return
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type!='Polygon': continue
        verts=[];codes=[]
        for ring in [p.exterior]+list(p.interiors):
            c=np.array(ring.coords); verts+=list(c); codes+=[Path.MOVETO]+[Path.LINETO]*(len(c)-2)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts,codes),**kw))
def lines(ax,geoms,clip,**kw):
    for L in geoms:
        g=L.intersection(clip)
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='LineString' and not q.is_empty: x,y=q.xy; ax.plot(x,y,**kw)
def render(ax,x0,y0,x1,y1):
    clip=box(x0,y0,x1,y1); ax.set_facecolor('#f3ead4')
    for m in P['meadows']: patch(ax,m,clip,fc='#e4e4c9',ec='none',hatch='',zorder=1)
    for fid,f in P['fields']: patch(ax,f,clip,fc='#ead8a9',ec='#b49a62',lw=.5,hatch='----',zorder=1)
    for g in P['gardens']: patch(ax,g,clip,fc='#e6e3c4',ec='#9aa673',lw=.4,hatch='..',zorder=2)
    for lab,g in rel: patch(ax,g,clip,fc='#efdccb',ec='#8e5a48',lw=.8,zorder=2)
    lines(ax,P['parcel_lines'],clip,color='#a08a64',lw=.5,zorder=3)
    patch(ax,fieldpaths,clip,fc='#f1e6cb',ec='#ad9a74',lw=.6,zorder=3)
    patch(ax,water,clip,fc='#a9c1cc',ec='#55798d',lw=.8,zorder=4)
    patch(ax,M['SUn'],clip,fc='#fffaf0',ec='#5a4630',lw=1.1,zorder=5)
    for b in M['buildings']:
        g=b['g']
        if not g.intersects(clip): continue
        from shapely import affinity
        patch(ax,affinity.translate(g,0.9,-0.9),clip,fc='#3b2614',alpha=.35,ec='none',zorder=6)
        patch(ax,g,clip,fc='#7a2622' if b.get('special') else '#b4553b',ec='#3d2418',lw=.5,zorder=7)
    ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
if __name__=='__main__':
    import sys, rasterio
    from rasterio.windows import from_bounds
    x0,y0,s=map(float,sys.argv[1:4]); fn=sys.argv[4]
    fig,axs=plt.subplots(1,2,figsize=(20,10),dpi=80)
    with rasterio.open(OUT+'photo_georef.tif') as ds: a=ds.read(1,window=from_bounds(x0,y0,x0+s,y0+s,ds.transform),boundless=True)
    axs[0].imshow(a,cmap='gray',extent=(x0,x0+s,y0,y0+s),vmin=0,vmax=255); axs[0].set_xticks([]); axs[0].set_yticks([])
    render(axs[1],x0,y0,x0+s,y0+s); plt.tight_layout(); plt.savefig(OUT+'work/'+fn)
