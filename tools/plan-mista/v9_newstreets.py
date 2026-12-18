"""v9: new streets from the owner's sketch of 2026-12-18 (centrelines in UTM; joined to the network in v9_streets.py).
- view 2: the street between his two parallel red lines north of Макарівська (centre = mid-line of the two strokes; ordinary class:
  his strokes are 10.8–11.3 m apart, the nearest class is 9 m); south end T-joins Макарівська; north end stops ≥ 0.5 m short of
  the owner's building path255 (the street body must not touch it).
- view 3 (yellow strokes): the N–S street continued south from its present end to Наторянська; the diagonal branch from its fork
  to Наторянська; Максима Абрамовича continued west to the N–S street; Столінська continued east to the end of his stroke.
  Lane class (6 m), like Столінська and Максима Абрамовича.
Yellow skeleton pieces are taken in order, the part lying on an existing street is dropped, then simplified (3 m) and smoothed (Chaikin).
usage: python3 v9_newstreets.py <reference data.js (current site data)>"""
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/plan-mista/scripts')
from v9_lib import sketch, load_js, to_utm_geom, px_to_utm, SK
from shapely.geometry import LineString, Point, Polygon
import cv2
ref = sys.argv[1]
_, D = load_js(ref)
S = sketch()
SL = [(f['properties'], to_utm_geom(f['geometry'])) for f in D['street_lines']['features']]
ST = to_utm_geom(D['streets'])
BLD = {f['properties']['id']: to_utm_geom(f['geometry']) for f in D['buildings']['features']}

def chaikin(a, n=3):
    a = np.asarray(a, float)
    for _ in range(n):
        q = [a[0]]
        for p0, p1 in zip(a[:-1], a[1:]): q += [0.75 * p0 + 0.25 * p1, 0.25 * p0 + 0.75 * p1]
        q.append(a[-1]); a = np.array(q)
    return a

def smooth(pts, tol=3.0):
    L = LineString(pts).simplify(tol)
    return chaikin(np.array(L.coords), 3)

out = dict(note='нові вулиці з ескізу власника 2026-12-18 (UTM 35N); join: "end" — продовження від кінця наявної осі, "T" — примикання до найближчої осі',
           lines=[])
# ---------- view 2: street between the two red lines
la, lb = [np.array(s['utm']) for s in S['street_lines'] if s['view'] == 'v2']
if la[0][1] < la[1][1]: la = la[::-1]
if lb[0][1] < lb[1][1]: lb = lb[::-1]
c = (la + lb) / 2                         # north -> south
d = (c[1] - c[0]) / np.linalg.norm(c[1] - c[0])
half = 9.0 / 2
# north end: walk south from his north end until the street body clears path255 by 0.5 m
b255 = BLD['path255']
t0 = 0.0
nrm = np.array([-d[1], d[0]])
# sideways: clear path258 (owner, at Макарівська) by 1.5 m, moving the axis as little as possible
s0 = 0.0
for s_ in sorted(np.arange(-4, 4.01, 0.25), key=abs):
    if LineString([c[0] + nrm * s_, c[1] + nrm * s_]).buffer(half, cap_style=2).distance(BLD['path258']) >= 1.5: s0 = s_; break
c = c + nrm * s0
while LineString([c[0] + d * t0, c[1]]).buffer(half, cap_style=2).distance(b255) < 1.5: t0 += 0.25
# south end: on to Макарівська's axis (T-join in v9_streets)
north = c[0] + d * t0
v2 = dict(id='n1', view='v2', cls='ordinary', added='вулиця на північ від Макарівської (ескіз власника 2026-12-18)', join=[None, 'T'],
          utm=[north.tolist(), (c[1] + d * 10.0).tolist()], spacing_m=[round(float(np.linalg.norm(la[0] - lb[0])), 1), round(float(np.linalg.norm(la[1] - lb[1])), 1)],
          north_trim_m=round(t0, 2), side_shift_m=round(float(s0), 2))
out['lines'].append(v2)
print('v2 street: side shift', s0, 'length', round(float(np.linalg.norm(c[1] + d * 10 - north)), 1), 'north end moved south by', t0, 'm to clear path255')

# ---------- view 3: yellow strokes, traced on the owner's photo screenshot along rough waypoints (px):
# at every 4 px along the waypoint polyline the stroke centre is found across it (±R px), following the previous offset
im = cv2.imread(SK + 'v3_owner_photo.png').astype(int)
YM = ((im[..., 2] - im[..., 0]) > 25) & (np.abs(im[..., 2] - im[..., 1]) < 25) & (im[..., 2] > 20)   # blended yellow: R = G, B ≈ 0
def trace(wp, R=14):
    wp = np.array(wp, float); out_ = []; off = 0.0
    for a, b in zip(wp[:-1], wp[1:]):
        L = np.linalg.norm(b - a); t = (b - a) / L; n = np.array([-t[1], t[0]])
        for s in np.arange(0, L, 4.0):
            c = a + t * s; best = []
            for k in np.arange(-R, R + 0.5, 1.0):
                q = c + n * (off + k); x, y = int(round(q[0])), int(round(q[1]))
                if 0 <= y < YM.shape[0] and 0 <= x < YM.shape[1] and YM[y, x]: best.append(off + k)
            if len(best) >= 3:
                # the run nearest to the expected offset
                best = np.array(best); runs = np.split(best, np.nonzero(np.diff(best) > 1.5)[0] + 1)
                r = min(runs, key=lambda r: abs(r.mean() - off)); off = 0.7 * off + 0.3 * r.mean() if out_ else r.mean()
                out_.append(c + n * r.mean())
    out_.append(wp[-1]); return np.array(out_)
def off_existing(p, tol=6.0):
    """drop the points lying on an existing street (within tol of its axis)"""
    return np.array([q for q in p if min(L.distance(Point(q)) for _, L in SL) > tol])
WP = {
    'n2': ([(728, 440), (735, 631), (743, 711), (743, 800), (738, 906), (705, 1072)], 'продовження вулиці на південь до Наторянської', ['end', 'T']),
    'n3': ([(738, 906), (790, 975), (839, 1064)], 'відгалуження на південний схід до Наторянської', ['T', 'T']),
    'n4': ([(808, 632), (736, 631)], 'продовження вул. Максима Абрамовича на захід', ['end', 'T']),
    'n5': ([(1120, 257), (1212, 293)], 'продовження Столінської на схід', ['end', None]),
}
for k, (wp, what, join) in WP.items():
    px = trace(wp)
    if k == 'n5':      # a straight stroke crossed by a label and a red rectangle: robust straight-line fit
        for _ in range(3):
            A = np.c_[px[:, 0], np.ones(len(px))]; cf = np.linalg.lstsq(A, px[:, 1], rcond=None)[0]
            r = np.abs(A @ cf - px[:, 1]); px = px[r <= max(1.5, np.percentile(r, 70))]
        xs = np.array([wp[0][0], wp[-1][0]], float); px = np.c_[np.linspace(xs[0], xs[1], 12), np.polyval(cf, np.linspace(xs[0], xs[1], 12))]
    u = off_existing(px_to_utm('v3', px, 'photo'))
    out['lines'].append(dict(id=k, view='v3', cls='lane', added=what + ' (ескіз власника 2026-12-18)', join=join, px=px.round(1).tolist(), utm=smooth(u, 4.0).tolist()))
HW = {'ordinary': 4.5, 'lane': 3.0}
DEC = json.load(open(SK + 'decisions.json')) if __import__('os').path.exists(SK + 'decisions.json') else {'replaced': {}}
for o in out['lines']:
    L = LineString(o['utm'])
    near = sorted((L.distance(g) - HW[o['cls']], k) for k, g in BLD.items() if k not in DEC['replaced'] and L.distance(g) < HW[o['cls']] + 3)
    print(o['id'], o['cls'], 'length', round(L.length, 1), 'pts', len(o['utm']), o['join'], 'buildings closer than 3 m to the street edge:', [(k, round(x, 1)) for x, k in near])
json.dump(out, open(SK + 'new_streets.json', 'w'), ensure_ascii=False, indent=1)
