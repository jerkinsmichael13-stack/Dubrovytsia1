"""v10b: market halls / park / café 19, plac św. Jana, cemetery, numbered buildings, names of the v9 lanes.
Geometry sources: the owner's SVG zones already in the data (market path39 -> 'market', his plot path40 -> park; the notch in
his plot path46 in front of the kostel -> plac św. Jana), his buildings unchanged (only numbers attached), his red cemetery
lines (v10b_cemetery.py). Nothing is traced from his freehand marks.
usage: v10b_apply.py in.js cemetery.geojson out.js log.json"""
import sys, json, math, numpy as np
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v10b_lib import *
from shapely.ops import polylabel
src, cemp, dst, logp = sys.argv[1:5]
h, d, t = load_js(src); log = {}
BF = {f['properties']['id']: f for f in d['buildings']['features']}
BG = {k: U(f['geometry']) for k, f in BF.items()}
S = U(d['streets'])
M = U(d['market']['features'][0]['geometry'])

# ---- 1. halls: neat rectangles on the square's axes (axis of the west street s46/s47 and of path181: 73 deg) ----
a = math.radians(73.0); u = np.array([math.cos(a), math.sin(a)]); v = np.array([math.sin(a), -math.cos(a)])
o = np.array(M.centroid.coords[0])
def frame_rect(u0, u1, v0, v1):
    return Polygon([tuple(o + u * uu + v * vv) for uu, vv in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
HALLS = [('Гала (західний ряд, північна)', -8, 18, -28.5, -19.5), ('Гала (західний ряд, південна)', -50, -14, -28.5, -19.5),
         ('Гала (північна)', 24, 52, -12.5, 13), ('Гала (середня)', -8, 18, -12.5, 13), ('Гала (південна)', -50, -14, -12.5, 13)]
inner = M.buffer(-3)
halls = []
for name, u0, u1, v0, v1 in HALLS:
    g = frame_rect(u0, u1, v0, v1)
    assert inner.contains(g), name
    assert not any(g.intersects(bg) for bg in BG.values()), name
    halls.append({'type': 'Feature', 'properties': {'name': 'Торгова гала', 'part': name, 'note': 'на плані-спогаді ринку — «Hale», власник позначив гали в західній частині площі; розмір і розташування орієнтовні'}, 'geometry': to_ll(g)})
log['halls'] = [dict(part=hh['properties']['part'], m2=round(U(hh['geometry']).area)) for hh in halls]
log['halls_removed'] = [f['properties']['name'] for f in d['halls']['features']]
d['halls'] = {'type': 'FeatureCollection', 'features': halls}

# ---- 2. park = owner's plot path40 (east part of the block) ----
P40 = [U(f['geometry']) for f in d['plots']['features'] if f['properties']['id'] == 'path40'][0]
# only the part east of the market's east edge and of path181 (path40 also holds the thin strips between the market and the streets)
fr = lambda c: ((np.array(c) - o) @ u, (np.array(c) - o) @ v)
mv = [fr(c) for c in M.exterior.coords]
se = max((q for q in mv if q[0] < 0), key=lambda q: q[1])            # south-east corner of the square
ne = max((q for q in mv if 0 <= q[0] < 20), key=lambda q: q[1])      # where the square meets path181
b181 = [fr(c) for c in BG['path181'].minimum_rotated_rectangle.exterior.coords]
v181 = max(q[1] for q in b181); u181 = min(q[0] for q in b181)
vfar = ne[1] + (se[1] - ne[1]) * (-200 - ne[0]) / (se[0] - ne[0])
west = Polygon([tuple(o + u * uu + v * vv) for uu, vv in ((-200, vfar), ne, (u181, v181), (200, v181), (200, -200), (-200, -200))])
park = P40.difference(west).difference(BG['path181'].buffer(0.4)).difference(M).difference(S)
log['park_west_edge'] = dict(se=[round(x, 1) for x in se], ne=[round(x, 1) for x in ne], path181_east_v=round(v181, 1))
park = max(getattr(park, 'geoms', [park]), key=lambda g: g.area)
d['park'] = {'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'name': 'Парк', 'src': 'ділянка власника path40'}, 'geometry': to_ll(park)}]}
log['park_m2'] = round(park.area)

# ---- 3. café 19: octagon 11 m across at the centre of the owner's diamond path57 ----
c = BG['path57'].centroid; R = 11 / 2 / math.cos(math.pi / 8)
oct_ = Polygon([(c.x + R * math.cos(a + math.pi / 8 + k * math.pi / 4), c.y + R * math.sin(a + math.pi / 8 + k * math.pi / 4)) for k in range(8)])
assert park.buffer(0.5).contains(oct_)
assert not any(oct_.intersects(g) for k, g in BG.items() if k != 'path57')
BF['path57']['geometry'] = to_ll(oct_)
BF['path57']['properties'].update(area_m2=round(oct_.area, 1), length_m=11.0, width_m=11.0)
log['cafe'] = dict(m2_before=round(BG['path57'].area, 1), m2=round(oct_.area, 1), centre_kept=True)
BG['path57'] = oct_

# ---- 4. numbers from the memory plan (legend 1-25) on the owner's buildings, positions unchanged ----
NUM = {'path501': '8A', 'path505': '8B', 'path502': '10', 'path500': '11', 'path56': '12', 'path22': '13', 'path64': '14', 'path57': '19'}
for k, n in NUM.items(): BF[k]['properties']['num'] = n
log['numbers'] = NUM

# ---- 5. plac św. Jana: the notch in the owner's plot path46 in front of the kostel ----
p = Point(*ll2utm(26.5681009, 51.5709046))
K = [U(f['geometry']) for f in d['religious']['features'] if f['properties']['name'] == 'Територія костелу'][0]
others = unary_union([U(f['geometry']).buffer(0) for f in d['plots']['features']] + [K.buffer(0), S.buffer(0)] + [g.buffer(0) for g in BG.values() if g.distance(p) < 80])
Z = p.buffer(45).difference(others)
Z = [g for g in getattr(Z, 'geoms', [Z]) if g.contains(p)][0]
Z = Z.buffer(-1.2, join_style=2).buffer(1.2, join_style=2)
Z = [g for g in getattr(Z, 'geoms', [Z]) if g.contains(p)][0]
Z = Z.buffer(-0.4, join_style=2)
on_it = [k for k, g in BG.items() if g.intersects(Z)]
d['squares'] = {'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'name': 'Площа св. Яна', 'pl': 'plac św. Jana', 'note': 'вільне місце перед брамою костелу на плані власника'}, 'geometry': to_ll(Z)}]}
log['plac'] = dict(m2=round(Z.area), buildings_on_it=on_it)

# ---- 6. cemetery ----
CF = {f['properties']['n']: shape(f['geometry']) for f in json.load(open(cemp))['features']}
whole, orth, cath = U(mapping(CF['whole'])), U(mapping(CF['orth'])), U(mapping(CF['cath']))
rel = [f for f in d['religious']['features'] if f['properties']['name'] != 'Православне кладовище']
rel += [{'type': 'Feature', 'properties': {'name': 'Православне кладовище', 'kind': 'christian_cemetery', 'part': 'orth', 'note': 'межа між православною й католицькою частинами проведена приблизно — прямою посередині між каплицями'}, 'geometry': to_ll(orth)},
        {'type': 'Feature', 'properties': {'name': 'Католицьке кладовище', 'kind': 'christian_cemetery', 'part': 'cath', 'note': 'межа між православною й католицькою частинами проведена приблизно — прямою посередині між каплицями'}, 'geometry': to_ll(cath)}]
d['religious']['features'] = rel
gate, fun = U(mapping(CF['gate'])), U(mapping(CF['funeral']))
d['cem_points'] = {'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'properties': {'name': 'Брама православного кладовища', 'kind': 'gate'}, 'geometry': to_ll(gate)},
    {'type': 'Feature', 'properties': {'name': 'Місце зйомки фото «Міське кладовище. Невідомий похорон»', 'kind': 'photo', 'photo': 'LVWPxA0'}, 'geometry': to_ll(fun)}]}
# plots, gardens, parcel lines under the new outline give way to it
clipped = []
for f in d['plots']['features']:
    g = U(f['geometry']).buffer(0)
    if g.intersects(whole) and g.intersection(whole).area > 0.5:
        g2 = g.difference(whole.buffer(0.05)); clipped.append((f['properties']['id'], round(g.area - g2.area, 1)))
        g2 = max(getattr(g2, 'geoms', [g2]), key=lambda q: q.area); f['geometry'] = to_ll(g2)
log['plots_clipped_by_cemetery'] = clipped
par = U(d['parcels']['features'][0]['geometry']).difference(whole.buffer(0.3))
d['parcels']['features'][0]['geometry'] = to_ll(par if par.geom_type == 'MultiLineString' else MultiLineString([par]))
bad = [k for k, g in BG.items() if g.intersects(whole) and k not in ('path353', 'path354') and g.intersection(whole).area > 0.05]
log['cemetery'] = dict(m2=round(whole.area), orth=round(orth.area), cath=round(cath.area), buildings_on_edge=bad)

# ---- 7. landmarks: anchor points in map coordinates ----
def lab_pt(g, avoid=None):
    g2 = g.difference(avoid.buffer(6)) if avoid is not None else g
    g2 = max(getattr(g2, 'geoms', [g2]), key=lambda q: q.area)
    pt = polylabel(g2, 0.5); x, y = utm2ll(pt.x, pt.y); return round(y, 6), round(x, 6)
LMS = [m for m in d['landmarks'] if m['t'] != 'Православне кладовище']
chap = unary_union([BG['path353'], BG['path354']])
for nm, g in (('Православне кладовище', orth), ('Католицьке кладовище', cath)):
    la, ln = lab_pt(g, chap); LMS.append({'lat': la, 'lng': ln, 't': nm, 'k': 'cem'})
la, ln = lab_pt(Z); LMS.append({'lat': la, 'lng': ln, 't': 'Площа св. Яна', 'k': 'plac'})
la, ln = lab_pt(park.difference(oct_.buffer(8))); LMS.append({'lat': la, 'lng': ln, 't': 'Парк', 'k': 'park'})
# market label: the open south-east part of the square (no hall there)
free = M.difference(unary_union([U(hh['geometry']).buffer(4) for hh in halls]))
la, ln = lab_pt(free);
for m in LMS:
    if m['t'] == 'Ринок': m['lat'], m['lng'] = la, ln
d['landmarks'] = LMS

# ---- 8. names: wrong OSM names on the v9 lanes removed ----
for f in d['street_lines']['features']:
    if f['properties']['id'] in ('s114', 's115', 's116'):
        log.setdefault('names_removed', []).append((f['properties']['id'], f['properties']['now'])); f['properties']['now'] = ''
save_js(dst, h.replace('версія 9', 'версія 10b'), d, t)
json.dump(log, open(logp, 'w'), ensure_ascii=False, indent=1); print(json.dumps(log, ensure_ascii=False))
