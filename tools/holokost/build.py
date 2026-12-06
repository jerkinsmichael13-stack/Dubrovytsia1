# -*- coding: utf-8 -*-
"""Збирає holokost.html із розділів у sections/ і списку names.json.

    python3 tools/holokost/build.py        (з кореня репозиторію)

Джерела:
  sections/NN-*.md  — розділи. Перший рядок: <!--id:ID|Назва|підзаголовок-->.
                      [[КП, с. 454]]            — посилання на полях (книга пам'яті);
                      [[Справа, т. 3, арк. 626]] — посилання на полях (справа B 162/7286–7289);
                      {{текст [[посилання]]}}    — примітка на полях;
                      ::: fig [wide|dark|margin] ім'я ім'я …  — зображення з hk/ (до рядка «:::» — підпис).
  names.json        — список загиблих із книги пам'яті (names.py).
  holokost.css      — стилі сторінки (вбудовуються).
  Шапка й футер беруться з jewish-history.html, щоб меню на всіх сторінках було однакове.

Після збірки: python3 build_index.py (пошук по сайту).
"""
import glob, html, json, os, re
import markdown

T = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.normpath(T + '../..') + '/'
OUT = 'holokost.html'
E = lambda s: html.escape(s, quote=False)
NB = ' '

# ---------------------------------------------------------------- частини
PARTS = [
    ('перша', 'Окупація і гетто', 'липень 1941 — серпень 1942',
     'І справді, першого року людських жертв не було.', 'Добрушка Ковзло, свідчення 1946 року', 'КП, с. 457',
     ['okupatsiia', 'hetto', 'ostanni-dni']),
    ('друга', 'Середа, 13 елула', '26–28 серпня 1942',
     'Ми бігли, як віл, що втікає з бойні.', 'Двора Левін про втечу 26 серпня', 'КП, с. 562',
     ['serpnia-26', 'potiah', 'sarny']),
    ('третя', 'Ті, хто втік', 'серпень 1942 — січень 1944',
     'Як миша, що шукає нору.', 'Двора Біалер (Левін), назва її спогадів', 'КП, с. 562',
     ['kladovyshche', 'vysotsk', 'lis']),
    ('четверта', 'Після', '1944–1976',
     'Недовгий час ми ходили містечком і не могли витримати великого горя й болю, коли наші очі бачили руїну.',
     'Добрушка Ковзло про повернення до Дубровиці навесні 1944 року', 'КП, с. 458',
     ['pislia', 'syhal', 'slidstvo']),
]
ROMAN = ['I', 'II', 'III', 'IV']


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


SIZES = json.load(open(R + 'hk/sizes.json')) if os.path.exists(R + 'hk/sizes.json') else {}


# ---------------------------------------------------------------- посилання
def nbsp(s):
    s = re.sub(r'(с\.|т\.|арк\.|ф\.|оп\.|спр\.|№) ', lambda m: m.group(1) + NB, s)
    return s


def src_label(s):
    """«КП, с. 446; Справа, т. 3, арк. 5» → назви джерел виділено, решта як є."""
    out, last = [], 'sp'
    for part in [p.strip() for p in s.split(';')]:
        if part.startswith('КП'):
            k, lab, rest = 'kp', "Книга пам'яті", part[2:]
        elif part.startswith('Справа'):
            k, lab, rest = 'sp', 'Справа', part[6:]
        elif part.startswith('ДАРО'):
            k, lab, rest = 'da', 'ДАРО', part[4:]
        else:
            k, lab, rest = last, '', part
        last = k
        lab_h = f'<b>{lab}</b>' if lab else ''
        out.append(f'<span class="hk-src hk-src--{k}">{lab_h}{E(nbsp(rest))}</span>')
    return '; '.join(out)


def ref_inline(m):
    return f'<span class="hk-ri">({src_label(m.group(1))})</span>'


def ref_side(m):
    return f'<span class="hk-sn"><span class="hk-sn-t">{src_label(m.group(1))}</span></span>'


def aside(m):
    t = re.sub(r' ?\[\[(.+?)\]\]', lambda x: f' <span class="hk-ri hk-ri--n">{src_label(x.group(1))}</span>', m.group(1))
    return f'<span class="hk-sn hk-sn--note"><span class="hk-sn-t">{t}</span></span>'


def inline(t):
    """Підпис до зображення: посилання в дужках, курсив *…*."""
    t = E(t.strip())
    t = re.sub(r' ?\[\[(.+?)\]\]', lambda m: NB + ref_inline(m), t)
    return re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)


# ---------------------------------------------------------------- зображення
def fig(m):
    words = m.group(1).split()
    mods = [w for w in words if w in ('wide', 'dark', 'margin')]
    names = [w for w in words if w not in mods]
    raw = m.group(2)
    cap = inline(raw)
    alt = html.escape(re.sub(r'\s*\(.*?\)|\[\[.*?\]\]|\*', '', raw).split('. ')[0].strip(), quote=True)
    plain = html.escape(re.sub(r'\[\[(.+?)\]\]', r'(\1)', raw).replace('*', '').strip(), quote=True)
    ars = []
    items = []
    for n in names:
        w, h = SIZES.get(n, {}).get('thumb', (760, 760))
        ar = w / h
        ars.append(ar)
        items.append(f'<a class="hk-zoom" href="hk/{n}.webp" data-cap="{plain}" style="--ar:{ar:.3f}">'
                     f'<img src="hk/{n}-t.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>')
    if 'margin' in mods:
        return (f'\n<figure class="hk-mfig">{"".join(items)}<figcaption>{cap}</figcaption></figure>\n')
    if 'wide' in mods or len(names) > 1:
        # ширина ряду: висота ~32rem, але не ширше колонки з полями
        wrem = min(56.0, sum(ars) * 32)
        cls = 'hk-band' + (' hk-band--dark' if 'dark' in mods else '')
        return (f'\n<figure class="{cls}"><div class="hk-band-i" style="--w:{wrem:.1f}rem">'
                f'<div class="hk-band-r">{"".join(items)}</div><figcaption>{cap}</figcaption></div></figure>\n')
    w = min(38.0, ars[0] * 27)
    return (f'\n<figure class="hk-fig" style="--w:{w:.1f}rem">{"".join(items)}<figcaption>{cap}</figcaption></figure>\n')


def md(src):
    src = re.sub(r'^::: fig ([^\n]+)\n(.*?)\n:::$', fig, src, flags=re.M | re.S)
    src = re.sub(r' ?\{\{(.+?)\}\}', aside, src, flags=re.S)
    src = re.sub(r' ?\[\[(.+?)\]\]', ref_side, src)
    h = markdown.markdown(src, extensions=['tables'])
    h = h.replace('<table>', '<div class="hk-tw"><table class="hk-tbl">').replace('</table>', '</table></div>')
    h = re.sub(r'<p>\s*(<figure[\s\S]*?</figure>)\s*</p>', r'\1', h)
    # нерозривні пробіли: ініціали, числа з тисячами, тире
    h = re.sub(r'(?<=[\s(>])(с\.|т\.|арк\.|д-р|Д-р|Ш\.|Й\.|І\.|В\.|К\.|р\.|№) ', lambda m: m.group(1) + NB, h)
    h = re.sub(r'(\d) (\d{3})\b', lambda m: m.group(1) + NB + m.group(2), h)
    h = re.sub(r' — ', NB + '— ', h)
    return h


def sections():
    out = {}
    order = []
    for p in sorted(glob.glob(T + 'sections/*.md')):
        s = rd(p)
        m = re.match(r'<!--id:([^|]+)\|([^|]+)\|([^>]*)-->\n', s)
        assert m, p
        out[m.group(1)] = (m.group(2), m.group(3).strip(), md(s[m.end():]))
        order.append(m.group(1))
    return out, order


# ---------------------------------------------------------------- імена
def names_html():
    G = json.load(open(T + 'names.json', encoding='utf-8'))
    total = sum(len(g['items']) for g in G)
    groups = []
    for g in G:
        items = []
        for it in g['items']:
            s = f'<b>{E(it["s"])}</b> ' if it['s'] else ''
            h = f'<span class="hk-nm-h" lang="yi" dir="rtl">{E(it["h"])}</span> ' if it['h'] else ''
            items.append(f'<li>{s}{h}{E(it["r"])} <small>с.{NB}{it["p"]}</small></li>')
        if g.get('extra'):
            head = '<h3 class="hk-ng-h hk-ng-h--x">Додатковий список і загальні записи</h3>'
        else:
            head = (f'<h3 class="hk-ng-h"><span lang="yi" dir="rtl">{g["he"]}</span>'
                    f'<span class="hk-ng-uk">{E(g["uk"])}</span></h3>')
        groups.append(f'<section class="hk-ng">{head}<ul>{"".join(items)}</ul></section>')
    return total, '\n'.join(groups)


def hero_names(n=110):
    G = json.load(open(T + 'names.json', encoding='utf-8'))
    out = []
    for g in G:
        for it in g['items']:
            if not it['s']:
                continue
            out.append(f'<span><b>{E(it["s"])}</b> {E(it["r"])}</span>')
            if len(out) >= n:
                return ' '.join(out)
    return ' '.join(out)


# ---------------------------------------------------------------- шапка й футер сайту
def chrome():
    j = rd(R + 'jewish-history.html')
    a = j.index('<header class="header">')
    b = j.index('</header>') + len('</header>')
    header = j[a:b]
    header = header.replace('<a href="holokost.html" class="nav-doc">', '<a href="holokost.html" class="nav-doc is-current" aria-current="page">')
    header = header.replace('class="nav-link">Архівні справи', 'class="nav-link active">Архівні справи')
    c = j.index('<footer class="footer">')
    d = j.index('</footer>') + len('</footer>')
    return header, j[c:d]


FONTS = '''@font-face{font-family:'HK Literata';font-style:normal;font-weight:200 900;font-display:swap;src:url(hk/fonts/literata-cyr.woff2) format('woff2');unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:'HK Literata';font-style:normal;font-weight:200 900;font-display:swap;src:url(hk/fonts/literata-lat.woff2) format('woff2');unicode-range:U+0000-00FF,U+2010-203A,U+20AC,U+2212}
@font-face{font-family:'HK Literata';font-style:italic;font-weight:200 900;font-display:swap;src:url(hk/fonts/literata-cyr-i.woff2) format('woff2');unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:'HK Literata';font-style:italic;font-weight:200 900;font-display:swap;src:url(hk/fonts/literata-lat-i.woff2) format('woff2');unicode-range:U+0000-00FF,U+2010-203A,U+20AC,U+2212}
@font-face{font-family:'HK Golos';font-style:normal;font-weight:400 900;font-display:swap;src:url(hk/fonts/golos-cyr.woff2) format('woff2');unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:'HK Golos';font-style:normal;font-weight:400 900;font-display:swap;src:url(hk/fonts/golos-lat.woff2) format('woff2');unicode-range:U+0000-00FF,U+2010-203A,U+20AC,U+2212}
@font-face{font-family:'HK Frank';font-style:normal;font-weight:400;font-display:swap;src:url(hk/fonts/frank-he.woff2) format('woff2');unicode-range:U+0590-05FF,U+FB1D-FB4F}
'''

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
<meta name="description" content="Як загинула єврейська громада Дубровиці: окупація, гетто, 26 серпня 1942 року, потяг до Сарн, розстріли на кладовищі й у Висоцьку, ліс, слідство 1963–1976 років і список загиблих. Книга пам'яті «Сефер Домбровіца» і справа Федерального архіву Німеччини.">
<title>Голокост у Дубровиці, 1941–1944 — Дубровиця</title>
    <meta property="og:title" content="Голокост у Дубровиці, 1941–1944">
    <meta property="og:description" content="Книга пам'яті 1964 року і західнонімецька слідча справа — поруч, з посиланнями на сторінки й аркуші. Список загиблих із пошуком.">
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
<link rel="preload" href="hk/fonts/literata-cyr.woff2" as="font" type="font/woff2" crossorigin>
<style>@@FONTS@@@@CSS@@</style>
</head>
<body>

'''

LB = '''<dialog class="hk-lb" id="hkLb" aria-label="Перегляд зображення">
    <div class="hk-lb-s"><img alt=""></div>
    <div class="hk-lb-bar">
        <p class="hk-lb-c"></p>
        <button type="button" class="hk-lb-r">Повернути</button>
        <button type="button" class="hk-lb-x">Закрити</button>
    </div>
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
  window.addEventListener('resize', function(){ if (lb.open) fit(); });
  img.addEventListener('click', function(){ if (deg) return; stage.classList.toggle('is-z'); });
  lb.querySelector('.hk-lb-x').addEventListener('click', function(){ lb.close(); });
  lb.addEventListener('click', function(e){ if (e.target === lb || e.target === stage) lb.close(); });
  lb.addEventListener('close', function(){ deg = 0; fit(); img.removeAttribute('src'); });
})();
(function(){
  /* смуга з поточним розділом і змістом */
  var bar = document.getElementById('hkBar'); if (!bar) return;
  var cur = bar.querySelector('.hk-bar-cur'), btn = bar.querySelector('.hk-bar-btn'), menu = document.getElementById('hkBarMenu');
  var hero = document.querySelector('.hk-hero');
  btn.addEventListener('click', function(){ var o = btn.getAttribute('aria-expanded') === 'true'; btn.setAttribute('aria-expanded', String(!o)); menu.hidden = o; });
  menu.addEventListener('click', function(e){ if (e.target.closest('a')) { btn.setAttribute('aria-expanded', 'false'); menu.hidden = true; } });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !menu.hidden) { menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); btn.focus(); } });
  document.addEventListener('click', function(e){ if (!menu.hidden && !bar.contains(e.target)) { menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); } });
  if (!('IntersectionObserver' in window)) return;
  new IntersectionObserver(function(es){ es.forEach(function(e){ bar.classList.toggle('is-on', !e.isIntersecting && e.boundingClientRect.top < 0); }); }).observe(hero);
  var secs = [].slice.call(document.querySelectorAll('[data-bar]'));
  var io = new IntersectionObserver(function(es){
    es.forEach(function(e){
      if (!e.isIntersecting) return;
      cur.innerHTML = e.target.getAttribute('data-bar');
      [].forEach.call(menu.querySelectorAll('a'), function(a){ a.toggleAttribute('aria-current', a.getAttribute('href') === '#' + e.target.id); });
    });
  }, {rootMargin: '-15% 0px -80% 0px'});
  secs.forEach(function(s){ io.observe(s); });
})();
(function(){
  /* пошук у списку загиблих */
  var q = document.getElementById('hkNq'); if (!q) return;
  var out = document.getElementById('hkNc'), list = document.getElementById('hkNl');
  var lis = [].slice.call(list.querySelectorAll('li')), grs = [].slice.call(list.querySelectorAll('.hk-ng'));
  function norm(s){ return s.toLowerCase().replace(/ґ/g,'г').replace(/[ʼ’'`]/g,'').replace(/ё/g,'е').replace(/[\\u0591-\\u05C7]/g,''); }
  var txt = lis.map(function(li){ return norm(li.textContent); });
  var total = lis.length, t;
  function run(){
    var v = norm(q.value.trim()), n = 0;
    lis.forEach(function(li, i){ var ok = !v || txt[i].indexOf(v) > -1; li.hidden = !ok; if (ok) n++; });
    grs.forEach(function(g){ g.hidden = !g.querySelector('li:not([hidden])'); });
    out.textContent = !v ? total + ' записів, родина за родиною' : (n ? 'Знайдено записів: ' + n : 'Нічого не знайдено. Спробуйте інше написання: імена в книзі записано так, як їх пам\\u2019ятали родини.');
  }
  q.addEventListener('input', function(){ clearTimeout(t); t = setTimeout(run, 120); });
})();
</script>
'''


def ref_plain(s):
    return src_label(s)


def build():
    secs, order = sections()
    header, footer = chrome()
    total, names_list = names_html()

    chap_no = {}
    n = 0
    for p in PARTS:
        for cid in p[6]:
            n += 1
            chap_no[cid] = n

    # ---- титул
    hero = f'''<section class="hk-hero" aria-labelledby="hkTitle">
<div class="hk-hero-f">
  <div class="hk-hero-t">
    <p class="hk-crumbs"><a href="index.html">Головна</a> / <a href="jewish-history.html">Єврейська спадщина</a> / Голокост</p>
    <h1 id="hkTitle">Голокост <span>у Дубровиці</span></h1>
    <p class="hk-date"><span lang="he" dir="rtl">י״ג באלול תש״ב</span> <span>26 серпня 1942 року</span></p>
    <p class="hk-lede">Того дня євреїв Дубровиці вивели з гетто на станцію, повантажили у вагони й повезли до ям під Сарнами. Книга пам'яті називає 4{NB}327 загиблих. Тут розказано, як це сталося, — словами тих, хто вижив, і документами слідчих, які через двадцять років шукали вбивць.</p>
    <p class="hk-hero-a"><a href="#dzherela">Читати</a> <a href="#imena">Імена загиблих</a></p>
  </div>
  <div class="hk-hero-n" aria-hidden="true">
    <p>{hero_names()}</p>
  </div>
  <p class="hk-hero-nc"><a href="#imena">Список загиблих із книги пам'яті, с.{NB}856–869</a></p>
</div>
</section>
'''

    # ---- зміст
    cols = []
    menu = ['<ol class="hk-menu-l">', f'<li><a href="#dzherela">Передмова</a></li>']
    for i, p in enumerate(PARTS):
        li = ''.join(f'<li><a href="#{cid}"><i>{chap_no[cid]}</i>{E(secs[cid][0])}</a></li>' for cid in p[6])
        cols.append(f'<div class="hk-toc-p"><p class="hk-toc-k">Частина {p[0]}</p>'
                    f'<p class="hk-toc-t"><a href="#part-{i + 1}">{E(p[1])}</a></p><ol>{li}</ol></div>')
        menu.append(f'<li class="hk-menu-p"><a href="#part-{i + 1}">{ROMAN[i]}. {E(p[1])}</a><ol>{li}</ol></li>')
    menu += ['<li><a href="#imena">Імена</a></li>', '<li><a href="#pokazhchyk">Статті книги пам\'яті</a></li>',
             '<li><a href="#dzherela-list">Джерела</a></li>', '</ol>']
    toc = (f'<nav class="hk-toc" aria-labelledby="hkTocH"><h2 id="hkTocH">Зміст</h2><div class="hk-toc-g">'
           + ''.join(cols) + '</div><p class="hk-toc-x"><a href="#dzherela">Передмова</a> <a href="#imena">Імена</a> '
           '<a href="#pokazhchyk">Статті книги пам\'яті</a> <a href="#dzherela-list">Джерела</a></p></nav>')

    bar = (f'<div class="hk-bar" id="hkBar"><div class="hk-bar-i"><p class="hk-bar-cur" aria-live="off"></p>'
           f'<button type="button" class="hk-bar-btn" aria-expanded="false" aria-controls="hkBarMenu">Зміст</button></div>'
           f'<nav class="hk-bar-menu" id="hkBarMenu" hidden aria-label="Зміст сторінки">{"".join(menu)}</nav></div>')

    def chapter(cid, num=None, extra_cls=''):
        title, sub, body = secs[cid]
        numh = f'<span class="hk-ch-n">{num}</span>' if num else ''
        subh = f'<p class="hk-ch-s">{E(sub)}</p>' if sub else ''
        barlab = (f'<i>{num}</i> ' if num else '') + E(title)
        return (f'<section class="hk-sec{extra_cls}" id="{cid}" aria-labelledby="{cid}-h" data-bar="{html.escape(barlab, quote=True)}">\n'
                f'<header class="hk-ch">{numh}<h2 id="{cid}-h">{E(title)}</h2>{subh}</header>\n'
                f'<div class="hk-flow">\n{body}\n</div>\n</section>')

    def part(i, p):
        return (f'<section class="hk-part" id="part-{i + 1}" aria-labelledby="part-{i + 1}-h" data-bar="{ROMAN[i]}. {html.escape(p[1], quote=True)}">'
                f'<div class="hk-part-f"><p class="hk-part-k">Частина {p[0]}</p>'
                f'<h2 id="part-{i + 1}-h">{E(p[1])}</h2><p class="hk-part-d">{E(p[2])}</p>'
                f'<blockquote class="hk-part-q"><p>«{E(p[3].rstrip("."))}».</p>'
                f'<footer>{E(p[4])} <span class="hk-ri">({ref_plain(p[5])})</span></footer></blockquote></div></section>')

    body = [chapter('dzherela', extra_cls=' hk-sec--front')]
    for i, p in enumerate(PARTS):
        body.append(part(i, p))
        for cid in p[6]:
            body.append(chapter(cid, chap_no[cid]))

    imena = (f'<section class="hk-sec hk-sec--names" id="imena" aria-labelledby="imena-h" data-bar="Імена">\n'
             f'<header class="hk-ch"><h2 id="imena-h">Імена</h2><p class="hk-ch-s">«Сефер Домбровіца», с.{NB}855–869</p></header>\n'
             f'<div class="hk-flow">\n'
             f'<p>Список загиблих у книзі пам\'яті склав Книжковий комітет. Комісія «йшла за пам\'яттю» — від вулиці до вулиці й від будинку до будинку; складений так список надрукували на ротаторі й розіслали всім землякам на виправлення, а з виправленнями впорядкували за абеткою. <span class="hk-sn"><span class="hk-sn-t">{src_label("КП, с. 855")}</span></span></p>\n'
             f'<p>«Звісно, нам це вдалося не в усіх випадках, бо відтоді минули десятки років і ці подробиці стерлися з пам\'яті», — пише комітет. Тому деякі записи загальні, без імен: людину названо за вулицею, ремеслом або прізвиськом. Імена записано так, як їх пам\'ятали родини. Порядок — як у книзі, за єврейською абеткою; біля прізвища подано його написання їдишем і сторінку книги.</p>\n'
             f'<blockquote><p>«Ми прагнули до того, щоб ніхто не був забутий».</p></blockquote>\n'
             f'</div>\n'
             f'<div class="hk-nsearch"><label for="hkNq">Знайти прізвище чи ім\'я</label>'
             f'<input id="hkNq" type="search" autocomplete="off" spellcheck="false" placeholder="Наприклад, Бічик">'
             f'<p id="hkNc" role="status">{total} записів, родина за родиною</p></div>\n'
             f'<div class="hk-names" id="hkNl">\n{names_list}\n</div>\n</section>')
    body.append(imena)
    body.append(chapter('pokazhchyk', extra_cls=' hk-sec--back'))
    body.append(chapter('dzherela-list', extra_cls=' hk-sec--back'))

    css = rd(T + 'holokost.css')
    page = (HEAD.replace('@@FONTS@@', FONTS).replace('@@CSS@@', css)
            + '<!-- Header -->\n' + header + '\n<main class="hk">\n' + hero + bar + '\n' + toc + '\n'
            + '\n\n'.join(body) + '\n' + LB + '</main>\n<!-- Footer -->\n' + footer
            + '\n<script src="app.js?v=18"></script>\n' + JS + '</body>\n</html>\n')
    return page


if __name__ == '__main__':
    out = build()
    main = out.split('<main class="hk">')[1].split('<!-- Footer -->')[0]
    bad = [w for w in ('українськ', 'Українськ', 'націоналіст', 'бульбів', 'бандерів')
           if w in re.sub(r'українськ\w* переклад\w*|українцем', '', main)]
    if bad:
        print('УВАГА: на сторінці є', bad)
    if re.search(r'\bза (словами|його|її|їхніми|підрахунком|даними|розповіддю)', main):
        print('УВАГА: конструкція «за X»:', re.findall(r'.{30}\bза (?:словами|його|її|їхніми|підрахунком|даними|розповіддю).{20}', main))
    with open(R + OUT, 'w', encoding='utf-8') as f:
        f.write(out)
    print(OUT, len(out))
