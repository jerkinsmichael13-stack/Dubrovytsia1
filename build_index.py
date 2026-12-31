#!/usr/bin/env python3
"""Будує два індекси для сайту:
   places-index.json — усе про кожне поселення (події, преса, фото) для poselennia.html
   search-index.json — пошук на весь сайт (Ctrl+K)
   Запуск з кореня репозиторію або з tools/:  python3 build_index.py"""
import glob, json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE if os.path.exists(os.path.join(HERE, 'press-data.json')) else os.path.dirname(HERE)
J = lambda f: json.load(open(os.path.join(ROOT, f), encoding='utf-8'))

def load_js(fname, names):
    """Виконує js-файл у node і повертає вказані глобальні змінні."""
    code = ("global.window={};eval(require('fs').readFileSync(%r,'utf8').replace(/^var /mg,'global.'));"
            "process.stdout.write(JSON.stringify({%s}))") % (os.path.join(ROOT, fname), ','.join('%s:global.%s||window.%s' % (n, n, n) for n in names))
    return json.loads(subprocess.check_output(['node', '-e', code]))

A = load_js('sela_data_embed.js', ['ATLAS_SELA_1798', 'ATLAS_OWNERS_1798'])
SELA, OWN = A['ATLAS_SELA_1798'], A['ATLAS_OWNERS_1798']
I = load_js('inventar-plater-data.js', ['INVENTAR_PLATER', 'INVENTAR_FOLWARKS'])
INV, FW = I['INVENTAR_PLATER'], I['INVENTAR_FOLWARKS'] or {}
PRESS = J('press-data.json'); PHOTOS = J('photos.json'); DOCS = J('docs-data.json')
SITE = J('site-index.json'); PERS = J('personalia.json')

def norm(s): return re.sub(r"[’'ʼ`]", '', str(s or '').lower()).replace('ї', 'і').replace('є', 'е').replace('ґ', 'г')

# ── перелік поселень: атлас + села інвентаря, яких в атласі немає ──
PLACES = {}
for k, r in SELA.items():
    PLACES[k] = {'slug': k, 'name': r['mapName'], 'alt': [r.get('mapNameOrig') or '', r.get('excelName') or ''], 'atlas': True, 'owner': r.get('ownerId')}
inv_for = {}
for k, d in INV.items():
    a = d.get('atlas')
    if a is False:
        PLACES[k] = {'slug': k, 'name': d['name'], 'alt': [d.get('docName') or '', d.get('title') or ''], 'atlas': False, 'owner': 'plater'}
        inv_for[k] = k
    else:
        inv_for[a if isinstance(a, str) else k] = k
PLACES['nyvetsk']['alt'] += ['Грицьки', 'Йовтухи', 'Йовтахи']

# ── Дубровицьке повстання 1918: реєстр учасників (tools/povstantsi/people.py) і документи справи (w18-docs.json) ──
import sys as _sys
_sys.path.insert(0, os.path.join(ROOT, 'tools', 'povstantsi'))
from people import P as W18P
W18DOCS = J('w18-docs.json')
def w18txt(s): return re.sub(r'\[\[(?:doc|p|sec):[^|\]]+\|([^\]]+)\]\]', r'\1', str(s or ''))
def w18_places(p):
    """Поселення з поля place реєстру: «Крупове — Орв'яниця», «латиш; служив у Дубровиці»; позначені «(?)» пропускаємо."""
    out = []
    for piece in re.split(r'\s+—\s+|;', p.get('place') or ''):
        if '(?)' in piece: continue                       # непевне місце проживання до поселення не прив'язуємо
        piece = re.sub(r'\(.*?\)', '', piece).strip()
        if not piece: continue
        k = 'dombrovytsia' if re.search('Дубровиц|Домбровиц', piece) else next((k for k, q in PLACES.items() if norm(piece) in [norm(q['name'])] + [norm(a) for a in q['alt'] if a]), '')
        if k and k not in out: out.append(k)
    return out
W18_DOUBLE = {'Борко-Бруяка'}          # справжнє подвійне прізвище; решта через дефіс — прізвище й друге ім'я (Грицюк-Антонов, Москальчук-Нашора)
def w18_surnames(p):
    if p['id'] == 'slobeda': return ['Слобеда']
    n = re.sub(r'\(.*?\)', ' ', p['name']).split()
    if not n: return []
    sn = n[-1]
    return [sn] if sn in W18_DOUBLE or '-' not in sn else sn.split('-')
def w18_life(p):
    l = (p.get('life') or '').strip()
    return '' if not l or l in ('? — ?', '—') else l
W18_BY_PLACE = {}
for _p in W18P:
    for _k in w18_places(_p): W18_BY_PLACE.setdefault(_k, []).append(_p)

# ── події зі Стецького (поділ 1558 р., застава 1645 р.) ──
SISTER = {'Марія': ['dombrovytsia', 'vorobyn', 'selets', 'kryvytsia', 'krupove', 'kolky', 'berezhky', 'biliatychi', 'liubykovychi'],
          'Анна': ['dombrovytsia', 'berestia', 'strilsk', 'liutynsk', 'zolote', 'veliun', 'mochulyshche', 'zalishany', 'nyvetsk', 'sokhy'],
          'Федора': ['vysotsk', 'luko', 'liudyn']}
WHO = {'Марія': 'княжни Марії Гольшанської (згодом дружини Андрія Курбського)', 'Анна': 'княжни Анни Гольшанської, дружини Олізара Кирдея-Мильського',
       'Федора': 'княжни Федори Гольшанської-Соломерецької'}
PLEDGE_1645 = ['berestia', 'orvianytsia', 'nyvetsk', 'pratsiuky', 'kurash', 'zalishany', 'mochulyshche', 'vorobyn', 'liutynsk', 'veliun', 'bila', 'strilsk', 'hlushytsia', 'karpylivka']
STECKI = 'Т. Є. Стецький, «Z boru i stepu», 1888'
EV = {k: [] for k in PLACES}
for sis, lst in SISTER.items():
    for k in lst:
        if k in EV:
            t = 'Під час поділу «Великого дзвону Дубровицького» між доньками князя Юрія Гольшанського ' + ('половина міста відійшла до ' if k == 'dombrovytsia' else 'поселення відійшло до ') + WHO[sis] + '.'
            EV[k].append([1558, t, STECKI, 'history.html'])
for k in PLEDGE_1645:
    if k in EV: EV[k].append([1645, 'Назване серед маєтностей Дубровицького ключа, які 1645 р. перейшли в заставу.', STECKI, 'history.html'])
for k in ['strilsk', 'hlushytsia']:
    EV[k].append([1832, 'Після закриття колегіуму піарів маєток піарів забрала держава.', STECKI, 'architecture.html'])
for k, r in SELA.items():
    tot = (r.get('male') or 0) + (r.get('female') or 0)
    txt = 'Атлас Волинської губернії: ' + ('%d дворів, ' % r['dvory'] if r.get('dvory') else '') + ('%d мешканців; ' % tot if tot else '') + 'власник — ' + (OWN.get(r.get('ownerId'), {}).get('name') or '—') + '.'
    EV[k].append([1798, txt, 'Атлас Волинської губернії 1798 р.', 'atlas-1798.html#' + k])
# ── мапа 1929 року: адресні книги Польщі 1929–1930 ──
M29 = load_js('mapa-1929-data.js', ['MAPA_1929'])['MAPA_1929']
M29G = {g['id']: g['uk'].lower() for g in M29['groups']}
def _pl(n, a, b, c): return a if n % 10 == 1 and n % 100 != 11 else (b if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else c)
for p29 in M29['places']:
    k = (p29.get('atlas') or {}).get('slug')
    if not k or k not in EV or p29['st'] == 'absent': continue
    eds = sorted({s_['ed'] for s_ in p29.get('src') or []})
    yr = 1929 if (1929 in eds or not eds) else 1930
    parts = ['%s — %d' % (M29G[g], n) for g, n in sorted((p29.get('c') or {}).items(), key=lambda x: -x[1])]
    if p29['st'] == 'entry':
        txt = 'Адресна книга Польщі: ' + ('%s мешканців; ' % format(p29['pop'], ',').replace(',', '\u00a0') if p29.get('pop') else '') + ('записи: ' + ', '.join(parts) + '.' if parts else 'окремий запис.')
    else:
        txt = 'Згадано в записі гміни ' + p29.get('gm', '') + ' в адресній книзі Польщі' + (': ' + ', '.join(parts) + '.' if parts else '.')
    EV[k].append([yr, txt, 'Адресні книги Польщі 1929–1930', 'mapa-1929.html#' + p29['id']])
# ── міжвоєнний період: перепис 1921 і списки виборців 1938 (mapa-1929-layers.js) ──
LY29 = load_js('mapa-1929-layers.js', ['MAPA_LAYERS'])['MAPA_LAYERS']
def _n(x): return format(x, ',').replace(',', '\u00a0')
for p29 in M29['places']:
    k = (p29.get('atlas') or {}).get('slug')
    if not k or k not in EV: continue
    c = LY29['census']['p'].get(p29['id'])
    if c:
        rows = [r for r in c['rows'] if r.get('lab') != 'Село Дубровиця']
        T = sum(r['T'] for r in rows)
        EV[k].append([1921, 'Перепис населення Польщі: %s %s.' % (_n(T), _pl(T, 'мешканець', 'мешканці', 'мешканців')), 'Перепис 1921 року', 'mapa-1929.html#' + p29['id']])
    v = LY29['voters']['p'].get(p29['id'])
    if v and v['n'] >= 40:
        EV[k].append([1938, 'Списки виборців: %s %s.' % (_n(v['n']), _pl(v['n'], 'особа', 'особи', 'осіб')), 'Списки виборців 1938 року', 'vyborchi-1938.html?village=' + v['q']])
# ── склад гмінних і міських рад, управ і працівників на 1.I.1938 (tools/rady1938 → rady-1938-data.js) ──
RADY = load_js('rady-1938-data.js', ['RADY1938'])['RADY1938']
_rn = sum(1 for r in RADY['rows'] if r['u'] in ('dubrovytsia', 'dubrovytsia-misto') and not r.get('vac'))
if 'dombrovytsia' in EV:
    EV['dombrovytsia'].append([1938, 'Склад гмінної ради, управи й працівників гміни Дубровиця, міської ради й магістрату на 1 січня 1938 року: %s %s поіменно.' % (_n(_rn), _pl(_rn, 'особа', 'особи', 'осіб')),
                               'Гмінні ради й управи 1938 (ДАРО, ф. 357, оп. 2, спр. 146)', 'rady-1938.html?gmina=dubrovytsia'])
# ── ситуаційні рапорти 1930 і 1935 (tools/raporty → raporty-data.js): скільки повідомлень про поселення ──
RAP = load_js('raporty-data.js', ['RAPORTY'])['RAPORTY'] if os.path.exists(os.path.join(ROOT, 'raporty-data.js')) else {'items': [], 'places': {}, 'docs': [], 'srcs': []}
_M2A = {p['id']: (p.get('atlas') or {}).get('slug') for p in M29['places']}
_N2A = {}
for _k, _p in PLACES.items(): _N2A.setdefault(norm(_p['name']), []).append(_k)
def rap_slug(key):
    """id поселення сайту для місця з рапортів: через мапу 1929, інакше за однозначною назвою"""
    P = RAP['places'].get(key) or {}
    if P.get('m') and _M2A.get(P['m']): return _M2A[P['m']]
    c = _N2A.get(norm(P.get('uk', '')), [])
    return c[0] if len(c) == 1 else ''
def rap_date(e):
    d = RAP['docs'][e['d']]; x = e.get('dt') or d.get('d') or d.get('f') or ''
    return '.'.join(reversed(x.split('-'))) if re.match(r'^\d{4}-\d\d-\d\d$', x) else x
_RAPN = {}
for e in RAP['items']:
    _d = RAP['docs'][e['d']]; _yr = int((_d.get('d') or _d.get('f') or '1935')[:4])
    for key in e['p']:
        _s = rap_slug(key)
        if not _s or _s not in EV: continue
        r_ = _RAPN.setdefault(_s, [key, 0, _yr]); r_[1] += 1; r_[2] = min(r_[2], _yr)
for _s, (key, n, yr) in _RAPN.items():
    EV[_s].append([yr, 'Ситуаційні рапорти повітового староства й поліції: %s %s.' % (_n(n), _pl(n, 'повідомлення', 'повідомлення', 'повідомлень')),
                   'Ситуаційні рапорти 1930 і 1935 (ДАРО, ф. 357; ДАВО, ф. 1)', 'raporty.html?place=' + key])
for pk, ik in inv_for.items():
    if pk not in EV: continue
    d = INV[ik]; hh = sum(1 for st in d['streets'] for sd in st['sides'] for it in sd['items'] if not it.get('lm'))
    fwn = FW.get(d.get('folwark'), {}).get('name', '')
    EV[pk].append([1800, 'Інвентар маєтку графа Плятера' + (' (' + fwn.lower() + ')' if fwn else '') + ': ' + d.get('title', d['name']) + ' — %d дворів поіменно.' % hh, 'Інвентар Плятера, бл. 1780–1820', 'inventar-naselennia.html?p=' + ik, 'бл. 1800'])

for k, ps in W18_BY_PLACE.items():
    if k not in EV: continue
    if k == 'dombrovytsia':
        _n = len(ps); _w = 'людина' if _n % 10 == 1 and _n % 100 != 11 else 'людини' if 2 <= _n % 10 <= 4 and not 12 <= _n % 100 <= 14 else 'людей'
        EV[k].append([1918, 'Центр Дубровицького повстання. У реєстрі учасників %d %s звідси: члени ревкому, командири загонів, поранені під Воробином, засуджені й загиблі.' % (_n, _w),
                      'Реєстр учасників повстання 1918', 'povstantsi-1918.html'])
    else:
        EV[k].append([1918, 'У реєстрі учасників Дубровицького повстання 1918 року з цього села: ' + ', '.join(p['name'] for p in ps) + '.',
                      'Реєстр учасників повстання 1918', 'povstantsi-1918.html#p-' + ps[0]['id'] if len(ps) == 1 else 'povstantsi-1918.html'])
EV['vorobyn'].append([1918, 'Увечері 21 листопада 1918 року загони селян із Дубровиці та навколишніх сіл оточили фільварок Плятерів. Оборонці трималися до наступного дня; коли будинок підпалили, вони склали зброю, і їх розстріляли на дорозі, а маєток розграбували.',
                      'Справа Луцького окружного суду про напад на Воробин', 'worobin-1918.html#khronika'])

# ── згадки в пресі й фото ──
# Нестандартні основи назв (відмінки, давні форми) і слова, що лише схожі на назву села
STEMS = {'dombrovytsia': ['Дубровиц', 'Домбровиц'], 'selets': ['Сельц', 'Селець'], 'liutynsk': ['Лютинськ', 'Лютинич'], 'nyvetsk': ['Нивецьк', 'Нивецьк', 'Грицьк', 'Йовтах'],
         'vysotsk': ['Висоцьк'], 'strilsk': ['Стрільськ'], 'stepanhorod': ['Степангород'], 'orvianytsia': ["Орв'яниц", 'Орв’яниц', 'Орвяниц'], 'mochulyshche': ['Мочулищ'],
         'berestia': ['Берест', 'Плоск'], 'vorobyn': ['Воробин'], 'kolky': ['Колк'], 'krupove': ['Крупов'], 'zolote': ['Золот'], 'tryputnia': ['Трипутн'], 'ostrivtsi': ['Острівц'],
         'berezhky': ['Бережк'], 'berezhnytsia': ['Бережниц'], 'liudyn': ['Людин'], 'veliun': ['Велюн'], 'zalishany': ['Залішан'], 'pratsiuky': ['Працюк', 'Працук'], 'kryvytsia': ['Кривиц'],
         'litvytsia': ['Літвиц'], 'yasenets': ['Ясенц', 'Ясинц', 'Ясенець', 'Ясинець'], 'remchytsi': ['Ремчиц'], 'khynochi': ['Хиноч'], 'hlushytsia': ['Глушиц'], 'karpylivka': ['Карпилівк']}
FALSE = {'zolote': ['Золотий', 'Золото', 'Золотих', 'Золотом', 'Золотої', 'Золоту', 'Золота'], 'kolky': ['Колка'], 'liudyn': ['Людина', 'Людини', 'Людину', 'Людиною'],
         'vorobyn': [], 'berestia': ['Берестечк', 'Берестейськ']}
def stems_for(k, p):
    if k in STEMS: return STEMS[k]
    n = p['name'].strip()
    if len(n) < 5: return []
    return [re.sub(r"(ця|ія|ля|ня|ка|на|ла|ра|а|я|е|і|и|ь|о)$", '', n)]
def mentions(text, places_field, p, k=None):
    k = k or p.get('slug')
    st = stems_for(k, p) if k else []
    nm = p['name']
    for pl in places_field or []:
        npl = norm(pl)
        if norm(nm) == npl or any(npl.startswith(norm(x)) and len(x) >= 4 for x in st): return True
    if not text: return False
    for x in st:
        for m in re.finditer(r'(?<![А-Яа-яІіЇїЄєҐґ])(' + re.escape(x) + r"[а-яіїєґ'’]{0,4})(?![А-Яа-яІіЇїЄєҐґ])", text):
            w = m.group(1)
            if any(w.startswith(f) for f in FALSE.get(k, [])): continue
            nxt = text[m.end():m.end() + 2]
            if k == 'zolote' and not re.match(r'^Золот(е|ого|ому|им)$', w): continue
            return True
    return False

def pid(u):
    m = re.search(r'imgur\.com/([A-Za-z0-9]+)\.', u or ''); return m.group(1) if m else ''
OUT = {}
for k, p in PLACES.items():
    press = [[d['id'], d['year'] or '', d['headline'], d['source']] for d in PRESS
             if mentions((d.get('headline') or '') + ' ' + (d.get('subheadline') or '') + ' ' + (d.get('translation') or '')[:8000], d.get('places'), p, k)]
    press.sort(key=lambda x: x[1] or 9999)
    photos, seen = [], set()
    for ph in PHOTOS:
        if ph.get('imageUrl') in seen: continue
        if mentions(ph.get('title', ''), [], p, k):
            seen.add(ph['imageUrl']); photos.append([pid(ph['imageUrl']), ph['imageUrl'], ph.get('title', ''), str(ph.get('date', ''))])
    OUT[k] = {'name': p['name'], 'atlas': p['atlas'], 'inv': inv_for.get(k, ''), 'events': sorted(EV.get(k, []), key=lambda e: e[0]),
              'press': press, 'photos': photos[:60], 'photosTotal': len(photos)}
json.dump(OUT, open(os.path.join(ROOT, 'places-index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ── пошук на весь сайт ──
S = []
# тимчасово приховані розділи (див. кінець app.css): пошук на них не веде
PRYH = set(json.load(open(os.path.join(ROOT, 'pryhovani.json'), encoding='utf-8')))
def vydno(u): return re.split(r'\.html', str(u).lstrip('/'))[0] not in PRYH
def add(t, n, s, u, k=''): S.append({'t': t, 'n': n, 's': s, 'u': u, 'k': norm(k)[:400]})
KIND = {'town': 'Місто', 'village': 'Село'}
for k, p in PLACES.items():
    r = SELA.get(k, {}); o = OWN.get(p['owner'], {}).get('name', '') if p['owner'] else ''
    sub = (KIND.get(r.get('kind'), 'Поселення')) + (' · ' + o if o else '') + (' · %d дворів у 1798 р.' % r['dvory'] if r.get('dvory') else '')
    add('place', p['name'], sub, 'poselennia.html?p=' + k, ' '.join(p['alt']))
for d in PRESS:
    add('press', d['headline'], '%s · %s' % (d['year'] or 'без дати', d['source']), 'presa.html?id=' + d['id'], ' '.join((d.get('places') or []) + (d.get('people') or [])))
seen = set()
for ph in PHOTOS:
    u = ph.get('imageUrl')
    if not u or u in seen: continue
    seen.add(u); add('photo', ph.get('title', 'Світлина'), 'Фотоархів' + (' · ' + ph['place'] if ph.get('place') else '') + (' · ' + str(ph['date']) if ph.get('date') and str(ph['date']) != '2026' else ''), 'photo-archive.html?photo=' + pid(u), ph.get('place', ''))
# люди з газет: зводимо варіанти одного прізвища
def surname(n):
    n = re.sub(r'\(.*?\)', ' ', n); n = re.sub(r'^(граф|графиня|пан|пані|князь|ксьондз|поручник|майор|полковник|губернатор|о\.|прот\.)\s+', '', n.strip(), flags=re.I)
    w = [x for x in n.split() if not re.match(r'^[А-ЯІЇЄA-Z]\.$', x)]; return w[-1] if w else n
PPL = {}
for d in PRESS:
    for full in d.get('people') or []:
        s = surname(full)
        if len(s) < 3: continue
        key = norm(s).rstrip('иі'); key = key.split('-')[-1] if '-' in key else key
        g = PPL.setdefault(key, {'name': s, 'forms': set(), 'n': 0, 'years': set()})
        g['forms'].add(full.strip()); g['n'] += 1
        if d['year']: g['years'].add(d['year'])
for key, g in PPL.items():
    ys = sorted(g['years']); yr = '' if not ys else str(ys[0]) if len(ys) == 1 else '%d–%d' % (ys[0], ys[-1])
    add('person', g['name'], 'У пресі · %d %s · %s' % (g['n'], 'згадка' if g['n'] == 1 else 'згадки' if g['n'] < 5 else 'згадок', yr), 'presa.html?q=' + g['name'], ' '.join(g['forms']))
for p in PERS:
    add('person', p.get('name', ''), ' · '.join(x for x in [p.get('role', ''), p.get('years', '')] if x), p.get('sourceUrl') or 'doslidnyk.html?tab=people', p.get('description', '')[:200])
# сторінка «Постаті»: кожна людина — окремий пункт
import postati_dani
for _g in postati_dani.GRUPY:
    for _k, _imia, _roky, _khto, _img, _kadr, _text, _links, _kw in _g[3]:
        add('person', _imia, '%s, %s' % (_khto, _roky), 'postati.html#' + _k, _imia + ' ' + _kw)
# учасники Дубровицького повстання 1918: кожна біографія — окремий пункт; у ключі — інші імена, псевдоніми, поселення
for p in W18P:
    life = w18_life(p)
    it = {'t': 'person', 'n': p['name'], 's': 'Повстання 1918' + (' · ' + life if life else '') + ' · ' + p['role'], 'u': 'povstantsi-1918.html#p-' + p['id'],
          'k': norm(' '.join([p.get('alt', ''), p.get('place', '')] + w18_surnames(p)))[:400]}
    if p.get('photo'): it['i'] = p['photo']
    it['b'] = {1: 6, 2: 5, 3: 4, 4: 3, 5: 3, 6: 2}.get(p['tier'], 2) if p['full'] else 1   # керівники вище в однакових збігах
    S.append(it)
# склад гмінних і міських рад та управ 1938: кожна особа — окремий пункт; у ключі — польське написання
_RU = {u['id']: u for u in RADY['units']}
for r in RADY['rows']:
    if r.get('vac'): continue
    u = _RU[r['u']]; body = RADY['bodies'][r['b']][2 if u['k'] == 'misto' else 1]
    pos = r.get('pos') or ('радна' if r.get('f') else 'радний')
    su = re.sub(r'[\[\]…]', '', r['su'])
    add('person', (r['su'] + ' ' + r.get('gu', '')).strip(), '1938 · %s · %s, %s' % (pos, u['uk'], body),
        'rady-1938.html?gmina=%s&q=%s' % (u['id'], su), ' '.join([r.get('no', ''), r.get('sp', ''), r.get('occ', ''), u['pl']]))
# ситуаційні рапорти 1930 і 1935: кожне повідомлення — окремий пункт; у ключі — місця (й польські назви), люди, категорія
for e in RAP['items']:
    _pls = [RAP['places'][k]['uk'] for k in e['p'] if k in RAP['places']]
    add('doc', e['t'], ' · '.join(x for x in [rap_date(e), ', '.join(_pls[:3]), 'ситуаційні рапорти'] if x), 'raporty.html#' + e['i'],
        ' '.join(_pls + [' '.join(RAP['places'][k]['pl']) for k in e['p'] if k in RAP['places']] + [p[0] + ' ' + p[1] for p in e['pp']] + [e.get('rb', '')]))
# прізвища з інвентаря
SN = {}
for k, d in INV.items():
    for st in d['streets']:
        for sd in st['sides']:
            for it in sd['items']:
                if it.get('lm') or not it.get('s') or it.get('c') == 'j' or str(it.get('n', '')).startswith('Пан '): continue
                SN.setdefault(it['s'], {}).setdefault(k, 0); SN[it['s']][k] += 1
for s, at in SN.items():
    ks = sorted(at, key=lambda x: -at[x]); n = sum(at.values())
    add('surname', s, 'Інвентар Плятера · ' + ', '.join(INV[x]['name'] for x in ks[:3]) + ' · %d %s' % (n, 'двір' if n == 1 else 'двори' if n < 5 else 'дворів'),
        'inventar-naselennia.html?p=%s&q=%s' % (ks[0], s))
for d in DOCS:
    add('doc', d.get('title', ''), ' · '.join(str(x) for x in [d.get('year', ''), d.get('type', '')] if x), d.get('url', ''), d.get('summary', '')[:200])
for d in W18DOCS:
    add('doc', d['title'], ' · '.join(x for x in [d.get('date', ''), d.get('arch', ''), 'справа про напад на Воробин'] if x), 'worobin-1918.html#doc-' + d['id'], w18txt(d.get('note', ''))[:300])
for n, sub, u, k in [('Донос на Якова Лясковця, 1904', 'Прохання до волинського губернатора від імені Тита Вентюка · переклад', 'lyaskovets-1904.html', 'вентюк безбожник консисторія благочинний коваль кузня'),
                     ('Яків Лясковець проти псаломщика Скалицького, 1907–1909', 'Справа Волинської духовної консисторії · повний переклад', 'lyaskovets-1908.html', 'скалицький ощадно-позикове товариство консисторія псаломщик коваль')]:
    add('doc', n, sub, u, k)
for extra in [('Інвентар маєтку графа Плятера', 'Скани, переклад, аналітика', 'inventar-1780.html'), ('Атлас Волинської губернії 1798', 'Інтерактивна мапа', 'atlas-1798.html'), ('Міжвоєнний період', 'Польська мапа 1921–1939: перепис, школи, вибори, адресні книги, реєстр фірм, виборці', 'mapa-1929.html'), ('План міста 1930-х років', 'Інтерактивний план: будинки, вулиці, назви вулиць різних часів, аерофото', 'plan-mista.html'),
              ('Аналітика атласу 1798', 'Стани, власники, млини', 'atlas-1798-analityka.html'), ('Поселення Дубровиччини', 'Усе про кожне село', 'poselennia.html'),
              ('Граф Плятер', 'Власник Дубровиці 1775–1832', 'plater.html'), ('Князь Радзивіл', 'Власник маєтку 1798', 'radzyvil.html'),
              ('Костел Іоанна Хрестителя · 3D-модель', 'Обертайте й наближайте пам\'ятку', 'kostel-3d.html'),
              ('Церква Різдва Богородиці · 3D-модель', 'Обертайте й наближайте пам\'ятку', 'cerkva-3d.html'),
              ('«Бібліотека» Плятерів у Воробині · 3D-модель', '3D-модель за старими світлинами', 'worobin-3d.html'),
              ('Свято-Миколаївська церква · 3D-модель', 'Дерев\'яна церква 1872 року, модель за фото', 'mykolai-3d.html'),
              ('Дубровицьке повстання 1918 року', 'Воробин і справа Луцького окружного суду № 67/22, 1919–1925', 'worobin-1918.html'),
              ('Голокост у Дубровиці', "Книга пам'яті 1964 року і слідча справа 1963–1976", 'holokost.html'),
              ('Німецькі папери 1941–1943 років', 'Як німці зайняли Дубровицю 7 липня 1941, журнали дивізій, накази радянської 5-ї армії, окупаційна адміністрація, округа 1943 року · NARA', 'nimecki-donesennia-1941.html'),
              ('Напади в Сарненському повіті, 1922', 'Поліційний список пограбувань і вбивств · NARA, M1751', 'napady-1922.html'),
              ('Війна на карті, 1941–1945', 'Рухома карта Дубровиччини: фронт, частини, події за роками', 'viina-na-karti.html'),
              ('24 лютого 1944 на карті', 'Рух бою за Дубровицю за годинами, з німецькою картою 1944 року', 'viina-24-liutoho.html'),
              ('Бій за Дубровицю 24 лютого 1944 року', 'Кавалерійський полк «Центр», 1107-й полк, партизани в Острівцях, УПА, карта, втрати · NARA, ЦДАГО, ДАРО', 'bii-24-liutoho-1944.html'),
              ('Радянські військові документи 1944 року', 'Як узяли Дубровицю в січні, партизани Сабурова, бомбардування, станція і міст, план міста, 415-та дивізія · ЦАМО', 'radianski-dokumenty-1944.html'),
              ('Журнал 61-ї армії, березень – червень 1944', 'Штаб армії в Сельці, бомби на станцію, Тумень, Городище, Річиця, облави, оборона Дубровиці · ЦАМО', 'zhurnal-61-armii-1944.html'),
              ('Партизанські документи 1942–1944 років', 'Загін імені Шевченка, Маслюк, Главинський, електростанція, млин, Колківський міст, розвідувальна схема · ЦДАГО', 'partyzany-1943.html'),
              ('Спогади учасників війни', 'Спалений міст біля Дубровиці, гарбузи, обоз Федорова через Горинь, Федюнінський, лікар Парнас · мемуари', 'spohady-viiny.html'),
              ('Німецькі донесення 1944 року', 'План нападу й напад на Дубровицю 24 лютого 1944, відхід угорців, бомбардування, штаб 61-ї армії, агенти · NARA', 'nimecki-donesennia-1944.html'),
              ('Гмінні ради й управи Сарненського повіту, 1938', 'Радні, війти, бургомістри й працівники управ поіменно · ДАРО, ф. 357', 'rady-1938.html'),
              ('Вибори громадських рад у Сарненському повіті', 'Зведення з фонду воєводського управління · ДАВО, ф. 46, оп. 9, спр. 4912', 'rady-1938.html#vybory-hromad'),
              ('Ситуаційні рапорти Сарненського повіту, 1930 і 1935', 'Звіти староства й денні рапорти поліції повністю · ДАРО, ф. 357; ДАВО, ф. 1', 'raporty.html'),
              ('Учасники Дубровицького повстання 1918', 'Реєстр: біографії, джерела окремо, долі після 1925 року', 'povstantsi-1918.html'),
              ('Облога Воробина · 3D', 'Штурм 21–22 листопада 1918 року в 3D за свідченнями зі справи', 'worobin-1918-3d.html'),
              ('Прізвища Дубровиччини', 'Пошук предків у всіх джерелах архіву', 'prizvyshcha.html'),
              ('Перша світова війна', 'Мешканці Дубровиччини в документах 1914–1918', 'persha-svitova.html'),
              ('Мешканці Дубровиці за інвентарем Плятера', 'Вулиці, двори й родини бл. 1780–1820', 'inventar-naselennia.html'),
              ('Печатки й підписи власників Дубровиці', 'Князь Семен 1556, Зофія Гольшанська 1591, Анна Дольська 1707', 'vlasnyky-pechatky.html'),
              ('Як жили в Дубровиці, 1560–1650', 'Торг і мито, ремісники, ціни, утікачі', 'vlasnyky-zhyttia.html'),
              ('Постаті Дубровиці', 'Князі, власники маєтку, піари й учні школи', 'postati.html'),
              ('Дослідникам', 'Хронологія, іменний покажчик, інструменти', 'doslidnyk.html'),
              ('Про проєкт', 'Команда, методологія, подяки, зворотний зв\'язок', 'contacts.html'),
              ('Лікарі, аптеки й телефони Дубровиці, 1923–1939', 'Лікарня, лікарі, аптекарі, акушерки поіменно, телефони 1932/33 року · друковані довідники', 'medyky-1939.html'),
              ('Бюджет міста Дубровиці 1933/34', 'Звіт магістрату, борги, кредитори, протоколи ревізійної комісії й ради 1934 · ДАВО, ф. 46', 'biudzhet-1934.html')]:
    add('page', extra[0], extra[1], extra[2])
W18H = open(os.path.join(ROOT, 'worobin-1918.html'), encoding='utf-8').read()
W18NAV = {m.group(1): re.sub(r'<[^>]+>', '', m.group(3)).strip() for m in re.finditer(r'<a[^>]*href="#([a-z0-9-]+)"[^>]*>\s*<b>(\d+)</b>(.*?)</a>', W18H, re.S)}
W18SEC = []                                   # [id, назва в навігації, заголовок, текст розділу]
_starts = [(m.start(), m.group(1)) for m in re.finditer(r'<section[^>]*\bid="([a-z0-9-]+)"', W18H) if m.group(1) in W18NAV]
for i, (pos, sid) in enumerate(_starts):
    body = W18H[pos:_starts[i + 1][0] if i + 1 < len(_starts) else W18H.find('<footer', pos)]
    h2 = re.search(r'<h2[^>]*>(.*?)</h2>', body, re.S)
    W18SEC.append([sid, W18NAV[sid], re.sub(r'<[^>]+>', '', h2.group(1)).strip() if h2 else W18NAV[sid], body])
for sid, nav, h2, body in W18SEC:
    add('page', nav, ('' if h2 == nav else h2 + ' · ') + 'Дубровицьке повстання 1918', 'worobin-1918.html#' + sid, h2)
# «Голокост у Дубровиці»: кожен розділ окремо
HKSEC = []                                    # [id, заголовок, текст розділу]
if os.path.exists(os.path.join(ROOT, 'holokost.html')):
    _hk = open(os.path.join(ROOT, 'holokost.html'), encoding='utf-8').read()
    # розділ триває до наступного розділу, титулу частини або переглядача зображень
    for m in re.finditer(r'<section class="hk-sec[^"]*" id="([a-z0-9-]+)".*?(?=<section class="hk-(?:sec|part)\b|<dialog)', _hk, re.S):
        h2 = re.search(r'<h2[^>]*>(.*?)</h2>', m.group(0), re.S)
        HKSEC.append([m.group(1), re.sub(r'<[^>]+>', '', h2.group(1)).strip(), m.group(0)])
for sid, h2, body in HKSEC:
    add('page', h2, 'Голокост у Дубровиці · розділ', 'holokost.html#' + sid, h2)
for sec in SITE:
    add('page', sec.get('section', ''), sec.get('summary', '')[:90], sec.get('url', ''))
    for tp in sec.get('topics', []) or []:
        add('page', tp.get('title', ''), sec.get('section', ''), sec.get('url', '') + (('#' + tp['anchor']) if tp.get('anchor') else ''))
S[:] = [x for x in S if vydno(x['u'])]
json.dump(S, open(os.path.join(ROOT, 'search-index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print('places:', len(OUT), '| search items:', len(S), dict(Counter(x['t'] for x in S)))

# ═════════ ПРІЗВИЩА: інвентар бл. 1800 · Перша світова · виборці 1938 · ради й управи 1938 · преса ═════════
import sys; sys.path.insert(0, HERE if os.path.exists(os.path.join(HERE, 'surnames.py')) else os.path.join(ROOT, 'tools'))
from surnames import key as skey
VOT = J('voters.json')['voters']; WW = J('ww1.json')
SR = {}
SRC = ('inv', 'ww', 'vot', 'rad', 'press', 'met', 'akt', 'w18')     # джерела в записі прізвища
def bucket(k, disp, script):
    b = SR.setdefault(k, dict({'k': k, 'forms': {}}, **{f: [] for f in SRC}))
    b['forms'][disp] = b['forms'].get(disp, 0) + (10 if script == 'ua' else 1)
    return b
VILL = {r['mapName']: k for k, r in SELA.items()}
for k, p in PLACES.items(): VILL.setdefault(p['name'], k)
VILL.update({'Орв\'яниця': 'orvianytsia', 'Працуки': 'pratsiuky', 'Ясинець': 'yasenets', 'Заріччя (ст. Дубровиця)': 'dombrovytsia', 'Домбровиця': 'dombrovytsia'})
VKEY0 = {}
for _k, _p in PLACES.items():
    for _n in [_p['name']] + [a for a in _p['alt'] if a]: VKEY0.setdefault(skey(_n), _k)
for ik, d in INV.items():
    vname = d['name']; pk = next((x for x, y in inv_for.items() if y == ik), ik)
    for st in d['streets']:
        for sd in st['sides']:
            for it in sd['items']:
                if it.get('lm') or not it.get('s') or it.get('c') == 'j' or str(it.get('n', '')).startswith('Пан '): continue
                k = skey(it['s'])
                if len(k) < 3: continue
                b = bucket(k, it['s'], 'ua')
                fam = [m.get('n', '') for m in (it.get('m') or []) if m.get('n')]
                b['inv'].append([ik, pk, vname, it['n'], len(fam), ', '.join(fam[:6])])
for w in WW:
    ln = re.sub(r'\s*\(.*?\)', '', w.get('last_name') or '').strip()
    if not ln: continue
    k = skey(ln)
    if len(k) < 3: continue
    lu = re.sub(r'ский$', 'ський', re.sub(r'цкий$', 'цький', ln)); lu = re.sub(r'ец$', 'ець', lu); lu = re.sub(r'ой$', 'ий', lu).replace('ъ', '')
    b = bucket(k, lu, 'ru')
    b['ww'].append([w.get('first_name', ''), w.get('middle_name', ''), w.get('place_ua') or w.get('birth_place') or '', w.get('cause', ''), w.get('doc_type', ''), w.get('rank', ''),
                    ' '.join(x for x in [w.get('archive', ''), w.get('fond', '') and 'ф. ' + w['fond'], w.get('opis', '') and 'оп. ' + w['opis'], w.get('delo', '') and 'спр. ' + w['delo']] if x), w.get('image_url', ''),
                    VILL.get(w.get('place_ua') or '', 'dombrovytsia' if (w.get('place_ua') or '') in ('Домбровиця', 'Дубровиця') else ''), ln])
for v in VOT:
    ln = (v.get('surname') or '').strip()
    if not ln: continue
    k = skey(ln)
    if len(k) < 3: continue
    b = bucket(k, ln, 'pl')
    b['vot'].append([v.get('first', ''), v.get('born', ''), v.get('village', ''), VILL.get(v.get('village', ''), ''), v.get('addr', ''), v.get('prof', ''), ln])
# ── склад рад, управ і працівників на 1.I.1938 (rady-1938-data.js, завантажено вище як RADY) ──
# Справа охоплює весь Сарненський повіт; до прізвищ Дубровиччини беремо сільську гміну Дубровиця й місто Дубровиця,
# а з інших гмін — тих, чиє місце проживання в документі є поселенням сайту (напр. члени управи гміни Любиковичі з Бережок і Колок).
RAD_UNITS = ('dubrovytsia', 'dubrovytsia-misto')
RAD_N = RAD_P = 0
for r in RADY['rows']:
    if r.get('vac'): continue
    su = re.sub(r'[\[\]…?]', '', r.get('su') or '').strip(); sp = re.sub(r'[\[\]…?]', '', r.get('sp') or '').strip()
    if not su and not sp: continue
    u = _RU[r['u']]; misto = u['k'] == 'misto'; res = r.get('res', '')
    # де жила людина: графа «місце проживання» (є лише в управах і магістраті), для міської ради — місто
    wname = re.sub(r'^(село|місто|осада|станція|хутір|колонія|маєток|фільварок)\s+', '', res.split(',')[0]).strip() if res else ('Дубровиця' if misto and r['u'] in RAD_UNITS else '')
    wslug = VKEY0.get(skey(wname), '') if wname else ''
    if r['u'] not in RAD_UNITS and not wslug: continue
    if wslug: wname = PLACES[wslug]['name']
    # [прізвище, ім'я, запис у документі, народження, id гміни, гміна чи місто, список, посада, заняття, місце проживання, поселення, slug поселення]
    row = [su or sp, r.get('gu', ''), (sp + ' ' + r.get('gp', '')).strip(), r.get('by', ''), u['id'], u['uk'] if misto else 'гміна ' + u['uk'],
           RADY['bodies'][r['b']][2 if misto else 1], r.get('pos') or ('радна' if r.get('f') else 'радний'), r.get('occ', ''), res, wname, wslug]
    RAD_P += 1
    sus, sps = su.split('-'), sp.split('-')
    for s_u, s_p in (zip(sus, sps) if len(sus) == len(sps) else [(su, sp)]):     # Адамчук-Конончук — в обох прізвищах
        ku, kp = skey(s_u), skey(s_p)
        k = ku if ku in SR or kp not in SR else kp      # польський запис з друкарською помилкою (Szćzur) зводимо за українським написанням, і навпаки
        if len(k) < 3: continue
        b = bucket(k, s_p or s_u, 'pl')
        if s_u: b['forms'][s_u] = b['forms'].get(s_u, 0) + 3
        b['rad'].append(row); RAD_N += 1
# ── XVII століття: особи з актів пінських гродських книг і реєстру збитків 1665 р. ──
import html as _html
def _txt(x): return re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', ' ', x or ''))).strip()
AKT_N = 0
NOT_SURNAME = {'Андрян', 'Давид', 'Филипча', 'Радзивілова', 'Остап', 'Данило', 'Васько', 'Яцько', 'Гаврило', 'Тимко', 'Овдишка', 'Гарник', 'Цешко', 'Лимха',
               'Шмойло', 'Фалько', 'Правосуд', 'Паламар', 'Рудник', 'Леховіки', 'Лаврів', 'Дрозд', 'Війтова', 'Війт', 'Гуриновича'}
def akt_add(sur, shown, orig, year, title, url, vname, vslug, role):
    global AKT_N
    sur = sur.strip(' ,.')
    if not sur or sur in NOT_SURNAME or len(sur) < 3 or not re.match(r'^[А-ЯІЇЄҐ]', sur): return
    k = skey(sur)
    if len(k) < 3: return
    b = bucket(k, re.sub(r'(с|ц)ька$', r'\1ький', sur), 'ua')
    b['akt'].append([shown, orig, year, title, url, vname, vslug, role[:140]]); AKT_N += 1
AKTY = J('akty-data.json')
# розділ «Князі й власники»: у кожного документа своя сторінка
VLAS = J('vlasnyky-akty.json')
def akt_url(a):
    if a.get('group') in ('kniazi', 'polovyny', 'hrafstvo'): return 'akt-' + a['id'] + '.html'
    return ('akty-yevrei.html' if a.get('group') == 'yevrei' else 'akty-ruina.html') + '#' + a['id']
def akt_sub(a): return (a.get('date') or '') + ' · акти пінських гродських книг' if a['group'] in ('ruina', 'yevrei') else (a.get('tocDate') or a.get('yearLabel') or a['sort'][:4]) + ' · князі й власники'
for a in AKTY:
    yr = (a.get('sort') or '')[:4]; url = akt_url(a)
    for nm, role in re.findall(r'<li><p><strong>(.*?)</strong>\s*(.*?)</p>', a.get('persons') or '', flags=re.S):
        nm = _txt(nm); role = _txt(role).lstrip('— ').strip()
        m = re.match(r'^(.*?)\s*\((.*)\)\s*$', nm); shown, orig = (m.group(1), m.group(2)) if m else (nm, '')
        shown = re.sub(r'«.*?»', '', shown).split(',')[0].strip()
        if ' і ' in shown or re.search(r'(ські|цькі|ові)$', shown.split(' ')[0]): continue      # родини й групи
        parts = [x.strip() for x in shown.split(' ') if x.strip() and x != '/']
        if not parts: continue
        sur = parts[0]
        alt = re.match(r'^(\S+)\s*/\s*(\S+)\s+(.*)$', shown)
        if alt: sur = alt.group(1); shown = alt.group(1) + ' ' + alt.group(3) + ' (' + alt.group(2) + ')'
        if len(parts) >= 2 and parts[0] in NOT_SURNAME: continue
        akt_add(sur, shown, orig.split(' / ')[-1] if orig else '', yr, a.get('title', ''), url, '', '', role)
# двори піарських сіл і слуги монастиря, генеральна візитація 1805 р. (ДАЖО, ф. 90, оп. 1, спр. 213б)
for h_ in J('hospodari-1805.json'):
    vs = VILL.get(h_[3], '') or VKEY0.get(skey(h_[3]), '')
    akt_add(h_[0], h_[1], h_[2], '1805', 'Монастир піарів 1805 року' if len(h_) > 5 else 'Піарські двори 1805 року', 'akt-1805-liudy-monastyria.html' if len(h_) > 5 else 'akt-1805-hospodari-piiarskykh-sil.html', h_[3], vs, h_[4])
RJ = open(os.path.join(ROOT, 'rejestr-1665.html'), encoding='utf-8').read()
RJV = {'дубровиця': 'Дубровиця', 'велюнь': 'Велюнь', 'біле': 'Біла', 'людинь': 'Людинь', 'берестя': 'Берестя', "орв'яниця": "Орв'яниця", 'стрільськ': 'Стрільськ',
       'карпилівка': 'Карпилівка', 'нивецьк': 'Нивецьк', 'залішани': 'Залішани', 'мочулища': 'Мочулище', 'позні': 'Позні', 'кунцівці': 'Кунцівці', 'шахи': 'Шахи', 'бровки': 'Бровки', 'лютиничі': 'Лютинськ', 'клесів': 'Клесів', 'глушиця': 'Глушиця', 'працюки': 'Працюки'}
RJ_SKIP = ('Вдова', 'Громада', 'Стрільці', 'Брат ', 'Микола з', 'Мельник ', 'Замок', 'Пан Борек', 'Пан Борко', 'Лаворовичі', 'Тишківці', 'Павло та', 'Волониця', 'Давид Старий', 'Шевеля Різник', 'Дмитр Пухар', 'Лешко Мельник', 'Мисько (')
for vil, nm, orig, role in re.findall(r'<div class="rj-person-card" data-village="([^"]*)">\s*<div class="rj-person-name">(.*?)</div>\s*(?:<div class="rj-person-orig">(.*?)</div>)?\s*(?:<div class="rj-person-role">(.*?)</div>)?', RJ, flags=re.S):
    nm = _txt(nm); orig = _txt(orig); role = _txt(role)
    if nm.startswith(RJ_SKIP) or re.search(r'івна$', nm): continue
    vname = RJV.get(vil, ''); vslug = VILL.get(vname, '') or VKEY0.get(skey(vname), '') if vname else ''
    base = re.sub(r'\s*\(.*?\)', '', nm).replace('Пан ', '').replace('Священник ', '').strip()
    if ' та ' in base:                                   # «Селевонович та Гара Симович»
        for piece in base.split(' та '): akt_add(piece.split(' ')[-1], piece, orig, '1665', 'Реєстр збитків 1665 року', 'rejestr-1665.html#panel-people', vname, vslug, role)
        continue
    ws = base.split(' ')
    sur = ws[0] if nm.startswith('Курил ') else (ws[0] if len(ws) > 1 and ws[-1] in ('Старий',) else ws[-1])
    akt_add(sur, base, orig, '1665', 'Реєстр збитків 1665 року', 'rejestr-1665.html#panel-people', vname, vslug, role)
# ── справа Луцького окружного суду № 67/22 про напад на Воробин (1918, суд 1923) ──
SUD_T, SUD_U = 'Справа про напад на Воробин, 1919–1925', 'worobin-1918.html'
SUD1923 = [  # прізвище, як показати, як у документі, поселення, slug, роль, якір
 ('Москальчук', 'Іван Москальчук-Нашора', 'Jan Moskalczuk vel Naszora', 'Дубровиця', 'dombrovytsia', 'підсудний; 1923 — 12 р., в апеляції 8 р. тяжкої тюрми', 'pidsudni'),
 ('Нашора', 'Іван Москальчук-Нашора', 'Jan Moskalczuk vel Naszora', 'Дубровиця', 'dombrovytsia', 'підсудний; 1923 — 12 р., в апеляції 8 р. тяжкої тюрми', 'pidsudni'),
 ('Нашора', 'Ганна Нашора', 'Anna Naszora', 'Дубровиця', 'dombrovytsia', 'донька засудженого Івана Нашори; побачення в Ковельській в\'язниці 1923', 'pidsudni'),
 ('Нашора', 'Євдокія Нашора, з дому Лось', 'Jewdokja Naszora', 'Дубровиця', 'dombrovytsia', 'мати Івана Нашори; побачення 1922–1923; 1924 їй оголосили про смерть сина', 'pidsudni'),
 ('Нашора', 'Олена Нашора, з дому Лясковець', 'Helena Naszora', 'Дубровиця', 'dombrovytsia', 'дружина Івана Нашори (тюремна картка 1921)', 'pidsudni'),
 ('Курач', 'Гаврило Курач-Заєць', 'Gawryło Kuracz vel Zając', 'Селець', 'selets', 'підсудний; 12 р., в апеляції 6 р. 8 міс.', 'pidsudni'),
 ('Заєць', 'Гаврило Курач-Заєць', 'Gawryło Kuracz vel Zając', 'Селець', 'selets', 'прізвисько підсудного; 12 р., в апеляції 6 р. 8 міс.', 'pidsudni'),
 ('Шеремета', 'Єремія Шеремета', 'Jeremiasz Szeremeta', 'Мочулище', 'mochulyshche', 'підсудний; затриманий 1921 у справі «Закордот»; 10 р., в апеляції 6 р. 8 міс.; розстріляний НКВС 1937', 'pidsudni'),
 ('Пирішко', 'Теодор (Федір) Пирішко', 'Teodor Periszko / Piryszko', 'Дубровиця', 'dombrovytsia', 'підсудний, швець, 1898 р. н.; 1923 — виправданий в апеляції; секретар крайового секретаріату ЦК КПЗБ; 1939 — 10 р. у Варшаві; після війни у Вільнюсі', 'pidsudni'),
 ('Пирішко', 'Борис Пирішко', 'Borys Piryszko', 'Дубровиця', 'dombrovytsia', 'батько підсудного Теодора; підписувався «Борис Пирішко»', 'pidsudni'),
 ("Дем'янець", "Іван Дем'янець", 'Jan Demjaniec', 'Берестя', 'berestia', 'підсудний; засуджений на 10 р., в апеляції виправданий', 'pidsudni'),
 ("Дем'янець", "Марфа Дем'янець", 'Marfa Demjaniec', 'Берестя', 'berestia', 'мати підсудного Івана; попередила Ліпінського про напад', 'pidsudni'),
 ('Харківець', 'Онуфрій Харківець, син Івана', 'Onufry Charkowiec', 'Колки', 'kolky', 'підсудний; у книзі хворих 1918 — 17 років; засуджений на 10 р., в апеляції виправданий', 'pidsudni'),
 ('Харківець', 'Іван Харківець', 'Jan Charkowiec', 'Колки', 'kolky', 'батько підсудного Онуфрія; свідок', 'pidsudni'),
 ('Лясковець', 'Степан Лясковець, син Йосипа та Ольги', 'Stefan Laskowiec / Laskowicz', 'Дубровиця', 'dombrovytsia', 'підсудний; затриманий 1921 у справі «Закордот»; виправданий; розстріляний 1938', 'pidsudni'),
 ('Будкевич', 'Степан Будкевич', 'Stefan Budkiewicz', "Орв'яниця", 'orvianytsia', 'підсудний; виправданий', 'pidsudni'),
 ('Плятер', 'Ігнацій Плятер', '', 'Воробин', 'vorobyn', 'власник маєтку; загинув у Воробині 22.XI.1918', 'zahybli'),
 ('Плятер', 'Антоній Плятер', '', 'Воробин', 'vorobyn', 'власник маєтку; загинув у Воробині 22.XI.1918', 'zahybli'),
 ('Пшедримирський', 'Юліуш Пшедримирський', 'Juljusz Przedrzymirski / Przedmirski / Przezimierski', 'Воробин', 'vorobyn', 'повірений Плятерів; загинув 22.XI.1918', 'zahybli'),
 ('Томкевич', 'Станіслав Томкевич', '', 'Воробин', 'vorobyn', 'надлісничий; загинув 22.XI.1918', 'zahybli'),
 ("Вев'юровський", "Ян Вев'юровський", 'Jan Wiewiórowski', 'Воробин', 'vorobyn', 'лісовий контролер; загинув 22.XI.1918', 'zahybli'),
 ('Зелінський', 'Зелінський', 'Zieliński', 'Воробин', 'vorobyn', 'помічник надлісничого; загинув 22.XI.1918', 'zahybli'),
 ('Вахштейнський', 'Стефан Вахштейнський', 'Stefan Wachszteński', 'Воробин', 'vorobyn', 'головний касир маєтку, син Станіслава; загинув 22.XI.1918 (в обвинувальному акті — Вахшлянський)', 'zahybli'),
 ('Вахштейнський', 'Євген Вахштейнський', 'Eugeniusz Wachszteński', '', '', 'інженер, син загиблого касира; заява про вбивство батька, 1919', 'zahybli'),
 ('Гурський', 'Густав Гурський', 'Gustaw Górski', 'Воробин', 'vorobyn', 'лісовий касир; загинув 22.XI.1918', 'zahybli'),
 ('Ойжинський', 'Ойжинський', 'Ojrzyński', 'Воробин', 'vorobyn', 'бухгалтер; загинув 22.XI.1918', 'zahybli'),
 ('Неттер', 'Густав Неттер', 'Gustaw Netter', 'Воробин', 'vorobyn', 'службовець маєтку; загинув 22.XI.1918 (1920 — Метлер, у вироку — Меттер)', 'zahybli'),
 ('Ціхий', 'Леон Ціхий', 'Leon Cichy', 'Воробин', 'vorobyn', 'службовець маєтку; загинув 22.XI.1918', 'zahybli'),
 ('Росін', 'Росін', 'Rosin / Rozin', 'Воробин', 'vorobyn', 'ветеринарний лікар; помер від ран', 'zahybli'),
 ('Угринський', 'Угринський', 'Uhryński', 'Воробин', 'vorobyn', 'лісничий; загинув, захищаючи палац', 'zahybli'),
 ('Кальтенберг', 'Кальтенберг', 'Kaltenberg', 'Воробин', 'vorobyn', 'командир варти маєтку з Рівного', 'zahybli'),
 ('Ліпінський', 'Віктор Ліпінський', 'Wiktor Lipiński', 'Воробин', 'vorobyn', 'стражник маєтку, поранений; головний свідок', 'holosy'),
 ('Піскунов', 'Дмитро Піскунов', 'Dymitr Piskunow / Piskun', 'Воробин', 'vorobyn', 'вартовий маєтку, поранений; 73 дні в лікарні', 'poraneni'),
 ('Лукашевич', 'Лукашевич', '', 'Воробин', 'vorobyn', 'стражник маєтку, поранений; згадує Калінський', 'zahybli'),
 ("Вев'юровський", "Юзеф Вев'юровський", 'Józef Wiewiórowski', 'Дубровиця', 'dombrovytsia', 'свідок обвинувачення', 'zahybli'),
 ('Мацкевич', 'Пилип Мацкевич', 'Filip Mackiewicz', 'Дубровиця', 'dombrovytsia', 'начальник міліції в Дубровиці 1918; свідок', 'khronika'),
 ('Приходченко', 'Пилип Приходченко', 'Filip Prichodczenko', 'Дубровиця', 'dombrovytsia', 'заступник начальника міліції; мав список учасників нападу', 'povstannia'),
 ('Мольський', 'Зигмунт Мольський, син Анджея', 'Zygmunt Molski', 'Мочулище', 'mochulyshche', 'управитель маєтку; свідок обвинувачення', 'holosy'),
 ('Мольський', 'Зигмунт Мольський, син Зигмунта', 'Zygmunt Molski', 'Дубровиця', 'dombrovytsia', 'свідок обвинувачення', 'pidsudni'),
 ('Пальонка', 'Микола Пальонка', 'Mikołaj Palenko / Palonka', 'Дубровиця', 'dombrovytsia', 'фельдшер дубровицької лікарні; свідок', 'khronika'),
 ('Калінський', 'Андрій Калінський', 'Andrzej Kaliński / Kadłubski', 'Дубровиця', 'dombrovytsia', 'фельдшер дубровицької лікарні; свідок 1920–1923 (у 1920 р. записаний Кадлубським)', 'khronika'),
 ('Радванський', 'Мечислав Радванський', 'Mieczysław Radwański', 'Дубровиця', 'dombrovytsia', 'свідок обвинувачення', 'pidsudni'),
 ('Свириденко', 'Олександр Свириденко', 'Aleksander Swirydenko', 'Воробин', 'vorobyn', 'вартовий і машиніст у Воробині; свідок обвинувачення', 'khronika'),
 ('Сибіковський', 'Аркадій Сибіковський', 'Arkadiusz Sibikowski', 'Воробин', 'vorobyn', 'жив із матір\'ю у Воробині; свідок обвинувачення', 'holosy'),
 ('Литвинчук', 'Михайло Литвинчук', 'Michał Litwińczuk', 'Дубровиця', 'dombrovytsia', 'свідок обвинувачення', 'khronika'),
 ('Щеньовський', 'Леонард Щеньовський', 'Leonard Szczeniowski', 'Дубровиця', 'dombrovytsia', 'комендант поліції в Дубровиці; затримав Шеремету 1921', 'povstannia'),
 ('Латта', 'Антоній Латта', 'Antoni Łatta', 'Дубровиця', 'dombrovytsia', 'лісничий Плятерів; свідок обвинувачення 1920–1923', 'khronika'),
 ('Стасевич', 'Броніслава Стасевич', 'Bronisława Stasiewicz zd. Głowacka', '', '', 'свідок 1922; переказувала чутки про Пирішка; можливо, та сама, що Броніслава Старчевська', 'pidsudni'),
 ('Димковський', 'Ян Димковський', 'Jan Dymkowski', 'Дубровиця', 'dombrovytsia', 'лісничий Плятерів, згодом війт ґміни; свідок', 'pidsudni'),
 ('Кустов', 'Петро Кустов', 'Piotr Kustow', 'Воробин', 'vorobyn', 'урятував Сибіковського від розстрілу', 'khronika'),
 ('Конончук', 'Олександр Конончук', 'Aleksander Konończuk', 'Дубровиця', 'dombrovytsia', 'поставив на голосування долю полонених; Мацкевич називає його змовником 1918 року; розстріляний 1937', 'povstannia'),
 ('Вальковець', 'Ігнацій Вальковець', 'Ignacy Walkowiec', 'Мочулище', 'mochulyshche', 'свідок захисту Шеремети', 'pidsudni'),
 ('Пирішко', 'Дмитро Пирішко', 'Dymitr Peryszko', 'Мочулище', 'mochulyshche', 'свідок захисту Шеремети', 'pidsudni'),
 ('Деркач', 'Роман Деркач', 'Roman Derkacz', 'Мочулище', 'mochulyshche', 'свідок захисту Шеремети', 'pidsudni'),
 ('Пляшко', 'Пляшко', 'Płaszko / Płasko', '', '', 'голова ґміни Дубровиця 1918; свідок захисту Будкевича', 'holosy'),
 ('Рабешко', 'Григорій Рабешко', '', 'Дубровиця', 'dombrovytsia', 'заступник голови ґміни 1918; свідок захисту Будкевича', 'pidsudni'),
 ('Красько', 'Роман Красько', 'Roman Kraśko', "Орв'яниця", 'orvianytsia', 'солтис Орв\'яниці; свідок', 'pidsudni'),
 ('Кузьмич', 'Трохим Кузьмич', 'Trofim Kuźmicz', "Орв'яниця", 'orvianytsia', 'мельник; свідок захисту Будкевича', 'pidsudni'),
 ('Будкевич', 'Максим Будкевич', 'Maksym Budkiewicz', "Орв'яниця", 'orvianytsia', 'брат підсудного; свідок захисту', 'pidsudni'),
 ('Будкевич', 'Петро Будкевич', '', "Орв'яниця", 'orvianytsia', 'десятник; свідок майнового опису', 'pidsudni'),
 ('Деркач', 'Іван Деркач', 'Jan Derkacz', "Орв'яниця", 'orvianytsia', 'свідок захисту Будкевича', 'pidsudni'),
 ('Гафко', 'Павло Гафко', 'Paweł Hafko', '', '', 'в\'язень, свідок захисту', 'pidsudni'),
 ('Цибульський', 'Никон Цибульський', 'Nikon Cybulski', 'Дубровиця', 'dombrovytsia', 'підмайстер Пирішка; свідок захисту', 'pidsudni'),
 ('Мосейчук', 'Єремія Мосейчук', 'Jeremiej Mosiejczuk', 'Дубровиця', 'dombrovytsia', 'шваґер Пирішка; свідок захисту', 'pidsudni'),
 ('Юхно', 'Пилип Юхно', 'Filip Juchno', 'Дубровиця', 'dombrovytsia', 'двоюрідний брат Пирішка; свідок захисту', 'pidsudni'),
 ('Бернацький', 'Стефан Бернацький', 'Stefan Biernacki', 'Дубровиця', 'dombrovytsia', 'свідок захисту Пирішка', 'pidsudni'),
 ('Клюйко', 'Юхим Клюйко', 'Jefim Kłujko', 'Берестя', 'berestia', "свідок захисту Дем'янця", 'pidsudni'),
 ('Подолянко', 'Іван Подолянко', 'Jan Podolanko', 'Берестя', 'berestia', "свідок захисту Дем'янця", 'pidsudni'),
 ('Боковець', 'Григорій Боковець', 'Grzegorz Bukowiec', 'Берестя', 'berestia', "свідок захисту Дем'янця", 'pidsudni'),
 ('Олехнович', 'Христофор Олехнович', 'Chrystofor Olechniejowicz / Aleksiejewicz', 'Колки', 'kolky', 'свідок захисту Харківця', 'pidsudni'),
 ('Яцута', 'Каленик Яцута', 'Kalenik Jacuta', 'Колки', 'kolky', 'свідок захисту Харківця', 'pidsudni'),
 ('Шматюк', 'Микола Шматюк', 'Mikołaj Szmatuk / Zamatiuk', 'Колки', 'kolky', 'свідок захисту Харківця', 'pidsudni'),
 ('Петрушко', 'Григорій Петрушко', 'Grzegorz Pietruszka', 'Селець', 'selets', 'свідок захисту Курача-Зайця', 'pidsudni'),
 ('Сидоришин', 'Микола Сидоришин', 'Mikołaj Sidoryszyn', 'Селець', 'selets', 'свідок захисту Курача-Зайця', 'pidsudni'),
 ('Петрушко', 'Яків Петрушко', 'Jakób Pietruszka', 'Селець', 'selets', 'свідок захисту Курача-Зайця', 'pidsudni'),
 ('Євчук', 'Юзеф Євчук', 'Józef Jewczuk', 'Дубровиця', 'dombrovytsia', 'свідок захисту Нашори', 'pidsudni'),
 ('Салівонов', 'Тит Салівонов', 'Tit Saliwonow', 'Дубровиця', 'dombrovytsia', 'свідок захисту Нашори', 'pidsudni'),
 ('Конончук', 'Самійло Конончук', 'Samuił Konończuk', 'Дубровиця', 'dombrovytsia', 'свідок захисту Нашори; не з\'явився через хворобу', 'pidsudni'),
 ('Ілюшко', 'Філіп Ілюшко', 'Filip Iluszko', '', '', 'в\'язень, свідок захисту', 'pidsudni'),
 ('Маньковський', 'Абрам Маньковський', 'Abram Mańkowski', 'Дубровиця', 'dombrovytsia', 'купець; 1918 пограбований і вивезений до Коростеня', 'pidsudni'),
 ('Зейгель', 'Манус Зейгель', 'Manus Zejgiel', 'Дубровиця', 'dombrovytsia', 'торговець; переховував Свириденка після нападу', 'pidsudni'),
 ('Шимонський', 'Станіслав Шимонський', 'Stanisław Szymoński', 'Воробин', 'vorobyn', 'робітник тартака у Воробині; свідок 1923', 'pidsudni'),
 ('Лось', 'Пилип Лось', 'Filip Łoś', 'Дубровиця', 'dombrovytsia', 'повернувся 1921 з Шереметою й Лясковцем («Козаки»)', 'liudy'),
 ('Лось', 'Іван Лось', '', 'Дубровиця', 'dombrovytsia', 'артилерист, командир бронепоїзда; табір на болоті «Козаки», 1921; розстріляний 1937', 'liudy'),
 ('Дубинець', 'Роман Дубинець', 'Roman Dubieniec', 'Дубровиця', 'dombrovytsia', 'повернувся 1921 з Шереметою й Лясковцем («Козаки»)', 'liudy'),
 ('Раськевич', 'Омелян Раськевич, син Корнія', 'Emiljan Raśkiewicz / Roskiewicz', 'Бережки', 'berezhky', '1924 — за доносом підозрюваний у нападі; набої в колишньому хліві; не засуджений', 'nevynni'),
 ('Красько', 'Леон Красько', 'Leon Kraśko', '', '', 'у справі є згадки про його участь у нападі', 'povstannia'),
 ('Рабешко', 'Федір Рабешко, син Павла', 'Fedor Rebeszko / Rabeszko', 'Дубровиця', 'dombrovytsia', 'поранений під Воробином; обвинувачений, розшукуваний', 'poraneni'),
 ('Рабешко', 'Федір Рабешко, син Юзефа', 'Fedor Rebeszko', 'Дубровиця', 'dombrovytsia', 'коваль; 1920 помилково заарештований замість однофамільця', 'nevynni'),
 ('Рабешко', 'Ксенія Рабешко', 'Ksenja Rebeszko', 'Дубровиця', 'dombrovytsia', 'дружина коваля Федора; прохання 1920', 'nevynni'),
 ('Правник', 'Олександр Правник', 'Aleksander Prawnik', "Орв'яниця", 'orvianytsia', 'поранений під Воробином; обвинувачений, розшукуваний', 'poraneni'),
 ('Будкевич', 'Сергій Будкевич, син Терентія', 'Sergjusz Budkiewicz', "Орв'яниця", 'orvianytsia', 'поранений під Воробином; обвинувачений, розшукуваний', 'poraneni'),
 ('Будкевич', 'Федір Будкевич, син Терентія', 'Fedor Budkiewicz', "Орв'яниця", 'orvianytsia', 'поранений під Воробином (книга хворих № 126); обвинувачений, розшукуваний', 'poraneni'),
 ('Будкевич', 'Федір (Григорій) Будкевич', 'Fedor / Grzegorz Budkiewicz', "Орв'яниця", 'orvianytsia', 'поранений під Воробином; обвинувачений, розшукуваний', 'poraneni'),
 ("Дем'янець", "Марко (Матвій) Дем'янець", 'Marko Demjaniec', 'Берестя', 'berestia', 'поранений під Воробином; обвинувачений, розшукуваний', 'poraneni'),
 ('Конончук', 'Григорій Конончук, син Максима', 'Grzegorz Konończuk', 'Дубровиця', 'dombrovytsia', 'поранений під Воробином; 1921 — комісар у Радянській Росії', 'liudy'),
 ('Конончук', 'Василь Конончук, син Василя', 'Wasyl Konończuk', 'Дубровиця', 'dombrovytsia', '«комендант нападу»; поранений; розстріляний петлюрівцями 1919', 'liudy'),
 ('Конончук', 'Михайло Конончук, син Василя', 'Michał Konończuk', 'Дубровиця', 'dombrovytsia', 'обвинувачений, розшукуваний; утік до більшовиків', 'liudy'),
 ('Конончук', 'Михайло Конончук, син Самуїла', 'Michał Konończuk', 'Дубровиця', 'dombrovytsia', 'двічі помилково заарештований замість однофамільця', 'nevynni'),
 ('Велюнець', 'Марко Велюнець, син Яна', 'Marko Wieluniec', 'Селець', 'selets', 'поранений під Воробином; обвинувачений, розшукуваний', 'poraneni'),
 ('Велюнець', 'Марко Велюнець, син Якова', 'Marek Wieluniec', 'Селець', 'selets', 'двічі помилково заарештований замість однофамільця', 'nevynni'),
 ('Мороз', 'Михайло Мороз', 'Michał Moroz vel Olifirczuk', 'Мочулище', 'mochulyshche', 'візник Плятерів, колишній жандарм; обвинувачений, розшукуваний', 'liudy'),
 ('Оліфірчук', 'Михайло Мороз-Оліфірчук', 'Michał Moroz vel Olifirczuk', 'Мочулище', 'mochulyshche', 'візник Плятерів; обвинувачений, розшукуваний', 'liudy'),
 ('Садовський', 'Олександр Садовський', 'Aleksander Sadowski', 'Дубровиця', 'dombrovytsia', 'військовий комісар ревкому, нар. 1885; втік до Радянської Росії', 'liudy'),
 ('Садовський', 'Антон Садовський', 'Antoni Sadowski', 'Дубровиця', 'dombrovytsia', 'голова ревтрибуналу, нар. 1892; розстріляний петлюрівцями', 'povstannia'),
 ('Садовський', 'Рубін Садовський', '', 'Дубровиця', 'dombrovytsia', 'жандармерія називає його членом ревтрибуналу; загинув', 'povstannia'),
 ('Лясковець', 'Микола Лясковець, син Якова', 'Mikołaj Laskowiec', 'Дубровиця', 'dombrovytsia', 'учитель, ватажок ревкому 1918; розшукуваний; двоюрідний брат Степана; розстріляний 1937', 'liudy'),
 ('Лясковець', "В'ячеслав Лясковець, син Якова", 'Wiaczesław Laskowiec', 'Дубровиця', 'dombrovytsia', 'нар. 1888; командир групи під Воробином, «Орлов»; розшукуваний 1920; засуджений НКВС до розстрілу 1937', 'liudy'),
 ('Петрушко', 'Ісаак Петрушко', 'Izaak Pietruszka', 'Мочулище', 'mochulyshche', 'вів загін у Мочулищі; помер у в\'язниці 21.XII.1921', 'liudy'),
 ('Гончар', "Лук'ян Гончар", 'Łukjan Gonczar', 'Острівці', 'ostrivtsi', 'обвинувачений; помер у Ковельській в\'язниці 1922', 'pidsudni'),
 ('Гончар', 'Хома Гончар', 'Choma Gonczar', 'Острівці', 'ostrivtsi', 'заарештований 1920', 'khronika'),
 ('Гончар', 'Уляна Гончар', 'Uljana Gonczar', 'Острівці', 'ostrivtsi', 'дружина Лук\'яна; свідок 1920', 'khronika'),
 ('Мозоль', 'Кирило Мозоль', 'Kirył Mozoł vel Gerasimczuk vel Będziało', 'Крупове', 'krupove', '«комендант нападу»; помер у Ковелі 1922', 'liudy'),
 ('Герасимчук', 'Кирило Мозоль-Герасимчук', 'Kirył Mozoł vel Gerasimczuk', "Орв'яниця", 'orvianytsia', '«комендант нападу»; помер у Ковелі 1922', 'liudy'),
 ('Мітлюх', 'Прокіп Мітлюх', 'Prokop Mitluch', 'Дубровиця', 'dombrovytsia', 'закопував розстріляних; заарештований 1919, помер у Луцькій тюрмі 1920', 'nevynni'),
 ('Мітлюх', 'Андрій Мітлюх', 'Andrzej Mitluch', 'Дубровиця', 'dombrovytsia', 'син Прокопа, 16 років; заарештований 1919', 'nevynni'),
 ('Пальонка', 'Павло Пальонка', 'Paweł Palenko', 'Дубровиця', 'dombrovytsia', 'заарештований 1919 за доносом; звільнений 1920', 'nevynni'),
 ('Пальонка', 'Микола Пальонка, син Павла', 'Mikołaj Palonka', 'Дубровиця', 'dombrovytsia', 'заарештований 1919 за доносом; звільнений 1920', 'nevynni'),
 ('Пальонка', 'Ярина Пальонка', 'Jaryna Palenka', 'Дубровиця', 'dombrovytsia', 'дружина Павла; прохання 1919–1920', 'nevynni'),
 ('Кузин', 'Петро Кузин', 'Piotr Kuźmin', 'Селець', 'selets', 'заарештований 1919 за доносом сусідки; звільнений 1920', 'nevynni'),
 ('Міндер', 'Меланія Міндер', 'Melanja Minder', 'Селець', 'selets', 'донесла на Петра Кузина під час суперечки за землю', 'nevynni'),
 ('Боковець', 'Влас Боковець', 'Włas Bykowiec', 'Берестя', 'berestia', 'лановий маєтку Воробин; заарештований 1919, справу припинено 1921', 'nevynni'),
 ('Боковець', 'Анна Боковець', 'Anna Bykowiec', 'Берестя', 'berestia', 'дружина Власа; прохання 1920', 'nevynni'),
 ('Харківець', 'Онуфрій Харківець, син Леонтія', 'Onufry Charkowiec', 'Колки', 'kolky', '67 років; 1920 помилково заарештований', 'nevynni'),
 ('Раськевич', 'Григорій Раськевич, син Корнія', 'Grzegorz Raśkiewicz / Roskiewicz', 'Бережки', 'berezhky', '1924 — набої в колишньому хліві; донос небожа; не засуджений', 'nevynni'),
 ('Раськевич', 'Прокіп Раськевич', 'Prokop Raśkiewicz', 'Бережки', 'berezhky', 'небіж; свідчив проти братів Раськевичів, 1924', 'nevynni'),
 ('Раськевич', 'Олексій Раськевич', 'Aleksy Raśkiewicz', 'Бережки', 'berezhky', 'покійний; за свідченнями 1924 — убив начальника міліції Олександрова', 'nevynni'),
 ('Таборовець', 'Сафрон Таборовець', 'Safron Taborowiec', 'Бережки', 'berezhky', 'купив хліви Раськевичів 1922; обшук 1924', 'nevynni'),
 ('Якимов', 'Юзеф Якимов', 'Józef Jakimow', 'Бережки', 'berezhky', '68 років, опікун сироти Євгенії Раськевич; свідок 1924', 'nevynni'),
 ('Ходунько', 'Стефан Ходунько', 'Stefan Hodunko', "Задуб'я [?]", '', 'утік від поліції 1924; підозрюваний у нападі', 'nevynni'),
 ('Будкевич', 'Ганна Будкевич', 'Anna Budkiewicz', "Орв'яниця", 'orvianytsia', 'дружина Степана; прохання й порука громади, 1921', 'nevynni'),
 ("Дем'янець", "Григорій Дем'янець", 'Grzegorz Demjaniec', 'Берестя', 'berestia', 'батько підсудного Івана; прохання, 1921', 'pidsudni'),
 ('Ракович', 'Мирон Ракович', 'Miron Rakowicz', 'Дубровиця', 'dombrovytsia', 'сусід Пальонків; свідок 1920', 'nevynni'),
 ('Залевський', 'Юзеф Залевський', 'Józef Zalewski', 'Дубровиця', 'dombrovytsia', 'свідок 1920', 'nevynni'),
 ('Бердников', 'Павло Бердников', 'Paweł Berdnikow', 'Дубровиця', 'dombrovytsia', 'судовий слідчий у Дубровиці 1918; свідок про ревком і ревтрибунал', 'povstannia'),
 ('Мачурадзе', 'Семен Мачурадзе', '', 'Дубровиця', 'dombrovytsia', 'прокурор ревтрибуналу 1918', 'povstannia'),
 ('Мушер', 'Мушер', '', 'Дубровиця', 'dombrovytsia', 'учитель, «Бунд»; член ревкому 1918', 'povstannia'),
 ('Фішман', 'Фішман', '', 'Дубровиця', 'dombrovytsia', 'учитель, «Бунд»; член ревкому 1918', 'povstannia'),
 ('Рахлін', 'Овсій Рахлін', '', 'Дубровиця', 'dombrovytsia', 'жандармерія називає його членом ревтрибуналу', 'povstannia'),
 ('Бовгиря', 'Григорій Бовгиря', '', 'Дубровиця', 'dombrovytsia', 'завідувач при маєтках Плятерів; жандармерія називає його членом ревтрибуналу; убитий петлюрівцями 8.III.1919', 'povstannia'),
 ('Полторацький', 'Полторацький', 'Półtoracki', '', '', 'судовий слідчий з Володимирця; страчений ревтрибуналом 1918', 'povstannia'),
 ('Більчинський', 'Більчинський', 'Bilczyński', 'Дубровиця', 'dombrovytsia', 'аптекар; страчений 1918', 'povstannia'),
 ('Більчинська', 'Ядвіга Більчинська', 'Jadwiga Bilczyńska', 'Дубровиця', 'dombrovytsia', 'власниця аптеки; свідок 1919–1920', 'khronika'),
 ('Старчевська', 'Броніслава Старчевська', 'Bronisława Starczewska', 'Золоте', 'zolote', 'свідок 1920: слова Федора Рабешка', 'holosy'),
 ('Буйновський', 'Станіслав Буйновський', 'Stanisław Bujnowski', 'Дубровиця', 'dombrovytsia', 'вартовий маєтку; свідок 1920', 'holosy'),
 ('Галушкевич', 'Яків Галушкевич', 'Jakób Hałuszkiewicz', 'Воробин', 'vorobyn', 'садівник у Воробині; свідок 1920', 'khronika'),
 ('Голяка', 'Антон Голяка', 'Antoni Golak', 'Острівці', 'ostrivtsi', 'свідок 1920', 'khronika'),
 ('Гваздюк', 'Томаш Гваздюк', 'Tomasz Hwaździuk / Hnatowski', 'Мочулище', 'mochulyshche', 'староста Мочулища й Острівка; свідок 1920 (у 1922 р. — Гнатовський)', 'khronika'),
 ('Кулінський', 'Юзеф Кулінський', 'Józef Kuliński', 'Дубровиця', 'dombrovytsia', 'працівник цегельні; свідок 1920', 'khronika'),
 ('Шевчук', 'Платон Шевчук', 'Płaton Szewczuk', 'Крупове', 'krupove', 'свідок 1920', 'khronika'),
 ('Тєлєжко', 'Ян Тєлєжко', 'Jan Tieleżko', '', '', 'свідок 1920', 'khronika'),
 ('Попович', 'Ян Попович', 'Jan Popowicz', '', '', 'свідок 1920', 'khronika'),
 ('Цегельник', 'Мойсей Цегельник', 'Mojżesz Cegielnik / Kuźmicz', 'Дубровиця', 'dombrovytsia', 'поранений під Воробином; розшукуваний', 'poraneni'),
 ('Нашора', 'Ігнат Нашора', 'Ignat Naszora', 'Дубровиця', 'dombrovytsia', 'у ґмінній відомості 1920 року — серед підозрюваних у вбивстві слідчого Полторацького; розстріляний 1938', 'liudy'),
 ('Красицький', 'Стефан Красицький', 'Stefan Krasicki', 'Дубровиця', 'dombrovytsia', 'комендант постерунку польової жандармерії 1919–1920', 'sud'),
 ('Родзевич', 'Родзевич', 'Rodziewicz', '', '', 'слідчий суддя в особливо важливих справах, Луцьк, 1920–1921', 'sud'),
 ('Крестовський', 'Владислав Крестовський', 'Władysław Krestowski', '', '', 'повірений князів Любомирських; свідок 1920', 'zahybli'),
]
for sur, shown, orig, vname, vslug, role, anc in SUD1923:
    akt_add(sur, shown, orig, '1918', SUD_T, SUD_U + '#' + anc, vname, vslug, role)
# ── реєстр учасників повстання 1918: біографії з povstantsi-1918.html ──
W18_N = 0
for p in W18P:
    sl = w18_places(p)
    vname = PLACES[sl[0]]['name'] if sl else re.sub(r'\s*\(\?\)', '', p.get('place') or '').strip(' —')
    for sur in w18_surnames(p):
        k = skey(sur)
        if len(k) < 3: continue
        b = bucket(k, sur, 'ua')
        b['w18'].append([p['name'], p.get('alt', ''), w18_life(p), p['role'], vname, sl[0] if sl else '', p['id'], p.get('photo', '')])
        W18_N += 1
# метричні книги: розшифровки додаються у metrics-records.csv (див. шаблон metrics-records-template.csv)
import csv
MBOOKS = {str(b['id']): b for b in J('metrychni-knyhy.json')}
VKEY = {}
for _k, _p in PLACES.items():
    for _n in [_p['name']] + [a for a in _p['alt'] if a]:
        VKEY.setdefault(skey(_n), _k)
for _n in ('Домбровица', 'Домбровиця', 'Dąbrowica', 'Dombrowica', 'Дубровица'): VKEY[skey(_n)] = 'dombrovytsia'
MET_N = 0
mpath = os.path.join(ROOT, 'metrics-records.csv')
if os.path.exists(mpath):
    for row in csv.DictReader(open(mpath, encoding='utf-8-sig')):
        ln = (row.get('surname') or '').strip()
        if not ln or ln.startswith('#'): continue
        k = skey(ln)
        if len(k) < 3: continue
        b = bucket(k, ln, 'ua' if re.search(r'[А-Яа-яІіЇїЄєҐґ]', ln) else 'pl')
        bk = MBOOKS.get((row.get('book_id') or '').strip(), {})
        vraw = (row.get('village') or '').strip(); vslug = VILL.get(vraw, '') or VKEY.get(skey(vraw), '')
        if vslug: row['village'] = PLACES[vslug]['name'] if vslug in PLACES else vraw
        b['met'].append([(row.get('year') or '').strip(), (row.get('event') or '').strip(), (row.get('first') or '').strip(), (row.get('role') or '').strip(),
                         (row.get('village') or '').strip(), vslug, (row.get('notes') or '').strip(),
                         (bk.get('church', '') + (' · ' + bk.get('archive', '') if bk.get('archive') else '')).strip(' ·'), (row.get('page') or '').strip(), (row.get('url') or '').strip()])
        MET_N += 1
for d in PRESS:
    for full in d.get('people') or []:
        s = surname(full)
        k = skey(s)
        if k in SR and len(k) >= 3:
            if d['id'] not in [x[0] for x in SR[k]['press']]:
                SR[k]['press'].append([d['id'], d['year'] or '', d['headline'], full.strip()])
                SR[k]['forms'][s] = SR[k]['forms'].get(s, 0) + 5
# ── зведення прізвищ, що різняться однією літерою (Приходько / Приходико) ──
def lev1(a, b):
    """True, якщо слова різняться рівно одною вставкою, пропуском чи заміною."""
    if a == b or abs(len(a) - len(b)) > 1: return False
    if len(a) > len(b): a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]: i += 1
    return a[i + (len(a) == len(b)):] == b[i + 1:]
VOW = set('aeiou')
def diff_soft(a, b):
    """Різниця лише в голосній або в i/e (типово для передачі писарем), а не в приголосній."""
    if len(a) == len(b): return [x for x, y in zip(a, b) if x != y][0] in VOW and [y for x, y in zip(a, b) if x != y][0] in VOW
    l, sh = (a, b) if len(a) > len(b) else (b, a)
    i = 0
    while i < len(sh) and sh[i] == l[i]: i += 1
    return l[i] in VOW
def size(b): return sum(len(b[f]) for f in SRC)
def srcs(b): return {'vot' if f == 'rad' else f for f in ('akt', 'inv', 'met', 'ww', 'vot', 'rad') if b[f]}   # виборці й ради 1938 — один польський запис тієї самої гміни
keys = sorted(SR, key=lambda k: -size(SR[k]))
ALIAS = {}
by3 = {}
for k in keys: by3.setdefault(k[:3], []).append(k)
for k in keys:
    if k in ALIAS or len(k) < 6: continue
    for o in by3.get(k[:3], []):
        if o == k or o in ALIAS or len(o) < 6 or o[-2:] != k[-2:]: continue
        so = srcs(SR[o]); sk = srcs(SR[k])
        cross = len(so) == 1 and not so & sk          # варіант трапляється лише в одному джерелі, і не в тому, де основне написання
        ins_i = len(k) != len(o) and len(set(k) ^ set(o)) <= 1 and ('i' in (set(k) ^ set(o)) or 'e' in (set(k) ^ set(o)))
        ao = len(k) == len(o) and any(i < 4 and {x, y} == {'a', 'o'} for i, (x, y) in enumerate(zip(k, o)) if x != y)
        iko = (k.endswith('ko') and o == k[:-2] + 'iko') or (o.endswith('ko') and k == o[:-2] + 'iko')   # Приходько / Приходико
        if iko or (lev1(k, o) and diff_soft(k, o) and cross and not ao and (len(k) == len(o) or ins_i) and size(SR[o]) <= size(SR[k])):
            t = SR[k]; f = SR.pop(o)
            for fld in SRC: t[fld] += f[fld]
            for fm, c in f['forms'].items(): t['forms'][fm] = t['forms'].get(fm, 0) + c
            ALIAS[o] = k
by3 = None
# ── ручне зведення написань (surnames-fix.json): помилки писарів і переписувачів ──
FIX = {a: b for a, b in J('surnames-fix.json').items() if a != '_'}
def _res(k, seen=()):
    while k in FIX and k not in seen: seen = seen + (k,); k = FIX[k]
    return ALIAS.get(k, k)
for o in list(FIX):
    k = _res(o)
    if o == k or o not in SR or k not in SR: continue
    t = SR[k]; f = SR.pop(o)
    for fld in SRC: t[fld] += f[fld]
    for fm, c in f['forms'].items(): t['forms'][fm] = t['forms'].get(fm, 0) + c
    ALIAS[o] = k
for a in list(ALIAS):
    ALIAS[a] = _res(ALIAS[a])
def disp(b):
    cyr = [f for f in b['forms'] if re.search(r'[А-Яа-яІіЇїЄєҐґ]', f)]
    own = [f for f in cyr if skey(f) == b['k']]                     # основне написання — те, що відповідає ключу родини
    pool = own or cyr or list(b['forms'])
    return sorted(pool, key=lambda f: (-b['forms'][f], len(f)))[0]
SUM, CH = [], {}
for k, b in SR.items():
    b['name'] = disp(b); b['variants'] = sorted(b['forms'], key=lambda f: -b['forms'][f])
    del b['forms']
    if not b['rad']: del b['rad']                  # нове джерело: порожнє поле не пишемо, сторінка читає b.rad || []
    a20 = sum(1 for x in b['akt'] if str(x[2]).isdigit() and int(x[2]) >= 1800)
    # [ключ, прізвище, інвентар, 1914–17, виборці 1938, преса, метрики, акти XVII ст., справа 1918, реєстр повстання 1918, ради й управи 1938]
    SUM.append([k, b['name'], len(b['inv']), len(b['ww']), len(b['vot']), len(b['press']), len(b['met']), len(b['akt']) - a20, a20, len(b['w18']), len(b.get('rad', []))])
    CH.setdefault(k[0], {})[k] = b
for c, part in CH.items():
    json.dump(part, open(os.path.join(ROOT, 'surnames-' + c + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
SUM.sort(key=lambda x: x[1].lower())
json.dump(ALIAS, open(os.path.join(ROOT, 'surnames-alias.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(SUM, open(os.path.join(ROOT, 'surnames-index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# у пошуку: прізвища ведуть на сторінку прізвища
S[:] = [x for x in S if x['t'] != 'surname']
for k, nm, a, w, v, pr, mt, ak, a20, w18, rd in SUM:
    parts = []
    if ak: parts.append('XVII ст.: %d' % ak)
    if a: parts.append('бл. 1800: %d %s' % (a, 'двір' if a == 1 else 'двори' if a < 5 else 'дворів'))
    if mt: parts.append('XIX ст.: %d' % mt)
    if w: parts.append('1914–1917: %d' % w)
    if w18: parts.append('повстання 1918: %d' % w18)
    if a20: parts.append('справа 1918: %d' % a20)
    if v: parts.append('виборці 1938: %d' % v)
    if rd: parts.append('ради 1938: %d' % rd)
    if pr: parts.append('преса: %d' % pr)
    if a + w + v + pr + mt + ak + a20 + w18 + rd < 1: continue
    S.append({'t': 'surname', 'n': nm, 's': ' · '.join(parts), 'u': 'prizvyshcha.html?s=' + k, 'k': norm(' '.join(SR[k]['variants']))[:200], 'sk': k})
S[:] = [x for x in S if vydno(x['u'])]
json.dump(S, open(os.path.join(ROOT, 'search-index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('akt persons:', AKT_N, '| w18 registry:', W18_N, '| metric records:', MET_N, '| rady 1938: %d persons, %d surname entries' % (RAD_P, RAD_N), '| merged variants:', len(ALIAS), '| surnames:', len(SUM), '| multi-source:', sum(1 for x in SUM if sum(1 for y in x[2:] if y) >= 2), '| search items:', len(S))

# ═════════ ПОВНОТЕКСТОВИЙ ПОКАЖЧИК (search-text.json): слова з текстів статей, актів, реєстрів і сторінок ═════════
# Для кожного тексту — набір основ слів (перші 8 літер), щоб пошук знаходив «бурштин» у «бурштину», «бурштиновий».
def words_of(t):
    t = norm(_txt(t))
    return {w[:8] for w in re.findall(r'[a-zа-яіё0-9]+', t.replace('ы', 'и')) if len(w) >= 3 and not w.isdigit() or (w.isdigit() and len(w) == 4)}
STOP = set(norm(x)[:8] for x in 'що як від для або але при про під над між без цей цього цієї того тому також який яка яке які його її їх вони воно він вона було були буде бути має мали році року роки років через після перед після дуже тільки ще вже так все всі всіх '.split())
FT = []
def ft(title, sub, url, kind, *texts):
    ws = set()
    for x in texts: ws |= words_of(x)
    ws -= STOP
    if ws: FT.append([title, sub, url, kind, ' '.join(sorted(ws))])
for d in PRESS:
    ft(d['headline'], '%s · %s' % (d['year'] or 'без дати', d['source']), 'presa.html?id=' + d['id'], 'press',
       d.get('headline'), d.get('subheadline'), d.get('translation'), d.get('historicalNote'), ' '.join(d.get('tags') or []), ' '.join(d.get('themes') or []))
for a in AKTY + VLAS:
    url = akt_url(a)
    ft(a.get('title', ''), akt_sub(a), url, 'doc', a.get('title'), a.get('summary'), a.get('translation'), a.get('persons'), a.get('placesIdx'), a.get('subjects'))
# креслення й плани 1925–1936 (ДАВО, ф. 46): кожна справа окремо — tools/kreslennia/data.json
_KR = os.path.join(ROOT, 'tools', 'kreslennia', 'data.json')
KRESL = json.load(open(_KR, encoding='utf-8'))['docs'] if os.path.exists(_KR) else []
for d in KRESL:
    ft(d['title'], '%s · ДАВО, ф. 46, оп. %s, спр. %s' % (d['sort'][:4], d['op'], d['sprava']), 'kreslennia.html#' + d['id'], 'doc',
       d['title'], ' '.join(d['summary']), ' '.join(d['chips']), ' '.join(x for b in d['text'] for x in b['uk']))
PAGES = [('piiary.html', 'Піари в Дубровиці', '1681–1832 · монастир, школа, ректори, села, межові камені'),
         ('piiary-shkola.html', 'Школа дубровицьких піарів', 'піари · чого вчили, учителі, медалі, бібліотека'), ('piiary-uchni.html', 'Учні дубровицьких піарів за абеткою', 'піари · повний список імен, 1699–1830'),
         ('piiary-istoriia.html', 'Піари в Дубровиці: уся історія', 'піари · одна розповідь від договору 1681 року до сьогодні'), ('piiary-monastyr.html', 'Монастир і костел піарів', 'піари · заснування, план, пожежа, мурований костел'), ('piiary-biblioteka.html', 'Бібліотека піарів', 'піари · 740 назв каталогу 1805 року на полицях, титульні сторінки, мапа друкарень'), ('piiary-dzherela.html', 'Джерела про піарів', 'піари · 104 документи з шифрами, архіви, преса, книжки, перегорнуті збірки'), ('piiary-klas.html', 'Якби ти тут учився', 'піари · обери вік і рік: однокласники, оцінки, хата, розклад, спогади учнів'), ('piiary-kabinet.html', 'Фізичний кабінет піарів', 'піари · прилади 1805 року, десять дослідів, весь реєстр'), ('piiary-sad.html', 'Монастирський сад піарів', 'піари · три тераси над Горинню, садівники, оранжерея'), ('piiary-dokumenty.html', 'Документи дубровицьких піарів', 'піари · 104 документи за темами, пошук у перекладах'), ('piiary-den.html', 'Один день у монастирі піарів', 'піари · розпорядок дня 1805 року, уроки, обід, слуги'), ('piiary-pobut.html', 'Як жили піари', 'піари · побут: кухня, посуд, їжа, пиво, одяг, печі, хвороби, карцер, свята, витрати батька на сина-ченця'), ('piiary-liudy.html', 'Ректори, ченці й слуги монастиря', 'піари · ректори, 53 ченці 1796–1807 років, слуги, органіст, померлі'),
         ('slovnyk.html', 'Словник давніх слів', 'глосарій · конвікт, волока, юридика, чинш, орнат: 350 слів простою мовою'),
         ('piiary-zemli.html', 'Землі й села піарів', 'піари · сім каменів, Стрільськ, Глушиця'), ('piiary-kinets.html', 'Як закрили монастир піарів', 'піари · 1831–1832 і доля ченців'), ('karty.html', 'Карти й аерофото Дубровиці', 'аерофото 1917–1971, плани 1855 і 1862 років'), ('rejestr-1665.html', 'Реєстр збитків 1665 року', '1665 · Пінський гродський суд'), ('zhaloba-1650.html', 'Жалоба про спустошення маєтку 1650', 'реляція, маніфестація й атестація 1650 р.'),
         ('sumariusz-1642.html', 'Сумаріуш маєтку Дубровиця 1642', 'доходи маєтку'), ('inventar-1780.html', 'Інвентар маєтку графа Плятера', 'бл. 1780–1820'),
         ('history.html', 'Історія Дубровиці', 'розділ сайту'), ('plater.html', 'Граф Юзеф Плятер', 'постать'), ('radzyvil.html', 'Князь Домінік Радзивіл', 'постать'),
         ('architecture.html', "Пам'ятки Дубровиці", 'розділ сайту'), ('jewish-history.html', 'Єврейська спадщина Дубровиці', 'розділ сайту'),
         ('atlas-1798.html', 'Атлас Волинської губернії 1798', 'розділ сайту'), ('atlas-1798-analityka.html', 'Аналітика атласу 1798', 'розділ сайту'), ('mapa-1929.html', 'Міжвоєнний період', 'мапа 1921–1939: перепис, школи, вибори, адресні книги, реєстр фірм, виборці'), ('plan-mista.html', 'План міста 1930-х років', 'інтерактивний план міста з аерофото'),
         ('vlasnyky-pechatky.html', 'Печатки й підписи власників Дубровиці', 'князі й власники'),
         ('vlasnyky-zhyttia.html', 'Як жили в Дубровиці, 1560–1650', 'торг, ремесла, ціни, утікачі'),
         ('metrychni-knyhy.html', 'Метричні книги', 'каталог'), ('worobin-3d.html', '«Бібліотека» Плятерів у Воробині', '3D-реконструкція'), ('kostel-3d.html', 'Костел Іоанна Хрестителя', '3D-модель'),
         ('persha-svitova.html', 'Перша світова війна', 'мешканці Дубровиччини в документах 1914–1918'), ('contacts.html', 'Про проєкт', 'команда, методологія, подяки'),
         ('nimecki-donesennia-1941.html', 'Дубровиця в німецьких паперах 1941–1943 років', '7 липня 1941, журнали дивізій, окупаційна адміністрація · NARA'),
         ('napady-1922.html', 'Напади в Сарненському повіті, 1922 рік', 'поліційний список пограбувань і вбивств · NARA, M1751'),
         ('viina-na-karti.html', 'Війна на карті: Дубровиччина 1941–1945', 'рухома карта подій і фронту'),
         ('viina-24-liutoho.html', '24 лютого 1944 на карті', 'рух бою за Дубровицю за годинами'),
         ('bii-24-liutoho-1944.html', 'Бій за Дубровицю 24 лютого 1944 року', 'частини, карта, день по годинах, втрати, свідчення · NARA, ЦДАГО, ДАРО'),
         ('radianski-dokumenty-1944.html', 'Дубровиця в радянських військових документах 1944 року', 'січень – червень 1944, взяття міста, бомбардування, міст, станція, план міста · ЦАМО'),
         ('zhurnal-61-armii-1944.html', 'Журнал 61-ї армії, березень – червень 1944', 'день за днем: Дубровиця, Селець, Воробин, Тумень, Городище, Річиця · ЦАМО'),
         ('partyzany-1943.html', 'Дубровиця в партизанських документах 1942–1944', 'загін імені Шевченка, підриви в місті, схема залог, реквізиції в селах · ЦДАГО'),
         ('spohady-viiny.html', 'Дубровиця у спогадах учасників війни', 'Вершигора, Ковпак, Федоров, Федюнінський, Владимирський, 1941–1944'),
         ('nimecki-donesennia-1944.html', 'Дубровиця в німецьких донесеннях 1944 року', 'січень – липень 1944, план і напад 24 лютого, бомбардування, агенти · NARA'),
         ('medyky-1939.html', 'Лікарі, аптеки й телефони Дубровиці', 'лікарня, аптека, акушерки, телефони 1932/33 року'),
         ('biudzhet-1934.html', 'Бюджет міста Дубровиці 1933/34', 'звіт магістрату, боржники й кредитори, протоколи 1934 року')]
for f, title, sub in PAGES:
    pth = os.path.join(ROOT, f)
    if not os.path.exists(pth): continue
    h = open(pth, encoding='utf-8').read()
    h = re.sub(r'<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>', ' ', h, flags=re.S)
    ft(title, sub, f, 'page', h)
# Дубровицьке повстання: кожен розділ сторінки окремо, щоб знахідка вела до потрібного місця
for sid, nav, h2, body in W18SEC:
    ft(nav + (' · ' + h2 if h2 != nav else ''), 'Дубровицьке повстання 1918 · розділ', 'worobin-1918.html#' + sid, 'page', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', body, flags=re.S))
for sid, h2, body in HKSEC:
    ft(h2 + ' · Голокост у Дубровиці', 'Голокост у Дубровиці · розділ', 'holokost.html#' + sid, 'page', body)
# документи справи: назва, анотація й повний переклад
for d in W18DOCS:
    ft(d['title'], ' · '.join(x for x in [d.get('date', ''), 'справа про напад на Воробин'] if x), 'worobin-1918.html#doc-' + d['id'], 'doc',
       d['title'], w18txt(d.get('note')), ' '.join(str(x[1]) for x in d.get('tr') or [] if len(x) > 1 and x[0] != 'img'))
# справи консисторії про Якова Лясковця
for f, title, sub in [('lyaskovets-1904.html', 'Донос на Якова Лясковця, 1904', 'справа Волинської духовної консисторії'), ('lyaskovets-1908.html', 'Яків Лясковець проти псаломщика Скалицького, 1907–1909', 'справа Волинської духовної консисторії')]:
    h = open(os.path.join(ROOT, f), encoding='utf-8').read()
    ft(title, sub, f, 'doc', re.sub(r'<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>', ' ', h, flags=re.S))
# реєстр учасників: повний текст кожної біографії (зведений текст із tools/povstantsi/bios/*.md і вихідні нотатки)
W18BIO = {}
for _f in sorted(glob.glob(os.path.join(ROOT, 'tools', 'povstantsi', 'bios', '*.md'))):
    for _m in re.finditer(r'^=== (\S+)\n(.*?)(?=^=== |\Z)', open(_f, encoding='utf-8').read(), re.S | re.M):
        W18BIO[_m.group(1)] = _m.group(2)
for p in W18P:
    ft(p['name'], 'учасник повстання 1918 · біографія', 'povstantsi-1918.html#p-' + p['id'], 'person',
       p['name'], p.get('alt'), p.get('role'), p.get('place'), p.get('cap'), w18txt(W18BIO.get(p['id'], '')), w18txt(p.get('lead')),
       *[w18txt(x) for k in ('S', 'T', 'G', 'R', 'D') for x in (p.get(k) or [])], w18txt(p.get('fate')), w18txt(p.get('diff')), ' '.join(c for _, _, c in p.get('more') or []))
# ради й управи 1938: імена, посади, заняття, місця проживання
ft('Гмінні ради й управи Сарненського повіту, 1938', '1 січня 1938 · ДАРО, ф. 357, оп. 2, спр. 146', 'rady-1938.html', 'doc',
   ' '.join(' '.join(str(r.get(k, '')) for k in ('su', 'gu', 'sp', 'gp', 'pos', 'occ', 'res', 'resP', 'edu')) for r in RADY['rows']),
   ' '.join(u['uk'] + ' ' + u['pl'] for u in RADY['units']), 'гміна рада управа війт підвійт лавник бургомістр магістрат вибори громадські ради громада')
# ситуаційні рапорти: повний переклад кожного документа (рапорту чи звіту), посилання на перше повідомлення
_RAPD = {}
for e in RAP['items']: _RAPD.setdefault(e['d'], []).append(e)
_DT = {'raport dzienny': 'Денний рапорт', 'sprawozdanie tygodniowe': 'Тижневий звіт', 'sprawozdanie sytuacyjne': 'Ситуаційний звіт'}
_ARCH = {x['id']: x['arch'] for x in RAP['srcs']}
for di, es in sorted(_RAPD.items()):
    d = RAP['docs'][di]; dd = d.get('d') or d.get('f') or ''
    ft('%s%s%s' % (_DT.get(d.get('ty'), 'Документ'), (' № ' + d['no']) if re.search(r'\d', d.get('no') or '') else '', (', ' + '.'.join(reversed(dd.split('-')))) if dd else ''),
       'ситуаційні рапорти · ' + _ARCH.get(d['s'], d['s']), 'raporty.html#' + es[0]['i'], 'doc',
       ' '.join(e['t'] + ' ' + e['x'] + ' ' + ' '.join(p[0] + ' ' + p[1] for p in e['pp']) + ' ' + ' '.join(RAP['places'][k]['uk'] for k in e['p'] if k in RAP['places']) for e in es))
FT[:] = [x for x in FT if vydno(x[2])]
json.dump(FT, open(os.path.join(ROOT, 'search-text.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('full-text docs:', len(FT), '| bytes:', os.path.getsize(os.path.join(ROOT, 'search-text.json')))
# архівні справи — окремими пунктами в пошуку (скарги, реляції, маніфестації, присяги)
for a in AKTY + VLAS:
    url = akt_url(a)
    S.append({'t': 'doc', 'n': a.get('title', ''), 's': akt_sub(a), 'u': url,
              'k': norm(_txt(a.get('summary')) + ' ' + ' '.join(a.get('places') or []))[:300]})
for d in KRESL:
    S.append({'t': 'doc', 'n': d['title'], 's': '%s · креслення й плани, ДАВО' % d['sort'][:4], 'u': 'kreslennia.html#' + d['id'],
              'k': norm(' '.join(d['summary']) + ' ' + ' '.join(d['chips']))[:300]})
for n, s2, u, k in [('Реляція возного 1650 року', '5–13 квітня 1650 · спустошені села маєтку', 'zhaloba-1650.html', 'реляція возний сачковський пусті доми села'),
                    ('Маніфестація 1650 року', '22 жовтня 1650 · скарга про татар і голод', 'zhaloba-1650.html', 'маніфестація скарга татари голод березецький'),
                    ('Атестація 1650 року: перепис димів', '14 квітня 1650 · присяга війтів', 'zhaloba-1650.html', 'атестація перепис дими присяга війти касюшич кононович лукянович'),
                    ('Справа про напад на маєток Плятерів у Воробині', '1918 · слідство 1919–1922, суд 1923', 'worobin-1918.html', 'воробин плятери напад розгром маєтку повстання 1918 ревком ревтрибунал книга хворих лікарня поранені слідство жандармерія польовий суд родзевич суд вирок апеляція пирішко нашора шеремета дем\'янець харківець курач заєць лясковець будкевич конончук садовський кальтенберг мозоль петрушко мороз бердников полторацький вахштейнський мітлюх пальонка кузин боковець рабешко бовгиря модек')]:
    S.append({'t': 'doc', 'n': n, 's': s2, 'u': u, 'k': k})
S[:] = [x for x in S if vydno(x['u'])]
json.dump(S, open(os.path.join(ROOT, 'search-index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
