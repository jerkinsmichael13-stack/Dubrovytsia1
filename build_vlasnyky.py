#!/usr/bin/env python3
"""Розділ «Князі й власники».
vlasnyky-akty.json (документи) + vlasnyky_zmist.py (стрічка, історії, хроніка, люди)
  → akt-<id>.html; решту сторінок розділу (головна, каталог, хроніки, князь Юрій, печатки) робить vlasnyky_rozdil.py
Шапка й підвал — з zhaloba-1650.html, тож меню збігається з рештою сайту.
Запуск: python3 build_vlasnyky.py, потім python3 build_index.py"""
import json, os, re, sys, html as H, glob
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
    import vlasnyky_rozdil; vlasnyky_rozdil.vse(sys.modules[__name__])   # головна, каталог, хроніки, князь Юрій, печатки
    for k in range(len(DOCS)): doc(k)
    print('документів', len(DOCS))
