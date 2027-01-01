#!/usr/bin/env python3
"""Зіставлення оригіналу й перекладу для режиму «Паралельно» на сторінках akt-*.html.

Спершу за кількістю абзаців (якщо вона збігається й довжини схожі), далі за спільними іменами, числами
й однокореневими словами: переклад близький до оригіналу, тож «Гольшанського» і «Holszanskiego»
дають однаковий кістяк приголосних. Межу ставимо лише там, де опорні слова з обох боків сходяться;
непевні абзаци зливаються в один рядок.

rows(d) → {'k': 'p'|'s'|'x', 'r': [[t0, t1, [[блок, від, до], ...]], ...], 'pg': {екран: блок перекладу}}
  t0..t1 — блоки перекладу; блоки оригіналу лічимо підряд по всіх екранах, від/до — позиції в тексті блока.
"""
import re, html as H, collections, bisect

# переклад складено абзац до абзацу (druk.zbir): порядок певний, опорних слів не треба
PARNI = set('''1724-dozvoly-na-kazannia-kalinskoho 1633-pylnist-solomeretskykh 1633-aprobatsiia-firleia 1578-paprotskyi-donky-mstyslavskoho 1601-reiestr-mishchany 1617-reiestr-posesiia-teodory 1610-pozovy-do-bramy-zamku 1611-chotyry-pozovy-u-zamok 1583-strilsk-vyvezly-vse-selo 1578-bobrova-pushcha-znosychi 1651-vbytyi-pleban-berezhnytsi 1650-orenda-berezhnytsi 1671-berezhnytski-mishchany 1807-vizytatsiia-dekana 1609-popil-dlia-ulrikha 1596-vbyvstvo-yana-prokuleia 1596-vydacha-ovdiiovycha 1596-pozovy-yuriia-kyrdeia 1587-virmenyn-ivanys 1585-kupets-u-stepani 1571-hist-u-kyselyni 1597-chernets-orendar 1580-koretskyi-obitsiaie-viddaty 1592-vtikachi-u-kozynskoho 1593-ostrozkyi-i-vtikachi 1597-orenda-dubrovytskoi-mytnytsi 1598-vbyvstvo-yaska-mokloka 1602-kvyt-matviia-ilkovycha 1603-mist-u-stepani 1571-sud-za-kyselyn 1619-ihumena-pohrabuvaly 1579-raina-i-papery-na-dubrovytsiu 1618-naizd-na-kurash 1619-kurash-chortoryiskomu 1860-rodovid-pliateriv 1523-sokhy-chesheikam 1578-uhoda-pro-strilsku-zemliu 1744-zamoiska-viddaie-spadshchynu 1724-terebezhiv-70-tysiach 1725-hetman-i-rektor 1777-borh-piaskovskoho 1780-prushynski-i-piiary 1780-uchen-horodenskyi 1800-rozklad-konviktu 1799-poslannia-vizytatora 1800-otsinky-rektora 1800-dopyty-chentsiv 1800-sprava-dominika-kmity 1800-lysty-vizytatora 1800-prybutky-i-shkoly 1789-podatok-iz-maietkiv-piiariv 1800-mezhi-strilska 1758-rektor-piiariv-u-berdychevi 1763-kniaz-poslushnyk-prodaie-maietky 1573-mytnyk-nakhim-u-stepani 1573-napad-na-hrebli-v-uhlakh 1560-napad-na-ivana 1577-pinchany-pid-bramoiu 1576-naizd-z-vysotska 1576-vozy-z-dubrovytsi-do-kovlia 1575-dubrovytskyi-prykomorok 1574-sestry-u-lutskykh-knyhakh 1726-lysty-rektora-kalinskoho 1720-nakhymovskyi-u-vyshnivtsi 1706-adlerfeld-pinsk-volyn 1712-vyshnevetskyi-u-benderakh 1706-okhorona-dlia-dolskoi 1702-relatsiia-pro-hummerhielma 1704-bytva-pid-yakobshtadtom 1702-posol-pro-vyshnevetskoho 1710-shembek-pro-nasylstva 1710-lyst-iz-hdanska 1708-synytskyi-z-polonu 1709-universal-pro-mazepu 1705-kozaky-na-mezhi-volyni 1706-stanislav-pro-sela-vyshnevetskoho 1707-mazepa-i-korol-stanislav 1706-shafirov-pro-poshtu 1710-zaporuka-za-vyshnevetskoho 1735-vyshnevetskyi-do-prymasa 1701-korol-i-vyshnevetskyi-pro-shvediv 1728-vyshnevetskyi-prosyt-bulavu 1563-sestry-u-lutskykh-knyhakh 1704-okhoronnyi-na-radzyn 1819-piiary-i-kashovski 1465-korol-kazymyr-u-stepani 1546-posah-yelyzavety-radzyvillivny 1784-lysty-provintsialiv-piiariv 1822-tvardovskyi-pro-liubeshiv 1739-papa-pro-shkoly-piiariv 1558-podil-mizh-sestramy 1557-mariia-zastavyla-choloviku 1555-chotyry-spravy-kniazia-semena 1561-kyrdei-proty-solomeretskykh 1566-sud-za-tretynu-stepania 1738-nakaz-ohinskomu-pryiniaty-korohvu 1704-vyshnevetskyi-yezuity-v-keidanakh 1784-instruktsiia-vizytatoru 1803-vizyta-liubeshivskykh-shkil 1555-lyst-kniazia-semena 1786-vizytator-i-dubrovytsia 1787-lysty-vizytatora-erdmana 1786-medali-v-liubeshevi 1784-lyst-bonarskoho 1786-medali-u-dubrovytskii-shkoli 1788-syn-kashteliana-shchytta 1788-lysty-khlebovskoho 1791-lyst-pashkevycha 1816-posluzhnyi-dovhirda 1706-lyst-seniavskomu 1703-prokhannia-z-kuiav 1768-nekrolohy-dubrovytskykh-piiariv 1775-nekrolohy-liubeshivskykh-piiariv 1706-okhoronnyi-yezuitam 1764-oda-korolevi 1783-holembiovskyi-u-shkoli-piiariv 1725-orel-volodar 1521-doroha-z-pinska-do-dubrovytsi 1550-borh-illi-markovycha 1784-pozyka-platera-pid-dubrovytsiu 1685-plach-za-fundatorkoiu 1736-triumf-vid-liubeshivskykh-piariv 1736-na-smert-anny-ohinskoi 1743-vesillia-ohinskoi-i-brzhostovskoho 1566-dubrovytsia-u-pinskomu-poviti 1803-vidomist-pro-shkolu 1745-zhal-za-vyshnevetskym 1699-yabluko-krasnomovstva 1559-zviryni-perekhody 1831-dopyt-piiara-tatura 1725-poema-dubrovytskykh-piariv 1764-kurs-narbutta 1701-zhyttia-yana-karolia-dolskoho 1676-polit-dolskoi-strily 1750-kliuch-do-kniazhykh-domiv 1706-shchodennyk-radzyvilla 1726-vidhomin-denysevycha 1701-strila-kateryny-dolskoi 1822-botanik-na-horyni 1805-hospodari-piiarskykh-sil 1804-parafiia-ta-kostel-u-vysotsku 1805-liudy-monastyria 1805-kostel-i-monastyr 1805-yak-piiary-nabuly-strilsk 1805-filvarky-strilsk-i-kniazhpil 1805-bratstva-shkola-tserkvy 1805-sriblo-i-ryzy-kostelu 1805-rechi-monastyria 1805-inventar-strilska 1805-mesy-za-dushi 1805-kataloh-biblioteky 1805-fizychnyi-muzei 1809-dekret-vizytatora 1802-kostel-i-monastyr 1802-liudy-monastyria 1802-maietky-piiariv 1802-kapitaly-i-kahal'''.split())

BL = re.compile(r'<(p|ul|ol|table)\b([^>]*)>(.*?)</\1>', re.S)
plain = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', s or ''))).strip()


def zklei(h):
    """<p>З</p><p>а</p><p>п</p>… → один заголовок (так записано два екрани документа 1707 року)."""
    ps = re.findall(r'<p>(.*?)</p>', h or '', re.S)
    if len(ps) > 4 and all(len(H.unescape(p).strip()) <= 1 for p in ps):
        return '<p class="ak-ptitle">%s</p>' % re.sub(r'\s+', ' ', ''.join(p if p.strip() else ' ' for p in ps)).strip()
    return h


def blocks(h):
    h = zklei(h)
    out = []
    for m in BL.finditer(h or ''):
        c = re.search(r'class="([^"]+)"', m.group(2))
        out.append({'c': c.group(1) if c else '', 'tag': m.group(1), 'h': m.group(3).strip(), 't': plain(m.group(3))})
    return out


MAP = {}
for k, v in {'g': 'гґh', 'k': 'кkq', 'x': 'х', 'c': 'цчcćč', 's': 'сшщsśšſ', 'z': 'зжzżźž', 'v': 'вwv', 'f': 'фf', 'b': 'бb', 'p': 'пp',
             'd': 'дd', 't': 'тtŧ', 'l': 'лlł', 'm': 'мm', 'n': 'нnńñ', 'r': 'рr'}.items():
    for ch in v: MAP[ch] = k
MAP['g'] = 'g'


def skel(w):
    w = w.lower()
    if w.isdigit(): return '#' + w
    w = w.replace('sch', 's').replace('szcz', 's').replace('sz', 's').replace('cz', 'c').replace('ch', 'х').replace('rz', 'r').replace('dz', 'd').replace('tz', 'c').replace('th', 't').replace('ph', 'f').replace('x', 'ks')
    o = ''
    for ch in w:
        c = MAP.get(ch, '')
        if c and (not o or o[-1] != c): o += c
    return o


W = re.compile(r"[A-Za-zÀ-žА-Яа-яЁёІіЇїЄєҐґѢѣѦ-ѿѾ҂Ꙋꙋꙗ']+|\d+")


def toks(t): return [(skel(m.group(0)), m.start(), m.end()) for m in W.finditer(t.replace('’', "'"))]


def chain(A, B):
    """Найважчий ланцюжок спільних слів, що йдуть в однаковому порядку."""
    n, m = len(A) or 1, len(B) or 1
    key = lambda s: s if s.startswith('#') else (s[:4] if len(s) >= 4 else s)
    fa, fb = collections.Counter(key(a) for a in A), collections.Counter(key(b) for b in B)
    pos = collections.defaultdict(list)
    for j, b in enumerate(B): pos[key(b)].append(j)
    band = max(60, .10 * m)
    P = []
    for i, a in enumerate(A):
        k = key(a)
        if len(k) < 2 or fa[k] > 14 or fb[k] > 14: continue
        for j in pos.get(k, ()):
            if abs(j - i * m / n) > band: continue
            w = (1.6 if len(k) >= 4 or k[0] == '#' else 1.0 if len(k) == 3 else .45) / (fa[k] * fb[k]) ** .5
            P.append((i, j, w))
    P.sort(key=lambda p: (p[0], -p[1]))
    tree = [(0, -1)] * (m + 2); best, back = [], []
    def q(j):
        r = (0, -1)
        while j > 0: r = max(r, tree[j]); j -= j & -j
        return r
    def up(j, v):
        while j <= m + 1:
            if v > tree[j]: tree[j] = v
            j += j & -j
    for x, (i, j, w) in enumerate(P):
        s, b = q(j); best.append(s + w); back.append(b); up(j + 1, (s + w, x))
    if not P: return []
    x = max(range(len(P)), key=lambda x: best[x]); out = []
    while x != -1: out.append(P[x][:2]); x = back[x]
    return out[::-1]


# латинські й німецький документи: спільних слів із перекладом замало, тож межі прочитано й поставлено вручну
# (номер блока перекладу, з якого починається рядок; початок відповідного місця в оригіналі)
RUCHNI = {
    '1507-vyrok-yurii-z-oleksandrom': [(2, 'Pater meus Dux Joannes una'), (3, 'et post hoc Patruus meus'), (4, 'At vero Mortua ea'), (5, 'At Dux Alexander et Ducissa'), (6, 'et Dux Georgius dixit'),
                                       (7, 'Pater v[er]o N[oste]r Rex Serenissimus'), (8, 'Nos vero hoc idem'), (9, 'Q[uod] autem attinet'), (10, 'et circa hoc fuer[un]t'), (11, 'et in robur, et Confirmationem')],
    # руський текст цього декрету подано лише для ключових місць
    '1626-dekret-pro-kurash': [(2, 'Року тисеча'), (3, 'На вряде'), (29, '[…] абы тые'), (30, '[…] на то чсъ'), (32, '[…] на инъвестицию'), (33, '[…] Писанъ'), (34, 'У того декрету'),
                               (37, 'Облята листъ'), (38, 'Stephan Kazimierz'), (39, 'Oznaymuię'), (40, 'Gdzie lubo'), (41, 'WM Mych Mościwych Panow y Braci')],
    '1701-lyst-z-pechatkoiu': [(1, 'De congruo et de condigno'), (2, 'Quod interest mei officii'), (3, 'Serenitatis Vestrae ad obsequia'), (4, 'Michael Korybuth Princeps'), (5, 'Rozanae d. 2'), (6, 'Напис на конверті')],
}


def rows(d):
    T = blocks(d['translation'])
    O, first = [], []
    for s in d['screens']:
        first.append(len(O)); O += blocks(s['html'])
    ti = [i for i, b in enumerate(T) if b['c'] not in ('ak-ptitle', 'ak-label')]
    oi = [i for i, b in enumerate(O) if b['c'] not in ('ak-ptitle', 'ak-label', 'ak-skip')]
    if not ti or not oi: return {'k': 'x', 'r': [[0, len(T), [[i, 0, -1] for i in range(len(O))]]], 'pg': {}}
    # опорні слова
    A, ab = [], []
    for i in ti:
        for s, a, b in toks(T[i]['t']): A.append(s); ab.append((i, a, b))
    B, bb = [], []
    for i in oi:
        for s, a, b in toks(O[i]['t']): B.append(s); bb.append((i, a, b))
    ch = chain(A, B)
    dens = len(ch) / max(1, min(len(A), len(B)))
    # сусідство: опора надійна, якщо поруч є ще дві на тій самій діагоналі
    good = []
    for x, (i, j) in enumerate(ch):
        near = sum(1 for y in range(max(0, x - 3), min(len(ch), x + 4)) if y != x and abs((ch[y][0] - i) - (ch[y][1] - j)) <= 9)
        if near >= 2: good.append((i, j))
    ga = [g[0] for g in good]; gb = [g[1] for g in good]
    first_tok = {}
    for x, (i, a, b) in enumerate(ab): first_tok.setdefault(i, x)
    ofirst = {}
    for x, (i, a, b) in enumerate(bb): ofirst.setdefault(i, x)

    def cut(tk):
        """Позиція в оригіналі (індекс слова), з якої починається слово tk перекладу; None — непевно."""
        k = bisect.bisect_left(ga, tk)
        if k >= len(good): return None
        ib, jb = good[k]
        if ab[ib][0] != ab[tk][0]: return None   # в абзаці немає жодного опорного слова
        ia, ja = good[k - 1] if k else (-1, -1)
        gap = jb - ja
        if ib - tk > 16 or tk - ia > 22 or gap > 34: return None
        exp = jb - (ib - tk) * max(.7, min(1.4, gap / max(1, ib - ia)))
        cand = []
        for j in range(ja + 1, jb + 1):
            i, a, b = bb[j]
            if j == ofirst[i]: ty = 4
            else:
                sep = O[i]['t'][bb[j - 1][2]:a]
                ty = 3 if re.search(r'[.!?]', sep) and re.match(r'[^\wа-я]*[A-ZА-ЯІЇЄҐѠ«„\[(]', O[i]['t'][bb[j - 1][2]:a + 1].strip()[-1:] or ' ') else 2 if re.search(r'[.!?;:…\]]', sep) else 1 if ',' in sep or '—' in sep else 0
            if ty: cand.append((abs(j - exp) - {4: 12, 3: 6, 2: 4, 1: 0}[ty], ty, j))
        if not cand: return None
        s, ty, j = min(cand)
        if ty == 1 and abs(j - exp) > 3: return None
        if abs(j - exp) > 14: return None
        # «3. Добрижан» ↔ «3. Dobryzan»: номер пункту йде разом із пунктом
        num = re.match(r'\d+$', T[ab[tk][0]]['t'][ab[tk][1]:ab[tk][2]])
        if num and j > ja + 1 and j != ofirst[bb[j][0]] and O[bb[j][0]]['t'][bb[j - 1][1]:bb[j - 1][2]] == num.group(0): j -= 1
        return j

    res, kind = None, 'x'
    tl = [len(T[i]['t']) for i in ti]; ol = [len(O[i]['t']) for i in oi]
    def okpair(x, y):
        r = (x + 25) / (y + 25)
        return .45 < r < 2.3
    if len(ti) == len(oi):
        c = sorted(tl)[len(tl) // 2] / max(1, sorted(ol)[len(ol) // 2])
        bad = sum(not okpair(x / max(.5, min(2, c)), y) for x, y in zip(tl, ol))
        # опори мають лежати на діагоналі «абзац — абзац»
        ix = {i: n for n, i in enumerate(ti)}; iy = {i: n for n, i in enumerate(oi)}
        off = sum(ix[ab[i][0]] != iy[bb[j][0]] for i, j in good)
        if d['id'] in PARNI or bad == 0 and (not good or off / len(good) < .12): res = [[ti[n], ti[n] + 1, [[oi[n], 0, -1]]] for n in range(len(ti))]; kind = 'p'
    if d['id'] in RUCHNI:
        kind = 's'; res = []; at = [(0, 0, 0)]
        for t, sn in RUCHNI[d['id']]:
            i, p = next((i, O[i]['t'].find(sn)) for i in range(at[-1][1], len(O)) if O[i]['t'].find(sn, at[-1][2] + 1 if i == at[-1][1] else 0) >= 0)
            at.append((t, i, p))
        for x, (t, i, p) in enumerate(at):
            t1, i1, p1 = at[x + 1] if x + 1 < len(at) else (len(T), len(O), 0)
            res.append([t, t1, [[k, p if k == i else 0, p1 if k == i1 else -1] for k in range(i, min(i1 + (p1 > 0), len(O)))]])
    elif res is None and dens > .07:
        cuts = []   # (блок перекладу, слово оригіналу)
        for i in ti[1:]:
            j = cut(first_tok[i]) if i in first_tok else None
            if j and (not cuts or j > cuts[-1][1]): cuts.append((i, j))
        if cuts:
            res = []; tb = [ti[0]] + [c[0] for c in cuts] + [ti[-1] + 1]; jb = [0] + [c[1] for c in cuts] + [len(bb)]
            for n in range(len(tb) - 1):
                p = []
                j0, j1 = jb[n], jb[n + 1]
                for i in oi:
                    f = ofirst.get(i)
                    if f is None: continue
                    l = max(x for x in (f, *[f + len(toks(O[i]['t'])) - 1]))
                    if l < j0 or f >= j1: continue
                    a = 0 if j0 <= f else bb[j0][1]; b = -1 if j1 > l else bb[j1][1]
                    p.append([i, a, b])
                res.append([tb[n], tb[n + 1], p])
            kind = 's'
    if res is None: res = [[ti[0], ti[-1] + 1, [[i, 0, -1] for i in oi]]]; kind = 'x'
    # зсуваємо межі розрізів так, щоб лапки й дужки лишалися з наступним реченням
    for a, b in zip(res, res[1:]):
        if a[2] and b[2] and a[2][-1][0] == b[2][0][0] and b[2][0][1] > 0:
            t = O[b[2][0][0]]['t']; p = b[2][0][1]
            while p > 0 and t[p - 1] in '«„“"([‹': p -= 1
            a[2][-1][2] = b[2][0][1] = p
    # заголовки: у перекладі й пропуски в оригіналі пристають до наступного рядка, останні — до попереднього
    res[0][0] = 0
    for a, b in zip(res, res[1:]):
        b0 = b[0]
        while b0 - 1 >= a[0] + 1 and T[b0 - 1]['c'] in ('ak-ptitle', 'ak-label'): b0 -= 1
        a[1] = b[0] = b0
    res[-1][1] = len(T)
    used = {p[0] for r in res for p in r[2]}
    for i in range(len(O)):
        if i in used: continue
        tgt = next((r for r in res if r[2] and r[2][0][0] > i and r[2][0][1] == 0), None)
        host = next((r for r in reversed(res) if any(p[0] == i - 1 for p in r[2])), None)
        sc = max(k for k, f in enumerate(first) if f <= i)
        nxt = next((r for r in res if any(p[0] == i + 1 and p[1] == 0 for p in r[2])), None)
        same = i + 1 < len(O) and (sc + 1 >= len(first) or i + 1 < first[sc + 1])
        if O[i]['c'] == 'ak-ptitle': same = True
        r = (nxt if same and nxt else host) or nxt or host or res[-1]
        r[2].append([i, 0, -1]); r[2].sort(); used.add(i)
    # де в перекладі починається кожен екран оригіналу
    pg = {}
    for k, f in enumerate(first):
        bl = next((i for i in oi if i >= f and (k + 1 >= len(first) or i < first[k + 1])), None)
        if bl is None: continue
        hit = next((r for r in res if r[2] and any(p[0] == bl and p[1] == 0 for p in r[2]) ), None)
        if hit and hit[1] - hit[0] >= 1 and hit[2][0][0] in (bl, f): 
            b = hit[0]; pg[k] = [b, 0]; continue
        j = ofirst.get(bl)
        if j is None: continue
        x = bisect.bisect_left(gb, j)
        lo = good[x - 1] if x else None; hi = good[x] if x < len(good) else None
        if lo and hi and hi[1] - lo[1] <= 34 and ab[lo[0]][0] == ab[hi[0]][0]: pg[k] = [ab[hi[0]][0], ab[hi[0]][1]]
        elif lo and hi and hi[1] - lo[1] <= 34: pg[k] = [ab[hi[0]][0], 0]
    # два екрани на початку одного абзацу: першого в перекладі немає
    for k in sorted(pg):
        if pg.get(k + 1) == pg[k]: del pg[k]
    return {'k': kind, 'r': res, 'pg': pg, 'dens': round(dens, 3), 'good': len(good)}


if __name__ == '__main__':
    import json, sys
    D = json.load(open('vlasnyky-akty.json', encoding='utf-8')); D.sort(key=lambda d: d['sort'])
    c = collections.Counter()
    for n, d in enumerate(D):
        r = rows(d); T = blocks(d['translation']); nt = sum(b['c'] not in ('ak-ptitle', 'ak-label') for b in T)
        c[r['k']] += 1
        mx = max(sum(len(T[i]['t']) for i in range(a, b)) for a, b, _ in r['r'])
        print(n, d['id'][:42], r['k'], 'рядків %d з %d абз.' % (len(r['r']), nt), 'щільн', r.get('dens'), 'опор', r.get('good'), 'найб.', mx, 'стор. %d/%d' % (len(r['pg']), len(d['screens'])))
    print(c)
