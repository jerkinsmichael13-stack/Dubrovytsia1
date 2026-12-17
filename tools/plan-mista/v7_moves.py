"""compare buildings (by id) between two data files: displacement of centroid and area change; also v7 vs owner drawing via v6 table if needed
usage: v7_moves.py base.js new.js"""
import sys, json, shapely, numpy as np
from shapely.geometry import shape
from pyproj import Transformer
Tu = Transformer.from_crs(4326, 32635, always_xy=True)
def tf(a): x, y = Tu.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
def L(f): return json.loads(open(f).read().split('=', 1)[1].rstrip().rstrip(';'))
A, B = L(sys.argv[1]), L(sys.argv[2])
def bm(D, k='buildings'): return {f['properties']['id']: shapely.transform(shape(f['geometry']), tf) for f in D[k]['features']}
for k in ('buildings', 'masses', 'halls', 'market', 'plots', 'religious', 'bridges'):
    a = {f['properties'].get('id', i): shapely.transform(shape(f['geometry']), tf) for i, f in enumerate(A[k]['features'])}
    b = {f['properties'].get('id', i): shapely.transform(shape(f['geometry']), tf) for i, f in enumerate(B[k]['features'])}
    common = set(a) & set(b)
    mv = []; 
    for i in common:
        d = a[i].centroid.distance(b[i].centroid); da = (b[i].area - a[i].area) / max(a[i].area, 1e-6) * 100
        hd = a[i].hausdorff_distance(b[i])
        if hd > 0.05 or abs(da) > 0.1: mv.append((round(hd, 2), round(d, 2), round(da, 1), i))
    mv.sort(reverse=True)
    print(k, 'a', len(a), 'b', len(b), 'ids equal', set(a) == set(b), 'changed', len(mv), mv[:12])
