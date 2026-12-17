# street centrelines from plan street polygons: rasterize -> skeletonize -> graph
import pickle, numpy as np
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
from scipy import ndimage
F=pickle.load(open('/home/claude/plan-mista/work/feats.pkl','rb'))
RES=4.0  # px per mm
W,H=int(2205*RES),int(2118*RES)
img=Image.new('1',(W,H),0); d=ImageDraw.Draw(img)
for f in F:
    if f['layer'] in('Вулиці','Польові дороги і дороги'):
        for r,c in zip(f['rings'],f['closed']):
            if c and len(r)>2: d.polygon([tuple(p) for p in (r*RES)],fill=1)
m=np.array(img)
m=ndimage.binary_closing(m,iterations=2)
sk=skeletonize(m)
nb=ndimage.convolve(sk.astype(int),np.ones((3,3),int),mode='constant')-1
nb[~sk]=0
junc=(nb>=3)&sk; ends=(nb==1)&sk
lab,n=ndimage.label(junc,structure=np.ones((3,3)))
J=np.array(ndimage.center_of_mass(junc,lab,range(1,n+1)))[:,::-1]/RES
np.save('/home/claude/plan-mista/work/plan_junctions.npy',J)
np.save('/home/claude/plan-mista/work/skel.npy',np.argwhere(sk)[:,::-1]/RES)
pickle.dump(dict(sk=sk,RES=RES),open('/home/claude/plan-mista/work/skel.pkl','wb'))
print(n,'junctions')
