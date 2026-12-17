import xml.etree.ElementTree as ET, pickle, numpy as np, sys
from svgelements import Matrix, Path, Rect, Ellipse, Circle, Line, Polyline, Polygon, Move, Close
SVG='{http://www.w3.org/2000/svg}'; INK='{http://www.inkscape.org/namespaces/inkscape}'
r=ET.parse('/tmp/plan.svg').getroot()
feats=[]
def shape_of(e):
    tag=e.tag.replace(SVG,'')
    a=e.attrib; f=lambda k,d=0: float(a.get(k,d))
    if tag=='path': return Path(a['d'])
    if tag=='rect': return Path(Rect(f('x'),f('y'),f('width'),f('height'),f('rx',0) if 'rx' in a else 0, f('ry',0) if 'ry' in a else 0).segments())
    if tag=='circle': return Path(Circle(f('cx'),f('cy'),f('r')).segments())
    if tag=='ellipse': return Path(Ellipse(f('cx'),f('cy'),f('rx'),f('ry')).segments())
    if tag=='line': return Path(Line(f('x1'),f('y1'),f('x2'),f('y2')).segments()) if False else Path(f"M {f('x1')},{f('y1')} L {f('x2')},{f('y2')}")
    if tag in('polyline','polygon'): return Path(('M ' if True else '')+a['points']+(' Z' if tag=='polygon' else ''))
    return None
def sample(path, step=0.25):
    rings=[];cur=[];closed=[]
    for seg in path:
        if isinstance(seg,Move):
            if len(cur)>1: rings.append(cur); closed.append(False)
            cur=[(seg.end.x,seg.end.y)]
        elif isinstance(seg,Close):
            if cur:
                rings.append(cur); closed.append(True); cur=[]
        else:
            if not cur: cur=[(seg.start.x,seg.start.y)]
            if seg.__class__.__name__=='Line':
                cur.append((seg.end.x,seg.end.y))
            else:
                L=seg.length(error=1e-3) if hasattr(seg,'length') else 1
                n=max(2,int(L/step)+1)
                for t in np.linspace(0,1,n)[1:]:
                    p=seg.point(t); cur.append((p.x,p.y))
    if len(cur)>1: rings.append(cur); closed.append(False)
    return rings,closed
def walk(e, M, layer, sublayer, hidden):
    tag=e.tag.replace(SVG,'')
    if 'transform' in e.attrib: M=Matrix(e.attrib['transform'])*M
    st=e.attrib.get('style','')
    hid=hidden or 'display:none' in st
    if tag=='g':
        if e.get(INK+'groupmode')=='layer':
            if layer is None: layer=e.get(INK+'label')
            else: sublayer=e.get(INK+'label')
        for c in e: walk(c,M,layer,sublayer,hid)
        return
    if tag in('defs','namedview','image','metadata','text','title') or layer is None: return
    sh=shape_of(e)
    if sh is None: return
    sh=sh*M  # apply composed transform
    sh=Path(sh); sh.reify()
    rings,closed=sample(sh)
    if not rings: return
    feats.append(dict(layer=layer.strip(),sublayer=(sublayer or '').strip(),id=e.get('id'),tag=tag,style=st,
                      label=e.get(INK+'label'),rings=[np.array(x) for x in rings],closed=closed,hidden=hid))
for c in r: walk(c,Matrix(),None,None,False)
pickle.dump(feats,open('/home/claude/plan-mista/work/feats.pkl','wb'))
from collections import Counter
print(Counter((f['layer'],f['hidden']) for f in feats))
