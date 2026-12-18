"""v10b helpers: plan data <-> shapely geometries in UTM 35N (metres)."""
import json, math, numpy as np
from pyproj import Transformer
from shapely.geometry import shape, mapping, Polygon, MultiPolygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, nearest_points, transform as stransform
from shapely import affinity
TU = Transformer.from_crs(4326, 32635, always_xy=True); TL = Transformer.from_crs(32635, 4326, always_xy=True)

def load_js(p):
    s = open(p).read(); i = s.index('{'); j = s.rindex('}')
    return s[:i], json.loads(s[i:j + 1]), s[j + 1:]
def save_js(p, head, d, tail):
    open(p, 'w').write(head + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + tail)

def to_utm(g): return stransform(lambda x, y, z=None: TU.transform(x, y), g)
def to_ll(g, nd=6):
    if g.geom_type in ('Polygon', 'MultiPolygon'):
        typ = g.geom_type; r = to_ll_valid(g, nd)
        if typ == 'MultiPolygon' and r['type'] == 'Polygon': r = {'type': 'MultiPolygon', 'coordinates': [r['coordinates']]}
        return r
    g2 = stransform(lambda x, y, z=None: TL.transform(x, y), g)
    return json.loads(json.dumps(mapping(g2)), parse_float=lambda v: round(float(v), nd))
def geom_ll(gj): return shape(gj)
def U(gj): return to_utm(shape(gj))
def ll2utm(lng, lat): return TU.transform(lng, lat)
def utm2ll(x, y): return TL.transform(x, y)

def rect(cx, cy, L, W, ang):
    """rectangle centred at cx,cy; side L along direction ang (radians), W across."""
    c, s = math.cos(ang), math.sin(ang)
    pts = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]
    return Polygon([(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts])

def mrr(poly):
    """min rotated rectangle -> (cx, cy, L, W, ang of long side)"""
    r = poly.minimum_rotated_rectangle
    if r.geom_type != "Polygon": r = r.buffer(0.01, cap_style=3)
    c = list(r.exterior.coords)[:4]
    e = [(c[(i + 1) % 4][0] - c[i][0], c[(i + 1) % 4][1] - c[i][1]) for i in range(4)]
    l = [math.hypot(*v) for v in e]; k = 0 if l[0] >= l[1] else 1
    ang = math.atan2(e[k][1], e[k][0]); ctr = r.centroid
    return ctr.x, ctr.y, max(l[0], l[1]), min(l[0], l[1]), ang

def angdiff(a, b, period=math.pi):
    d = (a - b) % period
    return min(d, period - d)

def seg_dir(line, pt):
    """direction (radians) of the line segment nearest to pt"""
    cs = list(line.coords); best = None
    for i in range(len(cs) - 1):
        s = LineString([cs[i], cs[i + 1]]); d = s.distance(pt)
        if best is None or d < best[0]: best = (d, math.atan2(cs[i + 1][1] - cs[i][1], cs[i + 1][0] - cs[i][0]))
    return best[1]

import shapely
def to_ll_valid(g, nd=6):
    """lat/lng GeoJSON snapped to a 1e-6 grid so that the rounded geometry stays valid"""
    g2 = stransform(lambda x, y, z=None: TL.transform(x, y), g)
    g2 = shapely.set_precision(g2.buffer(0), 10 ** -nd)
    return json.loads(json.dumps(mapping(g2)), parse_float=lambda v: round(float(v), nd))
