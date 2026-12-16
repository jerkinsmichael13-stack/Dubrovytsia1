# -*- coding: utf-8 -*-
"""Склад гмінних і міських рад, управ та їхніх працівників Сарненського повіту на 1 січня 1938 року.

Джерело — rady1938.tsv (транскрипція сканів, один рядок — одна особа), переклад — pereklad.py, імена — imena.py.
Пише ../../rady-1938-data.js і оновлює підсумкові числа в ../../rady-1938.html (елементи з data-n="…").
Запуск з кореня сайту:  python3 tools/rady1938/build.py
Далі — python3 build_index.py (пошук по сайту)."""
import csv, json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import pereklad as T
from imena import surname_ua, given_ua, FEMALE

SRC = {
    'arch': 'ДАРО (Державний архів Рівненської області), ф. 357 «Сарненське повітове староство», оп. 2, спр. 146',
    'short': 'ДАРО, ф. 357, оп. 2, спр. 146',
    'title': 'Списки членов поветового и гминных управлений Сарненского повета',
    'stamp': 'На обкладинці — давній штамп «Волынский областной архив УМВД г. Луцк» і номери 357 / 2 / 146, вписані від руки.',
    'date': '1 січня 1938 року',
}

# ── гміни й міста: порядок як у справі ──
UNITS = [
    # id у файлі, slug для адреси, назва, як у документі, тип, примітка
    ('antonowka', 'antonivka', 'Антонівка', 'Antonówka n/Horyniem', 'gmina', ''),
    ('bielska-wola', 'bilska-volia', 'Більська Воля', 'Bielska Wola', 'gmina', ''),
    ('dabrowica', 'dubrovytsia', 'Дубровиця', 'Dąbrowica', 'gmina', 'Сільська гміна з осідком у Дубровиці; місто Дубровиця мало окремі раду й магістрат.'),
    ('kisorycze', 'kysorychi', 'Кисоричі', 'Kisorycze', 'gmina', 'У документі — «gmina Kisorycze w Rokitnie»: управа гміни містилася в Рокитному.'),
    ('klesow', 'klesiv', 'Клесів', 'Klesów', 'gmina', ''),
    ('lubikowicze', 'liubykovychi', 'Любиковичі', 'Lubikowicze', 'gmina', ''),
    ('niemowicze', 'nemovychi', 'Немовичі', 'Niemowicze', 'gmina', 'У документі — «gmina Niemowicze w Sarnach»: управа гміни містилася в Сарнах.'),
    ('rafalowka', 'rafalivka', 'Рафалівка', 'Rafałówka', 'gmina', ''),
    ('wlodzimierzec', 'volodymyrets', 'Володимирець', 'Włodzimierzec', 'gmina', 'Списку членів управи гміни Володимирець у справі немає — лише рада й працівники.'),
    ('dabrowica-miasto', 'dubrovytsia-misto', 'місто Дубровиця', 'm. Dąbrowica', 'misto', ''),
    ('rokitno-miasto', 'rokytne-misto', 'місто Рокитне', 'Rokitno', 'misto', 'Списки підписав за бургомістра віцебургомістр Ю. Гоголевський.'),
    ('miasto-bez-nazwy', 'misto-bez-nazvy', 'місто без назви (імовірно Сарни)', 'Skład Rady Miejskiej (bez nazwy miasta)', 'misto',
     'Назви міста на цих аркушах немає, підписів теж. Імовірно, це Сарни: аркуші стоять у справі після Дубровиці й Рокитного, а серед радних — залізничники й судові оборонці. Це наше припущення, не напис у документі. Списків управи й працівників цього міста у справі немає.'),
]
UNIT = {u[0]: u for u in UNITS}
BODY = {'rada': ('Рада', 'гмінна рада', 'міська рада'), 'zarzad': ('Управа', 'управа гміни', 'магістрат (міська управа)'),
        'pracownicy': ('Працівники', 'працівники управи гміни', 'працівники магістрату')}

rows = list(csv.DictReader(open(os.path.join(HERE, 'rady1938.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))

def birth(r):
    """Повертає (як показати, рік для сортування, чи це вік)."""
    b, a = r['birth'].strip(), r['age'].strip()
    if b:
        x = re.sub(r'\s*r\.?$', '', b).strip(' .')
        m = re.match(r'^rzek\.\s*(\d{4})$', x)
        if m: return 'нібито ' + m.group(1), int(m.group(1)), False
        m = re.match(r'^(\d{4})$', x)
        if m: return m.group(1), int(m.group(1)), False
        m = re.match(r'^(\d{1,2})?\.?\s*([IVX]+)\s*[.:]?\s*(\d{3}[\d…\[\]]*)$', x.replace(' ', ' '))
        if m:
            d, mo, y = m.group(1), m.group(2), m.group(3)
            yy = re.match(r'(\d{4})', y)
            txt = ('%d %s %s' % (int(d), T.MON[mo], y)) if d else '%s %s' % ({'I': 'січень', 'II': 'лютий', 'III': 'березень', 'IV': 'квітень', 'V': 'травень', 'VI': 'червень', 'VII': 'липень', 'VIII': 'серпень', 'IX': 'вересень', 'X': 'жовтень', 'XI': 'листопад', 'XII': 'грудень'}[mo], y)
            return txt, int(yy.group(1)) if yy else int(y[:3] + '0'), False
        raise ValueError('дата народження: ' + b)
    if a:
        m = re.search(r'(\d+)', a)
        n = int(m.group(1))
        return '%d %s' % (n, 'рік' if n % 10 == 1 and n % 100 != 11 else 'роки' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'років'), 1938 - n, True
    return '', None, False

TITLE = {'inż.': 'інж.', 'ks.': 'кс.'}
OUT = []
errs = []
for i, r in enumerate(rows, 1):
    u = UNIT[r['unit']]
    vac = r['name_orig'].strip().lower() == 'vacat'
    fem = r['given'] in FEMALE
    relc, relu = T.rel(r['religion'], fem)
    orth = relc == 'pr'
    try:
        o = {'i': i, 's': r['scan'], 'l': r['leaf'], 'u': u[1], 'b': r['body'], 'n': r['lp']}
        if vac:
            o.update({'vac': 1, 'pos': T.pos(r['position']), 'posP': r['position'], 'nt': r['notes']})
            OUT.append(o); continue
        o.update({'su': surname_ua(r['surname'], orth), 'gu': given_ua(r['given'], orth), 'sp': r['surname'], 'gp': r['given'], 'no': r['name_orig']})
        if r['title']: o['t'] = TITLE[r['title']]
        if fem: o['f'] = 1
        bt, by, isage = birth(r)
        if bt: o['by'] = bt; o['bY'] = by; o['byP'] = r['birth'] or r['age']
        if isage: o['ag'] = 1
        nc, nu = T.nat(r['nationality'])
        sc, su = T.settler(r['settler'])
        pc, pu = T.party(r['party'])
        pairs = [('pos', T.pos(r['position'], fem), r['position']), ('rk', T.rank(r['rank']), r['rank']),
                 ('nat', nu, r['nationality']), ('rel', relu, r['religion']), ('occ', T.occ(r['occupation']), r['occupation']),
                 ('edu', T.edu(r['education']), r['education']), ('fam', T.family(r['family'], fem), r['family']),
                 ('prop', T.prop(r['property']), r['property']), ('set', su, r['settler']), ('par', pu, r['party']),
                 ('el', T.dates(r['elected']), r['elected']), ('ap', T.dates(r['approved']), r['approved']),
                 ('res', T.residence(r['residence']), r['residence']), ('sv1', T.dur(r['svc_state']), r['svc_state']),
                 ('sv2', T.dur(r['svc_other']), r['svc_other']), ('sv3', T.dur(r['svc_this']), r['svc_this']),
                 ('cit', T.citizen(r['citizenship']), r['citizenship']), ('crs', T.course(r['course']), r['course']),
                 ('rem', T.remark(r['remarks']), r['remarks']), ('pa', T.parents(r['parents']), r['parents'])]
        for k, ua, pl in pairs:
            if ua: o[k] = ua
            if pl and pl.strip(): o[k + 'P'] = pl.strip()
        for k, c in (('natC', nc), ('relC', relc), ('setC', sc), ('parC', pc)):
            if c: o[k] = c
        if r['ditto']: o['d'] = r['ditto'].split(',')
        if r['notes']: o['nt'] = r['notes']
        OUT.append(o)
    except Exception as e:
        errs.append('%s %s %s: %r' % (r['scan'], r['lp'], r['name_orig'], e))
if errs:
    print('\n'.join(errs)); sys.exit(1)

# ── підсумки ──
people = [o for o in OUT if not o.get('vac')]
def cnt(lst, k):
    c = collections.Counter(o.get(k, '') for o in lst)
    return [[a, b] for a, b in c.most_common()]
SUM = {}
for u in UNITS:
    us = [o for o in people if o['u'] == u[1]]
    SUM[u[1]] = {'n': len(us), 'b': {b: sum(1 for o in us if o['b'] == b) for b in BODY},
                 'nat': cnt(us, 'natC'), 'rel': cnt(us, 'relC'), 'par': cnt([o for o in us if o['b'] != 'pracownicy'], 'parC'),
                 'set': sum(1 for o in us if o.get('setC') == 'wojsk'),
                 'scans': sorted(set(o['s'] for o in OUT if o['u'] == u[1]))}
SCANS = sorted(set(o['s'] for o in OUT))

# ── вибори громадських рад: ДАВО, ф. 46, оп. 9, спр. 4912 ──
VSRC = {'arch': 'ДАВО (Державний архів Волинської області), ф. 46 «Волинське воєводське управління», оп. 9, спр. 4912',
        'short': 'ДАВО, ф. 46, оп. 9, спр. 4912',
        'title': 'Сведения о результатах выборов в громады Сарненского повета',
        'cover': 'На обкладинці від руки російською: «Волынское воеводское управление. Отдел безопасности. Сведения о результатах выборов в громады Сарненского повета. На 3 листах».',
        'scans': ['00001', '00002', '00003', '00004']}
VCOL = list(csv.DictReader(open(os.path.join(HERE, 'vybory1938-kolonky.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
VROW = list(csv.DictReader(open(os.path.join(HERE, 'vybory1938.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
GM_UK = {u[3].split(' ')[0].replace('Bielska', 'Bielska-Wola'): u for u in UNITS}
GM_UK['Bielska-Wola'] = UNIT['bielska-wola']; GM_UK['Antonówka'] = UNIT['antonowka']
def vnum(x):
    x = x.strip()
    if x in ('-', ''): return 0
    m = re.match(r'^\d+$', x)
    return int(x) if m else None
vmiss = []
for c in VCOL:
    k = c['code']
    if k in ('uwagi', 'glosujacy_proc', 'k17'): continue
    vals = [vnum(r[k]) for r in VROW if r['gmina'] != 'RAZEM']
    tot = vnum([r for r in VROW if r['gmina'] == 'RAZEM'][0][k])
    if None not in vals and tot is not None and sum(vals) != tot: vmiss.append([k, sum(vals), tot])
VOUT = []
for r in VROW:
    u = GM_UK.get(r['gmina'])
    VOUT.append({'g': r['gmina'], 'uk': u[2] if u else 'Разом', 'id': u[1] if u else '', 'nt': r['notes'],
                 'v': [r[c['code']] for c in VCOL]})
VOTES = {'src': VSRC, 'cols': [[c['code'], c['tab'], c['col'], c['pl'], c['uk'], c['grp'], c['kr']] for c in VCOL], 'rows': VOUT, 'miss': vmiss}

data = {
    'src': SRC,
    'units': [{'id': u[1], 'key': u[0], 'uk': u[2], 'pl': u[3], 'k': u[4], 'note': u[5]} for u in UNITS],
    'bodies': {k: list(v) for k, v in BODY.items()},
    'labels': {'nat': T.NAT_LABEL, 'rel': T.REL_LABEL, 'par': T.PARTY_LABEL},
    'sum': SUM, 'scans': SCANS, 'rows': OUT, 'votes': VOTES,
}
js = ('/* Склад гмінних і міських рад, управ і працівників Сарненського повіту на 1.I.1938, ' + SRC['short'] +
      '. Згенеровано tools/rady1938/build.py з rady1938.tsv — не редагувати вручну. */\nwindow.RADY1938 = ' +
      json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
open(os.path.join(ROOT, 'rady-1938-data.js'), 'w', encoding='utf-8').write(js)

# ── числа на сторінці ──
NUM = {'persons': len(people), 'rada': sum(1 for o in people if o['b'] == 'rada'), 'zarzad': sum(1 for o in people if o['b'] == 'zarzad'),
       'pracownicy': sum(1 for o in people if o['b'] == 'pracownicy'), 'gminy': sum(1 for u in UNITS if u[4] == 'gmina'),
       'mista': sum(1 for u in UNITS if u[4] == 'misto'), 'scans': len(SCANS)}
def fmt(n): return '{:,}'.format(n).replace(',', ' ')
page = os.path.join(ROOT, 'rady-1938.html')
if os.path.exists(page):
    h = open(page, encoding='utf-8').read()
    h2 = re.sub(r'(<[^>]+data-n="(\w+)"[^>]*>)[^<]*(</)', lambda m: m.group(1) + fmt(NUM[m.group(2)]) + m.group(3), h)
    if h2 != h: open(page, 'w', encoding='utf-8').write(h2)

print('вибори громад: рядків', len(VOUT), '| графи', len(VCOL), '| підсумки, що не збігаються з сумою рядків:', vmiss)
print('осіб:', len(people), '| вакансій:', len(OUT) - len(people), '| рядків:', len(OUT), '| сканів з даними:', len(SCANS), '| байтів:', len(js.encode()))
for u in UNITS:
    s = SUM[u[1]]
    print('  %-34s %3d  рада %2d · управа %2d · працівники %2d' % (u[2], s['n'], s['b']['rada'], s['b']['zarzad'], s['b']['pracownicy']))
