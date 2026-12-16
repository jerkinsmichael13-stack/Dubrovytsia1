#!/usr/bin/env python3
"""Сторінка kreslennia.html — креслення й плани 1925–1936 років з ДАВО, ф. 46.

tools/kreslennia/data.json  →  kreslennia.html
Зображення (kreslennia-img/) готує tools/kreslennia/images.py з TIFF-сканів; цей скрипт їх не чіпає.
Шапку й підвал береться з zhaloba-1650.html, як у build_akty.py, тож меню збігається з рештою сайту.
Скани відкриває спільна читальня reader.js (адаптер «akty»): скан ліворуч, переклад або оригінал праворуч.
Запуск:  python3 tools/kreslennia/build.py
"""
import json, os, re, sys, html as H

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, ROOT)
DATA = json.load(open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
TPL = open(os.path.join(ROOT, 'zhaloba-1650.html'), encoding='utf-8').read()
HEADER = TPL[TPL.index('<!-- Header -->'):TPL.index('</header>') + 9]
FOOTER = TPL[TPL.index('<footer class="footer">'):TPL.index('</footer>') + 9]
HEADER = re.sub(r' is-current" aria-current="page"', '"', HEADER)
IMG = 'kreslennia-img/'
FILE = 'kreslennia.html'


def esc(s):
    return H.escape(s, quote=True)


def para(s):
    """Абзац: усе екрановано; [?] і [примітки] виділено тихішим кольором."""
    t = esc(s)
    t = re.sub(r'\[\?\]', '<span class="kr-q" title="сумнівне читання">[?]</span>', t)
    t = re.sub(r'\[([^\]]{2,})\]', r'<span class="kr-note">[\1]</span>', t)
    return '<p>' + t + '</p>'


def img_size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def scans(d):
    out = []
    for i, s in enumerate(d['scans']):
        name = '%s-%02d.webp' % (d['id'], s['n'])
        wh = img_size(os.path.join(ROOT, IMG, 'th', name))
        wide = ' kr-wide' if wh and wh[0] > wh[1] * 1.15 else ''
        dims = ' width="%d" height="%d"' % wh if wh else ''
        out.append('<a href="%s%s" class="ak-scan%s" data-doc="%s" data-i="%d" aria-label="Скан %d з %d: %s">'
                   '<img src="%sth/%s" data-full="%s%s" alt=""%s loading="lazy" decoding="async"><span>%d</span><em>%s</em></a>'
                   % (IMG, name, wide, d['id'], i, i + 1, len(d['scans']), esc(s['cap']), IMG, name, IMG, name, dims, i + 1, esc(s['cap'])))
    return '<div class="ak-scans">' + ''.join(out) + '</div>'


def text_body(d, k):
    caps = {s['n']: s['cap'] for s in d['scans']}
    parts = []
    for b in d['text']:
        parts.append('<div class="kr-sheet"><p class="kr-sh">Скан %d · %s</p>%s</div>' % (b['n'], esc(caps.get(b['n'], '')), ''.join(para(x) for x in b[k])))
    return ''.join(parts)


def article(d):
    day, mon, y = d['box']
    chips = ''.join('<span>%s</span>' % esc(c) for c in d['chips'])
    facts = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(a), para(b)[3:-4]) for a, b in d['facts'])
    maps = ''
    if d.get('map'):
        maps = '<p class="kr-map">' + ' · '.join('<a href="%s">%s</a>' % (esc(u), esc(t)) for t, u in d['map']) + '</p>'
    return '''
<article class="ak-doc" id="{id}">
  <header class="ak-head">
    <div class="ak-date"><b>{day}</b><span>{mon}</span><i>{y}</i></div>
    <div class="ak-head-main">
      <p class="ak-kick">{kick}</p>
      <h2 class="ak-h2">{title}</h2>
      <p class="ak-places">{chips}</p>
    </div>
  </header>
  <div class="ak-sum">{summary}</div>
  {maps}
  {scans}
  <details class="ak-block ak-meta"><summary>Опис справи</summary><div><dl class="kr-facts">{facts}</dl></div></details>
  <section class="ak-text" aria-label="Текст документів справи">
    <div class="ak-switch" role="tablist" aria-label="Мова тексту">
      <button type="button" role="tab" aria-selected="true" aria-controls="{id}-uk" id="{id}-tuk">Переклад українською</button>
      <button type="button" role="tab" aria-selected="false" aria-controls="{id}-or" id="{id}-tor">Оригінал</button>
    </div>
    <div class="ak-text-body" role="tabpanel" id="{id}-uk" aria-labelledby="{id}-tuk">{uk}<p class="ak-trnote">Переклад зроблено для «Цифрового архіву Дубровиці». Назви сіл — сучасні; у квадратних дужках — пояснення, [?] — сумнівне читання.</p></div>
    <div class="ak-text-body" role="tabpanel" id="{id}-or" aria-labelledby="{id}-tor" hidden><p class="ak-label">Транскрипція: польська, німецька, російська</p>{orig}</div>
  </section>
</article>'''.format(id=d['id'], day=esc(day), mon=esc(mon), y=esc(y), kick=esc(d['kick']), title=esc(d['title']), chips=chips,
                     summary=''.join(para(x) for x in d['summary']), maps=maps, scans=scans(d), facts=facts,
                     uk=text_body(d, 'uk'), orig=text_body(d, 'or'))


# Стилі ak-* — ті самі, що в akty-ruina.html (build_akty.py); kr-* — для креслень.
CSS = open(os.path.join(ROOT, 'akty-ruina.html'), encoding='utf-8').read()
CSS = CSS[CSS.index('<style>') + 7:CSS.index('/* lightbox */')]
CSS += '''
.ak-sum p { margin: 0 0 .8rem; }
.ak-scan { text-decoration: none; }
.ak-scan.kr-wide { width: 232px; }
.ak-scan em { position: absolute; left: 0; right: 0; top: 0; padding: .35rem .45rem .9rem; background: linear-gradient(rgba(28,22,10,.78), rgba(28,22,10,0)); color: #f4e9c8; font-family: 'Manrope', sans-serif; font-style: normal; font-size: .6rem; line-height: 1.3; opacity: 0; transition: opacity .2s; }
.ak-scan:hover em, .ak-scan:focus-visible em { opacity: 1; }
@media (hover: none) { .ak-scan em { opacity: 1; } }
.kr-map { margin: -.6rem 0 1.2rem; font-family: 'Manrope', sans-serif; font-size: .78rem; }
.kr-map a { color: var(--color-primary); }
.kr-map::before { content: 'На мапі: '; color: var(--color-text-light); }
.kr-facts { margin: 0; display: grid; gap: .55rem; }
.kr-facts div { display: grid; grid-template-columns: 11rem minmax(0, 1fr); gap: 1rem; }
@media (max-width: 560px) { .kr-facts div { grid-template-columns: minmax(0, 1fr); gap: .1rem; } }
.kr-facts dt { font-weight: 600; color: var(--color-text); }
.kr-facts dd { margin: 0; }
.kr-sheet { margin: 0 0 1.3rem; }
.kr-sh { margin: 0 0 .45rem !important; font-family: 'Manrope', sans-serif; font-size: .64rem; font-weight: 600; letter-spacing: .14em; text-transform: uppercase; color: var(--color-primary); }
.kr-note { color: var(--color-text-light); }
.kr-q { color: #b0453a; font-weight: 600; }
.ak-text-body .kr-sheet p { margin-bottom: .55rem; }
'''

JS = r'''
(function(){
  document.querySelectorAll('.ak-switch').forEach(function(sw){
    var bs = sw.querySelectorAll('button');
    bs.forEach(function(b){ b.addEventListener('click', function(){ bs.forEach(function(x){ var on = x === b; x.setAttribute('aria-selected', String(on)); document.getElementById(x.getAttribute('aria-controls')).hidden = !on; }); }); });
  });
  var links = document.querySelectorAll('.ak-toc ol a');
  if ('IntersectionObserver' in window) {
    var ob = new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting) links.forEach(function(a){ a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id); }); }); }, {rootMargin: '-30% 0px -60% 0px'});
    document.querySelectorAll('.ak-doc').forEach(function(a){ ob.observe(a); });
  }
})();
'''

MON = ['', 'січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня', 'вересня', 'жовтня', 'листопада', 'грудня']


def page():
    docs = sorted(DATA['docs'], key=lambda d: d['sort'])
    nsc = sum(len(d['scans']) for d in docs)
    ndr = sum(1 for d in docs for s in d['scans'] if s['kind'] == 'drawing')
    toc = ''.join('<li><a href="#%s"><b>%s · спр. %s</b><span>%s</span></a></li>' % (d['id'], d['box'][2], d['sprava'], esc(d['title'])) for d in docs)
    title = DATA['title']
    desc = ('Креслення й документи з фонду Волинського воєводського управління (ДАВО, ф. 46): плани шкіл у Берестю, Бережках, Глушиці й Орв’яниці 1925–1926 років, '
            'прибудова до тартака біля станції Дубровиця 1930 року, схема лісів маєтку Дубровиця 1933 року й проєкт мосту через Горинь 1936 року — скани, транскрипції й переклади.')
    intro = ('<p>Сім справ із фонду 46 Державного архіву Волинської області — «Волинське воєводське управління». У 1925–1930 роках Сарненський повіт, до якого належала Дубровиця, входив до Поліського воєводства: описи шкіл складено на поліських бланках, а проєкт тартака затверджував поліський воєвода. У листах 1933 року повіт уже належить до Волинського воєводства.</p>'
             '<p>Тут зібрано плани шкільних будинків 1925–1926 років, проєкт прибудови до тартака біля станції, листування про ліси маєтку Плятерів із мапою й схемою рубок та рапорти про проєкт мосту через Горинь. До кожної справи — короткий опис, скани, транскрипція й переклад українською. Скани відкриваються в читальні: їх можна наближати колесом миші, щипком або кнопками.</p>')
    out = '''<!DOCTYPE html>
<html lang="uk" data-theme="light">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WGBZ0BD23K"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('consent','default',{{analytics_storage:(function(){{try{{return localStorage.getItem('dx-consent')==='yes'?'granted':'denied'}}catch(e){{return 'denied'}}}})(),ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'}});gtag('js', new Date());
  gtag('config', 'G-WGBZ0BD23K');
</script>
    <meta charset="UTF-8">
    <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
    <link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png">
    <link rel="icon" type="image/x-icon" href="favicon.ico">
    <link rel="manifest" href="site.webmanifest">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
    <meta name="description" content="{desc}">
    <title>{title} — Дубровиця · Цифровий архів</title>
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:type" content="article">
    <meta property="og:image" content="https://dubrovytsia.site/{img}preview.jpg">
    <script>!function(){{var t=localStorage.getItem('theme')||'light';document.documentElement.setAttribute('data-theme',t)}}()</script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Manrope:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="app.css?v=15">
<style>{css}</style>
<link rel="stylesheet" href="ds.css?v=3">
</head>
<body class="ak-page">

{header}

<section class="cover cover--doc" aria-label="{title}">
    <img class="cover-img cover-img--paper" src="{img}cover.webp" alt="" fetchpriority="high" decoding="async" style="--cover-pos:center 30%">
    <div class="cover-shade"></div>
    <div class="cover-inner">
      <div class="cover-copy">
        <nav class="cover-crumbs" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span>Креслення й плани</nav>
        <p class="cover-kicker">ДАВО · фонд 46 «Волинське воєводське управління»</p>
        <h1 class="cover-title cover-title--long">{title}</h1>
        <p class="cover-lede">Школи в Берестю, Бережках, Глушиці й Орв’яниці, тартак біля станції Дубровиця, ліси маєтку Плятерів і міст через Горинь — у кресленнях, мапах і листуванні урядовців.</p>
        <dl class="cover-facts">
            <div><dt>справ</dt><dd>{nd}</dd></div>
            <div><dt>роки</dt><dd>{y0}–{y1}</dd></div>
            <div><dt>сканів</dt><dd>{nsc}</dd></div>
            <div><dt>креслень і мап</dt><dd>{ndr}</dd></div>
        </dl>
      </div>
      <figure class="cover-sheet"><a href="#tartak-1930" aria-label="Перейти до проєкту тартака"><img src="{img}cover.webp" alt="План ділянки тартака біля станції Дубровиця, 1930" decoding="async"></a><figcaption><b>На зображенні</b>План ділянки тартака біля станції, 1930</figcaption></figure>
    </div>
</section>

<main class="ak">
  <div class="ak-wrap">
    <nav class="ak-toc" aria-label="Справи на сторінці">
      <p class="ak-toc-h">{nd} справ</p>
      <ol>{toc}</ol>
      <p class="ak-also">Ці місця на <a href="mapa-1929.html">мапі міжвоєнного періоду</a>: перепис, школи, вибори, фірми.</p>
    </nav>
    <div class="ak-main">
      <div class="ak-intro">{intro}<p class="ak-src">Джерело: Державний архів Волинської області (ДАВО), ф. 46 «Волинське воєводське управління», оп. 3, спр. 272; оп. 6, спр. 2312, 3380, 3381, 3382, 3437, 3438.</p></div>
      {articles}
    </div>
  </div>
</main>

{footer}

<script src="app.js?v=20"></script>
<script>{js}</script>
<script src="reader.js?v=3" defer></script>
</body>
</html>
'''.format(desc=esc(desc), title=esc(title), img=IMG, css=CSS, header=HEADER, nd=len(docs), y0=docs[0]['sort'][:4], y1=docs[-1]['sort'][:4],
           nsc=nsc, ndr=ndr, toc=toc, intro=intro, articles=''.join(article(d) for d in docs), footer=FOOTER, js=JS)
    import meta_tags
    out = meta_tags.fix(out, FILE)
    open(os.path.join(ROOT, FILE), 'w', encoding='utf-8').write(out)
    print(FILE, len(out), 'docs', len(docs), 'scans', nsc)


page()
