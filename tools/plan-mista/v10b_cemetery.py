"""v10b: cemetery outline from the owner's four red lines (registered in v10, cemetery_sketch.json).
West = edge of Воробинська (his line runs along it); north = his line, moved south only as far as needed to stay 1 m clear of
the houses path650/path651; east = up to the field edge and the curved road (his line runs along them; this leaves no paper
strip); south = his line. Corners where the outline leaves the road or the field are rounded (r = 6 m), the south-east corner
follows the curved road with a 10 m fillet. Split Orthodox (north) / Catholic (south) by one straight line midway between the
two chapels, direction = mean of the north and south lines.
usage: v10b_cemetery.py in.js sketch.json out.geojson log.json"""
import sys, json, math, numpy as np
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v10b_lib import *
src, skp, outp, logp = sys.argv[1:5]
h, d, t = load_js(src); sk = json.load(open(skp))
NW, NE, SE, SW = [np.array(c) for c in sk['corners_utm']]
S = U(d['streets']); FLD = unary_union([U(f['geometry']) for f in d['fields']['features'] + d['meadows']['features']])
B = {f['properties']['id']: U(f['geometry']) for f in d['buildings']['features']}
log = {}
# north line clear of the houses
nd = (NE - NW) / np.linalg.norm(NE - NW); nn = np.array([-nd[1], nd[0]])          # nn points north (left of west->east)
shift = 0.0
for bid in ('path650', 'path651', 'path649', 'path652'):
    for x, y in B[bid].exterior.coords:
        s = (np.array([x, y]) - NW) @ nn            # >0 north of the line
        shift = max(shift, -s + 1.0) if -s + 1.0 > 0 and abs((np.array([x, y]) - NW) @ nd) < np.linalg.norm(NE - NW) + 5 else shift
NW2, NE2 = NW - nn * shift, NE - nn * shift
log['north_shift_m'] = round(shift, 2)
# generous quadrilateral: west corners pushed into the street, east corners pushed past field/road edge
wd = (SW - NW2) / np.linalg.norm(SW - NW2); wn = np.array([wd[1], -wd[0]])   # wn points west? check sign below
if (SE - SW) @ wn > 0: wn = -wn
ed = (SE - NE2) / np.linalg.norm(SE - NE2); en = np.array([-ed[1], ed[0]])
if (SW - SE) @ en > 0: en = -en
Qb = Polygon([NW2 + wn * 25 - wd * 0, NE2 + en * 45, SE + en * 45, SW + wn * 25])
# extend the north and south lines to the pushed corners exactly
def line_pt(a, b, p):   # point on line a-b nearest to p
    v = (b - a) / np.linalg.norm(b - a); return a + v * ((p - a) @ v)
Qb = Polygon([line_pt(NW2, NE2, NW2 + wn * 25), line_pt(NW2, NE2, NE2 + en * 45), line_pt(SW, SE, SE + en * 45), line_pt(SW, SE, SW + wn * 25)])
chap = unary_union([B['path353'], B['path354']])
near = Qb.buffer(30)
obst = unary_union([S.buffer(0).intersection(near), FLD.buffer(0).intersection(near)] + [g.buffer(0) for k, g in B.items() if k not in ('path353', 'path354') and g.intersects(near)])
OLD = [U(f['geometry']) for f in d['religious']['features'] if f['properties']['name'] == 'Православне кладовище'][0]
R = unary_union([Qb, OLD.buffer(0)]).difference(obst)
R = max((g for g in getattr(R, 'geoms', [R]) if g.intersects(chap)), key=lambda g: g.area)
R = Polygon(R.exterior)            # no holes (chapels stay on top)
# clean-up: opening r=2 removes slivers that wrapped round the road's dead end; closing r=2 fills notches; exact edges restored
Rf = R.buffer(-2, join_style=1).buffer(2, join_style=1).buffer(2, join_style=1).buffer(-2, join_style=1).difference(obst)
Rf = max(getattr(Rf, 'geoms', [Rf]), key=lambda g: g.area)
Rf = Polygon(Rf.exterior).simplify(0.15)
# close hairline gaps against the street, road and field: grow 0.6 m and cut the obstacles out again
Rf = Rf.buffer(0.6, join_style=2).difference(obst).buffer(0)
Rf = Polygon(max(getattr(Rf, 'geoms', [Rf]), key=lambda g: g.area).exterior)
log['area_m2'] = round(Rf.area); log['old_area_m2'] = round(OLD.area); log['removed_by_cleanup_m2'] = round(R.area - Rf.area, 1)
# split
c1, c2 = np.array(B['path354'].centroid.coords[0]), np.array(B['path353'].centroid.coords[0])
mid = (c1 + c2) / 2
dn = (NE2 - NW2) / np.linalg.norm(NE2 - NW2); ds = (SE - SW) / np.linalg.norm(SE - SW); dv = (dn + ds) / np.linalg.norm(dn + ds)
cut = LineString([mid - dv * 400, mid + dv * 400])
north_half = Polygon([mid - dv * 400, mid + dv * 400, mid + dv * 400 + np.array([-dv[1], dv[0]]) * 400, mid - dv * 400 + np.array([-dv[1], dv[0]]) * 400])
if not north_half.contains(Point(c1)): north_half = Polygon([mid - dv * 400, mid + dv * 400, mid + dv * 400 - np.array([-dv[1], dv[0]]) * 400, mid - dv * 400 - np.array([-dv[1], dv[0]]) * 400])
orth = Rf.intersection(north_half); cath = Rf.difference(north_half)
log['orthodox_m2'] = round(orth.area); log['catholic_m2'] = round(cath.area)
gate = Point(sk['gate_utm']); fun = Point(sk['funeral_utm'])
# gate on the cemetery edge nearest to his dot
gate_on = Rf.exterior.interpolate(Rf.exterior.project(gate))
log['gate_moved_m'] = round(gate.distance(gate_on), 2); log['funeral_to_cemetery_m'] = round(fun.distance(Rf), 1)
fc = {'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'properties': {'n': 'whole'}, 'geometry': to_ll(Rf)},
    {'type': 'Feature', 'properties': {'n': 'orth'}, 'geometry': to_ll(orth)},
    {'type': 'Feature', 'properties': {'n': 'cath'}, 'geometry': to_ll(cath)},
    {'type': 'Feature', 'properties': {'n': 'split'}, 'geometry': to_ll(cut.intersection(Rf))},
    {'type': 'Feature', 'properties': {'n': 'gate'}, 'geometry': to_ll(gate_on)},
    {'type': 'Feature', 'properties': {'n': 'funeral'}, 'geometry': to_ll(fun)}]}
json.dump(fc, open(outp, 'w')); json.dump(log, open(logp, 'w'), indent=1); print(log)
