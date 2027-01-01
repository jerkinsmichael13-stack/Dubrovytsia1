"""Сторінка «Документи» (piiary-dokumenty.html): дібране, полиці за темами й пошук у повних перекладах."""
import json, re
import piiary_storinka as S

# (документ, цитата, що це) — фраза мусить бути в перекладі, назві або описі документа
VYBRANE = [
    ('1700-khronika-dubrovytskykh-piiariv', 'Кайдани він повісив на дереві в саду й зник', 'Чернець описує пожежу, шведів, приїзд Петра I і втечу бешкетного отця Маврикія. Сорок сторінок рукопису.'),
    ('1764-kurs-narbutta', 'всі люди з природи подібні й рівні їй', 'Казимир Нарбутт учить філософії і каже дубровицьким хлопцям, що відьом вигадав страх.'),
    ('1786-vizytator-i-dubrovytsia', 'Нещаслива Дубровиця мало не позбавила мене життя', 'Візитатор десять днів добирається болотами до школи, дороги до якої ніхто не знає.'),
    ('1791-lyst-pashkevycha', 'Виведи мене з Содоми', 'Учитель красномовства, двадцять два роки, просить визволити його з ордену.'),
    ('1783-holembiovskyi-u-shkoli-piiariv', 'дав мені найкращу грушу', 'Колишній учень згадує іспити, різки, нічну риболовлю на Горині й монастирський сад.'),
    ('1800-dopyty-chentsiv', 'коли вип’є, а голова в нього слабка', 'Кожного ченця розпитали, звідки він, чому пішов в орден і хто кому докучає.'),
    ('1805-rechi-monastyria', '', 'Три валторни, дві флейти, ковадло, кавові млинки, парникові вікна. Візитатори порахували все, що було в монастирі.'),
    ('1832-sud-nad-piiaramy', '', 'Обшук, схована зброя, куплене сукно й вирок церковного суду.'),
    ('1838-prokhannia-plebana', 'Що найкраще, забрали із собою', 'Настоятель пише, з чим лишився костел, коли піарів не стало.'),
]

# полиця: (ключ, назва, одне речення, [(документ, пояснення; '' — з OPYSY)])
POLYTSI = [
    ('khronika', 'Хроніки й життєписи', 'Що записували самі піари: події рік за роком і життя померлих ченців.', [
        ('1700-khronika-dubrovytskykh-piiariv', ''), ('1684-liubeshivska-khronika', ''), ('1703-dubrovytski-piiary', 'Хто помер у Дубровиці й кого туди призначили. Шість записів варшавських піарів.'),
        ('1768-nekrolohy-dubrovytskykh-piiariv', ''), ('1775-nekrolohy-liubeshivskykh-piiariv', ''), ('1812-zhyttiepysy-piiariv', '')]),
    ('chentsi', 'Ченці', 'Хто тут жив, чому пішов в орден і хто хотів із нього вийти.', [
        ('1746-syn-piiar-u-dubrovytsi', 'Батько Павла Ширми записує кожен злотий: сукно на рясу, черевики, посланці.'), ('1763-kniaz-poslushnyk-prodaie-maietky', ''),
        ('1784-lyst-bonarskoho', 'Візитатор похвалив префекта прилюдно, а в протоколі записав, що вчитель не може бути префектом.'), ('1791-lyst-pashkevycha', 'Прийшов до піарів у чотирнадцять, щоб стати вчителем. Тепер просить його відпустити.'),
        ('1800-dopyty-chentsiv', 'Розповіді ченців про себе, кожна з підписом.'), ('1800-otsinky-rektora', 'Ректор під присягою пише, хто побожний, хто слухняний, а хто ні.'),
        ('1800-sprava-dominika-kmity', 'Обіти склав «з відразою і тремтінням» і просить відпустити його з ордену.'), ('1800-lysty-vizytatora', 'Ректора вмовили лишитися до канікул, а клірик Дунін зник дорогою до Любешева.'),
        ('1802-liudy-monastyria', 'Шістнадцятеро ченців, четверо хлопців і п’ятнадцятеро слуг: вік, служба, що хто вміє.'), ('1805-liudy-monastyria', 'Дев’ятнадцять піарів і тридцять один слуга, з платнею.'),
        ('1807-meshkantsi-monastyria', 'Список усіх мешканців і відбиток печатки колегії.'), ('1823-spysok-chentsiv', 'Кого призначили до Дубровиці на новий навчальний рік.')]),
    ('monastyr', 'Костел і монастир', 'Кімнати, вівтарі, речі, правила й господарство.', [
        ('1692-kapituly-pro-dubrovytsiu', ''), ('1705-statut-piiariv', ''), ('1802-kostel-i-monastyr', 'Вівтарі, орган, склеп фундаторів, бібліотека, броварня й сад.'),
        ('1805-kostel-i-monastyr', 'Той самий обхід через три роки: дві вежі, годинник, чотири дзвони.'), ('1805-rechi-monastyria', 'Від ложок і чайників до ковадла, оркестру й коней.'),
        ('1805-sriblo-i-ryzy-kostelu', 'Монстранція з чеськими каменями, хрест, чаші, вота, орнати з парчі й оксамиту.'), ('1805-bratstva-shkola-tserkvy', 'Розпорядок дня від п’ятої ранку, два братства, межі парафії.'),
        ('1805-mesy-za-dushi', 'Хто і за скільки замовив молитву навічно.'), ('1804-parafiia-ta-kostel-u-vysotsku', 'Скільки католиків жило в кожному селі парафії.'), ('1807-vizytatsiia-dekana', ''),
        ('1823-tablytsia-monastyria', 'Уся колегія на одному розвороті: люди, мури, прибутки, борги.'), ('1827-kolehiia-piiariv', 'Вісімнадцять ченців, тридцять учнів і з чого вони жили.')]),
    ('lysty', 'Листи й рапорти ректорів', 'Про вино, гроші, єпископів і гетьманських синів.', [
        ('1693-dohovir-z-piiaramy', 'Договір, який Дольський із дружиною підписали в Дубровиці.'), ('1725-hetman-i-rektor', 'Чотири листи гетьмана Жевуського й один ректора.'), ('1726-lysty-rektora-kalinskoho', 'Ректор радить юнакам поспішати з Парижа до Рима, до Святішого Отця.'),
        ('1730-lyst-rektora-piiariv', 'Єпископ повертатиметься через Дубровицю, і ректор просить у княгині вина.'), ('1758-rektor-piiariv-u-berdychevi', 'Ректора послав туди литовський писар Пац.'), ('1799-poslannia-vizytatora', 'Просить молитися за візитацію й приготувати учнів до іспитів.'),
        ('1809-dekret-vizytatora', 'Єпископ задоволений школою, але богослов’я радить викладати частіше.'), ('1809-metryka-ne-znaidena', ''), ('1829-raport-rektora-kulikovskoho', 'Ректор відновив святкові утрені. На звороті листа збереглася чорна печатка.')]),
    ('uroky', 'Уроки, іспити, медалі', 'Чого й за чим учили, хто перевіряв школу і як до неї діставалися.', [
        ('1739-papa-pro-shkoly-piiariv', 'Папа дозволив піарам учити вищих наук, а Віленська академія цього не визнала.'), ('1764-kurs-narbutta', ''), ('1784-instruktsiia-vizytatoru', 'Що мав перевірити візитатор. Дев’ятнадцятий пункт про Дубровицю.'),
        ('1784-lysty-provintsialiv-piiariv', 'Вісім листів, які переписували в кожному монастирі литовських піарів.'), ('1786-medali-u-dubrovytskii-shkoli', 'Портрет короля на троні, промова ректора, а потім обід у Воробині.'),
        ('1786-vizytator-i-dubrovytsia', 'Десять днів болотами, крик і постріли в лісі, щоб хтось показав дорогу.'), ('1787-lysty-vizytatora-erdmana', 'Медалі на іменини ректора й ще одна важка дорога.'),
        ('1798-vizytatsiia-shkoly', 'Шість днів на уроках: предмети, підручники, відповіді учнів.'), ('1800-prybutky-i-shkoly', 'Дві таблиці: прибутки монастиря й учні за класами.'), ('1800-rozklad-konviktu', 'Підйом о пів на шосту, три мови, а у свята танці.'),
        ('1803-vidomist-pro-shkolu', ''), ('1805-kataloh-biblioteky', 'Уся бібліотека за назвами: «Енциклопедія», Бюффон, Мольєр, Руссо.'), ('1805-fizychnyi-muzei', 'Мікроскоп, магдебурзькі півкулі, електрична машина, повітряна помпа, барометри.'),
        ('1807-shkola-74-uchni', ''), ('1819-shkola-i-boreiko', '')]),
    ('uchni', 'Учні', 'Списки, спогади й ті, ким вони стали.', [
        ('1780-uchen-horodenskyi', 'Вчився в Дубровиці, потім у Телеханах, і в двадцять два роки мав готову мапу.'), ('1783-holembiovskyi-u-shkoli-piiariv', ''), ('1852-spohady-holembiovskoho', 'Уся книжка спогадів: дитинство, школа в Дубровиці, повстання 1794 року, бібліотеки й старість. Переклад, оригінал і скани.'), ('1788-syn-kashteliana-shchytta', 'Світським учням заборонили жити в монастирі, і батько дев’ятирічного хлопця просить Вільно зробити виняток.'),
        ('1788-lysty-khlebovskoho', 'Наставника Лежанського вже знали зі Слуцька.'), ('1798-reiestr-uchniv', 'Сто п’ятнадцять хлопців від 6 до 20 років: клас, успіхи, у кого наймають житло.'),
        ('1816-posluzhnyi-dovhirda', 'Аніол Довгірд учився в Дубровиці, а став професором у Вільні.'), ('1822-vykhovanets-dubrovytskykh-shkil', ''), ('1830-pokhvala-uchnevi', '')]),
    ('tvory', 'Вірші, оди, промови', 'Друки й рукописи піарів Дубровиці та Любешева. Усі з перекладом.', [
        (i, '') for i in ('1685-plach-za-fundatorkoiu', '1699-yabluko-krasnomovstva', '1724-dozvoly-na-kazannia-kalinskoho', '1725-poema-dubrovytskykh-piariv', '1725-orel-volodar', '1736-triumf-vid-liubeshivskykh-piariv', '1736-na-smert-anny-ohinskoi', '1743-vesillia-ohinskoi-i-brzhostovskoho', '1764-oda-korolevi')] + [
        ('1764-oda-pidkantsleru', 'Ченці нагадують, що його дружина з роду фундаторів колегії.'), ('1771-oda-yepyskopovi-turskomu', '')]),
    ('sela', 'Села, межі, селяни', 'Стрільськ, Глушиця, Клесів, Карпилівка й земля в місті.', [
        ('1789-podatok-iz-maietkiv-piiariv', 'Скільки давали корчми, млини, валюші та інші прибутки.'), ('1790-mezhi-zemel-piiariv', 'Землемір Антоній Котл обходить межу й описує кожен камінь і копець.'),
        ('1790-piiary-i-vtikachi', 'Сімох людей зі Стрільська й Глушиці та наймита Теодозія Піхана вимагають назад.'), ('1800-mezhi-strilska', 'Хто володів Стрільськом від князів Гольшанських і як сусіди з Люхчі відбирали його землі.'),
        ('1802-maietky-piiariv', 'Двори, люди, рілля, сіножаті й городи кожного села.'), ('1805-hospodari-piiarskykh-sil', 'Усі господарі поіменно: Стрільськ, Карпилівка, Глушиця, Клесів, Руденка й місто.'),
        ('1805-yak-piiary-nabuly-strilsk', 'Від 46 тисяч злотих Дольського до купівлі сіл за позичені гроші.'), ('1805-filvarky-strilsk-i-kniazhpil', 'Двір із кам’яним сонячним годинником, каплиця, корчми, млини.'),
        ('1805-inventar-strilska', 'Коні, 35 дійних корів, 83 вівці, 208 курей, неводи й зброя.'), ('1819-piiary-i-kashovski', 'Півтора десятка років суперечки за ліси й сіножаті.')]),
    ('hroshi', 'Гроші, борги, суди', 'Хто був винен піарам і кому були винні вони.', [
        ('1774-piiary-proty-brzhostovskykh', 'Ректор Ромер позиває власників міста.'), ('1777-borh-piaskovskoho', 'Позика в 3895 злотих, узята на контрактах у Дубні.'), ('1780-prushynski-i-piiary', 'Угода про гроші, які Вавжинець Прушинський заповів колегії.'),
        ('1802-kapitaly-i-kahal', 'Кагал винен 4240 злотих і дев’ятий рік не платить процента.'), ('1833-borh-za-strilsk', ''), ('1852-hroshi-piiariv-na-kahali', 'Громада каже, що все повернула, а папери згоріли. Суди тривали вісім років.')]),
    ('kinets', 'Повстання, закриття, заслання', 'Що сталося з піарами після 1831 року й хто служив у костелі потім.', [
        ('1831-dopyt-piiara-tatura', ''), ('1832-sud-nad-piiaramy', 'Обшук, зброя, мундири й вирок трьом ченцям.'), ('1838-prokhannia-plebana', ''), ('1844-zaslannia-ksondza-kobylinskoho', 'Генерал-губернатор велить вивезти настоятеля й не пояснює, за що.'),
        ('1844-opys-rechei-ksondza', 'Дзеркало, канапа, картини, посуд і борги в домі вивезеного ксьондза.'), ('1844-lyst-z-permi', 'Його обікрали, і він просить графиню Плятер надіслати білизну.')]),
    ('susidy', 'Сусіди', 'Любешів, Бережниця, Степань, Казимирка й Володимирець.', [
        ('1786-medali-v-liubeshevi', 'Дві срібні медалі, а гостей мало через повінь.'), ('1803-vizyta-liubeshivskykh-shkil', 'Прелат Богуш перший за чотирнадцять років перевіряє любешівську школу.'), ('1822-tvardovskyi-pro-liubeshiv', 'Поміщик шукає для містечка лікаря й розповідає, яке воно.'),
        ('1799-berezhnytskyi-kostel-opys', ''), ('1807-berezhnytskyi-kostel', ''), ('1824-berezhnytska-shkola', 'Унійний священник учить дітей, а Дубровиця перевіряє.'), ('1825-stepanska-shkola', 'Школу 1803 року заснував граф Ворцель і поставив для неї дім біля костелу.'),
        ('1825-kazymyrska-shkola', 'П’ятеро шляхтичів і селянин Теодор Іллясевич.'), ('1825-chomu-nema-shkoly-u-volodymyrtsi', '')]),
]
# який клаптик скана показати: (номер скана, ліворуч, згори, праворуч), частки аркуша
KLAPTYK = {
    '1700-khronika-dubrovytskykh-piiariv': (0, .04, .055, .95), '1786-vizytator-i-dubrovytsia': (2, .1, .22, .95), '1791-lyst-pashkevycha': (1, .1, .13, 1), '1783-holembiovskyi-u-shkoli-piiariv': (1, .02, .625, .78),
    '1800-dopyty-chentsiv': (0, .54, .08, .92), '1805-rechi-monastyria': (0, .53, .22, .95), '1832-sud-nad-piiaramy': (0, .02, .02, .98), '1838-prokhannia-plebana': (1, .12, .17, .5),
}
PIDKAZKY = ['Петро I', 'сад', 'вино', 'ведмідь', 'привид', 'танці', 'комедія', 'кухар']
# старі теми → полиці
STARI = {'khronika': 'khronika', 'monastyr': 'monastyr', 'tvory': 'tvory', 'shkola': 'uroky', 'zemli': 'sela', 'kinets': 'kinets'}


def mn(n, a, b, c):
    x, y = n % 10, n % 100
    return a if x == 1 and y != 11 else b if 1 < x < 5 and not 11 < y < 15 else c


def poias(i, t):
    if t: return t
    if i not in S.OPYSY: raise SystemExit('піари, документи: немає пояснення до %s' % i)
    return S.OPYSY[i]


def chystyi(h):
    h = re.sub(r'</(p|tr|li|h\d|div)>', '\n', re.sub(r'</t[dh]>', ' ', h or ''))
    return re.sub(r'\s*\n\s*', '\n', re.sub(r'[ \t\xa0]+', ' ', S.B.plain_n(h) if hasattr(S.B, 'plain_n') else __import__('html').unescape(re.sub(r'<[^>]+>', '', h)))).strip()


def dokumenty():
    B, R, e = S.B, S.R, S.esc
    usi = [i for p in POLYTSI for i, _ in p[3]]
    if sorted(usi) != sorted(S.PI): raise SystemExit('піари, документи: %s' % (set(usi) ^ S.PI or [i for i in usi if usi.count(i) > 1]))
    n = len(usi); vy = ''
    for i, q, t in VYBRANE:
        d = B.BY[i]; blob = ' '.join([chystyi(d['translation']), d['title'], B.plain(d['summary'])]).lower().replace('\n', ' ')
        if q and q.lower() not in blob: raise SystemExit('піари, документи: немає цитати «%s» у %s' % (q, i))
        if i in KLAPTYK:
            k, x, y, z = KLAPTYK[i]; f = d['scans'][k]
            im = '<span class="k-sm">%s</span>' % R.img(f, '').replace('<img ', '<img style="width:%.1f%%;transform:translate(-%.1f%%,-%.1f%%)" ' % (100 / (z - x), x * 100, y * 100))
        else: im = '<span class="k-sm k-sm--t" aria-hidden="true">%s</span>' % e(R.oryhinal(i, 260))
        vy += '<li><a href="%s">%s<time>%s</time><b>%s</b><em>%s</em></a></li>' % (B.url(i), im, e(S.den(i)), '«%s»' % e(q[:1].upper() + q[1:]) if q else e(R.nazva(i)), e(t))
    zm = ''; po = ''; js = []
    for k, h, l, L in POLYTSI:
        zm += '<li><a href="#%s"><span>%s</span><i>%d</i></a></li>' % (k, e(h), len(L)); li = ''
        for i, t in sorted(L, key=lambda x: B.BY[x[0]]['sort']):
            d = B.BY[i]; c = len([f for f in d.get('scans') or []]); t = poias(i, t)
            li += '<li data-i="%s" data-s="%s"><a href="%s"><time>%s</time><span><b>%s</b><em>%s</em></span><i>%s</i></a></li>' % (i, d['sort'], B.url(i), e(S.den(i)), e(R.nazva(i)), e(t), '%d&nbsp;%s' % (c, mn(c, 'скан', 'скани', 'сканів')) if c else '')
            js.append({'i': i, 'x': chystyi(d['translation'])})
        po += '<section class="k-po" id="%s" aria-labelledby="h-%s"><h2 id="h-%s">%s</h2><p>%s</p><ol>%s</ol></section>' % (k, k, k, e(h), e(l), li)
    json.dump(js, open('piiary-poshuk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    body = '''<section class="k-sh p-w" aria-label="Пошук у документах"><form id="kF" role="search"><label for="kQ">Шукати в повних перекладах усіх документів</label><div><input id="kQ" name="q" type="search" autocomplete="off" placeholder="Прізвище, село, річ або подія"><button>Знайти</button></div></form><p class="k-pi">Наприклад: %s</p></section>
<div id="kR" class="p-w k-r" hidden><p id="kN" role="status"></p><ol id="kL"></ol></div>
<div id="kU"><section class="k-vy p-w" aria-labelledby="h-vy"><h2 id="h-vy">З чого почати</h2><ul>%s</ul></section>
<div class="k-us p-w"><nav class="k-zm" aria-label="Теми"><div class="k-t" role="group" aria-label="Порядок"><button type="button" data-t="tema" aria-pressed="true">За темами</button><button type="button" data-t="rik" aria-pressed="false">За роками</button></div><ul id="kZ">%s</ul></nav><div id="kP">%s</div><div id="kY" hidden></div></div></div>''' % (
        ''.join('<button type="button">%s</button>' % e(x) for x in PIDKAZKY), vy, zm, po)
    S.RZ.stor('piiary-dokumenty.html', 'Документи', '%d рукописів і друків про дубровицьких піарів та їхніх сусідів, від 1684 до 1852 року, з перекладом українською.' % n if not (n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14)) else '%d рукописи й друки про дубровицьких піарів та їхніх сусідів, від 1684 до 1852 року, з перекладом українською.' % n,
              body, 'Документи дубровицьких піарів', 'Хроніка, листи, допити ченців, списки учнів, каталог бібліотеки, межі сіл: %d документи дубровицьких піарів за темами, з пошуком у повних перекладах.' % n)


def korotko():
    """Блок на головній сторінці піарів."""
    B, e = S.B, S.esc; n = len(S.PI)
    li = ''.join('<li><a href="piiary-dokumenty.html#%s"><b>%s</b><span>%s</span><i>%d</i></a></li>' % (k, e(h), e(l), len(L)) for k, h, l, L in POLYTSI)
    return '''<section class="k-ko" id="dokumenty" aria-labelledby="h-do"><div class="p-w"><div class="k-ko-h"><h2 id="h-do">Документи</h2><form class="p-os" action="piiary-dokumenty.html"><label for="kOq">Шукати в текстах усіх %d документів</label><div><input id="kOq" name="q" type="search" autocomplete="off" placeholder="Прізвище, село, річ або подія"><button>Знайти</button></div></form></div><ul>%s</ul></div></section>''' % (n, li)
