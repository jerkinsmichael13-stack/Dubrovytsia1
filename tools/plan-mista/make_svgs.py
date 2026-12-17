import pickle, json, copy, xml.etree.ElementTree as ET
OUT='/home/claude/plan-mista/'
SVGNS='http://www.w3.org/2000/svg'; S='{%s}'%SVGNS; INKNS='http://www.inkscape.org/namespaces/inkscape'; I='{%s}'%INKNS
XL='http://www.w3.org/1999/xlink'
for p,u in [('',SVGNS),('inkscape',INKNS),('sodipodi','http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd'),('xlink',XL)]: ET.register_namespace(p,u)
E0,N0=466000.0,5716500.0
def xy(e,n): return f'{e-E0:.2f},{N0-n:.2f}'
def pathd(poly):
    gs=[poly] if poly.geom_type=='Polygon' else list(poly.geoms); d=[]
    for g in gs:
        d.append('M '+' '.join(xy(*c) for c in list(g.exterior.coords)[:-1])+' Z')
        for h in g.interiors: d.append('M '+' '.join(xy(*c) for c in list(h.coords)[:-1])+' Z')
    return ' '.join(d)
meta=json.load(open(OUT+'work/photo_georef_meta.json'))['inkscape']
def load(): return ET.parse(OUT+'plan_georef.svg')
def layer_by_label(root,lab):
    for g in root.iter(S+'g'):
        if g.get(I+'groupmode')=='layer' and (g.get(I+'label') or '').strip()==lab: return g
def add_photo(root,visible):
    L=layer_by_label(root,'Аерофотознімок')
    L.set('style','display:inline' if visible else 'display:none')
    for c in list(L): L.remove(c)
    ET.SubElement(L,S+'image',{'id':'photo_georef','x':str(meta['x']),'y':str(meta['y']),'width':str(meta['width']),'height':str(meta['height']),
        'preserveAspectRatio':'none','{%s}href'%XL:meta['file'],I+'label':'GX140-A SK frame 111 (прив\'язано TPS, 1 м/піксель)','sodipodi:insensitive':'true'})
    return L
# ---- with photo
t=load(); r=t.getroot(); add_photo(r,True)
for e in r:
    if e.get('id')=='rect1': e.set('style',e.get('style','').replace('display:inline','')+';display:none')
t.write(OUT+'plan_georef_with_photo.svg',encoding='utf-8',xml_declaration=True)
# ---- v2
t=load(); r=t.getroot(); add_photo(r,False)
children=list(r)
bud=layer_by_label(r,'Будинки'); idx=children.index(bud)
# Zamkova hora layer
zh=ET.Element(S+'g',{I+'groupmode':'layer',I+'label':'Замкова гора','id':'layer_zamkova','style':'display:inline'})
for e in list(bud):
    if e.get('id')=='path204': bud.remove(e); zh.append(e)
# split proposal layer
SP=pickle.load(open(OUT+'work/split.pkl','rb'))
spl=ET.Element(S+'g',{I+'groupmode':'layer',I+'label':'Будинки — пропозиція поділу','id':'layer_split','style':'display:inline'})
col={'висока':'#2e7d32','середня':'#ef8f00','низька':'#c62828'}
for f in SP:
    ET.SubElement(spl,S+'path',{'id':f['id'],I+'label':f"{f['id']} {f['zone']} довіра: {f['confidence']} ({f['score']})",
        'style':f"fill:{col[f['confidence']]};fill-opacity:0.55;stroke:#000000;stroke-width:0.3",'d':pathd(f['_g'])})
# memory-plan layer
Mm=pickle.load(open(OUT+'work/memory.pkl','rb'))
mem=ET.Element(S+'g',{I+'groupmode':'layer',I+'label':'Ринок і центр — за планом з пам\'яті (орієнтовно)','id':'layer_memory','style':'display:inline'})
fills={'ринок':'#f2d16b','крамниця':'#7b3f00','сквер':'#7fbf7f','сад':'#4f9f4f','будівля':'#5070c0'}
for k,p in enumerate(Mm['polys']):
    ET.SubElement(mem,S+'path',{'id':f'mem_poly{k}',I+'label':f"{p['name']} — довіра: {p['confidence']}",'style':f"fill:{fills.get(p['kind'],'#999999')};fill-opacity:0.5;stroke:#333333;stroke-width:0.4",'d':pathd(p['_g'])})
for k,l in enumerate(Mm['lines']):
    ET.SubElement(mem,S+'path',{'id':f'mem_line{k}',I+'label':l['name'],'style':'fill:none;stroke:#cc0000;stroke-width:1.5;stroke-dasharray:6,3','d':'M '+' '.join(xy(*c) for c in l['_g'].coords)})
for k,p in enumerate(Mm['pts']):
    e,n=p['_u']; x,y=e-E0,N0-n
    g=ET.SubElement(mem,S+'g',{'id':f'mem_pt{k}',I+'label':f"{p['name']} — довіра: {p['confidence']}"})
    ET.SubElement(g,S+'circle',{'cx':f'{x:.2f}','cy':f'{y:.2f}','r':'2','style':'fill:#003399;stroke:none'})
    tx=ET.SubElement(g,S+'text',{'x':f'{x+3:.2f}','y':f'{y+2:.2f}','style':'font-size:6px;font-family:sans-serif;fill:#003399'}); tx.text=p['name'].split(' (')[0]
# insert layers after Будинки
for L in (mem,spl,zh): r.insert(idx+1,L)
# hide Копія Поля and empty paths
cp=layer_by_label(r,'Копія Поля'); cp.set('style',(cp.get('style') or '')+';display:none')
for e in r.iter():
    if e.get('id') in('path109','path110'): e.set('style',(e.get('style') or '')+';display:none')
t.write(OUT+'plan_georef_v2.svg',encoding='utf-8',xml_declaration=True)
print('ok')
