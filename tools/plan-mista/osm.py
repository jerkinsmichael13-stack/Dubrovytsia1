import json, numpy as np
from pyproj import Transformer
T=Transformer.from_crs(4326,32635,always_xy=True)
Ti=Transformer.from_crs(32635,4326,always_xy=True)
def load():
    d=json.load(open('/home/claude/plan-mista/work/osm_min.json'))
    out=[]
    for e in d:
        g=e['g']; c=e.get('c')
        geoms=[]
        if e['t']=='w' and c:
            segs=[];cur=[]
            for p in c:
                if p is None:
                    if cur: segs.append(cur); cur=[]
                else: cur.append(p)
            if cur: segs.append(cur)
            geoms=segs
        elif e['t']=='r' and e.get('m'):
            geoms=[m['c'] for m in e['m'] if m.get('c')]
        elif e['t']=='n' and c:
            geoms=[[c]]
        gg=[]
        for s in geoms:
            a=np.array(s); x,y=T.transform(a[:,0],a[:,1]); gg.append(np.c_[x,y])
        out.append(dict(type=e['t'],id=e['i'],tags=g,geoms=gg))
    return out
