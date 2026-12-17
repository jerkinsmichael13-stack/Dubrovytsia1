import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, json, csv, numpy as np, cv2
from rasterio.features import rasterize
from shapely.geometry import Polygon, mapping
from shapely import affinity
from shapely.strtree import STRtree
from shapely.ops import unary_union, transform as shp_tr
from pyproj import Transformer
exec(open('/home/claude/plan-mista/scripts/split_rf.py').read().split('# ---- spatial CV')[0].split('X=feats(a)')[0].split("allb=unary_union")[0])  # imports only
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'work/buildings.pkl','rb')); CL=pickle.load(open(OUT+'work/centrelines.pkl','rb'))
prob=np.load(OUT+'work/prob.npy').astype(np.float32); M=pickle.load(open(OUT+'work/prob_meta.pkl','rb')); T,H,W=M['T'],M['H'],M['W']
Tw=Transformer.from_crs(32635,4326,always_xy=True)
from shapely.geometry import LineString
CLs=[LineString(c['utm']) for c in CL]; ctree=STRtree(CLs)
def bearing(p,q): return np.degrees(np.arctan2(q[0]-p[0],q[1]-p[1]))%180
def street_bearing(pt):
    i=ctree.nearest(pt); L=CLs[i]; d=L.project(pt); a=L.interpolate(max(0,d-5)); b=L.interpolate(min(L.length,d+5)); return bearing(a.coords[0],b.coords[0]),L.distance(pt)
def mrr(P):
    xy=np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]
    e1=np.linalg.norm(xy[1]-xy[0]); e2=np.linalg.norm(xy[2]-xy[1])
    return (e1,e2,bearing(xy[0],xy[1])) if e1>=e2 else (e2,e1,bearing(xy[1],xy[2]))
def segment(p,region,thr=0.5):
    p=cv2.GaussianBlur(p,(0,0),1.0); m=((p>thr)&(region>0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    dist=cv2.distanceTransform(m,cv2.DIST_L2,3)
    peaks=(dist>=2.0)&(dist==cv2.dilate(dist,np.ones((7,7),np.uint8)))
    nm,mk=cv2.connectedComponents(peaks.astype(np.uint8)); mk=mk+1; mk[m==0]=1; mk[(m>0)&(~peaks)]=0
    img3=cv2.cvtColor(np.clip(255-dist*20,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    lab=cv2.watershed(img3,mk.astype(np.int32)); out=[]
    for i in np.unique(lab):
        if i<=1: continue
        sub=((lab==i)&(m>0)).astype(np.uint8)
        if sub.sum()*T.a*T.a<12: continue
        cs,_=cv2.findContours(sub,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); c=max(cs,key=cv2.contourArea)[:,0,:].astype(float)
        if len(c)<3: continue
        P=Polygon(np.c_[T.c+(c[:,0]+0.5)*T.a,T.f+(c[:,1]+0.5)*T.e]).buffer(T.a/2,join_style=2)
        if P.is_empty or P.geom_type!='Polygon': continue
        L,Wd,_=mrr(P)
        if P.area<15 or P.area>450 or Wd<2.5: continue
        out.append(dict(poly=P,score=float(p[sub>0].mean())))
    return out
mer=[(p,g) for p,g in B if p['merged_mass']]
zones=list(csv.DictReader(open(OUT+'merged_zones.csv')))
zone_of={}
for z in zones:
    for i in z['ids'].split(): zone_of[i]=z['zone']
feats=[]; k=0
for p,g in mer:
    region=rasterize([(g.buffer(1),1)],out_shape=(H,W),transform=T)
    if region.sum()==0: continue
    r=np.where(region.any(1))[0]; c=np.where(region.any(0))[0]
    r0,r1,c0,c1=max(0,r.min()-10),min(H,r.max()+11),max(0,c.min()-10),min(W,c.max()+11)
    sub=np.zeros_like(prob); sub[r0:r1,c0:c1]=prob[r0:r1,c0:c1]
    for d in segment(sub,region,0.5):
        P=d['poly']
        if not g.buffer(1).contains(P.centroid): continue
        L,Wd,ori=mrr(P); sb,sd=street_bearing(P.centroid)
        dev=((ori-sb)+90)%180-90
        theta=sb if (abs(((ori-sb)+45)%90-45)<=20 and sd<60) else ori
        d180=((ori-theta)+90)%180-90
        along,across=(L,Wd) if abs(d180)<=45 else (Wd,L)
        R=Polygon([(-across/2,-along/2),(across/2,-along/2),(across/2,along/2),(-across/2,along/2)])
        R=affinity.translate(affinity.rotate(R,-theta,origin=(0,0)),P.centroid.x,P.centroid.y)
        R=R.intersection(g.buffer(2))
        if R.is_empty or R.area<12: continue
        if R.geom_type!='Polygon': R=max(R.geoms,key=lambda q:q.area)
        conf='висока' if d['score']>=0.75 and 25<=R.area<=300 else ('середня' if d['score']>=0.62 else 'низька')
        k+=1
        feats.append(dict(id=f'split{k}',zone=zone_of.get(p['id'],''),source_mass=p['id'],area_m2=round(R.area,1),width_m=round(min(L,Wd),1),length_m=round(max(L,Wd),1),
                          orientation_deg=round(theta if abs(d180)<=45 else (theta+90)%180,1),aligned_to='вулиця' if theta==sb else 'власна вісь',
                          score=round(d['score'],3),confidence=conf,method='RF-класифікатор по фото + watershed + прямокутник',_g=R))
# drop overlaps
feats.sort(key=lambda f:-f['score']); kept=[]; tree_geoms=[]
for f in feats:
    if any(f['_g'].intersection(q).area>0.3*min(f['_g'].area,q.area) for q in tree_geoms): continue
    kept.append(f); tree_geoms.append(f['_g'])
print(len(feats),'->',len(kept))
def wgs(g): return shp_tr(lambda x,y,z=None:Tw.transform(x,y),g)
def rnd(o):
    if isinstance(o,float): return round(o,7)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {kk:rnd(v) for kk,v in o.items()}
    return o
json.dump({'type':'FeatureCollection','name':'buildings_split_proposal','features':[{'type':'Feature','properties':{kk:v for kk,v in f.items() if kk!='_g'},'geometry':rnd(mapping(wgs(f['_g'])))} for f in kept]},open(OUT+'buildings_split_proposal.geojson','w'),ensure_ascii=False)
pickle.dump(kept,open(OUT+'work/split.pkl','wb'))
from collections import Counter; print(Counter(f['confidence'] for f in kept)); print(Counter(f['zone'] for f in kept))
