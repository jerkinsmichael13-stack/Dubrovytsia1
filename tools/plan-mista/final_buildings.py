import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
from objfeat import *
import json
from shapely.ops import unary_union, transform as shp_tr
from shapely.geometry import mapping, MultiPolygon
from pyproj import Transformer
from collections import Counter
S1=pickle.load(open(OUT+'work/final_build_stage1.pkl','rb'))
prob=np.load(OUT+'work/prob.npy').astype(np.float32)
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
Mm=pickle.load(open(OUT+'work/memory.pkl','rb'))
Tw=Transformer.from_crs(32635,4326,always_xy=True)
log=Counter()
def rectilinear(p,theta):
    c=p.centroid; q=affinity.rotate(p,theta,origin=c).simplify(0.8)
    if q.geom_type!='Polygon': return None
    pts=np.array(q.exterior.coords)[:-1]
    for it in range(40):
        n=len(pts)
        if n<4: return None
        d=np.roll(pts,-1,0)-pts; hor=np.abs(d[:,0])>=np.abs(d[:,1])
        keep=np.array([hor[i-1]!=hor[i] for i in range(n)])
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
def ortho(p):
    """right angles; long side or facade parallel to nearest street; keep size"""
    L,Wd,ori=mrr(p); sb,sd,_,_=street_info(p.centroid)
    dv=((ori-sb)+45)%90-45
    theta=sb if (abs(dv)<=15 and sd<80) else round(ori)  # snap small angle noise
    rect_ratio=p.area/p.minimum_rotated_rectangle.area
    if rect_ratio>=0.85 or len(p.exterior.coords)<=6:
        d180=((ori-theta)+90)%180-90
        along,across=(L,Wd) if abs(d180)<=45 else (Wd,L)
        k=np.sqrt(p.area/(L*Wd)) if L*Wd>0 else 1
        R=Polygon([(-across/2,-along/2),(across/2,-along/2),(across/2,along/2),(-across/2,along/2)])
        R=affinity.scale(R,k,k,origin=(0,0)); R=affinity.translate(affinity.rotate(R,-theta,origin=(0,0)),p.centroid.x,p.centroid.y)
        return R,'прямокутник',theta==sb
    r=rectilinear(p,theta)
    if r is None or abs(r.area-p.area)/p.area>0.2: return p,'без змін',False
    return r,'прямі кути',theta==sb
# special buildings (kept as drawn, flagged)
special=[]
rel={g['id']:g for g in G if g['layer']=='Релігійні споруди'}
for gid,nm in [('path1','Костел'),('path3','Деревʼяна (Миколаївська) церква'),('bb010','Велика синагога'),('bb008','Дім священника')]:
    g=rel.get(gid)
    if g and len(g['rings_utm'][0])>=3: special.append((Polygon(g['rings_utm'][0]).buffer(0),nm,gid))
out=[]
def add(geom,origin,conf,src,extra=None):
    out.append(dict(_g=geom,origin=origin,confidence=conf,source_id=src,**(extra or {})))
# owner's individual houses
for p,g in S1['own']:
    gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
    for q in gs:
        R,meth,al=ortho(q); add(R,'план власника','—',p['id'],dict(method=meth,aligned_to_street=al)); log['власник']+=1
# photo detections and frontage fills (already rect, aligned)
for k in S1['kept']: add(k['R'],'за аерофото (шаблон)' if k['conf0']=='шаблон' else 'за аерофото',f"{k['conf0']} → перевірка {k['p2']:.2f}",k['mass'],dict(method='прямокутник',aligned_to_street=True,zone=k['zone'])); log['за фото']+=1
for k in S1['added']: add(k['R'],'вставлено вздовж вулиці',f"перевірка {k['p2']:.2f}",k['mass'],dict(method='прямокутник',aligned_to_street=True,zone=k['zone'])); log['вздовж вулиці']+=1
# small masses: building only if the photo shows roof signal, else garden
gardens=[]
for p,g in S1['big_keep']:
    w=win_stats(g,prob)
    a,m,_=w; s=float(np.nanmean(a[m])) if m.any() else 0
    if s>=0.45:
        R,meth,al=ortho(g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area)); add(R,'план власника (велика будівля)','фото: дах',p['id'],dict(method=meth,aligned_to_street=al,large=True)); log['мала маса → будівля']+=1
    else:
        gardens.append((g,p['id'])); log['мала маса → сад/двір']+=1
# mill / school etc. from the memory plan: flag nearest building
flag_pts=[(p['name'],Point(p['_u'])) for p in Mm['pts'] if any(s in p['name'] for s in ('Млин','гімназія','Тарбут','Пральня'))]
for s_poly,nm,gid in special:
    # remove owner buildings that coincide with special buildings, keep special as drawn
    out=[o for o in out if not (o['_g'].intersection(s_poly).area>0.5*min(o['_g'].area,s_poly.area))]
    add(s_poly,'план власника (особлива будівля)','—',gid,dict(method='без змін',special=nm)); log['особливі']+=1
# Nativity church building path150
for o in out:
    if o['source_id']=='path150': o['special']='Церква Різдва Пресвятої Богородиці'
for nm,pt in flag_pts:
    best=min(out,key=lambda o:o['_g'].distance(pt))
    if best['_g'].distance(pt)<25 and not best.get('special'): best['special']=nm.split(' (')[0]+' (за планом з пам\'яті, орієнтовно)'
# market stalls from memory plan are separate layer; flag buildings inside market polygon
mk=[p for p in Mm['polys'] if p['kind']=='ринок'][0]['_g']
for o in out:
    if mk.contains(o['_g'].centroid) and not o.get('special'): o['special']='забудова на ринку (крамниці?)'
# merge accidental overlaps
changed=True; it=0
while changed and it<5:
    changed=False; it+=1
    tree=STRtree([o['_g'] for o in out]); drop=set(); new=[]
    for i,o in enumerate(out):
        if i in drop: continue
        for j in tree.query(o['_g']):
            if j<=i or j in drop: continue
            q=out[j]; inter=o['_g'].intersection(q['_g']).area
            if inter<=0.5: continue
            small=min(o['_g'].area,q['_g'].area)
            if inter>0.5*small:  # one mostly inside the other -> keep the owner's/larger
                keep_o = (o['origin'].startswith('план') and not q['origin'].startswith('план')) or o['_g'].area>=q['_g'].area
                drop.add(j if keep_o else i); changed=True; log['перекриття: прибрано дубль']+=1
                if not keep_o: break
            else:  # partial overlap -> trim the newer one
                if q['origin'].startswith('план') and not o['origin'].startswith('план'): a_,b_=o,q
                else: a_,b_=q,o
                g2=a_['_g'].difference(b_['_g'].buffer(0.3))
                if g2.geom_type!='Polygon': g2=max(getattr(g2,'geoms',[g2]),key=lambda z:z.area) if not g2.is_empty else g2
                if g2.is_empty or g2.area<12: drop.add(out.index(a_)); log['перекриття: прибрано дрібне']+=1
                else: a_['_g']=g2; log['перекриття: обрізано']+=1
                changed=True
    out=[o for k,o in enumerate(out) if k not in drop]
# gardens: former masses minus buildings
massU=unary_union([g for p,g in S1['mer']])
bU=unary_union([o['_g'].buffer(1.0) for o in out])
gard=[]
for p,g in S1['mer']:
    gg=g.difference(bU) if True else g
    for q in ([gg] if gg.geom_type=='Polygon' else list(getattr(gg,'geoms',[]))):
        if q.area>40: gard.append(dict(_g=q,kind='сад / двір',source_id=p['id']))
# numbering & attributes
for k,o in enumerate(out,1):
    g=o['_g']; L,Wd,ori=mrr(g); sb,sd,_,_=street_info(g.centroid)
    o.update(id=f'b{k:04d}',area_m2=round(g.area,1),length_m=round(L,1),width_m=round(Wd,1),orientation_deg=round(ori,1))
def wgs(g): return shp_tr(lambda x,y,z=None:Tw.transform(x,y),g)
def rnd(o):
    if isinstance(o,float): return round(o,7)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
def dump(name,rows):
    json.dump({'type':'FeatureCollection','name':name,'features':[{'type':'Feature','properties':{k:(bool(v) if isinstance(v,np.bool_) else v) for k,v in r.items() if k!='_g'},'geometry':rnd(mapping(wgs(r['_g'])))} for r in rows]},open(OUT+name+'.geojson','w'),ensure_ascii=False)
dump('buildings_final',out); dump('gardens_final',gard)
pickle.dump(dict(buildings=out,gardens=gard),open(OUT+'work/final.pkl','wb'))
for k,v in sorted(log.items()): print(k,v)
print('total buildings',len(out),'gardens',len(gard), 'garden area ha',round(sum(g['_g'].area for g in gard)/1e4,1))
a=np.array([o['area_m2'] for o in out]); print('area median',np.median(a),'p10-90',np.percentile(a,[10,90]).round(0),'n>400',(a>400).sum(),'n<15',(a<15).sum())
print(Counter(o['origin'] for o in out))
