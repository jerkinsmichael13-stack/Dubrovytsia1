"""Сторінка «Бібліотека» (piiary-biblioteka.html): каталог 1805 року на полицях. Дані про скани й коментарі: piiary_knyhy.py."""
import json, math, os, re
import piiary_storinka as S
import hraviura_bibl as HB
import piiary_knyhy as K
KAT, K05, K02, HOL, V07 = '1805-kataloh-biblioteky', '1805-kostel-i-monastyr', '1802-kostel-i-monastyr', '1783-holembiovskyi-u-shkoli-piiariv', '1807-vizytatsiia-dekana'
# шафи: назва, розділи каталогу за порядком
SHAFY = [('Перша шафа', 0, 4), ('Друга шафа', 4, 15), ('Третя шафа', 15, 23), ('Четверта шафа', 24, 25), ('Менша шафа', 25, 26), ('У залі з приладами', 23, 24)]
KOROTKO = {'Біблія, її тлумачі й посібники для проповідників': 'Біблія й тлумачі', 'Правники, синодальні й канонічні книги': 'Церковне право', 'Священна й церковна історія': 'Історія Церкви', 'Книги, які лежать у музеї': 'Книги в музеї',
           'Книги, які ректор Хлебовський виписав із Парижа': 'Виписані з Парижа', 'Природничі книги': 'Природа', 'Політика й право': 'Політика', 'Життя святих': 'Житія святих', 'Духовні книги': 'Духовні', 'Світські правники': 'Закони', 'Світські історики': 'Історія'}


def riadky(h):
    o, sec = [], ''
    for m in re.finditer(r'ak-ptitle">([^<]+)|<tr>(.*?)</tr>', h, re.S):
        if m.group(1): sec = m.group(1).strip(); continue
        c = [re.sub('<[^>]+>', '', x).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', m.group(2), re.S)]
        if len(c) == 4: o.append([sec] + c)
    return o


def zapysy():
    d = S.B.BY[KAT]; import html
    a = riadky(' '.join(x['html'] for x in d['screens'])); b = riadky(d['translation'])
    if len(a) != 740 or len(b) != 740: raise SystemExit('бібліотека: %d і %d назв' % (len(a), len(b)))
    if sum(int(x[2]) for x in b if x[2].isdigit()) != 1316: raise SystemExit('бібліотека: томів не 1316')
    rz = []
    for x in b:
        if x[0] not in rz: rz.append(x[0])
    kl = {}; kom = {}
    for k, v in K.SKAN.items():
        h = [n for n, x in enumerate(a) if ((v[0] and html.unescape(x[1]).startswith(v[0])) or (not v[0] and v[1] in b[n][1])) and (not v[0] or not v[1] or x[3] == v[1])]
        if len(h) != 1: raise SystemExit('бібліотека: %s збігів %d' % (k, len(h)))
        kl[h[0]] = k
    for t, q in K.KOM.items():
        h = [n for n, x in enumerate(a) if html.unescape(x[1]).startswith(t)]
        if len(h) != 1: raise SystemExit('бібліотека: коментар %s збігів %d' % (t, len(h)))
        kom[h[0]] = q
    for t, q in K.KOM_UK.items():
        h = [n for n, x in enumerate(b) if html.unescape(x[1]).startswith(t)]
        if len(h) != 1: raise SystemExit('бібліотека: коментар %s' % t)
        kom[h[0]] = q
    u = html.unescape
    # [розділ, назва, як у каталозі, томів, рік, місто, як записано місто, ключ скану, коментар]
    return rz, [[rz.index(y[0]), u(y[1]), u(x[1]), int(y[2]) if y[2].isdigit() else 0, y[3], u(y[4]), u(x[4]), kl.get(n, ''), S.B.links(kom[n]) if n in kom else ''] for n, (x, y) in enumerate(zip(a, b))]


def proiektsiia():
    """Рівнокутна конічна: повертає функцію (широта, довгота) -> (x, y) у полотні 1000 на 700."""
    r = math.radians; f1, f2, f0, l0 = r(44), r(56), r(50), r(14)
    n = math.log(math.cos(f1) / math.cos(f2)) / math.log(math.tan(math.pi / 4 + f2 / 2) / math.tan(math.pi / 4 + f1 / 2)); F = math.cos(f1) * math.tan(math.pi / 4 + f1 / 2) ** n / n
    p0 = F / math.tan(math.pi / 4 + f0 / 2) ** n
    def g(la, lo):
        p = F / math.tan(math.pi / 4 + r(la) / 2) ** n; t = n * (r(lo) - l0)
        return 455 + p * math.sin(t) * 1640, 372 - (p0 - p * math.cos(t)) * 1640
    return g


def susha():
    """Обриси суші з Natural Earth (суспільне надбання), збережені у piiary-biblioteka-mapa.txt."""
    return open('piiary-biblioteka-mapa.txt', encoding='utf-8').read()


def bibl():
    B, R, e = S.B, S.R, S.esc
    rz, Z = zapysy(); po = {z[7]: n for n, z in enumerate(Z) if z[7]}; g = proiektsiia()
    pocz = lambda t: next(n for n, z in enumerate(Z) if z[2].startswith(t))
    m = {}
    for z in Z: m[z[5]] = m.get(z[5], 0) + 1
    if [c for c in m if c and '[?]' not in c and c not in K.MISTA]: raise SystemExit('бібліотека: немає координат: %s' % [c for c in m if c not in K.MISTA])
    mm = [[c, m[c]] + [round(q, 1) for q in g(*K.MISTA[c])] for c in sorted(K.MISTA, key=lambda c: -m.get(c, 0)) if c in m]
    if any(not os.path.exists('vlasnyky-scans/kn-%s.webp' % k) for k in K.SKAN): raise SystemExit('бібліотека: бракує скану')
    from PIL import Image
    sk = {k: list(Image.open('vlasnyky-scans/kn-%s.webp' % k).size) + [v[2], v[3], v[4], B.links(v[5])] for k, v in K.SKAN.items()}
    js = {'r': [KOROTKO.get(x, x) for x in rz], 'R': rz, 'z': Z, 's': sk, 'm': mm, 'sh': SHAFY, 'd': [round(q, 1) for q in g(51.57, 26.57)]}
    open('piiary-biblioteka-dani.js', 'w', encoding='utf-8').write('window.BIBL=' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';\n')
    if 'Клюка я читав при місячному світлі' not in re.sub('<[^>]+>', '', B.BY[HOL]['translation']): raise SystemExit('бібліотека: цитата')
    dob = ''
    for i, h, t, ks, bez in K.DOBIRKY:
        kn = ''
        for k in ks:
            w, hh = sk[k][:2]; z = Z[po[k]]
            kn += '<li><button type="button" data-n="%d"><img src="vlasnyky-scans/kn-%s.webp" width="%d" height="%d" alt="Титульна сторінка: %s" loading="lazy" decoding="async"><b>%s</b><span>%s, %s</span></button></li>' % (po[k], k, w, hh, e(z[1]), e(z[1]), e(sk[k][4]), e(sk[k][3]))
        for q in bez:
            n = pocz(q); z = Z[n]
            kn += '<li class="bez"><button type="button" data-n="%d"><i>%s</i><b>%s</b><span>%s</span></button></li>' % (n, e(z[2]), e(z[1]), e(', '.join(x for x in (z[5], z[4]) if x)))
        dob += '<section class="b-do" id="%s" aria-labelledby="d-%s"><div class="b-dt"><h3 id="d-%s">%s</h3><p>%s</p></div><ul aria-label="%s">%s</ul></section>' % (i, i, i, e(h), B.links(t % HOL if '%s' in t else t), e(h), kn)
    f = lambda n, a, cap, u: S.fig('vlasnyky-scans/' + n, a, cap, u)
    nk = lambda n, w, h, a, cap, u: '<figure><a href="%s"><img src="vlasnyky-scans/kn-%s.webp" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"></a><figcaption>%s</figcaption></figure>' % (u, n, w, h, e(a), cap)
    ns = sum(1 for z in Z if z[7] and z[4] == sk[z[7]][3])
    shb = lambda c: ''.join('<button type="button" data-sh="%d" aria-pressed="%s">%s</button>' % (i, 'true' if i == 0 else 'false', c(i, x)) for i, x in enumerate(SHAFY))
    kn6 = [sum(1 for z in Z if x[1] <= z[0] < x[2]) for x in SHAFY]
    hot = ''.join('<button type="button" data-sh="%d" aria-pressed="false" style="left:%.2f%%;top:%.2f%%;width:%.2f%%;height:%.2f%%"><span>%s</span></button>' % (i, (x - 10) / 12.4, (452 - v - 36) / 5.6, (w + 20) / 12.4, (v + 36) / 5.6, e(SHAFY[i][0])) for i, (x, w, v) in enumerate(HB.SHAFY))
    body = '''<section class="b-in" aria-label="Кімната"><div class="p-w"><div class="b-i2">%s</div></div>
<figure class="b-ki2"><div tabindex="0" data-hscroll aria-label="Кімната бібліотеки"><div class="b-kr"><img src="vlasnyky-scans/hr-biblioteka.webp" width="2400" height="1084" alt="Рисунок кімнати: чотири великі шафи зі скляними дверцятами й одна менша, дубові двері, вікно в сад і вікно в костел" fetchpriority="high" decoding="async">%s</div></div><figcaption>Сучасний рисунок. П’ять засклених шаф, дубові двері, вікно в сад і вікно в костел названо в описі 1805 року. Як вони стояли, там не сказано; глобуси неба й землі записано в каталозі, а стіл, драбину, стілець, розгорнуту книжку й каламар додано від себе. Натисни на шафу, щоб її відчинити.</figcaption></figure></section>
<section class="b-sh" id="shafy" aria-labelledby="h-shafy"><div class="p-w"><div class="b-hd"><h2 id="h-shafy">Шафи</h2><form id="bF" role="search"><label for="bQ">Знайти книжку</label><input type="search" id="bQ" placeholder="Мольєр, Kluk, Почаїв, 1613" autocomplete="off"></form></div>
<div class="b-ke"><div class="b-vs" role="group" aria-label="Яку шафу відчинити">%s</div><div class="b-vi" id="bV" role="group" aria-label="Коли надруковано"></div></div>
<p class="b-st" id="bS" role="status"></p><div class="b-ki" id="bK" tabindex="0" data-hscroll aria-label="Полиці"></div><p class="b-pr">%s</p></div></section>
<section class="b-ob" id="dobirky" aria-labelledby="h-dob"><div class="p-w"><h2 id="h-dob">Зняти з полиці</h2><p class="b-l">%s</p><div class="b-dw"><div id="bN" role="tablist" aria-label="Добірки">%s</div><div>%s</div></div></div></section>
<section class="b-ma" id="mapa" aria-labelledby="h-mapa"><div class="p-w"><h2 id="h-mapa">Звідки приїхали книжки</h2><p class="b-l">Найбільше їх із Варшави й Вільна. Коло тим більше, чим більше назв надруковано в цьому місті. Натисни на місто, і на полиці стануть тільки його книжки.</p>
<div class="b-mk"><svg viewBox="140 24 720 640" role="group" aria-label="Мапа міст, де друкували книжки"><defs><path id="bSu" d="%s"/></defs><use href="#bSu" class="h1"/><use href="#bSu" class="h2"/><use href="#bSu" class="h3"/><use href="#bSu" class="h4"/><use href="#bSu" class="h5"/><use href="#bSu" class="h6"/><use href="#bSu" class="su"/><g id="bM"></g></svg><ol id="bL"></ol></div></div></section>
<section class="b-dl p-w" id="dali" aria-labelledby="h-dali"><h2 id="h-dali">Куди вони поділися</h2><div class="b-dg"><ol>%s</ol></div></section>
<section class="b-ka p-w" id="kataloh" aria-labelledby="h-kat"><h2 id="h-kat">Каталог</h2><p class="b-l">%s</p><div>%s</div></section>
<section class="p-w p-dz" aria-labelledby="h-bdz"><h2 id="h-bdz">Джерела</h2><ul>%s</ul></section>
<dialog class="b-dv" id="bD" aria-labelledby="bT"><div id="bX"></div></dialog>''' % (
        ''.join('<p>%s</p>' % B.links(x) for x in [
            '[[%s|1805 року]] до бібліотеки йшли на другий поверх, у кінець коридору. Сходи, дубові двері із замком, а за ними два вікна: одне в сад, друге просто в костел.' % K05,
            'Книжки стояли за склом, у п’яти ясенових шафах гарної столярської роботи: чотири більші, одна менша. Того ж року їх переписали всі, з томами, роками й містами. Вийшло 740 назв і 1316 томів.',
            '[[%s|Лукаш Голембйовський]] брав тут книжки ще хлопцем, у 1780-х: бібліотека, писав він, «багата й на новіші книжки», і давали їх охоче.' % HOL]),
        hot, shb(lambda i, x: '%s <i>%d</i>' % (e(x[0]), kn6[i])),
        'Один корінець дорівнює одному томові. Багатотомні видання стоять разом. На корінці назва така, як її записано в каталозі. Порядок теж звідти, а в якій саме шафі що стояло, не сказано. Кольори й висота корінців умовні.',
        'Де тепер більшість дубровицьких примірників, невідомо. Але такі самі книжки збереглися в інших бібліотеках, і їхні титульні сторінки можна побачити. Ми знайшли %d, з них %d точно того року, який записано в каталозі.' % (len(K.SKAN), ns), ''.join('<button type="button" role="tab" aria-controls="%s">%s</button>' % (i, e(h)) for i, h, *_ in K.DOBIRKY), dob, susha(),
        ''.join('<li><time>%s</time><p>%s</p></li>' % (y, B.links(t)) for y, t in [
            ('1697', 'У бібліотеці дерев’яного монастиря понад 200 книжок.'),
            ('1805', 'У каталозі [[%s|740 назв і 1316 томів]]. Кілька десятків найновіших ректор Хлебовський щойно виписав із Парижа.' % KAT),
            ('1807', 'Луцький декан [[%s|переписує у свій звіт]] підсумок генеральної візитації 1805 року: 580 книжок за відділами.' % V07),
            ('1818', 'Уже 2087 книжок, найдавніші з XVI століття, і 178 атласів та карт.'),
            ('1821', 'Опікун шкіл пише до Вільна, що [[1819-shkola-i-boreiko|бібліотеки в школі немає]]. Йому відповідають, що є: монастирська, вона ж шкільна.'),
            ('1832', '[[piiary-kinets.html|Монастир закривають]]. Частина старих друків опиняється в католицькій семінарії в Житомирі.'),
            ('1932', 'Бібліотеку семінарії перевозять до Києва.'),
            ('тепер', 'У Національній бібліотеці імені Вернадського є дубровицький [[1760-knyha-1494-roku|том Томи Кемпійського, надрукований 1494 року]]. Рукописи з написом «Bibliotheca Dombrovicensis» лежать у Петербурзі.')]),
        B.links('Дев’ять аркушів, 26 розділів. [[%s|Прочитати каталог повністю]], оригіналом і в перекладі.' % KAT),
        f('viz1805-293.webp', 'Рукописний аркуш: список книжок із графами', 'Перша сторінка: словники й «Енциклопедія»', B.url(KAT)) + f('viz1805-300.webp', 'Рукописний аркуш: список книжок із графами', 'Книжки, виписані з Парижа', B.url(KAT)) + f('viz1805-301.webp', 'Рукописний аркуш: кінець списку з підписом', 'Останній аркуш із підписом секретаря', B.url(KAT)),
        ''.join('<li>%s</li>' % B.links(x) for x in [
            '[[%s|Каталог бібліотеки 1805 року]]: Державний архів Житомирської області, ф. 90, оп. 1, спр. 213б, арк. 286–294.' % KAT,
            'Кімната й шафи: описи монастиря [[%s|1802]] і [[%s|1805]] років.' % (K02, K05),
            'Титульні сторінки: цифрова бібліотека Polona, суспільне надбання. Під кожною книжкою є посилання на все видання.',
            'Заборони: C. Maire, [[http://journals.openedition.org/rde/2363|«L’entrée des « Lumières » à l’Index»]], 2007, про «Енциклопедію»; [[https://membib.amphilsoc.org/member/pub/360|Американське філософське товариство]] про Реналя.',
            'Обриси суші на мапі: Natural Earth.']))
    S.RZ.stor('piiary-biblioteka.html', 'Бібліотека', 'Сімсот сорок назв за склом п’яти ясенових шаф. Відчини шафу й подивися, що читали в Дубровиці 1805 року.', body,
              'Бібліотека дубровицьких піарів: 740 назв на полицях', 'Каталог бібліотеки піарів у Дубровиці 1805 року на полицях: 1316 томів, справжні титульні сторінки, мапа друкарень, «Енциклопедія», Монтеск’є, Мольєр, книжки з Почаєва, Луцька й Чернігова.')
    t = open('piiary-biblioteka.html', encoding='utf-8').read()
    t = t.replace('</head>', '    <link rel="stylesheet" href="piiary-biblioteka.css?v=3">\n</head>', 1).replace('</body>', '<script src="piiary-biblioteka-dani.js?v=1"></script><script src="piiary-biblioteka.js?v=4"></script>\n</body>')
    open('piiary-biblioteka.html', 'w', encoding='utf-8').write(t)
