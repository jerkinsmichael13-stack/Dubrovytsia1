"""v7 (копія скрипта v6 з правками другого аудиту; пише в v7/) — v6: for owner buildings that the build step had to move > 4.5 m (or trim), shift the street locally instead (≤ 4 m)."""
import pickle, numpy as np, os
from shapely.geometry import Point
from shapely.ops import nearest_points
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'v7/build.pkl','rb')); S=pickle.load(open(OUT+'v7/streets.pkl','rb'))
old=pickle.load(open(OUT+'v7/nudges.pkl','rb')) if os.path.exists(OUT+'v7/nudges.pkl') else []
done={w for _,_,w in old}; new=list(old)
for k,d in B['out'].items():
    if d.get('special'): continue
    disp=Point(d['orig'].centroid).distance(d['g'].centroid)
    if disp<=4.5 or k in done: continue
    c=d['orig'].centroid
    L=min((o for o in S['lines'] if o['cls']!='field'),key=lambda o:o['L'].distance(c))['L']
    q=nearest_points(L,c)[0]; v=np.array(q.coords[0])-np.array(c.coords[0]); v/=np.linalg.norm(v)+1e-9
    s=min(4.0,disp-4.0+0.6)
    new.append((tuple(q.coords[0]),tuple(v*s),k)); print('nudge',k,round(disp,2),'->',round(s,2))
pickle.dump(new,open(OUT+'v7/nudges.pkl','wb'))
