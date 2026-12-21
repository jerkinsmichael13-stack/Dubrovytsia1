from lxml import etree
from svgelements import Path
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.validation import make_valid
import numpy as np
SVG='{http://www.w3.org/2000/svg}'
def elems(p):
    r=etree.parse(p).getroot(); return {e.get('id'):e for e in r.iter() if isinstance(e.tag,str) and e.get('id')}
def rings(d):
    P=Path(d); out=[];cur=[]
    for seg in P.segments():
        n=type(seg).__name__
        if n=='Move':
            if len(cur)>2: out.append(cur)
            cur=[(seg.end.x,seg.end.y)]
        elif n=='Close':
            if len(cur)>2: out.append(cur)
            cur=[]
        elif n=='Line': cur.append((seg.end.x,seg.end.y))
        else:
            for t in np.linspace(0,1,9)[1:]:
                q=seg.point(t); cur.append((q.x,q.y))
    if len(cur)>2: out.append(cur)
    return out
def poly(d):
    # evenodd: symmetric difference of rings
    g=None
    for r in rings(d):
        p=make_valid(Polygon(r))
        g=p if g is None else g.symmetric_difference(p)
    return g
