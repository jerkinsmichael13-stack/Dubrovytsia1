import pickle, numpy as np
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
F=pickle.load(open('/home/claude/plan-mista/work/feats.pkl','rb'))
RES=4
def centreline(fid):
    f=[f for f in F if f['id']==fid][0]; r=f['rings'][0]
    x0,y0=r.min(0)-5; x1,y1=r.max(0)+5
    W,H=int((x1-x0)*RES),int((y1-y0)*RES)
    im=Image.new('1',(W,H),0); ImageDraw.Draw(im).polygon([tuple(p) for p in (r-[x0,y0])*RES],fill=1)
    sk=skeletonize(np.array(im.convert("L"))>0); pts=np.argwhere(sk)[:,::-1]/RES+[x0,y0]
    return pts
for fid in ['bb025','bb028','path5','path4']:
    p=centreline(fid); np.save(f'/home/claude/plan-mista/work/cl_{fid}.npy',p); print(fid,len(p))
f=[f for f in F if f['id'] in('path4','path5')]
for x in f: print(x['id'],x['rings'][0].round(1))
