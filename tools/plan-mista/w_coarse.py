import sys, pickle, numpy as np, cv2
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
OUT='/home/claude/plan-mista/'
fr=sys.argv[1]
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
water=unary_union([Polygon(r).buffer(0) for g in G if g['layer']=='Вода' for r,c in zip(g['rings_utm'],g['closed']) if c and len(r)>2])
S=pickle.load(open(OUT+'v3/streets.pkl','rb'))
RES=5.0; E0,N1=468200,5715000; Wt=int(3400/RES); Ht=int(4400/RES)
tr=from_origin(E0,N1,RES,RES)
wm=rasterize([(water.intersection(box(E0,N1-4400,E0+3400,N1)),1)],out_shape=(Ht,Wt),transform=tr).astype(np.float32)
im=cv2.imread(OUT+f'work/{fr}_q.png',0).astype(np.float32)
pq=float(sys.argv[2]) if len(sys.argv)>2 else 1.9   # m per quarter px (guess)
best=None
for sc in np.arange(0.7,1.45,0.05):
    f=pq*sc/RES; sm=cv2.resize(im,(int(im.shape[1]*f),int(im.shape[0]*f)),interpolation=cv2.INTER_AREA)
    bg=cv2.blur(sm,(25,25)); z=(sm-bg); z=(z-z.mean())/z.std()
    for ang in range(0,360,4):
        M=cv2.getRotationMatrix2D((Wt/2,Ht/2),ang,1.0)
        c,s_=abs(M[0,0]),abs(M[0,1]); nw=int(Ht*s_+Wt*c); nh=int(Ht*c+Wt*s_)
        M[0,2]+=nw/2-Wt/2; M[1,2]+=nh/2-Ht/2
        t=cv2.warpAffine(wm,M,(nw,nh))
        if t.shape[0]>=z.shape[0] or t.shape[1]>=z.shape[1]: continue
        r=cv2.matchTemplate(z,t,cv2.TM_CCORR)/max(t.sum(),1)
        _,v,_,loc=cv2.minMaxLoc(r)
        if best is None or v>best[0]: best=(v,sc,ang,loc,M,nw,nh,f)
    print(round(sc,2),best[:4],flush=True)
pickle.dump(best,open(OUT+f'work/{fr}_coarse.pkl','wb'))
