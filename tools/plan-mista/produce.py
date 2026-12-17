import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, json, csv, numpy as np
import street_names as SN
from collections import defaultdict
from pyproj import Transformer
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, mapping
from shapely.ops import unary_union, transform as shp_transform
from shapely.strtree import STRtree
OUT='/home/claude/plan-mista/'
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb')); C=pickle.load(open(OUT+'work/centrelines.pkl','rb')); O=pickle.load(open(OUT+'work/osm_utm.pkl','rb'))
T=Transformer.from_crs(32635,4326,always_xy=True)
def wgs(geom): return shp_transform(lambda x,y,z=None: T.transform(x,y), geom)
def rnd(o,n=7):
    if isinstance(o,float): return round(o,n)
    if isinstance(o,(list,tuple)): return [rnd(x,n) for x in o]
    if isinstance(o,dict): return {k:rnd(v,n) for k,v in o.items()}
    return o
def write(name,feats):
    fc={'type':'FeatureCollection','name':name,'crs':{'type':'name','properties':{'name':'urn:ogc:def:crs:OGC:1.3:CRS84'}},
        'features':[{'type':'Feature','properties':p,'geometry':rnd(mapping(wgs(g)))} for p,g in feats]}
    json.dump(fc,open(OUT+name+'.geojson','w'),ensure_ascii=False)
    print(name,len(feats))
def poly_of(g):
    rings=[r for r,c in zip(g['rings_utm'],g['closed']) if c and len(r)>=3]
    if not rings: return None
    ps=[Polygon(r).buffer(0) for r in rings]
    ps.sort(key=lambda p:-p.area); outer=ps[0]
    for p in ps[1:]:
        outer = outer.difference(p) if outer.contains(p) else outer.union(p)
    return outer
def lines_of(g): return [LineString(r) for r,c in zip(g['rings_utm'],g['closed']) if not c and len(r)>1]
# ---------- street centrelines (UTM) for orientation ----------
CL=[LineString(c['utm']) for c in C]
cl_tree=STRtree(CL)
def bearing(p,q):
    a=np.degrees(np.arctan2(q[0]-p[0],q[1]-p[1]))%180; return a
def street_bearing(pt):
    i=cl_tree.nearest(pt); L=CL[i]; d=L.project(pt); 
    a=L.interpolate(max(0,d-5)); b=L.interpolate(min(L.length,d+5))
    return bearing(a.coords[0],b.coords[0]), L.distance(pt), i
# ---------- OSM named streets ----------
osm_named=defaultdict(list)
for o in O:
    t=o['tags']
    if 'highway' in t and t.get('name') and t['highway'] not in('footway','path','steps','cycleway'):
        for g in o['geoms']:
            if len(g)>1: osm_named[t['name']].append(LineString(g))
osm_named={k:unary_union(v) for k,v in osm_named.items()}
osm_tree_names=list(osm_named); osm_tree=STRtree([osm_named[k] for k in osm_tree_names])
def osm_near(geom,buf=20):
    best=None;bl=0
    for i in osm_tree.query(geom.buffer(buf)):
        l=osm_named[osm_tree_names[i]].intersection(geom.buffer(buf)).length
        if l>bl: bl,best=l,osm_tree_names[i]
    return best
# ---------- buildings ----------
B=[];rows=[]
for g in G:
    if g['layer']!='Будинки': continue
    p=poly_of(g)
    if p is None or p.is_empty or p.area<0.5: continue
    mrr=p.minimum_rotated_rectangle; xy=np.array(mrr.exterior.coords)[:4]
    e1=np.linalg.norm(xy[1]-xy[0]); e2=np.linalg.norm(xy[2]-xy[1])
    if e1>=e2: L_,W_,ori=e1,e2,bearing(xy[0],xy[1])
    else: L_,W_,ori=e2,e1,bearing(xy[1],xy[2])
    rect=p.area/mrr.area if mrr.area>0 else 1
    sb,sd,si=street_bearing(p.centroid)
    dev=abs(((ori-sb)+45)%90-45)
    flags=[]
    if p.area<15: flags.append('tiny<15')
    if p.area>400: flags.append('large>400')
    if L_/max(W_,0.1)>=4 and L_>=30: flags.append('elongated')
    if rect<0.8 and p.area>150: flags.append('complex_outline')
    merged=any(f in flags for f in('large>400','elongated','complex_outline'))
    if g['id']=='path204': flags=['not_a_building:кругла_форма_біля_Горині_(Замкова_гора?)']; merged=False
    props=dict(id=g['id'],layer=g['layer'],area_m2=round(p.area,1),width_m=round(W_,1),length_m=round(L_,1),orientation_deg=round(ori,1),
               aspect=round(L_/max(W_,0.1),2),rectangularity=round(rect,2),street_bearing_deg=round(sb,1),deviation_from_street_deg=round(dev,1),
               dist_to_street_centreline_m=round(sd,1),n_vertices=sum(len(r) for r in g['rings_svg']),flags=','.join(flags),merged_mass=merged,
               osm_street_near=osm_near(p.centroid.buffer(1),60))
    B.append((props,p)); rows.append(props)
write('buildings',B)
with open(OUT+'buildings_stats.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
pickle.dump(B,open(OUT+'work/buildings.pkl','wb'))
# ---------- other layers ----------
def simple_layer(layer,name,extra=lambda g:{}):
    feats=[]
    for g in G:
        if g['layer']!=layer: continue
        p=poly_of(g); props=dict(id=g['id'],layer=layer,label=g['label'] if g['label']!=g['id'] else None,**extra(g))
        if p is not None and not p.is_empty: props['area_m2']=round(p.area,1); feats.append((props,p))
        for l in lines_of(g): feats.append((dict(props,geom='line'),l))
    write(name,feats)
simple_layer('Вода','water')
simple_layer('Заліззні дороги','rail')
simple_layer('Мости','bridges')
simple_layer('Релігійні споруди','religious')
simple_layer('Ділянки','plots')
simple_layer('Поля','fields')
# streets polygons
SP=[]
for g in G:
    if g['layer'] in('Вулиці','Польові дороги і дороги'):
        p=poly_of(g)
        if p is not None and not p.is_empty: SP.append((dict(id=g['id'],layer=g['layer'],plan_label=g['label'] if g['label']!=g['id'] else None,area_m2=round(p.area,1)),p))
write('streets_polygons',SP)
# street centrelines + OSM match
SC=[];match_rows=[]
for k,(c,L) in enumerate(zip(C,CL)):
    on=osm_near(L,15) if L.length>20 else None
    cov=osm_named[on].intersection(L.buffer(15)).length if on else 0
    SC.append((dict(id=f'cl{k}',kind=c['kind'],src_polygon=c['src_id'],plan_label=c['plan_label'],length_m=round(L.length,1),
                    osm_candidate=on if on and cov>0.3*L.length else None,
                    name_pre1919='',name_pl='',name_ussr='',name_now=''),L))
write('streets',SC)
# per OSM name: which plan streets
plan_lines=defaultdict(list)
for (props,L) in SC: plan_lines[props['src_polygon']].append(L)
labels={}
for props,p in SP: labels[props['id']]=props['plan_label']
hull=unary_union([p for _,p in SP]).buffer(60)
for nm,ol in sorted(osm_named.items()):
    inside=ol.intersection(hull)
    if inside.length<30: continue
    cands=[]
    for sid,ls in plan_lines.items():
        u=unary_union(ls); ov=inside.intersection(u.buffer(15)).length
        if ov>45: cands.append((ov,sid))  # <45 m = just crossing a perpendicular street
    cands.sort(reverse=True)
    def fmt(c): return f"{c[1]}" + (f" «{labels.get(c[1])}»" if labels.get(c[1]) else '')
    match_rows.append(dict(osm_name=nm,osm_length_in_plan_area_m=round(inside.length),
        plan_street=fmt(cands[0]) if cands else '', overlap_m=round(cands[0][0]) if cands else 0,
        coverage_pct=round(100*cands[0][0]/inside.length) if cands else 0,
        other_plan_streets='; '.join(f"{fmt(c)} ({round(c[0])} м)" for c in cands[1:4]),
        status=('нема на плані / не знайдено' if not cands else 'добрий збіг' if (cands[0][0]/inside.length>0.6 or cands[0][0]>300) else 'слабкий збіг' if cands[0][0]<80 else 'частковий збіг'),
        name_pre1919=SN.OWNER.get(nm,{}).get('name_pre1919',''),name_pl=SN.OWNER.get(nm,{}).get('name_pl',''),name_ussr=SN.OWNER.get(nm,{}).get('name_ussr',''),name_now=nm,
        old_name_note=SN.OWNER.get(nm,{}).get('old_name_note',''),name_jewish_plan=SN.JEWISH.get(nm,('',''))[0],jewish_plan_note=SN.JEWISH.get(nm,('',''))[1]))
match_rows.sort(key=lambda r:(-r['overlap_m']))
with open(OUT+'street_names_match.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(match_rows[0])); w.writeheader(); w.writerows(match_rows)
print('match rows',len(match_rows))
