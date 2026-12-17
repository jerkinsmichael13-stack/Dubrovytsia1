import pickle, numpy as np, cv2
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
F=pickle.load(open('/home/claude/plan-mista/work/feats.pkl','rb'))
im=Image.open('/mnt/user-data/uploads/Аерофотознімки Дубровиця/GX140-A SK frame 111 (2).jpg'); im.draft('L',(im.size[0]//4,im.size[1]//4)); im=im.convert('L')
print(im.size)
r=np.array(im.rotate(90,expand=True)).astype(np.float32)
r.tofile('/home/claude/plan-mista/work/photo_q_rot.raw'); print('rot q',r.shape)
bg=cv2.blur(r,(41,41)); d=np.clip(bg-r,0,None); d=cv2.GaussianBlur(d,(0,0),1.5)
k=0.94
Wt,Ht=int(2205*k),int(2118*k)
t=Image.new('L',(Wt,Ht),0); dr=ImageDraw.Draw(t)
for f in F:
    if f['layer'] in('Будинки',):
        for q in f['rings']: dr.polygon([tuple(p) for p in q*k],fill=255)
T=cv2.GaussianBlur(np.array(t).astype(np.float32),(0,0),1.5)
for name,motion,warp in [('affine',cv2.MOTION_AFFINE,np.array([[1,0,1419],[0,1,1522.5]],np.float32))]:
    for it in range(1):
        cc,warp=cv2.findTransformECC(T,d,warp,motion,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6),None,5)
    print(name,cc,warp)
# plan mm -> rotated photo (quarter) px : warp @ [k*x, k*y, 1]
A=warp.astype(float).copy(); A[:,:2]*=k
# to full-res rotated: *4 (approx since quarter dims are exact /4?)
print('quarter dims',im.size, 'full', 15088/4, 14602/4)
pickle.dump(dict(A_quarter=A,qsize=im.size),open('/home/claude/plan-mista/work/photo_ecc.pkl','wb'))
