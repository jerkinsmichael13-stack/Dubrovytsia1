"""register a (mirror-corrected) frame onto photo_georef (frame 111) via similarity init + ECC homography + local NCC patches -> TPS GCPs"""
import sys, pickle, numpy as np, cv2, rasterio
from rasterio.windows import from_bounds
OUT='/home/claude/plan-mista/'
fr=sys.argv[1]; s0=float(sys.argv[2]); u0,v0,E0,N0=map(float,sys.argv[3:7]); rot=float(sys.argv[7]) if len(sys.argv)>7 else 0
mov=cv2.imread(OUT+f'work/{fr}_q.png',0).astype(np.float32)
R=2.0; X0,X1,Y0,Y1=468400,471600,5710600,5715100
W=int((X1-X0)/R); H=int((Y1-Y0)/R)
with rasterio.open(OUT+'photo_georef.tif') as ds:
    ref=ds.read(1,window=from_bounds(X0,Y0,X1,Y1,ds.transform),out_shape=(H,W),boundless=True,resampling=rasterio.enums.Resampling.average).astype(np.float32)
# init: grid pixel (i,j) -> UTM -> mov qpx
th=np.radians(rot); c,s=np.cos(th),np.sin(th)
def utm2q(E,N):
    dx=(E-E0)/s0; dy=-(N-N0)/s0
    return u0+c*dx-s*dy, v0+s*dx+c*dy
jj,ii=np.meshgrid(np.arange(W),np.arange(H))
E=X0+(jj+0.5)*R; N=Y1-(ii+0.5)*R
mu,mv=utm2q(E,N)
warped=cv2.remap(mov,mu.astype(np.float32),mv.astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
def grad(a,sig=2):
    a=cv2.GaussianBlur(a,(0,0),sig); return cv2.GaussianBlur(np.hypot(cv2.Sobel(a,cv2.CV_32F,1,0),cv2.Sobel(a,cv2.CV_32F,0,1)),(0,0),sig)
gr=grad(ref); gw=grad(warped)
valid=((warped>0)&(ref>0)).astype(np.uint8)
Hm=np.eye(3,dtype=np.float32)
for scale in (4,2,1):
    a=cv2.resize(gr,(W//scale,H//scale)); b=cv2.resize(gw,(W//scale,H//scale)); m=cv2.resize(valid,(W//scale,H//scale))
    S=np.diag([scale,scale,1]).astype(np.float32); Hs=np.linalg.inv(S)@Hm@S
    try:
        cc,Hs=cv2.findTransformECC(a,b,Hs.astype(np.float32),cv2.MOTION_HOMOGRAPHY,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6),m,5)
        print('scale',scale,'cc',round(cc,3))
    except cv2.error as e: print('ECC fail',scale,str(e)[:80]); continue
    Hm=(S@Hs@np.linalg.inv(S)).astype(np.float32)
# Hm maps ref pixel -> warped pixel. Compose: ref px -> warped px -> UTM(init grid) -> mov qpx
pickle.dump(dict(Hm=Hm,init=(s0,u0,v0,E0,N0,rot),grid=(X0,X1,Y0,Y1,R)),open(OUT+f'work/{fr}_reg.pkl','wb'))
# check image
w2=cv2.warpPerspective(warped,Hm,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
cv2.imwrite(OUT+f'work/{fr}_onref.png',np.clip(w2,0,255).astype(np.uint8))
both=np.dstack([np.clip(ref,0,255),np.clip(w2,0,255),np.clip(ref,0,255)]).astype(np.uint8)
cv2.imwrite(OUT+f'work/{fr}_check.jpg',cv2.resize(both,(W//2,H//2)))
