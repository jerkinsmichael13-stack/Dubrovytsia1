"""v9: the owner's sketch of 2026-12-18 -> map coordinates.
Two pairs of screenshots of the plan page (plan layer / photo layer); on the photo layer the owner drew red rectangles
(houses and outbuildings, approximate) and, in view 2, two long parallel red lines (a street with houses).
Registration: each owner screenshot is matched to our own rendering of the same page (Playwright, header and panel hidden,
known centre/zoom): plan screenshot by building masks (template match + ECC affine), photo screenshot by grey levels
(ECC affine, red strokes and UI inpainted). Rendering pixel -> lat/lng by Web Mercator (checked against Leaflet: < 0.5 px),
then UTM 35N (EPSG:32635).
Writes v9/sketch/sketch.json (rectangles and the street lines in UTM) and check images.
usage: python3 v9_sketch.py"""
import cv2, numpy as np, json, math
from pyproj import Transformer
D = '/home/claude/plan-mista/v9/sketch/'
TU = Transformer.from_crs(4326, 32635, always_xy=True)
# our renderings: file, centre, zoom, size (see v9_shot.py)
VIEWS = {
    'v1': dict(own_plan='v1_owner_plan.png', own_photo='v1_owner_photo.png', plan='v1_plan_z18.png', photo='v1_photo_z18.png', c=(51.5705, 26.5605), z=18),
    'v2': dict(own_plan='v2_owner_plan.png', own_photo='v2_owner_photo.png', plan='v2_plan_z17.png', photo='v2_photo_z17.png', c=(51.5730, 26.5528), z=17),
    'v3': dict(own_plan='v3_owner_plan.png', own_photo='v3_owner_photo.png', plan='v3_plan_z17.png', photo='v3_photo_z17.png', c=(51.5596, 26.5592), z=17, yellow=True),   # only view 3 carries yellow road strokes (v1/v2: just the gold page edge)
}
BLD = np.array([77, 105, 185])     # BGR of the building fill #b9694d

def merc(lat, lng, z):
    s = 256 * 2 ** z
    return s * (lng + 180) / 360, s * (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2

def unmerc(x, y, z):
    s = 256 * 2 ** z
    lng = x / s * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / s))))
    return lat, lng

def ui_mask(h, w):
    m = np.zeros((h, w), bool); m[:150, w - 120:] = True; m[h - 290:, w - 450:] = True   # zoom buttons, cartouche
    return m

def bmask(im):
    return (np.linalg.norm(im.astype(float) - BLD, axis=2) < 40).astype(np.float32)

def yellow_of(im):
    i = im.astype(int)
    # the strokes are blended (multiply) over the grey photo: R = G, B ≈ 0, any brightness
    return ((i[..., 2] - i[..., 0]) > 25) & (np.abs(i[..., 2] - i[..., 1]) < 25) & (i[..., 2] > 20)

def skel_paths(mask):
    """skeleton of a stroke mask -> list of pixel polylines between end points / junctions"""
    from skimage.morphology import skeletonize
    sk = skeletonize(mask)
    P = set(zip(*np.nonzero(sk)))
    nb = lambda p: [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0] + a, p[1] + b) in P]
    nodes = {p for p in P if len(nb(p)) != 2}
    seen = set(); paths = []
    for n0 in nodes:
        for q in nb(n0):
            if (n0, q) in seen: continue
            path = [n0, q]; prev = n0; cur = q
            while cur not in nodes:
                nx = [r for r in nb(cur) if r != prev and r not in path[-3:]]
                if not nx: break
                prev, cur = cur, nx[0]; path.append(cur)
            seen.add((n0, q)); seen.add((path[-1], path[-2]))
            paths.append(path)
    return [np.array([(c, r) for r, c in p], float) for p in paths]

def red_of(im):
    i = im.astype(int)
    return ((i[..., 2] - np.maximum(i[..., 1], i[..., 0])) > 50) & (i[..., 2] > 120)

CRIT = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7)

def reg_plan(S, B):
    ms, mb = bmask(S), bmask(B); ms[ui_mask(*ms.shape)] = 0
    bb = cv2.GaussianBlur(mb, (0, 0), 2); best = None
    for sc in np.arange(0.80, 1.25, 0.01):
        t = cv2.GaussianBlur(cv2.resize(ms, None, fx=sc, fy=sc), (0, 0), 2)
        if t.shape[0] >= bb.shape[0] or t.shape[1] >= bb.shape[1]: continue
        r = cv2.matchTemplate(bb, t, cv2.TM_CCORR_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
        if best is None or mx > best[0]: best = (mx, sc, loc)
    _, sc, (tx, ty) = best
    w = np.array([[sc, 0, tx], [0, sc, ty]], np.float32)
    cc, w = cv2.findTransformECC(cv2.GaussianBlur(ms, (0, 0), 1.5), cv2.GaussianBlur(mb, (0, 0), 1.5), w, cv2.MOTION_AFFINE, CRIT, None, 5)
    return w, cc

def reg_photo(S, B, w0):
    red = red_of(S) | ui_mask(*S.shape[:2])
    S8 = cv2.inpaint(S, cv2.dilate(red.astype(np.uint8) * 255, np.ones((9, 9), np.uint8)), 5, cv2.INPAINT_TELEA)
    g = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.5)
    cc, w = cv2.findTransformECC(g(S8), g(B), w0.astype(np.float32), cv2.MOTION_AFFINE, CRIT, None, 5)
    return w, cc

def edge_err(S, B, w):
    """registration error: distance from each building edge pixel in the owner screenshot to the nearest edge in our aligned rendering"""
    al = cv2.warpAffine(B, w, (S.shape[1], S.shape[0]), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_NEAREST)
    e1 = cv2.Canny((bmask(S) * 255).astype(np.uint8), 50, 150) > 0; e2 = cv2.Canny((bmask(al) * 255).astype(np.uint8), 50, 150) > 0
    um = ui_mask(*S.shape[:2]); e1 &= ~um; e2 &= ~um
    dt = cv2.distanceTransform((~e2).astype(np.uint8), cv2.DIST_L2, 3)
    d = dt[e1]; d = d[d < 8]          # edges with no partner (cartouche shadow, golden outlines) left out
    return float(np.median(d)), float(np.percentile(d, 90))

out = dict(note='ескіз власника 2026-12-18: червоні прямокутники (будинки й господарські будівлі, приблизно) і дві паралельні лінії (вулиця) на шарі аерофото; координати UTM 35N (EPSG:32635)',
           views={}, rects=[], street_lines=[], yellow_paths=[])
for vk, V in VIEWS.items():
    Sp = cv2.imread(D + V['own_plan']); Sf = cv2.imread(D + V['own_photo']); Bp = cv2.imread(D + V['plan']); Bf = cv2.imread(D + V['photo'])
    wp, ccp = reg_plan(Sp, Bp); wf, ccf = reg_photo(Sf, Bf, wp)
    med, p90 = edge_err(Sp, Bp, wp)
    H, W = Bp.shape[:2]; cx, cy = merc(*V['c'], V['z'])
    def to_utm(pts, w=wf):
        pts = np.asarray(pts, float); bx = pts @ w[:, :2].T + w[:, 2]
        res = []
        for x, y in bx:
            la, ln = unmerc(cx + x - W / 2, cy + y - H / 2, V['z']); res.append(TU.transform(ln, la))
        return np.array(res)
    # metres per owner-screenshot pixel (at the view centre)
    a = to_utm([[1000, 640], [1100, 640]]); mpp = float(np.linalg.norm(a[1] - a[0]) / 100)
    eq_zoom = V["z"] - math.log2(float(np.sqrt(abs(np.linalg.det(wp[:, :2])))))   # owner px = rendering px / s
    ctr = to_utm([[Sp.shape[1] / 2, Sp.shape[0] / 2]], wp)[0]
    ctr_ll = Transformer.from_crs(32635, 4326, always_xy=True).transform(*ctr)
    out['views'][vk] = dict(plan_ecc=round(float(ccp), 4), photo_ecc=round(float(ccf), 4), edge_err_px_median=round(med, 2), edge_err_px_p90=round(p90, 2),
                            m_per_px=round(mpp, 3), equiv_zoom=round(eq_zoom, 3), centre_lat=round(ctr_ll[1], 6), centre_lng=round(ctr_ll[0], 6),
                            owner_size=[Sp.shape[1], Sp.shape[0]], warp_plan=wp.tolist(), warp_photo=wf.tolist())
    # red strokes
    red = red_of(Sf); m = cv2.dilate(red.astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    k = 0
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area < 15: continue
        ys, xs = np.nonzero((lab == i) & red)
        if max(w, h) / max(1, min(w, h)) > 8 and max(w, h) > 120:          # a long thin stroke: one of the street lines
            pts = np.c_[xs, ys].astype(float)
            # fit a line x = a*y + b (strokes run roughly N-S)
            A = np.c_[pts[:, 1], np.ones(len(pts))]; coef = np.linalg.lstsq(A, pts[:, 0], rcond=None)[0]
            y0, y1 = float(ys.min()), float(ys.max()); ends = [[coef[0] * y0 + coef[1], y0], [coef[0] * y1 + coef[1], y1]]
            out['street_lines'].append(dict(view=vk, px=ends, utm=to_utm(ends).round(2).tolist()))
            continue
        # rectangle: outline drawn axis-aligned on screen; outer edge of the stroke ~ the drawn box
        inner = (lab[y:y + h, x:x + w] == i) & red[y:y + h, x:x + w]
        rows = inner.sum(1); cols = inner.sum(0)
        x0, x1, y0, y1 = x + 0.5, x + w - 1.5, y + 0.5, y + h - 1.5      # centre line of a ~2 px stroke
        corners = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
        u = to_utm(corners)
        cov = float(len(xs) / (2 * (w + h)))
        # internal red (two touching rectangles would show a red line inside)
        inside = red[y + 3:y + h - 3, x + 3:x + w - 3].sum() if w > 6 and h > 6 else 0
        out['rects'].append(dict(id=f'{vk}-{k:03d}', view=vk, px=[int(x), int(y), int(w), int(h)], stroke_cover=round(cov, 2), inner_red_px=int(inside),
                                 utm=u.round(2).tolist()))
        k += 1
    # yellow strokes (view 3): roads/paths, as skeleton polylines (≥ 15 px)
    ym = yellow_of(Sf) & ~ui_mask(*Sf.shape[:2])
    if V.get('yellow') and ym.sum() > 500:
        ym = cv2.morphologyEx(ym.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
        ym = cv2.morphologyEx(ym.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
        for p in skel_paths(ym):
            if len(p) < 40: continue
            width = float(2 * np.median(cv2.distanceTransform(ym.astype(np.uint8), cv2.DIST_L2, 5)[p[:, 1].astype(int), p[:, 0].astype(int)]))
            out['yellow_paths'].append(dict(view=vk, px=p[::3].round(1).tolist() + [p[-1].tolist()], stroke_px=round(width, 1), utm=to_utm(np.vstack([p[::3], p[-1:]])).round(2).tolist()))
    vis = Sf.copy()
    for r in out['rects']:
        if r['view'] != vk: continue
        x, y, w, h = r['px']; cv2.putText(vis, r['id'][3:], (x, y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
    for yp in out['yellow_paths']:
        if yp['view'] == vk: cv2.polylines(vis, [np.array(yp['px'], np.int32)], False, (255, 0, 255), 2)
    for s in out['street_lines']:
        if s['view'] == vk: cv2.line(vis, tuple(map(int, s['px'][0])), tuple(map(int, s['px'][1])), (255, 255, 0), 1)
    cv2.imwrite(D + f'{vk}_numbered.png', vis)
    # registration check image: our rendering (aligned) vs the owner's plan screenshot
    al = cv2.warpAffine(Bp, wp, (Sp.shape[1], Sp.shape[0]), flags=cv2.WARP_INVERSE_MAP)
    m1 = bmask(Sp) > 0; m2 = bmask(al) > 0; ov = Sp.copy(); ov[m2 & ~m1] = (255, 0, 0); ov[m1 & ~m2] = (0, 0, 255); ov[m1 & m2] = (0, 160, 0)
    cv2.imwrite(D + f'{vk}_registration.png', ov)
    print(vk, out['views'][vk] | dict(warp_plan=None, warp_photo=None), 'rects', sum(r['view'] == vk for r in out['rects']), 'lines', sum(s['view'] == vk for s in out['street_lines']), 'yellow', sum(s['view'] == vk for s in out['yellow_paths']))
json.dump(out, open(D + 'sketch.json', 'w'), ensure_ascii=False, indent=1)
