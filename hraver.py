"""«Гравер»: малює лініями змінної товщини й штрихом, як на мідній дошці.
Кожен рисунок складається з шарів: папір (клас gp) і фарба (клас gi). Кольори задає CSS змінними --g-p і --g-i."""
import math
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon, LineString

SV = np.array([-.55, -.83])  # звідки світло: згори зліва


def el(cx, cy, a, b, t0=0, t1=360, n=60):
    t = np.radians(np.linspace(t0, t1, n))
    return np.c_[cx + a * np.cos(t), cy + b * np.sin(t)]


def hust(P, k=6.0):
    """Ставить точки на ламаній через кожні k одиниць."""
    P = np.asarray(P, float); d = np.hypot(*np.diff(P, axis=0).T); s = np.r_[0, np.cumsum(d)]
    n = max(2, int(s[-1] / k) + 1); t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]


def krkut(P, k=6.0):
    """Те саме, але кути лишаються кутами."""
    P = np.asarray(P, float); o = [hust(P[i:i + 2], k)[:-1] for i in range(len(P) - 1)]
    return np.vstack(o + [P[-1:]])


def kryva(P, n=14, zamk=False):
    """Плавна крива через точки (Катмулл-Ром)."""
    P = [np.array(p, float) for p in P]; Q = [P[-1]] + P + P[:2] if zamk else [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not zamk: o.append(Q[-2])
    return np.array(o)


class H:
    def __init__(s, seed=1, neg=False, wob=.35):
        s.r = np.random.default_rng(seed); s.neg = neg; s.o = []; s.wob = wob

    # --- низький рівень
    def _d(s, P, eps=.13):
        g = Polygon(P) if len(P) > 3 else None
        if g is not None:
            g = LineString(np.vstack([P, P[:1]])).simplify(eps); P = np.array(g.coords)[:-1]
        q = np.round(np.asarray(P) * 10).astype(int)
        if len(q) < 3: return ''
        d = np.diff(q, axis=0); f = lambda a: str(a) if a < 0 else ' ' + str(a)
        return 'M%d %dl' % tuple(q[0]) + ''.join(f(a) + f(b) for a, b in d if a or b).strip() + 'z'

    def _k(s, c, d):
        if not d: return
        if s.o and s.o[-1][0] == c and c != 'gp': s.o[-1][1].append(d)
        else: s.o.append((c, [d]))

    def shum(s, n, k=5):
        m = max(3, int(n / k) + 2); return np.interp(np.linspace(0, m - 1, n), np.arange(m), s.r.normal(0, 1, m))

    def lin(s, P, w=1.4, wob=None, t=(.35, .35), c='gi', dov=9):
        """Штрих змінної товщини. t: якою лишається товщина на кінцях."""
        P = np.asarray(P, float)
        if len(P) < 2: return
        n = len(P)
        if n == 2: P = hust(P, 7); n = len(P)
        T = np.gradient(P, axis=0); L = np.hypot(*T.T); L[L == 0] = 1; N = np.c_[-T[:, 1], T[:, 0]] / L[:, None]
        P = P + N * (s.shum(n) * (s.wob if wob is None else wob))[:, None]
        w = np.broadcast_to(np.asarray(w, float), (n,)) * (1 + .12 * s.shum(n, 4))
        a = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; z = a[-1] or 1; dv = min(dov, z / 2)
        w = w * np.minimum(1, t[0] + (1 - t[0]) * a / dv) * np.minimum(1, t[1] + (1 - t[1]) * (z - a) / dv)
        w = np.maximum(w, .12)
        s._k(c, s._d(np.vstack([P + N * w[:, None] / 2, (P - N * w[:, None] / 2)[::-1]])))

    def pap(s, P, c='gp'): s._k(c, s._d(np.asarray(P, float), .2))

    def zal(s, P, c='gi'): s._k(c, s._d(np.asarray(P, float), .1))

    def kont(s, P, w=2, c='gi', wob=None, zamk=True):
        """Обрис: з боку тіні товщий."""
        P = np.asarray(P, float)
        if zamk and np.hypot(*(P[0] - P[-1])) > .01: P = np.vstack([P, P[:1]])
        if zamk:
            o = np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1]); T = np.gradient(P, axis=0); L = np.hypot(*T.T); L[L == 0] = 1
            N = np.c_[T[:, 1], -T[:, 0]] / L[:, None] * (1 if o > 0 else -1); w = w * (.72 + .6 * np.clip(-(N @ SV), 0, 1))
        s.lin(P, w, wob, (1, 1), c)

    # --- штрихування
    def shtr(s, kont, linii, ton, w=1.5, por=.14, step=6, mn=.28, c='gi'):
        """Кладе лінії в межах контуру. ton(x, y) від 0 (світло) до 1 (тінь) дає товщину."""
        if not isinstance(kont, list): kont = [kont]
        G = [Polygon(k).buffer(0) if not isinstance(k, Polygon) else k for k in kont]
        for L in linii:
            P = hust(L, step)
            if len(P) < 2: continue
            m = np.zeros(len(P), bool)
            for g in G: m |= contains_xy(g, P[:, 0], P[:, 1])
            t = ton(P[:, 0], P[:, 1]) * np.ones(len(P)); t = np.clip(t, 0, 1)
            if s.neg: t = 1 - t
            t = t + .05 * s.shum(len(P), 3); ww = np.where(m, w * np.clip((t - por) / (1 - por), 0, 1) ** .8, 0); ok = ww > mn; i = 0
            while i < len(P):
                if ok[i]:
                    j = i
                    while j + 1 < len(P) and ok[j + 1]: j += 1
                    if j - i >= 1: s.lin(P[i:j + 1], ww[i:j + 1], s.wob * .6, (.45, .3), c, 7)
                    i = j + 1
                else: i += 1

    def par(s, P, kut, gap):
        """Паралельні лінії під кутом через увесь контур."""
        P = np.vstack(P) if isinstance(P, list) else np.asarray(P); a = math.radians(kut); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]])
        A, B = P @ u, P @ v; o = []; y = B.min() + gap * .5
        while y < B.max():
            q = y + s.r.normal(0, gap * .07); o.append([u * (A.min() - 2) + v * q, u * (A.max() + 2) + v * q]); y += gap
        return o

    # --- готові тіла
    def kulia(s, cx, cy, r, gap=3.4, w=1.5, tem=0.0, kw=2.0, obert=-38):
        K = el(cx, cy, r, r, n=80); s.pap(K); L = []; b = math.radians(24); co, si = math.cos(math.radians(obert)), math.sin(math.radians(obert))
        for v in np.arange(-1 + gap / r / 2, 1, gap / r):
            t = np.linspace(0, math.pi, 40); q = math.sqrt(max(0, 1 - v * v)); x = q * np.cos(t); y = v * math.cos(b) + q * np.sin(t) * math.sin(b)
            L.append(np.c_[cx + r * (x * co - y * si), cy + r * (x * si + y * co)])
        def ton(x, y):
            X, Y = (x - cx) / r, (y - cy) / r; Z = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1)); l = -.48 * X - .6 * Y + .64 * Z
            d = 1 - np.clip(l, 0, 1); d = d - .28 * np.clip((X + Y) / 1.3 - .62, 0, 1) * 2; return np.clip((d - .12) * 1.15 + tem, 0, 1)
        s.shtr(K, L, ton, w); s.shtr(K, s.par(K, 48, gap * 1.1), lambda x, y: ton(x, y) - .42, w * .8)
        s.kont(K, kw)

    def tokar(s, cx, prof, gap=3.4, w=1.4, bg=.16, kw=1.9, tem=0.0, kil=(), prozor=False):
        """Точене тіло обертання: prof = [(y, півширина), ...]."""
        p = krkut(np.array([(b, a) for a, b in prof], float), 3); hw, y = p[:, 0], p[:, 1]; K = np.vstack([np.c_[cx - hw, y], np.c_[cx + hw, y][::-1]])
        if not prozor: s.pap(K)
        f = lambda Y: np.interp(Y, y, hw); L = []
        for Y in np.arange(y[0] + gap * .4, y[-1], gap):
            h = f(Y); x = np.linspace(-1, 1, max(6, int(h / 2.6))); L.append(np.c_[cx + x * h, Y + bg * h * (np.sqrt(np.clip(1 - x * x, 0, 1)) - .55)])
        ton = lambda x, Y: np.clip(.16 + 1.05 * np.clip((x - cx) / np.maximum(f(Y), .1), 0, 1) ** 1.5 - .5 * np.clip((x - cx) / np.maximum(f(Y), .1) - .86, 0, 1) * 4 + .55 * np.clip(-(x - cx) / np.maximum(f(Y), .1) - .72, 0, 1) * 2 + tem, 0, 1)
        s.shtr(K, L, ton, w, step=3.2)
        for a, q in ((-1, .8), (1, 1.35)): s.lin(np.c_[cx + a * hw, y], kw * q, t=(1, 1))
        for Y in [y[0], y[-1]] + list(kil): h = float(f(Y)); s.lin(el(cx, Y, h, bg * h * .5, 0, 180, 24), kw * .75, t=(.8, .8))
        h = float(hw[0]); s.lin(el(cx, y[0], h, bg * h * .5, 180, 360, 24), kw * .75, t=(.8, .8))

    def doshka(s, P, gap=5, kut=0, w=1.1, tem=.3, kw=2, zmin=None):
        """Дошка: обрис і волокна."""
        K = krkut(np.vstack([P, P[:1]]), 8); s.pap(K); P = np.asarray(P, float); q = s.r.uniform(0, 6.28)
        L = [krkut(l, 10) for l in s.par(P, kut, gap)]; a = math.radians(kut + 90)
        for l in L: l += np.outer(np.sin(l[:, 0] / 34 + l[:, 1] / 41 + q) * gap * .22, [math.cos(a), math.sin(a)])
        s.shtr(K, L, zmin or (lambda x, y: tem + .28 * np.sin(x / 23 + y / 9 + q)), w); s.kont(K, kw)

    def brus(s, x0, y0, x1, y1, tem=.0, kut=90, gap=4, kw=1.9):
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; s.doshka(P, gap, kut, 1.1, .3 + tem, kw)

    # --- дерева, вода
    def lystia(s, cx, cy, a, b, gust=1.0, w=1.15, roz=5.0, kv=.55):
        """Крона: лапки листя, густіші з боку тіні."""
        n = 9; ph = s.r.uniform(0, 6.28); T = np.linspace(0, 2 * np.pi, 90)
        R = 1 + .07 * np.sin(n * T + ph) + .05 * np.sin(5 * T + ph * 2) + .03 * s.shum(90, 4); R[-1] = R[0]
        K = np.c_[cx + a * R * np.cos(T), cy + b * R * np.sin(T)]; s.pap(K); g = Polygon(K).buffer(0)
        def lapka(x, y, q, r, ww):
            for d in (-.75, .05, .8):
                u = q + d; X = x + math.cos(u) * r * .7; Y = y + math.sin(u) * r * .7
                t = np.linspace(u - 1.75, u + 1.75, 7); s.lin(np.c_[X + np.cos(t) * r * .55, Y + np.sin(t) * r * .55], ww, .1, (.4, .4), dov=3)
        for t in np.arange(0, 2 * np.pi, roz * 1.35 / max(a, b)):
            k = np.interp(t, T, R); x, y = cx + a * k * math.cos(t), cy + b * k * math.sin(t); te = -(math.cos(t) * SV[0] + math.sin(t) * SV[1]); lapka(x - math.cos(t) * roz * .4, y - math.sin(t) * roz * .4, t, roz, w * (1.0 + .55 * max(0, te)))
        y = cy - b
        while y < cy + b:
            x = cx - a + s.r.uniform(0, roz)
            while x < cx + a:
                X, Y = (x - cx) / a, (y - cy) / b
                if X * X + Y * Y < .82:
                    te = .5 + .5 * (X * .62 + Y * .85) + .16 * math.sin(X * 7 + ph) * math.cos(Y * 6 + ph)
                    if s.r.random() < (max(0, te) ** 1.7) * 1.15 * gust: lapka(x, y, math.atan2(Y, X + .001) * .5 + 1.1 + s.r.normal(0, .5), roz * .92, w * (.6 + te * .75))
                x += roz * 1.55
            y += roz * 1.3
        tn = lambda x, Y: .5 + .5 * ((x - cx) / a * .62 + (Y - cy) / b * .85) - kv
        s.shtr(g, s.par(K, 52, roz * .62), lambda x, y: tn(x, y) * 1.9, w * 1.05, .1, 4)

    def derevo(s, x, y, h, vyd=0, tin=True, gust=1.0, w=1.1):
        """Дерево: y — земля, h — висота."""
        st = h * .3; q = h * .032
        if tin:
            K = el(x + h * .24, y + h * .012, h * .32, h * .05); s.shtr(K, s.par(K, 0, max(1.7, h * .021)), lambda X, Y: .75 - .5 * np.clip((X - x) / h / .6, 0, 1), w)
        A = np.array([(x - q * 1.7, y), (x - q, y - st * .3), (x - q * .8, y - st * 1.4), (x + q * .8, y - st * 1.4), (x + q, y - st * .3), (x + q * 1.9, y)])
        s.pap(A); s.shtr(A, s.par(A, 82, max(1.3, q * .55)), lambda X, Y: .25 + .75 * np.clip((X - x) / q / 1.6 + .4, 0, 1), w)
        s.lin(krkut(A[:3], 5), w * 1.0, .15); s.lin(krkut(A[3:], 5), w * 1.5, .15)
        r = max(2.4, h * .045)
        if vyd == 0: s.lystia(x, y - h * .62, h * .33, h * .37, gust, w, r)
        elif vyd == 1: s.lystia(x + h * .04, y - h * .6, h * .37, h * .31, gust, w, r)
        elif vyd == 2: s.lystia(x, y - h * .62, h * .25, h * .4, gust, w, r)
        else:
            s.lystia(x + h * .13, y - h * .5, h * .25, h * .21, gust, w, r); s.lystia(x - h * .1, y - h * .68, h * .27, h * .28, gust, w, r)

    def voda(s, K, gap=6, w=1.2, ton=None, dovz=(30, 120), hv=1.0):
        """Вода: переривчасті хвилясті лінії."""
        P = np.asarray(K, float); g = Polygon(P).buffer(0); y = P[:, 1].min() + gap * .5; tf = ton or (lambda x, y: .6)
        while y < P[:, 1].max():
            x = P[:, 0].min() - s.r.uniform(0, dovz[1])
            while x < P[:, 0].max():
                L = s.r.uniform(*dovz); X = np.arange(x, x + L, 5.); f = s.r.uniform(0, 6.28)
                if len(X) > 2: s.shtr(g, [np.c_[X, y + hv * np.sin(X / 9 + f) + s.r.normal(0, gap * .12)]], tf, w, .1, 5)
                x += L + s.r.uniform(6, 34)
            y += gap

    def trava(s, K, n=60, h=6, w=.9):
        P = np.asarray(K, float); g = Polygon(P).buffer(0); a, b = P.min(0), P.max(0)
        for _ in range(n):
            x, y = s.r.uniform(a, b)
            if contains_xy(g, x, y):
                for d in (-.5, 0, .45): s.lin(np.array([(x + d * 3, y), (x + d * 5, y - h * .6), (x + d * 8, y - h * (1 - abs(d) * .4))]), w, .1, (1, .2), dov=5)

    def obrizaty(s, n0, K):
        """Обтинає все, намальоване після шару n0, по контуру K."""
        g = Polygon(K).buffer(0); x0, y0, x1, y1 = g.bounds; nov = []
        for c, D in s.o[n0:]:
            o = []
            for d in ''.join(D).split('M')[1:]:
                a, b = d.split('l'); q = np.array([int(v) for v in a.split()], float); w = np.array([int(v) for v in b.rstrip('z').replace('-', ' -').split()], float).reshape(-1, 2); P = np.vstack([q, q + np.cumsum(w, axis=0)]) / 10
                if P[:, 0].min() >= x0 and P[:, 0].max() <= x1 and P[:, 1].min() >= y0 and P[:, 1].max() <= y1: o.append('M' + d); continue
                z = Polygon(P).buffer(0).intersection(g)
                for t in getattr(z, 'geoms', [z]):
                    if t.geom_type == 'Polygon' and t.area > .02:
                        o.append(s._d(np.array(t.exterior.coords)[:-1], .05))
            if o: nov.append((c, o))
        s.o[n0:] = nov

    # --- вивід
    def svg(s, extra=''):
        return '<g transform="scale(.1)">%s</g>' % ''.join('<path class="%s" d="%s"/>' % (c, ''.join(d)) for c, d in s.o) + extra


def znimok(fn, body, vb, W=1200, tlo='#efe5cf', ink='#1d1712', css=''):
    x, y, w, h = map(float, vb.split()); open(fn, 'w').write('<!doctype html><body style="margin:0;background:%s"><style>.gp{fill:%s}.gi{fill:%s}text{fill:%s;font-family:serif}%s</style><svg viewBox="%s" width="%d">%s</svg>' % (tlo, tlo, ink, ink, css, vb, W, body))


def druk(fn, body, vb, W=2400, q=82):
    """Друкує рисунок у webp: чорна фарба на прозорому тлі."""
    import os, tempfile
    from PIL import Image, ImageOps
    from playwright.sync_api import sync_playwright
    x, y, w, h = map(float, vb.split()); t = tempfile.mkdtemp(); znimok(t + '/a.html', body, vb, W, '#fff', '#000')
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': int(W * h / w)}); pg.goto('file://' + t + '/a.html'); pg.screenshot(path=t + '/a.png'); b.close()
    g = ImageOps.invert(Image.open(t + '/a.png').convert('L')).quantize(16).convert('L'); im = Image.new('RGBA', g.size, (29, 23, 18, 0)); im.putalpha(g); im.save(fn, lossless=True, quality=100, method=6)
    os.remove(t + '/a.png'); os.remove(t + '/a.html'); os.rmdir(t); print(fn, im.size, os.path.getsize(fn))
