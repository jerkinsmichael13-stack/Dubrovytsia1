"""Georeference every shape of the plan SVG with the chosen model and write plan_georef.svg + features pickle."""
import sys, copy, pickle, numpy as np, xml.etree.ElementTree as ET
sys.path.insert(0,'/home/claude/plan-mista/scripts')
import model
from svgelements import Matrix, Path, Rect, Ellipse, Circle, Move, Close
SVGNS='http://www.w3.org/2000/svg'; SVG='{%s}'%SVGNS; INKNS='http://www.inkscape.org/namespaces/inkscape'; INK='{%s}'%INKNS
SODI='http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd'
for p,u in [('',SVGNS),('inkscape',INKNS),('sodipodi',SODI),('xlink','http://www.w3.org/1999/xlink')]: ET.register_namespace(p,u)
KIND=sys.argv[1] if len(sys.argv)>1 else 'tps'; SM=float(sys.argv[2]) if len(sys.argv)>2 else 0.1
f=model.build(KIND,SM)
E0,N0=466000.0,5716500.0   # x = E - E0 ; y = N0 - N
def to_svg(P):
    U=f(P); return np.c_[U[:,0]-E0, N0-U[:,1]], U
tree=ET.parse('/tmp/plan.svg'); root=tree.getroot()
def shape_of(e):
    tag=e.tag.replace(SVG,''); a=e.attrib; g=lambda k: float(a.get(k,0))
    if tag=='path': return Path(a['d'])
    if tag=='rect': return Path(Rect(g('x'),g('y'),g('width'),g('height')).segments())
    if tag=='circle': return Path(Circle(g('cx'),g('cy'),g('r')).segments())
    if tag=='ellipse': return Path(Ellipse(g('cx'),g('cy'),g('rx'),g('ry')).segments())
    if tag=='line': return Path(f"M {g('x1')},{g('y1')} L {g('x2')},{g('y2')}")
    if tag in('polyline','polygon'): return Path('M '+a['points']+(' Z' if tag=='polygon' else ''))
    return None
def sample(path, step=0.25, lstep=2.0):
    rings=[];closed=[];cur=[]
    for seg in path:
        if isinstance(seg,Move):
            if len(cur)>1: rings.append(cur); closed.append(False)
            cur=[(seg.end.x,seg.end.y)]
        elif isinstance(seg,Close):
            if cur: rings.append(cur); closed.append(True); cur=[]
        else:
            if not cur: cur=[(seg.start.x,seg.start.y)]
            if seg.__class__.__name__=='Line':
                a=np.array([seg.start.x,seg.start.y]); b=np.array([seg.end.x,seg.end.y]); n=max(1,int(np.linalg.norm(b-a)/lstep))
                for t in np.linspace(0,1,n+1)[1:]: cur.append(tuple(a+(b-a)*t))
            else:
                L=seg.length(error=1e-3); n=max(2,int(L/step)+1)
                for t in np.linspace(0,1,n)[1:]: p=seg.point(t); cur.append((p.x,p.y))
    if len(cur)>1: rings.append(cur); closed.append(False)
    return [np.array(r) for r in rings],closed
feats=[]
GEOM_ATTR={'d','x','y','width','height','cx','cy','r','rx','ry','x1','y1','x2','y2','points','transform','sodipodi:nodetypes','{%s}nodetypes'%SODI,'{%s}type'%SODI,'{%s}cx'%SODI,'{%s}cy'%SODI,'{%s}rx'%SODI,'{%s}ry'%SODI,'{%s}start'%SODI,'{%s}end'%SODI,'{%s}arc-type'%SODI,'{%s}open'%SODI}
def process(e, M, layer, parent_new):
    tag=e.tag.replace(SVG,'')
    if 'transform' in e.attrib: M=Matrix(e.attrib['transform'])*M
    if tag=='g':
        ng=ET.SubElement(parent_new,e.tag,{k:v for k,v in e.attrib.items() if k!='transform'})
        lab=e.get(INK+'label')
        L=layer if layer is not None else (lab or e.get('id'))
        for c in e: process(c,M,L,ng)
        return
    if tag in('image',): return
    sh=shape_of(e)
    if sh is None:
        parent_new.append(copy.deepcopy(e)); return
    sh=Path(sh*M); sh.reify()
    rings,closed=sample(sh)
    if not rings: return
    d=[];rr=[]
    for r,c in zip(rings,closed):
        s,U=to_svg(r); rr.append(U)
        d.append('M '+' '.join(f'{x:.2f},{y:.2f}' for x,y in s)+(' Z' if c else ''))
    at={k:v for k,v in e.attrib.items() if k not in GEOM_ATTR}
    at['d']=' '.join(d)
    ET.SubElement(parent_new,SVG+'path',at)
    feats.append(dict(layer=(layer or 'Тло').strip(),id=e.get('id'),tag=tag,label=e.get(INK+'label'),style=e.get('style',''),
                      rings_svg=rings,rings_utm=rr,closed=closed))
new=ET.Element(root.tag,{k:v for k,v in root.attrib.items() if k not in('width','height','viewBox')})
for c in root:
    tag=c.tag.replace(SVG,'')
    if tag=='defs':
        d=copy.deepcopy(c)
        for p in d.iter(SVG+'pattern'):   # plan unit (mm) ~ 2.5 m -> keep hatch density similar
            pt=p.get('patternTransform'); p.set('patternTransform',('scale(2.5) '+pt) if pt else 'scale(2.5)')
        new.append(d)
    elif tag=='g' and c.get(INK+'label')=='Аерофотознімок':
        ng=ET.SubElement(new,c.tag,{k:v for k,v in c.attrib.items()})  # keep empty layer, image not georeferenced
    elif c.tag.endswith('namedview'):
        nv=copy.deepcopy(c); nv.set(INK+'document-units','m') if False else None; new.append(nv)
    elif tag in('g','rect','path','circle','ellipse'):
        if tag=='g': process(c,Matrix(),None if c.get(INK+'groupmode')=='layer' else None,new)
        else: process(c,Matrix(),'Тло',new)
# fix: layers get their own label as layer (process sets L from label when layer None)
allx=np.vstack([np.vstack(f['rings_utm']) for f in feats])
E1,N1=allx.max(0); Emin,Nmin=allx.min(0)
x0,y0=Emin-E0, N0-N1; w,h=E1-Emin, N1-Nmin
new.set('viewBox',f'{x0:.2f} {y0:.2f} {w:.2f} {h:.2f}'); new.set('width',f'{w:.2f}mm'); new.set('height',f'{h:.2f}mm')
meta=ET.Element(SVG+'desc'); meta.text=(f'Georeferenced copy of the hand-drawn plan. Coordinates: metres, UTM zone 35N (EPSG:32635), '
   f'x = E - {E0:.0f}, y = {N0:.0f} - N. 1 user unit = 1 m (page drawn at 1:1000, 1 mm = 1 m). Transform: {KIND} smoothing={SM}.')
new.insert(0,meta)
ET.ElementTree(new).write('/home/claude/plan-mista/plan_georef.svg',encoding='utf-8',xml_declaration=True)
pickle.dump(feats,open('/home/claude/plan-mista/work/feats_geo.pkl','wb'))
from collections import Counter; print(Counter(f['layer'] for f in feats)); print('bbox UTM',Emin,Nmin,E1,N1)
