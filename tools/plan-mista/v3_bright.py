"""bright roof-bar detector (sunlit roofs) for merged-mass zones"""
import pickle, numpy as np, cv2
from shapely.geometry import Polygon
OUT='/home/claude/plan-mista/'
PM=pickle.load(open(OUT+'work/prob_meta.pkl','rb')); T=PM['T']
PH=np.load(OUT+'work/photo_crop.npy').astype(np.float32)
g=cv2.GaussianBlur(PH,(0,0),0.7)
def zmap(w):
    mu=cv2.blur(g,(w,w)); sd=np.sqrt(np.maximum(cv2.blur(g*g,(w,w))-mu*mu,4)); return (g-mu)/sd
Z=zmap(31)
def detect(thr=0.9, region=None):
    m=((Z>thr)).astype(np.uint8)
    if region is not None: m&=region
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
    out=[]
    for i in range(1,n):
        a=st[i,4]*T.a*T.a
        if a<12 or a>260: continue
        x,y,w,h=st[i,:4]; sub=(lab[y:y+h,x:x+w]==i).astype(np.uint8)
        cs,_=cv2.findContours(sub,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)
        (cx,cy),(rw,rh),ang=cv2.minAreaRect(c.astype(np.float32))
        L,Wd=max(rw,rh)*T.a,min(rw,rh)*T.a
        fill=st[i,4]/max(rw*rh,1)
        if Wd<2.6 or Wd>9 or L<5.5 or L>32 or fill<0.55: continue
        box=cv2.boxPoints(((cx+x,cy+y),(rw,rh),ang))
        P=Polygon(np.c_[T.c+(box[:,0]+0.5)*T.a,T.f+(box[:,1]+0.5)*T.e])
        out.append(dict(R=P,L=L,W=Wd,z=float(Z[y:y+h,x:x+w][sub>0].mean()),fill=fill))
    return out
if __name__=='__main__':
    import sys
    D=detect(float(sys.argv[1]) if len(sys.argv)>1 else 0.9)
    pickle.dump(D,open(OUT+'v3/bright.pkl','wb')); print(len(D))
