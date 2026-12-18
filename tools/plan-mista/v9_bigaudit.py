"""v9: buildings over 300 m² in the v9 data that are not landmarks (for the owner to check; nothing is changed here).
usage: python3 v9_bigaudit.py <data.js> <out.csv>"""
import sys, csv, json
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v9_lib import load_js, to_utm_geom, view_poly, TW
_, D = load_js(sys.argv[1])
V = {k: view_poly(k) for k in ('v1', 'v2', 'v3')}
rows = []
for f in D['buildings']['features']:
    p = f['properties']
    if p['area_m2'] <= 300 or p['special']: continue
    g = to_utm_geom(f['geometry']); c = g.centroid; lng, lat = TW.transform(c.x, c.y)
    rows.append(dict(id=p['id'], area_m2=p['area_m2'], length_m=p['length_m'], width_m=p['width_m'], origin=p['origin'],
                     in_views=' '.join(k for k, P in V.items() if P.contains(c)), lat=round(lat, 6), lng=round(lng, 6),
                     link=f'plan-mista.html?z=18.5&lat={lat:.5f}&lng={lng:.5f}'))
rows.sort(key=lambda r: -r['area_m2'])
w = csv.DictWriter(open(sys.argv[2], 'w'), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), 'buildings > 300 m² (not landmarks); > 600 m²:', sum(r['area_m2'] > 600 for r in rows), '; origins:', {o: sum(r['origin'] == o for r in rows) for o in {r['origin'] for r in rows}})
