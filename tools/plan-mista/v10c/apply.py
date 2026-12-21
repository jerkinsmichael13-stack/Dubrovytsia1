import json,sys
from geo import *
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as stf
X0,Y1=466938.83,5715694.02
T=Transformer.from_crs(32635,4326,always_xy=True)
def tolonlat(g):
    return stf(lambda x,y,z=None: T.transform(X0+np.asarray(x),Y1-np.asarray(y)), g)
def rnd(geom):
    def r(c):
        if isinstance(c[0],(int,float)): return [round(c[0],6),round(c[1],6)]
        return [r(x) for x in c]
    m=mapping(geom); return {'type':m['type'],'coordinates':r(json.loads(json.dumps(m['coordinates'])))}
src='/home/claude/dubrovytsia1/plan-mista-data.js'
s=open(src).read(); i=s.index('{'); j=s.rindex('}')
head,D,tail=s[:i],json.loads(s[i:j+1]),s[j+1:]
A=elems('/mnt/user-data/outputs/Dubrovytsia-plan-1930-v10b.svg'); B=elems('/mnt/user-data/uploads/b02048d6-Dubrovytsia-plan-1930-v10b.svg')
# sanity: unchanged building from old SVG vs data
bid={f['properties']['id']:f for f in D['buildings']['features']}
for t in ['path112','path742']:
    g=tolonlat(poly(A[t].get('d'))); d=shape(bid[t]['geometry'])
    print('check',t,'hausdorff deg',g.hausdorff_distance(d)*70000,'m approx')
import warnings; warnings.filterwarnings('ignore')
log=[]
newg={}
for t in ['path181','path55','path56','path65','path500','path501','path502','path505','path742','a0300','sk-v1-063','sk-v1-064','sk-v1-065','sk-v1-067']:
    g=poly(B[t].get('d')); newg[t]=g
    f=bid[t]; f['geometry']=rnd(tolonlat(g))
    p=f['properties']
    if 'area_m2' in p: p['area_m2']=round(g.area,1)
    mr=g.minimum_rotated_rectangle; xs=list(mr.exterior.coords)
    import math
    e=[math.dist(xs[k],xs[k+1]) for k in range(2)]
    if 'length_m' in p: p['length_m']=round(max(e),1); p['width_m']=round(min(e),1)
    log.append(t)
# market
mg=poly(B['market_0'].get('d')); D['market']['features'][0]['geometry']=rnd(tolonlat(mg))
# streets
sg=poly(B['streets_0'].get('d')); print('streets type',sg.geom_type, D['streets']['type'])
D['streets']=rnd(tolonlat(sg))
# remove plots
for key in ['plots','parcels','masses','gardens']:
    fs=D[key]['features']; n=len(fs)
    D[key]['features']=[f for f in fs if f['properties'].get('id') not in ('path355','path34')]
    if n!=len(D[key]['features']): print('removed from',key,n-len(D[key]['features']))
# memory polys
keep={'Ринок (площа)','Ботанічний сад','Парк зі зіркоподібними доріжками (№2)','Пральня'}
mp=D['memory_polys']['features']; print('memory names',[f['properties']['name'] for f in mp])
D['memory_polys']['features']=[f for f in mp if f['properties']['name'] in keep]
print('memory kept',len(D['memory_polys']['features']))
# audits in metres
from shapely.ops import unary_union
fromll=Transformer.from_crs(4326,32635,always_xy=True)
def m(geom): return stf(lambda x,y,z=None: fromll.transform(x,y), shape(geom))
streets=m(D['streets']); market=m(D['market']['features'][0]['geometry']); park=m(D['park']['features'][0]['geometry'])
halls=[m(f['geometry']) for f in D['halls']['features']]
blds={f['properties']['id']:m(f['geometry']) for f in D['buildings']['features']}
for t in log:
    b=blds[t]
    o=[(k,round(b.intersection(v).area,1)) for k,v in blds.items() if k!=t and b.intersects(v) and b.intersection(v).area>0.05]
    print(t,'street %.1f market %.1f park %.1f'%(b.intersection(streets).area,b.intersection(market).area,b.intersection(park).area),'overl',o)
print('market∩street %.1f market∩park %.1f'%(market.intersection(streets).area,market.intersection(park).area),'halls outside market',[round(h.difference(market).area,1) for h in halls])
open('/home/claude/v10c/plan-mista-data.js','w').write(head+json.dumps(D,ensure_ascii=False,separators=(',',':'))+tail)
