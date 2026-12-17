import sys, pickle, numpy as np, cv2
from shapely.geometry import Polygon, box
from rasterio.features import rasterize
from rasterio.transform import from_origin
OUT='/home/claude/plan-mista/'
fr=sys.argv[1]; flipmode=sys.argv[2] if len(sys.argv)>2 else 'none'
G=pickle.load(open(OUT+'work/feats_geo.pkl','rb'))
riv=[Polygon(g['rings_utm'][0]).buffer(0) for g in G if g['id']=='path936'][0]
X0,Y1=469100,5714200; RES=8.0; W=int(2200/RES); H=int(2900/RES)
pm=rasterize([(riv.intersection(box(X0,Y1-2900,X0+2200,Y1)),1)],out_shape=(H,W),transform=from_origin(X0,Y1,RES,RES)).astype(np.float32)
im=cv2.imread(OUT+f'work/{fr}_q.png',0)
if flipmode!='none': im=cv2.flip(im,int(flipmode))
D=4  # downsample f60 quarter by 4 -> 'd' px
sm=cv2.resize(im,(im.shape[1]//D,im.shape[0]//D),interpolation=cv2.INTER_AREA).astype(np.float32)
bg=cv2.blur(sm,(61,61)); z=sm-bg
rm=(cv2.GaussianBlur(z,(0,0),2)>np.percentile(z,88)).astype(np.float32)
rm=cv2.morphologyEx(rm,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
cv2.imwrite(OUT+f'work/{fr}_rivmask.png',(rm*255).astype(np.uint8))
best=None
for mq in np.arange(1.2,2.6,0.05):          # metres per quarter px
    f=RES/(mq*D)                               # plan px -> sm px
    for ang in range(-180,180,2):
        M=cv2.getRotationMatrix2D((W/2,H/2),ang,f)
        c,s_=abs(M[0,0]),abs(M[0,1]); nw=int(H*s_+W*c)+2; nh=int(H*c+W*s_)+2
        M[0,2]+=nw/2-W/2; M[1,2]+=nh/2-H/2
        t=cv2.warpAffine(pm,M,(nw,nh))
        if t.shape[0]>=rm.shape[0] or t.shape[1]>=rm.shape[1]: continue
        r=cv2.matchTemplate(rm,t,cv2.TM_CCORR_NORMED); _,v,_,loc=cv2.minMaxLoc(r)
        if best is None or v>best[0]: best=(v,mq,ang,loc,M)
    print(round(mq,2),[round(best[0],3),round(best[1],2),best[2],best[3]],flush=True)
pickle.dump(dict(best=best,D=D,plan=(X0,Y1,RES,W,H),flip=flipmode),open(OUT+f'work/{fr}_{flipmode}_river.pkl','wb'))
