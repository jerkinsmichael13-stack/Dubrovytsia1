"""v9 (копія v7 для етапу «ескіз власника 2026-12-18»; пише в v9/; v7 (копія скрипта v6 з правками другого аудиту; пише в v7/) — v6: for owner buildings that the build step had to move > 4.5 m (or trim), shift the street locally instead (≤ 4 m)."""
import pickle, numpy as np, os
from shapely.geometry import Point
from shapely.ops import nearest_points
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'v9/build.pkl','rb')); S=pickle.load(open(OUT+'v9/streets.pkl','rb'))
old=pickle.load(open(OUT+'v9/nudges.pkl','rb')) if os.path.exists(OUT+'v9/nudges.pkl') else []
import json as _json
_DEC=_json.load(open(OUT+'v9/sketch/decisions.json')) if os.path.exists(OUT+'v9/sketch/decisions.json') else {'replaced':{}}
REPLACED=set(_DEC['replaced'])
done={w for _,_,w in old}; new=list(old)
for k,d in B['out'].items():
    if d.get('special') or k in REPLACED: continue   # v9: shapes replaced by the owner's sketch never move a street
    disp=Point(d['orig'].centroid).distance(d['g'].centroid)
    if disp<=4.5 or k in done: continue
    c=d['orig'].centroid
    L=min((o for o in S['lines'] if o['cls']!='field'),key=lambda o:o['L'].distance(c))['L']
    q=nearest_points(L,c)[0]; v=np.array(q.coords[0])-np.array(c.coords[0]); v/=np.linalg.norm(v)+1e-9
    s=min(4.0,disp-4.0+0.6)
    new.append((tuple(q.coords[0]),tuple(v*s),k)); print('nudge',k,round(disp,2),'->',round(s,2))
pickle.dump(new,open(OUT+'v9/nudges.pkl','wb'))
