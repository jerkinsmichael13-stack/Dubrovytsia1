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
    ('Bereście', 'wieś'): 'berestia', ('Dąbrowica', 'wieś'): 'dubrovytsia', ('Hrycki', 'wieś'): 'hrytsky',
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
ROW_LABEL = {('dubrovytsia', 'wieś'): 'Село Дубровиця', ('berezhnytsia', 'kol.'): 'Колонія Нова Бережниця',
             ('dubrovytsia', 'm-ko'): 'Містечко'}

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
    {'no': 38, 'seat': 'dubrovytsia', 'at': 'школа в Дубровиці', 'v': [], 'x': 'село Дубровиця без вулиць Шпитальної, Гмінної, Емілії Плятер і Костельної; осада Заріччя, залізнична станція', 'u': POLL_URL},
    {'no': 39, 'seat': 'dubrovytsia', 'at': 'управа гміни в Дубровиці', 'v': ['vorobyn', 'mochulyshche', 'ostrivtsi'], 'x': 'вулиці Шпитальна, Гмінна, Міцкевича, Емілії Плятер і Костельна, ґаївки Дукарівка й Каравиця, лісничівки', 'u': POLL_URL},
    {'no': 40, 'seat': 'selets', 'at': 'школа в Сельці', 'v': ['selets', 'yasynets'], 'x': 'ґаївка Ровчаки, лісничівка Судова', 'u': POLL_URL2},
    {'no': 41, 'seat': 'kryvytsia', 'at': 'школа в Кривиці', 'v': ['kryvytsia', 'zalishany', 'litvytsia'], 'x': 'Яцулі, цегельня, тартак «Гать», смолярня Вонячівка', 'u': POLL_URL2},
    {'no': 42, 'seat': 'nyvetsk', 'at': 'школа в Нивецьку', 'v': ['nyvetsk', 'pratsiuky', 'hrytsky'], 'x': 'хутір Єзерських, смолярня, ґаївки', 'u': POLL_URL2},
    {'no': 43, 'seat': 'krupove', 'at': 'школа в Крупові', 'v': ['krupove', 'berestia'], 'x': '', 'u': POLL_URL2},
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
VMAP = {'Дубровиця': 'dubrovytsia', 'Заріччя (ст. Дубровиця)': 'dubrovytsia', 'Бережниця': 'berezhnytsia',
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
PLACE_KW = [('Закордот', 'vysotsk'), ('вбивстві Плятерів', 'vorobyn'), ('Сохів', 'sokhy'), ('Сохи', 'sokhy'), ('Лютинськ', 'liutynsk'), ('Сельцях', 'selets'), ('Сельці', 'selets'),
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
PHOTO_PLACE = {'Колки': 'kolky', 'Висоцьк': 'vysotsk', 'Берестя': 'berestia', 'Жадень': 'zhaden'}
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
    {'d': '1924-10-14', 'p': ['dubrovytsia'], 't': 'Споживчий кооператив «Горинь»',
     'x': 'Кооператив вписано до реєстру окружного суду в Луцьку. 1926 року він відкрив відділ у Білому. 21 жовтня 1933 року загальні збори кооперативу ухвалили оголосити банкрутство.',
     's': 'Społem, 15.01.1925', 'u': 'https://polona.pl/item-view/7767f5b3-7192-4d7f-8e5c-e8e5cba559e1?page=24'},
    {'d': '1925-12-01', 'p': [], 'L': 'schools', 't': 'Перелік шкіл',
     'x': 'Головний статистичний уряд Польщі описав усі загальні школи країни станом на 1 грудня 1925 року.',
     's': 'Szkoły powszechne w roku szkolnym 1925/26 (1927)', 'u': polona(SCHOOL_OBJ, 507)},
    {'d': '1926-05-25', 'p': ['dubrovytsia'], 't': 'Шкіряна фабрика «Garbopol»',
     'x': 'Товариство вписано до торговельного реєстру: вичинка шкір і торгівля шкірами. Адреса — Заріччя, 10.',
     's': 'Obwieszczenia Publiczne, 15.09.1926', 'u': 'https://polona.pl/item-view/4f82249b-142f-4713-9cd6-7765d7c36ea5?page=16'},
    {'d': '1927-01', 'p': ['dubrovytsia', 'vorobyn'], 't': 'Земельна реформа',
     'x': 'Уряд оголосив список маєтків, з яких того року примусово викуповували землю для парцеляції. У Сарненському й Столинському повітах — 500 га з маєтку Дубровиця Вітольда Броель-Плятера.',
     's': 'Kurjer Warszawski, 9.01.1927', 'u': polona('35ddb697-714f-44ee-a353-81164d7c3494', 18)},
    {'d': '1927-06-23', 'p': ['dubrovytsia', 'mochulyshche'], 't': 'Ліс Плятерів і тартаки',
     'x': 'До реєстру вписано спілку Горація Геллера й Соломона Шерешевського з Варшави: рубка лісу в Дубровицьких добрах, тартак «Гать» у лісах маєтку й тартак біля станції.',
     's': 'Obwieszczenia Publiczne, 31.08.1927', 'u': 'https://polona.pl/item-view/c3c8e371-23eb-4059-b1b7-2e695a5dfb9d?page=39'},
    {'d': '1928-03-04', 'p': [], 'L': 'polls', 't': 'Вибори до Сейму й Сенату',
     'x': 'Сарненський повіт поділили на виборчі обводи. Голосували переважно в школах.',
     's': 'Оголошення про виборчі обводи, грудень 1927', 'u': POLL_URL},
    {'d': '1928-06-30', 'p': ['dubrovytsia'], 't': 'Нотаріус у Дубровиці',
     'x': 'Міністр юстиції створив у Дубровиці посаду нотаріуса. У лютому 1929 року нотаріусом призначили Людомира Бродовського.',
     's': 'Monitor Polski, 13.07.1928', 'u': 'https://polona.pl/item-view/4d2aade5-6d34-4cf8-aab9-e80957c8cd4c?page=0'},
    {'d': '1929-02', 'p': ['vorobyn'], 't': 'Цегельня й гуральня у Воробині',
     'x': 'Вітольд Броель-Плятер вписав до торговельного реєстру цегельню, гуральню й ректифікацію спирту в маєтку. В оголошенні вони значаться «від 1880 року».',
     's': 'Obwieszczenia Publiczne, 13.02.1929', 'u': 'https://polona.pl/item-view/4c37c7cd-e096-4696-a5e0-52e568b29ab8?page=23'},
    {'d': '1929', 'p': [], 'L': 'books', 't': 'Адресні книги',
     'x': 'Довідники «Księga Adresowa Polski» 1929 і 1930 років записали великих землевласників, ремісників, крамарів і млини в селах.',
     's': 'Księga Adresowa Polski 1929', 'u': ''},
    {'d': '1929-10', 'p': ['dubrovytsia', 'bile'], 't': 'Катастрофа на залізниці',
     'x': 'Газета «Robotnik» 13 жовтня 1929 року повідомила, що на перегоні Дубровиця — Біла зійшов з рейок мішаний поїзд: невідомі розкрутили рейки. Паровоз і тендер перекинулися, четверо залізничників дістали поранення, пасажири не постраждали.',
     's': 'Robotnik, 13.10.1929', 'u': polona('a3d5d5ad-ba99-41cb-9d24-8223b2260fc5', 6)},
    {'d': '1931-10-28', 'p': ['dubrovytsia'], 't': 'Електростанція Лейби Бармана',
     'x': 'Міністерство громадських робіт дало Лейбі Барману дозвіл на 20 років виробляти й розподіляти електроенергію в містечку й селі Дубровиця. Найвища ціна — 100 грошів за кіловат-годину для освітлення.',
     's': 'Monitor Polski, 9.12.1931', 'u': 'https://polona.pl/item-view/0a623b21-3422-4d37-a78c-159829b71b76?page=10'},
    {'d': '1931-10', 'p': ['mochulyshche'], 't': 'Паровий тартак «Гать»',
     'x': 'Тартак Броель-Плятера біля Мочулища вписано до реєстру, «від 1901 року». 1932 року його двигун мав 75 кінських сил.',
     's': 'Obwieszczenia Publiczne, 9.12.1931', 'u': 'https://polona.pl/item-view/e7be1dd8-bc9d-453e-a055-2eb4521ec2f8?page=106'},
    {'d': '1932-06', 'p': ['tryputnia'], 't': 'Торги в Трипутні',
     'x': 'З торгів продавали маєток Трипутня (235,84 га) зі спадщини Леонідаса де Леслі.',
     's': 'Obwieszczenia Publiczne, 9.04.1932', 'u': 'https://polona.pl/item-view/c0d1771e-4597-4457-ac2d-e56f89d50806?page=7'},
    {'d': '1933-04', 'p': ['remchytsi'], 't': 'Пожежа млина в Ремчицях',
     'x': 'Згорів моторний млин І. Шпіля і Й. Бейдера. Збитки газета оцінила понад 30 тис. злотих.',
     's': 'Kurjer Warszawski, 3.04.1933', 'u': 'https://polona.pl/item-view/a397ce6c-764a-4e7f-abb7-4aaa6fcbc8ba?page=4'},
    {'d': '1933', 'p': ['vorobyn'], 't': 'Державний жеребець у Воробині',
     'x': 'Вороний жеребець-плідник «Murzyn» 1924 року народження з Державних заводів розведення коней стояв на парувальному пункті у Воробині.',
     's': 'Ogiery reproduktory Państwowych Zakładów Chowu Koni, 1933', 'u': polona('c91d3f31-9324-47b0-8992-53e6d0f5ca4e', 27)},
    {'d': '1938', 'p': [], 'L': 'voters', 't': 'Списки виборців',
     'x': 'Поіменні списки виборців Дубровиці й навколишніх сіл з роком народження, заняттям і адресою.',
     's': 'ДАРО, ф. 263', 'u': 'vyborchi-1938.html'},
    {'d': '1939-03-10', 'p': ['dubrovytsia'], 't': 'Сільськогосподарський кооператив',
     'x': 'У Дубровиці вписано до реєстру сільськогосподарсько-споживчий кооператив: скуповування й збут продуктів його членів.',
     's': 'Poradnik Spółdzielni, 15.04.1939', 'u': 'https://polona.pl/item-view/2d5d5f39-54a7-42d6-9811-3bc583d05968?page=49'},
    {'d': '1939-05', 'p': ['osova', 'kolky'], 't': 'Скасування сервітутів',
     'x': 'Воєводський уряд оголосив намір скасувати сервітути в маєтках Осова — Карчемка (Іцка Вайнера та інших) і Колки — Залужжя (Анни Тушовської). Сервітути — права селян пасти худобу чи брати дрова на панській землі.',
     's': 'Monitor Polski, 31.05.1939', 'u': 'https://polona.pl/item-view/3ba27656-74cc-4519-a369-48df41794072?page=5'},
]
for e in EVENTS:
    for p in e['p']: assert p in PL, p
    e['y'] = int(e['d'][:4])

# ─── Путівники 1935–1936 ─────────────────────────────────────────
G35 = ('Przewodnik po Polesiu (1935)', polona('7c4dce10-963d-45e7-9f1b-f69042547b06', 109))
G36 = ('Szlaki wodne Polski, доповнення (1936)', polona('70bcaff8-194b-4c01-9067-48e20c415f86', 360))
GUIDE = {
    'vysotsk': [{'t': 'Путівник по Поліссю пише про Висоцьк: 3950 мешканців, гмінна управа, пошта й телеграф, постерунок поліції, аптека й лікар, православна парафія. Для приїжджих — дім для ночівлі А. Лопати (кімната 1 злотий за добу) і ресторан Гольдберга (обід 1,30 злотого). На пагорбі над містечком стоять панські будинки — там, де колись був замок.', 's': G35[0], 'u': G35[1]},
                {'t': 'Річковий путівник 1936 року відзначає у Висоцьку заїзд, палац і переправу через Горинь.', 's': G36[0], 'u': G36[1]}],
    'liutynsk': [{'t': 'Путівник радить Лютинськ етнографам: тут поліські риси добре видно в характері людей, строї, вишивці й звичаях. Подробиці може розповісти керівник школи Юзеф Ґурович — автор монографії про Лютинськ, яка лишилася в рукописі, бо на друк не було грошей.', 's': G35[0], 'u': G35[1]}],
    'dubrovytsia': [{'t': 'Річковий путівник 1936 року: містечко на 2900 мешканців, дорожній міст, станція на лінії Сарни — Лунинець, готель Готліба, костел піарів XVII століття, млин.', 's': G36[0], 'u': G36[1]}],
    'berestia': [{'t': 'Біля Берестя Горинь перетинає міст вузькоколійки.', 's': G36[0], 'u': G36[1]}],
    'selets': [{'t': 'У Сельці на Горині — млин.', 's': G36[0], 'u': G36[1]}],
    'orvianytsia': [{'t': 'В Орв’яниці на Горині — млин.', 's': G36[0], 'u': G36[1]}],
    'kurash': [{'t': 'У Кураші на Горині — млин.', 's': G36[0], 'u': G36[1]}],
    'veliun': [{'t': 'У Велюні через Горинь ходить пором.', 's': G36[0], 'u': G36[1]}],
    'bile': [{'t': 'У Білому через Горинь ходить пором.', 's': G36[0], 'u': G36[1]}],
    'udrytsk': [{'t': 'В Удрицьку — дерев’яна церква.', 's': G36[0], 'u': G36[1]}],
}

# ─── Нотатки до окремих місць ───────────────────────────────────
NOTES = {
    'litvytsia': 'У переписі 1921 року село записано як Litwisk.',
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
    'events': EVENTS,
    'guide': GUIDE,
    'notes': NOTES,
}
js = '/* Мапа «Міжвоєнний період»: перепис 1921, школи 1925, вибори 1928, торговельний реєстр, виборці 1938, преса й фото. Згенеровано tools/mizhvoiennia/build.py */\nwindow.MAPA_LAYERS = ' + json.dumps(OUT, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(rp('mapa-1929-layers.js'), 'w', encoding='utf-8').write(js)

print('census', len(CENSUS), 'schools', len(SCHOOLS), 'polls', len(POLLS), 'firms', sum(len(v) for v in FIRMS.values()),
      'voters', sum(v['n'] for v in VOTERS.values()), 'press', sum(len(v) for v in PRESS.values()), 'photos', sum(len(v) for v in PHOTOS.values()),
      'events', len(EVENTS), 'bytes', len(js.encode()))
print('address-book pop == census row:', pop_same)
print('no census:', [p for p in PL if p not in CENSUS])
