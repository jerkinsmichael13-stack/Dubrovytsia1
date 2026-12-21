import cairo, numpy as np, rasterio, cv2
from rasterio.windows import from_bounds
from lib import *
PH=rasterio.open('/home/claude/plan-mista/photo_georef.tif')
def photo_crop(x0,y0,x1,y1,ppm):
    # local coords (x right, y down) -> UTM
    E0,E1=X0+x0,X0+x1; N1,N0=Y1-y0,Y1-y1
    w=from_bounds(E0,N0,E1,N1,PH.transform)
    a=PH.read(1,window=w,boundless=True,fill_value=255)
    return cv2.resize(a,(int((x1-x0)*ppm),int((y1-y0)*ppm)),interpolation=cv2.INTER_LINEAR)
def loc(g): # metres UTM -> local
    return shapely.transform(g, lambda c: np.column_stack([c[:,0]-X0, Y1-c[:,1]]))
def draw(D,box,out,ppm=4,photo=1.0,layers=None,extra=None):
    x0,y0,x1,y1=box; W,H=int((x1-x0)*ppm),int((y1-y0)*ppm)
    S=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(S)
    c.set_source_rgb(.96,.93,.87); c.paint()
    if photo:
        a=photo_crop(x0,y0,x1,y1,ppm).astype(np.float32)
        rgb=np.dstack([a,a,a]); rgb=(rgb*photo+np.array([245,238,222])*(1-photo)).astype(np.uint8)
        buf=np.zeros((H,W,4),np.uint8); buf[...,0]=rgb[...,2]; buf[...,1]=rgb[...,1]; buf[...,2]=rgb[...,0]
        img=cairo.ImageSurface.create_for_data(memoryview(np.ascontiguousarray(buf)),cairo.FORMAT_RGB24,W,H)
        c.set_source_surface(img,0,0); c.paint()
    def path(g):
        for p in getattr(g,'geoms',[g]):
            if p.geom_type not in ('Polygon',):
                if p.geom_type in ('LineString',):
                    cs=np.array(p.coords); c.move_to((cs[0,0]-x0)*ppm,(cs[0,1]-y0)*ppm)
                    for q in cs[1:]: c.line_to((q[0]-x0)*ppm,(q[1]-y0)*ppm)
                continue
            for r in [p.exterior]+list(p.interiors):
                cs=np.array(r.coords); c.move_to((cs[0,0]-x0)*ppm,(cs[0,1]-y0)*ppm)
                for q in cs[1:]: c.line_to((q[0]-x0)*ppm,(q[1]-y0)*ppm)
                c.close_path()
    from shapely.geometry import box as sbox
    B=sbox(x0-50,y0-50,x1+50,y1+50)
    def feats(key):
        v=D.get(key)
        if v is None: return []
        if v.get('type')=='FeatureCollection': return [(f,loc(to_m(f['geometry']))) for f in v['features']]
        return [({},loc(to_m(v)))]
    L=layers if layers is not None else [('streets',None,(.3,.2,.1),1.5),('plots',None,(0,.5,1),1.2),('parcels',None,(0,.7,.9),0.8),('gardens',None,(0,.7,0),1.2),('masses',None,(.6,0,.8),1.2),('market',None,(1,.5,0),2),('park',None,(0,.6,0),2),('halls',None,(1,.8,0),2),('buildings',None,(1,0,0),1.5)]
    for key,fill,stroke,lw in L:
        for f,g in feats(key):
            if not g.intersects(B): continue
            g=g.intersection(B); path(g)
            c.set_source_rgba(*stroke,0.95); c.set_line_width(lw); c.stroke()
    if extra: extra(c,x0,y0,ppm)
    S.write_to_png(out)
