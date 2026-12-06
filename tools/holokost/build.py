# -*- coding: utf-8 -*-
"""Збирає holokost.html із розділів у sections/.

    python3 tools/holokost/build.py        (з кореня репозиторію)

Джерела:
  sections/NN-*.md  — розділи. Перший рядок: <!--id:ID|Назва|підзаголовок-->.
                      Посилання: [[КП, с. 454]] — книга пам'яті «Сефер Домбровіца»;
                                 [[Справа, т. 3, арк. 626]] — справа B 162/7286–7289.
  holokost.css      — стилі сторінки (вбудовуються).
  Шапка й футер беруться з jewish-history.html, щоб меню на всіх сторінках було однакове.

Після збірки: python3 build_index.py (пошук по сайту).
"""
import glob, html, json, os, re, sys
import markdown

T = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.normpath(T + '../..') + '/'
OUT = 'holokost.html'


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def ref(m):
    s = m.group(1).strip()
    kind = 'kp' if s.startswith('КП') else 'sp'
    s = re.sub(r'(с\.|т\.|арк\.) ', lambda m: m.group(1) + '\u00a0', s)
    return f'<span class="hk-ref hk-ref--{kind}">({html.escape(s, quote=False)})</span>'


SIZES = json.load(open(R + 'hk/sizes.json')) if os.path.exists(R + 'hk/sizes.json') else {}


def inline(t):
    """Підпис: посилання [[...]] і курсив *…* без повного markdown."""
    t = html.escape(t.strip(), quote=False)
    t = re.sub(r' ?\[\[(.+?)\]\]', lambda m: '\u00a0' + ref(m), t)
    return re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)


def fig(m):
    """::: fig [wide|dark] name1 name2 …\nпідпис\n:::  →  <figure> з мініатюрами, що відкриваються в переглядачі."""
    words = m.group(1).split()
    mods = [w for w in words if w in ('wide', 'dark', 'small')]
    names = [w for w in words if w not in mods]
    cap = inline(m.group(2))
    alt = html.escape(re.sub(r'\s*\(.*?\)|\[\[.*?\]\]|\*', '', m.group(2)).split('. ')[0].strip(), quote=True)
    plain = html.escape(re.sub(r'\[\[(.+?)\]\]', r'(\1)', m.group(2)).replace('*', '').strip(), quote=True)
    items = []
    for n in names:
        w, h = SIZES.get(n, {}).get('thumb', (760, 760))
        items.append(f'<a class="hk-zoom" href="hk/{n}.webp" data-cap="{plain}" style="--ar:{w / h:.3f}">'
                     f'<img src="hk/{n}-t.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>')
    cls = ' '.join(['hk-fig'] + [f'hk-fig--{x}' for x in mods] + ([f'hk-fig--n{len(names)}'] if len(names) > 1 else []))
    return f'<figure class="{cls}"><div class="hk-fig-i">' + ''.join(items) + f'</div><figcaption>{cap}</figcaption></figure>'


def md(src):
    src = re.sub(r'^::: fig ([^\n]+)\n(.*?)\n:::$', fig, src, flags=re.M | re.S)
    src = re.sub(r' \[\[', '\u00a0[[', src)
    src = re.sub(r'\[\[(.+?)\]\]', ref, src)
    h = markdown.markdown(src, extensions=['tables'])
    h = h.replace('<table>', '<div class="hk-tw"><table class="hk-tbl">').replace('</table>', '</table></div>')
    # нерозривні пробіли: «с. 454», ініціали, числа з тисячами
    h = re.sub(r'(?<=[\s(])(с\.|т\.|арк\.|д-р|Д-р|Ш\.|Й\.) ', lambda m: m.group(1) + '\u00a0', h)
    h = re.sub(r'(\d) (\d{3})\b', lambda m: m.group(1) + '\u00a0' + m.group(2), h)
    h = re.sub(r' — ', '\u00a0— ', h)
    return h


def sections():
    out = []
    for p in sorted(glob.glob(T + 'sections/*.md')):
        s = rd(p)
        m = re.match(r'<!--id:([^|]+)\|([^|]+)\|([^>]*)-->\n', s)
        assert m, p
        out.append((m.group(1), m.group(2), m.group(3).strip(), md(s[m.end():])))
    return out


def chrome():
    j = rd(R + 'jewish-history.html')
    a = j.index('<header class="header">')
    b = j.index('</header>') + len('</header>')
    header = j[a:b]
    # у меню «Архівні справи» позначаємо поточну сторінку
    header = header.replace('<a href="holokost.html" class="nav-doc">', '<a href="holokost.html" class="nav-doc is-current" aria-current="page">')
    header = header.replace('class="nav-link">Архівні справи', 'class="nav-link active">Архівні справи')
    c = j.index('<footer class="footer">')
    d = j.index('</footer>') + len('</footer>')
    return header, j[c:d]


HEAD = '''<!DOCTYPE html>
<html lang="uk" data-theme="light">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WGBZ0BD23K"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('consent','default',{analytics_storage:(function(){try{return localStorage.getItem('dx-consent')==='yes'?'granted':'denied'}catch(e){return 'denied'}})(),ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});gtag('js', new Date());
  gtag('config', 'G-WGBZ0BD23K');
</script>
<meta charset="UTF-8">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png">
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="manifest" href="site.webmanifest">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="Знищення єврейської громади Дубровиці 1941–1942 років: окупація, гетто, 26 серпня 1942 року, потяг до Сарн, розстріли на кладовищі, Висоцьк, ліс і партизани, слідство 1963–1976. За книгою пам'яті «Сефер Домбровіца» і справою Федерального архіву Німеччини.">
<title>Голокост у Дубровиці, 1941–1944 — Дубровиця</title>
    <meta property="og:title" content="Голокост у Дубровиці, 1941–1944">
    <meta property="og:description" content="Книга пам'яті 1964 року і західнонімецька слідча справа — поруч, з посиланнями на сторінки й аркуші.">
    <meta property="og:type" content="article">
    <meta property="og:url" content="https://dubrovytsia.site/holokost.html">
    <meta property="og:image" content="https://dubrovytsia.site/hk/og.jpg">
    <meta property="og:site_name" content="Дубровиця · цифровий архів">
    <meta name="twitter:card" content="summary_large_image">
    <meta property="og:locale" content="uk_UA">
    <link rel="canonical" href="https://dubrovytsia.site/holokost.html">
<script>!function(){var t=localStorage.getItem('theme')||'light';document.documentElement.setAttribute('data-theme',t)}()</script>
<link rel="stylesheet" href="app.css?v=15">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Manrope:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@400&display=swap&text=%D7%99%D7%B4%D7%92%20%D7%91%D7%90%D7%9C%D7%95%D7%9C%20%D7%AA%D7%A9%D7%B4%D7%91" rel="stylesheet">
<link rel="stylesheet" href="ds.css?v=3">
<style>@@CSS@@</style>
</head>
<body>

'''

HERO = '''<section class="ds-desk hk-hero" aria-labelledby="hkTitle">
    <div class="ds-wrap hk-hero-g">
    <div>
        <p class="ds-crumbs"><a href="index.html">Головна</a> / <a href="jewish-history.html">Єврейська спадщина</a> / Голокост</p>
        <p class="ds-kick">Дубровиця, 1941–1944</p>
        <h1 class="ds-title" id="hkTitle">Голокост у Дубровиці</h1>
        <p class="hk-date"><span lang="he" dir="rtl">י״ג באלול תש״ב</span><span>26 серпня 1942 року</span></p>
        <p class="ds-lede">Того дня євреїв Дубровиці вивезли потягом до Сарн і розстріляли. Ця сторінка зводить разом спогади тих, хто вижив, із книги пам'яті 1964 року і матеріали західнонімецького розслідування 1963–1976 років.</p>
        <dl class="ds-facts">
            <div><dt>загиблих називає книга пам'яті</dt><dd>4&nbsp;327</dd></div>
            <div><dt>урятувалися, пише книга</dt><dd>менше 50</dd></div>
            <div><dt>тривало західнонімецьке слідство</dt><dd>1963–1976</dd></div>
        </dl>
    </div>
    <figure class="hk-exhibit" aria-label="З матеріалів справи">
        <img class="hk-ex-doc" src="hk/felske-t.webp" alt="" width="760" height="547" decoding="async">
        <a class="hk-ex-p hk-ex-p1" href="#okupatsiia"><img src="hk/huala-1941-det-t.webp" alt="Йозеф Гуала, 1941" width="760" height="727" decoding="async"><span>Йозеф Гуала<small>гебітскомісар Сарн · фото 1941</small></span></a>
        <a class="hk-ex-p hk-ex-p2" href="#syhal"><img src="hk/syhal-1941-t.webp" alt="Хаїм Сигал під іменем Кирила Сиголенка, 1941" width="742" height="1000" decoding="async"><span>Хаїм Сигал<small>«Кирило Сиголенко» · Сарни, 1941</small></span></a>
        <figcaption>Гебітскомісар Сарн і майбутній комендант поліції в Дубровиці. Під знімками — ескіз місця розстрілу під Сарнами із західнонімецької справи.</figcaption>
    </figure>
    </div>
</section>
'''

LB = '''<dialog class="hk-lb" id="hkLb" aria-label="Перегляд зображення">
    <button type="button" class="hk-lb-x" aria-label="Закрити">×</button>
    <button type="button" class="hk-lb-r" aria-label="Повернути на 90°" title="Повернути">⟳</button>
    <div class="hk-lb-s"><img alt=""></div>
    <p class="hk-lb-c"></p>
</dialog>
'''

JS = '''<script>
(function(){
  var lb = document.getElementById('hkLb'); if (!lb || !lb.showModal) return;
  var img = lb.querySelector('img'), cap = lb.querySelector('.hk-lb-c'), stage = lb.querySelector('.hk-lb-s');
  document.addEventListener('click', function(e){
    var a = e.target.closest('.hk-zoom'); if (!a) return;
    e.preventDefault();
    img.src = a.getAttribute('href'); img.alt = a.querySelector('img').alt;
    cap.textContent = a.getAttribute('data-cap') || '';
    stage.classList.remove('is-z'); lb.showModal();
  });
  var deg = 0;
  function fit(){
    var q = deg % 180 !== 0;
    img.style.transform = deg ? 'rotate(' + deg + 'deg)' : '';
    img.style.maxWidth = q ? (stage.clientHeight - 24) + 'px' : '';
    img.style.maxHeight = q ? (stage.clientWidth - 24) + 'px' : '';
  }
  lb.querySelector('.hk-lb-r').addEventListener('click', function(){ stage.classList.remove('is-z'); deg = (deg + 90) % 360; fit(); });
  lb.addEventListener('close', function(){ deg = 0; fit(); });
  window.addEventListener('resize', function(){ if (lb.open) fit(); });
  img.addEventListener('click', function(){ if (deg) return; stage.classList.toggle('is-z'); });
  lb.querySelector('.hk-lb-x').addEventListener('click', function(){ lb.close(); });
  lb.addEventListener('click', function(e){ if (e.target === lb) lb.close(); });
  lb.addEventListener('close', function(){ img.removeAttribute('src'); });
})();
(function(){
  var links = [].slice.call(document.querySelectorAll('.hk-toc a'));
  if (!('IntersectionObserver' in window) || !links.length) return;
  var map = {};
  links.forEach(function(a){ map[a.getAttribute('href').slice(1)] = a; });
  var io = new IntersectionObserver(function(es){
    es.forEach(function(e){
      if (!e.isIntersecting) return;
      links.forEach(function(a){ a.removeAttribute('aria-current'); });
      var a = map[e.target.id]; if (a) a.setAttribute('aria-current', 'true');
    });
  }, {rootMargin: '-20% 0px -70% 0px'});
  document.querySelectorAll('.hk-sec').forEach(function(s){ io.observe(s); });
})();
</script>
'''


def build():
    secs = sections()
    header, footer = chrome()
    toc = ['<nav class="hk-toc" aria-label="Розділи сторінки"><ol>']
    body = []
    for n, (sid, title, sub, h) in enumerate(secs, 1):
        toc.append(f'<li><a href="#{sid}"><b>{n}</b><span>{html.escape(title, quote=False)}</span></a></li>')
        span = f'<span>{html.escape(sub, quote=False)}</span>' if sub else ''
        body.append(f'<section class="hk-sec" id="{sid}" aria-labelledby="{sid}-h">\n'
                    f'<div class="ds-sh"><b>§ {n}</b><h2 id="{sid}-h">{html.escape(title, quote=False)}</h2>{span}</div>\n'
                    f'<div class="hk-prose">\n{h}\n</div>\n</section>')
    toc.append('</ol></nav>')
    page = (HEAD.replace('@@CSS@@', rd(T + 'holokost.css'))
            + '<!-- Header -->\n' + header + '\n<main class="hk">\n' + HERO
            + '<div class="ds-wrap hk-body">\n' + '\n'.join(toc) + '\n<div class="hk-main">\n'
            + '\n\n'.join(body) + '\n</div>\n</div>\n' + LB + '</main>\n<!-- Footer -->\n' + footer
            + '\n<script src="app.js?v=19"></script>\n' + JS + '</body>\n</html>\n')
    return page


if __name__ == '__main__':
    out = build()
    bad = [w for w in ('українськ', 'Українськ', 'націоналіст', 'бульбів', 'бандерів') if w in re.sub(r'українськ\w* переклад\w*', '', out.split('<main class="hk">')[1].split('<!-- Footer -->')[0])]
    if bad:
        print('УВАГА: на сторінці є', bad)
    with open(R + OUT, 'w', encoding='utf-8') as f:
        f.write(out)
    print(OUT, len(out))
