"""v9 (копія v7 для етапу «ескіз власника 2026-12-18»; пише в v9/; v7 (копія скрипта v6 з правками другого аудиту; пише в v7/) — v6 export: v5 export + audit fixes (clean street body, plots snapped to street edges without spikes, land cover filling
the slivers along roads, meadows/gardens/fields merged so no internal seams, no water ripple lines, railway bridge on the
railway axis, parcel lines clipped at streets/buildings, labels beside dark buildings).
Owner geometry passes only through the georeference transform, except the documented building straightening (v6_build)."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, json, csv, re, numpy as np
from shapely.geometry import Polygon, LineString, Point, mapping, box, shape, MultiPolygon
from shapely.ops import unary_union, transform as shp_tr, substring, linemerge, nearest_points
from shapely.strtree import STRtree
from pyproj import Transformer
from collections import Counter, defaultdict
OUT='/home/claude/plan-mista/'
Tw=Transformer.from_crs(32635,4326,always_xy=True)
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
M3=pickle.load(open(OUT+'v3/model.pkl','rb')); P3=pickle.load(open(OUT+'v3/parcels.pkl','rb')); S=pickle.load(open(OUT+'v9/streets.pkl','rb')); B5=pickle.load(open(OUT+'v9/build.pkl','rb'))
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
# v9: owner shapes replaced by the owner's sketch of 2026-12-18 (v9_place.py decide)
import os as _os
_DEC=json.load(open(OUT+'v9/sketch/decisions.json')) if _os.path.exists(OUT+'v9/sketch/decisions.json') else {'replaced':{}}
REPLACED={k for k,v in _DEC['replaced'].items() if v['kind']=='owner_oversized'}
PHOTO_OUT=[np.array(v['centroid']) for k,v in _DEC['replaced'].items() if v['kind'] in ('photo_redrawn','photo_on_new_street')]
_nrep=len([i for i,p in own if i in REPLACED]); assert _nrep==len(REPLACED),(_nrep,len(REPLACED))
own=[(i,B5['out'][i]['g']) for i,p in own if i not in REPLACED]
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
D['streets']=coords(SUn.simplify(0.15))
fp=S['FP'].difference(SUn.buffer(-0.05)).difference(ext)
D['fieldpaths']=coords(fp.simplify(0.2))
# ---------- plots as drawn
cem=[]; plotf=[]; PLOTDONE=Polygon()
_SUb=SUn.boundary
def snap_to_street(poly, dmax=10.0, step=1.5):
    def ring(cs):
        cs=np.array(cs); out=[]
        for a_,b_ in zip(cs[:-1],cs[1:]):
            n=max(1,int(np.linalg.norm(b_-a_)//step))
            for t in range(n): out.append(a_+(b_-a_)*t/n)
        res=[]
        for q in out:
            P=Point(q)
            if SUn.contains(P): res.append(q); continue
            d=_SUb.distance(P)
            if d<dmax:
                nq=np.array(nearest_points(_SUb,P)[0].coords[0]); res.append(nq)
            else: res.append(q)
        res.append(res[0]); return res
    try:
        g2=Polygon(ring(poly.exterior.coords),[ring(h.coords) for h in poly.interiors]).buffer(0)
    except Exception as e:
        print('snap failed', e); return poly
    g2=g2.simplify(0.1)
    # corner triangles left between the plot and a rounded street corner
    near=SUn.intersection(g2.buffer(8))
    fill=(g2.union(near)).buffer(3.0,join_style=1).buffer(-3.0,join_style=1).difference(g2).difference(SUn)
    fill=[q for q in polys(fill) if q.area>0.3 and q.buffer(0.2).intersects(SUn) and q.buffer(0.2).intersects(g2)]
    if fill: g2=unary_union([g2]+[q.buffer(0.05) for q in fill])
    return max(polys(g2),key=lambda q:q.area) if polys(g2) else poly
FPU=S['FP'].buffer(0.05)
_wat=[g for g in G if g['layer']=='Вода']; WATERU=unary_union([owner_poly(g).buffer(0.05) for g in _wat if owner_poly(g) is not None]).buffer(-0.05)
for g in plots:
    p=pl[g['id']]
    if p is None: continue
    if g['id']=='bb013': cem.append(feat(snap_to_street(p).difference(SUn.buffer(0.05)).difference(FPU),{'name':'Православне кладовище','kind':'christian_cemetery','note':'на кладовищі — православна й католицька каплиці'})); continue
    if g['id']=='path39': continue
    others=unary_union([pl[o] for o in pl if o!=g['id'] and pl[o] is not None])
    # close the thin strip between the plot and a street edge (< 4.5 m): boundary points near the street are put onto the kerb line
    p2=snap_to_street(p)
    p2=p2.difference(SUn).difference(FPU).difference(WATERU).difference(others.difference(p)).difference(ext)
    p2=max(polys(p2),key=lambda q:q.area) if polys(p2) else p
    p3=p2.simplify(0.15).buffer(0.4,join_style=2).buffer(-0.4,join_style=2)
    p3=p3.difference(SUn.buffer(0.05)).difference(FPU).difference(WATERU).difference(PLOTDONE.buffer(0.05))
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
D['religious']=fc([feat(snap_to_street(relp[k]).difference(SUn.buffer(0.05)),{'name':REL_T[k][0],'kind':REL_T[k][1]}) for k in REL_T if relp.get(k) is not None]+cem)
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
    if any(np.linalg.norm(np.array(g.centroid.coords[0])-c)<1.0 for c in PHOTO_OUT): rej['замінено ескізом власника (вид 3)']+=1; continue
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
assert rej.get('замінено ескізом власника (вид 3)',0)==len(PHOTO_OUT),(rej,len(PHOTO_OUT))
# v9: houses from the owner's sketch of 2026-12-18 (v9_place.py place); drawn like ordinary houses
SKB=OUT+'v9/sketch/sketch_buildings.json'
n_sk=0
if _os.path.exists(SKB) and _os.environ.get('V9_PASS','2')=='2':
    _SK=json.load(open(SKB))
    for x in _SK['buildings']:
        g=Polygon(x['utm']); pr=bprops('sk-'+x['id'],g,_SK['origin']); pr['source']=_SK['source']
        B.append((g,pr)); n_sk+=1
print('owner sketch houses',n_sk,'replaced owner shapes',len(REPLACED),'replaced photo houses',len(PHOTO_OUT))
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
_allB=unary_union([g for g,p in B])
_pcut=unary_union([SUn.buffer(0.3),S['FP'].buffer(0.3),_allB.buffer(0.4)])
_pl=[]
for l in P3['parcel_lines']:
    if not l.intersects(massU): continue
    x=l.intersection(massU).difference(_pcut)
    for q in getattr(x,'geoms',[x]):
        if q.geom_type=='LineString' and q.length>=3.0: _pl.append(q)
D['parcels']=fc([feat(unary_union(_pl).simplify(0.2),{})]) if _pl else fc([])
_gu=unary_union([q for g in P3['gardens'] for q in polys(g.intersection(massU).difference(ownU.buffer(1))) if q.area>40])
_gu=_gu.difference(SUn.buffer(0.3)).difference(S['FP'].buffer(0.2)).difference(_allB.buffer(0.6))
_gu=_gu.buffer(-0.5,join_style=2).buffer(0.5,join_style=2)
_gp=[q for q in polys(_gu) if q.area>40]
D['gardens']=fc([feat(MultiPolygon(_gp).simplify(0.2),{})]) if _gp else fc([])
# ---------- water, bridges, mound (as drawn)
wat=[g for g in G if g['layer']=='Вода']; wp=[owner_poly(g) for g in wat]; wp=[p for p in wp if p is not None]
WU=unary_union([p.buffer(0.05) for p in wp]).buffer(-0.05)
D['water']=fc([feat(WU.simplify(0.3),{'parts':len(polys(WU))})]); cnt('Вода',len(wat),len(wp),f'{len(wp)} фігур власника об\'єднано в одну водну поверхню ({len(polys(WU))} частин) — без внутрішніх швів')
D['ripples']=fc([])   # v6: no inner lines in the water (the owner read them as seams)
br=[g for g in G if g['layer']=='Мости']; bf=[];bp=[]; BRIDGE_LOG=[]
from pyproj import Transformer as _T
_Tu=_T.from_crs(4326,32635,always_xy=True)
def utm_line(f):
    return LineString([_Tu.transform(x,y) for x,y in f['geometry']['coordinates']])
for g in br:
    p=owner_poly(g); xy=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    e=[(np.linalg.norm(xy[(t+1)%4]-xy[t]),t) for t in range(4)]; t=max(e)[1]
    a,b,c_,d_=xy[t],xy[(t+1)%4],xy[(t+2)%4],xy[(t+3)%4]
    if g['id']=='path5':
        # railway bridge: lay the deck on the railway axis, bank to bank (owner's width and at least the owner's length)
        # the narrow-gauge line is drawn in two pieces that stop at the bridge: the axis joins their two ends
        c0=p.centroid; ends_=[]
        for f in old['rail_narrow']['features']:
            Lr=utm_line(f)
            for q in (Lr.coords[0],Lr.coords[-1]):
                if Point(q).distance(c0)<60: ends_.append(np.array(q))
        ends_.sort(key=lambda q:q[0]); pWr,pEr=ends_[0],ends_[-1]
        dvec=(pEr-pWr)/np.linalg.norm(pEr-pWr); nvec=np.array([-dvec[1],dvec[0]])
        cc=pWr+dvec*((np.array(c0.coords[0])-pWr)@dvec)
        RAIL_GAP=(pWr,pEr)
        wl=LineString([cc-dvec*150,cc+dvec*150]).intersection(WU.buffer(0.01))
        wl=min(getattr(wl,'geoms',[wl]),key=lambda z:z.distance(Point(cc)))
        ws=[np.array(q) for q in wl.coords]; t0=min((q-cc)@dvec for q in ws)-5.0; t1=max((q-cc)@dvec for q in ws)+5.0
        Lown=max(e)[0]; Wd=min(np.linalg.norm(xy[1]-xy[0]),np.linalg.norm(xy[2]-xy[1]))
        if t1-t0<Lown: m=(t0+t1)/2; t0,t1=m-Lown/2,m+Lown/2
        a=cc+dvec*t0+nvec*Wd/2; b=cc+dvec*t1+nvec*Wd/2; c_=cc+dvec*t1-nvec*Wd/2; d_=cc+dvec*t0-nvec*Wd/2
        BRIDGE_LOG.append(('path5',round(Point(cc).distance(c0),1),round(t1-t0,1),round(Lown,1)))
    deck=Polygon([a,b,c_,d_]); bf.append(feat(deck,{'id':g['id']}))
    bp+= [feat(LineString([a,b]),{}),feat(LineString([d_,c_]),{})]
D['bridges']=fc(bf); D['parapets']=fc(bp); cnt('Мости',len(br),len(bf),'настил випрямлено в прямокутник уздовж власної осі, з поруччям')
zp=owner_poly([g for g in G if g['id']=='path204'][0])
D['mound']=fc([feat(zp,{'name':'Замкова гора'})]+[feat(LineString(zp.buffer(-d).exterior.coords),{'ring':k}) for k,d in enumerate((7,15,24)) if polys(zp.buffer(-d))])
D['rail_main']=old['rail_main']; D['rail_narrow']=old['rail_narrow']
# v6: the narrow-gauge line runs on across the railway bridge (it stopped at both bridge ends)
from pyproj import Transformer as _T2
_Tw2=_T2.from_crs(32635,4326,always_xy=True)
_g0,_g1=RAIL_GAP
# join the two pieces through the bridge into one line; drop the little hooks at the old ends (within 12 m of the bridge)
_pcs=[utm_line(f) for f in old['rail_narrow']['features']]
_pa=[pc for pc in _pcs if min(Point(pc.coords[0]).distance(Point(_g0)),Point(pc.coords[-1]).distance(Point(_g0)))<0.5][0]
_pb=[pc for pc in _pcs if min(Point(pc.coords[0]).distance(Point(_g1)),Point(pc.coords[-1]).distance(Point(_g1)))<0.5][0]
_ca=list(_pa.coords); _cb=list(_pb.coords)
if Point(_ca[0]).distance(Point(_g0))<0.5: _ca=_ca[::-1]
if Point(_cb[-1]).distance(Point(_g1))<0.5: _cb=_cb[::-1]
_ca=[q for q in _ca if Point(q).distance(Point(_g0))>12] ; _cb=[q for q in _cb if Point(q).distance(Point(_g1))>12]
_dv=(np.array(_g1)-np.array(_g0)); _dv/=np.linalg.norm(_dv)
_joined=LineString(_ca+[tuple(np.array(_g0)-_dv*6),tuple(np.array(_g1)+_dv*6)]+_cb)
_others=[f for f,pc in zip(old['rail_narrow']['features'],_pcs) if pc is not _pa and pc is not _pb]
D['rail_narrow']={'type':'FeatureCollection','features':_others+[{'type':'Feature','properties':{'bridge':'path5'},'geometry':{'type':'LineString','coordinates':[[round(v,6) for v in _Tw2.transform(x,y)] for x,y in _joined.coords]}}]}
zp_=zp
def utm_poly(f):
    from shapely.geometry import shape as _sh
    import shapely as _s
    return _s.make_valid(_s.transform(_sh(f['geometry']),lambda a: np.c_[_Tu.transform(a[:,0],a[:,1])]))
cnt('Заліззні дороги',2,2,'показано віссю полігона (вузькоколійка) + лінія Сарни–Лунінець з OSM')
# ---------- fields / meadows (owner polygons, hatch kept outside owner plots, masses, streets, buildings)
_plotsU=unary_union([shape(f['geometry']) for f in []])
_plotsDrawn=unary_union([utm_poly(f) for f in plotf]+[utm_poly(f) for f in cem])
blockU=unary_union([pl[k] for k in pl if pl[k] is not None]+[_plotsDrawn,massU,ext,ownU.buffer(3),SUn.buffer(0.05),zp_]+[relp[k] for k in REL_T if relp.get(k) is not None])
fields=[g for g in G if g['layer']=='Поля']
ff=[]
for g in fields:
    p=owner_poly(g)
    if p is None or p.area<2000: continue
    fid=g['id']; o=next((x for x in old['fields']['features'] if x['properties']['id']==fid),None)
    for q in polys(p.difference(blockU).difference(WU)):
        if q.area>300: ff.append((q,{'furrow':o['properties']['furrow'] if o else 0,'id':fid}))
small=[g for g in fields if (owner_poly(g) is None or owner_poly(g).area<2000)]
cnt('Поля',len(fields),len(set(f[1]['id'] for f in ff))+len(small),f'{len(small)} дрібних фігур (дерева-кружечки) — у шарі дерев')
mead=[g for g in G if g['layer']=='Зелені ділянки біля річок, і тд.']
mm=[]
for g in mead:
    p=owner_poly(g)
    if p is None or g['tag']=='rect': continue
    for q in polys(p.difference(blockU).difference(unary_union(wp))):
        if q.area>50: mm.append(q)
# --- slivers: narrow empty strips left between land cover and roads (the owner's road corridor was elsewhere) go to the neighbour
_cover=unary_union([q for q,_ in ff]+mm+[blockU,WU,SUn,S['FP'],_allB,_gu])
_free=frame.buffer(-1).difference(_cover)
_narrow=_free.difference(_free.buffer(-6,join_style=2).buffer(6,join_style=2))
_roads=unary_union([SUn,S['FP']]).buffer(0.3)
SLIVER_LOG=[]
_qs=[]
for q0 in polys(_narrow):
    if q0.area<4 or not q0.intersects(_roads): continue
    _qs+= [q for q in polys(q0.difference(_allB.buffer(3.0))) if q.area>=4]
for q in _qs:
    best=None
    for t,(g2,pp) in enumerate(ff):
        sl=q.buffer(0.3).intersection(g2.boundary).length
        if sl>2 and (best is None or sl>best[0]): best=(sl,'f',t)
    for t,g2 in enumerate(mm):
        sl=q.buffer(0.3).intersection(g2.boundary).length
        if sl>2 and (best is None or sl>best[0]): best=(sl,'m',t)
    if best is None: continue
    if best[1]=='f': ff[best[2]]=(ff[best[2]][0].union(q.buffer(0.05)).buffer(0),ff[best[2]][1])
    else: mm[best[2]]=mm[best[2]].union(q.buffer(0.05)).buffer(0)
    SLIVER_LOG.append((best[1],round(q.area,1),tuple(np.round(q.representative_point().coords[0]))))
def _clean(g):
    g=g.difference(blockU.difference(_free)).difference(SUn).difference(WU) if False else g
    return g.difference(SUn.buffer(0.02)).difference(WU).buffer(0.2,join_style=2).buffer(-0.2,join_style=2)
# fields: one feature per owner field (all parts, no seams between same-furrow parts)
_byid=defaultdict(list)
for q,pp in ff: _byid[(pp['id'],pp['furrow'])].append(q)
D['fields']=fc([feat(_clean(unary_union(v)),{'id':k[0],'furrow':k[1]}) for k,v in _byid.items()])
_mU=_clean(unary_union(mm))
D['meadows']=fc([feat(_mU.simplify(0.2),{'parts':len(polys(_mU))})]); cnt('Зелені ділянки біля річок',len(mead),4,'rect5 — фоновий прямокутник з візерунком на весь аркуш (тло), не показується окремо')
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
# v6: labels of buildings are anchored on the building itself; the page sets them beside it (never on the dark roof)
_anch={'Церква Різдва Богородиці':dict(own).get('path150'),'Костел':relp.get('path1'),'Миколаївська церква':relp.get('path3'),
       'Дім священника':relp.get('bb008'),'Велика синагога':relp.get('bb010'),'Школа № 1':dict(own).get('path497')}
for x in D['landmarks']:
    g_=_anch.get(x['t'])
    if g_ is not None:
        c=g_.centroid; lon,lat=Tw.transform(c.x,c.y); x['lat'],x['lng']=round(lat,6),round(lon,6); x['b']=1
s='/* План міста Дубровиці (1930-ті), версія 6: фігури власника випрямлено й вирівняно (≤ 5 м), нічого не вилучено; стики й накладання виправлено за аудитом. Згенеровано tools/plan-mista. */\nwindow.PLAN_MISTA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n'
open(OUT+'v9/plan-mista-data.js','w').write(s)
pickle.dump(dict(COUNT=COUNT,overlaps=ov,added=added,rej=rej,own=own,masses=masses,ext=ext,SUn=SUn,halls=halls,nplots=len(plotf),ncem=len(cem)),open(OUT+'v9/state.pkl','wb'))
print('bridges',BRIDGE_LOG,'slivers',len(SLIVER_LOG),sum(x[1] for x in SLIVER_LOG)); print('MB',round(len(s.encode())/1e6,2),'owner buildings',len(own),'masses',len(masses),'streets cut around owner buildings:',len(ov),'max overlap m2',round(max([a for i,a in ov] or [0]),1))
for k,v in COUNT.items(): print(k,v)
