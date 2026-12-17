"""Candidate generation + object-level features for roof rectangles."""
import pickle, numpy as np, cv2
from shapely.geometry import Polygon, LineString, Point, box
from shapely import affinity
from shapely.strtree import STRtree
from rasterio.features import rasterize
OUT='/home/claude/plan-mista/'
M=pickle.load(open(OUT+'work/prob_meta.pkl','rb')); T,H,W=M['T'],M['H'],M['W']
PH=np.load(OUT+'work/photo_crop.npy').astype(np.float32)
G1=cv2.GaussianBlur(PH,(0,0),1.0)
GM=np.hypot(cv2.Sobel(G1,cv2.CV_32F,1,0),cv2.Sobel(G1,cv2.CV_32F,0,1))
CL=pickle.load(open(OUT+'work/centrelines.pkl','rb'))
CLs=[LineString(c['utm']) for c in CL if c['kind']=='street']+[LineString(c['utm']) for c in CL if c['kind']=='road']
ctree=STRtree(CLs)
def bearing(p,q): return np.degrees(np.arctan2(q[0]-p[0],q[1]-p[1]))%180
def street_info(pt):
    i=ctree.nearest(pt); L=CLs[i]; d=L.project(pt)
    a=L.interpolate(max(0,d-6)); b=L.interpolate(min(L.length,d+6))
    return bearing(a.coords[0],b.coords[0]),L.distance(pt),i,d
def mrr(P):
    xy=np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]
    e1=np.linalg.norm(xy[1]-xy[0]); e2=np.linalg.norm(xy[2]-xy[1])
    return (e1,e2,bearing(xy[0],xy[1])) if e1>=e2 else (e2,e1,bearing(xy[1],xy[2]))
def segment(p,region,thr=0.5):
    p=cv2.GaussianBlur(p,(0,0),1.0); m=((p>thr)&(region>0)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    dist=cv2.distanceTransform(m,cv2.DIST_L2,3)
    peaks=(dist>=2.0)&(dist==cv2.dilate(dist,np.ones((7,7),np.uint8)))
    nm,mk=cv2.connectedComponents(peaks.astype(np.uint8)); mk=mk+1; mk[m==0]=1; mk[(m>0)&(~peaks)]=0
    img3=cv2.cvtColor(np.clip(255-dist*20,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    lab=cv2.watershed(img3,mk.astype(np.int32)); out=[]
    for i in np.unique(lab):
        if i<=1: continue
        sub=((lab==i)&(m>0)).astype(np.uint8)
        if sub.sum()*T.a*T.a<10: continue
        cs,_=cv2.findContours(sub,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); c=max(cs,key=cv2.contourArea)[:,0,:].astype(float)
        if len(c)<3: continue
        P=Polygon(np.c_[T.c+(c[:,0]+0.5)*T.a,T.f+(c[:,1]+0.5)*T.e]).buffer(T.a/2,join_style=2)
        if P.is_empty or P.geom_type!='Polygon': continue
        L,Wd,_=mrr(P)
        if P.area<12 or P.area>500 or Wd<2.2: continue
        out.append(dict(seg=P,score=float(p[sub>0].mean()),pmax=float(p[sub>0].max())))
    return out
def to_rect(P):
    L,Wd,ori=mrr(P); sb,sd,_,_=street_info(P.centroid)
    dv=((ori-sb)+45)%90-45
    theta=sb if (abs(dv)<=20 and sd<60) else ori
    d180=((ori-theta)+90)%180-90
    along,across=(L,Wd) if abs(d180)<=45 else (Wd,L)
    k=np.sqrt(P.area/(L*Wd)) if L*Wd>0 else 1
    k=min(1.0,max(0.85,k))
    R=Polygon([(-across/2,-along/2),(across/2,-along/2),(across/2,along/2),(-across/2,along/2)])
    R=affinity.scale(R,k,k,origin=(0,0))
    return affinity.translate(affinity.rotate(R,-theta,origin=(0,0)),P.centroid.x,P.centroid.y),theta,sb
def pix_mask(geom):
    return rasterize([(geom,1)],out_shape=(H,W),transform=T).astype(bool) if False else None
def win_stats(geom,arr,pad=8):
    x0,y0,x1,y1=geom.bounds
    c0=max(0,int((x0-pad-T.c)/T.a)); c1=min(W,int((x1+pad-T.c)/T.a)+1); r0=max(0,int((T.f-(y1+pad))/T.a)); r1=min(H,int((T.f-(y0-pad))/T.a)+1)
    if c1<=c0 or r1<=r0: return None
    from rasterio.transform import Affine
    Tw=Affine(T.a,0,T.c+c0*T.a,0,T.e,T.f+r0*T.e)
    m=rasterize([(geom,1)],out_shape=(r1-r0,c1-c0),transform=Tw).astype(bool)
    return arr[r0:r1,c0:c1],m,Tw
def features(R,prob,seg_score=None,pmax=None):
    sb,sd,si,spos=street_info(R.centroid); L,Wd,ori=mrr(R)
    inner=R.buffer(-0.7); ring=R.buffer(4).difference(R.buffer(1.0))
    w=win_stats(R.buffer(5),PH)
    if w is None: return None
    a,_,Tw=w
    def mk(g): 
        return rasterize([(g,1)],out_shape=a.shape,transform=Tw).astype(bool) if not g.is_empty else np.zeros(a.shape,bool)
    mi=mk(inner if not inner.is_empty else R); mr=mk(ring); mb=mk(R.exterior.buffer(0.8))
    if mi.sum()<3 or mr.sum()<5: return None
    pa=win_stats(R.buffer(5),prob)[0]; ga=win_stats(R.buffer(5),GM)[0]
    vin=a[mi]; vr=a[mr]
    f=dict(p_in=float(np.nanmean(pa[mi])),p_ring=float(np.nanmean(pa[mr])),p_q75=float(np.nanpercentile(pa[mi],75)),
           area=R.area,L=L,Wd=Wd,aspect=L/max(Wd,.1),
           c_mean=float(vin.mean()-vr.mean()),c_abs=float(abs(vin.mean()-vr.mean())/(vr.std()+5)),
           in_std=float(vin.std()),dark_ring=float((vr<np.percentile(a,15)).mean()),bright_in=float((vin>np.percentile(a,80)).mean()),
           edge=float(ga[mb].mean()/(ga.mean()+1e-3)),dist_st=sd,dev=abs(((ori-sb)+45)%90-45))
    if seg_score is not None: f['seg_score']=seg_score; f['seg_pmax']=pmax
    return f,si,spos,sd
def add_neigh(items):
    """neighbour support: candidates on same street centreline, similar setback, within 30 m along street"""
    from collections import defaultdict
    by=defaultdict(list)
    for k,it in enumerate(items): by[it['si']].append(k)
    for si,ks in by.items():
        for k in ks:
            it=items[k]; n=0
            for j in ks:
                if j==k: continue
                o=items[j]
                if abs(o['spos']-it['spos'])<30 and abs(o['sd']-it['sd'])<8 and o['f']['p_in']>0.5: n+=1
            it['f']['neigh']=n
FEATS=['p_in','p_ring','p_q75','area','L','Wd','aspect','c_mean','c_abs','in_std','dark_ring','bright_in','edge','dist_st','dev','seg_score','seg_pmax','neigh']
