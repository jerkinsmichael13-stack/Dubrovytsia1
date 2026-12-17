import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, csv, numpy as np, rasterio, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from shapely.geometry import box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import v3_render as VR
OUT='/home/claude/plan-mista/'
M=VR.M; P=VR.P
B=[b['g'] for b in M['buildings']]; tr=STRtree(B); SUn=M['SUn']; SU=M['SU']
prob=np.load(OUT+'work/prob.npy').astype(np.float32); PMt=pickle.load(open(OUT+'work/prob_meta.pkl','rb'))
allb=unary_union(B); x0,y0,x1,y1=allb.bounds
S=150; rows=[]; sq=[]
for i,x in enumerate(np.arange(np.floor(x0/S)*S,x1,S)):
    for j,y in enumerate(np.arange(np.floor(y0/S)*S,y1,S)):
        bx=box(x,y,x+S,y+S); idx=[k for k in tr.query(bx) if bx.contains(B[k].centroid)]
        if not idx: continue
        sid=f"{chr(65+i)}{j+1:02d}"
        ov_st=sum(1 for k in idx if B[k].intersects(SU))
        ov_bb=sum(1 for k in idx for m in tr.query(B[k]) if m>k and B[k].intersection(B[m]).area>0.1)
        orig=sum(1 for k in idx if M['buildings'][k]['origin'].startswith('план'))
        rows.append(dict(square=sid,x0=int(x),y0=int(y),buildings=len(idx),owner=orig,photo=len(idx)-orig,overlap_street=ov_st,overlap_buildings=ov_bb,parcel_lines=sum(1 for l in P['parcel_lines'] if l.intersects(bx))))
        sq.append((sid,x,y))
with open(OUT+'v3/audit_squares.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows),'squares; overlaps street',sum(r['overlap_street'] for r in rows),'bb',sum(r['overlap_buildings'] for r in rows))
if len(sys.argv)>1:
    import os; os.makedirs(OUT+'v3/audit',exist_ok=True)
    ds=rasterio.open(OUT+'photo_georef.tif')
    for k in range(0,len(sq),6):
        grp=sq[k:k+6]; fig,axs=plt.subplots(3,4,figsize=(20,15),dpi=60)
        for ax in axs.ravel(): ax.axis('off')
        for n,(sid,x,y) in enumerate(grp):
            a=ds.read(1,window=from_bounds(x,y,x+S,y+S,ds.transform),boundless=True)
            A=axs[n//2][(n%2)*2]; A.imshow(a,cmap='gray',extent=(x,x+S,y,y+S)); A.set_title(sid,fontsize=12); A.axis('on'); A.set_xticks([]); A.set_yticks([])
            R_=axs[n//2][(n%2)*2+1]; R_.axis('on'); VR.render(R_,x,y,x+S,y+S)
        plt.tight_layout(); plt.savefig(OUT+f'v3/audit/sheet_{k//6+1:02d}.jpg'); plt.close()
    print('sheets',(len(sq)+5)//6)
