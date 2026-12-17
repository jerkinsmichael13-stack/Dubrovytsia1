"""Detect individual roofs on the georeferenced photo; validate against the owner's individually traced houses."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np, cv2, rasterio
from shapely.geometry import Polygon, Point, box
from shapely.strtree import STRtree
from shapely.ops import unary_union
OUT='/home/claude/plan-mista/'
B=pickle.load(open(OUT+'work/buildings.pkl','rb'))
with rasterio.open(OUT+'photo_georef.tif') as ds:
    a=ds.read(1).astype(np.float32); T=ds.transform; msk=ds.read_masks(1)>0
RES=T.a; e0=T.c; n1=T.f
def to_utm(cols,rows): return e0+(np.asarray(cols)+0.5)*RES, n1-(np.asarray(rows)+0.5)*RES
g=cv2.GaussianBlur(a,(0,0),0.8)
win=41
mu=cv2.blur(g,(win,win)); sd=np.sqrt(np.maximum(cv2.blur(g*g,(win,win))-mu*mu,1))
z=(g-mu)/sd
np.save(OUT+'work/z.npy',z.astype(np.float16))
def detect(t,opn=1):
    m=((z>t)&msk).astype(np.uint8)
    k=np.ones((2,2),np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k,iterations=opn); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k)
    n,lab,stats,cen=cv2.connectedComponentsWithStats(m,8)
    det=[]
    for i in range(1,n):
        ar=stats[i,cv2.CC_STAT_AREA]*RES*RES
        if ar<8 or ar>400: continue
        x,y,w,h=stats[i,:4]
        sub=(lab[y:y+h,x:x+w]==i).astype(np.uint8)
        cs,_=cv2.findContours(sub,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        c=max(cs,key=cv2.contourArea)[:,0,:].astype(float)
        if len(c)<3: continue
        ex,ny=to_utm(c[:,0]+x,c[:,1]+y); P=Polygon(np.c_[ex,ny]).buffer(RES/2,join_style=2)
        if P.is_empty or P.geom_type!='Polygon': continue
        zm=float(z[y:y+h,x:x+w][sub>0].mean())
        det.append(dict(poly=P,area=P.area,z=zm))
    return det
def rect_dims(P):
    xy=np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]
    e1=np.linalg.norm(xy[1]-xy[0]); e2=np.linalg.norm(xy[2]-xy[1])
    if e1>=e2: return e1,e2,np.degrees(np.arctan2(*(xy[1]-xy[0])))%180
    return e2,e1,np.degrees(np.arctan2(*(xy[2]-xy[1])))%180
gt=[(p,gm) for p,gm in B if not p['merged_mass'] and 'not_a_building' not in p['flags']]
gtp=[gm for p,gm in gt]; gtree=STRtree(gtp)
merged=unary_union([gm for p,gm in B if p['merged_mass']])
gt_zone=unary_union([gm.buffer(20) for gm in gtp]).difference(merged.buffer(10))
res={}
for t in [0.6,0.8,1.0,1.2,1.4]:
    det=detect(t)
    det=[d for d in det if 12<=d['area']<=350 and rect_dims(d['poly'])[1]>=2.0]
    dv=[d for d in det if gt_zone.contains(d['poly'].centroid)]
    hit=set(); tp=0; pairs=[]
    for d in dv:
        js=gtree.query(d['poly'].centroid.buffer(2))
        js=[j for j in js if gtp[j].buffer(2).contains(d['poly'].centroid)]
        if js: tp+=1; hit.update(js); pairs.append((d,js[0]))
    rec=len(hit)/len(gtp); prec=tp/max(1,len(dv)); f1=2*rec*prec/max(1e-9,rec+prec)
    # size calibration
    rl=[];rw=[];ra=[]
    for d,j in pairs:
        L,W,_=rect_dims(d['poly']); Lg,Wg,_=rect_dims(gtp[j]); rl.append(Lg/L); rw.append(Wg/W); ra.append(gtp[j].area/d['area'])
    res[t]=dict(n_det=len(dv),recall=rec,precision=prec,f1=f1,cal_L=np.median(rl),cal_W=np.median(rw),cal_A=np.median(ra))
    print(t,{k:round(float(v),2) for k,v in res[t].items()})
pickle.dump(res,open(OUT+'work/split_validation.pkl','wb'))
