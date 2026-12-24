"""Сторінка «Піари в Дубровиці» (piiary.html): історія, хроніка, школа, люди, землі, кінець, усі документи.
Тексти розділів: piiary_zmist.py. Стилі piiary.css, скрипт piiary.js. Викликає vlasnyky_rozdil.py.
PI — документи про піарів: вони живуть тут, а не в розділі «Князі й власники»."""
import json, re
import akt_paralel as par
import piiary_zmist as Z

GRUPY = [
    ('khronika', 'Хроніка', ['1702-viina-ochyma-piiariv', '1706-pozhezha-kolehii-piiariv', '1709-khronika-piiariv', '1710-otets-mavrykii', '1711-petro-i-u-dubrovytsi', '1703-dubrovytski-piiary']),
    ('monastyr', 'Монастир', ['1693-dohovir-z-piiaramy', '1730-lyst-rektora-piiariv', '1746-syn-piiar-u-dubrovytsi', '1807-meshkantsi-monastyria', '1809-metryka-ne-znaidena', '1823-tablytsia-monastyria', '1827-kolehiia-piiariv', '1829-raport-rektora-kulikovskoho']),
    ('shkola', 'Школа', ['1798-vizytatsiia-shkoly', '1798-reiestr-uchniv', '1807-shkola-74-uchni', '1822-vykhovanets-dubrovytskykh-shkil', '1807-berezhnytskyi-kostel', '1824-berezhnytska-shkola', '1825-stepanska-shkola', '1825-kazymyrska-shkola', '1825-chomu-nema-shkoly-u-volodymyrtsi']),
    ('zemli', 'Землі й борги', ['1774-piiary-proty-brzhostovskykh', '1790-piiary-i-vtikachi', '1790-mezhi-zemel-piiariv', '1833-borh-za-strilsk', '1852-hroshi-piiariv-na-kahali']),
    ('kinets', 'Закриття і костел', ['1832-sud-nad-piiaramy', '1838-prokhannia-plebana', '1844-zaslannia-ksondza-kobylinskoho', '1844-opys-rechei-ksondza', '1844-lyst-z-permi']),
]
PI = {i for _, _, L in GRUPY for i in L}

NAV = [('roky', 'Роки'), ('istoriia', 'Історія'), ('khronika', 'Хроніка'), ('shkola', 'Школа'), ('liudy', 'Люди'), ('zemli', 'Землі'), ('kinets', 'Закриття'), ('dokumenty', 'Документи')]

ROKY = [
    ('1681', 'Ян Кароль Дольський і Єлизавета з Остророгів засновують у Дубровиці колегію і школу.', None),
    ('1693', 'У Дубровиці підписують договір про другий монастир, у Любешеві.', '1693-dohovir-z-piiaramy'),
    ('1706', 'Під час шведської війни згоріли колегія, костел, школа й книги.', '1706-pozhezha-kolehii-piiariv'),
    ('1709', 'Ченці зводять нову колегію і піднімають на дзвіницю три дзвони.', '1709-khronika-piiariv'),
    ('1711', 'У дворі біля костелу зупиняється Петро I.', '1711-petro-i-u-dubrovytsi'),
    ('1726', 'Піари беруть і католицьку парафію міста.', None),
    ('1740', 'Збудовано мурований костел і колегію; освячено костел 1742 року.', None),
    ('1776', 'Монастирську землю в місті позначають сімома каменями.', '1790-mezhi-zemel-piiariv'),
    ('1779', 'Піари купують Стрільськ та інші села у вічну власність.', '1833-borh-za-strilsk'),
    ('1798', 'У школі 115 учнів. Провінціал шість днів слухає уроки.', '1798-vizytatsiia-shkoly'),
    ('1807', 'Дерев’яна школа з дзвоником на даху, 74 учні.', '1807-shkola-74-uchni'),
    ('1823', 'Школа вже мурована.', '1823-tablytsia-monastyria'),
    ('1831', 'У монастирі шиють мундири для повстанців. Генерал Гельвіг проводить обшук.', '1832-sud-nad-piiaramy'),
    ('1832', 'Монастир скасовано, села забирає держава. Костел стає парафіяльним.', '1838-prokhannia-plebana'),
    ('1844', 'Настоятеля костелу Францішека Кобилінського висилають до Пермі.', '1844-zaslannia-ksondza-kobylinskoho'),
]

# епізоди хроніки: (сторінка рукопису, дата, назва, цитата з перекладу, документ)
EPIZODY = [
    (7, '1706', 'Попередження', 'Отець Андрій від Святого Хреста, заступник настоятеля, не повірив попередженню Бобровницького. Він сказав: «Не був би я Гнєвошем, якби таке мало статися».', '1706-pozhezha-kolehii-piiariv'),
    (14, '8 вересня 1709', 'Полон князя', '8 вересня цього року наповнило серця ченців тяжким болем. Нашого фундатора, найяснішого князя Михайла Корибута Вишневецького, виманили в дорогу підступними листами пана Потія.', '1709-khronika-piiariv'),
    (16, '28 лютого 1710', 'Затемнення сонця', 'сім частин сонця потемніли. Що віщувало це згасання великого світила, видно з наслідків нам, які серед тіней лиха прагнемо світла миру.', '1709-khronika-piiariv'),
    (22, 'червень 1710', 'Блискавка біля борті', 'Тож один несправедливий претендент присягнув, що борть його, і додав: «Хай мене вдарить грім, якщо я кажу неправду».', '1710-otets-mavrykii'),
    (28, 'літо 1710', 'Утеча отця Маврикія', 'Пташка вилетіла й знайшла гніздо в отців василіян у Мильцях.', '1710-otets-mavrykii'),
    (32, '3 квітня 1711', 'Петро I', 'Усе місто вийшло назустріч і на самому в’їзді з найнижчим поклоном вітало величність. Вона їхала не в тріумфальній колісниці, а в найпростішій теліжці.', '1711-petro-i-u-dubrovytsi'),
    (34, '21 квітня 1711', 'Шереметєв на ринку', 'Він оглядав хліб, який там продавали, роздав милостиню вбогим, купив бублики й прості ложки, шукав огірків, але його слуги вже взяли їх у колегії.', '1711-petro-i-u-dubrovytsi'),
    (38, '20 і 21 травня 1711', 'Град', '20 і 21 травня велика буря принесла в околиці Дубровиці блискавиці, грім, громові удари і град завбільшки з куряче яйце.', '1711-petro-i-u-dubrovytsi'),
]
CHASTYNY = [('1702-viina-ochyma-piiariv', '1–6'), ('1706-pozhezha-kolehii-piiariv', '7–10'), ('1709-khronika-piiariv', '11–19'), ('1710-otets-mavrykii', '20–28'), ('1711-petro-i-u-dubrovytsi', '29–40')]

UCHNI = [('1688', 30, None), ('1735', 120, None), ('1798', 115, '1798-reiestr-uchniv'), ('1807', 74, '1807-shkola-74-uchni'), ('1823', 80, '1823-tablytsia-monastyria'), ('1827', 30, '1827-kolehiia-piiariv'), ('1829', 40, '1829-raport-rektora-kulikovskoho')]
SELA = [('Стрільськ', 120), ('Глушиця', 110), ('Клесів', 47), ('Руденка', 3)]

R = B = None
esc = lambda s: R.esc(s)


def fig(src, alt, cap, u='', cls='', lazy=True):
    im = R.img(src, alt, lazy=lazy) if not src.startswith('http') else '<img src="%s" alt="%s" loading="lazy" decoding="async">' % (src, esc(alt))
    return '<figure class="p-f%s">%s<figcaption>%s</figcaption></figure>' % (cls and ' ' + cls, '<a href="%s">%s</a>' % (u, im) if u else im, B.links(cap))


def chastyna(h):
    return next(ps for t, ps in Z.PIIARY['parts'] if t == h)


def teksty(ps):
    return ''.join('<p>%s</p>' % B.links(a) for p in ps if isinstance(p, str) for a in R.abzatsy(p, 720))


def kartky(ids, cls=''):
    """Ряд документів великими аркушами."""
    return '<ul class="p-dk%s">%s</ul>' % (cls and ' ' + cls, ''.join('<li><a href="%s">%s<time>%s</time><b>%s</b></a></li>' % (B.url(i), R.arkush(i), esc(R.data(i)), esc(R.nazva(i))) for i in ids))


def rozd(h, body, figs, ids=(), h3=True, mir=False):
    return '<article class="p-ch%s"><h3>%s</h3><div class="p-tx">%s</div><div class="p-fs">%s</div>%s</article>' % (' p-ch--m' if mir else '', esc(h), body, figs, kartky(ids) if ids else '')


def uchni_dani():
    """[[рік, ім’я, підпис], …] з реєстру 1798 року й рапорту 1807-го."""
    out = []; misce = ''
    for t in par.blocks(B.BY['1798-reiestr-uchniv']['translation']):
        if t['c'] == 'ak-ptitle': misce = t['t']; continue
        for n, im, v, k in re.findall(r'(\d+)\. ([^,;]+), (\d+) (?:років|роки|рік), (\d) клас', t['t']):
            out.append([1798, im, '%s років, %s клас. %s' % (v, k, pomeshkannia(misce, int(n)))])
    for t in par.blocks(B.BY['1807-shkola-74-uchni']['translation']):
        if t['c'] == 'ak-ptitle': misce = t['t']; continue
        m = re.match(r'(\d+)\. ([^,]+), син ([^,]+), ([^,]+), (\d+) рок', t['t'])
        if m: out.append([1807, m.group(2), '%s років, %s. Син %s, %s' % (m.group(5), misce[:1].lower() + misce[1:], m.group(3), m.group(4))])
    return out


def pomeshkannia(s, n):
    if 'конвікті' in s: return 'Жив у пансіоні при монастирі'
    if '24–27' in s: return 'Жив у монастирі' if 24 <= n <= 27 else 'Під наглядом префекта'
    s = re.sub(r', (директор|під наглядом).*', '', s)
    return 'Жив ' + s[:1].lower() + s[1:]


def meshkantsi():
    out = ''
    for t in par.blocks(B.BY['1807-meshkantsi-monastyria']['translation']):
        m = re.match(r'\d+\. ([^,.]+(?:, [^.]+)?)\. (\d+) (?:років|роки|рік)', t['t'])
        if not m: continue
        im, _, rol = m.group(1).partition(', ')
        if not rol: rol = 'клірик' if 'клірик' in t['t'] else 'брат-мирянин' if 'мирянин' in t['t'] else 'священник'
        out += '<li><b>%s</b><span>%s, %s</span></li>' % (esc(im), esc(rol), m.group(2))
    return '<ol class="p-ms">%s</ol>' % out


def yakir(i, q):
    """Адреса абзацу перекладу, з якого взято цитату."""
    for n, t in enumerate(par.blocks(B.BY[i]['translation'])):
        if q in t['t'] or q[:1].upper() + q[1:] in t['t']: return '%s#uk-%d' % (B.url(i), n + 1)
    raise SystemExit('цитати немає в перекладі: %s: %s' % (i, q[:60]))


def khronika():
    kn = im = ct = ''
    for k, (s, dt, h, q, i) in enumerate(EPIZODY):
        on = 'true' if k == 0 else 'false'
        kn += '<li><button type="button" id="ke%d" role="tab" aria-selected="%s" aria-controls="kp%d"%s><span>%s</span><b>%s</b></button></li>' % (k, on, k, '' if k == 0 else ' tabindex="-1"', esc(dt), esc(h))
        f = 'vlasnyky-scans/piiary-khronika-%02d.webp' % s
        ct += '<div class="p-kp" id="kp%d" role="tabpanel" aria-labelledby="ke%d"%s><figure><a href="%s">%s</a><figcaption>Сторінка %d рукопису</figcaption></figure><blockquote><p>%s</p><a href="%s">Читати далі</a></blockquote></div>' % (
            k, k, '' if k == 0 else ' hidden', B.url(i), R.img(f, 'Рукописна сторінка латинської хроніки'), s, esc(q), yakir(i, q))
    ch = ''.join('<li><a href="%s"><span>Сторінки %s</span><b>%s</b><i>%s</i></a></li>' % (B.url(i), p, esc(R.nazva(i)), esc(R.data(i))) for i, p in CHASTYNY)
    return '''<section class="p-kh" id="khronika" aria-labelledby="h-kh"><div class="p-w"><div class="p-kh-h"><h2 id="h-kh">Хроніка колегії</h2><p>Від 1700 до 1711 року один із ченців, найімовірніше отець Феліціян від святого Петра, записував латиною, що діялося в країні, у місті й у самому монастирі. Копія його рукопису лежить у Національній бібліотеці у Варшаві. Усі сорок сторінок тут прочитано й перекладено повністю.</p></div>
<div class="p-ke" id="pKe"><ol role="tablist" aria-label="Записи хроніки" aria-orientation="vertical">%s</ol><div class="p-kv">%s</div></div>
<h3>Уся хроніка за частинами</h3><ol class="p-kc">%s</ol></div></section>''' % (kn, ct, ch)


def shkola():
    mx = max(n for _, n, _ in UCHNI)
    st = ''.join('<li style="--n:%.3f"><b>%d</b><i></i>%s</li>' % (n / mx, n, '<a href="%s">%s</a>' % (B.url(i), y) if i else '<span>%s</span>' % y) for y, n, i in UCHNI)
    U = uchni_dani(); n98 = sum(x[0] == 1798 for x in U); n07 = len(U) - n98
    ls = ''.join('<li data-y="%d"><b>%s</b><span>%s</span></li>' % (y, esc(a), esc(b)) for y, a, b in U)
    ps = [p for p in chastyna('Школа') if isinstance(p, str)]
    return '''<section class="p-sh" id="shkola" aria-labelledby="h-sh"><div class="p-w"><div class="p-2"><h2 id="h-sh">Школа</h2><div class="p-tx">%s</div></div>
<figure class="p-gr"><figcaption>Скільки було учнів</figcaption><ol>%s</ol></figure>
<div class="p-uc" id="pUc"><div class="p-uc-h"><h3>Знайти учня</h3><p>Імена з <a href="%s">реєстру 1798 року</a> і <a href="%s">рапорту 1807 року</a>.</p><label for="pUq">Прізвище або ім’я</label><input id="pUq" type="search" autocomplete="off" placeholder="Наприклад, Мошинський"><div role="group" aria-label="Рік"><button type="button" data-y="" aria-pressed="true">Обидва роки</button><button type="button" data-y="1798" aria-pressed="false">1798, %d</button><button type="button" data-y="1807" aria-pressed="false">1807, %d</button></div><output id="pUn">%d імен</output></div><ul id="pUl" tabindex="0" aria-label="Учні">%s</ul></div>
<div class="p-sh-b"><div class="p-tx">%s</div><div class="p-fs">%s%s</div></div>
%s</div></section>''' % (
        teksty(ps[:2]), st, B.url('1798-reiestr-uchniv'), B.url('1807-shkola-74-uchni'), n98, n07, len(U), ls, teksty(ps[2:]),
        fig('vlasnyky-scans/uch-1.webp', 'Рукописна таблиця з іменами учнів і оцінками', 'Реєстр учнів, 1798 рік', B.url('1798-reiestr-uchniv')),
        fig('vlasnyky-scans/shk1807-1.webp', 'Блакитна обкладинка рапорту про школу', 'Обкладинка рапорту про школу, 1807 рік', B.url('1807-shkola-74-uchni')),
        kartky([i for g, _, L in GRUPY if g == 'shkola' for i in L]))


def liudy():
    ps = [p for p in chastyna('Ректори') if isinstance(p, str)]
    return '''<section class="p-lu" id="liudy" aria-labelledby="h-lu"><div class="p-w"><div class="p-2"><h2 id="h-lu">Люди</h2><div class="p-tx"><p>%s</p></div></div>
<div class="p-lu-g"><div><h3>Ректори</h3>%s</div>%s</div>
<div class="p-lu-m"><div class="p-tx"><h3>Монастир на початку 1807 року</h3>%s</div>%s</div></div></section>''' % (
        B.links(ps[0]), Z.rektory(B.url), '<div class="p-po">' + fig('https://i.imgur.com/DRaB4CW.jpeg', 'Портрет священника з книжкою', 'Мацей Купсць. 1807 року префект школи, 1809-го ректор', cls='p-f--po') + fig('https://i.imgur.com/xUe22Gn.jpeg', 'Портрет священника в темному вбранні й шапочці', 'Константи Якуцевич, провінціал ордену. 1798 року шість днів слухав уроки в дубровицькій школі', cls='p-f--po') + '<p>Обидва портрети колись висіли в дубровицькому костелі.</p></div>', teksty(ps[1:]), meshkantsi())


def zemli():
    mx = max(n for _, n in SELA)
    s = ''.join('<li style="--n:%.3f"><b>%s</b><i></i><span>%d</span></li>' % (n / mx, t, n) for t, n in SELA)
    K = 'Земля за містом: копці й цегельня'; S = 'Стрільськ, Глушиця та інші села'
    return '''<section class="p-se" id="zemli" aria-labelledby="h-ze"><div class="p-w"><h2 id="h-ze">Землі й села</h2>%s%s%s</div></section>''' % (
        rozd('Земля в місті: сім каменів', teksty(chastyna('Земля в місті: сім каменів')), fig('vlasnyky-scans/mezhi-1.webp', 'Аркуш опису меж із червоним заголовком', 'Опис монастирських меж', B.url('1790-mezhi-zemel-piiariv'))),
        rozd(K, teksty(chastyna(K)), fig('vlasnyky-scans/mezhi-3.webp', 'Аркуш опису меж монастирської землі', 'Продовження опису меж', B.url('1790-mezhi-zemel-piiariv')), mir=True),
        rozd(S, teksty(chastyna(S)), '<figure class="p-f p-dv"><figcaption>Скільки димів було в піарських селах 1827 року. Дим — одна господарська садиба.</figcaption><ol>%s</ol></figure>' % s + fig('vlasnyky-scans/likv-1.webp', 'Розгорнута судова справа', 'Справа про борги за Стрільськ, 1833 рік', B.url('1833-borh-za-strilsk')), ['1774-piiary-proty-brzhostovskykh', '1790-piiary-i-vtikachi', '1790-mezhi-zemel-piiariv', '1833-borh-za-strilsk']))


def kinets():
    ps = [p for p in chastyna('Повстання 1831 року і закриття') if isinstance(p, str)]
    k = next(n for n, p in enumerate(ps) if p.startswith('Костел став'))
    return '''<section class="p-se p-ki" id="kinets" aria-labelledby="h-ki"><div class="p-w"><h2 id="h-ki">Закриття</h2>%s%s</div></section>''' % (
        rozd('Повстання 1831 року', teksty(ps[:k]), fig('vlasnyky-scans/sud1832-1.webp', 'Рукописний вирок церковного суду', 'Вирок трьом піарам, 1832 рік', B.url('1832-sud-nad-piiaramy')), ['1832-sud-nad-piiaramy', '1852-hroshi-piiariv-na-kahali']),
        rozd('Костел після піарів', teksty(ps[k:]), fig('vlasnyky-scans/kob-30r.webp', 'Перша сторінка опису речей ксьондза', 'Опис речей Кобилінського, 1844 рік', B.url('1844-opys-rechei-ksondza')), ['1838-prokhannia-plebana', '1844-zaslannia-ksondza-kobylinskoho', '1844-opys-rechei-ksondza', '1844-lyst-z-permi'], mir=True))


def korotko(s, n=170):
    p = R.rechennia(s, n)
    return p if p[-1] in '.!?»' else p.rsplit(' ', 1)[0].rstrip(' ,;:—') + '…'


def dokumenty():
    n = len(PI)
    b = '<button type="button" data-g="" aria-pressed="true">Усі <i>%d</i></button>' % n + ''.join('<button type="button" data-g="%s" aria-pressed="false">%s <i>%d</i></button>' % (g, esc(t), len(L)) for g, t, L in GRUPY)
    gr = {i: g for g, _, L in GRUPY for i in L}
    li = ''
    for i in sorted(PI, key=lambda i: B.BY[i]['sort']):
        s = B.plain(B.BY[i]['summary'])
        li += '<li data-g="%s"><a href="%s">%s<span><time>%s</time><b>%s</b><em>%s</em></span></a></li>' % (gr[i], B.url(i), R.arkush(i), esc(R.data(i)), esc(R.nazva(i)), esc(korotko(s)))
    return '''<section class="p-do" id="dokumenty" aria-labelledby="h-do"><div class="p-w"><h2 id="h-do">Документи</h2><div class="p-do-b"><div role="group" aria-label="Тема" id="pDg">%s</div><label for="pDq">Шукати в назвах і описах</label><input id="pDq" type="search" autocomplete="off" placeholder="Ім’я, місце або рік"></div><ul class="p-dl" id="pDl">%s</ul><p id="pD0" hidden>За цими словами документів немає.</p><button type="button" id="pDv" hidden>Показати всі, %d</button></div></section>''' % (b, li, n)


def storinka(r, b):
    global R, B
    R, B = r, b
    miss = PI - set(B.BY)
    if miss: raise SystemExit('немає документів: %s' % miss)
    P = Z.PIIARY; pro = [p for p in chastyna('Хто такі піари') if isinstance(p, str)]
    hero = '''<header class="p-h"><div class="p-h-i"><img src="https://i.imgur.com/dHKnHPp.jpeg" width="2547" height="1536" alt="Костел усередині: білі стіни з ліпниною, золочені вівтарі, над бічним вівтарем золотий знак ордену" fetchpriority="high" decoding="async"><a class="p-zn" href="#znak"><span>Знак піарів над вівтарем</span></a></div>
<div class="p-h-t"><nav class="p-cr" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span><span aria-current="page">Піари</span></nav><h1>Піари <br>в&nbsp;Дубровиці</h1><p>%s</p></div></header>
<nav class="p-n" aria-label="Розділи сторінки"><ol data-hscroll>%s</ol></nav>''' % (
        esc(P['lede']), ''.join('<li><a href="#%s">%s</a></li>' % x for x in NAV))
    roky = ''.join('<li><b>%s</b><p>%s</p></li>' % (y, '<a href="%s">%s</a>' % (B.url(i), esc(t)) if i else esc(t)) for y, t, i in ROKY)
    ist = rozd('Заснування', teksty(chastyna('Заснування, 1681–1693')), fig('vlasnyky-scans/szk-1.webp', 'Рукописний аркуш з описом школи та її фундушу', 'Опис школи й фундушу, 1798 рік', B.url('1798-vizytatsiia-shkoly'))) \
        + rozd('Пожежа й відбудова', teksty(chastyna('Пожежа 1706 року й відбудова')), fig('vlasnyky-scans/piiary-khronika-07.webp', 'Сторінка латинського рукопису із заголовком Anno Domini 1706', 'Запис про пожежу в хроніці колегії', B.url('1706-pozhezha-kolehii-piiariv')), mir=True) \
        + rozd('Мурований костел і монастир', teksty(chastyna('Мурований костел і монастир')), fig('https://i.imgur.com/Ru7uTkK.jpeg', 'Білий двовежовий костел із черепичним дахом', 'Костел Івана Хрестителя сьогодні', 'architecture.html') + fig('vlasnyky-scans/szyrma-1.webp', 'Рукописний лист', 'Лист про молодого піара Павла Ширму', B.url('1746-syn-piiar-u-dubrovytsi')), ['1730-lyst-rektora-piiariv', '1746-syn-piiar-u-dubrovytsi', '1823-tablytsia-monastyria', '1827-kolehiia-piiariv', '1829-raport-rektora-kulikovskoho'])
    body = '''<section class="p-in p-w"><div class="p-tx">%s</div><figure class="p-pe" id="znak"><img src="https://i.imgur.com/lkab4i5.jpeg" width="2000" height="2000" alt="Металева печатка з ручкою і її відбиток у темному воску" loading="lazy" decoding="async"><figcaption>Печатка дубровицької колегії та її відбиток. Посередині знак ордену: літери імені Марія під короною і грецьке скорочення «Матір Божа». Такий самий відбиток стоїть на <a href="%s">рапорті 1807 року</a>.</figcaption></figure></section>
<section class="p-ro" id="roky" aria-labelledby="h-ro"><div class="p-w"><h2 id="h-ro">Роки</h2><ol>%s</ol></div></section>
<section class="p-se" id="istoriia" aria-labelledby="h-is"><div class="p-w"><h2 id="h-is">Історія</h2>%s</div></section>
%s%s%s%s%s%s
<section class="p-w p-dz" aria-labelledby="h-dz"><h2 id="h-dz">Джерела</h2><ul>%s</ul></section>
<nav class="p-w p-da" aria-label="Що дивитися далі"><a href="architecture.html">%s<span><b>Костел Івана Хрестителя</b>Архітектура, 3D-модель, вівтарі</span></a><a href="inventar-1780.html#kameni">%s<span><b>Сім каменів 1776 року</b>Де стояли й що на них вирізьблено</span></a></nav>''' % (
        teksty(pro), B.url('1807-meshkantsi-monastyria'), roky, ist, khronika(), shkola(), liudy(), zemli(), kinets(), dokumenty(),
        ''.join('<li>%s</li>' % B.links(s) for s in P['src']), R.img('kostel-land-day.webp', ''), R.img(R.M.vyriz('kameni'), ''))
    R.page('piiary.html', P['title'], P['desc'], body, hero, og='https://i.imgur.com/dHKnHPp.jpeg')
    f = open('piiary.html', encoding='utf-8').read()
    f = f.replace('<main class="vr">', '<main class="vr p">').replace('</head>', '    <link rel="stylesheet" href="piiary.css?v=1">\n</head>', 1).replace('<body class="vr-body">', '<body class="vr-body p-body">').replace('</body>', '<script src="piiary.js?v=1"></script>\n</body>')
    open('piiary.html', 'w', encoding='utf-8').write(f)
