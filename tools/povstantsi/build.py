# -*- coding: utf-8 -*-
"""Збирає povstantsi-1918.html з tools/povstantsi/people.py.
Запуск з кореня репозиторію:  python3 tools/povstantsi/build.py
Шапку й підвал бере з worobin-1918.html, щоб меню на обох сторінках збігалося."""
import os, re, html, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
g = {}; exec(open(os.path.join(HERE, 'people.py'), encoding='utf-8').read(), g)
P, TIERS, SUSPECTS = g['P'], g['TIERS'], g['SUSPECTS']
W = open(os.path.join(ROOT, 'worobin-1918.html'), encoding='utf-8').read()
e = lambda s: html.escape(s, quote=False)
ROMAN = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI', 7: 'VII'}
SRC = {'S': ('Справа', 'польська кримінальна справа 1919–1923 років'),
       'T': ('Степанов', 'книжка Л. Степанова «Безсмертя батьків», 1968'),
       'G': ('Газети', 'радянські газети й спогади 1920-х — 1980-х років'),
       'R': ('Родина', 'учнівська робота Є. Афанасьєва «Доля учасника Домбровицького повстання 1918–1919 рр. за родинним архівом» і музейна добірка'),
       'D': ('Довідки', 'архівні довідки про репресованих, біографічні довідники, краєзнавчі книжки, книги пам\'яті, спогади, еміграційна преса, пізніші дослідження й інтерв\'ю'),
       'F': ('Фото 1925', 'світлина учасників повстання, Харків, 1925')}
BLOCKS = [('S', 'Польська справа'), ('T', 'Степанов, «Безсмертя батьків»'), ('G', 'Газети й спогади'), ('R', 'Робота Є. Афанасьєва й музейна добірка'), ('D', 'Архівні довідки й дослідження')]
byid = {p['id']: p for p in P}

# ── біографії одним текстом: bios/*.md, блоки «=== id» ──
import glob
BIO = {}
for _f in sorted(glob.glob(os.path.join(HERE, 'bios', '*.md'))):
    for _m in re.finditer(r'^=== (\S+)\n(.*?)(?=^=== |\Z)', open(_f, encoding='utf-8').read(), re.S | re.M):
        BIO[_m.group(1)] = _m.group(2).strip()
missing = [p['id'] for p in P if p['id'] not in BIO]
assert not missing, missing
SRC_LONG = {'S': 'польська кримінальна справа 1919–1923 років',
            'T': 'книжка Л. Степанова «Безсмертя батьків» (1968)',
            'G': 'радянські газети й спогади 1920-х — 1980-х років',
            'R': 'учнівська робота Є. Афанасьєва «Доля учасника Домбровицького повстання 1918–1919 рр. за родинним архівом» і музейна добірка',
            'D': 'архівні довідки про репресованих, біографічні довідники, краєзнавчі книжки, книги пам\'яті, спогади, еміграційна преса й пізніші дослідження',
            'F': 'світлина учасників повстання, Харків, 1925'}

# ── обличчя на світлині 1925 року (координати з worobin-1918.html) ──
K25 = []
for _k, _l, _t, _r, _n, _name in re.findall(r'<button type="button" class="w18-k25-f" data-k="([^"]+)" style="left:([\d.]+)%;top:([\d.]+)%;--r:([\d.]+)%" aria-label="(\d+)\. ([^"]+)">', W):
    _a = re.search(r'<li id="k25-' + re.escape(_k) + r'" class="w18-k25-t[^"]*" data-k="[^"]+"><a class="w18-k25-a" href="povstantsi-1918\.html#p-([^"]+)"', W)
    K25.append((_l, _t, _r, _n, _name, _a.group(1) if _a else None))

# ── зв'язки з пресою ──
import sys; sys.path.insert(0, HERE)
from press_links import links as _press_links
PRESS = {a['id']: a for a in json.load(open(os.path.join(ROOT, 'press-data.json'), encoding='utf-8'))}
PL = {pid: sorted(set(ids), key=lambda i: (PRESS[i].get('date') or str(PRESS[i].get('year')), i)) for pid, ids in _press_links(P, list(PRESS.values())).items()}
MON = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII']
def pdate(a):
    p = (a.get('date') or '').split('-')
    if len(p) == 3 and p[1] != '00' and p[2] != '00': return f'{int(p[2])}.{MON[int(p[1]) - 1]}.{p[0]}'
    if len(p) >= 2 and p[1] not in ('', '00'): return f'{MON[int(p[1]) - 1]}.{p[0]}'
    return str(a.get('year') or '')
def press_block(p):
    ids = PL.get(p['id'])
    if not ids: return ''
    li = ''.join(f'<li><a href="presa.html?id={i}"><time>{pdate(PRESS[i])}</time> <b>«{e(PRESS[i]["source"])}»</b>. {e(PRESS[i]["headline"])}</a></li>' for i in ids)
    return f'<div class="pv-press"><p><b>У пресі</b></p><ul>{li}</ul></div>'

def links(s):
    s = e(s)
    def rep(m):
        kind, ref, txt = m.group(1), m.group(2), m.group(3)
        if kind == 'doc': return f'<a href="worobin-1918.html#doc-{ref}">{txt}</a>'
        if kind == 'p':
            assert ref in byid, ref
            return f'<a href="#p-{ref}" class="pv-xref">{txt}</a>'
        if kind == 'sec': return f'<a href="worobin-1918.html#{ref}">{txt}</a>'
    return re.sub(r'\[\[(doc|p|sec):([^|\]]+)\|([^\]]+)\]\]', rep, s)

def initials(name):
    w = [x for x in re.split(r'[\s(]+', name) if x and x[0].isalpha()]
    return (w[0][0] + (w[1][0] if len(w) > 1 else '')).upper()

def tags(src, cls='pv-tag'):
    return ''.join(f'<i class="{cls} pv-t-{k}" title="{SRC[k][1]}">{SRC[k][0]}</i>' for k in src)

def face(p, size='s'):
    if p.get('photo'):
        return f'<img src="{p["photo"]}" alt="" loading="lazy" decoding="async">'
    return f'<span class="pv-mono" aria-hidden="true">{initials(p["name"])}</span>'

def more_ph(p):
    """Додаткові світлини під головним портретом: [(мініатюра, велика, підпис), ...]."""
    if not p.get('more'): return ''
    return '<div class="pv-por-more">' + ''.join(
        f'<button type="button" data-lb={json.dumps(b)} data-cap={json.dumps(c, ensure_ascii=False)} aria-label="Інша світлина: {e(c)}"><img src="{t}" alt="" loading="lazy" decoding="async"></button>'
        for t, b, c in p['more']) + '</div>'

def soviet_only(p): return 'S' not in p['src']

# ── плитки покажчика ──
def tile(p):
    so = ' data-sov="1"' if soviet_only(p) else ''
    full = ''
    return (f'<li data-name="{e(p["name"].lower())} {e(p.get("alt","").lower())}" data-tier="{p["tier"]}"{so}>'
            f'<a href="#p-{p["id"]}" class="pv-tile"><span class="pv-face">{face(p)}</span>'
            f'<span class="pv-tile-tx"><b>{e(p["name"])}{full}</b><small>{e(p["role"])}</small>'
            f'<span class="pv-tile-m">{e(life_short(p))}</span></span></a></li>')

def life_short(p):
    l = (p.get('life') or '').strip()
    parts = [x for x in (p.get('place') if p.get('place') not in (None, '', '—') else '', '' if (not l or l in ('? — ?', '—')) else l) if x]
    return ', '.join(parts)

# ── біографії ──
def paras(t):
    out = []
    for blk in re.split(r'\n\s*\n', t.strip()):
        blk = blk.strip()
        if blk.startswith('### '):
            out.append(f'<h4>{e(blk[4:])}</h4>')
        else:
            out.append(f'<p>{links(blk)}</p>')
    return ''.join(out)

def bio(p):
    so = ' data-sov="1"' if soviet_only(p) else ''
    por = (f'<button type="button" class="pv-por" {"data-lb=%s data-cap=%s" % (json.dumps(p["big"]), json.dumps(p.get("cap",""), ensure_ascii=False)) if p.get("big") else "disabled"} aria-label="Портрет: {e(p["name"])}">{face(p)}</button>')
    life = (p.get('life') or '').strip()
    life = '' if (not life or life in ('? — ?', '—')) else life
    place = p.get('place') if p.get('place') not in (None, '', '—') else ''
    meta = ', '.join(x for x in (life, place) if x)
    head = (f'<header class="pv-bio-h"><div class="pv-por-w">{por}{more_ph(p)}</div>'
            f'<div class="pv-bio-id"><p class="pv-bio-k">{e(p["role"])}</p><h3>{e(p["name"])}</h3>'
            + (f'<p class="pv-meta">{e(meta)}</p>' if meta else '')
            + (f'<p class="pv-alt">{e(p["alt"])}</p>' if p.get('alt') else '') + '</div></header>')
    body = f'<div class="pv-text">{paras(BIO[p["id"]])}</div>'
    srcs = '; '.join(SRC_LONG[k] for k in p['src'])
    foot = f'<p class="pv-src"><b>Джерела.</b> {e(srcs[0].upper() + srcs[1:])}.</p>'
    foot += press_block(p)
    if p.get('links'):
        foot += '<p class="pv-more"><b>Докладніше:</b> ' + ', '.join(f'<a href="{h}">{e(t)}</a>' for t, h in p['links']) + '</p>'
    cls = 'pv-bio' + ('' if len(BIO[p['id']]) > 600 else ' pv-bio--short')
    return f'<article class="{cls}" id="p-{p["id"]}" data-tier="{p["tier"]}" data-name="{e(p["name"].lower())} {e(p.get("alt","").lower())}"{so}>{head}<div class="pv-bio-b">{body}<footer class="pv-bio-f">{foot}</footer></div></article>'

def tier_index():
    out = []
    for t, title, desc in TIERS:
        ps = [p for p in P if p['tier'] == t]
        out.append(f'<section class="pv-tier" data-tier="{t}"><div class="ds-sh"><b>{ROMAN[t]}</b><h2>{title}</h2><span>{len(ps)}</span></div>'
                   f'<p class="pv-tier-d">{desc}</p><ul class="pv-grid">' + ''.join(tile(p) for p in ps) + '</ul></section>')
    return '\n'.join(out)

def bios():
    out = []
    for t, title, desc in TIERS:
        ps = [p for p in P if p['tier'] == t]
        out.append(f'<div class="pv-bios-t" data-tier="{t}"><div class="ds-sh pv-bios-th"><b>{ROMAN[t]}</b><h2>{title}</h2><span>{len(ps)}</span></div>' + ''.join(bio(p) for p in ps) + '</div>')
    return '\n'.join(out)

n_all = len(P); n_full = sum(p['full'] for p in P)
n_case = sum('S' in p['src'] for p in P); n_sov = n_all - n_case
REP = ['stepan-lyaskovets','mykola-lyaskovets','viacheslav-lyaskovets','oleksandr-kononchuk','mykola-hrytsiuk','hnat-nashora','hryhorii-nashora','fedir-rokka','mykola-yefimov','ivan-los','yeremiia-sheremeta','serhii-lyaskovets','fedir-kozubovskyi']
assert all(i in byid for i in REP)
n_rep = len(REP)
def k25_html():
    out = []
    for l, t, r, n, name, pid in K25:
        st = f'left:{l}%;top:{t}%;--r:{r}%'
        if pid:
            out.append(f'<a class="pv-k25-f" href="#p-{pid}" style="{st}"><span>{e(name)}</span></a>')
        else:
            out.append(f'<span class="pv-k25-f is-fam" style="{st}" tabindex="0"><span>{e(name)}</span></span>')
    return ''.join(out)
k25_spots = k25_html()
mosaic_ids = ['stepan-lyaskovets','mykola-lyaskovets','viacheslav-lyaskovets','oleksandr-kononchuk','fedir-rabeshko','oleksandr-sadovskyi',
              'mykola-hrytsiuk','hryhorii-bovhyria','oleksandr-modek','pylyp-borko-bruiaka','hnat-nashora','havrylo-kurach']
mosaic = ''.join(f'<a href="#p-{i}" style="--i:{k}"><img src="{byid[i]["photo"]}" alt="{e(byid[i]["name"])}" decoding="async"></a>' for k, i in enumerate(mosaic_ids))

# ── шаблон ──
head_start = W[:W.find('<meta name="description"')]
head_start = re.sub(r'<link rel="preload" as="image"[^>]*>\n?', '', head_start)
fonts_css = re.search(r'<link rel="stylesheet" href="app\.css[^>]*>.*?<link rel="stylesheet" href="ds\.css[^>]*>', W, re.S).group(0)
header = W[W.find('<body>'):W.find('</header>') + len('</header>')]
header = header.replace('class="nav-doc is-current" aria-current="page"', 'class="nav-doc is-current"')
footer = W[W.find('<footer'):W.find('</footer>') + len('</footer>')]
desc = ('Біографії учасників Дубровицького повстання 1918 року й нападу на Воробин: від керівників ревкому до санітарок. '
        'Кожну зведено в одну розповідь із польської кримінальної справи 1919–1923 років, книжки Л. Степанова, газет, родинних архівів і довідок про репресованих.')

CSS = open(os.path.join(HERE, 'page.css'), encoding='utf-8').read()
JS = open(os.path.join(HERE, 'page.js'), encoding='utf-8').read()

page = f'''{head_start}<meta name="description" content="{e(desc)}">
<title>Учасники повстання 1918 — Дубровиця</title>
    <meta property="og:title" content="Учасники Дубровицького повстання 1918 року">
    <meta property="og:description" content="{e(desc)}">
    <meta property="og:type" content="article">
    <meta property="og:url" content="https://dubrovytsia.site/povstantsi-1918.html">
    <meta property="og:image" content="https://dubrovytsia.site/w18-port/kh25-1200.webp">
    <meta property="og:site_name" content="Дубровиця · цифровий архів">
    <meta property="og:locale" content="uk_UA">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="canonical" href="https://dubrovytsia.site/povstantsi-1918.html">
<script>!function(){{var t=localStorage.getItem('theme')||'light';document.documentElement.setAttribute('data-theme',t)}}()</script>
{fonts_css}
<style>
{CSS}
</style>
</head>
{header}

<main class="pv">
<section class="pv-hero" aria-labelledby="pvTitle">
  <div class="pv-hero-in">
    <div class="pv-hero-t">
      <nav class="cover-crumbs" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span><a href="plater.html">Плятери</a><span>/</span><a href="worobin-1918.html">Дубровицьке повстання</a><span>/</span>Учасники</nav>
      <p class="cover-kicker">Дубровицьке повстання, листопад 1918 — січень 1919</p>
      <h1 class="cover-title" id="pvTitle">Учасники <em>повстання</em></h1>
    </div>
    <div class="pv-hero-r">
      <p class="cover-lede">Біографії людей, які готували повстання в Дубровиці, вели загони на Воробин, лежали пораненими в лікарні, сиділи під судом, доглядали поранених. Про кожного зібрано все, що відомо, і розказано по порядку — від народження до смерті.</p>
      <dl class="cover-facts">
        <div><dt>людей у реєстрі</dt><dd>{n_all}</dd></div>
        <div><dt>згадані в польській справі</dt><dd>{n_case}</dd></div>
        <div><dt>загинули в репресіях</dt><dd>{n_rep}</dd></div>
      </dl>
    </div>
  </div>
  <figure class="pv-k25">
    <div class="pv-k25-st">
      <img src="w18-port/kh25.webp" srcset="w18-port/kh25-1200.webp 1200w, w18-port/kh25.webp 2400w" sizes="(max-width: 1400px) 100vw, 1400px" alt="Колишні учасники Дубровицького повстання з родинами, Харків, 1925 рік" width="2400" height="1427" decoding="async" fetchpriority="high">
      {k25_spots}
    </div>
    <figcaption><span>Харків, 1925. Колишні учасники повстання з родинами. <i class="pv-k25-d">Наведіть на обличчя, щоб побачити ім'я; натисніть, щоб відкрити біографію.</i><i class="pv-k25-m">Гортайте світлину вбік.</i></span><a href="worobin-1918.html#kharkiv-1925">Усі 28 людей на світлині</a></figcaption>
  </figure>
</section>

<div class="pv-wrap">
<section class="pv-intro">
  <p class="pv-lead-big">Про учасників повстання розповідають джерела, які писали люди з протилежних боків. Польська кримінальна справа 1919–1923 років знає нападників на Воробин із лікарняної книги, доносів і допитів. Книжка Лева Степанова «Безсмертя батьків» (1968) і радянські газети знають ревком і загони, але мовчать про розстріл полонених, про суд і про те, що багатьох керівників повстання 1937–1938 років розстріляли. Родинні архіви й архівні довідки про репресованих заповнюють ці прогалини, а єврейська книга пам'яті Дубровиці, білоруські краєзнавчі книжки й львівський «Літопис Червоної Калини» показують тих самих людей ще з одного боку.</p>
  <p class="pv-lead-big">Кожну біографію зведено з усіх цих джерел в одну розповідь. Де джерела розходяться — у датах, ролі людини, обставинах смерті, — у тексті сказано, хто що пише. Посилання на аркуші польської справи відкривають документ, сторінки в дужках — це сторінки книжки Степанова.</p>
  <p class="pv-note">Радянські автори ведуть дати повстання на 13 днів пізніше: напад на Воробин, який польські документи датують 21–22 листопада 1918 року, у Степанова відбувається 4–5 грудня. <a href="worobin-1918.html#dvi-pamiati">Дві версії однієї ночі</a></p>
</section>

<div class="pv-bar" role="search">
  <label class="pv-search"><span class="sr-only">Пошук за ім'ям</span><input type="search" id="pvQ" placeholder="Знайти за ім'ям або прізвищем" autocomplete="off"></label>
  <div class="pv-chips" role="group" aria-label="Фільтр">
    <button type="button" class="pv-chip is-on" data-f="all">Усі</button>
    <button type="button" class="pv-chip" data-f="case">Є в польській справі</button>
    <button type="button" class="pv-chip" data-f="sov">Лише радянські джерела</button>
  </div>
  <p class="pv-count" id="pvCount" aria-live="polite"></p>
</div>

<section class="pv-index" aria-label="Покажчик">
{tier_index()}
</section>

<p class="pv-thanks">Дякуємо Сергію Якубовичу за цінні матеріали, якими він поділився: світлини й альбом газетних вирізок «Літа буремні, незабутні».</p>

<section class="pv-bios" aria-label="Біографії">
{bios()}
</section>

<section class="pv-susp">
  <div class="ds-sh"><b>—</b><h2>Підозрювані, але не учасники</h2><span>не в реєстрі</span></div>
  <p>{e(SUSPECTS)} <a href="worobin-1918.html#nevynni">Однофамільці й доноси →</a></p>
</section>
</div>
</main>

<div class="pv-lb" id="pvLb" hidden><button type="button" class="pv-lb-x" aria-label="Закрити">×</button><figure><img alt=""><figcaption></figcaption></figure></div>

{footer}

<script src="app.js?v=20"></script>
<script>
{JS}
</script>
</body>
</html>
'''
open(os.path.join(ROOT, 'povstantsi-1918.html'), 'w', encoding='utf-8').write(page)
print('povstantsi-1918.html', len(page), 'людей', n_all, 'повних', n_full)

# ── для розділу «Люди» сторінки worobin-1918: стислий покажчик (повні біографії — у реєстрі) ──
def w18_list():
    def life(p):
        l = (p.get('life') or '').strip()
        return '' if not l or l in ('? — ?', '—') else l
    def entry(p):
        ph = (f'<img src="{p["photo"]}" alt="" loading="lazy" decoding="async">' if p.get('photo')
              else f'<span aria-hidden="true">{initials(p["name"])}</span>')
        meta = ' · '.join(x for x in (p.get('place') if p.get('place') not in (None, '', '—') else '', life(p)) if x)
        case = '<i title="згаданий у польській кримінальній справі">у справі</i>' if 'S' in p['src'] else ''
        return (f'<li><a href="povstantsi-1918.html#p-{p["id"]}"><span class="w18-ix-f">{ph}</span>'
                f'<span class="w18-ix-t"><b>{e(p["name"])}</b><small>{e(p["role"])}</small>'
                f'<span class="w18-ix-m">{e(meta)}{case}</span></span></a></li>')
    n_case = sum('S' in p['src'] for p in P)
    out = ['<div class="w18-ix">',
           f'<p class="w18-ix-sum"><b>{n_all}</b> людей у реєстрі, з них <b>{n_case}</b> згадані в польській кримінальній справі. '
           f'<a href="povstantsi-1918.html">Відкрити реєстр з біографіями →</a></p>']
    for t, title, desc in TIERS:
        ps = [p for p in P if p['tier'] == t]
        out.append(f'<section class="w18-ix-g"><h3><b>{ROMAN[t]}</b>{title}<small>{len(ps)}</small></h3><p>{e(desc)}</p>'
                   f'<ul>{"".join(entry(p) for p in ps)}</ul></section>')
    out.append('</div>')
    return ''.join(out)
open(os.path.join(HERE, 'w18-list.html'), 'w', encoding='utf-8').write(w18_list())

# ── зв'язки в читалці преси: presa.html, між /*W18_LINKS_START*/ і /*W18_LINKS_END*/ ──
by_art = {}
for p in P:
    for i in PL.get(p['id'], []):
        by_art.setdefault(i, []).append([p['id'], p['name']])
pp = os.path.join(ROOT, 'presa.html')
ps = open(pp, encoding='utf-8').read()
a = ps.index('/*W18_LINKS_START*/'); b = ps.index('/*W18_LINKS_END*/')
ps = ps[:a] + '/*W18_LINKS_START*/var W18_LINKS=' + json.dumps(by_art, ensure_ascii=False, separators=(',', ':')) + ';' + ps[b:]
open(pp, 'w', encoding='utf-8').write(ps)
print('presa.html: зв\'язки для', len(by_art), 'статей,', sum(map(len, by_art.values())), 'згадок')
