"""v7 post-processing of the exported data (no geometry change): drop unused properties/empty layers to cut the download.
usage: python3 v7_post.py <in.js> <out.js> [reference data.js]
With a reference (the v6 data on main), every street line keeps the period names of the reference line it overlaps most,
so re-laid or re-split lines never gain or lose a name."""
import sys, json
src, dst = sys.argv[1], sys.argv[2]
ref = sys.argv[3] if len(sys.argv) > 3 else None
txt = open(src).read(); head, body = txt.split('=', 1)
D = json.loads(body.rstrip().rstrip(';'))
for f in D['street_lines']['features']:
    f['properties'].pop('anchors', None)          # not read by the page
for k in ('trees', 'hay'):                         # never referenced by plan-mista.js
    if k in D and not D[k].get('features'): D.pop(k)
if ref:
    import shapely, numpy as np
    from shapely.geometry import shape
    from pyproj import Transformer
    Tu = Transformer.from_crs(4326, 32635, always_xy=True)
    def tf(a): x, y = Tu.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
    R = json.loads(open(ref).read().split('=', 1)[1].rstrip().rstrip(';'))
    RL = [(shapely.transform(shape(f['geometry']), tf), f['properties']) for f in R['street_lines']['features']]
    KEYS = ('now', 'pre1919', 'pl', 'ussr', 'jewish', 'jewish_note', 'old_note')
    for f in D['street_lines']['features']:
        g = shapely.transform(shape(f['geometry']), tf)
        for buf in (3.0, 13.0):      # 13 m: lines re-laid by up to 12.2 m in v7
            ov = [(g.intersection(rg.buffer(buf)).length, rp) for rg, rp in RL]
            best = max(ov, key=lambda t: t[0])
            if best[0] > 0.5 * g.length: break
        if best[0] > 0.5 * g.length:
            for k in KEYS:
                if f['properties'].get(k, '') != best[1].get(k, ''):
                    print('name kept from reference:', f['properties']['id'], k, repr(f['properties'].get(k)), '->', repr(best[1].get(k)))
                    f['properties'][k] = best[1].get(k, '')
head = head.replace('версія 6', 'версія 7')
open(dst, 'w').write(head + '=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('bytes', len(txt.encode()), '->', len(open(dst).read().encode()))
