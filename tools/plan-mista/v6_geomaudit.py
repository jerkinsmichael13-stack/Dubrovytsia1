"""v6: geometric audit of an exported plan-mista-data.js (works in UTM 35N).
usage: python3 v6_geomaudit.py <data.js> <out.csv> [label]
Writes one row per problem: square, kind, detail, x, y, size."""
import sys, json, csv, numpy as np
from shapely.geometry import shape, Point, LineString, Polygon, MultiPolygon, box
from shapely.ops import unary_union, transform as shp_tr
from shapely.strtree import STRtree
from shapely.validation import explain_validity
from pyproj import Transformer
from collections import Counter
Tu = Transformer.from_crs(4326, 32635, always_xy=True)
import shapely
def _tf(a):
    x, y = Tu.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
INVALID = []
def utm(g):
    g = shapely.transform(g, _tf)
    if not g.is_valid:
        INVALID.append(g); g = shapely.make_valid(g)
        if g.geom_type == 'GeometryCollection': g = unary_union([q for q in g.geoms if q.area > 0] or [q for q in g.geoms])
    return g
src, dst = sys.argv[1], sys.argv[2]
D = json.loads(open(src).read().split('=', 1)[1].rstrip().rstrip(';'))
def fcg(k): return [utm(shape(f['geometry'])) for f in D[k]['features']]
def fcp(k): return [(utm(shape(f['geometry'])), f['properties']) for f in D[k]['features']]
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and not p.is_empty]
frame = utm(shape(D['frame']))
fx0, fy0, fx1, fy1 = frame.bounds
CELL = 150.0
def sq(x, y):
    c = int((x - fx0) // CELL); r = int((fy1 - y) // CELL)
    return (chr(65 + c) if c < 26 else 'A' + chr(65 + c - 26)) + f'{r + 1:02d}'
rows = []
def add(kind, detail, g, size=0.0):
    p = g.representative_point() if hasattr(g, 'representative_point') and not g.is_empty else g
    rows.append(dict(square=sq(p.x, p.y), kind=kind, detail=detail, x=round(p.x, 1), y=round(p.y, 1), size=round(float(size), 2)))
ST = utm(shape(D['streets']))
FP = utm(shape(D['fieldpaths']))
MK = unary_union(fcg('market'))
B = fcp('buildings'); BG = [g for g, p in B]
PL = fcg('plots'); MS = fcg('masses'); GA = fcg('gardens'); WA = fcg('water'); FI = fcg('fields'); ME = fcg('meadows')
RE = fcp('religious'); BRp = fcp('bridges'); BR = [g for g, p in BRp]; HA = fcg('halls')
WU = unary_union(WA)
# --- validity
for g in INVALID: add('невалідна геометрія', explain_validity(g), shapely.make_valid(g))
# --- buildings vs streets / market / fieldpaths / water / each other
own_ids = Counter(p['origin'] for g, p in B)
for g, p in B:
    a = g.intersection(ST).area
    if a > 0.05: add('будинок на вулиці', f"{p['id']} {p['origin']} {a:.2f} м²", g.intersection(ST), a)
    a = g.intersection(MK).area
    if a > 0.05: add('будинок на ринку', f"{p['id']} {a:.2f} м²", g, a)
    a = g.intersection(FP).area
    if a > 0.05: add('будинок на польовій дорозі', f"{p['id']} {a:.2f} м²", g, a)
    a = g.intersection(WU).area
    if a > 0.05: add('будинок у воді', f"{p['id']} {a:.2f} м²", g, a)
    d = g.distance(ST)
    if 0 < d < 0.25: add('будинок впритул до вулиці (<0,25 м)', f"{p['id']} {d:.2f} м", g, d)
tr = STRtree(BG)
for i, g in enumerate(BG):
    for j in tr.query(g):
        if j <= i: continue
        a = g.intersection(BG[j]).area
        if a > 0.05: add('будинок на будинку', f"{B[i][1]['id']}×{B[j][1]['id']} {a:.2f} м²", g.intersection(BG[j]), a)
for h in HA:
    for j in tr.query(h):
        a = h.intersection(BG[j]).area
        if a > 0.05: add('ряд на будинку', f"{B[j][1]['id']} {a:.2f}", h, a)
# --- plots
for i, g in enumerate(PL):
    a = g.intersection(ST).area
    if a > 0.5: add('ділянка на вулиці', f'plot{i} {a:.1f} м²', g.intersection(ST), a)
    a = g.intersection(FP).area
    if a > 0.5: add('ділянка на польовій дорозі', f'plot{i} {a:.1f} м²', g.intersection(FP), a)
    for j in range(i + 1, len(PL)):
        a = g.intersection(PL[j]).area
        if a > 0.5: add('ділянка на ділянці', f'plot{i}×plot{j} {a:.1f} м²', g.intersection(PL[j]), a)
    a = g.intersection(WU).area
    if a > 0.5: add('ділянка у воді', f'plot{i} {a:.1f} м²', g.intersection(WU), a)
# --- hatching (fields, meadows, gardens) entering blocks/streets/buildings/water
blocks = unary_union(PL + MS + [MK] + [g for g, p in RE])
BU = unary_union(BG)
for name, L in [('поле', FI), ('луки', ME), ('сад', GA)]:
    for i, g in enumerate(L):
        for oname, o in [('вулицю', ST), ('польову дорогу', FP), ('будинок', BU), ('воду', WU)] + ([('квартал/ділянку', blocks)] if name != 'сад' else []):
            x = g.intersection(o); a = x.area
            if a > 1.0: add(f'{name} заходить на {oname}', f'{name}{i} {a:.1f} м²', x, a)
# --- seams: parts of the same fill that touch each other (anti-aliased hairline)
for name, L in [('вода', WA), ('луки', ME), ('сади', GA), ('поля', FI), ('ділянки', PL), ('маси', MS)]:
    t = STRtree(L)
    for i, g in enumerate(L):
        for j in t.query(g):
            if j <= i: continue
            x = g.boundary.intersection(L[j].boundary)
            if x.length > 0.5 if hasattr(x, 'length') else False:
                if name in ('поля',): continue  # different furrow direction = real boundary
                add(f'шов: {name} — сусідні частини торкаються', f'{name}{i}|{name}{j} {x.length:.1f} м', x, x.length)
# meadow touching field or water with gap slivers < 1.5 m (visible paper strip)
for name, L in [('луки', ME), ('поля', FI)]:
    for i, g in enumerate(L):
        for oname, o in [('вода', WU)]:
            d = g.distance(o)
            if 0 < d < 1.5: add(f'щілина {name}–{oname} < 1,5 м', f'{name}{i} {d:.2f} м', g, d)
# --- streets: slivers / notches / spikes; holes too small
def opening(g, r): return g.buffer(-r, join_style=2).buffer(r, join_style=2)
def closing(g, r): return g.buffer(r, join_style=2).buffer(-r, join_style=2)
for name, g, r in [('вулиці', ST, 1.2), ('польові дороги', FP, 0.6)]:
    notch = closing(g, r).difference(g)
    for q in polys(notch):
        if q.area > 0.6: add(f'{name}: виїмка/щербина', f'{q.area:.1f} м²', q, q.area)
    spike = g.difference(opening(g, r))
    for q in polys(spike):
        if q.area > 0.6: add(f'{name}: шпичак/вузька смуга', f'{q.area:.1f} м²', q, q.area)
for h in ST.interiors:
    hp = Polygon(h)
    if hp.area < 60: add('вулиці: дрібний острівець', f'{hp.area:.1f} м²', hp, hp.area)
for q in polys(ST):
    if q.area < 300: add('вулиці: окремий шматок', f'{q.area:.1f} м²', q, q.area)
for q in polys(FP):
    if q.area < 60: add('польові дороги: окремий шматок', f'{q.area:.1f} м²', q, q.area)
# --- street ends: centreline ends not connected, near another street (gap)
SL = fcp('street_lines'); LL = [g for g, p in SL]
STa = ST.buffer(0.01)
for i, (g, p) in enumerate(SL):
    for e in (g.coords[0], g.coords[-1]):
        P = Point(e)
        others = [LL[j].distance(P) for j in range(len(LL)) if j != i]
        dmin = min(others) if others else 99
        if dmin < 0.6: continue
        # dead end: distance from the street body end to other bodies
        add('глухий кінець вулиці', f"{p['id']} {p['cls']} до найближчої осі {dmin:.1f} м", P, dmin)
# --- parcel lines crossing streets / buildings
for g in fcg('parcels'):
    x = g.intersection(ST)
    if x.length > 0.5: add('межа садиби перетинає вулицю', f'{x.length:.1f} м', x, x.length)
    x = g.intersection(BU)
    if x.length > 0.5: add('межа садиби перетинає будинок', f'{x.length:.1f} м', x, x.length)
    x = g.intersection(WU)
    if x.length > 0.5: add('межа садиби у воді', f'{x.length:.1f} м', x, x.length)
# --- water over land features
for g in [g for g, p in RE]:
    a = g.intersection(WU).area
    if a > 1: add('храм/кладовище у воді', f'{a:.1f}', g, a)
a = ST.difference(unary_union(BR).buffer(1)).intersection(WU)
for q in polys(a):
    if q.area > 1: add('вулиця у воді (поза мостом)', f'{q.area:.1f} м²', q, q.area)
a = FP.intersection(WU)
for q in polys(a):
    if q.area > 1: add('польова дорога у воді', f'{q.area:.1f} м²', q, q.area)
# --- bridges: deck must touch land/street on both ends
RN = unary_union([utm(shape(f['geometry'])) for f in D['rail_narrow']['features']])
for i, (g, bp_) in enumerate(BRp):
    if bp_.get('id') == 'path5':
        ax = g.intersection(RN).length
        if ax < 0.9 * max(np.linalg.norm(np.array(g.exterior.coords[1]) - np.array(g.exterior.coords[0])), np.linalg.norm(np.array(g.exterior.coords[2]) - np.array(g.exterior.coords[1]))):
            add('залізничний міст: колія не йде вздовж настилу', f'{ax:.1f} м', g, ax)
        continue
    xy = np.array(g.exterior.coords)[:4]
    e = [(np.linalg.norm(xy[(t + 1) % 4] - xy[t]), t) for t in range(4)]; t = min(e)[1]
    ends = [LineString([xy[t], xy[(t + 1) % 4]]), LineString([xy[(t + 2) % 4], xy[(t + 3) % 4]])]
    for k, en in enumerate(ends):
        c = en.centroid
        inw = WU.buffer(-0.5).contains(c)
        dst_ = c.distance(ST.union(FP))
        if inw or dst_ > 2: add('міст: кінець не на березі/дорозі', f'міст{i} кінець{k} у воді={inw} до дороги {dst_:.1f} м', c, dst_)
with open(dst, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['square', 'kind', 'detail', 'x', 'y', 'size']); w.writeheader(); w.writerows(rows)
cnt = Counter(r['kind'] for r in rows)
print(sys.argv[3] if len(sys.argv) > 3 else '', 'problems', len(rows))
for k, v in sorted(cnt.items(), key=lambda kv: -kv[1]): print(f'  {v:5d}  {k}')
print('counts', Counter(p['origin'] for g, p in B), 'special', sum(1 for g, p in B if p.get('special')))
print('layers: plots', len(PL), 'masses', len(MS), 'market', len(fcg('market')), 'halls', len(HA), 'religious', len(RE), 'bridges', len(BR), 'water parts', len(WA), 'meadows', len(ME), 'fields', len(FI))
print('frame', frame.bounds, 'cols', int((fx1 - fx0) // CELL) + 1, 'rows', int((fy1 - fy0) // CELL) + 1)
