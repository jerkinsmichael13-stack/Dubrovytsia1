"""Export all layers for the site page (WGS84, simplified) as plan-mista-data.js"""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, json, csv, re, numpy as np, model
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, mapping, shape
from shapely.ops import unary_union, transform as shp_tr, linemerge
from pyproj import Transformer
OUT='/home/claude/plan-mista/'
Tw=Transformer.from_crs(32635,4326,always_xy=True)
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb')); C=pickle.load(open(OUT+'work/centrelines.pkl','rb'))
F=pickle.load(open(OUT+'work/final.pkl','rb')); Mm=pickle.load(open(OUT+'work/memory.pkl','rb')); O=pickle.load(open(OUT+'work/osm_utm.pkl','rb'))
f=model.build('tps',0.03)
def wgs(g): return shp_tr(lambda x,y,z=None:Tw.transform(x,y),g)
def coords(g,nd=6):
    m=mapping(wgs(g))
    def r(o):
        if isinstance(o,float): return round(o,nd)
        return [r(x) for x in o]
    return {'type':m['type'],'coordinates':r(m['coordinates'])}
def feat(g,props): return {'type':'Feature','properties':props,'geometry':coords(g)}
def polys_of(gr):
    ps=[Polygon(r).buffer(0) for r,c in zip(gr['rings_utm'],gr['closed']) if c and len(r)>=3]
    ps=[p for p in ps if p.area>0]
    if not ps: return None
    ps.sort(key=lambda p:-p.area); o=ps[0]
    for p in ps[1:]: o=o.difference(p) if o.contains(p) else o.union(p)
    return o
D={}
# ---------- fields with furrow direction
r=ET.parse('/tmp/plan.svg').getroot(); S='{http://www.w3.org/2000/svg}'
pat={p.get('id'):p.get('patternTransform') for p in r.iter(S+'pattern')}
def pat_dir(pid):
    m=pat.get(pid,'')
    if m.startswith('matrix'):
        a=[float(x) for x in re.findall(r'[-\d.e]+',m)]; return np.array([a[0],a[1]])
    return np.array([1.0,0.0])
copy={g['id']:g for g in G if g['layer']=='Копія Поля'}
fields=[g for g in G if g['layer']=='Поля' and g['tag']=='path']
cps=[g for g in G if g['layer']=='Копія Поля' and g['tag']=='path']
D['fields']=[]
for g in fields:
    p=polys_of(g)
    if p is None: continue
    m=min(cps,key=lambda c:abs(polys_of(c).area-p.area) if polys_of(c) else 1e18)
    pid=re.search(r'url\(#(pattern\d+)\)',m['style']).group(1)
    d=pat_dir(pid); d=d/np.linalg.norm(d)
    # field centroid in plan coords
    cs=np.vstack(g['rings_svg']); c=cs.mean(0)
    U=f(np.array([c,c+d*5])); v=U[1]-U[0]; brg=float(np.degrees(np.arctan2(v[0],v[1]))%180)
    D['fields'].append(feat(p.simplify(1.5),{'id':g['id'],'furrow':round(brg,1)}))
# meadows (owner's green areas by the rivers)
D['meadows']=[feat(polys_of(g).simplify(1.5),{'id':g['id']}) for g in G if g['layer']=='Зелені ділянки біля річок, і тд.' and g['tag']=='path' and polys_of(g) is not None and polys_of(g).area>5000]
# plots and gardens
D['plots']=[feat(polys_of(g).simplify(0.5),{'id':g['id']}) for g in G if g['layer']=='Ділянки' and polys_of(g) is not None]
D['gardens']=[feat(x['_g'].simplify(0.5),{'id':f"g{k}",'src':x['source_id']}) for k,x in enumerate(F['gardens'])]
D['water']=[feat(polys_of(g).simplify(0.4),{'id':g['id']}) for g in G if g['layer']=='Вода' and polys_of(g) is not None]
# religious territories / cemeteries
rel=[]
for g in G:
    if g['layer']!='Релігійні споруди': continue
    p=polys_of(g)
    if p is None or p.area<50: continue
    lab=g['label'] if g['label'] and g['label']!=g['id'] else ''
    kind='jewish_cemetery' if 'Єврейське' in lab else ('church_ground' if 'Територія' in lab else 'other')
    if kind=='other': continue
    rel.append(feat(p.simplify(0.3),{'id':g['id'],'name':lab.replace('Cтаре','Старе'),'kind':kind}))
D['religious']=rel
# buildings
D['buildings']=[]
for b in F['buildings']:
    pr={k:(bool(v) if isinstance(v,(np.bool_,)) else v) for k,v in b.items() if k in('id','origin','confidence','area_m2','length_m','width_m','orientation_deg','special','source_id','zone')}
    D['buildings'].append(feat(b['_g'],pr))
# trees & haystacks (owner's decorative layer)
trees=[];hay=[]
for g in G:
    if g['layer']!='Копиці і тд.': continue
    fl=re.search(r'fill:([^;]+)',g['style']); fl=fl.group(1) if fl else ''
    c=np.vstack(g['rings_utm']).mean(0)
    if g['tag']=='ellipse' and fl=='#5c7238': trees.append(Point(c))
    if g['tag']=='ellipse' and fl=='#eecb5a': hay.append(Point(c))
D['trees']=[feat(p,{}) for p in trees]; D['hay']=[feat(p,{}) for p in hay]
# ---------- streets rebuilt
def poly_width(src):
    gr=[g for g in G if g['id']==src]
    if not gr: return 0
    p=polys_of(gr[0]); L=sum(LineString(c['utm']).length for c in C if c['src_id']==src)
    return p.area/L if (p is not None and L>0) else 0
names={r['osm_name']:r for r in csv.DictReader(open(OUT+'street_names_match.csv'))}
MAIN={'bb017','bb021','bb018','path927','path917'}
def chaikin(a,n=2):
    for _ in range(n):
        q=[a[0]]
        for p0,p1 in zip(a[:-1],a[1:]): q+= [0.75*p0+0.25*p1, 0.25*p0+0.75*p1]
        q.append(a[-1]); a=np.array(q)
    return a
cls_w={'main':13.0,'ordinary':9.5,'lane':6.5,'road':8.0,'field':4.0}
SL=[];byc={k:[] for k in cls_w}
for k,c in enumerate(C):
    L=LineString(c['utm']).simplify(1.6)
    if L.length<6: continue
    a=chaikin(np.array(L.coords),2) if len(L.coords)>2 else np.array(L.coords)
    L=LineString(a)
    w=poly_width(c['src_id'])
    if c['kind']=='street': cl='main' if c['src_id'] in MAIN else ('ordinary' if w>=8 else 'lane')
    else: cl='road' if w>=7 else 'field'
    byc[cl].append(L)
    on=None
    # osm candidate from streets.geojson attributes is recomputed here
    SL.append(dict(k=k,L=L,cls=cl,src=c['src_id'],label=c['plan_label']))
# OSM name per centreline (coverage of same-named OSM within 15 m)
osm_named={}
for o in O:
    t=o['tags']
    if 'highway' in t and t.get('name') and t['highway'] not in('footway','path','steps','cycleway'):
        osm_named.setdefault(t['name'],[]).extend(LineString(g) for g in o['geoms'] if len(g)>1)
osm_named={k:unary_union(v) for k,v in osm_named.items()}
for s in SL:
    best=None;bl=0
    if s['L'].length>=25:
        buf=s['L'].buffer(16)
        for nm,ol in osm_named.items():
            if not ol.intersects(buf): continue
            l=ol.intersection(buf).length
            if l>bl: bl,best=l,nm
    s['osm']=best if best and bl>0.45*s['L'].length else None
# polygons per class (union = clean junctions)
D['streets']={}
order=['field','road','lane','ordinary','main']
for cl in order:
    if not byc[cl]: continue
    u=unary_union([L.buffer(cls_w[cl]/2,cap_style=1,join_style=1,quad_segs=4) for L in byc[cl]]).simplify(0.3)
    D['streets'][cl]=coords(u)
# street lines for interaction + label anchors
def nm_props(osm):
    r=names.get(osm) if osm else None
    def short(s): return s.replace('вулиця ','вул. ').replace(' вулиця','').replace('провулок ','пров. ').replace(' провулок',' пров.') if s else s
    if not r: return dict(now='',pre1919='',pl='',ussr='',jewish='',jewish_note='',old_note='')
    return dict(now=short(r['name_now']),pre1919=r['name_pre1919'],pl=r['name_pl'],ussr=r['name_ussr'],jewish=r['name_jewish_plan'],jewish_note=r['jewish_plan_note'],old_note=r['old_name_note'])
D['street_lines']=[]
for s in SL:
    if s['cls']=='field' and not s['osm']: continue
    L=s['L']; pr=dict(id=f"s{s['k']}",cls=s['cls'],len=round(L.length),**nm_props(s['osm']))
    # label anchors every ~350 m on straight-ish parts
    anchors=[]
    if L.length>=110:
        n=max(1,int(L.length//350)); 
        for i in range(n):
            u=L.length*(i+0.5)/n; a=np.array(L.interpolate(max(0,u-25)).coords[0]); b=np.array(L.interpolate(min(L.length,u+25)).coords[0]); p=L.interpolate(u)
            brg=float(np.degrees(np.arctan2(b[0]-a[0],b[1]-a[1])))
            lon,lat=Tw.transform(p.x,p.y); anchors.append([round(lat,6),round(lon,6),round(brg,1)])
    pr['anchors']=anchors
    D['street_lines'].append(feat(L.simplify(1.0),pr))
# railways
rail_n=[]
for g in G:
    if g['layer']=='Заліззні дороги':
        p=polys_of(g)
        # centreline of the narrow polygon via skeleton points ordered along the long axis
        rail_n.append(p)
from skimage.morphology import skeletonize
from rasterio.features import rasterize
from rasterio.transform import from_origin
def poly_centreline(p,res=1.0):
    x0,y0,x1,y1=p.bounds; W=int((x1-x0)/res)+4; H=int((y1-y0)/res)+4
    tr=from_origin(x0-2*res,y1+2*res,res,res)
    m=rasterize([(p,1)],out_shape=(H,W),transform=tr).astype(bool); sk=skeletonize(m)
    from skan import Skeleton
    Sk=Skeleton(sk); best=None
    for i in range(Sk.n_paths):
        pc=Sk.path_coordinates(i)
        if best is None or len(pc)>len(best): best=pc
    pts=np.c_[x0-2*res+(best[:,1]+0.5)*res, y1+2*res-(best[:,0]+0.5)*res]
    return LineString(pts).simplify(1.5)
D['rail_narrow']=[]
for p in rail_n:
    try: D['rail_narrow'].append(feat(poly_centreline(p),{'name':'Вузькоколійна залізниця (Дубровиця — Хіночі)'}))
    except Exception as e: print('rail skel fail',e)
allb=unary_union([b['_g'] for b in F['buildings']]); ext=unary_union([polys_of(g) for g in G if g['layer']=='Поля' and polys_of(g)]).envelope
frame=Polygon(f(np.array([[0,0],[2204,0],[2204,2117],[0,2117]])))
D['rail_main']=[feat(LineString(g).intersection(frame),{'name':'Залізниця Сарни — Лунінець (лінія з OSM)'}) for o in O if o['tags'].get('railway')=='rail' and o['tags'].get('service') not in('siding','yard','spur') for g in o['geoms'] if len(g)>1 and LineString(g).intersects(frame)]
D['rail_main']=[x for x in D['rail_main'] if x['geometry']['coordinates']]
D['bridges']=[feat(polys_of(g),{'id':g['id']}) for g in G if g['layer']=='Мости' and polys_of(g) is not None]
# memory plan
D['memory_polys']=[feat(p['_g'],{'name':p['name'],'kind':p['kind'],'confidence':p['confidence'],'note':p['note'],'source':p['source']}) for p in Mm['polys']]
D['ghetto']=[feat(l['_g'],{'name':l['name'],'confidence':l['confidence'],'note':l['note'],'source':l['source']}) for l in Mm['lines']]
D['memory_pts']=[feat(Point(p['_u']),{'name':p['name'],'kind':p['kind'],'confidence':p['confidence'],'note':p['note'],'source':p['source']}) for p in Mm['pts'] if 'кладовище' not in p['name'].lower()]
D['frame']=coords(frame); D['frame_inner']=coords(frame.buffer(-22,join_style=2))
fx=np.array(wgs(frame).bounds); D['bounds']=[[round(fx[1],5),round(fx[0],5)],[round(fx[3],5),round(fx[2],5)]]
# ---- building -> nearest named street line (within 40 m)
from shapely.strtree import STRtree
nl=[(x['properties']['id'],shape(x['geometry'])) for x in D['street_lines']]
SLU={s_['k']:s_['L'] for s_ in SL}
utm_lines=[(f"s{s_['k']}",s_['L']) for s_ in SL if any(x['properties']['id']==f"s{s_['k']}" for x in D['street_lines'])]
tr_=STRtree([l for _,l in utm_lines])
for fe,b in zip(D['buildings'],F['buildings']):
    i=tr_.nearest(b['_g'].centroid); d=utm_lines[i][1].distance(b['_g'].centroid)
    fe['properties']['street']=utm_lines[i][0] if d<40 else ''
# ---- water ripples (inner offset lines, metres)
rip=[]
for g in G:
    if g['layer']!='Вода': continue
    p=polys_of(g)
    if p is None: continue
    for k,dd in enumerate((2.5,5.5,9.5)):
        q=p.buffer(-dd)
        if q.is_empty: break
        for part in ([q] if q.geom_type=='Polygon' else list(q.geoms)):
            if part.area<30: continue
            rip.append(feat(LineString(part.exterior.coords).simplify(0.6),{'k':k}))
D['ripples']=rip
# ---- landmark labels
lm=[]
big=max([polys_of(g) for g in G if g['layer']=='Вода' and polys_of(g)],key=lambda p:p.area)
for g in G:
    if g['layer']=='Релігійні споруди' and g['label'] and g['label']!=g['id']:
        p=polys_of(g)
        if p is None: continue
        nm=g['label'].replace('Cтаре','Старе').replace('Територія ','')
        nm={'Церкви':'Церква Різдва Богородиці','Костелу':'Костел','Дерев\'яної церкви':'Миколаївська церква'}.get(nm,nm)
        c=p.representative_point(); lon,lat=Tw.transform(c.x,c.y); lm.append(dict(lat=round(lat,6),lng=round(lon,6),t=nm,k='rel'))
# river label: point on the largest water polygon near the town
c=big.intersection(Point(470150,5713000).buffer(700)).representative_point(); lon,lat=Tw.transform(c.x,c.y); lm.append(dict(lat=round(lat,6),lng=round(lon,6),t='Горинь',k='river'))
c=big.intersection(Point(469600,5711300).buffer(500)).representative_point(); lon,lat=Tw.transform(c.x,c.y); lm.append(dict(lat=round(lat,6),lng=round(lon,6),t='Горинь',k='river'))
zh=[g for g in G if g['id']=='path204'][0]; zp=polys_of(zh).simplify(0.4)
D['mound']=[feat(zp,{'name':'Замкова гора'})]+[feat(LineString(zp.buffer(-d).exterior.coords).simplify(0.4),{'ring':k}) for k,d in enumerate((7,15,24)) if not zp.buffer(-d).is_empty and zp.buffer(-d).geom_type=='Polygon']
c=zp.representative_point(); lon,lat=Tw.transform(c.x,c.y); lm.append(dict(lat=round(lat,6),lng=round(lon,6),t='Замкова гора',k='mound'))
D['landmarks']=lm
def fc(v): return {'type':'FeatureCollection','features':v}
outd={k:(fc(v) if isinstance(v,list) and v and isinstance(v[0],dict) and v[0].get('type')=='Feature' else v) for k,v in D.items()}
s='/* План міста Дубровиці (1930-ті / аерофото 1940-х). Згенеровано tools/plan-mista; не редагувати вручну. */\nwindow.PLAN_MISTA='+json.dumps(outd,ensure_ascii=False,separators=(',',':'))+';\n'
open(OUT+'work/plan-mista-data.js','w').write(s)
print('size MB',round(len(s.encode())/1e6,2)); print({k:(len(v['features']) if isinstance(v,dict) and 'features' in v else '') for k,v in outd.items()})
print('named lines',sum(1 for x in D['street_lines'] if x['properties']['now']))
