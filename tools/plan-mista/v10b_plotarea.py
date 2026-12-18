"""debug plot of an area: python3 v10b_plotarea.py data.js lng lat radius_m out.png [extra.geojson]"""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
from v10b_lib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
h,d,t=load_js(sys.argv[1]); lng,lat,r=float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); out=sys.argv[5]
cx,cy=ll2utm(lng,lat); W=box(cx-r,cy-r,cx+r,cy+r)
fig,ax=plt.subplots(figsize=(14,14))
def draw(g,fc,ec,lw=0.6,alpha=1,label=None,z=1):
    g=g.intersection(W)
    if g.is_empty: return
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type=='Polygon':
            ax.fill(*p.exterior.xy,fc=fc,ec=ec,lw=lw,alpha=alpha,zorder=z)
            for i in p.interiors: ax.fill(*i.xy,fc='white',ec=ec,lw=lw,zorder=z)
        elif p.geom_type in('LineString',): ax.plot(*p.xy,color=ec,lw=lw,zorder=z)
    if label: c=g.representative_point(); ax.text(c.x,c.y,label,fontsize=7,ha='center',zorder=10)
draw(U(d['streets']),'#fffbe8','#555',z=1)
for f in d['plots']['features']: draw(U(f['geometry']),'#eee8d0','#9a8662',label=f['properties'].get('id'),z=0)
for f in d['masses']['features']: draw(U(f['geometry']),'none','#777',label=f['properties'].get('id'),z=2)
for f in d['market']['features']: draw(U(f['geometry']),'#f3dca0','#4f3d29',alpha=.6,label='market',z=2)
for f in d['halls']['features']: draw(U(f['geometry']),'#e2c27a','#5a4020',z=3)
for f in d['religious']['features']: draw(U(f['geometry']),'#d8d0e0','#665',alpha=.5,label=f['properties']['name'][:12],z=1)
for f in d['buildings']['features']: draw(U(f['geometry']),'#b9694d','#4a2618',label=f['properties']['id'],z=4)
for k in ('park','squares','cem_points'):
    if k in d:
        for f in d[k]['features']: draw(U(f['geometry']).buffer(0.01) if f['geometry']['type']!='Point' else U(f['geometry']).buffer(1.5),'#9fbf80','#2a5',alpha=.6,label=f['properties'].get('name'),z=3)
for f in d['street_lines']['features']: draw(U(f['geometry']),'none','#c33',lw=0.5,label=f['properties']['id'],z=5)
if len(sys.argv)>6:
    import json
    for f in json.load(open(sys.argv[6]))['features']: draw(U(f['geometry']),'none','#00f',lw=1.5,label=f['properties'].get('n'),z=8)
ax.set_xlim(cx-r,cx+r); ax.set_ylim(cy-r,cy+r); ax.set_aspect('equal'); ax.grid(alpha=.3)
plt.savefig(out,dpi=80,bbox_inches='tight')
