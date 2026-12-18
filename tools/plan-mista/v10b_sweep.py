"""v10b task 9: sweep of the whole plan.
 1) geometric checks of every building: on a street, overlapping another, crossing the outline of one of the owner's dashed
    plots ('masses') or of his plots ('Ділянки'), crooked to its street (front houses, > 12 deg), parcel lines through a house,
    garden under a house -> sweep_issues.csv (with origin: owner's drawing or our pipeline);
 2) z18 screenshots of every 594 x 371 m tile that has buildings -> contact sheets;
 3) z19 close-ups of the listed spots -> contact sheet.
usage: v10b_sweep.py port data.js outdir"""
import sys, os, json, math, csv, subprocess
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v10b_lib import *
from shapely.strtree import STRtree
from PIL import Image, ImageDraw, ImageFont
port, dpath, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
h, d, t = load_js(dpath)
S = U(d['streets']); sedge = S.boundary
lines = [(f['properties']['id'], U(f['geometry'])) for f in d['street_lines']['features']]
ltree = STRtree([g for _, g in lines])
masses = [(f['properties']['id'], U(f['geometry']).buffer(0)) for f in d['masses']['features']]
plots = [(f['properties']['id'], U(f['geometry']).buffer(0)) for f in d['plots']['features']]
par = U(d['parcels']['features'][0]['geometry']); gard = U(d['gardens']['features'][0]['geometry']).buffer(0)
F = d['buildings']['features']; G = [U(f['geometry']).buffer(0) for f in F]; bt = STRtree(G)
def who(o): return 'власник' if o.startswith('план власника') else 'наш конвеєр'
rows = []
for i, (f, g) in enumerate(zip(F, G)):
    p = f['properties']; c = g.centroid; issues = []
    if g.intersects(S) and g.intersection(S).area > 0.05: issues.append('на вулиці')
    for k in bt.query(g):
        if k > i and G[k].intersection(g).area > 0.05: issues.append('накладається на ' + F[k]['properties']['id'])
    for nm, lst in (('пунктирної ділянки (маси)', masses), ('ділянки власника', plots)):
        for mid, mg in lst:
            if g.intersects(mg):
                fr = g.intersection(mg).area / g.area
                if 0.05 < fr < 0.95: issues.append('перетинає межу %s %s (%d %% всередині)' % (nm, mid, round(fr * 100)))
    if par.intersects(g) and par.intersection(g.buffer(-0.2)).length > 0.5: issues.append('межа садиби через будинок')
    if gard.intersects(g) and gard.intersection(g).area > 0.5: issues.append('сад під будинком')
    if not p.get('special'):
        best = None
        for k in ltree.query(c.buffer(40)):
            dd = lines[k][1].distance(c)
            if dd <= 40 and (best is None or dd < best[0]): best = (dd, k)
        if best and g.distance(sedge) < 12:
            cx, cy, L, W, ang = mrr(g); dev = math.degrees(angdiff(ang, seg_dir(lines[best[1]][1], c), math.pi / 2))
            if dev > 12 and L / max(W, .1) > 1.2: issues.append('повернутий на %d° до вулиці %s' % (round(dev), lines[best[1]][0]))
    for s in issues:
        lng, lat = utm2ll(c.x, c.y)
        rows.append(dict(id=p['id'], origin=p['origin'], who=who(p['origin']), issue=s, lat=round(lat, 6), lng=round(lng, 6)))
with open(out + '/sweep_issues.csv', 'w') as fh:
    w = csv.DictWriter(fh, ['id', 'origin', 'who', 'issue', 'lat', 'lng']); w.writeheader(); w.writerows(rows)
import collections
cnt = collections.Counter((r['who'], r['issue'].split(' ')[0] + ' ' + r['issue'].split(' ')[1]) for r in rows)
print('issues:', dict(cnt))
if '--noshots' in sys.argv: sys.exit()
# 2) tiles
allb = unary_union(G); x0, y0, x1, y1 = allb.bounds
TW, TH = 1600 * 0.3714, 1000 * 0.3714
spec = []; tiles = []
ty = y1
r = 0
while ty > y0:
    tx = x0; c_ = 0
    while tx < x1:
        bx = box(tx, ty - TH, tx + TW, ty)
        if bt.query(bx).size:
            lng, lat = utm2ll(tx + TW / 2, ty - TH / 2)
            name = f'{out}/tile_r{r:02d}_c{c_:02d}.png'; tiles.append((r, c_, name))
            spec.append(dict(out=name, lat=lat, lng=lng, z=18, W=1600, H=1000, dsf=1, nocart=1))
        tx += TW; c_ += 1
    ty -= TH; r += 1
# 3) close-ups of spots (one per building, max 60, owner's and ours)
seen = set(); close = []
for rw in rows:
    if rw['id'] in seen: continue
    seen.add(rw['id']); nm = f"{out}/spot_{len(close):02d}_{rw['id']}.png"
    close.append((nm, rw)); spec.append(dict(out=nm, lat=rw['lat'], lng=rw['lng'], z=19, W=520, H=360, dsf=1, nocart=1))
    if len(close) >= 60: break
json.dump(spec, open(out + '/spec.json', 'w'))
subprocess.run(['python3', '/home/claude/plan-mista/scripts/v10b_shot.py', port, out + '/spec.json'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18); fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except Exception: fnt = fs = ImageFont.load_default()
# contact sheets of tiles: 3 x 4 per sheet, each tile at 50 %
per = 12; sheets = []
for sidx in range(0, len(tiles), per):
    chunk = tiles[sidx:sidx + per]; sh = Image.new('RGB', (3 * 800 + 40, 4 * 500 + 50), 'white'); dr = ImageDraw.Draw(sh)
    for j, (r_, c_, nm) in enumerate(chunk):
        im = Image.open(nm).convert('RGB').resize((800, 500)); X0, Y0 = 10 + (j % 3) * 810, 10 + (j // 3) * 510
        sh.paste(im, (X0, Y0)); dr.text((X0 + 8, Y0 + 6), f'r{r_:02d} c{c_:02d}', fill='black', font=fnt)
    p_ = f'{out}/sweep_sheet_{sidx // per + 1:02d}.jpg'; sh.save(p_, quality=82); sheets.append(p_)
# contact sheet of spots
cols = 5; rows_n = math.ceil(len(close) / cols) or 1
sh = Image.new('RGB', (cols * 530 + 10, rows_n * 410 + 10), 'white'); dr = ImageDraw.Draw(sh)
for j, (nm, rw) in enumerate(close):
    im = Image.open(nm).convert('RGB'); X0, Y0 = 10 + (j % cols) * 530, 10 + (j // cols) * 410
    sh.paste(im, (X0, Y0)); dr.text((X0, Y0 + 362), f"{j:02d} {rw['id']} ({rw['who']})", fill='black', font=fs); dr.text((X0, Y0 + 378), rw['issue'][:70], fill='black', font=fs)
sh.save(f'{out}/sweep_spots.jpg', quality=85)
print('tiles', len(tiles), 'sheets', len(sheets), 'spots', len(close))
