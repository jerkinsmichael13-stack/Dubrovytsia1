import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import numpy as np, cv2, model, photo_map as pm, rasterio, json
from rasterio.transform import from_origin
from rasterio.enums import Resampling
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
OUT='/home/claude/plan-mista/'
f=model.build('tps',0.03); fi=model.build_inverse(f,margin=150,n=60)
# check inverse
P=np.random.rand(500,2)*[2204,2117]; print('inverse err (mm) max',np.abs(fi(f(P))-P).max())
# extent = forward of plan border
b=np.r_[np.c_[np.linspace(0,2204,200),np.zeros(200)],np.c_[np.full(200,2204),np.linspace(0,2117,200)],np.c_[np.linspace(0,2204,200),np.full(200,2117)],np.c_[np.zeros(200),np.linspace(0,2117,200)]]
U=f(b); e0,n0=np.floor(U.min(0)); e1,n1=np.ceil(U.max(0))
RES=float(sys.argv[1]) if len(sys.argv)>1 else 0.7
e0=np.floor(e0/10)*10; n1=np.ceil(n1/10)*10
Wd=int(np.ceil((e1-e0)/RES)); Hd=int(np.ceil((n1-n0)/RES)); print('out',Wd,Hd)
# coarse map grid
st=16
gx=e0+(np.arange(0,Wd+st,st)+0.5)*RES; gy=n1-(np.arange(0,Hd+st,st)+0.5)*RES
GX,GY=np.meshgrid(gx,gy); pl=fi(np.c_[GX.ravel(),GY.ravel()]); uv=pm.plan_to_jpg(pl)
mu=uv[:,0].reshape(GX.shape).astype(np.float32); mv=uv[:,1].reshape(GX.shape).astype(np.float32)
px=pl[:,0].reshape(GX.shape).astype(np.float32); py=pl[:,1].reshape(GX.shape).astype(np.float32)
_jx=(np.arange(Wd)/st).astype(np.float32); _iy=(np.arange(Hd)/st).astype(np.float32)
_MX,_MY=np.meshgrid(_jx,_iy)
def up(a): return cv2.remap(a,_MX,_MY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# note: coarse node k corresponds to pixel k*st -> resize aligns nodes at pixel centres approx (error < 1px since maps smooth)
mu,mv,px,py=up(mu),up(mv),up(px),up(py)
img=np.array(Image.open('/mnt/user-data/uploads/Аерофотознімки Дубровиця/GX140-A SK frame 111 (2).jpg'))
print('photo',img.shape)
out=np.zeros((Hd,Wd),np.uint8)
for r0 in range(0,Hd,2048):
    r1=min(Hd,r0+2048)
    out[r0:r1]=cv2.remap(img,mu[r0:r1],mv[r0:r1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
valid=(px>=0.32)&(px<=2204.5)&(py>=-0.13)&(py<=2116.8)
out[~valid]=0
out[(out==0)&valid]=1
tr=from_origin(e0,n1,RES,RES)
prof=dict(driver='GTiff',width=Wd,height=Hd,count=1,dtype='uint8',crs='EPSG:32635',transform=tr,tiled=True,blockxsize=512,blockysize=512,compress='JPEG',jpeg_quality=85,nodata=None)
with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True):
    with rasterio.open(OUT+'photo_georef.tif','w',**prof) as ds:
        ds.write(out,1); ds.write_mask((valid*255).astype(np.uint8))
        ds.build_overviews([2,4,8,16],Resampling.average); ds.update_tags(ns='rio_overview',resampling='average')
        ds.update_tags(SOURCE='GX140-A SK frame 111 (2).jpg, georeferenced via plan control points (TPS)',CRS='EPSG:32635')
# preview jpg
sm=cv2.resize(out,(Wd//6,Hd//6),interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+'previews/photo_georef_preview.jpg',sm,[cv2.IMWRITE_JPEG_QUALITY,85])
# Inkscape version (north-up, 1.0 m/px)
R2=1.0; ink=cv2.resize(out,(int(Wd*RES/R2),int(Hd*RES/R2)),interpolation=cv2.INTER_AREA)
cv2.imwrite(OUT+'photo_georef_inkscape.jpg',ink,[cv2.IMWRITE_JPEG_QUALITY,88])
E0,N0=466000.0,5716500.0
meta=dict(utm_left=e0,utm_top=n1,res=RES,width_px=Wd,height_px=Hd,
          inkscape=dict(file='photo_georef_inkscape.jpg',x=round(e0-E0,3),y=round(N0-n1,3),width=round(Wd*RES,3),height=round(Hd*RES,3)))
json.dump(meta,open(OUT+'work/photo_georef_meta.json','w'),indent=1); print(meta)
