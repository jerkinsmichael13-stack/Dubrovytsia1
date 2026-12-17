"""v6: list 150 m audit squares that contain anything drawn (buildings, streets, field roads, water edge, bridges, plots)."""
import json, sys, numpy as np, shapely
from shapely.geometry import shape, box
from shapely.ops import unary_union
from pyproj import Transformer
Tu=Transformer.from_crs(4326,32635,always_xy=True); Tw=Transformer.from_crs(32635,4326,always_xy=True)
def _tf(a):
    x,y=Tu.transform(a[:,0],a[:,1]); return np.c_[x,y]
D=json.loads(open(sys.argv[1]).read().split('=',1)[1].rstrip().rstrip(';'))
def U(k): return shapely.make_valid(shapely.transform(shape(D[k]) if 'type' in D[k] and D[k]['type']!='FeatureCollection' else unary_union([shape(f['geometry']) for f in D[k]['features']]),_tf))
frame=U('frame'); x0,y0,x1,y1=frame.bounds; C=150.0
content=unary_union([U('buildings'),U('streets'),U('fieldpaths').buffer(1),U('bridges'),U('plots'),U('religious'),U('masses')])
waterb=U('water').boundary
out=[]
for c in range(int((x1-x0)//C)+1):
    for r in range(int((y1-y0)//C)+1):
        b=box(x0+c*C,y1-(r+1)*C,x0+(c+1)*C,y1-r*C)
        if not b.intersects(frame): continue
        has=b.intersects(content); hw=b.intersects(waterb)
        if has or (hw and '--water' in sys.argv):
            cx,cy=b.centroid.x,b.centroid.y; lon,lat=Tw.transform(cx,cy)
            out.append(dict(name=(chr(65+c) if c<26 else 'A'+chr(65+c-26))+f'{r+1:02d}',col=c,row=r,lat=round(lat,6),lng=round(lon,6),z=18,w=480,h=480,x=cx,y=cy))
json.dump(out,open(sys.argv[2],'w'))
print(len(out))
