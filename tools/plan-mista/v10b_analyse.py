"""analyse buildings: squareness to street, size, setback, mass/parcel crossings (UTM)."""
import sys, math, csv, numpy as np
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v10b_lib import *
from shapely.strtree import STRtree
h, d, t = load_js(sys.argv[1]); out = sys.argv[2]; only = sys.argv[3] if len(sys.argv) > 3 else None
streets = U(d['streets']); sedge = streets.boundary
lines = [(f['properties']['id'], U(f['geometry'])) for f in d['street_lines']['features']]
masses = [(f['properties']['id'], U(f['geometry'])) for f in d['masses']['features']]
parc = U(d['parcels']['features'][0]['geometry'])
pl = list(parc.geoms); ptree = STRtree(pl)
B = [(f['properties'], U(f['geometry'])) for f in d['buildings']['features']]
btree = STRtree([g for _, g in B])
rows = []
for i, (p, g) in enumerate(B):
    if only and p['origin'] != only: continue
    cx, cy, L, W, ang = mrr(g); c = Point(cx, cy)
    best = min(lines, key=lambda l: l[1].distance(c)); sd = seg_dir(best[1], c)
    dev = angdiff(ang, sd, math.pi / 2)
    setback = g.distance(sedge) if not g.intersects(streets) else -g.intersection(streets).area
    mx = [m for m, mg in masses if g.intersects(mg) and not mg.buffer(0.05).contains(g)]
    inm = [m for m, mg in masses if mg.buffer(0.05).contains(g)]
    pc = sum(1 for k in ptree.query(g) if pl[k].crosses(g))
    ov = sum(1 for k in btree.query(g) if k != i and B[k][1].intersection(g).area > 0.05)
    rows.append(dict(id=p['id'], origin=p['origin'], street=best[0], dist_axis=round(best[1].distance(c), 1), area=round(g.area, 1), L=round(L, 1), W=round(W, 1),
                     ratio=round(L / max(W, .1), 2), dev_deg=round(math.degrees(dev), 1), setback=round(setback, 2), cross_mass=';'.join(mx), in_mass=';'.join(inm),
                     cross_parcel=pc, overlap_b=ov, lng=round(utm2ll(cx, cy)[0], 6), lat=round(utm2ll(cx, cy)[1], 6)))
with open(out, 'w') as fh:
    w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)
import collections
print(len(rows), 'dev>3:', sum(r['dev_deg'] > 3 for r in rows), 'dev>10:', sum(r['dev_deg'] > 10 for r in rows), 'cross_mass:', sum(bool(r['cross_mass']) for r in rows),
      'cross_parcel:', sum(r['cross_parcel'] > 0 for r in rows), 'on_street:', sum(r['setback'] < 0 for r in rows), 'overlap:', sum(r['overlap_b'] > 0 for r in rows),
      'ratio>2.6:', sum(r['ratio'] > 2.6 for r in rows), 'L>18:', sum(r['L'] > 18 for r in rows), 'W<4:', sum(r['W'] < 4 for r in rows))
