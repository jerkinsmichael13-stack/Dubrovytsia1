"""Out-of-fold roof probability for the area of owner-traced houses (4 northing blocks), to train/validate the object-level filter honestly."""
import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
src=open('/home/claude/plan-mista/scripts/split_rf.py').read().split('# ---- spatial CV')[0]
exec(src)
oof=np.full((H,W),np.nan,np.float32)
for b in range(4):
    m_tr_p=pos&(blk!=b); m_tr_n=neg&(blk!=b)
    tr_idx=np.r_[sample(m_tr_p,40000),sample(m_tr_n,80000)]
    y=np.r_[np.ones(min(40000,m_tr_p.sum())),np.zeros(min(80000,m_tr_n.sum()))]
    clf=RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=20,n_jobs=2,random_state=0,class_weight='balanced').fit(X.reshape(-1,nf)[tr_idx],y)
    rsel=np.where(blk==b)[0]; ra,rb=rsel.min(),rsel.max()+1
    for s in range(ra,rb,512):
        e=min(rb,s+512); oof[s:e]=clf.predict_proba(X[s:e].reshape(-1,nf))[:,1].reshape(e-s,W)
    print('block',b,flush=True)
np.save('/home/claude/plan-mista/work/prob_oof.npy',oof.astype(np.float16))
np.save('/home/claude/plan-mista/work/blk.npy',blk.astype(np.int8))
np.save('/home/claude/plan-mista/work/photo_crop.npy',a.astype(np.uint8))
