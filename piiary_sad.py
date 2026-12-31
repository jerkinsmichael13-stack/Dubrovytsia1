"""Сторінка «Сад» (piiary-sad.html): сад над Горинню за описами 1684–1833 років."""
import re
import piiary_storinka as S
from piiary_kluk import kalendar, FAIL as KLUK

K02, K05, RE05, L02, L05, YAK, HR, NEK, HOL, MEZ, DOP, D07, T23, BIB = (
    '1802-kostel-i-monastyr', '1805-kostel-i-monastyr', '1805-rechi-monastyria', '1802-liudy-monastyria', '1805-liudy-monastyria', '1805-yak-piiary-nabuly-strilsk',
    '1700-khronika-dubrovytskykh-piiariv', '1768-nekrolohy-dubrovytskykh-piiariv', '1783-holembiovskyi-u-shkoli-piiariv', '1790-mezhi-zemel-piiariv', '1800-dopyty-chentsiv',
    '1807-vizytatsiia-dekana', '1823-tablytsia-monastyria', '1805-kataloh-biblioteky')
STAT = 'https://zenodo.org/records/1584690'

# (рік, що записано)
ROKY = [
    ('1684', 'Фундатор Ян Кароль Дольський [[%s|віддає піарам ділянку в місті]] «на костел, монастир, школи, сади й інші монастирські будівлі».' % YAK),
    ('1697', 'При дерев’яному монастирі [[piiary-monastyr.html|вже два сади й новий ставок]]. Земля тягнеться вздовж Горині на 400 ліктів.'),
    ('1709', 'Брат Даміан [[%s|потай продає монастирську городину]]: зелень, огірки, капусту, пастернак. Потім краде коня й тікає.' % HR),
    ('1710', 'Отця Маврикія тримають закутим у льоху. Він ламає кайдани, [[%s|вішає їх на дереві в саду]] й тікає.' % HR),
    ('до 1776', 'Ректор Каспер Тшещковський [[%s|береться за сад]], який стояв занедбаний і заріс чагарником.' % NEK),
    ('1780-ті', 'Лукаш Голембйовський [[%s|пам’ятає]] «розкішний сад на три тераси з безліччю фруктів». Восени хлопці ховають фрукти в шафки про запас, а після іспитів садом гуляють пані з гостей.' % HOL),
    ('1790', 'Землемір Котл [[%s|міряє все в огорожі]]: костел, монастир, сади й двір займають 10 моргів 90 прутів, до самого рукава Горині.' % MEZ),
    ('1802', 'Візитатор [[%s|нараховує 200 фруктових дерев]].' % K02),
    ('1805', '[[%s|Дерев уже 300]]. Садівників двоє.' % K05),
    ('1807', 'Сад [[%s|чистий і впорядкований]], весь у паркані з новими стовпами, а паркан під дашком.' % D07),
    ('1823', 'У саду стоять [[%s|льодовня й альтанка]], обидві дерев’яні.' % T23),
    ('1832', 'Монастиря більше немає. Лишаються оранжерея й теплиці, і доглядати їх нікому.'),
]
# (назва, оригінал, скільки) за реєстром 1805 року
RECHI = [
    ('Рання городина', 'Розсаду тримали в скринях під склом і накривали від холоду ковпаками й матами.', [
        ('парникові скрині', 'Skrzyń Inspektowych', 9), ('парникові вікна', 'Okien Inspektowych', 21), ('скляні ковпаки на розсаду', 'Kapakow do nakrywania Flansow', 6), ('солом’яні ковпаки', 'Kapakow ze słomy na Flanse', 20), ('солом’яні мати', 'Matt słomianych', 32), ('очеретяні мати', 'Matt ze Trzciny', 20)]),
    ('Грядки', 'Воду носили цебриками. Ставки були тут-таки, у саду.', [
        ('заступи', 'Rydlow w drzewo oprawnych', 5), ('сапи', 'Grac w drzewo oprawnych', 5), ('лійки', 'Konewek do polewania', 4), ('цебрики на воду', 'Ceberkow do noszenia wody', 2), ('плетені ноші', 'Nosz wyplatanych', 3), ('кошики', 'Koszykow większych i mnieyszych', 30)]),
    ('Дерева й стрижені стіни', 'Шпалерою звали ряд дерев або кущів, підстрижений рівною стіною. Для нього в саду були окремі ножиці.', [
        ('ножиці стригти шпалери', 'Nożyce do ostrzygania Szpalerow', 1), ('криві ножі в кістяній оправі', 'Nożow krzywych w kość oprawnych', 2), ('малі пилки', 'Piłek małych', 2), ('коси на траву', 'Kos do wykoszenia Ogrodu', 2)]),
    ('На зиму', 'Серед садового знаряддя записано й усе, чим рубали, шаткували й квасили капусту.', [
        ('бочки квасити городину', 'Beczek do kwaszenia Warzywa', 22), ('шатківниці на чотири ножі', 'Szatkownic z czterma nożami', 2), ('сікачі на капусту', 'Sieczek do rąbania Kapusty', 2), ('корита рубати капусту', 'Koryt do rąbania Kapusty', 2)]),
]
# рослини зі списку 1833 року: (назва, як записано латиною)
DALI = [
    ('Продати на торгах', 'Міністерство фінансів пише, що оранжерея не дає скарбниці прибутку. Дерева й рослини хочуть пустити з торгів у Рівному.'),
    ('Віддати ліцеєві в Кременці', 'Ліцей тоді теж закривають, а його сад везуть до Києва водою. Дорогою човни мали пристати в Дубровиці й забрати рослини.'),
    ('Професор Бессер відмовляється', 'Віллібальд Бессер, який завідував кременецьким садом, проглянув список і відповів, що потрібного ліцеєві там немає.'),
    ('До київського палацового саду', 'Останнє рішення: передати все до саду при царському палаці в Києві. Чи рослини туди доїхали, стаття про цю справу не каже.'),
]


# місця на рисунку: (назва, точка у viewBox або None, текст). Точки пораховано проєкцією з hraviura_sad.py
MISTSIA = [
    ('Двері з монастиря', (292, 318), 'Коридор монастиря закінчувався дубовими дверима в сад: на завісах, із дерев’яним засувом. [[%s|1802 року]] на них був внутрішній замок, [[%s|1805-го]] висячий. Одне з двох вікон бібліотеки дивилося в сад, друге просто в костел.' % (K02, K05)),
    ('Брама з подвір’я', (584, 271), 'У сад вели [[%s|дві муровані брами]]. З монастирського подвір’я заходили крізь штахетні ворота. Друга брама виходила на вулицю і мала подвійні ворота, засув і внутрішній замок. Де вона стояла, опис не каже, тому на рисунку її немає.' % K02),
    ('Три тераси', (743, 364), 'Сад лежав на схід від монастиря і трьома терасами спускався до Горині. Як тераси з’єднувалися, описи не пояснюють: сходи на рисунку здогадні.'),
    ('Фруктові дерева', (1041, 357), '[[%s|1802 року]] фруктових дерев було 200, [[%s|1805-го]] вже 300. На рисунку їх двісті, за першим описом. [[%s|Голембйовський пам’ятав]], як восени хлопці ховали фрукти в шафки про запас.' % (K02, K05, HOL)),
    ('Два ставки', (830, 613), 'У саду було [[%s|два ставки]]. Новий ставок [[piiary-monastyr.html|згадано вже 1697 року]]. Де саме на нижній терасі вони лежали, описи не кажуть.' % K02),
    ('Паркан', (600, 649), 'Від двору сад відгороджували штахети на мурованих стовпах, з інших боків паркан із тесаного дерева. [[%s|1807 року]] паркан був під дашком і на нових стовпах, а сад тримали чистим і впорядкованим.' % D07),
    ('Горинь', (560, 796), 'Сад виходив до річки. [[%s|1790 року землемір Котл]] зміряв усе, що лежало в огорожі, разом із костелом, монастирем і двором: 10 моргів 90 прутів, до самого рукава Горині.' % MEZ),
    ('Чого тут немає', None, 'Альтанку й житло садівника [[%s|описи 1802]] і [[%s|1805 років]] називають, а [[%s|таблиця 1823 року]] ще й льодовню. Де вони стояли, ніде не сказано, тому на рисунку їх немає.' % (K02, K05, T23)),
]


def mistsia(B, e):
    return ('<div class="s-mz" role="group" aria-label="Місця в саду">%s</div><div class="s-mc" aria-live="polite">%s</div>') % (
        ''.join('<button type="button" data-p="%d" aria-pressed="%s">%s%s</button>' % (i, 'false' if i else 'true', '<i>%d</i>' % (i + 1) if x else '', e(n)) for i, (n, x, t) in enumerate(MISTSIA)),
        ''.join('<div data-p="%d"><h3>%s</h3><p>%s</p></div>' % (i, e(n), B.links(t)) for i, (n, x, t) in enumerate(MISTSIA)))


def rozriz():
    """Вид саду: hraviura_sad.py друкує vlasnyky-scans/hr-sad.webp."""
    na = ((112, 112, 'middle', 'Костел', ''), (428, 254, 'start', 'Монастир', 'M423 248L392 262'), (12, 474, 'start', 'Перша тераса', 'M132 458L172 418'), (232, 566, 'end', 'Друга тераса', 'M240 558L322 506'), (470, 690, 'end', 'Третя тераса зі ставками', 'M478 682L640 622'), (930, 814, 'middle', 'Горинь', ''))
    return '<svg viewBox="0 60 1240 770" role="img" aria-label="Вид монастирського саду з-за Горині: костел із двома вежами, до нього впритул монастир, далі сад на три тераси з двома ставками"><image class="hr" href="vlasnyky-scans/hr-sad.webp" x="0" y="60" width="1240" height="770"/><g class="na">%s</g>%s</svg>' % (''.join(('<path d="%s"/>' % l if l else '') + '<text x="%d" y="%d" text-anchor="%s">%s</text>' % (x, y, a, t) for x, y, a, t, l in na),
        ''.join('<g class="pt%s" data-p="%d" data-x="%d" role="button" tabindex="0" aria-label="%s"><circle class="zona" cx="%d" cy="%d" r="30"/><circle class="k" cx="%d" cy="%d" r="17"/><text x="%d" y="%d">%d</text></g>' % ('' if i else ' on', i, q[0], n, q[0], q[1], q[0], q[1], q[0], q[1], i + 1) for i, (n, q, t) in enumerate(MISTSIA) if q))


# аркуші паризького альбому садівничих гравюр 1802 року (Вікісховище, суспільне надбання)
_R = 'Recueil_des_planches_du_dictionnaire_encyclop%C3%A9dique_de_l%27art_aratoire_et_du_jardinage_%28IA_A038a020%29.pdf'
_RV = {51: 1747 / 1280, 53: 1771 / 1280, 57: 1747 / 1280}   # сторінка файла: висота до ширини
_RA = {51: 23, 53: 24, 57: 26}                                # номер аркуша в альбомі
def _r(p, w): return '%s8/85/%s/page%d-%dpx-%s.jpg' % (_T, _R, p, w, _R)
# оригінал у реєстрі: (сторінка, x0, x1, y0, y1 у частках сторінки, номер фігури, підпис)
RIZ = {
    'Rydlow w drzewo oprawnych': (51, .333, .535, .350, .392, '4', 'Заступ'),
    'Grac w drzewo oprawnych': (51, .49, .905, .430, .537, '11 і 12', 'Сапи'),
    'Konewek do polewania': (53, .42, .76, .380, .515, '23', 'Лійки'),
    'Nosz wyplatanych': (53, .47, .835, .100, .182, '19', 'Ноші'),
    'Koszykow większych i mnieyszych': (53, .270, .462, .520, .624, '30', 'Кошик'),
    'Nożyce do ostrzygania Szpalerow': (53, .158, .362, .105, .172, '17', 'Ножиці для шпалер'),
    'Nożow krzywych w kość oprawnych': (53, .62, .81, .765, .855, '37–39', 'Криві садові ножі'),
    'Kos do wykoszenia Ogrodu': (53, .118, .385, .381, .425, '26', 'Коса'),
    'Kapakow do nakrywania Flansow': (57, .426, .548, .795, .873, '3', 'Скляний ковпак'),
    'Kapakow ze słomy na Flanse': (57, .556, .690, .795, .878, '2', 'Солом’яний ковпак'),
    'Matt ze Trzciny': (53, .458, .842, .535, .778, '31', 'Очеретяна мата на підпорах'),
}


def vyriz(p, x0, x1, y0, y1, alt, pidpys, shyr, box=None):
    """Шматок аркуша, натиск відкриває весь аркуш; box=(ширина, висота) вписує в рамку."""
    h = _RV[p]; ar = (x1 - x0) / ((y1 - y0) * h)
    st = 'aspect-ratio:%.4f' % ar + (';width:%dpx' % min(box[0], round(box[1] * ar)) if box else '')
    kad = 'width:%.2f%%;margin:%.2f%% 0 0 %.2f%%' % (100 / (x1 - x0), -y0 * h / (x1 - x0) * 100, -x0 / (x1 - x0) * 100)
    return ('<figure class="%s"><a href="%s" data-hr="%s%s?page=%d" style="%s"><img src="%s" alt="%s" style="%s" loading="lazy" decoding="async"></a>'
            '<figcaption%s><b>%s</b><small>%s</small></figcaption></figure>') % (
        shyr, _r(p, 1280), _F, _R, p, st, _r(p, 960), alt, kad, ' hidden' if box else '', pidpys[0], pidpys[1])


def mal(orig):
    v = RIZ.get(orig)
    if not v: return ''
    p, x0, x1, y0, y1, fig, nazva = v
    return vyriz(p, x0, x1, y0, y1, nazva + ', гравюра 1802 року', (nazva, 'Паризький альбом садівничих гравюр, 1802, аркуш %d, фігура %s' % (_RA[p], fig)), 's-gr', (132, 84))


def kr(n): return '<span class="s-n" aria-hidden="true">%s</span>' % ('<i></i>' * n)


# гравюри з Вікісховища, усі в суспільному надбанні: (назва, латина зі списку, художник і видання, рядок про рослину,
# мала, велика, сторінка файла, ширина, висота, обрізання темних країв скана x0 y0 x1 y1)
_T = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/'
_F = 'https://commons.wikimedia.org/wiki/File:'
def _g(d, n, w):  # адреса зменшеної копії
    if n.endswith('.tiff') or n.endswith('.tif'): return '%s%s/%s/lossy-page1-%dpx-%s.jpg' % (_T, d, n, w, n)
    return '%s%s/%s/%dpx-%s' % (_T, d, n, w, n)
GRAVIURY = [
    ('Цариця ночі', 'Cactus grandiflorus', 'Філіп Рейнеґл, «Храм Флори» Торнтона, Лондон, 1799–1807', 'Квітка розкривається на одну ніч і до ранку в’яне.', 'e/e7', 'Night-blowing_cereus.jpg', 500, 633, None),
    ('Агава американська', 'Agave americana', '«Revue horticole», Париж, 1862. Агава в саду Монпельє', 'Цвіте раз у житті, після чого розетка гине.', '2/2a', 'Agave_americana_-_Revue_horticole_-_1862_-_vol._34.jpg', 500, 787, None),
    ('Пасифлора', 'Passiflora caerulea', '«Ботанічний журнал» Кертіса, Лондон, 1787', 'Назва означає «квітка страстей»: у її будові бачили знаряддя мук Христа.', '7/7c', 'The_Botanical_Magazine%2C_Plate_28_%28Volume_1%2C_1787%29.png', 500, 908, None),
    ('Китайська троянда', 'Hibiscus rosa-sinensis', '«Ботанічний журнал» Кертіса, 1792', 'Кожна квітка тримається день-два.', '4/44', 'The_Botanical_Magazine%2C_Plate_158_%28Volume_5%2C_1792%29.png', 500, 890, None),
    ('Деревна датура', 'Datura arborea', 'Панкрас Бесса, «Новий Дюамель», Париж, з 1801', 'Уся рослина отруйна.', 'e/ed', 'Datura_arborea_-_Stramoine_en_arbre._%28Tree_datura%29_%28NYPL_b14485031-1110797%29.tiff', 500, 824, (.01, .09, .92, .875)),
    ('Юка', 'Yucca gloriosa', 'П’єр-Жозеф Редуте, «Лілійні», Париж, 1812', 'Білі дзвоники на високій стрілці.', 'b/b4', 'Yucca_gloriosa_-_Les_liliac%C3%A9es_-_vol._6_-_pl._326.jpg', 500, 818, None),
    ('Амариліс беладонна', 'Amaryllis belladonna', 'Джейн Лаудон (1807–1858), літографія', 'Цвіте восени на голій стрілці, ще без листя.', 'a/ab', 'Jane_Loudon_-_Belladonna_Lily-_Amaryllis_belladonna_-_1955.148_-_Cleveland_Museum_of_Art.tif', 500, 646, None),
    ('Лобелія', 'Lobelia cardinalis', '«Ботанічний журнал» Кертіса, 1795', 'Родом із Північної Америки.', 'd/df', 'The_Botanical_Magazine%2C_Plate_320_%28Volume_9%2C_1795%29.png', 500, 894, None),
    ('Гранат', 'Punica granatum', 'Редуте, «Новий Дюамель»', 'Плід цілий і в розрізі.', '4/4e', 'Punica_granatum_-_Grenadier_%C3%A0_fruits_doux._%28Inside_part_of_ripe_pomegranate%29_%28NYPL_b14485031-1109258%29.tiff', 500, 813, (.045, .11, .90, .83)),
    ('Олеандр', 'Nerium oleander', 'Редуте, «Новий Дюамель»', 'Гарний і отруйний.', '9/91', 'Nerium_oleander_-_Nerion_laurier-rose_%28NYPL_b14485031-1109335%29.tiff', 500, 793, (.025, .11, .875, .855)),
    ('Фінікова пальма', 'Phoenix dactylifera', 'Редуте, «Новий Дюамель»', 'Чоловічі й жіночі квіти ростуть на різних деревах.', 'a/a1', 'Phoenix_Dactylifera_-_Palmier-Dattier._%28Date_palm%29_%28NYPL_b14485031-1109245%29.tiff', 500, 775, (.03, .09, .92, .86)),
    ('Лимон', 'Citrus limon', 'П’єр-Антуан Пуато, книжка Ріссо й Пуато про цитрусові, Париж, 1872', 'Квітне й родить водночас.', '8/86', 'Limonier_Ponzin_Risso.jpg', 500, 612, None),
]


# повний список: таблиця зі статті Мельника й Буюн (CC BY 4.0), рядки piiary-roslyny.txt:
# українська назва|назва у справі|сучасна назва ('' така сама, '-' не визначено, '?' імовірна)|O оранжерея, T теплиця і кількість ('-' без позначки)|край
# край: назва, точка на карті (координати для viewBox карти)
KRAI = [('za', 'Південна Африка', 560.9, 411.3), ('se', 'Європа й Середземномор’я', 540, 196), ('ca', 'Мексика, Центральна Америка й Кариби', 246.7, 257.4),
        ('pv', 'Південна Америка', 337.2, 379.1), ('in', 'Індія й Південно-Східна Азія', 751, 260.6), ('cn', 'Китай і Японія', 799.3, 202.6),
        ('pn', 'Північна Америка', 265.3, 186.6), ('at', 'Східна Африка й Мадагаскар', 616.1, 327.8), ('mk', 'Мадейра й Канари', 441.9, 215.5),
        ('az', 'Західна Азія', 640, 210), ('au', 'Австралія', 875.9, 411.3), ('xx', 'Без однієї батьківщини', None, None)]
HRAVIURA = {'Cactus grandiflorus': 0, 'Agave americana': 1, 'Passiflora caerulea': 2, 'Hibiscus rosa-sinensis': 3, 'Datura arborea': 4, 'Yucca gloriosa': 5,
            'Amaryllis belladonna': 6, 'Lobelia splendens': 7, 'Punica granatum': 8, 'Nerium oleander': 9, 'Phoenix dactylifera': 10, 'Citrus limon': 11}


def roslyny():
    L = [l.split('|') for l in open('piiary-roslyny.txt', encoding='utf-8').read().split('\n') if l]
    if len(L) != 172 or any(len(x) != 5 or x[4] not in [k[0] for k in KRAI] for x in L): raise SystemExit('піари, сад: перевірте список рослин')
    return L


def karta(e):
    L = roslyny(); n = {k[0]: sum(x[4] == k[0] for x in L) for k in KRAI}; nazva = {k[0]: k[1] for k in KRAI}
    kola = ''; knopky = '<button type="button" data-k="" aria-pressed="true">Усі <i>%d</i></button>' % len(L)
    for k, t, x, y in KRAI:
        knopky += '<button type="button" data-k="%s" aria-pressed="false">%s <i>%d</i></button>' % (k, e(t), n[k])
    for k, t, x, y in sorted(KRAI, key=lambda q: -n[q[0]]):
        if x is None: continue
        r = 4.2 * n[k] ** .5 + 3
        kola += '<g data-k="%s" data-x="%s" data-y="%s"><title>%s: видів %d</title><circle cx="%s" cy="%s" r="%.1f"/><text x="%s" y="%s">%d</text></g>' % (k, x, y, e(t), n[k], x, y, max(r, 11), x, y, n[k])
    li = ''
    for ukr, sp, su, kod, k in sorted(L, key=lambda x: (-int(x[3][1:] or 0), x[0].lower())):
        sch = '' if su == '' else ('<span class="t">сучасну назву не визначено</span>' if su == '-' else
                                   '<span class="t">%s <i lang="la">%s</i></span>' % ('імовірно' if su[0] == '?' else 'тепер', e(su.lstrip('?'))))
        kil = '' if kod == '-' else '<b>%s</b>' % kod[1:]
        de = {'O': 'в оранжереї', 'T': 'в теплиці'}.get(kod[0], '')
        hr = '<button type="button" class="s-pl-g" data-g="%d">Гравюра</button>' % HRAVIURA[sp] if sp in HRAVIURA else ''
        li += ('<li data-k="%s" data-t="%s" data-q="%s"><div><h4>%s</h4><i lang="la">%s</i>%s<span class="z">%s%s</span>%s</div><p>%s<small>%s</small></p></li>') % (
            k, kod[0], e(' '.join([ukr, sp, su.lstrip('?-'), nazva[k]]).lower()), e(ukr), e(sp), sch, e(nazva[k]), ', ' + de if de else '', hr, kil, 'росл.' if kil else 'без числа')
    mapa = open('piiary-roslyny-mapa.txt', encoding='utf-8').read().strip()
    return ('<div class="s-km"><h3 id="h-rodom">Звідки вони родом</h3><p class="s-gp">Коло стоїть на батьківщині рослин, число в ньому показує, скільки звідти видів. Це не місце, де їх купили: яким шляхом вони дісталися до Дубровиці, список не пояснює. Натисніть на коло або на назву краю.</p>'
            '<svg viewBox="0 50 1000 455" role="group" aria-label="Карта світу: батьківщини рослин з дубровицької оранжереї"><path class="su" d="%s"/><path class="ly" d=""/>%s<g class="du"><circle cx="563.8" cy="150.2" r="5"/><text x="563.8" y="136">Дубровиця</text></g></svg>'
            '<div class="s-kb" role="group" aria-label="Край">%s</div>'
            '<div class="s-pf"><div><label for="plQ">Пошук рослини</label><input id="plQ" type="search" autocomplete="off" placeholder="лимон або Citrus"></div>'
            '<div role="group" aria-label="Де стояли" class="s-pd"><button type="button" data-t="" aria-pressed="true">Усі</button><button type="button" data-t="O" aria-pressed="false">Оранжерея</button><button type="button" data-t="T" aria-pressed="false">Теплиці</button></div><output id="plN" aria-live="polite">Видів: %d</output></div>'
            '<ul id="plL">%s</ul><p id="pl0" hidden>Такої рослини в списку немає.</p><button type="button" id="plVsi" hidden>Показати всі</button></div>') % (mapa, kola, knopky, len(L), li)


def graviury(e):
    li = ''
    for name, lat, hud, pro, d, n, w, h, crop in GRAVIURY:
        x0, y0, x1, y1 = crop or (0, 0, 1, 1)
        ar = (x1 - x0) * w / ((y1 - y0) * h)
        kad = ('width:%.2f%%;margin:%.2f%% 0 0 %.2f%%' % (100 / (x1 - x0), -y0 * h / w / (x1 - x0) * 100, -x0 / (x1 - x0) * 100))
        velyka = 'https://upload.wikimedia.org/wikipedia/commons/%s/%s' % (d, n) if n == 'Limonier_Ponzin_Risso.jpg' else _g(d, n, 1280)
        li += ('<figure><a href="%s" data-hr="%s%s" style="width:%.1f%%;aspect-ratio:%.4f"><img src="%s" srcset="%s 500w, %s 960w" sizes="(max-width:560px) 45vw, (max-width:1000px) 30vw, 290px" alt="%s, старовинна ботанічна гравюра" style="%s" loading="lazy" decoding="async"></a>'
               '<figcaption><b>%s</b><i lang="la">%s</i><span>%s</span><small>%s</small></figcaption></figure>') % (
            velyka, _F, n, min(100, ar * 150), ar, _g(d, n, 500), _g(d, n, 500), _g(d, n, 960) if n != 'Limonier_Ponzin_Risso.jpg' else velyka, e(name), kad, e(name), e(lat), e(pro), e(hud))
    return li


def sad():
    B, R, e = S.B, S.R, S.esc
    # звірка: числа й імена мають бути в документах
    c = lambda i: re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', B.BY[i]['translation'])); o = re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', ' '.join(s['html'] for s in B.BY[RE05]['screens'])))
    for i, L in ((K02, ['Фруктових дерев 200', 'три тераси з двома ставками', 'житло садівника', 'двері до саду з дерев’яним засувом']), (K05, ['Фруктових дерев 300', 'із висячим замком']), (T23, ['льодовня з альтанкою']), (L02, ['Семен Кузьмів підданий 37 15 садівник', 'Лаврін Лукшанів підданий 21 5 садівник']), (L05, ['Бенедикт Потентовський 30 1 200 злотих', 'Семен Кузьмів 38 16 20 злотих']),
                 (DOP, ['влітку городину в саду', 'Садівник порядний, окремий, німець']), (D07, ['Єжи Біодунський, 67 років', 'паркан накрито дашком']), (MEZ, ['10 моргів 90 прутів']), (HOL, ['Клюка я читав при місячному світлі', 'розкішний сад на три тераси'])):
        for q in L:
            if q not in c(i): raise SystemExit('піари, сад: немає «%s» у %s' % (q, i))
    for _, _, L in RECHI:
        for t, p, n in L:
            if not re.search(re.escape(p) + r'[^\d]{0,16} %d ' % n, o): raise SystemExit('піари, сад: перевірте «%s» %d' % (p, n))
    li = ''.join('<li><time>%s</time><p>%s</p></li>' % (y, B.links(t)) for y, t in ROKY)
    for k in RIZ:
        if k not in [p for _, _, L in RECHI for _, p, _ in L]: raise SystemExit('піари, сад: малюнок без речі «%s»' % k)
    re_ = ''.join('<div><h3>%s</h3><p>%s</p><ul>%s</ul></div>' % (e(h), e(t), ''.join('<li%s><b>%d</b><span>%s <i lang="pl">%s</i></span>%s%s</li>' % (' class="z"' if p in RIZ else '', n, e(a), e(p), kr(n), mal(p)) for a, p, n in L)) for h, t, L in RECHI)
    da = ''.join('<li><h3>%s</h3><p>%s</p></li>' % (e(a), e(t)) for a, t in DALI)
    f = lambda n, a, cap, u: S.fig('vlasnyky-scans/' + n, a, cap, u)
    body = '''<section class="s-r" aria-label="Який був сад"><div class="p-w"><figure>%s<figcaption>Сучасний рисунок. Монастир, костел, межі саду й річку взято з плану 1855 року, тераси, ставки, огорожі та двісті дерев з опису 1802 року. Натисніть на позначку з числом, щоб прочитати, що про це місце кажуть описи.</figcaption></figure>
<div class="s-o">%s%s</div></div></section>
<section class="s-ro p-w" id="roky" aria-labelledby="h-roky"><h2 id="h-roky">Рік за&nbsp;роком</h2><ol>%s</ol></section>
<section class="s-li" id="sadivnyky" aria-labelledby="h-sadivnyky"><div class="p-w"><h2 id="h-sadivnyky">Хто доглядав сад</h2><div class="s-lg"><div class="p-tx">%s</div><ul>%s</ul></div></div></section>
<section class="s-re" id="znariaddia" aria-labelledby="h-znariaddia"><div class="p-w"><h2 id="h-znariaddia">Що було в&nbsp;садівника</h2><div class="s-rh"><p class="p-tx">%s</p>%s</div><div class="s-rg">%s</div>%s</div></section>
<section class="s-cal" id="kalendar" aria-labelledby="h-kalendar"><div class="p-w"><h2 id="h-kalendar">Календар садівника</h2>%s</div></section>
<section class="s-or" id="oranzhereia" aria-labelledby="h-oranzhereia"><div class="p-w"><h2 id="h-oranzhereia">Оранжерея</h2><div class="p-tx">%s</div><h3 id="h-hraviury">Які вони на&nbsp;вигляд</h3><p class="s-gp">Рослини зі списку на гравюрах із ботанічних книжок і журналів. Це не малюнки з Дубровиці, а європейські видання свого часу й трохи пізніші. Натисніть на гравюру, щоб роздивитися її зблизька.</p><div class="s-gv">%s</div>%s</div></section>
<section class="s-da p-w" id="kudy" aria-labelledby="h-kudy"><h2 id="h-kudy">Куди поділися рослини</h2><p class="p-tx">%s</p><ol>%s</ol></section>
<section class="s-kn" id="knyzhky" aria-labelledby="h-knyzhky"><div class="p-w"><h2 id="h-knyzhky">Книжки про&nbsp;рослини</h2><div class="s-kg"><div class="p-tx">%s<figure class="s-zi"><a href="%s" data-hr="%s"><img src="%s" width="500" height="811" alt="Титульний аркуш «Зільника» Шимона Сиренія 1613 року" loading="lazy" decoding="async"></a><figcaption>Титульний аркуш «Зільника» Сиренія, 1613. Знімок з іншого примірника того самого видання.</figcaption></figure></div><ul>%s</ul></div></div></section>
<section class="p-w p-dz" aria-labelledby="h-sdz"><h2 id="h-sdz">Джерела</h2><ul>%s</ul></section>''' % (
        rozriz(),
        '<div>%s</div>' % mistsia(B, e),
        f('viz1805-141.webp', 'Розгорнута книга на блакитному папері, рукопис польською', 'Опис саду 1802 року. На лівій сторінці внизу: «Przy tym Klasztorze Ogród Owocowy na Wschod, o trzech piątrach»', B.url(K02)),
        li,
        S.teksty(['1800 року візитатор розпитував ченців, і [[%s|один сказав]], що садівник тут «порядний, окремий, німець». Імені він не назвав. Влітку городину в саду доглядав ще й брат Єжи Біодунський. Через сім років йому було 67, і він [[%s|далі дбав про сад]].' % (DOP, D07),
                  'Бенедикт Потентовський 1805 року служив тут перший рік, а діставав двісті злотих, [[%s|найбільше з усіх слуг монастиря]]. Семен Кузьмів, кріпак, працював у саду вже шістнадцять років і діставав двадцять злотих.' % L05]),
        ''.join('<li><b>%s</b><span>%s</span></li>' % (a, t) for a, t in [
            ('Семен Кузьмів', 'кріпак. 1802 року йому 37, у саду 15 років. 1805-го дістає 20 злотих, збіжжя й одяг, живе на монастирській землі в місті'), ('Лаврін Лукшанів', 'кріпак. 1802 року йому 21, у саду працює від шістнадцяти'),
            ('Бенедикт Потентовський', '1805 року йому 30, служить рік. 200 злотих, стіл і помешкання в монастирі'), ('Єжи Біодунський', 'чернець без священства, брат від святого Алоїзія. Дбав про трапезну, льохи й город, а 1807 року про сад')]),
        B.links('1805 року візитатори записали [[%s|все садове знаряддя]], навіть кошики. З переліку видно, що ранню городину тут вирощували під склом.' % RE05) + ' Біля частини речей стоять малюнки з паризького альбому садівничих гравюр 1802 року: такими ці речі тоді були у Франції. Натисніть на малюнок, щоб побачити весь аркуш.',
        f('viz1805-262.webp', 'Рукописний перелік садового знаряддя на блакитному папері', '«Naczynia Ogrodowe», садове знаряддя: ліва сторінка, 1805 рік', B.url(RE05)), re_,
        vyriz(57, .086, .850, .092, .399, 'Город із грядками під ковпаками, гравюра 1802 року', ('Город із грядками під ковпаками', 'Так його зобразив паризький альбом 1802 року, аркуш 26. Це не Дубровиця'), 's-ho'),
        kalendar(e),
        S.teksty(['В описах 1802 і 1805 років оранжереї ще немає, є лише парники. Коли монастир закривали, рослин було вже стільки, що про них завели окрему справу.',
                  '2013 року ботаніки Віктор Мельник і Людмила Буюн [[%s|надрукували список із неї]] з сучасними назвами: 172 види з 59 родин. 119 видів стояли в оранжереї, решта в теплицях.' % STAT,
                  'Біля назв записано, скільки було таких рослин, разом понад 350. Найбільше було лимонів, 33, кипарисів, 22 (два великі й двадцять малих), гортензій, 20, і гвоздик, 15. За батьківщиною перша Південна Африка: звідти кожен четвертий вид. Найбільшою родиною були геранієві, 16 видів.']),
        graviury(e), karta(e),
        'Після повстання 1831 року монастир закрили, і теплиці лишилися без догляду. Далі їхню долю вирішували листами.', da,
        S.teksty(['У [[%s|каталозі бібліотеки 1805 року]] є окремі розділи про природу й господарство.' % BIB,
                  'Голембйовський згадував, що малим [[%s|читав Клюка при місячному світлі]], коли бракувало свічки. Кшиштоф Клюк писав саме про рослини, звірів і господарство.' % HOL]),
        'https://upload.wikimedia.org/wikipedia/commons/1/13/Szymon_Syrenski-Zielnik_1613.gif', _F + 'Szymon_Syrenski-Zielnik_1613.gif', _g('1/13', 'Szymon_Syrenski-Zielnik_1613.gif', 500),
        ''.join('<li><b>%s</b><span>%s</span></li>' % (a, t) for a, t in [
            ('Зільник Шимона Сиренія', 'Краків, 1613. Найстаріша книжка про рослини в монастирі'), ('Клюк, «Про рослини та догляд за ними»', 'Варшава, 1777, три томи'), ('Дюамель, «Твір про рільництво»', 'Вільно, 1770, два томи'),
            ('Юндзілл, «Ботаніка»', 'Вільно, 1799, два томи. Автор теж був піаром'), ('«Англійський хлібороб»', 'Париж, 1801, вісімнадцять томів'), ('Бюффон, «Природнича історія»', 'Париж, 1802, вісімдесят томів')]),
        ''.join('<li>%s</li>' % B.links(x) for x in [
            '[[%s|Опис костелу й монастиря]] 1802 року і [[%s|1805 року]], [[%s|реєстр речей]] 1805 року, списки людей [[%s|1802]] і [[%s|1805]] років.' % (K02, K05, RE05, L02, L05),
            '[[%s|Хроніка колегії]], [[%s|некрологи]], [[%s|спогади Голембйовського]], [[%s|обхід меж 1790 року]], [[%s|допити 1800 року]], [[%s|візитація 1807 року]], [[%s|таблиця 1823 року]].' % (HR, NEK, HOL, MEZ, DOP, D07, T23),
            'В. І. Мельник, Л. І. Буюн, [[%s|«Колекція тропічних та субтропічних рослин Дубровицького монастиря піарів XIX ст.»]], «Інтродукція рослин», 2013, № 3. Справа 1833 року лежить у Києві: ЦДІАК, ф. 442, оп. 65, спр. 165.' % STAT,
            'Список рослин, їхні латинські назви, кількість і батьківщини взято з цієї статті (ліцензія CC BY 4.0). Українські назви й поділ за краями зроблено для цієї сторінки. Обриси суші: Natural Earth.',
            'Календар садівника: Кшиштоф Клюк, «Roślin potrzebnych, pożytecznych, wygodnych, osobliwie kraiowych… utrzymanie, rozmnożenie, i zażycie», том І, Варшава, 1777, с. 329–342, [[%s|примірник на Вікісховищі]].' % KLUK,
            'Малюнки садового знаряддя й города: «Recueil des planches du dictionnaire encyclopédique de l’art aratoire et du jardinage», Париж, 1802, аркуші 23, 24, 26.',
            'Гравюри взято з Вікісховища, вони в суспільному надбанні. У перегляді кожної є посилання на файл.']))
    S.RZ.stor('piiary-sad.html', 'Монастирський сад', 'Три тераси над Горинню, фруктові дерева, парники, а потім і оранжерея з агавами та лимонами. Що про них записано від 1684 до 1833 року.', body,
              'Сад дубровицьких піарів', 'Монастирський сад над Горинню: три тераси, 300 фруктових дерев, садівники, знаряддя 1805 року, оранжерея зі 172 видами рослин і куди їх хотіли вивезти 1833 року.')
