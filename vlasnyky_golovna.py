#!/usr/bin/env python3
"""Головна розділу «Князі й власники»: одна суцільна лінія часу від 1184 до 1939 року.
Імена, роки й тексти власників — у vlasnyky_zmist.py (RIBBON), короткі речення й сюжети — у vlasnyky_holovne.json.
Викликає vlasnyky_rozdil.py. Стилі: vlasnyky-golovna.css, поведінка: vlasnyky-golovna.js"""
import re
import vlasnyky_rozdil as R

esc = R.esc
H = R.H
N = {n['id']: n for n in H['naivazhlyvishe']}
Z = {z['id']: z for z in H['zapas']}
VAZH = {v['id']: v['vazhlyvist'] for v in H['vlasnyky']}

# рядок переходів під обкладинкою: (власник, рік, ім’я, смуга)
STRIBKY = [('udil', '1184', 'Удільні князі'), ('ivan', '1481', 'Гольшанські'), ('yurii', '1507', 'Князі Дубровицькі'), ('podil', '1558', 'Дві половини'),
           ('dolskyi', '1674', 'Дольський'), ('vyshnevetskyi', '1695', 'Вишневецький'), ('bzhostovski', '1750', 'Бжостовські'), ('plateri', '1780', 'Плятери')]
# сюжети, які стоять біля свого власника
SIUZHETY = {'udil': ['1184-knyaz-hlib-u-litopysi'], 'yurii': ['1509-yarmarok-pry-zamku-dubrovytsi', '1528-dim-u-vilni', '1537-zapovit-kniazia-yuriia'], 'kurbskyi': ['1578-kurbskyi-vidmovliaietsia-vid-dubrovytsi'],
            'vyshnevetskyi': ['1707-zapovit-anny-dolskoi', '1712-inventar-dubrovytsi'], 'zastava-plateriv': ['1782-dilchyi-zapys-plateriv']}
ZRIK = {'1459': 'yurii-semenovych', '1545': 'syny', '1606': 'kyrdei', '1613': 'montolty', '1623': 'teodora', '1644': 'narushevychi', '1710': 'vyshnevetskyi', '1737': 'zamoiska', '1778': 'plateri', '1800': 'plateri'}


def siuzhety(i):
    out = [N[k] for k in SIUZHETY.get(i, [])]
    out += [z for z in H['zapas'] if ZRIK.get(re.search(r'\d{4}', z['rik']).group(0)) == i]
    return sorted(out, key=lambda n: re.search(r'\d{4}', n['rik']).group(0))


def istoriia(n, t='p'):
    return '<li><time>%s</time><div><a href="%s">%s</a><p>%s</p></div></li>' % (esc(n['rik']), n['url'], esc(n['zaholovok']), esc(n['tekst'])) if t else ''


def kadr(f, alt, u, cap, cls='', pos=''):
    return '<figure class="g-f%s"><a href="%s">%s</a><figcaption>%s</figcaption></figure>' % (cls and ' ' + cls, u, R.img(f, alt, pos=pos), esc(cap))


V = R.M.vyriz
KADRY = {
    'udil': lambda: kadr(V('kniazi'), N['1184-knyaz-hlib-u-litopysi']['zobrazhennia']['alt'], 'akt-1184-pokhid-hliba-shist-maliunkiv.html', 'Князі йдуть на половців. Малюнок XVI століття', 'g-f--xl'),
    'yurii': lambda: kadr(V('zapovit'), N['1537-zapovit-kniazia-yuriia']['zobrazhennia']['alt'], 'akt-1537-zapovit-kniazia-yuriia.html', 'Заповіт князя Юрія в Литовській метриці', 'g-f--l'),
    'semen': lambda: kadr(V('semen'), N['1556-zapovit-kniazia-semena']['zobrazhennia']['alt'], 'akt-1556-zapovit-kniazia-semena.html', 'Кінець заповіту князя Семена, 1556 рік', 'g-f--l'),
    'vyshnevetskyi': lambda: kadr(V('servatsii'), R.PORTRETY['servatsii']['alt'], 'vlasnyky-1558-1780.html#r7', 'Князь Михайло Вишневецький, гравюра', 'g-f--p'),
    'syny': lambda: kadr(V('volodymyr'), 'Рукописний аркуш із листом князя Володимира', 'akt-1540-lyst-volodymyra-dubrovytskoho.html', 'Лист князя Володимира, 1540 рік', 'g-f--l'),
    'dolskyi': lambda: kadr(V('dolskyi'), 'Рукописний лист, папір у темних плямах', 'akt-1693-lyst-z-dubrovytsi.html', 'Лист Дольського з Дубровиці, 1693 рік', 'g-f--l'),
    'bzhostovski': lambda: kadr(R.M.opys(R.VL['bzhostovski']['zobrazhennia'], 'bzhostovski'), R.VL['bzhostovski']['zobrazhennia']['alt'], R.VL['bzhostovski']['url'], 'Лист Михайла Бжостовського, 1760 рік', 'g-f--l'),
    'braty': lambda: kadr(R.M.opys(R.VL['braty']['zobrazhennia'], 'braty'), R.VL['braty']['zobrazhennia']['alt'], 'worobin-1918.html', 'Судова справа про вбивство у Воробині', 'g-f--p'),
    'plateri': lambda: kadr('herb-plater.webp', 'Герб роду Плятерів', 'plater.html', 'Герб Плятерів', 'g-f--h'),
    'vitold': lambda: kadr('worobin-biblioteka-portyk-1937.jpg', 'Будинок із колонним портиком серед дерев', 'plater.html', 'Воробин, 1937 рік', 'g-f--l'),
    'firlei': lambda: kadr(V('borek'), 'Пошкоджений аркуш із переліком речей Марціна Борека', 'akt-1650-rechi-boreka-pinsk.html', 'Речі вбитого Марціна Борека, 1650 рік', 'g-f--d'),
    'narushevychi': lambda: kadr(V('inventar1644'), 'Аркуш інвентаря з іменами господарів', 'akt-1644-inventar-polovyny-mista.html', 'Інвентар половини міста, 1644 рік', 'g-f--d'),
}


def dani(lane, s):
    ids = R.dok_vlasnyka(lane, s)
    more = '<a class="g-m" href="%s">%s</a>' % s['more'] if s.get('more') else ''
    det = '<details class="g-d"><summary>%s</summary><p>%s</p><p class="g-src">%s</p>%s%s</details>' % (
        'Докладніше й документи, %d' % len(ids) if len(ids) else 'Докладніше', R.B.links(s['d']), R.B.links(s['s']), R.spysok(ids) if ids else '', more)
    return det


def ryad(lane, s, h='h3'):
    i = s['id']; k = 'dhu'[s.get('r', 0)]
    nev = k == 'u'
    st = siuzhety(i)
    li = '<ul class="g-st">%s</ul>' % ''.join(istoriia(n) for n in st) if st else ''
    y = s['y']; dov = len(y) > 9
    fig = KADRY[i]() if i in KADRY else ''
    return '<li class="g-r%s%s" id="%s" data-a="%d" data-b="%d" data-n="%s"><p class="g-y%s">%s</p><div class="g-b"><%s>%s</%s><p class="g-l">%s</p>%s%s</div>%s</li>' % (
        ' g-r--u' if nev else '', ' g-r--f' if fig else '', i, s['sp'][0], s['sp'][1], esc(s['t']), ' g-y--d' if dov else '', esc(y), h, esc(s['t']), h, esc(VAZH.get(i) or R.B.plain(s['d'])), li, dani(lane, s),
        '<div class="g-fs">%s</div>' % fig if fig else '')


def kalka():
    k = N['1223-kalka-u-maliunkakh']
    film = ''.join('<li>%s<b>%s</b><span>%s</span></li>' % (R.img(V('kalka%d' % (n + 1)), ''), esc(a), esc(b)) for n, (a, b) in enumerate(R.KALKA))
    return '<li class="g-r g-k" id="kalka"><p class="g-y">1223</p><div class="g-b"><h3><a href="%s">%s</a></h3><p class="g-l">%s</p></div><ol class="g-film" tabindex="0" aria-label="Шість малюнків Лицьового літописного зводу" data-hscroll>%s</ol></li>' % (
        k['url'], esc(k['zaholovok']), esc(k['tekst']), film)


def tsytata():
    n = N['1481-strata-kniazia-ivana']
    return '<li class="g-r g-q" id="strata"><p class="g-y">1481</p><blockquote class="g-b"><p lang="orv">«Вина их богу единому свѣдущу»</p><footer>Так Волинський короткий літопис пише про <a href="%s">страту князя Івана</a>.</footer></blockquote></li>' % n['url']


def polovyna(k, lane, im):
    pd = {c: (n, t) for c, n, t, _ in R.PODIL}[lane]
    return '<div class="g-pl g-pl--%s"><h3>Половина %s</h3><p class="g-pl-t">Дісталося: %s.</p><ol>%s</ol></div>' % (lane, im, esc(pd[1]), ''.join(ryad(lane, s, 'h4') for s in R.RIBBON[k]))


VYL = '<svg class="g-v" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="%s"/></svg>'


def shkala():
    top = R.RIBBON['top']; out = [ryad('w', R.DO1184)]
    for s in top:
        out.append(ryad('w', s))
        if s['id'] == 'udil': out.append(kalka())
        if s['id'] == 'ivan': out.append(tsytata())
    p = N['podil-1558']
    seals = ''.join('<a href="vlasnyky-pechatky.html#%s">%s<span>%s</span></a>' % (i, R.img(V(f), alt), esc(c)) for f, alt, c, i in R.PECHATKY)
    return '''<div class="g-tl"><ol class="g-w">%s</ol>
<div class="g-pd" id="podil" data-a="1558" data-b="1674"><div class="g-r g-r--pd"><p class="g-y">1558</p><div class="g-b"><h3>%s</h3><p class="g-l">%s</p></div></div>%s
<div class="g-two">%s%s</div>%s</div>
<ol class="g-w">%s</ol></div>''' % (''.join(out), esc(p['zaholovok']), esc(p['tekst']), VYL % 'M20 0C20 60 .12 40 .12 100M20 0C20 60 50 40 50 100', polovyna('maria', 'm', 'Марії'), polovyna('anna', 'a', 'Анни'),
        VYL % 'M.12 0C.12 60 20 40 20 100M50 0C50 60 20 40 20 100', ''.join(ryad('w', s) + ('<li class="g-r g-s"><p class="g-y g-y--d">1591–1710</p><div class="g-b"><h3><a href="vlasnyky-pechatky.html">Печатки й підписи</a></h3></div><div class="g-ss">%s</div></li>' % seals if s['id'] == 'vyshnevetskyi' else '') for s in R.RIBBON['bottom']))


def dali():
    ch = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, esc(t), esc(d)) for u, t, d in R.CARDS if u != 'vlasnyky-dokumenty.html')
    q = ''.join('<details><summary>%s</summary><p>%s</p><p class="g-ql">%s</p></details>' % (esc(x['pytannia']), esc(x['vidpovid']), ''.join('<a href="%s">%s</a>' % (l['url'], esc(l['tekst'])) for l in x['posylannia'])) for x in H['zapytannia'])
    tem = ''.join('<a href="vlasnyky-dokumenty.html?t=%s">%s <i>%d</i></a>' % (t['id'], esc(t['nazva']), R.kilkist(t['id'])) for t in R.TEMY)
    dov = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (R.EXT[i][0], esc(R.EXT[i][2]), esc(R.EXT[i][1])) for i in ('sumariusz-1642', 'akty-yevrei', 'zhaloba-1650', 'akty-ruina', 'rejestr-1665', 'inventar-1780'))
    ist = ''.join('<details><summary>%s</summary><p>%s</p>%s</details>' % (esc(x['t']), esc(x['d']), R.spysok(x['docs'])) for x in R.STORIES)
    lyudy = ''.join('<a href="%s">%s <i>%s</i></a>' % (x['dali'], esc(x['imia']), esc(x['roky'])) for x in H['liudy'])
    return '''<section class="g-dk" id="karta" aria-labelledby="h-dk"><div class="g-in"><h2 id="h-dk"><a href="vlasnyky-dokumenty.html">Усі документи, %d</a></h2><p>Скани, тексти мовою оригіналу й переклади українською.</p><div class="g-tm">%s</div></div></section>
<section class="g-in g-ch" id="holovne" aria-labelledby="h-ch"><h2 id="h-ch">Читати докладно</h2><ul>%s</ul></section>
<section class="g-in g-qa" id="zapytannia" aria-labelledby="h-qa"><h2 id="h-qa">Короткі відповіді</h2><div>%s</div></section>
<section class="g-in g-qa" aria-labelledby="h-is"><h2 id="h-is">Історії з кількох документів</h2><div>%s</div></section>
<section class="g-in g-qa" aria-labelledby="h-ma"><h2 id="h-ma">Люди й маєток</h2><div><div class="g-tm g-tm--l">%s</div><ul class="g-dv">%s</ul></div></section>''' % (len(R.DTEM), tem, ch, q, ist, lyudy, dov)


def hub():
    p = R.PORTRETY['yelyzaveta']
    st = ''.join('<li><a href="#%s"><b>%s</b><span>%s</span></a></li>' % (i, y, esc(t)) for i, y, t in STRIBKY)
    hero = '''<header class="g-h"><div class="g-h-i">%s</div><div class="g-in"><div class="g-h-t"><nav class="vr-cr" aria-label="Навігаційний ланцюжок">%s<span aria-current="page">Князі й власники</span></nav><h1>Князі й <br>власники <br>Дубровиці</h1><p>%s</p>%s</div></div><p class="g-h-c">Єлизавета Радзивілівна, дружина князя Івана Дубровицького. Уявний портрет, Національний музей у Варшаві</p></header>''' % (
        R.img(V('yelyzaveta-h'), p['alt'], lazy=False), R.B.CR, esc('Кому належало місто від удільних князів до 1939 року, як воно ділилося навпіл і знову збиралося в одних руках.'), R.posh())
    body = '''<nav class="g-j" aria-label="Роки"><div class="g-in"><ol data-hscroll>%s</ol><form class="g-jy"><label for="gY">Хто володів у році</label><input id="gY" type="number" inputmode="numeric" min="1005" max="1939" placeholder="1590"></form></div></nav>
<section id="strichka" aria-label="Хто і коли володів Дубровицею">%s</section>
%s
<script src="vlasnyky-golovna.js?v=1" defer></script>''' % (st, shkala(), dali())
    R.page('vlasnyky.html', 'Князі й власники Дубровиці', R.HUB['desc'], body, hero, og=R.IMG)
    f = open('vlasnyky.html', encoding='utf-8').read()
    f = f.replace('<main class="vr">', '<main class="vr g">').replace('</head>', '    <link rel="stylesheet" href="vlasnyky-golovna.css?v=1">\n</head>', 1).replace('<body class="vr-body">', '<body class="vr-body g-body">')
    open('vlasnyky.html', 'w', encoding='utf-8').write(f)
