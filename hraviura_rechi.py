"""Таблиці речей, про які пишуть документи: мисливське й рибальське знаряддя в Стрільську, оркестр, одяг, зброя 1831 року.
python3 hraviura_rechi.py [назва]        — пробні знімки /tmp/v251/r-назва.png
python3 hraviura_rechi.py druk [назва]   — vlasnyky-scans/hr-назва.webp"""
import sys
from hraver import *
from hraviura_kukhnia import zk, pl, rect, kolo, tin, L, klyuch

W = 1240


def povernuty(cx, cy, kut, s=1.0):
    """Перетворення з власних координат речі в координати аркуша."""
    a = math.radians(kut); c, q = math.cos(a), math.sin(a)
    return lambda P: [(cx + s * (x * c - y * q), cy + s * (x * q + y * c)) for x, y in P]


def cvyakh(h, x, y):
    h.lin([(x, y - 9), (x, y)], 1.6, .02, (1, 1)); kolo(h, x, y, 3.4, .7, 1.2)


def rushnytsia(h, T, L_=480, vyd='', zlam=False):
    """Крем’яна рушниця, приклад ліворуч у (0,0), дуло в (L_,0)."""
    def lin(P, w=1.6, wob=.02, t=(1, 1), c='gi'): h.lin(T(P), w, wob, t, c)
    def tilo(P, ton=.3, kut=0, gap=2.2, kw=1.6): pl(h, T(P), ton, kut, gap, 1.1, kw)
    f = L_ * (.62 if vyd == 'kor' else .78)
    # ствол і шомпол
    tilo([(78, -9), (L_, -7), (L_, -1), (78, -1)], .12, 0, 2, 1.4)
    lin([(f - 40, 8), (L_ - 22, 2)], 1.3); lin([(L_ - 14, -7), (L_ - 14, -11)], 2.4)
    # ложа
    if vyd == 'yan':
        P = [(0, -6), (8, -12), (44, -12), (70, -10), (110, -9), (f, -3), (f, 4), (120, 7), (96, 10), (78, 13), (52, 20), (20, 34), (2, 40), (-4, 16)]
    else:
        P = kryva([(0, -5), (18, -8), (48, -10), (66, -11), (84, -9), (130, -5), (f, -3)], 6).tolist() + kryva([(f, 4), (130, 8), (96, 10), (76, 7), (60, 10), (36, 19), (2, 30), (-2, 12), (0, -5)], 6).tolist()
    tilo(P, .55 if vyd == 'yan' else .42, 4, 2.0, 1.9)
    if vyd == 'yan':
        for x in (6, 16): lin([(x, -9), (x - 4, 37 - x * .4)], 1.2)
        for x, y in ((28, 10), (42, 4), (30, 22)): h.kont(np.array(T([(x - 6, y), (x, y - 5), (x + 6, y), (x, y + 5), (x - 6, y)]), float), 1.1, wob=.02)
    else:
        lin([(0, -4), (-1, 29)], 3.4)
    # кільця
    for x in ([140, 190, 240, 290, f - 6] if vyd == 'yan' else [f * .62, f - 8]):
        tilo(rect(x, -10, x + 6, 5 - (x / L_) * 2), .7, 90, 1.6, 1)
    # замок із курком
    tilo([(68, -6), (116, -5), (112, 4), (74, 5)], .15, 30, 2.4, 1.2)
    lin([(80, -4), (76, -16), (84, -20), (90, -15)], 3.2); lin([(100, -7), (103, -15), (97, -17)], 2.4); kolo_ = T([(80, -2)])[0]; kolo(h, kolo_[0], kolo_[1], 2.6, .5, 1)
    lin(kryva([(72, 9), (76, 21), (92, 22), (100, 9)], 8).tolist(), 2.2); lin([(86, 9), (84, 16)], 2)
    if zlam:
        lin([(52, -12), (58, -3), (50, 4), (58, 14)], 4.2, c='gp'); lin([(49, -10), (55, -2), (47, 5), (54, 13)], 1.3); lin([(56, -11), (62, -3), (54, 4), (62, 12)], 1.3)


def spys(h, T, L_=330, hak=True):
    """Ощеп: держак, листоподібне вістря, поперечка (0 — низ, L_ — вістря)."""
    pl(h, T(rect(0, -3, L_ - 44, 3)), .45, 0, 1.6, .9, 1.3)
    pl(h, T([(L_ - 46, -4.5), (L_ - 34, -3.5), (L_ - 34, 3.5), (L_ - 46, 4.5)]), .7, 0, 1.6, .9, 1.2)
    P = kryva([(L_ - 34, -3), (L_ - 22, -8), (L_, 0), (L_ - 22, 8), (L_ - 34, 3)], 7).tolist()
    pl(h, T(P), .18, 20, 2, .9, 1.5); h.lin(T([(L_ - 34, 0), (L_ - 6, 0)]), 1.2, .02, (1, .3))
    if hak: h.lin(T([(L_ - 38, -12), (L_ - 36, 12)]), 3.4, .02, (1, 1))


def sitka(h, P, gap=9, w=1.0):
    K = zk(P); h.pap(P)
    for kut in (48, 132): h.shtr(K, h.par(P, kut, gap), lambda x, y: .9, w, .1, 4)
    h.kont(K, 1.8, wob=.4)


def voda(h, x0, x1, y0, y1):
    y = y0
    while y < y1:
        x = x0 + h.r.uniform(0, 40)
        while x < x1 - 30:
            a = h.r.uniform(22, 70); X = np.linspace(x, min(x + a, x1), 16); h.lin(np.c_[X, y + 1.6 * np.sin((X - x) / 7)], 1.1, .1, (.1, .1)); x += a + h.r.uniform(20, 70)
        y += 12


def choven(h, cx, y, d, v):
    """Човен-довбанка на воді."""
    P = kryva([(cx - d / 2, y - v), (cx - d * .2, y - v * .8), (cx + d * .2, y - v * .8), (cx + d / 2, y - v)], 8).tolist() + kryva([(cx + d / 2, y - v), (cx + d * .34, y + v * .35), (cx, y + v * .5), (cx - d * .34, y + v * .35), (cx - d / 2, y - v)], 8).tolist()
    pl(h, P, .5, 2, 2.2, 1.1, 2)
    h.lin(kryva([(cx - d * .46, y - v * .82), (cx, y - v * .3), (cx + d * .46, y - v * .82)], 16), 1.8, .02, (.4, .4))
    for q in (-.2, .2): h.lin([(cx + q * d, y - v * .74), (cx + q * d, y - v * .28)], 3, .02, (1, .6))


def versha(h, x, y, d, r):
    """Куля: плетена пастка конусом, горло зліва."""
    P = [(x, y - r), (x + d * .35, y - r * .96), (x + d, y - 3), (x + d, y + 3), (x + d * .35, y + r * .96), (x, y + r)]
    pl(h, P, 0, kw=2)
    for k in np.linspace(-.82, .82, 7): h.lin(kryva([(x, y + k * r), (x + d * .4, y + k * r * .9), (x + d, y + k * 3)], 10), 1.1, .03)
    for q in (.08, .22, .38, .55, .72, .86):
        hh = r * (1 if q < .35 else 1 - (q - .35) / .68); h.lin(el(x + d * q, y, hh * .22, hh, 270, 450, 20), 1.3, .03)
    E = el(x, y, r * .24, r, n=30); h.pap(E); h.kont(np.vstack([E, E[:1]]), 2, wob=.03); E = el(x + 2, y, r * .11, r * .45, n=20); h.zal(E)


def krylach(h, x, y, d, r):
    """Крилач: обручі з сіттю й два крила."""
    for s in (-1, 1): sitka(h, [(x, y), (x - d * .34, y + s * r * .2 - r * .62), (x - d * .34, y + s * r * .2 + r * .62)] if s < 0 else [(x, y), (x - d * .3, y + r * .2), (x - d * .3, y + r * 1.0)], 7, .8)
    P = [(x, y - r), (x + d * .5, y - r * .7), (x + d, y), (x + d * .5, y + r * .7), (x, y + r)]; sitka(h, P, 7, .8)
    for q, rr in ((0, 1), (.28, .84), (.55, .64)):
        E = el(x + d * q, y, r * rr * .24, r * rr, n=30); h.lin(np.vstack([E, E[:1]]), 2.6, .03, (1, 1))


def polyuvannya():
    L.clear(); h = H(1805, wob=.2)
    # ── зброя на стіні
    ZB = [('tek', 520, 66), ('yan', 540, 128), ('sah', 500, 186), ('dov', 610, 240), ('kar', 420, 294), ('shv', 470, 348), ('kor', 320, 402)]
    for i, (v, d, y) in enumerate(ZB):
        for x in (210, 40 + d - 120): cvyakh(h, x, y + 8)
        rushnytsia(h, povernuty(44, y, 0), d, 'yan' if v == 'yan' else ('kor' if v == 'kor' else ''), v == 'shv')
        klyuch(44 + d + 20, y - 4, i + 1)
    # ── сім ощепів
    pl(h, rect(690, 300, 912, 310), .4, 0, 2)
    for i in range(7): spys(h, povernuty(708 + i * 31, 420, -90), 372 - (i % 2) * 14)
    klyuch(801, 26, 8)
    # ── сіті
    pl(h, rect(930, 40, 1224, 49), .4, 0, 2)
    for i in range(5):
        x = 944 + i * 56; sitka(h, kryva([(x + 16, 52), (x + 28, 52), (x + 40, 100), (x + 46, 170), (x + 30, 182), (x + 6, 178), (x - 2, 160), (x + 6, 100), (x + 16, 52)], 6).tolist(), 8.5)
        h.lin(kryva([(x + 13, 64), (x + 22, 68), (x + 31, 63)], 6), 3, .02); h.lin([(x + 22, 40), (x + 22, 54)], 2, .02, (1, 1))
    klyuch(1082, 200, 9)
    for i in range(3):
        x = 946 + i * 62; sitka(h, kryva([(x + 18, 222), (x + 30, 222), (x + 46, 268), (x + 40, 300), (x + 8, 300), (x + 2, 268), (x + 18, 222)], 6).tolist(), 7, .8); h.lin([(x + 24, 210), (x + 24, 224)], 2, .02, (1, 1))
    klyuch(1138, 262, 10)
    pl(h, rect(984, 326, 1176, 334), .4, 0, 2)
    sitka(h, [(988, 334), (1172, 334), (1158, 400), (1120, 384), (1080, 404), (1040, 384), (1002, 400)], 11, .9)
    klyuch(1196, 366, 11)
    # ── неводи
    for k, (x0, x1, y) in enumerate(((36, 420, 474), (452, 790, 474))):
        for x in (x0, (x0 + x1) / 2, x1): cvyakh(h, x, y - 4)
        m = (x0 + x1) / 2
        top = kryva([(x0, y), (x0 + (m - x0) / 2, y + 16), (m, y), (m + (x1 - m) / 2, y + 16), (x1, y)], 10)
        bot = kryva([(x0 + 6, y + 40), (x0 + (m - x0) / 2, y + 78), (m, y + 46), (m + (x1 - m) / 2, y + 78), (x1 - 6, y + 40)], 10)
        sitka(h, np.vstack([top, bot[::-1]]).tolist(), 8.5, .8)
        h.lin(top, 2.6, .05, (1, 1)); h.lin(bot, 2.6, .05, (1, 1))
        for i in range(3, len(top) - 2, 4): kolo(h, top[i][0], top[i][1], 5.6, .25, 1.4, 3.6)
        for i in range(3, len(bot) - 2, 3): kolo(h, bot[i][0], bot[i][1] + 3, 2.6, .95, 1)
        klyuch(m, y + 100, 12 + k)
    # ── три кулі
    for y in (462, 516, 570): versha(h, 826, y, 150, 22)
    klyuch(1000, 516, 14)
    # ── чотири крилачі
    for y in (466, 540): krylach(h, 1052, y, 58, 29); krylach(h, 1146, y, 58, 29)
    klyuch(1222, 504, 15)
    # ── чотири човни
    voda(h, 16, 790, 604, 650)
    choven(h, 150, 614, 232, 27); choven(h, 390, 614, 214, 25); choven(h, 576, 614, 134, 19); choven(h, 718, 614, 124, 18)
    klyuch(812, 608, 16)
    return h, 660


# ───────────────────────── оркестр
def truba(h, x, y):
    """Натуральна труба: дві петлі й розтруб."""
    def trubka(P, w=8): h.lin(P, w, .02, (1, 1)); h.lin(P, w - 3.6, .02, (1, 1), 'gp'); h.lin(P, .8, .02, (.2, .2))
    trubka(np.array([(x, y), (x + 270, y)], float)); trubka(el(x + 270, y + 13, 15, 13, -90, 90, 24))
    trubka(np.array([(x + 270, y + 26), (x + 74, y + 26)], float)); trubka(el(x + 74, y + 13, 15, 13, 90, 270, 24))
    trubka(np.array([(x + 74, y), (x + 292, y)], float))
    P = kryva([(x + 290, y - 4.5), (x + 318, y - 6), (x + 334, y - 11), (x + 346, y - 23)], 10).tolist() + kryva([(x + 346, y + 23), (x + 334, y + 11), (x + 318, y + 6), (x + 290, y + 4.5)], 10).tolist()
    pl(h, P, .25, 0, 2, 1.1, 2); E = el(x + 346, y, 5.5, 23, n=30); h.pap(E); h.kont(np.vstack([E, E[:1]]), 1.8, wob=.02); h.shtr(np.vstack([E, E[:1]]), h.par(E, 60, 1.8), lambda a, b: .8, 1, .1, 3)
    pl(h, [(x - 14, y - 7), (x - 8, y - 4), (x, y - 3), (x, y + 3), (x - 8, y + 4), (x - 14, y + 7)], .5, 90, 1.6, 1, 1.4)
    for q in (120, 210): pl(h, rect(x + q, y - 6, x + q + 7, y + 6), .6, 90, 1.5, .9, 1); pl(h, rect(x + q - 30, y + 20, x + q - 23, y + 32), .6, 90, 1.5, .9, 1)


def valtorna(h, cx, cy, r):
    for k, rr in enumerate((r, r - 13)):
        E = el(cx + k * 2, cy, rr, rr, n=90); P = np.vstack([E, E[:1]]); h.lin(P, 8.5, .03, (1, 1)); h.lin(P, 4.8, .03, (1, 1), 'gp'); h.lin(P, .8, .03, (.2, .2))
    P = kryva([(cx - r + 4, cy - 14), (cx - r - 2, cy - r * .8), (cx - r + 6, cy - r - 14), (cx - r + 26, cy - r - 20)], 12); h.lin(P, 6, .02, (1, 1)); h.lin(P, 2.6, .02, (1, 1), 'gp')
    pl(h, [(cx - r + 24, cy - r - 24), (cx - r + 38, cy - r - 27), (cx - r + 40, cy - r - 15), (cx - r + 24, cy - r - 17)], .5, 90, 1.6, 1, 1.4)
    P = kryva([(cx + 4, cy + r - 17), (cx + r * .6, cy + r - 4), (cx + r + 4, cy + r + 4), (cx + r + 24, cy + r - 16)], 10).tolist() + kryva([(cx + r + 44, cy + r + 36), (cx + r + 8, cy + r + 24), (cx + r * .55, cy + r + 8), (cx + 4, cy + r - 7)], 10).tolist()
    pl(h, P, .28, 40, 2.2, 1.1, 2)
    a, b = np.array([cx + r + 24, cy + r - 16]), np.array([cx + r + 44, cy + r + 36]); m = (a + b) / 2; d = b - a; ang = math.degrees(math.atan2(d[1], d[0]))
    E = np.array(povernuty(m[0], m[1], ang)(el(0, 0, np.hypot(*d) / 2, 9, n=30).tolist())); h.pap(E); h.kont(np.vstack([E, E[:1]]), 2, wob=.02); h.shtr(np.vstack([E, E[:1]]), h.par(E, 30, 2), lambda p, q: .75, 1.1, .1, 3)
    h.lin([(cx - 6, cy - r + 6), (cx - 2, cy - r + 14)], 3, .02, (1, 1))


def fahot(h, x, y0, y1):
    """Фагот: два коліна поруч, унизу «чобіт», згори розтруб і S-подібна трубка з тростиною."""
    h.tokar(x + 18, [(y0, 10), (y0 + 8, 8.6), (y0 + 14, 10.5), (y0 + 30, 8.5), (y1 - 30, 9)], 2.6, 1.1, kw=1.7, tem=.22, kil=(y0 + 40,))
    h.tokar(x, [(y0 + 78, 7), (y0 + 90, 8), (y1 - 30, 9)], 2.6, 1.1, kw=1.7, tem=.3)
    pl(h, [(x - 11, y1 - 30), (x + 29, y1 - 30), (x + 28, y1 - 4), (x + 22, y1 + 3), (x - 4, y1 + 3), (x - 10, y1 - 4)], .5, 90, 2.2, 1.1, 2)
    for y in (y1 - 30, y1 - 22, y0 + 80, y0 + 30): h.lin([(x - 10, y), (x + 28, y)] if y > y0 + 100 else [(x + 8, y), (x + 28, y)], 3.4, .02, (1, 1))
    P = kryva([(x, y0 + 80), (x - 4, y0 + 56), (x - 22, y0 + 52), (x - 28, y0 + 74), (x - 38, y0 + 80)], 12); h.lin(P, 3.4, .02, (1, 1))
    h.zal([(x - 38, y0 + 77), (x - 50, y0 + 81), (x - 49, y0 + 87), (x - 37, y0 + 83)])
    for k in range(3): kolo(h, x, y0 + 122 + k * 17, 2.2, .9, 1); kolo(h, x + 18, y0 + 182 + k * 17, 2.2, .9, 1)


def hoboi(h, x, y0, y1):
    d = y1 - y0
    h.lin([(x, y0 - 13), (x, y0)], 1.4, .02, (1, 1)); h.zal([(x - 3, y0 - 20), (x + 3, y0 - 20), (x + 1.2, y0 - 11), (x - 1.2, y0 - 11)])
    h.tokar(x, [(y0, 4), (y0 + 5, 7.5), (y0 + 10, 4.4), (y0 + d * .3, 5), (y0 + d * .34, 8), (y0 + d * .38, 5), (y0 + d * .68, 6.4), (y0 + d * .72, 9), (y0 + d * .76, 6), (y0 + d * .9, 8), (y1 - 6, 13.5), (y1, 12)], 2.4, 1, kw=1.6, tem=.2)
    for q in (.44, .5, .56, .62): kolo(h, x, y0 + d * q, 1.9, .9, .9)


def fleita(h, x0, x1, y):
    pl(h, rect(x0, y - 7, x1, y + 7), .2, 0, 2.2, 1.1, 1.8)
    for x in (x0, x0 + 14, x0 + (x1 - x0) * .36, x0 + (x1 - x0) * .66, x1 - 40, x1 - 6): pl(h, rect(x, y - 9, x + 6, y + 9), .7, 90, 1.6, 1, 1.1)
    kolo(h, x0 + 52, y - 1, 4, .95, 1.1)
    for q in (.44, .5, .56, .7, .76, .82): kolo(h, x0 + (x1 - x0) * q, y - 1, 2.6, .9, 1)


def klavikord(h, x, y, d=300):
    """Клавікорд: плаский ящик на ніжках, клавіші спереду."""
    tin(h, x + 16, x + d - 24, y + 102, 9, .6)
    for q in (x + 14, x + d - 26): h.tokar(q + 6, [(y + 42, 6.5), (y + 56, 5), (y + 62, 7), (y + 102, 3.6)], 2.2, 1, kw=1.6, tem=.2)
    K = [(x + 16, y - 34), (x + d - 4, y - 34), (x + d + 8, y - 4), (x, y - 4)]; pl(h, K, .08, 0, 3.6, 1, 2)          # відчинене нутро
    for i in range(22):
        a = x + 40 + i * (d - 70) / 22; h.lin([(a + 8, y - 30), (a, y - 8)], .7, .02, (1, 1))
    pl(h, rect(x, y - 4, x + d, y + 42), .42, 0, 2.4, 1.1, 2.2)
    a, b = x + 34, x + d - 50; pl(h, rect(a, y + 4, b, y + 28), 0, kw=1.6)
    n = 26; s = (b - a) / n
    for i in range(1, n): h.lin([(a + i * s, y + 4), (a + i * s, y + 28)], 1, .01, (1, 1))
    for i in range(1, n):
        if i % 7 in (1, 2, 4, 5, 6): h.zal(rect(a + i * s - s * .3, y + 4, a + i * s + s * .3, y + 19))


def orkestr():
    L.clear(); h = H(1806, wob=.18)
    for i in range(4): truba(h, 52, 58 + i * 66)
    klyuch(430, 156, 1)
    for i, (cx, cy) in enumerate(((524, 90), (704, 90), (612, 252))): valtorna(h, cx, cy, 52)
    klyuch(748, 236, 2)
    fahot(h, 838, 20, 312); fahot(h, 914, 20, 312); klyuch(892, 338, 3)
    for i in range(4): hoboi(h, 990 + i * 44, 52, 300)
    klyuch(1056, 338, 4)
    fleita(h, 52, 372, 356); fleita(h, 52, 372, 398); klyuch(410, 376, 5)
    klavikord(h, 500, 396, 300); klavikord(h, 850, 396, 300); klyuch(1196, 410, 6)
    return h, 512


# ───────────────────────── одяг
def khvyli(h, P, ton, x0, x1, y0, y1, gap=3.2):
    """Складки тканини: вертикальні штрихи зі світлом і тінню."""
    K = zk(P); h.pap(P); Lns = []
    for x in np.arange(x0, x1, gap):
        t = (x - (x0 + x1) / 2) / ((x1 - x0) / 2); Lns.append(kryva([((x0 + x1) / 2 + t * (x1 - x0) * .3, y0), ((x0 + x1) / 2 + t * (x1 - x0) * .42, (y0 + y1) / 2), (x, y1)], 14))
    h.shtr(K, Lns, lambda x, y: np.clip(ton + .3 * np.sin((x - x0) / 12.5 + (y - y0) / 90), 0, 1), 1.5, .1, 4); h.kont(K, 2.2, wob=.15)


def vishak(h, cx, y):
    cvyakh(h, cx, y - 22); h.lin([(cx, y - 20), (cx - 46, y + 2)], 1.8, .02, (1, 1)); h.lin([(cx, y - 20), (cx + 46, y + 2)], 1.8, .02, (1, 1))


def toha(h, cx, y):
    vishak(h, cx, y)
    for s in (-1, 1): khvyli(h, kryva([(cx + s * 34, y), (cx + s * 66, y + 26), (cx + s * 82, y + 120), (cx + s * 90, y + 232), (cx + s * 62, y + 240), (cx + s * 50, y + 130), (cx + s * 40, y + 44), (cx + s * 34, y)], 6).tolist(), .72, cx + s * 30 if s > 0 else cx - 92, cx + 92 if s > 0 else cx - 30, y, y + 240)
    khvyli(h, [(cx - 14, y - 4), (cx - 46, y + 8), (cx - 50, y + 96), (cx - 68, y + 300), (cx + 68, y + 300), (cx + 50, y + 96), (cx + 46, y + 8), (cx + 14, y - 4), (cx, y + 10)], .68, cx - 70, cx + 70, y, y + 300)
    h.lin([(cx, y + 12), (cx, y + 298)], 1.4, .1)


def biretta(h, cx, y):
    """Чотирикутна шапочка з трьома ребрами й помпоном."""
    pl(h, [(cx - 30, y - 22), (cx, y - 27), (cx + 30, y - 22), (cx + 34, y + 6), (cx - 34, y + 6)], .74, 90, 2.4, 1.3, 2)
    h.lin([(cx - 30, y - 22), (cx, y - 17), (cx + 30, y - 22)], 1.6, .02); h.lin([(cx, y - 17), (cx, y + 4)], 1.2, .02)
    for x1, hh in ((-27, 17), (27, 17), (0, 24)):
        P = kryva([(cx, y - 23), (cx + x1 * .25, y - 24 - hh), (cx + x1 * .8, y - 24 - hh * .8), (cx + x1, y - 23)], 10).tolist() + kryva([(cx + x1 * .72, y - 23), (cx + x1 * .55, y - 24 - hh * .45), (cx + x1 * .22, y - 24 - hh * .55), (cx + 1, y - 21)], 10).tolist()
        if x1: pl(h, P, .5, 60, 2, 1.1, 1.8)
    pl(h, [(cx - 3.5, y - 22), (cx - 2.5, y - 48), (cx + 2.5, y - 48), (cx + 3.5, y - 22)], .6, 90, 1.6, 1, 1.6)
    kolo(h, cx, y - 49, 5.5, .8, 1.4)


def riasa(h, cx, y):
    vishak(h, cx, y)
    for s in (-1, 1): khvyli(h, [(cx + s * 32, y), (cx + s * 56, y + 20), (cx + s * 74, y + 158), (cx + s * 56, y + 164), (cx + s * 38, y + 54)], .62, min(cx + s * 30, cx + s * 76), max(cx + s * 30, cx + s * 76), y, y + 164)
    khvyli(h, [(cx - 12, y - 6), (cx - 38, y + 6), (cx - 34, y + 104), (cx - 58, y + 300), (cx + 58, y + 300), (cx + 34, y + 104), (cx + 38, y + 6), (cx + 12, y - 6)], .56, cx - 60, cx + 60, y, y + 300)
    h.lin([(cx - 12, y - 4), (cx - 12, y - 14), (cx + 12, y - 14), (cx + 12, y - 4)], 3, .02, (1, 1))
    for k in range(14): kolo(h, cx, y + 10 + k * 20.5 if k < 5 else y + 134 + (k - 5) * 19, 2.3, .15, 1)
    pl(h, rect(cx - 37, y + 100, cx + 37, y + 116), .2, 0, 2.6, 1.1, 2)
    for dx in (8, 24): pl(h, [(cx + dx - 8, y + 116), (cx + dx + 5, y + 116), (cx + dx + 9, y + 206), (cx + dx - 5, y + 208)], .25, 90, 2.4, 1, 1.6); [h.lin([(cx + dx - 4 + q * 4, y + 207), (cx + dx - 4 + q * 4.4, y + 218)], 1.2, .02) for q in range(4)]


def shuba(h, cx, y):
    vishak(h, cx, y)
    def khutro(P, a, b):
        P = np.asarray(P, float); h.pap(P); g = Polygon(P).buffer(0); x0, y0 = P.min(0); x1, y1 = P.max(0); yy = y0 + 4
        while yy < y1:
            x = x0 + h.r.uniform(0, 7)
            while x < x1:
                if contains_xy(g, x, yy):
                    t = a + b * max(0, (x - cx) / 70); q = h.r.uniform(-.35, .35) + (x - cx) / 260
                    if h.r.random() < t: h.lin([(x, yy - 4), (x + q * 9, yy + 6)], 1.5, .3, (.9, .1), dov=8)
                x += 6.2
            yy += 7.4
        K = np.vstack([P, P[:1]]); K = krkut(K, 6); K = K + np.c_[h.r.normal(0, 1.7, len(K)), h.r.normal(0, 1.7, len(K))]; h.lin(K, 2, .2, (1, 1))
    for s in (-1, 1): khutro([(cx + s * 34, y), (cx + s * 66, y + 22), (cx + s * 84, y + 186), (cx + s * 56, y + 192), (cx + s * 40, y + 60)], .7, .4)
    khutro([(cx - 12, y - 4), (cx - 46, y + 8), (cx - 50, y + 100), (cx - 72, y + 270), (cx + 72, y + 270), (cx + 50, y + 100), (cx + 46, y + 8), (cx + 12, y - 4), (cx, y + 8)], .62, .4)
    for s in (-1, 1): khutro([(cx + s * 2, y + 12), (cx + s * 20, y - 6), (cx + s * 34, y + 6), (cx + s * 16, y + 80), (cx + s * 3, y + 150)], .95, 0)
    for k in range(3): kolo(h, cx + 8, y + 168 + k * 26, 3.4, .5, 1.2)


def kapeliukh(h, cx, y):
    E = el(cx, y, 62, 13, n=50); h.pap(E); h.shtr(np.vstack([E, E[:1]]), h.par(E, 0, 2.2), lambda a, b: .55, 1.2, .1, 4); h.kont(np.vstack([E, E[:1]]), 2, wob=.1)
    P = kryva([(cx - 32, y - 2), (cx - 28, y - 30), (cx - 14, y - 40), (cx + 14, y - 40), (cx + 28, y - 30), (cx + 32, y - 2)], 8).tolist() + el(cx, y - 2, 32, 7, 0, 180, 20).tolist(); pl(h, P, .5, 80, 2.4, 1.2, 2)
    h.lin(el(cx, y - 8, 31, 7, 10, 170, 24), 5.5, .02, (1, 1))


def trostyna(h, x, y0, y1):
    h.tokar(x, [(y0, 3), (y0 + 6, 7.5), (y0 + 16, 5), (y0 + 22, 3.2), (y1 - 14, 2.4)], 2.2, 1, kw=1.5, tem=.25, kil=(y0 + 26,))
    pl(h, [(x - 3, y1 - 14), (x + 3, y1 - 14), (x + 1.6, y1), (x - 1.6, y1)], .9, kw=1)


def chobit(h, x, y):
    P = [(x, y - 128), (x + 42, y - 128), (x + 40, y - 62), (x + 36, y - 34), (x + 44, y - 22), (x + 70, y - 16), (x + 78, y - 4), (x + 74, y), (x + 30, y), (x + 26, y - 6), (x + 16, y), (x, y), (x + 4, y - 40), (x + 1, y - 78)]
    pl(h, P, .62, 82, 2.6, 1.3, 2.2); pl(h, rect(x - 2, y - 134, x + 44, y - 124), .3, 0, 2, 1, 1.6); h.lin(kryva([(x + 6, y - 40), (x + 18, y - 34), (x + 34, y - 38)], 8), 1.4, .05)


def cherevyk(h, x, y):
    P = kryva([(x, y - 30), (x + 16, y - 34), (x + 30, y - 22), (x + 54, y - 17), (x + 68, y - 7), (x + 66, y - 3)], 7).tolist() + [(x + 24, y - 3), (x + 20, y), (x + 2, y), (x, y - 14)]
    pl(h, P, .6, 70, 2.4, 1.2, 2); pl(h, rect(x + 30, y - 25, x + 42, y - 15), .1, kw=1.8); h.lin([(x + 33, y - 22), (x + 39, y - 18)], 1.4, .02)


def shtany(h, cx, y):
    P = [(cx - 42, y), (cx + 42, y), (cx + 48, y + 56), (cx + 38, y + 132), (cx + 10, y + 132), (cx, y + 50), (cx - 10, y + 132), (cx - 38, y + 132), (cx - 48, y + 56)]
    pl(h, P, .32, 75, 2.8, 1.2, 2.2); pl(h, rect(cx - 43, y - 2, cx + 43, y + 12), .5, 0, 2, 1, 1.6); h.lin([(cx, y + 12), (cx, y + 50)], 1.6, .05)
    for s in (-1, 1):
        pl(h, rect(cx + s * 10 if s > 0 else cx - 40, y + 120, cx + 40 if s > 0 else cx - 10, y + 132), .65, 0, 1.8, 1, 1.4)
        for k in range(3): kolo(h, cx + s * 36, y + 90 + k * 10, 2.2, .2, 1)


def rukavytsi(h, x, y):
    for dx, s in ((0, 1), (44, -1)):
        cx = x + dx
        P = kryva([(cx - 13, y + 62), (cx - 11, y + 36), (cx - 15, y + 14), (cx - 8, y + 2), (cx + 4, y), (cx + 12, y + 10), (cx + 12, y + 36), (cx + 14, y + 62)], 8).tolist(); pl(h, P, .3, 70, 2.4, 1.1, 2)
        T = kryva([(cx + s * 11, y + 24), (cx + s * 22, y + 28), (cx + s * 20, y + 42), (cx + s * 11, y + 44)], 8).tolist(); pl(h, T, .35, 70, 2.4, 1.1, 1.8)
        pl(h, [(cx - 15, y + 60), (cx + 16, y + 60), (cx + 19, y + 80), (cx - 18, y + 80)], .55, 0, 2.2, 1, 1.8)


def hamanets(h, cx, y):
    h.lin([(cx - 12, y - 16), (cx - 3, y)], 1.6, .2); h.lin([(cx + 14, y - 14), (cx + 3, y)], 1.6, .2)
    P = kryva([(cx - 8, y + 2), (cx - 10, y + 10), (cx - 26, y + 34), (cx - 20, y + 52), (cx, y + 56), (cx + 20, y + 52), (cx + 26, y + 34), (cx + 10, y + 10), (cx + 8, y + 2)], 8).tolist(); pl(h, P, .42, 45, 2.4, 1.2, 2)
    h.lin([(cx - 12, y + 10), (cx + 12, y + 10)], 3.6, .02, (1, 1))


def teka(h, x, y):
    pl(h, rect(x, y, x + 92, y + 66), .48, 30, 2.6, 1.2, 2.2); pl(h, [(x, y), (x + 92, y), (x + 80, y + 28), (x + 46, y + 40), (x + 12, y + 28)], .25, 0, 2.4, 1, 1.8); kolo(h, x + 46, y + 35, 4.4, .6, 1.4)


def britva(h, x, y):
    """Складана бритва й пороховниця з рогу."""
    pl(h, [(x, y + 8), (x + 8, y - 1), (x + 72, y + 2), (x + 74, y + 12), (x + 6, y + 14)], .6, 0, 1.8, 1, 1.8)                 # колодочка
    pl(h, [(x + 66, y + 4), (x + 26, y - 30), (x + 33, y - 41), (x + 44, y - 36), (x + 76, y - 2)], .08, 40, 2.4, 1, 1.8)       # лезо
    kolo(h, x + 68, y + 6, 2.6, .1, 1)
    P = kryva([(x + 108, y - 2), (x + 126, y - 20), (x + 156, y - 18), (x + 172, y + 4), (x + 168, y + 16)], 10).tolist() + kryva([(x + 154, y + 18), (x + 150, y + 4), (x + 134, y - 2), (x + 112, y + 8)], 10).tolist()
    pl(h, P, .4, 30, 2.2, 1.1, 2); pl(h, [(x + 98, y), (x + 108, y - 4), (x + 113, y + 9), (x + 104, y + 12)], .7, 90, 1.5, 1, 1.4)
    pl(h, [(x + 153, y + 15), (x + 170, y + 13), (x + 169, y + 20), (x + 155, y + 22)], .7, 0, 1.6, 1, 1.4)
    h.lin(kryva([(x + 112, y - 6), (x + 138, y - 42), (x + 172, y - 2)], 18), 1.4, .05)


def odiah():
    L.clear(); h = H(1807, wob=.22)
    pl(h, rect(20, 18, 1220, 30), .4, 0, 2.2)
    toha(h, 130, 68); klyuch(214, 340, 1)
    pl(h, rect(232, 92, 322, 100), .35, 0, 2); biretta(h, 277, 86); klyuch(277, 122, 2)
    riasa(h, 420, 68); klyuch(498, 330, 3)
    shuba(h, 610, 68); klyuch(704, 330, 4)
    pl(h, rect(722, 92, 862, 100), .35, 0, 2); kapeliukh(h, 792, 88); klyuch(792, 124, 5)
    trostyna(h, 890, 60, 372); klyuch(890, 396, 6)
    cvyakh(h, 980, 40); h.lin([(980, 44), (952, 64)], 1.6, .02); h.lin([(980, 44), (1008, 64)], 1.6, .02); shtany(h, 980, 66); klyuch(980, 224, 7)
    cvyakh(h, 1100, 40); h.lin([(1100, 44), (1094, 68)], 1.6, .02); h.lin([(1100, 44), (1136, 68)], 1.6, .02); rukavytsi(h, 1092, 66); klyuch(1170, 110, 8)
    cvyakh(h, 1180, 150); hamanets(h, 1180, 168); klyuch(1180, 248, 9)
    teka(h, 1040, 172); klyuch(1086, 264, 10)
    pl(h, rect(700, 280, 868, 288), .35, 0, 2); britva(h, 696, 262); klyuch(786, 310, 11)
    pl(h, rect(910, 400, 1232, 410), .35, 0, 2)
    chobit(h, 918, 400); chobit(h, 1004, 400); klyuch(1000, 432, 12)
    cherevyk(h, 1092, 400); cherevyk(h, 1164, 400); klyuch(1162, 432, 13)
    return h, 450


# ───────────────────────── 1831 рік
def zbroia():
    L.clear(); h = H(1831, wob=.22)
    # земля
    Y = 400
    h.lin([(0, Y), (W, Y)], 2, .4, (1, 1))
    for _ in range(420):
        x, y = h.r.uniform(8, W - 40), h.r.uniform(Y + 6, 466); h.lin([(x, y), (x + h.r.uniform(6, 30), y)], .9, .2, (.1, .1), dov=8)
    # 13 рушниць у козлах
    pl(h, rect(24, 208, 524, 220), .4, 0, 2.2); pl(h, rect(24, 372, 524, 386), .4, 0, 2.2)
    for x in (24, 514): pl(h, rect(x, 196, x + 10, Y), .55, 90, 2)
    for i in range(13): rushnytsia(h, povernuty(56 + i * 37, 396, -90), 330 - (i % 3) * 9)
    pl(h, rect(20, 376, 528, 388), .45, 0, 2.2)
    klyuch(274, 438, 1)
    # 32 піки
    pl(h, rect(556, 200, 992, 210), .4, 0, 2)
    for i in range(32): spys(h, povernuty(566 + i * 13.4, Y - 2 - (i % 2) * 5, -90 + h.r.uniform(-.5, .5)), 336 + (i % 4) * 9, hak=False)
    pl(h, rect(552, 340, 996, 350), .4, 0, 2)
    klyuch(774, 438, 2)
    # закопана чавунна гармата
    T = povernuty(1014, 402, -19)
    P = [(0, -34), (30, -36), (150, -26), (168, -30), (182, -30), (182, 30), (168, 30), (150, 26), (30, 36), (0, 34)]
    pl(h, T(P), .66, 0, 2.6, 1.4, 2.4)
    for x, r in ((34, 38), (52, 36), (112, 31), (150, 28)): pl(h, T(rect(x, -r, x + 9, r)), .45, 90, 2, 1.1, 1.8)
    E = np.array(T(el(182, 0, 9, 30, n=36).tolist())); h.pap(E); h.kont(np.vstack([E, E[:1]]), 2, wob=.03); E = np.array(T(el(183, 0, 4.6, 14, n=30).tolist())); h.zal(E)
    c = T([(92, -6)])[0]; kolo(h, c[0], c[1] - 2, 9, .4, 1.6)
    Z = kryva([(968, 448), (990, 416), (1012, 396), (1036, 388), (1054, 398), (1076, 392), (1098, 408), (1128, 446)], 9).tolist()
    pl(h, Z, 0, kw=2)
    for _ in range(210):
        x, y = h.r.uniform(974, 1122), h.r.uniform(392, 446)
        if contains_xy(Polygon(Z), x, y):
            d = h.r.uniform(3, 9); k = (x - 1050) / 90; h.lin([(x - d / 2, y - k * d / 2), (x, y - 1.2), (x + d / 2, y + k * d / 2)], .7 + 1.6 * max(0, (y - 405) / 45), .2, (.2, .2), dov=4)
    for x, y, r in ((986, 444, 6), (1112, 440, 7), (1126, 450, 4), (972, 452, 4), (1018, 402, 5), (1088, 398, 4)):
        P = [(x - r, y + 1), (x - r * .4, y - r * .8), (x + r * .7, y - r * .6), (x + r, y + 2), (x, y + r * .6)]; pl(h, P, .5, 60, 1.6, .9, 1.4)
    h.trava(rect(1094, 396, 1220, 440), 34, 9)
    klyuch(1150, 438, 3)
    return h, 470


ARKUSHI = {'polyuvannya': polyuvannya, 'orkestr': orkestr, 'odiah': odiah, 'zbroia': zbroia}


def arkush(n):
    h, H_ = ARKUSHI[n]()
    keys = ''.join('<circle cx="%s" cy="%s" r="11" fill="var(--kp,#fff)" stroke="var(--ki,#000)" stroke-width="1.6"/><text x="%s" y="%s" text-anchor="middle" font-size="13.5" font-weight="700" font-family="serif" style="fill:var(--ki,#000)">%d</text>' % (x, y, x, y + 4.6, k) for x, y, k in L)
    return h.svg(keys), H_


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in ARKUSHI] or list(ARKUSHI)
    for n in names:
        b, H_ = arkush(n)
        if 'druk' in sys.argv: druk('vlasnyky-scans/hr-%s.webp' % n, b, '0 0 %d %d' % (W, H_), 2400)
        else:
            from playwright.sync_api import sync_playwright
            znimok('/tmp/v251/r.html', b, '0 0 %d %d' % (W, H_), 1860, css=':root{--kp:#efe5cf;--ki:#1d1712}')
            with sync_playwright() as p:
                br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1860, 'height': int(1860 * H_ / W)}); pg.goto('file:///tmp/v251/r.html'); pg.screenshot(path='/tmp/v251/r.png'); br.close()
            from PIL import Image
            Image.open('/tmp/v251/r.png').convert('RGB').save('/tmp/v251/r-%s.jpg' % n, quality=85); print(n, H_)
