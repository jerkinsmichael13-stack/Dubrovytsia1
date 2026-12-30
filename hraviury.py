"""Рисунки приладів для «Фізичного кабінету», зроблені «гравером». Кожна функція повертає готовий SVG-вміст.
Рухомі частини лежать в окремих групах із тими самими data-n, що їх знає piiary-kabinet.js."""
from hraver import *

VODA = '<pattern id="hrV" width="44" height="9" patternUnits="userSpaceOnUse"><path class="hv" d="M0 0H44V9H0Z"/><path class="hvl" d="M2 2.6q8-1.700 16 0t15 0M20 7.100q7-1.500 13 0t11 0M0 7.100q3 .8 7 0"/></pattern>'
VYNO = '<pattern id="hrW" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><path class="hw" d="M0 0H7V7H0Z"/><path class="hwl" d="M0 1.800H7M0 5.300H7"/></pattern>'
g = lambda h, a='': '<g%s>%s</g>' % (a and ' ' + a, h.svg())


def lezh(h, x0, x1, cy, prof, **k):
    """Точене тіло лежачи: prof = [(x, півширина), ...]."""
    n = len(h.o); h.tokar(cy, prof, **k); nov = h.o[n:]; del h.o[n:]
    for c, D in nov:
        o = []
        for d in ''.join(D).split('M')[1:]:
            a, b = d.split('l'); q = [int(v) for v in a.split()]; w = [int(v) for v in b.rstrip('z').replace('-', ' -').split()]
            f = lambda v: str(v) if v < 0 else ' ' + str(v)
            o.append('M%d %dl' % (q[1], q[0]) + ''.join(f(w[i + 1]) + f(w[i]) for i in range(0, len(w), 2)).strip() + 'z')
        h._k(c, ''.join(o)) if c == 'gi' else h.o.append((c, o))


def stinka(h, P, w=1.0, gap=3.2, kw=1.7):
    """Стінка посудини в розрізі: косий штрих."""
    K = krkut(np.vstack([P, P[:1]]), 5); h.pap(K); h.shtr(K, h.par(K, -45, gap), lambda x, y: .75, w, .1, 3); h.kont(K, kw, wob=.15)


def trubka(h, P, r=4.5, w=1.7):
    """Трубка: два обриси й тінь."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); N = np.c_[-T[:, 1], T[:, 0]] / np.hypot(*T.T)[:, None]; A, B = P + N * r, P - N * r; h.pap(np.vstack([A, B[::-1]]))
    D, S = (A, B) if (N @ np.array([1, .4])).mean() > 0 else (B, A)
    h.lin(D, w * 1.35, .12, (1, 1)); h.lin(S, w, .12, (1, 1)); q = (D - P); h.lin(P + q * .45, w * .55, .1); h.lin(P + q * .68, w * .55, .1)


def pidloha(h, x0, x1, y, n=16, gl=22):
    for i in range(n):
        a = h.r.uniform(x0, x1 - 30); yy = y + 2 + (gl - 3) * h.r.random() ** 1.5; h.lin([(a, yy), (a + h.r.uniform(26, 90), yy)], 1.1, .3, (.1, .1), dov=20)


def heron():
    a = H(21)                                                                                      # тло: колонки й п'єдестал
    for x in (106, 254): a.tokar(x, [(305, 4), (307, 8), (311, 5), (330, 6), (348, 9.5), (366, 6), (388, 5), (394, 9), (400, 9)], 3, 1.2, kw=1.6)
    for x in (106, 254): a.tokar(x, [(126, 4), (130, 8), (136, 5), (152, 7), (166, 9), (180, 6), (190, 5), (196, 9), (201, 9)], 3, 1.2, kw=1.6)
    b = H(22)                                                                                      # передні деталі
    trubka(b, hust([(128, 112), (128, 492)], 8)); trubka(b, hust([(232, 408), (232, 212)], 8)); trubka(b, hust([(180, 292), (180, 64)], 8), 3.6)
    for y in (200, 400): stinka(b, [(100, y - 1), (260, y - 1), (260, y + 101), (252, y + 101), (252, y + 7), (108, y + 7), (108, y + 101), (100, y + 101)]); stinka(b, [(94, y + 98), (266, y + 98), (266, y + 107), (94, y + 107)])
    for x, y in ((128, 200), (180, 200), (232, 200), (128, 299), (128, 400), (232, 400)): b.tokar(x, [(y - 5, 7), (y - 2, 9), (y + 4, 9), (y + 7, 7)], 2.4, 1.1, kw=1.4)
    stinka(b, [(86, 80), (94, 80), (104, 117), (256, 117), (266, 80), (274, 80), (262, 125), (98, 125)]); b.lin(el(180, 80, 90, 7, 180, 360), 1.2, .1); b.tokar(128, [(113, 7), (116, 9), (120, 9)], 2, 1, kw=1.3)
    b.tokar(180, [(58, 2.6), (61, 5.5), (66, 4), (70, 4)], 2, 1, kw=1.3)
    b.doshka([(70, 507), (290, 507), (300, 520), (60, 520)], 3.4, 0, 1.1, .5); pidloha(b, 40, 330, 520, 14, 12)
    return ('<defs>%s</defs>' % VODA) + g(a) + '<path class="pov" d="M108 207H252V300H108ZM108 407H252V500H108Z"/><path class="vd" data-n="ca" d=""/><path class="vd" data-n="mid" d=""/><path class="vd" data-n="low" d=""/>' + g(b) + '<path class="st" data-n="st" d=""/><g class="na"><text x="306" y="108">Чаша</text><text x="306" y="254">Середня</text><text x="306" y="454">Нижня</text></g>'


def kelykh():
    t = np.linspace(0, 1, 40); u = 1 - t; X = 180 - (95 * u ** 3 + 285 * u * u * t + 390 * u * t * t + 168 * t ** 3); X = X  # півширина
    Y = 60 * u ** 3 + 570 * u * u * t + 750 * u * t * t + 262 * t ** 3
    n = len(X); xl = 180 - (180 - (95 * u ** 3 + 285 * u * u * t + 390 * u * t * t + 168 * t ** 3)); hw = 180 - (95 * u ** 3 + 285 * u * u * t + 390 * u * t * t + 168 * t ** 3)
    b = H(31)
    # скло: подвійна стінка, полиски
    for s in (-1, 1):
        V = np.c_[180 + s * hw, Y]; Z = np.c_[180 + s * (hw + 5.5), Y + np.linspace(0, 6, n)]; K = np.vstack([V, Z[::-1]]); b.pap(K); b.shtr(K, b.par(K, -45, 3.2), lambda x, y: .7, 1, .1, 3); b.lin(V, 1.5, .12, (1, 1)); b.lin(Z, 2.4 if s > 0 else 1.7, .12, (1, 1))
    for k, (a0, a1) in enumerate(((8, 30), (10, 28), (13, 25))): b.lin(np.c_[180 + (hw - 9 - k * 4.5), Y][a0:a1], 1.15, .1, (.1, .1), dov=40)
    for k, (a0, a1) in enumerate(((4, 13), (5, 11))): b.lin(np.c_[180 - (hw - 9 - k * 4.5), Y][a0:a1], 1.0, .1, (.1, .1), dov=30)
    b.lin(el(180, 60, 88, 9, 180, 360), 1.3, .1); b.lin(el(180, 60, 88, 9, 0, 180), 1.9, .1)
    # ніжка й стопа
    stinka(b, [(166.5, 262), (173, 262), (173, 418), (166.5, 418)]); stinka(b, [(187, 262), (193.5, 262), (193.5, 418), (187, 418)])
    for s in (-1, 1):
        K = [(180 + s * 13.5, 268), (180 + s * 13.5, 296), (180 + s * 21, 301), (180 + s * 25, 311), (180 + s * 21, 321), (180 + s * 13.5, 327), (180 + s * 13, 356)] + [tuple(q) for q in kryva([(180 + s * 13, 356), (180 + s * 14.5, 384), (180 + s * 26, 401), (180 + s * 58, 411), (180 + s * 86, 416)], 6)] + [(180 + s * 86, 422), (180 + s * 7, 422), (180 + s * 7, 268)]; K = np.array(K, float); C = krkut(np.vstack([K, K[:1]]), 5)
        b.pap(C); b.shtr(C, b.par(C, 0, 3.2), lambda x, y, s=s: np.clip(.38 + (x - 180) / 90 * .8 + (.1 if s > 0 else -.1), 0, 1), 1.2, .1, 3); b.kont(C, 1.8, wob=.12)
    P = np.vstack([hust([(205, 246), (205, 128)], 5), el(192.5, 128, 12.5, 16, 0, -180, 22), hust([(180, 129), (180, 420)], 5)]); trubka(b, P, 4.6, 1.5)
    pidloha(b, 60, 300, 424, 12, 16)
    return '<defs>%s</defs><path class="vy" data-n="vy" d=""/>%s<path class="st" data-n="pot" d=""/><path class="st" data-n="lyv" d=""/>' % (VYNO, g(b))


def kuli():
    a = H(41); f = lambda o, k: o
    a.doshka([(52, 350), (388, 350), (400, 366), (40, 366)], 3.6, 0, 1.2, .5); a.doshka([(40, 366), (400, 366), (400, 377), (40, 377)], 3.2, 0, 1.2, .65); pidloha(a, 20, 420, 377, 14, 12)
    for x in (72, 368): a.tokar(x, [(20, 1), (26, 5), (31, 3), (34, 10), (40, 10), (44, 6), (56, 6), (62, 11), (70, 7), (110, 8), (190, 10.5), (262, 8.5), (300, 7), (306, 11), (314, 7), (322, 8), (332, 14), (340, 14), (344, 18), (354, 18)], 3.4, 1.35, kw=1.9)
    a.doshka([(60, 36), (380, 36), (380, 50), (60, 50)], 3.4, 0, 1.2, .35)
    for x in (191.5, 248.5): a.tokar(x, [(50, 4), (53, 5.5), (58, 3), (61, 3)], 2, 1, kw=1.3)
    def kul(gl, sd):
        h = H(sd); h.kulia(0, 258, 28, 2.5 if not gl else 2.2, 1.25 if not gl else 1.6, .0 if not gl else .3, 1.9)
        if gl: h.shtr(el(0, 258, 27, 27), h.par(el(0, 258, 27, 27), -40, 3), lambda x, y: .4 + (x + y - 258) / 90, 1); [h.lin(el(h.r.uniform(-17, 17), 258 + h.r.uniform(-17, 17), 3.4, 2, 0, 220, 8), 1.2, .1) for _ in range(7)]
        else: h.tokar(0, [(227, 2), (231, 3.4), (234, 3)], 1.6, .9, kw=1.1)
        return h.svg()
    nit = H(43); nit.lin([(0, 18), (0, 229)], 1.5, .1, (1, 1)); o = g(a)
    for i in (1, 2): o += '<g data-n="k%d" transform="translate(%s 40)">%s<g class="ku-k">%s</g><g class="ku-g">%s</g></g>' % (i, 191.5 if i == 1 else 248.5, nit.svg(), kul(0, 44 + i), kul(1, 47 + i))
    return o


def tsylindr():
    a = H(51); a.lin([(20, 331), (575, 331)], 2, .4); pidloha(a, 20, 580, 331, 22, 18)
    d = H(52); d.doshka([(-10, 0), (620, 0), (620, 14), (-10, 14)], 3.2, 0, 1.3, .45, 2.1)
    c = H(53); K = el(0, 0, 52, 52, n=90); c.pap(K)
    for r in np.arange(7, 50, 4.1):
        t0 = c.r.uniform(0, 360); q = el(c.r.normal(0, .7), c.r.normal(0, .7), r, r * .985, t0, t0 + c.r.uniform(250, 345), 60); c.lin(q, 1.05, .5, (.2, .2))
    for _ in range(9): q = c.r.uniform(0, 6.28); r0 = c.r.uniform(8, 32); c.lin([(r0 * math.cos(q), r0 * math.sin(q)), (50 * math.cos(q + .04), 50 * math.sin(q + .04))], 1, .3, (.1, .6))
    c.kont(K, 2.6, wob=.2); c.lin(el(0, 0, 48.5, 48.5, n=80), 1, .2); q = el(0, -29, 16, 16, n=40); c.pap(q); c.shtr(q, c.par(q, 45, 2.6), lambda x, y: .95, 1.5, .1, 3); c.shtr(q, c.par(q, -45, 2.6), lambda x, y: .75, 1.3, .1, 3); c.kont(q, 2); c.zal(el(0, 0, 2.4, 2.4, n=12))
    z = H(54); z.shtr(K, z.par(K, 48, 3.4), lambda x, y: np.clip((x * .62 + y * .78) / 52 - .28, 0, 1) * 1.1, 1.25)      # тінь не крутиться разом із циліндром
    return g(a) + '<g data-n="do">%s</g><g data-n="cy">%s</g><g data-n="ct">%s</g>' % (d.svg(), c.svg(), z.svg())


def elektryka():
    n = dict(neg=True); a = H(61, **n)
    a.doshka([(58, 384), (620, 384), (634, 398), (44, 398)], 3.4, 0, 1.2, .55); a.doshka([(44, 398), (634, 398), (634, 407), (44, 407)], 3, 0, 1.2, .8)
    for x in (120, 230): a.tokar(x, [(96, 1), (102, 6), (107, 3), (110, 10), (124, 10), (128, 6), (150, 7), (218, 10), (228, 10), (300, 7), (340, 8), (348, 12), (356, 8), (366, 14), (378, 14), (386, 17)], 3.4, 1.4, kw=1.8)
    a.doshka([(106, 110), (244, 110), (244, 123), (106, 123)], 3.2, 0, 1.2, .4)
    d = H(62, **n); K = el(175, 220, 92, 92, n=120)                                                                       # скляний диск і корба
    for r in (88.5, 60, 57): d.lin(el(175, 220, r, r, n=100), 1.0 if r < 80 else .9, .1)
    for t0 in (22, 112, 202, 292):
        for k in range(7): r = 64 + k * 3.4; d.lin(el(175, 220, r, r, t0 + k * 2.2, t0 + 34 - k * 2.6, 20), 1.05, .15, (.1, .1), dov=20)
        for k in range(5): r = 22 + k * 6; d.lin(el(175, 220, r, r, t0 + 40 + k * 3, t0 + 74 - k * 3, 16), .9, .15, (.1, .1), dov=16)
    d.kont(K, 2.4, wob=.1); e = H(63, **n)
    e.doshka([(170, 220), (180, 220), (179, 300), (171, 300)], 2.6, 90, 1.1, .4, 1.8); e.kulia(175, 303, 11, 2.2, 1.1, 0, 1.7); e.kulia(175, 220, 13, 2.3, 1.1, 0, 1.8); e.kulia(175, 220, 5, 1.8, 1, 0, 1.4)
    c = H(64, **n)
    for y0, y1 in ((114, 152), (288, 326)): c.doshka([(156, y0), (194, y0), (194, y1), (156, y1)], 3, 90, 1.2, .55); [c.kulia(x, y, 2.4, 1.2, .8, 0, 1.0) for x in (161, 189) for y in (y0 + 6, y1 - 6)]
    for x in (320, 382): c.tokar(x, [(233, 4), (238, 6), (244, 4), (366, 4), (372, 8), (380, 8), (386, 13)], 4.6, 1.1, kw=1.6)
    lezh(c, 0, 0, 220, [(288, 2), (292, 9), (299, 14), (306, 15), (404, 15), (411, 14), (418, 9), (422, 4)], gap=2.9, w=1.4, bg=.12, kw=1.9)
    for x in (310, 400): c.lin(el(x, 220, 3, 15, -90, 90, 20), 1.3, .1)
    lezh(c, 0, 0, 220, [(420, 2.6), (436, 2.6)], gap=2, w=1, kw=1.5); lezh(c, 0, 0, 220, [(272, 2.2), (290, 2.2)], gap=2, w=1, kw=1.4)
    for y in np.arange(202, 240, 6): c.lin([(272, y), (266, y + .4)], 1.5, .1)
    c.lin([(272, 200), (272, 240)], 2, .1); c.kulia(448, 220, 15, 2.3, 1.25, 0, 1.9)
    f = H(65, **n); f.tokar(0, [(233, 2.6), (240, 4.5), (246, 3), (300, 4), (346, 3.2), (356, 6), (364, 4), (372, 10), (380, 12), (386, 16)], 3.2, 1.1, kw=1.6); f.kulia(0, 220, 15, 2.3, 1.25, 0, 1.9)
    return g(a) + '<circle class="sklo" cx="175" cy="220" r="92"/><g data-n="dy">%s%s</g>%s<g data-n="ku2">%s</g><path class="is" data-n="is" d=""/>' % (d.svg(), e.svg(), c.svg(), f.svg())


def pliashka():
    h = H(71); h.tokar(0, [(-46, 6), (-42, 7), (-38, 6), (-24, 6), (-16, 9), (-8, 20), (0, 23), (34, 23), (40, 21), (43, 19)], 3, 1.3, kw=2); K = [(-15, 6), (13, 6), (13, 28), (-15, 28)]; h.pap(K); h.kont(krkut(K + K[:1], 5), 1.3); [h.lin([(-11, y), (9, y)], 1.1, .4) for y in (12, 17, 22)]
    for k in range(4): h.lin(kryva([(k * 3 - 6, -50), (k * 3 - 12 + 3 * math.sin(k), -62), (k * 4 - 5, -74), (k * 5 - 12, -88 - k * 3)], 6), 1.0, .3, (.6, .1), dov=20)
    return h.svg()


def arkush():
    h = H(72); P = [(18, 22), (620, 12), (628, 344), (10, 350)]
    K = np.vstack([hust([P[0], P[1]], 20), hust([P[1], (628, 306)], 20), kryva([(628, 306), (622, 330), (592, 342)], 8), hust([(592, 342), P[3]], 20), hust([P[3], P[0]], 20)]); s = K + [7, 8]
    h.shtr(s, h.par(s, 45, 4), lambda x, y: .8, 1.3); u = h.svg(); h = H(73); h.lin(np.vstack([K, K[:1]]), 1.9, .5, (1, 1)); q = kryva([(628, 306), (606, 312), (592, 342)], 8); z = np.vstack([q, kryva([(592, 342), (622, 330), (628, 306)], 8)]); h.shtr(z, h.par(z, 50, 2.8), lambda x, y: .7, 1.1, .1, 3); h.lin(q, 1.8, .2, (1, 1))
    return u, 'M' + 'L'.join('%.0f %.0f' % tuple(p) for p in K) + 'Z', h.svg()


def stolyk(tlo=False):
    a = bereh = H(81)                                                                                       # краєвид: ліс, річка, берег
    for x in np.arange(-6, 650, 15): a.lystia(x + a.r.uniform(-5, 5), 88 - a.r.uniform(0, 7), 13, a.r.uniform(8, 15), 1.3, .85, 3.5, .35)
    a.pap([(-10, 92), (650, 92), (650, 420), (-10, 420)])
    for _ in range(26): x, y = a.r.uniform(0, 600), a.r.uniform(96, 122); a.lin([(x, y), (x + a.r.uniform(16, 60), y)], 1, .3, (.1, .1))
    A = kryva([(-10, 134), (120, 128), (290, 140), (450, 158), (560, 140), (650, 126)], 14); B = kryva([(-10, 232), (120, 220), (260, 232), (400, 244), (540, 232), (650, 214)], 14); K0 = K = np.vstack([A, B[::-1]]); a.pap(K)
    a.voda(K, 7, 1.35, lambda x, y: .7, (30, 120)); a.shtr(np.vstack([A, A[::-1] + [0, 8]]), a.par(A, 84, 3.4), lambda x, y: .9, 1.2); a.lin(A, 2.2); a.lin(B, 2.2); a.shtr(np.vstack([B, B[::-1] + [0, 7]]), a.par(B, 78, 4), lambda x, y: .8, 1)
    for x in (24, 52, 214, 236, 520, 604, 616):
        i = int(np.argmin(abs(B[:, 0] - x))); y = B[i][1]
        for e in range(5): q = a.r.uniform(-.3, .3); a.lin(kryva([(x + e * 3, y + 5), (x + e * 3 + q * 9, y - 12), (x + e * 3 + q * 26, y - 25 + a.r.uniform(0, 8))], 5), 1.3, .1, (1, .1))
    for _ in range(60): x, y = a.r.uniform(0, 620), a.r.uniform(250, 396); a.lin([(x, y), (x + a.r.uniform(12, 50), y)], .95, .3, (.1, .1))
    a.trava([(0, 250), (640, 250), (640, 398), (0, 398)], 46, 7, 1)
    d = H(82); d.derevo(0, 4, 78, 0, w=1.15)
    s = H(83)                                                                                       # столик на трьох ногах
    for x1 in (-22, 22, 2): s.pap([(x1 * .5 - 2, 8), (x1 * .5 + 2, 8), (x1 + 1.6, 42), (x1 - 1.6, 42)]); s.lin([(x1 * .5 - 2, 8), (x1 - 1.6, 42)], 1.3, .1); s.lin([(x1 * .5 + 2, 8), (x1 + 1.6, 42)], 1.9, .1)
    s.shtr(el(16, 43, 34, 4), s.par(el(16, 43, 34, 4), 0, 2.2), lambda x, y: .7, 1)
    s.doshka([(-30, 3), (-22, -15), (31, -15), (28, 3)], 3.6, 0, 1.1, .3, 1.8); s.doshka([(-30, 3), (28, 3), (28, 8), (-30, 8)], 2.4, 0, 1.1, .7, 1.5); K = [(-20, 0), (-14, -12.5), (24, -12.5), (22, 0)]; s.pap(K); s.kont(krkut(K + K[:1], 4), 1.1, wob=.1)
    l = H(84); l.doshka([(-19, -2.6), (19, -2.6), (19, 2.6), (-19, 2.6)], 2, 0, 1, .5, 1.5)
    for x in (-17, 17): l.zal([(x - 1.6, -5), (x + 1.6, -5), (x + 1.6, 5), (x - 1.6, 5)])
    k = H(85); k.tokar(0, [(-12, 1), (-9, 3), (0, 2.2), (10, .6)], 2, .9, kw=1.2)
    return a if tlo else '<path class="gv" d="M' + 'L'.join('%.0f %.0f' % tuple(q) for q in K0[::4]) + 'Z"/><image class="f-g" href="vlasnyky-scans/hr-bereh.webp" x="0" y="60" width="640" height="340"/><path class="ba" data-n="ba" d=""/><path class="ln" data-n="l1" d=""/><path class="ln" data-n="l2" d=""/><g data-n="dr">%s</g><g data-n="s1"><g transform="translate(0 6)">%s</g><g data-n="r1">%s</g></g><g data-n="s2"><g transform="translate(0 6)">%s</g><g data-n="r2">%s</g></g><g data-n="p1">%s</g><g data-n="p2">%s</g><g class="na na--t"><text x="560" y="196">річка</text><text data-n="tb" x="0" y="0"></text></g>' % (d.svg(), s.svg(), l.svg(), s.svg(), l.svg(), k.svg(), k.svg())


def druky():
    druk('vlasnyky-scans/hr-bereh.webp', stolyk(True).svg(), '0 60 640 340', 1280)


if __name__ == '__main__':
    CSS = '.gv{fill:#b9cbc6}.hv{fill:#9dbab8}.hvl{fill:none;stroke:#1d1712;stroke-width:1}.hw{fill:#a8515c}.hwl{stroke:#3d0d14;stroke-width:.9}.vd{fill:url(#hrV)}.vy{fill:url(#hrW)}.pov{fill:#efe5cf}.sklo{fill:rgba(120,120,120,.2)}.ku-g{display:none}'
    L = [('heron', heron(), '50 40 320 500'), ('kelykh', kelykh(), '50 40 260 410'), ('kuli', kuli(), '0 8 440 385'), ('tsyl', tsylindr().replace('data-n="do"', 'transform="translate(30 316) rotate(-10)"').replace('data-n="cy"', 'transform="translate(270 220)"').replace('data-n="ct"', 'transform="translate(270 220)"'), '0 60 600 290'), ('el', elektryka().replace('data-n="ku2"', 'transform="translate(510 0)"'), '30 84 620 330'), ('stol', stolyk().replace('data-n="s1"', 'transform="translate(150 330)"').replace('data-n="s2"', 'transform="translate(300 330)"').replace('data-n="dr"', 'transform="translate(430 150)"'), '0 60 640 340')]
    o = ''
    for n, b, vb in L:
        print(n, len(b)); neg = n == 'el'; o += '<div style="display:inline-block;vertical-align:top;margin:6px;%s"><svg viewBox="%s" width="%d">%s</svg></div>' % ('background:#0f1c1a;--p:#0f1c1a;--i:#d7e4dc' if neg else '--p:#cfdedb;--i:#15241f', vb, {'heron': 330, 'kelykh': 290, 'kuli': 460, 'tsyl': 560}.get(n, 580), b)
    open('/tmp/v251/t.html', 'w').write('<body style="margin:0;background:#cfdedb"><style>.gp{fill:var(--p)}.gi{fill:var(--i)}%s</style>%s' % (CSS, o))
