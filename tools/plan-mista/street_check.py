import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
from objfeat import *
import csv
from shapely.ops import unary_union
O=pickle.load(open(OUT+'work/osm_utm.pkl','rb'))
osm=[(o['tags'].get('name',''),LineString(g)) for o in O if 'highway' in o['tags'] and o['tags']['highway'] not in('footway','path','steps','cycleway','service','track') for g in o['geoms'] if len(g)>1]
R=T.a
rows=[]
for k,c in enumerate(CL):
    L=LineString(c['utm'])
    if L.length<60: continue
    offs=[];offo=[];w=[]
    for u in np.arange(10,L.length-10,10):
        p=np.array(L.interpolate(u).coords[0]); a=np.array(L.interpolate(u-3).coords[0]); b=np.array(L.interpolate(u+3).coords[0])
        t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]])
        vs=np.arange(-20,20.01,R); us=np.arange(-6,6.01,R)
        X=p[0]+n[0]*vs[:,None]+t[0]*us[None,:]; Y=p[1]+n[1]*vs[:,None]+t[1]*us[None,:]
        mx=((X-T.c)/T.a-0.5).astype(np.float32); my=((T.f-Y)/T.a-0.5).astype(np.float32)
        prof=cv2.remap(PH,mx,my,cv2.INTER_LINEAR,borderValue=np.nan)
        if np.isnan(prof).any(): continue
        pr=prof.mean(1); pr=cv2.GaussianBlur(pr.reshape(-1,1),(1,0),2).ravel() if False else np.convolve(pr,np.ones(7)/7,'same')
        i=np.argmax(pr[7:-7])+7
        # bright band: peak must be clearly above surroundings
        if pr[i]-np.median(pr)<12: continue
        offs.append(vs[i])
        # OSM offset: nearest OSM line crossing the normal within 25 m
        nl=LineString([p-n*25,p+n*25]); best=None
        for nm,ol in osm:
            x=nl.intersection(ol)
            if x.is_empty or x.geom_type!='Point': continue
            d=np.dot(np.array(x.coords[0])-p,n)
            if best is None or abs(d)<abs(best): best=d
        if best is not None: offo.append(best)
    if len(offs)<3: continue
    rows.append(dict(id=f'cl{k}',kind=c['kind'],src=c['src_id'],label=c['plan_label'],len=round(L.length),n_photo=len(offs),photo_off_med=round(float(np.median(offs)),1),photo_off_mad=round(float(np.median(np.abs(np.array(offs)-np.median(offs)))),1),n_osm=len(offo),osm_off_med=round(float(np.median(offo)),1) if offo else '',osm_off_mad=round(float(np.median(np.abs(np.array(offo)-np.median(offo)))),1) if offo else ''))
with open(OUT+'work/street_check.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r['kind']=='street': print(r)
