"""v8: straighten the owner's outlines of churches, the kostel, the synagogue and the chapels — same form as drawn
(cross / apse / L …), but right angles, straight edges, symmetric about the long axis where the drawing is nearly symmetric,
aligned to the building's main axis. Position (centroid) shift <= 1 m, area change <= 5 %.
usage: python3 v8_religious.py <in data.js> <out data.js> <v4 data.js (owner outlines, georeferenced, unchanged)> [report.csv]"""
import sys, json, math, csv, numpy as np, shapely
from shapely.geometry import shape, mapping, Polygon
from shapely.ops import unary_union
from pyproj import Transformer
Tu = Transformer.from_crs(4326, 32635, always_xy=True); Tw = Transformer.from_crs(32635, 4326, always_xy=True)
def tu(a): x, y = Tu.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
def tw(a): x, y = Tw.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
REL = ('Костел', 'церква', 'Церква', 'синагога', 'каплиця')
src, dst, v4f = sys.argv[1], sys.argv[2], sys.argv[3]; rep = sys.argv[4] if len(sys.argv) > 4 else None
V4 = {f['properties']['id']: f for f in json.loads(open(v4f).read().split('=', 1)[1].rstrip().rstrip(';'))['buildings']['features']}
txt = open(src).read(); head, body = txt.split('=', 1); D = json.loads(body.rstrip().rstrip(';'))

def main_axis(P):
    a = np.array(P.exterior.coords); e = np.diff(a, axis=0); L = np.hypot(e[:, 0], e[:, 1]); th = np.arctan2(e[:, 1], e[:, 0])
    c = (L * np.cos(4 * th)).sum(); s = (L * np.sin(4 * th)).sum()
    return math.atan2(s, c) / 4

def rot(a, t):
    c, s = math.cos(t), math.sin(t); return a @ np.array([[c, -s], [s, c]])   # rotate by -t

def orthogonalize(P, tol_deg=28):
    t = main_axis(P); C = np.array(P.centroid.coords[0])
    a = rot(np.array(P.simplify(0.3).exterior.coords)[:-1] - C, t)        # axis frame, open ring
    n = len(a)
    # classify edges
    E = []
    for i in range(n):
        p, q = a[i], a[(i + 1) % n]; d = q - p; L = math.hypot(*d)
        if L < 1e-6: continue
        ang = math.degrees(math.atan2(d[1], d[0])) % 180
        k = 'H' if min(ang, 180 - ang) < tol_deg else ('V' if abs(ang - 90) < tol_deg else 'D')
        E.append(dict(k=k, p=p.copy(), q=q.copy(), L=L))
    # merge consecutive H/H or V/V (collinear runs)
    M = []
    for e in E:
        if M and M[-1]['k'] == e['k'] and e['k'] != 'D':
            m = M[-1]; m['q'] = e['q']; m['parts'].append(e)
        else:
            e = dict(e); e['parts'] = [dict(e)]; M.append(e)
    if len(M) > 1 and M[0]['k'] == M[-1]['k'] and M[0]['k'] != 'D':
        M[0]['parts'] = M[-1]['parts'] + M[0]['parts']; M[0]['p'] = M[-1]['p']; M.pop()
    for m in M:   # representative coordinate (length weighted)
        if m['k'] == 'H': m['v'] = sum(pp['L'] * (pp['p'][1] + pp['q'][1]) / 2 for pp in m['parts']) / sum(pp['L'] for pp in m['parts'])
        if m['k'] == 'V': m['v'] = sum(pp['L'] * (pp['p'][0] + pp['q'][0]) / 2 for pp in m['parts']) / sum(pp['L'] for pp in m['parts'])
    # symmetry about the long axis: pair H values (and V values) mirrored about the extent midpoint
    for k, ax in (('H', 1), ('V', 0)):
        vals = [m for m in M if m['k'] == k]
        if len(vals) < 2: continue
        lo = min(m['v'] for m in vals); hi = max(m['v'] for m in vals); c = (lo + hi) / 2
        used = set()
        for i, m in enumerate(vals):
            if i in used: continue
            best = None
            for j, o in enumerate(vals):
                if j == i or j in used: continue
                d = abs((m['v'] - c) + (o['v'] - c))
                if d < 0.9 and (best is None or d < best[0]): best = (d, j)
            if best:
                j = best[1]; o = vals[j]; h = (abs(m['v'] - c) + abs(o['v'] - c)) / 2
                m['v'] = c + math.copysign(h, m['v'] - c); o['v'] = c + math.copysign(h, o['v'] - c); used |= {i, j}
            elif abs(m['v'] - c) < 0.6: m['v'] = c
    # rebuild vertices at the junction of consecutive merged edges
    V = []
    for i in range(len(M)):
        A, B = M[i], M[(i + 1) % len(M)]; corner = A['q']
        if A['k'] == 'H' and B['k'] == 'V': V.append((B['v'], A['v']))
        elif A['k'] == 'V' and B['k'] == 'H': V.append((A['v'], B['v']))
        elif A['k'] == 'H' and B['k'] == 'D': V.append((corner[0], A['v']))
        elif A['k'] == 'D' and B['k'] == 'H': V.append((corner[0], B['v']))
        elif A['k'] == 'V' and B['k'] == 'D': V.append((A['v'], corner[1]))
        elif A['k'] == 'D' and B['k'] == 'V': V.append((B['v'], corner[1]))
        else: V.append(tuple(corner))
    b = rot(np.array(V), -t) + C
    Q = Polygon(b)
    if not Q.is_valid: Q = shapely.make_valid(Q); Q = max([g for g in getattr(Q, 'geoms', [Q]) if g.geom_type == 'Polygon'], key=lambda g: g.area)
    return Q, math.degrees(t)

rows = []
others = [shapely.transform(shape(f['geometry']), tu) for f in D['buildings']['features'] if not (f['properties'].get('special') and any(r in f['properties']['special'] for r in REL))]
OTH = unary_union(others); ST = shapely.transform(shape(D['streets']), tu)
for f in D['buildings']['features']:
    p = f['properties']; sp = p.get('special') or ''
    if not any(r in sp for r in REL): continue
    P = shapely.transform(shape(V4[p['id']]['geometry']), tu)      # the owner's outline as drawn (v4: georeference only)
    P0 = shapely.transform(shape(f['geometry']), tu)              # what main showed
    Q, ax = orthogonalize(P)
    # keep size: rescale about the centroid to the drawn area, keep the drawn centroid
    s = math.sqrt(P.area / Q.area); Q = shapely.affinity.scale(Q, s, s, origin=Q.centroid)
    Q = shapely.affinity.translate(Q, P.centroid.x - Q.centroid.x, P.centroid.y - Q.centroid.y)
    dA = (Q.area / P.area - 1) * 100; dC = P.centroid.distance(Q.centroid); hd = P.hausdorff_distance(Q)
    a = np.array(Q.exterior.coords); e = np.diff(a, axis=0)
    angs = [abs(math.degrees(math.acos(np.clip(np.dot(e[i - 1], e[i]) / np.linalg.norm(e[i - 1]) / np.linalg.norm(e[i]), -1, 1))) - 90) for i in range(len(e))]
    ov_b = Q.intersection(OTH).area; ov_s = Q.intersection(ST).area
    rows.append(dict(id=p['id'], name=sp, vertices_before=len(P.exterior.coords) - 1, vertices_after=len(Q.exterior.coords) - 1,
                     axis_deg=round(ax, 1), area_before=round(P.area, 1), area_after=round(Q.area, 1), area_change_pct=round(dA, 2),
                     centroid_shift_m=round(dC, 2), max_outline_shift_m=round(hd, 2), corners=len(angs), worst_corner_dev_deg=round(max(angs), 2), shift_from_main_m=round(P0.centroid.distance(Q.centroid), 2),
                     overlap_other_buildings_m2=round(ov_b, 2), overlap_streets_m2=round(ov_s, 2)))
    g = shapely.transform(Q, tw); m = mapping(g)
    f['geometry'] = {'type': 'Polygon', 'coordinates': [[[round(x, 7), round(y, 7)] for x, y in m['coordinates'][0]]]}
    p['area_m2'] = round(Q.area, 1)
open(dst, 'w').write(head + '=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n')
for r in rows: print(r)
if rep:
    with open(rep, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
