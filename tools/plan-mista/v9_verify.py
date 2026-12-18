"""v9: what changed against v8 — existing buildings must be untouched (except the replaced ones), plots/streets/fields changes summarised.
usage: python3 v9_verify.py <reference v8 data.js> <v9 data.js>"""
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v9_lib import load_js, to_utm_geom, SK
from shapely.ops import unary_union
_, A = load_js(sys.argv[1]); _, B = load_js(sys.argv[2])
DEC = json.load(open(SK + 'decisions.json'))
rep = set(DEC['replaced'])
def key(g): return tuple(np.round(np.array(g.exterior.coords), 2).ravel())
ga = {f['properties']['id']: to_utm_geom(f['geometry']) for f in A['buildings']['features']}
gb = [(f['properties'], to_utm_geom(f['geometry'])) for f in B['buildings']['features']]
kb = {key(g) for p, g in gb if p['origin'] != 'ескіз власника'}
moved = [i for i, g in ga.items() if i not in rep and key(g) not in kb]
gone = [i for i in rep if key(ga[i]) in kb]
print('existing buildings in v8:', len(ga), '| replaced by the sketch:', len(rep), '| unchanged:', len(ga) - len(rep) - len(moved), '| changed:', len(moved), moved[:20])
for i in moved:
    g = ga[i]; best = min(gb, key=lambda t: t[1].centroid.distance(g.centroid))
    print('   ', i, 'nearest now', best[0]['id'], 'centroid shift', round(best[1].centroid.distance(g.centroid), 2), 'area', round(g.area, 1), '->', round(best[1].area, 1))
sk = [g for p, g in gb if p['origin'] == 'ескіз власника']
ST = to_utm_geom(B['streets']); FP = to_utm_geom(B['fieldpaths'])
allb = [g for p, g in gb]
ov = sum(1 for i, g in enumerate(sk) for h in allb if h is not g and g.intersection(h).area > 0.01)
print('sketch houses', len(sk), '| on streets', sum(g.intersection(ST).area > 0.01 for g in sk), '| on field roads', sum(g.intersection(FP).area > 0.01 for g in sk),
      '| overlapping other buildings', ov, '| min distance to street', round(min(g.distance(ST) for g in sk), 2))
for k in ('plots', 'religious', 'masses', 'fields', 'gardens', 'meadows', 'water'):
    ua = unary_union([to_utm_geom(f['geometry']) for f in A[k]['features']]); ub = unary_union([to_utm_geom(f['geometry']) for f in B[k]['features']])
    print(f'{k}: area {ua.area:.0f} -> {ub.area:.0f} m² (lost {ua.difference(ub).area:.0f}, gained {ub.difference(ua).area:.0f})')
sa, sb = to_utm_geom(A['streets']), ST
print(f'streets: {sa.area:.0f} -> {sb.area:.0f} m², old street area kept {sa.intersection(sb).area / sa.area * 100:.2f} %, lines {len(A["street_lines"]["features"])} -> {len(B["street_lines"]["features"])}')
