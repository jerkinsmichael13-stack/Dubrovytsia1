from base import *
import shapely.affinity as AF
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
TL_={k:cairo.ImageSurface.create_from_png(f'tiles/{k}.png') for k in ['orchard','parkcrown','paper','bld','hall','field','meadow','garden','park','water','street','market','church','ground','kitchen']}
S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
def tex(k,scale=1.0):
    p=cairo.SurfacePattern(TL_[k]); p.set_extend(cairo.EXTEND_REPEAT)
    m=cairo.Matrix(); m.scale(1/scale,1/scale); p.set_matrix(m); return p
def fillg(geoms,k,alpha=1.0,scale=1.0):
    for g in geoms: path(c,g)
    c.set_source(tex(k,scale)); c.save(); c.clip(); c.paint_with_alpha(alpha); c.restore()
def edge(geoms,rgb,w,a):
    # soft watercolour rim: several strokes of decreasing width
    for (ww,aa) in ((w*2.2,a*0.25),(w*1.3,a*0.45),(w*0.6,a)):
        for g in geoms:
            c.save(); path(c,g); c.clip(); path(c,g); c.set_source_rgba(*rgb,aa); c.set_line_width(ww); c.stroke(); c.restore()
gp=lambda k:[g for _,g in L[k]]
INK=(0.24,0.16,0.10)
c.set_source(tex('paper')); c.paint()
c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
# fields with furrows
for p,g in L['fields']:
    fillg([g],'field',0.95); edge([g],(0.62,0.48,0.22),2.0,0.35)
    ang=math.radians(p.get('furrow',0)-90)
    c.save(); path(c,g); c.clip()
    ca,sa=math.cos(ang),math.sin(ang); Rr=max(W,H)*1.5; k=-Rr
    while k<Rr:
        x=W/2+k*(-sa); y=H/2+k*ca; c.move_to(x-ca*Rr,y-sa*Rr); c.line_to(x+ca*Rr,y+sa*Rr); k+=5.5
    c.set_source_rgba(0.55,0.42,0.2,0.22); c.set_line_width(0.7); c.stroke(); c.restore()
fillg(gp('meadows'),'meadow',0.9); edge(gp('meadows'),(0.35,0.45,0.25),2,0.3)
fillg(gp('religious'),'ground',0.9); edge(gp('religious'),(0.5,0.42,0.3),2,0.35)
fillg(gp('market'),'market',1); edge(gp('market'),(0.5,0.4,0.28),2.4,0.4)
fillg(gp('water'),'water',1); edge(gp('water'),(0.16,0.3,0.42),3,0.55)
# kitchen gardens: beds along lot direction
for p,g in L['kitchen']:
    fillg([g],'kitchen',0.95)
    ang=math.radians(p['a'])
    c.save(); path(c,g.buffer(-0.6)); c.clip()
    ca,sa=math.cos(ang),math.sin(ang); Rr=max(W,H)*1.5; k=-Rr
    # project: lines parallel to direction a (screen coords same orientation)
    while k<Rr:
        x=W/2+k*(-sa); y=H/2+k*ca; c.move_to(x-ca*Rr,y-sa*Rr); c.line_to(x+ca*Rr,y+sa*Rr); k+=1.6*PPM
    c.set_source_rgba(0.45,0.5,0.25,0.45); c.set_line_width(0.55*PPM); c.stroke(); c.restore()
    edge([g],(0.4,0.42,0.22),1.4,0.35)
# orchards: trees on a grid aligned with each garden rectangle
rng=np.random.default_rng(7)
def tree(x,y,r,dark=False):
    px,py=P(x,y); rr=r*PPM
    c.arc(px+rr*0.35,py+rr*0.4,rr,0,6.283); c.set_source_rgba(0.22,0.24,0.12,0.25); c.fill()
    gr=cairo.RadialGradient(px-rr*0.35,py-rr*0.4,rr*0.15,px,py,rr*1.05)
    gr.add_color_stop_rgba(0,0.66,0.72,0.44,0.95); gr.add_color_stop_rgba(1,0.36,0.46,0.24,0.95)
    c.arc(px,py,rr,0,6.283); c.set_source(gr); c.fill_preserve(); c.set_source_rgba(*INK,0.45); c.set_line_width(0.55); c.stroke()
garden_polys=[q for g in gp('gardens') for q in polys(g)]
def rotpat(k,ang,scale):
    p=cairo.SurfacePattern(TL_[k]); p.set_extend(cairo.EXTEND_REPEAT)
    m=cairo.Matrix(); m.rotate(-ang); m.scale(1/scale,1/scale); p.set_matrix(m); return p
GV=os.environ.get('GV','1')
for q in garden_polys:
    fillg([q],'garden',1); edge([q],(0.36,0.46,0.22),1.8,0.45)
    if GV=='2':
        # sparse ink tree marks: little scalloped crowns, same ink as the rest
        mr=q.minimum_rotated_rectangle; cs=np.array(mr.exterior.coords)[:3]
        e1=cs[1]-cs[0]; e2=cs[2]-cs[1]; u=e1/np.linalg.norm(e1); v=e2/np.linalg.norm(e2)
        o=np.array(q.centroid.coords[0]); sp=7.0; inner=q.buffer(-2.5)
        if inner.is_empty: continue
        n1=int(np.linalg.norm(e1)/sp)+2; n2=int(np.linalg.norm(e2)/sp)+2
        for i in range(-n1,n1+1):
            for j in range(-n2,n2+1):
                pnt=o+u*i*sp+v*(j*sp+(sp/2 if i%2 else 0))
                if not inner.contains(Point(*pnt)): continue
                px,py=P(*pnt); r=1.5*PPM
                c.new_sub_path()
                for k in range(5):
                    a0=k*2*math.pi/5-math.pi/2
                    c.arc(px+math.cos(a0)*r*0.62,py+math.sin(a0)*r*0.62,r*0.48,a0-1.3,a0+1.3)
                c.set_source_rgba(0.24,0.32,0.14,0.75); c.set_line_width(0.75); c.stroke()
# park: painted canopy, lawn glades along two crossing paths
for g in gp('park'):
    for q in polys(g):
        fillg([q],'park',1)
        mr=q.minimum_rotated_rectangle; cs=np.array(mr.exterior.coords)
        paths=[]
        for a_,b_ in ((0,2),(1,3)):
            ln=LineString([cs[a_],cs[b_]]).intersection(q.buffer(-4))
            paths+= [l for l in getattr(ln,'geoms',[ln]) if l.length>5]
        lawn=unary_union([l.buffer(6) for l in paths]+[q.exterior.buffer(4)])
        canopy=q.buffer(-1).difference(lawn)
        path(c,canopy); c.set_source(tex('garden')); c.fill()
        for l in paths:
            lpath(c,l.buffer(1.5)); c.set_source(tex('street')); c.fill()
            lpath(c,l.buffer(1.5)); c.set_source_rgba(*INK,0.35); c.set_line_width(0.6); c.stroke()
        edge([q],(0.3,0.42,0.2),2.4,0.45)
# streets
fillg(gp('streets'),'street',1)
for g in gp('streets'):
    lpath(c,g); c.set_source_rgba(*INK,0.9); c.set_line_width(1.25); c.stroke()
# parcel lines: thin solid ink
for g in gp('parcels'):
    lpath(c,g); c.set_source_rgba(*INK,0.42); c.set_line_width(0.6); c.stroke()
# buildings
blds=[(p,g) for p,g in L['buildings']]
for p,g in blds:
    k='church' if p.get('special') and any(w in p['special'] for w in ('Церк','Кост','синаг','капл')) else 'bld'
    fillg([g],k,1)
edge([g for _,g in blds],(0.42,0.12,0.08),2.2,0.55)
for p,g in blds:
    for q in polys(g):
        sh=AF.translate(q,0.9,0.9).difference(q.buffer(0.05))
        path(c,sh); c.set_source_rgba(0.25,0.12,0.06,0.45); c.fill()
    path(c,g); c.set_source_rgba(0.3,0.08,0.05,0.95); c.set_line_width(0.85); c.stroke()
fillg(gp('halls'),'hall',1)
for g in gp('halls'):
    path(c,g); c.set_source_rgba(0.38,0.24,0.1,0.85); c.set_line_width(0.6); c.stroke()
# labels: one per street name on its longest piece
c.select_font_face('DejaVu Serif',cairo.FONT_SLANT_ITALIC,cairo.FONT_WEIGHT_NORMAL)
best={}
for p,g in L['street_lines']:
    nm=p.get('now') or ''
    for l in lines(g):
        if nm and (nm not in best or l.length>best[nm].length): best[nm]=l
for nm,l in best.items():
    if l.length<70: continue
    m=l.interpolate(0.5,normalized=True); a=l.interpolate(0.47,normalized=True); b=l.interpolate(0.53,normalized=True)
    ang=math.atan2(b.y-a.y,b.x-a.x)
    if ang>math.pi/2: ang-=math.pi
    if ang<-math.pi/2: ang+=math.pi
    c.save(); c.translate(*P(m.x,m.y)); c.rotate(ang); c.set_font_size(14)
    te=c.text_extents(nm); c.move_to(-te.width/2,5); c.text_path(nm)
    c.set_source_rgba(0.98,0.96,0.9,0.95); c.set_line_width(3.2); c.stroke_preserve(); c.set_source_rgba(*INK,1); c.fill(); c.restore()
c.select_font_face('DejaVu Serif',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
for (txt,x,y,sz,col) in (('Р И Н О К',2958,2290,20,(0.45,0.12,0.08)),('Парк',3048,2262,15,(0.2,0.3,0.12))):
    c.set_font_size(sz); te=c.text_extents(txt); c.move_to(P(x,y)[0]-te.width/2,P(x,y)[1]); c.text_path(txt)
    c.set_source_rgba(0.98,0.96,0.9,0.95); c.set_line_width(4); c.stroke_preserve(); c.set_source_rgba(*col,1); c.fill()
# vignette
v=cairo.RadialGradient(W/2,H/2,min(W,H)*0.45,W/2,H/2,max(W,H)*0.75)
v.add_color_stop_rgba(0,0,0,0,0); v.add_color_stop_rgba(1,0.25,0.16,0.06,0.18); c.set_source(v); c.paint()
S.write_to_png(os.environ.get('OUT','A2_watercolor.png')); print('A2 done')
