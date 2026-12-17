import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, json, csv, numpy as np
from shapely.geometry import Polygon, LineString, Point, mapping, box, shape
from shapely.ops import unary_union, transform as shp_tr
from shapely import affinity
from pyproj import Transformer
OUT='/home/claude/plan-mista/'
Tw=Transformer.from_crs(32635,4326,always_xy=True)
M=pickle.load(open(OUT+'v3/model.pkl','rb')); P=pickle.load(open(OUT+'v3/parcels.pkl','rb')); S=pickle.load(open(OUT+'v3/streets.pkl','rb'))
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb')); Mm=pickle.load(open(OUT+'work/memory.pkl','rb')); O=pickle.load(open(OUT+'work/osm_utm.pkl','rb'))
old=json.loads(open(OUT+'work/plan-mista-data.js').read().split('=',1)[1].rstrip().rstrip(';'))
def wgs(g): return shp_tr(lambda x,y,z=None:Tw.transform(x,y),g)
def coords(g,nd=6):
    m=mapping(wgs(g))
    def r(o): return round(o,nd) if isinstance(o,float) else [r(x) for x in o]
    return {'type':m['type'],'coordinates':r(m['coordinates'])}
def feat(g,p): return {'type':'Feature','properties':p,'geometry':coords(g)}
def fc(L): return {'type':'FeatureCollection','features':L}
def polys(g): return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and not p.is_empty]
SU=M['SU']; SUn=M['SUn']; water=M['water']; frame=P['frame']
D={}
D['frame']=coords(frame); D['frame_inner']=coords(frame.buffer(-22,join_style=2))
world=box(frame.bounds[0]-6000,frame.bounds[1]-6000,frame.bounds[2]+6000,frame.bounds[3]+6000)
D['outside']=coords(world.difference(frame))
fx=np.array(wgs(frame).bounds); D['bounds']=[[round(fx[1],5),round(fx[0],5)],[round(fx[3],5),round(fx[2],5)]]
D['fields']=fc([feat(p.simplify(1.0),{'furrow':ff['properties']['furrow'] if ff else 0}) for fid,f in P['fields'] for p in polys(f) for ff in [next((x for x in old['fields']['features'] if x['properties']['id']==fid),None)] if p.area>500])
D['meadows']=fc([feat(p.simplify(1.0),{}) for m in P['meadows'] for p in polys(m) if p.area>500])
D['gardens']=fc([feat(g,{}) for g in P['gardens']])
D['parcels']=fc([feat(l,{}) for l in P['parcel_lines']])
D['water']=fc([feat(p.simplify(0.4),{}) for p in polys(water)])
rip=[]
for p in polys(water):
    for k,dd in enumerate((2.5,5.5,9.5)):
        q=p.buffer(-dd)
        for part in polys(q):
            if part.area>30: rip.append(feat(LineString(part.exterior.coords).simplify(0.6),{'k':k}))
D['ripples']=fc(rip)
D['streets']=coords(SUn.simplify(0.25))
fp=unary_union([o['L'].buffer(S['W']['field']/2,cap_style=1) for o in S['lines'] if o['cls']=='field']).difference(SUn)
D['fieldpaths']=coords(fp.simplify(0.3))
# religious grounds clipped by streets
rel=[]
for g in G:
    if g['layer']!='Релігійні споруди' or not g['label'] or g['label']==g['id']: continue
    p=unary_union([Polygon(r).buffer(0) for r in g['rings_utm'] if len(r)>2])
    lab=g['label'].replace('Cтаре','Старе')
    kind='jewish_cemetery' if 'Єврейське' in lab else ('church_ground' if 'Територія' in lab else None)
    if not kind or p.area<50: continue
    p=p.difference(SUn.buffer(0.5))
    for q in polys(p): rel.append(feat(q.simplify(0.3),{'name':lab,'kind':kind}))
D['religious']=fc(rel)
zh=[g for g in G if g['id']=='path204'][0]; zp=Polygon(zh['rings_utm'][0]).buffer(0).simplify(0.4)
D['mound']=fc([feat(zp,{'name':'Замкова гора'})]+[feat(LineString(zp.buffer(-d).exterior.coords).simplify(0.4),{'ring':k}) for k,d in enumerate((7,15,24)) if not zp.buffer(-d).is_empty and zp.buffer(-d).geom_type=='Polygon'])
D['bridges']=old['bridges']; D['rail_main']=old['rail_main']; D['rail_narrow']=old['rail_narrow']
D['trees']={'type':'FeatureCollection','features':[f for f in old['trees']['features'] if not unary_union(P['town']).contains(Point(*__import__('pyproj').Transformer.from_crs(4326,32635,always_xy=True).transform(*f['geometry']['coordinates'])))]}
D['hay']=old['hay']
# street lines with names + label candidates
names={r['osm_name']:r for r in csv.DictReader(open(OUT+'street_names_match.csv'))}
osm_named={}
for o in O:
    t=o['tags']
    if 'highway' in t and t.get('name') and t['highway'] not in('footway','path','steps','cycleway'):
        osm_named.setdefault(t['name'],[]).extend(LineString(g) for g in o['geoms'] if len(g)>1)
osm_named={k:unary_union(v) for k,v in osm_named.items()}
def short(s): return s.replace('вулиця ','вул. ').replace(' вулиця','').replace('провулок ','пров. ').replace(' провулок',' пров.') if s else s
SL=[];k=0
for o in S['lines']:
    if o['cls']=='field': continue
    L=o['L']
    # split long merged lines at junction-free pieces? keep; assign name by best OSM coverage per 60 m piece
    n=max(1,int(L.length//60)); pieces=[]
    from shapely.ops import substring
    for i in range(n):
        seg=substring(L,L.length*i/n,L.length*(i+1)/n); buf=seg.buffer(16); best=None;bl=0
        for nm,ol in osm_named.items():
            if not ol.intersects(buf): continue
            l=ol.intersection(buf).length
            if l>bl: bl,best=l,nm
        pieces.append((seg,best if best and bl>0.45*seg.length else None))
    # merge consecutive pieces with same name
    cur=None
    for seg,nm in pieces:
        if cur and cur[1]==nm: cur[0].append(seg)
        else:
            if cur: SL.append(cur)
            cur=[[seg],nm]
    SL.append(cur)
D['street_lines']=[]  # list; wrapped below
for segs,nm in SL:
    from shapely.ops import linemerge
    L=linemerge(segs) if len(segs)>1 else segs[0]
    if L.geom_type!='LineString': L=max(L.geoms,key=lambda g:g.length)
    r=names.get(nm) if nm else None
    pr=dict(id=f's{k}',now=short(r['name_now']) if r else '',pre1919=r['name_pre1919'] if r else '',pl=r['name_pl'] if r else '',ussr=r['name_ussr'] if r else '',
            jewish=r['name_jewish_plan'] if r else '',jewish_note=r['jewish_plan_note'] if r else '',old_note=r['old_name_note'] if r else '')
    cands=[]
    for u in np.arange(40,L.length-40,60):
        a=np.array(L.interpolate(u-30).coords[0]); b=np.array(L.interpolate(u+30).coords[0]); p=L.interpolate(u)
        # straightness check: skip candidates on bends
        mid=np.array(p.coords[0]); v_=b-a; w_=mid-a; dev=abs(v_[0]*w_[1]-v_[1]*w_[0])/max(np.linalg.norm(b-a),1e-6)
        if dev>3: continue
        brg=float(np.degrees(np.arctan2(b[0]-a[0],b[1]-a[1]))); lon,lat=Tw.transform(p.x,p.y); cands.append([round(lat,6),round(lon,6),round(brg,1)])
    pr['anchors']=cands; k+=1
    D['street_lines'].append(feat(L.simplify(0.8),pr))
# buildings
B=[]; Bstreet=[]
from shapely.strtree import STRtree
lines_utm=[shape(f['geometry']) for f in D['street_lines']]
Tu=Transformer.from_crs(4326,32635,always_xy=True)
lines_utm=[shp_tr(lambda x,y,z=None:Tu.transform(x,y),l) for l in lines_utm]
tr=STRtree(lines_utm)
for i,b in enumerate(M['buildings']):
    g=b['g']; xy=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
    e=sorted([np.linalg.norm(xy[1]-xy[0]),np.linalg.norm(xy[2]-xy[1])])
    j=tr.nearest(g.centroid); st=D['street_lines'][j]['properties']['id'] if lines_utm[j].distance(g.centroid)<40 else ''
    B.append(feat(g,dict(id=f'b{i+1:04d}',origin=b['origin'],special=b.get('special') or '',area_m2=round(g.area,1),length_m=round(e[1],1),width_m=round(e[0],1),street=st,confidence='')))
D['buildings']=fc(B)
D['street_lines']=fc(D['street_lines'])
mk=[p for p in Mm['polys'] if p['kind']=='ринок'][0]['_g']
sq=mk.intersection(SUn).buffer(-0.3)
D['square']=coords(sq.simplify(0.3))
_r=sq.minimum_rotated_rectangle; _xy=np.array(_r.exterior.coords)[:4]
_e1=_xy[1]-_xy[0]; _e2=_xy[2]-_xy[1]
_ax,_wd=(_e1,_e2) if np.linalg.norm(_e1)>=np.linalg.norm(_e2) else (_e2,_e1)
_Ln=np.linalg.norm(_ax); _Wn=np.linalg.norm(_wd); _t=_ax/_Ln; _n=_wd/_Wn; _c=np.array(_r.centroid.coords[0])
_st=[]
_nk=int(0.72*_Ln//9.5)
for fr in (-0.2,0.2):
    for k in range(_nk):
        cc=_c+_n*fr*_Wn+_t*((k-(_nk-1)/2)*9.5)
        R_=Polygon([cc+_t*4.5+_n*2,cc-_t*4.5+_n*2,cc-_t*4.5-_n*2,cc+_t*4.5-_n*2])
        if sq.buffer(-1).contains(R_): _st.append(R_)
D['stalls']=fc([feat(p,{}) for p in _st])
c=sq.representative_point(); lon,lat=Tw.transform(c.x,c.y)
D['memory_polys']=old['memory_polys']; D['ghetto']=old['ghetto']; D['memory_pts']=old['memory_pts']; D['landmarks']=old['landmarks']+[dict(lat=round(lat,6),lng=round(lon,6),t='Ринок',k='square')]
s='/* План міста Дубровиці (1930-ті / аерофото 1940-х), версія 3. Згенеровано tools/plan-mista; не редагувати вручну. */\nwindow.PLAN_MISTA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n'
open(OUT+'v3/plan-mista-data.js','w').write(s); print('MB',round(len(s.encode())/1e6,2))
