"""v8: extra data for the interactive plan (plan-mista-dod.js, window.PLAN_MISTA_DOD), built only from what is already on the site:
- per street line: length and positions of junctions along it (label placement between junctions);
- per street (modern name group): names of all periods, Polish forms found in the sources, how each form is tied to the street,
  press / police-report entries that name the street in Dubrovytsia, addresses 1926–1939 (trade register, institutions, voters 1938);
- market: addresses «Rynek …», notes;  unplaced addresses (streets not yet identified on the plan);
- landmarks: short facts from mapa-1929 notes, photos (photo-archive), press entries (presa), other pages.
usage: python3 v8_dod.py <site root> <data.js> <out dod.js>"""
import sys, os, json, re, csv, collections, math
import numpy as np, shapely
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from pyproj import Transformer
ROOT, DATA, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def rp(*a): return os.path.join(ROOT, *a)
Tu = Transformer.from_crs(4326, 32635, always_xy=True)
def tf(a): x, y = Tu.transform(a[:, 0], a[:, 1]); return np.c_[x, y]
D = json.loads(open(DATA).read().split('=', 1)[1].rstrip().rstrip(';'))
SL = [(shapely.transform(shape(f['geometry']), tf), f['properties']) for f in D['street_lines']['features']]
W = {'main': 12, 'ordinary': 9, 'lane': 6, 'road': 7}

# ---------- junctions along each line (metres from its start): [s, half-width of the other street (m), 1 = crossroads/through, 0 = T from one side]
def side(g, s, q):
    a = np.array(g.interpolate(max(0, s - 2)).coords[0]); b = np.array(g.interpolate(min(g.length, s + 2)).coords[0]); d = b - a
    return np.sign(d[0] * (q[1] - a[1]) - d[1] * (q[0] - a[0]))
JX = {}
for i, (g, p) in enumerate(SL):
    raw = []
    for j, (h, q) in enumerate(SL):
        if i == j or g.distance(h) > 1.0: continue
        ends = [e for e in (Point(h.coords[0]), Point(h.coords[-1])) if g.distance(e) < 1.0]
        hw = W.get(q['cls'], 7) / 2
        if ends:
            for e in ends:
                s = g.project(e)
                other = h.interpolate(min(6, h.length / 2) if e.equals(Point(h.coords[0])) else max(0, h.length - min(6, h.length / 2)))
                raw.append([s, hw, side(g, s, np.array(other.coords[0]))])
        else:
            x = g.buffer(0.01).intersection(h)
            if not x.is_empty: raw.append([g.project(x.centroid), hw, 9])      # line passing through
    raw.sort()
    out = []
    for r in raw:     # cluster within 3 m: crossroads if both sides present or a through line
        if out and r[0] - out[-1]['s'] < 3:
            o = out[-1]; o['hw'] = max(o['hw'], r[1]); o['sides'].add(r[2])
        else: out.append(dict(s=r[0], hw=r[1], sides={r[2]}))
    JX[p['id']] = [round(g.length, 1), [[round(o['s'], 1), o['hw'], 1 if (9 in o['sides'] or (1 in o['sides'] and -1 in o['sides'])) else 0] for o in out]]

# ---------- street groups (by modern name)
def gkey(p): return p['now'] or ''
GROUPS = collections.OrderedDict()
for g, p in SL:
    k = gkey(p)
    if not k: continue
    G = GROUPS.setdefault(k, dict(ids=[], len=0.0, cls=p['cls'], names={}))
    G['ids'].append(p['id']); G['len'] += g.length
    for per in ('pre1919', 'pl', 'ussr', 'now', 'jewish'):
        if p.get(per) and not G['names'].get(per): G['names'][per] = p[per]
# Polish forms in the 1920–1930s sources and how they are tied to a street of the plan
#   o = owner's table of names on the page; s = stated by a source on the site; n = same name as today (assumed, not proven)
FORMS = [
    (r'^(ul\.\s*)?Mickiew', 'Макарівська', 'Mickiewicza', 'o', 'польська назва — за таблицею назв власника сайту'),
    (r'^zauł\.?\s*Mickiew', 'Макарівська', 'завулок Mickiewicza', 'o', 'завулок від вулиці Міцкевича; котрий саме — невідомо'),
    (r'Makarowsk', 'Макарівська', 'Makarowska', 'n', 'назва з торговельного реєстру 1926–1927 рр. збігається з сучасною'),
    (r'^zaułek Makarowski', 'Макарівська', 'zaułek Makarowski', 'n', 'завулок від Макарівської; котрий саме — невідомо'),
    (r'Piłsudsk', 'вул. Шевченка', 'Piłsudskiego', 'o', 'польська назва — за таблицею назв власника сайту'),
    (r'(ul\.\s*)?Gminn', 'вул. Шевченка', 'Gminna', 's', '1935 року міська рада перейменувала вулицю Гмінну на вулицю Маршалка Пілсудського (Wołyń, 26.05.1935); Пілсудського — теперішня Шевченка за таблицею власника'),
    (r'^(ul\.\s*)?Now[ae]', 'Нова', 'Nowa', 'o', 'назва та сама в усі періоди'),
    (r'Sielic', 'вул. Селиця', 'Sielica', 'o', 'назва та сама в усі періоди'),
    (r'Krzyw', 'Крива', 'Krzywa', 'o', 'назва та сама в усі періоди'),
    (r'^zauł\.?\s*Jerozol', 'Спортивна', 'завулок Jerozolimski', 's', 'завулок від Єрусалимської; котрий саме — невідомо'),
    (r'Jerozol', 'Спортивна', 'Jerozolimska', 's', 'на сторінці: Спортивна раніше звалася Єрусалимською'),
    (r'Studniow', 'Колодязьна', 'Studniowa', 'n', 'Studniowa — «Колодязна»; так само підписано вулицю на плані з пам’яті'),
    (r'Worobińsk', 'Воробинська', 'Worobińska', 'n', 'назва збігається з сучасною'),
    (r'Szkoln', 'Шкільна', 'Szkolna', 'n', 'назва в перекладі збігається з сучасною — тотожність не перевірено'),
    (r'Pocztow', 'Поштова', 'Pocztowa', 'n', 'назва в перекладі збігається з сучасною — тотожність не перевірено'),
    (r'Nabrzeżn', 'Набережна', 'Nabrzeżna', 'n', 'назва в перекладі збігається з сучасною — тотожність не перевірено'),
]
MARKET = r'^(ul\.\s*)?Rynek|^Rynek|Hale Targowe|Rynek-Hale|^Ринок'
def tie(addr):
    a = addr.strip()
    if re.search(MARKET, a): return '__market', None
    for rx, k, form, how, note in FORMS:
        if re.search(rx, a, re.I): return k, (form, how, note)
    return None, None
def street_part(a):
    m = re.match(r'^(ul\.\s*)?3[\s-]*(go\s*)?Maja', a.strip())
    if m: return '3 Maja'
    a = re.sub(r'\s*(Nr\.?\s*)?\d+[\w/ -]*$', '', a.strip()).strip(' ,')
    return a or '—'

ADDR = collections.defaultdict(lambda: dict(firm=[], inst=[], vot=[]))
FORM_USED = collections.defaultdict(dict)
UNPL = collections.defaultdict(lambda: dict(firm=[], inst=[], vot=[]))
def add(kind, addr, rec):
    k, info = tie(addr)
    if k is None: UNPL[street_part(addr)][kind].append(rec); return
    ADDR[k][kind].append(rec)
    if info: FORM_USED[k][info[0]] = [info[1], info[2]]
def cat_of(w):
    w = w.lower()
    if 'аптек' in w: return 'pharm'
    if re.search(r'їдальн|пивн|кав|ресторан|горіл|вин', w): return 'food'
    if re.search(r'тартак|млин|олійн|електро|смоляр|завод|фабрик|деревин|експедитор', w): return 'ind'
    if re.search(r'м.ясо', w): return 'meat'
    return 'shop'
# 1) trade register (tools/mizhvoiennia/firms1926-1939.csv; the same records as on mapa-1929)
for r in csv.DictReader(open(rp('tools', 'mizhvoiennia', 'firms1926-1939.csv'), encoding='utf-8-sig')):
    if r['place_id'] != 'dubrovytsia' or not r['address'].strip(): continue
    a = r['address'].strip()
    if re.search(r'stacj', a): continue    # station: off the plan
    rec = dict(n=r['owner_uk'] or r['firm_pl'], w=r['business_uk'], a=a, y=r['pub_date'][:4], d=r['pub_date'], c=cat_of(r['business_uk']),
               s=r['source_title'], u=r['source_url'], x=r['note'])
    add('firm', a, rec)
# 2) institutions and firms named with an address in the notes of mapa-1929 (guide, Dubrovytsia) — transcribed from those notes
G29 = json.loads(open(rp('mapa-1929-layers.js')).read().split('=', 1)[1].rstrip().rstrip(';'))['guide']['dubrovytsia']
def gsrc(substr):
    for o in G29:
        if substr in o['t']: return o.get('s', ''), o.get('u', '')
    raise SystemExit('note not found: ' + substr)
s_tel, u_tel = gsrc('телефонних абонентів 1932/33'); s_lek, u_lek = gsrc('Список 1924/25 року називає'); s_roc, u_roc = gsrc('Rocznik Polskiego Przemysłu i Handlu')
s_ks, u_ks = gsrc('Księga Adresowa'); s_hyd, u_hyd = gsrc('водомірний пост'); s_kn, u_kn = gsrc('Спілка польських книгарів'); s_sk, u_sk = gsrc('концесіонер Йосель Руди')
s_bk, u_bk = gsrc('два кооперативні банки')
INST = [
    ('Магістрат і постерунок державної поліції', 'установа', 'Rynek 28', 'Ринок, 28', '1932/33', 'inst', s_tel, u_tel),
    ('Амбулаторія лікарняної каси', 'медицина', 'Rynek 4', 'Ринок, 4', '1932/33', 'med', s_tel, u_tel),
    ('Лісова контора Геллера й Шерешевського', 'лісова торгівля', 'Rynek', 'на Ринку', '1932/33', 'ind', s_tel, u_tel),
    ('Гмінна управа', 'установа', 'вул. Шевченка, 16', 'вул. Шевченка, 16', '1932/33', 'inst', s_tel, u_tel),
    ('Управа сеймикової лікарні', 'медицина', 'вул. Унії Люблінської', 'вул. Унії Люблінської', '1932/33', 'med', s_tel, u_tel),
    ('Кредитний кооперативний банк', 'банк', 'zaułek Pocztowy 5', 'Поштовий провулок, 5', '1932/33; 1937', 'inst', s_tel, u_tel),
    ('Паровий млин Лейби Бармана', 'млин', 'Nowa 76', 'вул. Нова, 76', '1932/33', 'ind', s_tel, u_tel),
    ('Тартак «Heller i Szereszewski»', 'тартак, контора', 'Rynek 20', 'Ринок, 20', '1938', 'ind', s_roc, u_roc),
    ('Брати Берман: млин, крупорушка, олійня, електростанція', 'промисел', 'вул. Широка, 2', 'вул. Широка, 2', '1938', 'ind', s_roc, u_roc),
    ('Юзеф Видра, лікар (жіночі хвороби)', 'лікар', 'вул. 3 Травня, 24', 'вул. 3 Травня, 24', '1924/25', 'med', s_lek, u_lek),
    ('«Oleum» Ш. Цацка', 'олії й мастила', 'вул. 3 Травня, 17', 'вул. 3 Травня, 17', '1925/26', 'ind', s_ks, u_ks),
    ('Смолярня М. Харчака', 'смолярня', 'вул. Плятера, 4', 'вул. Плятера, 4', '1925/26', 'ind', s_ks, u_ks),
    ('Крамниця вин і горілок Грабського', 'торгівля', 'Rynek', 'на Ринку', '1925/26', 'food', s_ks, u_ks),
    ('Ресторан Ш. Гравера', 'ресторан', 'Rynek 10', 'Ринок, 10', '1925/26', 'food', s_ks, u_ks),
    ('Роман Нашора, спостерігач водомірного поста «Дубровиця № 1»', 'водомірний пост на Горині', 'Worobińska', 'вул. Воробинська', '1933', 'inst', s_hyd, u_hyd),
    ('Юзеф Лосик: книжки й письмове приладдя', 'книгарня', 'Rynek 15', 'Ринок, 15', '1938', 'shop', s_kn, u_kn),
    ('Приватна загальна школа (концесіонер Йосель Руди)', 'школа', 'вул. Унії Люблінської, 2', 'вул. Унії Люблінської, 2', '1925', 'inst', s_sk, u_sk),
]
for n, w, key, a, y, c, s, u in INST:
    add('inst', key, dict(n=n, w=w, a=a, y=y, c=c, s=s, u=u))
# 3) voters 1938, town of Dubrovytsia (voters.json — the list on vyborchi-1938.html)
V = json.load(open(rp('voters.json')))['voters']
nv = 0
for v in V:
    if v.get('village') != 'Дубровиця': continue
    a = (v.get('addr') or '').strip()
    if not a: continue
    nv += 1
    add('vot', a, [v['surname'], v['first'], v.get('born', ''), v.get('prof', ''), a])
print('voters with address', nv)

# ---------- press and police reports that name the street in Dubrovytsia (checked by hand; see v8 report)
PRESS = {p['id']: p for p in json.load(open(rp('press-data.json')))}
def pr(i): p = PRESS[i]; return dict(id=i, d=p['date'], h=p['headline'])
RAP = json.load(open(rp('raporty-pl.json')))
def ra(i, h): return dict(id=i, h=h, d=re.search(r'(19\d\d-\d\d-\d\d)', i).group(1) if re.search(r'(19\d\d-\d\d-\d\d)', i) else '')
STREET_PRESS = {
    'вул. Шевченка': [pr('1935-05-26-wolyn-pilsudski-zhaloby')],
    'Поштова': [pr('1929-02-11-gazeta-sledcza-jewczuk')],
}
STREET_RAP = {
    'вул. Шевченка': [ra('357-1-1-1930-04-16-02', '12 квітня 1930 р.: на вулиці Гмінній діти знайшли під ґанком… (польський текст рапорту)')],
    'Спортивна': [ra('357-1-2-1930-08-13-04', '1 серпня 1930 р.: збори в домі Бега на вулиці Єрусалимській (польський текст рапорту)')],
}
for k in STREET_RAP:
    for r in STREET_RAP[k]: assert r['id'] in RAP, r['id']
UNPL_PRESS = {
    'вул. Унії Люблінської': [pr('1939-03-05-wolyn-ziemstwo-unii-lubelskiej')],
    'вул. Емілії Плятер': [pr('1938-12-11-wolyn-ziemstwo-szkola-dabrowica')],
    'вул. Шпитальна': [pr('1929-02-11-gazeta-sledcza-jewczuk')],
    'вул. 3 Травня': [pr('1929-02-11-gazeta-sledcza-jewczuk')],
}
UNPL_RAP = {'вул. Шпитальна': [ra('357-1-2-1930-09-03-03', 'вересень 1930 р.: члени КПЗБ, що мешкали на вулицях Шпитальній і 3 Травня')],
            'вул. 3 Травня': [ra('357-1-2-1930-09-03-03', 'вересень 1930 р.: члени КПЗБ, що мешкали на вулицях Шпитальній і 3 Травня')]}
# normalise unplaced street keys (Polish spelling variants -> one Ukrainian heading)
UNORM = [(r'Bere[śs]cic|Berescic', 'вул. Береститська (Bereścicka)'), (r'Unii|U\. ?Lubel|Унії', 'вул. Унії Люблінської'), (r'Joselewicz', 'вул. Б. Йоселевича'),
         (r'Ko[śs]ciuszk|Костюшк', 'вул. Т. Костюшка'), (r'Sienkiewicz', 'вул. Сенкевича'), (r'Szerok|Широк', 'вул. Широка'), (r'G[łl]owack', 'вул. Б. Гловацького'),
         (r'Plater|Плятер', 'вул. Емілії Плятер'), (r'3 Maja|3 Травня', 'вул. 3 Травня'), (r'Szewczenk|Шевченк', 'вул. Шевченка 1920–1930-х (Szewczenki)'), (r'Rynkow', 'вул. / завулок Ринковий'),
         (r'Szpital|Шпитал', 'вул. Шпитальна'), (r'Ko[śs]cieln', 'вул. Костельна'), (r'[ŚS]w\. Jana', 'пл. св. Івана'), (r'Bereścicki|Bere', 'вул. Береститська (Bereścicka)')]
def unorm(k):
    for rx, t in UNORM:
        if re.search(rx, k): return t
    return k
UN = collections.defaultdict(lambda: dict(firm=[], inst=[], vot=[], forms=set()))
for k, v in UNPL.items():
    t = unorm(k)
    for kind in ('firm', 'inst', 'vot'): UN[t][kind] += v[kind]
    UN[t]['forms'].add(k)
unplaced = []
for t, v in sorted(UN.items(), key=lambda kv: -(len(kv[1]['vot']) + len(kv[1]['firm']) + len(kv[1]['inst']))):
    if t in ('—', 'zauł.', 'Dąbrowica'): continue
    unplaced.append(dict(t=t, forms=sorted(v['forms']), firm=v['firm'], inst=v['inst'], vot=v['vot'], press=UNPL_PRESS.get(t, []), rap=UNPL_RAP.get(t, [])))
NOTE_SZEW = ('У торговельному реєстрі 1926–1927 рр. є адреси «ul. Szewczenki», у списку телефонів 1932/33 — гмінна управа на вул. Шевченка, 16, а 1935 року вулицю Гмінну перейменовано на Пілсудського, '
             'яка за таблицею власника — теперішня Шевченка. Чи вулиця Шевченка 1920-х — це теперішня Шевченка, з джерел на сайті не видно.')
for u in unplaced:
    if u['t'].startswith('вул. Шевченка 1920'): u['note'] = NOTE_SZEW

streets = {}
for k, G in GROUPS.items():
    A = ADDR.get(k, dict(firm=[], inst=[], vot=[]))
    streets[k] = dict(ids=G['ids'], len=round(G['len']), cls=G['cls'], names=G['names'], forms=FORM_USED.get(k, {}),
                      firm=A['firm'], inst=A['inst'], vot=A['vot'], press=STREET_PRESS.get(k, []), rap=STREET_RAP.get(k, []))
    if k == 'вул. Шевченка': streets[k]['note'] = NOTE_SZEW
M = ADDR['__market']
market = dict(firm=M['firm'], inst=M['inst'], vot=M['vot'])

# ---------- landmarks (texts are the site's own notes; photos from photo-archive; press from presa)
PH = json.load(open(rp('photos-data.json')))
def photo_id(u):
    m = re.search(r'imgur\.com/([A-Za-z0-9]+)\.', u or '')
    if m: return m.group(1)
    h = 0
    for ch in u: h = (h * 31 + ord(ch)) & 0xffffffff
    s, n, dg = '', h, '0123456789abcdefghijklmnopqrstuvwxyz'
    while True:
        s = dg[n % 36] + s; n //= 36
        if not n: break
    return 'p' + s
def thumb(u): return re.sub(r'\.(jpe?g|png|gif|webp)$', r'm.\1', u, flags=re.I) if 'i.imgur.com/' in u else u
def photos(rx, n=6, period=None):
    out, seen = [], set()
    for p in PH:
        if not re.search(rx, p['title']): continue
        if period and p.get('period') not in period: continue
        if p['imageUrl'] in seen: continue
        seen.add(p['imageUrl']); out.append(dict(t=p['title'], d=str(p.get('date') or ''), id=photo_id(p['imageUrl']), im=thumb(p['imageUrl'])))
    return out[:n]
def note(substr):
    for o in G29:
        if substr in o['t']: return dict(t=o['t'], s=o.get('s', ''), u=o.get('u', ''))
    raise SystemExit('note not found: ' + substr)
PER = ('before-1900', '1900-1939', '1939-1945')
LM = {
    'kostel': dict(t='Костел святого Іоанна Хрестителя', b='path1', ic='cross',
        facts=[note('Католицький довідник Луцької дієцезії 1932'), note('Огляд старих волинських портретів 1932'), note('Charitas» 1933')],
        photos=photos(r'Костел Іоан+а Хрестителя|Площа перед [Кк]остелом|Тріумфальна брама перед костелом|Ремонт костелу|Dąbrowica nad Horyniem', 8, PER),
        press=[pr(i) for i in ['1920-04-10-tygodnik-illustrowany-brama', '1927-11-26-nowa-reforma-obraz', '1932-10-16-przeglad-wolynski-odezwa-portrety', '1933-06-01-charitas-seminarysty-dubrovytsia', '1937-07-17-monitor-polski-komitet-restauracji-kosciola', '1938-07-05-polska-zbrojna-pociagi-pancerne']],
        links=[['Костел у 3D', 'kostel-3d.html']]),
    'rizdva': dict(t='Церква Різдва Пресвятої Богородиці', b='path150', ic='cross',
        facts=[note('Офіційний вісник Православної церкви в Польщі'), note('Перелік православних парафій')],
        photos=photos(r'Церква Різдва (Пресвятої )?Богородиці', 6), press=[], links=[['Церква у 3D', 'cerkva-3d.html']]),
    'mykolai': dict(t='Миколаївська церква', b='path3', ic='cross',
        facts=[note('Офіційний вісник Православної церкви в Польщі'), note('Всеволода Гвоздиковського: його нагородили')],
        photos=photos(r'Церква Святого Миколая|Святомиколаївська церква', 4),
        press=[pr(i) for i in ['1927-03-wiadomosci-pakp-psalomshchyk-shylin', '1928-07-15-wiadomosci-pakp-opikun-filon', '1938-12-04-wiadomosci-metropolii-gwozdzikowski', '1939-05-14-wiadomosci-metropolii-hramota']],
        links=[['Миколаївська церква у 3D', 'mykolai-3d.html']]),
    'synagoga': dict(t='Велика синагога', b='bb010', ic='syn',
        facts=[note('рабин Дубровиці Й. Зальцман')],
        photos=photos(r'синагог', 4), press=[], links=[['Єврейська спадщина', 'jewish-history.html'], ['Голокост у Дубровиці', 'holokost.html']]),
    'shkola': dict(t='Школа № 1', b='path497', ic='book', facts=[], photos=photos(r'^Школа №1', 6),
        press=[pr('1939-04-30-wolyn-pozyczka-oplot-dabrowica')], links=[]),
    'rynok': dict(t='Ринок', b=None, ic='market',
        facts=[note('Торгові дні. Календар Каспра Войнара'), note('телефонних абонентів 1932/33')],
        photos=photos(r'Ринкова площа|Ринкової площі|Центральна площа міста', 6),
        press=[pr(i) for i in ['1923-09-01-chwila-rynok-dubrovytsi', '1932-09-25-strazak-wolynski-kurs-gazowy']], links=[]),
    'mist': dict(t='Міст через Горинь', b=None, ic=None,
        facts=[note('Тижневик «Wołyń» 1934 року в нарисі')],
        photos=photos(r'Міст через (річку )?Горинь', 4),
        press=[pr(i) for i in ['1932-07-10-strazak-wolynski-pozhezhna', '1933-03-05-wolyn-remont-mostu', '1937-06-01-biuletyn-przetargowy-most-horyn', '1937-07-18-wolyn-most-horyn', '1937-07-wwt-most-dabrowica', '1938-03-10-chwila-mosty-dabrowica']],
        links=[['Креслення мосту 1936 року (ДАВО)', 'kreslennia.html#mist-1936']]),
    'zaliznytsia': dict(t='Залізниця Сарни — Лунінець і вузькоколійка', b=None, ic=None,
        facts=[note('Залізничний щорічник 1931/32'), note('Еміль Гінцбург')],
        photos=photos(r'Залізнична станція|План станції Дубровиця|залізничної станції Дубровиця', 4),
        press=[pr(i) for i in ['1922-07-10-robotnik-kolej-dubrovytsia-bila', '1932-04-08-kurjer-poranny-povin']], links=[]),
    'zamkova': dict(t='Замкова гора', b=None, ic='mound', facts=[], photos=[], press=[], links=[['Історія Дубровиці', 'history.html']]),
}
for k, v in LM.items():
    v['mapa'] = 'mapa-1929.html#dubrovytsia'
# search index: every period name and Polish form -> group key
SEARCH = []
for k, s in streets.items():
    al = set([k] + [v for v in s['names'].values() if v] + list(s['forms'].keys()))
    SEARCH.append([k, sorted(al)])
OUTD = dict(jx=JX, streets=streets, market=market, unplaced=unplaced, lm=LM, search=SEARCH,
            stats=dict(voters=nv, firms=sum(len(s['firm']) for s in streets.values()) + len(market['firm']) + sum(len(u['firm']) for u in unplaced)))
open(OUT, 'w').write('/* План міста: дані для карток, адрес і пошуку — лише з того, що вже є на сайті. Згенеровано tools/plan-mista/v8_dod.py */\n'
                     'window.PLAN_MISTA_DOD=' + json.dumps(OUTD, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('bytes', os.path.getsize(OUT))
for k, s in streets.items():
    n = len(s['firm']) + len(s['inst']) + len(s['vot'])
    if n or s['forms']: print(k, 'firm', len(s['firm']), 'inst', len(s['inst']), 'vot', len(s['vot']), list(s['forms']))
print('market firm', len(market['firm']), 'inst', len(market['inst']), 'vot', len(market['vot']))
for u in unplaced: print('UNPL', u['t'], len(u['firm']), len(u['inst']), len(u['vot']), u['forms'][:4])
for k, v in LM.items(): print('LM', k, len(v['facts']), len(v['photos']), len(v['press']))
