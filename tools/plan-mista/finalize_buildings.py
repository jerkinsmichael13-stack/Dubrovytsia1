import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
from objfeat import *
import csv, json
from shapely.ops import unary_union
from collections import Counter
B=pickle.load(open(OUT+'work/buildings.pkl','rb'))
prob=np.load(OUT+'work/prob.npy').astype(np.float32)
clf=pickle.load(open(OUT+'work/objclf.pkl','rb'))['clf']
zones=list(csv.DictReader(open(OUT+'merged_zones.csv'))); zone_of={i:z['zone'] for z in zones for i in z['ids'].split()}
own=[(p,g) for p,g in B if not p['merged_mass'] and 'not_a_building' not in p['flags']]
mer=[(p,g) for p,g in B if p['merged_mass']]
log=Counter()
# --- 1. candidates inside merged masses
items=[]
for p,g in mer:
    region=rasterize([(g.buffer(1),1)],out_shape=(H,W),transform=T)
    if not region.any(): continue
    rr=np.where(region.any(1))[0]; cc=np.where(region.any(0))[0]
    sub=np.zeros_like(prob); r0,r1,c0,c1=max(0,rr.min()-10),rr.max()+11,max(0,cc.min()-10),cc.max()+11; sub[r0:r1,c0:c1]=prob[r0:r1,c0:c1]
    for c in segment(sub,region,0.45):
        if not g.buffer(1).contains(c['seg'].centroid): continue
        R,theta,sb=to_rect(c['seg']); R=R.intersection(g.buffer(2))
        if R.is_empty: continue
        if R.geom_type!='Polygon': R=max(R.geoms,key=lambda q:q.area)
        r=features(R,prob,c['score'],c['pmax'])
        if r is None: continue
        f,si,spos,sd=r
        conf0='висока' if c['score']>=0.75 and 25<=R.area<=300 else ('середня' if c['score']>=0.62 else 'низька')
        items.append(dict(R=R,f=f,si=si,spos=spos,sd=sd,mass=p['id'],zone=zone_of.get(p['id'],''),conf0=conf0,origin='виявлено'))
add_neigh(items)
X=np.array([[it['f'][k] for k in FEATS] for it in items]); pp=clf.predict_proba(X)[:,1]
for it,q in zip(items,pp): it['p2']=float(q)
def accept(it):
    f=it['f']
    if it['R'].area<18 or f['Wd']<3.0: return False
    if it['conf0']=='висока': return it['p2']>=0.5
    if it['conf0']=='середня': return it['p2']>=0.7 and (f['neigh']>=1 or f['dist_st']<25)
    return it['p2']>=0.85
for it in items: log[(it['conf0'],'кандидат')]+=1
kept=[]
for it in sorted(items,key=lambda i:-i['p2']):
    if not accept(it): log[(it['conf0'],'відкинуто')]+=1; continue
    if any(it['R'].intersection(k['R']).area>0.25*min(it['R'].area,k['R'].area) for k in kept): log[(it['conf0'],'перекриття')]+=1; continue
    kept.append(it); log[(it['conf0'],'залишено')]+=1
# --- 2. frontage fill: regular windows along streets crossing merged masses
massU=unary_union([g for p,g in mer])
own_rel=[]
for p,g in own:
    sb,sd,si,spos=street_info(g.centroid); L,Wd,ori=mrr(g); d=abs(((ori-sb)+90)%180-90)
    if sd<45: own_rel.append((sd,L,Wd,d))
own_rel=np.array(own_rel)
setback=np.median(own_rel[:,0]); gable=(own_rel[:,3]>45).mean()
Lm,Wm=np.median(own_rel[:,1]),np.median(own_rel[:,2])
print(f'typical: setback {setback:.1f} m, size {Lm:.1f}x{Wm:.1f}, share long side across street {gable:.2f}')
added=[]
from shapely.geometry import LineString as LS
for L in CLs:
    if not L.intersects(massU.buffer(setback+5)): continue
    n=int(L.length//2)
    for side in (-1,1):
        cand=[]
        for k in range(3,n-2):
            d=k*2.0; a=L.interpolate(d-2); b=L.interpolate(d+2); c=L.interpolate(d)
            v=np.array(b.coords[0])-np.array(a.coords[0]); v/=np.linalg.norm(v)+1e-9; nrm=np.array([-v[1],v[0]])*side
            ctr=np.array(c.coords[0])+nrm*setback
            if not massU.contains(Point(ctr)): continue
            th=bearing((0,0),v)
            # long side across the street (gable to street) if that is typical
            along,across=(Wm,Lm) if gable>0.5 else (Lm,Wm)
            R=Polygon([(-across/2,-along/2),(across/2,-along/2),(across/2,along/2),(-across/2,along/2)])
            R=affinity.translate(affinity.rotate(R,-th,origin=(0,0)),*ctr)
            if any(R.intersects(q['R'].buffer(1.5)) for q in kept+added): continue
            r=features(R,prob,None,None)
            if r is None: continue
            f,si,spos,sd=r; f['seg_score']=f['p_in']; f['seg_pmax']=f['p_q75']; f['neigh']=1
            q=clf.predict_proba(np.array([[f[kk] for kk in FEATS]]))[0,1]
            cand.append((d,q,R,f))
        # non-maximum suppression along street, strict thresholds (photo must support it)
        cand.sort(key=lambda t:-t[1]); used=[]
        for d,q,R,f in cand:
            if q<0.8 or f['p_in']<0.6: break
            if any(abs(d-u)<max(Lm,Wm)*0.9 for u in used): continue
            if any(R.intersects(o['R'].buffer(1.0)) for o in kept+added): continue
            used.append(d); added.append(dict(R=R,f=f,p2=float(q),conf0='—',origin='вставлено вздовж вулиці',mass='',zone=''))
log[('вздовж вулиці','додано')]=len(added)
for a_ in added:
    for p,g in mer:
        if g.contains(a_['R'].centroid): a_['mass']=p['id']; a_['zone']=zone_of.get(p['id'],''); break
# --- 3. small masses with <=1 detection -> keep owner's shape as one large building
det_by_mass=Counter(k['mass'] for k in kept+added)
big_keep=[]
for p,g in mer:
    if g.area<=650 and det_by_mass[p['id']]<=1:
        big_keep.append((p,g)); log[('мала маса','лишено як одна будівля')]+=1
        kept=[k for k in kept if k['mass']!=p['id']]; added=[k for k in added if k['mass']!=p['id']]
pickle.dump(dict(kept=kept,added=added,big_keep=big_keep,own=own,mer=mer),open(OUT+'work/final_build_stage1.pkl','wb'))
for k,v in sorted(log.items()): print(k,v)
print('kept',len(kept),'added',len(added),'big_keep',len(big_keep))
