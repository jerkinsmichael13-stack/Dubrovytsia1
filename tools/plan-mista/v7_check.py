"""v7: independent geometric audit of plan-mista-data.js (UTM 35N).
usage: python3 v7_check.py <data.js> <out.csv>
Rows: square,kind,detail,x,y,size"""
import sys, json, csv, math, numpy as np, shapely
from shapely.geometry import shape, Point, LineString, Polygon, MultiPolygon, box
from shapely.ops import unary_union, nearest_points
from shapely.strtree import STRtree
from pyproj import Transformer
from collections import Counter
Tu = Transformer.from_crs(4326, 32635, always_xy=True)
def _tf(a): x, y = Tu.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
def U(g):
    g = shapely.transform(g, _tf)
    return g if g.is_valid else shapely.make_valid(g)
D = json.loads(open(sys.argv[1]).read().split('=', 1)[1].rstrip().rstrip(';'))
def fcp(k): return [(U(shape(f['geometry'])), f['properties']) for f in D[k]['features']]
def fcg(k): return [g for g, p in fcp(k)]
def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon' and not p.is_empty] + \
           [q for p in getattr(g, 'geoms', []) if p.geom_type in ('MultiPolygon', 'GeometryCollection') for q in polys(p)]
frame = U(shape(D['frame'])); FI_ = U(shape(D['frame_inner']))
fx0, fy0, fx1, fy1 = frame.bounds; CELL = 150.0
def sq(x, y):
    c = int((x - fx0) // CELL); r = int((fy1 - y) // CELL)
    return (chr(65 + c) if c < 26 else 'A' + chr(65 + c - 26)) + f'{r + 1:02d}'
rows = []
def add(kind, detail, g, size=0.0):
    p = g.representative_point() if not g.is_empty and g.geom_type != 'Point' else g
    rows.append(dict(square=sq(p.x, p.y), kind=kind, detail=detail, x=round(p.x, 1), y=round(p.y, 1), size=round(float(size), 2)))
ST = U(shape(D['streets'])); FP = U(shape(D['fieldpaths']))
B = fcp('buildings'); BG = [g for g, p in B]; BU = unary_union(BG)
PLp = fcp('plots'); PL = [g for g, p in PLp]; MS = fcg('masses'); GA = unary_union(fcg('gardens'))
WA = unary_union(fcg('water')); FI = fcp('fields'); ME = unary_union(fcg('meadows'))
MK = unary_union(fcg('market')); HA = fcg('halls'); REp = fcp('religious'); RE = unary_union([g for g, p in REp])
BRp = fcp('bridges'); MO = [g for g, p in fcp('mound') if g.geom_type == 'Polygon']
RM = fcg('rail_main'); RN = fcg('rail_narrow'); SLp = fcp('street_lines')
# ---- counts
c = Counter(p['origin'] for p in (p for g, p in B))
own = sum(v for k, v in c.items() if k.startswith('план власника')); sp = sum(1 for g, p in B if p.get('special'))
COUNTS = dict(owner=own, special=sp, photo=c.get('за аерофото', 0), masses=len(MS), plots=len(PL), market=len(D['market']['features']),
              halls=len(HA), religious=len(REp), bridges=len(BRp))
# ---- overlaps (area > tol)
def ov(name, A, Bg, tol=0.05, idsA=None):
    t = STRtree(Bg) if isinstance(Bg, list) else None
    for i, a in enumerate(A):
        if t is None:
            x = a.intersection(Bg)
        else:
            x = unary_union([a.intersection(Bg[j]) for j in t.query(a)])
        if x.area > tol: add(name, f"{idsA[i] if idsA else i} {x.area:.2f} м²", x, x.area)
ids = [p['id'] for g, p in B]
ov('будинок на вулиці', BG, ST, 0.05, ids)
ov('будинок на польовій дорозі', BG, FP, 0.05, ids)
ov('будинок у воді', BG, WA, 0.05, ids)
ov('будинок на ринку', BG, MK, 0.05, ids)
ov('ряд на будинку', HA, BG, 0.05)
tr = STRtree(BG)
for i, g in enumerate(BG):
    for j in tr.query(g):
        if j <= i: continue
        a = g.intersection(BG[j]).area
        if a > 0.02: add('будинок на будинку', f"{ids[i]}×{ids[j]} {a:.2f} м²", g.intersection(BG[j]), a)
        d = g.distance(BG[j])
        if 0 < d < 0.15: add('будинки майже торкаються (<0,15 м — злипаються на екрані)', f"{ids[i]}×{ids[j]} {d:.2f} м", g, d)
pid = [p.get('id', i) for i, (g, p) in enumerate(PLp)]
ov('ділянка на вулиці', PL, ST, 0.5, pid); ov('ділянка на польовій дорозі', PL, FP, 0.5, pid); ov('ділянка у воді', PL, WA, 0.5, pid)
ov('ділянка на храмі/кладовищі', PL, RE, 0.5, pid)
for i, g in enumerate(PL):
    for j in range(i + 1, len(PL)):
        a = g.intersection(PL[j]).area
        if a > 0.5: add('ділянка на ділянці', f'{pid[i]}×{pid[j]} {a:.1f} м²', g.intersection(PL[j]), a)
ov('маса на вулиці', MS, ST, 0.5); ov('храм/кладовище на вулиці', [g for g, p in REp], ST, 0.5); ov('храм/кладовище у воді', [g for g, p in REp], WA, 0.5)
ov('ринок у воді', [MK], WA, 0.5)
for name, L in [('поле', [g for g, p in FI]), ('луки', [ME]), ('сад', [GA])]:
    for oname, o in [('вулицю', ST), ('польову дорогу', FP), ('будинок', BU), ('воду', WA), ('ділянку', unary_union(PL)), ('масу', unary_union(MS)), ('храм/кладовище', RE), ('ринок', MK)]:
        if name == 'сад' and oname in ('масу', 'ділянку'): continue
        for i, g in enumerate(L):
            x = g.intersection(o)
            for q in polys(x):
                if q.area > 1.0: add(f'{name} заходить на {oname}', f'{name}{i} {q.area:.1f} м²', q, q.area)
# ---- frame
inside = FI_.buffer(0.3)
for name, L in [('будинок', BG), ('вулиця', [ST]), ('польова дорога', [FP]), ('поле', [g for g, p in FI]), ('луки', [ME]), ('вода', [WA]), ('ділянка', PL)]:
    for g in L:
        x = g.difference(inside)
        if x.area > 1: add(f'{name} за рамкою', f'{x.area:.1f} м²', x, x.area)
for name, L in [('залізниця', RM + RN)]:
    for g in L:
        x = g.difference(inside)
        if x.length > 1: add(f'{name} за рамкою', f'{x.length:.1f} м', x, x.length)
# ---- seams / hairlines: narrow uncovered paper anywhere (< 1.6 m wide), and between two different fills
cover = unary_union([ST, FP, BU, unary_union(PL), unary_union(MS), GA, WA, unary_union([g for g, p in FI]), ME, MK, RE] + [g for g, p in BRp] + MO + HA)
free = FI_.buffer(-1).difference(cover)
for w, kind in [(0.8, 'волосяна щілина паперу (< 1,6 м)')]:
    nar = free.difference(free.buffer(-w, join_style=2).buffer(w, join_style=2))
    for q in polys(nar):
        if q.area > 0.8 and q.length > 6:
            nb = []
            for k, g in [('вулиця', ST), ('пол.дорога', FP), ('ділянка', unary_union(PL)), ('маса', unary_union(MS)), ('сад', GA), ('вода', WA), ('поле', unary_union([g for g, p in FI])), ('луки', ME), ('будинок', BU), ('храм', RE)]:
                if q.buffer(0.3).intersects(g): nb.append(k)
            add(kind, f"{q.area:.1f} м² довж.{q.length / 2:.0f} м між: {'/'.join(nb)}", q, q.area)
# holes inside fills (pinholes)
for name, g in [('вода', WA), ('луки', ME), ('сади', GA), ('вулиці', ST), ('польові дороги', FP)] + [(f'поле{i}', g) for i, (g, p) in enumerate(FI)]:
    for p_ in polys(g):
        for h in p_.interiors:
            hp = Polygon(h)
            if hp.area < 25: add(f'{name}: дрібна дірка', f'{hp.area:.1f} м²', hp, hp.area)
# spikes: acute vertex angles (< 20°) on fills' outlines
def spikes(name, g, amin=18):
    for p_ in polys(g):
        for ring in [p_.exterior] + list(p_.interiors):
            a = np.array(ring.coords)[:-1]
            if len(a) < 4: continue
            v1 = np.roll(a, 1, 0) - a; v2 = np.roll(a, -1, 0) - a
            n1 = np.linalg.norm(v1, axis=1); n2 = np.linalg.norm(v2, axis=1)
            ok = (n1 > 0.3) & (n2 > 0.3)
            cos = (v1 * v2).sum(1) / np.maximum(n1 * n2, 1e-9)
            ang = np.degrees(np.arccos(np.clip(cos, -1, 1)))
            for k in np.where(ok & (ang < amin) & (np.minimum(n1, n2) > 0.8))[0]:
                add(f'{name}: гострий шпичак', f'{ang[k]:.0f}°', Point(a[k]), ang[k])
for name, g in [('вода', WA), ('луки', ME), ('сади', GA), ('вулиці', ST), ('польові дороги', FP), ('ділянки', unary_union(PL))] + [(f'поле{i}', g) for i, (g, p) in enumerate(FI)]:
    spikes(name, g)
# ---- streets: width along each centreline, kinks
W = {'main': 12, 'ordinary': 9, 'lane': 6, 'road': 7}
ends = []
for g, p in SLp:
    ends += [Point(g.coords[0]), Point(g.coords[-1])]
nodes = unary_union([e.buffer(0.01) for e in ends])
LL = [g for g, p in SLp]; tl = STRtree(LL)
STall = unary_union([ST, FP, MK] + [g for g, p in BRp])
for i, (g, p) in enumerate(SLp):
    L = g.length
    # distances to other lines (junction zones)
    others = unary_union([LL[j] for j in tl.query(g.buffer(30)) if j != i])
    prev = None; widths = []
    for s in np.arange(6, L - 6, 4.0):
        P = g.interpolate(s); P1 = g.interpolate(min(L, s + 1)); P0 = g.interpolate(max(0, s - 1))
        d = np.array([P1.x - P0.x, P1.y - P0.y]); n = np.linalg.norm(d)
        if n == 0: continue
        nx, ny = -d[1] / n, d[0] / n
        if not others.is_empty and P.distance(others) < 22: continue
        seg = LineString([(P.x - nx * 20, P.y - ny * 20), (P.x + nx * 20, P.y + ny * 20)])
        x = seg.intersection(STall)
        parts = [q for q in getattr(x, 'geoms', [x]) if q.length > 0 and q.distance(P) < 0.5]
        if not parts: add('вулиця: розрив тіла', f"{p['id']} {p['cls']} s={s:.0f}", P); continue
        widths.append((s, parts[0].length, P))
    if widths:
        wv = np.array([w for s, w, P in widths]); med = np.median(wv)
        for s, w, P in widths:
            if abs(w - med) > 1.0: add('вулиця: стрибок ширини', f"{p['id']} {p['cls']} {w:.1f} м проти {med:.1f}", P, abs(w - med))
    # kinks on the centreline: heading change within 8 m
    pts = [g.interpolate(s) for s in np.arange(0, L, 2.0)] + [Point(g.coords[-1])]
    a = np.array([[q.x, q.y] for q in pts]); h = np.arctan2(np.diff(a[:, 1]), np.diff(a[:, 0]))
    for k in range(len(h) - 4):
        t = abs((h[k + 4] - h[k] + np.pi) % (2 * np.pi) - np.pi)
        if t > math.radians(35): add('вулиця: злам осі (> 35° на 8 м)', f"{p['id']} {p['cls']} {math.degrees(t):.0f}°", Point(a[k + 2]), math.degrees(t)); break
# ---- bridges
RNu = unary_union(RN)
for g, p in BRp:
    xy = np.array(g.exterior.coords)[:4]
    e = [np.linalg.norm(xy[(t + 1) % 4] - xy[t]) for t in range(4)]
    long_ = max(e); short = min(e); k = int(np.argmax(e)); ax = (xy[(k + 1) % 4] - xy[k]) / long_
    add('міст: розміри', f"{p.get('id')} {long_:.1f} × {short:.1f} м, азимут {math.degrees(math.atan2(ax[0], ax[1])) % 180:.1f}°", g, short)
    # axis of what crosses it
    C = g.centroid; best = None
    for (gg, pp) in SLp + [(r, {'id': 'вузькоколійка', 'cls': 'rail'}) for r in RN]:
        if gg.distance(C) < 15:
            q = gg.project(C); a0 = gg.interpolate(max(0, q - 10)); a1 = gg.interpolate(min(gg.length, q + 10))
            v = np.array([a1.x - a0.x, a1.y - a0.y]); v /= np.linalg.norm(v)
            ang = math.degrees(math.acos(min(1, abs(float(v @ ax)))))
            best = (pp['id'], ang, gg.distance(C))
    add('міст: вісь', f"{p.get('id')} вісь {best}", g, best[1] if best else 99)
# ---- rail continuity
for name, L in [('залізниця', RM), ('вузькоколійка', RN)]:
    E = []
    for g in L: E += [Point(g.coords[0]), Point(g.coords[-1])]
    for i, e in enumerate(E):
        dmin = min([e.distance(E[j]) for j in range(len(E)) if j != i] + [99])
        dfr = e.distance(FI_.exterior)
        if dmin > 0.5 and dfr > 3: add(f'{name}: кінець не на рамці', f'до рамки {dfr:.0f} м, до іншого кінця {dmin:.1f} м', e, dfr)
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['square', 'kind', 'detail', 'x', 'y', 'size']); w.writeheader(); w.writerows(rows)
print('COUNTS', COUNTS)
cnt = Counter(r['kind'] for r in rows)
for k, v in sorted(cnt.items(), key=lambda kv: -kv[1]): print(f'  {v:5d}  {k}')
