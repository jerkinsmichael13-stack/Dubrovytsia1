"""Template matching along street frontages: templates learned from owner-traced houses (street-aligned strips), threshold calibrated on the owner's zone."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
from objfeat import *
from shapely.ops import unary_union
from collections import defaultdict
B=pickle.load(open(OUT+'work/buildings.pkl','rb'))
own=[g for p,g in B if not p['merged_mass'] and 'not_a_building' not in p['flags']]
mer=unary_union([g for p,g in B if p['merged_mass']])
gtzone=unary_union([g.buffer(20) for g in own]).difference(mer.buffer(10))
R=T.a; VMAX=36.0
def strip(L,side):
    n=int(L.length/R); us=np.arange(n)*R
    P=np.array([L.interpolate(u).coords[0] for u in us])
    tg=np.gradient(P,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9
    nr=np.c_[-tg[:,1],tg[:,0]]*side
    vs=np.arange(int(VMAX/R))*R
    X=P[None,:,0]+nr[None,:,0]*vs[:,None]; Y=P[None,:,1]+nr[None,:,1]*vs[:,None]
    mx=((X-T.c)/T.a-0.5).astype(np.float32); my=((T.f-Y)/T.a-0.5).astype(np.float32)
    img=cv2.remap(PH,mx,my,cv2.INTER_LINEAR,borderValue=np.nan)
    return img,P,tg,nr,vs,us
def oclass(L):
    a=np.array(L.coords); b=bearing(a[0],a[-1]); return 0 if (b<45 or b>=135) else 1
TS=24.0; th=int(TS/R)//2*2+1
# --- learn templates from owner's houses
tmpl=defaultdict(list); dims=defaultdict(list); setb=defaultdict(list)
for i,L in enumerate(CLs):
    if L.length<40: continue
    for side in (-1,1):
        img,P,tg,nr,vs,us=strip(L,side)
        for g in own:
            c=np.array(g.centroid.coords[0])
            if L.distance(g.centroid)>32: continue
            u=L.project(g.centroid); k=int(u/R)
            if k<th or k>len(us)-th: continue
            v=np.dot(c-P[k],nr[k])
            if v<3 or v>VMAX-TS/2: continue
            iv=int(v/R)
            if iv<th//2: continue
            patch=img[max(0,iv-th//2):iv+th//2+1, k-th//2:k+th//2+1]
            if patch.shape!=(th,th) or np.isnan(patch).any(): continue
            Lg,Wg,ori=mrr(g); sb=bearing(*[L.interpolate(max(0,u-5)).coords[0],L.interpolate(min(L.length,u+5)).coords[0]])
            gable=abs(((ori-sb)+90)%180-90)>45
            key=(oclass(L),side,gable)
            tmpl[key].append((patch-patch.mean())/(patch.std()+1e-3)); dims[key].append((Lg,Wg)); setb[key].append(v)
T_=[]
for k,v in tmpl.items():
    if len(v)>=15:
        T_.append(dict(key=k,t=np.mean(v,0).astype(np.float32),n=len(v),L=float(np.median([d[0] for d in dims[k]])),W=float(np.median([d[1] for d in dims[k]])),v=(np.percentile(setb[k],10),np.percentile(setb[k],90))))
        print(k,len(v),'dims',round(T_[-1]['L'],1),round(T_[-1]['W'],1),'setback',np.round(T_[-1]['v'],1))
pickle.dump(T_,open(OUT+'work/templates.pkl','wb'))
def detect(L,side,thr,area_poly):
    img,P,tg,nr,vs,us=strip(L,side); oc=oclass(L); res=[]
    im=np.nan_to_num(img,nan=float(np.nanmean(img)) if np.isfinite(img).any() else 128).astype(np.float32)
    for t in T_:
        if t['key'][0]!=oc or t['key'][1]!=side: continue
        if im.shape[0]<th or im.shape[1]<th: continue
        cc=cv2.matchTemplate(im,t['t'],cv2.TM_CCOEFF_NORMED)  # (nv-th+1, nu-th+1)
        mx=cv2.dilate(cc,np.ones((int(9/R),int(max(t['W'],t['L'])*0.8/R)|1),np.uint8))
        ys,xs=np.where((cc>=thr)&(cc>=mx-1e-6))
        for y,x in zip(ys,xs):
            v=(y+th//2)*R; k=x+th//2
            if not(t['v'][0]-3<=v<=t['v'][1]+3): continue
            c=P[k]+nr[k]*v
            if not area_poly.contains(Point(c)): continue
            gable=t['key'][2]; along,across=(t['W'],t['L']) if gable else (t['L'],t['W'])
            ang=np.degrees(np.arctan2(tg[k,0],tg[k,1]))
            Rr=Polygon([(-across/2,-along/2),(across/2,-along/2),(across/2,along/2),(-across/2,along/2)])
            Rr=affinity.translate(affinity.rotate(Rr,-ang,origin=(0,0)),*c)
            res.append(dict(R=Rr,ncc=float(cc[y,x]),c=c))
    return res
def nms(dets):
    dets.sort(key=lambda d:-d['ncc']); out=[]
    for d in dets:
        if any(d['R'].intersects(o['R'].buffer(0.5)) for o in out): continue
        out.append(d)
    return out
# --- calibrate on owner's zone
allD=[]
for L in CLs:
    if L.length<40 or not L.buffer(30).intersects(gtzone): continue
    for side in (-1,1): allD+=detect(L,side,0.25,gtzone)
allD=nms(allD); otree=STRtree(own)
for d in allD:
    cpt=Point(d['c']); d['hit']=any(own[j].buffer(3).contains(cpt) for j in otree.query(cpt.buffer(3)))
nown=sum(1 for g in own if gtzone.contains(g.centroid))
for thr in [0.3,0.35,0.4,0.45,0.5,0.55,0.6]:
    s=[d for d in allD if d['ncc']>=thr]; h=sum(d['hit'] for d in s)
    print(f'thr {thr}: det {len(s)}, precision {h/max(1,len(s)):.3f}, hits {h} of {nown} owner houses')
pickle.dump(allD,open(OUT+'work/tm_calib.pkl','wb'))
