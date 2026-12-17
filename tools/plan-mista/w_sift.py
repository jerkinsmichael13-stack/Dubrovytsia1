import sys, numpy as np, cv2, rasterio, pickle
from rasterio.windows import from_bounds
OUT='/home/claude/plan-mista/'
R=2.0; X0,X1,Y0,Y1=468000,472000,5710400,5715600
W=int((X1-X0)/R); H=int((Y1-Y0)/R)
with rasterio.open(OUT+'photo_georef.tif') as ds:
    ref=ds.read(1,window=from_bounds(X0,Y0,X1,Y1,ds.transform),out_shape=(H,W),boundless=True,resampling=rasterio.enums.Resampling.average)
cl=cv2.createCLAHE(2.5,(8,8))
ref=cl.apply(ref)
sift=cv2.SIFT_create(nfeatures=40000)
kr,dr=sift.detectAndCompute(ref,(ref>0).astype(np.uint8))
res={}
for name in sys.argv[1:]:
    im=cv2.imread(OUT+f'work/{name}_q.png',0)
    for flip in (None,0,1):
        m=im if flip is None else cv2.flip(im,flip)
        m=cl.apply(m)
        km,dm=sift.detectAndCompute(m,None)
        bf=cv2.BFMatcher(); mt=bf.knnMatch(dm,dr,k=2)
        good=[a for a,b in mt if a.distance<0.8*b.distance]
        if len(good)<10: print(name,flip,'few'); continue
        src=np.float32([km[g.queryIdx].pt for g in good]); dst=np.float32([kr[g.trainIdx].pt for g in good])
        A,inl=cv2.estimateAffinePartial2D(src,dst,method=cv2.RANSAC,ransacReprojThreshold=8,maxIters=20000)
        n=int(inl.sum()) if inl is not None else 0
        sc=np.sqrt(abs(np.linalg.det(A[:,:2]))) if A is not None else 0
        ang=np.degrees(np.arctan2(A[1,0],A[0,0])) if A is not None else 0
        print(name,'flip',flip,'matches',len(good),'inliers',n,'scale',round(sc*R,3),'m/qpx','rot',round(ang,1),flush=True)
        res[(name,flip)]=(n,A,src[inl.ravel()==1],dst[inl.ravel()==1])
pickle.dump(res,open(OUT+'work/sift_res.pkl','wb'))
