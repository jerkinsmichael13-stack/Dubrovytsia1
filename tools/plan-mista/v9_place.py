"""v9: houses from the owner's sketch of 2026-12-18.
usage:
  python3 v9_place.py decide <reference data.js>      -> v9/sketch/decisions.json  (which rectangles are new / already present,
                                                         which buildings his sketch replaces)
  python3 v9_place.py place  <pass-1 data.js>          -> v9/sketch/sketch_buildings.json (new houses, UTM)
Rules (owner): approximate location and shape; keep his size and aspect; long side parallel or perpendicular to the nearest
street (whichever is nearer to how he drew it; when the street runs diagonally, as the neighbouring houses stand);
houses on the street keep the setback of their neighbours; never on a street, field road, water, church ground, market,
or another building (≥ 0.5 m apart); existing buildings are not moved.
Replacements (owner's request with view 3: "there were no such big buildings"): an owner shape ≥ 400 m² under his rectangles is
replaced by them — in view 3 always, elsewhere only if it is ≥ 3× the area of the rectangles on it; in view 3 a house found
automatically on the photo ('за аерофото') under his rectangle is replaced by his rectangle."""
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v9_lib import sketch, load_js, to_utm_geom, SK, TW
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, nearest_points
from shapely.strtree import STRtree
from shapely import affinity
from collections import Counter, defaultdict
mode, src = sys.argv[1], sys.argv[2]
_, D = load_js(src)
S = sketch()
SOURCE = 'owner-sketch-2026-12-18'
ORIGIN = 'ескіз власника'
VORDER = {'v1': 0, 'v2': 1, 'v3': 2}       # v1 is the closest zoom
B = [(f['properties'], to_utm_geom(f['geometry'])) for f in D['buildings']['features']]

def mrr(p):
    xy = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    e1 = xy[1] - xy[0]; e2 = xy[2] - xy[1]
    if np.linalg.norm(e1) >= np.linalg.norm(e2): return np.linalg.norm(e1), np.linalg.norm(e2), np.degrees(np.arctan2(e1[1], e1[0]))
    return np.linalg.norm(e2), np.linalg.norm(e1), np.degrees(np.arctan2(e2[1], e2[0]))

def rects():
    """owner rectangles, deduplicated between views (the closer zoom wins)"""
    R = [dict(r, g=Polygon(r['utm']).buffer(0)) for r in S['rects']]
    R.sort(key=lambda r: (VORDER[r['view']], r['id']))
    keep, dup = [], []
    for r in R:
        d = [k for k in keep if k['view'] != r['view'] and k['g'].intersection(r['g']).area > 0.3 * min(k['g'].area, r['g'].area)]
        if d: dup.append((r['id'], d[0]['id'])); continue
        keep.append(r)
    return keep, dup

if mode == 'decide':
    R, dup = rects()
    T = STRtree([g for p, g in B])
    on = defaultdict(list)                      # building index -> rects on it
    best = {}
    for r in R:
        cand = []
        for j in T.query(r['g']):
            p, b = B[j]; f = r['g'].intersection(b).area / min(r['g'].area, b.area)
            if f > 0: cand.append((f, j))
        best[r['id']] = max(cand) if cand else (0.0, None)
        for f, j in cand:
            if f >= 0.3: on[j].append(r)
    replaced = {}
    for j, rs in on.items():
        p, b = B[j]; ra = sum(r['g'].area for r in rs); views = {r['view'] for r in rs}
        own = p['origin'] == 'план власника' and not p['special']
        if own and p['area_m2'] >= 400 and ('v3' in views or p['area_m2'] >= 3 * ra):
            replaced[p['id']] = dict(kind='owner_oversized', area_m2=p['area_m2'], length_m=p['length_m'], width_m=p['width_m'], rects=[r['id'] for r in rs],
                                     rects_area_m2=round(ra, 1), centroid=list(b.centroid.coords[0]))
        elif p['origin'].startswith('за аерофото') and views == {'v3'}:
            replaced[p['id']] = dict(kind='photo_redrawn', area_m2=p['area_m2'], length_m=p['length_m'], width_m=p['width_m'], rects=[r['id'] for r in rs],
                                     rects_area_m2=round(ra, 1), centroid=list(b.centroid.coords[0]))
    # view 3: houses found automatically on the photo that lie on one of his new roads (yellow) give way to the road
    NS = json.load(open(SK + 'new_streets.json'))['lines']
    for o in NS:
        if o['view'] != 'v3': continue
        body = LineString(o['utm']).buffer({'lane': 3.0, 'ordinary': 4.5}[o['cls']] + 0.5, cap_style=2)
        for j in T.query(body):
            p, b = B[j]
            if p['origin'].startswith('за аерофото') and b.intersects(body) and p['id'] not in replaced:
                replaced[p['id']] = dict(kind='photo_on_new_street', area_m2=p['area_m2'], length_m=p['length_m'], width_m=p['width_m'], rects=[], street=o['id'],
                                         rects_area_m2=0, centroid=list(b.centroid.coords[0]))
    # one-to-one matching of his rectangles with buildings already on the plan (he drew every house he saw; an existing house
    # explains at most one rectangle). Overlap ≥ 0.3 first; then, for the photo/plan offsets of a few metres, a house of similar size
    # whose centre is within DMAX of the rectangle's centre.
    DMAX = {'v1': 9.0, 'v2': 12.0, 'v3': 12.0}
    # a rectangle that touches a house of similar size (gap ≤ 1 m, centres ≤ 14 m apart) is taken as that house: real neighbours
    # stand apart, and his rectangles are a few metres off the plan here and there (photo vs owner's plan)
    pairs = []
    for r in R:
        for j in T.query(r['g'].buffer(14.0)):
            p, b = B[j]
            if p['id'] in replaced and replaced[p['id']]['kind'] == 'owner_oversized': continue
            f = r['g'].intersection(b).area / min(r['g'].area, b.area)
            dd = r['g'].centroid.distance(b.centroid); ar = b.area / r['g'].area
            if f >= 0.3: pairs.append((1 + f, r['id'], j, f, dd))
            elif dd <= DMAX[r['view']] and 1 / 3 <= ar <= 3: pairs.append((1 - dd / DMAX[r['view']], r['id'], j, f, dd))
            elif r['g'].distance(b) <= 1.0 and dd <= 14.0 and 1 / 3 <= ar <= 3: pairs.append((0.5 * (1 - dd / 14.0), r['id'], j, f, dd))
    pairs.sort(key=lambda t: -t[0]); used_r, used_b, match = set(), set(), {}
    for q, rid, j, f, dd in pairs:
        if rid in used_r or j in used_b: continue
        used_r.add(rid); used_b.add(j); match[rid] = (j, f, dd)
    RID = {r['id']: r for r in R}
    for rid, (j, f, dd) in match.items():      # view 3: a photo-found house matched to his rectangle is redrawn by it
        p, b = B[j]
        if RID[rid]['view'] == 'v3' and p['origin'].startswith('за аерофото') and p['id'] not in replaced:
            replaced[p['id']] = dict(kind='photo_redrawn', area_m2=p['area_m2'], length_m=p['length_m'], width_m=p['width_m'], rects=[rid],
                                     rects_area_m2=round(RID[rid]['g'].area, 1), centroid=list(b.centroid.coords[0]), match_dist_m=round(dd, 1))
    dec = []
    for r in R:
        if r['id'] in match:
            j, f, dd = match[r['id']]; bid = B[j][0]['id']
            st = 'replaces' if bid in replaced else 'present'
        else:
            # not matched: new; if it lies on an oversized shape being replaced, it 'replaces' it
            hit = [k for k, v in replaced.items() if r['id'] in v['rects']]
            j, f, dd = (None, best[r['id']][0], None); bid = hit[0] if hit else None
            st = 'replaces' if hit else 'new'
        dec.append(dict(id=r['id'], view=r['view'], status=st, overlap=round(f, 2), match_dist_m=None if dd is None else round(dd, 1), building=bid,
                        building_origin=(B[j][0]['origin'] if j is not None else None), area_m2=round(r['g'].area, 1)))
    out = dict(rects=dec, duplicates=dup, replaced=replaced)
    json.dump(out, open(SK + 'decisions.json', 'w'), ensure_ascii=False, indent=1)
    print('rects', len(S['rects']), 'after dedup', len(R), 'dups', dup)
    print(Counter((d['view'], d['status']) for d in dec))
    print('replaced', {k: (v['kind'], v['area_m2'], v['rects']) for k, v in replaced.items()})
    sys.exit()

# ---------------- place
DEC = json.load(open(SK + 'decisions.json'))
R, _ = rects(); RB = {r['id']: r for r in R}
todo = [d for d in DEC['rects'] if d['status'] in ('new', 'replaces')]
ST = to_utm_geom(D['streets']); FP = to_utm_geom(D['fieldpaths'])
edge = ST.boundary
HARD = [ST.buffer(0.8), FP.buffer(0.3)]
for k in ('water', 'market', 'halls', 'religious'):
    for f in D[k]['features']: HARD.append(to_utm_geom(f['geometry']).buffer(0.3))
HARDU = unary_union(HARD)
inner = to_utm_geom(D['frame_inner']).buffer(-2)
PL = [to_utm_geom(f['geometry']) for f in D['plots']['features']]
plot_edges = unary_union([p.boundary for p in PL])
parcel = unary_union([to_utm_geom(f['geometry']) for f in D['parcels']['features']]) if D['parcels']['features'] else LineString()
SLN = [(f['properties'], to_utm_geom(f['geometry'])) for f in D['street_lines']['features']]
Bg = [g for p, g in B]; BT = STRtree(Bg)
placed = []

def tangent_at(pt):
    q = nearest_points(edge, pt)[0]
    comps = [edge] if edge.geom_type == 'LineString' else list(edge.geoms)
    Lc = min(comps, key=lambda c: c.distance(q)); u = Lc.project(q)
    a = np.array(Lc.interpolate(max(0, u - 6)).coords[0]); b = np.array(Lc.interpolate(min(Lc.length, u + 6)).coords[0]); t = b - a
    return np.array(q.coords[0]), t / (np.linalg.norm(t) + 1e-9)

def angdiff(a, b):
    d = abs((a - b + 90) % 180 - 90); return d          # 0..90 between two axes

def mk(c, L, Wd, th):
    R_ = box(-L / 2, -Wd / 2, L / 2, Wd / 2); R_ = affinity.rotate(R_, th, origin=(0, 0)); return affinity.translate(R_, c[0], c[1])

def neighbours(c, side_n, q0):
    """existing houses facing the same street edge on the same side, nearest 6 along the street within 70 m:
    their setback (distance to the street edge) and how they stand to the street"""
    res = []
    for j in BT.query(Point(c).buffer(70)):
        p, g = B[j]
        if p['special'] or p['id'] in DEC['replaced']: continue
        d = g.distance(ST)
        if d > 12: continue
        q, t = tangent_at(g.centroid); nb_ = np.array([-t[1], t[0]])
        if (np.array(g.centroid.coords[0]) - q) @ nb_ < 0: nb_ = -nb_
        if nb_ @ side_n < 0.7 or (q - q0) @ side_n > 3 or (q0 - q) @ side_n > 3 or np.linalg.norm(q - q0) > 70: continue   # same edge, same side
        L, Wd, a = mrr(g)
        res.append((np.linalg.norm(q - q0), d, angdiff(a, np.degrees(np.arctan2(t[1], t[0]))), L / max(Wd, 0.1)))
    res.sort()
    return [x[1:] for x in res[:6]]

def ok(g, others):
    if g.intersects(HARDU) or not inner.contains(g): return False
    for j in BT.query(g.buffer(0.5)):
        if B[j][0]['id'] in DEC['replaced']: continue
        if g.distance(Bg[j]) < 0.5: return False
    return all(g.distance(o) >= 0.5 for o in others)

log = []
for d in sorted(todo, key=lambda d: (VORDER[d['view']], d['id'])):
    r = RB[d['id']]; g0 = r['g']
    L0, W0, a0 = mrr(g0); c = np.array(g0.centroid.coords[0])
    # size: the inner edge of his 2-px stroke (the rectangle is drawn around the roof), then capped at an ordinary house of the
    # 1930s (long side ≤ 24 m, width ≤ 12 m, ≤ 250 m²: the long side is shortened first) — he asked for no oversized buildings; his rectangles drawn at the lower
    # zooms are systematically larger (view 3: median 258 m² against 144 m² in view 1)
    mpp = S['views'][d['view']]['m_per_px']
    L, Wd = max(L0 - 2 * mpp, 3.0), max(W0 - 2 * mpp, 3.0)
    L2 = min(L, 24.0); W2 = min(Wd, 12.0)
    if L2 * W2 > 250.0: W2 = max(250.0 / L2, min(Wd, 6.0))
    capped = (L2, W2) != (L, Wd); L, Wd = L2, W2
    q, t = tangent_at(Point(c)); n = np.array([-t[1], t[0]])
    if (c - q) @ n < 0: n = -n
    ts = np.degrees(np.arctan2(t[1], t[0])); dist0 = g0.distance(ST)
    dev = angdiff(a0, ts); how = ''
    nb = neighbours(c, n, q) if dist0 < 40 else []
    if dist0 >= 40: th = a0; how = 'як намальовано (далеко від вулиці)'
    elif L / Wd < 1.2: th = ts; how = 'майже квадрат: сторона вздовж вулиці'
    elif dev <= 35: th = ts; how = 'довгою стороною вздовж вулиці'
    elif dev >= 55: th = ts + 90; how = 'торцем до вулиці'
    else:
        el = [x for x in nb if x[2] >= 1.3]
        par = sum(1 for x in el if x[1] <= 35); per = sum(1 for x in el if x[1] >= 55)
        th = ts + 90 if per >= par else ts
        how = ('торцем до вулиці' if per >= par else 'довгою стороною вздовж вулиці') + f' (вулиця навскіс до рисунка; як сусіди: {per} торцем, {par} вздовж)'
    g = mk(c, L, Wd, th)
    front = dist0 < 12
    if front:
        sb = [x[0] for x in nb]
        s_t = float(np.clip(np.median(sb), 0.8, 6.0)) if len(sb) >= 2 else float(np.clip(g.distance(ST), 0.8, 6.0))
        # slide along the normal until the distance to the street edge is s_t
        for _ in range(3):
            dcur = g.distance(ST)
            if g.intersects(ST): dcur = -g.intersection(ST.buffer(0)).area / max(L, Wd)    # rough: push out
            g = affinity.translate(g, *(n * (s_t - dcur)))
        how += f'; відступ від вулиці {s_t:.1f} м (сусіди: {len(sb)})'
    else:
        if g.distance(ST) < 0.8: g = affinity.translate(g, *(n * (0.8 - g.distance(ST) + 0.1)))
    base = g; best = None
    tt = np.array([np.cos(np.radians(th)), np.sin(np.radians(th))])
    for scale in (1.0, 0.9, 0.8):
        gg = affinity.scale(base, scale, 1.0, origin='centroid') if scale < 1 else base   # shorten along x of the box frame only
        if scale < 1: gg = mk(np.array(base.centroid.coords[0]), L * scale, Wd, th)
        for u in np.arange(-8, 8.01, 0.5):
            for v in np.arange(-3, 3.01, 0.5):
                cost = abs(u) + 2 * abs(v) + (0 if scale == 1 else 20 * (1 - scale))
                if best is not None and cost >= best[0]: continue
                h = affinity.translate(gg, *(t * u + n * v))
                if not ok(h, placed): continue
                if h.crosses(parcel) or h.intersects(parcel): cost += 3
                if h.intersects(plot_edges): cost += 3
                if best is None or cost < best[0]: best = (cost, h, u, v, scale)
        if best is not None: break
    if best is None:
        log.append(dict(id=d['id'], status='не вдалося поставити', how=how)); print('UNPLACED', d['id']); continue
    cost, h, u, v, scale = best
    placed.append(h)
    shift = float(np.linalg.norm(np.array(h.centroid.coords[0]) - c))
    Lh, Wh, _ = mrr(h)
    log.append(dict(id=d['id'], view=d['view'], status=d['status'], how=how, shift_m=round(shift, 1), shortened=scale < 1, capped=bool(capped), drawn_l_w_m=[round(L0, 1), round(W0, 1)],
                    area_m2=round(h.area, 1), length_m=round(Lh, 1), width_m=round(Wh, 1), drawn_area_m2=round(g0.area, 1),
                    utm=[list(map(lambda z: round(z, 2), xy)) for xy in h.exterior.coords]))
out = dict(source=SOURCE, origin=ORIGIN, buildings=[x for x in log if 'utm' in x], unplaced=[x for x in log if 'utm' not in x])
json.dump(out, open(SK + 'sketch_buildings.json', 'w'), ensure_ascii=False, indent=1)
sh = np.array([x['shift_m'] for x in out['buildings']])
print('placed', len(out['buildings']), 'unplaced', len(out['unplaced']), 'shift median', np.median(sh), 'p90', np.percentile(sh, 90), 'max', sh.max(),
      'shortened', sum(x['shortened'] for x in out['buildings']), 'capped to house size', sum(x['capped'] for x in out['buildings']))
print(Counter(x['how'].split(' (')[0].split(';')[0] for x in out['buildings']))
