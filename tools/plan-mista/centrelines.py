import sys; sys.path.insert(0,'/home/claude/plan-mista/scripts')
import pickle, numpy as np
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
from scipy import ndimage
from skan import Skeleton, summarize
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
G=pickle.load(open('/home/claude/plan-mista/work/feats_geo.pkl','rb'))
RES=4.0
out=[]
for layer,kind,minspur in [('Вулиці','street',6.0),('Польові дороги і дороги','road',6.0)]:
    fs=[g for g in G if g['layer']==layer]
    W,H=int(2205*RES),int(2118*RES)
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    polys=[]
    for g in fs:
        for r,c in zip(g['rings_svg'],g['closed']):
            if c and len(r)>2:
                d.polygon([tuple(p) for p in r*RES],fill=255)
                pg=Polygon(r).buffer(0); polys.append((g,pg))
    m=ndimage.binary_closing(np.array(im)>0,iterations=2)
    m=ndimage.binary_opening(m,iterations=1)
    sk=skeletonize(m)
    # prune spurs iteratively
    for it in range(3):
        S=Skeleton(sk); df=summarize(S,separator='_')
        rm=df[(df['branch_type']==1)&(df['branch_distance']<minspur*RES)]
        if len(rm)==0: break
        for i in rm.index:
            for (y,x) in S.path_coordinates(i)[1:-1] if len(S.path_coordinates(i))>2 else []: sk[int(y),int(x)]=False
            pc=S.path_coordinates(i); 
            # remove endpoint side
            deg=[S.degrees[S.path(i)[0]],S.degrees[S.path(i)[-1]]]
            end=pc[0] if deg[0]==1 else pc[-1]; sk[int(end[0]),int(end[1])]=False
        sk=skeletonize(sk)
    S=Skeleton(sk)
    for i in range(S.n_paths):
        pc=S.path_coordinates(i)[:,::-1]/RES
        if len(pc)<3: continue
        ls=LineString(pc).simplify(0.4)
        if ls.length<3: continue
        # assign polygon
        best=None;bl=0
        for g,pg in polys:
            l=ls.intersection(pg).length
            if l>bl: bl,best=l,g
        out.append(dict(kind=kind,svg=np.array(ls.segmentize(2.0).coords),src_id=best['id'] if best else None,plan_label=(best['label'] if best and best['label'] and best['label']!=best['id'] else None)))
    print(layer,len(out))
import model
f=model.build('tps',0.03)
for o in out: o['utm']=f(o['svg'])
pickle.dump(out,open('/home/claude/plan-mista/work/centrelines.pkl','wb'))
