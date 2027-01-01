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
    <link rel="stylesheet" href="app.css?v=18">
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
<script src="app.js?v=23"></script>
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
    """Сторінка документа: akt_storinka.py, akt.css, akt.js."""
    import akt_storinka
    akt_storinka.doc(DOCS[k], k, globals())


if __name__ == '__main__':
    for f in glob.glob('akt-*.html'): os.remove(f)
    import vlasnyky_rozdil; vlasnyky_rozdil.vse(sys.modules[__name__])   # головна, каталог, хроніки, князь Юрій, печатки
    for k in range(len(DOCS)): doc(k)
    import khronika_tekst; khronika_tekst.stari(GTAG)
    import slovnyk, piiary_storinka
    n = slovnyk.storinka(piiary_storinka)
    for f in sorted(glob.glob('piiary*.html')): slovnyk.pidkazky(f, bez=('Піари',) if f != 'piiary.html' else ())
    for f in sorted(glob.glob('vlasnyky-*.html')) + ['knyaz-yurii.html']: slovnyk.pidkazky(f)
    print('слів у словнику', n)
    print('документів', len(DOCS))
