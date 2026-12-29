"""Словник давніх слів: пошук слів у текстах, підказки на сторінках, сторінка slovnyk.html. Дані — slovnyk_dani.py.

dopovnyty(d, B)   — додає до «Термінів» документа слова зі словника, які є в перекладі (викликає akt_storinka).
pidkazky(f)       — підкреслює перше вживання слова в абзацах сторінки f.
storinka(S)       — сторінка словника; викликати після всіх документів."""
import re, json, html as H, collections
import slovnyk_dani as D

L_ = "А-Яа-яІіЇїЄєҐґA-Za-z’'"
SL = []          # (слово, вираз або None, пояснення, група)
for g, t in D.SLOVA.items():
    for r in t.strip().split('\n'):
        n, rx, p = [x.strip() for x in r.split(' | ')]
        c = None if rx == '-' else re.compile('(?<![%s-])(?:%s)(?![%s-])' % (L_, rx.replace('~', "[а-яіїєґ’']{0,6}"), L_), re.I)
        SL.append((n, c, p, g))
assert len({s[0] for s in SL}) == len(SL), collections.Counter(s[0] for s in SL).most_common(3)
IM = {}          # назва малими літерами → номер
for k, s in enumerate(SL):
    for x in [s[0]] + s[0].split(', '): IM.setdefault(x.strip().lower(), k)
VLASNI = {'Едукаційна комісія', 'Річ Посполита', 'Miserere', 'Rorate', 'Te Deum', 'Головна школа', 'Фонтан Герона'}
VZHYV = collections.defaultdict(list)
esc = lambda s: H.escape(s, quote=True)


def znaity(k, t):
    """Місця слова k у тексті t. З великої літери посеред речення — це назва (село Рудня), а не слово."""
    n, c, _, _ = SL[k]
    if not c: return
    for m in c.finditer(t):
        if m.group(0)[0].isupper() and n not in VLASNI and m.start() and not re.search(r'(?:[.!?:;…)\]]|\d)\s*[«„]?$|^\s*[«„]?$', t[:m.start()]): continue
        yield m.start(), m.end()


def rx(nazva):
    """Номер слова словника за назвою терміна документа або None."""
    k = IM.get(re.sub(r'\s*\(.*?\)', '', nazva).strip().lower())
    return k if k is not None and SL[k][1] else None


def dopovnyty(d, B):
    plain = lambda s: H.unescape(re.sub('<[^>]+>', '', s)).strip()
    tut = {m.group(1).lower(): m.group(2) for m in re.finditer(r'(?:^|[.>]\s*)([А-ЯІЇЄҐ][а-яіїєґ’]+) — (тут [^.]+)', re.sub('<[^>]+>', ' ', d.get('trnote') or ''))}
    ye = set(); out = []
    for li in re.findall(r'<li>(.*?)</li>', d.get('subjects') or '', re.S):
        t = plain(li); n = re.split(r'\s[—–]\s', t)[0].strip().rstrip('.:'); k = IM.get(re.sub(r'\s*\(.*?\)', '', n).lower())
        if k is not None:
            ye.add(k)
            if n == t.rstrip('.:'): li = '<p><strong>%s</strong> — %s</p>' % (H.escape(n, quote=False), H.escape(tut.get(n.lower(), SL[k][2]), quote=False))
        out.append(li)
    for k, (n, c, p, _) in enumerate(SL):
        if not c or not any(next(znaity(k, t), None) for t in B): continue
        VZHYV[k].append(d['id'])
        if k in ye: continue
        if any(x in tut for x in n.lower().split(', ')): p = tut[next(x for x in n.lower().split(', ') if x in tut)]
        out.append('<p><strong>%s</strong> — %s</p>' % (n, H.escape(p, quote=False)))
    return dict(d, subjects='<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in out) if out else d.get('subjects'))


NI = {'a', 'button', 'h1', 'h2', 'h3', 'h4', 'figcaption', 'nav', 'label', 'script', 'style', 'svg', 'blockquote', 'footer', 'time', 'cite', 'output'}


def pidkazky(f, bez=()):
    """Перше вживання кожного слова в абзацах <p> сторінки."""
    t = open(f, encoding='utf-8').read(); a = t.find('<main'); z = t.rfind('</main>')
    if a < 0 or 'id="slD"' in t: return 0
    ch = re.split(r'(<[^>]+>)', t[a:z]); st = []; uz = {}
    for i, c in enumerate(ch):
        if i % 2:
            m = re.match(r'<(/?)([a-zA-Z0-9]+)', c)
            if not m or c.endswith('/>') or m.group(2).lower() in ('img', 'br', 'input', 'link', 'meta', 'hr', 'path', 'wbr', 'circle'): continue
            x = m.group(2).lower()
            if m.group(1):
                while st and st.pop() != x: pass
            else: st.append(x)
            continue
        if 'p' not in st or NI & set(st) or len(c) < 4: continue
        hv = []
        for k, (n, r, _, _) in enumerate(SL):
            if not r or k in uz or n in bez: continue
            for x, y in znaity(k, c):
                if '&' in c[x:y] or any(x < q and y > p for p, q, _ in hv): continue
                if c[x].isupper() and not c[:x].strip(' «„') and n not in VLASNI and not ch[i - 1].startswith('<p'): continue      # назва після посилання
                hv.append((x, y, k)); uz[k] = 1; break
        for x, y, k in sorted(hv, reverse=True):
            c = c[:x] + '<span class="sl" role="button" tabindex="0" data-k="%d">%s</span>' % (k, c[x:y]) + c[y:]
        ch[i] = c
    if uz:
        js = json.dumps({str(k): [SL[k][0], SL[k][2]] for k in uz}, ensure_ascii=False).replace('</', '<\\/')
        t = t[:a] + ''.join(ch) + t[z:]
        t = t.replace('</head>', '    <link rel="stylesheet" href="slovnyk.css?v=1">\n</head>', 1).replace('</body>', '<script type="application/json" id="slD">%s</script>\n<script src="slovnyk.js?v=1"></script>\n</body>' % js, 1)
        open(f, 'w', encoding='utf-8').write(t)
    return len(uz)


def storinka(S):
    B, R = S.B, S.R
    AB = 'АБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ'
    kl = lambda n: [AB.find(c) if c in AB else 90 + ord(c) % 60 for c in n.upper()]
    ord_ = sorted(range(len(SL)), key=lambda k: kl(SL[k][0])); G = dict(D.GRUPY); li = ''; lit = []
    for k in ord_:
        n, _, p, g = SL[k]; b = n[0].upper() if n[0].upper() in AB else 'A–Z'
        if b not in lit: lit.append(b); li += '<li class="a" id="s-%d" aria-hidden="true">%s</li>' % (len(lit), b)
        v = VZHYV.get(k, []); dc = ''
        if v:
            # до трьох документів: спершу піарські, різних років
            q = sorted(v, key=lambda i: (i not in S.PI, B.BY[i]['sort'])); w = []; r_ = set()
            for i in q:
                y = B.BY[i]['sort'][:4]
                if y not in r_: r_.add(y); w.append(i)
                if len(w) == 3: break
            w.sort(key=lambda i: B.BY[i]['sort'])
            sl = 'документ' if len(v) % 10 == 1 and len(v) % 100 != 11 else 'документи' if len(v) % 10 in (2, 3, 4) and len(v) % 100 not in (12, 13, 14) else 'документів'
            dc = '<span class="d">%s</span>' % ('%d %s, наприклад %s' % (len(v), sl, ', '.join('<a href="%s" title="%s">%s</a>' % (B.url(i), esc(B.BY[i]['title']), R.data(i)[-4:] if re.search(r'\d{4}$', R.data(i)) else B.BY[i]['sort'][:4]) for i in w)))
        li += '<li data-g="%s"><h3%s>%s</h3><div><p>%s</p>%s</div></li>' % (g, '' if b != 'A–Z' else ' lang="la"', esc(n), esc(p), dc)
    cn = collections.Counter(s[3] for s in SL)
    kn = '<button type="button" data-g="" aria-pressed="true">Усі <i>%d</i></button>' % len(SL) + ''.join('<button type="button" data-g="%s" aria-pressed="false">%s <i>%d</i></button>' % (g, esc(t), cn[g]) for g, t in D.GRUPY)
    ab = ''.join('<a href="#s-%d">%s</a>' % (i + 1, b) for i, b in enumerate(lit))
    body = '''<section class="p-w p-us sl-s" id="slova"><div class="p-us-b"><div><label for="slQ">Слово</label><input id="slQ" type="search" autocomplete="off" placeholder="Конвікт, волока, орнат"></div><div role="group" aria-label="Тема" id="slG">%s</div><nav aria-label="Літери" id="slA">%s</nav><output id="slN">%d слів</output></div><ul id="slL">%s</ul><p id="sl0" hidden>Такого слова в словнику немає.</p>
<div class="p-tx p-us-n"><h2>Як користуватися</h2><p>У документах і на сторінках про піарів ці слова підкреслено крапками. Натисніть на слово, і поруч з’явиться пояснення.</p><p>Одне слово в різні часи могло означати різне. Тут пояснено, що воно означає в дубровицьких паперах XVI–XIX століть. Міри в різних місцях відрізнялися, тому подано приблизні.</p></div></section>''' % (kn, ab, len(SL), li)
    hero = '<header class="p-s"><div class="p-w"><div><nav class="p-cr" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span><span aria-current="page">Словник</span></nav><h1>Словник давніх слів</h1><p>Що таке конвікт, волока, юридика й орнат. %d слів зі старих паперів простою мовою.</p></div></div></header>' % len(SL)
    R.page('slovnyk.html', 'Словник давніх слів: %d слів із дубровицьких документів' % len(SL), 'Пояснення давніх слів зі старих документів про Дубровицю: монастир і костел, школа, земля й маєток, суд, уряди, гроші, міри, речі, військо.', body, hero, og='https://i.imgur.com/dHKnHPp.jpeg')
    S.dooform('slovnyk.html')
    t = open('slovnyk.html', encoding='utf-8').read().replace('</head>', '    <link rel="stylesheet" href="slovnyk.css?v=1">\n</head>', 1).replace('</body>', '<script src="slovnyk.js?v=1"></script>\n</body>', 1)
    open('slovnyk.html', 'w', encoding='utf-8').write(t)
    return len(SL)
