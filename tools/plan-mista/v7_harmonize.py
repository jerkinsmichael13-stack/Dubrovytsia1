"""v7 (копія скрипта v6 з правками другого аудиту; пише в v7/) — v6: final harmonisation of the exported layers, done on the exact exported geometry (after rounding/simplification),
so nothing overlaps by precision either.
- water gives way to the religious grounds and buildings on its bank (Миколаївська церква stood on the bank);
- plots: no overlap with streets, field roads, water, each other (first come keeps the shared strip);
- fields / meadows: never under plots, masses, market, religious grounds, buildings (+1 m), water, streets;
- gardens: not under streets, field roads, buildings, water;
- all geometries valid; tiny crumbs removed.
usage: python3 v6_harmonize.py <in data.js> <out data.js>"""
import sys, json, numpy as np, shapely
from shapely.geometry import shape, mapping, Polygon, MultiPolygon
from shapely.ops import unary_union
from pyproj import Transformer
Tu = Transformer.from_crs(4326, 32635, always_xy=True); Tw = Transformer.from_crs(32635, 4326, always_xy=True)
def tu(a): x, y = Tu.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
def tw(a): x, y = Tw.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
src, dst = sys.argv[1], sys.argv[2]
txt = open(src).read(); head, body = txt.split('=', 1)
D = json.loads(body.rstrip().rstrip(';'))
def U(geom): g = shapely.transform(shape(geom), tu); return g if g.is_valid else shapely.make_valid(g)
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and not p.is_empty]
def clean(g, crumb=2.0):
    g = shapely.make_valid(g); ps = [p for p in polys(g) if p.area >= crumb]
    if not ps: return None
    return ps[0] if len(ps) == 1 else MultiPolygon(ps)
def W(g):
    g0 = shapely.transform(g, tw)
    for nd in (6, 7):
        g = shapely.set_precision(g0, 10 ** -nd) if g0.geom_type in ('Polygon', 'MultiPolygon') else g0
        if g.geom_type in ('Polygon', 'MultiPolygon'):
            ps = [p for p in polys(shapely.make_valid(g)) if p.area > 0]
            g = ps[0] if len(ps) == 1 else MultiPolygon(ps)
        m = mapping(g)
        def r(o): return round(o, nd) if isinstance(o, float) else [r(x) for x in o]
        out = {'type': m['type'], 'coordinates': r(m['coordinates'])}
        if shape(out).is_valid: return out
    return out
def fcU(k): return [(U(f['geometry']), f['properties']) for f in D[k]['features']]
def rounded(g):  # geometry exactly as it will be read back after rounding
    return shapely.make_valid(shapely.transform(shape(W(g)), tu))
ST = U(D['streets']); FP = U(D['fieldpaths'])
MK = unary_union([g for g, p in fcU('market')]); REL = fcU('religious'); RELU = unary_union([g for g, p in REL])
B = fcU('buildings'); BU = unary_union([g for g, p in B])
MS = unary_union([g for g, p in fcU('masses')])
log = []
# --- water yields to religious grounds and buildings on the bank
WA = fcU('water'); WAU = unary_union([g for g, p in WA])
cut = WAU.intersection(unary_union([RELU, BU.buffer(1.0)]))
if cut.area > 0.1:
    log.append(f'вода: відступила від храмів/будинків на березі на {cut.area:.0f} м²')
    WAU = WAU.difference(RELU.buffer(0.6)).difference(BU.buffer(1.2))
WAU = clean(WAU.buffer(0.3, join_style=1).buffer(-0.3, join_style=1).intersection(WAU.buffer(0.01)), 4)
D['water']['features'] = [{'type': 'Feature', 'properties': {}, 'geometry': W(WAU)}]
WAr = rounded(WAU)
# --- plots
PL = sorted(fcU('plots'), key=lambda t: t[0].area); done = Polygon(); outp = []   # small plots first: a plot drawn inside another cuts a hole in it
hard = unary_union([ST.buffer(0.12), FP.buffer(0.08), WAr.buffer(0.12), MK.buffer(0.08)])
for g, p in PL:
    a0 = g.area
    g2 = g.difference(hard).difference(done.buffer(0.08))
    g2 = g2.buffer(-0.25, join_style=2).buffer(0.25, join_style=2)
    ps = sorted(polys(g2), key=lambda q: -q.area)
    if not ps: log.append(f"ділянка {p.get('id')}: порожня після чистки — лишено як було"); outp.append({'type': 'Feature', 'properties': p, 'geometry': W(g)}); continue
    g3 = ps[0]
    if a0 - g3.area > 1: log.append(f"ділянка {p.get('id')}: −{a0 - g3.area:.1f} м²")
    g3r = rounded(g3); done = done.union(g3r)
    outp.append({'type': 'Feature', 'properties': p, 'geometry': W(g3)})
D['plots']['features'] = outp
# --- narrow paper strips (< 12 m) left between a plot and a street read as 'ghost roads': give them to the plot
_cov = unary_union([U(f['geometry']) for f in outp] + [MS, MK, RELU, WAr, ST, FP, BU] + [U(f['geometry']) for f in D['fields']['features']] + [U(f['geometry']) for f in D['meadows']['features']] + [U(f['geometry']) for f in D['gardens']['features']])
_free = U(D['frame_inner']).buffer(-0.5).difference(_cov)
_narrow = _free.difference(_free.buffer(-10, join_style=2).buffer(10, join_style=2))
_PG = [U(f['geometry']) for f in outp]; _add = {}
for q in polys(_narrow):
    if q.area < 8 or q.area > 20000 or not q.buffer(0.5).intersects(ST): continue
    best = None
    for t, g in enumerate(_PG):
        sl = q.buffer(0.4).intersection(g.boundary).length
        if sl > 3 and (best is None or sl > best[0]): best = (sl, t)
    if best: _add.setdefault(best[1], []).append(q)
for t, qs in _add.items():
    g = unary_union([_PG[t]] + [q.buffer(0.1) for q in qs]).difference(hard).difference(unary_union([_PG[u] for u in range(len(_PG)) if u != t]).buffer(0.08))
    g = max(polys(g), key=lambda z: z.area)
    outp[t] = {'type': 'Feature', 'properties': outp[t]['properties'], 'geometry': W(g)}
log.append(f'смуги паперу між ділянкою й вулицею віддано ділянкам: {sum(len(v) for v in _add.values())}')
D['plots']['features'] = outp
PLU = unary_union([U(f['geometry']) for f in outp])
# --- land cover
block = unary_union([PLU.buffer(0.05), MS.buffer(0.05), MK.buffer(0.05), RELU.buffer(0.05), BU.buffer(1.0), WAr.buffer(0.05), ST.buffer(0.05)])
for k in ('fields', 'meadows'):
    nf = []
    for g, p in fcU(k):
        a0 = g.area; g2 = clean(g.difference(block), 30)
        if g2 is None: log.append(f'{k}: частина зникла ({a0:.0f} м²)'); continue
        if a0 - g2.area > 5: log.append(f"{k} {p.get('id', '')}: −{a0 - g2.area:.0f} м²")
        nf.append({'type': 'Feature', 'properties': p, 'geometry': W(g2)})
    D[k]['features'] = nf
# --- v7: fields lie over meadows, as in the owner's file (meadows are his bottom layer); the meadow keeps a 0.3 m
# tuck under each field edge so no paper hairline shows, and narrow paper gaps (< 3 m) between a field and a meadow go to the meadow
FLU = unary_union([U(f['geometry']) for f in D['fields']['features']])
_mf = [(U(f['geometry']), f['properties']) for f in D['meadows']['features']]
_cov2 = unary_union([PLU, MS, MK, RELU, WAr, ST, FP, BU, FLU] + [g for g, p in _mf] + [U(f['geometry']) for f in D['gardens']['features']] + [U(f['geometry']) for f in D['bridges']['features']])
_free2 = U(D['frame_inner']).buffer(-0.5).difference(_cov2)
_nar2 = _free2.difference(_free2.buffer(-1.5, join_style=2).buffer(1.5, join_style=2))
_MU0 = unary_union([g for g, p in _mf]); _FM = unary_union([FLU, _MU0])
_gap = [q for q in polys(_nar2) if q.area > 0.5 and q.buffer(0.3).intersects(FLU) and q.buffer(0.3).intersects(_MU0)
        and q.exterior.buffer(0.3).intersection(_FM).length >= 0.7 * q.exterior.length * 2]
log.append(f'v7: щілини поле–луки віддано лукам: {len(_gap)} ({sum(q.area for q in _gap):.0f} м²)')
_FCUT = FLU.buffer(-1.0, join_style=2).simplify(0.5)   # the meadow tucks 0.5–1.5 m under the (opaque) field: no hairline, few vertices
nm = []
for g, p in _mf:
    a0 = g.area
    g2 = unary_union([g] + [q.buffer(0.005) for q in _gap if q.buffer(0.3).intersects(g)])
    g2 = clean(g2.difference(_FCUT), 30)
    log.append(f'v7: луки під полями прибрано: −{a0 - (g2.area if g2 else 0):.0f} м² (поля лежать зверху, як у файлі власника)')
    if g2 is not None: nm.append({'type': 'Feature', 'properties': p, 'geometry': W(g2)})
D['meadows']['features'] = nm
# --- v7: paper hairlines (< 1.6 m) left between a field / meadow and a plot, street or water: fields and meadows are the
# lowest layers, so the strip is given to them (everything else is drawn over them); the 1 m clearing around buildings stays
_FF = [(U(f['geometry']), f['properties']) for f in D['fields']['features']]
_MM = [(U(f['geometry']), f['properties']) for f in D['meadows']['features']]
_cov3 = unary_union([PLU, MS, MK, RELU, WAr, ST, FP, BU] + [g for g, p in _FF] + [g for g, p in _MM] + [U(f['geometry']) for f in D['gardens']['features']] + [U(f['geometry']) for f in D['bridges']['features']])
_free3 = U(D['frame_inner']).buffer(-0.5).difference(_cov3)
_nar3 = _free3.difference(_free3.buffer(-0.8, join_style=2).buffer(0.8, join_style=2))
_BUb = BU.buffer(1.3); _HARD3 = unary_union([PLU, MS, MK, RELU, WAr, ST, FP, BU])
_addF = {}; _addM = {}; _n3 = 0; _a3 = 0.0
for q in polys(_nar3):
    if q.area < 0.3 or q.intersects(_BUb): continue
    best = None
    for t, (g, p) in enumerate(_FF):
        sl = q.buffer(0.2).intersection(g.boundary).length
        if sl > 1 and (best is None or sl > best[0]): best = (sl, 'f', t)
    if best is None:
        for t, (g, p) in enumerate(_MM):
            sl = q.buffer(0.2).intersection(g.boundary).length
            if sl > 1 and (best is None or sl > best[0]): best = (sl, 'm', t)
    if best is None: continue
    (_addF if best[1] == 'f' else _addM).setdefault(best[2], []).append(q); _n3 += 1; _a3 += q.area
for k, L_, add in (('fields', _FF, _addF), ('meadows', _MM, _addM)):
    for t, qs in add.items():
        g = unary_union([L_[t][0]] + [q.buffer(0.002) for q in qs]).difference(_HARD3)
        g = clean(g, 30)
        D[k]['features'][t] = {'type': 'Feature', 'properties': L_[t][1], 'geometry': W(g)}
log.append(f'v7: волосяні щілини паперу біля полів і лук закрито: {_n3} ({_a3:.0f} м²)')
# pinholes (< 25 m²) inside fields / meadows: paper dots ringed by the field outline -> filled (nothing else is drawn under them)
_nh = 0
for k in ('fields', 'meadows'):
    for t, f in enumerate(D[k]['features']):
        g = U(f['geometry']); ps = []
        for p_ in polys(g):
            keep = [r for r in p_.interiors if Polygon(r).area >= 25 or Polygon(r).intersects(_BUb)]
            _nh += len(p_.interiors) - len(keep); ps.append(Polygon(p_.exterior, keep))
        if _nh: D[k]['features'][t] = {'type': 'Feature', 'properties': f['properties'], 'geometry': W(unary_union(ps).difference(_HARD3))}
log.append(f'v7: дрібні дірки в полях і луках закрито: {_nh}')
gb = unary_union([ST.buffer(0.2), FP.buffer(0.1), BU.buffer(0.5), WAr.buffer(0.05), MK])
ng = []
for g, p in fcU('gardens'):
    g2 = clean(g.difference(gb), 20)
    if g2 is not None: ng.append({'type': 'Feature', 'properties': p, 'geometry': W(g2)})
D['gardens']['features'] = ng
# religious grounds: not over streets/field roads/water
nr = []
for g, p in REL:
    g2 = clean(g.difference(ST.buffer(0.05)).difference(FP.buffer(0.05)).difference(WAr), 5)
    nr.append({'type': 'Feature', 'properties': p, 'geometry': W(g2 if g2 is not None else g)})
D['religious']['features'] = nr
# --- everything stops at the inner neat line: the frame band shows only paper and the dark ticks
FI = U(D['frame_inner'])
for k in ('fields', 'meadows', 'plots', 'gardens', 'religious', 'water', 'masses', 'bridges'):
    nf = []
    for f in D[k]['features']:
        g = U(f['geometry'])
        if g.within(FI): nf.append(f); continue
        g2 = clean(g.intersection(FI), 1)
        if g2 is not None: nf.append({'type': 'Feature', 'properties': f['properties'], 'geometry': W(g2)})
    D[k]['features'] = nf
for k in ('streets', 'fieldpaths'):
    D[k] = W(clean(U(D[k]).intersection(FI), 1))
_fp = U(D['fieldpaths']); _fp = _fp.buffer(-0.6, join_style=1).buffer(0.6, join_style=1)   # no spikes
_fpp = [q for q in polys(_fp) if q.area >= 40 or q.buffer(0.3).intersects(ST)]
D['fieldpaths'] = W(MultiPolygon(_fpp))
for k in ('rail_main', 'rail_narrow', 'parcels', 'river_line'):
    nf = []
    for f in D[k]['features']:
        g = U(f['geometry']).intersection(FI)
        if not g.is_empty and g.length > 0: nf.append({'type': 'Feature', 'properties': f['properties'], 'geometry': W(g)})
    D[k]['features'] = nf
open(dst, 'w').write(head + '=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('\n'.join(log[:60])); print('log lines', len(log)); print('\n'.join(x for x in log if 'v7' in x))
