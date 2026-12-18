"""v10b task 9: clean ends and junctions of the v9 new streets.
 - s113 (north of Макарівська): square dead end 4 m before the south facade of the owner's building path255
   (the street used to stop beside the building's corner);
 - T-junctions of s113-s119 with older streets: concave corners filled with a 4 m fillet (morphological closing
   restricted to a disc of 16 m around the junction), so the edge has no notch;
 - parcel lines clipped 0.6 m short of every building, gardens 1 m around buildings (after the tidy pass);
Then the layers around every building moved by the tidy pass are repaired: the space the house left (its old footprint + 1 m)
goes back to the field / meadow / garden that surrounds it, and those layers are cut 1 m round the new footprint (as in v6).
usage: v10b_streets.py in.js out.js log.json v9.js"""
import sys, json, math
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v10b_lib import *
src, dst, logp, v9p = sys.argv[1:5]
h, d, t = load_js(src); log = {}
P = U(d['streets'])
LF = {f['properties']['id']: f for f in d['street_lines']['features']}
L = {k: U(f['geometry']) for k, f in LF.items()}
B = {f['properties']['id']: U(f['geometry']) for f in d['buildings']['features']}
# 1) s113 end
b = B['path255']; ln = L['s113']
cs = list(ln.coords)
if cs[0][1] < cs[-1][1]: cs = cs[::-1]          # north end first
north = Point(cs[0]); south = Point(cs[1])
ux, uy = (cs[0][0] - cs[1][0]) / ln.length, (cs[0][1] - cs[1][1]) / ln.length    # unit vector south -> north
# facade: the building's point nearest to the axis, measured along the axis
proj = min(((x - south.x) * ux + (y - south.y) * uy) for x, y in b.exterior.coords)
new_len = proj - 4.0
cut_at = (south.x + ux * new_len, south.y + uy * new_len)
nx, ny = -uy, ux
far = 60
half = Polygon([(cut_at[0] + nx * 8, cut_at[1] + ny * 8), (cut_at[0] - nx * 8, cut_at[1] - ny * 8),
                (cut_at[0] - nx * 8 + ux * far, cut_at[1] - ny * 8 + uy * far), (cut_at[0] + nx * 8 + ux * far, cut_at[1] + ny * 8 + uy * far)])
before = P.area
P = P.difference(half)
if P.geom_type == 'MultiPolygon': P = max(P.geoms, key=lambda g: g.area)
nl = LineString([cut_at, (south.x, south.y)]) if LF['s113']['geometry']['coordinates'][0][1] > LF['s113']['geometry']['coordinates'][-1][1] else LineString([(south.x, south.y), cut_at])
LF['s113']['geometry'] = to_ll(nl)
log['s113_end'] = dict(shortened_m=round(ln.length - nl.length, 2), gap_to_path255_m=round(b.distance(P), 2), area_removed_m2=round(before - P.area, 1))
# 2) junction fillets
added = []
for sid in ['s113']:   # the other new lanes have clean joints (checked on screenshots)
    g = U(LF[sid]['geometry'])
    for e in (Point(g.coords[0]), Point(g.coords[-1])):
        if not any(k != sid and v.distance(e) < 3 for k, v in L.items()): continue
        disc = e.buffer(16)
        closed = P.buffer(4, join_style=1).buffer(-4, join_style=1)
        patch = closed.intersection(disc).difference(P)
        # never fill over a building
        for bid, bg in B.items():
            if bg.distance(e) < 30: patch = patch.difference(bg.buffer(0.6))
        if patch.area > 0.2:
            P = P.union(patch); added.append(dict(street=sid, at=[round(v, 1) for v in e.coords[0]], m2=round(patch.area, 1)))
log['junction_fillets'] = added
if P.geom_type == 'MultiPolygon': P = max(P.geoms, key=lambda g: g.area)
d['streets'] = to_ll_valid(P)
if d['streets']['type'] != 'Polygon': raise SystemExit('streets not a single polygon after snapping')
# 2b) fields / meadows give way to the street where the fillet / cut changed it
for k in ('fields', 'meadows'):
    for f in d[k]['features']:
        g = U(f['geometry']).buffer(0)
        if g.intersects(P) and g.intersection(P).area > 0.05:
            g2 = g.difference(P)
            if abs(g2.area - g.area) > 0.01: f['geometry'] = to_ll(g2 if g2.geom_type == 'MultiPolygon' else MultiPolygon([g2]))
# 2c) repair layers round buildings moved by the tidy pass
_, d9, _ = load_js(v9p)
B9 = {f['properties']['id']: U(f['geometry']) for f in d9['buildings']['features']}
moved = [k for k, g in B.items() if k in B9 and g.symmetric_difference(B9[k]).area > 0.05]
others = unary_union([g.buffer(1.0) for g in B.values()])
lays = []
for k in ('fields', 'meadows', 'gardens'):
    for f in d[k]['features']: lays.append([k, f, U(f['geometry']).buffer(0)])
filled = 0
excl = {'fields': unary_union([U(f['geometry']).buffer(0) for f in d['plots']['features'] + d['masses']['features'] + d['religious']['features'] + d['water']['features']] + [U(d['gardens']['features'][0]['geometry']).buffer(0)]),
        'gardens': unary_union([U(f['geometry']).buffer(0) for f in d['religious']['features'] + d['water']['features'] + d['fields']['features'] + d['meadows']['features']])}
excl['meadows'] = excl['fields']
for k in moved:
    H0 = B9[k].buffer(1.05).difference(others).difference(P)
    if H0.area < 0.5: continue
    best = None
    for L_ in lays:
        H = H0.difference(excl[L_[0]])
        if H.area < 0.5: continue
        share = L_[2].buffer(0.15).intersection(H.boundary).length / max(H.boundary.length, 1e-6)
        if share > 0.3 and (best is None or share > best[0]): best = (share, L_, H)
    if best: best[1][2] = best[1][2].union(best[2]); filled += 1
for k_, f, g in lays:
    near = [B[m].buffer(1.0) for m in moved if B[m].distance(g) < 2]
    if not near and abs(g.area - U(f['geometry']).buffer(0).area) < 0.01: continue
    g2 = g.difference(unary_union(near or [Polygon()]))
    if k_ == 'gardens': g2 = g2.buffer(-0.3).buffer(0.3)
    f['geometry'] = to_ll(g2 if g2.geom_type == 'MultiPolygon' else MultiPolygon([g2]) if g2.geom_type == 'Polygon' else MultiPolygon([q for q in g2.geoms if q.geom_type == 'Polygon']))
log['moved_buildings'] = len(moved); log['old_spots_returned_to_layers'] = filled
# 3) parcel lines and gardens around buildings
allb = unary_union(list(B.values()))
par = U(d['parcels']['features'][0]['geometry'])
n0 = len(par.geoms)
par2 = par.difference(allb.buffer(0.6))
segs = [s for s in (par2.geoms if hasattr(par2, 'geoms') else [par2]) if s.length > 1.0]
d['parcels']['features'][0]['geometry'] = to_ll(MultiLineString(segs))
gd = U(d['gardens']['features'][0]['geometry']).buffer(0)
gd2 = gd.difference(allb.buffer(1.0)).buffer(-0.3).buffer(0.3)   # opening removes the hair-thin spikes left by the cuts
log['parcels'] = dict(lines_before=n0, lines_after=len(segs)); log['gardens_m2_removed'] = round(gd.area - gd2.area, 1)
d['gardens']['features'][0]['geometry'] = to_ll(gd2 if gd2.geom_type == 'MultiPolygon' else MultiPolygon([gd2]))
# check: no building on a street
bad = [k for k, g in B.items() if g.intersects(P) and g.intersection(P).area > 0.01]
log['buildings_on_streets'] = bad
save_js(dst, h, d, t); json.dump(log, open(logp, 'w'), ensure_ascii=False, indent=1); print(json.dumps(log, ensure_ascii=False)[:1500])
