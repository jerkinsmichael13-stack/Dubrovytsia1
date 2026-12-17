"""list narrow empty (paper) strips < 12 m wide that touch roads — candidates for 'ghost roads' / seams"""
import json, sys, shapely, numpy as np
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from pyproj import Transformer
Tu=Transformer.from_crs(4326,32635,always_xy=True)
def tf(a): x,y=Tu.transform(a[:,0],a[:,1]); return np.c_[x,y]
D=json.loads(open(sys.argv[1]).read().split('=',1)[1].rstrip().rstrip(';'))
def U(k):
    v=D[k]
    if v.get('type')=='FeatureCollection': return unary_union([shapely.make_valid(shapely.transform(shape(f['geometry']),tf)) for f in v['features'] if f['geometry']['type'] in('Polygon','MultiPolygon')])
    return shapely.make_valid(shapely.transform(shape(v),tf))
fr=U('frame').buffer(-23)
lay={k:U(k) for k in ['plots','masses','gardens','religious','fields','meadows','market','buildings','water','streets','fieldpaths','bridges','mound','halls']}
cover=unary_union(list(lay.values()))
free=fr.difference(cover)
narrow=free.difference(free.buffer(-6,join_style=2).buffer(6,join_style=2))
roads=unary_union([lay['streets'],lay['fieldpaths']]).buffer(0.5)
out=[]
for q in getattr(narrow,'geoms',[narrow]):
    if q.area<30 or not q.intersects(roads): continue
    nb=[k for k,g in lay.items() if q.buffer(0.6).intersects(g)]
    out.append((round(q.area),tuple(np.round(q.representative_point().coords[0])),nb))
out.sort(key=lambda t:-t[0])
print(len(out)); [print(o) for o in out[:40]]
