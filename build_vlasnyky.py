#!/usr/bin/env python3
"""Розділ «Князі й власники».
vlasnyky-akty.json (документи) + vlasnyky_zmist.py (стрічка, історії, хроніка, люди)
  → vlasnyky.html, vlasnyky-dokumenty.html, vlasnyky-do-1558.html, knyaz-yurii.html, akt-<id>.html
Шапка й підвал — з zhaloba-1650.html, тож меню збігається з рештою сайту.
Запуск: python3 build_vlasnyky.py, потім python3 build_index.py"""
import json, os, re, html as H, glob
import meta_tags
from PIL import Image
from vlasnyky_zmist import *

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
DOCS = sorted(json.load(open('vlasnyky-akty.json', encoding='utf-8')), key=lambda d: d['sort'])
BY = {d['id']: d for d in DOCS}
TPL = open('zhaloba-1650.html', encoding='utf-8').read()
HEADER = TPL[TPL.index('<!-- Header -->'):TPL.index('</header>') + 9].replace(' is-current" aria-current="page"', '"')
HEADER = HEADER.replace('<a href="vlasnyky.html" class="nav-doc">', '<a href="vlasnyky.html" class="nav-doc is-current" aria-current="page">')
FOOTER = TPL[TPL.index('<footer class="footer">'):TPL.index('</footer>') + 9]
RUINA = open('akty-ruina.html', encoding='utf-8').read()
GTAG = RUINA[RUINA.index('<!-- Google tag'):RUINA.index('<meta charset')]
VER = '4'
MON = ['', 'січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня', 'вересня', 'жовтня', 'листопада', 'грудня']
esc = lambda s: H.escape(str(s), quote=True)
plain = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()


def date(d):
    if d.get('tocDate'): return d['tocDate']
    y, m, dd = d['sort'].split('-')
    y = d.get('yearLabel') or y
    if int(dd): return '%d %s %s' % (int(dd), MON[int(m)], y)
    return str(y)


def url(i):
    assert i in BY or i in EXT, i
    return 'akt-%s.html' % i if i in BY else EXT[i][0]


def links(s):
    """[[id|текст]] → посилання на документ; [[стор.html|текст]] → на сторінку."""
    def r(m):
        a, t = m.group(1), m.group(2)
        return '<a href="%s">%s</a>' % (a if '.html' in a or a.startswith('http') else url(a), t)
    return re.sub(r'\[\[([^|\]]+)\|([^\]]+)\]\]', r, s)


def reflist(ids, cls='vl-dl'):
    out = ''
    for i in ids:
        dt, t = (date(BY[i]), BY[i]['title']) if i in BY else (EXT[i][1], EXT[i][2])
        out += ('<li><a href="%s"><time>%s</time><span>%s</span></a></li>' if cls == 'vl-ref' else '<li><a href="%s">%s. %s</a></li>') % (url(i), esc(dt), esc(t))
    return '<ul class="%s">%s</ul>' % (cls, out) if out else ''


def page(fn, title, desc, body, cover, extra=''):
    c = cover
    img = ('<img class="cover-img cover-img--paper" src="%s" alt="" fetchpriority="high" decoding="async" style="--cover-pos:center 25%%">' % c['img']) if c.get('img') else ''
    acts = ''.join('<a class="cover-btn%s" href="%s">%s</a>' % ('' if k == 0 else ' cover-btn--ghost', u, esc(t)) for k, (t, u) in enumerate(c.get('btn', [])))
    out = '''<!DOCTYPE html>
<html lang="uk" data-theme="light">
<head>
%s<meta charset="UTF-8">
    <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
    <link rel="icon" type="image/x-icon" href="favicon.ico">
    <link rel="manifest" href="site.webmanifest">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
    <meta name="description" content="%s">
    <title>%s — Дубровиця · Цифровий архів</title>
    <script>!function(){var t=localStorage.getItem('theme')||'light';document.documentElement.setAttribute('data-theme',t)}()</script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Manrope:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="app.css?v=15">
    <link rel="stylesheet" href="ds.css?v=3">
    <link rel="stylesheet" href="vlasnyky.css?v=%s">
</head>
<body>
%s
<section class="cover cover--short" aria-label="%s">
    %s<div class="cover-shade"></div>
    <div class="cover-inner"><div class="cover-copy">
        <nav class="cover-crumbs" aria-label="Навігаційний ланцюжок">%s</nav>
        <h1 class="cover-title cover-title--long">%s</h1>
        <p class="cover-lede">%s</p>
        %s
    </div></div>
</section>
<main class="vl">
%s
</main>
%s
%s
<script src="app.js?v=20"></script>
<script src="vlasnyky.js?v=%s"></script>
</body>
</html>
''' % (GTAG, esc(desc[:300]), esc(title), VER, HEADER, esc(title), img, c['crumbs'], c['h1'], esc(c['lede']),
       '<div class="cover-actions">%s</div>' % acts if acts else '', body, extra, FOOTER, VER)
    out = meta_tags.fix(out, fn)
    open(fn, 'w', encoding='utf-8').write(out)


CR = '<a href="metrychni-knyhy.html">Архівні справи</a><span>/</span>'
CR2 = CR + '<a href="vlasnyky.html">Князі й власники</a><span>/</span>'


def fig(k):
    f = PORTRETY[k]; w, h = Image.open(f['src']).size
    return '<figure class="vl-port"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"><figcaption>%s <a href="%s" target="_blank" rel="noopener">Національний музей у Варшаві</a></figcaption></figure>' % (f['src'], w, h, esc(f['alt']), esc(f['cap']), f['page'])


def ribbon():
    def b(s):
        d = (fig(s['pic']) if s.get('pic') else '') + '<div class="vl-dy">%s</div><h3 class="vl-dt">%s</h3><p class="vl-dp">%s</p><div class="vl-ds"><strong>На чому тримається.</strong> %s</div>%s' % (
            esc(s['y']), esc(s['t']), links(s['d']), links(s['s']), reflist(s.get('docs', [])))
        if s.get('more'): d += '<p style="margin:1rem 0 0"><a href="%s">%s</a></p>' % s['more']
        return '<button type="button" class="vl-b%s" data-id="%s" aria-pressed="false" aria-controls="d-%s"><span>%s</span><span>%s</span></button><div class="vl-d" id="d-%s">%s</div>' % (
            (' vl-b--r' if s.get('r') else ''), s['id'], s['id'], esc(s['y']), esc(s['t']), s['id'], d)
    R = RIBBON
    return '<div class="vl-rib"><div class="vl-line">%s<div class="vl-split"><div><h3>Половина Марії</h3>%s</div><div><h3>Половина Анни</h3>%s</div></div>%s</div><aside class="vl-panel" id="vlPanel" aria-live="polite"></aside></div>' % tuple(
        ''.join(b(s) for s in R[k]) for k in ('top', 'maria', 'anna', 'bottom'))


# вузли шкали: рік → відсоток ширини (XV–XVIII століття ширші, бо там більшість записів)
VUZLY = [(1184, 0), (1223, 6), (1450, 15), (1558, 38), (1674, 66), (1780, 85), (1939, 100)]


def xr(y):
    for (a, p), (b, q) in zip(VUZLY, VUZLY[1:]):
        if y <= b: return round(p + (y - a) / (b - a) * (q - p), 2)


# інші сторінки сайту з документами цих років
EXTY = {'sumariusz-1642': [1642], 'zhaloba-1650': [1650], 'akty-ruina': range(1654, 1666), 'rejestr-1665': [1665]}


def shkala():
    seg, data = '', []
    for lane, k in (('w', 'top'), ('m', 'maria'), ('a', 'anna'), ('w', 'bottom')):
        for s in RIBBON[k]:
            a, b = s['sp']; k2 = {0: 'd', 1: 'h', 2: 'u'}[s.get('r', 0)]
            seg += '<i class="vl-g vl-g--%s vl-g--%s" data-i="%d" style="left:%s%%;width:%s%%"></i>' % (lane, k2, len(data), xr(a), round(xr(b) - xr(a), 2))
            data.append([a, b, lane, s['id'], s['y'], s['t'], k2])
    docs = [[int(d['sort'][:4]), url(d['id']), date(d), d['title']] for d in sorted(DOCS, key=lambda d: d['sort'])]
    docs += [[y, *EXT[k]] for k, ys in EXTY.items() for y in ys]
    docs.sort(key=lambda d: d[0])
    tick = ''.join('<i style="left:%s%%"></i>' % xr(y) for y in sorted({d[0] for d in docs}))
    osi = ''.join('<b style="left:%s%%"%s>%d</b>' % (xr(y), ' class="v"' if v else '', y) for y, v in ((1184, 0), (1300, 1), (1450, 0), (1558, 0), (1674, 0), (1780, 0), (1860, 1), (1939, 0)))
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    return '''<div class="vl-shk" id="vlShk">
<div class="vl-shr"><label for="vlYr">Рік</label><input id="vlYr" type="number" inputmode="numeric" min="1184" max="1939" value="1661"><div class="vl-shb"><button type="button" id="vlDp">Попередній документ</button><button type="button" id="vlDn">Наступний документ</button></div></div>
<div class="vl-shs" id="vlSt" role="slider" tabindex="0" aria-label="Рік" aria-valuemin="1184" aria-valuemax="1939" aria-valuenow="1661"><div class="vl-sht">%s</div><div class="vl-shl">%s</div><div class="vl-shc" id="vlSc"></div><div class="vl-shy" aria-hidden="true">%s</div></div>
<p class="vl-shk-l"><span><i class="vl-g--d"></i>є документ або літопис</span><span><i class="vl-g--h"></i>пише лише історик</span><span><i class="vl-g--u"></i>невідомо</span><span><i class="t"></i>роки документів</span></p>
<div class="vl-sho" id="vlSo" aria-live="polite"></div>
<script type="application/json" id="vlSd">%s</script></div>''' % (tick, seg, osi, J(dict(v=VUZLY, s=data, d=docs)))


def hub():
    lead, rest = STORIES[0], STORIES[1:]
    sl = ''.join('<li><a href="%s">%s</a><p>%s</p></li>' % (url(s['docs'][0]), esc(s['t']), esc(s['d'])) for s in rest)
    body = '''<div class="vl-w">
<section class="vl-sec" id="strichka"><h2 class="vl-h">Хто і коли володів Дубровицею</h2>
<p class="vl-note">Тягніть позначку по шкалі або впишіть рік. Від 1558 до 1674 року місто було поділене на дві половини: верхня смуга — половина Марії, нижня — половина Анни.</p>%s
<h3 class="vl-h3">Усі власники за порядком</h3>
<p class="vl-note">Натисніть на власника, щоб побачити, на чому тримається запис. Суцільна рамка означає, що є документ. Пунктир — що про це пише історик або що джерел немає.</p>%s</section>
<section class="vl-sec"><h2 class="vl-h">Історії з документів</h2><div class="vl-st"><a class="vl-lead" href="%s"><img src="%s" alt="Аркуш книги із записом про дім князя Дубровицького у Вільні" loading="lazy" decoding="async"><span><b>%s</b><i>%s</i></span></a><ul class="vl-sl">%s</ul></div></section>
<section class="vl-sec"><h2 class="vl-h">Читати далі</h2><div class="vl-ch">%s</div></section>
</div>''' % (shkala(), ribbon(), url(lead['docs'][0]), lead['img'], esc(lead['t']), esc(lead['d']), sl,
             ''.join('<a class="vl-card" href="%s"><b>%s</b><span>%s</span></a>' % (u, esc(t), esc(d.replace('{n}', str(len(DOCS))))) for u, t, d in CARDS))
    page('vlasnyky.html', 'Князі й власники Дубровиці', HUB['desc'], body,
         dict(img=lead['img'], crumbs=CR + 'Князі й власники', h1='Князі й&nbsp;власники Дубровиці', lede=HUB['lede'],
              btn=[('Хто і коли володів', '#strichka'), ('Усі документи', 'vlasnyky-dokumenty.html')]))


def catalog():
    rows = [(d['sort'], date(d), url(d['id']), d['title'], d['summary'], d['group'], plain(d['persons']) + ' ' + ' '.join(d['places'])) for d in DOCS]
    rows += [(v[3], v[1], v[0], v[2], v[4], v[5], '') for v in EXT.values() if len(v) > 4]
    li = ''
    for so, dt, u, t, s, g, k in sorted(rows):
        s = re.match(r'.{0,230}?[.!?»](?=\s|$)|.{0,230}', s, re.S).group(0)
        li += '<li data-g="%s" data-k="%s"><a href="%s"><time>%s</time><div><b>%s</b><span>%s</span></div></a></li>' % (g, esc(k[:900]), u, esc(dt), esc(t), esc(s))
    chips = '<button type="button" class="vl-chip" data-f="" aria-pressed="true">Усі</button>' + ''.join('<button type="button" class="vl-chip" data-f="%s" aria-pressed="false">%s</button>' % (k, esc(v)) for k, v in GROUPS)
    body = '<div class="vl-w"><section class="vl-sec"><div class="vl-tools"><input id="vlQ" type="search" placeholder="Ім’я, місце або слово" aria-label="Шукати серед документів">%s</div><ul class="vl-cat">%s</ul><p id="vlNone" hidden>Нічого не знайдено. Спробуйте коротше слово.</p></section></div>' % (chips, li)
    page('vlasnyky-dokumenty.html', 'Документи про князів і власників Дубровиці', CAT['desc'], body,
         dict(img=STORIES[0]['img'], crumbs=CR2 + 'Документи', h1='Документи', lede=CAT['lede']))


def chronicle(C):
    toc, txt = '', ''
    for k, (h, ps) in enumerate(C['parts']):
        toc += '<li><a href="#r%d">%s</a></li>' % (k + 1, esc(h))
        txt += '<h2 id="r%d">%s</h2>' % (k + 1, esc(h))
        for p in ps:
            if isinstance(p, dict): txt += fig(p['pic'])
            elif isinstance(p, list): txt += reflist(p, 'vl-ref')
            elif p.startswith('# '): txt += '<h3>%s</h3>' % esc(p[2:])
            else: txt += '<p>%s</p>' % links(p)
    txt += '<h2 id="dzh">Джерела</h2><ul class="vl-src">%s</ul>' % ''.join('<li>%s</li>' % links(s) for s in C['src'])
    toc += '<li><a href="#dzh">Джерела</a></li>'
    page(C['file'], C['title'], C['desc'], '<div class="vl-w"><div class="vl-art"><nav class="vl-toc" aria-label="Зміст"><ol>%s</ol></nav><article class="vl-txt">%s</article></div></div>' % (toc, txt),
         dict(img=C['img'], crumbs=CR2 + C['crumb'], h1=C['h1'], lede=C['lede']))


def person(P):
    tabs = [('', 'Усе')] + P['tabs']
    chips = ''.join('<button type="button" class="vl-chip" data-f="%s" aria-pressed="%s">%s</button>' % (k, 'true' if not k else 'false', esc(v)) for k, v in tabs)
    ev = ''
    for y, g, t, d, i in P['events']:
        tt = '<a href="%s">%s</a>' % (url(i), esc(t)) if i else esc(t)
        ev += '<li data-g="%s"><time>%s</time><div><b>%s</b><p>%s</p></div></li>' % (g, esc(y), tt, links(d))
    side = ''.join('<div class="vl-card"><h2>%s</h2>%s</div>' % (esc(h), ''.join('<p>%s</p>' % links(p) for p in ps)) for h, ps in P['side'])
    body = '<div class="vl-w"><div class="vl-per"><section><h2 class="vl-h">Життя за документами</h2><div class="vl-tools">%s</div><ul class="vl-ev">%s</ul></section><aside class="vl-side">%s</aside></div></div>' % (chips, ev, side)
    page(P['file'], P['title'], P['desc'], body, dict(img=P['img'], crumbs=CR2 + P['crumb'], h1=P['h1'], lede=P['lede']))


def seals():
    h = ''
    for s in PECH['items']:
        pics = ''
        for n, alt, cap in s['pics']:
            src = 'vlasnyky-scans/%s.webp' % n; w, hh = Image.open(src).size
            pics += '<figure class="vl-sf%s"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"><figcaption>%s</figcaption></figure>' % (' vl-sf--q' if w == hh else '', src, w, hh, esc(alt), esc(cap))
        more = ''
        for n, alt, cap in s.get('more', []):
            src = 'vlasnyky-scans/%s.webp' % n; w, hh = Image.open(src).size
            more += '<figure class="vl-sm%s"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"><figcaption>%s</figcaption></figure>' % (' vl-sm--q' if w < hh * 1.15 else '', src, w, hh, esc(alt), esc(cap))
        more = more and '<div class="vl-smore">%s</div>' % more
        h += '<section class="vl-seal" id="%s"><h2>%s</h2>%s<div class="vl-sx">%s%s</div>%s</section>' % (s['id'], esc(s['h']), pics, ''.join('<p>%s</p>' % links(p) for p in s['ps']), reflist([s['doc']], 'vl-ref'), more)
    page('vlasnyky-pechatky.html', PECH['title'], PECH['desc'], '<div class="vl-w vl-txt vl-seals">%s<p class="vl-note">Скани: Archiwum Główne Akt Dawnych, Варшава.</p></div>' % h,
         dict(img='vlasnyky-scans/pechatka-1707-pidpys.webp', crumbs=CR2 + 'Печатки й підписи', h1='Печатки й&nbsp;підписи', lede=PECH['lede']))


def doc(k):
    d = BY[DOCS[k]['id']]; i = d['id']
    sc = d.get('scans') or []
    fig = ''
    if sc:
        th = ''.join('<button type="button" data-src="%s" aria-pressed="%s" aria-label="Скан %d">%d</button>' % (esc(u), 'true' if n == 0 else 'false', n + 1, n + 1) for n, u in enumerate(sc)) if len(sc) > 1 else ''
        fig = '<figure class="vl-fig"><button type="button" class="vl-big" id="vlBig" aria-label="Відкрити скан на весь екран"><img src="%s" alt="Скан документа: %s" decoding="async"></button>%s<figcaption>%s Натисніть на скан, щоб збільшити.</figcaption></figure>' % (
            esc(sc[0]), esc(d['title']), '<div class="vl-th" role="group" aria-label="Скани">%s</div>' % th if th else '', esc(d.get('credit', '')))
    orig = ''
    fol = any(re.match(r'\d+ ?зв', str(s.get('n') or '')) for s in d['screens'])
    for s in d['screens']:
        orig += ('<span class="vl-pg">%s%s</span>' % ((('арк. ' if fol else 'с. ') if re.match(r'(\d+([–-]\d+)?( ?зв\.?)?|[CXVILM]+)$', str(s['n'])) else ''), esc(s['n'])) if s.get('n') not in ('', None) else '') + s['html']
    story = next((s for s in STORIES if i in s['docs'] and len(s['docs']) > 1), None)
    st = '<div><h2>%s</h2>%s</div>' % (esc(story['t']), reflist([x for x in story['docs'] if x != i], 'vl-ref')) if story else ''
    tn = d.get('trnote') or ''
    if tn and not tn.startswith('<p'): tn = '<p>%s</p>' % tn
    body = '''<div class="vl-w"><p class="vl-sum">%s</p>
<div class="vl-doc%s">%s<div>
<div class="vl-sw" role="tablist" aria-label="Мова тексту"><button type="button" role="tab" id="t-uk" aria-selected="true" aria-controls="p-uk">Переклад</button><button type="button" role="tab" id="t-or" aria-selected="false" aria-controls="p-or">Оригінал</button></div>
<div class="vl-t" id="p-uk" role="tabpanel" aria-labelledby="t-uk">%s<div class="vl-tn">%s<p>Переклад зроблено для «Цифрового архіву Дубровиці».</p></div></div>
<div class="vl-t" id="p-or" role="tabpanel" aria-labelledby="t-or" hidden><p class="ak-label">%s</p>%s</div>
</div></div>
<div class="vl-idx">%s<div><h2>Люди</h2>%s</div><div><h2>Місця</h2>%s</div><div><h2>Терміни</h2>%s</div><div><h2>Про документ</h2>%s</div></div>
<nav class="vl-pn" aria-label="Сусідні документи">%s%s</nav></div>''' % (
        esc(d['summary']), '' if fig else ' vl-doc--t', fig, d['translation'], tn, esc(d.get('label') or ''), orig, st, d['persons'], d['placesIdx'], d['subjects'], d['meta'],
        '<a class="vl-card" href="%s"><span>Раніше, %s</span><b>%s</b></a>' % (url(DOCS[k-1]['id']), esc(date(DOCS[k-1])), esc(DOCS[k-1]['title'])) if k else '<span></span>',
        '<a class="vl-card" href="%s"><span>Далі, %s</span><b>%s</b></a>' % (url(DOCS[k+1]['id']), esc(date(DOCS[k+1])), esc(DOCS[k+1]['title'])) if k < len(DOCS) - 1 else '')
    lb = '<div class="vl-lb" id="vlLb" role="dialog" aria-modal="true" aria-label="Скан документа"><div><button type="button" id="vlP" aria-label="Попередній скан">←</button><button type="button" id="vlN" aria-label="Наступний скан">→</button><button type="button" id="vlX">Закрити</button></div><div><img alt="Скан документа, натисніть, щоб збільшити"></div></div>' if sc else ''
    img = sc[0] if sc and not sc[0].startswith('http') else ''
    page(url(i), d['title'], plain(d['summary']), body, dict(img=img, crumbs=CR2 + '<a href="vlasnyky-dokumenty.html">Документи</a>', h1=esc(d['title']), lede='%s. %s' % (date(d), d['kick'])), lb)


if __name__ == '__main__':
    for f in glob.glob('akt-*.html'): os.remove(f)
    hub(); catalog(); seals()
    for C in CHRONICLES: chronicle(C)
    for P in PERSONS: person(P)
    for k in range(len(DOCS)): doc(k)
    print('документів', len(DOCS))
