import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
from objfeat import *
from shapely.ops import unary_union
from sklearn.ensemble import GradientBoostingClassifier
B=pickle.load(open(OUT+'work/buildings.pkl','rb'))
oof=np.load(OUT+'work/prob_oof.npy').astype(np.float32); oof=np.nan_to_num(oof,nan=0)
blk=np.load(OUT+'work/blk.npy')
gt=[g for p,g in B if not p['merged_mass'] and 'not_a_building' not in p['flags']]
merged=unary_union([g for p,g in B if p['merged_mass']])
zone=unary_union([g.buffer(20) for g in gt]).difference(merged.buffer(10))
region=rasterize([(zone,1)],out_shape=(H,W),transform=T)
cands=segment(oof,region,0.45)
gtree=STRtree(gt); items=[]
for c in cands:
    R,theta,sb=to_rect(c['seg'])
    r=features(R,oof,c['score'],c['pmax'])
    if r is None: continue
    f,si,spos,sd=r
    cpt=R.centroid
    js=[j for j in gtree.query(R) if gt[j].buffer(2).contains(cpt) or R.intersection(gt[j]).area>0.3*min(R.area,gt[j].area)]
    row=int((T.f-cpt.y)/T.a); b=int(blk[min(max(row,0),H-1),0])
    items.append(dict(R=R,f=f,si=si,spos=spos,sd=sd,y=1 if js else 0,blk=b))
add_neigh(items)
X=np.array([[it['f'][k] for k in FEATS] for it in items]); y=np.array([it['y'] for it in items]); bl=np.array([it['blk'] for it in items])
print('candidates',len(y),'pos',y.sum())
oofp=np.zeros(len(y))
for b in range(4):
    m=bl==b; clf=GradientBoostingClassifier(n_estimators=200,max_depth=3,learning_rate=0.05,subsample=0.8,random_state=0).fit(X[~m],y[~m]); oofp[m]=clf.predict_proba(X[m])[:,1]
for t in [0.4,0.5,0.55,0.6,0.65,0.7,0.8]:
    k=oofp>=t; print(t,'kept',k.sum(),'precision',round(y[k].mean(),3),'recall(of cand pos)',round(y[k].sum()/y.sum(),3))
# baseline: seg score only
for t in [0.6,0.7,0.75,0.8]:
    pass
clf=GradientBoostingClassifier(n_estimators=200,max_depth=3,learning_rate=0.05,subsample=0.8,random_state=0).fit(X,y)
imp=sorted(zip(clf.feature_importances_,FEATS),reverse=True); print([ (n,round(v,3)) for v,n in imp[:8]])
pickle.dump(dict(clf=clf,oofp=oofp,y=y),open(OUT+'work/objclf.pkl','wb'))
