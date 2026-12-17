"""Place features from the Yizkor-book memory plan (schematic) onto the georeferenced plan by street topology."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import numpy as np, json, pickle, model
from scipy.interpolate import RBFInterpolator
from shapely.geometry import Polygon, LineString, Point, mapping, box
from shapely.ops import transform as shp_tr
from pyproj import Transformer
OUT='/home/claude/plan-mista/'
PJ=np.load(OUT+'work/plan_junctions.npy'); f=model.build('tps',0.03)
Tw=Transformer.from_crs(32635,4326,always_xy=True)
# memory-plan junction (px in 1165x1500 downscaled image; full image = x*5.333) -> plan junction
pairs=[((300,578),42),((330,578),45),((383,578),47),((455,578),48),((617,578),50),((758,578),52),
       ((300,302),22),((383,302),28),((455,302),30),((758,302),31),((455,420),38),((758,420),40),
       ((300,798),63),((385,798),64),((487,798),67),((617,798),68),((758,798),70),
       ((300,948),73),((385,948),76),((487,948),77),((617,948),79),
       ((300,1150),87),((385,1150),89),((617,1150),90),((758,1150),91)]
M=np.array([p for p,_ in pairs],float); P=np.array([PJ[j] for _,j in pairs])
mp=RBFInterpolator(M/100,P,kernel='thin_plate_spline',smoothing=0.5,degree=1)
res=np.linalg.norm(mp(M/100)-P,axis=1); print('memory->plan fit residual mm: median',np.median(res).round(1),'max',res.max().round(1))
def m2u(pts): return f(mp(np.atleast_2d(np.asarray(pts,float))/100))
hull=Polygon(M[[6,9,24,21]]).buffer(10)  # memory-plan area covered by junction pairs
def conf_of(pt,base):
    return base if hull.contains(Point(pt)) else 'низька (поза опорними перехрестями)'
SRC='план з пам\'яті, Sefer Dombrovitsa (І. Фейгельштейн)'
pts=[];polys=[];lines=[]
def P_(name,xy,kind,base='середня',note=''):
    u=m2u([xy])[0]; pts.append(dict(name=name,kind=kind,source=SRC,confidence=conf_of(xy,base),note=note,mem_px=[xy[0],xy[1]],_u=u))
def POLY(name,xys,kind,base='середня',note=''):
    xys=np.array(xys,float)
    # densify then transform
    d=[];
    for a,b in zip(xys,np.roll(xys,-1,0)):
        for t in np.linspace(0,1,8,endpoint=False): d.append(a+(b-a)*t)
    U=m2u(np.array(d)); c=xys.mean(0)
    polys.append(dict(name=name,kind=kind,source=SRC,confidence=conf_of(c,base),note=note,_g=Polygon(U)))
def RECT(name,x0,y0,x1,y1,kind,base='середня',note=''): POLY(name,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],kind,base,note)
RECT('Ринок (площа)',465,435,597,565,'ринок','середня','на аерофото тут відкрита площа з рядами ятей')
for col,(x0,x1) in enumerate([(601,616),(640,655)]):
    for row,(y0,y1) in enumerate([(441,454),(466,479),(491,504),(516,529),(541,554)]):
        RECT(f'Крамниця (ряд {col+1}, №{row+1})',x0,y0,x1,y1,'крамниця','низька','кількість і розміри — схематично, як на плані з пам\'яті')
POLY('Сквер з діагональними доріжками біля ринку',[(660,440),(732,440),(732,556),(660,556)],'сквер','середня','на аерофото — квартал з деревами між ринком і Воробинською')
G0=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
_k=[g for g in G0 if g['id']=='bb006'][0]['rings_utm'][0]; _m=[g for g in G0 if g['id']=='path204'][0]['rings_utm'][0]
polys.append(dict(name='Ботанічний сад',kind='сад',source=SRC,confidence='низька',note='на плані з пам\'яті — між Воробинською і річкою, від «до річки» до «до ринку»; це той самий квартал, що «Територія Костелу» на плані власника; контур узято з неї',_g=Polygon(_k).buffer(0)))
polys.append(dict(name='Парк зі зіркоподібними доріжками (№2)',kind='сквер',source=SRC,confidence='низька',note='на плані з пам\'яті — на схід від Плянтової (Воробинської) і на південь від «до ринку»; тут на плані власника кругла фігура (Замкова гора?) — контур = вона + 20 м',_g=Polygon(_m).buffer(20)))
POLY('Пральня',[(685,868),(700,862),(760,868),(842,874),(842,886),(760,882),(700,890),(690,905),(680,890)],'будівля','низька','криволінійна форма на плані з пам\'яті; призначення за підписом')
P_('Пральня',(760,875),'будівля','низька')
P_('Єврейська гімназія',(760,925),'школа','низька')
P_('Тарбут (школа)',(530,258),'школа','низька','поряд «Б.Е.» (абревіатура)')
P_('Б.Е. (абревіатура, не розшифровано)',(530,240),'будівля','низька')
P_('Млин Бадмана (в інших джерелах — Барман)',(585,1170),'млин','середня','на південь від Нової, біля дороги на Бережницю')
for n,xy in {'21':(410,327),'22':(448,352),'26':(640,397),'20':(418,470),'19':(412,545),'10':(548,628),'9':(548,662),'13':(545,690),'16':(520,740),'8':(535,770),'11':(380,743),'12':(383,757),'14':(355,750),'29':(660,700),'5':(668,780),'4':(748,790),'3':(768,830),'33':(640,850),'34':(650,880),'35':(643,912),'1':(790,478),'2 (будівля біля Воробинської)':(795,455),'31':(793,505),'36':(785,563)}.items():
    P_(f'Будівля №{n} (легенда до номерів не надана)',xy,'нумерована будівля','низька')
# ghetto boundary
gh=np.array([(305,312),(455,312),(455,568),(612,568),(612,946),(305,946),(305,312)],float)
d=[]
for a,b in zip(gh[:-1],gh[1:]):
    for t in np.linspace(0,1,12,endpoint=False): d.append(a+(b-a)*t)
d.append(gh[-1]); lines.append(dict(name='Межа гетто (за планом з пам\'яті)',kind='межа гетто',source=SRC,confidence='низька',note='проведена вулицями: Поштова – Гольшанських – Макарівська – Миру – Шкільна – Березова',_g=LineString(m2u(np.array(d)))))
# cemeteries: take owner's polygons (they exist on the georeferenced plan)
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
for g in G:
    if g['id'] in('bb011','bb012'):
        c=g['rings_utm'][0].mean(0); pts.append(dict(name=g['label']+' (є і на плані з пам\'яті)',kind='кладовище',source=SRC+' + план власника',confidence='висока',note='',mem_px=None,_u=c))
P_('Християнський цвинтар',(800,128),'кладовище','низька','поза опорними перехрестями; уточнити за фото')
P_('Старе єврейське кладовище (за планом з пам\'яті)',(460,130),'кладовище','низька','для порівняння з контуром власника')
P_('Нове єврейське кладовище (за планом з пам\'яті)',(180,140),'кладовище','низька','для порівняння з контуром власника')
def wgs(g): return shp_tr(lambda x,y,z=None:Tw.transform(x,y),g)
def rnd(o):
    if isinstance(o,float): return round(o,7)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
FP=[{'type':'Feature','properties':{k:v for k,v in p.items() if not k.startswith('_')},'geometry':rnd(mapping(wgs(Point(p['_u']))))} for p in pts]
json.dump({'type':'FeatureCollection','name':'memory_plan_points','features':FP},open(OUT+'memory_plan_points.geojson','w'),ensure_ascii=False)
FG=[{'type':'Feature','properties':{k:v for k,v in p.items() if not k.startswith('_')},'geometry':rnd(mapping(wgs(p['_g'])))} for p in polys+lines]
json.dump({'type':'FeatureCollection','name':'memory_plan_shapes','features':FG},open(OUT+'memory_plan_shapes.geojson','w'),ensure_ascii=False)
pickle.dump(dict(pts=pts,polys=polys,lines=lines),open(OUT+'work/memory.pkl','wb'))
print(len(pts),'points',len(polys),'polys',len(lines),'lines')
