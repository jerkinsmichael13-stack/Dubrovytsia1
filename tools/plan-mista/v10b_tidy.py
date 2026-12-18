"""v10b task 9: quality pass over buildings added by our pipeline (owner sketch of 18.12.2026 and aerial-photo houses).
Rules (owner's buildings 'план власника' are never touched):
  - square to the nearest street (long side parallel or perpendicular, as the majority of neighbours on that street side);
  - sketch houses: house proportions (long side 8-17 m, short 5.5-9 m, long/short <= 2.4; outbuildings < 60 m2 keep size),
    front houses at the median setback of the owner's houses on the same street side;
  - a house that overlaps one of the owner's dashed plots ('masses') lies fully inside it, otherwise fully outside all;
  - not on streets, field paths, water, the market, church grounds or another building.
The nearest valid placement to the target is searched (shift along/across the street, small shrink); if none, the house is kept as it was and reported.
usage: v10b_tidy.py in.js out.js log.json"""
import sys, math, json, statistics, numpy as np
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v10b_lib import *
from shapely.strtree import STRtree
from shapely.prepared import prep
src, dst, logp = sys.argv[1:4]
h, d, t = load_js(src)
streets = U(d['streets']); sedge = streets.boundary
lines = [(f['properties']['id'], U(f['geometry'])) for f in d['street_lines']['features']]
ltree = STRtree([g for _, g in lines])
masses = [(f['properties']['id'], U(f['geometry']).buffer(0)) for f in d['masses']['features']]
PLOTS = [(f['properties']['id'], U(f['geometry']).buffer(0)) for f in d['plots']['features'] if f['properties']['id'] not in ('path39', 'path40')]   # owner's plots count too
ptree = STRtree([g for _, g in PLOTS])
mtree = STRtree([g for _, g in masses])
hard = unary_union([streets.buffer(0.5), U(d['fieldpaths']).buffer(0.4)] +
                   [U(f['geometry']).buffer(0.8) for f in d['water']['features']] +
                   [U(f['geometry']).buffer(0.5) for f in d['market']['features'] + d['halls']['features'] + d['bridges']['features']] +
                   [U(f['geometry']).buffer(0.3) for f in d['religious']['features'] if f['properties'].get('kind') == 'church_ground'] +
                   [U(f['geometry']) for f in d['mound']['features'] if f['geometry']['type'] == 'Polygon'])
FLD = unary_union([U(f['geometry']).buffer(0) for f in d['fields']['features'] + d['meadows']['features']])
hardp = prep(hard)
fldp = prep(FLD.buffer(-0.3))
F = d['buildings']['features']
G = [U(f['geometry']) for f in F]
G0 = list(G)
TIDY = ('ескіз власника', 'за аерофото')

def street_of(c, maxd=40):
    best = None
    for k in ltree.query(c.buffer(maxd)):
        dd = lines[k][1].distance(c)
        if dd <= maxd and (best is None or dd < best[0]): best = (dd, k)
    if not best: return None
    sid, ln = lines[best[1]]; sd = seg_dir(ln, c)
    p = ln.interpolate(ln.project(c)); side = math.copysign(1, math.cos(sd) * (c.y - p.y) - math.sin(sd) * (c.x - p.x))
    return dict(id=sid, d=best[0], dir=sd, side=side, line=ln)

info = []
for f, g in zip(F, G):
    cx, cy, L, W, ang = mrr(g); c = Point(cx, cy); s = street_of(c)
    sb = g.distance(sedge) if not g.intersects(streets) else 0
    par = None
    if s: par = angdiff(ang, s['dir'], math.pi) < math.pi / 4   # long side parallel to street?
    info.append(dict(cx=cx, cy=cy, L=L, W=W, ang=ang, s=s, sb=sb, par=par))
ctree = STRtree([Point(i['cx'], i['cy']) for i in info])

def neighbours(i, r):
    I = info[i]; out = []
    for k in ctree.query(Point(I['cx'], I['cy']).buffer(r)):
        J = info[k]
        if k == i or not J['s'] or not I['s'] or J['s']['id'] != I['s']['id'] or J['s']['side'] != I['s']['side']: continue
        out.append(k)
    return out

def mass_rule(g):
    """ok if fully inside one mass (0.3 m margin) or clear of all masses"""
    for lst, tr in ((masses, mtree), (PLOTS, ptree)):
        hit = [k for k in tr.query(g) if lst[k][1].intersection(g).area > 0.01]
        if hit and not any(lst[k][1].buffer(-0.3).contains(g) for k in hit): return False
    return True

log = dict(changed=[], kept=[], listed_owner=[])
btree = STRtree(G)
def free(g, i):
    if hardp.intersects(g): return False
    if fldp.intersects(g) and not G0[i].buffer(1.5).contains(g.intersection(FLD)): return False   # not into a field (only where the house already was)
    for k in btree.query(g.buffer(0.4)):
        if k != i and G[k].distance(g) < 0.4: return False
    return mass_rule(g)

for i, f in enumerate(F):
    p = f['properties']; I = info[i]
    if p['origin'] not in TIDY:
        continue
    s = I['s']; g0 = G[i]
    if not s:   # far from any street: keep orientation and size, only the plot rule
        if mass_rule(g0): continue
        s = dict(id='', dir=I['ang'], side=1, d=99); I = dict(I, sb=99)
    sketch = p['origin'] == 'ескіз власника'
    # orientation class: majority of neighbours on this street side (owner's houses count double)
    nb = neighbours(i, 70); votes = 0.0
    for k in nb:
        if info[k]['par'] is None or info[k]['L'] / max(info[k]['W'], .1) < 1.25: continue
        w = 2 if F[k]['properties']['origin'].startswith('план власника') else 1
        votes += w if info[k]['par'] else -w
    own_par = I['par']
    par = own_par if abs(votes) < 3 else votes > 0
    back = I['sb'] > 12
    L, W = I['L'], I['W']
    if sketch and g0.area >= 60:
        L = min(17, max(8, L)); W = min(9, max(5.5, W))
        if L / W > 2.4: L = max(8, 2.4 * W)
    ang = s['dir'] if par else s['dir'] + math.pi / 2
    if back:   # yard buildings: square to the nearest front building (owner's preferred), not to a far street
        ref = None
        for k in ctree.query(Point(I['cx'], I['cy']).buffer(45)):
            if k == i or info[k]['sb'] > 12 or info[k]['L'] / max(info[k]['W'], .1) < 1.15: continue
            dd = G[k].distance(g0) - (8 if F[k]['properties']['origin'].startswith('план власника') else 0)
            if ref is None or dd < ref[0]: ref = (dd, k)
        a0 = info[ref[1]]['ang'] if ref is not None else I['ang']; ang = min((a0 + j * math.pi / 2 for j in range(4)), key=lambda a: angdiff(a, I['ang'], 2 * math.pi))
    # target centre: keep position; sketch front houses: setback as owner's houses on the same side
    cx, cy = I['cx'], I['cy']
    nrm = (-math.sin(s['dir']) * s['side'], math.cos(s['dir']) * s['side'])   # unit normal pointing from street to house
    tgt_sb = None
    if sketch and I['sb'] < 10:
        ob = [info[k]['sb'] for k in neighbours(i, 250) if F[k]['properties']['origin'].startswith('план власника') and info[k]['sb'] < 10]
        if len(ob) < 2: ob = [info[k]['sb'] for k in neighbours(i, 250) if info[k]['sb'] < 10 and F[k]['properties']['origin'] == 'ескіз власника'] + [I['sb']]
        tgt_sb = min(6, max(1, statistics.median(ob))) if ob else None
    dev = angdiff(I['ang'], ang, math.pi)
    need = dev > math.radians(2) or (sketch and (abs(L - I['L']) > .3 or abs(W - I['W']) > .3 or tgt_sb is not None and abs(I['sb'] - tgt_sb) > .5)) or not mass_rule(g0)
    if not need: continue
    def build(dx, dy, sc):
        return rect(cx + dx, cy + dy, L * sc, W * sc, ang)
    g1 = build(0, 0, 1)
    if tgt_sb is not None:
        cur = g1.distance(sedge) if not g1.intersects(streets) else -0.01
        delta = tgt_sb - cur
        cx += nrm[0] * delta; cy += nrm[1] * delta
    tang = (math.cos(s['dir']), math.sin(s['dir']))
    best = None
    for sc in (1, 0.92, 0.85, 0.75):
        R_ = 6 if sc > 0.8 else 10
        for a in np.arange(-R_, R_ + 0.01, 0.5):
            for b in np.arange(-R_, R_ + 0.01, 0.5):
                cost = math.hypot(a, b) * (1.0 if tgt_sb is None else 1) + (abs(b) * 1.5 if tgt_sb is not None else 0) + (1 - sc) * 30
                if best and cost >= best[0]: continue
                dx, dy = tang[0] * a + nrm[0] * b, tang[1] * a + nrm[1] * b
                g = build(dx, dy, sc)
                if free(g, i): best = (cost, g, a, b, sc)
        if best: break
    if not best:
        log['kept'].append(dict(id=p['id'], origin=p['origin'], why='no free placement', lng=utm2ll(I['cx'], I['cy'])[0], lat=utm2ll(I['cx'], I['cy'])[1]))
        continue
    g = best[1]; G[i] = g; btree = STRtree(G)
    move = Point(I['cx'], I['cy']).distance(g.centroid)
    f['geometry'] = to_ll(g)
    cx2, cy2, L2, W2, _ = mrr(g)
    p['area_m2'] = round(g.area, 1); p['length_m'] = round(L2, 1); p['width_m'] = round(W2, 1)
    log['changed'].append(dict(id=p['id'], origin=p['origin'], rot_deg=round(math.degrees(dev), 1), move_m=round(move, 2), L=[round(I['L'], 1), round(L2, 1)], W=[round(I['W'], 1), round(W2, 1)],
                               setback=[round(I['sb'], 1), round(g.distance(sedge), 1)], par=par, street=s['id']))
# owner's buildings: list (not change) those crooked to their street or crossing a plot line
for i, f in enumerate(F):
    p = f['properties']; I = info[i]
    if not p['origin'].startswith('план власника') or p.get('special') or not I['s'] or I['s']['d'] > 30: continue
    dev = angdiff(I['ang'], I['s']['dir'], math.pi / 2)
    if math.degrees(dev) > 12 and I['L'] / max(I['W'], .1) > 1.2:
        log['listed_owner'].append(dict(id=p['id'], why='повернутий на %d° до вулиці' % round(math.degrees(dev)), street=I['s']['id'], lng=round(utm2ll(I['cx'], I['cy'])[0], 6), lat=round(utm2ll(I['cx'], I['cy'])[1], 6)))
save_js(dst, h, d, t)
json.dump(log, open(logp, 'w'), ensure_ascii=False, indent=1)
import collections
print('changed', collections.Counter(c['origin'] for c in log['changed']), 'kept', len(log['kept']), 'owner listed', len(log['listed_owner']))
mv = [c['move_m'] for c in log['changed']]; print('move median %.2f max %.2f' % (statistics.median(mv), max(mv)) if mv else '')
