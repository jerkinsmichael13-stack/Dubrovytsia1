"""v9 helpers: owner-screenshot pixel <-> UTM 35N for the three registered views (warps from v9/sketch/sketch.json),
and reading the generated plan-mista-data.js into UTM shapely geometries."""
import json, math, numpy as np, shapely
from shapely.geometry import shape
from pyproj import Transformer
SK = '/home/claude/plan-mista/v9/sketch/'
TU = Transformer.from_crs(4326, 32635, always_xy=True); TW = Transformer.from_crs(32635, 4326, always_xy=True)
VC = {'v1': ((51.5705, 26.5605), 18), 'v2': ((51.5730, 26.5528), 17), 'v3': ((51.5596, 26.5592), 17)}   # our renderings (3000×2200)
RW, RH = 3000, 2200

def merc(lat, lng, z):
    s = 256 * 2 ** z
    return s * (lng + 180) / 360, s * (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2

def unmerc(x, y, z):
    s = 256 * 2 ** z
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / s)))), x / s * 360 - 180

_S = None
def sketch():
    global _S
    if _S is None: _S = json.load(open(SK + 'sketch.json'))
    return _S

def px_to_utm(vk, pts, layer='plan'):
    V = sketch()['views'][vk]; w = np.array(V['warp_' + layer]); (la, ln), z = VC[vk]; cx, cy = merc(la, ln, z)
    out = []
    for x, y in np.asarray(pts, float):
        bx, by = w[:, :2] @ [x, y] + w[:, 2]; a, b = unmerc(cx + bx - RW / 2, cy + by - RH / 2, z); out.append(TU.transform(b, a))
    return np.array(out)

def utm_to_px(vk, pts, layer='plan'):
    V = sketch()['views'][vk]; w = np.array(V['warp_' + layer]); A = np.vstack([w, [0, 0, 1]]); Ai = np.linalg.inv(A)
    (la, ln), z = VC[vk]; cx, cy = merc(la, ln, z); out = []
    for e, n in np.asarray(pts, float):
        lng, lat = TW.transform(e, n); X, Y = merc(lat, lng, z); bx, by = X - cx + RW / 2, Y - cy + RH / 2
        out.append((Ai @ [bx, by, 1])[:2])
    return np.array(out)

def view_poly(vk):
    from shapely.geometry import Polygon
    W, H = sketch()['views'][vk]['owner_size']
    return Polygon(px_to_utm(vk, [(0, 0), (W, 0), (W, H), (0, H)]))

def load_js(path):
    t = open(path).read(); head, body = t.split('=', 1)
    return head, json.loads(body.rstrip().rstrip(';'))

def to_utm_geom(geom):
    return shapely.transform(shape(geom), lambda a: np.c_[TU.transform(a[:, 0], a[:, 1])])
