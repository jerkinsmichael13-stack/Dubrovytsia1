"""Окремі сторінки розділу «Піари»: школа, учні, монастир і костел, люди, землі, закриття; шкала років і огляд для головної.
Тексти з piiary_zmist.py, учні з piiary_uchni.py. Викликає piiary_storinka.storinka()."""
import re
import piiary_zmist as Z
import piiary_uchni as U
import piiary_storinka as S

esc = S.esc
STOR = [('piiary.html', 'Огляд'), ('piiary-shkola.html', 'Школа'), ('piiary-kabinet.html', 'Фізичний кабінет'), ('piiary-uchni.html', 'Учні'), ('piiary-klas.html', 'Твій клас'), ('piiary-biblioteka.html', 'Бібліотека'), ('piiary-monastyr.html', 'Монастир і костел'), ('piiary-sad.html', 'Сад'), ('piiary-den.html', 'Один день'), ('piiary-liudy.html', 'Люди'), ('piiary-zemli.html', 'Землі й села'), ('piiary-kinets.html', 'Закриття'), ('piiary-dokumenty.html', 'Документи'), ('slovnyk.html', 'Словник')]

# розділи сторінки «Школа»: (ключ, заголовок, початки абзаців із «Школа» в piiary_zmist, ілюстрація або цитата)
SHKOLA = [
    ('uroky', 'Чого вчили', ['У червні 1798', 'Фізику вчили', 'Школа була дерев’яна', 'Навчання в пансіоні', '1809 року візитатор']),
    ('zhyttia', 'Як жили учні', ['Про життя в школі', 'Провінціал нарахував', 'Близько 1800 року', 'Кількох небагатих', 'За вихованців у пансіоні', 'Школі допомагав', 'У грудні 1788']),
    ('komisiia', 'Під наглядом Едукаційної комісії, 1774–1794', ['За часів Комісії', 'Описав це свято', 'Медалі роздавали', 'На початку 1784', 'Наступний провінціал', 'Візитатори діставалися', 'Ще 1784 року']),
    ('filosofy', 'Філософи, математики, поети', ['Ченці вчилися тут і самі', 'У 1757–1759', 'Збереглася й рукописна', 'Латинську словесність', 'У 1790-х роках', 'Просив відпустити', 'Новіціат ордену']),
    ('xix', 'Під наглядом Віленського університету, 1803–1831', ['NOVE1', '25 липня 1803', 'У першій половині 1803', 'У квітні 1808', '1 березня 1821', 'NOVE2', 'Хромецький пише']),
    ('knyhy', 'Бібліотека й архів', ['У каталозі 1805 року', '1818 року в бібліотеці', 'Той самий опис 1818', 'Для архіву', 'Одна книжка звідти', 'Кілька рукописів']),
    ('vykhovantsi', 'Хто звідси вийшов', ['Кількома роками раніше', 'У дубровицькій школі [[1816', 'Серед вихованців', 'У дубровицьких піарів', 'Письменниця Ева', 'У Дубровиці вчився й Антоній', 'Ксаверія Водзінського']),
    ('susidy', 'Сусідня школа в Любешеві', ['Сусідню любешівську', '1822 року в любешівській']),
]
NOVE = {
    'NOVE1': 'На початку XIX століття міністерство народної освіти розпитувало школи про їхній стан. [[presa.html?id=1893-sbornik-piiarske-uchylyshche|Дубровицька відповіла]], що має 151 учня віком від 7 до 20 років: 35 у першому класі, 41 у другому, 46 у третьому й 29 у четвертому. Четверо вчителів і префект платні не одержували, бо були ченцями. З приладів школа мала мензулу, нівелір і мірний ланцюг. Учителів 1806 року поіменно називає [[presa.html?id=1806-mesiatseslov-piiarske-uchylyshche|петербурзький «Месяцослов»]].',
    'NOVE2': 'На початку березня 1821 року учні [[presa.html?id=1821-05-06-kuryer-litewski-popis-szkoly-dabrowica|чотири дні складали іспити]] перед Борейком і гостями. Похвальні листи роздавав граф Ігнацій Потій, а віленська газета надрукувала імена двадцяти двох найкращих учнів із шести класів.',
}
CYT = {     # велика цитата замість ілюстрації: (текст, хто, документ)
    'filosofy': ('Коли ж, нарешті, будь-яка людина зіставить себе з іншими людьми', 'всі люди з природи подібні й рівні їй', 'Казимир Нарбутт учням, 1764–1766 роки', '1764-kurs-narbutta'),
    'komisiia': ('', 'Тутешній ксьондз пробощ і проректор розпитали всіх міщан і євреїв про дорогу до Дубровиці: жоден не знав.', 'Візитатор Пільховський пише з Мозиря, 1786 рік', '1786-vizytator-i-dubrovytsia'),
    'zhyttia': ('', 'Траплялися й особисті радощі: назбирати восени повну скриньку фруктів і позапихати ними закутки в шафці, про запас на зиму, — запас, який швидко вичерпався.', 'Лукаш Голембйовський про пансіон', U.HOL),
}
LITA = [(1681, 'Дольський засновує колегію', 'piiary-monastyr.html'), (1685, 'Перший твір колегії', '1685-plach-za-fundatorkoiu'), (1690, 'Візитатор обходить монастир', 'piiary-monastyr.html#rik-1690'), (1699, 'Зошит учня риторики', '1699-yabluko-krasnomovstva'), (1706, 'Пожежа', 'akt-1700-khronika-dubrovytskykh-piiariv.html#pozhezha'), (1711, 'Приїзд Петра I', 'akt-1700-khronika-dubrovytskykh-piiariv.html#petro'),
        (1726, 'Помирає ректор-поет Калінський', '1726-lysty-rektora-kalinskoho'), (1742, 'Освячено мурований костел', 'architecture.html'), (1755, 'Губель пише образи', 'piiary-monastyr.html#kostel'), (1764, 'Нарбутт читає філософію', '1764-kurs-narbutta'), (1779, 'Куплено Стрільськ', 'piiary-zemli.html'), (1786, 'Медалі під гук мортир', '1786-medali-u-dubrovytskii-shkoli'),
        (1798, 'Перший реєстр учнів', '1798-reiestr-uchniv'), (1807, 'Оцінки 74 учнів', '1807-shkola-74-uchni'), (1818, 'У бібліотеці 2087 книжок', 'piiary-shkola.html#knyhy'), (1821, 'Чотири дні іспитів', U.KUR), (1832, 'Монастир закрито', 'piiary-kinets.html')]
VARTO = [
    ('1685', 'Плач за фундаторкою', 'Найдавніший відомий твір колегії: вісім «сліз» за Єлизаветою Дольською та її дітьми.', '1685-plach-za-fundatorkoiu', ''),
    ('1690', 'План і опис монастиря', 'Візитатор пройшов усі кімнати й перелічив коней, портрети та бочки з пивом.', '', 'piiary-monastyr.html#rik-1690'),
    ('1699', 'Зошит учня риторики', 'Юрій Ростовський дарує товаришеві латинські вірші. Вчився той, як він пише, у «Дубровицьких Афінах».', '1699-yabluko-krasnomovstva', ''),
    ('1764–1766', 'Філософ проти відьом', 'Казимир Нарбутт казав учням, що відьом вигадав страх, а всі люди від природи рівні.', '1764-kurs-narbutta', ''),
    ('1786', 'Медалі під гук мортир', 'Найстаранніших учнів нагородили під портретом короля, а Плятери дали обід у Воробині.', '1786-medali-u-dubrovytskii-shkoli', ''),
    ('1800', 'Ченці розповідають про себе', 'Візитатор розпитав кожного: звідки родом, де вчився, чому пішов в орден і хто кому докучає.', '1800-dopyty-chentsiv', ''),
    ('1805', 'Один день у монастирі', 'Година за годиною від п’ятої ранку: молитва, уроки, обід під читання, вечеря, платня слуг.', '', 'piiary-den.html'),
    ('1805', 'Коні проти повітря', 'Магдебурзькі півкулі, фонтан Герона, невидиме чорнило: десять дослідів, які можна повторити на екрані.', '', 'piiary-kabinet.html'),
    ('1798 і 1807', 'Якби ти тут учився', 'Обери вік і сядь за парту: справжні однокласники, їхні оцінки, хата, де наймали кімнату, й розклад дня.', '', 'piiary-klas.html'),
    ('1805', 'Бібліотека за склом', 'Усі 740 назв на полицях. Зніми будь-яку: «Енциклопедія», Мольєр, порадник про коней, комета 1770 року.', '', 'piiary-biblioteka.html'),
    ('до 1832', 'Рослини з Мадагаскару', 'В оранжереї монастиря росли лимони, агави, лаври й кактус, який цвіте одну ніч. Куди їх хотіли вивезти, коли піарів не стало.', '', 'piiary-sad.html#oranzhereia'),
    ('1834–1861', 'Дубровицький піар у Нью-Йорку', 'Віцеректор Людвік Єжикович став скарбником вигнанців і служив при костелі Святого Андрія.', '', 'piiary-kinets.html'),
]
ZOBR = {'piiary-biblioteka.html': 'vlasnyky-scans/kn-frn.webp', 'piiary-klas.html': 'vlasnyky-scans/shk1807-3.webp', 'piiary-kabinet.html': 'vlasnyky-scans/fk-retorta.webp', 'piiary-monastyr.html#rik-1690': 'vlasnyky-scans/piiary-plan-monastyria.webp', 'piiary-sad.html#oranzhereia': '', 'piiary-kinets.html': '', 'piiary-den.html': 'vlasnyky-scans/viz1805-111.webp'}

adr = lambda u: u if '.html' in u or u.startswith('http') else S.B.url(u)


def nav(f):
    return '<nav class="p-n" aria-label="Сторінки про піарів"><ol data-hscroll>%s</ol></nav>' % ''.join('<li><a href="%s"%s>%s</a></li>' % (u, ' aria-current="page"' if u == f else '', t) for u, t in STOR)


def lita():
    """Шкала 1681–1832: угорі події, унизу кількість учнів."""
    A, B_ = 1681, 1832; W = 1256
    X = lambda y: (y - A) / (B_ - A) * 100
    zan = [[] for _ in range(6)]; ev = ''
    for y, t, u in sorted(LITA, key=lambda e: e[0] < 1815):          # спершу крайні праворуч: їхні написи йдуть ліворуч від року
        px = X(y) / 100 * W; w = 54 + len(t) * 7.6; ok = None
        for zl in ([True] if px + w > W else [False, True]):
            a, b = (px - w, px) if zl else (px, px + w)
            if a < 0: continue
            ok = next(((n, zl, a, b) for n in range(6) if all(b < p - 8 or a > q + 8 for p, q in zan[n])), None)
            if ok: break
        if not ok: raise SystemExit('піари, шкала років: немає місця для «%s»' % t)
        n, zl, a, b = ok; zan[n].append((a, b))
        ev += '<a class="%s" href="%s" style="left:%.2f%%;--r:%d"><b>%d</b> %s</a>' % ('z' if zl else '', adr(u), X(y), n, y, esc(t))
    st = ''
    for y, n, i in S.UCHNI:
        st += '<%s class="s%s" style="left:%.2f%%;--n:%.3f"><b>%s</b></%s>' % ('a href="%s"' % S.B.url(i) if i else 'span', ' k' if y == '1809' else '', X(int(y)), n / 250, '106–121' if y == '1786' else '' if y in ('1784', '1787', '1788', '1789', '1824') else n, 'a' if i else 'span')
    rk = ''.join('<span style="left:%.2f%%">%d</span>' % (X(y), y) for y in range(1690, 1831, 10))
    return '''<section class="p-li" id="roky" aria-labelledby="h-li"><div class="p-w"><h2 id="h-li">Півтораста років</h2></div><div class="p-li-s" tabindex="0" data-hscroll aria-label="Шкала років від 1681 до 1832"><div class="p-li-t"><div class="e">%s</div><div class="u">%s</div><div class="r">%s</div></div></div><p class="p-w p-li-n">Стовпчики показують, скільки було учнів. Число 250 за 1809 рік подає польська «Виховна енциклопедія», решта зі звітів школи.</p></section>''' % (ev, st, rk)


def varto():
    li = ''
    for y, h, t, i, u in VARTO:
        im = S.R.arkush(i) if i else '<span class="vr-a">%s</span>' % S.R.img(ZOBR[u], '') if ZOBR.get(u) else ''
        li += '<li><a href="%s"%s>%s<span><time>%s</time><b>%s</b><em>%s</em></span></a></li>' % (adr(i or u), '' if im else ' class="b"', im, esc(y), esc(h), esc(t))
    return '<section class="p-va p-w" aria-labelledby="h-va"><h2 id="h-va">Що тут варто прочитати</h2><ul>%s</ul></section>' % li


def ohliad(nu):
    """Короткі розділи головної, кожен веде на свою сторінку."""
    f = S.fig
    def r(i, h, t, u, l, im, mir=False, cls=''):
        return '<section class="p-og%s" id="%s" aria-labelledby="h-%s"><div class="p-w"><div class="p-og-t"><h2 id="h-%s">%s</h2><p class="p-tx">%s</p>%s</div><div class="p-og-f">%s</div></div></section>' % (' p-og--m' if mir else '', i, i, i, esc(h), S.B.links(t), l, im)
    k = lambda u, t: '<a class="p-kn2" href="%s">%s</a>' % (u, esc(t))
    posh = '<form class="p-os" action="piiary-uchni.html"><label for="pOq">Знайти учня за прізвищем</label><div><input id="pOq" name="q" type="search" autocomplete="off" placeholder="Мошинський або Moszyński"><button>Знайти</button></div></form>'
    return ''.join([
        r('shkola', 'Школа', 'Друга на Волині після межиріцької. Сюди везли синів із кількох повітів, а вчили латини, геометрії, фізики, французької й малювання. Тут училися поети Алоїзій Фелінський і Кипріан Годебський та філософ Казимир Нарбутт. З усіх паперів ми виписали %d імен.' % nu, '', posh + k('piiary-shkola.html', 'Читати про школу') + k('piiary-uchni.html', 'Усі учні за абеткою'),
          f('vlasnyky-scans/pokhvala-1830-1.webp', 'Похвальний лист із печаткою школи', 'Похвальний лист учневі Михайлові Тараєвичу, 1830 рік', S.B.url('1830-pokhvala-uchnevi'))),
        r('istoriia', 'Монастир і костел', 'Монастир спершу був дерев’яний, з двома садами й новим ставком. Він згорів 1706 року, і піари кілька років жили в хатах. Мурований костел звели 1740-го, він стоїть і досі. 1802 і 1805 років візитатори описали все до останньої ложки. В оранжереї росли рослини з Америки й Мадагаскару.', '', k('piiary-monastyr.html', 'Читати про монастир') + k('piiary-den.html', 'Один день у монастирі, 1805 рік') + k('kostel-3d.html', 'Обійти костел у 3D'),
          f('vlasnyky-scans/piiary-plan-monastyria.webp', 'Старовинний план монастиря чорнилом', 'План монастиря з римського архіву піарів', 'piiary-monastyr.html#plan'), True),
        r('liudy', 'Люди', 'Відомо двадцять сім настоятелів і ректорів, від Юзефа Варжехи 1682 року до Йосафата Войшвилла 1832-го. Серед ченців були математик, якого прозвали воскреслим Коперником, поет, що писав про Віденську битву, і маляр, якого послали до Відня. За 1796–1807 роки тепер відомі поіменно 53 ченці, а ще органіст, кухарі, садівники й решта слуг.', '', k('piiary-liudy.html', 'Ректори, ченці й слуги поіменно'),
          f('https://i.imgur.com/DRaB4CW.jpeg', 'Портрет священника з книжкою', 'Мацей Купсць, ректор школи. Портрет із дубровицького костелу', 'piiary-liudy.html')),
        r('zemli', 'Землі й села', 'Піарам належала земля між ринком і Горинню, межу якої позначали сім каменів. Поза містом вони мали Стрільськ, Глушицю, Клесів і Карпилівку, разом понад тисячу кріпаків чоловічої статі. На купівлю сіл позичили 128 тисяч злотих і всього боргу не повернули.', '', k('piiary-zemli.html', 'Читати про землі'),
          f('vlasnyky-scans/mezhi-1.webp', 'Аркуш опису меж із червоним заголовком', 'Опис монастирських меж', S.B.url('1790-mezhi-zemel-piiariv')), True),
        r('kinets', 'Закриття', 'Навесні 1831 року в монастирі знайшли рушниці й піки. Ректора забрали до Житомира, а 2 січня 1832 року все майно відійшло скарбові. Одного ченця згодом знайшли мертвим над Стоходом, іншого вислали до Астрахані, а віцеректор опинився в Америці.', '', k('piiary-kinets.html', 'Що сталося з ченцями'),
          f('vlasnyky-scans/sud1832-1.webp', 'Рукописний вирок церковного суду', 'Вирок трьом піарам, 1832 рік', S.B.url('1832-sud-nad-piiaramy'))),
    ])


def abz(L):
    """Абзаци «Школи» за початками; кожен використано рівно раз."""
    P = [p for p in S.chastyna('Школа') if isinstance(p, str)]; out = []
    for b in L:
        if b in NOVE: out.append(NOVE[b]); continue
        m = [p for p in P if p.startswith(b)]
        if len(m) != 1: raise SystemExit('піари, школа: абзац «%s» знайдено %d разів' % (b, len(m)))
        out.append(m[0])
    return out


def tsytata(k):
    if k not in CYT: return ''
    b, q, h, i = CYT[k]; u = S.yakir(i, q)
    return '<blockquote class="p-ci"><p>%s</p><footer><a href="%s">%s</a></footer></blockquote>' % (esc(q[:1].upper() + q[1:]), u, esc(h))


def pereviryty():
    P = [p for p in S.chastyna('Школа') if isinstance(p, str)]; uz = [b for _, _, L in SHKOLA for b in L if b not in NOVE] + ['Школа була другою']
    lys = [p[:60] for p in P if not any(p.startswith(b) for b in uz)]
    if lys: raise SystemExit('піари, школа: абзаци без розділу: %s' % lys)


def stor(f, h1, lede, body, title, desc, img=''):
    hero = '<header class="p-s"><div class="p-w"><div><nav class="p-cr" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span><a href="piiary.html">Піари</a><span>/</span><span aria-current="page">%s</span></nav><h1>%s</h1><p>%s</p></div>%s</div></header>%s' % (dict(STOR)[f], h1, S.B.links(lede), img, nav(f))
    i = [u for u, _ in STOR if u.startswith('piiary') and '#' not in u]; n = i.index(f); dl = i[n + 1] if n + 1 < len(i) else i[0]
    body += '<nav class="p-dal p-w" aria-label="Далі"><a href="%s"><span>Далі</span><b>%s</b></a></nav>' % (dl, dict(STOR)[dl] if dl != 'piiary.html' else 'Піари в Дубровиці')
    S.R.page(f, title, desc, body, hero, og='https://i.imgur.com/dHKnHPp.jpeg'); S.dooform(f)


def shkola():
    pereviryty()
    P = [p for p in S.chastyna('Школа') if isinstance(p, str)]
    FG = {'uroky': S.fig('vlasnyky-scans/szk-1.webp', 'Рукописний аркуш з описом школи та її фундушу', 'Опис школи й фундушу, 1798 рік', S.B.url('1798-vizytatsiia-shkoly')) + S.fig('vlasnyky-scans/shk1807-1.webp', 'Блакитна обкладинка рапорту про школу', 'Обкладинка рапорту про школу, 1807 рік', S.B.url('1807-shkola-74-uchni')),
          'zhyttia': S.fig('vlasnyky-scans/uch-1.webp', 'Рукописна таблиця з іменами учнів і оцінками', 'Реєстр учнів, 1798 рік', S.B.url('1798-reiestr-uchniv')),
          'komisiia': S.fig('vlasnyky-scans/medali-1786-1.webp', 'Рукописний лист про роздачу медалей', 'Лист префекта Бонарського про медалі, 1786 рік', S.B.url('1786-medali-u-dubrovytskii-shkoli')),
          'xix': S.fig('vlasnyky-scans/pokhvala-1830-1.webp', 'Похвальний лист із печаткою школи', 'Похвальний лист Михайлові Тараєвичу з підписами вчителів, 1830 рік', S.B.url('1830-pokhvala-uchnevi'))}
    zm = '<nav class="p-zm" aria-label="На цій сторінці"><ol>%s</ol></nav>' % ''.join('<li><a href="#%s">%s</a></li>' % (k, esc(h)) for k, h, _ in SHKOLA)
    ch = ''
    for n, (k, h, L) in enumerate(SHKOLA):
        ch += '<article class="p-sk" id="%s"><h2>%s</h2><div class="p-tx">%s</div><div class="p-fs">%s%s</div></article>' % (k, esc(h), S.teksty(abz(L)), tsytata(k), FG.get(k, ''))
        if k == 'uroky': ch += S.vchyteli()
        if k == 'zhyttia': ch += '<div class="p-dmw">%s</div>' % S.dimy()
    body = '<section class="p-w p-skw"><div class="p-2 p-skp">%s<div class="p-tx">%s</div></div>%s%s</section>' % (zm, S.teksty(P[:1]), ch, S.filtr('shkola', 'piiary.html'))
    stor('piiary-shkola.html', 'Школа', 'Півтораста років хлопців учили тут латини, рахунків і красномовства. Є їхні оцінки, скарги, вірші й адреси.', body, 'Школа дубровицьких піарів, 1684–1831',
         'Чого вчили в піарській школі в Дубровиці, як жили учні, хто тут викладав, медалі Едукаційної комісії, бібліотека, відомі вихованці.')


def uchni():
    Zp = U.zapysy(S.uchni_dani()); nr = sum(len(z[3]) for z in Zp); AB = []
    li = ''
    for pr, im, pl, zz in Zp:
        b = pr[0].upper()
        if b not in AB: AB.append(b); li += '<li class="a" id="l-%d" aria-hidden="true">%s</li>' % (ord(b), b)
        gr = ' '.join(sorted({z[5] for z in zz})); vd = U.VIDOMI.get('%s %s' % (pr, im), '')
        rz = ''
        for z in zz:
            oc = '<span class="o">%s</span>' % esc(z[9].strip()) if z[9] else ''
            t = z[6] + ('' if z[6][-1] in '.»' else '.')
            rz += '<p><time>%s</time><span>%s <a href="%s">%s</a>%s</span></p>' % (esc(z[3]), esc(t), adr(z[7]), esc(z[8][:1].upper() + z[8][1:]), oc)
        li += '<li data-g="%s" data-p="%s"><h3>%s%s</h3><div>%s%s</div></li>' % (gr, esc(' '.join(pl)), esc(pr), ' <span>%s</span>' % esc(im) if im else '', rz, '<p><time></time><span>%s.</span></p>' % esc(vd) if vd else '')
    kn = '<button type="button" data-g="" aria-pressed="true">Усі <i>%d</i></button>' % len(Zp) + ''.join('<button type="button" data-g="%s" aria-pressed="false">%s <i>%d</i></button>' % (k, esc(t), sum(k in {z[5] for z in q[3]} for q in Zp)) for k, t in U.GRUPY)
    ab = ''.join('<a href="#l-%d">%s</a>' % (ord(b), b) for b in AB)
    body = '''<section class="p-w p-us" id="spysok"><div class="p-us-b"><div><label for="uQ">Прізвище, ім’я або місце</label><input id="uQ" type="search" autocomplete="off" placeholder="Мошинський або Moszyński"></div><div role="group" aria-label="Коли вчилися" id="uG">%s</div><nav aria-label="Літери" id="uA">%s</nav><output id="uN">%d імен</output></div><ul id="uL">%s</ul><p id="u0" hidden>Такого імені в записах немає.</p>
<div class="p-tx p-us-n"><h2>Звідки ці імена</h2><p>Найбільше імен дають [[1]] і [[2]]. Решту виписано зі спогадів, листів, газет і друкованих календариків. Повних списків за інші роки не збереглося або їх ще не знайдено: 1803 року в школі було 140 учнів, а поіменно ми знаємо одиниці.</p><p>Коли те саме ім’я трапляється в кількох паперах, записи зведено разом. Чи це завжди одна людина, папери не кажуть. Прізвища подано так, як їх читаємо в оригіналі; де читання непевне, стоїть [?].</p></div></section>''' % (kn, ab, len(Zp), li)
    body = body.replace('[[1]]', '<a href="%s">реєстр 1798 року</a>' % S.B.url('1798-reiestr-uchniv')).replace('[[2]]', '<a href="%s">рапорт 1807 року</a>' % S.B.url('1807-shkola-74-uchni'))
    stor('piiary-uchni.html', 'Учні за абеткою', 'Усі, про кого в наших паперах сказано, що вони вчилися в дубровицьких піарів: %d імен від 1699 до 1830 року. Для 1807 року є й оцінки.' % len(Zp), body, 'Учні дубровицьких піарів: %d імен' % len(Zp),
         'Повний список учнів піарської школи в Дубровиці за реєстром 1798 року, рапортом 1807-го, газетами, листами й спогадами: імена, вік, класи, оцінки, де жили.')
    return len(Zp), nr


def liudy():
    stor('piiary-liudy.html', 'Люди', 'Ректори, ченці, органіст, кухарі й садівники. Поіменно, з віком і платнею.', S.liudy(), 'Ректори й ченці дубровицького монастиря піарів', 'Ректори дубровицьких піарів від 1682 до 1832 року, 53 ченці 1796–1807 років, слуги монастиря й костелу, ченці, які померли в Дубровиці.')


def monastyr():
    stor('piiary-monastyr.html', 'Монастир і&nbsp;костел', 'Від дерев’яної каплиці 1681 року до мурованого костелу, оранжереї та льодовні.', S.monastyr(), 'Монастир і костел дубровицьких піарів', 'Заснування дубровицької колегії піарів 1681 року, опис монастиря 1690 року з планом, пожежа 1706 року, мурований костел, оранжерея.')


def zemli():
    stor('piiary-zemli.html', 'Землі й&nbsp;села', 'Де проходила межа, скільки коштував Стрільськ і куди тікали селяни.', S.zemli(), 'Землі й села дубровицьких піарів', 'Сім межових каменів у Дубровиці, копці, цегельня, Стрільськ, Глушиця, Клесів і Карпилівка, борги й суди піарів.')


def kinets():
    stor('piiary-kinets.html', 'Закриття', 'Обшук, суд, опис майна й те, що сталося з ченцями та будівлями далі.', S.kinets(), 'Як закрили монастир піарів у Дубровиці, 1831–1832', 'Повстання 1831 року в дубровицькому монастирі, вирок трьом піарам, конфіскація, доля ченців і монастирських будівель.')
