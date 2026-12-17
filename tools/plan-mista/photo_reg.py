import pickle, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, signal
F=pickle.load(open('/home/claude/plan-mista/work/feats.pkl','rb'))
ph=np.array(Image.open('/home/claude/plan-mista/work/photo_small_rot.png')).astype(float)
# local contrast: dark features
bg=ndimage.uniform_filter(ph,25); d=np.clip(bg-ph,0,None); d=d/ (d.std()+1e-6)
def plan_mask(s,rot,W,H):
    th=np.radians(rot); R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])
    im=Image.new('L',(W,H),0); dr=ImageDraw.Draw(im)
    for f in F:
        if f['layer']=='Будинки':
            for q in f['rings']:
                P=(q@R.T)*s; dr.polygon([tuple(p) for p in P+[W/2-1100*s,H/2-1058*s]],fill=255)
    return np.array(im).astype(float)/255
best=None
for s in np.arange(0.40,0.56,0.01):
    for rot in np.arange(-6,6.1,1.0):
        W=H=int(2300*s)+40
        m=plan_mask(s,rot,W,H); m=m-m.mean()
        c=signal.fftconvolve(d,m[::-1,::-1],mode='valid')
        i=np.unravel_index(c.argmax(),c.shape); v=c[i]/np.sqrt((m**2).sum())
        if best is None or v>best[0]: best=(v,s,rot,i)
    print(round(s,2),best)
v,s,rot,(iy,ix)=best
W=H=int(2300*s)+40
# plan point (x,y) -> photo_rot px: R p *s + [ix+W/2-1100s, iy+H/2-1058s]
print('best',best,'offset',ix+W/2-1100*s, iy+H/2-1058*s)
pickle.dump(dict(s=s,rot=rot,ox=ix+W/2-1100*s,oy=iy+H/2-1058*s),open('/home/claude/plan-mista/work/photo_coarse.pkl','wb'))
