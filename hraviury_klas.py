"""Рисунки для «Якби ти тут учився», «Один день» і схеми каменів, зроблені «гравером»."""
from hraver import *
from shapely.geometry import LineString as LS


def volossia(h, K, cx, cy, a, b, ton, zav=0.0, n=17, w=1.0):
    """Пасма волосся від тімені вниз."""
    for i in range(n):
        t = (i + .5) / n * 2 - 1; P = kryva([(cx + t * a * .18, cy - b * .92), (cx + t * a * .82, cy - b * .35), (cx + t * a * 1.0 + zav * math.sin(i * 1.3), cy + b * .3), (cx + t * a * .82 + zav * math.cos(i), cy + b * .95)], 6)
        h.shtr(K, [P], lambda x, y, t=t: ton + .35 * np.clip((x - cx) / a, -1, 1) + .1 * math.sin(i * 2.1), w, .1, 3)


def khlopets(v):
    """Учень зі спини: дивиться на вчителя. Поле 40 × 58."""
    h = H(100 + v, wob=.12); kap = [.18, .62, .4, .8, .3, .55, .24, .7][v]; vol = [.75, .45, .9, .3, .65, .85, .35, .6][v]
    K = np.vstack([kryva([(2.5, 58), (2.8, 46), (6, 37.5), (14.5, 32.5)], 5), [(20, 31.5)], kryva([(25.5, 32.5), (34, 37.5), (37.2, 46), (37.5, 58)], 5), [(2.5, 58)]]); h.pap(K, 'gc')
    for x0 in np.arange(4, 37, 1.55): h.shtr(K, [kryva([(20 + (x0 - 20) * .45, 32), (20 + (x0 - 20) * .92, 41), (x0, 58)], 5)], lambda x, y: kap + .4 * np.clip((x - 20) / 17, -1, 1), .85, .1, 3)
    h.kont(K, 1.5, wob=.1); h.lin([(20, 36), (20, 58)], .9, .15)
    for s in (-1, 1): h.lin(kryva([(20 + s * 10.5, 40), (20 + s * 12, 48), (20 + s * 11.5, 58)], 5), .9, .1)
    P = [(15.5, 26), (24.5, 26), (25, 34), (15, 34)]; h.pap(P); h.lin([(15.6, 27), (15.1, 33)], 1, .05); h.lin([(24.4, 27), (24.9, 33)], 1.3, .05)
    C = np.vstack([kryva([(12, 34.5), (15, 31), (20, 30.4), (25, 31), (28, 34.5)], 4), kryva([(28, 34.5), (24, 36.6), (20, 37), (16, 36.6), (12, 34.5)], 4)]); h.pap(C); h.kont(C, 1.1, wob=.05)
    for s in (-1, 1): e = el(20 + s * 10.2, 20, 1.9, 2.9, n=16); h.pap(e); h.kont(e, .95, wob=.05)
    if v in (2, 5):                                                                            # кучері
        q = el(20, 17.5, 10.8, 12.6, n=50); h.pap(q); h.lystia(20, 17.5, 10.6, 12.2, 1.5 if v == 2 else .9, .85, 2.6, .35)
    else:
        nyz = [29.5, 31.5, 0, 28, 30.5, 0, 33, 29][v]; q = np.vstack([el(20, 16.6, 10.4, 11.6, 180, 360, 24), kryva([(30.4, 17), (30.2, 23), (28.4, nyz - 1), (20, nyz + .8), (11.6, nyz - 1), (9.8, 23), (9.6, 17)], 5)]); h.pap(q); h.kont(q, 1.25, wob=.1); volossia(h, q, 20, 17, 10.4, 13, vol, .5)
        if v in (1, 4, 7):                                                                     # коса зі стрічкою
            K = kryva([(17.6, nyz - 1), (18, nyz + 7), (20, nyz + 13), (22, nyz + 7), (22.4, nyz - 1)], 5); h.pap(K); h.kont(K, 1.1, wob=.05)
            for x in (18.8, 20, 21.2): h.lin([(x, nyz), (20, nyz + 11)], .8, .1)
            for s in (-1, 1): Z = [(20, nyz + .6), (20 + s * 5, nyz - 2), (20 + s * 5, nyz + 3.4)]; h.zal(Z)
        if v == 6: h.lin(kryva([(20, 5), (19.4, 14), (20, 30)], 5), 1.1, .15)
    return h.svg()


def uchytel():
    """Піар за катедрою. Поле 120 × 112."""
    h = H(120, wob=.14); K = np.vstack([kryva([(36, 74), (37, 58), (43, 47), (54, 42.500)], 6), kryva([(66, 42.5), (77, 47), (83, 58), (84, 74)], 6)]); h.pap(K); Kz = np.vstack([K, K[:1]])
    for x0 in np.arange(37, 84, 1.7): h.shtr(Kz, [kryva([(60 + (x0 - 60) * .4, 42), (60 + (x0 - 60) * .9, 55), (x0, 76)], 6)], lambda x, y: .72 + .25 * (x - 60) / 24, 1.25, .1, 3)
    h.kont(Kz, 1.7, wob=.1); P = [(55, 36), (65, 36), (66, 44), (54, 44)]; h.pap(P)
    for s in (-1, 1): Z = [(60, 43), (60 + s * 7, 42), (60 + s * 6.4, 49), (60 + s * .6, 47.5)]; h.pap(Z); h.kont(krkut(Z + Z[:1], 3), 1.1, wob=.05)
    for y in (51, 56, 61, 66): h.zal(el(60, y, .8, .8, n=8))
    F = np.vstack([kryva([(50.6, 22), (51.2, 30), (54.6, 36.6), (60, 39.2), (65.4, 36.6), (68.8, 30), (69.4, 22)], 6), el(60, 22, 9.4, 11, 0, -180, 24)]); h.pap(F); h.kont(F, 1.3, wob=.05)
    h.shtr(F, h.par(F, 62, 1.7), lambda x, y: np.clip((x - 62.5) / 9, 0, 1) * .9, .8, .1, 3)
    for s in (-1, 1):                                                                           # очі, брови, вуха
        x = 60 + s * 4.1; h.lin(kryva([(x - 2, 24.4), (x, 23.5), (x + 2, 24.4)], 4), .85, .02, dov=2); h.zal(el(x, 24.7, .75, .85, n=9)); h.lin(kryva([(x - 2.4, 21.9 + s * .1), (x, 21), (x + 2.4, 21.9)], 4), 1.1, .03, (.4, .4), dov=2); e = el(60 + s * 9.7, 25.4, 1.5, 2.6, n=14); h.pap(e); h.kont(e, .85, wob=.03)
    h.lin([(60.4, 23.6), (61.7, 29.2), (59.8, 29.9)], .8, .03, dov=2); h.lin(kryva([(57.2, 33.4), (60, 34), (62.8, 33.3)], 4), 1, .03, (.3, .3), dov=2); h.lin([(58.8, 35.4), (61.2, 35.4)], .6, .03, dov=1)
    V = np.vstack([kryva([(49.8, 25), (48.8, 17), (52.4, 11), (60, 8.8), (67.6, 11), (71.2, 17), (70.2, 25)], 6), kryva([(70.2, 25), (68.6, 20), (65, 16.6), (60, 16), (55, 16.6), (51.4, 20), (49.8, 25)], 6)]); h.pap(V); h.kont(V, 1.1, wob=.05)
    for i in range(20): t = math.radians(188 + i * 8.6); h.shtr(V, [[(60 + 5 * math.cos(t), 21 + 5 * math.sin(t)), (60 + 13 * math.cos(t), 22 + 14 * math.sin(t))]], lambda x, y: .75, .9, .1, 2)
    for s in (-1, 1):                                                                           # руки з книжкою
        A = [(60 + s * 22, 60), (60 + s * 23.5, 72), (60 + s * 10, 74), (60 + s * 9, 69)]; h.pap(A); C = krkut(A + A[:1], 4); h.shtr(C, h.par(A, 20, 1.6), lambda x, y: .85, 1.1, .1, 3); h.kont(C, 1.2, wob=.05); q = el(60 + s * 8.4, 71.4, 3.2, 2.3, n=16); h.pap(q); h.kont(q, .95, wob=.05)
    for s in (-1, 1): B = [(60, 70), (60 + s * 13, 66.5), (60 + s * 13.500, 73.5), (60, 77)]; h.pap(B); h.kont(krkut(B + B[:1], 4), 1.2, wob=.05); [h.lin([(60 + s * 2.2, 71.3 + k * 1.6), (60 + s * 11.5, 68.7 + k * 1.6)], .55, .1) for k in range(3)]
    h.doshka([(19, 76), (101, 76), (103, 82), (17, 82)], 1.9, 0, .9, .5, 1.6); h.doshka([(25, 82), (95, 82), (90, 111), (30, 111)], 2.3, 0, .8, .42, 1.6)
    for a, b in ((33, 57), (63, 87)): Z = [(a, 87), (b, 87), (b - 1, 106), (a + 1, 106)]; h.pap(Z); C = krkut(Z + Z[:1], 4); h.shtr(C, h.par(Z, 45, 2.3), lambda x, y: .6, .95, .1, 3); h.kont(C, 1.1, wob=.08)
    return h.svg()


def lava():
    h = H(130); h.doshka([(0, 2), (700, 2), (700, 13), (0, 13)], 3, 0, 1.2, .5, 2.2); [h.lin([(x, 3), (x + .5, 12)], 1.4, .1) for x in (233, 466)]; return h.svg()


def medal():
    h = H(140, wob=.15)
    for s in (-1, 1):
        K = np.vstack([kryva([(60, 35), (60 + s * 14, 14), (60 + s * 36, 6), (60 + s * 46, 20), (60 + s * 34, 33), (60, 37)], 8)]); h.pap(K, 'gb'); C = np.vstack([K, K[:1]]); h.shtr(C, h.par(K, 62 * s, 3), lambda x, y: .35 + .3 * np.sin(x / 7), 1.1, .1, 3); h.kont(C, 1.7, wob=.1)
        K = np.array([(60 + s * 3, 36), (60 + s * 31, 78), (60 + s * 17, 81), (60 + s * 11, 93), (60 - s * 3, 44)], float); h.pap(K, 'gb'); C = krkut(np.vstack([K, K[:1]]), 4); h.shtr(C, h.par(K, 56 * s, 3), lambda x, y: .4 + .25 * np.sin(y / 6), 1.1, .1, 3); h.kont(C, 1.7, wob=.1)
    h.kulia(60, 36, 7.5, 1.9, 1, .1, 1.5); K = el(60, 97, 29, 29, n=80); h.pap(K); h.shtr(K, h.par(K, 45, 2.7), lambda x, y: np.clip(((x - 60) + (y - 97)) / 42, 0, 1) * .8 + .08, 1.1, .1, 3); h.kont(K, 2.4, wob=.1); q = el(60, 97, 24.5, 24.5, n=70); h.pap(q); h.kont(q, 1.2, wob=.08)
    for a in range(0, 360, 9): t = math.radians(a); h.lin([(60 + 25.4 * math.cos(t), 97 + 25.4 * math.sin(t)), (60 + 27.8 * math.cos(t), 97 + 27.8 * math.sin(t))], 1, .02, (1, 1), dov=1)
    return h.svg()


def hrusha():
    h = H(141, wob=.2); K = kryva([(60, 34), (69, 38), (75, 55), (85, 71), (94, 90), (90, 112), (74, 123), (60, 121.5), (46, 123), (30, 112), (26, 90), (35, 71), (45, 55), (51, 38)], 8, True); h.pap(K); C = np.vstack([K, K[:1]])
    f = lambda y: np.interp(y, [34, 40, 55, 71, 90, 108, 123], [2, 11, 15, 25, 34, 32, 8]); L = [np.c_[60 + np.linspace(-1, 1, 26) * (f(y) + 1), y + 7 * np.sqrt(1 - np.linspace(-1, 1, 26) ** 2)] for y in np.arange(32, 124, 2.9)]
    h.shtr(C, L, lambda x, y: np.clip(.12 + .95 * np.clip((x - 54) / f(y), 0, 1) ** 1.4 + .3 * np.clip((y - 104) / 18, 0, 1), 0, 1), 1.4, .1, 3); h.shtr(C, h.par(K, 52, 3.2), lambda x, y: np.clip((x - 60) / f(y) - .45, 0, 1) * 1.6, 1.1, .1, 3); h.kont(C, 2.2, wob=.12)
    for _ in range(26): h.zal(el(h.r.uniform(36, 66), h.r.uniform(74, 112), .55, .55, n=7))
    h.lin(kryva([(60, 37), (61, 24), (72, 12)], 8), 4, .1, (1, 1)); P = kryva([(66, 25), (80, 13), (101, 17), (90, 29), (74, 31)], 8, True); h.pap(P); h.shtr(np.vstack([P, P[:1]]), h.par(P, 62, 2.6), lambda x, y: .4 + (y - 20) / 24, 1, .1, 3); h.kont(np.vstack([P, P[:1]]), 1.6, wob=.1); h.lin(kryva([(66, 26), (82, 22), (100, 17)], 6), 1.2, .1); h.lin(kryva([(52, 121), (60, 117), (68, 121)], 5), 1.8, .1)
    return h.svg()


def vikno():
    """Краєвид на Горинь із вікна. Поле 400 × 300, кольори кладе сторінка."""
    h = H(150)
    for i in range(34): y = 8 + i * 4.3; a = h.r.uniform(-60, 330); h.lin([(a, y), (a + h.r.uniform(50, 170), y + h.r.uniform(-1, 1))], .75, .5, (.1, .1), dov=40)
    for x in np.arange(-4, 408, 9): h.lystia(x + h.r.uniform(-3, 3), 163 - h.r.uniform(0, 6) - 4 * math.sin(x / 60), 8.5, h.r.uniform(6, 12), 1.4, .8, 2.9, .3)
    B = np.array([(-5, 172), (405, 172), (405, 236), (-5, 236)]); h.voda(B, 4.4, .95, lambda x, y: .85 - (y - 172) / 160, (20, 90)); h.lin([(-5, 172), (405, 172)], 1.6, .4)
    U = kryva([(-10, 234), (60, 228), (150, 229), (240, 233), (330, 229), (410, 223)], 14); Z = np.vstack([U, [(410, 305), (-10, 305)]]); h.lin(U, 2.1, .5); h.shtr(np.vstack([U, U[::-1] + [0, 6]]), h.par(U, 78, 2.8), lambda x, y: .85, 1)
    for _ in range(70): x, y = h.r.uniform(0, 390), h.r.uniform(238, 298); h.lin([(x, y), (x + h.r.uniform(8, 34), y)], .9, .3, (.1, .1))
    h.trava([(0, 236), (400, 236), (400, 300), (0, 300)], 130, 7, .95)
    for x in (14, 30, 344, 366, 380):
        for e in range(8): q = h.r.uniform(-.35, .35); h.lin(kryva([(x + e * 2.4, 246), (x + e * 2.4 + q * 8, 220), (x + e * 2.4 + q * 30, 198 + h.r.uniform(0, 14))], 6), 1.2, .1, (1, .1)); 
        for e in (2, 5): h.zal(el(x + e * 3, 202 + e * 2, 1.6, 6, n=14))
    return h.svg()


def dzygar():
    """Оздоба циферблата: обідок і сонце. Поле 200 × 200."""
    h = H(160, wob=.12)
    for r, w in ((96.5, 2.2), (92.500, .9), (85, .9), (60, .8)): h.lin(el(100, 100, r, r, n=140), w, .1, (1, 1))
    for i in range(60):
        t = math.radians(i * 6); c, s = math.cos(t), math.sin(t)
        if i % 5 == 0: h.zal([(100 + 85.5 * c - 1.7 * s, 100 + 85.5 * s + 1.7 * c), (100 + 92 * c - 1.7 * s, 100 + 92 * s + 1.7 * c), (100 + 92 * c + 1.7 * s, 100 + 92 * s - 1.7 * c), (100 + 85.5 * c + 1.7 * s, 100 + 85.5 * s - 1.7 * c)])
        else: h.lin([(100 + 86 * c, 100 + 86 * s), (100 + 92 * c, 100 + 92 * s)], .9, .02, (1, 1), dov=1)
    n0 = len(h.o); h.o.append(('gs', []))
    for i in range(16):
        t = math.radians(i * 22.5); c, s = math.cos(t), math.sin(t); R = 54 if i % 2 == 0 else 42; f = lambda r, b: (100 + r * c - b * s, 100 + r * s + b * c)
        if i % 2 == 0: h.lin([f(17, -4.6), f(R, 0)], .9, .05, (1, .6)); h.lin([f(17, 4.6), f(R, 0)], .9, .05, (1, .6)); [h.lin([f(18, b), f(R - 4 - b * 4, b * .25)], .7, .05, (1, .2)) for b in (1, 2.2, 3.4)]
        else: P = kryva([f(17, 0), f(24, 3), f(31, -3), f(R, 0)], 6); h.lin(P, 1.7, .05, (1, .2), dov=20)
    h.lin(el(100, 100, 16, 16, n=50), 1.3, .05, (1, 1)); h.o[n0:] = [('gs', [d for _, D in h.o[n0:] for d in D])]
    return h.svg()


STR = ('M100 116c-3 0-4-3-3-6l1.600-10-1.300-10c-6-2-8-8-4-12 3-3 6-2 6.700 1 .700-3 3.700-4 6.700-1 4 4 2 10-4 12l-1.300 10 1.600 10c1 3 0 6-3 6ZM98.800 80 100 52l1.200 28Z',
       'M98.600 122 98.900 60c-3-2-4-5-1.500-8 1-1.300 2.300-3 2.600-14 .3 11 1.600 12.700 2.600 14 2.500 3 1.500 6-1.500 8l.3 62Z')      # годинна й хвилинна стрілки


def kameni(PT):
    """Схема межових каменів у дусі старого землемірського плану. Поле 620 × 400."""
    h = H(170); M = np.array([(x, y) for _, x, y, _ in PT], float)
    def rika(P, r):
        L = LS(P); K = np.array(L.buffer(r, cap_style='flat').exterior.coords); h.pap(K)
        for q in (-r, r): h.lin(np.array(L.offset_curve(q).coords), 1.9, .5, (1, 1))
        for q in np.linspace(-r + 2.6, r - 2.6, 4):
            Q = hust(np.array(L.offset_curve(q).coords), 5); i = 0
            while i < len(Q) - 3: n = int(h.r.uniform(6, 22)); h.lin(Q[i:i + n], .95, .5, (.1, .1)); i += n + int(h.r.uniform(1, 4))
    # поля й зарості
    for _ in range(80): x, y = h.r.uniform(0, 600), h.r.uniform(8, 392); h.lin([(x, y), (x + h.r.uniform(8, 26), y)], .85, .3, (.1, .1))
    por = Polygon(M); PR = kryva([(322, 404), (328, 350), (317, 318), (318, 270), (308, 190), (304, 92), (352, 66), (452, 40)], 10); GO = kryva([(580, 404), (562, 350), (540, 322), (541, 288), (545, 210), (530, 130), (496, 76), (452, 40), (441, 12), (446, -12)], 10)
    def der(x, y, v, k): h.derevo(x, y, v, k, w=.95)
    kushi = [(x + h.r.uniform(-5, 5), y + h.r.uniform(-4, 4)) for y in np.arange(112, 330, 25) for x in np.arange(330, 530, 27)]
    for x, y in kushi:
        if por.buffer(-13).contains(LS([(x, y), (x, y - 1)])) and LS(PR).distance(LS([(x, y), (x, y - 1)])) > 17 and LS(GO).distance(LS([(x, y), (x, y - 1)])) > 17 and not (344 < x < 446 and 186 < y < 226): h.lystia(x, y - 6, 10, 8, 1, .9, 3.2, .4)
    for y in np.arange(124, 340, 24):                                                                  # сад на схід від монастиря
        for x in np.arange(203, 300, 24):
            if por.buffer(-9).contains(LS([(x, y), (x, y - 1)])) and LS(PR).distance(LS([(x, y), (x, y - 1)])) > 17 and not (200 < x < 300 and 204 < y < 256): der(x + h.r.uniform(-2, 2), y, 23, int(h.r.integers(3)))
    def blok(P, kut=45):                                                                              # будівля в плані, як малювали землеміри
        C = krkut(np.array(list(P) + [P[0]], float), 5); h.shtr(C + [3, 3], h.par(C + [3, 3], 0, 1.3), lambda x, y: .9, 1.3, .1, 3); h.pap(C); h.shtr(C, h.par(C, kut, 2.5), lambda x, y: .75, 1.2, .1, 3); h.kont(C, 1.8, wob=.1)
    blok([(103, 212), (180, 212), (180, 254), (167, 254), (167, 231), (103, 231)])
    blok([(143, 254), (149, 254), (149, 257), (174, 257), (174, 254), (180, 254), (180, 277), (174, 277), (174, 274), (149, 274), (149, 277), (143, 277)], -45); h.pap([(158, 259), (164, 259), (164, 272), (158, 272)]); h.lin([(161, 259.5), (161, 271.5)], 1.8, .05); h.lin([(157.5, 263.5), (164.500, 263.5)], 1.8, .05)
    blok([(100, 104), (108, 104), (108, 134), (100, 134)]); blok([(160, 100), (169, 100), (169, 134), (160, 134)])
    rika(PR, 7.5); rika(GO, 8.5)
    V = kryva([(8, 70), (78, 78), (180, 78), (292, 74)], 12); L = LS(V)                                    # вал: гребінь і штрихи схилів
    for q in (-2.2, 2.2): h.lin(np.array(L.offset_curve(q).coords), 1.2, .3)
    for d in np.arange(0, L.length, 4.2):
        p = np.array(L.interpolate(d).coords[0]); q = np.array(L.interpolate(min(L.length, d + 1)).coords[0]) - p; u = q / (np.hypot(*q) or 1); n = np.array([-u[1], u[0]])
        for s in (-1, 1): h.lin([p + n * s * 3.4, p + n * s * h.r.uniform(8, 11)], 1.2, .1, (1, .2))
    D = kryva([(-4, 356), (78, 350), (196, 358), (316, 336)], 10)                                           # дорога з ринку
    for q in (0, 7): h.lin(D + [0, q], 1.1, .4)
    C = np.vstack([M, M[:1]])
    for a, b in zip(C, C[1:]):
        n = int(np.hypot(*(b - a)) / 13)
        for i in range(n): h.lin([a + (b - a) * (i + .15) / n, a + (b - a) * (i + .8) / n], 2.4, .15, (1, 1))
    for x, y in M: h.lin(kryva([(x - 21, y + 15), (x - 6, y + 21), (x + 14, y + 19), (x + 24, y + 13)], 6), 1.6, .2); [h.lin([(x + a, y + 17), (x + a + 5, y + 13)], .9, .1) for a in (13, 17, 21)]
    return h.svg()


def druky():
    import piiary_storinka as S
    druk('vlasnyky-scans/hr-kameni.webp', kameni(S.KAMENI), '0 0 620 400', 1550); druk('vlasnyky-scans/hr-vikno.webp', vikno(), '0 0 400 300', 1240); druk('vlasnyky-scans/hr-lava.webp', lava(), '0 0 700 15', 1400)


if __name__ == '__main__':
    import piiary_storinka as S
    sv = lambda b, vb, w, st='': '<svg viewBox="%s" width="%d" style="margin:5px;vertical-align:top;%s">%s</svg>' % (vb, w, st, b)
    B = ''.join(sv(khlopets(v), '0 0 40 58', 70) for v in range(8)) + sv(uchytel(), '0 0 120 112', 330) + '<br>' + ''.join(sv(khlopets(v), '0 0 40 58', 180) for v in (0, 1, 2)) + sv(medal(), '0 0 120 130', 190) + sv(hrusha(), '0 0 120 130', 190) + sv(dzygar() + ''.join('<path d="%s"/>' % p for p in STR), '0 0 200 200', 260) + '<br>' + sv(kameni(S.KAMENI), '0 0 620 400', 620) + sv(vikno(), '0 0 400 300', 520, 'background:#b2cdd2')
    for n, x in (('хлопець', khlopets(1)), ('учитель', uchytel()), ('медаль', medal()), ('груша', hrusha()), ('дзиґар', dzygar())): print(n, len(x))
    open('/tmp/v251/t.html', 'w').write('<body style="margin:0;background:#e9e8e1"><style>.gp,.gc{fill:#e9e8e1}.gi{fill:#2a2018}.gb{fill:#a9c3cf}</style>' + B)
