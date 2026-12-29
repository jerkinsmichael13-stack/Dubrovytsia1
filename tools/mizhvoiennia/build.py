# -*- coding: utf-8 -*-
"""Шари для мапи «Міжвоєнний період» (mapa-1929.html).

Читає джерела з цієї теки і з кореня сайту, пише ../../mapa-1929-layers.js.
Запуск: python3 tools/mizhvoiennia/build.py (з кореня сайту або звідки завгодно).
"""
import csv, json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
def rp(*a): return os.path.join(ROOT, *a)
def hp(*a): return os.path.join(HERE, *a)

data_js = open(rp('mapa-1929-data.js'), encoding='utf-8').read()
D = json.loads(data_js[data_js.index('{'):data_js.rstrip().rstrip(';').rindex('}') + 1])
PL = {p['id']: p for p in D['places']}

def polona(o, page): return 'https://polona.pl/item-view/%s?page=%d' % (o, page)
# інші цифрові бібліотеки (пошук 16.12.2026, див. dzherela.md); p — номер сторінки скану, з 1
def wbc(ed, p=None): return 'https://www.wbc.poznan.pl/dlibra/publication/edition/%s/content' % ed + ('?p=%d' % p if p else '')
def kpbc(pub, ed): return 'https://kpbc.umk.pl/dlibra/publication/%s/edition/%s/content' % (pub, ed)
def jbc(pub, ed, p=None): return 'https://jbc.bj.uj.edu.pl/dlibra/publication/%s/edition/%s/content' % (pub, ed) + ('?p=%d' % p if p else '')
def crispa(o, p): return 'https://crispa.uw.edu.pl/object/files/%s/display/PDF?pageNumber=%d' % (o, p)
def sbc(pub, ed): return 'https://sbc.org.pl/dlibra/publication/%s/edition/%s/content' % (pub, ed)
def umcs(pub, ed): return 'https://bc.umcs.pl/dlibra/publication/%s/edition/%s/content' % (pub, ed)
# diasporiana.org.ua (прохід diaspora, 17.12.2026): PDF числа; p — сторінка PDF, з 1
def dsp(book, p=None): return 'https://files.diasporiana.org.ua/books/%s/file.pdf' % book + ('#page=%d' % p if p else '')
def mbc(pub, ed): return 'https://mbc.cyfrowemazowsze.pl/dlibra/publication/%s/edition/%s/content' % (pub, ed)
def rcin(pub, ed): return 'https://rcin.org.pl/dlibra/publication/%s/edition/%s/content' % (pub, ed)

# ─── Перепис 1921 ────────────────────────────────────────────────
CENSUS_OBJ = '33bc9d9c-79f4-43db-b37d-de0392b76861'
# (сторінка, назва, тип) → id місця на мапі; None — не наше або нема на мапі
CENSUS_MAP = {
    ('Bereźnica', 'm-ko'): 'berezhnytsia', ('Dąbrowica', 'm-ko'): 'dubrovytsia', ('Wysock', 'm-ko'): 'vysotsk',
    ('Bereźnica Nowa', 'kol.'): 'berezhnytsia',
    ('Hranie', 'folw.'): 'hrani', ('Hranie', 'wieś'): 'hrani',
    ('Osowa', 'wieś'): 'osova', ('Remczyce', 'wieś'): 'remchytsi',
    ('Rudnia', 'wieś', 'Bereźnica'): 'rudnia-berezhnytsia', ('Rudnia', 'wieś', 'Wysock'): 'rudnia',
    ('Tryputnia', 'kol.'): 'tryputnia', ('Tryputnia', 'wieś'): 'tryputnia',
    ('Bereście', 'wieś'): 'berestia', ('Dąbrowica', 'wieś'): 'dubrovytsia-selo', ('Hrycki', 'wieś'): 'hrytsky',
    ('Jasieniec', 'wieś'): 'yasynets', ('Krupowie', 'wieś'): 'krupove',
    ('Krzywica', 'ceg.'): 'kryvytsia', ('Krzywica', 'wieś'): 'kryvytsia', ('Krzywica', 'os.'): 'kryvytsia',
    ('Litwisk', 'wieś'): 'litvytsia',
    ('Moczuliszcze', 'folw.'): 'mochulyshche', ('Moczuliszcze', 'wieś'): 'mochulyshche',
    ('Niweck', 'folw.'): 'nyvetsk', ('Niweck', 'wieś'): 'nyvetsk',
    ('Orwianica', 'wieś'): 'orvianytsia', ('Ostrowce', 'wieś'): 'ostrivtsi', ('Pracuki', 'wieś'): 'pratsiuky',
    ('Sielec', 'wieś'): 'selets', ('Sochy', 'wieś'): 'sokhy', ('Worobin', 'folw.'): 'vorobyn',
    ('Zaleszany', 'wieś'): 'zalishany',
    ('Adolfów', 'folw.'): 'adolfiv', ('Bereżki', 'wieś'): 'berezhky',
    ('Kołki', 'folw.'): 'kolky', ('Kołki', 'wieś'): 'kolky', ('Kurasz', 'wieś'): 'kurash',
    ('Sołomijówka', 'wieś'): 'solomiivka', ('Załuże', 'wieś'): 'zaluzhzhia',
    ('Biała', 'st.kol.'): 'bile', ('Biała', 'wieś'): 'bile', ('Chocin', 'wieś'): 'khochyn',
    ('Jeziory', 'wieś'): 'velyki-ozera', ('Jeziersk', 'wieś'): 'ozersk', ('Ludynie', 'wieś'): 'liudyn',
    ('Lutyńsk', 'wieś'): 'liutynsk', ('Milacze', 'wieś'): 'myliach', ('Póznia', 'wieś'): 'puznia',
    ('Rzeczyca', 'wieś', 'Wysock'): 'richytsia', ('Szachy', 'wieś'): 'shakhy',
    ('Udryck', 'wieś'): 'udrytsk', ('Udryck', 'st.kol.'): 'udrytsk', ('Wieluń', 'wieś'): 'veliun',
    ('Zamorocze', 'folw.'): 'zamorochennia', ('Zamorocze', 'wieś'): 'zamorochennia',
    ('Złote', 'folw.'): 'zolote', ('Złote', 'wieś'): 'zolote', ('Żadeń', 'wieś'): 'zhaden',
    ('Budymle', 'wieś'): 'budymlia', ('Horodyszcze', 'wieś'): 'horodyshche', ('Przebrody', 'wieś'): 'perebrody',
    ('Tumeń', 'wieś'): 'tumen', ('Swarycewicze', 'folw.'): 'svarytsevychi', ('Swarycewicze', 'wieś'): 'svarytsevychi',
}
TYPE_UK = {'m-ko': 'містечко', 'wieś': 'село', 'folw.': 'фільварок', 'fol': 'фільварок', 'kol.': 'колонія',
           'st.kol.': 'залізнична станція', 'ceg.': 'цегельня', 'os.': 'осада'}
# окремі підписи для рядків, які показуємо в картці іншого місця
ROW_LABEL = {('berezhnytsia', 'kol.'): 'Колонія Нова Бережниця'}

def ints(s, n):
    out = []
    for x in (s.split(',') + [''] * n)[:n]:
        x = x.strip()
        out.append(int(x) if x.isdigit() else 0)
    return out

GM_UK = {'Dąbrowica': 'Дубровиця', 'Dąbrowicą': 'Дубровиця', 'Bereźnica': 'Бережниця', 'Lubikowicze': 'Любиковичі', 'Wysock': 'Висоцьк',
         'Terebieżów': 'Теребежів', 'Wiczówka': 'Вичівка'}
census = collections.OrderedDict()
gm_prev = ''
for line in open(hp('census1921.tsv'), encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if len(f) < 9: continue
    page, gm, name, typ, T, m, k, rel, nat = f[:9]
    gm = gm or gm_prev; gm_prev = gm
    name = re.sub(r'^[\d ]+\.\s*', '', name).replace('*)', '').strip()
    typ = 'фільварок' if typ == 'fol' else typ
    typ = {'фільварок': 'folw.'}.get(typ, typ)
    key3 = (name, typ, gm)
    pid = CENSUS_MAP.get(key3) or CENSUS_MAP.get((name, typ))
    if (name, typ) in (('Rudnia', 'wieś'), ('Rzeczyca', 'wieś')) and key3 not in CENSUS_MAP: pid = None
    if not pid or not T.strip(): continue
    T, m, k = int(T), int(m), int(k)
    R, N = ints(rel, 7), ints(nat, 8)
    ok_rel = sum(R) == T
    ok_nat = sum(N) == T
    assert m + k == T, (name, T, m, k)
    row = {'n': name, 't': TYPE_UK.get(typ, typ), 'T': T, 'm': m, 'k': k, 'rel': R if ok_rel else None,
           'nat': N if ok_nat else None, 'pg': int(page), 'gm': GM_UK.get(gm)}
    lab = ROW_LABEL.get((pid, typ))
    if lab: row['lab'] = lab
    census.setdefault(pid, []).append(row)

CENSUS = {}
for pid, rows in census.items():
    rows.sort(key=lambda r: (-r['T']))
    if pid == 'dubrovytsia':
        rows.sort(key=lambda r: r['t'] != 'містечко')
    tot = sum(r['T'] for r in rows)
    CENSUS[pid] = {'rows': rows, 'T': tot, 'gm': next((r['gm'] for r in rows if r['gm']), None)}

# ─── Школи 1925/26 ───────────────────────────────────────────────
SCHOOL_OBJ = '57566861-a888-42e8-a21e-d64af1b670f9'
SCHOOLS = {}
for line in open(hp('schools1925.tsv'), encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    pid, pl, gm, enr, tch, cap, pg = (line.rstrip('\n').split('\t') + [''] * 7)[:7]
    addr = ''
    m = re.search(r'\((ul\.[^)]*)\)', pl)
    if m: addr = 'вул. Емілії Плятер, 1'
    SCHOOLS[pid] = {'pupils': int(enr), 'teachers': int(tch) if tch.strip() else None, 'seats': int(cap) if cap.strip() else None,
                    'addr': addr, 'u': polona(SCHOOL_OBJ, int(pg))}
# плани й описи шкільних будинків 1925–1926 (ДАВО, ф. 46, оп. 6) — сторінка kreslennia.html
for pid, t, u in [('berestia', 'План шкільного будинку, 1926', 'kreslennia.html#berestia-1926'),
                  ('berezhky', 'Опис шкільного будинку 1925 року й план', 'kreslennia.html#berezhky-1925'),
                  ('orvianytsia', 'Описи шкільних будинків 1925 року й план 1926 року', 'kreslennia.html#orvianytsia-1925')]:
    SCHOOLS[pid]['plan'] = {'t': t, 'u': u}

# ─── Виборчі обводи 1928 (Сарненський повіт) ────────────────────
POLL_URL = polona('e0347f9d-351b-40e6-b40e-417431e23213', 0)
POLL_URL2 = polona('e0347f9d-351b-40e6-b40e-417431e23213', 2)
POLLS = [
    {'no': 29, 'seat': 'berezhnytsia', 'at': 'управа гміни в Бережниці', 'v': ['berezhnytsia'], 'x': 'Нова Бережниця, Зарічиця', 'u': POLL_URL},
    {'no': 31, 'seat': 'rudnia-berezhnytsia', 'at': 'школа в Рудні', 'v': ['rudnia-berezhnytsia', 'osova'], 'x': 'Павлівка та кілька менших поселень', 'u': POLL_URL},
    {'no': 32, 'seat': 'hrani', 'at': 'будинок Брунса на фільварку Грані', 'v': ['hrani', 'tryputnia'], 'x': 'Мости, колонії Карчемка й Острів', 'u': POLL_URL},
    {'no': 34, 'seat': 'remchytsi', 'at': 'школа в Ремчицях', 'v': ['remchytsi'], 'x': 'Трискині', 'u': POLL_URL},
    {'no': 36, 'seat': 'adolfiv', 'at': 'будинок Вацлава Карватовича в осаді Адольфів', 'v': ['adolfiv', 'kurash', 'solomiivka'], 'x': '', 'u': POLL_URL},
    {'no': 37, 'seat': 'dubrovytsia', 'at': 'магістрат містечка Дубровиця', 'v': ['dubrovytsia'], 'x': '', 'u': POLL_URL},
    {'no': 38, 'seat': 'dubrovytsia', 'at': 'школа в Дубровиці', 'v': ['dubrovytsia-selo', 'zarichchia'], 'vx': ['dubrovytsia-selo', 'zarichchia'], 'x': 'село Дубровиця без вулиць Шпитальної, Гмінної, Емілії Плятер і Костельної; осада Заріччя, залізнична станція', 'u': POLL_URL},
    {'no': 39, 'seat': 'dubrovytsia', 'at': 'управа гміни в Дубровиці', 'vx': ['dubrovytsia-selo'], 'v': ['dubrovytsia-selo', 'vorobyn', 'mochulyshche', 'ostrivtsi'], 'x': 'вулиці Шпитальна, Гмінна, Міцкевича, Емілії Плятер і Костельна, ґаївки Дукарівка й Каравиця, лісничівки', 'u': POLL_URL,
     'n': 'Крупове в оголошенні записано й тут, і в окремому обводі № 43 у самому Крупові.'},
    {'no': 40, 'seat': 'selets', 'at': 'школа в Сельці', 'v': ['selets', 'yasynets'], 'x': 'ґаївка Ровчаки, лісничівка Судова', 'u': POLL_URL2},
    {'no': 41, 'seat': 'kryvytsia', 'at': 'школа в Кривиці', 'v': ['kryvytsia', 'zalishany', 'litvytsia'], 'x': 'Яцулі, цегельня, тартак «Гать», смолярня Вонячівка', 'u': POLL_URL2},
    {'no': 42, 'seat': 'nyvetsk', 'at': 'школа в Нивецьку', 'v': ['nyvetsk', 'pratsiuky', 'hrytsky'], 'x': 'хутір Єзерських, смолярня, ґаївки', 'u': POLL_URL2},
    {'no': 43, 'seat': 'krupove', 'at': 'школа в Крупові', 'v': ['krupove', 'berestia'], 'x': '', 'u': POLL_URL2,
     'n': 'Крупове в оголошенні записано також в обводі № 39 з дільницею в управі гміни в Дубровиці.'},
    {'no': 44, 'seat': 'sokhy', 'at': 'школа в Сохах', 'v': ['sokhy', 'orvianytsia'], 'x': 'осада Антонін', 'u': POLL_URL2},
    {'no': 46, 'seat': 'kolky', 'at': 'школа в Колках', 'v': ['kolky'], 'x': 'фільварок Колки, хутори', 'u': POLL_URL2},
    {'no': 47, 'seat': 'berezhky', 'at': 'школа в Бережках', 'v': ['berezhky', 'zaluzhzhia'], 'x': 'фільварки Бережки й Залужжя, хутори', 'u': POLL_URL2},
]
for d in POLLS:
    for v in d['v'] + [d['seat']]: assert v in PL, v

# ─── Торговельний реєстр 1926–1939 ───────────────────────────────
FIRMS = collections.defaultdict(list)
for r in csv.DictReader(open(hp('firms1926-1939.csv'), encoding='utf-8-sig')):
    pid = r['place_id']
    if pid not in PL: continue
    y = int(r['pub_date'][:4])
    since = r['since'].strip()
    FIRMS[pid].append({
        'y': y, 'd': r['pub_date'], 'k': 'x' if r['kind'] == 'викреслення' else 'r',
        's': since, 'w': r['business_uk'].strip(), 'f': r['firm_pl'].strip(),
        'o': r['owner_uk'].strip(), 'op': r['owner_pl'].strip(), 'a': r['address'].strip(),
        'n': r['note'].strip(), 'st': r['source_title'].strip(), 'u': r['source_url'].strip()})
for pid in FIRMS:
    FIRMS[pid].sort(key=lambda f: (f['d'], f['o']))

# ─── Виборці 1938 ────────────────────────────────────────────────
NORM = json.loads(re.search(r'var NORM_MAP = (\{.*?\});', open(rp('vyborchi-1938.html'), encoding='utf-8').read()).group(1))
V = json.load(open(rp('voters.json'), encoding='utf-8'))['voters']
VMAP = {'Дубровиця': 'dubrovytsia', 'Заріччя (ст. Дубровиця)': 'zarichchia', 'Бережниця': 'berezhnytsia',
        'Селець': 'selets', 'Берестя': 'berestia', "Орв'яниця": 'orvianytsia', 'Соломіївка': 'solomiivka',
        'Крупове': 'krupove', 'Мочулище': 'mochulyshche', 'Фільварк Мочулище': 'mochulyshche', 'Сохи': 'sokhy',
        'Ясинець': 'yasynets', 'Острівці': 'ostrivtsi', 'Осада Адольфув': 'adolfiv', 'Працуки': 'pratsiuky',
        'Воробин': 'vorobyn', 'Ремчиці': 'remchytsi', 'Осова': 'osova', 'Рудня': 'rudnia-berezhnytsia', 'Кураш': 'kurash'}
VLABEL = {'Заріччя (ст. Дубровиця)': 'Заріччя біля станції', 'Фільварк Мочулище': 'фільварок Мочулище'}
vby = collections.defaultdict(list)
for r in V:
    pid = VMAP.get(r['village'])
    if pid: vby[pid].append(r)
VOTERS = {}
for pid, rs in vby.items():
    sub = collections.Counter(r['village'] for r in rs)
    surn = collections.Counter(r['surname'].strip() for r in rs if r['surname'].strip())
    arr = collections.Counter()
    native = 0
    for r in rs:
        s = r['since'].strip()
        if s.startswith('від народж'): native += 1; continue
        m = re.match(r'^(18|19)\d\d$', s)
        if m: arr[int(s)] += 1
    prof = collections.Counter()
    for r in rs:
        p = NORM.get(r['prof'].strip(), r['prof'].strip())
        if p and p not in ('—', '-', 'без професії'): prof[p] += 1
    born = collections.Counter()
    for r in rs:
        m = re.search(r'(18\d\d|19[0-2]\d)', r['born'])
        if m: born[int(m.group(1)) // 10 * 10] += 1
    vname = [k for k, v in VMAP.items() if v == pid]
    VOTERS[pid] = {
        'n': len(rs), 'native': native,
        'sub': [[VLABEL.get(k, k), c] for k, c in sub.most_common() if len(sub) > 1],
        'top': surn.most_common(10), 'nsur': len(surn),
        'arr': sorted([[y, c] for y, c in arr.items() if y >= 1900]),
        'arr0': sum(c for y, c in arr.items() if y < 1900),
        'prof': prof.most_common(6),
        'q': sorted(set(r['village'] for r in rs), key=lambda v: -sub[v])[0],
    }

# покажчик прізвищ зі списків виборців: прізвище → [[місце, скільки]]
SUR = collections.defaultdict(collections.Counter)
for pid, rs in vby.items():
    for r in rs:
        sn = r['surname'].strip()
        if sn: SUR[sn][pid] += 1
SURNAMES = {k: [[p, n] for p, n in v.most_common()] for k, v in sorted(SUR.items())}

# ─── Преса 1921–1939 ─────────────────────────────────────────────
PRESS_ALL = json.load(open(rp('press-data.json'), encoding='utf-8'))
PLACE_KW = [('ст. Дубровиця', 'zarichchia'), ('станція Дубровиця', 'zarichchia'), ('станції Дубровиця', 'zarichchia'), ('Заріччя', 'zarichchia'), ('Закордот', 'vysotsk'), ('вбивстві Плятерів', 'vorobyn'), ('Сохів', 'sokhy'), ('Сохи', 'sokhy'), ('Лютинськ', 'liutynsk'), ('Селець', 'selets'), ('Сельцях', 'selets'), ('Сельці', 'selets'),
            ('Воробин', 'vorobyn'), ('Висоцьк', 'vysotsk'), ('Колки', 'kolky'), ('Бережниц', 'berezhnytsia'),
            ('Миляч', 'myliach'), ('Жадень', 'zhaden'), ('Біле', 'bile'), ('Білому', 'bile')]
# публікації 1921–1939 років про події 1918–1920 років не показуємо на мапі міжвоєння
SKIP_TOPIC = {'1918', '1919', '1920'}
# радянська газета про колишніх повстанців в СРСР — не про Дубровицю під Польщею
SKIP_ID = {'1931-10-02-krasnaia-zvezda-tank-povstantsiv'}
PRESS = collections.defaultdict(list)
for a in PRESS_ALL:
    y = a.get('year')
    if not y or not (1921 <= y <= 1939) or a['id'] in SKIP_ID: continue
    tags = set(a.get('tags') or [])
    if tags & SKIP_TOPIC and not re.match(r'^\d{4}-\d\d', str(a.get('date', ''))): continue
    if tags & {'1918', 'Домбровицьке повстання', 'повстання 1918'} and not ({'суд / право', 'арешт', 'вирок', 'процес', 'ветерани', 'КПЗБ'} & tags): continue
    txt = a['headline'] + ' ' + ' '.join(tags)
    pids = []
    for kw, pid in PLACE_KW:
        if kw in txt and pid not in pids: pids.append(pid)
    if not pids or 'Дубровиця' in tags:
        if 'dubrovytsia' not in pids: pids.insert(0, 'dubrovytsia')
    for pid in pids:
        PRESS[pid].append({'id': a['id'], 'd': a['date'], 'y': y, 'h': a['headline']})
for pid in PRESS: PRESS[pid].sort(key=lambda x: x['d'])

# ─── Фото 1921–1939 ──────────────────────────────────────────────
PHOTOS_ALL = json.load(open(rp('photos.json'), encoding='utf-8'))
def photo_id(u):
    m = re.search(r'imgur\.com/([A-Za-z0-9]+)\.', u or '')
    if m: return m.group(1)
    h = 0
    for ch in u: h = (h * 31 + ord(ch)) & 0xffffffff
    if h >= 2 ** 31: h -= 2 ** 32
    n = h & 0xffffffff
    s = ''
    digits = '0123456789abcdefghijklmnopqrstuvwxyz'
    while True:
        s = digits[n % 36] + s; n //= 36
        if not n: break
    return 'p' + s
def thumb(u):
    return re.sub(r'\.(jpe?g|png|gif|webp)$', r'm.\1', u, flags=re.I) if 'i.imgur.com/' in u else u
PHOTO_PLACE = {'Колки': 'kolky', 'Висоцьк': 'vysotsk', 'Берестя': 'berestia', 'Жадень': 'zhaden', 'Кураш': 'kurash'}
PHOTOS = collections.defaultdict(list)
seen = set()
for p in PHOTOS_ALL:
    u = p.get('imageUrl')
    if not u or u in seen: continue
    seen.add(u)
    d = str(p.get('date') or '').strip()
    if not d or d == '2026' or 'невідом' in d: continue
    m = re.search(r'(1[89]\d\d)', d)
    if not m: continue
    y = int(m.group(1))
    m2 = re.search(r'(1[89]\d\d)\D+(1[89]\d\d)', d)
    if m2 and int(m2.group(1)) < 1921 and int(m2.group(2)) < 1921: continue
    if not (1921 <= y <= 1939) and not (m2 and int(m2.group(2)) >= 1921 and y >= 1919): continue
    if p.get('category') == 'aerial': continue
    place = p.get('place') or ''
    pid = PHOTO_PLACE.get(place) if place else 'dubrovytsia'
    if not pid: continue
    PHOTOS[pid].append({'i': photo_id(u), 'u': thumb(u), 't': p['title'], 'y': d.replace('-', '–'), 'yy': y})
for pid in PHOTOS: PHOTOS[pid].sort(key=lambda x: x['yy'])

# ─── Події ───────────────────────────────────────────────────────
EVENTS = [
    {'d': '1921-09-30', 'p': [], 'L': 'census', 't': 'Перепис населення',
     'x': 'Перший загальний перепис у Польщі. Для кожного села записано кількість мешканців, віру й національність.',
     's': 'Skorowidz miejscowości RP, т. 8 (1924)', 'u': polona(CENSUS_OBJ, 77)},
    {'d': '1923-12-04', 'p': ['dubrovytsia'], 't': 'Друга школа з навчанням на їдиші',
     'x': 'У Сеймі 4–5 грудня 1923 року обговорювали внесок посла Ноаха Прилуцького про утиски шкіл з навчанням мовою їдиш. У промові сказано, що в Дубровиці шкільний інспектор відмовив у дозволі на другу таку школу й пояснив це тим, що вже готуються відкрити іншу єврейську школу. Брошура «Nowa szkoła żydowska i jej położenie w państwie polskiem» (Варшава, 1923) наводить мотив відмови Поліської шкільної кураторії: у Дубровиці «буде відкрито єврейську школу товариства „Тарбут“», яка, на думку кураторії, задовольнить потреби тамтешнього єврейського населення.',
     's': 'Sprawozdanie stenograficzne z 84 posiedzenia Sejmu, 4–5.12.1923', 'u': polona('97004d4a-43b9-4a4b-b5a0-b6494d0576e2', 64),
     'more': [['Nowa szkoła żydowska i jej położenie w państwie polskiem (1923), с. 13–14', rcin(21125, 9662)]]},
    {'d': '1924-10-14', 'p': ['dubrovytsia'], 't': 'Споживчий кооператив «Горинь»',
     'x': 'Кооператив вписано до реєстру окружного суду в Луцьку. 1926 року він відкрив відділ у Білому, але 1 грудня того ж року відділ закрили; з реєстру Пінського окружного суду його викреслили 1932 року. 1932 року кооперативом керував Віктор Кассель. 8 травня 1932 року Кассель (газета пише «Kossel») головував на окружній конференції споживчих кооперативів у Барановичах; у звітах там сказано, що дубровицький кооператив втратив 6 464 злотих через зловживання колишніх керівників. 21 жовтня 1933 року загальні збори кооперативу ухвалили оголосити банкрутство.',
     's': 'Społem, 15.01.1925', 'u': 'https://polona.pl/item-view/7767f5b3-7192-4d7f-8e5c-e8e5cba559e1?page=24',
     'more': [['Społem, 15.07.1926', 'https://polona.pl/item-view/09bd8ebe-a67d-475d-b168-ff9ee99017a3?page=28'], ['Społem, 15.03.1932', polona('04bbfba1-31be-472e-868d-7513eaf46dfe', 38)], ['Społem, 15.12.1933', 'https://polona.pl/item-view/2f8752ac-0fbc-4f65-9ac7-37b18fa1fedf?page=1'], ['Społem, 1.07.1932', polona('68d203a1-f54e-46af-87d4-fd9bf9287620', 29)], ['Kurjer Wileński, 10.05.1932', polona('3a53bd67-72c1-4466-94a1-bf6f373a76ae', 2)]]},
    {'d': '1925-12-01', 'p': [], 'L': 'schools', 't': 'Перелік шкіл',
     'x': 'Головний статистичний уряд Польщі описав усі загальні школи країни станом на 1 грудня 1925 року.',
     's': 'Szkoły powszechne w roku szkolnym 1925/26 (1927)', 'u': polona(SCHOOL_OBJ, 507)},
    {'d': '1926-05-25', 'p': ['dubrovytsia', 'zarichchia'], 't': 'Шкіряна фабрика «Garbopol»',
     'x': 'Товариство вписано до торговельного реєстру: вичинка шкір і торгівля шкірами. Адреса — Заріччя, 10.',
     's': 'Obwieszczenia Publiczne, 15.09.1926', 'u': 'https://polona.pl/item-view/4f82249b-142f-4713-9cd6-7765d7c36ea5?page=16'},
    {'d': '1927-01', 'p': ['dubrovytsia', 'vorobyn'], 't': 'Земельна реформа',
     'x': 'Уряд оголосив список маєтків, з яких того року примусово викуповували землю для парцеляції. У Сарненському й Столінському повітах — 500 га з маєтку Дубровиця Вітольда Броель-Плятера.',
     's': 'Kurjer Warszawski, 9.01.1927', 'u': polona('35ddb697-714f-44ee-a353-81164d7c3494', 18)},
    {'d': '1927-06-23', 'p': ['dubrovytsia', 'mochulyshche'], 't': 'Ліс Плятерів і тартаки',
     'x': 'До реєстру вписано спілку Горація Геллера й Соломона Шерешевського з Варшави: рубка лісу в Дубровицьких добрах, тартак «Гать» у лісах маєтку й тартак біля станції. Горацій Геллер помер наприкінці 1929 року: 13 грудня варшавська газета «Nasz Przegląd» надрукувала співчуття його родині, серед них — від «персоналу з Дубровиці». 1930 року спадкоємці призначили своїм представником у спілці його сина Самуеля Геллера. У листопаді 1927 року «Gazeta Kaszubska» повідомила, що в Сарнах заарештували начальника податкового уряду: через нього фірма «Bracia Heller i Szereszewski» нібито хотіла передати контролерові Скарбової палати в Бресті хабар 2 тисячі доларів; заарештували й двох представників фірми.',
     's': 'Obwieszczenia Publiczne, 31.08.1927', 'u': 'https://polona.pl/item-view/c3c8e371-23eb-4059-b1b7-2e695a5dfb9d?page=39',
     'more': [['Nasz Przegląd, 13.12.1929', polona('fcb2e000-eab3-4d6f-9361-2078d1e6aff2', 7)], ['Przegląd Wołyński, 31.12.1930', polona('b4394b60-50f9-44e6-b74d-97766a419138', 6)], ['Gazeta Kaszubska, 3.11.1927', polona('a1594649-8994-4de8-ace7-ffbfadd904ee', 0)]]},
    {'d': '1928-03-04', 'p': [], 'L': 'polls', 't': 'Вибори до Сейму й Сенату',
     'x': 'Сарненський повіт поділили на виборчі обводи. Голосували переважно в школах.',
     's': 'Оголошення про виборчі обводи, грудень 1927', 'u': POLL_URL},
    {'d': '1927-01-18', 'p': ['dubrovytsia'], 't': 'Магістрат шукає, хто проведе електрику',
     'x': 'Магістрат Дубровиці надрукував у варшавській газеті оголошення: місто береться за електрифікацію і до 15 березня 1927 року приймає пропозиції від охочих отримати концесію, з участю магістрату або без неї. Передбачали близько 600 ламп по 50 свічок. Концесію на електростанцію 1931 року отримав Лейба Барман.',
     's': 'Kurjer Warszawski, 18.01.1927', 'u': polona('ab40b924-8c15-42cb-89cf-02d107038490', 14)},
    {'d': '1928-03-01', 'p': ['dubrovytsia'], 't': 'Розпуск міської ради',
     'x': 'Магістрат Дубровиці оголосив, що поліський воєвода рескриптом від 28 лютого 1928 року розпустив міську раду (Сарненський повіт тоді належав до Поліського воєводства). Вибори нової ради призначили на 15 квітня 1928 року, радних мало бути 12. Головою виборчого комітету воєвода призначив мирового суддю Томаша Перчинського: судового оборонця з Красностава призначили мировим суддею в Дубровицю з 1 серпня 1924 року. Оголошення підписав бургомістр В. Кассель. Сам Перчинський помер 11 червня 1928 року.',
     's': 'Obwieszczenie Magistratu m. Dąbrowicy, 1.03.1928', 'u': polona('00ebbae3-36e6-4ab9-93f7-841b422f0294', 0),
     'more': [['Nowa Ziemia Lubelska, 5.09.1924', polona('287a8e25-0543-4dbe-bef5-c29317e7aa4b', 3)], ['Monitor Polski, 23.02.1929', polona('737f93c0-ea1c-4aa5-91d5-0aa480bfcad3', 2)]]},
    {'d': '1928-06-30', 'p': ['dubrovytsia'], 't': 'Нотаріус у Дубровиці',
     'x': 'Міністр юстиції створив у Дубровиці посаду нотаріуса. У лютому 1929 року нотаріусом призначили Людомира Бродовського, перед тим багаторічного суддю в Бресті; у липні 1929 року він помер, і його поховали в Бресті. На початку 1930 року нотаріусом у Дубровиці призначили Ст. Вольбека, гродського суддю з Кшепиць. 14 листопада 1930 року нотаріусом у Дубровиці призначили Константія Калугу, суддю повітового суду в Острові-Мазовецькій, якого того ж дня на його прохання перевели на пенсію. 1933 року нотаріуса Людвіка Шломпку перевели з Дубровиці до Пінчова, а в січні 1934 року нотаріусом у Дубровиці призначили Ришарда Поля. Судовий календар на 1935 і 1936 роки ще називає нотаріусом Поля, а список нотаріусів станом на 1 жовтня 1938 року й календар на 1939 рік — Ґжеґожа Лабенського.',
     's': 'Monitor Polski, 13.07.1928', 'u': 'https://polona.pl/item-view/4d2aade5-6d34-4cf8-aab9-e80957c8cd4c?page=0',
     'more': [['Monitor Polski, 28.02.1929', 'https://polona.pl/item-view/6f0f3ca1-b77c-4167-ac5d-bedb45cc18c3?page=1'], ['Kurjer Warszawski, 14.07.1929', polona('c6cd02c4-2331-4f42-be8e-b758a5c4b8d5', 9)], ['Ilustrowany Kuryer Codzienny, 6.02.1930', polona('80a9af1d-9275-408a-8ca8-c6a932ab52bb', 12)], ['Monitor Polski, 7.04.1931', polona('87447014-6fa8-4c59-8dbd-1ee97c01c22e', 1)], ['Przegląd Wołyński, 20.03.1932', polona('6055a9e2-8979-4bac-a752-02c459860f8e', 4)], ['Przegląd Notarjalny, 1933, № 13', polona('d890dba3-19d8-4c96-a522-1b770128d4da', 20)], ['Kurjer Warszawski, 8.01.1934', polona('2897ab10-5b88-4005-b9e2-495e1588d46c', 10)], ['Kalendarz Sądowy na 1936 rok', sbc(226606, 214188)], ['Wykaz notariuszów RP, stan na 1.10.1938', sbc(68255, 64973)], ['Kalendarz Sądowy na 1939 rok', sbc(226467, 214055)]]},
    {'d': '1929-02', 'p': ['vorobyn'], 't': 'Цегельня й гуральня у Воробині',
     'x': 'Вітольд Броель-Плятер вписав до торговельного реєстру цегельню, гуральню й ректифікацію спирту в маєтку. В оголошенні вони значаться «від 1880 року».',
     's': 'Obwieszczenia Publiczne, 13.02.1929', 'u': 'https://polona.pl/item-view/4c37c7cd-e096-4696-a5e0-52e568b29ab8?page=23'},
    {'d': '1929', 'p': [], 'L': 'books', 't': 'Адресні книги',
     'x': 'Довідники «Księga Adresowa Polski» 1929 і 1930 років записали великих землевласників, ремісників, крамарів і млини в селах.',
     's': 'Księga Adresowa Polski 1929', 'u': ''},
    {'d': '1929-10', 'p': ['dubrovytsia', 'bile'], 't': 'Катастрофа на залізниці',
     'x': 'Газета «Robotnik» 13 жовтня 1929 року повідомила, що на перегоні Дубровиця — Біла зійшов з рейок мішаний поїзд: невідомі розкрутили рейки. Паровоз і тендер перекинулися, четверо залізничників дістали поранення, пасажири не постраждали.',
     's': 'Robotnik, 13.10.1929', 'u': polona('a3d5d5ad-ba99-41cb-9d24-8223b2260fc5', 6),
     'more': [['Włościanin Wielkopolski, 20.10.1929', wbc(444010, 3)], ['Głos Poranny, 15.10.1929', polona('2287bf96-a976-4689-93a6-31e05e1abd10', 3)], ['Polonia (Катовиці), 1929, № 1804', sbc(44860, 41617)]]},
    {'d': '1930-08', 'p': ['dubrovytsia'], 't': 'Скарга на старосту через дошки',
     'x': 'Газета ППС «Robotnik» писала, що на сарненського старосту Гродинського подали скаргу прокуророві в Рівному. Скарга закидала йому, що він як голова повітового виділу змусив гміну Дубровиця та інші гміни купити дошки, які повітовий сеймик придбав через нього з приватних лісів: три вагони, 90 кубометрів, по 115 злотих за кубометр, тоді як на ринку краща деревина коштувала 70 злотих. Газета писала, що гміна втратила близько 4 тисяч злотих: гмінна рада тричі відмовлялася брати дошки, але під тиском староства війт їх прийняв.',
     's': 'Robotnik, 12.08.1930', 'u': polona('fd9bda6f-3534-494b-b3f2-e0de340d74e5', 3)},
    {'d': '1931-10-28', 'p': ['dubrovytsia', 'dubrovytsia-selo'], 't': 'Електростанція Лейби Бармана',
     'x': 'Міністерство громадських робіт дало Лейбі Барману дозвіл на 20 років виробляти й розподіляти електроенергію в містечку й селі Дубровиця. Найвища ціна — 100 грошів за кіловат-годину для освітлення. Збірник урядових дозволів на електричні підприємства (1939) подає адресу Лейби Бармана — вулиця Нова, 77. Статистика електростанцій за 1930–1932 роки пише, що станція мала один двигун на деревному газі потужністю 28 кВт і давала трифазний струм 380/220 вольт. У серпні 1937 року «Monitor Polski» повідомив про запис у торговельному реєстрі щодо фірми «Lejb Barman w Dąbrowicy»: власник підприємства помер.',
     's': 'Monitor Polski, 9.12.1931', 'u': 'https://polona.pl/item-view/0a623b21-3422-4d37-a78c-159829b71b76?page=10', 'more': [['Statystyka zakładów elektrycznych w Polsce 1930–1932', polona('5d633c53-ae35-43c4-bbea-c81760af0e9b', 119)], ['Monitor Polski, 10.08.1937', polona('c7848839-726c-4fd3-9ed6-e6355bddd625', 4)], ['Zbiór uprawnień rządowych na zakłady elektryczne, т. 3–9 (1939)', polona('ee78293d-91de-4cdf-bbce-1247b67a463c', 142)]]},
    {'d': '1931-10', 'p': ['mochulyshche'], 't': 'Паровий тартак «Гать»',
     'x': 'Тартак Броель-Плятера біля Мочулища вписано до реєстру, «від 1901 року». 1932 року його двигун мав 75 кінських сил.',
     's': 'Obwieszczenia Publiczne, 9.12.1931', 'u': 'https://polona.pl/item-view/e7be1dd8-bc9d-453e-a055-2eb4521ec2f8?page=106',
     'more': [['Rocznik Polskiego Przemysłu i Handlu, 1932', 'https://polona.pl/item-view/a73b946b-a7c2-4650-9b94-bfd4d132b198?page=1086'], ['Rocznik Polskiego Przemysłu i Handlu, 1936', polona('3a54d890-3a5c-4681-95cf-f940a4ab8ca7', 1451)]]},
    {'d': '1932-06', 'p': ['tryputnia'], 't': 'Торги в Трипутні',
     'x': 'Маєток Трипутня (235,84 га) зі спадщини Леонідаса де Леслі виставили на торги.',
     's': 'Obwieszczenia Publiczne, 9.04.1932', 'u': 'https://polona.pl/item-view/c0d1771e-4597-4457-ac2d-e56f89d50806?page=7'},
    {'d': '1933-04', 'p': ['remchytsi'], 't': 'Пожежа млина в Ремчицях',
     'x': 'Згорів моторний млин І. Шпіля і Й. Бейдера. Збитки газета оцінила понад 30 тис. злотих.',
     's': 'Kurjer Warszawski, 3.04.1933', 'u': 'https://polona.pl/item-view/a397ce6c-764a-4e7f-abb7-4aaa6fcbc8ba?page=4'},
    {'d': '1933-10-01', 'p': ['dubrovytsia', 'dubrovytsia-selo'], 't': 'Село Дубровиця стало частиною міста',
     'x': 'Від 1 жовтня 1933 року село Дубровицю й 267,8 га незабудованої землі вилучили з сільської гміни Дубровиця і приєднали до міста. Розпорядження міністра внутрішніх справ від 16 вересня 1933 року описує нову межу міста: на півдні — державна вузькоколійка, на сході — Горинь і її рукав, на заході й півночі — поля й спільні пасовища. Перепис 1921 року нарахував у селі Дубровиця 3 567 мешканців, у місті — 2 694. Луцький тижневик «Wołyń» у грудні 1933 року, підсумовуючи зміну меж шістнадцяти волинських міст, писав, що площа Дубровиці зросте вдесятеро, населення — на 4 356 осіб, а міський бюджет — приблизно на 23 300 злотих.',
     's': 'Dziennik Ustaw, 1933, nr 73, poz. 538', 'u': 'https://eli.gov.pl/eli/DU/1933/538/ogl/pol/pdf',
     'more': [['Wołyń, 17.12.1933, с. 4', crispa('164699', 4)]]},
    {'d': '1933', 'p': ['vorobyn'], 't': 'Державний жеребець у Воробині',
     'x': 'Вороний жеребець-плідник «Murzyn» 1924 року народження з Державних заводів розведення коней стояв на парувальному пункті у Воробині.',
     's': 'Ogiery reproduktory Państwowych Zakładów Chowu Koni, 1933', 'u': polona('c91d3f31-9324-47b0-8992-53e6d0f5ca4e', 27)},
    {'d': '1927', 'p': ['berezhnytsia'], 't': 'Буря в Бережниці',
     'x': 'Католицький довідник 1932 року пише, що 1927 року сильна буря завалила дах і стелю костелу святого Рафаїла. Парох Владислав Манке відновив костел на пожертви.',
     's': 'Elenchus … Dioecesis Luceoriensis, 1932', 'u': polona('8749c2cd-2999-4e3a-a1de-6a7c75d9b792', 81)},
    {'d': '1927', 'p': ['dubrovytsia-selo', 'berezhnytsia'], 't': 'Бібліотеки «Просвіти»',
     'x': 'У селі Дубровиця відкрилася бібліотека товариства «Просвіта» — для всіх охочих, платна. У Бережниці «Просвіта» відкрила бібліотеку 1928 року — для членів товариства, безплатну. На кінець 1929 року в дубровицькій було 160 томів і 33 читачі, у бережницькій — 139 томів українською і 50 читачів.',
     's': 'Bibljoteki oświatowe, 1932', 'u': polona('db47b56a-99fa-4e8f-9804-5d54dd4432bd', 135)},
    {'d': '1931', 'p': ['dubrovytsia', 'vorobyn'], 't': 'Звільнення від парцеляції',
     'x': 'Протягом 1931 року міністр земельних реформ звільнив 900 га маєтку Дубровиця Вітольда Броель-Плятера від обов’язкової парцеляції — із застереженнями, які ставив закон.',
     's': 'Dziennik Urzędowy Ministerstwa Reform Rolnych, 31.03.1932', 'u': polona('a62390bd-e7cd-4064-a9bd-733931c6a348', 16)},
    {'d': '1934-05-27', 'p': ['dubrovytsia'], 't': 'Нова міська рада й бургомістр Шулецький',
     'x': '27 травня 1934 року на Волині обирали міські ради. У Дубровиці, як і в Сарнах та Рокитному, подали лише один список, але кандидатів у ньому було більше, ніж місць, тож виборці вирішували, хто з них стане радним. У липні нова рада обрала магістрат: бургомістром став Зигмунт Шулецький, віцебургомістром — Юнгштейн, лавниками — Буйновський, Новак і Коротецький. «Chwila» друкує це прізвище як Kuratecki, а в протоколі міської ради 30 липня 1934 року записано Sergjusz Korotecki.',
     's': 'Chwila, 30.05.1934', 'u': polona('a6158b09-7d06-4973-87de-013aa29e8f1d', 7),
     'more': [['Chwila, 11.07.1934', polona('ab004cb7-620b-4bf8-a7ca-0b71fa28da91', 5)], ['Kurjer Warszawski, 12.07.1934', polona('26de42ed-7d74-4f76-bb97-9f2e6f8b5a67', 5)]]},
    {'d': '1934-07-30', 'p': ['dubrovytsia'], 't': 'Рада затвердила звіт про бюджет 1933/34 року',
     'x': 'На засіданні 30 липня 1934 року міська рада одноголосно прийняла звіт магістрату про виконання бюджету за 1933/34 рік і дала магістратові абсолюторій. Кошторис становив 41 425 злотих; видатки виконано на 38 020,80 зл., доходи — на 35 588,17 зл., дефіцит року — 2 432,63 зл., а разом із попередніми роками — 29 135,30 зл. Ревізійна комісія 24 липня пояснила дефіцит тим, що доходи в кошторисі запланували нереально високими. У витягу з протоколу названо всіх присутніх і відсутніх радних.',
     's': 'ДАВО, ф. 46, оп. 3, спр. 48', 'u': 'biudzhet-1934.html'},
    {'d': '1937-08', 'p': ['dubrovytsia'], 't': 'Сплав на байдарках Горинню',
     'x': 'Агентство «Echo» з Луцька повідомило, що на початку серпня 1937 року відбудеться перший загальнопольський сплав на байдарках Горинню — від Олександрії до Дубровиці, 220 кілометрів. Польська спілка каякарів виклопотала для учасників знижку 80 % на залізничний проїзд.',
     's': 'Gazeta Kaszubska, 29.07.1937', 'u': polona('87c29f51-aaa0-4bdf-9f01-774bc70afe32', 0),
     'more': [['Robotnik, 28.07.1937', polona('97408ace-20a2-4e59-a0fb-d7c57ef7051a', 4)]]},
    {'d': '1922-03', 'p': ['dubrovytsia'], 't': 'Санітарна колона Червоного Хреста',
     'x': 'Звіт Польського Червоного Хреста пише, що в березні 1922 року в Дубровиці почала працювати дезинфекційно-лазнева колона «Hygiena № 2».',
     's': 'Czerwony Krzyż, вересень 1922', 'u': polona('9d91b4d3-808a-4b1e-bf17-df4ebd507ffa', 14)},
    {'d': '1922-08', 'p': ['dubrovytsia'], 't': 'Віче партії «Визволення»',
     'x': 'Газета партії ПСЛ «Визволення» описала віче в Дубровиці з послом Палонкою. Вона писала, що католицький священник з амвона закликав не слухати приїжджих, а службовці маєтку Плятера намагалися перешкодити промовцям. Посол говорив про рівні права для всіх народів у Польщі й критикував місцеву адміністрацію; селянські скарги на поліцію й поміщиків він забрав до Варшави для депутатського запиту.',
     's': 'Wyzwolenie, 20.08.1922', 'u': polona('3a5ba297-545b-46b8-ab5a-c332cbe5f31b', 12)},
    {'d': '1925-02', 'p': ['dubrovytsia'], 't': 'Шпали з Плятерівських лісів',
     'x': 'Газета «Rynek Drzewny» повідомила, що управа Дубровицьких лісів графа Броель-Плятера продала берлінській фірмі Hermann, Schalit i Schönberg 875 090 залізничних шпал по 4 шилінги за штуку, разом на 175 тисяч фунтів стерлінгів; фірма заплатила 40 тисяч фунтів завдатку. Ці ліси лежали при залізниці Сарни — Лунінець і при сплавній Горині.',
     's': 'Rynek Drzewny, 3.02.1925', 'u': polona('11708275-55d8-40e8-8104-0b0be2ec222b', 1),
     'more': [['Kurjer Polski, 22.01.1925', polona('ae7f3b2a-d85c-4008-8fb9-256c1228ece3', 7)]]},
    {'d': '1928-01-16', 'p': ['dubrovytsia'], 't': 'Передвиборчі збори',
     'x': 'Перед виборами до Сейму й Сенату організація «Ruskie Zjednoczenie Ludowe w Polsce» влаштувала серію передвиборчих зборів на Поліссі. На її афіші зазначено, що 16 січня 1928 року збори мали відбутися в Дубровиці, а наступного дня — у Сарнах.',
     's': 'Афіша «Ruskie Zjednoczenie Ludowe w Polsce», січень 1928', 'u': polona('5b3f8211-84b0-4b43-a3eb-c4b350d28c6d', 0),
     'img': {'t': 'mizhvoiennia-img/afisha-1928-ruskie-zjednoczenie-t.webp', 'f': 'mizhvoiennia-img/afisha-1928-ruskie-zjednoczenie.webp', 'c': 'Афіша польською й російською; Дубровиця — 16 січня. Скан: Polona'}},
    {'d': '1930-06-15', 'p': ['nyvetsk'], 't': 'Пожежа в осадника в Нивецьку',
     'x': 'Тижневик «Zorza» писав, що в ніч з 14 на 15 червня 1930 року в Нивецьку підпалили стодолу осадника Міхала Ягелка; вогонь перекинувся на хлів і хату. Діти, які ночували в стодолі, загинули, їх поховали на цвинтарі в Дубровиці. Газета писала, що місцеві селяни давно погрожували осаднику, і що поліція затримала підпалювачів.',
     's': 'Zorza, 6.07.1930', 'u': polona('0bfc67d9-e0f1-410b-af56-ae4e1efdaabb', 4),
     'more': [['Dziennik Kujawski, 1.07.1930', polona('448d6687-b08f-4189-9ae2-5a940290755a', 3)]]},
    {'d': '1930-07', 'p': ['dubrovytsia'], 't': 'Брама з Дубровиці на виставці в Познані',
     'x': 'На Міжнародній виставці комунікації й туризму в Познані 1930 року Поліське воєводство влаштувало стенд, вхід до якого зробили як копію цвинтарної брами в Дубровиці; за нею відвідувачі бачили «вулицю» з поліських хат. Журнал «Ziemia» пише, що стенд спроєктував і виконав Людвік Гродзицький. Саму браму в Дубровиці — дерев’яну, з маківкою й хрестом на гребені — видно на фото в «Kalendarz Ziem Wschodnich na rok 1936»; якого цвинтаря, у підписі не сказано.',
     's': 'Kurjer Poznański, 18.07.1930', 'u': polona('9f9d7b9a-2804-4351-88c7-a09746066695', 8),
     'more': [['Ziemia, 1930, № 20, с. 423–425', 'https://www.wbc.poznan.pl//Content/563377/652824.pdf'], ['Kalendarz Ziem Wschodnich na rok 1936, с. 283 (фото брами)', 'photo-archive.html?photo=plw43n3']],
     'img': {'t': 'mizhvoiennia-img/brama-1930-kurjer-poznanski-t.webp', 'f': 'mizhvoiennia-img/brama-1930-kurjer-poznanski.webp', 'c': 'Брама на стенді Поліського воєводства. Фото з «Kurjer Poznański», 18.07.1930; скан: Polona'}},
    {'d': '1931-03-19', 'p': ['dubrovytsia'], 't': 'Світлиця на іменини Пілсудського',
     'x': '19 березня 1931 року, на іменини Юзефа Пілсудського, у Дубровиці освятили й відкрили світлицю, яку влаштував місцевий підкомітет фізичного виховання й військової підготовки. Газета писала, що в урочистості взяли участь мешканці всіх віросповідань.',
     's': 'Żołnierz Polski, 19.04.1931', 'u': polona('88c4f825-59ce-4cca-8ad6-3e568656f29b', 11)},
    {'d': '1931-06-12', 'p': ['velyki-ozera', 'shakhy'], 't': 'Перестрілка з дезертирами',
     'x': 'Газета «Expres Zagłębia» писала, що четверо озброєних чоловіків, троє з них у військовій формі, напали вночі на залізничну станцію під Сарнами, захопили дрезину й поїхали на ній у бік Дубровиці. Пастух із Шахів повідомив поліцію, що в кущах біля Великих Озер ховаються четверо солдатів з гвинтівками. Комендант поліційного посту Францішек Гузінський з двома поліцейськими й управителем маєтку оточили їх; дезертири відкрили вогонь, Гузінський загинув, а вони відступили до кордону. Корпус охорони прикордоння почав облаву.',
     's': 'Expres Zagłębia, 14.06.1931', 'u': polona('369b12e1-5dc3-44af-a341-154a4d8c5b3d', 0)},
    {'d': '1931-11', 'p': ['zarichchia', 'dubrovytsia'], 't': 'Убивство біля станції',
     'x': 'Краківська газета «Nowy Dziennik» повідомила, що за 400 метрів від станції Дубровиця знайшли тіло жінки з колонії Дубровиця. У вбивстві запідозрили її чоловіка; заарештований, він зізнався й пояснив це сімейними сварками.',
     's': 'Nowy Dziennik, 16.11.1931', 'u': polona('054a5c1a-a286-4da0-aecf-ed7041c0b39b', 11)},
    {'d': '1932-11', 'p': ['dubrovytsia'], 't': 'Пожежа 25 крамниць',
     'x': 'Газета «Górnoślązak» повідомила з Рівного, що в Дубровиці в майстерні шапкаря Яхнюка почалася пожежа і швидко перекинулася на сусідні крамниці: згоріло 25 крамниць. Причиною назвали перегріту залізну пічку, біля якої лежали суконні речі; збитки оцінили у 20 тисяч злотих.',
     's': 'Górnoślązak, 29.11.1932', 'u': polona('04c6d9f8-2051-4cef-b8ef-63247e4b7f03', 3)},
    {'d': '1937-06', 'p': ['dubrovytsia'], 't': 'Міст через Горинь',
     'x': 'Волинський воєводський уряд оголосив торги на будову дерев’яного мосту через Горинь у Дубровиці на державній дорозі Дубенець — Стрільськ: 25 прольотів, довжина 407,58 м, проїжджа частина 6 м і тротуари по 1 м з обох боків. Торги призначили на 17 червня 1937 року. У березні 1938 року львівська газета «Chwila» писала, що програма будівництва доріг на Волині на 1937/38 рік передбачала дерев’яні мости через Горинь у Дубровиці завдовжки 412 м. Тижневик «Wołyń» у липні 1937 року писав, що старий дерев’яний міст під Дубровицею треба негайно закрити для руху: палі, балки й настил прогнили. Новий міст вирішили ставити поруч, на іншій осі, щоб випрямити під’їзди й укоротити міст; тротуари зробили через те, що від міста до станції ходило багато пішоходів. У травні 1938 року Сарненський повітовий виділ оголосив торги на земляні роботи (близько 20 500 м³) і бруківку (близько 6 000 м²) на під’їздах до мосту. Ще у вересні 1937 року «Czas» в огляді будови нових дорожніх мостів писав, що на Волині будують дерев’яний міст через Горинь під Дубровицею завдовжки близько 400 м.',
     's': 'Biuletyn Przetargowy, 1.06.1937', 'u': polona('8bef83dc-4338-4c8f-b0f2-d271cc774faa', 1),
     'more': [['Monitor Polski, 4.06.1937', polona('1bb99072-30bc-444c-be50-d94dbd77600a', 7)], ['Wołyński Dziennik Wojewódzki, 1937, № 14', jbc(92503, 85859, 9)], ['Wołyń, 18.07.1937, с. 4', crispa('160352', 4)], ['Chwila, 10.03.1938', polona('2c4478c3-b7ab-41de-a443-541aa9b162c5', 9)], ['Wołyń, 22.05.1938, с. 7', crispa('160308', 7)], ['Czas, 21.09.1937', polona('d8a6c382-77c0-4076-a90f-151df6ca3f0c', 3)], ['Wołyńskie Wiadomości Techniczne, 1938, № 8', mbc(43508, 37789)]]},
    # Креслення ДАВО, ф. 46 (сторінка kreslennia.html, дані tools/kreslennia/data.json)
    {'d': '1936-10-05', 'p': ['dubrovytsia'], 't': 'Проєкт мосту через Горинь',
     'x': 'Інженер Чеслав Вайда й технік Евгеніуш Шпак за договором від 10 вересня 1936 року робили для Комунікаційно-будівельного відділу Волинського воєводського уряду проєкт мосту через Горинь у Дубровиці на державній дорозі № 5/3. 5 жовтня вони закінчили польові дослідження, 21 грудня подали попередній проєкт мосту завдовжки 406,68 м. За проєкт належало 2 000 злотих.',
     's': 'ДАВО, ф. 46, оп. 6, спр. 2312', 'u': 'kreslennia.html#mist-1936'},
    {'d': '1930-02-24', 'p': ['zarichchia', 'dubrovytsia'], 't': 'Прибудова до тартака біля станції',
     'x': 'Поліський воєвода затвердив проєкт прибудови до тартачної зали тартака фірми «Horacy Heller i S. Szereszewski» біля станції Дубровиця. Креслення підписали інженери Миколай Котович і П. Горбачевський: план ділянки, план тартака з двома пилорамами, циркулярками й стругальним верстатом, з локомобілем і динамо-машиною в бічному відділенні, розрізи й фасади.',
     's': 'ДАВО, ф. 46, оп. 6, спр. 3437 і 3438', 'u': 'kreslennia.html#tartak-1930'},
    {'d': '1933-11-03', 'p': ['dubrovytsia', 'ozersk', 'zamorochennia', 'zolote'], 't': 'План рубок у лісах маєтку',
     'x': 'Волинський воєводський уряд погоджував із командуваннями корпусних округів у Любліні й Бресті план рубок у лісах маєтку Дубровиця Вітольда Броель-Плятера на 1933/34 і 1934/35 роки — 172,49 і 172,04 га. Ліс лежав у Сарненському й Столінському повітах; військові не заперечили. Наприкінці січня 1934 року Луцьк надіслав до Бреста копії рішення, яким ліс визнано охоронним. На схемі лісу всередині масиву — Озерськ, Заморочення й Золоте.',
     's': 'ДАВО, ф. 46, оп. 3, спр. 272', 'u': 'kreslennia.html#lis-1933'},
    {'d': '1937-10', 'p': ['dubrovytsia'], 't': 'Суд над колишнім нотаріусом',
     'x': 'Окружний суд із Рівного на виїзній сесії в Сарнах розглядав справу колишнього нотаріуса в Дубровиці Ришарда Поля. Обвинувачення закидало йому привласнення державних грошей і грошей клієнтів, разом близько 100 тисяч злотих. Суд засудив його до 4 років ув’язнення.',
     's': 'Kurjer Poznański, 10.10.1937', 'u': polona('e941bb2a-d7a6-486f-ba6e-1811056a8d58', 3),
     'more': [['Robotnik, 8.10.1937', polona('d4b57c73-ee83-4ba8-a5ff-d4e790767bd5', 4)]]},
    {'d': '1938-10-09', 'p': ['yasynets'], 't': 'Перехід Ясинця в католицтво',
     'x': 'Варшавські газети писали, що 9 жовтня 1938 року майже всі досі православні мешканці Ясинця перейшли в католицтво: 119 осіб склали визнання віри перед ксьондзом Владиславом Арендарським із Сарн. Газети подавали це як «повернення» нащадків польських поселенців-католиків і приписували навернення праці вчителя Бернарда Кєжковського, який приїхав у село за два роки до того. Хрещеним одного з дітей від імені президента Мосціцького був віцестароста Р. Маліновський; хрест у селі освятив дубровицький парох Жмієвський. Перепис 1921 року записав у Ясинці 32 римо-католиків і 318 православних.',
     's': 'Kurjer Warszawski, 17.10.1938', 'u': polona('03d83a92-1748-4946-a1f0-8aee815c6595', 5),
     'more': [['ABC, 16.10.1938', polona('da1a5290-4398-4a87-965b-c298e73da1d3', 2)], ['Warszawski Dziennik Narodowy, 16.10.1938', polona('d453c929-efcc-4c4c-b3fe-f2601db34fcb', 3)], ['Gazeta Kartuska, 27.10.1938', polona('b912cab0-d34a-45ed-8a4b-12df023d180d', 4)], ['Polonia (Катовиці), 8.11.1938', sbc(31774, 28622)], ['Posłaniec Niedzielny (Вроцлав), 1938, № 48', sbc(668558, 629068)]]},
    {'d': '1938-12-18', 'p': ['dubrovytsia'], 't': 'Робітники «Las Kresowy» — на оборону',
     'x': 'Працівники деревообробних заводів «Las Kresowy» у Дубровиці ухвалили віддати частину заробітку з 15 грудня 1938 до 15 лютого 1939 року на Фонд національної оборони; мало зібратися близько 2 тисяч злотих.',
     's': 'Dziennik Polski, 19.12.1938', 'u': polona('f5d7a936-52ae-432a-94cc-376428e4491a', 0)},
    {'d': '1939-01', 'p': ['berezhnytsia'], 't': 'Міст у Бережниці в планах',
     'x': 'У плані інвестицій Волинського воєводства на початок 1939 року значився залізобетонний міст через Горинь у Бережниці завдовжки 280 м на самоврядній дорозі; його вартість оцінювали в 650 тисяч злотих, половину мала дати держава.',
     's': 'Komunikat Gospodarczy Wołyńskiej Izby Rolniczej, № 43/44, січень — лютий 1939', 'u': polona('4773a5f7-d69b-477b-8df5-4bc7e025d917', 4)},
    {'d': '1922-07', 'p': ['dubrovytsia', 'zarichchia', 'bile'], 't': 'Залізниця на північ від Дубровиці',
     'x': 'Газета ППС «Robotnik» писала, що лінію Сарни — Лунінець пошкодила війна і поїзди довго ходили лише до вузлової станції Дубровиця. Міст між Дубровицею й Білою відновили, а за кілька тижнів до того віддали в користування й решту лінії на північ, але вантажного руху на ній так і не відкрили: на станцію Біла приїхав начальник, проте без печатки з Ковеля, і станцію невдовзі знову закрили. Тартаки на відтинку Дубровиця — Лунінець опинилися без підвозу. Газета передавала чутки, що за цим стоїть начальник станції Дубровиця, якому затримка була вигідна.',
     's': 'Robotnik, 10.07.1922', 'u': polona('66841c68-caf8-4baf-9cba-127aacd3e3bc', 2),
     'more': [['Kolejowiec Kresowy (Берестя), 18.09.1922, с. 6', mbc(115468, 107005)]]},
    {'d': '1927-11', 'p': ['dubrovytsia'], 't': 'Пошкоджений образ у костелі',
     'x': 'Краківська газета «Nowa Reforma» писала з Сарн, що в Дубровиці психічно хворий чоловік пробрався до костелу й ножем вирізав очі на образі Богородиці. Натовп кинувся на нього, але поліція його відбила.',
     's': 'Nowa Reforma, 26.11.1927', 'u': polona('f4015f73-9fc9-4733-ae43-509a57c3bfbb', 2),
     'more': [['Chłop Polski, 4.12.1927', polona('9ca46c8d-e579-48e3-907d-0a731c52e137', 17)]]},
    {'d': '1928-11', 'p': ['vorobyn', 'dubrovytsia'], 't': 'Притулок для дівчат у Воробині',
     'x': 'Святковий випуск «Polska Zbrojna» про Волинь писав, що Сарненський повітовий сеймик, який почав працювати 1923 року, утримував серед іншого п’ять амбулаторій — одну з них у Дубровиці — і притулок для 50 дівчат віком від 7 до 14 років у Воробині.',
     's': 'Polska Zbrojna, 11.11.1928', 'u': polona('1978770e-f53e-4605-b44c-b6b26494b43e', 131)},
    {'d': '1929-04', 'p': ['vorobyn'], 't': 'Картопля з Воробина',
     'x': 'Рільничий відділ Дубровицьких маєтків у Воробині дав у віленській газеті оголошення: продає три тисячі метричних центнерів картоплі сортів «Woltmann» і «Silesia» з доставкою до станції Дубровиця.',
     's': 'Dziennik Wileński, 28.04.1929', 'u': polona('5276bc6c-033c-4c40-8101-be94130f4320', 5)},
    {'d': '1934-03-21', 'p': ['vorobyn', 'dubrovytsia'], 't': 'Напад біля Воробина',
     'x': 'Газета «Chwila» у звіті з суду в Рівному писала, що в ніч з 20 на 21 березня 1934 року двох крамарів, які поверталися підводою з ярмарку в Дубровиці до Сернік, біля маєтку Воробин зупинили четверо озброєних чоловіків у масках. Грошей у крамарів не було, тож нападники забрали тютюнові вироби, шість пар чобіт і одяг.',
     's': 'Chwila, 1.07.1934', 'u': polona('287dd94e-07a0-468f-af91-54ab32b782ea', 3)},
    {'d': '1938', 'p': [], 'L': 'voters', 't': 'Списки виборців',
     'x': 'Поіменні списки виборців Дубровиці й навколишніх сіл з роком народження, заняттям і адресою.',
     's': 'ДАРО, ф. 263', 'u': 'vyborchi-1938.html'},
    {'d': '1938-01-01', 'p': ['dubrovytsia'], 't': 'Склад гмінних і міських рад повіту',
     'x': 'Списки членів гмінних рад, управ гмін і їхніх працівників у Сарненському повіті станом на 1 січня 1938 року збереглися у справі Сарненського повітового староства. Війтом сільської гміни Дубровиця тоді був Казімеж Янушкевич, бургомістром міста — Зигмунт Шулецький, віцебургомістром — Іцко Юнгштейн. Усього в списках дев’яти гмін і трьох міст — 383 особи.',
     's': 'ДАРО, ф. 357, оп. 2, спр. 146', 'u': 'rady-1938.html?gmina=dubrovytsia'},
    {'d': '1939-01-11', 'p': ['dubrovytsia'], 't': 'Срібний хрест заслуги для бургомістра',
     'x': 'Бургомістр Дубровиці Зигмунт Шулецький отримав Срібний хрест заслуги «за заслуги на ниві громадської праці». Список нагороджених надрукував «Monitor Polski» 11 січня 1939 року.',
     's': 'Monitor Polski, 11.01.1939', 'u': polona('368342a5-9078-4b99-b066-110bb4424c11', 0)},
    {'d': '1939-04-11', 'p': ['dubrovytsia', 'krupove'], 't': 'Внески на оборону',
     'x': '11 квітня 1939 року громадські збори в Дубровиці одноголосно вирішили купити три облігації 5-відсоткової Позики протиповітряної оборони; на зборах був бургомістр З. Шулецький. Ще 1 квітня вчителі загальних шкіл міста й гміни Дубровиця на районній конференції ухвалили десять місяців віддавати частину платні на Фонд національної оборони; першу частку, 187 злотих 25 грошів, внесли 3 квітня. Учні загальної школи № 1 купили на свої заощадження шість бонів протиповітряної оборони для Фонду національної оборони й збирали для нього старе залізо. Тижневик «Wołyń» наприкінці квітня 1939 року писав, що громада Дубровиці ухвалила підписатися на позику на 300 злотих, а учні школи в Крупові віддали на неї всі свої заощадження і дворічний заробіток дівчат від рукоділля, відкладений на радіо для школи. 5 травня гмінне управління Дубровиці внесло на позику 1 000 злотих і передало на дозброєння авіації облігації інших державних позик на 1 400 злотих; 6 червня гмінна рада це затвердила. Бюлетень «Biuletyn Ogólny» 31 березня 1939 року в переліку пожертв на Фонд національної оборони записав 3 742 злотих 50 грошів від службовців Дубровицьких маєтків Вітольда Броель-Плятера.',
     's': 'Dziennik Urzędowy Kuratorium Okręgu Szkolnego Wołyńskiego, 15.05.1939', 'u': polona('7d932a45-d215-4dae-b7b3-6fff556abf3f', 14),
     'more': [['Dziennik Urzędowy Kuratorium Okręgu Szkolnego Wołyńskiego, 25.04.1939', polona('a9a4c8e6-ab85-4056-ad1a-a61acb9c44a1', 38)], ['Wołyń, 30.04.1939, с. 2', crispa('160259', 2)], ['Wołyń, 2.07.1939, с. 6', crispa('160250', 6)], ['Biuletyn Ogólny, 31.03.1939, № 90', polona('4bd04114-d219-4e65-baa7-fd21b263d128', 36)]]},
    {'d': '1939-06', 'p': ['dubrovytsia'], 't': 'Пожежа тартака «Las Kresowy»',
     'x': 'Варшавська газета повідомила, що в Дубровиці дощенту згорів великий тартак фірми «Las Kresowy» разом із запасами матеріалу; збитки сягали 300 тисяч злотих. Вогонь перекинувся на резервуар нафти Ш. Чацького, його збитки перевищили 10 тисяч злотих. Пожежа почалася від того, що під час роботи перегрівся димохід.',
     's': 'Kurjer Warszawski, 17.06.1939', 'u': polona('1104a887-aba7-489c-918d-5ecdefe2c5d9', 4),
     'more': [['Chwila, 14.06.1939', polona('f96417b2-b255-487f-b551-0fea58b8a38b', 5)], ['Wieczorna Gazeta Wileńska, 12.06.1939', polona('a4c3b93b-5485-4cdc-85e7-3291228e6ce1', 2)], ['Dzień Dobry, 13.06.1939', polona('9fa880b1-33d3-43a3-be10-1a462808c59b', 6)]]},
    {'d': '1939-03-10', 'p': ['dubrovytsia'], 't': 'Сільськогосподарський кооператив',
     'x': 'У Дубровиці вписано до реєстру сільськогосподарсько-споживчий кооператив: скуповування й збут продуктів його членів.',
     's': 'Poradnik Spółdzielni, 15.04.1939', 'u': 'https://polona.pl/item-view/2d5d5f39-54a7-42d6-9811-3bc583d05968?page=49'},
    {'d': '1939-05', 'p': ['osova', 'kolky'], 't': 'Скасування сервітутів',
     'x': 'Воєводський уряд оголосив намір скасувати сервітути в маєтках Осова — Карчемка (Іцка Вайнера та інших) і Колки — Залужжя (Анни Тушовської). Сервітути — права селян пасти худобу чи брати дрова на панській землі.',
     's': 'Monitor Polski, 31.05.1939', 'u': 'https://polona.pl/item-view/3ba27656-74cc-4519-a369-48df41794072?page=5'},
    # Пошук у пресі Polona, 16.12.2026 (п’ятий прохід; див. dzherela.md)
    {'d': '1922', 'p': ['dubrovytsia'], 't': 'Мирові судді в Дубровиці',
     'x': 'Некролог у «Gazeta Sądowa Warszawska» 1934 року пише, що Стефан Романько-Романовський, до 1918 року присяжний адвокат у Петербурзі, 1922 року вступив до польського судочинства і став мировим суддею Сарненського повіту — спершу у Володимирці, потім у Дубровиці. Мировим суддею він був до 1925 року, далі — суддею окружного суду в Луцьку. З 1 серпня 1924 року мировим суддею в Дубровиці призначили Томаша Перчинського, судового оборонця з Красностава. «Kalendarz Prawniczy» на 1925 рік пише, що мировий суд у Дубровиці (суддя Перчинський) обслуговував місто Дубровицю та гміни Бережниця, Дубровиця й Любиковичі. У березні 1934 року керівником суду в Дубровиці призначили Мечислава Матисека, до того керівника суду у Вишнівці; судовий календар на 1935, 1936 і 1939 роки називає гродським суддею в Дубровиці саме його. Календарі на 1927 і 1928 роки ще подають мировим суддею Перчинського, на 1930 рік гродським суддею — Владислава Ґжиба. Судовими оборонцями в Дубровиці календар на 1931 рік називає Бориса Дайчмайстера й Теодора Мацеєвського, календарі на 1935–1939 роки — Мацеєвського й Гіларія Шепеля.',
     's': 'Gazeta Sądowa Warszawska, 13.08.1934', 'u': polona('8311495e-566c-47f2-8845-e4925b98ffdb', 20),
     'more': [['Nowa Ziemia Lubelska, 5.09.1924', polona('287a8e25-0543-4dbe-bef5-c29317e7aa4b', 3)], ['Kalendarz Prawniczy na rok 1925', wbc(408215, 133)], ['Wołyń, 11.03.1934, с. 8', crispa('164687', 8)], ['Kalendarz Sądowy na 1935 rok', sbc(226720, 214295)], ['Kalendarz Sądowy na Rok 1930', umcs(26095, 23328)], ['Kalendarz Sądowy na Rok 1931', umcs(26097, 23329)]]},
    {'d': '1924-09', 'p': ['dubrovytsia'], 't': 'Лікарня',
     'x': 'Тижневик «Życie Polesia» писав, що з бюджету 1924 року (601 752 злотих) Сарненський повітовий сеймик призначив на лікарні 60 069 злотих: на лікарню у Володимирці, на лікарню в Дубровиці (5 196 злотих) і на дві амбулаторії. Інший допис того ж тижневика називає дубровицьку лікарню серед тих, які забезпечили білизною, лікарняним начинням, аптеками й лікарськими інструментами. Огляд лікувальних закладів за 1934 рік зараховує лікарню в Дубровиці до волинських лікарень, заповнених понад 90 %. Кишеньковий календар лікарів на 1924 рік називає її державною лікарнею. Газета ППС «Robotnik» 19 травня 1930 року, перелічуючи скарги робітників на повітову Касу хворих у Сарнах, писала, що каса посилала хворих до лікарні в Дубровиці, де хворих із високою температурою нібито «лікують» житнім хлібом і брудною водою, і що двоє робітників із запаленням легень відмовилися туди їхати. Тижневик «Wołyń» 1934 року писав, що лікарня мала 30 ліжок і була єдиною в повіті; 1935 року — що вона стоїть на краю повіту, хворі в дорозі до неї розносять заразні хвороби, а під час відлиги їх тижнями не можна довезти. Повітову лікарню в Сарнах відкрили 1 вересня 1937 року; до того, писав тижневик, дубровицька лікарня на 30 ліжок обслуговувала також частину Столінського повіту, і на 10 тисяч мешканців припадало одне лікарняне ліжко.',
     's': 'Życie Polesia, 2.09.1924', 'u': polona('5bb3b321-abb1-46b2-9d07-ef3c87619b39', 7),
     'more': [['Życie Polesia, 21.09.1924', polona('eb6efb0a-789b-4fe8-9228-4cda6f5a933f', 4)], ['Kalendarz Kieszonkowy „Nowin Lekarskich” na rok 1924', wbc(410236, 74)], ['Wołyń, 17.06.1934, с. 4', crispa('164673', 4)], ['Wołyń, 3.02.1935, с. 8', crispa('162673', 8)], ['Rzut oka na stan i działalność zakładów leczniczych … za rok 1934', polona('f795e97e-ef83-405b-87af-571ea5750faf', 72)], ['Wołyń, 5.09.1937, с. 5', crispa('160345', 5)], ['Robotnik, 19.05.1930', polona('091150ac-543d-4fd1-85d6-85200bbf639e', 1)]]},
    {'d': '1927-03-02', 'p': ['dubrovytsia', 'selets', 'berestia'], 't': 'Псаломщик і опікуни церков',
     'x': 'Офіційний вісник Православної церкви в Польщі повідомляв, що 2 березня 1927 року Теодора Шиліна призначили псаломщиком Миколаївської церкви в Дубровиці. У липні 1928 року опікуном парафіяльної Миколаївської церкви затвердили Павла Філона, а в грудні — опікунів філіальних церков: у Сельці (парафія Різдва Богородиці в Дубровиці) — Григорія Петрушку, у Бересті (Миколаївська парафія) — Петра Пінчука.',
     's': 'Wiadomości Św. Polskiego Autokefalicznego Kościoła Prawosławnego, березень 1927', 'u': polona('0584fd47-fd55-4870-8294-f81f14f1c8b3', 3),
     'more': [['Wiadomości …, 15.07.1928', polona('1ce7b0d2-4898-4551-a247-d8c9795783b0', 3)], ['Wiadomości …, 31.12.1928', polona('012c9e33-7116-4629-8bda-3cabb66d979e', 3)]]},
    {'d': '1927-09-18', 'p': ['dubrovytsia'], 't': '«Сокіл» з Дубровиці на святі в Рівному',
     'x': 'Варшавські газети писали, що 18 вересня 1927 року рівненське гніздо «Сокола» відзначало п’яту річницю. Після богослужіння перед керівництвом Мазовецької дільниці «Сокола» пройшли соколи й соколиці з Рівного, Сарн, Здолбунова, Олики, Луцька й Дубровиці, а також відділ чеського «Сокола». У листопаді 1928 року журнал «Przewodnik Gimnastyczny „Sokół”» серед гнізд Волинської округи, які не прислали нікого на курс для начальників і провідників, назвав і дубровицьке.',
     's': 'Rzeczpospolita, 24.09.1927', 'u': polona('5f1088da-34af-4594-8b73-e7982307eea9', 5),
     'more': [['Kurjer Warszawski, 28.09.1927', polona('b016d3b3-6925-4fa1-aa51-2bada769f13d', 5)], ['Przewodnik Gimnastyczny „Sokół”, листопад 1928', polona('fd364e4f-a477-4572-a991-aa913490c793', 8)]]},
    {'d': '1927-12-20', 'p': ['dubrovytsia'], 't': 'Осередок учительської спілки',
     'x': 'Журнал «Głos Nauczycielski» у грудні 1927 року серед нових осередків Спілки польського вчительства загальних шкіл назвав осередок у Дубровиці (тоді Поліське воєводство): голова — Владислав Дерно, секретар — Станіслав Стигар.',
     's': 'Głos Nauczycielski, 20.12.1927', 'u': polona('160ff0fc-f8c1-4c6e-86ce-3c833a07e0b6', 3),
     'more': [['Głos Nauczycielski, 20.12.1927, с. 760', polona('160ff0fc-f8c1-4c6e-86ce-3c833a07e0b6', 4)]]},
    {'d': '1928-04-18', 'p': ['dubrovytsia-selo'], 't': 'Торги на хату на Воробинській вулиці',
     'x': 'Судовий виконавець Рівненського окружного суду оголошував торги на нерухомість Павла Євчука в селі Дубровиця, на Воробинській вулиці (провулок № 17): ділянка близько 47 на 10 сажнів, дерев’яна хата на п’ять кімнат під соломою, стайня й льох, теж криті соломою. Хату оцінили в 700 злотих; торги призначали на 18 квітня, а потім ще раз на 6 жовтня 1928 року, щоб стягнути борг 130 злотих. В оголошенні сказано, що хата — спільна власність Павла і його брата Йосипа, який жив у Росії.',
     's': 'Obwieszczenia Publiczne, 4.01.1928', 'u': polona('3eb98810-a903-4559-849f-03721e93186c', 11),
     'more': [['Obwieszczenia Publiczne, 25.08.1928', polona('368521d8-28d5-46c5-a12d-7acaa471ebc5', 15)]]},
    {'d': '1930', 'p': ['dubrovytsia', 'zarichchia'], 't': 'Тартак «Las Kresowy»',
     'x': 'Довідник «Polski przemysł i handel» 1930 року пише, що варшавська акційна спілка «Przemysł i Handel Leśny „Las Kresowy”», заснована 1922 року, мала два тартаки — у Дубровиці й у Собіборі на Люблінщині — і вивозила за кордон дошки з вільхи, дуба й сосни. 1935 року фірма купила біля станції Дубровиця, в урочищі Заріччя, ділянку 1 га 184 м². У листопаді 1938 року дирекція «Las Kresowy» у Дубровиці через львівську газету «Chwila» продавала тартак із млином у Влодавському повіті. У травні 1939 року газета «Czas» повідомила, що «Las Kresowy» і дубровицька фірма «Dąbrolas» купили в графа Плятера по близько 3 тисяч кубометрів соснових колод для своїх тартаків. У червні 1939 року журнал з охорони праці в деревообробці надрукував знімки пил із тартака й фабрики ящиків «Las Kresowy» в Дубровиці як приклад неповного захисту. Реклама фірми в «Rocznik Ziem Wschodnich» на 1939 рік називає в Дубровиці тартак, фабрику ящиків і паркетну фабрику. У жовтні 1938 року Комісія безпеки й гігієни праці Головної ради деревообробних спілок провела в Дубровиці курс з охорони праці.',
     's': 'Polski przemysł i handel, 1930', 'u': polona('686c603a-1f55-41f6-935e-6ca45c1679b5', 648),
     'more': [['Obwieszczenia Publiczne, 2.03.1935', polona('06cdf128-0438-4611-a13c-c49aad6144d0', 13)], ['Chwila, 8.11.1938', polona('d75b5bfb-ab15-4540-b381-7e307abb43a1', 11)], ['Czas, 20.05.1939', polona('d0a37af1-1557-4603-a35d-9494d8f308b0', 11)], ['Baczność przy Pracy w Przemyśle Drzewnym, червень 1939', polona('a7328c7c-471a-47a6-97ce-77e83475b5b8', 5)], ['Rocznik Ziem Wschodnich i Kalendarz na rok 1939 (реклама)', wbc(408495, 283)], ['Baczność przy Pracy …, листопад 1938', polona('faafde22-be77-47fe-b57c-88f62984df52', 4)]]},
    {'d': '1933-07', 'p': ['kolky'], 't': 'Пожежі в Колках',
     'x': 'Краківська газета «Nowy Dziennik» у липні 1933 року повідомила, що в Колках діти, бавлячись сірниками, спричинили пожежу, яка знищила 20 господарств. У ніч з 2 на 3 вересня 1934 року пожежа знищила в Колках 21 господарство, збитки оцінили приблизно в 16 тисяч злотих; гасити допомагали пожежні команди з Любиковичів і Дубровиці, причину не встановили. Наприкінці вересня «Kurjer Warszawski» писав про пожежу в Колках, у якій згоріло 7 житлових будинків і 10 стодол зі збіжжям.',
     's': 'Nowy Dziennik, 22.07.1933', 'u': polona('a72ee99f-f640-437f-8b7b-2b33332b48fc', 9),
     'more': [['Wielkopolanin, 1.08.1933', polona('a8bef98d-0dea-407a-8f5d-4c89446f356f', 3)], ['Wołyń, 9.09.1934, с. 11', crispa('164661', 11)], ['Gazeta Grudziądzka, 13.09.1934', kpbc(274461, 271594)], ['Kurjer Warszawski, 25.09.1934', polona('9a3f975d-cf2a-4546-9c95-081ec948b062', 4)]]},
    {'d': '1933-08-01', 'p': ['dubrovytsia', 'dubrovytsia-selo'], 't': 'Керівник школи Станіслав Стигар',
     'x': 'У травні 1932 року Волинська шкільна кураторія оголосила конкурс на посаду керівника семикласової публічної загальної школи з польською мовою навчання в місті Дубровиці; в оголошенні сказано, що помешкання для керівника при школі немає. З 1 серпня 1933 року Станіслава Стигара призначили постійним керівником семикласової публічної загальної школи в Дубровиці; перед тим, з початку 1933 року, він виконував обов’язки керівника школи в селі Дубровиця. 1927 року Стигар був секретарем дубровицького осередку вчительської спілки, 1934 року очолив міський відділ Стрілецького союзу; у грудні 1934 року його, вчителя загальної школи в Дубровиці, нагородили Срібним хрестом заслуги «за заслуги на полі освітньої, виховної й громадської праці». У квітні 1939 року як керівник школи був на громадських зборах, що вирішили купити облігації позики протиповітряної оборони.',
     's': 'Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Łuckiego, серпень 1933', 'u': polona('a661f390-6a3c-4ee0-9415-e15908640b71', 27),
     'more': [['Dziennik Urzędowy …, січень 1933', polona('286c53ec-989d-4af1-9c14-2a9ff7c126c5', 6)], ['Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Wołyńskiego, травень 1932', polona('0516152d-635d-4376-a162-8775c5f62dca', 33)], ['Dziennik Urzędowy Kuratorium Okręgu Szkolnego Wołyńskiego, 1.12.1934', polona('be1931cd-ee31-4d40-8d77-02aa31e0c053', 38)]]},
    {'d': '1934-01', 'p': ['osova'], 't': 'Пожежі в Осовій',
     'x': 'На початку січня 1934 року «Kurjer Warszawski» повідомив, що вночі в Осовій пожежа знищила 14 житлових будинків і 12 стодол; загинули 4 коні, 9 корів і 7 овець. У травні 1935 року «Polska Zbrojna» писала про нову пожежу в Осовій: згоріло 11 житлових будинків і господарські будівлі, збитки сягали 100 тисяч злотих.',
     's': 'Kurjer Warszawski, 2.01.1934', 'u': polona('2b72695b-0783-475c-9587-78a982f9389d', 5),
     'more': [['Wielkopolanin, 18.01.1934', polona('fc51f952-96ab-4c9b-9f09-e49c25f2a85b', 3)], ['Polska Zbrojna, 12.05.1935', polona('8099bb54-ca6a-4da4-843c-dfacf2fddb47', 5)]]},
    {'d': '1934-03-17', 'p': ['dubrovytsia'], 't': 'Срібний хрест заслуги для війта',
     'x': 'Розпорядженням прем’єр-міністра від 17 березня 1934 року Срібний хрест заслуги «за громадянську діяльність на полі безпеки» отримав Г. Регульський, війт у Дубровиці; список надрукувала поліційна газета «Na Posterunku». У листопаді 1934 року Гіполіт Регульський очолив гмінний відділ Стрілецького союзу в Дубровиці. На 1 січня 1938 року війтом сільської гміни Дубровиця був уже Казімеж Янушкевич.',
     's': 'Na Posterunku, 24.03.1934', 'u': polona('4dae1dc9-e4fb-425a-bfc1-e3835a86b2d4', 9)},
    {'d': '1934-07-08', 'p': ['vysotsk'], 't': 'Прапор гуртка сільської молоді у Висоцьку',
     'x': 'Газета «Gazeta Poleska» писала, що 8 липня 1934 року Гурток сільської молоді у Висоцьку святкував освячення свого прапора. Освятив його дубровицький парох Броніслав Жмієвський у присутності представника столінського старости Аполлонія Вагнера; хресними батьками прапора були давидгородоцький ординат князь Кароль Радзивілл і Леонтина Габданк-Трачевська. Після освячення були дефіляда під місцевий оркестр, академія з промовою голови гуртка Станіслава Миколаєвського й піснями хору, спільний обід і забава.',
     's': 'Gazeta Poleska, 22.07.1934', 'u': polona('518908bf-e9da-42a2-a361-f7c58a0d5659', 7)},
    {'d': '1935-09', 'p': ['dubrovytsia'], 't': 'Гмінні бібліотеки',
     'x': 'Газета «Czas» у вересні 1935 року повідомила, що міське управління Дубровиці й управи гмін Кисоричі, Антонівка й Дубровиця почали створювати мережу постійних загальнодоступних гмінних бібліотек; разом у них було понад 900 томів.',
     's': 'Czas, 9.09.1935', 'u': polona('10bae895-9a73-46f7-9300-377b70b9d3aa', 6),
     'more': [['Bibljotekarz, 1935/36, № 7 (жовтень)', mbc(10679, 8769)]]},
    {'d': '1934-11-01', 'p': ['dubrovytsia'], 't': 'Стрілецький союз',
     'x': 'Наказ Берестейської округи Стрілецького союзу від 1 листопада 1934 року затвердив керівництво відділів у Сарненському повіті. Міський відділ у Дубровиці очолив Станіслав Стигар, заступником став Ришард Поль (того року його призначили нотаріусом у Дубровиці), секретарем — Владислав Гілевський, скарбником — Станіслав Буйновський. Гмінний відділ Дубровиці очолив Гіполіт Регульський, секретарем був Каміль Ярмульський, скарбником — Францішек Порадзінський.',
     's': 'Rozkaz Okręgu Związku Strzeleckiego Brześć, 1934, № 8', 'u': polona('d35cf29e-4689-41a0-8c80-f8a5540bd701', 3)},
    {'d': '1935-12-01', 'p': ['vysotsk'], 't': 'Гмінний зерновий склад у Висоцьку',
     'x': 'Газета «Gazeta Poleska» писала, що 1 грудня 1935 року дубровицький парох Жмієвський освятив гмінний зерновий склад у Висоцьку. Будувати його почали влітку й закінчили восени завдяки опіці й фінансовій підтримці столінського старости Кінтопфа; склад відкрив віцестароста Войтасевич.',
     's': 'Gazeta Poleska, 26.01.1936', 'u': polona('605df268-24f1-44df-9780-e925260d367a', 7)},
    {'d': '1937-07', 'p': ['dubrovytsia'], 't': 'Комітет реставрації костелу',
     'x': '«Monitor Polski» 17 липня 1937 року повідомив, що до реєстру товариств вписано «Komitet Restauracji Kościoła parafii rzymsko-kat. w Dąbrowicy» з осідком у Дубровиці; мета комітету — збирати гроші на реставрацію парафіяльного костелу. Серед засновників — парох Броніслав Жмієвський, бургомістр Зигмунт Шулецький, керівник школи Станіслав Стигар, Казімеж Отрошкевич, Йоанна й Мечислав Станеки.',
     's': 'Monitor Polski, 17.07.1937', 'u': polona('e09d60bb-3f58-410f-9bf3-a5c749ac4bf8', 5)},
    {'d': '1937-11-21', 'p': ['vysotsk'], 't': 'Недільний університет у Висоцьку',
     'x': 'Журнал «Wieś Poleska» писав, що у Висоцьку, крім бібліотеки, світлиці й вечірніх курсів, при школі створили Недільний університет — разом із місцевим самоврядуванням і інтелігенцією. Перші лекції відбулися 21 листопада 1937 року: працівник самоврядування Мечислав Мусєлевич говорив про громаду в світлі нового закону про самоврядування, Ян Блайке — про завдання громади Висоцьк, інструктор зі Століна — про освітні потреби села.',
     's': 'Wieś Poleska, 27.03.1938', 'u': polona('13f93161-34fd-4ed6-bf2e-d25af1c2d3d1', 17)},
    {'d': '1938-07-02', 'p': ['dubrovytsia'], 't': 'Загибель військових із бронепоїздів',
     'x': 'Газета «Polska Zbrojna» 5 липня 1938 року надрукувала некрологи чотирьох військових бронепоїздів: усі вони, як пишуть некрологи, «загинули на посту смертю солдата» 2 липня 1938 року: трьом було 23–24 роки, четвертому — 38. Їх поховали 4 липня з парафіяльного костелу в Дубровиці. Обставин загибелі некрологи не називають.',
     's': 'Polska Zbrojna, 5.07.1938', 'u': polona('ac09b375-f467-4a72-aad5-379bc2803424', 3)},
    {'d': '1938-10-21', 'p': ['dubrovytsia'], 't': 'Бронзовий хрест заслуги для рахмістра',
     'x': '«Monitor Polski» 21 жовтня 1938 року надрукував розпорядження прем’єр-міністра про нагородження: Бронзовий хрест заслуги «за заслуги на полі громадської й професійної праці» отримав Мечислав Ольшинський у Дубровиці. Ольшинський був штатним рахмістром міського управління: 1934 року він підписав звіт про виконання міського бюджету, а в списку працівників магістрату на 1 січня 1938 року записаний 1895 року народження.',
     's': 'Monitor Polski, 21.10.1938', 'u': polona('0bca6ae6-37a2-49ac-bf0e-edca7195028e', 0),
     'more': [['Звіт про бюджет 1933/34 року', 'biudzhet-1934.html'], ['Міська рада й магістрат 1938', 'rady-1938.html?gmina=dubrovytsia-misto']]},
    {'d': '1939-05-30', 'p': ['dubrovytsia'], 't': 'Зміни в православних парафіях',
     'x': 'Вісник «Wiadomości Metropolii Prawosławnej w Polsce» повідомляв, що 30 травня 1939 року псаломщика парафії Різдва Богородиці в Дубровиці Всеволода Кубаєвського перевели на таку саму посаду до Лунина Лунінецького повіту, а на його місце — Василя Теодоровича з парафії Сарно-Доротичі Сарненського повіту. Раніше того ж року Кубаєвський отримав архієрейську грамоту з благословенням, а кілька парафіянок Різдвяної церкви — архієрейське благословення. У грудні 1938 року нештатним помічником пароха Миколаївської парафії в Дубровиці призначили священника Ієротея Дядьо.',
     's': 'Wiadomości Metropolii Prawosławnej w Polsce, 25.06.1939', 'u': polona('44dcffdd-4783-4987-90df-aea61d385728', 1),
     'more': [['Wiadomości Metropolii …, 1939, № 20', polona('e126b04a-1dbf-4c1c-b784-05abb31fc6a1', 0)], ['Wiadomości Metropolii …, 11.12.1938', polona('b4679512-0668-4caa-88a8-a998ff2e26dd', 1)]]},
    {'d': '1939-06', 'p': ['dubrovytsia'], 't': 'Виставка книжки й преси',
     'x': 'Журнал «Przegląd Księgarski» у червні 1939 року писав, що центральна повітова бібліотека в Сарнах влаштувала кількаденну виставку польської книжки й преси — понад тисячу книжок і близько 150 часописів; за перші два дні її оглянули понад 2 тисячі людей. Після Сарн виставку мали перевезти до Дубровиці, а потім до Рокитного.',
     's': 'Przegląd Księgarski, 30.06.1939', 'u': polona('bdd18e1c-5d60-4b43-ba7b-80b1c5d9d7c6', 11)},
    # Polona: документи без текстового шару (афіші, фото, мапи), 16.12.2026; див. dzherela.md
    {'d': '1925-08-15', 'p': ['dubrovytsia'], 't': 'Забава в парку з виставою',
     'x': 'Афіша, надрукована в Сарнах у друкарні Шпільшера й Пікмана, запрошувала на суботу, 15 серпня 1925 року: управа залізничної пожежної команди депо Сарни влаштовує в місті Дубровиці забаву в парку. Початок о третій годині дня, грає пожежний оркестр, у програмі — «веселі куплети клоуна». Увечері мали зіграти одноактну комедію «Pacjent z prowincji» («Пацієнт із провінції»), а після вистави — танці; місце вечірньої частини на афіші лишили незаповненим. Вхід до парку коштував 60 грошів для дорослих і 30 для дітей, на виставу й танці — від 1,50 до 3 злотих. Дохід ішов на пожежну команду.',
     's': 'Афіша «Zabawę w parku», Сарни, 1925', 'u': polona('5217b1a2-62b4-47c0-962f-b007404db287', 0),
     'img': {'t': 'mizhvoiennia-img/afisha-1925-zabava-straz-t.webp', 'f': 'mizhvoiennia-img/afisha-1925-zabava-straz.webp', 'c': 'Афіша польською, серпень 1925 року. Скан: Polona'}},
    # Polona: розірвані переносом і спотворені OCR назви, видання без текстового шару (прохід press6, 16.12.2026; див. dzherela.md)
    {'d': '1921-12', 'p': ['kurash'], 't': 'Спадщина графа Генрика Кашовського',
     'x': 'Мировий суд ІІ округу Сарненського повіту в Дубровиці оголосив, що граф Генрик Кашовський, син Адольфа, помер у Варшаві 16 березня 1921 року, і викликав його спадкоємців: протягом шести місяців вони мали заявити права на нерухомий маєток у Любиковицькій гміні — біля сіл Кураш і Любиковичі, з фільварком Мар’янівка.',
     's': 'Obwieszczenia Publiczne, 17.12.1921', 'u': polona('c20e4051-bb5f-46de-aac8-6991aaa6e5ba', 21)},
    {'d': '1923-09-01', 'p': ['dubrovytsia'], 't': 'Ринок Дубровиці в репортажі «Chwila»',
     'x': 'Львівська газета «Chwila» 1 вересня 1923 року надрукувала репортаж про поліські містечка. Автор писав, що ринок Дубровиці, «гарно розташованої над широкою стрічкою Горині», схожий на табір: будинками там можна назвати лише кілька будівель, а три чверті ринку займають повітки й буди з дощок без вікон, де продають усе разом — від засохлих булок і запорошених цукерок до лакованих варшавських черевиків і шовкових панчіх. У містечку було три аптечні склади; один із власників розповів кореспондентові, що в околиці нема заможнішої селянки, яка б не купувала рум’ян.',
     's': 'Chwila, 1.09.1923', 'u': polona('ade2d92c-6d49-4731-b7ad-3c232f17d176', 3)},
    {'d': '1924-09-01', 'p': ['dubrovytsia'], 't': 'Криза в лісах Дубровицьких маєтків',
     'x': 'Журнал «Rynek Drzewny» повідомив із Сарн 1 вересня 1924 року, що навколишні тартаки частково зупинилися, а частково працюють лише на внутрішній ринок. Велика лісова експлуатація в Дубровицьких маєтках графа Плятера, писав журнал, переживає важку кризу: на експортний матеріал збуту немає зовсім. Сплав деревини Горинню, Бугом і Віслою до Гданська, яким здавна користувалися, перестав окупатися, і сплавляють дуже мало.',
     's': 'Rynek Drzewny, 5.09.1924', 'u': polona('d0c8bf68-b610-4d17-b2de-41a5c114a351', 1)},
    {'d': '1925-05', 'p': ['dubrovytsia'], 't': 'Справа священника Калиновича',
     'x': '«Kurjer Warszawski» 16 травня 1925 року повідомив, що перед мировим судом у Дубровиці слухали справу священника Калиновича, звинуваченого в наклепі на Оскілка — редактора рівненського українського часопису «Дзвін». Після короткого розгляду місцевий суддя не знайшов у діях священника складу злочину й звільнив його від відповідальності.',
     's': 'Kurjer Warszawski, 16.05.1925', 'u': polona('c5fb55d0-aac2-446c-a93c-7aa2bf914957', 5)},
    {'d': '1928-06-05', 'p': ['dubrovytsia'], 't': 'Скарга в Сеймі на арешт двох мешканців під час виборів',
     'x': '5 червня 1928 року, під час дебатів про бюджет Міністерства внутрішніх справ, посол Чучмай заявив у Сеймі, що під час виборчої кампанії поліція з постерунку в Дубровиці безпідставно заарештувала двох мешканців містечка. Їх, закутих, гнали пішки до Сарн, а потім водили під конвоєм до Лунінця, Пінська, Дорогичина й Кобриня і назад до Дубровиці; відпустили, коли голосування вже минуло. Чучмай сказав, що під конвоєм вони пройшли близько 600 км. Ще в червні 1926 року посол Братунь і його товариші з Українського клубу внесли до міністра внутрішніх справ інтерпеляцію про «злочинні вчинки» одного з постерункових у Дубровиці.',
     's': 'Sprawozdanie stenograficzne Sejmu, okres 2, posiedzenie 17 (5.06.1928)', 'u': polona('9a6dac50-fc07-4262-92de-603f92ed6698', 54),
     'more': [['Sprawozdanie stenograficzne Sejmu, 22.06.1926', polona('2d35fdd6-ebdd-490d-a1e5-80955ed4dde1', 22)]]},
    {'d': '1928-10-01', 'p': ['berezhnytsia', 'dubrovytsia', 'hrani', 'kurash', 'osova', 'remchytsi', 'rudnia-berezhnytsia', 'solomiivka', 'tryputnia', 'adolfiv'], 't': 'Бережницьку гміну приєднано до Дубровицької',
     'x': 'Розпорядженням міністра внутрішніх справ від 23 березня 1928 року (Dz.U. 1928, поз. 452) сільську гміну Бережниця Сарненського повіту скасовано. Містечко Бережниця, села Грані, Кураш, Осова, Ремчиці, Рудня, Соломіївка, колонії Нова Бережниця, Трипутня, фільварок Адольфів та інші поселення ввійшли до гміни Дубровиця, а кілька сіл — до гмін Володимирець, Городець і Немовичі. Зміни набули чинності 1 жовтня 1928 року.',
     's': 'Ustawodawstwo polskie z lat 1917–1928 (1930), Dz.U. 1928, поз. 452', 'u': polona('cb989eb6-33e8-4649-98d2-e146d568fe4c', 106),
     'more': [['Rozkaz Komendy Okręgowej Policji Państwowej, 11.06.1928', polona('b85614a1-b181-4e6b-bb0f-2b0c869c8a81', 19)]]},
    {'d': '1928-10-01', 'p': ['perebrody', 'budymlia', 'tumen', 'horodyshche', 'vysotsk'], 't': 'Гміну Теребежів скасовано',
     'x': 'Тим самим розпорядженням міністра внутрішніх справ від 23 березня 1928 року скасовано гміну Теребежів Столінського повіту. Переброди, Будимля, Теребежів і кілька інших сіл приєднано до гміни Столін, решту колишньої гміни — до гміни Висоцьк. Зміни набули чинності 1 жовтня 1928 року.',
     's': 'Ustawodawstwo polskie z lat 1917–1928 (1930), Dz.U. 1928, поз. 452', 'u': polona('cb989eb6-33e8-4649-98d2-e146d568fe4c', 106)},
    {'d': '1929-02-10', 'p': ['bile', 'dubrovytsia'], 't': 'Три сонця над Горинню',
     'x': '«Dziennik Wileński» надрукував допис із Білої над Горинню: 10 лютого 1929 року о восьмій ранку на сході засяяли три сонця — середнє яскравіше, бічні блідіші. Над середнім промені склалися в рівний хрест, а від бічних півколом ішла веселка. Явище бачили в Білій і навколишніх селах, у Дубровиці й Сарнах. Стояв мороз 35 градусів; люди виходили з теплих хат подивитися й гадали, чи не віщує це війну, голод або кінець світу. Таке видовище — гало з «несправжніми сонцями» — буває в сильний мороз.',
     's': 'Dziennik Wileński, 1.03.1929', 'u': polona('7d5487a5-f190-49c4-ba5f-00fb51903e92', 3),
     'more': [['Nasz Przyjaciel, 10.03.1929', polona('0375d049-a734-4a3d-b671-1bb3e58969ed', 11)]]},
    {'d': '1931-12-31', 'p': ['dubrovytsia'], 't': 'Тартак «Dąbrolas»',
     'x': '31 грудня 1931 року перед нотаріусом Константієм Калугою в Дубровиці уклали акт про заснування спілки з обмеженою відповідальністю «Przemysł i handel leśny „Dąbrolas“»; 26 січня 1932 року її вписали до торговельного реєстру Рівненського окружного суду. Спілка займалася лісовим промислом, торгівлею деревиною й тартаком у Дубровиці; статутний капітал — 10 тисяч злотих (100 паїв по 100 злотих), керівники — Мойше Лейб Найман і ще один мешканець Дубровиці на прізвище Ліберсон. У лютому 1937 року «Czas» повідомив, що «Dąbrolas» купила в пінських фірм близько 8 тисяч кубометрів соснових колод по 21 злотому за кубометр; їх мали везти вузькоколійкою до тартака «Dąbrolas» у Дубровиці.',
     's': 'Przegląd Wołyński, 20.03.1932', 'u': polona('6055a9e2-8979-4bac-a752-02c459860f8e', 4),
     'more': [['Czas, 4.02.1937', polona('8221697c-37f3-463c-9569-7cf547c3763a', 12)]]},
    {'d': '1932-02', 'p': ['dubrovytsia'], 't': 'Збори ББВР у Дубровиці',
     'x': '«Przegląd Wołyński» повідомив, що в першій половині лютого 1932 року в Сарненському повіті відбулися організаційні збори Безпартійного блоку співпраці з урядом — у містах Сарни, Рокитне й Дубровиця та в гмінах Бельська Воля, Клесів, Немовичі, Кисоричі, Дубровиця й Антонівка. На зборах ухвалили створити міські й гмінні комітети ББВР і запросити до їхніх президій помітніших місцевих громадських діячів.',
     's': 'Przegląd Wołyński, 28.02.1932', 'u': polona('936ff899-da5f-41b1-848f-db21b9290393', 1)},
    {'d': '1936-03-12', 'p': ['berezhky', 'berestia'], 't': 'Євангельські християни в Бережках і Бересті',
     'x': 'Журнал «Ewangeliczny Chrześcijanin» надрукував звіт проповідника Ф. Венцкевича про місійну подорож у березні 1936 року. 12 березня з Сарн, разом із братом Бірулем, керівником сарненського збору й району, він поїхав до Бережок — місійного осередку Сарненського району. Венцкевич писав, що мешканці цього села над Случчю, на піщаному ґрунті, дуже бідні: заробітків на боці нема, а з самої землі не прожити. 13 березня проповідники були в Бересті, за 11 км. Тамтешні мешканці, на його думку, заможніші, ніж звичайно на Поліссі; дім молитви просторий, світлий і чистий, хор співає добре. Звідти вони збиралися нічним поїздом зі станції Дубровиця назад, але на прохання братів лишилися ще на день.',
     's': 'Ewangeliczny Chrześcijanin, 1.05.1936', 'u': polona('fc13f93c-b1ad-4fb9-b9c3-75db33a5eaf3', 12),
     'more': [['Ewangeliczny Chrześcijanin, 1.05.1936, с. 14', polona('fc13f93c-b1ad-4fb9-b9c3-75db33a5eaf3', 13)]]},
    {'d': '1938-04', 'p': ['zamorochennia'], 't': 'Делегація артилерійського полку в Замороченні',
     'x': 'Газета «Polska Zbrojna» 11 травня 1938 року описала поїздку делегації бидгощського полку легкої артилерії до «своєї» школи на Поліссі — у Заморочення: домовитися про будівництво шкільного будинку й привезти подарунки. Везли книжки, ігри, іграшки, спортивне знаряддя, харчі й одяг для найбідніших дітей, зібрані дружинами військових полку, і радіоприймач. Від станції Дубровиця 16 км їхали автомобілем півтори години. Приїхали на другий день Великодня (газета зазначає, що село православне). Школа тимчасово містилася в бідній хаті; гостей зустріли хлібом і сіллю, діти співали гімн, декламували вірші й співали пісень. Учасник делегації змонтував радіоприймач, і він заграв у селі вперше. Програму свята підготував керівник школи, родом зі Шльонська.',
     's': 'Polska Zbrojna, 11.05.1938', 'u': polona('1cb53b37-6706-4b03-9bf0-06b201efbca2', 4)},
    {'d': '1938-12-15', 'p': ['dubrovytsia'], 't': 'Іпотечні книги — до Сарн',
     'x': 'З 15 грудня 1938 року при гродському суді в Сарнах створили повітовий іпотечний відділ, який вів іпотечні книги й для гродських судових округів Дубровиці та Володимирця. До архіву сарненського суду з іпотечного архіву в Рівному перенесли книги нерухомостей, що лежали в округах гродських судів у Дубровиці, Сарнах і Володимирці.',
     's': 'Gazeta Sądowa Warszawska, 5.12.1938', 'u': polona('21fe8505-7f67-4799-87e5-76ef2f01f31e', 12)},
]
# ─── Довідники й урядові вісники (Polona, 16.12.2026, прохід press3; див. dzherela.md) ───
EVENTS += [
    {'d': '1922-11-05', 'p': ['dubrovytsia', 'berezhnytsia', 'vysotsk'], 't': 'Вибори до Сейму 1922 року: як голосували',
     'x': 'Головний статистичний уряд 1926 року надрукував підсумки виборів до Сейму 5 листопада 1922 року для кожного міста й кожної гміни. У місті Дубровиці з 2 694 мешканців право голосу мали 1 162, проголосували 887, дійсних голосів — 883: Блок національних меншин (список № 16) — 635, «Бунд» (№ 4) — 193, «Поалей Ціон» і «Цейрей Ціон» (№ 23) — 26, Крайове об’єднання Полісся (№ 24) — 25, ПСЛ «Визволення» й Народна лівиця (№ 3) — 2, Державне об’єднання на Кресах (№ 22) — 2. У сільській гміні Дубровиця з 5 202 виборців проголосували 1 861; з 1 844 дійсних голосів Блок національних меншин отримав 806, ПСЛ «Визволення» — 655, Союз народних рад (№ 6) — 238, Крайове об’єднання Полісся — 90, ППС (№ 2) — 36. У містечках Бережниця й Висоцьк (759 і 767 дійсних голосів) Блок національних меншин отримав 596 і 658 голосів; у сільській гміні Бережниця (2 868) найбільше голосів мало ПСЛ «Визволення» — 1 540, у гміні Висоцьк (3 468) — Блок національних меншин, 2 906.',
     's': 'Statystyka Polski, т. 8: вибори до Сейму й Сенату 1922 року (1926)', 'u': polona('29ea48b9-46db-4064-bf60-a41a5060981b', 100)},
    {'d': '1928-03-04', 'p': ['dubrovytsia', 'berezhnytsia', 'vysotsk'], 't': 'Вибори до Сейму 1928 року: як голосували',
     'x': 'Головний статистичний уряд 1930 року надрукував підсумки виборів до Сейму 4 березня 1928 року для кожного міста й кожної гміни. У місті Дубровиці з 1 380 виборців проголосували 892, дійсних голосів — 881: Блок національних меншин (список № 18) — 408, Загальноєврейський національний виборчий блок (№ 33) — 181, «Бунд» (№ 4) — 127, «Робітничо-селянська єдність» (№ 13) — 88, Безпартійний блок співпраці з урядом (№ 1) — 66, «Сельроб-лівиця» (№ 19) — 9, ППС (№ 2) — 2. У сільській гміні Дубровиця (6 409 виборців, 3 831 дійсний голос) найбільше голосів отримав «Сельроб-лівиця» — 2 078; далі «Робітничо-селянська єдність» — 519, Безпартійний блок — 383, Блок національних меншин — 359, «Сельроб» (№ 8) — 321, ПСЛ «Визволення» (№ 3) — 132. У гміні Бережниця (3 459 дійсних голосів) перше місце мав «Сельроб» — 1 381, далі Безпартійний блок — 812 і ПСЛ «Визволення» — 599; у гміні Висоцьк Столінського повіту (4 794) — «Сельроб-лівиця», 3 223 голоси. Числа по Дубровиці звірено зі сканом таблиці.',
     's': 'Statystyka Polski, т. 10: Statystyka wyborów do Sejmu i Senatu 1928 (1930)', 'u': polona('3a34abfa-a167-4b73-a434-c3ea22d7398d', 135)},
    {'d': '1935-07', 'p': ['dubrovytsia', 'berezhky'], 't': 'Притулки для байдарочників на Горині й Случі',
     'x': 'Луцька шкільна кураторія повідомляла, що влітку 1935 року Воєводська туристична комісія разом із кураторією й Польським туристично-краєзнавчим товариством відкрила на річках Волині притулки для байдарочників — здебільшого шкільної молоді. На Горині такий притулок на 5 осіб влаштували в загальній школі в Дубровиці, на Случі — у маєтку Фонду інвалідів війни в Бережках, теж на 5 осіб. Біля кожного притулку поставили дороговказ, а всередині повісили мапу водного шляху з пам’ятками й перешкодами. Звіт Волинської округи Польського краєзнавчого товариства пише, що влітку 1936 року на річках Волині було вже 29 притулків для байдарочників: сім на Горині, серед них у Дубровиці, і п’ять на Случі, серед них у Бережках; водних туристів того сезону було 807, роком раніше — 479.',
     's': 'Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Łuckiego, 1.09.1935', 'u': polona('1a3f05c2-d831-46b4-a180-498d09694aaf', 13),
     'more': [['Ziemia, 1937, № 4–6 (звіт Волинської округи ПКТ)', wbc(125036, 57)]]},
    {'d': '1937-06-02', 'p': ['dubrovytsia'], 't': 'Публічна доповнювальна фахова школа',
     'x': 'У травні 1937 року львівська «Chwila» повідомила, що на Волині засновано три нові доповнювальні фахові школи — у Ківерцях, Берестечку й Дубровиці — і що таких шкіл у Луцькій шкільній окрузі стало 20. Розпорядженням міністра віросповідань і освіти від 2 червня 1937 року доповнювальну фахову школу в Дубровиці, як і такі самі школи в Сарнах, Рівному, Дубні та інших містах Луцької шкільної округи, визнано публічною; вона дістала назву «Publiczna Szkoła Dokształcająca Zawodowa w Dąbrowicy». У таких школах навчалися ремісничі учні й молоді робітники. Вісник кураторії 1933 року подає статистику зареєстрованих ремісничих майстерень на Волині за 1932 рік: у Дубровиці — 335, у Сарнах — 291.',
     's': 'Dziennik Urzędowy Kuratorium Okręgu Szkolnego Wołyńskiego, 1.09.1937', 'u': polona('74505d23-0b1a-4caf-be1c-2c8d0dd54d72', 4),
     'more': [['Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Łuckiego, вересень 1933', polona('59a3887a-c845-4b45-8272-f905ad96d318', 46)], ['Chwila, 4.05.1937', polona('2cb7a2b6-1cc0-4b77-b916-d4c5cb42b56a', 9)]]},
    {'d': '1938-10-14', 'p': ['dubrovytsia'], 't': 'Гмінна позичково-ощадна каса',
     'x': 'Про заснування гмінної позичково-ощадної каси в Дубровиці управа гміни оголосила 2 травня 1938 року у «Wołyński Dziennik Wojewódzki». 14 жовтня 1938 року в Сарнах відбулася конференція гмінних позичково-ощадних кас Сарненського повіту. Каса в Дубровиці прислала голову управи Едварда Хлебіка, голову ревізійної комісії інженера Каміля Ярмульського й рахмістра Францішека Порадзінського, який і вів протокол; приїхав також заступник війта Дубровицької гміни Марек Лосик. Протокол надрукував бюлетень Волинського союзу гмінних кас.',
     's': 'Biuletyn Związku Wołyńskiego Gminnych Kas Pożyczkowo-Oszczędnościowych, 1938, № 10', 'u': polona('b0775d9d-7048-4662-b8bc-9bbf83acc86b', 5),
     'more': [['Wołyński Dziennik Wojewódzki, 1938, № 8', jbc(92526, 85882, 14)]]},
    {'d': '1939-02-14', 'p': ['dubrovytsia'], 't': 'Срібний хрест заслуги для вчительки',
     'x': '«Monitor Polski» 14 лютого 1939 року надрукував розпорядження про нагородження Срібним хрестом заслуги «за заслуги на полі громадської праці». Серед нагороджених — учителька загальної школи в Дубровиці Станіслава Скубісувна.',
     's': 'Monitor Polski, 14.02.1939', 'u': polona('1c48c09d-a592-401b-8979-476244f2a924', 0)},
    # Інші цифрові бібліотеки, 16.12.2026: WBC, KPBC, JBC, CRISPA (тижневик «Wołyń»); див. dzherela.md
    {'d': '1921', 'p': ['dubrovytsia'], 't': 'Залізничний міст через Случ',
     'x': 'Після війни 1920 року польські залізничні війська відбудовували зруйновані мости на лінії Сарни — Лунінець. Рота 1-го полку залізничних саперів, яка стояла в Сарнах, відновлювала станцію й вела рух у напрямку Дубровиці через міст на Случі; у березні 1921 року вона перейшла до Антонівки. Познанський журнал «Żołnierz Wielkopolski» писав, що батальйон залізничних військ збудував, серед інших, міст через Случ біля Дубровиці і що ще до остаточного ремонту цього чотири рази зламаного мосту по ньому провели власним ходом паровоз і 42 вагони по спуску 127 проміле. Статистичний щорічник ПКП за 1931 рік пише, що в бюджетному 1931/32 році завершили відбудову зруйнованого війною мосту через Случ під Дубровицею на лінії Вільно — Лунінець — Рівне.',
     's': 'Żołnierz Wielkopolski, 11.09.1922', 'u': wbc(133924, 14),
     'more': [['Żołnierz Wielkopolski, 1.10.1924', wbc(134340, 10)], ['Zarys historji wojennej 1-go Pułku Saperów Kolejowych', wbc(302022, 61)], ['Rocznik Statystyczny PKP за 1931 рік', polona('93dba429-c0e4-433b-9cde-2aced7491990', 21)]]},
    {'d': '1930-08-20', 'p': ['sokhy'], 't': 'Комасація земель у Сохах',
     'x': 'Окружна земельна комісія 20 серпня 1930 року затвердила проєкт комасації (scalenie — зведення розкиданих смуг у суцільні ділянки) земель села Сохи гміни Дубровиця. Окружний земельний уряд у Луцьку оголосив про завершення цієї процедури у «Wołyński Dziennik Wojewódzki» 1931 року.',
     's': 'Wołyński Dziennik Wojewódzki, 1931, № 16', 'u': jbc(92333, 85690, 6)},
    {'d': '1931-06-12', 'p': ['berezhnytsia'], 't': 'Міські будівельні правила для Бережниці',
     'x': 'Розпорядження міністра громадських робіт, погоджене з міністром внутрішніх справ, від 12 червня 1931 року поширило на 24 волинські містечка й селища, серед них на містечко Бережниця гміни Дубровиця, будівельно-поліційні приписи, які діяли в міських гмінах (статті 172–263 закону про будівельне право й забудову поселень 1928 року). Розпорядження набирало чинності через два місяці після публікації.',
     's': 'Dz. U. 1931, nr 64, poz. 527 (Zbiór ustaw i rozporządzeń drogowych, т. 6)', 'u': wbc(237714, 132)},
    {'d': '1932-04-07', 'p': ['dubrovytsia', 'berezhky', 'zarichchia'], 't': 'Весняна повінь',
     'x': '7 квітня 1932 року Стир, Горинь і Случ у Сарненському повіті вийшли з берегів і залили прибережні села й поля; мешканців евакуювали. Крига зірвала кілька мостів, серед них міст у Бережках на Случі й міст вузькоколійки через Случ на відтинку до Дубровиці. Варшавські газети писали також, що серйозно пошкоджено мости на державних дорогах у Глушиці й Дубровиці. Залізничний вісник «Dziennik Taryf i Zarządzeń Kolejowych» 14 квітня 1932 року оголосив про зупинку руху поїздів Антонівської вузькоколійки на відтинках Стир — Кухоцька Воля і Хиноча — Dąbrowica Wąska, а 30 серпня 1932 року — про його відновлення. Тижневик «Strażak Wołyński» у липні 1932 року писав, що дубровицькі пожежники вдень і вночі боронили від криги міст через Горинь завдовжки 476 м, а військові сапери підривали кригу вибухівкою; мости вдалося втримати. Одразу після цього пожежна команда гасила пожежу на Заріччі біля тартака «Dąbrolas».',
     's': 'Rekord Polski, 9.04.1932', 'u': wbc(214584, 2),
     'more': [['Kurjer Poranny, 1932, № 97', crispa('120815', 4)], ['Dziennik Taryf i Zarządzeń Kolejowych, 14.04.1932', polona('da5f8ff2-65ac-43d1-abff-177758cb6c07', 1)], ['Dziennik Taryf i Zarządzeń Kolejowych, 30.08.1932', polona('248a23ac-8438-4460-a942-d998946e4fe0', 1)], ['Strażak Wołyński, 10.07.1932', polona('e6acc7d5-1a80-4608-b3bc-26deb6d79b34', 7)], ['Iskra (Катовиці), 8.04.1932', sbc(984693, 891125)]]},
    {'d': '1933-02', 'p': ['dubrovytsia', 'berezhnytsia'], 't': 'Половина податкових недоїмок',
     'x': 'Тижневик «Wołyń» у лютому 1933 року писав, що управа гміни Дубровиця вирішила списати селянам 50 % податкових недоїмок за умови, що решту сплатять негайно. Газета додала, що мешканці Бережниці зрозуміли це по-своєму: прийшли до війта гуртом і вимагали повернути їм половину податків, сплачених раніше.',
     's': 'Wołyń, 26.02.1933, с. 9', 'u': crispa('164741', 9)},
    {'d': '1933-08', 'p': ['dubrovytsia'], 't': 'Вісім вимощених вулиць',
     'x': 'Тижневик «Wołyń» у серпні 1933 року писав, що в Сарненському повіті шарварок — обов’язкову працю мешканців на дорогах — почали використовувати й для брукування і що в Дубровиці так уже вимостили вісім вулиць. Там само сказано, що гмінне управління Дубровиці спрямувало на будівництво шкільного будинку квартирні гроші вчителів, наперед розраховані на п’ять років.',
     's': 'Wołyń, 20.08.1933, с. 9', 'u': crispa('164716', 9)},
    {'d': '1933-09-17', 'p': ['dubrovytsia'], 't': 'Новий голова міста',
     'x': 'Тижневик «Wołyń» 17 вересня 1933 року повідомив, що волинський воєвода призначив дотеперішнього бургомістра Дубровиці Евгеніуша Сераковського тимчасовим головою міста Сарни. Тимчасовим головою Дубровиці сарненський староста поставив Зигмунта Шулецького, до того війта гміни Немовичі. У тому ж номері сказано, що бургомістр, спираючись на ухвалу зборів власників будинків від 29 березня, закликав їх записуватися в члени-прихильники добровільної пожежної команди.',
     's': 'Wołyń, 17.09.1933, с. 9', 'u': crispa('164712', 9),
     'more': [['Wołyń, 16.04.1933, с. 13 (бургомістр Евгеніуш Сераковський)', crispa('164734', 13)]]},
    {'d': '1933-12', 'p': ['dubrovytsia'], 't': 'Кіно «Nadzieja» і міські криниці',
     'x': 'Тижневик «Wołyń» у грудні 1933 року писав, що нове міське управління Дубровиці відремонтувало шість міських артезіанських криниць і поставило біля них баки по 10 тисяч літрів води. За підтримки начальника пожежної команди Б. Міхалевського в пожежному депо відкрили кіно «Nadzieja»; газета писала, що показують переважно польські фільми. Кінокалендар «Kalendarz Wiadomości Filmowych» на 1936 рік називає в Дубровиці (7 000 мешканців) одне кіно — «Nadzieja» на Ринку: 300 місць, німе, працювало два дні на тиждень.',
     's': 'Wołyń, 17.12.1933, с. 9', 'u': crispa('164699', 9),
     'more': [['Kalendarz Wiadomości Filmowych 1936, с. 214', mbc(13361, 11320)]]},
    {'d': '1935-02-04', 'p': ['dubrovytsia'], 't': 'Крамниця районного кооперативу',
     'x': '4 лютого 1935 року в Дубровиці відкрили крамницю № 8 Сарненського районного кооперативу. Перед відкриттям голова кооперативу Й. Коцьол говорив про кооперацію на районній учительській конференції в Дубровиці.',
     's': 'Wołyń, 17.02.1935, с. 9', 'u': crispa('162671', 9)},
    {'d': '1935-02-07', 'p': ['selets', 'dubrovytsia', 'yasynets', 'nyvetsk', 'orvianytsia', 'berezhky', 'kolky'], 't': 'Громада п’ятидесятників у Сельці',
     'x': 'Рішенням Волинського воєводського управління від 7 лютого 1935 року до реєстру релігійних громад внесли громаду євангельських християн-п’ятидесятників із осідком у Сельці гміни Дубровиця. До неї належали віряни з Дубровиці, Ясинця, Нивецька, Орв’яниці й Сельця, а також з Бережок і Колок гміни Любиковичі.',
     's': 'Wołyński Dziennik Wojewódzki, 1935, № 4', 'u': jbc(92426, 85782, 2)},
    {'d': '1935-04', 'p': ['liutynsk', 'tumen', 'zhaden', 'ozersk', 'velyki-ozera', 'perebrody'], 't': 'Шефство шкіл Грудзьондза',
     'x': 'Офіційний вісник Познанської шкільної округи у квітні 1935 року надрукував перелік шкіл, які взяли опіку над школами на сході країни. Загальні школи Грудзьондза опікувалися, серед інших, школами в Лютинську, Тумені й Жадені (пошта Висоцьк), в Озерську (пошта Дубровиця), у Великих Озерах (пошта Біле над Горинню) та в Перебродах.',
     's': 'Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Poznańskiego, 26.04.1935', 'u': wbc(219285, 16)},
    {'d': '1935-10-06', 'p': ['dubrovytsia', 'berezhky', 'kolky', 'berestia', 'orvianytsia', 'sokhy'], 't': 'Виставка сільської молоді',
     'x': '6 жовтня 1935 року в Дубровиці відбулася виставка конкурсів рільничого навчання. Свої вироби показали гуртки сільської молоді з Любиковичів, Бережок, Колок, Берестя, Орв’яниці й Дубровиці та підвідділ Стрілецького союзу із Сох.',
     's': 'Wołyń, 13.10.1935, с. 9', 'u': crispa('162637', 9)},
    {'d': '1935-12', 'p': ['dubrovytsia', 'osova', 'mochulyshche', 'berezhnytsia', 'selets', 'nyvetsk', 'krupove'], 't': 'Шкільні будинки гміни Дубровиця',
     'x': 'Тижневик «Wołyń» на початку січня 1936 року, переказуючи звіти управи гміни Дубровиця за 1932–1935 роки, писав, що гміна збудувала двокласну школу в Осовій (1932/33), двокласну в Мочулищі й однокласну в Антоніні (1933/34), добудувала дві класні кімнати в Бережниці, класну кімнату й канцелярію в Сельці, дім для керівника школи в Осовій, а 1934/35 року — чотирикласну школу в Нивецьку й двокласну в Крупові. Відтак усі школи гміни мали власні будинки з квартирами для вчителів, і гміна мала щороку заощаджувати близько 10 тисяч злотих на оренді. Газета приписувала це війтові Гіполітові Регульському й секретареві гміни Порадзінському.',
     's': 'Wołyń, 5.01.1936, с. 9', 'u': crispa('162626', 9),
     'more': [['Wołyń, 31.08.1935, с. 14', crispa('162643', 14)]]},
    {'d': '1936-02-07', 'p': ['dubrovytsia', 'zalishany'], 't': 'Парцеляція: 1 300 га з маєтку Дубровиця',
     'x': 'Серед маєтків, у яких за розпорядженням Ради міністрів від 7 лютого 1936 року мала відбутися часткова примусова парцеляція, тижневик «Wołyń» з посиланням на Польську аграрну агенцію назвав 1 300 га з маєтків Дубровиця і Дубровиця-Залішани Вітольда Броель-Плятера. «Kurjer Poznański» пише, що це програма парцеляції на 1937 рік, і називає на Волині ще 200 га з маєтку Звиняче графині Красицької в Гороховському повіті.',
     's': 'Wołyń, 8.03.1936, с. 8', 'u': crispa('7567', 8),
     'more': [['Kurjer Poznański, 19.03.1936', polona('a1dbc415-31c1-41c8-abb7-de02b472ba14', 3)], ['Polonia (Катовиці), 1936, № 4094', sbc(55039, 51500)]]},
    {'d': '1936-06', 'p': ['dubrovytsia'], 't': 'Свято позашкільної освіти',
     'x': 'Тижневик «Wołyń» у червні 1936 року описав «Свято позашкільної освіти» в гміні Дубровиця: стрілецькі змагання, богослужіння, вечорниці зі звітом районного інструктора Стигара про освітню роботу, хоровим співом і аматорською виставою, яку дали місцевий гурток колишніх вихованців і гурток сільської молоді в Дубровиці. Крім молоді, прийшло кілька сотень дорослих.',
     's': 'Wołyń, 21.06.1936, с. 9', 'u': crispa('162615', 9)},
    {'d': '1937', 'p': ['dubrovytsia', 'berezhnytsia', 'berestia', 'krupove', 'mochulyshche', 'selets'], 't': 'Польський Червоний Хрест',
     'x': 'Звіт Польського Червоного Хреста на Волині пише, що 1937 року Сарненський відділ мав коло в Дубровиці, уповноважених («делегатури») у селі Дубровиця, Бережниці й Любиковичах, а кола молоді — у Бересті, Дубровиці (два), Крупові, Мочулищі, Сельці та інших селах повіту.',
     's': 'Polski Czerwony Krzyż na Wołyniu (1938)', 'u': wbc(509189, 69)},
    {'d': '1938-07-25', 'p': ['dubrovytsia', 'kolky', 'berezhky'], 't': 'Прикордонна смуга',
     'x': 'Розпорядження міністра внутрішніх справ від 10 червня 1938 року розширило прикордонну смугу: до неї ввійшов увесь Сарненський повіт. З 25 липня 1938 року в гмінах Дубровиця, Любиковичі, Немовичі, Клесів і Кисоричі діяла частина правил прикордонної зони: мешканці мусили мати посвідчення особи, оселитися тут на постійно можна було лише з дозволу влади, а на тримання голубів потрібен був дозвіл старости. Пізніше того ж року на ці гміни поширили коротший строк прописки й обмеження на перевезення фотоапаратів.',
     's': 'Poradnik Przedsiębiorcy, 15.07.1938', 'u': wbc(481567, 11),
     'more': [['Wołyński Dziennik Wojewódzki, 1938, № 23', jbc(92541, 85897, 2)]]},
    {'d': '1938-11-26', 'p': ['dubrovytsia', 'berestia', 'orvianytsia'], 't': 'Колишнє земське майно',
     'x': 'Волинське воєводське управління 26 листопада 1938 року почало процедуру передачі місту Дубровиці шкільної нерухомості колишнього повітового земства на вулиці Емілії Плятер, 98. На початку березня 1939 року так само почали передавати сільській гміні Дубровиця земські ділянки з будівлями в Бересті (3 713 м²) і Орв’яниці (1 га 3 320 м²), а Повітовому самоврядному союзу в Сарнах — земську садибу на вулиці Унії Люблінської, 113 у Дубровиці (4 412 м²).',
     's': 'Wołyń, 11.12.1938, с. 7', 'u': crispa('160279', 7),
     'more': [['Wołyń, 5.03.1939, с. 8–9', crispa('160267', 8)], ['Wołyński Dziennik Wojewódzki, 1939, № 6', jbc(278632, 266422, 1)]]},
    {'d': '1939-02-27', 'p': ['berezhnytsia', 'rudnia-berezhnytsia', 'kurash'], 't': 'Ящур',
     'x': 'Через ящур у Сарненському повіті волинський воєвода розпорядженням від 27 лютого 1939 року оголосив зараженою місцевістю село й містечко Бережниця гміни Дубровиця, а також села Воронки й Андруга гміни Володимирець. До загроженої зони ввійшли, серед інших, села Рудня й Кураш гміни Дубровиця.',
     's': 'Wołyński Dziennik Wojewódzki, 1939, № 6', 'u': jbc(278632, 266422, 2)},
]
# ─── Прохід deep-noocr (16.12.2026): видання Polona без текстового шару, накази поліції Поліського воєводства, «Robotnik» 1923; див. dzherela.md ───
EVENTS += [
    {'d': '1923-09-09', 'p': ['zamorochennia'], 't': 'Віче ППС у Замороченні',
     'x': 'Газета ППС «Robotnik» 20 вересня 1923 року надрукувала допис кореспондента з підписом «Kresowiak»: 9 вересня в Замороченні (у газеті — «Zamoroczyn», Сарненський повіт) відбулося велике політичне віче Польської соціалістичної партії. Його відкрив Кузло, посол Воліцький виступив із доповіддю «Дорожнеча і політика теперішнього уряду». Кореспондент пише, що селяни з кільканадцяти навколишніх сіл протестували проти урядової коаліції «Хєна» — «П’яст» і висловлювали підтримку ППС, а сімдесятирічний місцевий учасник закликав до солідарності, кажучи, що між польським і українським пролетаріатом немає різниці.',
     's': 'Robotnik, 20.09.1923', 'u': polona('fe87d090-7498-400f-89f0-3678ef268870', 3)},
]
for _e in EVENTS:
    if _e['d'] == '1932-04-07' and _e['t'] == 'Весняна повінь':
        _e['p'] = _e['p'] + ['vysotsk', 'perebrody']
        _e['x'] += ' У сусідньому Столінському повіті староста в листі від 13 червня 1932 року назвав цьогорічну повінь лихом, якого не пам’ятали кількадесят років, і окремо подякував комендантам і всьому складу постерунків поліції в Давид-Городку, Бережному, Перебродах і Висоцьку за протиповеневу роботу.'
        _e.setdefault('more', []).append(['Rozkaz Komendanta Wojewódzkiego Policji Państwowej w Brześciu, nr 192 (2.07.1932)', polona('a5c2907b-7f96-45f3-92df-f0981b40f1d1', 0)])
for e in EVENTS:
    for p in e['p']: assert p in PL, p
    e['y'] = int(e['d'][:4])

# ─── Путівники 1935–1936 ─────────────────────────────────────────
G35 = ('Przewodnik po Polesiu (1935)', polona('7c4dce10-963d-45e7-9f1b-f69042547b06', 109))
G36 = ('Szlaki wodne Polski, доповнення (1936)', polona('70bcaff8-194b-4c01-9067-48e20c415f86', 360))
GUIDE = {
    'vysotsk': [{'t': 'Путівник по Поліссю пише про Висоцьк: 3 950 мешканців, гмінна управа, пошта й телеграф, постерунок поліції, аптека й лікар, православна парафія. Для приїжджих — дім для ночівлі А. Лопати (кімната 1 злотий за добу) і ресторан Гольдберга (обід 1,30 злотого). На пагорбі над містечком стоять панські будинки — там, де колись був замок.', 's': G35[0], 'u': G35[1]},
                {'t': 'Річковий путівник 1936 року відзначає у Висоцьку заїзд, палац і переправу через Горинь.', 's': G36[0], 'u': G36[1]}],
    'liutynsk': [{'t': 'Путівник радить Лютинськ етнографам: тут поліські риси добре видно в характері людей, строї, вишивці й звичаях. Подробиці може розповісти керівник школи Юзеф Ґурович — автор монографії про Лютинськ, яка лишилася в рукописі, бо на друк не було грошей.', 's': G35[0], 'u': G35[1]}],
    'dubrovytsia': [{'t': 'Харбінський «Tygodnik Polski» у квітні 1939 року надрукував некролог Болеслава Войткевича: «колишній бургомістр Дубровиці й Рокитного», війт гмін Кисоричі й Володимирець, поручник запасу, нагороджений Медаллю Незалежності. Він помер у Варшаві 30 листопада 1938 року, проживши 60 років. Коли саме він був бургомістром, некролог не пише.', 's': 'Tygodnik Polski (Харбін), 16.04.1939', 'u': polona('1dc81c30-d629-4f09-8d42-a355d461b08c', 2)},
                    {'t': 'Офіційний вісник Православної церкви в Польщі називає в Дубровиці дві парафії — святого Миколая і Різдва Богородиці. 1938 року пароха святого Миколая Всеволода Гвоздиковського поміняли місцями з протоієреєм Андрієм Пінькевичем із Городця; у вересні 1938-го Пінькевича призначили головою Сарненського районного місіонерського комітету, а пароху Різдвяної парафії протоієрею Іванові Кришпіновичу доручили обов’язки декана. У червні 1939 року вікарія Різдвяної парафії Івана Лотоцького перевели до Клесова, а звідти до Дубровиці — Леоніда Гардасевича.', 's': 'Wiadomości Metropolii Prawosławnej w Polsce, 4.12.1938', 'u': polona('646839ed-1ed5-481e-98f8-0754b0a4a29c', 1)},
                    {'t': 'Окрім державної школи, 1925 року в Дубровиці була приватна загальна школа з польською та їдиш мовами навчання (концесіонер Йосель Руди, вул. Унії Люблінської, 2): 4 учителі, 98 записаних дітей.', 's': 'Szkoły powszechne w RP w roku szkolnym 1925/26 (1927)', 'u': polona('57566861-a888-42e8-a21e-d64af1b670f9', 806)},
                    {'t': 'Волинське товариство приятелів наук пише, що в березні 1937 року Збігнєв Ревський переглянув парафіяльний архів у Дубровиці й доповів про його стан і долю бібліотеки, що лишилася від піарів.', 's': 'Sprawozdanie Wołyńskiego Towarzystwa Przyjaciół Nauk (1938)', 'u': polona('178c0dfe-3596-414d-96e3-80544497d7c4', 13)},
                    {'t': 'Огляд старих волинських портретів 1932 року називає в дубровицькому костелі портрети Дольських і низки священників.', 's': 'Przegląd Wołyński, 16.10.1932', 'u': polona('9010f077-3c22-443a-a333-f3c5ddcad262', 2)},
                    {'t': 'Річковий путівник 1936 року: містечко на 2 900 мешканців, дорожній міст, станція на лінії Сарни — Лунінець, готель Готліба, костел піарів XVII століття, млин. Католицький довідник 1932 року пише інакше: теперішній мурований костел збудовано на початку XVIII століття.', 's': G36[0], 'u': G36[1]}],
    'berestia': [{'t': 'Біля Берестя Горинь перетинає міст вузькоколійки.', 's': G36[0], 'u': G36[1]}],
    'selets': [{'t': 'У Сельці на Горині — млин.', 's': G36[0], 'u': G36[1]}],
    'orvianytsia': [{'t': 'В Орв’яниці на Горині — млин.', 's': G36[0], 'u': G36[1]}],
    'kurash': [{'t': 'У Кураші на Горині — млин.', 's': G36[0], 'u': G36[1]}],
    'veliun': [{'t': 'У Велюні через Горинь ходить пором.', 's': G36[0], 'u': G36[1]}],
    'bile': [{'t': 'У Білому через Горинь ходить пором.', 's': G36[0], 'u': G36[1]}],
    'udrytsk': [{'t': 'В Удрицьку — дерев’яна церква.', 's': G36[0], 'u': G36[1]}],
}

# ─── Склад гмінних рад і управ на 1.I.1938 (rady-1938.html, tools/rady1938) ───
GUIDE['dubrovytsia'] += [
    {'t': 'Склад гмінної ради, управи й працівників сільської гміни Дубровиця на 1 січня 1938 року — поіменно, з роком народження чи віком, заняттям, освітою й майном.',
     's': 'Склад гмінної ради й управи 1938 →', 'u': 'rady-1938.html?gmina=dubrovytsia'},
    {'t': 'Склад міської ради, магістрату й працівників магістрату міста Дубровиці на 1 січня 1938 року.',
     's': 'Міська рада й магістрат 1938 →', 'u': 'rady-1938.html?gmina=dubrovytsia-misto'}]

# ─── Ситуаційні рапорти 1930 і 1935 (raporty.html): скільки повідомлень про місце, з tools/raporty/data/*.jsonl ───
import glob as _glob
_RAP, _RIT, _RPL = collections.Counter(), [], {}
_rn = lambda x: re.sub(r'[^a-ząćęłńóśźż0-9]+', ' ', re.sub(r'\(.*?\)|\[.*?\]', '', str(x or '')).lower()).strip()
for _f in sorted(_glob.glob(rp('tools', 'raporty', 'data', '*.jsonl'))):
    for _ln in open(_f, encoding='utf-8'):
        try: _it = json.loads(_ln) if _ln.strip() else {}
        except ValueError: continue
        _RIT.append(_it)
        for p in _it.get('places') or []:
            if p.get('map') in PL: _RPL.setdefault(_rn(p.get('pl')), p['map'])   # польська назва → id мапи (як у tools/raporty/build.py)
for _it in _RIT:
    for _m in {p.get('map') or _RPL.get(_rn(p.get('pl'))) for p in _it.get('places') or []} - {None}: _RAP[_m] += 1
for _pid, _n in sorted(_RAP.items()):
    GUIDE.setdefault(_pid, []).append({'t': 'У ситуаційних рапортах 1930 і 1935 років — %d %s.' % (_n, 'повідомлень' if _n % 10 not in (1, 2, 3, 4) or 11 <= _n % 100 <= 14 else 'повідомлення'),
                                       's': 'Ситуаційні рапорти 1930 і 1935 →', 'u': 'raporty.html?place=' + _pid})

# ─── Бургомістри й війти, яких називають джерела (пошук у пресі, 16.12.2026) ───
GUIDE['dubrovytsia'].append(
    {'t': 'Бургомістрів Дубровиці міжвоєнні джерела називають так: 1928 рік — В. Кассель (оголошення магістрату про розпуск ради); серпень 1932 — вересень 1933 року — Евгеніуш Сераковський: журнал «Strażak Wołyński», описуючи протигазові навчання на ринку 27 серпня 1932 року, згадує «бургомістра Сераковського», а тижневик «Wołyń» у квітні 1933 року називає його повністю; у вересні 1933 року воєвода призначив його тимчасовим головою міста Сарни, і 1934–1935 року «Wołyń» згадує його як бургомістра Сарн. Тимчасовим головою Дубровиці у вересні 1933 року староста поставив Зигмунта Шулецького, до того війта гміни Немовичі; бургомістром він залишався до 1939 року. Болеслава Войткевича некролог називає колишнім бургомістром Дубровиці й Рокитного, без років. Війтом сільської гміни Дубровиця в 1934–1935 роках був осадник Гіполіт Регульський (спершу призначений, за рік обраний), на 1 січня 1938 року — Казімеж Янушкевич.',
     's': 'Strażak Wołyński, 25.09.1932', 'u': polona('42743c25-0031-4d46-a15c-5cb98afbc09c', 5)})
GUIDE['dubrovytsia'] += [
    {'t': 'Перепис 1931 року нарахував у місті Дубровиця 2 914 мешканців (до приєднання села 1933 року). Таблицю міст Волинського воєводства надрукував «Rocznik Ziem Wschodnich» на 1939 рік.', 's': 'Rocznik Ziem Wschodnich i Kalendarz na rok 1939', 'u': wbc(408495, 17)},
    {'t': 'Тижневик «Wołyń» 1934 року в нарисі про Сарненський повіт писав, що Дубровиця — «старий город руських князів XII століття», після приєднання села її територія зросла майже вдвічі, і «бідне мале місто» не шкодує грошей на вулиці, площі й освіту. Міст через Горинь у Дубровиці газета називає одним із двох постійних дерев’яних мостів повіту (другий — у Глушиці через Стир); п’ятирічна програма передбачала брукувати вулиці в Сарнах, Дубровиці й Рокитному.', 's': 'Wołyń, 24.06.1934, с. 4', 'u': crispa('164672', 4)},
    {'t': 'Ботанік Юзеф Пачоський 1925 року писав, що на піщаних дюнах біля Дубровиці, при злитті Случі з Горинню, росте ожотка вузьколиста (Syrenia angustifolia) — степова рослина, для якої це єдине місце в Польщі; він підкреслював, що в довіднику «Rośliny Polskie» це місце помилково вказано «під Луцьком». Там само ростуть дикий ліщиць волотистий і козельці павутинисті, занесені, на його думку, водами Горині чи Случі з півдня.', 's': 'Ziemia, 1925, № 6–8 (J. Paczoski, «Szata roślinna Polesia Zahoryńskiego»)', 'u': wbc(125877, 16)},
    {'t': 'Опис Волинського музею в Луцьку 1937 року називає Дубровицю серед місць, де «й досі повністю квітне» гончарство; посуд гончарних осередків північної Волині, пише автор, після випалу має темну неглазуровану поверхню.', 's': 'Ziemia, 1937, № 11–12', 'u': wbc(125039, 56)},
    {'t': 'Урядовий список медичного персоналу 1939 року називає в Дубровиці провізора Давида Фельмана, акушерок Броніславу Карвацьку та Юліанну Міхну й медсестру Гелену Освєнцимську. 1935 року в оголошенні в тижневику «Samoobrona Narodu» шукали для Дубровиці дантиста; там перелічено магістрат, нотаріат, пошту, повітову лікарню, лікарняну касу, управу маєтку графа Броель-Плятера, костел і дві церкви.', 's': 'Urzędowy spis lekarzy, … farmaceutów, … położnych (1939)', 'u': wbc(101293, 22)},
    {'t': 'Список власників чекових рахунків Поштової ощадної каси на 30 вересня 1934 року містить «Bank dla Kupców i Przemysłowców w Dąbrowicy» — кооперативний банк купців і промисловців з обмеженою відповідальністю.', 's': 'Spis Właścicieli Kont Czekowych PKO (1935)', 'u': wbc(301947, 478)},
]
GUIDE.setdefault('kolky', []).extend([
    {'t': 'Археолог Людвік Савицький у серпні 1922 року обстежив дюни на шляху Дубровиця — Любиковичі — Колки — Мар’янівка. Він писав, що від Любиковичів до Колок між Горинню й Случчю тягнеться пасмо високих дюн і що на тамтешніх стоянках є кремінні вироби тарденуазької (мезолітичної) культури.', 's': 'Ziemia, 1925, № 6–8 (L. Sawicki, «Przyczynek do znajomości prehistorji Polesia»)', 'u': wbc(125877, 50)},
    {'t': 'Розпорядженням воєводи від 6 квітня 1939 року Колки вилучили з району поліційного посту в Любиковичах і приєднали до району посту в Дубровиці.', 's': 'Wołyński Dziennik Wojewódzki, 1939, № 10', 'u': jbc(278636, 266426, 2)}])


# ─── Видання без текстового шару на Polona (пошук 16.12.2026; див. dzherela.md) ───
GUIDE['dubrovytsia'].append(
    {'t': 'Географ Віктор Ормицький у праці про населення Волині (1933) порівняв переписи 1921 і 1931 років. Населення міста Дубровиці за десять років зросло лише на 8,2 % — найменше з двадцяти волинських міст, де воно зросло (у Рокитному — на 168,5 %). Ормицький припускав, що з Дубровиці, як і з Берестечка та Березного, виїжджала частина природного приросту. У сільській гміні Дубровиця населення за ці роки зросло на 29,8 %, густота — з 41,5 до 53,9 особи на квадратний кілометр.',
     's': 'W. Ormicki, Przyczynek do demogeografji Wołynia (1933)', 'u': polona('ac5f6783-a709-4a90-937a-453d35a85789', 5)})
GUIDE['vysotsk'].append(
    {'t': 'Туристичний буклет «Poleskie szlaki wodne» 1937 року описує водний маршрут Пінськ — Давид-Городок — станція Горинь. Біля станції Горинь, пише буклет, легко знайти нічліг, а найближчий туристичний притулок вище за течією — у Висоцьку, на 227-му кілометрі маршруту.',
     's': 'Poleskie szlaki wodne (1937)', 'u': polona('489ab2cb-1c41-4e84-948a-acf21a556bbf', 1)})

# ─── Прохід press6 (16.12.2026): розірвані й спотворені OCR назви, видання без текстового шару; див. dzherela.md ───
def add_g(pid, t, s, u):
    assert pid in PL, pid
    GUIDE.setdefault(pid, []).append({'t': t, 's': s, 'u': u})
add_g('dubrovytsia', 'Розпорядження міністра юстиції від 24 грудня 1928 року про судових слідчих передбачило в окрузі Рівненського окружного суду 13 слідчих, з них одного — з осідком у Дубровиці (інші — у Рівному, Березному, Дубні, Кременці, Радивилові, Сарнах, Вишнівці й Здолбунові).',
      'Ustawy Karno Procesowe, т. 2 (1930)', polona('c3bcf507-7f3e-4013-8309-2d4dc0a9188e', 717))
add_g('dubrovytsia', 'Аптеки. Львівська «Chwila» 1923 року писала про три аптечні склади в Дубровиці. Аптекарський календар на 1924 рік називає власником дубровицької аптеки Мендля Матусова, календар на 1925 рік — В. Рубінштейна (завідувач — М. Мускат).',
      'Kalendarz Farmaceutyczny na rok 1925', polona('3d5c20af-584c-4f68-bb1a-616df77bfe3b', 348))
add_g('berezhnytsia', 'Аптекарський календар на 1925 рік: аптека в Бережниці належала спадкоємцям Й. Госцевича, завідувала нею Полішук-Горошите.',
      'Kalendarz Farmaceutyczny na rok 1925', polona('3d5c20af-584c-4f68-bb1a-616df77bfe3b', 348))
add_g('dubrovytsia', 'Тижневик «Стражниця Українська» 24 жовтня 1925 року, закликаючи селян вступати до кооперативів і банків, згадував «українські банки, що повстали у Львові, Луцьку, Рівному, Кременці, Володимирі-Волинському, в Домбровиці».',
      'Stražnicâ Ukraïnsʹka, 24.10.1925', polona('0f0c24c6-714d-4aaa-83c5-cee92c8cc324', 0))
add_g('dubrovytsia', 'Познанська «Gazeta Wielkiego Xięstwa Poznańskiego» 16 квітня 1823 року повідомила, що в Дубровиці, маєтку графа Антонія Плятера, після спаду води в Горині знайшли добре збережений череп носорога; його передали до кабінету Волинського ліцею в Кременці.',
      'Gazeta Wielkiego Xięstwa Poznańskiego, 16.04.1823', polona('406917e7-3a4c-42f1-b310-e003e88555e7', 6))
add_g('dubrovytsia', 'Пам’ятна книжка Волинської губернії на 1887 рік: Домбровицьку міщанську управу очолював староста, міщанин Нехемія Міхелевич Шварцтух, писарем був Феодосій Васильович Рабешко. Містечко було осідком 4-го поліцейського стану Рівненського повіту (волості Домбровицька, Висоцька, Немовицька, Вирівська й Любиковицька). Аптека належала спадкоємцям провізора Цейзика, тимчасово нею керував аптекарський помічник Єрасинський.',
      'Памятная книжка Волынской губернии на 1887 год', polona('6e51a60b-e427-45cf-888a-d6d326dde126', 155))
add_g('dubrovytsia', 'Віленське «Słowo» 27 січня 1911 року повідомило, що 19 січня в Ялті помер ксьондз Маріан Лукашевич, парох у Дубровиці, на 26-му році життя й 2-му році священства.',
      'Słowo (Вільно), 27.01.1911', polona('52383810-05ef-49bd-9b47-43b9ec01bd82', 4))
add_g('dubrovytsia', 'У переліку округів єврейських віросповідних громад Поліського воєводства (видання правил про громади 1931 року; Сарненський повіт належав тоді до Поліського воєводства) Дубровиця окремої громади не має: місто Дубровиця, як і Рокитне, та гміни Дубровиця, Бережниця, Городець, Кисоричі, Клесів, Любиковичі й Немовичі входять до округу громади з осідком у Сарнах.',
      'Przepisy o organizacji gmin wyznaniowych żydowskich (1931)', polona('4be52835-dd07-4c83-926c-f93d38106561', 40))
for _pid in ('kolky', 'berezhky', 'zaluzhzhia'):
    add_g(_pid, 'У січні 1920 року рівненський староста викликав спадкоємців Марії-Елеонори-Францішки Чижевичевої, яка померла у Варшаві 7 травня 1917 року: їй належало нерухоме й рухоме майно в маєтку Колки, Бережки й Залужжя Дубровицького району.',
          'Dziennik Urzędowy Zarządu Cywilnego Ziem Wschodnich, 17.01.1920', polona('5165407b-f674-430b-81dd-bebc75c104b3', 7))

# ─── Прохід deep-noocr (16.12.2026): накази коменданта державної поліції Поліського воєводства (Rozkaz, Брест) ───
RZ = 'Rozkaz Komendanta Wojewódzkiego Policji Państwowej w Brześciu'
add_g('zarichchia', 'Поліція на станції. Наказ коменданта державної поліції Поліського воєводства від 15 грудня 1927 року повідомляв, що 10 грудня постерунки поліції на залізничних станціях Дубровиця і Томашгруд скасовано, а замість них створено поліційні вартівні, підпорядковані адміністративним постерункам у Дубровиці й Томашгруді.',
      RZ + ', nr 70 (15.12.1927)', polona('39cdaaad-bfa1-4c58-8456-1947ff1919a2', 3))
add_g('zarichchia', 'Наказ коменданта державної поліції Поліського воєводства від 15 липня 1930 року: з 2 червня 1930 року поліційні вартівні на станціях Дубровиця, Сарни, Томашгруд і ще двох станціях Лунінецького повіту вилучено з обліку як тип підрозділу, не передбачений організацією поліції.',
      RZ + ', nr 142 (15.07.1930)', polona('10a2cc3f-f632-445a-8702-01e7eb8dd7fa', 0))
add_g('dubrovytsia', 'Постерунок державної поліції в Дубровиці в наказах поліції Поліського воєводства. 12 жовтня 1929 року комендантом постерунку призначено старшого пшодовника Юзефа Годзамбу-Гловінського з воєводської команди в Бресті; 2 листопада 1929 року старшого постерункового Вільгельма Раутшке й постерункового Гжегожа Годковича перевели з Дубровиці до Стшельська. З Дубровиці перевели також Броніслава Бухольца (до Рокитного, 3.12.1928), Кароля Пивовара (до Немовичів, 15.03.1929), Яна Пацтву (до кінного відділу в Сарнах, 15.04.1929) і Владислава Протазого (до Мульчиць, 20.08.1930); із постерунку в Сарнах до Дубровиці прийшли Едвард Клімас (грудень 1929), Болеслав Понто (15.06.1930), Владислав Протази (5.07.1930) і старший постерунковий Францішек Виврота (3.09.1930).',
      RZ + ', nr 129 (25.11.1929)', polona('3d5c1ab6-2c14-448b-b0ea-cee80fe9e094', 0))
add_g('berezhnytsia', 'Постерунок державної поліції в Бережниці в наказах поліції Поліського воєводства: з 12 травня 1928 року комендантом постерунку призначено старшого постерункового Стефана Пищалка з повітової команди в Сарнах; 25 жовтня 1929 року його на власне прохання перевели до Сарн. Постерунковий Владислав Вицех прийшов до Бережниці з Рафалівки (1.10.1928); Станіслава Адамчика перевели до кінного відділу в Сарнах (15.04.1929), Станіслава Пілярського — до Сарн (5.10.1930).',
      RZ + ', nr 87 (15.05.1928)', polona('402d5e95-f733-48f0-9418-98d86aad3e7a', 0))
add_g('vysotsk', 'Комендантом постерунку державної поліції у Висоцьку 1929–1932 років був старший пшодовник Владислав Потканський (у наказі 1929 року — «Podkański»). Воєводський комендант оголосив йому подяку 1929 року за підготовку перебування й подорожі групи слухачів Вищої військової школи в районі постерунку, а 1932 року — за розкриття протягом доби крадіжки дроту з телефонної й телеграфної лінії біля залізниці в гміні Висоцьк (у ніч на 3 червня 1932 року).',
      RZ + ', nr 203 (3.10.1932)', polona('1b37cd05-d313-4a24-a07e-7581e5fdb840', 0))
# ─── Прохід deep-noocr2 (16.12.2026): номери наказів 1931–1939 без текстового шару, прочитані зі сканів ───
add_g('vysotsk', 'Кадрові зміни на постерунку державної поліції у Висоцьку 1933–1938 років у наказах коменданта поліції Поліського воєводства. З Висоцька перевели постерункових Кароля Августиняка — до Дубоя (8.06.1933), Болеслава Захарчука — до Давид-Городка (3.01.1935), Пьотра Поляковського — до Старого Села (5.12.1935), Мечислава Засаду — до Гориня (7.04.1937), Ігнація Сємбору — до Плотниці (15.04.1937), старшого постерункового Владислава Пєтракевича — до Століна (12.01.1938), а Юзефа Шавеля й Владислава Котулу — до II комісаріату в Бресті (наказ від 23.03.1938). До Висоцька прийшли Мар’ян Грохульський із Плотниці (5.08.1934) і Едвард Стшебінчик, якого після курсу в Мостах-Великих призначили сюди з 7.05.1937.',
      RZ + ', nr 320 (25.05.1937); також nr 217, 249, 259, 286, 321, 332', polona('ec87f69d-633a-43e6-bdbb-44ddf98fe838', 0))
add_g('vysotsk', 'Наказ коменданта поліції Поліського воєводства від 24 квітня 1939 року: з 10 березня 1939 року комендантом постерунку у Висоцьку призначено пшодовника Міхала Бревора, переведеного з постерунку в Косові. Тим самим наказом і під тим самим номером справи старшого пшодовника Владислава Потканського «з поліції Столінського повіту» з 14 березня 1939 року на власне прохання призначено комендантом постерунку в Кобрині. Чи Потканський до того часу очолював постерунок у Висоцьку, наказ прямо не каже.',
      RZ + ', nr 347 (24.04.1939)', polona('b0116ccf-d654-41ab-b29b-33aaf2740250', 0))
add_g('perebrody', 'Постерунок державної поліції в Перебродах у наказах коменданта поліції Поліського воєводства. 23 травня 1934 року пшодовника Юзефа Ясінського на власне прохання перевели з Перебродів до Дубоя, а пшодовника Антонія Камінського — з Блежова до Перебродів. 5 серпня 1934 року постерункового Рудольфа Турка перевели до Плотниці, а постерунковий Юзеф Семерило прийшов до Перебродів із Давид-Городка.',
      RZ + ', nr 242 (22.06.1934); nr 249 (26.09.1934)', polona('a3d2bfd9-13cc-4222-b13d-262063a049ee', 1))
add_g('perebrody', 'Наказ коменданта поліції Поліського воєводства від 16 грудня 1938 року оголосив, що пшодовнику Антонію Камінському, коменданту постерунку в Перебродах, надано Бронзовий хрест заслуги «за заслуги в службі громадської безпеки» (розпорядження голови Ради міністрів від 28 вересня 1938 року). Наказ від 23 лютого 1939 року уточнив, що через хворобу Камінського обов’язки коменданта постерунку з 5 листопада до 26 грудня 1938 року виконував постерунковий Юзеф Семерило.',
      RZ + ', nr 340 (16.12.1938); nr 343 (23.02.1939)', polona('06916f08-887e-4d0c-b630-69a2c1da6172', 1))
add_g('dubrovytsia', 'Звіт скарбової комісії Сейму (друк № 674, 1923) про урядовий проєкт закону про тимчасове врегулювання комунальних фінансів містить у примітці перелік міських гмін, які до кінця червня 1923 року отримали затвердження статуту податку з вантажів; таким гмінам дозволялося й далі брати цей податок, але тільки з вантажів, ввезених залізницею або водними шляхами. У переліку між Брестом і Гродном стоїть «Dąbrowiec», серед інших — Рокитне, Сарни, Рівне, Ковель. Найімовірніше, це друкарська помилка замість «Dąbrowica», але сам документ цього не уточнює.',
      'Sejm RP, Okres 1, druk nr 674 (1923)', polona('caf36793-b11e-4aea-969b-7f455e0873d0', 5))
RPT = 'Rocznik Statystyczny Przewozu Towarów na Polskich Kolejach Państwowych, томи за 1925–1934 роки'
add_g('zarichchia', 'Ліс зі станції Дубровиця. Статистичний щорічник вантажних перевезень Польських державних залізниць подає відправлення окремо за кожною групою вантажів і за станціями Радомської дирекції; загального підсумку для станції в ньому немає. У внутрішньому сполученні (рядок «Dąbrowica — Ogółem») щорічник фіксує таке відправлення трьох головних груп лісу, у тоннах (дрова / необроблена деревина / оброблена деревина): 1925 — 14 228 / 3 398 / 3 517; 1926 — 25 735 / 3 784 / 3 045; 1927 — 23 684 / 7 813 / 4 935; 1928 — 22 854 / 5 746 / 6 508; 1929 — 18 984 / 11 999 / 6 312; 1930 — 9 193 / 10 063 / 9 171; 1931 — 15 129 / 3 742 / 7 917; 1932 — 12 156 / 6 239 / 7 253; 1933 — 14 179 / 7 133 / 5 636; 1934 — 15 499 / 632 / 5 818. За кордон — найбільше до Німеччини через Збонщинь, Качори й Дравський Млин, менше до Східної Пруссії, Чехословаччини, Австрії, Угорщини, 1930 року також до Латвії, Бельгії й Італії — станція відправила (необроблена деревина / оброблена деревина / шпали): 1925 — 3 469 / 1 139 / 4 300; 1926 — 18 684 / 2 771 / 5 498; 1927 — 30 299 / 3 005 / 5 058; 1928 — 8 022 / 7 837 / 1 351; 1929 — 685 / 2 752 / 1 317; 1930 — 2 027 / 3 870 / 674; необробленої деревини 1931 року — 268 т, 1933 — 780 т, 1934 — 1 261 т (за 1932 рік станції в цьому переліку немає). До портів, передусім до Гданська, ішли переважно шпали: 1925 — 16 213 т, 1926 — 23 888 т, 1927 — 11 974 т, 1928 — 1 960 т, 1929 — 3 615 т, 1930 — 1 991 т. Шпал у внутрішньому сполученні 1925–1929 років відправлено від 894 до 3 505 т на рік, рудничних стояків 1927–1934 років — від 202 т (1927) до 7 154 т (1931). З тому за 1935 рік щорічник групує відправлення за повітами, а не за станціями. Сторінки, внутрішнє сполучення (дрова, необроблена, оброблена): 1925 — с. 402, 11, 113; 1926 — с. 494, 12, 130; 1927 — с. 518, 14, 157; 1928 — с. 587, 18, 171; 1929 — с. 571, 16, 151; 1930 — с. 401, 9, 101; 1931 — с. 3, 28, 115; 1932 — с. 10, 35, 112; 1933 — с. 2, 29, 106; 1934 — с. 2, 29, 114. За кордон (необроблена, оброблена, шпали): 1925 — с. 51, 159, 244; 1926 — с. 59–60, 185, 301; 1927 — с. 76, 221, 333; 1928 — с. 88, 251, 390; 1929 — с. 79, 224–225, 366; 1930 — с. 43, 139–140, 258; 1931 — с. 43; 1933 — с. 45; 1934 — с. 49.',
      RPT, polona('50186562-d83e-47ee-89c7-2f0a1c9d6a9a', 596))
add_g('zarichchia', 'Вузькоколійка Кухецька Воля — Дубровиця. Путівник Польського краєзнавчого товариства по Поліссю (1935) серед вузькоколійок воєводства називає лінію «Kuchecka Wola — Dąbrowica» завдовжки 30 км «на Поліссі» й пише, що вона працювала лише в деякі дні тижня. Туристичний нарис «Województwo poleskie» того ж року згадує вузькоколійки з Дубровиці й Антонівки над Горинню через Хиночі до Кухецької Волі, а меморіал про господарські потреби Поліського воєводства (1937) називає їх тупиковими лініями з Антонівки й Дубровиці до Кухецької Волі (Пінський повіт); меморіал пропонував з’єднати їх мостом через Стохід із лінією на Любешів і Янів Поліський і писав, що відрізком Кухецька Воля — Хиночі мало хто їздить. Ідеться про нашу Дубровицю: довжину путівник дає лише «на Поліссі», бо решта лінії лежала у Волинському воєводстві, куди з 1930 року належала Дубровиця; Антонівка й Хиночі — залізничні станції Сарненського повіту. Станцію вузькоколійки в Дубровиці називає й залізничний щорічник 1931/32 року (див. нотатку про дві станції).',
      'Przewodnik po Polesiu (1935), с. 47; Województwo poleskie: szkic turystyczny (1935), с. 26; Gospodarcze i kulturalne potrzeby województwa poleskiego (1937), с. 13–14', polona('7c4dce10-963d-45e7-9f1b-f69042547b06', 54))
add_g('vysotsk', 'Туристичний нарис «Województwo poleskie» (1935) називає Висоцьк містечком на 3 тис. мешканців між Горинню та її рукавом («ramieniem Syraniem»). Нарис переказує, що замок тут заснував князь Юрій Ольшанський-Дубровицький і що спершу місце звалося Вишгородом; 1593 року Висоцьк зруйнували козаки під час повстання Наливайка, 1654 року татари захопили замок під час весільного бенкету каштеляна Кашовського, а 1775 року висоцькі маєтки перейшли до Комісії національної освіти.',
      'Województwo poleskie: szkic turystyczny (1935), с. 36', polona('59996b0b-53ac-41f1-8407-122d9f6751fb', 37))
ZMW = 'X-lecie Związku Młodej Wsi Województwa Poleskiego 1928–1938 (1938), с. 104–105'
add_g('vysotsk', 'Ювілейне видання Союзу сільської молоді Поліського воєводства (1938) подає таблицю кіл Столінського повіту. Коло у Висоцьку засноване 1934 року, голова — «Kurtter Bron.»; у ньому 37 членів (16 дівчат і 21 хлопець), один випускник сільськогосподарської школи. Таблиця фіксує 6 засідань правління, 3 загальні збори й 245 занять секцій, з них 142 співочі й 52 театральні репетиції та 32 зустрічі в світлиці. Інших організацій у селі таблиця налічує чотири. У тому самому переліку без даних (імовірно, як нові кола) названо також «Złote» і «Oziersk».',
      ZMW, polona('6ca21de5-703d-42e1-8971-6713683c5d2e', 54))
add_g('horodyshche', 'Ювілейне видання Союзу сільської молоді Поліського воєводства (1938) у таблиці кіл Столінського повіту називає коло «Horodyszcze», засноване 1932 року; голова — Базилі Мінук, 22 члени (8 дівчат і 14 хлопців), 37 занять секцій, з них 21 зустріч у світлиці й 9 театральних репетицій. Гміни таблиця не вказує, тому ототожнення з цим Городищем (гміна Теребежів, з 1928 року — Висоцьк) лише ймовірне.',
      ZMW, polona('6ca21de5-703d-42e1-8971-6713683c5d2e', 54))

# «Историко-статистическое описание церквей и приходов Волынской епархии», т. 2 (1889) — скан без текстового шару; індекс скану = сторінка − 429
TEO = 'Istoriko-statističeskoe opisanìe cerkvej i prichodov Volynskoj eparchìi, т. 2 (1889)'
def teo(page): return polona('e298b313-1f4e-4b6a-a136-997c995da210', page - 429)
add_g('berezhky', 'Опис церков Волинської єпархії 1889 року: у Бережках над Случчю — дерев’яна церква Різдва Богородиці, збудована 1817 року коштом місцевого священника й парафіян; поміщик Ігнатій Кашовський дав на будову ліс. Дерев’яна дзвіниця згоріла разом із дзвонами 27 липня 1872 року; нові дзвони парафіяни купили, а дзвіницю ще не відбудували. До парафії належали Колки й Залужжя (по 7 верст; Случ часом перешкоджала сполученню). Разом 352¾ двори, 2 788 парафіян, а також 10 римо-католиків і 8 єврейських родин. Священник — Юліан Сєницький (з 1874 року).', TEO, teo(592))
for _pid in ('kolky', 'zaluzhzhia'):
    add_g(_pid, 'Опис церков Волинської єпархії 1889 року: село належало до православної парафії в Бережках (7 верст); Случ часом перешкоджала сполученню.', TEO, teo(593))
add_g('veliun', 'Опис церков Волинської єпархії 1889 року: церква Покрови Богородиці у Велюні, за описом збудована 1778 року, колись уніатська; стоїть на підвищенні над селом, дерев’яна, з дзвіницею, під залізним дахом; 1868 року її відремонтували коштом парафіян і священника. Землю церкві надав ерекцією 11 серпня 1778 року граф Антоній Броель-Плятер. Довідник пише, що місцевість болотиста, з низькими піщаними пагорбами, а клімат, особливо навесні, сприяє пропасниці й тифу. До парафії належали Лютинськ (3 версти, через Горинь) і Біле (5 верст): 192¼ двори, 1 525 парафіян.', TEO, teo(593))
for _pid, _v in (('liutynsk', '3 версти; сполученню часом перешкоджала Горинь'), ('bile', '5 верст')):
    add_g(_pid, 'Опис церков Волинської єпархії 1889 року: село належало до православної парафії у Велюні (%s).' % _v, TEO, teo(594))
add_g('selets', 'Опис церков Волинської єпархії 1889 року: дерев’яна церква святого Миколая в Сельці дуже стара — коли й ким збудована, невідомо. У кіоті — ікона святого Миколая, яку здавна шанували як чудотворну; на відпуст 9 травня сходилося до 300 людей з околиць. Церква була дуже бідна, богослужбових книг не мала зовсім; її приписали до Різдвяної парафії в Дубровиці (6 верст). 104¼ двори, 877 парафіян.', TEO, teo(613))
add_g('berestia', 'Опис церков Волинської єпархії 1889 року: у Бересті — цвинтарна церква Покрови Богородиці, без жодного начиння, крім місцевих ікон; приписана до Миколаївської парафії в Дубровиці (5 верст).', TEO, teo(613))
add_g('orvianytsia', 'Опис церков Волинської єпархії 1889 року: Орв’яниця належала до Миколаївської парафії в Дубровиці (9 верст).', TEO, teo(613))
add_g('zalishany', 'Опис церков Волинської єпархії 1889 року: церква Успіння Богородиці в Залішанах збудована 1821 року коштом графа Антонія Броель-Плятера, дерев’яна, з дзвіницею. Землю церкві надав ерекцією 1777 року граф Антоній Плятер. Метричні книги — з 1785 року (книги 1800–1825 років згоріли). У церкві — ікона Богородиці, яку шанували як чудотворну, відпусти 29 червня й 15 серпня. Школи не було. До парафії належали Сохи, Нивецьк, Грицьки, Кривиця, Литвиця, Працюки, Яцулі, Заморочення (18 верст) і Озерськ (28 верст): 192½ двори, 1 544 парафіяни. Священник — Варнава Ржондковський (з 1873 року).', TEO, teo(614))
for _pid, _v in (('sokhy', 5), ('nyvetsk', 2), ('hrytsky', 3), ('kryvytsia', 2), ('litvytsia', 3), ('pratsiuky', 4), ('zamorochennia', 18), ('ozersk', 28)):
    add_g(_pid, 'Опис церков Волинської єпархії 1889 року: село належало до православної парафії в Залішанах (%d верст).' % _v, TEO, teo(614))
add_g('kurash', 'Опис церков Волинської єпархії 1889 року: дерев’яна церква Преображення в Кураші, невідомо ким і коли збудована, потребувала капітального ремонту. У старому Євангелії церкви записано акти хрещення 1712 і 1745 років, а в церковному архіві зберігалося рукописне Євангеліє, пожертване 1548 року. Довідник подає список священників з 1741 року і пише, що Іоанн Загоровський, якого парафіяни пам’ятали як освіченого пастиря, помер 1831 року під час холери: старожили переказували, що на похороні померлого від холери натовп зіштовхнув священника в могилу, щоб відвернути хворобу; його одразу витягли, але невдовзі він помер.', TEO, teo(617))
add_g('udrytsk', 'Опис церков Волинської єпархії 1889 року: дерев’яна церква Різдва Богородиці в Удрицьку збудована 1714 року, оновлена 1870-го; у ній — ікона Богородиці, яку шанували як чудотворну, відпусти 29 червня й 8 вересня. Церкві належало озеро для риболовлі; за ерекцією 1828 року причт мав право вільно рубати панський ліс на будівлі й опал і молоти збіжжя в місцевому млині без оплати. До парафії належали Миляч (8 верст) і Жадень (12 верст): 112 дворів, 872 парафіяни.', TEO, teo(625))
for _pid, _v in (('myliach', 8), ('zhaden', 12)):
    add_g(_pid, 'Опис церков Волинської єпархії 1889 року: село належало до православної парафії в Удрицьку (%d верст).' % _v, TEO, teo(626))

# ─── Парафії 1932, бібліотеки 1929, церкви (книга 1933) ─────────
EL = ('Elenchus … Dioecesis Luceoriensis, 1932', polona('8749c2cd-2999-4e3a-a1de-6a7c75d9b792', 82))
EL1 = ('Elenchus … Dioecesis Luceoriensis, 1932', polona('8749c2cd-2999-4e3a-a1de-6a7c75d9b792', 81))
BIB = ('Bibljoteki oświatowe: spis na dzień 1 stycznia 1930 roku (1932)', polona('db47b56a-99fa-4e8f-9804-5d54dd4432bd', 135))
KOS = ('Kościoły łacińskie i unickie zabrane na cerkwie prawosławne w Diecezji Łuckiej (1933)', polona('c40e6b61-ee31-47dd-b0ba-3b36c0cd4d65', 88))
KOS9 = ('Kościoły łacińskie i unickie zabrane na cerkwie prawosławne w Diecezji Łuckiej (1933)', polona('c40e6b61-ee31-47dd-b0ba-3b36c0cd4d65', 89))
def add_note(pid, t, src):
    GUIDE.setdefault(pid, []).insert(0, {'t': t, 's': src[0], 'u': src[1]})
add_note('dubrovytsia', 'Католицький довідник Луцької дієцезії 1932 року: парафіяльний костел святого Іоанна Хрестителя, до 1831 року — піарський. Його заснували 1684 року князь Ян Кароль Дольський і його дружина Ельжбета з Остророгів. Перший, дерев’яний, костел спалили шведи 1705 року; теперішній мурований збудовано на початку XVIII століття й освячено 1742 року. У парафії — 948 вірних, парох — Ян Жмієвський. На кладовищі — мурована каплиця 1767 року.', EL)
add_note('berezhnytsia', 'Католицький довідник 1932 року: костел святого Рафаїла Архангела, 1 533 вірних, парох — Владислав Манке. У костелі — коронований образ Богородиці, який довідник називає чудотворним. До парафії належали каплиці в Антонівці, Городці, Кураші й на кладовищі.', EL1)
add_note('kurash', 'Католицький довідник 1932 року пише, що муровану каплицю в Кураші збудували 1815 року коштом Ігнатія Кашовського; вона належала до парафії в Бережниці.', EL1)
add_note('veliun', 'Книга 1933 року про колишні католицькі й уніатські храми Луцької дієцезії пише, що теперішню церкву у Велюні збудовано 1907 року. Попередню, тоді уніатську, звели 1778 року; акт її заснування граф Антоній Броель-Плятер підписав 11 серпня 1778 року.', KOS)
add_note('vysotsk', 'Книга 1933 року про колишні католицькі й уніатські храми Луцької дієцезії пише, що теперішню церкву у Висоцьку збудовано 1877 року, а попередню, уніатську, — 1639 року коштом княгині Регіни Соломерецької та її сина Яна Владислава. Там же сказано, що в 1668–1773 роках у Висоцьку була місія єзуїтів.', KOS9)
# ─── Довідники й урядові вісники: лікарі, пошта, залізниця, фірми, учителі (Polona, 16.12.2026, прохід press3) ───
def gnote(pid, t, s, u):
    assert pid in PL, pid
    GUIDE.setdefault(pid, []).append({'t': t, 's': s, 'u': u})
SPIS31 = 'Urzędowy spis lekarzy, lekarzy-dentystów, farmaceutów oraz aptek (1931)'
EL23 = ('Elenchus … Dioecesium Luceoriensis et Żytomiriensis, 1923', polona('8465777a-c606-479b-b885-e6d536dac1b1', 42))
KUR27 = ('Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Poleskiego, 1.11.1927', 'd6cfcd40-5499-4266-8b3e-ff2b8ed929f6')
KUR28 = ('Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Poleskiego, 1.11.1928', '528da1ee-5486-425a-a51f-80e71d20595b')
KUR31 = ('Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Poleskiego, лютий 1931', 'ceedbb82-6dc4-4f65-ab9f-c128e8ddb5ba')
KI33 = ('Kalendarz Informacyjny na Rok 1933', polona('8eb4b65f-7384-4da1-af7d-6e9b095b78dd', 142))
gnote('dubrovytsia', 'Урядовий список лікарів, зубних лікарів, фармацевтів і аптек 1931 року називає в Дубровиці лікаря внутрішніх хвороб Міхала Маліновського (народився 1893 року, диплом 1917 року; позначений як лікар самоврядування) і зубну лікарку Суру-Лею Баренбойн. Аптека в Дубровиці значиться «нормальною», тобто не сільською; її власник — Кац, керує нею Фелікс Самуцевич.',
      SPIS31, polona('942635b7-ff31-42be-8883-2cbc6959b448', 147))
gnote('dubrovytsia', 'Торговельний реєстр Рівненського окружного суду пише, що 16 листопада 1933 року фірму «Salomon vel Zalman Kac, apteka w Dąbrowicy» перейменовано на «Spadkobiercy Załmana Kaca, apteka w Dąbrowicy»: власник помер, і аптеку від імені неповнолітньої спадкоємиці вела її опікунка.',
      'Obwieszczenia Publiczne, 10.02.1934', polona('3833a1fd-3c3d-4a97-9bae-fd736c0c056f', 3))
gnote('dubrovytsia', 'Список ветеринарних лікарів 1923 року називає другим повітовим ветеринаром Сарненського повіту, з осідком у Дубровиці, Міхала Огінського. У списку 1931 року в Дубровиці — сеймиковий ветеринар Єжи Александрович і Міхал Огінський, який тоді мав вільну практику.',
      'Spis lekarzy weterynaryjnych w Rzeczypospolitej Polskiej (1931)', polona('b2c19fe4-a13a-422d-b7f4-ee2ed7315a3e', 28))
gnote('dubrovytsia', 'Католицький довідник Луцької й Житомирської дієцезій 1923 року: у Дубровицькій парафії 895 вірних, адміністратор парафії — францисканець Жмієвський. Метричні книги парафії, за довідником, ведуться з 1707 (хрещення), 1708 (смерті) і 1709 року (шлюби); каплиці — домова у Воробині (1772) і мурована на кладовищі (1767). Довідники наступних років подають число вірних так: 1928 — 1 280, 1929 і 1930 — 948, як і 1932 року.',
      EL23[0], EL23[1])
gnote('dubrovytsia', 'Вісник Міністерства пошт і телеграфів повідомляв, що з 1 квітня 1921 року поштовий уряд у Дубровиці, підпорядкований Люблінській дирекції пошт і телеграфів, почав приймати поштові перекази. У липні 1929 року Люблінська дирекція оголосила конкурс на посаду начальника поштового уряду IV класу в Дубровиці, а 1937 року дубровицький уряд значився серед тих, що складали протести неоплачених векселів без обмеження суми.',
      'Dziennik Urzędowy Ministerstwa Poczt i Telegrafów, 26.03.1921', polona('17c245df-7623-4e2e-8730-2502c6e53f57', 5))
gnote('dubrovytsia', 'З 21 березня 1930 року в Любиковичах відкрили поштово-телеграфну агенцію, приписану до поштово-телеграфного уряду в Дубровиці.',
      'Okólnik Dyrekcji Poczt i Telegrafów w Wilnie, 29.03.1930', polona('5f8bdfd8-89c6-4510-9a50-fc3768e7e9a8', 19))
gnote('dubrovytsia', 'Залізничний щорічник 1931/32 року називає в Дубровиці дві станції. Станцією III класу на лінії Сарни — Лунінець керував Боніфацій Тричинський, з ним працювали старший асистент Юзеф Комар і практикант Зигмунт Цьолкош. Станцією I класу вузькоколійки керував Станіслав Грейнер, начальником поїзда був Станіслав Олейко. Дорожньою дільницею III класу Дубровиця завідував Пйотр Каламага, колійні майстри — Мечислав Корейво й Гжегож Кузьмішин. Тих самих начальників станцій і дільниці називає й щорічник 1930 року.',
      'Rocznik Kolejowy, т. 2 (1931/1932)', polona('a7ed43f7-ac1d-4e75-ba51-52bef4f09c67', 279))
gnote('zarichchia', 'Залізничний щорічник 1931/32 року називає в Дубровиці дві станції. Станцією III класу на лінії Сарни — Лунінець керував Боніфацій Тричинський, з ним працювали старший асистент Юзеф Комар і практикант Зигмунт Цьолкош. Станцією I класу вузькоколійки керував Станіслав Грейнер, начальником поїзда був Станіслав Олейко. Дорожньою дільницею III класу Дубровиця завідував Пйотр Каламага, колійні майстри — Мечислав Корейво й Гжегож Кузьмішин. Тих самих начальників станцій і дільниці називає й щорічник 1930 року.',
      'Rocznik Kolejowy, т. 2 (1931/1932)', polona('a7ed43f7-ac1d-4e75-ba51-52bef4f09c67', 279))
gnote('dubrovytsia', 'Довідник «Rocznik Polskiego Przemysłu i Handlu» 1938 року записує в Дубровиці такі підприємства: братів Берман — млин, крупорушку, олійню й електростанцію (вул. Широка, 2, телефон 21; у торговельному реєстрі це прізвище пишеться Барман); тартак «Heller i Szereszewski» (Ринок, 20, телефон 14); тартак «Dąbrolas» (локомобіль на 50 кінських сил, 50 робітників); паровий тартак Вітольда Броель-Плятера «Hać» у Мочулищі, яким відала Головна управа Дубровицьких дібр (телефон 16); заводи варшавських акційних товариств «Horacy Heller» і «Las Kresowy»; фабрику ящиків для фруктів «Boxexport» братів Шнайдміль і братів Кругман (заснована 1935 року, 25 робітників; при фірмі названо Саву Бляукштейна й Шимона Шойхета).',
      'Rocznik Polskiego Przemysłu i Handlu, 1938', polona('8e529de8-995b-4c52-9d8c-7f0c63b00ff6', 1070))
gnote('dubrovytsia', 'Список власників чекових рахунків Поштової ощадної каси (PKO) 1938 року називає в Дубровиці міську управу, управу гміни, Кредитовий кооперативний банк, Головну управу Дубровицьких дібр Вітольда Броель-Плятера і лікаря Міхала Маліновського (вул. 3 Травня, 64).',
      'Spis właścicieli kont czekowych w Pocztowej Kasie Oszczędności, 1938', 'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=biblioteki&ksiega=biblioteki-mbc-konta-czekowe-pko-1938&skan=978')
GUIDE['dubrovytsia'][-1]['more'] = [['Скан із міською управою', 'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=biblioteki&ksiega=biblioteki-mbc-konta-czekowe-pko-1938&skan=883'], ['Скан із банком', 'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=biblioteki&ksiega=biblioteki-mbc-konta-czekowe-pko-1938&skan=748']]
gnote('dubrovytsia', 'Восени 1938 року Спілка польських книгарів записала до реєстру пунктів продажу Юзефа Лосика в Дубровиці (Ринок, 15): продаж книжок і письмового приладдя.',
      'Przegląd Księgarski, 20.09.1938', polona('22dc942e-c0e9-475c-9161-38fe2c680386', 7))
gnote('dubrovytsia', 'Календар-довідник на 1933 рік: у Дубровиці малі торги щопонеділка й щоп’ятниці; у Сарнах — великі торги 1 і 15 числа щомісяця.', KI33[0], KI33[1])
gnote('dubrovytsia', 'Календар-довідник для державних службовців 1937 року називає в Дубровиці гродський суд — у межах Рівненського окружного й Люблінського апеляційного судів. У Рівненській судовій окрузі дубровицький гродський суд значиться вже в списку судів, який надрукував вісник Міністерства юстиції 1 квітня 1930 року.',
      'Kalendarz Informacyjny dla Urzędników Państwowych na Rok 1937', polona('bede4c34-e4ef-4e3b-b09c-8304f9e8b35b', 183))
gnote('dubrovytsia', 'Еміль Гінцбург у книжці про виробництво й вивіз деревини з Волині, яку 1935 року видала Люблінська промислово-торговельна палата, пише, що за 1928–1933 роки станція Дубровиця посідала третє місце на Волині за навантаженням деревини на експорт — після Малинська й Костополя; водночас вивіз із неї впав з 24 тисяч тонн 1928 року до 12 тисяч тонн 1933-го.',
      'E. Gincburg, Produkcja i eksport drzewny na Wołyniu (1935)', polona('44ba897f-983b-4ce9-9263-30faaefc4dee', 15))
gnote('zarichchia', 'Еміль Гінцбург у книжці про виробництво й вивіз деревини з Волині, яку 1935 року видала Люблінська промислово-торговельна палата, пише, що за 1928–1933 роки станція Дубровиця посідала третє місце на Волині за навантаженням деревини на експорт — після Малинська й Костополя; водночас вивіз із неї впав з 24 тисяч тонн 1928 року до 12 тисяч тонн 1933-го.',
      'E. Gincburg, Produkcja i eksport drzewny na Wołyniu (1935)', polona('44ba897f-983b-4ce9-9263-30faaefc4dee', 15))
gnote('dubrovytsia', 'Вісник Поліської шкільної кураторії (Сарненський повіт до 1930 року належав до Берестейської шкільної округи) повідомляв про переведення вчителів з 1 вересня 1930 року: до Дубровиці перевели Гелену Бульфанову з Кідр, Марію Новакувну зі Стариків, Яніну Цвертневічувну з Окопів, Ядвігу Сплавську із Сельця й Романа Могилу зі Століна; з Дубровиці — Льолю Кальмусувну до Бережниці та Яніну Мольську до села Сарни.',
      KUR31[0], polona(KUR31[1], 26))
gnote('berezhnytsia', 'Католицький довідник 1923 року: у Бережницькій парафії 2 120 вірних, посада пароха вакантна, парафією адміністрував Владислав Белецький; метричні книги, за довідником, ведуться з 1679 (хрещення), 1680 (шлюби) і 1719 року (смерті). Серед каплиць парафії названо й Немовичі. Довідники 1928–1930 років подають 1 300 і 1 500 вірних і пароха Владислава Манке.',
      EL23[0], EL23[1])
gnote('berezhnytsia', 'Урядовий список аптек 1931 року: у Бережниці — сільська аптека, власник Й. Стружикевич, керує нею Рухля Полішук-Горошите.', SPIS31, polona('942635b7-ff31-42be-8883-2cbc6959b448', 455))
gnote('berezhnytsia', 'Календар-довідник на 1933 рік: у Бережниці малі торги 15 лютого, 21 березня, 6 і 22 травня, 12 липня, 21 вересня і 19 грудня.', KI33[0], KI33[1])
gnote('berezhnytsia', 'З 1 вересня 1930 року до Бережниці перевели з Дубровиці вчительку Льолю Кальмусувну, а бережницьку вчительку Анну Рейбакозувну — до Віленської шкільної округи.', KUR31[0], polona(KUR31[1], 26))
gnote('berezhnytsia', 'На початку 1930 року вісник Поліської шкільної кураторії надрукував статтю Анджея Швая з Бережниці про шкільні бібліотеки й читальні.',
      'Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Poleskiego, 1.02.1930', polona('78627871-e337-43f4-a27b-da78e4fc8c57', 27))
gnote('vysotsk', 'Урядовий список аптек 1931 року: у Висоцьку Столінського повіту — сільська аптека Шльоми Фрейзберга (у торговельному реєстрі — Szołom Frejdberg).', SPIS31, polona('942635b7-ff31-42be-8883-2cbc6959b448', 456))
gnote('vysotsk', 'З 1 вересня 1927 року вчителькою п’ятикласової публічної загальної школи у Висоцьку призначено Гелену Татарувну.', KUR27[0], polona(KUR27[1], 112))
gnote('vorobyn', 'Католицький довідник 1923 року називає у Воробині домову каплицю 1772 року; вона належала до Дубровицької парафії.', EL23[0], EL23[1])
gnote('selets', 'З 1 вересня 1927 року вчителькою двокласової публічної загальної школи в Сельці призначено Ядвігу Скутувну.', KUR27[0], polona(KUR27[1], 112))
gnote('selets', 'З 1 вересня 1930 року Ядвігу Сплавську перевели із Сельця до Дубровиці, а Марію Глазовську — з Кисоричів до Сельця.', KUR31[0], polona(KUR31[1], 26))
gnote('kolky', 'З 1 вересня 1927 року вчителькою двокласової публічної загальної школи в Колках призначено Марію Паздрувну.', KUR27[0], polona(KUR27[1], 111))
gnote('kolky', 'З 1 вересня 1928 року вчителем трикласової загальної школи в Колках призначено Зенона Голембйовського.', KUR28[0], polona(KUR28[1], 63))
gnote('kolky', 'З 1 вересня 1930 року Марію Паздрувну на її прохання перевели з Колок до Залужжя, Леопольда Гетлера — з Колок до Седлища, а Мечиславу Ясінську — із Сошників до Колок.', KUR31[0], polona(KUR31[1], 26))
gnote('zaluzhzhia', 'З 1 вересня 1930 року вчителя загальної школи в Залужжі Віктора Стефанського перевели на його прохання до Антонівки, а до Залужжя — Марію Паздрувну з Колок.', KUR31[0], polona(KUR31[1], 27))
gnote('sokhy', 'З 1 вересня 1927 року вчителькою однокласової публічної загальної школи в Сохах призначено Клементину Ковальську.', KUR27[0], polona(KUR27[1], 111))
gnote('hrani', 'З 16 вересня 1927 року вчителем однокласової публічної загальної школи в Гранях призначено Максимільяна Конколя.', KUR27[0], polona(KUR27[1], 112))
gnote('udrytsk', 'З 1 вересня 1927 року вчителькою двокласової публічної загальної школи в Удрицьку призначено Юзефу Шпондрувну.', KUR27[0], polona(KUR27[1], 113))
gnote('horodyshche', 'З 1 вересня 1927 року вчителькою однокласової публічної загальної школи в Городищі призначено Анну Ліпську.', KUR27[0], polona(KUR27[1], 113))
gnote('berezhky', 'З 1 вересня 1928 року вчителем двокласової загальної школи в Бережках призначено Юзефа Якубця.', KUR28[0], polona(KUR28[1], 62))
gnote('berezhky', 'Юзефа Якубця, вчителя загальної школи в Бережках, з 31 грудня 1928 року звільнено на його власне прохання.', 'Dziennik Urzędowy Kuratorjum Okręgu Szkolnego Poleskiego, 25.03.1929', polona('b478ea7a-ea95-4131-b865-0ad820e41477', 29))
gnote('orvianytsia', 'З 1 вересня 1928 року вчителькою трикласової загальної школи в Орв’яниці призначено Анну Луб’янку.', KUR28[0], polona(KUR28[1], 62))
gnote('berestia', 'З 1 вересня 1928 року вчителькою трикласової загальної школи в Бересті призначено Катажину Дзенцкувну.', KUR28[0], polona(KUR28[1], 62))
gnote('bile', 'З 1 вересня 1928 року вчителькою чотирикласової загальної школи в Білому призначено Марію Новакувну.', KUR28[0], polona(KUR28[1], 63))
gnote('bile', 'З 1 вересня 1930 року вчителя загальної школи в Білому Міколая Ободовського перевели на його прохання до Століна.', KUR31[0], polona(KUR31[1], 27))
gnote('zolote', 'З 1 вересня 1928 року вчителькою двокласової загальної школи в Золотому призначено Зофію Сталянку.', KUR28[0], polona(KUR28[1], 64))
gnote('budymlia', 'З 1 вересня 1928 року вчителькою однокласової загальної школи в Будимлі призначено Ольгу Ступніцьку.', KUR28[0], polona(KUR28[1], 64))
gnote('liutynsk', 'З 1 вересня 1930 року вчительку загальної школи в Лютинську Яніну Шокалську перевели на її прохання до Видибора.', KUR31[0], polona(KUR31[1], 27))
gnote('pratsiuky', 'Польська шкільна матиця (Polska Macierz Szkolna) утримувала в Працюках Дубровицької гміни загальну школу; у виданні 1938 року записано, що в ній навчалися 38 дітей — 13 хлопців і 25 дівчат.',
      'Polska Macierz Szkolna na Wołyniu (Równe, 1938)', polona('c4d70ac3-758b-46ce-8215-24efe29ddaca', 33))

# ─── Єврейська преса польською мовою на Polona й довідники єврейських організацій (прохід deep-jewish, 16.12.2026; див. dzherela.md) ───
EVENTS += [
    {'d': '1924-12', 'p': ['dubrovytsia'], 't': 'Представник «Тарбуту» в Дубровиці',
     'x': 'Варшавська газета «Nasz Przegląd» 14 грудня 1924 року надрукувала звіт товариства «Тарбут», яке утримувало єврейські школи з навчанням івритом. Товариство пише, що того року втратило допомогу з Америки й запровадило внески батьків, відділів і членів; у зв’язку з цим і «з педагогічною метою» його представники об’їхали провінцію. Сарни, Дубровицю й Луцьк відвідав Розенгек. Що саме «Тарбут» мав тоді в Дубровиці, звіт не пише.',
     's': 'Nasz Przegląd, 14.12.1924', 'u': polona('745c6ebe-2794-4b96-9849-707fc146889a', 4)},
    {'d': '1926-02', 'p': ['dubrovytsia'], 't': 'Купці: американський кредит і податок з обороту',
     'x': '«Nasz Przegląd» 8 лютого 1926 року писав, що Централя Союзу купців розіслала відділам обіжник про брак дешевого кредиту для єврейських купців і ремісників і запропонувала послати до Америки господарську делегацію по позику. Серед міст, де члени купецьких союзів на загальних зборах підтримали цю думку, газета називає Дубровицю, Сарни й Столін. 5 червня 1926 року та сама газета повідомила, що Централя надіслала до Міністерства скарбу й скарбових палат меморіали про завищений податок з обороту за друге півріччя 1925 року: за списками найбільш скривджених платників він був у кілька, а то й у кільканадцять разів вищий, ніж за перше півріччя. Серед міст, яких стосувалися меморіали, — Дубровиця й Сарни.',
     's': 'Nasz Przegląd, 8.02.1926', 'u': polona('1fbc49e3-60e0-4e06-9f42-1fa1b591538b', 1),
     'more': [['Nasz Przegląd, 5.06.1926', polona('5f1d9808-d421-47ab-9426-99c27240fa27', 4)]]},
    {'d': '1929-10-01', 'p': ['dubrovytsia'], 't': 'Група «Хехалуцу»: 78 осіб',
     'x': 'Брошура про сіоністську організацію «Хехалуц-Піонер», яка готувала молодь до фізичної праці й виїзду до Палестини (Варшава, 1930), подає статистику на 1 жовтня 1929 року. Серед груп, «постійно зайнятих на різних роботах», названо Дубровицю — 78 осіб. Більші групи були лише в Клесові (220, кам’яноломні), Івацевичах (91) і Лосицях (80); усього таких груп у Польщі — 1 022 особи. Яку роботу мала дубровицька група, брошура не пише.',
     's': 'Zarys rozwoju organizacji „Hechaluc-Pionier” w Polsce (1930)', 'u': polona('3ed31985-e968-4878-824d-31fa90a139b6', 19)},
    {'d': '1930-07', 'p': ['dubrovytsia'], 't': 'ТОЗ просить ліс для дитячої колонії',
     'x': '«Nasz Przegląd» 20 липня 1930 року передав повідомлення дубровицького відділу ТОЗ — Товариства охорони здоров’я єврейського населення. Відділ хотів улаштувати літню колонію для бідних дітей-школярів за містом, біля лісів графа Плятера, і довго просив дозволу на перебування дітей у лісі. Коли граф повернувся з-за кордону, до нього пішла делегація відділу. Газета пише, що граф відповів: «Усі євреї — комуністи, я не хочу обдаровувати єврейських дітей жодними благодіяннями». Чим скінчилася справа, газета не повідомляє.',
     's': 'Nasz Przegląd, 20.07.1930', 'u': polona('82d4f4d5-08fa-450f-8523-d689c6013502', 11)},
    {'d': '1931-07-28', 'p': ['vysotsk', 'liudyn'], 't': 'Град у гміні Висоцьк',
     'x': 'Львівська «Chwila» надрукувала депешу Польської телеграфної агенції з Бреста від 29 липня 1931 року: напередодні пополудні над частиною Столінського повіту пройшла гроза з градом. Найбільше постраждала гміна Висоцьк — град повністю знищив близько 600 гектарів посівів на суму близько 100 тисяч злотих, вихор пошкодив багато будинків і зривав дахи. Далі негода пройшла над Давид-Городком, Березовом, Руднею й Людинем; у повіті знищено 2 тисячі гектарів посівів, загальні збитки перевищили 200 тисяч злотих.',
     's': 'Chwila, 31.07.1931', 'u': polona('32a1f558-19b8-4a60-a026-297db4d5a379', 7)},
    {'d': '1932-08-05', 'p': ['dubrovytsia'], 't': 'Комітет поселення єврейських родин на землях маєтку',
     'x': 'Варшавська газета мовою їдиш «Hajntige Najes» (пообідній випуск «Гайнту») 5 серпня 1932 року на першій сторінці повідомила, що на Волині створився комітет, який береться поселяти євреїв на землі: Л. Ангштейн, Беньямін Шварцтух, Єшая Біндер, Шломо Бравер «та інші». Газета пише, що для цього беруть близько 8 тисяч моргів (приблизно 4,5 тисячі гектарів) з маєтків графа Плятера, де можна поселити близько тисячі родин; що земля лежить між Горинню і Случчю, через неї проходить вузькоколійка, а поблизу є тартаки й цегельні. Очолює справу, пише газета, «відомий польський колонізатор інженер Багінський», який узявся також влаштувати дозвіл у земельному управлінні. Адреса комітету — Шломо Бравер у Дубровиці. Наступного ранку те саме коротко переказала польськомовна «5-ta Rano» з посиланням на «одну з пообідніх газет» (Бравера вона називає Соломоном, адресу — «Dąbrowiec»). Беньямін Шварцтух — імовірно, той самий, що в 1934–1938 роках був міським радним Дубровиці й директором банку; хто такі Ангштейн, Біндер, Бравер та інженер Багінський, наявні джерела не кажуть. Маєток тоді мав борги: на 20 листопада 1932 року комірник Сарненського суду призначив на станції Дубровиця торги 6 тисяч дубових шпал вузькоколійки, що належали Вітольдові Броель-Плятеру. Чи дійшло до купівлі землі й поселення, невідомо: інших повідомлень про цей задум у переглянутих газетах не знайдено.',
     's': 'Hajntige Najes, 5.08.1932', 'u': polona('5c4c8cb0-3b49-4512-bed3-dfe6ca592dde', 0),
     'more': [['5-ta Rano, 6.08.1932', polona('b1a20b5b-a70e-4fe4-a27b-d806064504f9', 2)], ['Przegląd Wołyński, 20.11.1932 (торги шпал)', polona('76877484-eefa-4297-a8e5-bb36e4f88a04', 5)]]},
    {'d': '1935-06-02', 'p': ['dubrovytsia'], 't': 'Сіоністи-ревізіоністи',
     'x': 'Краківський тижневик ревізіоністів-сіоністів «Trybuna Narodowa» 14 червня 1935 року надрукував підсумки плебісциту, який рух Володимира Жаботинського провів 2 червня серед своїх прихильників (газета називає його перемогою «ідеї Єврейської держави»). У «Dąbrowice Woł.» проголосували 105 осіб: 102 — «так», 3 — «ні». 13 серпня 1937 року газета повідомила, що Централя фонду «Керен Тель-Хай» висилає до Дубровиці 20 скарбничок для пожертв (до Сарн — 40, до Костополя — 20). 20 січня 1939 року вона писала, що під час грошової збірки «Аф-аль-пі» член керівництва «Nordia» магістр Штрайгольд відвідає «Dąbrowice k. Sarn» 18 січня, а потім Давид-Городок і Маневичі.',
     's': 'Trybuna Narodowa, 14.06.1935', 'u': polona('34f9c9f2-3882-4550-ae9e-a06f7f4366da', 5),
     'more': [['Trybuna Narodowa, 13.08.1937', polona('81c83624-0bf3-4e08-8db4-6563a6c3aada', 7)], ['Trybuna Narodowa, 20.01.1939', polona('81c0aab9-777f-45f6-8675-dfc9ad61f074', 7)]]},
    {'d': '1936-11', 'p': ['dubrovytsia'], 't': 'Клуб «Маккабі»',
     'x': 'У звіті Центрального комітету союзу єврейських гімнастичних і спортивних товариств «Маккабі» в Польщі, надрукованому в місячнику «Hamakabi» в листопаді 1936 року, серед п’ятнадцяти клубів, прийнятих до союзу після попереднього з’їзду, названо «Makabi — Dąbrowica» (повіту не вказано). Звіт називає це успіхом «у часи такого тяжкого економічного становища євреїв».',
     's': 'Hamakabi, листопад 1936', 'u': polona('4de5e4b0-520d-4f8b-986a-9ce766fee1f2', 3)},
    {'d': '1938-10', 'p': ['vysotsk'], 't': 'Пожежа й синагога у Висоцьку',
     'x': '«Nasz Przegląd» 9 жовтня 1938 року надрукував повідомлення агенції DAP «Великий пожар у Висоцьку. Згоріла одна з найстаріших синагог у Польщі». У центрі містечка з невідомої причини спалахнула пожежа; газета пише, що паніка була тим більша, що незадовго перед тим значну частину містечка вже спустошила пожежа. Згоріло 9 житлових будинків з майном і синагога, що стояла поруч; газета називає її однією з найстаріших синагог у Польщі. Сувої Тори з палаючої синагоги врятували. Повіту в повідомленні не вказано, але, наскільки відомо, містечком з такою назвою був лише Висоцьк над Горинню.',
     's': 'Nasz Przegląd, 9.10.1938', 'u': polona('07ce2cc7-d0b1-40cf-9e83-1c086f2e0c4b', 7)},
]
_OPIEKA = ('Opieka nad macierzyństwem, dziećmi i młodzieżą w Rzeczypospolitej Polskiej (1928)', polona('be077562-6495-4efd-97f3-5aff4ec67584', 208))
gnote('dubrovytsia', 'Довідник про опіку над матерями, дітьми й молоддю в Польщі (1928) називає в Сарненському повіті, крім притулку для дівчат у Воробині, Дім єврейських сиріт у Дубровиці. Його утримувало Товариство опіки над єврейськими сиротами: закрита опіка, хлопці й дівчата разом, сироти й напівсироти; на той час там жило 15 дітей.', *_OPIEKA)
gnote('dubrovytsia', 'Перелік спілок Союзу єврейських кооперативних товариств у Польщі на 15 жовтня 1928 року називає в Дубровиці кредитну спілку (Spółdzielnia Kredytowa); у переліку 1931 року (спілки з рахунками в розрахунковому відділі «Wuer» при Банку для кооперативів) у Дубровиці значиться «Bank Spółdzielczo-Kredytowy».',
      'Wykaz spółdzielni należących do Związku Żydowskich Towarzystw Spółdzielczych w Polsce (1928)', polona('455ffc32-6095-40a4-9cae-790b0808b2de', 12))
gnote('dubrovytsia', 'Довідник кореспондентів торговельної інформації 1937 року називає в Дубровиці два кооперативні банки: «Bank dla Kupców i Przemysłowców» і «Bank Spółdzielczy Kredytowy» (провулок Поштовий, 5).',
      'Spis korespondentów informatorów handlowych (1937)', polona('21bbc35d-5a59-4a7c-b587-5535181cebbb', 29))
_UBOJ = 'Oświadczenie duchowieństwa żydowskiego w Polsce w sprawie uboju rytualnego (1936)'
gnote('dubrovytsia', 'Під заявою єврейського духовенства Польщі у справі ритуального забою (1936) — протестом рабинів проти обмеження шхіти — серед рабинів підписався рабин Дубровиці Й. Зальцман (у списку «Dąbrowica-Woł. — Zalcman J.»).', _UBOJ, polona('6b2aad67-8f9a-484b-8491-bef44d344c7a', 15))
gnote('berezhnytsia', 'Під заявою єврейського духовенства Польщі у справі ритуального забою (1936) підписався рабин Бережниці Р. Л. Бакунь («Bereźnica — Bakuń R. L.»).', _UBOJ, polona('6b2aad67-8f9a-484b-8491-bef44d344c7a', 11))
gnote('vysotsk', 'Під заявою єврейського духовенства Польщі у справі ритуального забою (1936) підписався рабин Висоцька О. Абельсон («Wysock pow. Stoliń. — Abelson O.»).', _UBOJ, polona('6b2aad67-8f9a-484b-8491-bef44d344c7a', 42))

# ─── Рішення власника 16.12.2026: кримінальні й приватні повідомлення єврейської та іншої преси (прохід deep-jewish2; див. dzherela.md) ───
EVENTS += [
    {'d': '1926-02', 'p': ['dubrovytsia'], 't': 'Заручини Естери Матусівни',
     'x': 'Львівська «Chwila» 6 лютого 1926 року надрукувала родинне оголошення: студентка фармації Естера Матусівна з Дубровиці й магістр фармації Юзеф Маргуліс з Тернополя заручилися в місяці шват 5686 року (січень — лютий 1926). Аптекарський календар на 1924 рік називає власником дубровицької аптеки Мендля Матусова; чи була Естера його родичкою, оголошення не пише.',
     's': 'Chwila, 6.02.1926', 'u': polona('0b09ca72-b3e4-499d-aa36-374e676dc03f', 11)},
    {'d': '1926-07', 'p': ['dubrovytsia'], 't': 'Фірма «J. Bajf» не платить за векселями',
     'x': '«Nasz Przegląd» 14 липня 1926 року передав повідомлення Союзу купців міста Лодзі про фірми, які не платять за власними векселями; серед них — «J. Bajf» (прізвище на скані прочитується непевно) у Дубровиці. Повіту газета не вказує.',
     's': 'Nasz Przegląd, 14.07.1926', 'u': polona('7f43f140-15c2-4538-b2fa-4f1b20d227ce', 7)},
    {'d': '1927-06-14', 'p': ['dubrovytsia'], 't': 'Помер Якуб Манель',
     'x': '«Nasz Przegląd» 14 червня 1927 року надрукував некролог: Якуб Манель «з Дубровиці» помер у Варшаві, проживши 56 років; похорон — з помешкання його сина на вулиці Німцевича. 19 червня в тій самій газеті синові покійного Мечиславові Манелю й родині висловили співчуття «Бернарди Млинарські, Дубровиця».',
     's': 'Nasz Przegląd, 14.06.1927', 'u': polona('5bbfe5b5-7597-4ebd-ae19-211e4464cc05', 8),
     'more': [['Nasz Przegląd, 19.06.1927', polona('d05f673e-49e7-492c-9fa8-e535a915f5bf', 11)]]},
    {'d': '1929-03-07', 'p': ['dubrovytsia'], 't': 'Помер Іцхок Клес, працівник лісових фірм',
     'x': '«Nasz Przegląd» 10 березня 1929 року надрукував оголошення: 7 березня помер Іцхок Клес «з Дубровиці», багаторічний працівник фірм «Horacy Heller i S. Szereszewski» і «Helscha»; родині співчували керівники й працівники фірм.',
     's': 'Nasz Przegląd, 10.03.1929', 'u': polona('3464952d-0cf7-49fe-9611-86b1fb8d2c97', 15)},
    {'d': '1934-04-20', 'p': ['dubrovytsia'], 't': 'Процес про переправу людей до СРСР',
     'x': 'Окружний суд у Рівному в квітні 1934 року розглянув справу десяти обвинувачених у нелегальному переведенні людей через польсько-радянський кордон. Варшавська газета «ABC» 20 квітня 1934 року пише, що серед них були Сруль Фішбейн з Дубровиці та Спиридон Кузьмич і Онисим Дубенець («Dzień Dobry» пише «Dubowcow»), «мешканці містечка Дубровиця». Обвинувальний акт закидав Фішбейнові й Міхелеві Гендельманові з Рокитного, що від весни 1932 до лютого 1933 року вони створили й очолювали групу, яка переводила людей до СРСР на відтинках Сарненського й Столінського повітів; у Варшаві охочих вербували Гольдапелі й Штросберг, переправа коштувала близько 300 злотих з особи. Газета пише, що обвинувачені загалом визнали вину. Вирок: Гендельман — 4 роки й 1 000 злотих штрафу, Фішбейн — 3 роки й 1 000 злотих, Кузьмич — 1 рік і 100 злотих, Дубенець — 10 місяців ув’язнення; інші — від року до трьох.',
     's': 'ABC, 20.04.1934', 'u': polona('2eefad41-92ea-43fc-9751-28d598698abc', 0),
     'more': [['Dzień Dobry, 21.04.1934', polona('3fecbe7f-f1a4-4dee-998e-1186003dc0fb', 2)]]},
    {'d': '1934-07-13', 'p': ['dubrovytsia'], 't': 'Підроблені ощадні книжки на пошті',
     'x': 'Львівська «Chwila» 15 липня 1934 року повідомила, що в Ковелі заарештували 25-річного студента Львівського університету Францішека Тимкевича з Ольшанки Самбірського повіту. Газета пише, що за підробленими книжками Поштової ощадної каси він знімав гроші в поштових установах Ковельського повіту й Львова, а в поштових урядах у Сарнах і Дубровиці — разом 300 злотих на підроблене ім’я Вацлава Ягелли.',
     's': 'Chwila, 15.07.1934', 'u': polona('e7a60375-3f31-43f6-8971-9f610c5af290', 17)},
    {'d': '1937-12-05', 'p': ['tryputnia', 'dubrovytsia'], 't': 'Суд у справі маєтку Трипутня',
     'x': '«Chwila» 6 грудня 1937 року описала процес в окружному суді в Рівному (розгляд почався на виїзній сесії в Сарнах) про зловживання в маєтку Трипутня площею 900 десятин, що належав князеві Леонідові де Леслі. Обвинувальний акт закидав адміністраторові Олександрові Куроченському, судовому опікунові Міхалові Парчевському й лісоторговцеві Шиї-Боруху Кушніру, що вони спустошили маєток: 1927 року Куроченський продав 220 га землі по 55 злотих за гектар, 1928-го — 360 га лісу Кушнірові, а потім дозволяв незаконні рубки. 1929 року на прохання Куроченського гродський суд у Дубровиці призначив опікуном маєтку Парчевського, який дав Куроченському нове доручення. Справа почалася 1932 року зі скарги Парчевського на Куроченського. Суд засудив Куроченського на 3 роки (за амністією — півтора року), Парчевського й Кушніра виправдав.',
     's': 'Chwila, 6.12.1937', 'u': polona('9f81fd8e-d529-4592-8778-540e749762f7', 5)},
    {'d': '1938-09-12', 'p': ['dubrovytsia'], 't': 'Процес 24 мешканців Сарн, Дубровиці й Рафалівки',
     'x': '12 вересня 1938 року в окружному суді в Рівному почався процес 24 мешканців Сарн, Дубровиці й Рафалівки, обвинувачених у комуністичній діяльності. «Chwila» пише, що за обвинувальним актом вони мали створити «райком» КПЗУ в Рафалівці, поширювати нелегальну літературу, агітувати проти сплати податків і влаштовувати демонстрації; головним організатором обвинувачення вважало реемігранта з Аргентини Миколу Бабіка. Хто з обвинувачених був з Дубровиці, газети не пишуть. 15 вересня оголосили вирок: «Chwila» повідомила, що 18 обвинувачених засуджено на 2–12 років, шістьох виправдано; «5-ta Rano» з посиланням на агенцію DAP пише про 12 років для трьох, 8 — для Бабіка й Гілеля Лейзеровича і по 5 років для решти.',
     's': 'Chwila, 13.09.1938', 'u': polona('98a0ad4a-ccae-4b37-b9eb-060c9353a224', 5),
     'more': [['Chwila, 18.09.1938', polona('c2b25183-c7de-49dd-9037-b9a54861b68f', 7)], ['5-ta Rano, 25.09.1938', polona('1ef63ca5-dd3b-417a-85cb-73bc9f053e1c', 3)]]},
    {'d': '1939-01-06', 'p': ['dubrovytsia'], 't': 'Загибель колійника на перегоні Сарни — Дубровиця',
     'x': '«Kurjer Wileński» 13 січня 1939 року повідомив, що 6 січня на лінії Сарни — Дубровиця товарний потяг № 2472 переїхав тимчасового працівника ПКП Даміана Зубовича, який виконував обов’язки обхідника; його повезли паровозом з Дубровиці до Сарн, але дорогою він помер. «Chwila» 24 січня 1939 року пише, що 41-річний колійник Деміан Зубович потрапив під товарний потяг під час службового обходу.',
     's': 'Chwila, 24.01.1939', 'u': polona('54590ad4-e549-4178-b5af-9a6d869e8b21', 9),
     'more': [['Kurjer Wileński, 13.01.1939 (архів преси)', 'presa.html?id=1939-01-13-kurjer-wilenski-zubovych-potiah']]},
]

# ─── Розірвані, спотворені й відмінкові форми назви на Polona (16.12.2026, прохід deep-split) ───
EVENTS += [
    {'d': '1924-05-22', 'p': ['dubrovytsia'], 't': 'Акційне товариство «Dąbrowickie Zakłady Przemysłowo-Leśne»',
     'x': '«Monitor Polski» 22 травня 1924 року надрукував статут акційного товариства «Dąbrowickie Zakłady Przemysłowo-Leśne»; серед засновників названо Соломона Шерешевського. Варшавська «Rzeczpospolita» 3 червня 1924 року повідомила, що влада затвердила статут: осідок товариства — Варшава, основний капітал — 100 тисяч злотих. Чим саме товариство займалося в Дубровиці, газета не пише.',
     's': 'Rzeczpospolita, 3.06.1924', 'u': polona('607cbcd1-f893-4e42-9a31-d86a939e7779', 3),
     'more': [['Monitor Polski, 22.05.1924', polona('792bbfd2-41ec-4101-bb5b-ccf35d93dcc0', 6)]]},
    {'d': '1925-07', 'p': ['dubrovytsia'], 't': '«Музей лісівництва» на виставці в Бресті',
     'x': '«Kurjer Warszawski» 6 липня 1925 року писав про сільськогосподарсько-промислову виставку в Бресті, яка вже відбулася разом із з’їздом рільників. Серед експонентів газета назвала управу маєтків графа Плятера з Дубровиці: вона показала «музей лісівництва».',
     's': 'Kurjer Warszawski, 6.07.1925 (вечірній випуск)', 'u': polona('5649caf7-aa0a-46d8-a9f4-c5c174a5668c', 13)},
    {'d': '1929-01-16', 'p': ['dubrovytsia'], 't': 'Відділ спілки будівельних робітників',
     'x': 'Часопис Спілки будівельних робітників у Польщі «Robotnik Budowlany» 1 лютого 1929 року повідомив, що 16 січня в Дубровиці відбулися загальні збори місцевого відділу спілки. Головою правління обрали Александера Бернацького; обрали також заступника, секретаря, скарбника й ревізійну комісію.',
     's': 'Robotnik Budowlany, 1.02.1929', 'u': polona('47f564d8-112c-4f6a-aff0-910953b71417', 6)},
    {'d': '1930-09-04', 'p': ['zolote'], 't': 'Суперечка про толоку дійшла до Верховного суду',
     'x': 'У листопаді 1928 року представник власника Дубровицьких маєтків подав до мирового суду в Білій скаргу на шістьох мешканців Золотого: вони пасли худобу в лісі маєтку. Мировий суд оштрафував кожного на 25 злотих. Пінський окружний суд 3 березня 1930 року вирок скасував: за актом наділення селяни Золотого мали право толоки — випасу худоби на дворових землях після збору врожаю. Верховний суд 4 вересня 1930 року скасував вирок окружного суду: право толоки, пояснив він, не поширюється на луки, скошені вперше, коли з них ще чекають другого покосу (отави).',
     's': 'Zbiór Orzeczeń Sądu Najwyższego. Izba Karna, 1931, z. 5, poz. 145', 'u': polona('83a51346-1467-4668-9768-a1c58598c685', 25),
     'more': [['Там само, с. 347', polona('83a51346-1467-4668-9768-a1c58598c685', 26)]]},
    {'d': '1930-11-14', 'p': ['dubrovytsia', 'zarichchia'], 't': 'Арешти на станції перед виборами до Сейму',
     'x': 'Газета ППС «Robotnik» 16 листопада 1930 року, у день виборів до Сейму, повідомила з Сарн, що 14 листопада на станції Дубровиця в поїзді з Пінська заарештували двох жінок, яких газета називає товаришками: вони везли посвідчення для мужів довіри (представників виборчого списку у виборчих комісіях) Сарненського повіту. Газета пише, що заарештували також ще двох товаришів.',
     's': 'Robotnik, 16.11.1930', 'u': polona('91b09135-367b-4f11-b37a-ba2e890467d7', 2)},
    {'d': '1934-01', 'p': ['zamorochennia'], 't': 'Комасація земель у Замороченні',
     'x': 'Поліський окружний земельний уряд у Бресті в січні 1934 року оголосив, що в Замороченні (гміна Висоцьк, Столінський повіт) завершено комасацію (scalenie): 1 138,6 га, з них 621,2 га указних селянських земель, 494,9 га, записаних в іпотечній книзі маєтку «Dobra Ziemskie Dąbrowice vel Dąbrowica», і 22,5 га інших. План новоутворених колоній 1933 року склав присяжний землемір Стефан Лавринович. В оголошенні перелічено власників колоній; найчастіше серед них трапляється прізвище Грицюк.',
     's': 'Obwieszczenia Publiczne, 27.01.1934', 'u': polona('13089086-99bf-41fa-bd29-7fa82f7efd32', 48)},
    {'d': '1936-03-21', 'p': ['dubrovytsia'], 't': 'Процедура врегулювання міських боргів',
     'x': 'Комісія з економії та врегулювання боргів самоврядувань при Волинському воєводському уряді 21 березня 1936 року постановила почати процедуру врегулювання боргів (postępowanie oddłużeniowe) міських гмін Берестечко, Дубровиця, Горохів, Корець, Любомль, Острог, Радивилів і Здолбунів, а також кількох сільських гмін; із Сарненського повіту — Кисоричі, Клесів, Любиковичі, Немовичі й Володимирець.',
     's': 'Monitor Polski, 26.03.1936', 'u': polona('ff50c3e9-355c-49bb-beca-1ce258e7d601', 6)},
    {'d': '1939-02-24', 'p': ['dubrovytsia'], 't': 'Герб міста',
     'x': 'Розпорядженням міністра внутрішніх справ від 24 лютого 1939 року, погодженим із міністром віросповідань і освіти, місту Дубровиці надано герб. Опис у розпорядженні: щит розтятий; у правому червоному полі — гіпокентавр (людський тулуб природного кольору, кінське тіло, драконячий хвіст, золоті лук і стріла); у лівому золотому полі — три чорні смуги, через них навскіс уліво червона стрічка. Один примірник зображення герба мав зберігатися в міському управлінні Дубровиці, другий — у Міністерстві внутрішніх справ. Розпорядження підписав міністр внутрішніх справ Славой-Складковський; його надрукував «Monitor Polski» 8 березня 1939 року.',
     's': 'Monitor Polski, 8.03.1939', 'u': polona('3d8c5d68-385c-4938-871f-fcf25680188f', 0),
     'more': [['Архів преси', 'presa.html?id=1939-03-08-monitor-polski-herb-mista']]},
]
gnote('dubrovytsia', 'Розпорядження міністра юстиції від 5 липня 1923 року утворило II слідчий район Сарненського повіту з осідком у Дубровиці: місто Дубровиця й гміни Бережниця, Дубровиця та Любиковичі. Розпорядження діяло з 1 вересня 1923 року.',
      'Monitor Polski, 23.07.1923', polona('d7df2b70-75c6-4123-bd77-17f440a2154b', 1))
gnote('dubrovytsia', '«Monitor Polski» 1 квітня 1927 року називає Брунона Задерновського слідчим суддею II району Сарненського повіту з осідком у Дубровиці; 11 грудня 1929 року той самий вісник повідомив, що Задерновського призначено суддею Рівненського окружного суду.',
      'Monitor Polski, 1.04.1927', polona('2861d2a5-f9a2-4c39-9194-caed326c97f8', 3))
gnote('berezhnytsia', '«Monitor Polski» 18 червня 1923 року оголосив розпорядження, яким гміну Бережниця віднесено до мирового суду в Дубровиці; мировий суд у Бережниці скасовано.',
      'Monitor Polski, 18.06.1923', polona('72d4d381-97b2-4d4c-a77b-06c085940843', 1))
gnote('dubrovytsia', 'Вісник Польської автокефальної православної церкви 30 квітня 1928 року в переліку нагороджених називає священника церкви святого Миколая в Дубровиці Всеволода Гвоздиковського: його нагородили скуфією.',
      'Wiadomości Św. Polskiego Autokefalicznego Kościoła Prawosławnego, 30.04.1928', polona('bfc315a3-3d13-4b82-93c7-770737a8b25d', 4))
gnote('dubrovytsia', 'Видання «Lasy i leśnictwo w Polsce» (т. 1, 1928) серед найбільших приватних лісів Волинського Полісся називає дубровицькі ліси графа Плятера — 27 800 га (ліси Давид-Городоцької ординації — понад 130 000 га, Степанські — 37 000 га, маєтку Березне — 38 000 га).',
      'Lasy i leśnictwo w Polsce, т. 1 (1928)', polona('115a0069-7715-4862-86d3-832427a56b52', 654))
gnote('dubrovytsia', 'Віленське «Słowo» у 1929–1932 роках серед місць продажу газети називало в Дубровиці книгарню К. Малиновського.',
      'Słowo (Вільно), 4.09.1929', polona('1629581e-0282-4ca0-b4e8-c7f1d8bea78f', 0))
gnote('dubrovytsia', 'Часопис алумнів Луцької духовної семінарії «Charitas» 1933 року описав мандрівку семінаристів: 20 червня 1932 року вони приїхали з Костополя до Дубровиці. Парох Жмієвський водив їх костелом і містом і показував цінні образи, серед них образи Гюбля XVIII століття.',
      'Charitas, 1933, № 2/3', polona('304fa472-a99f-4156-af1b-8ef78d7e0008', 22))


# ─── Прохід volyn-runs (16.12.2026): повний річник тижневика «Wołyń» (Луцьк, 1933–1939, CRISPA), прочитано всі 338 номерів; див. dzherela.md ───
def ev_add(title, x_add, more, places=()):
    for e in EVENTS:
        if e['t'] == title:
            if x_add: e['x'] = e['x'].rstrip() + ' ' + x_add
            e.setdefault('more', []).extend(more)
            for p in places:
                assert p in PL, p
                if p not in e['p']: e['p'].append(p)
            return e
    raise KeyError(title)

EVENTS += [
    {'d': '1933-05', 'p': ['berezhnytsia'], 't': 'Колишня казенна розливня біля Бережниці',
     'x': 'Тижневик «Wołyń» у травні 1933 року писав, що будівлі колишньої розливні за 3 км від Бережниці, які належали Скарбу держави, попри втручання поліції постійно розкрадають і нищать; газета радила негайно розібрати їх і вивезти будівельні матеріали в безпечне місце. У січні 1934 року той самий тижневик надрукував допис за підписом «Mgr. O.»: за кількадесят метрів від Горині й за кілька кілометрів від містечка стоять будівлі колишньої російської горілчаної монополії — кілька більших мурованих і кільканадцять дерев’яних будинків, брукований двір і великий сад за парканом. Автор пише, що за 15 років їх майже не ремонтували, від розбирання рятує лише постійний сторож, один дерев’яний будинок приблизно на 50 приміщень щойно перенесли до Сарн для староства й повітового виділу, а решта служить квартирами воякам КОП під час щорічних маневрів; він пропонував віддати садибу під постійний табір харцерів.',
     's': 'Wołyń, 14.05.1933, с. 12', 'u': crispa('164730', 12),
     'more': [['Wołyń, 7.01.1934, с. 4–5', crispa('164696', 4)]]},
    {'d': '1933-05-12', 'p': ['dubrovytsia'], 't': 'З’їзд бургомістрів і війтів повіту',
     'x': '12–13 травня 1933 року в Дубровиці відбувся з’їзд бургомістрів і війтів Сарненського повіту за участю членів повітового виділу.',
     's': 'Wołyń, 21.05.1933, с. 8', 'u': crispa('164729', 8)},
    {'d': '1933-08-29', 'p': ['berezhnytsia', 'dubrovytsia'], 't': 'Воєвода Юзевський їде через Бережницю й Дубровицю',
     'x': '29 серпня 1933 року волинський воєвода Генрик Юзевський почав інспекцію Сарненського повіту від села Ромейки на межі з Костопільським повітом; його маршрут пролягав через Антонівку, Бережницю, Дубровицю й Любиковичі до Сарн. Тижневик «Wołyń» писав, що на трасі воєводу вітали школярі, сільські хори й оркестри та загони кракусів.',
     's': 'Wołyń, 3.09.1933, с. 5', 'u': crispa('164714', 5)},
    {'d': '1933-10-24', 'p': ['zarichchia', 'mochulyshche'], 't': 'Торги на майно Вітольда Броель-Плятера',
     'x': 'Судовий виконавець гродського суду в Сарнах (справа Km 45/33) оголосив торги на рухоме майно Вітольда Броель-Плятера: 24 жовтня 1933 року біля станції Дубровиця — 550 вільхових колод і 2 500 дубових шпал, оцінених у 3 450 зл., а 25 жовтня на тартаку «Гать» біля Мочулища — соснові дошки й 1 000 соснових колод, оцінені в 11 800 зл.',
     's': 'Wołyń, 15.10.1933, с. 11', 'u': crispa('164708', 11)},
    {'d': '1934-01', 'p': ['zarichchia', 'bile', 'udrytsk'], 't': 'Новий розклад поїздів Лунінець — Сарни',
     'x': 'У січні 1934 року тижневик «Wołyń» надрукував зміну розкладу на лінії Лунінець — Сарни. Поїзд № 2473 вирушав із Лунінця о 2:35, стояв в Удрицьку 5:34–5:49, у Білому 6:11–6:26, у Дубровиці 6:51–7:21 і прибував до Сарн о 8:12; зворотний № 2476 вирушав із Сарн о 15:35, стояв у Дубровиці 16:25–16:55, у Білому 17:20–17:35, в Удрицьку 17:57–18:18 і прибував до Лунінця о 21:35. Поїзди № 2471, 2472, 2474 і 2475, що ходили лише між Дубровицею й Сарнами, скасували.',
     's': 'Wołyń, 7.01.1934, с. 8', 'u': crispa('164696', 8)},
    {'d': '1933', 'p': ['berezhky'], 't': 'Осушення маєтку Бережки',
     'x': 'Тижневик «Wołyń» у березні 1934 року, підсумовуючи перший сезон роботи Фонду праці на Волині, писав, що фонд фінансував меліорацію — осушення маєтку Бережки, власності фундації на користь Союзу інвалідів війни. Статтю ілюструє знімок головного відвідного рову в Бережках.',
     's': 'Wołyń, 18.03.1934, с. 5', 'u': crispa('164686', 5)},
    {'d': '1934-04', 'p': ['berestia'], 't': 'Вишивки школярів із Берестя',
     'x': 'Гурток молоді Польського Червоного Хреста при загальній школі в Бересті приймав замовлення на вишиті речі: рясно вишиті серветки 1,20 × 2 м по 30 зл., рушники по 3 зл., подушки по 3 зл. і макати від 3 до 30 зл. — волинською, поліською вишивкою або «толедо» на сірому лляному полотні. Адреса для замовлень: пошта Дубровиця, поштова скринька 61.',
     's': 'Wołyń, 8.04.1934, с. 6', 'u': crispa('164683', 6)},
    {'d': '1934-05', 'p': ['dubrovytsia'], 't': 'Стерлядь у Горині',
     'x': 'Тижневик «Wołyń» 6 травня 1934 року повідомив, що «минулої суботи» під Дубровицею в рибальські сіті на Горині потрапила кілограмова стерлядь; газета назвала її рідкісним гостем із Волги.',
     's': 'Wołyń, 6.05.1934, с. 11', 'u': crispa('164679', 11)},
    {'d': '1934-08', 'p': ['dubrovytsia'], 't': 'Пароплави між Дубровицею й Давид-Городком',
     'x': 'Тижневик «Wołyń» у серпні 1934 року писав, що відкрили нову лінію водного сполучення на Горині між Дубровицею й Давид-Городком у Столінському повіті. Два великі колісні пароплави, «Horyń» (надруковано «Heryń») і «Leonida», кожен на 100 пасажирів, долали цю відстань за 13 годин і брали також вантаж.',
     's': 'Wołyń, 26.08.1934, с. 8', 'u': crispa('164663', 8)},
    {'d': '1936-11-08', 'p': ['berezhnytsia'], 't': 'Пожежний дім у Бережниці',
     'x': '8 листопада 1936 року в Бережниці урочисто освятили пожежний дім. Були присутні сарненський староста Станіслав Ковалевський, голова повітового союзу пожежних команд, секретар повітового виділу Ізидор Камінський і війт гміни Гіполіт Регульський.',
     's': 'Wołyń, 22.11.1936, с. 10', 'u': crispa('162593', 10)},
    {'d': '1937-08-21', 'p': ['dubrovytsia', 'berestia', 'orvianytsia', 'osova', 'remchytsi', 'berezhky', 'kolky'], 't': 'Хрести заслуги для мешканців Дубровиці й сіл',
     'x': 'Розпорядженням президента в серпні 1937 року волинським громадським діячам надали відзнаки. Срібний хрест заслуги отримали Ірена Бяловейська з Дубровиці й Марія Раєвська з Берестя; бронзовий хрест заслуги «за заслуги на ниві громадської праці» — Антоній Красько з Орв’яниці, Теодозій Лашко з Осової, Купріян Мацейлік із Ремчиць і Ізаак Жмура з Бережок, а «за заслуги на ниві професійної праці» — Пйотр Закун із Колок.',
     's': 'Wołyń, 5.09.1937, с. 2', 'u': crispa('160345', 2)},
    {'d': '1938', 'p': ['remchytsi', 'dubrovytsia'], 't': 'Бетонярні для дорожніх плит',
     'x': 'Тижневик «Wołyń» у серпні 1938 року писав, що сарненське повітове самоврядування того року перейшло на будівництво доріг із кам’яно-бетонних плит і запустило три бетонярні — у Сарнах, у Ремчицях і в Дубровиці, де вже кілька місяців виготовляли плити.',
     's': 'Wołyń, 28.08.1938, с. 4', 'u': crispa('160294', 4)},
    {'d': '1939-05-01', 'p': ['remchytsi', 'berezhnytsia'], 't': 'Понтонний міст через Горинь у Ремчицях',
     'x': 'Сарненський повітовий виділ оголосив на 1 травня 1939 року торги на постачання 240 м³ соснового кругляку для будівництва понтонного мосту через Горинь у Ремчицях «під Бережницею».',
     's': 'Wołyń, 30.04.1939, с. 7', 'u': crispa('160259', 7)},
]

ev_add('Міст через Горинь', 'На початку 1933 року тижневик «Wołyń» повідомив про капітальний ремонт мосту між станцією й містечком завдовжки 492 м: зробили 54 нові ізбиці (дерев’яні опори-зруби), поклали новий настил; роботи виконали шарварком і коштом гмін та сеймика, а на безробітних, що працювали на ремонті, Міністерство соціальної опіки дало 4 500 зл.',
       [['Wołyń, 5.03.1933, с. 10', crispa('164740', 10)]], ['zarichchia'])
ev_add('Тартак «Las Kresowy»', 'Від серпня 1935 до осені 1938 року тижневик «Wołyń» майже щомісяця друкував оголошення судових виконавців і податкових урядів про торги на дошки та інше майно «Las Kresowy» в Дубровиці — за позовами приватних кредиторів, Скарбу держави, Соціального страхування й Фонду праці.',
       [['Wołyń, 25.08.1935, с. 16', crispa('162644', 16)]])
ev_add('Пожежі в Колках', 'У липні 1936 року «Wołyń» повідомив, що пожежа в Колках знищила 33 житлові будинки й 18 стодол.',
       [['Wołyń, 19.07.1936, с. 11', crispa('162611', 11)]])
ev_add('Сплав на байдарках Горинню', 'Тижневик «Wołyń» писав, що сплав організували Польське краєзнавче товариство й Польська спілка каякарів; під керівництвом голови туристичної комісії спілки Марії Подгорської-Околув у ньому взяли участь 40 осіб на 23 байдарках, а маршрут ішов через Янову Долину, Деражне, Степань, Городець і Бережницю.',
       [['Wołyń, 15.08.1937, с. 4', crispa('160348', 4)]], ['berezhnytsia'])
ev_add('Герб міста', 'Ще в червні 1938 року тижневик «Wołyń» писав, що затверджені герби на Волині мали тоді тільки Володимир і Дубно, а Ковель, Дубровиця й Острог подали до Міністерства внутрішніх справ клопотання про затвердження історичних гербів.',
       [['Wołyń, 12.06.1938, с. 5', crispa('160305', 5)]])
ev_add('Прикордонна смуга', 'У лютому 1939 року «Wołyń» повідомив, що гміни Клесів і Немовичі зарахували до прикордонної зони, а в гмінах Дубровиця, Любиковичі, Немовичі, Клесів і Кисоричі заборонили знімати фільми й фотографувати.',
       [['Wołyń, 19.02.1939, с. 2', crispa('160269', 2)]])
ev_add('Шкільні будинки гміни Дубровиця', 'У грудні 1934 року «Wołyń» писав, що гміна за 30 000 зл. збудувала дві двокласні школи з учительськими квартирами — у Ремчицях і в селі, яке газета називає «Koźmiaki»; половину коштів дали мешканці цих сіл.',
       [['Wołyń, 9.12.1934, с. 11', crispa('164648', 11)]], ['remchytsi'])
ev_add('Крамниця районного кооперативу', 'Організаційні збори районного господарсько-споживчого кооперативу відбулися в Дубровиці 26 листопада 1933 року в залі пожежної команди: обрали тимчасовий комітет (С. Стигар, В. Гілевський, І. Кришпінович, Т. Малік, Б. Міхалевич та інші), декларації підписали 25 осіб.',
       [['Wołyń, 10.12.1933, с. 8', crispa('164700', 8)]])

gnote('berezhnytsia', 'Тижневик «Wołyń» у червні 1936 року надрукував некролог Щенсного Понятовського, власника Цепцевицьких дібр, який помер 31 травня 1936 року в Цепцевичах і похований у Бережниці. Після 1919 року він був мировим суддею у Володимирі, суддею окружного суду в Луцьку, з 1921 року — нотаріусом у Сарнах, членом повітового виділу, а останніми роками очолював кураторію фундації Марії з Кашовських Чижевичевої для офіцерів-інвалідів війни в Бережках.',
      'Wołyń, 14.06.1936, с. 3', crispa('162616', 3))
gnote('berezhky', 'Кураторію фундації Марії з Кашовських Чижевичевої для офіцерів Війська Польського — інвалідів війни, якій належав маєток Бережки, останніми роками перед смертю (31 травня 1936 року) очолював сарненський нотаріус Щенсний Понятовський.',
      'Wołyń, 14.06.1936, с. 3', crispa('162616', 3))
gnote('kryvytsia', 'Стаття про народне гончарство Волині в тижневику «Wołyń» 1938 року виділяє за формою посуду й технікою виготовлення кераміку з околиць Кривиці — так звані сиваки, які розходилися по всьому воєводству.',
      'Wołyń, 7.08.1938, с. 4', crispa('160297', 4))

# ─── Прохід volyn-runs, частина 2 (16.12.2026): ліди з «Wołyński Dziennik Wojewódzki» 1931–1939 (JBC), вирізки з DjVu; див. dzherela.md ───
WDW36 = 'Wołyński Dziennik Wojewódzki, 4.01.1936, № 1'
EVENTS += [
    {'d': '1931-11-26', 'p': ['dubrovytsia'], 't': 'Доброчинне товариство «Linas Chacedek»',
     'x': 'Рішенням волинського воєводи від 26 листопада 1931 року доброчинне товариство «Linas Chacedek» у Дубровиці внесли до воєводського реєстру товариств і союзів із метою суспільної опіки під № 65. Оголошення про легалізацію статуту надрукував офіційний вісник воєводства 13 грудня 1931 року. «Linas Chacedek» — польський запис назви «Лінат цедек»: так у єврейських громадах звалися товариства допомоги бідним хворим.',
     's': 'Wołyński Dziennik Wojewódzki, 13.12.1931, № 20', 'u': jbc(92337, 85694, 1)},
    {'d': '1932-10-20', 'p': ['dubrovytsia'], 't': 'Пожежна сторожа в реєстрі товариств',
     'x': 'Рішенням волинського воєводи від 20 жовтня 1932 року товариство «Ochotnicza Straż Pożarna w Dąbrowicy» (Добровільна пожежна сторожа в Дубровиці) внесли до реєстру товариств і союзів Волинського воєводства під № 1128. Тижневик «Wołyń» 1935 року, описуючи 35-ліття дубровицької пожежної команди, називав 1929–1932 роки часом її занепаду, після якого 1934 року команду реорганізували.',
     's': 'Wołyński Dziennik Wojewódzki, 15.12.1932, № 18', 'u': jbc(92356, 85713, 6),
     'more': [['Wołyń, 10.11.1935, с. 10', crispa('162633', 10)]]},
    {'d': '1934-04-01', 'p': ['dubrovytsia'], 't': 'Плата в повітовій лікарні',
     'x': 'Від 1 квітня 1934 року день лікування в повітовій лікарні в Дубровиці коштував 5,50 зл. у відділі внутрішніх хвороб і хірургії та 3 зл. у заразному відділі. Порада в амбулаторіях повітового самоврядування коштувала 1 зл. для мешканців Сарненського повіту і 1,50 зл. для хворих з інших повітів. Ці ставки оголосив Повітовий виділ у Сарнах на підставі ухвали Повітової ради від 9 лютого 1934 року, затвердженої воєводою.',
     's': 'Wołyński Dziennik Wojewódzki, 5.05.1934, № 10', 'u': jbc(92405, 85761, 4)},
    {'d': '1935-12-28', 'p': ['rudnia-berezhnytsia'], 't': 'Комасація в Рудні',
     'x': 'Сарненський староста оголосив, що 28 грудня 1935 року набуло чинності рішення № R-15/35 від 5 грудня 1935 року про початок комасації (зведення розпорошених ділянок) на землях села Рудня гміни Дубровиця. 25 грудня 1935 року набуло чинності таке саме рішення для села Жульня тієї ж гміни.',
     's': 'Wołyński Dziennik Wojewódzki, 6.06.1936, № 16', 'u': jbc(92469, 85825, 4)},
    {'d': '1936-01-04', 'p': ['dubrovytsia-selo', 'berestia', 'berezhnytsia', 'vorobyn', 'zarichchia', 'hrani', 'hrytsky', 'yasynets', 'krupove', 'kryvytsia', 'zalishany', 'kurash', 'litvytsia', 'mochulyshche', 'ostrivtsi', 'nyvetsk', 'orvianytsia', 'osova', 'pratsiuky', 'remchytsi', 'rudnia-berezhnytsia', 'selets', 'sokhy', 'solomiivka', 'adolfiv', 'tryputnia', 'berezhky', 'kolky', 'zaluzhzhia'],
     't': 'Громади гмін Дубровиця й Любиковичі',
     'x': 'Перелік громад, на які поділено сільські гміни Волинського воєводства, офіційний вісник воєводства надрукував 4 січня 1936 року. Гміна Дубровиця складалася з 23 громад: Берестя, Бережниця-містечко, Бережниця-село, Дубровиця (село з фільварком Воробин і осадою Заріччя), Грані, Грицьки, Ясинець, Крупове, Кривиця, Кураш, Літвиця, Мочулище, Нивецьк, Орв’яниця, Осова, Працюки, Ремчиці, Рудня, Селець, Сохи, Соломіївка, Трипутня й Жульня. У колонці пошт для них названо Дубровицю або Бережницю. У гміні Любиковичі окремими громадами були, серед інших, Бережки, Колки й Залужжя. Склад громад із хуторами й лісничівками — у нотатках до сіл.',
     's': WDW36 + ', с. 77–78', 'u': jbc(92454, 85810, 77),
     'more': [[WDW36 + ', с. 80–81 (гміна Любиковичі)', jbc(92454, 85810, 80)]]},
    {'d': '1937-12-10', 'p': ['remchytsi', 'berezhnytsia', 'rudnia-berezhnytsia', 'kurash', 'solomiivka', 'orvianytsia', 'berestia', 'dubrovytsia', 'zarichchia', 'kolky', 'vorobyn', 'selets'],
     't': 'Рибальські обводи на Горині',
     'x': 'Рішенням Волинського воєводського уряду від 10 грудня 1937 року Горинь поділили на рибальські обводи. На відтинку гміни Дубровиця межами обводів слугували переправи: понтонний міст Бережниця — Ремчиці, дорожні наплавні мости («pływak») у Соломіївці й у Бересті та дорожній міст між містечком і станцією Дубровиця. Обвід № 83 охоплював і притоку Бережанку від гребель і шлюзів млина в Рудні. Останній обвід, № 90, ішов від нижньої межі земель Дубровиці до кордону Поліського воєводства — повз Колки, фільварок Воробин і Селець.',
     's': 'Wołyński Dziennik Wojewódzki, 31.12.1937, № 28, с. 251', 'u': jbc(92517, 85873, 11)},
    {'d': '1937-12-30', 'p': ['selets', 'osova'], 't': 'Комасація в Сельці й Осовій',
     'x': 'Сарненський староста 30 грудня 1937 року ухвалив рішення про початок комасації на землях сіл Селець і Осова гміни Дубровиця. Для Сельця рішення набуло чинності 6 лютого 1938 року; для Осової його залишив у силі волинський воєвода 25 квітня 1938 року. Обидва оголошення старости надрукував воєводський вісник 24 травня 1938 року.',
     's': 'Wołyński Dziennik Wojewódzki, 24.05.1938, № 9', 'u': jbc(92527, 85883, 5)},
    {'d': '1938-06-15', 'p': ['nyvetsk'], 't': 'Викуп маєтку Нивецьк',
     'x': 'Маєток Нивецьк гміни Дубровиця, колишня власність Вітольда Броель-Плятера, перейшов до Скарбу держави на підставі закону від 17 грудня 1920 року. Розгляд щодо компенсації за нього (546,6925 га) Волинський воєводський уряд призначив на 15 червня 1938 року. Рішенням від того ж дня воєвода встановив ціну викупу маєтку (тут — 544,7796 га) — 65 499 зл.',
     's': 'Wołyński Dziennik Wojewódzki, 24.05.1938, № 9', 'u': jbc(92527, 85883, 2),
     'more': [['Wołyński Dziennik Wojewódzki, 27.08.1938, № 14', jbc(92532, 85888, 9)]]},
    {'d': '1939-02-20', 'p': ['dubrovytsia', 'berezhnytsia', 'hrytsky', 'pratsiuky', 'nyvetsk', 'orvianytsia', 'kolky', 'zaluzhzhia'],
     't': 'Нові межі поліційних постів',
     'x': 'Зарядженням волинського воєводи від 20 лютого 1939 року змінено межі поліційних постів у Сарненському повіті. Села Грицьки й Працюки та село, осаду й колонію Нивецьк передали від посту в Дубровиці до посту в Бережниці, хутори Орв’яниці — від Дубровиці до Любиковичів. Маєток Колки, село Залужжя й хутір «Chlewce» перейшли від посту в Любиковичах до посту в Дубровиці. Від бережницького посту відійшли Дослідна станція культури торфовищ і колонія «Chwoszczowata» (до Сарн) та колонія «Karczemka» (до Володимирця).',
     's': 'Wołyński Dziennik Wojewódzki, 3.03.1939, № 5', 'u': jbc(278631, 266421, 2)},
]
ev_add('Ящур', 'Пізніше воєвода змінював межі округів. Розпорядженням від 23 червня 1939 року до зараженого округу ввійшла Осова, до загроженого — Жульня й Рудня гміни Дубровиця. Розпорядженням від 26 липня 1939 року зараженими стали Кураш, Сохи, Нивецьк і Осова, загроженими — Рудня, Бережниця, Соломіївка й Грані.',
       [['Wołyński Dziennik Wojewódzki, 15.07.1939, № 16', jbc(278641, 266431, 3)], ['Wołyński Dziennik Wojewódzki, 15.08.1939, № 19', jbc(278643, 266433, 2)]],
       places=('osova', 'sokhy', 'nyvetsk', 'solomiivka', 'hrani'))
ev_add('Понтонний міст через Горинь у Ремчицях', 'Понтонний міст Бережниця — Ремчиці вже був межею рибальських обводів у рішенні Волинського воєводського уряду від 10 грудня 1937 року.',
       [['Wołyński Dziennik Wojewódzki, 31.12.1937, № 28, с. 251', jbc(92517, 85873, 11)]])
_g77 = (WDW36 + ', с. 77', jbc(92454, 85810, 77))
_g78 = (WDW36 + ', с. 78', jbc(92454, 85810, 78))
_g80 = (WDW36 + ', с. 80', jbc(92454, 85810, 80))
_g81 = (WDW36 + ', с. 81', jbc(92454, 85810, 81))
for pid, t, src in [
    ('berestia', 'За переліком громад 1936 року до громади Берестя належали село Берестя, осада Антонін і хутір «Szepel»; пошта — у Дубровиці.', _g77),
    ('berezhnytsia', 'За переліком громад 1936 року містечко Бережниця й село Бережниця були окремими громадами. До сільської громади належали хутори «Biełasze», «Monopol», «Morgi», «Nowa-Bereźnica», а також колонія, лісничівка й гайова сторожка «Zarzeczyca». Пошта — у Бережниці.', _g77),
    ('dubrovytsia-selo', 'У переліку громад гміни Дубровиця, надрукованому 4 січня 1936 року, є громада Дубровиця: село Дубровиця, фільварок Воробин і осада Заріччя («Zarzecze»); пошта — у Дубровиці.', _g77),
    ('vorobyn', 'За переліком громад 1936 року фільварок Воробин належав до громади Дубровиця разом із селом Дубровиця й осадою Заріччя.', _g77),
    ('zarichchia', 'За переліком громад 1936 року осада Заріччя («os. Zarzecze») належала до громади Дубровиця разом із селом Дубровиця й фільварком Воробин.', _g77),
    ('yasynets', 'За переліком громад 1936 року до громади Ясинець належали село Ясинець, лісничівки «Karawica» і «Rowczaki» та хутір «Sadowne».', _g77),
    ('krupove', 'За переліком громад 1936 року до громади Крупове («Krupowie») належали село, гайова сторожка «Oszkieła» й лісничівка «Wołkownia».', _g77),
    ('kryvytsia', 'За переліком громад 1936 року до громади Кривиця належали село й залізнична станція Кривиця та село Залішани («Zaleszany»).', _g77),
    ('zalishany', 'За переліком громад 1936 року село Залішани («Zaleszany») входило до громади Кривиця.', _g77),
    ('kurash', 'За переліком громад 1936 року громада Кураш — село й фільварок Кураш; пошта — у Бережниці.', _g77),
    ('litvytsia', 'За переліком громад 1936 року до громади Літвиця («Litwisa») належали село Літвиця, село «Jacule», лісничівка «Woniaczówka» й гайові сторожки «Cegielnia», «Kadłubek» і «Zaruże»; пошта — у Дубровиці.', _g77),
    ('mochulyshche', 'За переліком громад 1936 року до громади Мочулище належали село й фільварок Мочулище, село Острівці («Ostrowce»), урочище «Hać», хутір «Waliszcze» й гайові сторожки «Dukarówka», «Krzyże» і «Parosliszcze».', _g77),
    ('ostrivtsi', 'За переліком громад 1936 року село Острівці («Ostrowce») входило до громади Мочулище.', _g77),
    ('nyvetsk', 'За переліком громад 1936 року до громади Нивецьк належали село й лісничівка Нивецьк, осада «Jezierskie» та гайові сторожки «Pięta» і «Werweczka».', _g77),
    ('osova', 'За переліком громад 1936 року до громади Осова належали село Осова, колонія «Ostrów» і хутір «Pawłówka»; пошта — у Бережниці.', _g77),
    ('remchytsi', 'За переліком громад 1936 року до громади Ремчиці належали село й хутори «Hrabiny», «Kicyn», «Klin», «Lipniki», «Maślanicze», «Neweseli» і «Podkopiszcze»; пошта — у Бережниці.', _g77),
    ('rudnia-berezhnytsia', 'За переліком громад 1936 року до громади Рудня належали село, лісничівка й гайова сторожка «Derewok» і гайова сторожка Рудня.', _g77),
    ('selets', 'За переліком громад 1936 року громада Селець — село й гайова сторожка «Popowa Góra»; пошта — у Дубровиці.', _g77),
    ('solomiivka', 'За переліком громад 1936 року громада Соломіївка — село Соломіївка й осада Адольфів; пошта — у Бережниці.', _g78),
    ('adolfiv', 'За переліком громад 1936 року осада Адольфів входила до громади Соломіївка (пошта — у Бережниці).', _g78),
    ('berezhky', 'За переліком громад 1936 року до громади Бережки (гміна Любиковичі) належали село й фільварок Бережки та хутори «Łubnia», «Rososz» і «Wzlesie»; пошта — у Любиковичах.', _g80),
    ('kolky', 'За переліком громад 1936 року до громади Колки (гміна Любиковичі) належали село й фільварок Колки та хутори «Chlewce», «Ist», «Porąbka», «Prybój» і «Ugoł».', _g80),
    ('zaluzhzhia', 'За переліком громад 1936 року громада Залужжя (гміна Любиковичі) — село й фільварок Залужжя («Załuże»).', _g81),
]:
    gnote(pid, t, src[0], src[1])

# ─── Прохід volyn-runs, частина 3 (17.12.2026): повні річники «Przegląd Wołyński» 1924–1932, «Gazeta Poleska» 1934–1938, «Wieś Poleska», «Strażak Wołyński» 1932, вісники Волинської/Луцької шкільної кураторії (Polona, ALTO); див. dzherela.md ───
def _pl(o, p): return polona(o, p)
EVENTS += [
    {'d': '1925-09-27', 'p': ['berezhnytsia'], 't': 'Надгробок воякам 25-го піхотного полку',
     'x': 'Тижневик «Przegląd Wołyński» описав урочистість у Бережниці 27 вересня 1925 року: на цвинтарі освятили надгробок воякам 25-го піхотного полку, які полягли тут п’ять років перед тим у боях із більшовиками, і водночас відзначили річницю звільнення Сарненського повіту. Від костелу до цвинтаря йшла процесія з делегаціями хліборобських організацій, гуртків молоді, шкіл, учителів і військових осадників, попереду — оркестр пожежної сторожі із Сарн; з Пйотркова приїхали офіцери й підофіцери 25-го полку. На гранітній плиті біля пам’ятного хреста вибили прізвища вояків — сільських хлопців із Меховської землі. Тижневик писав про кілька тисяч учасників, польських і українських селян, і дорікав гарнізонові в Сарнах, який відмовився взяти участь.',
     's': 'Przegląd Wołyński, 30.10.1925', 'u': _pl('caab7acd-f508-495a-9694-fccb280657aa', 2)},
    {'d': '1932-04', 'p': ['dubrovytsia', 'berezhnytsia'], 't': 'Звітні збори з послами Сейму',
     'x': 'У квітні 1932 року в Сарненському повіті відбулися звітні збори послів Сейму з виборцями: у гмінах Дубровиця й Рафалівка — з послом Антонієм Хамцем, у гмінах Рокитне, Любиковичі й Бережниця — з послом Юзефом Понятовським. «Przegląd Wołyński» писав, що людей прийшло дуже багато і що найжвавіше обговорювали урядові заходи для полегшення становища хліборобів.',
     's': 'Przegląd Wołyński, 8.05.1932', 'u': _pl('c8721397-fb11-406d-a868-5d7f25a3fb1e', 0)},
    {'d': '1932-08', 'p': ['berestia'], 't': 'Пожежа в Бересті',
     'x': 'Наприкінці серпня 1932 року «Przegląd Wołyński» передав повідомлення агенції PAT із Сарн: у селі Берестя гміни Дубровиця з невстановленої причини спалахнула пожежа, яка дощенту знищила житлові будинки, господарські будівлі й цьогорічний урожай чотирьох господарів; збитки сягнули кільканадцяти тисяч злотих. Будівлі були застраховані.',
     's': 'Przegląd Wołyński, 28.08.1932', 'u': _pl('8ffbe6e7-ba31-43ea-a947-d0f2f5e3828b', 4)},
    {'d': '1935-02-15', 'p': ['vysotsk'], 't': 'Збори господарів у Висоцьку',
     'x': '15 лютого 1935 року у Висоцьку відбувся гмінний з’їзд господарів, який організував Повітовий хліборобський союз разом із повітовою радою ББВР. Доповіді стосувалися польового господарства, кормових рослин, вирощування льону й конопель, здачі зерна до гмінних зерносховищ, кооперації й зменшення боргів сільського господарства; найдовше обговорювали кооперацію. 23 червня того ж року хлібороби всієї гміни знову зібралися у Висоцьку; збори відкрив війт гміни Едвард Вадлевський, а керівник Повітового хліборобського союзу зачитав доповідь про сільське господарство Данії й пояснював, як здавати зерно.',
     's': 'Gazeta Poleska, 10.03.1935', 'u': _pl('7eb711f8-e73c-46e6-bceb-7210af152d03', 11),
     'more': [['Gazeta Poleska, 14.07.1935', _pl('8dab5978-f6d0-496e-b36a-b310a7590d08', 6)]]},
    {'d': '1935-06-02', 'p': ['vysotsk'], 't': 'Виставка дитячих робіт у Висоцьку',
     'x': '2 червня 1935 року у Висоцьку відкрили виставку ручних робіт школярів шкільного обводу гміни Висоцьк. Відкрив її керівник школи Адам Дроздзевич; прийшли представники влади, громадських організацій і мешканці містечка.',
     's': 'Gazeta Poleska, 16.06.1935', 'u': _pl('3d0529f1-9d61-44b8-b410-a31563eb76d9', 7)},
    {'d': '1935-07', 'p': ['myliach'], 't': 'Пожежа в Милячі',
     'x': 'Влітку 1935 року, коли дорослі були на луках, у Милячі спалахнула пожежа: її спричинили діти, що гралися в хліві. Вогонь перекинувся на сусідні будівлі, і, як писала «Gazeta Poleska», врешті горіло все село; згоріло понад 60 будівель, багато худоби й реманенту, збитки — близько 30 000 зл. Під час рятування кількох людей обпекло.',
     's': 'Gazeta Poleska, 21.07.1935', 'u': _pl('66bf1a8a-e8a0-4ff9-86ba-81649c05aebe', 6)},
    {'d': '1936-05', 'p': ['myliach', 'zhaden'], 't': 'Лісова пожежа в маєтку Миляч — Жадень',
     'x': 'Наприкінці травня 1936 року «Gazeta Poleska» повідомила, що в лісі маєтку Миляч — Жадень згоріло 8 га 25-річного соснового деревостану вартістю близько 34 000 зл.',
     's': 'Gazeta Poleska, 31.05.1936', 'u': _pl('7dfd7b7c-c71c-452b-b39d-3486a28e5190', 7)},
    {'d': '1936-07', 'p': ['vysotsk'], 't': 'Пожежа у Висоцьку 1936 року',
     'x': 'На початку липня 1936 року у Висоцьку вогонь від пожежі в одному з господарств через сильний вітер перекинувся на сусідні будівлі. Згоріли 28 житлових будинків, 19 стодол, 17 хлівів, 29 комор і 2 зерносховища, а також домашнє майно, худоба й реманент — загалом на близько 65 500 зл.; будівлі були застраховані лише на 35 200 зл. Людських жертв не було.',
     's': 'Gazeta Poleska, 12.07.1936', 'u': _pl('cfa5a365-7d84-41fc-a4df-fa79be117a47', 7)},
    {'d': '1936', 'p': ['horodyshche', 'richytsia', 'zamorochennia', 'perebrody'], 't': 'Нові школи в гміні Висоцьк',
     'x': '«Gazeta Poleska», підсумовуючи будівельний сезон 1936 року в Столінському повіті, писала, що через зменшені позики Товариства сприяння будівництву публічних загальних шкіл збудували небагато: у гміні Висоцьк — дві двокласні школи, у Городищі й Річиці Висоцькій, а в Замороченні заклали фундамент під школу; у гміні Столін — трикласну школу в Перебродах.',
     's': 'Gazeta Poleska, 6.12.1936', 'u': _pl('17e08ea4-3fa5-49ec-8237-bd05a15f5f78', 2)},
    {'d': '1937-02', 'p': ['liutynsk', 'udrytsk', 'zolote', 'perebrody'], 't': 'Комасація в Лютинську, Удрицьку, Золотому й Перебродах',
     'x': '«Gazeta Poleska» в лютому 1937 року назвала села Столінського повіту, де землі вже зведено в суцільні ділянки (комасовано), серед них Лютинськ (1 442 га), Удрицьк (1 554 га), Золоте (982 га) й Переброди (2 354 га). Газета подала, що загалом у повіті комасацію пройшли близько 60 % площі селянських господарств, які її потребували.',
     's': 'Gazeta Poleska, 14.02.1937', 'u': _pl('7795d0d1-a028-4317-aae0-41c6f1835bda', 7)},
    {'d': '1937-09', 'p': ['richytsia'], 't': 'Напівколонії для дітей у Річиці Висоцькій',
     'x': 'У вересні 1937 року Поліський окружний відділ Товариства розвитку східних земель разом із берестейською шкільною кураторією влаштував літні напівколонії для дітей із трьох сіл Столінського повіту, серед них Річиці Висоцької, де жила бідна загродова (застінкова) шляхта. Газета писала, що ними скористаються понад 150 дітей.',
     's': 'Gazeta Poleska, 12.09.1937', 'u': _pl('d1e7e0d0-ae49-48cf-800b-80cb892f1b65', 6)},
]

PARISH_D = ['berestia', 'berezhky', 'bile', 'khochyn', 'chylin', 'hrytsky', 'yasynets', 'ozersk', 'velyki-ozera', 'kolky', 'krupove', 'kryvytsia',
            'litvytsia', 'liudyn', 'liutynsk', 'myliach', 'mochulyshche', 'nyvetsk', 'orvianytsia', 'ostrivtsi', 'pratsiuky', 'rudnia', 'richytsia',
            'selets', 'sokhy', 'shakhy', 'udrytsk', 'veliun', 'vorobyn', 'vysotsk', 'zalishany', 'zaluzhzhia', 'zamorochennia', 'zolote', 'zhaden']
PARISH_B = ['adolfiv', 'kurash', 'osova', 'remchytsi', 'rudnia-berezhnytsia', 'solomiivka']
PARISH = {}
for pid in PARISH_D: PARISH[pid] = 'dubrovytsia'
for pid in PARISH_B: PARISH[pid] = 'berezhnytsia'
for pid in PARISH: assert pid in PL, pid

# ─── Інші цифрові бібліотеки, прохід libs2 (16.12.2026): Śląska Biblioteka Cyfrowa (sbc.org.pl); див. dzherela.md ───
_TEL = ('Spis abonentów sieci telefonicznych państwowych i koncesjonowanych w Polsce 1932/33', sbc(29063, 34803))
gnote('dubrovytsia', 'Загальнопольський список телефонних абонентів 1932/33 року подає в Дубровиці такі номери: магістрат і постерунок державної поліції (обидва — Ринок, 28), гмінна управа (вул. Шевченка, 16), пошта, амбулаторія лікарняної каси (Ринок, 4), управа сеймикової лікарні (вул. Унії Люблінської), Головна управа Дубровицьких дібр (з додатковими апаратами у фільварку й гуральні у Воробині), кредитний кооперативний банк (Поштовий провулок, 5), лісова контора Геллера й Шерешевського на Ринку та їхній паровий тартак біля станції, тартак «Las Kresowy» біля станції, паровий млин Лейби Бармана (вул. Нова, 76). Окремий номер мав постерунок поліції в селі Jeziory.', _TEL[0], _TEL[1])
gnote('vysotsk', 'Список телефонних абонентів 1932/33 року подає у Висоцьку три номери: маєток Державного земельного банку (вул. Костельна, 1), постерунок державної поліції (Підвисоцька, 100; додатковий апарат — у постерунку в Золотому) і гмінну управу.', _TEL[0], _TEL[1])
gnote('dubrovytsia', 'Урядові списки лікарів. Список 1924/25 року називає в Дубровиці трьох лікарів: Міхала Маліновського (внутрішні хвороби), Фрейду Розенштейн (інфекційні й внутрішні хвороби) і Юзефа Видру (жіночі хвороби, вул. 3 Травня, 24). Список 1926/27 року — Маліновського й Видру, а також три аптечні склади: Л. Роттенберга, Н. Зандлера й Г. Гольдубера. Ті самі три склади (Лейба Ройтенберг, Нафтула Зандлер, Хаїм Гольдубер) подає календар для аптекарів і власників аптечних складів на 1934 рік. Список 1939 року називає в Дубровиці лікарів Міхала Маліновського, Арона Романовича й Леонарда Стецького.',
      'Urzędowy spis lekarzy … oraz aptek 1924/25; 1926/27; Urzędowy spis lekarzy … 1939', sbc(27528, 24597))
gnote('dubrovytsia', 'Лікарський річник на 1936 рік описує сеймикову лікарню в Дубровиці: вул. Люблінської Унії, телефон 15, заснована 1915 року, 25 ліжок у чотирьох відділах — хірургічному, внутрішньому, пологовому й заразному. Директором був Міхал Маліновський, ординатором Леонід Хатіан (народився 1904 року, диплом 1931 року). Ще в місті працював лікар Самуель Бризман (народився 1892 року), зубна лікарка Сура-Лея Баренбойн приймала на Ринку, а аптекою спадкоємців Залмана Каца (Ринок, 19) завідував Давид Фельман. Річник на 1938 рік Хатіана й Бризмана вже не називає, натомість подає Арона Романовича (народився 1902 року) і Леонарда Стецького (народився 1907 року).',
      'Rocznik Lekarski Rzeczypospolitej Polskiej, 1936, с. 169; 1938, с. 92', 'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=biblioteki&ksiega=biblioteki-wbc-rocznik-lekarski-rp-1936&skan=119')
gnote('dubrovytsia', 'Православний календар на 1937 рік називає благочинним третьої округи Сарненського повіту протоієрея Юрія Вечорка; його поштова адреса — Дубровиця.',
      'Kalendarz Prawosławny na 1937 rok', sbc(644747, 646549))
EVENTS += [
    {'d': '1932-05-06', 'p': ['vysotsk'], 't': 'Пожежа у Висоцьку: 55 будинків',
     'x': '«Kurjer Warszawski» 15 травня 1932 року повідомив, що в містечку Висоцьк Столінського повіту згоріло 55 житлових будинків разом із господарськими будівлями; збитки — близько 150 тисяч злотих. Причиною пожежі газета називає підпал; під час рятувальної акції 18 осіб дістали травми. «Przegląd Łomżyński» пише, що пожежа сталася 6 травня, а «Górnoślązak» і «Polonia» — що паліїв не знайдено.',
     's': 'Kurjer Warszawski, 15.05.1932', 'u': polona('08e244f4-a8de-4315-ba8d-f0fd30a5efa9', 12),
     'more': [['Polonia (Катовиці), 10.05.1932', sbc(64184, 60418)], ['Górnoślązak, 13.05.1932', polona('b2bbe169-438a-4974-ac1f-21df8d83dade', 4)], ['Przegląd Łomżyński, 15.05.1932', polona('7554f69b-aeab-43eb-afef-935fe5bdc642', 6)]]},
]
# Biblioteka Cyfrowa UMCS (bc.umcs.pl)
gnote('dubrovytsia', 'Судовим слідчим ІІ району Рівненського окружного суду з осідком у Дубровиці судові календарі на 1928 і 1929 роки називають Бруно Задерновського; у календарі на 1930 рік його осідок — уже Сарни. «Głos Lubelski» 22 грудня 1929 року повідомив, що «окружного судового слідчого в Дубровиці» Задерновського призначено окружним суддею в Рівному.',
      'Kalendarz Sądowy na Rok 1929; Głos Lubelski, 22.12.1929', umcs(30758, 27768))
gnote('dubrovytsia', 'Список спостережних станцій Центрального гідрографічного бюро станом на 1 січня 1933 року називає водомірний пост «Дубровиця № 1» на Горині; спостерігач — Роман Нашора, вул. Воробинська.',
      'Wykaz stacyj obserwacyjnych Centralnego Biura Hydrograficznego (1933)', umcs(7879, 9995))
gnote('dubrovytsia', 'Адресна книга «Księga Adresowa Rzeczypospolitej Polskiej» 1925/26 року подає в Дубровиці підприємство «Oleum» Ш. Цацка (у розділі нафтопереробних заводів і фабрик мастил; вул. 3 Травня, 17), смолярню М. Харчака (вул. Плятера, 4) крамницю вин та горілок Грабського на Ринку й ресторан Ш. Гравера (Ринок, 10). Окреме оголошення дав дубровицький відділ Спілки купців.',
      'Księga Adresowa Rzeczypospolitej Polskiej 1925/1926', umcs(2802, 2590))
gnote('dubrovytsia', 'Попереднє видання адресної книги, 1926/27 року, описує Дубровицю майже так само, як книга 1929 року: 2694 мешканці, мировий суд, магістрат, лікарня, відділ Спілки купців, добровільна пожежна сторожа. Але частини названих у ньому людей у книзі 1929 року вже немає. Це аптекар М. Матусов, торговий агент А. Альтер, власник ресторану І. Дамбус, чайні Р. Датинки й І. Зальцмана. Тканинами торгували Й. Добрушин, С. Гендельман і В. Злотник; взуттям — М. Сидельман і А. Шварцтух; галантереєю — Й. Готліб, Б. Кроменблех і Г. Шпігельман; залізом — Д. Шод, С. Шод і Й. Вавжиняк. Продуктові крамниці мали Г. Брат, Е. Хорни, Р. Ховер, Ф. Циркель, Р. Дихтер, Ф. Крацман, Г. Плескун, Б. Райтберг, С. Сусель і Й. Шамес.',
      'Księga adresowa Polski (wraz z w. m. Gdańskiem) dla handlu, rzemiosł i rolnictwa, 1926/27',
      'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=biblioteki&ksiega=biblioteki-sbc-ksiega-adresowa-polski-1926&skan=1869')
gnote('dubrovytsia', 'Календар самоврядування на 1935 рік подає населення міста Дубровиці — 7 477 осіб (уже після приєднання села 1933 року; перепис 1931 року — 2 914).',
      'Kalendarz Samorządowy na Rok 1935', umcs(55999, 51736))
for _pid, _nm in (('kryvytsia', 'Кривиця'), ('zalishany', 'Залішани'), ('litvytsia', 'Літвиця')):
    gnote(_pid, 'Гірничо-металургійний журнал «Przegląd Górniczo-Hutniczy» 1935 року в огляді гончарства на Волині називає серед найвідоміших гончарських осередків Сарненського повіту села Кривиця, Залішани, Літвиця (у журналі «Litwisk») і Яцулі гміни Дубровиця; той самий перелік подає журнал «Przyroda i Technika» 1936 року.',
          'Przegląd Górniczo-Hutniczy, 1935, № 9', sbc(750567, 706391))

# ─── Прохід ukrpress (17.12.2026): українська преса 1919–1939 на Polona (усі україномовні часописи з текстовим шаром) і libraria.ua; див. dzherela.md ───
_UH = 'Українська громада (Луцьк)'
ev_add('Буря в Бережниці',
       'Коломийський «Голос дяків» у числі за 15 липня й 1 серпня 1927 року повідомив, що буря над містечком Бережниця біля Сарн «знищила цілковито» місцевий костел: лишилися голі стіни, дах вітер розніс дрібними шматками по всьому містечку, а злива (у газеті — «хмаролім») завдала великої шкоди в полі.',
       [['Голос дяків (Коломия), 15.07–1.08.1927', polona('1ceed248-3f6c-439d-8ec7-d0d78847009a', 2)],
        ['Архів преси', 'presa.html?id=1927-07-15-holos-diakiv-burya-berezhnytsia']])
ev_add('Бібліотеки «Просвіти»',
       'Луцька українська газета «Українська громада» 27 листопада 1927 року відповіла в «Поштовій скриньці» громадянам «м. Бережниці, пов. Сарни», що переслала їхнє прохання до «Просвіти» в Рівному, щоб їм надіслали все потрібне для заснування товариства. 20 травня 1928 року газета надрукувала звернення: у Бережниці засновано читальню «Просвіта», праці багато, а грошей бракує, тож бережничани просили надсилати їм українські книжки й журнали на адресу «Bereźnica koło Sarn. Czytelnia „Proswita“»; підписав Степан Марковець (Stepan Markowiec). 17 червня 1928 року та сама газета вмістила римований допис М. Марчука, який дорікав землякам, що ті цураються рідної мови й не дбають про освіту; редакція додала: «Ай, Бережничане, як вам не соромно».',
       [[_UH + ', 27.11.1927', polona('f50ce32c-88c1-4f85-8d1e-a68a042ede56', 4)],
        [_UH + ', 20.05.1928', polona('ad7abaf7-b75d-45a0-a508-c57c3706b4f4', 2)],
        [_UH + ', 17.06.1928', polona('8ea20f95-d9da-457f-890f-0df7280fc99b', 2)],
        ['Архів преси: звернення читальні', 'presa.html?id=1928-05-20-ukrainska-hromada-chytalnia-berezhnytsia']])
EVENTS += [
    {'d': '1928-02-05', 'p': ['orvianytsia'], 't': 'Передвиборчий допис з Орв’яниці',
     'x': 'За місяць до виборів до Сейму 1928 року луцька газета «Українська громада» 5 лютого надрукувала допис «За кого будемо голосувати» з підписом «Орвяничане». Автори пишуть, що в село приїздить багато агітаторів — «селянських приятелів», називають прихильників «Сельробу» «слугами Москви» й закликають голосувати за Блок національних меншин. Офіційна статистика виборів 4 березня 1928 року показує, що в сільській гміні Дубровиця, до якої належала Орв’яниця, найбільше голосів отримав «Сельроб-лівиця» (2 078), Блок національних меншин — 359.',
     's': _UH + ', 5.02.1928', 'u': polona('d62ff854-0eb8-4c69-ac85-06512cd61f9c', 3),
     'more': [['Архів преси', 'presa.html?id=1928-02-05-ukrainska-hromada-orvianytsia-vybory']]},
    {'d': '1930-11-09', 'p': ['berezhnytsia'], 't': 'Бережничанин у списку Українського виборчого блоку',
     'x': 'Перед виборами до Сейму 16 листопада 1930 року львівська «Свобода», газета УНДО, 9 листопада надрукувала повні окружні списки кандидатів Українського виборчого блоку (список № 11). У виборчій окрузі № 60 (Пінськ, Лунінець, Столін, Сарни) четвертим ішов Пилип Дячок — «селянин, місто Бережниця, пов. Сарни» (УНДО); другим — колишній учитель із Сарн Василь Раєвський. Той самий список 25 жовтня надрукувало львівське «Діло».',
     's': 'Свобода (Львів), 9.11.1930', 'u': polona('d798cce3-1631-42c7-81c8-0e61e14c7906', 1),
     'more': [['Архів преси', 'presa.html?id=1930-11-09-svoboda-ukrainskyi-blok-berezhnytsia']]},
]
# Mazowiecka Biblioteka Cyfrowa і RCIN (прохід libs2, див. dzherela.md)
gnote('dubrovytsia', 'Перелік шпиталів Волинського округу в «Dziennik Urzędowy Zarządu Cywilnego Ziem Wschodnich» 1919 року (№ 35) називає в Дубровиці, тоді Рівненського повіту, сільський шпиталь на 20 ліжок.',
      'Dziennik Urzędowy Zarządu Cywilnego Ziem Wschodnich, 1919, № 35, с. 819', mbc(5686, 3767))
gnote('dubrovytsia', 'Перелік православних парафій, оголошений у віснику Міністерства віросповідань і освіти 15 грудня 1924 року, називає в Сарненському повіті, серед інших, парафії Бережниця (з філією в Кураші), Ремчиці, дві парафії в Дубровиці — Різдва Богородиці (у тексті «Dąbrowica W.») і святого Миколая, Залішани, Грані й Бережки; у Столінському повіті — Висоцьк, Велюнь і Бухличі (з філією в Удрицьку).',
      'Dziennik Urzędowy Ministerstwa Wyznań Religijnych i Oświecenia Publicznego, 1924, № 20, поз. 203', mbc(18554, 16097))
for _pid in ('vysotsk', 'udrytsk', 'veliun', 'remchytsi', 'zalishany', 'hrani', 'berezhky', 'berezhnytsia', 'kurash'):
    gnote(_pid, 'Перелік православних парафій 15 грудня 1924 року: у Сарненському повіті — Бережниця (з філією в Кураші), Ремчиці, дві парафії в Дубровиці, Залішани, Грані, Бережки; у Столінському — Висоцьк, Велюнь і Бухличі (з філією в Удрицьку).',
          'Dziennik Urzędowy Ministerstwa Wyznań Religijnych i Oświecenia Publicznego, 1924, № 20, поз. 203', mbc(18554, 16097))
gnote('dubrovytsia', 'Торгові дні. Календар Каспра Войнара на 1929 рік пише, що в Дубровиці малі торги бувають щопонеділка й щоп’ятниці. Офіційний «Rozkład terminów targów» на 1933 рік так само позначає для Дубровиці понеділок і п’ятницю.',
      'Wielki Ilustrowany Kalendarz Powszechny Kaspra Wojnara na rok 1929; Rozkład terminów targów … na rok 1933', rcin(31253, 38555))
gnote('berezhnytsia', 'Календар Каспра Войнара на 1929 рік називає в Бережниці малі торги 15 лютого, 21 березня, 6 і 22 травня, 12 липня, 21 вересня й 19 грудня.',
      'Wielki Ilustrowany Kalendarz Powszechny Kaspra Wojnara na rok 1929', rcin(31253, 38555))
gnote('dubrovytsia', 'Варшавський лікарський календар на 1929 рік: Сарненська повітова каса хворих (3 650 членів) мала шість амбулаторій — у Сарнах, Рокитному, Клесові, Рафалівці, Дубровиці й Володимирці.',
      'Warszawski Kalendarz Lekarski na r. 1929, cz. 3', mbc(40974, 38659))
gnote('bile', 'Варшавський лікарський календар на 1929 рік: Столінська повітова каса хворих (2 548 членів) мала, серед інших, амбулаторію в Білій над Горинню.',
      'Warszawski Kalendarz Lekarski na r. 1929, cz. 3', mbc(40974, 38659))
gnote('dubrovytsia', 'Водогін і каналізація. У жовтні–листопаді 1938 року «Wołyńskie Wiadomości Techniczne» надрукували складений Регіональним бюро Волинського воєводського управління перелік міст, де найближчими роками треба було зробити вимірювання, план забудови, водогін і каналізацію. Дубровицю там описано як місцевий торговий осередок із деревною промисловістю; населення — 7 427 осіб за переписом 1931 року і 7 774 у 1938 році, через 30 років очікували 13 тисяч; на ці роботи потрібно було 28 тисяч злотих. Таблиця майбутніх інвестицій 1939 року оцінює будову водогону в Дубровиці приблизно в 400 тисяч злотих, а каналізації — у 480 тисяч.',
      'Wołyńskie Wiadomości Techniczne, 1938, № 10–11; 1939, № 7', mbc(43510, 37887))
gnote('dubrovytsia', 'Рецензент путівника по Волині в журналі Волинської округи Польського краєзнавчого товариства «Ziemia Wołyńska» (1938, № 6/7) дорікав авторові, що той не згадав «цікавих стукових вівтарів» у колишньому піарському костелі Дубровиці, «єдиних такого типу на Волині».',
      'Ziemia Wołyńska, 1938, № 6/7, с. 102', mbc(35415, 30305))
gnote('dubrovytsia', 'У 1932 році волинський воєводський консерватор збирав фотографії давніх портретів для видання. Католицький тижневик «Życie Katolickie» називає серед уже сфотографованих портрети Дольських і кількох священників у костелі в Дубровиці, а також збірки Плятерів із Дубровиці, які тоді зберігалися в Осєцьку (Варшавське воєводство).',
      'Życie Katolickie, 16.10.1932', mbc(99007, 94112))
add_g('zarichchia', 'Брестський тижневик залізничників «Kolejowiec Kresowy» 31 липня 1922 року писав, що вузькоколійка Любешів — Кухецька Воля — Дубровиця з колією 600 мм «напівнечинна»: рух є лише на відтинку, який експлуатує Радомська дирекція, — до Кухецької Волі й Дубровиці.',
      'Kolejowiec Kresowy, 31.07.1922, с. 3', mbc(115461, 106998))
gnote('berezhnytsia', 'Ксьондз Ф. Собольовський, автор нарису «Dzieje kościoła parafialnego w Bereźnicy na Wołyniu» («Rocznik Wołyński», т. 7, 1938), пише, що 1927 року буря завалила старий дах, прогнилу дерев’яну стелю й арку між пресвітерієм і навою костелу святого Рафаїла Архангела; парох Владислав Манке відновив стелю й перекрив увесь костел оцинкованою бляхою. Парохами після 1918 року він називає Мечислава Моравця (до 1919), Владислава Бєлецького (до 1923), Владислава Манке (до 1933), а далі — себе. У нарисі є знімки костелу із заваленим дахом і зруйнованого інтер’єру 1927 року.',
      'Rocznik Wołyński, т. 7 (1938), с. 88–138', rcin(14716, 7666))
gnote('kurash', 'Ксьондз Ф. Собольовський у нарисі про парафію в Бережниці («Rocznik Wołyński», т. 7, 1938) описує класицистичну каплицю в Кураші з трьома вівтарями, амвоном і органом і пише, що їй тоді загрожувала руїна; у нарисі є її знімок.',
      'Rocznik Wołyński, т. 7 (1938), с. 130–131', rcin(14716, 7666))

# ─── Прохід diaspora (17.12.2026): еміграційна періодика на diasporiana.org.ua (текстовий шар DjVu/PDF); див. dzherela.md ───
_TRZ = 'Тризуб (Париж)'
EVENTS += [
    {'d': '1929-05-19', 'p': ['berezhnytsia'], 't': 'Свято «Просвіти» в Бережниці',
     'x': 'Паризький тижневик «Тризуб» 30 червня 1929 року передрукував повідомлення львівського «Нового часу» (10 червня): 19 травня в містечку Бережниця Сарненського повіту свято «Просвіти» влаштувала місцева читальня, заснована кілька місяців перед тим за статутом Берестейської «Просвіти». Газета пише, що дозвіл на свято дістали «з великими труднощами». Організатори на чолі з Авеніром Коломийцем домовилися з господарем, щоб на його землі поставити тимчасовий барак: люди зносили дерево, збудували сцену й залу з лавками на 500 осіб і накрили її простирадлами та ряднами. Зранку відправили службу Божу, по обіді в читальні — молебень, а ввечері були промови А. Коломийця й голови Львівської «Просвіти» М. Галущинського, виступи хору й вистава «По ревізії» Кропивницького; закінчили українським гімном.',
     's': _TRZ + ', 30.06.1929, с. 24', 'u': dsp(28969, 18),
     'more': [['Архів преси', 'presa.html?id=1929-06-30-tryzub-sviato-prosvity-berezhnytsia']]},
    {'d': '1925', 'p': ['dubrovytsia'], 't': 'Дяк Тиміш Сінельник і церковний хор',
     'x': 'Автор, що підписався «О. Волинець», у вінніпезькому збірнику «Літопис Волині» 1988 року згадує, що після війни, коли Волинь зайняло польське військо, до Свято-Миколаївської церкви в Дубровиці прибув дяк Тиміш Сінельник, колишній старшина української армії. Волинець пише, що Сінельник створив церковний хор, який виступав і на національних святах, школу співу для дітей, щороку влаштовував свята Шевченка й був політично активний у Дубровиці та в усьому Сарненському повіті. За його словами, повітове староство в Сарнах заборонило Сінельникові жити в Сарненському повіті й призначило йому місцем проживання Сохачів біля Варшави; клопотання Володимира Оскілка в Міністерстві внутрішніх справ не допомогли. У Сохачеві, як автор прочитав в українській пресі, Сінельник поставив «Наталку Полтавку». Року Волинець не називає; Оскілко загинув 1926 року, тож заборона сталася раніше. Інших джерел про Сінельника поки не знайдено.',
     's': 'Літопис Волині (Вінніпег), ч. 15 (1988), с. 123–124', 'u': dsp(23126, 124),
     'more': [['Архів преси', 'presa.html?id=1988-litopys-volyni-prygorynska-respublika']]},
]
ev_add('Бібліотеки «Просвіти»',
       'Паризький «Тризуб» 12 лютого 1928 року, передруковуючи луцьку «Українську ниву» (ч. 8), назвав Дубровицю серед місць на Поліссі, де берестейська «Просвіта» відчинила нові бібліотеки-читальні (разом із Немовичами, Сарнами та іншими); чи йдеться про місто, чи про село, з повідомлення не видно.',
       [[_TRZ + ', 12.02.1928, с. 21', dsp(28880, 21)],
        ['Архів преси: «Тризуб» 12.02.1928', 'presa.html?id=1928-02-12-tryzub-biblioteky-prosvity-polissia']])
gnote('kurash', 'Біограф В. Огородник у вінніпезькому «Літописі Волині» (ч. 19–20, 1999) пише, що співак Павло Селезіон (народився 6 листопада 1907 року в Кураші в родині службовця графа, якого біограф називає Катовським) закінчив народну школу в Кураші й українську вищу початкову школу в Сарнах. Повернувшись до Кураша, він дописував до волинських українських газет, грав у театральному гуртку, співав у церковному хорі, домагався українізації богослужіння й допомагав селянам, що судилися з графом за сервітути. Огородник пише, що після плебісциту за українську школу в навколишніх селах Селезіона почала переслідувати поліція, і він виїхав до Кременця; до 1930 року співав у хорі Дмитра Котка, а з 1931 року жив у Німеччині. Селезіон друкувався під псевдонімами Волиняк і Волинець.',
      'Літопис Волині, ч. 19–20 (1999), с. 311–312', dsp(24272, 312))
gnote('dubrovytsia', 'Інженер, що підписався «І. Б.», у листі про Горинь, надрукованому у вінніпезькому «Літописі Волині» 1956 року, пише, що офіційно Горинь вважали судноплавною від гирла до Дубровиці, а вище — придатною лише для сплаву; насправді сплаву було мало, а судноплавство існувало тільки в 1937–1938 роках, по кілька тижнів навесні. Він згадує залізничний міст «Случ-Домбровиця» і «Домбровицький» дорожній міст від містечка до станції; за 4 км нижче від нього в Горинь впадає Случ.',
      'Літопис Волині, ч. 3 (1956), с. 81–83', dsp(23920, 83))

# ─── Прохід diaspora2 (19.12.2026): решта еміграційної періодики й книжки (мемуари, історія) на diasporiana.org.ua; див. dzherela.md ───
_VK8 = 'Віра й Культура (Вінніпег), ч. 8 (1990–1994)'
_VK8A = ['Архів преси', 'presa.html?id=1994-vira-j-kultura-rozhko-berezhnytsia']
EVENTS += [
    {'d': '1937-08-15', 'p': ['berezhnytsia'], 't': 'Відкриття «Просвітянської хати» в Бережниці',
     'x': 'Володимир Рожко в нарисі «Дорогами Полісся» (вінніпезький журнал «Віра й Культура», 1994) пише, що після закриття «Просвіти» в Бережниці 1937 року відкрили філію «Просвітянської хати», і цитує луцьке «Волинське слово» (ч. 27 від 12 вересня 1937 року). Газета писала, що 15 серпня 1937 року на відкриття приїхали голова Українського волинського об’єднання посол Степан Скрипник і посол о. Мартин Волков; люди зустріли їх хлібом-сіллю, від громади вітав Пилип Дячок, від хору ВУО — 13-річна Надія Паращук. На організаційних зборах до Ради «Просвітянської хати» обрали Мусія Юрчука (голова), Марка Брижа (заступник), Пилипа Дячка (секретар), Гриця Никитюка (скарбник), Якова Кедрука, Опанаса Іовця й Івана Дячка.',
     's': _VK8 + ', с. 125–126', 'u': dsp(21633, 125), 'more': [_VK8A]},
    {'d': '1937-05-18', 'p': ['berezhnytsia'], 't': 'Парафіяни Бережниці просять іншого священика',
     'x': 'Рожко пише, що в Державному архіві Волинської області (ф. 60, оп. 1, спр. 9, арк. 256–257) зберігається прохання вірних Різдво-Богородичного храму в Бережниці до архієпископа Поліського й Пінського Олександра від 18 травня 1937 року: «Забрати з храму отця Якова Іщука» і призначити священика, який шанував би «святощі релігійні й національні почуття» парафіян.',
     's': _VK8 + ', с. 128', 'u': dsp(21633, 127), 'more': [_VK8A]},
]
gnote('berezhnytsia', 'Володимир Рожко в нарисі 1994 року («Віра й Культура», Вінніпег) пише, що філію «Просвіти» в Бережниці заснували Авенір Коломієць і о. Мартин Волков. При ній, як він пише, діяли хор, аматорський гурток, читальня й товариство тверезості «Відродження», відзначали Шевченківські дні, свята Крут і Базару; душею філії він називає Мусія Юрчука, Трифона Сікідана, Семена Яковця й Тетяну Волкову. Серед членів луцького Товариства ім. Петра Могили (засноване 1931 року) Рожко називає жителів Бережниці Мартина Волкова, Івана Антончика, Юрія Васильчика, Пилипа Дячка й Трифона Сікідана і посилається на справу Державного архіву Волинської області (ф. 63, оп. 1, спр. 9, арк. 6).',
      _VK8 + ', с. 125', dsp(21633, 124))
gnote('berezhnytsia', 'Рожко пише, що о. Мартин Волков, білорус за національністю, першим на Сарненщині почав правити службу Божу українською мовою і був обраний послом до Сейму від Сарненщини, а з другої половини 1935 року був настоятелем Почаєво-Богородичного храму в Сарнах і благочинним. Він цитує лист Волкова до посла Сергія Тимошенка від 28 травня 1936 року: о. Віталій Бабич попереднього року «відмовивсь від Бережниці, бо там "український дух"». Старожилка Євдокія Кюрначевська-Яніцька розповіла Рожкові 1994 року, що її батько довго був старостою містечка і що вона серед інших зустрічала в Бережниці посла Степана Скрипника.',
      _VK8 + ', с. 127, 134–135', dsp(21633, 126))
gnote('kurash', 'Рожко пише, що в 1930-х роках Бережницю відвідав професор Іван Огієнко. У сусідньому Кураші він знайшов у церковному архіві рукописне українське Євангеліє, а житель села Семен Яковець подарував йому знайдену ним срібну монету із зображенням князя Володимира Великого.',
      _VK8 + ', с. 126', dsp(21633, 125))
gnote('vysotsk', 'Рожко в нарисі 1994 року пише, що серед членів луцького Товариства ім. Петра Могили (Державний архів Волинської області, ф. 63, оп. 1, спр. 9, арк. 6) були й жителі Висоцька, зокрема настоятель місцевого храму о. Юрій Вечорек. Він переказує «Нарис історії Української Православної Церкви» Івана Власовського: о. Вірослав Тхоржевський, який з весни 1928 року правив українською мовою в Камені-Шляхетську, після заборони служити жив на своєму хуторі біля Висоцька над Горинню; 1938 року його позбавили польського громадянства, і поліція його виселила.',
      _VK8 + ', с. 121–122', dsp(21633, 120))

# ─── Прохід mloda (17.12.2026): «Młoda Wieś — Молоде село» (Волинський союз сільської молоді, 1929–1939; MBC, Podlaska BC, BCUL), прочитано всі доступні номери; див. dzherela.md ───
_MW = 'Młoda Wieś — Молоде село'
def pbc(pub, ed): return 'https://pbc.biaman.pl/dlibra/publication/%s/edition/%s/content' % (pub, ed)
EVENTS += [
    {'d': '1935-03-06', 'p': ['orvianytsia', 'dubrovytsia', 'berezhnytsia', 'mochulyshche', 'vorobyn'], 't': 'Гурток сільської молоді в Орв’яниці',
     'x': 'Член гуртка Якуб Васькевич у часописі Волинського союзу сільської молоді «Młoda Wieś — Молоде село» (20 квітня 1935 року) пише, що гурток сільської молоді в Орв’яниці заснували в лютому 1931 року. Того ж року десять його членів уперше виростили на конкурсних ділянках кормові буряки, яких у селі раніше не сіяли (їх називали «панськими», бо їх вирощували у фільварках, як-от у Мочулищі й Воробині), і показали їх на повітовій виставці в Сарнах 9 жовтня 1931 року. За рільниче навчання 1934 року Волинська рільнича палата дала гуртку першу воєводську нагороду — 150 зл. на будову Народного дому. 6 березня 1935 року гурток відправив через Касу торгову до Варшави вагон волів: за пару, пише автор, отримали 417 зл., тоді як на місці пропонували 340 зл. Будівельний матеріал на Народний дім подарувала гміна Дубровиця, камінь на фундамент привезли з Бережниці, Повітовий союз сільської молоді в Сарнах дав 50 зл. Того ж 1935 року часопис назвав гурток в Орв’яниці першим на Волині за кількістю зібрань самоосвіти за 1934 рік — 45.',
     's': _MW + ', 20.04.1935, с. 8–10', 'u': mbc(116328, 107328),
     'more': [[_MW + ', 5.06.1935, с. 10', pbc(24161, 23101)],
              ['Архів преси', 'presa.html?id=1935-04-20-moloda-wies-orvianytsia-hurtok'],
              ['Архів преси: 45 зібрань самоосвіти', 'presa.html?id=1935-06-05-moloda-wies-orvianytsia-zibrannia']]},
    {'d': '1937-10-14', 'p': ['dubrovytsia', 'berezhnytsia'], 't': 'Виставки рільничого навчання в Дубровиці й Бережниці',
     'x': 'За переліком у «Młoda Wieś — Молоде село» (5 жовтня 1937 року) виставка рільничого навчання для семи місцевостей мала відбутися в Дубровиці 14 жовтня 1937 року, а в Бережниці, теж для семи місцевостей, — 17 жовтня. У січні 1938 року часопис надрукував знімок «Фрагмент виставки рільничого навчання в Дубровиці». У лютому 1938 року він повідомив, що Волинська рільнича палата дала головну воєводську колективну нагороду за рільниче навчання 1937 року гуртку сільської молоді в Дубровиці (89 зібрань самоосвіти); нагородою була сівалка для городини.',
     's': _MW + ', 5.10.1937, с. 29', 'u': pbc(24169, 23109),
     'more': [[_MW + ', 5.01.1938, с. 7 (знімок)', mbc(116332, 107330)],
              [_MW + ', 20.02.1938, с. 9', mbc(116335, 107333)],
              ['Архів преси: перелік виставок', 'presa.html?id=1937-10-05-moloda-wies-vystavky-dubrovytsia-bereznica'],
              ['Архів преси: знімок виставки', 'presa.html?id=1938-01-05-moloda-wies-vystavka-dubrovytsia-foto'],
              ['Архів преси: нагорода', 'presa.html?id=1938-02-20-moloda-wies-nahoroda-dubrovytsia']]},
    {'d': '1937-11-11', 'p': ['selets'], 't': 'Гурток сільської молоді в Сельці',
     'x': 'Член гуртка А. Петрушка в «Młoda Wieś — Молоде село» (20 січня 1938 року) пише, що за рік у гуртку тричі міняли управу: у гміні казали, що біля світлиці батьки стережуть дочок, а на постерунку гурток називали «Koło kradzieży», хоча, пише автор, «ніяких гріхів за нами не водилось». Причину він бачить у солтисі; коли солтисом став колишній член гуртка Черпак, робота пішла краще: молодь збирається у світлиці читати й співати, гарно відсвяткувала День Незалежності 11 листопада й того ж дня засадила деревами сільський цвинтар. Павло Черпак, член гуртка й вихованець рільничої школи в Сарнах-Доротичах, у лютому 1938 року описав, як на Різдво 1937 року гурток, склавшись по кількадесят грошів, улаштував у світлиці ялинку й спільну вечерю з колядами, на яку запросили керівничку народної школи.',
     's': _MW + ', 20.01.1938, с. 15', 'u': mbc(116333, 107331),
     'more': [[_MW + ', 20.02.1938, с. 18', mbc(116335, 107333)],
              ['Архів преси: «До кращого»', 'presa.html?id=1938-01-20-moloda-wies-selets-do-krashchoho'],
              ['Архів преси: «Як ми пересвяткували свята»', 'presa.html?id=1938-02-20-moloda-wies-selets-sviata']]},
    {'d': '1938-11-20', 'p': ['orvianytsia'], 't': 'Господарство Антіна Краська в Орв’яниці',
     'x': 'Колишній учень рільничої школи в Сарнах-Доротичах Антін Красько у «Młoda Wieś — Молоде село» (20 листопада 1938 року) описав, що зробив у батьківському господарстві за три роки після школи: прорізав вікно в оборі й поставив корів на ланцюги, привів зі шкільного господарства породистого червоного бугая, засіяв штучне пасовище, запровадив сівозміну, льон, городину, сад, пасіку й плантацію полуниць, веде рільничу рахунковість. Красько пише, що він провідник місцевого гуртка сільської молоді, що допоміг заснувати кооперативну молочарню, яка діяла вже півтора року; був її скарбником, а тепер у наглядовій раді. Статтю проілюстровано знімком «Екскурсія учнів у господарстві колишнього вихованця — колеги А. Краська в Орв’яниці». У березні 1939 року Волинська рільнича палата нагородила за самоосвіту 1938 року Антонія Краська й гурток сільської молоді в Орв’яниці.',
     's': _MW + ', 20.11.1938, с. 10–11', 'u': mbc(116352, 107347),
     'more': [[_MW + ', 20.03.1939', pbc(24165, 23105)],
              ['Архів преси', 'presa.html?id=1938-11-20-moloda-wies-krasko-orvianytsia'],
              ['Архів преси: нагороди 1939 року', 'presa.html?id=1939-03-20-moloda-wies-nahorody-krasko-orvianytsia']]},
    {'d': '1939-01-14', 'p': ['dubrovytsia', 'orvianytsia', 'selets', 'kolky', 'berestia'], 't': 'Конференція гуртків сільської молоді в Дубровиці',
     'x': '14 січня 1939 року в залі пожежної сторожі в Дубровиці зібралися близько 50 членів гуртків сільської молоді з Дубровиці, Орв’яниці, Сельця, Колок і Берестя; гурток із Сельця прибув у повному складі й співав хором. Звіт у «Młoda Wieś — Молоде село» пише, що в Орв’яниці зібрання самоосвіти відбуваються тричі на тиждень; гурток у Сельці провів курси крою й шиття та ткацтва, допоміг заснувати рільничий гурток і планував участь в організації молочарського кооперативу; дубровицький гурток — «чи не єдиний на Волині», що працює в містечку, де люди «наполовину рільники, а наполовину ремісники»; гурток у Бересті після кількох років роботи занепав. Наради тривали з 13-ї до 18-ї години.',
     's': _MW + ', 20.01.1939, с. 13', 'u': mbc(116363, 107351),
     'more': [['Архів преси', 'presa.html?id=1939-01-20-moloda-wies-konferentsiia-dubrovytsia']]},
]
gnote('berezhnytsia', 'Стаття «Obrzędy ludowe na Wołyniu w okresie Bożego Narodzenia» в часописі «Młoda Wieś» (Рівне, 23 грудня 1933 року), зібрана слухачами курсу Волинського союзу сільської молоді, пише, що в Бережниці Різдво святкують два, три й навіть чотири дні.',
      _MW + ', 23.12.1933, с. 2', mbc(116317, 107325))
gnote('berestia', 'У «Młoda Wieś — Молоде село» за 20 лютого 1938 року надруковано допис Ф. Попка, члена гуртка сільської молоді в Бересті, із закликом до молоді вчитися й вступати до гуртка. На конференції в Дубровиці 14 січня 1939 року про гурток у Бересті сказали, що він після кількох років роботи занепав.',
      _MW + ', 20.02.1938, с. 13', mbc(116335, 107333))
gnote('nyvetsk', 'Гуртки сільської молоді в Нивецьку, Ясинці й Орв’яниці значаться в списку передплатників «Młoda Wieś — Молоде село» Сарненського повіту (20 червня 1938 року). Навесні 1939 року гурток у Нивецьку (у списку — «Niwcek») вніс 52 зл. на Фонд національної оборони й Позику протиповітряної оборони.',
      _MW + ', 20.06.1938', mbc(116344, 107341))
gnote('yasynets', 'Гурток сільської молоді в Ясинці значиться в списку передплатників «Młoda Wieś — Молоде село» Сарненського повіту (20 червня 1938 року).',
      _MW + ', 20.06.1938', mbc(116344, 107341))
gnote('pratsiuky', 'Гурток сільської молоді в Працюках вніс 6 зл. на Фонд національної оборони й Позику протиповітряної оборони (список у «Młoda Wieś — Молоде село», 5 травня 1939 року).',
      _MW + ', 5.05.1939', mbc(116367, 107354))

gnote('hrani', 'Довідник 1935 року в переліку землевласників Сарненського повіту називає Теодора Брунса, маєток Грані, пошта Дубровиця.',
      'Informator Województw … Spis lekarzy i obywateli ziemskich, 1935, с. 64', 'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=biblioteki&ksiega=biblioteki-pbc-informator-wojewodztw-1935&skan=37')
gnote('vorobyn', 'Довідник 1935 року в переліку землевласників Сарненського повіту називає графа Броель-Плятера, маєток Воробин, пошта Дубровиця.',
      'Informator Województw … Spis lekarzy i obywateli ziemskich, 1935, с. 64', 'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=biblioteki&ksiega=biblioteki-pbc-informator-wojewodztw-1935&skan=37')

# ─── Нотатки до окремих місць ───────────────────────────────────
NOTES = {
    'litvytsia': 'У переписі 1921 року село записано як Litwisk.',
    'chylin': 'У переписі 1921 року Хилін окремо не рахували: його мешканців записано разом із селом Удрицьк.',
    'udrytsk': 'Разом з Удрицьком перепис записав і мешканців Хиліна.',
}

# ─── Перевірки й підсумки ───────────────────────────────────────
pop_same = [pid for pid, c in CENSUS.items() if PL[pid].get('pop') and any(r['T'] == PL[pid]['pop'] for r in c['rows'])]

OUT = {
    'census': {'s': 'Skorowidz miejscowości Rzeczypospolitej Polskiej, т. 8: Województwo poleskie (1924)', 'u': polona(CENSUS_OBJ, 77), 'p': CENSUS, 'same': sorted(pop_same)},
    'schools': {'s': 'Szkoły powszechne w Rzeczypospolitej Polskiej w roku szkolnym 1925/26 (1927)', 'u': polona(SCHOOL_OBJ, 507), 'p': SCHOOLS},
    'polls': {'s': 'Оголошення про поділ Сарненського повіту на виборчі обводи до Сейму й Сенату (грудень 1927)', 'u': POLL_URL, 'd': POLLS},
    'firms': {'s': 'Obwieszczenia Publiczne і Monitor Polski, 1926–1939', 'p': FIRMS},
    'voters': {'s': 'Списки виборців 1938 року, ДАРО, ф. 263', 'p': VOTERS, 'sur': SURNAMES},
    'press': {'p': PRESS},
    'photos': {'p': PHOTOS},
    'events': sorted(EVENTS, key=lambda e: e['d']),
    'guide': GUIDE,
    'parish': {'p': PARISH, 's': EL[0], 'u': EL[1]},
    'notes': NOTES,
}
js = '/* Мапа «Міжвоєнний період»: перепис 1921, школи 1925, вибори 1928, торговельний реєстр, виборці 1938, преса й фото. Згенеровано tools/mizhvoiennia/build.py */\nwindow.MAPA_LAYERS = ' + json.dumps(OUT, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(rp('mapa-1929-layers.js'), 'w', encoding='utf-8').write(js)

print('census', len(CENSUS), 'schools', len(SCHOOLS), 'polls', len(POLLS), 'firms', sum(len(v) for v in FIRMS.values()),
      'voters', sum(v['n'] for v in VOTERS.values()), 'press', sum(len(v) for v in PRESS.values()), 'photos', sum(len(v) for v in PHOTOS.values()),
      'events', len(EVENTS), 'bytes', len(js.encode()))
print('address-book pop == census row:', pop_same)
print('no census:', [p for p in PL if p not in CENSUS])
