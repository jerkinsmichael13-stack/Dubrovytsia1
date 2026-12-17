import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, csv, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.ops import unary_union
from pyproj import Transformer
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'work/buildings.pkl','rb')); O=pickle.load(open(OUT+'work/osm_utm.pkl','rb')); G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
OR=pickle.load(open(OUT+'work/ortho.pkl','rb'))
T=Transformer.from_crs(32635,4326,always_xy=True)
A=np.array([p['area_m2'] for p,_ in B])
# histogram
fig,axs=plt.subplots(1,2,figsize=(13,4.5),dpi=110)
ax=axs[0]; bins=np.logspace(0,np.log10(A.max()*1.1),45)
norm=[p['area_m2'] for p,_ in B if not p['merged_mass']]; mer=[p['area_m2'] for p,_ in B if p['merged_mass']]
ax.hist([norm,mer],bins=bins,stacked=True,color=['#b5543a','#555'],label=['окремі будинки','злиті маси / великі'])
ax.set_xscale('log'); ax.axvline(15,color='k',ls=':'); ax.axvline(400,color='k',ls=':'); ax.set_xlabel('площа, м² (лог. шкала)'); ax.set_ylabel('кількість'); ax.legend(); ax.set_title('Площі контурів шару «Будинки»')
ax=axs[1]; nn=[(p['width_m'],p['length_m']) for p,_ in B if not p['merged_mass']]
w,l=np.array(nn).T; ax.scatter(l,w,s=6,color='#b5543a'); ax.set_xlabel('довжина, м'); ax.set_ylabel('ширина, м'); ax.set_title('Розміри окремих будинків (мін. описаний прямокутник)'); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(OUT+'previews/buildings_size_hist.png'); plt.close()
# merged zones
mer=[(p,g) for p,g in B if p['merged_mass']]
zones=unary_union([g.buffer(15) for p,g in mer]).buffer(-5)
zl=list(zones.geoms) if zones.geom_type=='MultiPolygon' else [zones]
zl=[z for z in zl if sum(p['area_m2'] for p,g in mer if z.contains(g.centroid))>=1500]; zl.sort(key=lambda z:(-z.centroid.y,z.centroid.x))
fig,ax=plt.subplots(figsize=(13,15),dpi=110)
for g in G:
    if g['layer'] in('Вулиці','Польові дороги і дороги'):
        for r,c in zip(g['rings_utm'],g['closed']):
            if c: ax.fill(r[:,0],r[:,1],color='#ddd',lw=0)
    if g['layer']=='Вода':
        for r,c in zip(g['rings_utm'],g['closed']):
            if c: ax.fill(r[:,0],r[:,1],color='#a9c6dc',lw=0)
for o in O:
    if 'building' in o['tags']:
        for gg in o['geoms']: ax.plot(gg[:,0],gg[:,1],color='#777',lw=0.3)
for p,g in B:
    gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
    for q in gs:
        x,y=q.exterior.xy; ax.fill(x,y,color='#e0301e' if p['merged_mass'] else ('#f0a000' if 'tiny' in p['flags'] else '#6a8f3a' if 'not_a_building' in p['flags'] else '#b5543a'),lw=0,alpha=0.9 if p['merged_mass'] else 0.7)
zrows=[]
for i,z in enumerate(zl,1):
    x,y=z.exterior.xy; ax.plot(x,y,color='#900',lw=1.2,ls='--')
    c=z.representative_point(); ax.text(c.x,c.y,f'Z{i}',fontsize=11,weight='bold',color='k',ha='center',bbox=dict(fc='white',ec='#900',alpha=.85,pad=1))
    inside=[p for p,g in mer if z.contains(g.centroid)]
    lon,lat=T.transform(c.x,c.y)
    zrows.append(dict(zone=f'Z{i}',lat=round(lat,6),lon=round(lon,6),n_shapes=len(inside),area_m2=round(sum(p['area_m2'] for p in inside)),
                      max_shape_m2=round(max([p['area_m2'] for p in inside] or [0])),osm_streets=', '.join(sorted({p['osm_street_near'] for p in inside if p['osm_street_near']})),
                      ids=' '.join(p['id'] for p in inside)))
allb=unary_union([g for _,g in B]); x0,y0,x1,y1=allb.bounds
ax.set_xlim(x0-80,x1+80); ax.set_ylim(y0-80,y1+80); ax.set_aspect('equal'); ax.ticklabel_format(useOffset=False,style='plain'); ax.tick_params(labelsize=7)
ax.set_title('Зони злитих забудовних мас (червоне, Z#) — перемалювати вручну по окремих будинках\nзелене — кругла форма біля Горині (не будинок, ймовірно Замкова гора); сірі лінії — сучасні будинки OSM',fontsize=11)
plt.savefig(OUT+'previews/merged_zones_map.jpg',bbox_inches='tight'); plt.close()
with open(OUT+'merged_zones.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(zrows[0])); w.writeheader(); w.writerows(zrows)
# outliers csv
out=[p for p,_ in B if p['flags']]
out.sort(key=lambda p:-p['area_m2'])
with open(OUT+'buildings_outliers.csv','w',newline='') as f:
    keys=['id','area_m2','width_m','length_m','aspect','rectangularity','flags','osm_street_near']
    w=csv.DictWriter(f,fieldnames=keys+['lat','lon']); w.writeheader()
    for p in out:
        g=[g for q,g in B if q['id']==p['id']][0]; lon,lat=T.transform(g.centroid.x,g.centroid.y)
        w.writerow({**{k:p[k] for k in keys},'lat':round(lat,6),'lon':round(lon,6)})
print(len(zl),'zones;',len(out),'outliers')
# ortho preview (zoom centre)
for name,ext in [('ortho_preview_centre.jpg',(469600,470150,5713050,5713600)),('ortho_preview_north.jpg',(469750,470250,5713700,5714250))]:
    fig,axs=plt.subplots(1,2,figsize=(18,9.5),dpi=100)
    for ax,src,t in [(axs[0],[(p,g) for p,g in B],'Як намальовано (після георефу)'),(axs[1],OR,'Пропозиція: ортогоналізовано, фасад ‖ вулиці')]:
        for g in G:
            if g['layer'] in('Вулиці',):
                for r,c in zip(g['rings_utm'],g['closed']):
                    if c: ax.fill(r[:,0],r[:,1],color='#ddd',lw=0)
        for p,g in src:
            gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
            for q in gs: x,y=q.exterior.xy; ax.fill(x,y,color='#b5543a',ec='k',lw=0.3)
        for o in O:
            if 'building' in o['tags']:
                for gg in o['geoms']: ax.plot(gg[:,0],gg[:,1],color='#1060c0',lw=0.4)
        ax.set_xlim(ext[0],ext[1]); ax.set_ylim(ext[2],ext[3]); ax.set_aspect('equal'); ax.set_title(t+' (сині — сучасні будинки OSM)'); ax.ticklabel_format(useOffset=False,style='plain'); ax.tick_params(labelsize=6)
    plt.tight_layout(); plt.savefig(OUT+'previews/'+name); plt.close()
