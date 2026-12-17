import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, json, numpy as np
from shapely.geometry import Polygon, mapping
from shapely import affinity
from pyproj import Transformer
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'work/buildings.pkl','rb'))
T=Transformer.from_crs(32635,4326,always_xy=True)
def rectilinear(p,theta):
    """rotate so street direction is the y axis, snap edges to H/V, rotate back"""
    c=p.centroid; q=affinity.rotate(p,theta,origin=c)  # theta: bearing cw from north -> rotate ccw by theta brings it to north
    q=q.simplify(0.8)
    if q.geom_type!='Polygon': return None
    pts=np.array(q.exterior.coords)[:-1]
    for it in range(30):
        n=len(pts); 
        if n<4: return None
        nxt=np.roll(pts,-1,axis=0); d=nxt-pts
        hor=np.abs(d[:,0])>=np.abs(d[:,1])
        # merge consecutive edges with same class: drop the shared vertex
        keep=np.ones(n,bool)
        for i in range(n):
            if hor[i-1]==hor[i]: keep[i]=False
        if not keep.all() and keep.sum()>=4: pts=pts[keep]; continue
        new=pts.copy()
        for i in range(n):
            j=(i+1)%n
            if hor[i]: m=(pts[i,1]+pts[j,1])/2; new[i,1]=m; new[j,1]=m
            else: m=(pts[i,0]+pts[j,0])/2; new[i,0]=m; new[j,0]=m
        if np.abs(new-pts).max()<1e-3: pts=new; break
        pts=new
    r=Polygon(pts)
    if not r.is_valid or r.area<=0: return None
    return affinity.rotate(r,-theta,origin=c)
feats=[];stat={'rect':0,'rectilinear':0,'kept':0}
for props,p in B:
    if p.geom_type!='Polygon': feats.append((dict(id=props['id'],method='kept_multipolygon',area_orig=props['area_m2']),p)); stat['kept']+=1; continue
    if props['id']=='path204': feats.append((dict(id='path204',method='kept_not_building'),p)); stat['kept']+=1; continue
    sb=props['street_bearing_deg']; ori=props['orientation_deg']
    dev=((ori-sb)+45)%90-45
    theta = sb if abs(dev)<=20 and props['dist_to_street_centreline_m']<80 else ori  # align with street if close
    if props['rectangularity']>=0.85 or len(p.exterior.coords)<=6:
        # rectangle of same width/length, centred on centroid, axis-aligned to theta
        W,L=props['width_m'],props['length_m']
        # decide which side goes along street: keep the building's own long-axis relation to theta
        d180=((ori-theta)+90)%180-90
        along = L if abs(d180)<=45 else W; across = W if abs(d180)<=45 else L
        # scale to keep area
        k=np.sqrt(p.area/(along*across)) if along*across>0 else 1
        r=Polygon([(-across/2,-along/2),(across/2,-along/2),(across/2,along/2),(-across/2,along/2)])
        r=affinity.scale(r,k,k,origin=(0,0)); r=affinity.rotate(r,-theta,origin=(0,0)); r=affinity.translate(r,p.centroid.x,p.centroid.y)
        method='rectangle'; stat['rect']+=1
    else:
        r=rectilinear(p,theta); method='rectilinear'
        if r is None or abs(r.area-p.area)/p.area>0.2: r=p; method='kept_unchanged'; stat['kept']+=1
        else: stat['rectilinear']+=1
    feats.append((dict(id=props['id'],method=method,aligned_to='street' if theta==sb else 'own_axis',rotation_deg=round(float(abs(dev)) if theta==sb else 0,1),
                       area_orig=props['area_m2'],area_new=round(r.area,1),merged_mass=props['merged_mass']),r))
print(stat)
from shapely.ops import transform as tr
def wgs(g): return tr(lambda x,y,z=None:T.transform(x,y),g)
def rnd(o):
    if isinstance(o,float): return round(o,7)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
json.dump({'type':'FeatureCollection','name':'buildings_ortho','features':[{'type':'Feature','properties':pr,'geometry':rnd(mapping(wgs(g)))} for pr,g in feats]},
          open(OUT+'buildings_ortho.geojson','w'),ensure_ascii=False)
pickle.dump(feats,open(OUT+'work/ortho.pkl','wb'))
