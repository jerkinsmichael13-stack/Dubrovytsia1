import json, numpy as np
from pyproj import Transformer
from shapely.geometry import shape, mapping
import shapely
X0,Y1=466938.83,5715694.02
TU=Transformer.from_crs(4326,32635,always_xy=True); TL=Transformer.from_crs(32635,4326,always_xy=True)
SRC='/home/claude/dubrovytsia1/plan-mista-data.js'
def load(p=SRC):
    s=open(p).read(); i=s.index('{'); j=s.rindex('}'); return s[:i],json.loads(s[i:j+1]),s[j+1:]
def save(head,D,tail,p):
    open(p,'w').write(head+json.dumps(D,ensure_ascii=False,separators=(',',':'))+tail)
def to_m(geom):
    g=shape(geom) if isinstance(geom,dict) else geom
    return shapely.transform(g, lambda c: np.column_stack(TU.transform(c[:,0],c[:,1])))
def to_ll(g):
    g2=shapely.transform(g, lambda c: np.column_stack(TL.transform(c[:,0],c[:,1])))
    def r(c):
        if isinstance(c[0],(int,float)): return [round(c[0],6),round(c[1],6)]
        return [r(x) for x in c]
    m=mapping(g2); return {'type':m['type'],'coordinates':r(json.loads(json.dumps(m['coordinates'])))}
