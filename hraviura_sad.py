"""Вид піарського саду зі сходу, з-за Горині. Розташування за планом 1855 року (0,47 м на піксель вирізки),
костел за обмірною 3D-моделлю, монастир за описами 1802 і 1805 років та літографією Орди, 200 дерев за описом 1802 року.
Осі: u — на північ від осі костелу, d — на захід від його східної стіни, z — угору; усе в метрах."""
from hraver import *
import sys

W, HH = 1240, 830
X0, Y0 = 500, 332
KUT, NAH, VID, F = math.radians(-30), math.radians(17), 420., 2060.
CU, CD = 62., -22.


def pr(P):
    P = np.atleast_2d(np.asarray(P, float)); u, d, z = P[:, 0] - CU, P[:, 1] - CD, P[:, 2]
    a = u * math.cos(KUT) + d * math.sin(KUT); b = -u * math.sin(KUT) + d * math.cos(KUT)
    gl = VID + b * math.cos(NAH) - z * math.sin(NAH); v = z * math.cos(NAH) + b * math.sin(NAH)
    return np.c_[X0 + F * a / gl, Y0 - F * v / gl]


def msh(u, d):
    """Скільки одиниць рисунка в метрі на цій відстані."""
    a, b = pr([(u, d, 0), (u, d, 1)]); return abs(b[1] - a[1]) / math.cos(NAH)


def grin(d):
    """Земля: двір на нулі, далі три тераси, луг і берег."""
    d = np.asarray(d, float); return np.where(d > -58, 0, np.where(d > -114, -4., -8.))


class S3(H):
    def gran(s, Q, ton=.0, m=.9, uzd=True, w=1.0, kw=1.5, ob=True, por=.1):
        """Грань-чотирикутник A,B (низ), C,D (верх). Лінії вздовж AB з кроком m метрів; ton — число або f(частка від низу)."""
        A, B, C, D = [np.array(q, float) for q in Q]; K = krkut(np.vstack([pr([A, B, C, D]), pr([A])]), 5); s.pap(K)
        if ton is not None:
            f = ton if callable(ton) else (lambda t: ton)
            if uzd: L0, L1, R0, R1 = A, D, B, C
            else: L0, L1, R0, R1 = A, B, D, C
            n = max(2, int(np.linalg.norm((L1 - L0)) / m))
            for i in range(n):
                t = (i + .5) / n; q = pr([L0 + (L1 - L0) * t, R0 + (R1 - R0) * t]); s.shtr(K, [q], lambda x, y, t=t: f(t), w, por, 6)
        if ob: s.kont(K, kw, wob=.15)

    def gontu(s, Q, m=.75, st=1.1, w=.75):
        """Ґонт або черепиця: ряди й шви."""
        A, B, C, D = [np.array(q, float) for q in Q]; n = max(2, int(np.linalg.norm(D - A) / m)); k = max(2, int(np.linalg.norm(B - A) / st))
        for i in range(n):
            for j in range(k):
                if s.r.random() < .5: continue
                a, t, t2 = (j + .5 * (i % 2)) / k, i / n, (i + .9) / n; f = lambda a, t: (A + (B - A) * a) * (1 - t) + (D + (C - D) * a) * t
                s.lin(pr([f(a, t), f(a, t2)]), w, .05, dov=2)

    def dakh(s, Q, ton=.5, m=.8, w=1.0): s.gran(Q, ton, m, True, w); s.gontu(Q, m)

    def vik(s, o, r, z, a, b, arka=False, w=.9):
        """Вікно: o — точка на стіні (u,d), r — напрям стіни, z — низ."""
        o, r = np.array(o, float), np.array(r, float); f = lambda x, zz: (o[0] + r[0] * x, o[1] + r[1] * x, zz)
        if arka: t = np.linspace(0, math.pi, 9); P = [f(-a / 2, z), f(a / 2, z)] + [f(a / 2 * math.cos(q), z + b - a / 2 + a / 2 * math.sin(q)) for q in t]
        else: P = [f(-a / 2, z), f(a / 2, z), f(a / 2, z + b), f(-a / 2, z + b)]
        K = pr(P); s.pap(K); K2 = krkut(np.vstack([K, K[:1]]), 3); s.shtr(K2, s.par(K, 90, 1.25), lambda x, y: .95, 1.15 * w, .1, 2.5); s.kont(K2, w, wob=.08)
        if a > .9: s.lin(pr([f(0, z), f(0, z + b)]), .9 * w, .05, c='gp'); s.lin(pr([f(-a / 2, z + b * .5), f(a / 2, z + b * .5)]), .9 * w, .05, c='gp')

    def karn(s, a, b, z, w=2.0):
        s.lin(pr([(*a, z), (*b, z)]), w, .1); s.lin(pr([(*a, z - .45), (*b, z - .45)]), w * .5, .1)


def kostel(h):
    TP, TS, TX = .06, .2, .75     # тон граней: південь (сонце), схід, захід/північ
    v = lambda *p: p
    # вежі біля фасаду (захід) — позаду нави
    def vezha(u0, u1, d0, d1):
        z0, z1 = 0, 29.2
        h.gran([v(u0, d1, z0), v(u0, d0, z0), v(u0, d0, z1), v(u0, d1, z1)], TP, 1.1); h.gran([v(u0, d0, z0), v(u1, d0, z0), v(u1, d0, z1), v(u0, d0, z1)], TS + .1, .8)
        for a, d in ((u0 + .5, d0), (u1 - .5, d0)): h.lin(pr([(a, d, 14 if u0 > 0 else 9), (a, d, 28.8)]), .9, .05)
        for z in (9.4, 18.6, 29.2): h.karn((u0 - .3, d1), (u0 - .3, d0 - .3), z); h.karn((u0 - .3, d0 - .3), (u1 + .3, d0 - .3), z)
        c, e = (u0 + u1) / 2, (d0 + d1) / 2
        for z, a, b in ((24.6, 1.3, 2.9), (20.2, 1.2, 1.9)): h.vik((c, d0), (1, 0), z, a, b, True); h.vik((u0, e), (0, 1), z, a, b, True)
        x, y = pr([(c, e, 29.2)])[0]; m = msh(c, e); r = lambda q: q * m
        P = [(10.6, .05), (8.9, .12), (8.6, .55), (8.2, .5), (7.7, 1.15), (6.9, 1.3), (6.3, .95), (5.9, 1.1), (4.3, 1.0), (3.9, 1.35), (3.5, 1.7), (2.9, 2.6), (1.9, 2.95), (.9, 2.85), (.35, 2.6), (.2, 3.3), (-.1, 3.3)]
        h.tokar(x, [(y - r(a) * math.cos(NAH), r(b)) for a, b in P], 1.9, 1.35, .34, 1.4, .2); q = y - r(10.6) * math.cos(NAH)
        h.lin([(x, q + 2), (x, q - 9)], 1.5, .05); h.lin([(x - 3, q - 5), (x + 3, q - 5)], 1.4, .05)
    # щипець фасаду між вежами
    t = np.linspace(0, math.pi, 24); K = pr([(-5, 30.5, 22), (5, 30.5, 22)] + [(4.6 * math.cos(q) * (1 + .12 * math.sin(3 * q)), 30.5, 25 + 5 * math.sin(q)) for q in t]); h.pap(K); h.shtr(np.vstack([K, K[:1]]), h.par(K, 0, 3), lambda x, y: .3, 1); h.kont(np.vstack([K, K[:1]]), 2, wob=.15)
    K2 = pr([(3.7 * math.cos(q) * (1 + .12 * math.sin(3 * q)), 30.5, 25 + 4 * math.sin(q)) for q in t]); h.lin(K2, 1, .1); c = pr([(0, 30.5, 30.2), (0, 30.5, 33)]); h.lin(c, 1.6, .05); q = c.mean(0); h.lin([q + [-3, -1], q + [3, -1]], 1.4, .05)
    vezha(5.2, 10.9, 25.1, 30.7); vezha(-10.9, -5.2, 25.1, 30.7)
    # нава
    h.dakh([v(-6.6, 25.1, 17.6), v(-6.6, 7.9, 17.6), v(0, 7.9, 24.6), v(0, 25.1, 24.6)], .42, .8)
    h.gran([v(-6.2, 25.1, 12), v(-6.2, 7.9, 12), v(-6.2, 7.9, 17.6), v(-6.2, 25.1, 17.6)], lambda t: .1 + (.6 if t > .86 else 0), .8)
    for d in (22, 16.6, 11.4): h.vik((-6.2, d), (0, 1), 13.2, 1.5, 3.4, True)
    K = krkut(pr([(-6.9, 7.9, 14), (6.9, 7.9, 14), (6.9, 7.9, 18), (0, 7.9, 25.6), (-6.9, 7.9, 18), (-6.9, 7.9, 14)]), 4); h.pap(K); h.shtr(K, h.par(K, 0, 3.1), lambda x, y: .3, 1); h.kont(K, 1.7, wob=.15)
    # пресвітерій
    h.dakh([v(-5.9, 7.9, 15.2), v(-5.9, 0, 15.2), v(0, 0, 21), v(0, 7.9, 21)], .42, .8)
    h.gran([v(-5.6, 7.9, 12), v(-5.6, 0, 12), v(-5.6, 0, 15.2), v(-5.6, 7.9, 15.2)], .08, .8); h.vik((-5.6, 4), (0, 1), 12.4, 1.4, 2.4, True)
    # південна бокова нава з односхилим дахом
    h.dakh([v(-11.9, 25.1, 8.8), v(-11.9, -.2, 8.8), v(-6.2, -.2, 13.4), v(-6.2, 25.1, 13.4)], .4, .8)
    h.gran([v(-11.5, 25.1, 0), v(-11.5, 0, 0), v(-11.5, 0, 8.8), v(-11.5, 25.1, 8.8)], lambda t: .07 + (.65 if t > .9 else 0), .8)
    for d in (22, 16.6, 11.4): h.vik((-11.5, d), (0, 1), 3.6, 1.3, 3, True)
    for z in (1.6, 5.2): h.vik((-11.5, 3), (0, 1), z, 1.2, 1.9)
    # північна бокова нава: видно дах
    h.dakh([v(6.2, -.2, 13.4), v(11.9, -.2, 8.8), v(11.9, 25.1, 8.8), v(6.2, 25.1, 13.4)], .75, .8)
    # східна стіна одним полем, як на обмірі
    K = krkut(pr([(-11.5, 0, 0), (11.5, 0, 0), (11.5, 0, 8.8), (6, 0, 13.6), (6, 0, 15), (0, 0, 21.6), (-6, 0, 15), (-6, 0, 13.6), (-11.5, 0, 8.8), (-11.5, 0, 0)]), 4)
    h.pap(K); h.shtr(K, h.par(K, 0, 3.0), lambda x, y: .27, 1.0); h.kont(K, 2.1, wob=.15); h.lin(pr([(-11.5, 0, .9), (11.5, 0, .9)]), 1.2, .1); h.karn((-6, 0), (6, 0), 15, 1.7)
    for u0, u1, z in ((-11.4, -10.3, 8.9), (10.3, 11.4, 8.9), (-6, -4.9, 14.5), (4.9, 6, 14.5)):      # лопатки на кутах
        P = pr([(u0, 0, .9), (u1, 0, .9), (u1, 0, z), (u0, 0, z)]); h.lin(P[[0, 3]], .9, .05); h.lin(P[[1, 2]], 1.1, .05)
    for a, c in (((-11.9, 8.5), (-6, 13.3)), ((11.9, 8.5), (6, 13.3)), ((-6.3, 14.9), (0, 21.8)), ((6.3, 14.9), (0, 21.8))): h.lin(pr([(a[0], -.3, a[1]), (c[0], -.3, c[1])]), 2.6, .08); h.lin(pr([(a[0], -.3, a[1] - .7), (c[0], -.3, c[1] - .7)]), .9, .08)
    h.lin(el(*pr([(0, 0, 13.4)])[0], 1.75 * msh(0, 0), 1.75 * msh(0, 0)), 1.2, .08)
    tin(h, [(6, 0, 13.4), (6, 0, 1), (7.4, 0, 1), (7.4, 0, 12.2)], .5)
    q = pr([(0, 0, 13.4)])[0]; m = msh(0, 0)
    for a, b in ((-.6, 0), (.6, 0), (0, .6), (0, -.6)): h.zal(el(q[0] + a * m, q[1] + b * m, .72 * m, .72 * m, n=16))
    K = pr([(0, 0, 18.6)])[0]; h.zal(el(K[0], K[1], .45 * m, .45 * m, n=14))
    for a in (-8.4, 8.4):
        P = pr([(a - 1.05, 0, 5.7), (a + 1.05, 0, 5.7), (a + 1.05, 0, 8.1), (a - 1.05, 0, 8.1)]); h.pap(P); h.kont(krkut(np.vstack([P, P[:1]]), 4), .8, wob=.05); h.vik((a, 0), (1, 0), 6, 1.5, 1.8)
    for d0, d1 in ((25, 23.9), (19.8, 18.8), (14.5, 13.5), (9, 8), (1.1, .1)):                          # лопатки південної стіни
        for d in (d0, d1): h.lin(pr([(-11.5, d, .9), (-11.5, d, 8.4)]), .95, .05)
    h.lin(pr([(-11.5, 25, .9), (-11.5, 0, .9)]), 1.1, .1); h.karn((-11.6, 25), (-11.6, 0), 8.5, 1.5)
    a, b = pr([(0, 0, 21.6), (0, 0, 24.2)]); h.lin([a, b], 1.5, .05); h.lin([(a[0] - 3, a[1] - 6), (a[0] + 3, a[1] - 6)], 1.4, .05)


def tin(h, K, ton=.6, kut=58, gap=2.7, w=1.0):
    """Падуча тінь: косий штрих у межах контуру."""
    P = pr(K); h.shtr(P, h.par(P, kut, gap), lambda x, y: ton, w, .1, 5)


def monastyr(h):
    """Довге крило на захід і коротке вздовж саду, впритул до костелу. Два поверхи, ґонт.
    Дахи з однаковим схилом, тому коротке крило врізається в довге ендовою."""
    v = lambda *p: p; E, u0, u1, d1, KD = 8.2, 35., 54., 76., 13.; um = (u0 + u1) / 2; SH = .86; R = E + SH * (um - u0); r = E + SH * KD / 2; uv = u0 + (r - E) / SH; o = .5
    def kom(u, d, z, verkh):
        a = .75; h.gran([v(u - a, d + a, z), v(u - a, d - a, z), v(u - a, d - a, verkh), v(u - a, d + a, verkh)], .1, .6); h.gran([v(u - a, d - a, z), v(u + a, d - a, z), v(u + a, d - a, verkh), v(u - a, d - a, verkh)], .5, .5)
        h.lin(pr([(u - a - .2, d + a, verkh), (u - a - .2, d - a - .2, verkh), (u + a + .2, d - a - .2, verkh)]), 1.7, .05)
    # --- довге крило
    h.gran([v(u0, d1, 0), v(u0, KD, 0), v(u0, KD, E), v(u0, d1, E)], lambda t: .08 + (.6 if t > .9 else 0), .8); h.lin(pr([(u0, d1, .8), (u0, KD, .8)]), 1, .1); h.lin(pr([(u0, d1, 4.4), (u0, KD, 4.4)]), .8, .1)
    for i in range(11):
        for z in (1.4, 5.3): h.vik((u0, 18 + i * 5.4), (0, 1), z, 1.2, 1.9)
    kom(um + 4, 55, R - 5, R + 2.2)
    h.dakh([v(u0 - o, d1 + o, E - .4), v(u0 - o, -.4, E - .4), v(um, -.4, R), v(um, d1 + o, R)], .4, .8)
    for d in (66, 44, 24): kom(um - 1.2, d, R - 1.8, R + 2.4)
    h.lin(pr([(um, -.4, R + .15), (um, d1 + o, R + .15)]), 2.6, .1)
    # --- коротке крило: дах до ендови, причілок біля костелу
    K = krkut(pr([(11.5, 0, 6), (11.5, 0, E), (11.5, KD / 2, r + .5), (11.5, KD, E), (11.5, KD, 6), (11.5, 0, 6)]), 4); h.pap(K); h.shtr(K, h.par(K, 0, 3), lambda x, y: .12, 1); h.kont(K, 1.6, wob=.12)
    kom(24.5, KD / 2 + 1.4, r - 2.4, r + 2.5)
    A, B, C, D = (np.array(q) for q in ((11.5, -o, E - .4), (u0 - .1, -o, E - .4), (uv, KD / 2, r), (11.5, KD / 2, r)))
    K = krkut(np.vstack([pr([A, B, C, D]), pr([A])]), 5); h.pap(K); n = 9
    for i in range(n): t = (i + .5) / n; h.shtr(K, [pr([A + (D - A) * t, B + (C - B) * t])], lambda x, y: .44, 1, .1)
    h.gontu([A, B, C, D], .8); h.kont(K, 1.5, wob=.12); h.lin(pr([D + [0, 0, .15], C + [0, 0, .15]]), 2.4, .1); h.lin(pr([B, C]), 2.8, .15)
    tin(h, [B, C, C - [3.4, 0, .1], B - [1.2, 0, 0]], .7)                               # тінь в ендові
    tin(h, [(11.5, -o, E - .4), (17.5, -o, E - .4), (14.6, KD / 2, r), (11.5, KD / 2, r)], .62)          # тінь від костелу
    kom(18.6, KD / 2 - 1.6, r - 2.4, r + 2.2)
    # --- стіна в сад
    h.gran([v(11.5, 0, 0), v(u0, 0, 0), v(u0, 0, E), v(11.5, 0, E)], lambda t: .24 + (.7 if t > .9 else 0), .8)
    tin(h, [(11.5, 0, 0), (15.6, 0, 0), (17.5, 0, E), (11.5, 0, E)], .6)
    K = krkut(pr([(u0, -.2, 0), (u1, -.2, 0), (u1, -.2, E), (um, -.2, R), (u0, -.2, E), (u0, -.2, 0)]), 4); h.pap(K); h.shtr(K, h.par(K, 0, 3.0), lambda x, y: .25, 1); h.kont(K, 2, wob=.12)
    for a, c in (((u0 - o, E - .5), (um, R + .25)), ((um, R + .25), (u1 + o, E - .5))):     # вітрові дошки на причілку
        p, q = pr([(a[0], -.7, a[1]), (c[0], -.7, c[1])]), pr([(a[0], -.7, a[1] - .75), (c[0], -.7, c[1] - .75)]); W4 = np.vstack([p, q[::-1]]); h.pap(W4); h.kont(krkut(np.vstack([W4, W4[:1]]), 5), 1.5, wob=.1)
    for z, w in ((.8, 1.1), (4.4, .9)):
        h.lin(pr([(11.5, 0, z), (u0, 0, z)]), w, .1); h.lin(pr([(u0, -.2, z), (u1, -.2, z)]), w, .1)
    h.karn((u0, -.2), (u1, -.2), E - .1, 1.5); h.karn((11.5, -.1), (u0, -.1), E - .6, 1.6)
    def okno(u, z, a=1.25, b=1.95, d=0.):
        P = pr([(u - a / 2 - .22, d, z - .2), (u + a / 2 + .22, d, z - .2), (u + a / 2 + .22, d, z + b + .25), (u - a / 2 - .22, d, z + b + .25)]); h.pap(P); h.kont(krkut(np.vstack([P, P[:1]]), 4), .75, wob=.05); h.vik((u, d), (1, 0), z, a, b); h.lin(pr([(u - a / 2 - .35, d, z - .25), (u + a / 2 + .35, d, z - .25)]), 1.4, .05)
    for u in np.linspace(14.6, 32.4, 6):
        for z in (1.4, 5.1):
            if not (abs(u - 25.3) < 2.2 and z < 2): okno(u, z)
    P = pr([(23.9, 0, 0), (26.7, 0, 0), (26.7, 0, 3.7), (25.3, 0, 4.3), (23.9, 0, 3.7)]); h.pap(P); h.kont(krkut(np.vstack([P, P[:1]]), 4), 1.2, wob=.05); h.vik((25.3, 0), (1, 0), .3, 1.7, 3, True); q = pr([(23.6, 0, .3), (27, 0, .3), (27, -1.2, 0), (23.6, -1.2, 0)]); h.pap(q); h.kont(krkut(np.vstack([q, q[:1]]), 4), 1.2, wob=.05)
    for u in np.linspace(37.6, 51.4, 4):
        for z in (1.4, 5.1): okno(u, z, d=-.2)
    for u in (42, 47): okno(u, 9.6, 1.1, 1.6, d=-.2)
    # тінь на землі
    for u in np.arange(12, 54, .8): q = h.r.uniform(.8, 2.2); h.lin(pr([(u, -.4, 0), (u + 1.4, -.4 - q, 0)]), 1.1, .1, (1, .2))


def mur(h, L, z=0, v=2.6):
    """Мур: дві грані стрічкою й дашок."""
    for a, b in zip(L, L[1:]):
        h.gran([(*a, z), (*b, z), (*b, z + v), (*a, z + v)], .26 if abs(a[1] - b[1]) < abs(a[0] - b[0]) else .12, .6, kw=1.6)
        P = pr([(*a, z + v), (*b, z + v), (*b, z + v + .55), (*a, z + v + .55)]); h.pap(P); h.kont(krkut(np.vstack([P, P[:1]]), 6), 1.3, wob=.1); m = int(np.hypot(b[0] - a[0], b[1] - a[1]) / 1.3)
        for i in range(m): t = i / m; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); h.lin(pr([(*p, z + v), (*p, z + v + .5)]), .8, .05, dov=2)


MEZ = [(-42, 21), (16, -172), (249, -186), (204, 2)]      # огорожа саду за планом 1855 року
BER = [(-330, 40), (-277, -2), (-153, -80), (14, -178), (186, -327), (260, -400)]      # західний берег Горині
BER2 = [(-330, -78), (-277, -115), (-164, -181), (-33, -242), (146, -392)]


def liniia(a, b, z, n=30):
    t = np.linspace(0, 1, n)[:, None]; P = np.array(a, float) * (1 - t) + np.array(b, float) * t; return np.c_[P, np.full(n, float(z))]


def mezha(d, bik):
    """Де ряд на глибині d упирається в огорожу: зліва (0) чи справа (1)."""
    a, b = (MEZ[0], MEZ[1]) if not bik else (MEZ[3], MEZ[2]); return a[0] + (b[0] - a[0]) * (a[1] - d) / (a[1] - b[1])


def ohorozha(h, a, b, z, krok=.62, v=2.3, st=0, w=1.1):
    """Паркан. st=0 — щільні дошки з гострими верхами; st>0 — штахети на мурованих стовпах через st метрів."""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); zf = z if callable(z) else (lambda d: z); T = np.linspace(0, 1, 90); f = lambda t, q: (*(a + (b - a) * t), float(zf((a + (b - a) * t)[1])) + q)
    n = int(L / (krok if not st else 1.15)); m = msh(*((a + b) / 2)); krk = max(1, int(1.9 / (krok * m) + .5)) if not st else 1
    if not st: h.pap(np.vstack([pr([f(t, 0) for t in T]), pr([f(t, v) for t in T])[::-1]]))
    for i in range(0, n + 1, krk):
        t = i / n; k = h.r.uniform(-.1, .1); h.lin(pr([f(t, 0), f(t, v + k)]), w * (.95 if not st else 1.05), .08, (1, .7), dov=3)
        if not st and i + krk <= n: h.lin(pr([f(t, v), f((i + krk / 2) / n, v + .45), f((i + krk) / n, v)]), w * .85, .05, (1, 1))
    for zz in ((.6, 1.75) if not st else (.5, 1.5)): h.lin(pr([f(t, zz) for t in T]), w * 1.05, .12)
    if not st: h.lin(pr([f(t, 0) for t in T]), 1.8, .2)
    if st:
        for t in np.arange(0, L + .1, st): stovp(h, *(a + (b - a) * t / L), float(zf(0)))


def stovp(h, u, d, z, v=2.7, r=.42):
    (x, y1), (_, y0) = pr([(u, d, z), (u, d, z + v)]); m = msh(u, d); h.tokar(x, [(y0 - .5 * m, .1), (y0 - .15 * m, r * m * .8), (y0, r * m * 1.45), (y0 + .22 * m, r * m * 1.45), (y0 + .3 * m, r * m), (y1, r * m)], 1.8, .9, .3, 1.2)


def zemlia(h, K, n, ton=.5):
    """Земля: рідкі лежачі штрихи й трава."""
    P = pr(K); g = Polygon(P).buffer(0); a, b = P.min(0), P.max(0); a, b = np.maximum(a, [-20, 0]), np.minimum(b, [W + 20, HH + 20])
    for _ in range(n):
        x, y = h.r.uniform(a, b); L = h.r.uniform(12, 48) * (.6 + y / HH)
        h.shtr(g, [[(x, y), (x + L, y - L * .1)]], lambda X, Y: ton, 1.1, .1, 6)
    for _ in range(n // 2):
        x, y = h.r.uniform(a, b)
        if contains_xy(g, x, y):
            q = 3 + 5 * y / HH
            for e in (-.5, 0, .45): h.lin(np.array([(x + e * 3, y), (x + e * 5, y - q * .6), (x + e * 8, y - q)]), .9, .1, (1, .2), dov=5)


def sad(napys=True):
    h = S3(11); DE = []
    # дерева за монастирем і тополі, як у Орди
    def der(u, d, z, v, vyd, **k): (x, y) = pr([(u, d, z)])[0]; m = msh(u, d); (h.derevo(x, y, v * m, vyd, w=.62 + v * m / 130, **k) if -60 < x < W + 60 and y < HH + 90 else None)
    def topolia(u, d, v):
        x, y = pr([(u, d, 0)])[0]; m = msh(u, d) * v; h.lystia(x, y - m * .54, m * .115, m * .47, 1.2, .95, max(2.6, m * .035)); h.lin([(x, y), (x, y - m * .1)], 2.4, .1)
    hai = [(h.r.uniform(-90, 330), h.r.uniform(104, 150)) for _ in range(74)]
    for u, d in sorted(hai, key=lambda q: -q[1]): der(u, d, 0, h.r.uniform(9, 14), int(h.r.integers(4)), tin=False)
    for u, d, v in ((78, 112, 24), (84, 108, 27), (92, 114, 22), (182, 118, 25), (190, 112, 22), (-58, 96, 23)): topolia(u, d, v)
    # двір за муром: дві муровані офіцини з плану 1855 року
    def ofitsyna(u0, u1, d0, d1, n):
        E, R = 3.6, 7.2; dm = (d0 + d1) / 2
        h.gran([(u0, d1, 0), (u0, d0, 0), (u0, d0, E), (u0, d1, E)], .1, .6); K = pr([(u0, d1, E), (u0, d0, E), (u0, dm, R)]); h.pap(K); h.kont(np.vstack([K, K[:1]]), 1.4, wob=.1)
        h.gran([(u0, d0, 0), (u1, d0, 0), (u1, d0, E), (u0, d0, E)], .28, .6); h.dakh([(u0 - .4, d0 - .4, E), (u1 + .4, d0 - .4, E), (u1 + .4, dm, R), (u0 - .4, dm, R)], .5, .7)
        for u in np.linspace(u0 + 3, u1 - 3, n): h.vik((u, d0), (1, 0), 1.1, 1.2, 1.6)
        a = (u0 + u1) / 2; h.gran([(a - .7, dm - .7, R - .5), (a + .7, dm - .7, R - .5), (a + .7, dm - .7, R + 1.6), (a - .7, dm - .7, R + 1.6)], .4, .5)
    zemlia(h, [(54, 2, 0), (174, 2, 0), (174, 96, 0), (54, 96, 0)], 70, .35)
    ohorozha(h, (54, 92), (176, 92), 0, .7, 1.9, 0, .8); ofitsyna(124, 154, 80, 89, 6); ofitsyna(121, 157, 23, 32, 7)
    # далі від глядача — раніше: спершу монастир, тоді костел
    mur(h, [(35, 86), (3, 85)]); mur(h, [(-3, 84.500), (-68, 82)])
    h.gran([(-2.6, 84.9, 0), (2.6, 84.9, 0), (2.6, 84.9, 4.2), (-2.6, 84.9, 4.2)], .5, .5, False); h.lin(pr([(0, 84.9, 0), (0, 84.9, 4.2)]), 1.6, .05)
    for u in (3.2, -3.2): stovp(h, u, 84.700, 0, 5, .75)
    monastyr(h); kostel(h); mur(h, [(-11.5, 30), (-46, 30)]); mur(h, [(-68, 82), (-42, 21)])
    zemlia(h, [(-40, 18, 0), (-46, 34, 0), (-14, 34, 0), (-12, -1, 0), (-34, -4, 0)], 26, .4)
    # тераси
    Z = [(-1, -58, 0.), (-58, -114, -4.), (-114, -170, -8.)]
    def dereva(L):
        for u, d, z, v in sorted(L, key=lambda q: -(q[1] * math.cos(KUT) - q[0] * math.sin(KUT))): der(u, d, z, v, int(h.r.integers(4)))
    ohorozha(h, (54.5, 1), (92, 1), 0, .8, 1.9, 9.4); ohorozha(h, (100, 1), (203, 1), 0, .8, 1.9, 9.4)
    for u in (93.5, 98.5): stovp(h, u, 1, 0, 4.4, .7)
    ohorozha(h, MEZ[3], (249 - 3, -178), grin)
    R = []
    for i, (d0, d1, z) in enumerate(Z):
        K = [(mezha(d0, 0), d0, z), (mezha(d0, 1), d0, z), (mezha(d1, 1), d1, z), (mezha(d1, 0), d1, z)]; h.pap(pr(K)); zemlia(h, K, 110, .42)
        T = []; n = [5, 5, 4][i]; KR = 12.6
        for r in range(n):
            d = d0 - 7.5 - r * (44 / (n - 1) if i < 2 else 14.5); u = mezha(d, 0) + 7 + 5 * (r % 2)
            while u < mezha(d, 1) - 5:
                if abs(u - 96) > 6 and not (i == 2 and r > 0 and (abs(u - 46) < 26 or abs(u - 100) < 26)) and not (i == 0 and r == 0 and u < 58): T.append((u + h.r.uniform(-.8, .8), d + h.r.uniform(-.8, .8), z, h.r.uniform(6.2, 7.6)))
                u += KR
        if i == 2:
            for c in (46, 100):
                t = np.linspace(0, 2 * np.pi, 90); K = pr(np.c_[c + 20 * np.cos(t), -149 + 10.5 * np.sin(t), np.full(90, z)]); h.pap(K); h.voda(K, 5, 1.25, lambda x, y: .7, (20, 90)); m = K[:, 1].min()
                h.shtr(K, h.par(K, 86, 3.3), lambda x, y: np.where(Polygon(K).buffer(-9).is_empty, 0, .85) * (1 - contains_xy(Polygon(K + [2, 7]), x, y)), 1.2); h.kont(K, 2.2)
                for q in np.linspace(.2, 3.0, 24): u, d = c + 20.6 * math.cos(q), -149 + 11 * math.sin(q); x, y = pr([(u, d, z)])[0]; [h.lin(np.array([(x + e * 4, y), (x + e * 7, y - 8), (x + e * 13, y - 14)]), 1.1, .1, (1, .2), dov=5) for e in (-.5, 0, .5)]
        zv = [76, 84, 40][i]; T = [T[k] for k in sorted(h.r.choice(len(T), min(zv, len(T)), replace=False))]; dereva(T); R.append(len(T))
        if i < 2:      # укіс зі сходами
            a, b = mezha(d1, 0), mezha(d1, 1); z2 = Z[i + 1][2]; h.gran([(a, d1 - 2.2, z2), (b, d1 - 2.2, z2), (b, d1, z), (a, d1, z)], None, kw=1.8)
            g = krkut(pr([(a, d1 - 2.2, z2), (b, d1 - 2.2, z2), (b, d1, z), (a, d1, z), (a, d1 - 2.2, z2)]), 10)
            for u in np.arange(a, b, .95): q = h.r.uniform(.55, 1); p = pr([(u, d1, z), (u + .2, d1 - 2.2 * q, z + (z2 - z) * q)]); h.lin(p, 1.5 * (msh(u, d1) / 6), .2, (1, .3))
            S = [(90.5, d1 - 2.6, z2), (101.5, d1 - 2.6, z2), (101.5, d1, z), (90.5, d1, z)]; h.pap(pr(S))
            for q in np.linspace(0, 1, 9): P = [np.array(S[0]) * (1 - q) + np.array(S[3]) * q, np.array(S[1]) * (1 - q) + np.array(S[2]) * q]; h.lin(pr(P), 1.5, .1)
            for k in ((0, 3), (1, 2)): h.lin(pr([S[k[0]], S[k[1]]]), 2.4, .1)
    # південна й нижня огорожі, луг, берег
    zemlia(h, [(-46, 18, 0), (14, -174, -9), (-150, -82, -9), (-200, -40, -9)], 90, .42)
    ohorozha(h, (-42, 21), (16, -172), grin); ohorozha(h, (16, -172), (249, -186), -8)
    zemlia(h, [(16, -174, -9), (249, -188, -9), (240, -350, -9), (186, -322, -9)], 90, .42)
    B = pr([(*p, -9) for p in kryva(BER, 10)]); B2 = pr([(*p, -9) for p in kryva(BER2, 10)]); K = np.vstack([B, B2[::-1]]); h.pap(K)
    h.voda(K, 7.5, 1.6, lambda x, y: .72, (50, 190), 1.3); h.shtr(np.vstack([B, B[::-1] + [0, 12]]), h.par(B, 80, 4), lambda x, y: .9, 1.5); h.lin(B, 2.8, .8); h.lin(B2, 2.6, .8)
    for t in h.r.uniform(.05, .95, 34):
        i = int(t * (len(B2) - 1)); x, y = B2[i]
        for e in range(6): a = h.r.uniform(-.3, .3); h.lin(kryva([(x + e * 4, y + 5), (x + e * 4 + a * 12, y - 20), (x + e * 4 + a * 38, y - 40 + h.r.uniform(0, 14))], 5), 1.7, .1, (1, .1))
    choven(h, 330, 768, .95)
    if sum(R) != 200: raise SystemExit('сад: дерев %s' % R)
    return h


def choven(h, cx, cy, m):
    f = lambda L: [(cx + a * m, cy + b * m) for a, b in L]
    K = np.vstack([kryva(f([(-74, -14), (-52, 8), (0, 14), (56, 8), (80, -18)]), 8), kryva(f([(80, -18), (40, -7), (0, -4), (-40, -5), (-74, -14)]), 8)])
    h.pap(K); h.shtr(K, h.par(K, 4, 3), lambda x, y: .55 + .3 * (y - cy) / 14, 1.3); h.kont(K, 2.3)
    K = np.array(f([(14, -46), (31, -46), (36, -8), (10, -8)])); h.pap(K); h.shtr(K, h.par(K, 84, 2.6), lambda x, y: .3 + (x - cx - 10 * m) / 30, 1.2); h.kont(krkut(np.vstack([K, K[:1]]), 4), 1.8)
    q = el(*f([(22, -53)])[0], 5.4 * m, 6.6 * m); h.pap(q); h.shtr(q, h.par(q, 80, 1.7), lambda x, y: .8, 1.3, .1, 3); h.kont(q, 1.5); h.zal(el(*f([(22, -57.5)])[0], 10.5 * m, 2.6 * m)); h.zal(f([(16, -58), (17, -66), (27, -66), (28, -58)]))
    h.lin(f([(30, -42), (47, -33)]), 3.4, .1); h.lin(f([(59, -88), (41, -5)]), 2.4, .1)        # жердина за бортом, не крізь постать


if __name__ == '__main__':
    h = sad(); b = h.svg(); print(len(b)); znimok('/tmp/v251/t.html', b, '0 0 %d %d' % (W, HH), 1200)
