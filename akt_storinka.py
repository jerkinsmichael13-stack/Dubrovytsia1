"""Сторінка читання документа (akt-<id>.html): переглядач сканів, переклад, оригінал, паралельно, довідка.

Викликається з build_vlasnyky.doc(). Стилі — akt.css, поведінка — akt.js.
Зіставлення абзаців — akt_paralel.py, прив'язка сканів — akt_skany.py, згадки осіб і місць — akt_slovnyk.py.
Без JavaScript сторінка показує скан, посилання на решту сканів і обидва тексти поруч.
"""
import re, os, json, html as H, collections, math
from PIL import Image
import meta_tags
import slovnyk
import akt_paralel as par, akt_skany as sk, akt_slovnyk as sl, khronika_tekst as kh
from piiary_storinka import PI

VER = '8'
T0 = 0      # номер першого терміна в довідці документа: перед ним люди й місця
esc = lambda s: H.escape(str(s), quote=True)
plain = par.plain
TOK = re.compile(r'<[^>]+>|&(?:#\w+|\w+);|\s+|.', re.S)

I = dict(
    plus='<path d="M12 5v14M5 12h14"/>', minus='<path d="M5 12h14"/>', left='<path d="m15 5-7 7 7 7"/>', right='<path d="m9 5 7 7-7 7"/>',
    rot='<path d="M20 11a8 8 0 1 0-2.3 6"/><path d="M20 5v6h-6"/>', adj='<circle cx="12" cy="12" r="8"/><path d="M12 4v16a8 8 0 0 0 0-16z" fill="currentColor"/>',
    lens='<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8M8 10.5h5M10.5 8v5"/>', full='<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    more='<circle cx="5" cy="12" r="1.2" fill="currentColor"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/><circle cx="19" cy="12" r="1.2" fill="currentColor"/>',
    find='<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.3-4.3"/>', toc='<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>', x='<path d="M6 6l12 12M18 6 6 18"/>')


def ic(k): return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % I[k]


def vstav(h, ev, lo=0, hi=-1):
    """HTML → HTML: вставляє ev {позиція в plain-тексті: рядок} і вирізає проміжок lo..hi."""
    out, p, sp, op = [], 0, True, []
    ev = dict(ev)
    def flush(q):
        for k in sorted(k for k in ev if k <= q): out.append(ev.pop(k))
    for m in TOK.finditer(h):
        t = m.group(0)
        if t[0] == '<' and len(t) > 1:
            inside = p >= lo and (hi < 0 or p < hi)
            if t.startswith('</'):
                if op:
                    if op.pop(): out.append(t)
            elif re.match(r'<br|<img|<hr', t):
                if inside: out.append(t)
            else:
                op.append(inside)
                if inside: flush(p); out.append(t)
            continue
        if t.isspace():
            if sp: continue
            sp = True
            if p >= lo and (hi < 0 or p < hi): flush(p); out.append(' ')
            p += 1; continue
        sp = False
        if p >= lo and (hi < 0 or p < hi): flush(p); out.append(t)
        p += 1 if t[0] != '&' else len(H.unescape(t))
    flush(p)
    return ''.join(out).strip()


def rechennia(t, n=250):
    """Де закінчуються перші одне-два речення (позиція в тексті)."""
    ends = [m.end(1) for m in re.finditer(r'((?:[а-яіїєґ’]{3,}|\d{3,}|[»”)])[.!?]»?)\s+(?=[А-ЯІЇЄҐ«\d])', t)] + [len(t)]
    ends = [e for e in ends if e == len(t) or not re.search(r'\b(?:арк|спр|стор|фонд|зб|див|прибл|стб|вид|вип|ред|розд)\.$', t[:e])]
    best = ends[0]
    for e in ends[:2]:
        if e <= n: best = e
    return best


def mini(u):
    """Мініатюра: для своїх сканів — файл у vlasnyky-scans/th/, для чужих — менший розмір із того самого сайту."""
    if u.startswith('http'):
        if 'digitale-sammlungen' in u or 'polona.pl/iiif' in u: return re.sub(r'/full/\d+,/', '/full/180,/', u)
        if 'prlib.ru' in u: return u.replace('WID=1600', 'WID=180')
        if 'archive.org/download' in u: return re.sub(r'(/page/n\d+)\.jpg$', r'\1_w180.jpg', u)
        if 'upload.wikimedia.org' in u: return u.replace('1920px', '250px')
        return ''
    o = 'vlasnyky-scans/th/' + os.path.basename(u)
    if not os.path.exists(o):
        os.makedirs('vlasnyky-scans/th', exist_ok=True)
        im = Image.open(u).convert('RGB'); im.thumbnail((210, 300), Image.LANCZOS); im.save(o, 'WEBP', quality=62, method=6)
    return o


def velyka(u):
    if 'digitale-sammlungen' in u: return re.sub(r'/full/\d+,/', '/full/full/', u)
    if 'polona.pl/iiif' in u: return re.sub(r'/full/\d+,/', '/full/max/', u)
    if 'prlib.ru' in u: return u.replace('WID=1600', 'WID=3200')
    if 'upload.wikimedia.org' in u: return u.replace('1920px', '3840px')
    return ''


def rik(d): return int(d['sort'][:4])


# ── зв'язки між документами: рахуємо один раз на всю збірку ──
_Z = {}


def zviazky(DOCS):
    if _Z: return _Z
    P = {d['id']: [(e['n'], sl.kliuch(e['n'])) for e in sl.spysok(d['persons'], 'o')] for d in DOCS}
    df = collections.Counter(p for d in DOCS for p in set(d['places']))
    def same(a, b):
        if min(len(a), len(b)) < 2: return False
        return a == b or min(len(a), len(b)) >= 3 and (a <= b or b <= a)
    inshi, rel = {}, {}
    for d in DOCS:
        i = d['id']; y = rik(d); inshi[i] = []; shared = collections.defaultdict(list)
        for n, k in P[i]:
            h = []
            for e in DOCS:
                if e['id'] == i or abs(rik(e) - y) > 60: continue
                if any(same(k, k2) for _, k2 in P[e['id']]): h.append(e); shared[e['id']].append(re.sub(r'\s*\(.*?\)', '', n).split(',')[0])
            inshi[i].append(sorted(h, key=lambda e: abs(rik(e) - y)))
        sc = []
        for e in DOCS:
            if e['id'] == i: continue
            ns = list(dict.fromkeys(shared.get(e['id'], [])))
            pl = [p for p in d['places'] if p in e['places'] and p != 'Дубровиця']
            if not ns and not pl: continue
            dt = abs(rik(e) - y)
            sc.append((min(6, 2 * len(ns)) + sum(1.6 / math.log(1.7 + df[p]) for p in pl) + 3 / (1 + dt / 8), e, ns, pl))
        sc.sort(key=lambda x: -x[0]); rel[i] = sc[:12]
    _Z.update(inshi=inshi, rel=rel)
    return _Z


def spysky(d, inshi, hit, B):
    """Люди, місця, терміни: ті самі списки, з позначками для підказок і посиланнями на інші документи."""
    n = [0]; np_ = len(sl.spysok(d['persons'], 'o')); out = {}
    for key, src in (('o', d['persons']), ('m', d['placesIdx']), ('t', d['subjects'])):
        cnt = [0]
        def r(m):
            i = n[0]; n[0] += 1; cnt[0] += 1
            b = re.sub(r'^\s*<p>|</p>\s*$', '', m.group(1).strip())
            x = ''
            if i in hit: x += '<button type="button" class="ak-in" data-g="%d">Знайти в тексті</button>' % i
            if key == 'o' and i < np_ and inshi[i]:
                x += '<span class="ak-also">Це ім’я є також у документах: %s</span>' % ', '.join('<a href="akt-%s.html" title="%s">%s</a>' % (e['id'], esc(e['title']), esc(str(rik(e)))) for e in sorted(inshi[i][:8], key=lambda e: e['sort']))
            return '<li id="g%d"><span class="ak-gt">%s</span>%s</li>' % (i, b, x and '<span class="ak-gx">%s</span>' % x)
        out[key] = (re.sub(r'<li>(.*?)</li>', r, src or '', flags=re.S), cnt[0])
    return out


def tekst(d, R, T, O, first, hit, smap):
    """Рядки «переклад | оригінал»."""
    # події в перекладі
    ev = collections.defaultdict(dict); seen = set()
    for b in sorted(hit):
        for a, z, i in hit[b]:
            c = (' f' if i not in seen else '') + (' tm' if i >= T0 else ''); f_ = i not in seen; seen.add(i)
            ev[b][z] = ev[b].get(z, '') + '</span>'
            ev[b][a] = ev[b].get(a, '') + '<span class="g%s" data-g="%d"%s>' % (c, i, ' tabindex="0" role="button"' if f_ else '')
    def mark(k, appr=False):
        t = sk.pidpys(d, k)
        if not t: return ''
        s = smap[k]
        if s is None: return '<span class="ak-pg">%s</span> ' % esc(t)
        return '<button type="button" class="ak-pg" data-s="%d" title="%s">%s</button> ' % (s, 'Показати цей аркуш' if not appr else 'Приблизно звідси починається цей аркуш. Показати скан', esc(t))
    for k, (b, p) in R['pg'].items():
        if T[b]['c'] in ('ak-ptitle', 'ak-label') and b + 1 < len(T): b, p = b + 1, 0
        zag = T[b - 1]['t'] if b and T[b - 1]['c'] == 'ak-ptitle' else ''
        if smap[k] is None and zag and p == 0 and (sk.pidpys(d, k).split(',')[0].lower() in zag.lower() or zag.lower() in sk.pidpys(d, k).lower()): continue
        if any(a < p < z for a, z, _ in hit.get(b, [])): p = next(a for a, z, _ in hit[b] if a < p < z)
        ev[b][p] = (mark(k, p > 0) if p not in ev[b] else re.sub(r'^((?:</span>)*)', lambda m: m.group(1) + mark(k, p > 0), ev[b][p], count=1))
    oe = {}
    for k, f in enumerate(first):
        if f < len(O) and (k + 1 >= len(first) or first[k + 1] > f): oe[f] = mark(k)
    h, uk, orr = '', 0, 0
    parts = collections.Counter(p[0] for r in R['r'] for p in r[2])
    for a, b, ps in R['r']:
        L = ''
        for i in range(a, b):
            t = T[i]; c = t['c']
            x = vstav(t['h'], ev.get(i, {}))
            uk += 1
            if t['tag'] != 'p': L += '<%s id="uk-%d"%s>%s</%s>' % (t['tag'], uk, ' class="%s"' % c if c else '', x, t['tag'])
            elif c == 'ak-ptitle': L += '<h3 id="uk-%d">%s</h3>' % (uk, x)
            else: L += '<p id="uk-%d"%s>%s</p>' % (uk, ' class="%s"' % (c + (' zg' if c == 'ak-label' and len(t['t']) <= 90 and t['t'][-1] not in '.]' else '')) if c else '', x)
        Q = ''
        for i, lo, hi in ps:
            t = O[i]; c = t['c']
            x = vstav(t['h'], {0: oe[i]} if i in oe and lo == 0 else {}, lo, hi)
            cl = [c] if c else []
            if parts[i] > 1: cl.append('sp' if lo == 0 else 'ct')
            if c == 'ak-ptitle': orr += 1; Q += '<h3 id="or-%d">%s</h3>' % (orr, x); continue
            idd = ''
            if lo == 0: orr += 1; idd = ' id="or-%d"' % orr
            tg = t['tag']
            Q += '<%s%s%s>%s</%s> ' % (tg, idd, ' class="%s"' % ' '.join(cl) if cl else '', x, tg)
        h += '<div class="ak-row"><div class="uk" lang="uk">%s</div><div class="or" lang="%s">%s</div></div>\n' % (L, mova(d), Q)
    return h


def mova(d):
    m = plain(re.search(r'Мова:</strong>(.*?)</li>', d['meta'], re.S).group(1)).lower()
    for k, v in (('польськ', 'pl'), ('латин', 'la'), ('німец', 'de'), ('російськ', 'ru'), ('французьк', 'fr')):
        if m.startswith(k): return v
    return 'und'


def zmist(T):
    """Зміст: заголовки перекладу, а в довгому тексті без заголовків — початкові слова абзаців."""
    it, n = [], 0
    ch = sum(len(t['t']) for t in T)
    for i, t in enumerate(T):
        if t['c'] == 'ak-ptitle' or t['c'] == 'ak-label' and len(t['t']) <= 90: it.append((i + 1, t['t'] if len(t['t']) <= 90 else t['t'][:84].rsplit(' ', 1)[0].rstrip(' ,.;:—') + '…'))
    it = [x for x in it if re.search('[A-Za-zА-Яа-яІіЇїЄє]', x[1])]
    if len(it) >= 3: return it, False
    ps = [(i + 1, t['t']) for i, t in enumerate(T) if not t['c'] and len(t['t']) > 60]
    if ch < 3800 or len(ps) < 6: return [], False
    st = max(1, math.ceil(len(ps) / 14))
    cut = lambda s: s if len(s) <= 58 else s[:58].rsplit(' ', 1)[0].rstrip(' ,.;:—«') + '…'
    return [(i, cut(t)) for i, t in ps[::st]], True


def dzherela(d, ncap):
    """Посилання «Про документ», що ведуть на скани чи сторінки в архіві або бібліотеці."""
    out = []
    for m in re.finditer(r'<a href="(https?://[^"]+)"[^>]*>(.*?)</a>', d['meta']):
        t = plain(m.group(2)); before = plain(d['meta'][:m.start()] )
        pre = re.search(r'((?:скани?|знімки?|с\.|арк\.|зображення|книга|№)\s*)$', before, re.I)
        if re.match(r'[\d–\- зв.і]+$', t): t = (pre.group(1).strip() if pre else 'с.') + ' ' + t
        out.append((H.unescape(m.group(1)), t[:1].upper() + t[1:], re.sub(r'^https?://(www\.)?([^/]+).*', r'\2', m.group(1))))
    pr = [x for x in out if re.search(r'[?&;]skan=\d+', x[0])]
    return out, ([x[0] for x in pr] if len(pr) == ncap and ncap else [])


def doc(d, k, C):
    """C — простір імен build_vlasnyky: DOCS, date, reflist, STORIES, RIBBON, CHRONICLES, HEADER, FOOTER, GTAG."""
    DOCS, date = C['DOCS'], C['date']; i = d['id']; fn = 'akt-%s.html' % i
    Z = zviazky(DOCS)
    kr = i == kh.ID            # хроніка: власний набір рядків із розділами й поясненнями
    R = par.rows(d) if not kr else dict(k='x', r=[], pg={}); T = par.blocks(d['translation']); O, first = [], []
    for s in d['screens']: first.append(len(O)); O += par.blocks(s['html'])
    d = slovnyk.dopovnyty(d, [t['t'] for t in T]); global T0; T0 = kh.T0 = len(sl.spysok(d['persons'], 'o')) + len(sl.spysok(d['placesIdx'], 'm'))
    E, hit = sl.zhadky(d, [t['t'] for t in T])
    used = {g for v in hit.values() for _, _, g in v}
    smap, caps = sk.skany(d)
    sc = d.get('scans') or []
    if kr and len(T) != len(kh.D): raise SystemExit('хроніка: %d абзаців замість %d' % (len(T), len(kh.D)))
    if kr:          # люди й місця хроніки записано окремо, до них додаємо терміни
        tm = hit; hit = {b: list(v) for b, v in kh.ZH.items()}
        for b, v in tm.items():
            for a, z, g in v:
                if g >= T0 and all(z <= x or a >= y for x, y, _ in hit.get(b, [])): hit.setdefault(b, []).append((a, z, g))
        hit = {b: sorted(v) for b, v in hit.items()}; used = {g for v in hit.values() for _, _, g in v}
    txt = tekst(d, R, T, O, first, hit, smap) if not kr else kh.riadky(hit, vstav)
    L = spysky(d, Z['inshi'][i], used, T)
    links, per = dzherela(d, sum('рядки' not in c and 'зблизька' not in c for c in caps))
    toc, inc = zmist(T) if not kr else ([x[:2] for x in kh.zmist()], False)
    tkl = {n: ' class="kh-tp"' for n, _, p, _ in kh.zmist() if p} if kr else {}
    kick = d['kick'].replace(' · ', ', ')
    S = []; wide = 0
    for n, u in enumerate(sc):
        w = h = 0
        if not u.startswith('http'): w, h = Image.open(u).size
        wide += (w > h * 1.05) if w else 0
        S.append(dict(s=u, w=w, h=h, c=caps[n], t=mini(u), b=velyka(u), a=per[n] if len(per) == len(sc) else ''))
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    # ── переглядач ──
    view = ''
    if S:
        a = S[0]
        th = ''.join('<li><a href="%s" data-i="%d"%s><span class="ak-ti">%s</span><span class="ak-tc">%s</span></a></li>' % (
            esc(x['s']), n, ' aria-current="true"' if n == 0 else '', '<img src="%s" alt="" loading="lazy" decoding="async">' % esc(x['t']) if x['t'] else '<b>%d</b>' % (n + 1), esc(x['c'])) for n, x in enumerate(S))
        lk = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s<small>%s</small></a></li>' % (esc(u), esc(t), esc(s)) for u, t, s in links)
        B = lambda id_, icon, lab, x='': '<button type="button" id="%s" aria-label="%s" title="%s"%s>%s</button>' % (id_, lab, lab, x, ic(icon))
        view = '''<section class="ak-view%s%s" id="ak-view" aria-label="Скани документа">
<div class="ak-stage" id="ak-stage" tabindex="0" role="group" aria-label="Скан. Плюс і мінус змінюють масштаб, стрілки гортають аркуші або рухають збільшений скан"><img id="ak-lo" alt="" hidden draggable="false"><img id="ak-img" src="%s"%s alt="Скан документа «%s»: %s" fetchpriority="high" decoding="async" draggable="false"><div class="ak-lens" id="ak-lens" hidden><img alt="" draggable="false"></div><p class="ak-err" id="ak-err" hidden>Цей скан зберігається на сайті архіву й зараз не відкрився. <a href="%s" target="_blank" rel="noopener">Відкрити на сайті архіву</a></p></div>
<div class="ak-vb" id="ak-vb"><div class="ak-nav">%s<p id="ak-cap" aria-live="polite">%s</p>%s</div>
<div class="ak-tools" role="group" aria-label="Перегляд скана">%s<button type="button" id="ak-zp" aria-haspopup="true" aria-expanded="false" title="Масштаб">100 %%</button>%s%s%s%s%s%s</div>
<div class="ak-pop" id="ak-zm" hidden><button type="button" data-fit="page">Увесь аркуш</button><button type="button" data-fit="width">За шириною</button><button type="button" data-fit="one">100 %%</button></div>
<div class="ak-pop ak-pop--adj" id="ak-am" hidden><label>Яскравість<input type="range" id="ak-br" min="40" max="220" value="100"></label><label>Контраст<input type="range" id="ak-co" min="50" max="300" value="100"></label><div><button type="button" id="ak-iv" aria-pressed="false">Негатив</button><button type="button" id="ak-gr" aria-pressed="false">Чорно-білий</button><button type="button" id="ak-rs">Скинути</button></div></div>
<div class="ak-pop ak-pop--src" id="ak-sm" hidden><ul><li><a id="ak-file" href="%s" target="_blank" rel="noopener">Відкрити файл скана</a></li><li id="ak-arx"%s><a href="%s" target="_blank" rel="noopener">Цей аркуш у архіві</a></li><li><button type="button" id="ak-sl">Копіювати посилання на скан</button></li>%s</ul>%s</div></div>
%s</section>
<div class="ak-sep" id="ak-sep" role="separator" aria-orientation="vertical" aria-label="Ширина скана й тексту" aria-valuemin="28" aria-valuemax="72" aria-valuenow="50" tabindex="0"></div>
''' % (' ak-view--1' if len(S) == 1 else '', ' ak-view--w' if wide * 2 > len(S) else '', esc(a['s']), ' width="%d" height="%d"' % (a['w'], a['h']) if a['w'] else '', esc(d['title']), esc(a['c']), esc(a['s']),
            B('ak-pv', 'left', 'Попередній скан') if len(S) > 1 else '', '%s%s' % (esc(a['c']), '<small>1 з %d</small>' % len(S) if len(S) > 1 else ''), B('ak-nx', 'right', 'Наступний скан') if len(S) > 1 else '',
            B('ak-zo', 'minus', 'Зменшити'), B('ak-zi', 'plus', 'Збільшити'), B('ak-ro', 'rot', 'Повернути'), B('ak-ad', 'adj', 'Яскравість і контраст', ' aria-haspopup="true" aria-expanded="false"'),
            B('ak-lu', 'lens', 'Лупа', ' aria-pressed="false"'), B('ak-fs', 'full', 'На весь екран', ' aria-pressed="false"'), B('ak-mo', 'more', 'Файл і джерело', ' aria-haspopup="true" aria-expanded="false"'),
            esc(a['s']), '' if a['a'] else ' hidden', esc(a['a'] or a['s']),
            '<li><button type="button" id="ak-fw" aria-pressed="true">Скан іде за текстом</button></li>' if len({x for x in smap if x is not None}) > 1 else '',
            '<p>Джерела в мережі</p><ul>%s</ul>' % lk if lk else '', '<ol class="ak-th" id="ak-th" data-hscroll aria-label="Аркуші">%s</ol>' % th if len(S) > 1 else '')
    # ── шапка документа ──
    su = plain(d['summary']); e = rechennia(su); more = su[e:].strip()
    summ = esc(su[:e]) + (' <span class="ak-more" id="ak-more">%s</span> <button type="button" class="ak-mb" id="ak-mb" aria-expanded="false" aria-controls="ak-more" hidden>Повністю</button>' % esc(more) if more else '')
    m = re.search(r'<li><p>\s*<strong>(.*?)</strong>(.*?)</p></li>', d['meta'], re.S)
    sh = m.group(2).strip(); pt = plain(sh); cut = rechennia(pt, 170)
    shf = '<b>%s</b> %s' % (m.group(1), vstav(sh, {}, 0, cut if cut < len(pt) else -1))
    yl = str(d.get('yearLabel') or d['sort'][:4]); big = yl if len(yl) <= 9 else d['sort'][:4]
    cnt = lambda n, a, b, c: '%d %s' % (n, a if n % 10 == 1 and n % 100 != 11 else b if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else c)
    jump = [('#liudy', cnt(L['o'][1], 'особа', 'особи', 'осіб'))] if L['o'][1] else []
    if L['m'][1]: jump.append(('#mistsia', cnt(L['m'][1], 'місце', 'місця', 'місць')))
    if L['t'][1]: jump.append(('#terminy', cnt(L['t'][1], 'термін', 'терміни', 'термінів')))
    jump.append(('#pro-dokument', 'Про документ'))
    pi = i in PI
    head = '''<header class="ak-head"><nav class="ak-cr" aria-label="Навігаційний ланцюжок">''' + ('<a href="piiary.html">Піари в Дубровиці</a><span>/</span><a href="piiary-dokumenty.html">Документи</a>' if pi else '<a href="vlasnyky.html">Князі й власники</a><span>/</span><a href="vlasnyky-dokumenty.html">Документи</a>') + '''</nav>
<div class="ak-y" aria-hidden="true">%s</div><div class="ak-hh"><h1>%s</h1><p class="ak-k">%s. %s</p><p class="ak-sum">%s</p><p class="ak-shf">%s</p><p class="ak-jump">%s</p>%s<p class="ak-pid">Виділені слова можна натиснути: поруч з’явиться пояснення.</p></div></header>''' % (
        esc(big), esc(d['title']), esc(date(d)), esc(kick), summ, shf, ''.join('<a href="%s">%s</a>' % x for x in jump),
        '<nav class="ak-hot" aria-label="Найцікавіше"><h2>Найцікавіше</h2>%s</nav>' % ''.join('<a href="#%s"><b>%s</b><span>%s</span></a>' % (a, b, esc(c)) for a, b, c in d['hot']) if d.get('hot') else '')
    # ── панель ──
    modes = ([('scan', 'Скан<i> і текст</i>')] if S else []) + [('uk', 'Переклад'), ('or', 'Оригінал'), ('par', 'Паралельно')]
    bar = '''<div class="ak-bar" id="ak-bar"><div class="ak-modes" role="group" aria-label="Що показувати">%s</div><p class="ak-bt" aria-hidden="true">%s</p><div class="ak-bb">%s<button type="button" id="ak-fb" aria-label="Шукати в документі" title="Шукати в документі" aria-expanded="false">%s</button><button type="button" id="ak-ab" aria-label="Вигляд тексту" title="Вигляд тексту" aria-expanded="false">Аа</button><button type="button" id="ak-eb" aria-label="Поділитися, цитата, друк" title="Поділитися, друк" aria-expanded="false">%s</button></div>
<form class="ak-find" id="ak-find" role="search" hidden><input type="search" id="ak-q" placeholder="Слово або ім’я" aria-label="Шукати в документі" autocomplete="off" enterkeyhint="search"><output id="ak-qn" for="ak-q"></output><button type="button" id="ak-qp" aria-label="Попередній збіг">%s</button><button type="submit" aria-label="Наступний збіг">%s</button><button type="button" id="ak-qx" aria-label="Закрити пошук">%s</button></form>
%s<div class="ak-pop" id="ak-aa" hidden><div class="ak-sz"><span>Розмір тексту</span><button type="button" id="ak-s0" aria-label="Менший текст">%s</button><button type="button" id="ak-s1" aria-label="Більший текст">%s</button></div><button type="button" id="ak-ff" aria-pressed="false">Шрифт без засічок</button><button type="button" id="ak-gl" aria-pressed="true">Позначати імена, місця й терміни</button></div>
<div class="ak-pop" id="ak-em" hidden><button type="button" id="ak-lk">Копіювати посилання</button><button type="button" id="ak-sr">Поділитися</button><fieldset><legend>Друк або PDF</legend><label><input type="checkbox" id="ak-p-uk" checked>Переклад</label><label><input type="checkbox" id="ak-p-or">Оригінал</label>%s<label><input type="checkbox" id="ak-p-rf" checked>Люди, місця, про документ</label><button type="button" id="ak-pr">Друкувати</button></fieldset></div></div>''' % (
        ''.join('<button type="button" data-m="%s" aria-pressed="false">%s</button>' % x for x in modes), esc(d['title']),
        '<button type="button" id="ak-tb" aria-label="Зміст" title="Зміст" aria-expanded="false">%s</button>' % ic('toc') if toc else '', ic('find'), ic('more'), ic('left'), ic('right'), ic('x'),
        '<nav class="ak-pop ak-tocp" id="ak-tm" aria-label="Зміст" hidden></nav>' if toc else '', ic('minus'), ic('plus'), '<label><input type="checkbox" id="ak-p-sc" checked>Скани</label>' if S else '')
    tocn = '<nav class="ak-toc" id="ak-toc" aria-label="Зміст%s"><h2>%s</h2><ol>%s</ol></nav>' % ('' if not inc else ' за першими словами абзаців', 'Зміст' if not inc else 'Перші слова абзаців', ''.join('<li%s><a href="#uk-%d">%s</a></li>' % (tkl.get(n, ''), n, esc(t)) for n, t in toc)) if toc else ''
    tn = d.get('trnote') or ''
    if tn and not tn.startswith('<p'): tn = '<p>%s</p>' % tn
    lab = d.get('label') or ''
    note = {'p': '', 's': '', 'x': ''}[R['k']]
    body = '''<div class="ak-body%s">%s<article class="ak-txt" id="tekst"><div class="ak-lang" role="group" aria-label="Мова тексту"><button type="button" data-l="uk">Переклад</button><button type="button" data-l="or">Оригінал</button></div>
%s<div class="ak-hd"><b>Переклад українською</b><b>Оригінал</b></div>
%s<div class="ak-tn"><div class="uk">%s<p>Переклад зроблено для «Цифрового архіву Дубровиці».</p></div></div></article><aside class="ak-notes" id="ak-notes" aria-hidden="true"></aside></div>''' % (
        ' has-toc' if toc else '', tocn, '<p class="ak-lb or">%s</p>' % lab if lab else '', txt, tn)
    # ── довідка ──
    meta = d['meta']
    sec = lambda id_, h, x: '<section id="%s"><h2>%s</h2>%s</section>' % (id_, h, x) if x else ''
    ref = '<div class="ak-ref">%s%s%s%s</div>' % (sec('liudy', 'Люди', L['o'][0]), sec('mistsia', 'Місця', L['m'][0]), sec('terminy', 'Терміни', L['t'][0] + '<p class="ak-usi"><a href="slovnyk.html">Увесь словник давніх слів</a></p>' if L['t'][0] else ''), sec('pro-dokument', 'Про документ', meta))
    # ── далі ──
    y = rik(d); own = []
    for lane, w in (('top', ''), ('maria', 'половина Марії'), ('anna', 'половина Анни'), ('bottom', '')):
        for s in C['RIBBON'][lane]:
            if s['sp'][0] <= y < s['sp'][1] or lane == 'top' and s is C['RIBBON'][lane][0] and y < s['sp'][0] and y >= 1184: own.append((s, w))
    ways = ''.join('<li><a href="vlasnyky.html#%s"><span>Хто володів Дубровицею %s року%s</span><b>%s</b></a></li>' % (s['id'], y, ', ' + w if w else '', esc(s['t'])) for s, w in own)
    if pi: ways = '<li><a href="piiary.html"><span>Уся історія монастиря</span><b>Піари в Дубровиці</b></a></li>' + ways
    elif not own: ways += '<li><a href="vlasnyky.html#strichka"><span>Шкала років</span><b>Хто і коли володів Дубровицею</b></a></li>'
    for Ch in C['CHRONICLES']:
        for n, (h, ps) in enumerate(Ch['parts']):
            if any((isinstance(p, list) and i in p) or (isinstance(p, str) and '[[%s|' % i in p) for p in ps):
                ways += '<li><a href="%s#r%d"><span>У хроніці «%s»</span><b>%s</b></a></li>' % (Ch['file'], n + 1, esc(plain(Ch['h1'])), esc(h)); break
    story = next((s for s in C['STORIES'] if i in s['docs'] and len(s['docs']) > 1), None)
    st = '<section class="ak-st"><h2>%s</h2>%s</section>' % (esc(story['t']), C['reflist']([x for x in story['docs'] if x != i], 'ak-rl')) if story else ''
    inst = set(story['docs']) if story else set()
    rl = ''
    for _, e_, ns, pl in [x for x in Z['rel'][i] if x[1]['id'] not in inst][:5]:
        why = [x for x in ('Спільні імена: ' + ', '.join(ns[:3]) if ns else '', ('Спільні місця: ' if not ns else 'місця: ') + ', '.join(pl[:3]) if pl else '') if x]
        rl += '<li><a href="akt-%s.html"><time>%s</time><span>%s<small>%s</small></span></a></li>' % (e_['id'], esc(date(e_)), esc(e_['title']), esc('; '.join(why)))
    rel = '<section><h2>Пов’язані документи</h2><ul class="ak-rl">%s</ul></section>' % rl if rl else ''
    ryad = [j for j, x in enumerate(DOCS) if (x['id'] in PI) == pi]; m_ = ryad.index(k)       # сусіди в межах свого розділу
    sus = (ryad[m_ - 1] if m_ else None, ryad[m_ + 1] if m_ < len(ryad) - 1 else None)
    pn = lambda j, w: '<a class="ak-%s" href="akt-%s.html" rel="%s"><span>%s, %s</span><b>%s</b></a>' % (w, DOCS[j]['id'], w, 'Раніше' if w == 'prev' else 'Далі', esc(date(DOCS[j])), esc(DOCS[j]['title']))
    end = '<div class="ak-end"><div class="ak-w"><nav class="ak-pn" aria-label="Сусідні документи">%s%s</nav><div class="ak-rels">%s%s<section class="ak-ways"><h2>Де це в історії міста</h2><ul>%s</ul></section></div></div></div>' % (
        pn(sus[0], 'prev') if sus[0] is not None else '<span></span>', pn(sus[1], 'next') if sus[1] is not None else '', st, rel, ways)
    dat = dict(id=i, scans=S, title=d['title'], date=date(d), src=pt[:cut])
    desc = su[:300]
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
%s    <script>!function(d){var t;try{t=localStorage.getItem('theme')}catch(e){}d.setAttribute('data-theme',t||'light');d.classList.add('ak-js')}(document.documentElement)</script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Manrope:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="app.css?v=19">
    <link rel="stylesheet" href="ds.css?v=3">
    <link rel="stylesheet" href="akt.css?v=%s">
</head>
<body>
%s
<main class="ak" id="ak" data-show="par" data-scan="%d">
<script>!function(m){var s=+m.dataset.scan,v,l;try{v=localStorage.getItem(s?'ak-mode':'ak-mode0');l=localStorage.getItem('ak-lang')}catch(e){}if(!v)v=s&&innerWidth>900?'scan':innerWidth>1000?'par':'uk';m.dataset.mode=v;m.dataset.scan=v==='scan'?1:0;m.dataset.show=v==='scan'?(l==='or'?'or':'uk'):v}(document.getElementById('ak'))</script>
<div class="ak-split">%s<div class="ak-paper">%s
%s
%s</div></div>
<div class="ak-w">%s</div>
%s
<div class="ak-prn" id="ak-prn" aria-hidden="true"></div>
<script type="application/json" id="ak-d">%s</script>
</main>
%s
<script src="app.js?v=23"></script>
<script src="akt.js?v=%s"></script>
</body>
</html>
''' % (C['GTAG'], esc(desc), esc(d['title']), '    <meta property="og:image" content="%s">\n' % esc(sc[0]) if sc and not sc[0].startswith('http') else '', VER, C['HEADER'].replace('<a href="vlasnyky.html" class="nav-doc is-current" aria-current="page">', '<a href="vlasnyky.html" class="nav-doc">').replace('<a href="piiary.html" class="nav-doc">', '<a href="piiary.html" class="nav-doc is-current" aria-current="true">') if pi else C['HEADER'], 1 if S else 0, view, bar, head, body, ref, end, J(dat), C['FOOTER'], VER)
    open(fn, 'w', encoding='utf-8').write(meta_tags.fix(out, fn))
