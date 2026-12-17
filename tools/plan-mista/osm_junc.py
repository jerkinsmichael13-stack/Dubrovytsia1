import pickle, numpy as np
from collections import defaultdict
O=pickle.load(open('/home/claude/plan-mista/work/osm_utm.pkl','rb'))
deg=defaultdict(int); nm=defaultdict(set)
for o in O:
    t=o['tags']
    if 'highway' not in t or t['highway'] in('footway','path','steps','cycleway','service','track','pedestrian','corridor'): continue
    for g in o['geoms']:
        for i,p in enumerate(g):
            k=(round(p[0],1),round(p[1],1))
            deg[k]+= 1 if i in(0,len(g)-1) else 2
            nm[k].add(t.get('name','?'))
J=[(k,sorted(nm[k])) for k,v in deg.items() if v>=3]
pickle.dump(J,open('/home/claude/plan-mista/work/osm_junc.pkl','wb')); print(len(J))
