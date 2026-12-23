"""Сторінки розділу «Князі й власники», крім сторінок документів: головна зі шкалою, каталог, хроніки, князь Юрій, печатки.
Викликає build_vlasnyky.py; B — його модуль (дати, адреси, посилання). Тексти: vlasnyky_zmist.py і vlasnyky_holovne.json.
Стилі vlasnyky-rozdil.css, скрипт vlasnyky-rozdil.js, мініатюри vlasnyky_mini.py."""
import json, os, re
from PIL import Image
import meta_tags
import vlasnyky_mini as M
from vlasnyky_zmist import *

B = None                       # модуль build_vlasnyky, задається при запуску
H = json.load(open('vlasnyky_holovne.json', encoding='utf-8'))
VER = '1'
EPOKHY = H['period']
TEMY = H['tematy']['perelik']
DTEM = {**H['tematy']['dokumenty'], **H['tematy']['inshi_storinky']}
VL = {v['id']: v for v in H['vlasnyky']}
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
RIM = {10: 'X', 11: 'XI', 12: 'XII', 13: 'XIII', 14: 'XIV', 15: 'XV', 16: 'XVI', 17: 'XVII', 18: 'XVIII', 19: 'XIX', 20: 'XX'}


def esc(s): return B.esc(s)


def rozmir(f):
    with Image.open(f) as i: return i.size


def img(f, alt='', cls='', lazy=True, pos='', sizes=''):
    w, h = rozmir(f)
    return '<img src="%s" width="%d" height="%d" alt="%s"%s%s%s>' % (
        f, w, h, esc(alt), ' class="%s"' % cls if cls else '', ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high" decoding="async"',
        ' style="object-position:%s"' % pos if pos else '')


# ---------- документи ----------
def rik(i):
    return int(B.BY[i]['sort'][:4]) if i in B.BY else {'plater': 1775}.get(i) or int(EXT[i][3][:4])


def nazva(i): return B.BY[i]['title'] if i in B.BY else EXT[i][2]
def data(i): return B.date(B.BY[i]) if i in B.BY else EXT[i][1]


def oryhinal(i, n=150):
    """Початок оригінального тексту: ним показуємо документ, коли скана на сайті немає."""
    if i not in B.BY: return B.plain(EXT[i][4] if len(EXT[i]) > 4 else EXT[i][2])[:n]
    t = B.plain(re.sub(r'<p class="ak-(label|skip|ptitle)">.*?</p>', ' ', ' '.join(s['html'] for s in B.BY[i]['screens'][:2]), flags=re.S)) or nazva(i)
    return t[:n].rsplit(' ', 1)[0]


def arkush(i, lazy=True):
    """Мініатюра документа: скан або, коли скана немає, аркуш із першими словами оригіналу."""
    f = M.dokument(B.BY[i]) if i in B.BY else ''
    if f: return '<span class="vr-a">%s</span>' % img(f, '', lazy=lazy)
    return '<span class="vr-a vr-a--t" aria-hidden="true">%s</span>' % esc(oryhinal(i))


def spysok(ids, cls=''):
    return '<ul class="vr-ds%s">%s</ul>' % (cls and ' ' + cls, ''.join(
        '<li data-y="%d"><a href="%s">%s<span><time>%s</time><b>%s</b></span></a></li>' % (rik(i), B.url(i), arkush(i), esc(data(i)), esc(nazva(i))) for i in ids))


def pidpys(f):
    """Підпис до зображення за файлом: з якого документа скан."""
    for k, p in PORTRETY.items():
        if p['src'] == f: return p['cap'] + ' Національний музей у Варшаві.', p['page']
    for s in PECH['items']:
        for n, alt, cap in s['pics'] + s.get('more', []):
            if f.endswith('/%s.webp' % n): return cap, 'vlasnyky-pechatky.html#' + s['id']
    for d in B.DOCS:
        if f in (d.get('scans') or []): return '%s. %s' % (d['title'], B.date(d)), B.url(d['id'])
    return {'herb-plater.webp': ('Герб роду Плятерів', 'plater.html'), 'plater-smert-ignacy-1854.jpg': ('Метричний запис про смерть графа Ігнація Плятера, 1854 рік', 'plater.html'),
            'worobin-1918-sprava.webp': ('Обкладинка судової справи про події у Воробині 1918 року', 'worobin-1918.html'),
            'worobin-biblioteka-portyk-1937.jpg': ('Воробин, будинок із портиком, 1937 рік', 'plater.html')}.get(f, ('', ''))


# ---------- каркас сторінки ----------
NAV = [('vlasnyky.html', 'Шкала часу'), ('vlasnyky-do-1558.html', 'До 1558'), ('vlasnyky-1558-1780.html', '1558–1780'), ('vlasnyky-1780-1939.html', '1780–1939'),
       ('knyaz-yurii.html', 'Князь Юрій'), ('vlasnyky-pechatky.html', 'Печатки й підписи'), ('vlasnyky-dokumenty.html', 'Усі документи')]


def secnav(cur):
    """Спільна навігація розділу; cur — адреса поточної сторінки. Стилі: .vr-nav."""
    return '<nav class="vr-nav" aria-label="Розділ «Князі й власники»"><div>%s</div></nav>' % ''.join(
        '<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == cur else '', esc(t)) for u, t in NAV)


def friz(strips):
    """Ряд вирізів у обкладинці: (файл, опис, адреса, рік, підпис, частка ширини, положення)."""
    out = ''
    for k, (f, alt, u, y, cap, w, pos) in enumerate(strips):
        out += '<a class="vr-fr" href="%s" style="--w:%s">%s<span><b>%s</b>%s</span></a>' % (u, w, img(M.vyriz(f), alt, lazy=k > 2, pos=pos), esc(y), esc(cap))
    return '<div class="vr-friz">%s</div>' % out


def posh(cls=''):
    return '''<form class="vr-q%s" action="vlasnyky-dokumenty.html" role="search"><label for="vrQ">Пошук у документах розділу</label>
<div><input id="vrQ" name="q" type="search" autocomplete="off" placeholder="Рік, ім’я або місце" role="combobox" aria-expanded="false" aria-controls="vrQr" aria-autocomplete="list"><button type="submit">Знайти</button></div>
<div class="vr-qr" id="vrQr" role="listbox" aria-label="Знайдене" hidden></div></form>''' % cls


def page(fn, title, desc, body, hero, og=None):
    out = '''<!DOCTYPE html>
<html lang="uk" data-theme="light">
<head>
%s<meta charset="UTF-8">
    <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
    <link rel="icon" type="image/x-icon" href="favicon.ico">
    <link rel="manifest" href="site.webmanifest">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
    <meta name="description" content="%s">
    <title>%s — Дубровиця · Цифровий архів</title>%s
    <script>!function(){var t=localStorage.getItem('theme')||'light',d=document.documentElement;d.setAttribute('data-theme',t);d.classList.add('vr-js')}()</script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Manrope:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="app.css?v=15">
    <link rel="stylesheet" href="ds.css?v=3">
    <link rel="stylesheet" href="vlasnyky-rozdil.css?v=%s">
</head>
<body class="vr-body">
%s
%s
<main class="vr">
%s
%s
</main>
%s
<script src="app.js?v=20"></script>
<script src="vlasnyky-rozdil.js?v=%s"></script>
</body>
</html>
''' % (B.GTAG, esc(desc[:300]), esc(title), '\n    <meta property="og:image" content="%s">' % og if og else '', VER, B.HEADER, secnav(fn), hero, body, B.FOOTER, VER)
    open(fn, 'w', encoding='utf-8').write(meta_tags.fix(out, fn))


def hero(h1, lede, crumbs, strips, extra='', cls=''):
    return '<header class="vr-hero%s"><div class="vr-hero-t"><nav class="vr-cr" aria-label="Навігаційний ланцюжок">%s</nav><h1>%s</h1><p class="vr-lede">%s</p>%s</div>%s</header>' % (
        cls, crumbs, h1, esc(lede), extra, friz(strips))


# ---------- шкала ----------
# рік → відсоток ширини; роки двох половин і XV–XVIII століття ширші, бо там більшість записів
VUZLY = [(1005, 0), (1184, 5), (1223, 11), (1450, 18.5), (1558, 36), (1674, 72), (1780, 88), (1939, 100)]
# події над шкалою: рік, підпис, власник (id), вага для показу здалеку
PODII = [(1005, 'Грамота про Турівську єпископію', 'do-1184', 5), (1184, 'Похід князя Гліба', 'udil', 1), (1223, 'Калка', 'udil', 1), (1481, 'Страта князя Івана', 'ivan', 1),
         (1509, 'Ярмарок при замку', 'yurii', 4), (1528, 'Дім у Вільні', 'yurii', 5), (1537, 'Заповіт князя Юрія', 'yurii', 4), (1556, 'Заповіт князя Семена', 'semen', 3),
         (1558, 'Поділ навпіл', 'mariia', 1), (1578, 'Курбський зрікається Дубровиці', 'kurbskyi', 2), (1623, 'Заславський забирає половину', 'teodora', 5), (1650, 'Убито Марціна Борека', 'firlei', 3),
         (1674, 'Половини в одних руках', 'dolskyi', 1), (1712, 'Інвентар міста', 'vyshnevetskyi', 4), (1750, 'Поділ спадщини Вишневецьких', 'bzhostovski', 5), (1780, 'Плятери стають власниками', 'plateri', 2),
         (1918, 'Убито двох Плятерів', 'braty', 2)]
# документи половин, яких немає в стрічці, але про які пише хроніка саме цієї половини
DODATKOVI = {'mariia': ['1569-borh-kniazia-kurtsevycha'], 'anna': ['1568-kyrdeieva-zabrala-vozy'], 'yan-montovt': [], 'barbara': ['1585-firlei-proty-kozynskykh'],
             'kyrdei': ['1599-dekret-kyrdei-hat'], 'narushevychi': ['1644-pobyti-bobry-na-horyni', '1644-inventar-polovyny-mista'], 'kurbskyi': ['1578-reiestr-maina-mariyi-holshanskoi'],
             'firlei': ['1650-rechi-boreka-pinsk'], 'braty': [], 'filip-ihnatsii': [], 'vitold': []}
DO1184 = dict(id='do-1184', sp=(1005, 1184), r=2, y='до 1184', t='Імен власників не знаємо',
              d='Грамота, датована 1005 роком, називає Дубровицю серед міст Турівської єпископії, але відома вона лише зі списку XVII століття. У XII столітті місто належало до Турово-Пінської землі. Перший князь, якого літопис прямо називає дубровицьким, — Гліб Юрійович, 1184 рік.',
              s='Уставна грамота Турівської єпископії; про Турово-Пінську землю пише Енциклопедія історії України.', docs=['1005-turivska-hramota'], more=('vlasnyky-do-1558.html#r1', 'Перша згадка: 1005 чи 1184 рік'))


def vlasnyky():
    """Усі відтинки за порядком: (смуга, запис)."""
    out = [('w', DO1184)]
    for lane, k in (('w', 'top'), ('m', 'maria'), ('a', 'anna'), ('w', 'bottom')):
        out += [(lane, s) for s in RIBBON[k]]
    return out


def dok_vlasnyka(lane, s):
    ids = list(s.get('docs', [])) + DODATKOVI.get(s['id'], [])
    if lane == 'w':
        a, b = s['sp']
        ids += [d['id'] for d in B.DOCS if a <= int(d['sort'][:4]) < b or (b == 1939 and int(d['sort'][:4]) >= a)]
        ids += [k for k in ('inventar-1780',) if a <= rik(k) < b]
    return sorted(set(ids), key=lambda i: B.BY[i]['sort'] if i in B.BY else EXT[i][3] if len(EXT[i]) > 3 else '1775')


SMUHY = {'w': '', 'm': 'Половина Марії', 'a': 'Половина Анни'}


def zapys(lane, s):
    """Картка власника: зображення, хто це, на чому тримається запис, документи."""
    v = VL.get(s['id'], {}); z = v.get('zobrazhennia'); ids = dok_vlasnyka(lane, s)
    if s.get('pic'): z = z or None
    fig = ''
    if z:
        cap, u = pidpys(z['fail'])
        fig = '<figure class="vr-o-f"><a href="%s">%s</a><figcaption>%s</figcaption></figure>' % (u or v.get('url') or '#', img(M.opys(z, s['id']), z['alt']), esc(cap))
    elif ids:
        g = v.get('dokument') if v.get('dokument') in ids else ids[0]
        fig = '<figure class="vr-o-f vr-o-f--t"><a href="%s" aria-label="%s"><span lang="mul">%s</span></a><figcaption>%s. %s</figcaption></figure>' % (B.url(g), esc(nazva(g)), esc(oryhinal(g, 260)), esc(nazva(g)), esc(data(g)))
    more = '<p class="vr-o-m"><a href="%s">%s</a></p>' % s['more'] if s.get('more') else ''
    dl = '<div class="vr-o-d"><h4>%s</h4>%s</div>' % (('Документи: %d' % len(ids)) if len(ids) > 1 else 'Документ', spysok(ids)) if ids else ''
    return '<div class="vr-o%s">%s<div class="vr-o-t">%s<p class="vr-o-y">%s</p><h3>%s</h3><p>%s</p><p class="vr-o-s"><strong>На чому тримається запис.</strong> %s</p>%s</div>%s</div>' % (
        '' if fig else ' vr-o--n', fig, '<p class="vr-o-h vr-o-h--%s">%s</p>' % (lane, SMUHY[lane]) if SMUHY[lane] else '', esc(s['y']), esc(s['t']), B.links(s['d']), B.links(s['s']), more, dl)


FORK = {'dvi-polovyny': '<svg class="vr-fork" viewBox="0 0 30 24" aria-hidden="true"><path fill="var(--vr-m)" d="M0 0H15C15 12 13 14 13 24H0Z"/><path fill="var(--vr-a)" d="M30 0H15C15 12 17 14 17 24H30Z"/></svg>',
        'dolskyi-vyshnevetski': '<svg class="vr-fork" viewBox="0 0 30 24" aria-hidden="true"><path fill="var(--vr-m)" d="M0 0H13C13 8 15 10 15 13H0Z"/><path fill="var(--vr-a)" d="M30 0H17C17 8 15 10 15 13H30Z"/><path fill="var(--vr-w)" d="M0 13H30V24H0Z"/></svg>'}


def shkala():
    items = {s['id']: (l, s) for l, s in vlasnyky()}
    used, html = set(), ''
    for e in EPOKHY:
        ids = (['do-1184'] if e['id'] == 'udilni' else []) + [i for i in e['vlasnyky'] if i in items]
        ids.sort(key=lambda i: (items[i][1]['sp'][0], items[i][0] != 'm')); used |= set(ids)
        li = ''
        for i in ids:
            l, s = items[i]; k = 'dhu'[s.get('r', 0)]
            li += '<li id="%s" class="vr-ow vr-ow--%s vr-ow--%s"><details><summary><span class="vr-ow-y">%s</span><span class="vr-ow-n">%s</span>%s</summary>%s</details></li>' % (
                i, l, k, esc(s['y']), esc(s['t']), '<span class="vr-ow-h">%s</span>' % SMUHY[l] if SMUHY[l] else '', zapys(l, s))
        z = e['zobrazhennia']; cap, u = pidpys(z['fail'])
        kl = [i for i in e['kliuchovi'] if i in B.BY or i in EXT]
        body = '<div class="vr-o vr-o--e"><figure class="vr-o-f"><a href="%s">%s</a><figcaption>%s</figcaption></figure><div class="vr-o-t"><p class="vr-o-y">%s</p><h3>%s</h3><p class="vr-o-l">%s</p><p class="vr-o-s"><strong>Хто володів.</strong> %s.</p><p class="vr-o-m"><a href="%s">Читати хроніку цих років</a><a href="vlasnyky-dokumenty.html?e=%s">Усі документи цих років</a></p></div><div class="vr-o-d"><h4>Головні документи</h4>%s</div></div>' % (
            u or e['chytaty'], img(M.opys(z, e['id']), z['alt']), esc(cap), esc(e['roky']), esc(e['nazva']), esc(e['tekst']), esc(e['khto'].rstrip('.')), e['chytaty'], e['id'], spysok(kl))
        lane2 = e['id'] in ('dvi-polovyny', 'zastavy')
        html += '<li class="vr-ep%s%s" id="ep-%s"><details><summary><span class="vr-ep-y">%s</span><span class="vr-ep-n">%s</span><span class="vr-ep-k">%s</span></summary>%s<ol class="vr-ows">%s</ol></details>%s</li>' % (
            ' vr-ep--2' if lane2 else '', ' vr-ep--f' if e['id'] == 'dvi-polovyny' else ' vr-ep--z' if e['id'] == 'dolskyi-vyshnevetski' else '', e['id'], esc(e['roky']), esc(e['nazva']), esc(e['khto']), body, li, FORK.get(e['id'], ''))
    assert used == set(items), set(items) - used
    segs = [dict(i=s['id'], a=s['sp'][0], b=s['sp'][1], l=l, k='dhu'[s.get('r', 0)], n=VL.get(s['id'], {}).get('imia', s['t']), c=VL.get(s['id'], {}).get('korotko', s['t']), y=s['y'], t=s['t'],
                 v=VL.get(s['id'], {}).get('vazhlyvist', '')) for l, s in vlasnyky()]
    segs[0].update(n='Невідомо', c='Невідомо')
    allid = [d['id'] for d in B.DOCS] + [k for k, v in EXT.items() if len(v) > 4]
    docs = sorted([[rik(i), B.url(i), data(i), nazva(i), (M.dokument(B.BY[i]) if i in B.BY else '').replace('vlasnyky-scans/mini/', '')] for i in allid], key=lambda d: d[0])
    D = dict(v=VUZLY, s=segs, d=docs, p=PODII, e=[dict(i=e['id'], a=e['vid'], b=e['do'] if e['id'] != 'dvi-polovyny' else 1613, n=e['nazva'], y=e['roky']) for e in EPOKHY])
    return '''<div class="vr-tl" id="vrTl">
<ol class="vr-eps" id="vrEps">%s</ol>
<script type="application/json" id="vrTd">%s</script></div>''' % (html, J(D))


# ---------- головна ----------
KALKA = [('Князі над Калкою', 'Мстислав Романович, його зять Андрій та Олександр стоять над річкою.'), ('Острог', 'Вони роблять укріплення з кілля і б’ються з нього три дні.'),
         ('Облога', 'Двоє татарських воєвод стають під острогом.'), ('Присяга Плоскині', 'Воєвода бронників Плоскиня цілує хрест, що князів не вб’ють.'),
         ('Зрада', 'Князів видають, а людей в укріпленні вирубують.'), ('Бенкет', 'Князів кладуть під дошки й сідають на них обідати.')]
# хто що дістав 1558 року: vlasnyky_zmist.py, розділ «Поділ 1558 року»
PODIL = [('m', 'Марія', 'половину Дубровиці, Колки, Білятичі, Любиковичі, Бережки, Воробин, Сельце, монастир святого Миколая під Дубровицею, Кривицю та Крупу', 'mariia'),
         ('a', 'Анна', 'другу половину міста з передмістям Новосілки, а також Плоску, Стрільськ, Лютиничі, Золоте, Велюнь, Мочулище, Залішани, Нивецьк, Сохи, Берестечко та інші села', 'anna')]
PECHATKY = [('syhnet1701', 'Червона сургучна печатка: щит із хрестом, півмісяцем і зіркою під короною', 'Михайло Вишневецький, 1701', 'vyshnevetskyi'),
            ('syhnet1707', 'Червона сургучна печатка з гербом під короною, по боках пальмові гілки', 'Анна Дольська, 1707', 'dolska'),
            ('syhnet1591', 'Кругла печатка, витиснута на папері, з написом по колу', 'Зофія Гольшанська, 1591', 'zofiia'),
            ('syhnet1710', 'Чорна сургучна печатка з діркою посередині', 'Бланк Анни Дольської', 'dolska')]


def shche(ids):
    if not ids: return ''
    ul = '<ul class="vr-sh">%s</ul>' % ''.join('<li><a href="%s"><time>%s</time> %s</a></li>' % (B.url(i), esc(data(i)), esc(nazva(i))) for i in ids)
    return ul if len(ids) < 3 else '<details class="vr-shd"><summary>Ще документи про це, %d</summary>%s</details>' % (len(ids), ul)


def tekst(n, d=None, z='h3'):
    """Рік, заголовок, кілька речень і пов’язані документи одного сюжету."""
    t = n['tekst'] if len(n['tekst']) > 5 else re.match(r'.{0,320}[.!?](?=\s|$)', B.plain(B.BY[n['id']]['summary']), re.S).group(0)
    dt = '<figure class="vr-nm">%s<figcaption>%s</figcaption></figure>' % (img(M.opys(d['detal'], 'nazva-' + d['rik'], 800), d['detal']['alt']), esc(d['detal']['primitka'].split('; ')[0].split(' Зображення')[0].rstrip('.') + '.')) if d else ''
    return '<p class="vr-n-y">%s</p><%s><a href="%s">%s</a></%s><p>%s</p>%s%s' % (esc(n['rik']), z, n['url'], esc(n['zaholovok']), z, esc(t), dt, shche(n.get('shche', [])))


def holovne():
    N = {n['id']: n for n in H['naivazhlyvishe']}
    pop = lambda k: N.pop(k)
    film = ''.join('<li>%s<b>%s</b><span>%s</span></li>' % (img(M.vyriz('kalka%d' % (k + 1)), ''), esc(a), esc(b)) for k, (a, b) in enumerate(KALKA))
    k = pop('1223-kalka-u-maliunkakh')
    a = pop('1184-knyaz-hlib-u-litopysi'); s81 = pop('1481-strata-kniazia-ivana'); yar = pop('1509-yarmarok-pry-zamku-dubrovytsi'); dim = pop('1528-dim-u-vilni')
    z37 = pop('1537-zapovit-kniazia-yuriia'); z56 = pop('1556-zapovit-kniazia-semena'); pod = pop('podil-1558'); kur = pop('1578-kurbskyi-vidmovliaietsia-vid-dubrovytsi')
    bor = pop('1650-kvytantsiia-biletskoi'); pech = pop('pechatky'); dol = pop('1707-zapovit-anny-dolskoi'); inv = pop('1712-inventar-dubrovytsi'); pl = pop('1782-dilchyi-zapys-plateriv')
    zvid = lambda n, f, alt, cls='': '<a class="vr-n-i%s" href="%s">%s</a>' % (cls, n['url'], img(M.vyriz(f), alt))
    halves = ''.join('<div class="vr-pd-%s"><h4>%s</h4><p>%s</p><a href="#%s">Хто володів цією половиною далі</a></div>' % (c, n, esc(t[0].upper() + t[1:] + '.'), i) for c, n, t, i in PODIL)
    seals = ''.join('<a href="vlasnyky-pechatky.html#%s">%s<span>%s</span></a>' % (i, img(M.vyriz(f), alt), esc(c)) for f, alt, c, i in PECHATKY)
    out = '''<section class="vr-hl" id="holovne" aria-labelledby="h-hl"><div class="vr-w vr-hd"><h2 id="h-hl">Найважливіші документи й події</h2></div>
<article class="vr-w vr-n vr-n--1184">%s<div>%s</div></article>
<article class="vr-n vr-kalka"><div class="vr-w"><div class="vr-kalka-t">%s</div></div><ol class="vr-film" tabindex="0" aria-label="Шість малюнків Лицьового літописного зводу">%s</ol></article>
<div class="vr-w vr-two"><article class="vr-n vr-n--1481"><blockquote cite="%s"><p>«Вина их богу единому свѣдущу»</p><footer>Волинський короткий літопис</footer></blockquote>%s</article>
<div class="vr-n--mz"><article class="vr-n">%s</article><article class="vr-n vr-n--dim">%s<div>%s</div></article></div></div>
<div class="vr-w vr-two vr-two--z"><article class="vr-n vr-n--z37">%s%s</article><article class="vr-n vr-n--z56">%s%s</article></div>
<article class="vr-n vr-pd" id="podil"><div class="vr-w"><div class="vr-pd-t">%s</div>%s</div></article>
<div class="vr-w vr-two vr-two--k"><article class="vr-n">%s</article><article class="vr-n vr-n--bor">%s<div>%s</div></article></div>
<article class="vr-n vr-syh"><div class="vr-w"><div class="vr-syh-t">%s</div><div class="vr-syh-i">%s</div></div></article>
<div class="vr-w vr-tri"><article class="vr-n">%s%s</article><article class="vr-n">%s%s</article><article class="vr-n">%s%s</article></div>
</section>''' % (
        zvid(a, 'kniazi', a['zobrazhennia']['alt']), tekst(a, a), tekst(k, k), film, s81['url'], tekst(s81), tekst(yar), zvid(dim, 'vilno', dim['zobrazhennia']['alt']), tekst(dim),
        zvid(z37, 'zapovit', z37['zobrazhennia']['alt']), tekst(z37), zvid(z56, 'semen', z56['zobrazhennia']['alt']), tekst(z56), tekst(pod), halves,
        tekst(kur), zvid(bor, 'borek', 'Пошкоджений аркуш із переліком речей Марціна Борека'), tekst(bor), tekst(pech), seals,
        zvid(dol, 'dolska', 'Підпис Anna X. Dolska, поруч червона сургучна печатка'), tekst(dol), zvid(inv, 'inventar1712', inv['zobrazhennia']['alt']), tekst(inv), zvid(pl, 'platery', 'Конверт, адресований графові Антонію Плятеру в місто Дубровицю'), tekst(pl))
    assert not N, 'нерозміщені сюжети: %s' % list(N)
    return out


def pytannia():
    q = ''.join('<details class="vr-mf" open><summary>%s</summary><p>%s</p><p class="vr-qa-l">%s</p></details>' % (esc(x['pytannia']), esc(x['vidpovid']), ''.join('<a href="%s">%s</a>' % (l['url'], esc(l['tekst'])) for l in x['posylannia'])) for x in H['zapytannia'])
    return '<section class="vr-qa" id="zapytannia" aria-labelledby="h-qa"><div class="vr-w"><h2 id="h-qa">Короткі відповіді</h2><div class="vr-qa-g">%s</div></div></section>' % q


def shche_varto():
    li = ''.join('<li><time>%s</time><div><h3><a href="%s">%s</a></h3><p>%s</p>%s</div></li>' % (esc(z['rik']), z['url'], esc(z['zaholovok']), esc(z['tekst']), shche(z['shche'])) for z in H['zapas'])
    return '<section class="vr-zp" aria-labelledby="h-zp"><div class="vr-w"><h2 id="h-zp">Місто, дороги й люди</h2><ol>%s</ol></div></section>' % li


def karta():
    ch = ''
    for C, (u, t, d) in zip(CHRONICLES, CARDS):
        ch += '<li><h3><a href="%s">%s</a></h3><p>%s</p><details class="vr-mf" open><summary>Зміст частини</summary><ol>%s</ol></details></li>' % (C['file'], esc(t), esc(d), ''.join('<li><a href="%s#r%d">%s</a></li>' % (C['file'], k + 1, esc(h)) for k, (h, _) in enumerate(C['parts'])))
    tem = ''.join('<li><a href="vlasnyky-dokumenty.html?t=%s">%s <span>%d</span></a></li>' % (t['id'], esc(t['nazva']), kilkist(t['id'])) for t in TEMY)
    det = {u: (t, d) for u, t, d in CARDS}
    lyudy = ''.join('<li><a href="%s">%s</a><p>%s</p></li>' % (u, esc(det[u][0]), esc(det[u][1])) for u in ('knyaz-yurii.html', 'plater.html', 'vlasnyky-pechatky.html'))
    dov = ''.join('<li><a href="%s"><time>%s</time> %s</a><p>%s</p></li>' % (EXT[i][0], esc(EXT[i][1]), esc(EXT[i][2]), esc(EXT[i][4])) for i in ('sumariusz-1642', 'akty-yevrei', 'zhaloba-1650', 'akty-ruina', 'rejestr-1665', 'inventar-1780'))
    osoby = '<details class="vr-kt-o vr-mf" open><summary><h3>Люди в документах</h3></summary><ul>%s</ul></details>' % ''.join(
        '<li><a href="%s">%s</a><time>%s</time><p>%s</p><a class="n" href="vlasnyky-dokumenty.html?o=%s">Документи, %d</a></li>' % (x['dali'], esc(x['imia']), esc(x['roky']), esc(x['rol']), x['id'], len(x['dokumenty'])) for x in H['liudy'])
    ist = '<div class="vr-kt-s"><h3>Історії з кількох документів</h3><ul>%s</ul></div>' % ''.join(
        '<li><details><summary>%s<span>%s</span></summary>%s</details></li>' % (esc(x['t']), esc(x['d']), spysok(x['docs'])) for x in STORIES)
    return '''<section class="vr-kt" id="karta" aria-labelledby="h-kt"><div class="vr-w"><h2 id="h-kt">Що є в розділі</h2>
<div class="vr-kt-c"><h3 class="vr-kt-h">Хроніка</h3><ol class="vr-kt-ch">%s</ol></div>
<div class="vr-kt-g"><div><h3>Люди й печатки</h3><ul class="vr-kt-l">%s</ul></div><div><h3>Маєток у документах</h3><ul class="vr-kt-l">%s</ul></div>
<div><h3><a href="vlasnyky-dokumenty.html">Усі документи, %d</a></h3><p>Переклади українською й тексти мовою оригіналу. За темами:</p><ul class="vr-kt-t">%s</ul></div></div>%s</div></section>''' % (ch, lyudy, dov, len(DTEM), tem, ist + osoby)


def kilkist(t): return sum(t in x['temy'] for x in DTEM.values())


def hub():
    strips = [('pokhid', 'Мальований аркуш: князі в коронах женуть половців, над ними червоний прапор', 'akt-1184-pokhid-hliba-shist-maliunkiv.html', '1184', 'Похід князя Гліба, малюнок XVI століття', 2.1, '50% 30%'),
              ('kalka6', 'Мальований аркуш: переможці бенкетують на дошках, під якими лежать полонені князі', 'akt-1223-kalka-u-maliunkakh.html', '1223', 'Бенкет після Калки, малюнок XVI століття', 1.7, '50% 60%'),
              ('yelyzaveta', PORTRETY['yelyzaveta']['alt'], 'vlasnyky-do-1558.html#r5', 'XVI ст.', 'Єлизавета Радзивілівна, уявний портрет', 1.15, '50% 20%'),
              ('syhnet1701', 'Червона сургучна печатка Михайла Вишневецького з гербом Корибут', 'vlasnyky-pechatky.html#vyshnevetskyi', '1701', 'Печатка Михайла Вишневецького', 1.35, '45% 50%'),
              ('servatsii', PORTRETY['servatsii']['alt'], 'vlasnyky-1558-1780.html#r7', '1695–1744', 'Михайло Вишневецький', 1.35, '50% 20%')]
    body = '''<section class="vr-sc" id="strichka" aria-labelledby="h-sc"><div class="vr-w vr-sc-h"><h2 id="h-sc">Хто і коли володів Дубровицею</h2>
<p>Від 1558 до 1674 року місто було поділене на дві половини: одна належала Марії Гольшанській і її спадкоємцям, друга — Анні.</p></div>%s</section>
%s%s%s''' % (shkala(), holovne() + shche_varto(), pytannia(), karta())
    ex = posh() + '<p class="vr-ex">Наприклад: %s</p>' % ', '.join('<a href="vlasnyky-dokumenty.html?q=%s">%s</a>' % (a, a) for a in ('Курбський', 'Воробин', '1537', 'ярмарок'))
    page('vlasnyky.html', 'Князі й власники Дубровиці', HUB['desc'], body, hero('Князі й власники Дубровиці', HUB['lede'], B.CR + '<span aria-current="page">Князі й власники</span>', strips, ex), og=IMG)


# ---------- каталог ----------
def znaky(i):
    """Люди й місця документа для пошуку."""
    if i not in B.BY: return [], []
    d = B.BY[i]; f = lambda h: [re.sub(r'\s*\([^)]*\)', '', B.plain(x)).strip(' .:') for x in re.findall(r'<strong>(.*?)</strong>', h or '')]
    return f(d['persons']), sorted(set(f(d['placesIdx']) + d['places']))


def rechennia(s, n=230):
    return re.match(r'.{0,%d}?[.!?»](?=\s|$)|.{0,%d}' % (n, n), s, re.S).group(0)


def catalog():
    ids = sorted([(d['sort'], d['id']) for d in B.DOCS] + [(v[3], k) for k, v in EXT.items() if len(v) > 4])
    st, poshuk = {}, []
    for so, i in ids:
        y = rik(i); c = (y - 1) // 100 + 1; t = DTEM[i]; p, m = znaky(i)
        s = B.BY[i]['summary'] if i in B.BY else EXT[i][4]
        o = ' '.join(x['id'] for x in H['liudy'] if i in x['dokumenty'])
        li = '<li data-o="%s" data-e="%s" data-t="%s" data-y="%d" data-p="%s" data-m="%s"><a href="%s">%s<span class="vr-ct"><time>%s</time><b>%s</b><span>%s</span><em hidden></em></span></a></li>' % (
            o, t['epokha'], ' '.join(t['temy']), y, esc('|'.join(p)), esc('|'.join(m)), B.url(i), arkush(i), esc(data(i)), esc(nazva(i)), esc(rechennia(B.plain(s))))
        st.setdefault(c, []).append(li)
        poshuk.append([y, B.url(i), data(i), nazva(i), (M.dokument(B.BY[i]) if i in B.BY else '').split('/')[-1], '|'.join(p), '|'.join(m)])
    json.dump(poshuk, open('vlasnyky-poshuk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    n = len(ids)
    btn = lambda f, k, t, c, on=False: '<button type="button" data-%s="%s" aria-pressed="%s"><span>%s</span><i>%d</i></button>' % (f, k, 'true' if on else 'false', esc(t), c)
    eps = btn('e', '', 'Усі роки', n, True) + ''.join('<button type="button" data-e="%s" aria-pressed="false"><span>%s<small>%s</small></span><i>%d</i></button>' % (
        e['id'], esc(e['nazva']), esc(e['roky']), sum(x['epokha'] == e['id'] for x in DTEM.values())) for e in EPOKHY)
    tem = btn('t', '', 'Усі теми', n, True) + ''.join(btn('t', t['id'], t['nazva'], kilkist(t['id'])) for t in TEMY)
    sec = ''.join('<section class="vr-st" id="st-%d"><h2>%s століття <span>%d</span></h2><ul class="vr-cat">%s</ul></section>' % (c, RIM[c], len(v), ''.join(v)) for c, v in sorted(st.items()))
    jump = ''.join('<a href="#st-%d">%s<i>%d</i></a>' % (c, RIM[c], len(v)) for c, v in sorted(st.items()))
    body = '''<div class="vr-w vr-kg" id="vrKg"><aside class="vr-fl"><button type="button" class="vr-fl-b" aria-expanded="false" aria-controls="vrFl">Епоха й тема</button><div id="vrFl"><fieldset><legend>Епоха</legend><div class="vr-fg">%s</div></fieldset><fieldset><legend>Тема</legend><div class="vr-fg">%s</div></fieldset></div></aside>
<div class="vr-kr"><div class="vr-kb"><form class="vr-ks" role="search" action="vlasnyky-dokumenty.html"><label for="vrK">Шукати в документах</label><input id="vrK" name="q" type="search" autocomplete="off" placeholder="Ім’я, місце, рік або слово"></form>
<p class="vr-kn"><output id="vrKn">Усі документи, %d</output> <button type="button" id="vrKx" hidden>Скинути</button></p>
<div class="vr-kv" role="group" aria-label="Вигляд"><button type="button" data-v="" aria-pressed="true">Список</button><button type="button" data-v="skany" aria-pressed="false">Скани</button></div><nav class="vr-kj" aria-label="Століття">%s</nav></div>
%s<script type="application/json" id="vrKo">%s</script><p id="vrK0" class="vr-k0" hidden>За цими умовами документів немає. Спробуйте коротше слово або зніміть фільтр епохи чи теми.</p></div></div>''' % (eps, tem, n, jump, sec, J({x['id']: x['imia'] for x in H['liudy']}))
    strips = [('semen', 'Кінець заповіту князя Семена з печаткою', 'akt-1556-zapovit-kniazia-semena.html', '1556', 'Заповіт князя Семена', 1.2, '50% 45%'),
              ('skarha', 'Пошкоджений аркуш судової книги з великим заголовком', 'akt-1642-skarha-yevfrosynii-vyshnevetskoi.html', '1642', 'Скарга Євфросинії Вишневецької', 1, '50% 10%'),
              ('stryikovskyi', 'Сторінка друкованої хроніки з буквицею', 'akt-1582-stryikovskyi-pro-dubrovytskykh.html', '1582', 'Хроніка Стрийковського', 1, '50% 55%'),
              ('avhust', 'Грамота з підписом і печаткою короля Августа II', 'akt-1703-okhoronnyi-lyst-avhusta.html', '1703', 'Охоронний лист короля', 1.6, '50% 100%')]
    page('vlasnyky-dokumenty.html', 'Документи про князів і власників Дубровиці', CAT['desc'], body, hero('Документи', CAT['lede'], B.CR2 + '<span aria-current="page">Документи</span>', strips, cls=' vr-hero--s'), og=IMG)


# ---------- хроніки ----------
OBKL = {'vlasnyky-do-1558.html': [('bytva', 'Малюнок із літопису: вершники з шаблями', 'akt-1184-bytva-z-polovtsiamy-u-maliunkakh.html', '1184', 'Похід на половців', 2, '30% 50%'),
                                  ('kalka4', 'Мальований аркуш: воєвода присягає князям', 'akt-1223-kalka-u-maliunkakh.html', '1223', 'Присяга над Калкою', 1.2, '50% 75%'),
                                  ('semen', 'Кінець заповіту з печаткою', 'akt-1556-zapovit-kniazia-semena.html', '1556', 'Заповіт князя Семена', 1.1, '50% 45%')],
        'vlasnyky-1558-1780.html': [('zhinka1606', 'Перший аркуш рукопису з великим ініціалом', 'akt-1606-dozhyvottia-kyrdei-myl-skoi.html', '1606', 'Запис Юрія Кирдея дружині', 1.3, '20% 20%'),
                                    ('syhnet1701', 'Червона сургучна печатка', 'vlasnyky-pechatky.html#vyshnevetskyi', '1701', 'Печатка Михайла Вишневецького', 1.4, '45% 50%'),
                                    ('servatsii', PORTRETY['servatsii']['alt'], '#r7', '1695–1744', 'Михайло Вишневецький', 1.2, '50% 25%')],
        'vlasnyky-1780-1939.html': [('platery', 'Конверт, адресований графові Плятеру в місто Дубровицю', 'akt-1780-istoriia-odnoho-dvoryka.html', '1780–1808', 'Папери одного дворика', 1.8, '40% 50%'),
                                    ('muzyka', 'Рукописний список музичних інструментів', 'akt-1866-instrumenty-vorobynskoi-muzyky.html', '1866', 'Інструменти воробинської музики', 1, '30% 0%'),
                                    ('heometr', 'Таблиця з назвами урочищ і площами', 'akt-1862-heometrychnyi-inventar.html', '1862', 'Землі фільварку Воробин', 1.2, '20% 0%')]}


def abzatsy(p, n=640):
    """Ділить довгий абзац на коротші за межами речень. Текст не змінюється."""
    if len(re.sub(r'\[\[[^|\]]+\|([^\]]+)\]\]', r'\1', p)) <= n: return [p]
    r = [m.start() for m in re.finditer(r'(?<=[а-яіїєґ0-9»”)\]ґ][.!?])\s+(?=[А-ЯІЇЄҐ0-9«\[<])', p)]
    r = [x for x in r if not re.search(r'(\b[А-ЯІЇЄҐA-Z]|\b(ст|св|т|с|арк|бл|спр|ф|оп|пор))\.$', p[:x]) and p[:x].count('[[') == p[:x].count(']]') and p[:x].count('«') == p[:x].count('»')]
    vyd = lambda s: len(re.sub(r'\[\[[^|\]]+\|([^\]]+)\]\]', r'\1', s))
    out, a = [], 0
    while vyd(p[a:]) > n:
        k = [x for x in r if x > a and vyd(p[a:x]) >= 260 and vyd(p[x:]) >= 160]
        if not k: break
        def tsina(x):                                    # найкраще місце: близько 430 знаків і новий час на початку речення
            nast = p[x:].lstrip().lstrip('[')
            chas = re.match(r'(\d|У? ?(січні|лютому|березні|квітні|травні|червні|липні|серпні|вересні|жовтні|листопаді|грудні)|Навесні|Влітку|Восени|Взимку|Наприкінці|Після|Того|На початку|Уже|Під|Далі)', re.sub(r'^https?://[^|]+\||^[a-z0-9-]+(\.html[^|]*)?\|', '', nast))
            return abs(vyd(p[a:x]) - 430) - (150 if chas else 0)
        x = min(k, key=tsina); out.append(p[a:x].strip()); a = x
    return out + [p[a:].strip()]


def ilustratsiia(p, used):
    """Перший документ абзацу, скан якого ще не показано на сторінці."""
    for i in re.findall(r'\[\[([^|\]]+)\|', p):
        if i in B.BY and i not in used:
            f = M.KRASHCHYI.get(i); f = 'vlasnyky-scans/%s.webp' % f if f else next((s for s in B.BY[i].get('scans') or [] if not s.startswith('http')), '')
            if f:
                used.add(i); w, h = rozmir(M.skan(f))
                return '<figure class="vr-mg%s"><a href="%s">%s</a><figcaption>%s. %s</figcaption></figure>' % (' vr-mg--w' if w > h * 1.15 else '', B.url(i), img(M.skan(f), ''), esc(nazva(i)), esc(data(i)))
    return ''


def portret(k):
    f = PORTRETY[k]
    return '<figure class="vr-mg vr-mg--p">%s<figcaption>%s <a href="%s" target="_blank" rel="noopener">Національний музей у Варшаві</a></figcaption></figure>' % (img(f['src'], f['alt']), esc(f['cap']), f['page'])


def dokumenty_chastyny(ids):
    if len(ids) < 4: return spysok(ids, 'vr-ds--p')
    return '<details class="vr-dc"><summary>Документи до цієї частини, %d<span>%s</span></summary>%s</details>' % (len(ids), ''.join([arkush(i) for i in ids if i in B.BY and M.dokument(B.BY[i])][:7]), spysok(ids, 'vr-ds--p'))


def chronicle(C):
    toc, txt, used = '', '', set()
    for k, (h, ps) in enumerate(C['parts']):
        n = k + 1; toc += '<li><a href="#r%d">%s</a></li>' % (n, esc(h)); b = ''; ost = 9
        for p in ps:
            if isinstance(p, dict): b += portret(p['pic']); ost = 0
            elif isinstance(p, list): b += dokumenty_chastyny(p)
            elif p.startswith('# '): b += '<h3>%s</h3>' % esc(p[2:])
            else:
                ab = abzatsy(p); tekstovi = [x for x in ps if isinstance(x, str)]
                for a in ab:
                    ost += 1
                    kinets = p is tekstovi[-1] and a is ab[-1]          # біля останнього абзацу зображення вилізло б під текст
                    if ost >= (4 if kinets else 2):
                        f = ilustratsiia(a, used)
                        if f: b += f; ost = 0
                    b += '<p>%s</p>' % B.links(a)
        txt += '<section class="vr-pt" aria-labelledby="r%d"><h2 id="r%d">%s</h2><div class="vr-pt-b">%s</div></section>' % (n, n, esc(h), b)
    txt += '<section class="vr-pt vr-pt--dzh" aria-labelledby="dzh"><h2 id="dzh">Джерела</h2><div class="vr-pt-b"><ul class="vr-src">%s</ul></div></section>' % ''.join('<li>%s</li>' % B.links(s) for s in C['src'])
    toc += '<li><a href="#dzh">Джерела</a></li>'
    k = CHRONICLES.index(C); nx = ''
    for j, lab in ((k - 1, 'Попередня частина'), (k + 1, 'Наступна частина')):
        if 0 <= j < len(CHRONICLES):
            c = CHRONICLES[j]; f, alt, _, _, _, _, pos = OBKL[c['file']][0]
            nx += '<a class="vr-nx vr-nx--%s" href="%s">%s<span>%s<b>%s</b><i>%s</i></span></a>' % ('n' if j > k else 'p', c['file'], img(M.vyriz(f), '', pos=pos), lab, c['h1'], esc(c['lede']))
    body = '<div class="vr-w vr-art" id="vrArt"><nav class="vr-toc" aria-label="Зміст"><button type="button" class="vr-toc-b" aria-expanded="false" aria-controls="vrToc"><span>Зміст</span><b></b></button><div id="vrToc"><ol>%s</ol></div></nav><article class="vr-txt">%s</article></div><nav class="vr-w vr-nxs" aria-label="Інші частини хроніки">%s</nav>' % (toc, txt, nx)
    page(C['file'], C['title'], C['desc'], body, hero(C['h1'], C['lede'], B.CR2 + '<span aria-current="page">%s</span>' % C['crumb'], OBKL[C['file']], cls=' vr-hero--s'), og=C['img'])


# ---------- людина ----------
def person(P):
    cnt = lambda k: sum(1 for e in P['events'] if e[1] == k)
    chips = '<button type="button" data-f="" aria-pressed="true">Усе <i>%d</i></button>' % len(P['events']) + ''.join('<button type="button" data-f="%s" aria-pressed="false">%s <i>%d</i></button>' % (k, esc(v), cnt(k)) for k, v in P['tabs'])
    ev, prev = '', None
    tab = dict(P['tabs'])
    for y, g, t, d, i in P['events']:
        tt = '<a href="%s">%s</a>' % (B.url(i), esc(t)) if i else esc(t)
        ev += '<li data-g="%s"%s><time>%s</time><div><h3>%s</h3><p>%s</p></div>%s</li>' % (g, ' class="vr-same"' if y == prev else '', esc(y), tt, B.links(d), '<a class="vr-ev-a" href="%s" tabindex="-1" aria-hidden="true">%s</a>' % (B.url(i), arkush(i)) if i else '')
        prev = y
    side = ''.join('<section><h2>%s</h2>%s</section>' % (esc(h), ''.join('<p>%s</p>' % B.links(p) for p in ps)) for h, ps in P['side'])
    body = '<div class="vr-w vr-per"><section class="vr-per-m"><h2>Життя за документами</h2><div class="vr-chips" role="group" aria-label="Теми">%s</div><ol class="vr-ev" id="vrEv">%s</ol></section><aside class="vr-side">%s<section><h2>Де ще про нього</h2><p><a href="vlasnyky-do-1558.html#r4">Князь Юрій Іванович у хроніці</a></p><p><a href="vlasnyky-do-1558.html#r5">Удова й сини після його смерті</a></p><p><a href="vlasnyky-do-1558.html#r7">Два доми у Вільні</a></p><p><a href="vlasnyky.html#yurii">Його роки на шкалі часу</a></p></section></aside></div>' % (chips, ev, side)
    strips = [('zapovit', 'Розгорнута рукописна книга із записом заповіту', 'akt-1537-zapovit-kniazia-yuriia.html', 'до 1537', 'Заповіт князя Юрія', 1.7, '40% 40%'),
              ('vilno', 'Аркуш книги із записом про дім князя Дубровицького у Вільні', 'akt-1528-dim-u-vilni.html', '1528', 'Дім у Вільні', 1.2, '50% 30%'),
              ('olshanytsia', 'Титул друкованої брошури готичним шрифтом', 'akt-1527-bytva-pid-olshanytseiu.html', '1527', 'Битва під Ольшаницею', 1.2, '50% 30%')]
    page(P['file'], P['title'], P['desc'], body, hero(P['h1'], P['lede'], B.CR2 + '<span aria-current="page">%s</span>' % P['crumb'], strips, cls=' vr-hero--s'), og=P['img'])


# ---------- печатки ----------
def seals():
    h = ''
    def fg(n, alt, cap, cls):
        f = 'vlasnyky-scans/%s.webp' % n
        return '<figure class="%s"><button type="button" class="vr-zm" data-src="%s" aria-label="Збільшити: %s">%s</button><figcaption>%s</figcaption></figure>' % (cls, f, esc(alt), img(f, alt), esc(cap))
    for s in PECH['items']:
        big = [p for p in s['pics'] if rozmir('vlasnyky-scans/%s.webp' % p[0])[0] < 1.15 * rozmir('vlasnyky-scans/%s.webp' % p[0])[1]]
        wide = [p for p in s['pics'] if p not in big]
        more = ''.join(fg(n, a, c, 'vr-se-m' + (' vr-se-m--q' if rozmir('vlasnyky-scans/%s.webp' % n)[0] < 1.15 * rozmir('vlasnyky-scans/%s.webp' % n)[1] else '')) for n, a, c in s.get('more', []))
        h += '<section class="vr-se%s" id="%s"><div class="vr-se-t"><h2>%s</h2>%s%s</div><div class="vr-se-p">%s%s</div>%s</section>' % (
            '' if big else ' vr-se--w', s['id'], esc(s['h']), ''.join('<p>%s</p>' % B.links(p) for p in s['ps']), spysok([s['doc']]),
            ''.join(fg(*p, 'vr-se-b') for p in big), ''.join(fg(*p, 'vr-se-l') for p in wide), '<div class="vr-se-x">%s</div>' % more if more else '')
    body = '<div class="vr-w vr-ses">%s<p class="vr-note">Скани: Archiwum Główne Akt Dawnych, Варшава.</p></div>' % h
    strips = [('syhnet1701', PECHATKY[0][1], '#vyshnevetskyi', '1701', 'Михайло Вишневецький', 1.4, '45% 50%'), ('syhnet1707', PECHATKY[1][1], '#dolska', '1707', 'Анна Дольська', 1.3, '50% 50%'),
              ('syhnet1591', PECHATKY[2][1], '#zofiia', '1591', 'Зофія Гольшанська', 1.1, '50% 50%'), ('syhnet1710', PECHATKY[3][1], '#dolska', 'до 1711', 'Бланк Анни Дольської', .9, '50% 50%')]
    page('vlasnyky-pechatky.html', PECH['title'], PECH['desc'], body, hero('Печатки й підписи', PECH['lede'], B.CR2 + '<span aria-current="page">Печатки й підписи</span>', strips, cls=' vr-hero--s'), og='vlasnyky-scans/pechatka-1707-pidpys.webp')


def vse(b):
    global B
    B = b
    M.usi(B.DOCS)
    hub(); catalog(); seals()
    for C in CHRONICLES: chronicle(C)
    for P in PERSONS: person(P)
