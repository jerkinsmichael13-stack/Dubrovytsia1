import pickle, numpy as np, math, sys
from shapely.geometry import Polygon
R=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'rears.pkl','rb'))
final,info=R['final'],R['info']
rows=[]
for i,L in final.items():
    if L.geom_type!='Polygon':
        ps=[p for p in getattr(L,'geoms',[]) if p.geom_type=='Polygon']
        if not ps: continue
        L=max(ps,key=lambda p:p.area)
    q,tv,nv=info[i]
    mr=L.minimum_rotated_rectangle; rect=L.area/mr.area
    s=L.simplify(0.5); nvx=len(s.exterior.coords)-1
    # side direction deviation: edges roughly along nv
    cs=np.array(s.exterior.coords); dev=[]
    for a,b in zip(cs[:-1],cs[1:]):
        e=b-a; l=np.linalg.norm(e)
        if l<6: continue
        ang=math.degrees(math.acos(min(1,abs(e@nv)/l)))  # 0 = along normal
        if ang<45: dev.append(ang)
    rows.append((i,L.area,rect,nvx,max(dev) if dev else 0))
A=np.array([r[1] for r in rows]); RC=np.array([r[2] for r in rows]); NV=np.array([r[3] for r in rows]); DV=np.array([r[4] for r in rows])
print('ділянок',len(rows))
print('прямокутність <0.85:',(RC<0.85).sum(),' <0.7:',(RC<0.7).sum())
print('вершин >6:',(NV>6).sum(),' >10:',(NV>10).sum())
print('бічні межі відхилені від перпендикуляра >10°:',(DV>10).sum(),' >20°:',(DV>20).sum())
print('дуже малі <150 м²:',(A<150).sum())
