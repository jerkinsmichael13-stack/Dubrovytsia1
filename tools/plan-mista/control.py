import numpy as np, pickle, csv
from pyproj import Transformer
from shapely.geometry import LineString, Polygon
W='/home/claude/plan-mista/work/'
F=pickle.load(open(W+'feats.pkl','rb')); O=pickle.load(open(W+'osm_utm.pkl','rb'))
PJ=np.load(W+'plan_junctions.npy'); OJ=pickle.load(open(W+'osm_junc.pkl','rb')); OX=np.array([k for k,n in OJ])
Ti=Transformer.from_crs(32635,4326,always_xy=True)
rows=[]
def add(name,p,u,q,note): rows.append(dict(id=name,svg_x=round(float(p[0]),2),svg_y=round(float(p[1]),2),utm_e=round(float(u[0]),2),utm_n=round(float(u[1]),2),quality=q,note=note))
J=[ # plan junction, osm junction, quality, note
(6,202,'A','перехрестя вул. Армійська × вул. Дружби (північно-західна частина)'),
(3,13,'B','північний кінець: розвилка Воробинська × Шевченка; на плані розвилка трохи зміщена'),
(11,8,'B','Воробинська — відгалуження на схід біля ставків (північ)'),
(16,7,'A','Воробинська × Лесі Українки'),
(17,93,'A','Лесі Українки × проїзд на схід'),
(21,6,'A','Воробинська × Князя Гліба Дубровицького'),
(27,89,'A','Князя Гліба Дубровицького × Вʼячеслава Чорновола'),
(22,62,'B','Березова × Поштова (на плані Березова на ~12 мм західніше)'),
(24,61,'B','Колодязьна × Поштова'),
(28,60,'B','Шевченка × Поштова'),
(30,59,'A','Поштова × Улянії та Анастасії Гольшанських'),
(31,5,'A','Воробинська × Поштова'),
(40,2,'A','Воробинська × 1000-ліття Дубровиці'),
(45,96,'A','Макарівська × Колодязьна'),
(50,229,'A','Макарівська × Миру (центр, ринкова площа)'),
(52,1,'A','Макарівська × Воробинська × Набережна'),
(39,232,'C','Макарівська × діагональна дорога на південний захід (вул. Віктора Головка / Ст. Бандери)'),
(63,65,'B','Березова × Краєзнавців'),
(67,109,'A','Спортивна × Краєзнавців'),
(69,101,'A','Миру × Воробинська (південний кінець Воробинської)'),
(70,267,'A','Воробинська × Набережна (біля Миколаївської церкви)'),
(72,159,'B','Селиця × Шкільна'),
(73,64,'B','Березова × Шкільна'),
(76,74,'A','Шевченка × Шкільна'),
(77,111,'A','Спортивна × Шкільна'),
(79,100,'A','Миру × Шкільна × Крива'),
(84,219,'B','Грушевського × пров. Грушевського (захід)'),
(87,63,'B','Березова × Нова'),
(89,172,'A','Шевченка × Нова'),
(90,99,'A','Миру × Нова'),
(91,178,'A','Нова × Крива'),
(99,154,'A','Миру × Максима Абрамовича'),
(112,164,'B','Миру × Нагорянська (південь)'),
(96,155,'C','Нова (західний відрізок) × Віталія Камінського'),
(86,108,'B','Нова × Грушевського'),
(18,230,'C','західний кінець забудови Макарівської (на плані кінець вулиці, в OSM — перехрестя)'),
(54,195,'B','Набережна — злам біля костелу'),
(26,90,'B','Князя Гліба Дубровицького — східний кінець біля річки'),
]
for p,o,q,n in J: add(f'P{p}-O{o}',PJ[p],OX[o],q,n)
def cen(fid): return np.vstack([f for f in F if f['id']==fid][0]['rings']).mean(0)
def poly_c(fid): return np.array(Polygon([f for f in F if f['id']==fid][0]['rings'][0]).centroid.coords[0])
def osm_c(oid): return np.array(Polygon([o for o in O if o['id']==oid][0]['geoms'][0]).centroid.coords[0])
add('kostel',poly_c('path1'),osm_c(649189953),'A','Костел (план: path1 «Костел») ↔ OSM Костел Іоанна Хрестителя, центр будівлі')
add('mykolaivska',poly_c('path3'),osm_c(677087784),'A','Деревʼяна церква (план: path3 у «Території Деревʼяної церкви») ↔ OSM Свято-Миколаївська церква')
# Nativity church: biggest building inside bb005 territory
terr=Polygon([f for f in F if f['id']=='bb005'][0]['rings'][0])
bs=[f for f in F if f['layer']=='Будинки' and len(f['rings'][0])>=3 and terr.contains(Polygon(f['rings'][0]).centroid)]
b=max(bs,key=lambda f:Polygon(f['rings'][0]).area); print('nativity bldg',b['id'])
add('rizdva',np.array(Polygon(b['rings'][0]).centroid.coords[0]),osm_c(657910080),'B',f'Будівля в «Території Церкви» (план: {b["id"]}) ↔ OSM Церква Різдва Пресвятої Богородиці (форма будівлі могла змінитися)')
R=pickle.load(open(W+'railpts.pkl','rb'))
add('rail_W_bend',*R['rail_W_bend'],'C','вузькоколійка Дубровиця–Хіночі: західний злам (перетин прямих ділянок); OSM — трасa railway=razed, сама неточна')
add('rail_top_bend',*R['rail_top_bend'],'C','вузькоколійка: північний злам (перетин прямих ділянок), OSM razed')
# rail x Miru
from shapely.geometry import Point
rail_plan=LineString(np.vstack([np.load(W+'cl_bb025.npy')]))
Rutm=[g for o in O if o['id']==1460708791 for g in o['geoms']][0]
pl=np.load(W+'cl_bb025.npy'); seg=pl[(pl[:,0]>780)&(pl[:,0]<1100)]
c=seg.mean(0); d=np.linalg.svd(seg-c)[2][0]
m1,m2=PJ[114],PJ[112]
A=np.c_[d,-(m2-m1)]; s=np.linalg.solve(A,m1-c); pp=c+s[0]*d
miru=[o for o in O if o['tags'].get('name')=='вулиця Миру']
ru=LineString(Rutm); best=None
for o in miru:
    for g in o['geoms']:
        x=ru.intersection(LineString(g))
        if not x.is_empty:
            pts=[x] if x.geom_type=='Point' else list(x.geoms)
            for q in pts:
                if q.y<5712000: best=np.array(q.coords[0])
add('rail_x_Miru',pp,best,'B','перетин вузькоколійки з вул. Миру (південний виїзд)')
# rail bridge
riv=[o for o in O if o['id']==550951825][0]['geoms'][0]
x=ru.intersection(LineString(riv)); q=np.array((x if x.geom_type=='Point' else list(x.geoms)[0]).coords[0])
add('rail_bridge',Polygon([f for f in F if f['id']=='path5'][0]['rings'][0]).centroid.coords[0],q,'C','міст вузькоколійки через Горинь (план: Мости/path5) ↔ перетин OSM razed з руслом Горині (русло могло зміститися)')
# road bridge ends
br=[o for o in O if o['id']==675833344][0]['geoms'][0]
pb=[f for f in F if f['id']=='path4'][0]['rings'][0]
add('bridge_W',(pb[0]+pb[3])/2,br[-1],'C','західний кінець мосту через Горинь (вул. Нова → дорога на станцію); план: Мости/path4')
add('bridge_E',(pb[1]+pb[2])/2,br[0],'C','східний кінець того ж мосту')
for r in rows:
    lon,lat=Ti.transform(r['utm_e'],r['utm_n']); r['lon']=round(lon,7); r['lat']=round(lat,7)
with open('/home/claude/plan-mista/control_points.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['id','svg_x','svg_y','lon','lat','utm_e','utm_n','quality','note']); w.writeheader(); w.writerows(rows)
print(len(rows))
