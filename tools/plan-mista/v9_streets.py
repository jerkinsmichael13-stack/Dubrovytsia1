"""v9 (копія v7 для етапу «ескіз власника 2026-12-18»; пише в v9/; v7 (копія скрипта v6 з правками другого аудиту; пише в v7/) — v6 streets: clean network from the v5 centrelines.
- ends snapped to junctions without S-bends (the last stretch before a junction is re-laid straight),
- tiny loops and spurs removed, kinks smoothed,
- constant width per class; flat ends at dead ends, flat ends at T-junctions that never poke through the far side,
  width transitions tapered, inner corners filleted (r = 3 m), convex corners softened (r = 0.8 m);
- added: causeway road east of the long bridge (path4), traced on the aerial photo (the bridge ended in the meadow).
Writes v9/streets.pkl: lines, W, SU (streets), FP (field paths), log."""
import pickle, numpy as np
from shapely.geometry import Point, LineString, Polygon, MultiLineString, box
from shapely.ops import unary_union, nearest_points, substring, linemerge
from collections import Counter, defaultdict
OUT = '/home/claude/plan-mista/'
S5 = pickle.load(open(OUT + 'v5/streets.pkl', 'rb'))
W = dict(S5['W'])
lines = [dict(L=o['L'], cls=o['cls'], label=o.get('label')) for o in S5['lines']]
log = []
frame = pickle.load(open(OUT + 'v3/parcels.pkl', 'rb'))['frame']
_B5 = pickle.load(open(OUT + 'v5/build.pkl', 'rb'))['out']
OWNB = unary_union([d['g'] for d in _B5.values()])
import os
NUDGE = pickle.load(open(OUT + 'v9/nudges.pkl', 'rb')) if os.path.exists(OUT + 'v9/nudges.pkl') else []
def hitown(L, cls): return L.buffer(W[cls] / 2 + 0.5, cap_style=2).intersection(OWNB).area

def chaikin(a, n=2):
    a = np.asarray(a, float)
    for _ in range(n):
        q = [a[0]]
        for p0, p1 in zip(a[:-1], a[1:]): q += [0.75 * p0 + 0.25 * p1, 0.25 * p0 + 0.75 * p1]
        q.append(a[-1]); a = np.array(q)
    return a

# ---------- 0) causeway east of the long bridge (traced on photo, v6_dike_trace)
tr = np.load(OUT + 'v9/dike_trace.npy')[:183]
dk = LineString(tr).simplify(4.0)
dk = LineString(chaikin(np.array(dk.coords), 3))
west, east = S5['bridge']
_bd = (np.array(east) - np.array(west)); _bd /= np.linalg.norm(_bd)
_p20 = np.array(east) + _bd * 20.0
_rest = [q for q in dk.coords if (np.array(q) - np.array(east)) @ _bd > 35.0]
dk = LineString([tuple(east), tuple(np.array(east) + _bd * 10.0), tuple(_p20)] + _rest)
_a = np.array(dk.coords); dk = LineString(np.vstack([_a[:2], chaikin(_a[1:], 3)]))
lines.append(dict(L=dk, cls='road', label=None, added='гребля за аерофото'))
log.append(('додано дорогу-греблю на схід від мосту (за аерофото)', 'road', round(dk.length), tuple(np.round(east))))

# road north of the de02 dead end: the owner's fields leave a corridor for it and the photo shows it up to the frame
tr2 = np.load(OUT + 'v9/trace_de02.npy')
st = Point(tr2[0])
k0 = min(range(len(lines)), key=lambda k: min(Point(lines[k]['L'].coords[0]).distance(st), Point(lines[k]['L'].coords[-1]).distance(st)))
L0 = lines[k0]['L']; e0 = L0.coords[0] if Point(L0.coords[0]).distance(st) < Point(L0.coords[-1]).distance(st) else L0.coords[-1]
ext_ = LineString([e0] + [tuple(q) for q in LineString(tr2).simplify(3.0).coords][1:])
lines.append(dict(L=LineString(chaikin(np.array(ext_.coords), 3)), cls='road', label=None, added='дорога в коридорі між полями за аерофото'))
log.append(('продовжено дорогу на північ до рамки (коридор між полями, за аерофото)', 'road', round(ext_.length), tuple(np.round(e0))))

# ---------- 0b) v9: new streets from the owner's sketch of 2026-12-18 (v9_newstreets.py -> v9/sketch/new_streets.json)
# join 'end': the line continues an existing street from its nearest end (the gap is bridged straight);
# join 'T': the end is put on the nearest point of the nearest street axis (existing or added before it).
import json as _json
def tail_dir_(L, j, back=12.0):
    a = np.array(L.coords[j]); u = min(back, L.length * 0.5)
    b = np.array(L.interpolate(u if j == 0 else L.length - u).coords[0]); v = a - b
    return v / (np.linalg.norm(v) + 1e-9)
_NEW = _json.load(open(OUT + 'v9/sketch/new_streets.json'))['lines'] if os.path.exists(OUT + 'v9/sketch/new_streets.json') else []
for _ns in _NEW:
    _a = [tuple(q) for q in _ns['utm']]
    for _j in (0, -1):
        _p = Point(_a[_j]); _how = _ns['join'][_j]
        if not _how: continue
        _cand = [o for o in lines if o['cls'] != 'field']
        if _j == -1: _a = _a[::-1]          # work from the start
        if _how == 'end':
            _e = min(((Point(o['L'].coords[t]).distance(_p), o, t) for o in _cand for t in (0, -1)), key=lambda z: z[0])
            assert _e[0] < 40, ('no street end near', _ns['id'], _e[0])
            _o, _t = _e[1], _e[2]; _q = np.array(_o['L'].coords[_t])
            _dir = tail_dir_(_o['L'], _t)                 # outward direction of the existing street at its end
            # drop own vertices behind the end or within 8 m of it, then continue straight from the end
            _a = [tuple(_q)] + [q for q in _a if (np.array(q) - _q) @ _dir > 3.0 and Point(q).distance(Point(_q)) > 8.0]
        else:
            _o = min(_cand, key=lambda o: o['L'].distance(_p)); assert _o['L'].distance(_p) < 40, ('no street near', _ns['id'])
            _Ln = LineString(_a[::-1])            # from the far end towards this end
            _x = _Ln.intersection(_o['L'])
            if not _x.is_empty:
                # cut at the first crossing seen from the far end
                _pts = [g for g in getattr(_x, 'geoms', [_x]) if g.geom_type == 'Point']
                _u = min(_Ln.project(g) for g in _pts); _keep = substring(_Ln, 0, _u)
                _a = [tuple(q) for q in list(_keep.coords)[::-1]]
            else:
                _q = nearest_points(_o['L'], _p)[0].coords[0]
                _a = [tuple(_q)] + [q for q in _a if Point(q).distance(Point(_q)) > 3.0]
        if _j == -1: _a = _a[::-1]
    _L = LineString(_a)
    lines.append(dict(L=_L, cls=_ns['cls'], label=None, added=_ns['added'], sketch=_ns['id']))
    log.append((_ns['added'], _ns['cls'], round(_L.length), tuple(np.round(_a[0]))))

# ---------- 1) drop tiny closed loops and short spurs
def is_loop(L): return Point(L.coords[0]).distance(Point(L.coords[-1])) < 4 and L.length < 120
keep = []
for o in lines:
    if is_loop(o['L']): log.append(('прибрано петлю', o['cls'], round(o['L'].length), tuple(np.round(o['L'].coords[0])))); continue
    keep.append(o)
lines = keep

def ends_info():
    E = []
    for i, o in enumerate(lines):
        for j in (0, -1):
            p = Point(o['L'].coords[j])
            d = min([(q['L'].distance(p), k) for k, q in enumerate(lines) if k != i] or [(1e9, -1)])
            E.append((i, j, p, d[0], d[1]))
    return E

# ---------- 2) re-lay the approach to every junction straight (removes S-bends / hooks left by the v5 joins)
def tail_dir(L, j, back=12.0):
    a = np.array(L.coords[j]); u = min(back, L.length * 0.5)
    b = np.array(L.interpolate(u if j == 0 else L.length - u).coords[0]); v = a - b
    return v / (np.linalg.norm(v) + 1e-9)

def relay(L, j, target, straight):
    """replace the last `straight` metres at end j by a straight run to target (smoothly)"""
    straight = min(straight, L.length * 0.45)
    core = substring(L, straight, L.length) if j == 0 else substring(L, 0, L.length - straight)
    cs = list(core.coords)
    cs = [tuple(target)] + cs if j == 0 else cs + [tuple(target)]
    a = np.array(cs)
    # densify the straight run so smoothing only rounds the hinge
    out = []
    for p0, p1 in zip(a[:-1], a[1:]):
        n = max(1, int(np.linalg.norm(p1 - p0) // 4)); out += [p0 + (p1 - p0) * t / n for t in range(n)]
    out.append(a[-1]); a = np.array(out)
    k = min(8, len(a) - 2)
    if j == 0: a = np.vstack([a[:1], chaikin(a[:k + 2], 2)[1:-1], a[k + 1:]])
    else: a = np.vstack([a[:-k - 2], chaikin(a[-k - 2:], 2)[1:-1], a[-1:]])
    return LineString(a)

def turn_profile(L, step=3.0, win=6.0):
    res = []
    for u in np.arange(win, L.length - win, step):
        a = np.array(L.interpolate(u - win).coords[0]); b = np.array(L.interpolate(u).coords[0]); c = np.array(L.interpolate(u + win).coords[0])
        v1, v2 = b - a, c - b
        res.append((u, np.degrees(np.arctan2(v1[0] * v2[1] - v1[1] * v2[0], v1 @ v2))))
    return res

for it in range(2):
    E = ends_info()
    for i, j, p, d, k in E:
        L = lines[i]['L']
        if d > 14 or k < 0: continue
        # junction (or near-junction) end: target = nearest point on the other line
        M = lines[k]['L']
        q = np.array(nearest_points(M, p)[0].coords[0])
        # if the nearest point is the other line's end, it is an end-to-end continuation: keep the meeting point
        # look for an S-bend / hook in the last 40 m
        prof = turn_profile(substring(L, 0, min(45, L.length)) if j == 0 else substring(L, max(0, L.length - 45), L.length))
        sharp = max([abs(a) for u, a in prof] or [0])
        sgn = [np.sign(a) for u, a in prof if abs(a) > 6]
        sbend = len(set(sgn)) > 1
        if d > 0.3 or sharp > 18 or sbend:
            run = 25.0 if (sharp > 18 or sbend) else min(12.0, d + 6)
            if L.length > run * 2.2:
                newL = relay(L, j, q, run)
                hd = newL.hausdorff_distance(L)
                if lines[i]['cls'] != 'field' and hitown(newL, lines[i]['cls']) > hitown(L, lines[i]['cls']) + 0.5:
                    if it == 0: log.append(('підхід не змінено (зачепив би будинок власника)', lines[i]['cls'], round(hd, 1), tuple(np.round(p.coords[0]))))
                    continue
                if hd > 4.0 + d:
                    if it == 0: log.append(('підхід не змінено (зсув був би > 4 м)', lines[i]['cls'], round(hd, 1), tuple(np.round(p.coords[0]))))
                    continue
                lines[i]['L'] = newL
                if it == 0: log.append(('підхід до перехрестя випрямлено' if (sharp > 18 or sbend) else 'кінець доведено до осі', lines[i]['cls'], round(max(d, sharp), 1), tuple(np.round(p.coords[0]))))

# ---------- 3) snap coincident end points exactly
E = ends_info()
pts = np.array([e[2].coords[0] for e in E])
from scipy.cluster.hierarchy import fcluster, linkage
lab = fcluster(linkage(pts, 'single'), 2.5, 'distance')
for c in set(lab):
    idx = np.where(lab == c)[0]
    if len(idx) < 2: continue
    m = pts[idx].mean(0)
    for t in idx:
        i, j = E[t][0], E[t][1]; cs = list(lines[i]['L'].coords); cs[j] = tuple(m); lines[i]['L'] = LineString(cs)

# ---------- 3b) close the last small gaps (< 3 m) and field-road ends that the owner's road layer carries on to a road
from shapely.geometry import Polygon as _P
_G = pickle.load(open(OUT + 'work/feats_geo.pkl', 'rb'))
OWNR = unary_union([_P(r).buffer(0) for g in _G if g['layer'] in ('Вулиці', 'Польові дороги і дороги') for r in g['rings_utm'] if len(r) > 2])
for i, o in enumerate(lines):
    for j in (0, -1):
        L = o['L']; p = Point(L.coords[j])
        cand = [(q['L'].distance(p), k) for k, q in enumerate(lines) if k != i]
        d, k = min(cand)
        if d < 0.3: continue
        q = np.array(nearest_points(lines[k]['L'], p)[0].coords[0]); seg = LineString([p, Point(q)])
        cov = seg.buffer(1).intersection(OWNR).area / seg.buffer(1).area
        if d < 3.0 or (o['cls'] == 'field' and d <= 25 and cov >= 0.45):
            if L.length > 3 * d + 10:
                lines[i]['L'] = relay(L, j, q, min(12.0, d + 6)); log.append(('розрив закрито', o['cls'], round(d, 1), tuple(np.round(p.coords[0]))))

# ---------- 4) smooth residual kinks in the middle of lines (corner rounding, not moving the line)
for o in lines:
    L = o['L']; a = np.array(L.coords)
    if len(a) < 3: continue
    prof = turn_profile(L)
    if max([abs(x) for u, x in prof] or [0]) > 25:
        s = L.simplify(1.0); b = chaikin(np.array(s.coords), 3)
        L2 = LineString(b)
        if L2.hausdorff_distance(L) < 3.0 and (o['cls'] == 'field' or hitown(L2, o['cls']) <= hitown(L, o['cls']) + 0.5):
            o['L'] = L2; log.append(('злам осі згладжено', o['cls'], round(max(abs(x) for u, x in prof)), tuple(np.round(L.interpolate(max(prof, key=lambda t: abs(t[1]))[0]).coords[0]))))

# remember which ends sit on which line, to re-attach them after smoothing / nudging
CONN = []
for i, o in enumerate(lines):
    for j in (0, -1):
        p = Point(o['L'].coords[j])
        for k, q in enumerate(lines):
            if k != i and q['L'].distance(p) < 0.6: CONN.append((i, j, k)); break
# ---------- 4a) gentle overall smoothing: no corners sharper than a ~10 m radius; chains are smoothed through
# degree-2 joins (where one street simply continues as another class), so there is no kink at the join
from scipy.ndimage import gaussian_filter1d
def nk(p): return (round(p[0], 1), round(p[1], 1))
def degree_at(p, excl):
    return sum(1 for k, q in enumerate(lines) if k not in excl and q['L'].distance(Point(p)) < 0.6)
def smooth_arr(a, pin_a=True, pin_b=True):
    b = np.c_[gaussian_filter1d(a[:, 0], 3.0, mode='nearest'), gaussian_filter1d(a[:, 1], 3.0, mode='nearest')]
    idx = np.arange(len(a)); wa = np.clip(idx / 4.0, 0, 1) if pin_a else np.ones(len(a)); wb = np.clip(idx[::-1] / 4.0, 0, 1) if pin_b else np.ones(len(a))
    w_ = np.minimum(wa, wb)[:, None]
    return a * (1 - w_) + b * w_
def resample(L, step=2.0):
    n = max(3, int(L.length // step)); return np.array([L.interpolate(u).coords[0] for u in np.linspace(0, L.length, n + 1)])
# pairs joined end to end with nothing else at the node
pairs = []
for i, o in enumerate(lines):
    for j in (0, -1):
        p = o['L'].coords[j]
        same = [(k, jj) for k, q in enumerate(lines) if k != i and (q['cls'] != 'field') == (o['cls'] != 'field') for jj in (0, -1) if Point(q['L'].coords[jj]).distance(Point(p)) < 0.3]
        others_here = [k for k, q in enumerate(lines) if k != i and (not same or k != same[0][0]) and q['L'].distance(Point(p)) < 0.6 and ((q['cls'] != 'field') == (o['cls'] != 'field'))]
        if len(same) == 1 and not others_here and i < same[0][0]: pairs.append((i, j, same[0][0], same[0][1]))
joined = set()
for i, j, k, jj in pairs:
    A = lines[i]['L']; Bk = lines[k]['L']
    a = resample(A); b = resample(Bk)
    if j == 0: a = a[::-1]
    if jj == -1: b = b[::-1]
    chain = np.vstack([a, b[1:]]); m = len(a) - 1
    sm = smooth_arr(chain, True, True)
    na, nb = sm[:m + 1], sm[m:]
    if j == 0: na = na[::-1]
    if jj == -1: nb = nb[::-1]
    A2, B2 = LineString(na).simplify(0.15), LineString(nb).simplify(0.15)
    if A2.hausdorff_distance(A) < 2.5 and B2.hausdorff_distance(Bk) < 2.5:
        lines[i]['L'], lines[k]['L'] = A2, B2; joined |= {i, k}
        log.append(('стик двох вулиць згладжено', lines[i]['cls'] + '/' + lines[k]['cls'], 0, tuple(np.round(na[0 if j == 0 else -1]))))
for i, o in enumerate(lines):
    L = o['L']
    if L.length < 20 or i in joined: continue
    L2 = LineString(smooth_arr(resample(L))).simplify(0.15)
    if L2.hausdorff_distance(L) < 2.5 and (o['cls'] == 'field' or hitown(L2, o['cls']) <= hitown(L, o['cls']) + 0.5): o['L'] = L2

# ---------- 4b) local nudges: move the street, not the owner's building (computed by v6_nudge.py)
for (P, v, why) in NUDGE:
    P = Point(P); v = np.array(v)
    cand = [(o['L'].distance(P), k) for k, o in enumerate(lines) if o['cls'] != 'field']
    d0, k = min(cand); L = lines[k]['L']; u0 = L.project(P)
    a = np.array(L.coords)
    # densify so the bump is smooth
    dense = [L.interpolate(u).coords[0] for u in np.arange(0, L.length, 3.0)] + [a[-1]]
    new = []
    for q in dense:
        u = L.project(Point(q)); w_ = np.exp(-((u - u0) / 35.0) ** 2)
        new.append(np.array(q) + v * w_)
    lines[k]['L'] = LineString(new).simplify(0.2)
    log.append(('вулицю зсунуто, щоб не рухати будинок власника', lines[k]['cls'], round(float(np.linalg.norm(v)), 1), why))

# re-attach junction ends (smoothing/nudging moved the line they sit on by up to ~2.5 m)
for i, j, k in CONN:
    L = lines[i]['L']; p = Point(L.coords[j]); M = lines[k]['L']
    if M.distance(p) < 0.05: continue
    q = np.array(nearest_points(M, p)[0].coords[0]); cs = [np.array(c) for c in L.coords]
    shift = q - cs[j]; n = len(cs)
    for t in range(n):   # spread the correction over the last ~10 m
        d_ = L.project(Point(cs[t])) if j == 0 else L.length - L.project(Point(cs[t]))
        if d_ < 10: cs[t] = cs[t] + shift * (1 - d_ / 10)
    lines[i]['L'] = LineString(cs)

# final: every end that is within 3 m of another line is put exactly on it (correction spread over 10 m)
for it in range(2):
    for i, o in enumerate(lines):
        for j in (0, -1):
            L = o['L']; p = Point(L.coords[j])
            d, k = min((q['L'].distance(p), k) for k, q in enumerate(lines) if k != i)
            if d < 0.02 or d >= 3.0: continue
            q = np.array(nearest_points(lines[k]['L'], p)[0].coords[0]); cs = [np.array(c) for c in L.coords]
            shift = q - cs[j]
            for t in range(len(cs)):
                d_ = L.project(Point(cs[t])) if j == 0 else L.length - L.project(Point(cs[t]))
                if d_ < 10: cs[t] = cs[t] + shift * (1 - d_ / 10)
            lines[i]['L'] = LineString(cs)
            if it == 0: log.append(('розрив закрито', o['cls'], round(d, 1), tuple(np.round(p.coords[0]))))

# ---------- 4c) v7 audit: staggered / stepped junctions where one street simply continues, and the Nova approach to the long bridge
def _find_end(xy, tol=1.5, cls=None):
    """(line index, end index) of the line end nearest to xy"""
    best = None
    for i, o in enumerate(lines):
        if cls and o['cls'] != cls: continue
        for j in (0, -1):
            d = Point(o['L'].coords[j]).distance(Point(xy))
            if d < tol and (best is None or d < best[0]): best = (d, i, j)
    return best[1:] if best else (None, None)
def _move_end(i, j, target, spread):
    L = lines[i]['L']; a = resample(L, 1.0)
    if j == -1: a = a[::-1]
    shift = np.array(target) - a[0]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    if spread is None: w_ = np.clip(1 - s / s[-1], 0, 1); w_ = w_ * w_ * (3 - 2 * w_)   # over the whole line: gentle, no corner
    else: w_ = np.clip(1 - s / spread, 0, 1); w_ = w_ * w_ * (3 - 2 * w_)     # smoothstep: no kink where the correction stops
    a = a + shift[None, :] * w_[:, None]
    if j == -1: a = a[::-1]
    lines[i]['L'] = LineString(a).simplify(0.1)
V7EDITS = [   # (ends to bring together, spread m, reason)
    ([(470321.1, 5713646.4), (470323.4, 5713655.9)], 'b', None, 'вул. Князя Гліба: дві частини однієї вулиці сходилися до провулка зі сходинкою 9,8 м'),
    ([(469697.2, 5713400.6), (469698.9, 5713400.2)], 'b', 25.0, 'Колодязьна і провулок на Макарівській: сходинка 1,8 м'),
    # NOT applied: Шкільна × Шевченка (Пілсудського) — two nodes 9.2 m apart (staggered crossing); bringing them together
    # would move the owner's L-shaped house path247 by 3.7 m -> left for the owner (open question)
]
for pts, mode, spread, why in V7EDITS:
    E = []
    for xy in pts:
        for i, o in enumerate(lines):
            for j in (0, -1):
                if Point(o['L'].coords[j]).distance(Point(xy)) < 0.3: E.append((i, j))
    if not E: log.append(('v7: правку не застосовано (кінці не знайдено)', '', 0, why)); continue
    tgt = np.array(pts[1]) if mode == 'b' else np.mean(np.array(pts), axis=0)
    for i, j in E:
        if Point(lines[i]['L'].coords[j]).distance(Point(tgt)) > 0.01: _move_end(i, j, tgt, spread)
    log.append(('v7: вузол зведено в одну точку', '', round(float(np.linalg.norm(np.array(pts[0]) - np.array(pts[1]))), 1), why))
# road across the narrow-gauge line west of Нагорянська: the two halves stopped 12 m apart (photo: one straight road)
i106, j106 = _find_end((468413.4, 5711859.1), 0.5); i107, j107 = _find_end((468416.3, 5711870.9), 0.5)
if i106 is not None and i107 is not None:
    a = list(lines[i106]['L'].coords)
    if j106 == -1: a[-1] = lines[i107]['L'].coords[j107]
    else: a[0] = lines[i107]['L'].coords[j107]
    lines[i106]['L'] = LineString(a)
    log.append(('v7: дорогу з\'єднано через вузькоколійку (розрив 12,2 м)', 'road', 12.2, (468413, 5711859)))
# Nova -> long bridge: Nova dipped ~7 m south and then rose into the bridge at 19° to its axis (zig-zag at the bridge head);
# the photo shows a straight road. Re-lay it straight from the last vertex before the dip and enter the deck along its axis.
_br_w, _br_e = np.array(S5['bridge'][0]), np.array(S5['bridge'][1])
_bd = (_br_e - _br_w) / np.linalg.norm(_br_e - _br_w)
i7, j7 = _find_end((470017.2, 5712602.7), 1.0, 'main')
if i7 is not None:
    E7 = [(i, j) for i, o in enumerate(lines) for j in (0, -1) if Point(o['L'].coords[j]).distance(Point(470017.2, 5712602.7)) < 0.3]
    nova = [(i, j) for i, j in E7 if Point(lines[i]['L'].coords[0 if j == -1 else -1]).x < 469990]
    cause = [(i, j) for i, j in E7 if (i, j) not in nova]
    if len(nova) == 1 and len(cause) == 1:
        (iN, jN), (iC, jC) = nova[0], cause[0]
        LN = lines[iN]['L']; aN = np.array(LN.coords)
        if jN == 0: aN = aN[::-1]
        P0 = np.array([469903.9, 5712611.8])
        k0 = int(np.argmin(np.linalg.norm(aN - P0, axis=1)))
        head = _br_w; Q = head - _bd * 18.0
        # the junction node stays a node (where the causeway line begins), now on the straight
        t = (470017.2 - P0[0]) / (Q[0] - P0[0]); node = P0 + (Q - P0) * t
        newN = np.vstack([aN[:k0 + 1], [node]])
        if jN == 0: newN = newN[::-1]
        lines[iN]['L'] = LineString(newN)
        LC = lines[iC]['L']; aC = np.array(LC.coords)
        if jC == -1: aC = aC[::-1]
        # keep the causeway from the bridge head on; replace its start by node -> Q -> head (rounded)
        sC = LineString(aC); u = sC.project(Point(head))
        rest = [sC.interpolate(v).coords[0] for v in np.arange(u, sC.length, 4.0)] + [tuple(aC[-1])]
        bend = chaikin(np.array([node, Q, head]), 3)
        newC = np.vstack([bend, np.array(rest[1:])])
        if jC == -1: newC = newC[::-1]
        lines[iC]['L'] = LineString(newC)
        log.append(('v7: Нова перед мостом випрямлена, в\'їзд на міст по його осі', 'main', round(float(np.linalg.norm(node - np.array([470017.2, 5712602.7]))), 1), tuple(np.round(node))))
    else:
        log.append(('v7: Нова біля мосту — вузол не розпізнано', 'main', 0, (470017, 5712603)))

# ---------- 5) bodies
def node_key(p): return (round(p[0], 1), round(p[1], 1))
ends = defaultdict(list)       # exact end point -> [(i, j)]
for i, o in enumerate(lines):
    for j in (0, -1): ends[node_key(o['L'].coords[j])].append((i, j))
def body(o): return o['L'].buffer(W[o['cls']] / 2, cap_style=2, join_style=1, quad_segs=8)
def classify_end(i, j):
    p = Point(lines[i]['L'].coords[j])
    others = [k for k, q in enumerate(lines) if k != i and q['L'].distance(p) < 0.6]
    return others
extra = []; poke = defaultdict(list)
for i, o in enumerate(lines):
    L = o['L']; w = W[o['cls']]
    for j in (0, -1):
        p = np.array(L.coords[j]); others = classify_end(i, j)
        if not others: continue        # dead end: flat
        same_node = [k for (k, jj) in ends[node_key(L.coords[j])] if k != i]
        through = [k for k in others if k not in same_node]
        wmin = min([w] + [W[lines[k]['cls']] for k in others])
        extra.append((o['cls'] == 'field', Point(p).buffer(wmin / 2, quad_segs=16)))
        for k in same_node:
            wk = W[lines[k]['cls']]
            if wk < w - 0.5:   # taper from this (wider) street into the narrower one over 10 m
                d = tail_dir(L, j); n = np.array([-d[1], d[0]])
                Lk = lines[k]['L']; jk = 0 if node_key(Lk.coords[0]) == node_key(L.coords[j]) else -1
                uk = min(10.0, Lk.length * 0.4); qk = np.array(Lk.interpolate(uk if jk == 0 else Lk.length - uk).coords[0])
                dk_ = tail_dir(Lk, jk); nk = np.array([-dk_[1], dk_[0]])
                extra.append((o['cls'] == 'field', Polygon([p + n * w / 2, p - n * w / 2, qk - nk * wk / 2, qk + nk * wk / 2]).convex_hull))
        # T-junction into a line that passes through: the flat end must not poke through its far side
        for k in through:
            M = lines[k]['L']; wm = W[lines[k]['cls']]
            left = M.buffer(60, single_sided=True); right = M.buffer(-60, single_sided=True)
            inner = Point(L.interpolate(min(6, L.length / 2) if j == 0 else L.length - min(6, L.length / 2)))
            far = right if left.contains(inner) else left
            poke[i].append(far.difference(M.buffer(wm / 2, cap_style=2, join_style=1)).intersection(Point(p).buffer(w + 2)))
bodies = defaultdict(list)
for i, o in enumerate(lines):
    b = body(o)
    if poke[i]: b = b.difference(unary_union(poke[i]))
    bodies['field' if o['cls'] == 'field' else 'street'].append(b)
def opening(g, r): return g.buffer(-r, join_style=1).buffer(r, join_style=1)
def closing(g, r): return g.buffer(r, join_style=1).buffer(-r, join_style=1)
SU = unary_union(bodies['street'] + [e for f, e in extra if not f])
SU = closing(SU, 3.0); SU = opening(SU, 0.8)
FPb = unary_union(bodies['field'] + [e for f, e in extra if f])
FPb = closing(FPb, 1.5); FPb = opening(FPb, 0.6).difference(SU)
SU = SU.intersection(frame); FPb = FPb.intersection(frame)
pickle.dump(dict(lines=lines, W=W, SU=SU, FP=FPb, log=log, bridge=S5['bridge']), open(OUT + 'v9/streets.pkl', 'wb'))
print('lines', len(lines), Counter(o['cls'] for o in lines))
print('SU parts', len(getattr(SU, 'geoms', [SU])), 'holes', sum(len(p.interiors) for p in getattr(SU, 'geoms', [SU])), 'FP parts', len(getattr(FPb, 'geoms', [FPb])))
print(Counter(l[0] for l in log))
