#!/usr/bin/env python3
"""Ситуаційні рапорти Сарненського повіту, 1930 і 1935: tools/raporty/data/*.jsonl (+ <src>-docs.json) → raporty-data.js і raporty-pl.json.
Запуск з кореня репозиторію: python3 tools/raporty/build.py
Бере ВСІ файли tools/raporty/data/*.jsonl, тож дані нових джерел з'являються на сторінці після повторної збірки."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(HERE, 'data')

# ── джерела: порядок на сторінці, шифр, опис ──
SRCS = [
    {'id': '357-1-1', 'short': 'січень — липень 1930', 'year': 1930, 'arch': 'ДАРО, ф. 357, оп. 1, спр. 1', 'archive': 'Державний архів Рівненської області', 'fond': 'Сарненське повітове староство',
     'title': 'Звіти повітового староства, 1 січня — 16 липня 1930', 'kind': 'тижневі звіти старости', 'scans_dir': '357-1-1'},
    {'id': '357-1-2', 'short': 'липень — грудень 1930', 'year': 1930, 'arch': 'ДАРО, ф. 357, оп. 1, спр. 2', 'archive': 'Державний архів Рівненської області', 'fond': 'Сарненське повітове староство',
     'title': 'Звіти повітового староства, липень — грудень 1930', 'kind': 'тижневі звіти старости', 'scans_dir': '357-1-2'},
    {'id': '1-2-5196', 'short': 'липень 1935', 'year': 1935, 'arch': 'ДАВО, ф. 1, оп. 2, спр. 5196', 'archive': 'Державний архів Волинської області', 'fond': 'Волинське воєводське управління Державної поліції',
     'title': 'Денні рапорти повітової команди поліції, липень 1935', 'kind': 'денні рапорти поліції'},
    {'id': '1-2-5197', 'short': 'серпень 1935', 'year': 1935, 'arch': 'ДАВО, ф. 1, оп. 2, спр. 5197', 'archive': 'Державний архів Волинської області', 'fond': 'Волинське воєводське управління Державної поліції',
     'title': 'Денні рапорти повітової команди поліції, серпень 1935', 'kind': 'денні рапорти поліції'},
    {'id': '1-2-5198', 'short': 'вересень 1935', 'year': 1935, 'arch': 'ДАВО, ф. 1, оп. 2, спр. 5198', 'archive': 'Державний архів Волинської області', 'fond': 'Волинське воєводське управління Державної поліції',
     'title': 'Денні рапорти повітової команди поліції, вересень 1935', 'kind': 'денні рапорти поліції'},
    {'id': '1-2-5199', 'short': 'жовтень 1935', 'year': 1935, 'arch': 'ДАВО, ф. 1, оп. 2, спр. 5199', 'archive': 'Державний архів Волинської області', 'fond': 'Волинське воєводське управління Державної поліції',
     'title': 'Ситуаційні денні рапорти поліції, жовтень 1935', 'kind': 'денні рапорти поліції'},
    {'id': '1-2-5200', 'short': 'грудень 1935', 'year': 1935, 'arch': 'ДАВО, ф. 1, оп. 2, спр. 5200', 'archive': 'Державний архів Волинської області', 'fond': 'Волинське воєводське управління Державної поліції',
     'title': 'Ситуаційні денні рапорти поліції, грудень 1935', 'kind': 'денні рапорти поліції'},
]
SRC_ORDER = {s['id']: i for i, s in enumerate(SRCS)}
CATS = [('krym', 'Кримінальні злочини'), ('vbyv', 'Вбивства'), ('pozh', 'Пожежі'), ('neshch', 'Нещасні випадки'), ('polit', 'Політичне життя'),
        ('komun', 'Комуністичний рух'), ('prof', 'Профспілки й страйки'), ('gosp', 'Господарство'), ('nastr', 'Настрої й чутки'), ('kord', 'Кордон'),
        ('rel', 'Релігія'), ('osv', 'Освіта й товариства'), ('admin', 'Адміністрація'), ('zdor', "Здоров'я"), ('ogl', 'Загальні огляди'), ('rozsh', 'Розшук і зникнення'), ('inne', 'Інше')]
# загальні огляди звітів старости («Część ogólna», «Uwagi ogólne») без окремої події: у даних — inne, на сторінці — окрема категорія
# зникнення людей, розшук, загублені й знайдені речі та документи: у даних — inne, рубрика на полі показує зміст
ROZSH = re.compile(r'zagini|zaginię|wydaleni|zagubieni|znalezieni|poszukiw|ucieczk|zbiegł', re.I)
OGL_SEC = re.compile(r'^\s*(?:[a-zA-Z0-9IVX]+[/.)]\s*)?(część ogólna|cześć ogólna|czesc ogolna|uwagi ogólne|uwagi ogolne)', re.I)
CATK = [c[0] for c in CATS]
ROLES = {'poszkodowany': 'потерпілий', 'sprawca': 'виконавець (за документом)', 'podejrzany': 'підозрюваний', 'zatrzymany': 'затриманий', 'zabity': 'загиблий',
         'ranny': 'поранений', 'świadek': 'свідок', 'funkcjonariusz': 'посадова особа', 'działacz': 'діяч', 'inne': 'інше'}
GM = {  # гміна в документі → українська назва
    'antonówka': 'Антонівка', 'bielska wola': 'Більська Воля', 'bielska-wola': 'Більська Воля', 'dąbrowica': 'Дубровиця', 'dąbrowica (miasto)': 'Дубровиця',
    'kisorycze': 'Кисоричі', 'klesów': 'Клесів', 'lubikowicze': 'Любиковичі', 'niemowicze': 'Немовичі', 'rafałówka': 'Рафалівка', 'włodzimierzec': 'Володимирець',
    'sarny': 'Сарни', 'sarny (miasto)': 'Сарни', 'tomaszgród': 'Томашгород', 'wysock': 'Висоцьк', 'wysock (pow. stoliński)': 'Висоцьк (Столінський повіт)',
    'bereźne': 'Березне', 'rokitno': 'Рокитне', 'stepań': 'Степань', 'wiczówka (pow. piński)': 'Вичівка (Пінський повіт)', 'stolin (pow. stoliński)': 'Столін (Столінський повіт)',
    'dąbrowica (wiejska)': 'Дубровиця', 'sarny (wiejska)': 'Сарни', 'moroczno': 'Морочне', 'dukszty': 'Dukszty', 'kuchocka wola': 'Кухоцька Воля', 'ludwipol': 'Людвипіль', 'maniewicze': 'Маневичі', 'tatyń': 'Татинь [?]', 'powórsk': 'Поворськ', 'lubitów': 'Любитів', 'krzywowierzba (pow. włodawski)': 'Кшивовежба (Влодавський повіт)', 'pow. drohobycki': 'Дрогобицький повіт', 'pow. tomaszowski': 'Томашівський повіт'}
COUNTY = {'Антонівка', 'Більська Воля', 'Дубровиця', 'Кисоричі', 'Клесів', 'Любиковичі', 'Немовичі', 'Рафалівка', 'Володимирець', 'Сарни'}   # гміни й міста Сарненського повіту
UA = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'h', 'ґ': 'g', 'д': 'd', 'е': 'e', 'є': 'ie', 'ж': 'zh', 'з': 'z', 'и': 'y', 'і': 'i', 'ї': 'i', 'й': 'i', 'к': 'k',
      'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
      'ь': '', 'ю': 'iu', 'я': 'ia', "'": '', '’': '', 'ʼ': ''}
PLL = {'ą': 'a', 'ć': 'c', 'ę': 'e', 'ł': 'l', 'ń': 'n', 'ó': 'o', 'ś': 's', 'ź': 'z', 'ż': 'z'}

def slug(s):
    s = re.sub(r'\[.*?\]', '', str(s or '')).strip().lower()
    out = ''.join(UA.get(ch, PLL.get(ch, ch)) for ch in s)
    return re.sub(r'[^a-z0-9]+', '-', out).strip('-')

def clean_uk(s): return re.sub(r'\s*\[\?\]', '', str(s or '')).strip()

def gm_uk(g):
    if not g: return ''
    k = str(g).strip().lower()
    if k in GM: return GM[k]
    k2 = re.sub(r'^gm(\.|ina)\s+', '', k)
    return GM.get(k2, str(g).strip())

def cats_of(c):
    c = c if isinstance(c, list) else [c]
    out = [x for x in c if x in CATK]
    return out or ['inne']

# ── приховування імен (tools/raporty/redact.json): [{"id": "<id пункту>", "strings": ["Ім'я Прізвище", …], "replace": "…"}] ──
# Рядки замінюються в title_uk і text_uk; люди, чиє uk або pl містить такий рядок, вилучаються з покажчика. text_pl і скани не змінюються.
REDACT_DEFAULT = "[ім'я потерпілої не подаємо]"
REDACT = {}
_rf = os.path.join(HERE, 'redact.json')
if os.path.exists(_rf):
    for r in json.load(open(_rf, encoding='utf-8')).get('items', []):
        if r.get('id') and r.get('strings'): REDACT.setdefault(r['id'], []).append(r)
def redact(it):
    for r in REDACT.get(it['id'], []):
        rep = r.get('replace') or REDACT_DEFAULT
        for x in r['strings']:
            for k in ('title_uk', 'text_uk'):
                if it.get(k): it[k] = it[k].replace(x, rep)
        it['people'] = [p for p in it.get('people') or [] if not any(x in (p.get('uk') or '') or x in (p.get('pl') or '') or (p.get('uk') or '') in x or (p.get('pl') or '') in x for x in r['strings'])]

def pl_norm(x):
    x = re.sub(r'\[.*?\]|\(.*?\)', '', str(x or '')).lower()
    x = ''.join(PLL.get(ch, ch) for ch in x)
    return re.sub(r'[^a-z0-9]+', ' ', x).strip()

# одне поселення, хоча документи відносять його до різних гмін (зміни меж або неточність писаря): об'єднуємо за польською назвою
SAME_PL = {'male siedliszcze', 'tomaszgrod', 'czudel', 'police', 'rokitno', 'zolkinie', 'karasin'}

def build_places(items, PLACES):
    """Групує згадки місць з усіх джерел: id мапи 1929, інакше польська назва (pl) + гміна. Повертає функцію згадка → ключ.
    Так «Małe Siedliszcze» з українським «Мале Селище [?]» і «Мале Седлище [?]» стає одним місцем."""
    occ = []
    for it in items:
        for p in it.get('places') or []:
            uk = clean_uk(p.get('uk')) or p.get('pl') or ''
            if not uk: continue
            go = gm_uk(p.get('gmina_pl'))
            occ.append((p, uk, pl_norm(p.get('pl')) or pl_norm(slug(uk)), go))
    MAPPL = {}                                   # польська назва → id мапи (якщо хтось із агентів його вказав)
    for p, uk, pn, go in occ:
        if p.get('map'): MAPPL.setdefault(pn, p['map'])
    gm_of = {}                                   # польська назва → {гміна: скільки згадок}
    for p, uk, pn, go in occ:
        if go: gm_of.setdefault(pn, {}); gm_of[pn][go] = gm_of[pn].get(go, 0) + 1
    def gkey(p, pn, go):
        if p.get('map'): return 'm:' + p['map']
        if pn in MAPPL: return 'm:' + MAPPL[pn]
        if pn in SAME_PL: return 'p:' + pn + '|*'
        if not go and gm_of.get(pn): go = max(gm_of[pn], key=gm_of[pn].get)   # без гміни — до найчастішої
        return 'p:' + pn + '|' + go
    groups = {}
    for p, uk, pn, go in occ:
        g = groups.setdefault(gkey(p, pn, go), {'uk': {}, 'pl': [], 'go': '', 'gc': {}, 'k': {}, 'm': '', 'q': {}})
        if go: g['gc'][go] = g['gc'].get(go, 0) + 1
        g['uk'][uk] = g['uk'].get(uk, 0) + 1
        g['q'][uk] = g['q'].get(uk, 0) or (1 if '[?]' in str(p.get('uk')) else 0)
        if p.get('pl') and p['pl'] not in g['pl']: g['pl'].append(p['pl'])
        if p.get('kind'): g['k'][p['kind']] = g['k'].get(p['kind'], 0) + 1
        if p.get('map'): g['m'] = p['map']
        elif gkey(p, pn, go).startswith('m:'): g['m'] = gkey(p, pn, go)[2:]
    G2K = {}
    for gk in sorted(groups, key=lambda k: (not k.startswith('m:'), -sum(groups[k]['uk'].values()))):
        g = groups[gk]
        uk = sorted(g['uk'], key=lambda u: (-g['uk'][u], g['q'][u], u))[0]
        go = max(g['gc'], key=g['gc'].get) if g['gc'] else ''; gg = go if go in COUNTY else ''
        key = g['m'] or slug(uk) or 'misce'
        if key in PLACES: key = key + '-' + (slug(gg or go) or 'x')
        n = 2
        while key in PLACES: key = key.rsplit('~', 1)[0] + '~' + str(n); n += 1
        P = PLACES[key] = {'uk': uk, 'pl': g['pl'], 'g': gg, 'k': max(g['k'], key=g['k'].get) if g['k'] else '', 'm': g['m'], 'n': 0, 'q': g['q'][uk]}
        if go and go != gg: P['go'] = go
        G2K[gk] = key
    def place_key(p):
        uk = clean_uk(p.get('uk')) or p.get('pl') or ''
        if not uk: return None
        go = gm_uk(p.get('gmina_pl'))
        return G2K.get(gkey(p, pl_norm(p.get('pl')) or pl_norm(slug(uk)), go))
    return place_key

def load():
    items, docs = [], {}
    for f in sorted(glob.glob(os.path.join(DATA, '*.jsonl'))):
        for ln, line in enumerate(open(f, encoding='utf-8'), 1):
            line = line.strip()
            if not line: continue
            try: items.append(json.loads(line))
            except Exception as e: print('!! JSON error', os.path.basename(f), ln, e, file=sys.stderr)
    for f in sorted(glob.glob(os.path.join(DATA, '*-docs.json'))):
        src = os.path.basename(f)[:-len('-docs.json')]
        try: arr = json.load(open(f, encoding='utf-8'))
        except Exception as e: print('!! docs JSON error', f, e, file=sys.stderr); continue
        for d in arr:
            d.setdefault('src', src)
            docs[(d['src'], str(d.get('no') or ''), d.get('date') or '')] = d
    return items, docs

def main():
    items, docsmap = load()
    # ── документи: з <src>-docs.json, а якщо їх немає — з полів doc у пунктах ──
    DOCS, DIDX = [], {}
    def doc_key(src, d): return (src, str(d.get('no') or ''), d.get('date') or '')
    def add_doc(src, d, from_docs):
        k = doc_key(src, d)
        if k in DIDX: return DIDX[k]
        e = {'s': src, 'no': str(d.get('no') or ''), 'd': d.get('date') or '', 'f': d.get('from') or '', 't': d.get('to') or '',
             'ty': d.get('type') or '', 'sc': d.get('scans') or [], 'h': d.get('header_uk') or '', 'hp': d.get('header_pl') or '',
             'sg': d.get('signed') or d.get('author') or '', 'ds': d.get('dist') or [], 'n': d.get('notes') or '', 'x': 1 if from_docs else 0}
        if d.get('copies'): e['cp'] = d['copies']
        if d.get('folios'): e['fo'] = d['folios']
        if d.get('neg'): e['ng'] = [x if isinstance(x, list) else [x] for x in d['neg']]
        DIDX[k] = len(DOCS); DOCS.append(e); return DIDX[k]
    DOCID = {}
    for k, d in docsmap.items():
        i = add_doc(d['src'], d, True)
        if d.get('id'): DOCID[d['id']] = i
    PLACES, PL_TEXT, OUT = {}, {}, []
    place_key = build_places(items, PLACES)
    seen = set()
    for it in items:
        src = it.get('src') or it['id'].rsplit('-', 2)[0]
        if it['id'] in seen: print('!! duplicate id', it['id'], file=sys.stderr); continue
        seen.add(it['id'])
        redact(it)
        d = it.get('doc') or {}
        k = doc_key(src, d)
        if k in DIDX: di = DIDX[k]
        else:   # документ без точного збігу: за id документа (id пункту без номера), за датою, за номером
            did = it['id'].rsplit('-', 1)[0]
            cand = [DOCID[did]] if did in DOCID else []
            if not cand and d.get('date'): cand = [i for (s, no, dt), i in DIDX.items() if s == src and dt == d.get('date') and DOCS[i]['ty'] != 'inne']
            if not cand and d.get('no'): cand = [i for (s, no, dt), i in DIDX.items() if s == src and no == str(d.get('no'))]
            di = cand[0] if len(cand) == 1 else add_doc(src, d, False)
        doc = DOCS[di]
        for sc in it.get('scan') or []:
            if sc not in doc['sc'] and not doc['x']: doc['sc'].append(sc)
        pk = []
        for p in it.get('places') or []:
            k = place_key(p)
            if k and k not in pk: pk.append(k)
        pp = [[x.get('uk') or '', x.get('pl') or '', x.get('role') or ''] for x in it.get('people') or []]
        cs = cats_of(it.get('cat'))
        if 'inne' in cs and OGL_SEC.match(it.get('sec_pl') or ''): cs = ['ogl' if c == 'inne' else c for c in cs]
        if 'inne' in cs and ROZSH.search(str(it.get('margin') or it.get('rubr_pl') or '')): cs = ['rozsh' if c == 'inne' else c for c in cs]
        e = {'i': it['id'], 's': src, 'd': di, 'sc': it.get('scan') or doc['sc'], 'se': it.get('sec_uk') or '', 'c': cs,
             'dt': it.get('date') or '', 'p': pk, 'pp': pp, 't': it.get('title_uk') or '', 'x': it.get('text_uk') or '',
             'n': it.get('notes') or '', 'r': it.get('ref') or ''}
        mg = it.get('margin') or it.get('rubr_pl')
        if mg: e['rb'] = re.sub(r'[\s.\-–]+$', '', str(mg)).strip()
        if it.get('margin_uk') or it.get('rubr_uk'): e['rbu'] = it.get('margin_uk') or it.get('rubr_uk')
        if it.get('copy_scan'): e['cs'] = it['copy_scan']
        if it.get('sensitive'): e['sv'] = 1
        PL_TEXT[it['id']] = it.get('text_pl') or ''
        OUT.append(e)
    for e in OUT:
        for k in e['p']: PLACES[k]['n'] += 1
    for k in [k for k, P in PLACES.items() if not P['n']]: del PLACES[k]
    # ── однакові назви різних поселень: на сторінці показуємо з гміною ──
    byname = {}
    for key, P in PLACES.items(): byname.setdefault(P['uk'], []).append(key)
    for name, keys in byname.items():
        if len(keys) > 1:
            for key in keys:
                P = PLACES[key]
                if P['g'] and P['g'] != P['uk']: P['d'] = '%s (гміна %s)' % (P['uk'], P['g'])
    # ── дата для порядку: дата документа; для недатованих додатків (розшукова картка до рапорту № 225) — дата рапорту, до якого долучено; інакше найраніша дата події ──
    for i, dd in enumerate(DOCS):
        sd = dd['d'] or dd['f']
        if not sd:
            base = re.match(r'\d+', dd['no'] or '')
            if base: sd = next((x['d'] for x in DOCS if x['s'] == dd['s'] and x['no'] == base.group() and x['d']), '')
        if not sd:
            ds = sorted(e['dt'] for e in OUT if e['d'] == i and e['dt'])
            sd = ds[0] if ds else ''
        dd['sd'] = sd
    # ── порядок: дата документа, номер, номер пункту ──
    def nkey(s):
        m = re.match(r'\d+', s or ''); return int(m.group()) if m else 0
    def idx_key(e):
        dd = DOCS[e['d']]
        m = re.search(r'-(\d+)$', e['i'])
        return (dd['sd'] or '9999', SRC_ORDER.get(e['s'], 99), nkey(dd['no']), dd['no'], int(m.group(1)) if m else 0)
    OUT.sort(key=idx_key)
    # ── гміни ──
    GMS = {}
    for key, P in PLACES.items():
        g = P['g'] or 'інші місця'
        GMS.setdefault(g, {'uk': g, 'pl': [], 'n': 0, 'k': slug(g) or 'inshi'})
    for e in OUT:
        gs = {PLACES[k]['g'] or 'інші місця' for k in e['p']}
        for g in gs: GMS[g]['n'] += 1
    srcs = []
    for s in SRCS:
        n = sum(1 for e in OUT if e['s'] == s['id'])
        nd = sum(1 for d in DOCS if d['s'] == s['id'])
        d = dict(s); d['n'] = n; d['nd'] = nd
        d['scans'] = sorted({sc for doc in DOCS if doc['s'] == s['id'] for sc in doc['sc'] + doc.get('cp', [])} | {sc for e in OUT if e['s'] == s['id'] for sc in e['sc'] + e.get('cs', [])})
        srcs.append(d)
    data = {'srcs': srcs, 'cats': CATS, 'roles': ROLES, 'docs': DOCS, 'items': OUT, 'places': PLACES, 'gminas': list(GMS.values())}
    js = '/* Ситуаційні рапорти Сарненського повіту, 1930 і 1935. Згенеровано tools/raporty/build.py з tools/raporty/data/*.jsonl — не редагувати вручну */\nwindow.RAPORTY = ' + \
         json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    open(os.path.join(ROOT, 'raporty-data.js'), 'w', encoding='utf-8').write(js)
    json.dump(PL_TEXT, open(os.path.join(ROOT, 'raporty-pl.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # числа на сторінці й у каталозі (без JavaScript видно ті самі, що й після завантаження)
    nums = {'docs': sum(1 for d in DOCS if d['ty'] != 'inne'), 'items': len(OUT), 'places': len(PLACES), 'people': sum(len(e['pp']) for e in OUT)}
    fmt = lambda n: format(n, ',').replace(',', '\u00a0')
    for fn, attr in (('raporty.html', 'data-n'), ('metrychni-knyhy.html', 'data-rp')):
        p = os.path.join(ROOT, fn)
        if not os.path.exists(p): continue
        h = open(p, encoding='utf-8').read(); h0 = h
        for k, v in nums.items():
            h = re.sub(r'(<dd %s="%s">)[^<]*(</dd>)' % (attr, k), lambda m: m.group(1) + fmt(v) + m.group(2), h)
        if h != h0: open(p, 'w', encoding='utf-8').write(h)
    by = {}
    for e in OUT: by[e['s']] = by.get(e['s'], 0) + 1
    print('raporty: %d items, %d docs, %d places, %d gminas | %s | %d KB js' % (len(OUT), len(DOCS), len(PLACES), len(GMS),
          ', '.join('%s=%d' % kv for kv in sorted(by.items())), os.path.getsize(os.path.join(ROOT, 'raporty-data.js')) // 1024))

if __name__ == '__main__':
    main()
