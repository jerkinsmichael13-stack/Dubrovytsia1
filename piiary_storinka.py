"""Сторінка «Піари в Дубровиці» (piiary.html): історія, хроніка, школа, люди, землі, кінець, усі документи.
Тексти розділів: piiary_zmist.py. Стилі piiary.css, скрипт piiary.js. Викликає vlasnyky_rozdil.py.
PI — документи про піарів: вони живуть тут, а не в розділі «Князі й власники»."""
import json, re
import akt_paralel as par
import piiary_zmist as Z
import khronika_tekst as kh

KH = kh.ID

GRUPY = [
    ('khronika', 'Хроніка', ['1700-khronika-dubrovytskykh-piiariv', '1703-dubrovytski-piiary', '1684-liubeshivska-khronika']),
    ('monastyr', 'Монастир', ['1692-kapituly-pro-dubrovytsiu', '1693-dohovir-z-piiaramy', '1705-statut-piiariv', '1726-lysty-rektora-kalinskoho', '1730-lyst-rektora-piiariv', '1746-syn-piiar-u-dubrovytsi', '1758-rektor-piiariv-u-berdychevi', '1763-kniaz-poslushnyk-prodaie-maietky', '1768-nekrolohy-dubrovytskykh-piiariv', '1775-nekrolohy-liubeshivskykh-piiariv', '1812-zhyttiepysy-piiariv', '1807-meshkantsi-monastyria', '1809-metryka-ne-znaidena', '1823-tablytsia-monastyria', '1823-spysok-chentsiv', '1827-kolehiia-piiariv', '1829-raport-rektora-kulikovskoho']),
    ('tvory', 'Твори піарів', ['1685-plach-za-fundatorkoiu', '1699-yabluko-krasnomovstva', '1725-poema-dubrovytskykh-piariv', '1725-orel-volodar', '1736-na-smert-anny-ohinskoi', '1736-triumf-vid-liubeshivskykh-piariv', '1743-vesillia-ohinskoi-i-brzhostovskoho', '1764-oda-korolevi', '1764-oda-pidkantsleru', '1771-oda-yepyskopovi-turskomu']),
    ('shkola', 'Школа', ['1739-papa-pro-shkoly-piiariv', '1764-kurs-narbutta', '1783-holembiovskyi-u-shkoli-piiariv', '1784-lyst-bonarskoho', '1784-lysty-provintsialiv-piiariv', '1784-instruktsiia-vizytatoru', '1786-medali-u-dubrovytskii-shkoli', '1786-medali-v-liubeshevi', '1786-vizytator-i-dubrovytsia', '1787-lysty-vizytatora-erdmana', '1788-syn-kashteliana-shchytta', '1788-lysty-khlebovskoho', '1791-lyst-pashkevycha', '1798-vizytatsiia-shkoly', '1798-reiestr-uchniv', '1803-vizyta-liubeshivskykh-shkil', '1822-tvardovskyi-pro-liubeshiv', '1803-vidomist-pro-shkolu', '1807-shkola-74-uchni', '1816-posluzhnyi-dovhirda', '1819-shkola-i-boreiko', '1822-vykhovanets-dubrovytskykh-shkil', '1830-pokhvala-uchnevi', '1799-berezhnytskyi-kostel-opys', '1807-berezhnytskyi-kostel', '1824-berezhnytska-shkola', '1825-stepanska-shkola', '1825-kazymyrska-shkola', '1825-chomu-nema-shkoly-u-volodymyrtsi']),
    ('zemli', 'Землі й борги', ['1774-piiary-proty-brzhostovskykh', '1790-piiary-i-vtikachi', '1790-mezhi-zemel-piiariv', '1819-piiary-i-kashovski', '1833-borh-za-strilsk', '1852-hroshi-piiariv-na-kahali']),
    ('kinets', 'Закриття і костел', ['1831-dopyt-piiara-tatura', '1832-sud-nad-piiaramy', '1838-prokhannia-plebana', '1844-zaslannia-ksondza-kobylinskoho', '1844-opys-rechei-ksondza', '1844-lyst-z-permi']),
]
PI = {i for _, _, L in GRUPY for i in L}

NAV = [('khronika', 'Хроніка'), ('shkola', 'Школа'), ('istoriia', 'Монастир і костел'), ('liudy', 'Люди'), ('zemli', 'Землі'), ('kinets', 'Закриття'), ('dokumenty', 'Документи')]

ROKY = [('1681', 'засновано колегію'), ('1706', 'пожежа'), ('1711', 'приїзд Петра I'), ('1742', 'освячено мурований костел'), ('1798', 'у школі 127 учнів'), ('1831', 'обшук після повстання'), ('1832', 'монастир скасовано')]

# записи хроніки: (сторінка рукопису, дата, назва, пояснення, цитата з перекладу, документ, що видно на скані)
EPIZODY = [
    (7, '1706', 'Пожежа', 'Ротмістр Бобровницький мав наказ спалити місто і заздалегідь попередив ченців.', 'він пропонував солдатів, щоб розкидати найближчі будівлі. Йому не повірили, порадою знехтували, і настала руїна.', KH),
    (13, '1709', 'Утікач на краденому коні', 'Брат Даміан розпродав збіжжя, огірки й капусту колегії, а тоді зник.', 'Коли всі звичайної нічної пори спали, він один не спав, бо збирався в дорогу. І дорога була швидка, адже їхав він на коні, украденому в колегії.', KH),
    (14, '8 вересня 1709', 'Полон князя', 'Власника Дубровиці, князя Михайла Вишневецького, заманили в пастку.', 'Нашого фундатора, найяснішого князя Михайла Корибута Вишневецького, виманили в дорогу підступними листами пана Потія. У маєтку Скоморохи, за милю від містечка Сокаля, його перехопили московити.', KH),
    (16, '28 лютого 1710', 'Затемнення сонця', 'Хроніст побачив у ньому лиху прикмету, а хтось інший дописав збоку: «Неуцтво того часу».', 'сталося затемнення сонця: сім частин сонця потемніли. Що віщувало це згасання великого світила, ми бачимо з наслідків: серед тіней лиха ми прагнемо світла миру.', KH),
    (22, 'червень 1710', 'Блискавка', 'Селяни зі Стрільська сперечалися за дерево з дикими бджолами.', 'Тож один несправедливий претендент присягнув, що борть його, і додав: «Хай мене вдарить грім, якщо я кажу неправду».', KH, 'Невдовзі він із сином оглядав бджіл, і в обох ударила блискавка.'),
    (28, 'літо 1710', 'Утеча отця Маврикія', 'Ченця, який бився й пив, закували й замкнули в льоху. Він зламав кайдани, повісив їх на дереві в саду й утік.', 'Пташка вилетіла й знайшла гніздо в отців василіян у Мильцях. Після стількох злочинів він сказав, що постраждав невинно, і йому повірили.', KH),
    (28, '13 липня 1710', 'Слюсар у Горині', 'У спеку слюсар, який працював на колегію, пішов купатися й потонув.', 'Півтори години він пролежав на дні. Його витягли й повернули до життя, п’ять днів він ходив, приготувався, прийняв таїнства і спокійно спочив у Господі.', KH),
    (32, '3 квітня 1711', 'Петро I', 'Цар пробув у ченців дві години.', 'Він часто підходив до вікон і виглядав, часто хапав своїх слуг і жартував, часто пив пиво, яке ми принесли.', KH),
    (34, '21 квітня 1711', 'Шереметєв на ринку', 'Російський фельдмаршал переночував у місті, а вранці пішов на ринок.', 'Він оглядав хліб, який там продавали, роздав милостиню вбогим, купив бублики й прості ложки, шукав огірків, але його слуги вже взяли їх у колегії.', KH),
    (38, '20 і 21 травня 1711', 'Град', 'Буря пройшла від Любиковичів до Карпилівки.', '20 і 21 травня велика буря принесла в околиці Дубровиці блискавиці, грім, громові удари і град завбільшки з куряче яйце.', KH),
]
CHASTYNY = [('pochatok', '1–6'), ('pozhezha', '7–16'), ('zatemnennia', '16–28'), ('snih', '29–40')]  # перші розділи чотирьох частин і сторінки рукопису

UCHNI = [('1688', 30, None), ('1735', 120, None), ('1782', 50, None), ('1784', 121, None), ('1786', 121, None), ('1787', 107, None), ('1788', 112, None), ('1789', 106, None), ('1798', 127, '1798-vizytatsiia-shkoly'), ('1803', 140, '1803-vidomist-pro-shkolu'), ('1807', 74, '1807-shkola-74-uchni'), ('1823', 80, '1823-tablytsia-monastyria'), ('1827', 30, '1827-kolehiia-piiariv'), ('1829', 40, '1829-raport-rektora-kulikovskoho')]
DIM = [('pinska', 'Пінська вулиця'), ('volynska', 'Волинська вулиця'), ('pansion', 'Пансіон при монастирі'), ('skib', 'Дім пана Скібінського'), ('prefekt', 'Під наглядом префекта'), ('monastyr', 'Монастир')]
SELA = [('Стрільськ', 120), ('Глушиця', 110), ('Клесів', 47), ('Руденка', 3)]
# витрати батька на сина-піара, реєстр 1745–1753 років
RAKHUNOK = [('Лікареві', '80 злотих'), ('Сукно на вовчу шубу й рясу', '75 злотих'), ('Вино, віл і масло на свято обітів', '150 злотих'), ('Нова валізка, оббита шкірою', '12 злотих'), ('Капелюх', '8 злотих'), ('Хрестик із тасьмою', '5 злотих'), ('Бритви з Вільна', '2 злоті 16 грошів'), ('Рушничка, полагоджена', '4 злоті')]
# що нарахував візитатор у листопаді 1690 року
RIK1690 = [('Коні у стайні', '5'), ('Корови', '12'), ('Свині', '6'), ('Телята', '3'), ('Бочки з пивом у льоху', '5'), ('Великі образи святих', '23'), ('Портрети піарів', '20'), ('Меси, які ще мали відправити', '1081'), ('Гроші в касі', '785 злотих')]
# план монастиря: (№, x, y у частках зображення, напис, пояснення)
PLAN = [('1', 75, 120, 'Porta', 'Брама з боку міста.'), ('2', 60, 62, 'Hospitium', 'Кімната для гостей, біля самої брами.'), ('3', 172, 62, 'Cubiculum P. Provincialis', 'Келія для провінціала, коли він приїздив.'), ('4', 262, 72, 'P. Rectoris', 'Келія ректора.'), ('5', 372, 62, 'Oratorium', 'Молитовня. Хрестиком позначено вівтар.'),
        ('6', 500, 72, 'Bibliotheca', 'Бібліотека.'), ('7', 500, 144, 'Vestiarium', 'Комора для одягу й білизни.'), ('8', 500, 214, 'Dispensa', 'Комора для їжі.'), ('9', 500, 342, 'Coquina', 'Кухня.'), ('10', 500, 398, 'Camera pro rebus coquinae', 'Комірчина для кухонного начиння.'), ('11', 500, 486, 'Refectorium', 'Їдальня.'),
        ('12', 300, 494, 'Cubicula', 'Келії ченців, у два ряди: унизу й ліворуч. Квадратики між ними — печі.'), ('13', 44, 408, 'Curritorium quo itur ad Ecclesiam', 'Коридор до костелу.'), ('14', 254, 286, '', 'Двір, оточений коридорами. Квадрат із крапкою — імовірно, криниця.')]
KAMENI = [('A', 78, 330, 'На розі ринкових площ, біля дороги до річки й млинів.'), ('B', 78, 92, 'На розі валу Воробинського передмістя, за 4 шнури 3 прути 8 прутиків від першого.'), ('C', 300, 92, 'Над самою Прервою, рукавом Горині, за 8 шнурів 7 прутів від другого.'),
          ('D', 452, 48, 'Біля млина, де стара Горинь сходиться з Прервою.'), ('E', 540, 318, 'На березі старої Горині, вище за течією.'), ('F', 322, 312, 'Над Прервою, по той бік річкових заростей.'), ('G', 196, 338, 'На повороті дороги з ринку. Далі межа вертається до першого каменя.')]

R = B = None
esc = lambda s: R.esc(s)


ROZM = {'Ru7uTkK': (1536, 2286), 'DRaB4CW': (636, 997), 'xUe22Gn': (663, 997)}


def fig(src, alt, cap, u='', cls='', lazy=True):
    im = R.img(src, alt, lazy=lazy) if not src.startswith('http') else '<img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async">' % ((src,) + ROZM[src.split('/')[-1][:7]] + (esc(alt),))
    return '<figure class="p-f%s">%s<figcaption>%s</figcaption></figure>' % (cls and ' ' + cls, '<a href="%s">%s</a>' % (u, im) if u else im, B.links(cap))


def chastyna(h):
    return next(ps for t, ps in Z.PIIARY['parts'] if t == h)


def teksty(ps):
    return ''.join('<p>%s</p>' % B.links(a) for p in ps if isinstance(p, str) for a in R.abzatsy(p, 720))


def filtr(g):
    """Посилання на вже відібрані документи внизу сторінки."""
    n, nz = next((len(L), z) for k, z, L in GRUPY if k == g)
    return '<p class="p-fl"><a href="#dokumenty" data-g="%s">Документи: %s, %d</a></p>' % (g, esc(nz[:1].lower() + nz[1:]), n)


def rozd(h, body, figs, mir=False, cls=''):
    return '<article class="p-ch%s%s"><h3>%s</h3><div class="p-tx">%s</div><div class="p-fs">%s</div></article>' % (' p-ch--m' if mir else '', cls and ' ' + cls, esc(h), body, figs)


def rokiv(n):
    n = int(n); return '%d %s' % (n, 'рік' if n % 10 == 1 and n != 11 else 'роки' if n % 10 in (2, 3, 4) and not 11 < n < 15 else 'років')


def imena(i):
    """Польські написання імен за порядком: щоб пошук розумів і Moszyński."""
    o = ' '.join(s['html'] for s in B.BY[i]['screens'])
    if i.startswith('1798'): return {int(a): b.strip() for a, b in re.findall(r'(\d+)\. ([A-ZŁŚŻJ][^;.\d]+?) \d+\. \d', B.plain(o))}
    return [re.match(r'\d+\. (.+?)\.? [SX]\b', B.plain(x)) for x in re.findall(r'<p>(\d+\. .*?)</p>', o)]


def uchni_dani():
    """[(рік, ім’я, польське ім’я, підпис, помешкання, оцінки), …] з реєстру 1798 року й рапорту 1807-го."""
    out = []; misce = ''; pl = imena('1798-reiestr-uchniv')
    for t in par.blocks(B.BY['1798-reiestr-uchniv']['translation']):
        if t['c'] == 'ak-ptitle': misce = t['t']; continue
        for n, im, v, k in re.findall(r'(\d+)\. ([^,;]+), (\d+) (?:років|роки|рік), (\d) клас', t['t']):
            p, h = pomeshkannia(misce, int(n))
            out.append((1798, im, pl.get(int(n), ''), '%s, %s клас. %s' % (rokiv(v), k, p), h, ''))
    pl = imena('1807-shkola-74-uchni'); k = 0
    for t in par.blocks(B.BY['1807-shkola-74-uchni']['translation']):
        if t['c'] == 'ak-ptitle': misce = t['t']; continue
        m = re.match(r'(\d+)\. ([^,]+), син ([^,]+), ([^,]+), (\d+) рок[^.]*\. (.*)', t['t'])
        if m:
            bt = m.group(3); bt = 'Син ' + bt if bt[-1] not in '.]…' else 'Ім’я батька скорочено: ' + bt.replace('[…]', '').strip(' .') + '.'
            out.append((1807, m.group(2), pl[k].group(1) if k < len(pl) and pl[k] else '', '%s, %s. %s, %s' % (rokiv(m.group(5)), misce[:1].lower() + misce[1:], bt, m.group(4)), '', m.group(6))); k += 1
    return out


def pomeshkannia(s, n):
    if 'конвікті' in s: return 'Жив у пансіоні при монастирі', 'pansion'
    if '24–27' in s: return ('Жив у монастирі', 'monastyr') if 24 <= n <= 27 else ('Під наглядом префекта', 'prefekt')
    s = re.sub(r', (директор|під наглядом).*', '', s)
    return 'Жив ' + s[:1].lower() + s[1:].replace('у Бица', 'у Биця'), 'pinska' if 'Пінськ' in s else 'volynska' if 'Волинськ' in s else 'skib'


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
        if q in t['t']: return '%s#uk-%d' % (B.url(i), n + 1)
    raise SystemExit('цитати немає в перекладі: %s: %s' % (i, q[:60]))


def khronika():
    kn = ct = ''
    for k, e in enumerate(EPIZODY):
        s, dt, h, l, q, i = e[:6]; pisla = e[6] if len(e) > 6 else ''
        kn += '<li role="presentation"><button type="button" id="ke%d" role="tab" aria-selected="%s" aria-controls="kp%d"%s><span>%s</span><b>%s</b></button></li>' % (k, 'false' if k else 'true', k, ' tabindex="-1"' if k else '', esc(dt), esc(h))
        f = 'vlasnyky-scans/piiary-khronika-%02d.webp' % s; u = yakir(i, q); qt = q[:1].upper() + q[1:]
        ct += '<div class="p-kp%s" id="kp%d" role="tabpanel" aria-labelledby="ke%d"><blockquote><p class="p-kl">%s</p><p class="p-kq">%s</p>%s<a href="%s">Читати цю сторінку</a></blockquote><figure><a href="%s">%s</a><figcaption>Сторінка %d рукопису</figcaption></figure></div>' % (
            '' if k else ' on', k, k, esc(l), esc(qt), '<p class="p-kl">%s</p>' % esc(pisla) if pisla else '', u, u, R.img(f, 'Рукопис хроніки, сторінка %d: %s' % (s, h.lower() if h != 'Петро I' else 'приїзд Петра I')), s)
    ps_ = [x for x in kh.D if x['k'] == 'part']
    ch = ''.join('<li><a href="%s#uk-%d"><span>Сторінки %s</span><b>%s</b><i>%s</i></a></li>' % (B.url(KH), kh.nomer(i) - 1, p, esc(x['uk']), esc(x['d'])) for (i, p), x in zip(CHASTYNY, ps_))
    return '''<section class="p-kh" id="khronika" aria-labelledby="h-kh"><div class="p-w"><div class="p-kh-h"><h2 id="h-kh">Що записав чернець</h2><p>Один із піарів, найімовірніше отець Феліціян від святого Петра, записував латиною, що діялося в монастирі, у місті й у країні. Копія рукопису лежить у Національній бібліотеці у Варшаві. Тут усі сорок сторінок перекладено повністю.</p></div>
<div class="p-ke" id="pKe"><ol role="tablist" aria-label="Записи хроніки" aria-orientation="vertical">%s</ol><div class="p-kv">%s<button type="button" class="p-nas" id="pNas">Наступний запис</button></div></div>
<h3>Читати хроніку повністю</h3><ol class="p-kc">%s</ol></div></section>''' % (kn, ct, ch)


def shkola():
    mx = max(n for _, n, _ in UCHNI)
    st = ''.join('<li style="--n:%.3f"><b>%d</b><i></i>%s</li>' % (n / mx, n, '<a href="%s">%s</a>' % (B.url(i), y) if i else '<span>%s</span>' % y) for y, n, i in UCHNI)
    U = uchni_dani(); n98 = sum(x[0] == 1798 for x in U); n07 = len(U) - n98
    if (n98, n07) != (115, 74): raise SystemExit('учнів %d і %d' % (n98, n07))
    im07 = {x[1] for x in U if x[0] == 1807}; ls = ''
    for y, a, p, b, h, o in U:
        d = '<p class="p-oc">%s</p>' % ''.join('<span>%s</span>' % esc(x.strip()[:1].upper() + x.strip()[1:]) for x in re.split(r'[;,.]', o) if x.strip()) if o else ''
        t = '<b>%s</b><span>%s%s</span>' % (esc(a), esc(b), '. Таке саме ім’я є і в списку 1807 року' if y == 1798 and a in im07 else '')
        ls += '<li data-y="%d" data-h="%s" data-p="%s">%s</li>' % (y, h, esc(p), '<details><summary>%s<em>Оцінки</em></summary>%s</details>' % (t, d) if d else t)
    kil = {k: sum(x[4] == k for x in U) for k, _ in DIM}; mk = max(kil.values())
    dm = ''.join('<li style="--n:%.3f"><button type="button" data-h="%s"><b>%s</b><i></i><span>%d</span></button></li>' % (kil[k] / mk, k, esc(t), kil[k]) for k, t in DIM)
    ps = [p for p in chastyna('Школа') if isinstance(p, str)]
    return '''<section class="p-sh" id="shkola" aria-labelledby="h-sh"><div class="p-w"><div class="p-2"><h2 id="h-sh">Школа</h2><div class="p-tx">%s</div></div>
<div class="p-gg"><figure class="p-gr"><figcaption>Скільки було учнів</figcaption><ol>%s</ol></figure>
<figure class="p-dm" id="pDm"><figcaption>Де жили учні 1798 року</figcaption><ol>%s</ol><p>За реєстром на 115 імен. Натисніть, щоб побачити, хто саме.</p></figure></div>
<div class="p-uc" id="pUc"><div class="p-uc-h"><h3>Знайти учня</h3><p>Тут усі імена з <a href="%s">реєстру 1798 року</a> і <a href="%s">рапорту 1807 року</a>. Рапорт зберіг і оцінки.</p><label for="pUq">Прізвище або ім’я</label><input id="pUq" type="search" autocomplete="off" placeholder="Мошинський або Moszyński"><div role="group" aria-label="Рік"><button type="button" data-y="" aria-pressed="true">Обидва роки</button><button type="button" data-y="1798" aria-pressed="false">1798 рік</button><button type="button" data-y="1807" aria-pressed="false">1807 рік</button></div><p class="p-ud" id="pUd" hidden><span></span><button type="button">Прибрати</button></p><output id="pUn">%d імен</output></div><div><ul id="pUl">%s</ul><button type="button" id="pUv" hidden>Показати ще</button></div></div>
<div class="p-sh-b"><div class="p-tx">%s</div><div class="p-fs">%s%s</div></div>%s</div></section>''' % (
        teksty(ps[:2]), st, dm, B.url('1798-reiestr-uchniv'), B.url('1807-shkola-74-uchni'), len(U), ls, teksty(ps[2:]),
        fig('vlasnyky-scans/uch-1.webp', 'Рукописна таблиця з іменами учнів і оцінками', 'Реєстр учнів, 1798 рік', B.url('1798-reiestr-uchniv')),
        fig('vlasnyky-scans/shk1807-1.webp', 'Блакитна обкладинка рапорту про школу', 'Обкладинка рапорту про школу, 1807 рік', B.url('1807-shkola-74-uchni')), filtr('shkola'))


def monastyr():
    rk = ''.join('<li><span>%s</span><b>%s</b></li>' % (esc(a), esc(b)) for a, b in RAKHUNOK)
    r90 = ''.join('<li><span>%s</span><b>%s</b></li>' % (esc(a), esc(b)) for a, b in RIK1690)
    v90 = '<div class="p-ra p-r90"><div><h3>Монастир усередині, 1690 рік</h3><div class="p-tx">%s</div></div><div><h4>Що нарахував візитатор</h4><ul>%s</ul></div></div>' % (teksty(chastyna('Монастир усередині, 1690 рік')), r90) + plan()
    return '''<section class="p-se" id="istoriia" aria-labelledby="h-is"><div class="p-w"><h2 id="h-is">Монастир і костел</h2>%s%s%s%s
<a class="p-td" href="kostel-3d.html">%s<span><b>Обійти костел у&nbsp;3D</b>Модель за давніми фотографіями та обмірним кресленням. Її можна обертати й наближати.<em>Відкрити модель</em></span></a>
<div class="p-ra"><div><h3>Скільки коштував син-піар</h3><p class="p-tx">Павло Ширма склав обіти 1745 року, а потім жив і вчив у Дубровиці. Його батько <a href="%s">записував усі витрати</a>. Ось кілька рядків.</p></div><ul>%s</ul></div>%s</div></section>''' % (
        rozd('Заснування', teksty(chastyna('Заснування, 1681–1693')), fig('vlasnyky-scans/kalasantsii-z-uchniamy.webp', 'Гравюра: літній священник із німбом показує двом хлопцям літери абетки', 'Йосиф Каласанцій, засновник ордену піарів, учить дітей читати. Гравюра Клауберів для піарів Польської провінції, 1765–1767 роки. Національний музей у Кракові', 'https://zbiory.mnk.pl/pl/wyniki-wyszukiwania/katalog/445981') + fig('vlasnyky-scans/szk-1.webp', 'Рукописний аркуш з описом школи та її фундушу', 'Опис школи й фундушу, 1798 рік', B.url('1798-vizytatsiia-shkoly'))),
        v90,
        rozd('Після пожежі', teksty(chastyna('Пожежа 1706 року й відбудова')[:3]), fig('vlasnyky-scans/piiary-khronika-07.webp', 'Сторінка латинського рукопису із заголовком Anno Domini 1706', 'Запис про пожежу в хроніці колегії', B.url('1700-khronika-dubrovytskykh-piiariv') + '#pozhezha'), mir=True),
        rozd('Мурований костел', teksty(chastyna('Мурований костел і монастир')), fig('https://i.imgur.com/Ru7uTkK.jpeg', 'Білий двовежовий костел із черепичним дахом', 'Костел Івана Хрестителя', 'architecture.html')),
        R.img('kostel-3d-poster.webp', 'Тривимірна модель костелу: жовто-білий фасад із двома вежами'), B.url('1746-syn-piiar-u-dubrovytsi'), rk, filtr('monastyr'))


POMERLI = [
    ('Тимотей Вавжинський', (10, 5, 1682), (22, 3, 1740), 'священник, родом із Перемишльської дієцезії'),
    ('Анджей Госенцький', (14, 5, 1713), (2, 10, 1742), 'родом із Познанського воєводства'),
    ('Фабіан Кленковський', (22, 8, 1695), (16, 11, 1746), 'священник, родом із Люблінського воєводства'),
    ('Інокентій Оцесальський', (21, 7, 1686), (15, 10, 1750), 'ректор'),
    ('Бенедикт Кобушевич', (11, 5, 1681), (8, 4, 1753), 'родом із Равського воєводства'),
    ('Бартоломей Житкевич', (4, 6, 1733), (5, 6, 1753), 'клірик з Інфлянт, потонув'),
    ('Гіполіт Жеглицький', (11, 5, 1691), (8, 9, 1755), 'священник, колишній ректор у Вороново'),
    ('Леопольд Лігензинський', (11, 2, 1702), (23, 3, 1759), 'священник; помер у Luchcz, похований у Дубровиці'),
    ('Гордіан Сковронський', (17, 3, 1690), (5, 3, 1768), 'ректор, родом із Белзького воєводства'),
    ('Каспер Тшещковський', (1, 1, 1704), (25, 4, 1776), 'ректор, збудував колегію; тричі провінціал Литви'),
    ('Онуфрій Войтковський', (10, 3, 1714), (12, 4, 1777), 'священник, родом із Віленського воєводства'),
    ('Ян Непомуцен Фолгерд', (29, 12, 1727), (18, 9, 1777), 'священник, родом із Плоцького воєводства'),
    ('Ігнацій Ромер', (19, 1, 1732), (30, 4, 1778), 'ректор'),
    ('Никодим Козіковський', (17, 8, 1705), (19, 7, 1783), 'священник, родом із Мазовії'),
    ('Міхал Кентшинський', (25, 7, 1727), (24, 4, 1786), 'священник, родом із Берестейського воєводства'),
    ('Вацлав Новіцький', (1, 9, 1720), (10, 7, 1788), 'священник, родом із Віленського воєводства'),
    ('Юзеф Маркварт', (21, 4, 1737), (9, 7, 1797), 'священник, родом із Берестейського воєводства'),
    ('Матеуш Брейтер', (12, 9, 1731), (22, 10, 1804), 'священник, родом із Моравії'),
    ('Мартин Новіцький', (2, 3, 1738), (28, 7, 1806), 'священник, родом із Браславського повіту'),
    ('Адріан Шалевич', (19, 5, 1758), (2, 11, 1809), 'професор кліриків'),
    ('Томаш Фронцевський', (10, 12, 1745), (24, 7, 1819), 'адміністратор парафії'),
    ('Ян Піотрович', (5, 11, 1798), (28, 7, 1819), 'клірик, родом із Жмуді'),
    ('Павло Хлебовський', (28, 3, 1740), (10, 9, 1821), 'ректор, провінціал Литви'),
    ('Фаустин Шипілло', (6, 11, 1799), (14, 8, 1823), 'потонув у Горині'),
    ('Анастазій Вєщицький', (21, 10, 1793), (6, 2, 1827), 'професор математики й фізики, родом із Волині'),
]


def pomerly():
    """Піари, які померли в Дубровиці, за каталогом Литовської провінції."""
    MIS = 'січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня'.split()
    out = ''
    for im, n, s, t in POMERLI:
        v = s[2] - n[2] - ((s[1], s[0]) < (n[1], n[0]))
        sl = 'рік' if v % 10 == 1 and v % 100 != 11 else 'роки' if v % 10 in (2, 3, 4) and v % 100 not in (12, 13, 14) else 'років'
        out += '<li><time>%d %s %d</time><b>%s</b><span>%d %s; %s</span></li>' % (s[0], MIS[s[1] - 1], s[2], esc(im), v, sl, esc(t))
    return '<div class="p-pm"><h3>Хто помер у Дубровиці</h3><p class="p-tx">У Вільнюсі зберігся каталог усіх піарів Литовської провінції, який вели з 1736 року. Для кожного ченця записано, де й коли він народився, вступив до ордену, склав обіти й помер. За ним у Дубровиці померли двадцять чотири піари, а ще одного, Леопольда Лігензинського, сюди привезли поховати.</p><ol class="vr-rk">%s</ol></div>' % out


def liudy():
    ps = [p for p in chastyna('Ректори') if isinstance(p, str)]
    po = lambda f, alt, cap, k: '<figure class="p-f p-f--po p-f--%s"><div><img src="https://i.imgur.com/%s.jpeg" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"></div><figcaption>%s</figcaption></figure>' % ((k, f) + ROZM[f] + (esc(alt), cap))
    return '''<section class="p-lu" id="liudy" aria-labelledby="h-lu"><div class="p-w"><h2 id="h-lu">Люди</h2>
<div class="p-lu-g"><div><h3>Ректори</h3><p class="p-lu-p">%s</p>%s</div><div class="p-po">%s%s<p>Обидва портрети колись висіли в дубровицькому костелі. Тут їхні знімки з книжки.</p></div></div>
<div class="p-lu-m"><div><h3>Хто жив у монастирі</h3><div class="p-tx">%s</div></div>%s</div>%s</div></section>''' % (
        B.links(ps[0]), Z.rektory(B.url), po('DRaB4CW', 'Портрет священника з книжкою', '<b>Мацей Купсць</b>1807 року префект школи, 1809-го ректор', 'k'), po('xUe22Gn', 'Портрет священника в темному вбранні й шапочці', '<b>Константи Якуцевич</b>провінціал ордену; 1798 року шість днів слухав уроки в дубровицькій школі', 'y'), teksty(ps[1:]), meshkantsi(), pomerly())


def kameni():
    pt = 'M' + 'L'.join('%d %d' % (x, y) for _, x, y, _ in KAMENI) + 'Z'
    svg = '''<svg viewBox="0 0 620 400" role="img" aria-label="Схема: сім каменів довкола монастиря, від ринку до старої Горині"><path class="r" d="M322 400C330 350 316 320 318 270S300 150 304 92 380 58 452 40"/><path class="r" d="M580 400C560 350 536 330 540 290S566 170 520 110 480 60 452 40 440 10 446 -10"/><path class="v" d="M10 70L78 78 180 78 300 74"/><path class="d" d="M0 352L78 348 196 356 322 330"/><path class="m" d="%s"/><g class="t"><text x="18" y="226">Ринок</text><text x="138" y="60">Вал передмістя</text><text x="150" y="200">Костел,</text><text x="150" y="222">монастир, сад</text><text x="352" y="206">Зарості</text><text x="286" y="394" text-anchor="end">Прерва</text><text x="574" y="224" text-anchor="start" transform="rotate(90 574 224)">Стара Горинь</text></g>%s</svg>''' % (
        pt, ''.join('<g class="k" data-k="%s"><circle cx="%d" cy="%d" r="17"/><text x="%d" y="%d">%s</text></g>' % (k, x, y, x, y + 7, k) for k, x, y, _ in KAMENI))
    return '<div class="p-ka" id="pKa"><figure>%s<figcaption>Схема за описом землеміра, без масштабу</figcaption></figure><div><ol>%s</ol><p class="p-kn">У книзі єврейської громади згадано камінь із вирізаними словами й цифрами «17…» у провулку біля лазні. Чи був це один із семи, <a href="inventar-1780.html#kameni">невідомо</a>. Якщо ви бачили в місті такий камінь, <a href="contacts.html">напишіть нам</a>.</p></div></div>' % (
        svg, ''.join('<li data-k="%s"><b>%s</b><span>%s</span></li>' % (k, k, esc(t)) for k, _, _, t in KAMENI))


def plan():
    mk = ''.join('<button type="button" data-k="%s" style="left:%.2f%%;top:%.2f%%" aria-label="%s">%s</button>' % (k, x / 8.01, y / 5.58, esc(t), k) for k, x, y, _, t in PLAN)
    ls = ''.join('<li data-k="%s"><b>%s</b><span>%s%s</span></li>' % (k, k, esc(t), ' <i lang="la">%s</i>' % esc(n) if n else '') for k, _, _, n, t in PLAN)
    return '<div class="p-pl"><h3>План монастиря</h3><p class="p-tx">Рукописний план із латинськими підписами. Кімнати на ньому йдуть у тому самому порядку, у якому їх обходив візитатор 1690 року: молитовня, бібліотека, комора для одягу, кухня. Назви міста й року на плані не видно; його надруковано разом із дубровицькими документами римського архіву піарів.</p><div class="p-ka" id="pPl"><figure><div class="p-pl-i">%s%s</div><figcaption>План із <a href="https://wiki.scolopi.net/w/index.php?title=HB23C/DABROWICA">WikiPía</a>, вікі ордену піарів, CC BY-NC-SA 3.0</figcaption></figure><div><ol>%s</ol></div></div></div>' % (R.img('vlasnyky-scans/piiary-plan-monastyria.webp', 'Старовинний план монастиря чорнилом: квадратний двір, довкола коридори й кімнати з латинськими підписами'), mk, ls)


def zemli():
    mx = max(n for _, n in SELA)
    s = ''.join('<li style="--n:%.3f"><b>%s</b><i></i><span>%d</span></li>' % (n / mx, t, n) for t, n in SELA)
    K = 'Земля за містом: копці й цегельня'; S = 'Стрільськ, Глушиця та інші села'
    vl = [p for p in chastyna('Хто такі піари') if isinstance(p, str)][-1]
    return '''<section class="p-se" id="zemli" aria-labelledby="h-ze"><div class="p-w"><div class="p-2"><h2 id="h-ze">Землі й села</h2><div class="p-tx">%s</div></div>
<article class="p-k7"><h3>Сім каменів у місті</h3><div class="p-tx">%s</div>%s</article>%s%s%s</div></section>''' % (
        teksty([vl]), teksty(chastyna('Земля в місті: сім каменів')), kameni(),
        rozd(S, teksty(chastyna(S)), '<figure class="p-f p-dv"><figcaption>Скільки димів було в піарських селах 1827 року. Дим — одна господарська садиба.</figcaption><ol>%s</ol></figure>' % s + fig('vlasnyky-scans/likv-1.webp', 'Розгорнута судова справа', 'Справа про борги за Стрільськ, 1833 рік', B.url('1833-borh-za-strilsk'))),
        rozd(K, teksty(chastyna(K)), fig('vlasnyky-scans/mezhi-1.webp', 'Аркуш опису меж із червоним заголовком', 'Опис монастирських меж', B.url('1790-mezhi-zemel-piiariv')), mir=True), filtr('zemli'))


def kinets():
    ps = [p for p in chastyna('Повстання 1831 року і закриття') if isinstance(p, str)]
    k = next(n for n, p in enumerate(ps) if p.startswith('Костел лишився'))
    return '''<section class="p-se p-ki" id="kinets" aria-labelledby="h-ki"><div class="p-w"><h2 id="h-ki">Закриття</h2>%s%s%s</div></section>''' % (
        rozd('Повстання 1831 року', teksty(ps[:k]), fig('vlasnyky-scans/sud1832-1.webp', 'Рукописний вирок церковного суду', 'Вирок трьом піарам, 1832 рік', B.url('1832-sud-nad-piiaramy'))),
        rozd('Костел після піарів', teksty(ps[k:]), fig('vlasnyky-scans/kob-30r.webp', 'Перша сторінка опису речей ксьондза', 'Опис речей Кобилінського, 1844 рік', B.url('1844-opys-rechei-ksondza')), mir=True), filtr('kinets'))


# короткі описи там, де перше речення анотації нічого не каже
OPYSY = {
    '1763-kniaz-poslushnyk-prodaie-maietky': 'Шістнадцятирічний князь віддає спадок рідні, а п’ятдесят тисяч злотих призначає любешівським піарам.',
    '1768-nekrolohy-dubrovytskykh-piiariv': 'Десять життєписів: хто збудував колегію з цегли, хто завершив костел і хто помер через зламану ногу.',
    '1775-nekrolohy-liubeshivskykh-piiariv': 'Перший провінціал Литви, хірург із Австрії, два кухарі й ректор, який добудував любешівський костел.',
    '1783-holembiovskyi-u-shkoli-piiariv': 'Учень згадує нічну риболовлю, сад на три тераси, різки для всього класу й медаль від пані Плятерової.',
    '1699-yabluko-krasnomovstva': 'Учень риторики дарує товаришеві зошит віршів: перстень, крук, хрест і підкова з його герба.',
    '1685-plach-za-fundatorkoiu': 'Перший твір колегії: вісім «сліз» за матір’ю-фундаторкою та її дітьми.',
    '1819-shkola-i-boreiko': 'Ревізор пише, що школа занепала й бібліотеки немає, провінціал відповідає, що бібліотека є.',
    '1736-triumf-vid-liubeshivskykh-piariv': 'Любешівські піари дякують князеві за обидві колегії, свою й дубровицьку: «обидві цілком Твої».',
    '1736-na-smert-anny-ohinskoi': 'Донька фундатора щодня годувала трьох убогих і носила волосяницю під княжим одягом.',
    '1764-kurs-narbutta': 'Горинь, відьми, поєдинки, пани і слуги: про що Казимир Нарбутт говорив учням у 1764–1766 роках.',
    '1764-oda-korolevi': 'З-над Прип’яті, з Волині й Полісся їдуть обирати короля: ода, яку написав колишній дубровицький викладач.',
    '1743-vesillia-ohinskoi-i-brzhostovskoho': 'Юпітер, Марс і Юнона домовляються про шлюб онуки фундатора: весільна поема любешівської колегії.',
    '1725-orel-volodar': 'Орел Радзивіллів мостить гніздо серед Зірок: латинський друк двох піарських колегій.',
    '1771-oda-yepyskopovi-turskomu': 'Муза хоче співати, а Калліопа каже, що поети відвикли, і радить дати єпископові молитви.',
    '1725-poema-dubrovytskykh-piariv': 'Піари прославляють шлюб княжни Вишневецької з Радзивіллом: 65 строф про Місяць, Орла й цілий рід.',
    '1799-berezhnytskyi-kostel-opys': 'Вікарій учився в дубровицьких піарів, а візитатор посилає його до них на реколекції.',
    '1684-liubeshivska-khronika': 'Хроніка сусіднього монастиря: шведи в Дубровиці, полон князя, весілля його доньок і похорон у Вишнівці.',
    '1700-khronika-dubrovytskykh-piiariv': 'Усе, що записав чернець: війна, пожежа, полон князя, отець Маврикій, Петро I, град і сарана. Переклад, оригінал і пояснення.',
    '1692-kapituly-pro-dubrovytsiu': 'Хто давав гроші на костел і каплицю, хто їздив від Дубровиці на збори і який архітектор радив усім домам.',
    '1705-statut-piiariv': 'П’ятнадцять пунктів про навчання, одяг, пияцтво, наклепи й карцер. За цими правилами жила й дубровицька колегія.',
    '1812-zhyttiepysy-piiariv': 'Капелан Дольського, двоє ректорів, що померли в Дубровиці, і Казимир Пнєвський, який збудував костел.',
    '1803-vidomist-pro-shkolu': '140 учнів у чотирьох класах, ректор Хлебовський і шестеро вчителів.',
    '1831-dopyt-piiara-tatura': 'Адам Татур переїхав із Дубровиці до Лужків і став секретарем повстанського комітету. Його допит повністю.',
    '1807-shkola-74-uchni': 'Декан описав дерев’яну школу з дзвоником і записав оцінки кожного з 74 учнів.',
    '1807-berezhnytskyi-kostel': 'Крокви костелу зітліли, шпитальний дім розвалився, а в школі вчиться п’ятеро дітей.',
    '1809-metryka-ne-znaidena': 'Ректор Купсць не знайшов у книгах хрещення офіцерського сина, а на парафіяльну школу немає грошей.',
    '1830-pokhvala-uchnevi': 'Оригінал із печаткою й підписами всіх учителів: школа хвалить першокласника Михайла Тараєвича.',
    '1822-vykhovanets-dubrovytskykh-shkil': 'Юзеф Пясковський почав учитися в Дубровиці, а закінчив у Краківському університеті.',
    '1825-chomu-nema-shkoly-u-volodymyrtsi': 'Плебан пояснює: грошей немає, парафіяни живуть у лісах, а в повінь до них не дістатися.',
    '1838-prokhannia-plebana': 'Настоятель скаржиться єпископові, що піари лишили гірше вбрання, а найкраще вивезли.',
    '1833-borh-za-strilsk': 'Орден вимагає повернути тисячу червінців, які 1778 року позичив ректор Хлебовський.',
}


def korotko(i, n=180):
    if i in OPYSY: return OPYSY[i]
    s = B.plain(B.BY[i]['summary']); p = R.rechennia(s, n)
    return p if p[-1] in '.!?»' else p.rsplit(' ', 1)[0].rstrip(' ,;:—') + '…'


def den(i):
    """Дати 18.05.1730 і 1774-12-31 тут пишемо словами."""
    d = B.BY[i]['sort']; t = R.data(i)
    if re.fullmatch(r'\d\d\.\d\d\.\d{4}|\d{4}-\d\d-\d\d', t):
        y, m, a = d.split('-'); return '%d %s %s року' % (int(a), B.MON[int(m)], y)
    return t


def dokumenty():
    n = len(PI)
    b = '<button type="button" data-g="" aria-pressed="true">Усі <i>%d</i></button>' % n + ''.join('<button type="button" data-g="%s" aria-pressed="false">%s <i>%d</i></button>' % (g, esc(t), len(L)) for g, t, L in GRUPY)
    gr = {i: g for g, _, L in GRUPY for i in L}
    li = ''
    for i in sorted(PI, key=lambda i: B.BY[i]['sort']):
        li += '<li data-g="%s"><a href="%s">%s<span><time>%s</time><b>%s</b><em>%s</em></span></a></li>' % (gr[i], B.url(i), R.arkush(i), esc(den(i)), esc(R.nazva(i)), esc(korotko(i)))
    return '''<section class="p-do" id="dokumenty" aria-labelledby="h-do"><div class="p-w"><h2 id="h-do">Документи</h2><div class="p-do-b"><div role="group" aria-label="Тема" id="pDg">%s</div><label for="pDq">Шукати в назвах і описах</label><input id="pDq" type="search" autocomplete="off" placeholder="Ім’я, місце або рік"><output id="pDn"></output></div><ul class="p-dl" id="pDl">%s</ul><p id="pD0" hidden>За цими словами документів немає.</p><button type="button" id="pDv" hidden>Показати всі, %d</button></div></section>''' % (b, li, n)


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
    roky = ''.join('<li><b>%s</b><span>%s</span></li>' % (y, esc(x)) for y, x in ROKY)
    body = '''<section class="p-in p-w"><div class="p-tx">%s</div><figure class="p-pe" id="znak"><img src="https://i.imgur.com/lkab4i5.jpeg" width="2000" height="2000" alt="Металева печатка з ручкою і її відбиток у темному воску" loading="lazy" decoding="async"><figcaption>Печатка дубровицької колегії та її відбиток. Посередині знак ордену: літери імені Марія під короною і грецьке скорочення «Матір Божа». Повна назва ордену латиною: Ordo Clericorum Regularium Pauperum Matris Dei Scholarum Piarum.</figcaption></figure></section>
<ol class="p-ro p-w" aria-label="Головні роки">%s</ol>
%s%s%s%s%s%s%s
<section class="p-w p-dz" aria-labelledby="h-dz"><h2 id="h-dz">Джерела</h2><ul>%s</ul></section>''' % (
        teksty(pro[:-1]), roky, khronika(), shkola(), monastyr(), liudy(), zemli(), kinets(), dokumenty(), ''.join('<li>%s</li>' % B.links(s) for s in P['src']))
    R.page('piiary.html', P['title'], P['desc'], body, hero, og='https://i.imgur.com/dHKnHPp.jpeg')
    f = open('piiary.html', encoding='utf-8').read()
    f = f.replace('<main class="vr">', '<main class="vr p" id="zmist">').replace('<body class="vr-body">', '<body class="vr-body"><a class="p-skip" href="#khronika">До змісту сторінки</a>').replace('</head>', '    <link rel="stylesheet" href="piiary.css?v=7">\n</head>', 1).replace('<body class="vr-body">', '<body class="vr-body p-body">').replace('</body>', '<script src="piiary.js?v=3"></script>\n</body>')
    open('piiary.html', 'w', encoding='utf-8').write(f)
