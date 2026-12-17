"""make views json from csv rows (UTM x,y) -> lat/lng.  usage: v7_spots.py in.csv out.json z w h [filter-substring] [max]"""
import sys, csv, json
from pyproj import Transformer
Tw = Transformer.from_crs(32635, 4326, always_xy=True)
rows = list(csv.DictReader(open(sys.argv[1]))); z = float(sys.argv[3]); w = int(sys.argv[4]); h = int(sys.argv[5])
flt = sys.argv[6] if len(sys.argv) > 6 else ''; mx = int(sys.argv[7]) if len(sys.argv) > 7 else 999
out = []
for i, r in enumerate(rows):
    if flt and flt not in r['kind'] + ' ' + r['detail']: continue
    lon, lat = Tw.transform(float(r['x']), float(r['y']))
    out.append(dict(name=f"{len(out):03d}_{r['square']}", lat=round(lat, 7), lng=round(lon, 7), z=z, w=w, h=h, info=r['kind'] + ' ' + r['detail']))
    if len(out) >= mx: break
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
print(len(out))
