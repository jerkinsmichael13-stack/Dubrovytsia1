"""Кімната бібліотеки: чотири більші шафи й одна менша за склом, дубові двері, вікно в сад і вікно в костел (опис 1805 року)."""
from hraver import *

W, HH, PID = 1240, 560, 452
SHAFY = [(196, 150, 330), (356, 150, 330), (516, 150, 330), (676, 150, 330), (980, 104, 236)]     # x, ширина, висота


def zakr(P): P = list(P); return krkut(np.array(P + P[:1], float), 6)


def shafa(h, x, w, v, nn=5):
    y0, y1 = PID - v, PID
    h.doshka([(x, y0), (x + w, y0), (x + w, y1), (x, y1)], 4.4, 90, 1.0, .02, 2.4)                                   # корпус
    tr = [(x + w, y0 + 2), (x + w + 9, y0 + 9), (x + w + 9, y1 + 3), (x + w, y1)]; h.pap(tr); C = zakr(tr); h.shtr(C, h.par(tr, 90, 1.9), lambda a, b: .85, 1.1, .1, 4); h.kont(C, 1.6, wob=.1)
    for k, (dx, a, b) in enumerate(((5, 5, 0), (9, 11, 5), (13, 15, 11))): P = [(x - dx, y0 - a), (x + w + dx, y0 - a), (x + w + dx - 3, y0 - b), (x - dx + 3, y0 - b)]; h.pap(P); C = zakr(P); h.shtr(C, h.par(P, 0, 1.8), lambda q, z: .5 + .2 * k, .9, .1, 5); h.kont(C, 1.5, wob=.1)
    d = kryva([(x - 6, y0 - 15), (x + w * .2, y0 - 17), (x + w * .36, y0 - 29), (x + w * .5, y0 - 35), (x + w * .64, y0 - 29), (x + w * .8, y0 - 17), (x + w + 6, y0 - 15)], 7); K = np.vstack([d, d[:1]]); h.pap(K); h.shtr(K, h.par(K, 0, 2.6), lambda q, z: .25 + .5 * (q - x) / w, 1, .1, 4); h.kont(K, 1.9, wob=.1); h.lystia(x + w / 2, y0 - 24, 8, 5.5, 1.4, .8, 2.3, .3)
    z0, z1 = y0 + 10, y1 - 52; q0, q1 = x + 9, x + w - 9                                                              # нутро за склом
    P = [(q0, z0), (q1, z0), (q1, z1), (q0, z1)]; h.pap(P); C = zakr(P); h.shtr(C, h.par(P, 38, 2.6), lambda a, b: .8, 1.15, .1, 5); st = (z1 - z0) / nn
    for i in range(nn):
        b = z0 + st * (i + 1) - 3; a = q0 + 2.5
        while a < q1 - 5:
            t = h.r.uniform(3.4, 7); vy = st * h.r.uniform(.56, .82)
            if h.r.random() < .06: a += h.r.uniform(5, 12); continue
            if a + t > q1 - 2: break
            L = 0 if h.r.random() > .05 else 3.2; R = np.array([(a + L, b - vy), (a + t + L, b - vy), (a + t, b), (a, b)]); h.pap(R); C = krkut(np.vstack([R, R[:1]]), 4); te = h.r.choice([.1, .35, .6, .9], p=[.38, .27, .22, .13]); h.shtr(C, h.par(R, 90, 1.25), lambda X, Y: te, .85, .1, 4); h.kont(C, .95, wob=.05)
            for u in (.22, .74): h.lin([(a + L * (1 - u), b - vy * (1 - u)), (a + t + L * (1 - u), b - vy * (1 - u))], .7, .03, (1, 1))
            a += t + h.r.uniform(.1, .7)
        P = [(q0, b), (q1, b), (q1, b + 3), (q0, b + 3)]; h.pap(P); h.kont(zakr(P), 1.1, wob=.05)
    m = x + w / 2                                                                                                    # стулки з рамами
    for a, b in ((q0 - 2, m), (m, q1 + 2)):
        for p, r in (((a, z0 - 2), (a + 4.5, z1 + 2)), ((b - 4.5, z0 - 2), (b, z1 + 2))): P = [p, (r[0], p[1]), r, (p[0], r[1])]; h.pap(P); h.kont(zakr(P), 1, wob=.05)
        for z in (z0 - 2, z1 - 2.5): P = [(a, z), (b, z), (b, z + 4.5), (a, z + 4.5)]; h.pap(P); h.kont(zakr(P), 1, wob=.05)
        for k in range(1, 3): z = z0 + (z1 - z0) * k / 3; h.lin([(a + 4, z), (b - 4, z)], 3.4, .05, (1, 1), 'gp'); [h.lin([(a + 4, z + s), (b - 4, z + s)], .75, .05, (1, 1)) for s in (-1.7, 1.7)]
        c = (a + b) / 2; h.lin([(c, z0 + 2), (c, z1 - 2)], 3.2, .05, (1, 1), 'gp'); [h.lin([(c + s, z0 + 2), (c + s, z1 - 2)], .75, .05, (1, 1)) for s in (-1.6, 1.6)]
        for k in range(3): g = a + 9 + k * 4; h.lin([(g + 12, z0 + 12 + k * 7), (g, z0 + 46 + k * 7)], 2.0, .1, (.1, .1), 'gp', 20)
    h.zal(el(m + 3, (z0 + z1) / 2, 1.5, 1.5, n=10)); h.zal([(m + 2.4, (z0 + z1) / 2), (m + 3.6, (z0 + z1) / 2), (m + 4.2, (z0 + z1) / 2 + 6), (m + 1.8, (z0 + z1) / 2 + 6)])
    for a, b in ((q0, m - 3), (m + 3, q1)):                                                                          # шухляди
        P = [(a, z1 + 9), (b, z1 + 9), (b, y1 - 14), (a, y1 - 14)]; h.pap(P); C = zakr(P); h.shtr(C, h.par(P, 0, 2.7), lambda X, Y: .38, .9, .1, 6); h.kont(C, 1.3, wob=.08); c = (a + b) / 2; q = el(c, (z1 + y1 - 5) / 2, 2.9, 2.9, n=20); h.zal(q + [1, 1.3]); h.pap(q); h.kont(q, 1.1, wob=.03); h.lin(el(c, (z1 + y1 - 5) / 2, 1.5, 1.5, 0, 100, 8), .8, .02)
    P = [(x - 5, y1 - 9), (x + w + 5, y1 - 9), (x + w + 7, y1), (x - 7, y1)]; h.pap(P); C = zakr(P); h.shtr(C, h.par(P, 0, 2), lambda X, Y: .6, 1, .1, 6); h.kont(C, 1.8, wob=.1)
    K = [(x + 6, y1 + 1), (x + w + 12, y1 + 1), (x + w + 34, y1 + 15), (x + 30, y1 + 15)]; h.shtr(zakr(K), h.par(K, 0, 2.3), lambda X, Y: .85 - (Y - y1) / 28, 1.3)


def vikno(h, x, y, w, v, vyd):
    """Вікно з глибоким укосом; vyd: sad або kostel."""
    d = 13; A = [(x - d, y - d), (x + w + d, y - d), (x + w + d, y + v + 6), (x - d, y + v + 6)]; h.pap(A); h.kont(zakr(A), 2, wob=.15)
    for P, k, t in (([(x - d, y - d), (x, y), (x, y + v), (x - d, y + v + 6)], 90, .7), ([(x - d, y - d), (x + w + d, y - d), (x + w, y), (x, y)], 0, .55)): h.shtr(zakr(P), h.par(P, k, 2.3), lambda X, Y: t, 1, .1, 5)
    P = [(x, y), (x + w, y), (x + w, y + v), (x, y + v)]; h.pap(P); h.o.append(('gi', [])); n0 = len(h.o) - 1
    if vyd == 'sad':
        for i in range(7): yy = y + 12 + i * 9; h.lin([(x + 4 + (i * 17) % 22, yy), (x + w - 6 - (i * 13) % 26, yy)], .8, .3, (.1, .1), dov=20)
        for i in range(9): h.lystia(x + 6 + i * (w - 12) / 8, y + v * .56 + 4 * math.sin(i * 2), 11, 13, 1.1, .8, 3.2, .4)
        z = y + v * .64; h.pap([(x, z), (x + w, z), (x + w, y + v), (x, y + v)]); [h.lin([(x + 3 + (i * 23) % 40, z + 5 + i * 5), (x + 26 + (i * 31) % 50, z + 5 + i * 5)], .8, .2, (.1, .1)) for i in range(9)]
        for i in range(4): h.derevo(x + 13 + i * (w - 26) / 3, y + v * .84 + (i % 2) * 9, 46, i % 3, w=.85)
    else:                                                                                                          # нава: аркада, лампа, лавки
        h.shtr(zakr(P), h.par(P, 0, 3.4), lambda X, Y: .62 - (Y - y) / v * .5, .95)
        for k, (cx, r, yb) in enumerate(((x + w * .5, w * .47, .42),)):
            K = np.vstack([el(cx, y + v * yb, r, r * 1.02, 180, 360, 40), [(cx + r, y + v * .9), (cx - r, y + v * .9)]]); h.pap(K); C = np.vstack([K, K[:1]]); h.shtr(C, h.par(K, 90, 3.2), lambda X, Y: .16 + .3 * (X - cx) / r, .8); h.lin(el(cx, y + v * yb, r, r * 1.02, 180, 360, 40), 2, .08, (1, 1)); h.lin(el(cx, y + v * yb, r - 4, r * 1.02 - 4, 180, 360, 40), 1, .08, (1, 1))
        for q in (.02, .98): h.tokar(x + w * q, [(y + v * .37, 11), (y + v * .39, 11), (y + v * .4, 8), (y + v * .82, 8), (y + v * .83, 10), (y + v * .88, 10)], 2.4, 1, kw=1.6)
        cx = x + w * .29; Q = np.vstack([el(cx, y + v * .5, 9, 9, 180, 360, 20), [(cx + 9, y + v * .66), (cx - 9, y + v * .66)]]); h.pap(Q); C = np.vstack([Q, Q[:1]]); h.shtr(C, h.par(Q, 45, 2.4), lambda X, Y: .55, .9, .1, 3); h.kont(C, 1.3, wob=.05)              # ніша з хрестом
        h.lin([(cx, y + v * .47), (cx, y + v * .63)], 3.6, .05, (1, 1), 'gp'); h.lin([(cx - 5, y + v * .52), (cx + 5, y + v * .52)], 3.6, .05, (1, 1), 'gp'); h.lin([(cx, y + v * .47), (cx, y + v * .63)], 1.5, .05, (1, 1)); h.lin([(cx - 5, y + v * .52), (cx + 5, y + v * .52)], 1.5, .05, (1, 1))
        cx = x + w * .74; h.lin([(cx, y), (cx, y + v * .5)], 1, .1, (1, 1)); h.tokar(cx, [(y + v * .5, 1.5), (y + v * .515, 6), (y + v * .53, 5), (y + v * .56, 3.4), (y + v * .575, 1)], 1.6, .9, kw=1.2); h.zal([(cx - 1.4, y + v * .5), (cx, y + v * .478), (cx + 1.4, y + v * .5)])
        z = y + v * .76; h.pap([(x, z), (x + w, z), (x + w, y + v), (x, y + v)]); h.lin([(x, z), (x + w, z)], 1.2, .1, (1, 1))
        for i in range(3):
            yy = z + 7 + i * 15; q = .34 + i * .05
            for s2 in (-1, 1):
                c = x + w / 2; X0, X1 = sorted((c + s2 * (6 + i * 1.5), c + s2 * w * q)); Q = [(X0, yy), (X1, yy), (X1, yy + 9), (X0, yy + 9)]; h.pap(Q); C = zakr(Q); h.shtr(C, h.par(Q, 90, 2.4), lambda X, Y: .5, .9, .1, 3); h.kont(C, 1.3, wob=.05); h.lin([(X0 - 1, yy), (X1 + 1, yy)], 2, .05, (1, 1))
    h.obrizaty(n0, P)                                                                              # за раму нічого не вилазить
    for a, b in (((x + w / 2, y), (x + w / 2, y + v)), ((x, y + v * .33), (x + w, y + v * .33)), ((x, y + v * .67), (x + w, y + v * .67))):
        h.lin([a, b], 5, .05, (1, 1), 'gp'); n = np.array([1, 0]) if a[0] == b[0] else np.array([0, 1]); [h.lin([np.array(a) + n * s2 * 2.5, np.array(b) + n * s2 * 2.5], 1, .06, (1, 1)) for s2 in (-1, 1)]
    h.kont(zakr(P), 2.2, wob=.1); S = [(x - d - 5, y + v + 6), (x + w + d + 5, y + v + 6), (x + w + d + 8, y + v + 14), (x - d - 8, y + v + 14)]; h.pap(S); h.shtr(zakr(S), h.par(S, 0, 2), lambda X, Y: .5, .9, .1, 5); h.kont(zakr(S), 1.7, wob=.1)


def dveri(h, x, w, v):
    y = PID - v; P = [(x - 10, y - 10), (x + w + 10, y - 10), (x + w + 10, PID), (x - 10, PID)]; h.pap(P); h.kont(zakr(P), 2, wob=.1); h.lin([(x - 5, PID), (x - 5, y - 5), (x + w + 5, y - 5), (x + w + 5, PID)], 1, .08, (1, 1)); h.shtr(zakr([(x + w, y), (x + w + 5, y - 5), (x + w + 5, PID), (x + w, PID)]), h.par([(x + w, y), (x + w + 5, PID)], 90, 1.6), lambda X, Y: .7, .9)
    h.doshka([(x, y), (x + w, y), (x + w, PID), (x, PID)], 2.8, 90, 1.1, .62, 2.2)
    for a, b in ((.12, .3), (.36, .62), (.68, .92)):
        for s in (0, 1): X0 = x + w * (.1 + .44 * s); Q = [(X0, y + v * a), (X0 + w * .36, y + v * a), (X0 + w * .36, y + v * b), (X0, y + v * b)]; h.pap(Q); h.shtr(zakr(Q), h.par(Q, 90, 2.6), lambda X, Y: .5, 1, .1, 5); h.kont(zakr(Q), 1.5, wob=.08); I = [(X0 + 4, y + v * a + 4), (X0 + w * .36 - 4, y + v * a + 4), (X0 + w * .36 - 4, y + v * b - 4), (X0 + 4, y + v * b - 4)]; h.kont(zakr(I), .9, wob=.05)
    for z in (.18, .8): h.lin([(x - 4, y + v * z), (x + w * .42, y + v * z)], 4.2, .1, (1, .3)); h.zal(el(x + w * .4, y + v * z, 3.4, 3.4, n=12))
    Q = [(x + w * .82, y + v * .5), (x + w * .95, y + v * .5), (x + w * .95, y + v * .6), (x + w * .82, y + v * .6)]; h.pap(Q); h.kont(zakr(Q), 1.6, wob=.05); h.zal(el(x + w * .885, y + v * .55, 1.8, 2.6, n=12)); q = el(x + w * .885, y + v * .52, 3, 3, n=18); h.pap(q); h.kont(q, 1.2, wob=.03)


def stil(h, x, y):
    """Стіл, розгорнута книжка, чорнильниця з пером, глобус."""
    K = [(x + 10, y + 62), (x + 224, y + 62), (x + 256, y + 73), (x + 40, y + 73)]; h.shtr(zakr(K), h.par(K, 0, 2.3), lambda X, Y: .75, 1.2)
    for a in (x + 12, x + 218): h.tokar(a, [(y + 12, 6), (y + 18, 6), (y + 22, 3.6), (y + 40, 6.5), (y + 52, 4), (y + 58, 6), (y + 66, 6)], 2.4, 1.1, kw=1.6)
    h.doshka([(x + 6, y + 8), (x + 224, y + 8), (x + 224, y + 20), (x + 6, y + 20)], 2.6, 0, 1, .6, 1.6); h.doshka([(x + 14, y - 15), (x + 216, y - 15), (x + 236, y + 4), (x - 6, y + 4)], 3.6, 0, 1, .28, 1.8); h.doshka([(x - 6, y + 4), (x + 236, y + 4), (x + 236, y + 9), (x - 6, y + 9)], 2.2, 0, 1, .7, 1.5)
    for s in (-1, 1):
        c = x + 96; Q = np.vstack([kryva([(c, y - 12), (c + s * 14, y - 18), (c + s * 32, y - 14)], 6), [(c + s * 38, y + 1)], kryva([(c + s * 38, y + 1), (c + s * 18, y - 3), (c, y + 2)], 6)]); h.pap(Q); h.kont(np.vstack([Q, Q[:1]]), 1.4, wob=.06)
        for k in range(5): h.lin([(c + s * (5 + k * .4), y - 11 + k * 2.4), (c + s * (29 + k), y - 13 + k * 2.6)], .65, .15, (1, 1))
    h.tokar(x + 154, [(y - 18, 4), (y - 16, 5), (y - 13, 4), (y - 10, 8), (y - 2, 9)], 1.8, 1, kw=1.4); h.lin(kryva([(x + 155, y - 18), (x + 162, y - 38), (x + 176, y - 54)], 6), 1.2, .1); Q = kryva([(x + 160, y - 34), (x + 162, y - 46), (x + 177, y - 58), (x + 174, y - 42)], 6, True); h.pap(Q); h.kont(np.vstack([Q, Q[:1]]), 1, wob=.05); h.shtr(Q, h.par(Q, 20, 2), lambda X, Y: .5, .8, .1, 3)
    c, r = x + 38, 24; yy = y - 46; h.tokar(c, [(yy + 24, 2.5), (yy + 32, 4), (yy + 37, 3), (yy + 41, 12), (yy + 45, 14)], 2, 1, kw=1.5); h.kulia(c, yy, r, 2.5, 1, -.06, 1.8)
    for q in (-.5, 0, .5): h.lin(el(c, yy + q * r, r * math.sqrt(1 - q * q), 5, 8, 172, 26), .8, .1)
    for q in (.35, .8): h.lin(el(c, yy, r * q, r, -90, 90, 26), .8, .1); h.lin(el(c, yy, r * q, r, 90, 270, 26), .8, .1)
    for Q in ([(-12, -9), (-4, -13), (3, -8), (-2, -2), (-9, -1)], [(4, 3), (13, 0), (12, 9), (6, 13)]): K = kryva([(c + a, yy + b) for a, b in Q], 5, True); h.shtr(K, h.par(K, 0, 1.6), lambda X, Y: .8, .9, .1, 2); h.kont(np.vstack([K, K[:1]]), .8, wob=.1)
    h.lin(el(c, yy, r + 4, r + 4, -70, 110, 40), 2.4, .05, (1, 1)); q = el(c + 9, yy - r - 3, 2.6, 2.6, n=18); h.pap(q); h.kont(q, 1.1, wob=.03)


def stilets(h, x, y):
    for a, b, z in ((x + 3, x, y + 52), (x + 38, x + 41, y + 52)): h.lin([(a, y), (b, z)], 4.2, .1, (1, 1)); h.lin([(a, y), (b, z)], 1.6, .05, (1, 1), 'gp')
    for a in (x + 4, x + 37): h.lin([(a, y - 52), (a, y)], 4.4, .1, (1, 1)); h.lin([(a, y - 51), (a, y)], 1.7, .05, (1, 1), 'gp')
    h.lin([(x + 2, y + 30), (x + 39.5, y + 30)], 3.4, .08, (1, 1)); h.lin([(x + 3, y + 30), (x + 38.5, y + 30)], 1.2, .05, (1, 1), 'gp'); Q = [(x + 6, y - 50), (x + 35, y - 50), (x + 35, y - 14), (x + 6, y - 14)]; h.pap(Q); h.shtr(zakr(Q), h.par(Q, 45, 2.5), lambda X, Y: .5, .9, .1, 4); h.shtr(zakr(Q), h.par(Q, -45, 2.5), lambda X, Y: .5, .9, .1, 4); h.kont(zakr(Q), 1.7, wob=.1)
    h.doshka([(x + 2, y - 5), (x + 39, y - 5), (x + 45, y + 4), (x - 4, y + 4)], 2.4, 0, 1, .4, 1.7)


def drabyna(h, x, y0, y1, w=26, nah=20):
    for s in (0, w): h.lin([(x + s + nah, y0), (x + s, y1)], 5, .1, (1, 1)); h.lin([(x + s + nah, y0 + 1), (x + s, y1 - 1)], 2.2, .05, (1, 1), 'gp')
    n = 9
    for i in range(n): t = (i + .7) / n; a = x + nah * (1 - t); y = y0 + (y1 - y0) * t; h.lin([(a + 1, y), (a + w - 1, y)], 3.8, .1, (1, 1)); h.lin([(a + 2, y - .4), (a + w - 2, y - .4)], 1.3, .05, (1, 1), 'gp')


def kimnata():
    h = H(210)
    # стіна, карниз, підлога
    for _ in range(90): x, y = h.r.uniform(0, W), h.r.uniform(30, PID - 14); h.lin([(x, y), (x + h.r.uniform(20, 80), y)], .7, .3, (.1, .1), dov=30)
    for y, w in ((14, 2.2), (19, 1), (27, 1.4), (30, .8)): h.lin([(-4, y), (W + 4, y)], w, .3, (1, 1))
    P = [(-4, 19), (W + 4, 19), (W + 4, 27), (-4, 27)]; h.shtr(zakr(P), h.par(P, 0, 2), lambda X, Y: .5, .9)
    h.pap([(-4, PID - 12), (W + 4, PID - 12), (W + 4, HH + 5), (-4, HH + 5)]); h.lin([(-4, PID - 12), (W + 4, PID - 12)], 1.5, .3, (1, 1)); h.lin([(-4, PID - 9), (W + 4, PID - 9)], .8, .3, (1, 1)); h.lin([(-4, PID), (W + 4, PID)], 2.4, .3, (1, 1))
    ys = [PID]; k = 9.
    while ys[-1] < HH + 20: ys.append(ys[-1] + k); k *= 1.2
    for a, b in zip(ys, ys[1:]):
        h.lin([(-4, b), (W + 4, b)], 1.5, .4, (1, 1)); x = -h.r.uniform(0, 180)
        for _ in range(16): u = h.r.uniform(-20, W); y = h.r.uniform(a + 1.5, b - 1.5); h.lin([(u, y), (u + h.r.uniform(30, 120), y)], .8, .3, (.1, .1), dov=30)
        while x < W: x += h.r.uniform(150, 330); h.lin([(x, a), (x + (x - W / 2) * .02, b)], 1.4, .1, (1, 1))
    vikno(h, 44, 116, 92, 208, 'sad'); dveri(h, 868, 74, 236); vikno(h, 1130, 116, 78, 208, 'kostel')
    for x, w, v in SHAFY: shafa(h, x, w, v, 6 if v > 300 else 4)
    drabyna(h, 640, 176, PID + 16)
    stil(h, 372, PID + 24); stilets(h, 640 + 26, PID + 42)
    return h


if __name__ == '__main__':
    import sys
    b = kimnata().svg(); print(len(b))
    if 'druk' in sys.argv: druk('vlasnyky-scans/hr-biblioteka.webp', b, '0 0 %d %d' % (W, HH), 2400)
    else: znimok('/tmp/v251/t.html', b, '0 0 %d %d' % (W, HH), 1200)
