import numpy as np, rasterio, cv2, math, os, json
from pyproj import Transformer
from PIL import Image
OUT='/home/claude/plan-mista/work/tiles/photo'
ds=rasterio.open('/home/claude/plan-mista/photo_georef.tif'); A=ds.read(1); M=ds.read_masks(1); T=ds.transform
tr=Transformer.from_crs(4326,32635,always_xy=True)
b=json.load(open('/home/claude/plan-mista/work/bounds.json'))
(s,w),(n,e)=b
def t2ll(x,y,z):
    N=2**z; lon=x/N*360-180; lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*y/N)))); return lon,lat
def ll2t(lon,lat,z):
    N=2**z; x=(lon+180)/360*N; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*N; return x,y
PYR=[(A,M,1)]
for k in (2,4,8,16):
    a=cv2.resize(A,(A.shape[1]//k,A.shape[0]//k),interpolation=cv2.INTER_AREA); m=cv2.resize(M,(A.shape[1]//k,A.shape[0]//k),interpolation=cv2.INTER_NEAREST); PYR.append((a,m,k))
import shutil; shutil.rmtree(OUT,ignore_errors=True)
tot=0; nb=0
for z in range(13,18):
    x0,y0=ll2t(w,n,z); x1,y1=ll2t(e,s,z)
    for tx in range(int(x0),int(x1)+1):
        for ty in range(int(y0),int(y1)+1):
            px=np.arange(256)+0.5; X,Y=np.meshgrid(tx+px/256,ty+px/256)
            N=2**z; lon=X/N*360-180; lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*Y/N))))
            E_,N_=tr.transform(lon,lat)
            cx=((E_-T.c)/T.a-0.5).astype(np.float32); cy=((T.f-N_)/(-T.e)-0.5).astype(np.float32)
            interp=cv2.INTER_AREA if z<16 else cv2.INTER_LINEAR
            if z<16:
                # downsampled source to avoid aliasing
                f=2**(16-z) if z<16 else 1
            res=156543.03*math.cos(math.radians((s+n)/2))/2**z
            lv=max([p for p in PYR if p[2]*T.a<=res*1.01],key=lambda p:p[2])
            k=lv[2]; img=cv2.remap(lv[0],(cx+0.5)/k-0.5,(cy+0.5)/k-0.5,cv2.INTER_LINEAR,borderValue=0)
            msk=cv2.remap(lv[1],(cx+0.5)/k-0.5,(cy+0.5)/k-0.5,cv2.INTER_NEAREST,borderValue=0)
            if msk.max()==0: continue
            os.makedirs(f'{OUT}/{z}/{tx}',exist_ok=True)
            fn=f'{OUT}/{z}/{tx}/{ty}.webp'
            if msk.min()>0: Image.fromarray(img).convert('RGB').save(fn,'WEBP',quality=80,method=6)
            else: Image.fromarray(np.dstack([img,img,img,msk])).save(fn,'WEBP',quality=80,method=6)
            tot+=os.path.getsize(fn); nb+=1
    print(z,nb,round(tot/1e6,1),'MB',flush=True)
