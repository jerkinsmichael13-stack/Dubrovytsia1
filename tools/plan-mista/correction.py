"""Local correction field: plan streets agree with the photo but sit 5-20 m off today's streets of the same grid (photo distortion left by the TPS).
Build displacement constraints from street-normal offsets to OSM (only consistent segments) + control-point residuals, fit a smooth TPS field."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, csv, numpy as np, model
from shapely.geometry import LineString, Point
from scipy.interpolate import RBFInterpolator
OUT='/home/claude/plan-mista/'
CL=pickle.load(open(OUT+'work/centrelines.pkl','rb')); O=pickle.load(open(OUT+'work/osm_utm.pkl','rb'))
chk={r['id']:r for r in csv.DictReader(open(OUT+'work/street_check.csv'))}
osm=[LineString(g) for o in O if 'highway' in o['tags'] and o['tags']['highway'] not in('footway','path','steps','cycleway','service','track') for g in o['geoms'] if len(g)>1]
P=[];Dv=[];src=[]
for k,c in enumerate(CL):
    r=chk.get(f'cl{k}')
    if not r or r['kind']!='street' or r['osm_off_med']=='' : continue
    if int(r['n_osm'])<5 or float(r['osm_off_mad'])>3.5 or abs(float(r['osm_off_med']))>25: continue
    L=LineString(c['utm'])
    for u in np.arange(15,L.length-15,40):
        p=np.array(L.interpolate(u).coords[0]); a=np.array(L.interpolate(u-3).coords[0]); b=np.array(L.interpolate(u+3).coords[0])
        t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]])
        nl=LineString([p-n*25,p+n*25]); best=None
        for ol in osm:
            x=nl.intersection(ol)
            if x.is_empty or x.geom_type!='Point': continue
            d=np.dot(np.array(x.coords[0])-p,n)
            if best is None or abs(d)<abs(best): best=d
        if best is None or abs(best-float(r['osm_off_med']))>6: continue
        P.append(p); Dv.append(n*best); src.append(f'cl{k}')
S,D,rows=model.load(); f=model.build('tps',0.03); cp=f(S)
Q=np.array([r['quality'] for r in rows])
for i in range(len(S)):
    if Q[i] in('A','B'): P.append(cp[i]); Dv.append(D[i]-cp[i]); src.append(rows[i]['id'])
P=np.array(P); Dv=np.array(Dv); src=np.array(src)
print('constraints',len(P),'street samples',sum(s.startswith('cl') for s in src))
c0=P.mean(0)
def fit(P,Dv,sm): return RBFInterpolator((P-c0)/1000,Dv,kernel='thin_plate_spline',smoothing=sm,degree=1)
# leave-one-street-out validation of the normal offset
ids=sorted(set(s for s in src if s.startswith('cl')))
for sm in [0.3,1,3,10]:
    err=[];base=[]
    for sid in ids:
        m=src!=sid; g=fit(P[m],Dv[m],sm); pr=g((P[~m]-c0)/1000)
        err+=list(np.linalg.norm(pr-Dv[~m],axis=1)); base+=list(np.linalg.norm(Dv[~m],axis=1))
    print(f'smoothing {sm}: hold-out-street residual median {np.median(err):.1f} m, RMS {np.sqrt(np.mean(np.square(err))):.1f} (without correction: median {np.median(base):.1f}, RMS {np.sqrt(np.mean(np.square(base))):.1f})')
