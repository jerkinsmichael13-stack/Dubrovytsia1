import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, csv, numpy as np, model
from shapely.geometry import LineString, Point
from pyproj import Transformer
Ti=Transformer.from_crs(32635,4326,always_xy=True)
O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb')); OJ=pickle.load(open('/home/claude/plan-mista/work/osm_junc.pkl','rb'))
OX=np.array([k for k,n in OJ])
S,D,rows=model.load('/home/claude/plan-mista/work/control_points_v1.csv')
f=model.build('tps',0.1); fi=model.build_inverse(f)
OXp=fi(OX)
def nearest_junc(p):
    i=np.argmin(np.linalg.norm(OXp-p,axis=1)); return OX[i], f'O{i} {OJ[i][1]}', np.linalg.norm(OXp[i]-p)
def lines(pred):
    return [LineString(g) for o in O if pred(o['tags']) for g in o['geoms'] if len(g)>1]
def inter_near(L1,L2,p):
    best=None
    pu=f(np.array([p]))[0]
    for a in L1:
        for b in L2:
            x=a.intersection(b)
            if x.is_empty: continue
            for q in ([x] if x.geom_type=='Point' else getattr(x,'geoms',[])):
                if q.geom_type!='Point': continue
                d=np.hypot(q.x-pu[0],q.y-pu[1])
                if best is None or d<best[0]: best=(d,np.array([q.x,q.y]))
    return best[1]
new=[]
u,lab,d=nearest_junc(np.array([1858,1406])); new.append(('E_junction_station_village',(1906,1403),u,f'схід, селище біля станції: кінець гаті від мосту × дорога на південь; фото ↔ {lab}'))
rail=lines(lambda t:t.get('railway')=='rail'); hw=lines(lambda t:'highway' in t)
u=inter_near(rail,hw,(1880,1835)); new.append(('E_rail_x_road',(1903,1862),u,'схід: переїзд головної колії Сарни–Лунінець на південь від станції; фото ↔ перетин OSM railway=rail з дорогою'))
u,lab,d=nearest_junc(np.array([2065,1207])); new.append(('NE_road_junction',(2108,1197),u,f'північний схід за станцією: дорога на північ × бічна дорога; фото ↔ {lab}; ненадійно'))
ww=lines(lambda t:'waterway' in t)
u=inter_near(hw,ww,(462,650)); new.append(('W_culvert',(430,650),u,'захід: дорога на Макарівську × струмок (переїзд/труба); фото ↔ перетин OSM дороги з водотоком (водотік, можливо, випрямлений)'))
hor=[LineString(o['geoms'][0]) for o in O if o['id']==550951825][0]
pts=np.array(hor.coords); pp=fi(pts); i=np.argmin(np.linalg.norm(pp-[1962,848],axis=1))
new.append(('Horyn_bend_NE',(1962,848),pts[i],'Горинь: вершина закруту на північний схід від міста, однакова на фото і в OSM; берег — низька вага'))
raz=[o['geoms'][0] for o in O if o['id']==1460708791][0]; rp=fi(raz)
cand=[j for j in range(1,len(rp)-1) if np.linalg.norm(rp[j]-[1700,1998])<40]
def turn(j):
    a=rp[j]-rp[j-1]; b=rp[j+1]-rp[j]; return abs(np.arctan2(a[0]*b[1]-a[1]*b[0],a@b))
j=max(cand,key=turn); new.append(('rail_SE_bend',(1742,2024),raz[j],'вузькоколійка: злам перед станцією (фото: світла лінія насипу) ↔ OSM razed'))
out=list(csv.DictReader(open('/home/claude/plan-mista/work/control_points_v1.csv')))
keys=['id','svg_x','svg_y','lon','lat','utm_e','utm_n','quality','note']
out=[{k:r[k] for k in keys} for r in out]
for nm,p,u,note in new:
    lon,lat=Ti.transform(*u)
    out.append(dict(id=nm,svg_x=p[0],svg_y=p[1],lon=round(lon,7),lat=round(lat,7),utm_e=round(float(u[0]),2),utm_n=round(float(u[1]),2),quality='D',note=note+' [додано за аерофото, низька вага]'))
    print(nm, p, np.round(fi(np.array([u]))[0],1))
with open('/home/claude/plan-mista/control_points.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=keys); w.writeheader(); w.writerows(out)
