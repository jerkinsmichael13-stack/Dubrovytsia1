"""v9: names on the streets added from the owner's sketch. The export names every line by OpenStreetMap (modern name) and copies the
period names of that modern street from street_names_match.csv; for a newly drawn piece the period names are not known, so only the
modern name is kept. A line is 'new' if less than half of it lies within 3 m of a v8 street axis.
usage: python3 v9_names.py <reference v8 data.js> <in.js> <out.js>"""
import sys, json
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v9_lib import load_js, to_utm_geom
from shapely.ops import unary_union
_, A = load_js(sys.argv[1]); head, B = load_js(sys.argv[2])
old = unary_union([to_utm_geom(f['geometry']) for f in A['street_lines']['features']]).buffer(3.0)
KEYS = ('pre1919', 'pl', 'ussr', 'jewish', 'jewish_note', 'old_note')
for f in B['street_lines']['features']:
    g = to_utm_geom(f['geometry']); p = f['properties']
    if g.intersection(old).length < 0.5 * g.length:
        cleared = {k: p[k] for k in KEYS if p.get(k)}
        for k in KEYS: p[k] = ''
        print('new line', p['id'], p['cls'], round(g.length), 'modern name:', repr(p['now']), '| period names cleared:', cleared)
open(sys.argv[3], 'w').write(head + '=' + json.dumps(B, ensure_ascii=False, separators=(',', ':')) + ';\n')
