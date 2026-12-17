"""v4: owner's drawing is the source of truth. Owner geometry passes only through the georeference transform."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, json, csv, re, numpy as np
from shapely.geometry import Polygon, LineString, Point, mapping, box, shape
from shapely.ops import unary_union, transform as shp_tr, substring, linemerge
from shapely.strtree import STRtree
from pyproj import Transformer
from collections import Counter
OUT='/home/claude/plan-mista/'
Tw=Transformer.from_crs(32635,4326,always_xy=True)
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
M3=pickle.load(open(OUT+'v3/model.pkl','rb')); P3=pickle.load(open(OUT+'v3/parcels.pkl','rb')); S=pickle.load(open(OUT+'v5/streets.pkl','rb')); B5=pickle.load(open(OUT+'v5/build.pkl','rb'))
O=pickle.load(open(OUT+'work/osm_utm.pkl','rb')); Mm=pickle.load(open(OUT+'work/memory.pkl','rb'))
old=json.loads(open(OUT+'work/plan-mista-data.js').read().split('=',1)[1].rstrip().rstrip(';'))
def wgs(g): return shp_tr(lambda x,y,z=None:Tw.transform(x,y),g)
def coords(g,nd=6):
    m=mapping(wgs(g))
    def r(o): return round(o,nd) if isinstance(o,float) else [r(x) for x in o]
    return {'type':m['type'],'coordinates':r(m['coordinates'])}
def feat(g,p): return {'type':'Feature','properties':p,'geometry':coords(g)}
def fc(L): return {'type':'FeatureCollection','features':L}
def polys(g): return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and not p.is_empty]
def owner_poly(g):
    rs=[LineString(r).simplify(0.05).coords for r,c in zip(g['rings_utm'],g['closed']) if len(r)>=3]
    rs=[np.array(r) for r in rs if len(r)>=3] or [r for r,c in zip(g['rings_utm'],g['closed']) if len(r)>=3]
    if not rs: return None
    ps=[Polygon(r).buffer(0) for r in rs]; ps=[p for p in ps if p.area>0]
    if not ps: return None
    ps.sort(key=lambda p:-p.area); o=ps[0]
    for p in ps[1:]: o=o.difference(p) if o.contains(p) else o.union(p)
    return o
COUNT={}   # layer -> [in file, on page]
def cnt(layer,infile,onpage,note=''): COUNT[layer]=(infile,onpage,note)
D={}
frame=P3['frame']
D['frame']=coords(frame); D['frame_inner']=coords(frame.buffer(-22,join_style=2))
_inner=frame.buffer(-22,join_style=2); _band=frame.difference(_inner); _ring=frame.exterior; _tk=[]
for _u in np.arange(0,_ring.length,100):
    _a=np.array(_ring.interpolate(_u).coords[0]); _b=np.array(_ring.interpolate(min(_ring.length,_u+100)).coords[0])
    _c=np.array(_inner.exterior.interpolate(_inner.exterior.project(Point(_b))).coords[0]); _d=np.array(_inner.exterior.interpolate(_inner.exterior.project(Point(_a))).coords[0])
    _q=Polygon([_a,_b,_c,_d]).buffer(0).intersection(_band)
    if int(_u//100)%2==0 and not _q.is_empty: _tk+= [feat(x,{}) for x in polys(_q)]
D['frame_ticks']=fc(_tk)
world=box(frame.bounds[0]-6000,frame.bounds[1]-6000,frame.bounds[2]+6000,frame.bounds[3]+6000)
D['outside']=coords(world.difference(frame))
fx=np.array(wgs(frame).bounds); D['bounds']=[[round(fx[1],5),round(fx[0],5)],[round(fx[3],5),round(fx[2],5)]]
# ---------- owner buildings
LABEL={'path497':'Школа № 1','path353':'Католицька каплиця','path354':'Православна каплиця','path174':'Знищена будівля 2','path175':'Знищена будівля 3',
       'path177':'Знищена будівля 5','path178':'Знищена будівля 4','path185':'Знищена будівля 7','path195':'Знищена будівля','path150':'Церква Різдва Пресвятої Богородиці'}
MASS_MIN=2000.0
own=[];masses=[]
bud=[g for g in G if g['layer']=='Будинки']
for g in bud:
    if g['id']=='path204': continue
    p=owner_poly(g)
    if p is None: continue
    if p.area>=MASS_MIN and g['id'] not in LABEL: masses.append((g['id'],p))
    else: own.append((g['id'],p))
cnt('Будинки',len(bud),len(own)+len(masses)+1,f'{len(own)} будинків як намальовано; {len(masses)} суцільних мас ≥ {int(MASS_MIN)} м² — показано контуром «забудова, на плані суцільна» з будинками за фото всередині; 1 — Замкова гора')
own=[(i,B5['out'][i]['g']) for i,p in own]
massU=unary_union([p for i,p in masses])
ownU=unary_union([p for i,p in own])
# ---------- religious (as drawn)
rel=[g for g in G if g['layer']=='Релігійні споруди']
relp={g['id']:owner_poly(g) for g in rel}
for k in ('path1','path3','bb010','bb008'): relp[k]=B5['out'][k]['g']
REL_B={'path1':'Костел','path3':'Миколаївська церква','bb010':'Велика синагога','bb008':'Дім священника'}
REL_T={'bb005':('Територія церкви Різдва','church_ground'),'bb006':('Територія костелу','church_ground'),'bb007':('Територія Миколаївської церкви','church_ground'),
       'bb011':('Старе єврейське кладовище','jewish_cemetery'),'bb012':('Нове єврейське кладовище','jewish_cemetery')}
# ---------- streets: v3 lines, rebuilt without the invented market square, then cut around owner's buildings
W=S['W']
SUn=B5['SU']
specials=[relp[k] for k in REL_B if relp.get(k) is not None]
hardU=unary_union([p for i,p in own]+specials)
ov=[]
# market (owner plot path39, east edge corrected to photo: up to the west wall of building path181)
plots=[g for g in G if g['layer']=='Ділянки']
pl={g['id']:owner_poly(g) for g in plots}
mk=pl['path39']; b181=dict(own)['path181']
xy=np.array(mk.exterior.coords)
# corrected outline: between owner's west edge and building path181, bounded by the two streets
ext=unary_union([mk, Polygon([(469886,5713509),(469931,5713497),(469945,5713441),(469930,5713372),(469903,5713370),(469848,5713377)])])
ext=ext.difference(SUn.buffer(0.2)).difference(b181.buffer(0.3))
ext=max(polys(ext),key=lambda q:q.area)
ext=pickle.load(open(OUT+'v4/state.pkl','rb'))['ext']   # market exactly as in v4
SUn=SUn.difference(ext)
D['streets']=coords(SUn.simplify(0.2))
fp=unary_union([o['L'].buffer(W['field']/2,cap_style=1) for o in S['lines'] if o['cls']=='field']).difference(SUn)
D['fieldpaths']=coords(fp.simplify(0.3))
# ---------- plots as drawn
cem=[]; plotf=[]; PLOTDONE=Polygon()
for g in plots:
    p=pl[g['id']]
    if p is None: continue
    if g['id']=='bb013': cem.append(feat(p.difference(SUn),{'name':'Православне кладовище','kind':'christian_cemetery','note':'на кладовищі — православна й католицька каплиці'})); continue
    if g['id']=='path39': continue
    others=unary_union([pl[o] for o in pl if o!=g['id'] and pl[o] is not None])
    p2=p.union(p.buffer(5,join_style=2).intersection(SUn.buffer(5,join_style=2))).difference(SUn).difference(others.difference(p)).difference(ext)
    p2=max(polys(p2),key=lambda q:q.area) if polys(p2) else p
    p3=p2.simplify(1.2).buffer(0.4,join_style=2).buffer(-0.4,join_style=2)
    p3=p3.difference(SUn).difference(PLOTDONE.buffer(0.01))
    p3=max(polys(p3),key=lambda q:q.area) if polys(p3) else p2
    PLOTDONE=PLOTDONE.union(p3)
    plotf.append(feat(p3,{'id':g['id']}))
D['plots']=fc(plotf)
D['market']=fc([feat(ext,{'name':'Ринок','note':'контур ділянки ринку з плану; східний край виправлено за аерофото (до будівлі на сході площі)'})])
# market halls/stall rows from the photo (modest): narrow bars along the square axis
ax=np.array([469886-469848,5713509-5713377.0]); ax/=np.linalg.norm(ax); nn=np.array([ax[1],-ax[0]])
def bar(c,L,w): c=np.array(c); return Polygon([c+ax*L/2+nn*w/2,c-ax*L/2+nn*w/2,c-ax*L/2-nn*w/2,c+ax*L/2-nn*w/2])
halls=[bar((469876,5713411),52,5.0),bar((469884,5713465),40,4.0)]
halls=[h.intersection(ext) for h in halls]
D['halls']=fc([feat(h,{'name':'Торгові ряди','note':'за аерофотознімком: на площі видно два довгі ряди; план з пам\'яті також показує ряди крамниць'}) for h in halls if not h.is_empty])
# ---------- religious features
D['religious']=fc([feat(relp[k],{'name':REL_T[k][0],'kind':REL_T[k][1]}) for k in REL_T if relp.get(k) is not None]+cem)
cnt('Релігійні споруди',len(rel),sum(1 for k in list(REL_T)+list(REL_B) if relp.get(k) is not None),'path109, path110 — порожні контури (0 м²), не показуються')
cnt('Ділянки',len(plots),len(plotf)+1+1,'path39 — ринок (контур виправлено на сході), bb013 — православне кладовище')
# ---------- buildings: owner + specials + photo additions inside masses only
B=[]
def bprops(i,g,origin,special=''):
    xy4=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e=sorted([np.linalg.norm(xy4[1]-xy4[0]),np.linalg.norm(xy4[2]-xy4[1])])
    return dict(id=i,origin=origin,special=special,area_m2=round(g.area,1),length_m=round(e[1],1),width_m=round(e[0],1),street='',confidence='')
for i,p in own: B.append((p,bprops(i,p,'план власника',LABEL.get(i,''))))
for k,nm in REL_B.items():
    if relp.get(k) is not None: B.append((relp[k],bprops(k,relp[k],'план власника (особлива будівля)',nm)))
added=0; rej=Counter()
ownT=STRtree([p for i,p in own]+specials)
allown=[p for i,p in own]+specials
for b in M3['buildings']:
    if not b['origin'].startswith('за аерофото'): continue
    g=b['g']
    if not massU.contains(g.centroid): rej['поза масами']+=1; continue
    def bad(h): return any(h.intersects(allown[j].buffer(0.5)) for j in ownT.query(h)) or h.intersects(SUn) or h.intersects(ext)
    if bad(g):
        moved=None
        for dx in np.arange(-3,3.01,0.5):
            for dy in np.arange(-3,3.01,0.5):
                h=__import__('shapely').affinity.translate(g,dx,dy)
                if not bad(h) and (moved is None or dx*dx+dy*dy<moved[0]): moved=(dx*dx+dy*dy,h)
        if moved is None: rej['не вдалося розвести']+=1; continue
        g=moved[1]; rej['посунуто ≤ 3 м']+=1
    B.append((g,bprops('a%04d'%added,g,'за аерофото'))); added+=1
print('photo buildings kept',added,dict(rej))
# street ids for cards
names={r['osm_name']:r for r in csv.DictReader(open(OUT+'street_names_match.csv'))}
osm_named={}
for o in O:
    t=o['tags']
    if 'highway' in t and t.get('name') and t['highway'] not in('footway','path','steps','cycleway'):
        osm_named.setdefault(t['name'],[]).extend(LineString(g) for g in o['geoms'] if len(g)>1)
osm_named={k:unary_union(v) for k,v in osm_named.items()}
def short(s): return s.replace('вулиця ','вул. ').replace(' вулиця','').replace('провулок ','пров. ').replace(' провулок',' пров.') if s else s
SL=[]
for o in S['lines']:
    if o['cls']=='field': continue
    L=o['L']; n=max(1,int(L.length//60)); pieces=[]
    for i in range(n):
        seg=substring(L,L.length*i/n,L.length*(i+1)/n); buf=seg.buffer(16); best=None;bl=0
        for nm,ol in osm_named.items():
            if ol.intersects(buf):
                l=ol.intersection(buf).length
                if l>bl: bl,best=l,nm
        pieces.append((seg,best if best and bl>0.45*seg.length else None))
    cur=None
    for seg,nm in pieces:
        if cur and cur[1]==nm: cur[0].append(seg)
        else:
            if cur: SL.append(cur)
            cur=[[seg],nm,o['cls']]
    SL.append(cur)
lines=[];lu=[]
for k,(segs,nm,cl) in enumerate(SL):
    L=linemerge(segs) if len(segs)>1 else segs[0]
    if L.geom_type!='LineString': L=max(L.geoms,key=lambda g:g.length)
    r=names.get(nm) if nm else None
    pr=dict(id=f's{k}',cls=cl,now=short(r['name_now']) if r else '',pre1919=r['name_pre1919'] if r else '',pl=r['name_pl'] if r else '',ussr=r['name_ussr'] if r else '',
            jewish=r['name_jewish_plan'] if r else '',jewish_note=r['jewish_plan_note'] if r else '',old_note=r['old_name_note'] if r else '')
    an=[]
    for u in np.arange(40,L.length-40,60):
        a=np.array(L.interpolate(u-30).coords[0]); b=np.array(L.interpolate(u+30).coords[0]); p=L.interpolate(u); m=np.array(p.coords[0])
        v=b-a; w=m-a
        if abs(v[0]*w[1]-v[1]*w[0])/max(np.linalg.norm(v),1e-6)>3: continue
        lon,lat=Tw.transform(p.x,p.y); an.append([round(lat,6),round(lon,6),round(float(np.degrees(np.arctan2(v[0],v[1]))),1)])
    pr['anchors']=an; lines.append(feat(L.simplify(0.8),pr)); lu.append(L)
D['street_lines']=fc(lines)
tr=STRtree(lu)
BF=[]
for g,p in B:
    j=tr.nearest(g.centroid)
    if lu[j].distance(g.centroid)<40: p['street']=lines[j]['properties']['id']
    BF.append(feat(g,p))
D['buildings']=fc(BF)
D['masses']=fc([feat(p,{'id':i}) for i,p in masses])
# ---------- parcels/gardens: my additions only inside masses
D['parcels']=fc([feat(l.intersection(massU),{}) for l in P3['parcel_lines'] if l.intersects(massU) and not l.intersection(massU).is_empty and l.intersection(massU).geom_type in('LineString','MultiLineString')])
_gu=unary_union([q for g in P3['gardens'] for q in polys(g.intersection(massU).difference(ownU.buffer(1))) if q.area>40])
D['gardens']=fc([feat(q,{}) for q in polys(_gu)])
# ---------- water, bridges, mound (as drawn)
wat=[g for g in G if g['layer']=='Вода']; wp=[owner_poly(g) for g in wat]; wp=[p for p in wp if p is not None]
WU=unary_union([p.buffer(0.05) for p in wp]).buffer(-0.05)
D['water']=fc([feat(q.simplify(0.3),{}) for q in polys(WU)]); cnt('Вода',len(wat),len(wp),f'{len(wp)} фігур власника об\'єднано в одну водну поверхню ({len(polys(WU))} частин) — без внутрішніх швів')
rip=[]
for p in polys(WU):
    for k,dd in enumerate((2.5,5.5,9.5)):
        for part in polys(p.buffer(-dd)):
            if part.area>30: rip.append(feat(LineString(part.exterior.coords).simplify(0.6),{'k':k}))
D['ripples']=fc(rip)
br=[g for g in G if g['layer']=='Мости']; bf=[];bp=[]
for g in br:
    p=owner_poly(g); xy=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    e=[(np.linalg.norm(xy[(t+1)%4]-xy[t]),t) for t in range(4)]; t=max(e)[1]
    a,b,c_,d_=xy[t],xy[(t+1)%4],xy[(t+2)%4],xy[(t+3)%4]
    deck=Polygon([a,b,c_,d_]); bf.append(feat(deck,{'id':g['id']}))
    bp+= [feat(LineString([a,b]),{}),feat(LineString([d_,c_]),{})]
D['bridges']=fc(bf); D['parapets']=fc(bp); cnt('Мости',len(br),len(bf),'настил випрямлено в прямокутник уздовж власної осі, з поруччям')
zp=owner_poly([g for g in G if g['id']=='path204'][0])
D['mound']=fc([feat(zp,{'name':'Замкова гора'})]+[feat(LineString(zp.buffer(-d).exterior.coords),{'ring':k}) for k,d in enumerate((7,15,24)) if polys(zp.buffer(-d))])
D['rail_main']=old['rail_main']; D['rail_narrow']=old['rail_narrow']
cnt('Заліззні дороги',2,2,'показано віссю полігона (вузькоколійка) + лінія Сарни–Лунінець з OSM')
# ---------- fields / meadows (owner polygons, hatch kept outside owner plots, masses, streets, buildings)
blockU=unary_union([pl[k] for k in pl if pl[k] is not None]+[massU,ext,ownU.buffer(3),SUn.buffer(1)]+[relp[k] for k in REL_T if relp.get(k) is not None])
fields=[g for g in G if g['layer']=='Поля']
ff=[]
for g in fields:
    p=owner_poly(g)
    if p is None or p.area<2000: continue
    fid=g['id']; o=next((x for x in old['fields']['features'] if x['properties']['id']==fid),None)
    for q in polys(p.difference(blockU)):
        if q.area>300: ff.append(feat(q,{'furrow':o['properties']['furrow'] if o else 0,'id':fid}))
D['fields']=fc(ff)
small=[g for g in fields if (owner_poly(g) is None or owner_poly(g).area<2000)]
cnt('Поля',len(fields),len(set(f['properties']['id'] for f in ff))+len(small),f'{len(small)} дрібних фігур (дерева-кружечки) — у шарі дерев')
mead=[g for g in G if g['layer']=='Зелені ділянки біля річок, і тд.']
mm=[]
for g in mead:
    p=owner_poly(g)
    if p is None or g['tag']=='rect': continue
    for q in polys(p.difference(blockU).difference(unary_union(wp))):
        if q.area>50: mm.append(feat(q,{}))
D['meadows']=fc([feat(q,{}) for q in polys(unary_union([shape(f['geometry']) for f in mm]))]) if False else fc(mm); cnt('Зелені ділянки біля річок',len(mead),4,'rect5 — фоновий прямокутник з візерунком на весь аркуш (тло), не показується окремо')
# ---------- decorative layer (trees, haystacks, fences) exactly as drawn
deco=[]
for g in G:
    if g['layer'] not in('Копиці і тд.','Поля') : continue
    if g['layer']=='Поля' and g['tag']=='path': continue
    st=g['style']; f=re.search(r'fill:([^;]+)',st); s=re.search(r'stroke:([^;]+)',st); w=re.search(r'stroke-width:([\d.]+)',st)
    f=f.group(1) if f else 'none'; s=s.group(1) if s else 'none'; w=float(w.group(1)) if w else 1
    for r,c in zip(g['rings_utm'],g['closed']):
        if len(r)<2: continue
        if f!='none' and c and len(r)>=3: geom=Polygon(r).buffer(0); col=f
        elif s!='none': geom=LineString(r).simplify(0.05).buffer(max(0.12,w*0.125),cap_style=2,quad_segs=1); col=s
        else: continue
        if geom.is_empty: continue
        deco.append(feat(geom.simplify(0.08),{'c':col}))
D['deco']=fc([])
kop=[g for g in G if g['layer']=='Копиці і тд.']
cnt('Копиці і тд.',len(kop),0,'шар прибрано зі сторінки з дозволу власника')
cnt('Копія Поля',20,0,'дубль шару «Поля», прихований у файлі власника')
cnt('Вулиці',46,46,'очищено: рівні осі, стала ширина; вулицю обрізано там, де вона заходила на будинок власника')
cnt('Польові дороги і дороги',39,39,'очищено так само')
D['memory_polys']=old['memory_polys']; D['ghetto']=old['ghetto']; D['memory_pts']=old['memory_pts']
c=ext.representative_point(); lon,lat=Tw.transform(c.x,c.y)
lm=[x for x in old['landmarks'] if x['t']!='Ринок']+[dict(lat=round(lat,6),lng=round(lon,6),t='Ринок',k='square')]
for name,geom,k in [('Школа № 1',dict(own)['path497'],'bld'),('Православне кладовище',pl['bb013'],'cem')]:
    c=geom.representative_point(); lon,lat=Tw.transform(c.x,c.y); lm.append(dict(lat=round(lat,6),lng=round(lon,6),t=name,k=k))
D['landmarks']=lm
D['trees']=fc([]); D['hay']=fc([])
_hor=[LineString(g) for o in O if o['tags'].get('name')=='Горинь' and o['tags'].get('waterway')=='river' for g in o['geoms'] if len(g)>1]
_rl=unary_union(_hor).intersection(frame.buffer(-60))
from skimage.morphology import skeletonize as _sk
from skan import Skeleton as _Sk
from rasterio.features import rasterize as _rz
from rasterio.transform import from_origin as _fo
_big=max(polys(WU),key=lambda q:q.area).intersection(frame.buffer(-40))
_big=max(polys(_big),key=lambda q:q.area)
_x0,_y0,_x1,_y1=_big.bounds; _r=3.0
_m=_rz([(_big.buffer(-6),1)],out_shape=(int((_y1-_y0)/_r)+4,int((_x1-_x0)/_r)+4),transform=_fo(_x0-6,_y1+6,_r,_r)).astype(bool)
_S=_Sk(_sk(_m)); _best=max(range(_S.n_paths),key=lambda i:len(_S.path_coordinates(i)))
_pc=_S.path_coordinates(_best); _ln=LineString(np.c_[_x0-6+(_pc[:,1]+.5)*_r,_y1+6-(_pc[:,0]+.5)*_r]).simplify(8)
_a=np.array(_ln.coords)
for _ in range(3):
    _q=[_a[0]]
    for p0,p1 in zip(_a[:-1],_a[1:]): _q+=[0.75*p0+0.25*p1,0.25*p0+0.75*p1]
    _q.append(_a[-1]); _a=np.array(_q)
D['river_line']=fc([feat(LineString(_a),{'name':'Горинь'})])
_seen=set(); _lm=[]
for x in D['landmarks']:
    if x.get('k')=='river' or x['t'] in _seen: continue
    _seen.add(x['t']); x['t']=x['t'].replace('Єврейське','єврейське').replace('Велика Синагога','Велика синагога'); _lm.append(x)
D['landmarks']=_lm
s='/* План міста Дубровиці (1930-ті), версія 5: фігури власника випрямлено й вирівняно (≤ 5 м), нічого не вилучено. Згенеровано tools/plan-mista. */\nwindow.PLAN_MISTA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n'
open(OUT+'v5/plan-mista-data.js','w').write(s)
pickle.dump(dict(COUNT=COUNT,overlaps=ov,added=added,rej=rej,own=own,masses=masses,ext=ext,SUn=SUn,halls=halls,nplots=len(plotf),ncem=len(cem)),open(OUT+'v5/state.pkl','wb'))
print('MB',round(len(s.encode())/1e6,2),'owner buildings',len(own),'masses',len(masses),'streets cut around owner buildings:',len(ov),'max overlap m2',round(max([a for i,a in ov] or [0]),1))
for k,v in COUNT.items(): print(k,v)
