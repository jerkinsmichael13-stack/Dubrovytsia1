"""Pixel classifier (random forest) trained on the owner's individually traced houses, applied inside merged masses.
Spatial cross-validation by 4 blocks gives honest object-level recall/precision."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np, cv2, rasterio
from rasterio.features import rasterize
from shapely.geometry import Polygon, box, mapping
from shapely.strtree import STRtree
from shapely.ops import unary_union
from sklearn.ensemble import RandomForestClassifier
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'work/buildings.pkl','rb'))
with rasterio.open(OUT+'photo_georef.tif') as ds:
    full=ds.read(1).astype(np.float32); T0=ds.transform; fm=ds.read_masks(1)>0
allb=unary_union([g for _,g in B]).buffer(60)
minx,miny,maxx,maxy=allb.bounds
c0=int((minx-T0.c)/T0.a); c1=int((maxx-T0.c)/T0.a)+1; r0=int((T0.f-maxy)/T0.a); r1=int((T0.f-miny)/T0.a)+1
a=full[r0:r1,c0:c1]; vm=fm[r0:r1,c0:c1]; del full
from rasterio.transform import Affine
T=Affine(T0.a,0,T0.c+c0*T0.a,0,T0.e,T0.f+r0*T0.e); H,W=a.shape; print('crop',a.shape)
def feats(img):
    F=[]
    g1=cv2.GaussianBlur(img,(0,0),1.0); F.append(g1)
    for s in (2,4): F.append(cv2.GaussianBlur(img,(0,0),s))
    for w in (11,21,41,81):
        mu=cv2.blur(g1,(w,w)); sd=np.sqrt(np.maximum(cv2.blur(g1*g1,(w,w))-mu*mu,1)); F.append((g1-mu)/sd)
    for s in (1,2):
        gg=cv2.GaussianBlur(img,(0,0),s); gx=cv2.Sobel(gg,cv2.CV_32F,1,0); gy=cv2.Sobel(gg,cv2.CV_32F,0,1); F.append(np.hypot(gx,gy))
    for w in (5,11):
        mu=cv2.blur(g1,(w,w)); F.append(np.sqrt(np.maximum(cv2.blur(g1*g1,(w,w))-mu*mu,0)))
    z=F[4]
    for dx,dy in [(4,0),(-4,0),(0,4),(0,-4),(8,0),(-8,0),(0,8),(0,-8)]:
        M=np.float32([[1,0,dx],[0,1,dy]]); F.append(cv2.warpAffine(z,M,(z.shape[1],z.shape[0]),borderMode=cv2.BORDER_REFLECT))
    F.append(F[2]-F[1])
    return np.stack(F,-1).astype(np.float32)
X=feats(a); nf=X.shape[-1]; print('features',X.shape)
gt=[g for p,g in B if not p['merged_mass'] and 'not_a_building' not in p['flags']]
mer=[(p,g) for p,g in B if p['merged_mass']]
merged=unary_union([g for p,g in mer])
house=rasterize([(g,1) for g in gt],out_shape=(H,W),transform=T)
house_er=cv2.erode(house.astype(np.uint8),np.ones((3,3),np.uint8))
house_bf=cv2.dilate(house.astype(np.uint8),np.ones((5,5),np.uint8))
zone=rasterize([(unary_union([g.buffer(20) for g in gt]).difference(merged.buffer(10)),1)],out_shape=(H,W),transform=T)
pos=(house_er>0)&vm; neg=(zone>0)&(house_bf==0)&vm
rows=np.arange(H)[:,None]*np.ones((1,W),int); cols=np.ones((H,1),int)*np.arange(W)[None,:]
# spatial blocks by northing quartiles of positives
q=np.quantile(np.where(pos)[0],[0.25,0.5,0.75]); blk=np.digitize(rows,q)
rng=np.random.default_rng(0)
def sample(mask,n):
    idx=np.flatnonzero(mask); return rng.choice(idx,min(n,len(idx)),replace=False)
def rect_dims(P):
    xy=np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]
    e1=np.linalg.norm(xy[1]-xy[0]); e2=np.linalg.norm(xy[2]-xy[1])
    return (e1,e2) if e1>=e2 else (e2,e1)
def segment(prob,region,thr=0.5):
    """prob map -> list of polygons (UTM) inside region mask"""
    p=cv2.GaussianBlur(prob,(0,0),1.0)
    m=((p>thr)&(region>0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    # split touching roofs: watershed on distance
    dist=cv2.distanceTransform(m,cv2.DIST_L2,3)
    peaks=(dist>=2.0)&(dist==cv2.dilate(dist,np.ones((7,7),np.uint8)))
    nm,mk=cv2.connectedComponents(peaks.astype(np.uint8))
    mk=mk+1; mk[m==0]=0
    # markers: 0 unknown, need background label 1
    mk2=mk.copy(); mk2[(m==0)]=1; mk2[(m>0)&(~peaks)]=0
    img3=cv2.cvtColor(np.clip(255-dist*20,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    lab=cv2.watershed(img3,mk2.astype(np.int32))
    polys=[]
    for i in np.unique(lab):
        if i<=1: continue
        sub=((lab==i)&(m>0)).astype(np.uint8)
        if sub.sum()*T.a*T.a<12: continue
        cs,_=cv2.findContours(sub,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        c=max(cs,key=cv2.contourArea)[:,0,:].astype(float)
        if len(c)<3: continue
        ex=T.c+(c[:,0]+0.5)*T.a; ny=T.f+(c[:,1]+0.5)*T.e
        P=Polygon(np.c_[ex,ny]).buffer(T.a/2,join_style=2)
        if P.is_empty or P.geom_type!='Polygon': continue
        L,Wd=rect_dims(P)
        if P.area<15 or P.area>450 or Wd<2.5: continue
        r,cc=c[:,1].astype(int).clip(0,H-1),c[:,0].astype(int).clip(0,W-1)
        polys.append(dict(poly=P,area=P.area,score=float(p[sub>0].mean())))
    return polys
def evaluate(polys,gts,region_poly):
    tr=STRtree(gts); hit=set(); tp=0; n=0
    for d in polys:
        cpt=d['poly'].centroid
        if not region_poly.contains(cpt): continue
        n+=1; js=[j for j in tr.query(cpt.buffer(2)) if gts[j].buffer(2).contains(cpt)]
        if js: tp+=1; hit.update(js)
    ng=sum(1 for g in gts if region_poly.contains(g.centroid))
    hit=[j for j in hit if region_poly.contains(gts[j].centroid)]
    return dict(n_det=n,n_gt=ng,recall=len(hit)/max(1,ng),precision=tp/max(1,n))
# ---- spatial CV
cv=[]
zone_poly=unary_union([g.buffer(20) for g in gt]).difference(merged.buffer(10))
for b in range(4):
    tr_idx=np.r_[sample(pos&(blk!=b),40000),sample(neg&(blk!=b),80000)]
    y=np.r_[np.ones(min(40000,(pos&(blk!=b)).sum())),np.zeros(min(80000,(neg&(blk!=b)).sum()))]
    clf=RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=20,n_jobs=2,random_state=0,class_weight='balanced').fit(X.reshape(-1,nf)[tr_idx],y)
    rsel=np.where(blk==b)[0]; ra,rb=rsel.min(),rsel.max()+1
    prob=np.zeros((H,W),np.float32); prob[ra:rb]=clf.predict_proba(X[ra:rb].reshape(-1,nf))[:,1].reshape(rb-ra,W)
    # region for test: zone in this block
    y_hi=T.f+ra*T.e; y_lo=T.f+rb*T.e
    reg_poly=zone_poly.intersection(box(T.c,y_lo,T.c+W*T.a,y_hi))
    region=rasterize([(reg_poly.buffer(5),1)],out_shape=(H,W),transform=T) if not reg_poly.is_empty else np.zeros((H,W),np.uint8)
    for thr in (0.4,0.5,0.6):
        ev=evaluate(segment(prob,region,thr),gt,reg_poly); ev.update(block=b,thr=thr); cv.append(ev); print(ev)
pickle.dump(cv,open(OUT+'work/split_cv.pkl','wb'))
# ---- final model on all, predict inside merged masses
tr_idx=np.r_[sample(pos,60000),sample(neg,120000)]; y=np.r_[np.ones(min(60000,pos.sum())),np.zeros(min(120000,neg.sum()))]
clf=RandomForestClassifier(n_estimators=80,max_depth=14,min_samples_leaf=20,n_jobs=2,random_state=0,class_weight='balanced').fit(X.reshape(-1,nf)[tr_idx],y)
prob=np.zeros((H,W),np.float32)
for s in range(0,H,512): prob[s:s+512]=clf.predict_proba(X[s:s+512].reshape(-1,nf))[:,1].reshape(-1,W)
np.save(OUT+'work/prob.npy',prob.astype(np.float16)); pickle.dump(dict(T=T,H=H,W=W),open(OUT+'work/prob_meta.pkl','wb'))
print('done')
