#!/usr/bin/env python3
"""Сторінка «Бюджет міста Дубровиці 1933/34» (biudzhet-1934.html).

Джерело: ДАВО, ф. 46, оп. 3, спр. 48. Дані — TSV-файли в цій теці, тексти протоколів — *.txt.
Шапку, меню й підвал беремо з vyborchi-1938.html, щоб сторінка мала те саме меню, що й решта сайту.
Запуск: python3 tools/biudzhet1934/build.py
"""
import csv, html, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'biudzhet-1934.html')
REF = os.path.join(ROOT, 'vyborchi-1938.html')
NB = ' '
ARCH = 'ДАВО, ф. 46, оп. 3, спр. 48'


def tsv(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    for r in rows:
        if r.get('scan'):
            r['scan'] = r['scan'].strip().zfill(5)
    return rows


def txt(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return [l.rstrip('\n') for l in f if l.strip()]


def e(s):
    return html.escape(s or '', quote=True)


def num(s):
    s = (s or '').strip()
    return float(s) if s else None


def fmt(v, sign=False):
    """41425.0 -> «41 425,00»; sign=True додає «+» / «−»."""
    if v is None:
        return ''
    neg = v < 0
    a = abs(round(v, 2))
    zl, gr = divmod(round(a * 100), 100)
    s = '{:,}'.format(int(zl)).replace(',', NB) + ',' + '%02d' % gr
    if sign:
        s = ('−' if neg else '+') + s
    elif neg:
        s = '−' + s
    return s


def pct(a, b):
    return ('%.1f' % (100.0 * a / b)).replace('.', ',') + NB + '%'


# ─── скани ───────────────────────────────────────────────────────
SCANS = [
    ('00001', 'обкл.', 'Обкладинка справи'),
    ('00002', '1', 'Титульний аркуш звіту'),
    ('00003', '2', 'Видатки: розділ I «Загальне управління»'),
    ('00004', '3', 'Видатки: розділи II–IV'),
    ('00005', '4', 'Видатки: розділи IV–V'),
    ('00006', '5', 'Видатки: розділи Va–VI'),
    ('00007', '6', 'Видатки: розділи VI–VII'),
    ('00008', '7', 'Видатки: розділ VIII «Громадське здоров’я»'),
    ('00009', '8', 'Видатки: розділ IX «Соціальна опіка»'),
    ('00010', '9', 'Видатки: розділи X–XII'),
    ('00011', '10', 'Видатки: розділ XIII і надзвичайні видатки'),
    ('00012', '11', 'Доходи: розділи I–II'),
    ('00013', '12', 'Доходи: розділи III–IV'),
    ('00014', '13', 'Доходи: розділи V–VIII'),
    ('00015', '14', 'Доходи: розділи IX–X'),
    ('00016', '15', 'Доходи: розділ XI'),
    ('00017', '16', 'Порожній бланк'),
    ('00018', '17', 'Порожній бланк'),
    ('00019', '18', 'Порожній бланк'),
    ('00020', '19', 'Зведення запланованих і виконаних сум'),
    ('00021', '20', 'Податки: нараховане, сплачене, недоїмки'),
    ('00022', '21', 'Закриття позабюджетних сум'),
    ('00023', '22', 'Інвентар майна: активи й пасиви'),
    ('00024', '23', 'Інвентар майна (закінчення)'),
    ('00025', '24', 'Список боржників і кредиторів, № 1–36'),
    ('00026', '24 зв.', 'Список боржників і кредиторів, № 37–69'),
    ('00027', '25', 'Звіт комунальних підприємств: титул'),
    ('00028', '26', 'Комунальні підприємства: видатки'),
    ('00029', '27', 'Комунальні підприємства: доходи'),
    ('00030', '28', 'Комунальні підприємства: зведення'),
    ('00031', '29', 'Протокол ревізійної комісії, 24.07.1934'),
    ('00032', '29 зв.', 'Протокол ревізійної комісії (закінчення)'),
    ('00033', '30', 'Витяг із протоколу міської ради, 30.07.1934'),
    ('00034', '30 зв.', 'Витяг із протоколу ради (закінчення)'),
]
SCAN_D = {s: (f, d) for s, f, d in SCANS}


def sbtn(s, label=None, cls='bd-sb'):
    return '<button type="button" class="%s" data-scan="%s" aria-label="Відкрити скан %s">%s</button>' % (cls, s, s, e(label or ('скан ' + s.lstrip('0'))))



# ─── дані ────────────────────────────────────────────────────────
WYD = tsv('wydatki.tsv')
DOCH = tsv('dochody.tsv')
ZEST = tsv('zestawienie.tsv')
ZAL = tsv('zaleglosci.tsv')
POZA = tsv('pozabudzetowe.tsv')
INW = tsv('inwentarz.tsv')
WYK = tsv('wykaz.tsv')
PRZ = tsv('przedsiebiorstwa.tsv')
LUD = tsv('ludzie.tsv')


def check_budget(rows, label):
    """Суми позицій = суми параграфів, суми параграфів = суми розділів, розділи = загальний підсумок."""
    errs = []
    dz = [r for r in rows if r['level'] == 'dzial']
    tot = [r for r in rows if r['level'] == 'total'][0]
    for k in ('plan', 'wykonano'):
        s = sum(num(r[k]) or 0 for r in dz)
        if abs(s - (num(tot[k]) or 0)) > 0.005:
            errs.append('%s: розділи %s %.2f ≠ %s' % (label, k, s, tot[k]))
    for d in dz:
        pars = [r for r in rows if r['level'] == 'par' and r['dzial'] == d['dzial']]
        if pars:
            for k in ('plan', 'wykonano'):
                s = sum(num(r[k]) or 0 for r in pars)
                if abs(s - (num(d[k]) or 0)) > 0.005:
                    errs.append('%s: розд. %s %s %.2f ≠ %s' % (label, d['dzial'], k, s, d[k]))
        for p in pars:
            poz = [r for r in rows if r['level'] == 'poz' and r['dzial'] == d['dzial'] and r['par'] == p['par']]
            if poz:
                for k in ('plan', 'wykonano'):
                    s = sum(num(r[k]) or 0 for r in poz)
                    if abs(s - (num(p[k]) or 0)) > 0.005:
                        errs.append('%s: § %s %s %.2f ≠ %s' % (label, p['par'], k, s, p[k]))
    return errs


ERRS = check_budget(WYD, 'видатки') + check_budget(DOCH, 'доходи')
for x in ERRS:
    print('УВАГА', x)

TOT_W = [r for r in WYD if r['level'] == 'total' and r['pl'].startswith('Wydatki zwyczajne')][0]
TOT_D = [r for r in DOCH if r['level'] == 'total' and r['pl'].startswith('Dochody zwyczajne')][0]
PLAN = num(TOT_W['plan'])
W_EX = num(TOT_W['wykonano'])
D_EX = num(TOT_D['wykonano'])
DEF = round(W_EX - D_EX, 2)
assert abs(DEF - 2432.63) < 0.005, DEF
WIN = sum(num(r['winien']) or 0 for r in WYK if r['lp'])
MA = sum(num(r['ma']) or 0 for r in WYK if r['lp'])
WYK_N = len([r for r in WYK if r['lp']])


# ─── таблиця бюджету ─────────────────────────────────────────────
def budget_table(rows, tid, caption):
    h = ['<div class="bd-tw"><table class="bd-t bd-bt" id="%s"><caption class="bd-vh">%s</caption>' % (tid, e(caption)),
         '<thead><tr><th scope="col" class="bd-c-k">Розд. · § · поз.</th><th scope="col">Стаття бюджету</th>'
         '<th scope="col" class="bd-c-n">Заплановано</th><th scope="col" class="bd-c-n">Виконано</th>'
         '<th scope="col" class="bd-c-n">Різниця</th><th scope="col" class="bd-c-s">Скан</th></tr></thead><tbody>']
    cur_dz_scan = None
    for r in rows:
        lv = r['level']
        p, x = num(r['plan']), num(r['wykonano'])
        empty = p is None and x is None
        if lv == 'total':
            code = ''
        elif lv == 'dzial':
            code = 'Розд.' + NB + r['dzial']
            cur_dz_scan = r['scan']
        elif lv == 'par':
            code = ('§' + NB + r['par']) if r['par'].strip() else '§' + NB + '—'
        else:
            code = r['poz']
        cls = 'bd-' + {'total': 'tot', 'dzial': 'dz', 'par': 'pa', 'poz': 'po'}[lv]
        if empty:
            cls += ' bd-e' + (' bd-eh' if lv in ('par', 'poz') else '')
        diff = ''
        if p is not None:
            d = round((x or 0) - (p or 0), 2)
            diff = '<span class="%s">%s</span>' % ('bd-up' if d > 0 else 'bd-dn' if d < 0 else 'bd-eq', fmt(d, sign=True) if d else '0,00')
        show_scan = lv in ('total', 'dzial') or r['scan'] != cur_dz_scan
        nt = '<small class="bd-nt">%s</small>' % e(r['uwagi']) if r['uwagi'].strip() else ''
        h.append('<tr class="%s"><td class="bd-c-k">%s</td><td class="bd-nm"><b>%s</b><i lang="pl">%s</i>%s</td>'
                 '<td class="bd-c-n" data-l="Заплановано">%s</td><td class="bd-c-n" data-l="Виконано">%s</td><td class="bd-c-n" data-l="Різниця">%s</td><td class="bd-c-s">%s</td></tr>' % (
                     cls, e(code), e(r['uk']), e(r['pl']), nt, fmt(p) or '<span class="bd-dash">—</span>',
                     fmt(x) or ('<span class="bd-dash">—</span>'), diff, sbtn(r['scan']) if show_scan else ''))
    h.append('</tbody></table></div>')
    return ''.join(h)


def leaves(rows):
    """Рядки з сумами, які не мають підрядків (позиції або параграфи без позицій)."""
    out = []
    for r in rows:
        if r['level'] == 'poz' or (r['level'] == 'par' and not any(q['level'] == 'poz' and q['dzial'] == r['dzial'] and q['par'] == r['par'] for q in rows)):
            if num(r['plan']) is not None or num(r['wykonano']) is not None:
                out.append(r)
    return out


def lname(r):
    return r['uk'][0].lower() + r['uk'][1:]


def over_list(rows, n=None, down=False):
    L = []
    for r in leaves(rows):
        d = round((num(r['wykonano']) or 0) - (num(r['plan']) or 0), 2)
        if (d < 0) if down else (d > 0):
            L.append((d, r))
    L.sort(key=lambda t: t[0], reverse=not down)
    return L[:n] if n else L


# ─── підсумки: шкали виконання ──────────────────────────────────
def meters(side):
    rows = [r for r in ZEST if r['strona'] == side and r['dzial'] and num(r['plan'])]
    h = ['<ul class="bd-ml">']
    for r in rows:
        p, x = num(r['plan']), num(r['wykonano']) or 0
        w = min(100.0, 100.0 * x / p)
        over = x > p
        h.append('<li%s><span class="bd-ml-n"><b>%s</b><small>розд.%s%s</small></span>'
                 '<span class="bd-ml-b" style="--f:%.1f%%" role="img" aria-label="%s: виконано %s з %s зл., %s"><i></i></span>'
                 '<span class="bd-ml-v">%s<small>%s · з %s</small></span></li>' % (
                     ' class="is-over"' if over else '', e(r['uk']), NB, e(r['dzial']), w, e(r['uk']), fmt(x), fmt(p), pct(x, p),
                     fmt(x) if x else '—', ('<b>' + pct(x, p) + '</b>') if over else pct(x, p), fmt(p)))
    h.append('</ul>')
    return ''.join(h)


# ─── протоколи ───────────────────────────────────────────────────
def proto(lines):
    out = []
    for l in lines:
        body = e(l[2:] if l[:2] in ('# ', '> ', '= ') else l[1:] if l[0] == '^' else l)
        body = re.sub(r'\[\[(\d{5})\]\]', lambda m: sbtn(m.group(1), 'скан ' + m.group(1).lstrip('0'), 'bd-sb bd-sb-in'), body)
        if re.fullmatch(r'\s*<button[^>]*>[^<]*</button>\s*', body):
            out.append('<p class="bd-p-sc">%s</p>' % body)
        elif l.startswith('# '):
            out.append('<p class="bd-p-t">%s</p>' % body)
        elif l.startswith('> '):
            out.append('<p class="bd-p-r">%s</p>' % body)
        elif l.startswith('= '):
            out.append('<p class="bd-p-s">%s</p>' % body)
        elif l.startswith('^'):
            out.append('<p class="bd-p-c">%s</p>' % body)
        else:
            out.append('<p>%s</p>' % body)
    return '\n'.join(out)


def proto_block(stem, scans):
    return ('<div class="bd-pr"><article class="bd-doc" lang="uk">%s</article>'
            '<details class="bd-orig"><summary>Польський текст (машинопис, з орфографією документа)</summary><div class="bd-doc bd-doc-pl" lang="pl">%s</div></details></div>') % (
        proto(txt(stem + '.uk.txt')), proto(txt(stem + '.pl.txt')))


# ─── інші таблиці ────────────────────────────────────────────────
def inw_table(side):
    rows = [r for r in INW if r['strona'] == side]
    h = ['<div class="bd-tw"><table class="bd-t bd-it"><caption class="bd-vh">%s</caption><thead><tr><th scope="col" class="bd-c-k">Гр. · поз.</th><th scope="col">Назва</th>'
         '<th scope="col" class="bd-c-n">Сума позиції</th><th scope="col" class="bd-c-n">Сума групи</th></tr></thead><tbody>' % ('Активи' if side == 'aktywa' else 'Пасиви')]
    for r in rows:
        grp = not r['poz']
        tot = not r['grupa']
        empty = not r['suma_pozycji'] and not r['suma_grupy']
        cls = 'bd-tot' if tot else 'bd-dz' if grp else 'bd-po'
        if empty:
            cls += ' bd-e'
        code = '' if tot else (r['grupa'] if grp else r['poz'])
        nt = '<small class="bd-nt">%s</small>' % e(r['uwagi']) if r['uwagi'] else ''
        h.append('<tr class="%s"><td class="bd-c-k">%s</td><td class="bd-nm"><b>%s</b><i lang="pl">%s</i>%s</td><td class="bd-c-n" data-l="Сума позиції">%s</td><td class="bd-c-n" data-l="Сума групи">%s</td></tr>' % (
            cls, e(code), e(r['uk']), e(r['pl']), nt, fmt(num(r['suma_pozycji'])), fmt(num(r['suma_grupy']))))
    h.append('</tbody></table></div>')
    return ''.join(h)


def poza_table(side):
    rows = [r for r in POZA if r['strona'] == side]
    h = ['<div class="bd-tw"><table class="bd-t bd-zt"><caption class="bd-vh">%s</caption><thead><tr><th scope="col" class="bd-c-k">№</th><th scope="col">Рахунок</th>'
         '<th scope="col" class="bd-c-n">1.IV.1933</th><th scope="col" class="bd-c-n">31.III.1934</th></tr></thead><tbody>' % ('Активні сальдо (належності)' if side == 'czynne' else 'Пасивні сальдо (зобов’язання)')]
    for r in rows:
        a, b = num(r['na_1_IV_1933']), num(r['na_31_III_1934'])
        tot = r['pl'] in ('Razem', 'Ogółem')
        cls = 'bd-tot' if tot else 'bd-po'
        if a is None and b is None:
            cls += ' bd-e'
        nt = '<small class="bd-nt">%s</small>' % e(r['uwagi']) if r['uwagi'] else ''
        h.append('<tr class="%s"><td class="bd-c-k">%s</td><td class="bd-nm"><b>%s</b><i lang="pl">%s</i>%s</td><td class="bd-c-n" data-l="1.IV.1933">%s</td><td class="bd-c-n" data-l="31.III.1934">%s</td></tr>' % (
            cls, e(r['lp']), e(r['uk']), e(r['pl']), nt, fmt(a), fmt(b)))
    h.append('</tbody></table></div>')
    return ''.join(h)


def zal_table():
    cols = [('zalegalo', 'Недоїмка на 1.IV.1933', 'Zalegało na początku roku'), ('wymierzono', 'Нараховано за рік', 'Wymierzono'),
            ('odpisano', 'Списано', 'Odpisano (umorzono i odpisano)'), ('uiszczono', 'Сплачено', 'Uiszczono'),
            ('pozostaje', 'Лишилося до стягнення', 'Pozostaje do pobrania'), ('nadplacono', 'Переплачено', 'Nadpłacono')]
    h = ['<div class="bd-tw"><table class="bd-t bd-zl"><caption class="bd-vh">Самостійні податки: недоїмки</caption><thead><tr><th scope="col">Податок</th><th scope="col" class="bd-c-k">§</th>']
    h += ['<th scope="col" class="bd-c-n">%s<small lang="pl">%s</small></th>' % (e(a), e(b)) for _, a, b in cols]
    h.append('</tr></thead><tbody>')
    for r in ZAL:
        tot = not r['lp']
        h.append('<tr class="%s"><td class="bd-nm"><b>%s</b><i lang="pl">%s</i></td><td class="bd-c-k">%s</td>%s</tr>' % (
            'bd-tot' if tot else 'bd-po', e(r['uk']), e(r['pl']), e(r['par']),
            ''.join('<td class="bd-c-n" data-l="%s">%s</td>' % (e(a), fmt(num(r[k])) or '<span class="bd-dash">—</span>') for k, a, _ in cols)))
    h.append('</tbody></table></div>')
    return ''.join(h)


def wyk_table():
    h = ['<div class="bd-wf"><label class="bd-q"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M20 20l-4.2-4.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
         '<input type="search" id="bdQ" placeholder="Прізвище, установа або за що: Szapiro, Sarnach, pobory, криниць…" autocomplete="off" spellcheck="false" aria-label="Пошук у списку боржників і кредиторів"></label>'
         '<span class="bd-qn" id="bdQn" aria-live="polite">%d записів</span></div>' % WYK_N,
         '<div class="bd-tw bd-tw-tall"><table class="bd-t bd-wt" id="bdWyk"><caption class="bd-vh">Список боржників і кредиторів на 1.IV.1934</caption><thead><tr><th scope="col" class="bd-c-k">№</th><th scope="col">Особа чи установа<small>як у документі</small></th>'
         '<th scope="col">За що</th><th scope="col" class="bd-c-n">Винен місту<small lang="pl">Winien</small></th><th scope="col" class="bd-c-n">Місто винне<small lang="pl">Ma</small></th><th scope="col" class="bd-c-s">Скан</th></tr></thead><tbody>']
    prev = None
    for r in WYK:
        if not r['lp']:
            h.append('<tr class="bd-tot" data-sum="1"><td class="bd-c-k"></td><td class="bd-nm"><b>Разом</b><i lang="pl">Razem</i></td><td class="bd-wh"></td><td class="bd-c-n" data-l="Винен місту">%s</td><td class="bd-c-n" data-l="Місто винне">%s</td><td class="bd-c-s">%s</td></tr>' % (
                fmt(num(r['winien'])), fmt(num(r['ma'])), sbtn(r['scan'])))
            continue
        nt = '<small class="bd-nt">%s</small>' % e(r['uwagi']) if r['uwagi'] else ''
        what = ('<b>%s</b><i lang="pl">%s</i>' % (e(r['tytul_uk']), e(r['tytul_pl']))) if r['tytul_pl'] else '<span class="bd-dash">—</span>'
        key = ' '.join([r['nazwa'], r['tytul_pl'], r['tytul_uk'], r['uwagi']])
        h.append('<tr class="bd-po" data-k="%s"><td class="bd-c-k">%s</td><td class="bd-pn"><b lang="pl">%s</b>%s</td><td class="bd-nm bd-wh">%s</td><td class="bd-c-n" data-l="Винен місту">%s</td><td class="bd-c-n" data-l="Місто винне">%s</td><td class="bd-c-s">%s</td></tr>' % (
            e(key), e(r['lp']), e(r['nazwa']), nt, what, fmt(num(r['winien'])), fmt(num(r['ma'])), sbtn(r['scan']) if r['scan'] != prev else ''))
        prev = r['scan']
    h.append('</tbody></table></div>')
    return ''.join(h)


def prz_table(side):
    rows = [r for r in PRZ if r['strona'] == side]
    h = ['<div class="bd-tw"><table class="bd-t bd-bt"><caption class="bd-vh">%s</caption><thead><tr><th scope="col" class="bd-c-k">Розд. · §</th><th scope="col">Стаття</th>'
         '<th scope="col" class="bd-c-n">Заплановано</th><th scope="col" class="bd-c-n">Виконано</th><th scope="col" class="bd-c-n">Різниця</th></tr></thead><tbody>' % ('Видатки' if side == 'wydatki' else 'Доходи')]
    for r in rows:
        lv = r['level']
        p, x = num(r['plan']), num(r['wykonano'])
        code = '' if lv == 'total' else ('Розд.' + NB + r['dzial'] + (' · §' + NB + r['par'] if r['par'] else '')) if lv == 'dzial' else '§' + NB + r['par']
        d = round((x or 0) - (p or 0), 2)
        nt = '<small class="bd-nt">%s</small>' % e(r['uwagi']) if r['uwagi'] else ''
        h.append('<tr class="bd-%s"><td class="bd-c-k">%s</td><td class="bd-nm"><b>%s</b><i lang="pl">%s</i>%s</td><td class="bd-c-n" data-l="Заплановано">%s</td><td class="bd-c-n" data-l="Виконано">%s</td><td class="bd-c-n" data-l="Різниця"><span class="%s">%s</span></td></tr>' % (
            {'total': 'tot', 'dzial': 'dz', 'par': 'po'}[lv], e(code), e(r['uk']), e(r['pl']), nt, fmt(p), fmt(x) or '<span class="bd-dash">—</span>',
            'bd-up' if d > 0 else 'bd-dn' if d < 0 else 'bd-eq', fmt(d, sign=True) if d else '0,00'))
    h.append('</tbody></table></div>')
    return ''.join(h)


def people_table():
    h = ['<div class="bd-tw"><table class="bd-t bd-lt"><caption class="bd-vh">Люди, названі в протоколах і підписах</caption><thead><tr><th scope="col">Ім’я<small>як у документі</small></th><th scope="col">Хто в документі</th><th scope="col" class="bd-c-s">Скани</th></tr></thead><tbody>']
    for r in LUD:
        h.append('<tr class="bd-po"><td class="bd-pn"><b lang="pl">%s</b></td><td class="bd-rl">%s</td><td class="bd-c-s bd-c-ss">%s</td></tr>' % (
            e(r['imie']), e(r['rola']), ' '.join(sbtn(s, s.lstrip('0')) for s in r['skany'].split())))
    h.append('</tbody></table></div>')
    return ''.join(h)


def gallery():
    h = ['<div class="bd-gal">']
    for s, f, d in SCANS:
        h.append('<button type="button" class="bd-g" data-scan="%s"><img src="biudzhet-1934-scans/%s-t.webp" alt="" loading="lazy" decoding="async"><span><b>%s</b>%s</span></button>' % (
            s, s, e('Скан ' + s.lstrip('0') + (' · арк. ' + f if f != 'обкл.' else '')), e(d)))
    h.append('</div>')
    return ''.join(h)


def toggle(tid):
    return '<label class="bd-tg"><input type="checkbox" data-tgl="%s"> Показати порожні рядки бланка</label>' % tid


# ─── обчислення для текстів ─────────────────────────────────────
def zrow(side, dz):
    return [r for r in ZEST if r['strona'] == side and r['dzial'] == dz][0]


Z1 = zrow('wydatki', 'I')
OS = [r for r in WYD if r['level'] == 'poz' and r['dzial'] == 'I' and r['par'] == '1']
BURM = [r for r in OS if r['poz'] == 'a'][0]
STAL = [r for r in OS if r['poz'] == 'c'][0]
D_IX = zrow('dochody', 'IX')
PRZEM = [r for r in DOCH if r['level'] == 'par' and r['par'] == '11'][0]
OVER_W = over_list(WYD)
DN_D = over_list(DOCH, 3, down=True)
UP_D = over_list(DOCH, 3)
RZEZ_D = [r for r in DOCH if r['level'] == 'par' and r['par'] == '2'][0]
RZEZ_Z = [r for r in PRZ if r['pl'] == 'Czysty zysk'][0]


def items(L, sign=True):
    return '; '.join('%s — %s (%s)' % (lname(r), fmt(num(r['wykonano']) or 0), fmt(d, sign=True)) for d, r in L)


INTRO_SUM = (
    'Найбільші видатки — на загальне управління: %s зл., %s усіх видатків. З цієї суми %s зл. — платня бурмістра, %s зл. — платня постійних працівників. '
    'Далі йдуть освіта (%s зл.) і громадське здоров’я (%s зл.).' % (
        fmt(num(Z1['wykonano'])), pct(num(Z1['wykonano']), W_EX), fmt(num(BURM['wykonano'])), fmt(num(STAL['wykonano'])),
        fmt(num(zrow('wydatki', 'VI')['wykonano'])), fmt(num(zrow('wydatki', 'VIII')['wykonano']))))
INTRO_SUM2 = (
    'Головне джерело доходу — надбавки до державних податків: %s зл., з них %s зл. — надбавка до промислового податку. Тут і найбільший недобір: '
    'заплановано %s зл., надійшло на %s зл. менше.' % (
        fmt(num(D_IX['wykonano'])), fmt(num(PRZEM['wykonano'])), fmt(num(D_IX['plan'])), fmt(num(D_IX['mniej']))))


# ─── шапка, меню й підвал з еталонної сторінки ─────────────────
REFH = open(REF, encoding='utf-8').read()
GTAG = re.search(r'<script async src="https://www\.googletagmanager\.com/gtag/js[^"]*"></script>\s*<script>window\.dataLayer.*?</script>', REFH, re.S).group(0)
HEADER = re.search(r'<header class="header">.*?</header>', REFH, re.S).group(0)
HEADER = re.sub(r'\s+is-current"\s+aria-current="page"', '"', HEADER)
FOOTER = re.search(r'<footer class="footer">.*?</footer>', REFH, re.S).group(0)
APPJS = re.search(r'<script src="app\.js\?v=\d+"></script>', REFH).group(0)
APPCSS = re.search(r'<link rel="stylesheet" href="app\.css\?v=\d+">', REFH).group(0)
DSCSS = re.search(r'<link rel="stylesheet" href="ds\.css\?v=\d+">', REFH).group(0)
FONTS = re.search(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', REFH).group(0)

TITLE = 'Бюджет міста Дубровиці 1933/34'
DESC = ('Річний звіт магістрату Дубровиці про виконання бюджету 1933/34 року: видатки й доходи за розділами, майно міста, борги, список боржників і кредиторів, '
        'протоколи ревізійної комісії та міської ради (липень 1934). ДАВО, ф. 46, оп. 3, спр. 48.')

CSS = r'''
/* Бюджет 1933/34 */
.bd{background:var(--color-bg)}
.bd-intro{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:2.4rem;align-items:start}
@media(max-width:900px){.bd-intro{grid-template-columns:minmax(0,1fr);gap:1.4rem}}
.bd-txt p,.bd-lead{margin:0 0 1rem;max-width:72ch;font:400 1.02rem/1.75 var(--ds-body);color:var(--color-text-secondary)}
.bd-txt p b,.bd-lead b{color:var(--color-text);font-weight:600}
.bd-card{padding:1.3rem 1.4rem;border:1px solid var(--color-border);border-radius:var(--ds-r);background:var(--color-bg-card)}
.bd-k{margin:0 0 .6rem;font:600 .78rem var(--ds-body);color:var(--ds-gold)}
.bd-card p{margin:0 0 .8rem;font:400 .9rem/1.65 var(--ds-body);color:var(--color-text-secondary)}
.bd-card p b{color:var(--color-text)}
.bd-links{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0 0!important}
.bd-sbtn{padding:.45rem .8rem;font-size:.78rem}
.bd-how{margin:1.8rem 0 0;border:1px solid var(--color-border);border-radius:var(--ds-r);background:var(--color-bg-card)}
.bd-how summary{cursor:pointer;padding:1rem 1.3rem;font:500 1.15rem var(--ds-display);color:var(--color-text);list-style:none}
.bd-how summary::-webkit-details-marker{display:none}
.bd-how summary::after{content:'+';float:right;font:400 1.3rem var(--ds-body);color:var(--ds-gold)}
.bd-how[open] summary::after{content:'−'}
.bd-how-b{padding:0 1.3rem 1.1rem;columns:2 340px;column-gap:2.2rem}
.bd-how-b p{margin:0 0 .9rem;break-inside:avoid;font:400 .88rem/1.65 var(--ds-body);color:var(--color-text-secondary)}
.bd-how-b b{color:var(--color-text);font-weight:600}
@media(max-width:640px){.bd .ds-sh{flex-wrap:wrap;row-gap:.4rem}.bd .ds-sh b{white-space:nowrap}.bd .ds-sh>span{flex-basis:100%;margin-left:0}}
/* підсумки */
.bd-kpi{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1rem;margin:0 0 1.8rem}
@media(max-width:900px){.bd-kpi{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:460px){.bd-kpi{grid-template-columns:minmax(0,1fr)}}
.bd-kpi div{padding:1.1rem 1.2rem;border:1px solid var(--color-border);border-radius:var(--ds-r);background:var(--color-bg-card)}
.bd-kpi dd{margin:0;font:400 clamp(1.6rem,2.6vw,2.2rem)/1.05 var(--ds-display);color:var(--color-text);font-variant-numeric:lining-nums tabular-nums;white-space:nowrap}
.bd-kpi dd small{font:400 .8rem var(--ds-body);color:var(--color-text-light);margin-left:.2rem}
.bd-kpi dt{margin-top:.45rem;font:400 .8rem/1.45 var(--ds-body);color:var(--color-text-secondary)}
.bd-mls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.2rem 2.4rem;margin:1.6rem 0 0}
@media(max-width:900px){.bd-mls{grid-template-columns:minmax(0,1fr)}}
.bd-mls h3{display:flex;align-items:baseline;gap:.8rem;margin:0 0 .7rem;font:500 1.4rem var(--ds-display);color:var(--color-text)}
.bd-mls h3 small{margin-left:auto;font:400 .78rem var(--ds-body);color:var(--color-text-light)}
.bd-ml{margin:0;padding:0;list-style:none}
.bd-ml li{display:grid;grid-template-columns:minmax(0,11rem) minmax(0,1fr) auto;align-items:center;gap:.25rem 1rem;padding:.55rem 0;border-bottom:1px dotted var(--color-border)}
.bd-ml-n b{display:block;font:500 .9rem/1.25 var(--ds-body);color:var(--color-text)}
.bd-ml-n small{font:400 .72rem var(--ds-body);color:var(--color-text-light)}
.bd-ml-b{position:relative;display:block;height:10px}
.bd-ml-b::before{content:'';position:absolute;inset:0;border-radius:4px;background:rgba(212,178,90,.22)}
.bd-ml-b i{position:absolute;left:0;top:0;bottom:0;width:var(--f);border-radius:4px;background:var(--ds-gold)}
.bd-ml-v{font:500 .88rem var(--ds-body);color:var(--color-text);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.bd-ml-v small{display:block;font:400 .72rem var(--ds-body);color:var(--color-text-light)}
.bd-ml-v small b{font-weight:600;color:#2f6b3a}[data-theme="dark"] .bd-ml-v small b{color:#8cc79a}
.bd-ml li.is-over .bd-ml-b i{border-radius:4px 0 0 4px}
.bd-ml li.is-over .bd-ml-b::after{content:'';position:absolute;right:-5px;top:-3px;bottom:-3px;width:2px;border-radius:2px;background:var(--color-text)}
@media(max-width:560px){.bd-ml li{grid-template-columns:minmax(0,1fr) auto}.bd-ml-b{grid-column:1/-1;grid-row:2}}
.bd-note{margin:1.2rem 0 0;max-width:80ch;font:400 .86rem/1.65 var(--ds-body);color:var(--color-text-secondary)}
.bd-note b{color:var(--color-text);font-weight:600}
/* таблиці */
.bd-bar{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem 1.2rem;margin:0 0 .8rem}
.bd-tg{display:inline-flex;align-items:center;gap:.45rem;font:400 .84rem var(--ds-body);color:var(--color-text-secondary);cursor:pointer}
.bd-tg input{accent-color:#86661b;width:16px;height:16px}
.bd-tw{overflow-x:auto;border:1px solid var(--color-border);border-radius:var(--ds-r);background:var(--color-bg-card);-webkit-overflow-scrolling:touch}
.bd-tw-tall{max-height:80vh;overflow-y:auto;overscroll-behavior:contain}
.bd-t{width:100%;border-collapse:collapse;font:400 .86rem var(--ds-body);color:var(--color-text-secondary)}
.bd-bt{min-width:640px}.bd-it,.bd-zt{min-width:480px}.bd-zl{min-width:760px}.bd-wt{min-width:700px}.bd-lt{min-width:560px}
.bd-t thead th{position:sticky;top:0;z-index:2;padding:.65rem .7rem;background:var(--color-bg-alt);border-bottom:1px solid var(--color-border);text-align:left;font:600 .74rem/1.3 var(--ds-body);color:var(--color-text-light);vertical-align:bottom}
.bd-t thead th small{display:block;font-weight:400;font-size:.66rem;opacity:.9}
.bd-t td{padding:.5rem .7rem;vertical-align:top;border-bottom:1px solid var(--color-border-light)}
.bd-c-k{width:5.6rem;white-space:nowrap;color:var(--color-text-light);font-variant-numeric:tabular-nums}
.bd-c-n{text-align:right!important;white-space:nowrap;font-variant-numeric:tabular-nums;color:var(--color-text)}
.bd-c-s{width:4.6rem;text-align:right!important}
.bd-c-ss{white-space:normal;width:7rem}
.bd-nm b{display:block;font-weight:500;color:var(--color-text)}
.bd-nm i{display:block;margin-top:.1rem;font:italic 400 .8rem/1.4 var(--ds-display);font-size:.92rem;color:var(--color-text-light)}
.bd-nt{display:block;margin-top:.3rem;font:400 .76rem/1.5 var(--ds-body);color:var(--color-text-light)}
.bd-pn b{display:block;font:500 1.02rem/1.25 var(--ds-display);color:var(--color-text)}
.bd-rl{line-height:1.55}
.bd-tot td{background:var(--color-bg-alt);font-weight:600}
.bd-tot .bd-nm b,.bd-tot .bd-c-n{font-weight:700;color:var(--color-text)}
.bd-dz td{background:rgba(212,178,90,.08)}
.bd-dz .bd-nm b{font:500 1.12rem/1.25 var(--ds-display)}
.bd-dz .bd-c-k{color:var(--ds-gold);font-weight:600}
.bd-pa .bd-nm b{font-weight:600}
.bd-po td.bd-c-k{padding-left:1.4rem}
.bd-po .bd-nm{padding-left:1.1rem}
.bd-bt .bd-po td.bd-c-k{text-align:center;padding-left:.7rem}
.bd-e td{color:var(--color-text-light)}
.bd-e .bd-nm b{color:var(--color-text-light);font-weight:400}
.bd-eh{display:none}
.bd-show-e .bd-eh{display:table-row}
.bd-dash{color:var(--color-text-light)}
.bd-up{color:#2f6b3a}.bd-dn{color:#a8322a}.bd-eq{color:var(--color-text-light)}
[data-theme="dark"] .bd-up{color:#8cc79a}[data-theme="dark"] .bd-dn{color:#e0796f}
.bd-sb{padding:.22rem .5rem;border-radius:7px;border:1px solid var(--color-border);background:none;color:var(--ds-gold);font:500 .72rem var(--ds-body);font-variant-numeric:tabular-nums;cursor:pointer;white-space:nowrap}
.bd-sb:hover,.bd-sb:focus-visible{border-color:var(--ds-gold)}
.bd-c-ss .bd-sb{margin:0 0 .25rem .2rem}
.bd-vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.bd-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.6rem;align-items:start}
@media(max-width:1000px){.bd-two{grid-template-columns:minmax(0,1fr)}}
.bd-two h3,.bd-h3{display:flex;flex-wrap:wrap;align-items:baseline;gap:.4rem .8rem;margin:0 0 .7rem;font:500 1.4rem var(--ds-display);color:var(--color-text)}
.bd-h3{margin-top:2.2rem}
.bd-two h3 small,.bd-h3 small{font:400 .78rem var(--ds-body);color:var(--color-text-light)}
.bd-wf{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem 1rem;margin:0 0 .9rem}
.bd-q{position:relative;flex:1 1 320px;max-width:620px;display:flex}
.bd-q svg{position:absolute;left:.9rem;top:50%;width:18px;height:18px;margin-top:-9px;color:var(--color-text-light);pointer-events:none}
.bd-q input{flex:1;min-width:0;padding:.8rem 1rem .8rem 2.6rem;border-radius:12px;border:1px solid var(--color-border);background:var(--color-bg-card);color:var(--color-text);font:400 1rem var(--ds-body)}
.bd-q input:focus{outline:none;border-color:var(--ds-gold);box-shadow:0 0 0 3px rgba(212,178,90,.2)}
.bd-qn{font:400 .82rem var(--ds-body);color:var(--color-text-light)}
.bd-foot{margin:1rem 0 0;max-width:80ch;font:400 .82rem/1.6 var(--ds-body);color:var(--color-text-light)}
.bd-foot a{color:var(--ds-gold)}
/* телефони: рядок таблиці стає карткою */
@media(max-width:640px){
  .bd-tw{overflow:visible;max-height:none}
  .bd-t,.bd-t tbody,.bd-t caption{display:block}
  .bd-bt,.bd-it,.bd-zt,.bd-zl,.bd-wt,.bd-lt{min-width:0}
  .bd-t thead{display:none}
  .bd-t tr{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:.15rem .6rem;padding:.65rem .8rem;border-bottom:1px solid var(--color-border-light)}
  .bd-t tr[hidden],.bd-t tr.bd-eh{display:none}
  .bd-show-e tr.bd-eh{display:grid}
  .bd-t td{display:block;padding:0;border:0;background:none!important}
  .bd-t tr.bd-tot{background:var(--color-bg-alt)}.bd-t tr.bd-dz{background:rgba(212,178,90,.08)}
  .bd-t td.bd-c-k{grid-column:1;grid-row:1;width:auto;padding:.1rem 0 0!important;font-size:.78rem}
  .bd-t td.bd-c-k:empty{display:none}
  .bd-t td.bd-nm,.bd-t td.bd-pn{grid-column:2;grid-row:1;padding-left:0!important}
  .bd-t tr:has(td.bd-c-k:empty) td.bd-nm,.bd-t tr:has(td.bd-c-k:empty) td.bd-pn{grid-column:1/3}
  .bd-t td.bd-c-s{grid-column:3;grid-row:1;width:auto}
  .bd-t td.bd-c-s:empty{display:none}
  .bd-t td.bd-wh,.bd-t td.bd-rl{grid-column:1/-1;grid-row:auto}
  .bd-t td.bd-wh:empty{display:none}
  .bd-t td.bd-c-n{grid-column:1/-1;display:flex;justify-content:space-between;gap:1rem;font-size:.84rem}
  .bd-t td.bd-c-n:empty{display:none}
  .bd-t td.bd-c-n::before{content:attr(data-l);color:var(--color-text-light);font-weight:400}
  .bd-zl td.bd-nm{grid-column:1/3}.bd-zl td.bd-c-k{grid-column:3}
  .bd-lt td.bd-pn{grid-column:1/3}.bd-lt td.bd-c-ss{width:auto;max-width:9rem}
}
/* протоколи */
.bd-pr{max-width:78ch}
.bd-doc{padding:1.6rem 1.8rem;border:1px solid var(--color-border);border-radius:var(--ds-r);background:var(--color-bg-card)}
@media(max-width:600px){.bd-doc{padding:1.1rem 1rem}}
.bd-doc p{margin:0 0 .85rem;font:400 1rem/1.75 var(--ds-body);color:var(--color-text)}
.bd-doc-pl p{font:400 1.06rem/1.7 var(--ds-display);color:var(--color-text-secondary)}
.bd-doc .bd-p-t{margin:.2rem 0 .3rem;text-align:center;font:600 1.05rem var(--ds-body);letter-spacing:.06em;color:var(--color-text)}
.bd-doc .bd-p-c{text-align:center;font-weight:600;color:var(--color-text-secondary)}
.bd-doc .bd-p-r{text-align:center;font-style:italic;color:var(--ds-gold)}
.bd-doc .bd-p-s{margin-top:1.2rem;text-align:right;font-style:italic;color:var(--color-text-secondary)}
.bd-doc .bd-p-sc{margin:0 0 .4rem;text-align:right}
.bd-sb-in{margin:0 .15rem;vertical-align:.1em}
.bd-orig{margin:1rem 0 0;border:1px solid var(--color-border);border-radius:var(--ds-r);background:var(--color-bg-card)}
.bd-orig summary{cursor:pointer;padding:.9rem 1.2rem;font:500 .92rem var(--ds-body);color:var(--color-text)}
.bd-orig .bd-doc{border:0;border-top:1px solid var(--color-border);border-radius:0 0 var(--ds-r) var(--ds-r);background:none}
.bd-gl{margin:1rem 0 0;max-width:78ch;font:400 .84rem/1.65 var(--ds-body);color:var(--color-text-secondary)}
.bd-gl b{color:var(--color-text)}
/* скани */
.bd-gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:.9rem}
.bd-g{display:flex;flex-direction:column;gap:.45rem;padding:.5rem;border:1px solid var(--color-border);border-radius:12px;background:var(--color-bg-card);cursor:pointer;text-align:left;color:inherit;font:inherit;transition:border-color .2s,transform .2s}
.bd-g:hover,.bd-g:focus-visible{border-color:var(--ds-gold);transform:translateY(-2px)}
.bd-g img{display:block;width:100%;height:150px;object-fit:contain;background:var(--color-bg-alt);border-radius:7px}
.bd-g span{font:400 .74rem/1.4 var(--ds-body);color:var(--color-text-secondary)}
.bd-g span b{display:block;font-weight:600;color:var(--color-text)}
/* перегляд скану */
.bd-mz{position:fixed;inset:0;z-index:3000;background:#0c0a07;display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr) auto}
.bd-mz[hidden]{display:none}
.bd-mz-bar{display:flex;align-items:center;gap:.45rem;padding:calc(env(safe-area-inset-top,0px) + .7rem) 1rem .7rem;color:#f4e9c8;font:400 .82rem var(--ds-body)}
.bd-mz-bar b{flex:1 1 0;min-width:0;font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bd-mz-bar button{flex:none;width:40px;height:40px;border-radius:100px;border:1px solid rgba(244,233,200,.25);background:rgba(244,233,200,.06);color:#f4e9c8;font-size:1.05rem;cursor:pointer}
.bd-mz-bar button:hover{border-color:#d4b25a}
.bd-mz-bar button:disabled{opacity:.3;cursor:default}
@media(max-width:520px){.bd-mz-bar{gap:.3rem;padding-left:.6rem;padding-right:.6rem}.bd-mz-bar b{font-size:.7rem}.bd-mz-bar button{width:34px;height:34px}}
.bd-mz-stage{position:relative;overflow:hidden;touch-action:none;cursor:grab}
.bd-mz-stage.drag{cursor:grabbing}
.bd-mz-stage img{position:absolute;left:0;top:0;transform-origin:0 0;max-width:none;user-select:none;-webkit-user-select:none;background:#fff}
.bd-mz-hint{margin:0;padding:.5rem 1rem calc(env(safe-area-inset-bottom,0px) + .7rem);text-align:center;color:rgba(244,233,200,.5);font:400 .7rem var(--ds-body)}
'''

JS = r'''
/* Бюджет 1933/34: порожні рядки, пошук у списку, перегляд сканів. Сторінку згенеровано tools/biudzhet1934/build.py */
(function(){
'use strict';
var $ = function(id){ return document.getElementById(id); };
document.querySelectorAll('[data-tgl]').forEach(function(c){
    c.addEventListener('change', function(){ var t = $(c.getAttribute('data-tgl')); if (t) t.classList.toggle('bd-show-e', c.checked); });
});
/* пошук у списку боржників і кредиторів */
(function(){
    var q = $('bdQ'), t = $('bdWyk'), n = $('bdQn'); if (!q || !t) return;
    var rows = [].slice.call(t.querySelectorAll('tbody tr[data-k]')), sum = t.querySelector('tr[data-sum]');
    function norm(s){ return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ł/g, 'l'); }
    rows.forEach(function(r){ r._k = norm(r.getAttribute('data-k')); });
    function words(k){ var m = k % 100, l = k % 10; return k + ' ' + (m > 10 && m < 20 ? 'записів' : l === 1 ? 'запис' : l > 1 && l < 5 ? 'записи' : 'записів'); }
    q.addEventListener('input', function(){
        var v = norm(q.value.trim()), c = 0;
        rows.forEach(function(r){ var ok = !v || r._k.indexOf(v) >= 0; r.hidden = !ok; if (ok) c++; });
        if (sum) sum.hidden = !!v; n.textContent = v ? 'знайдено ' + words(c) : words(rows.length);
    });
})();
/* перегляд скану: наближення колесом, щипком і кнопками */
(function(){
    var box = $('bdMz'), stg = $('bdMzStage'), img = $('bdMzImg'), title = $('bdMzT'); if (!box) return;
    var S = window.BD_SCANS || [], ALL = S.map(function(s){ return s[0]; });
    var k = 1, x = 0, y = 0, fit = 1, ptrs = {}, last = null, pinch = null, back = null, cur = null;
    function apply(){ img.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + k + ')'; }
    function clamp(){ var W = stg.clientWidth, H = stg.clientHeight, w = img.naturalWidth * k, h = img.naturalHeight * k;
        x = w <= W ? (W - w) / 2 : Math.min(0, Math.max(W - w, x)); y = h <= H ? (H - h) / 2 : Math.min(0, Math.max(H - h, y)); }
    function fitAll(){ if (!img.naturalWidth) return; fit = Math.min(stg.clientWidth / img.naturalWidth, stg.clientHeight / img.naturalHeight); k = fit; clamp(); apply(); }
    function zoomAt(f, cx, cy){ var nk = Math.min(Math.max(k * f, fit), fit * 8); x = cx - (cx - x) * nk / k; y = cy - (cy - y) * nk / k; k = nk; clamp(); apply(); }
    function label(s){ var r = S[ALL.indexOf(s)]; return 'ДАВО, ф. 46, оп. 3, спр. 48 · скан ' + s + (r && r[1] !== 'обкл.' ? ' · арк. ' + r[1] : '') + (r ? ' · ' + r[2] : ''); }
    function show(s){
        cur = s; title.textContent = label(s); var i = ALL.indexOf(s);
        $('bdMzPrev').disabled = i <= 0; $('bdMzNext').disabled = i >= ALL.length - 1;
        img.alt = label(s); img.onload = fitAll; img.src = 'biudzhet-1934-scans/' + s + '.webp';
        if (img.complete && img.naturalWidth) fitAll();
    }
    window.bdScan = function(s){ back = document.activeElement; box.hidden = false; document.body.style.overflow = 'hidden'; show(s); $('bdMzClose').focus(); };
    function close(){ box.hidden = true; document.body.style.overflow = ''; if (back) back.focus(); }
    function step(d){ var i = ALL.indexOf(cur) + d; if (i >= 0 && i < ALL.length) show(ALL[i]); }
    document.addEventListener('click', function(e){ var b = e.target.closest('[data-scan]'); if (b) { e.preventDefault(); window.bdScan(b.getAttribute('data-scan')); } });
    $('bdMzClose').onclick = close; $('bdMzFit').onclick = fitAll;
    $('bdMzPrev').onclick = function(){ step(-1); }; $('bdMzNext').onclick = function(){ step(1); };
    $('bdMzIn').onclick = function(){ zoomAt(1.5, stg.clientWidth / 2, stg.clientHeight / 2); };
    $('bdMzOut').onclick = function(){ zoomAt(1 / 1.5, stg.clientWidth / 2, stg.clientHeight / 2); };
    addEventListener('keydown', function(e){ if (box.hidden) return;
        if (e.key === 'Escape') close(); else if (e.key === '+' || e.key === '=') zoomAt(1.5, stg.clientWidth / 2, stg.clientHeight / 2);
        else if (e.key === '-') zoomAt(1 / 1.5, stg.clientWidth / 2, stg.clientHeight / 2); else if (e.key === 'ArrowLeft') step(-1); else if (e.key === 'ArrowRight') step(1); });
    addEventListener('resize', function(){ if (!box.hidden && img.naturalWidth) { var was = k === fit; fit = Math.min(stg.clientWidth / img.naturalWidth, stg.clientHeight / img.naturalHeight); if (was || k < fit) k = fit; clamp(); apply(); } });
    stg.addEventListener('wheel', function(e){ e.preventDefault(); var r = stg.getBoundingClientRect(); zoomAt(e.deltaY < 0 ? 1.2 : 1 / 1.2, e.clientX - r.left, e.clientY - r.top); }, { passive: false });
    stg.addEventListener('dblclick', function(e){ var r = stg.getBoundingClientRect(); zoomAt(2, e.clientX - r.left, e.clientY - r.top); });
    stg.addEventListener('pointerdown', function(e){ stg.setPointerCapture(e.pointerId); ptrs[e.pointerId] = { x: e.clientX, y: e.clientY }; last = { x: e.clientX, y: e.clientY }; stg.classList.add('drag'); });
    stg.addEventListener('pointermove', function(e){ if (!ptrs[e.pointerId]) return; ptrs[e.pointerId] = { x: e.clientX, y: e.clientY };
        var ids = Object.keys(ptrs), r = stg.getBoundingClientRect();
        if (ids.length === 2) { var a = ptrs[ids[0]], b = ptrs[ids[1]], d = Math.hypot(a.x - b.x, a.y - b.y), cx = (a.x + b.x) / 2 - r.left, cy = (a.y + b.y) / 2 - r.top;
            if (pinch) { zoomAt(d / pinch.d, cx, cy); x += cx - pinch.cx; y += cy - pinch.cy; clamp(); apply(); } pinch = { d: d, cx: cx, cy: cy }; }
        else if (last) { x += e.clientX - last.x; y += e.clientY - last.y; last = { x: e.clientX, y: e.clientY }; clamp(); apply(); } });
    function up(e){ delete ptrs[e.pointerId]; pinch = null; var ids = Object.keys(ptrs); last = ids.length ? ptrs[ids[0]] : null; if (!ids.length) stg.classList.remove('drag'); }
    stg.addEventListener('pointerup', up); stg.addEventListener('pointercancel', up);
    if (/^#скан-?(\d{1,5})$/.test(decodeURIComponent(location.hash))) { var m = decodeURIComponent(location.hash).match(/(\d+)$/)[1]; m = ('00000' + m).slice(-5); if (ALL.indexOf(m) >= 0) window.bdScan(m); }
})();
})();
'''


def sec(n, sid, title, aside, body):
    return '<section class="ds-sec" id="%s">\n    <div class="ds-sh"><b>§ %d</b><h2>%s</h2><span>%s</span></div>\n%s\n</section>\n' % (sid, n, title, aside, body)


def p(*a):
    return ''.join('<p>%s</p>' % x for x in a)


over_txt = items(OVER_W)
POB_N = len([r for r in WYK if r['lp'] and 'заборгована платня' in r['tytul_uk']])
TOP_MA = sorted([r for r in WYK if r['lp'] and num(r['ma'])], key=lambda r: -num(r['ma']))[:5]
POZ_NIED = [r for r in POZA if r['pl'].startswith('Niedobór')][0]
AKT = [r for r in INW if r['strona'] == 'aktywa' and r['pl'] == 'Suma stanu czynnego'][0]
NIER = [r for r in INW if r['strona'] == 'aktywa' and r['grupa'] == 'I' and not r['poz']][0]
PAS_PRZ = [r for r in INW if r['strona'] == 'pasywa' and r['pl'] == 'Do przeniesienia'][0]
CZYSTY = [r for r in INW if r['strona'] == 'pasywa' and r['grupa'] == 'IX' and not r['poz']][0]
WIERZ = [r for r in INW if r['strona'] == 'pasywa' and r['pl'] == 'Wierzyciele'][0]
PRZ_W = [r for r in PRZ if r['strona'] == 'wydatki' and r['level'] == 'total'][0]

S1 = sec(1, 'pro-dokument', 'Про документ', 'сканів: 34 · аркушів: 30', '''    <div class="bd-intro">
        <div class="bd-txt">
            <p>Справа з фонду Волинського воєводського управління. У ній — річний звіт міста Дубровиці про виконання адміністративного бюджету за 1933/34 рік на друкованих бланках «Roczne sprawozdanie rachunkowe», заповнених на машинці. До звіту додано зведення сум, відомість про податки й недоїмки, закриття позабюджетних сум, інвентар майна, список боржників і кредиторів міста, окремий звіт про бюджет комунальних підприємств, копію протоколу Міської ревізійної комісії від 24 липня 1934 року та витяг із протоколу засідання Міської ради від 30 липня 1934 року, на якому рада затвердила звіт.</p>
            <p>Бюджетний рік тривав з 1 квітня до 31 березня: залишки в документі подано «на 1.IV 1933» і «на 31.III 1934». Суми — у злотих і грошах. Звіт підписали рахмістр <b lang="pl">M. Olszyński</b> і бургомістр <b lang="pl">Z. Szulecki</b>; біля підписів — кругла печатка з орлом.</p>
            <p>Частину граф бланка не заповнено, три аркуші (скани 17–19) лишилися порожніми. Порожній і бланк «Opis rezultatów działalności zarządu miasta na podstawie wykonanego budżetu nadzwyczajnego» (опис результатів діяльності за надзвичайним бюджетом, скан 25); графи надзвичайних доходів і видатків у зведенні прокреслено.</p>
        </div>
        <aside class="bd-card">
            <p class="bd-k">Джерело</p>
            <p><b>ДАВО</b> (Державний архів Волинської області), фонд 46 «Волинське воєводське управління», опис 3, справа 48.</p>
            <p>На обкладинці від руки російською: «Волынское воеводское управление г. Луцк. Общий отдел. Финансовый <s>годовой</s> отчёт местечка Домбровица, Сарненского повета за 1933–1934 годы», «на 30 листах». На титулі звіту: <i lang="pl">Miasto Dąbrowica, powiat sarneński, województwo wołyńskie. Roczne sprawozdanie rachunkowe za rok 1933/1934.</i></p>
            <p class="bd-links">''' + sbtn('00001', 'Обкладинка', 'ds-btn bd-sbtn') + ' ' + sbtn('00002', 'Титульний аркуш', 'ds-btn bd-sbtn') + ''' <a class="ds-btn bd-sbtn" href="#skany">Усі скани</a></p>
        </aside>
    </div>
    <details class="bd-how">
        <summary>Як читати таблиці</summary>
        <div class="bd-how-b">
            <p><b>Заплановано й виконано.</b> «Заплановано» — графа <i lang="pl">Preliminowano</i> (кошторис), «Виконано» — графа <i lang="pl">Wykonano</i>. Різницю ми порахували як «виконано мінус заплановано»; у документі різниці стоять у двох графах — «більше» й «менше», ми їх звірили.</p>
            <p><b>Назви статей.</b> Зверху — український переклад, під ним курсивом — польський текст бланка чи машинопису без змін, з тодішнім правописом (<i lang="pl">materjały</i>, <i lang="pl">djety</i>).</p>
            <p><b>Нумерація.</b> Розділи (<i lang="pl">dział</i>) позначено римськими цифрами, параграфи (§) — арабськими, позиції — літерами, як у документі. Пропуски в нумерації параграфів теж є в документі.</p>
            <p><b>Порожні рядки.</b> Бланк мав друковані рядки для статей, яких Дубровиця не використовувала. Такі рядки сховано; показати їх можна перемикачем над таблицею.</p>
            <p><b>Перевірка сум.</b> Суми позицій дають суми параграфів, параграфів — суми розділів, розділів — загальні підсумки документа. Розбіжності, які є в самому документі, описано в примітках.</p>
            <p><b>[?]</b> — непевне прочитання. <b>[…]</b> у квадратних дужках — літери, які ми відновили. Помітили помилку? <a href="contacts.html">Напишіть нам</a> і вкажіть номер скану.</p>
        </div>
    </details>''')

S2 = sec(2, 'pidsumky', 'Підсумки', sbtn('00020', 'зведення · скан 20'), '''    <dl class="bd-kpi">
        <div><dd>%s<small>зл.</small></dd><dt>кошторис — і доходів, і видатків</dt></div>
        <div><dd>%s<small>зл.</small></dd><dt>видатки виконано · %s</dt></div>
        <div><dd>%s<small>зл.</small></dd><dt>доходи виконано · %s</dt></div>
        <div><dd>%s<small>зл.</small></dd><dt>дефіцит року; разом із попередніми роками — %s зл.</dt></div>
    </dl>
    <p class="bd-lead">%s</p>
    <p class="bd-lead">%s</p>
    <div class="bd-mls">
        <div><h3>Видатки за розділами<small>виконано з запланованого</small></h3>%s</div>
        <div><h3>Доходи за розділами<small>виконано з запланованого</small></h3>%s</div>
    </div>
    <p class="bd-note">Уся смуга — кошторис розділу, темна частина — виконана частка. Якщо виконали понад план, смуга заповнена повністю й позначена рискою праворуч, а відсоток виділено. Числа — зі зведення на скані 20.</p>
    <p class="bd-note"><b>Правки від руки.</b> На скані 3 друковану суму звичайних видатків 38&nbsp;020,80 закреслено й вписано 37&nbsp;690,33, а на полях — підрахунок 38&nbsp;020,80 − 330,47. На скані 11 суму 330,47 — стільки ж виконано за розділом IV «Сплата боргів» — вписано в рядок надзвичайних видатків із позначкою «XIV». У зведенні (скан 20) і в протоколах лишилися друковані суми. Хто вніс правки, у документі не сказано.</p>''' % (
    fmt(PLAN), fmt(W_EX), pct(W_EX, PLAN), fmt(D_EX), pct(D_EX, PLAN), fmt(DEF), fmt(num(POZ_NIED['na_31_III_1934'])),
    INTRO_SUM, INTRO_SUM2, meters('wydatki'), meters('dochody')))

S3 = sec(3, 'vydatky', 'Видатки', 'скани 3–11', '''    <p class="bd-lead">Понад кошторис витратили на: %s. Комісія пише, що такі перевищення покриті невикористаними сумами інших позицій.</p>
    <div class="bd-bar">%s</div>
%s''' % (over_txt, toggle('bdW'), budget_table(WYD, 'bdW', 'Видатки міста за 1933/34 рік')))

S4 = sec(4, 'dokhody', 'Доходи', 'скани 12–16', '''    <p class="bd-lead">Найбільший недобір: %s. Більше, ніж планували, надійшло: %s.</p>
    <div class="bd-bar">%s</div>
%s''' % (items(DN_D), items(UP_D), toggle('bdD'), budget_table(DOCH, 'bdD', 'Доходи міста за 1933/34 рік')))

S5 = sec(5, 'maino', 'Майно міста', sbtn('00023', 'скан 23') + ' ' + sbtn('00024', 'скан 24'), '''    <p class="bd-lead">Інвентар майнового стану (<i lang="pl">Inwentarz stanu majątkowego</i>) заповнено на бланку з датою «w dniu 31 marca 19…» — рік не вписано. Суми каси, векселів, боржників і кредиторів ті самі, що й у залишках на 31 березня 1934 року (скан 22).</p>
    <p class="bd-lead">Активи — <b>%s зл.</b>, з них нерухомість %s зл.: будівлі, забудовані ділянки, парки, а також рядок бланка «афішні стовпи, публічні вбиральні й подібні споруди». Пасиви — борги на %s зл., найбільше різним кредиторам (%s зл.); решту, %s зл., записано як чисте майно міста. Будинок різниці оцінено в 8&nbsp;100 зл. — стільки ж становить позика на його купівлю в пасивах.</p>
    <div class="bd-two">
        <div><h3>Активи<small>%s</small></h3>%s</div>
        <div><h3>Пасиви<small>%s</small></h3>%s</div>
    </div>''' % (fmt(num(AKT['suma_grupy'])), fmt(num(NIER['suma_grupy'])), fmt(num(PAS_PRZ['suma_grupy'])), fmt(num(WIERZ['suma_pozycji'])), fmt(num(CZYSTY['suma_grupy'])),
                 sbtn('00023', 'скан 23') + ' ' + sbtn('00024', 'скан 24'), inw_table('aktywa'), sbtn('00023', 'скан 23') + ' ' + sbtn('00024', 'скан 24'), inw_table('pasywa')))

S6 = sec(6, 'podatky', 'Податки, позабюджетні суми й дефіцит', sbtn('00021', 'скан 21') + ' ' + sbtn('00022', 'скан 22'), '''    <h3 class="bd-h3" style="margin-top:0">Самостійні податки: нараховане, сплачене, недоїмки<small>%s</small></h3>
    <p class="bd-lead">Таблицю заповнено лише для трьох податків. Військовий податок мав недоїмку 1&nbsp;760 зл. на початок року; за рік нарахували ще 1&nbsp;190 зл., списали 645 зл., сплатили 181,50 зл. — на кінець року лишилося 2&nbsp;123,50 зл. Цю недоїмку ревізійна комісія запропонувала за невеликими винятками списати; комісія пише, що платники цього податку самі не заробляють і живуть на утриманні батьків. Сусідній бланк «Wykaz zalegających ogólnych sum» (недоїмки за іншими джерелами доходу) прокреслено навскіс і не заповнено.</p>
%s
    <h3 class="bd-h3">Закриття позабюджетних сум<small>%s</small></h3>
    <p class="bd-lead">Залишки на рахунках міста на початок і кінець бюджетного року. Дефіцит у документі: з попередніх років — 26&nbsp;702,67 зл., за звітний рік — 2&nbsp;432,63 зл., разом на 31.III.1934 — <b>29&nbsp;135,30 зл.</b> У графі «на 1.IV 1933» стоїть 26&nbsp;344,15 зл., тобто менше, ніж дефіцит «з попередніх років»; документ цієї різниці не пояснює. Рядки «Różni» в обох частинах хтось підкреслив червоним і поставив знаки питання, суми кредиторів теж підкреслено червоним. Від руки на полях — підрахунки: 59,87 + 4&nbsp;238,33 = 4&nbsp;298,20; 1&nbsp;145,67 + 112 = 1&nbsp;257,67; 24&nbsp;746,90 + 5&nbsp;313,48 = 30&nbsp;060,38; 31&nbsp;137,92 + 1&nbsp;380 = 32&nbsp;517,92.</p>
    <div class="bd-two">
        <div><h3>Активні сальдо<small>належності</small></h3>%s</div>
        <div><h3>Пасивні сальдо<small>зобов’язання</small></h3>%s</div>
    </div>''' % (sbtn('00021', 'скан 21'), zal_table(), sbtn('00022', 'скан 22'), poza_table('czynne'), poza_table('bierne')))

S7 = sec(7, 'borzhnyky', 'Боржники й кредитори', sbtn('00025', 'скан 25') + ' ' + sbtn('00026', 'скан 26'), '''    <p class="bd-lead">«Wykaz dłużników i wierzycieli na dz. 1.IV.1934 roku» — машинописний список на %d записів. Графа <i lang="pl">Winien</i> — ті, хто винен місту (разом %s зл.; у залишках і в інвентарі це «різні боржники»), графа <i lang="pl">Ma</i> — ті, кому винне місто (%s зл.; «різні кредитори»). Найбільші борги міста — перед %s. %d записів — заборгована платня (<i lang="pl">zaległe pobory</i>). Ревізійна комісія схвалила, що магістрат насамперед сплачує борги міським урядовцям.</p>
%s
    <p class="bd-foot">Імена й назви подано так, як у машинописі, польським письмом, разом з «Dtto» (те саме). Машинопис місцями дуже блідий; непевні прочитання позначено [?]. Сума наших прочитань у графі <i lang="pl">Ma</i> — %s зл., на 0,02 зл. більша за підсумок документа. У № 50 і 61 передруковано першу цифру грошів, тож ці правки можуть змінити суму лише на десятки грошів, а не на 2 гроші. Звідки різниця, документ не пояснює.</p>''' % (
    WYK_N, fmt(WIN), fmt(num([r for r in WYK if not r['lp']][0]['ma'])), '; '.join('<span lang="pl">%s</span> — %s зл. (%s)' % (e(r['nazwa']), fmt(num(r['ma'])), e(r['tytul_uk'])) for r in TOP_MA),
    POB_N, wyk_table(), fmt(MA)))

S8 = sec(8, 'riznytsia', 'Комунальні підприємства: різниця', 'скани 27–30', '''    <p class="bd-lead">Окремий машинописний звіт «z wykonania budżetu przedsiębiorstw komunalnych za rok 1933/1934». Усі його статті стосуються міської різниці (бойні): платня ветеринарного лікаря й сторожа, пломби, винагороди за виявлення таємного забою, збори за користування різницею й огляд худоби. Кошторис — %s зл., виконано %s зл. Чистий прибуток — <b>%s зл.</b> (заплановано %s зл.). В адміністративному бюджеті дохід із різниці записано як %s зл. (скан 12); документ не пояснює, чому ці суми різні.</p>
    <p class="bd-lead">У графі «більше» розділу IV «Різне» надруковано 167,19 зл.; арифметично має бути 116,97 зл. — саме ця сума стоїть у рядку § 12 і входить у загальний підсумок 219,20 зл. Зведення (скан 30) підписали рахмістр і бургомістр.</p>
    <div class="bd-two">
        <div><h3>Видатки<small>%s</small></h3>%s</div>
        <div><h3>Доходи<small>%s</small></h3>%s</div>
    </div>''' % (fmt(num(PRZ_W['plan'])), fmt(num(PRZ_W['wykonano'])), fmt(num(RZEZ_Z['wykonano'])), fmt(num(RZEZ_Z['plan'])), fmt(num(RZEZ_D['wykonano'])),
                 sbtn('00028', 'скан 28'), prz_table('wydatki'), sbtn('00029', 'скан 29'), prz_table('dochody')))

S9 = sec(9, 'reviziina-komisiia', 'Протокол ревізійної комісії, 24 липня 1934', sbtn('00031', 'скан 31') + ' ' + sbtn('00032', 'скан 32'), '''    <p class="bd-lead">Машинописна копія («Odpis») протоколу другого засідання Міської ревізійної комісії; відповідність оригіналу засвідчив бургомістр. Нижче — повний переклад, під ним — польський текст.</p>
%s
    <p class="bd-gl"><b>Абсолюторій</b> (<i lang="pl">absolutorjum</i>) — схвалення радою роботи управління за звітний рік. <b>Шарварок</b> (<i lang="pl">szarwark</i>) — натуральна повинність мешканців працювати на ремонті доріг і вулиць. <b>Рахмістр</b> (<i lang="pl">rachmistrz</i>) — працівник, який вів рахунки міста. У польському тексті збережено помилку машинопису «wykonała realność» (мало бути «wykazała» — показала). Кінці рядків на скані 32 обрізано краєм аркуша; відтяті літери подано в квадратних дужках.</p>''' % proto_block('protokol-komisji', ['00031', '00032']))

S10 = sec(10, 'miska-rada', 'Засідання міської ради, 30 липня 1934', sbtn('00033', 'скан 33') + ' ' + sbtn('00034', 'скан 34'), '''    <p class="bd-lead">Витяг із протоколу четвертого засідання Міської ради — лише пункт про звіт за 1933/34 рік. Рада одноголосно прийняла звіт і дала магістратові абсолюторій (ухвала № 8). Витяг засвідчив бургомістр.</p>
%s''' % proto_block('protokol-rady', ['00033', '00034']))

S11 = sec(11, 'liudy', 'Люди в документі', 'протоколи й підписи', '''    <p class="bd-lead">Протокол ради 30 липня 1934 року називає весь тодішній склад: бургомістра, віцебургомістра, трьох лавників і радних — 21 особу. Склад магістрату збігається з газетним повідомленням про вибори в липні 1934 року, яке вже є на <a href="mapa-1929.html#dubrovytsia">мапі міжвоєнного періоду</a>; третього лавника протокол називає <span lang="pl">Sergjusz Korotecki</span>, у газеті «Chwila» прізвище надруковано як «Kuratecki». Деякі прізвища є і в списку кредиторів міста (§ 7); чи це ті самі люди, документ прямо не каже.</p>
%s''' % people_table())

S12 = sec(12, 'skany', 'Скани', '34 скани · ' + ARCH, '''    <p class="bd-lead">Натисніть скан, щоб відкрити його. Наближення — колесом миші, двома пальцями або кнопками; стрілками ← → можна гортати сусідні скани.</p>
%s''' % gallery())

COVER = '''<section class="cover cover--short" aria-label="%s">
    <img class="cover-img cover-img--paper" src="biudzhet-1934-scans/cover.webp" alt="" fetchpriority="high" decoding="async" style="--cover-pos:center 40%%">
    <div class="cover-shade"></div>
    <div class="cover-inner">
        <nav class="cover-crumbs" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span>Бюджет міста 1933/34</nav>
        <p class="cover-kicker">1933/34 · %s</p>
        <h1 class="cover-title cover-title--long">%s</h1>
        <p class="cover-lede">Річний звіт магістрату про виконання бюджету з 1 квітня 1933 до 31 березня 1934 року: видатки й доходи за розділами, майно міста, борги, список боржників і кредиторів, звіт міської різниці, протоколи ревізійної комісії та міської ради.</p>
        <dl class="cover-facts">
            <div><dt>кошторис, зл.</dt><dd>%s</dd></div>
            <div><dt>витрачено, зл.</dt><dd>%s</dd></div>
            <div><dt>надійшло, зл.</dt><dd>%s</dd></div>
            <div><dt>дефіцит року, зл.</dt><dd>%s</dd></div>
        </dl>
    </div>
</section>''' % (e(TITLE), ARCH, e(TITLE), fmt(PLAN).replace(',00', ''), fmt(W_EX), fmt(D_EX), fmt(DEF))

VIEWER = '''<div class="bd-mz" id="bdMz" role="dialog" aria-modal="true" aria-label="Скан документа" hidden>
    <div class="bd-mz-bar"><b id="bdMzT">Скан</b><button type="button" id="bdMzPrev" aria-label="Попередній скан">‹</button><button type="button" id="bdMzNext" aria-label="Наступний скан">›</button><button type="button" id="bdMzOut" aria-label="Віддалити">−</button><button type="button" id="bdMzIn" aria-label="Наблизити">+</button><button type="button" id="bdMzFit" aria-label="Увесь аркуш">⤢</button><button type="button" id="bdMzClose" aria-label="Закрити">✕</button></div>
    <div class="bd-mz-stage" id="bdMzStage"><img id="bdMzImg" alt="" draggable="false"></div>
    <p class="bd-mz-hint">Колесо миші або два пальці — наблизити · тягніть, щоб рухати · ← → — сусідні скани</p>
</div>'''

import json
SCANS_JS = 'window.BD_SCANS = ' + json.dumps([list(s) for s in SCANS], ensure_ascii=False, separators=(',', ':')) + ';'

PAGE = '''<!DOCTYPE html>
<html lang="uk" data-theme="light">
<head>
%(gtag)s
<meta charset="UTF-8">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png">
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="manifest" href="site.webmanifest">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%(title)s — Дубровиця</title>
    <meta property="og:title" content="%(title)s">
    <meta property="og:description" content="%(desc)s">
    <meta property="og:type" content="article">
    <meta property="og:url" content="https://dubrovytsia.site/biudzhet-1934.html">
    <meta property="og:image" content="https://dubrovytsia.site/biudzhet-1934-preview.jpg">
    <meta property="og:site_name" content="Дубровиця · цифровий архів">
    <meta property="og:locale" content="uk_UA">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="canonical" href="https://dubrovytsia.site/biudzhet-1934.html">
<meta name="description" content="%(desc)s">
<script>!function(){document.documentElement.setAttribute('data-theme',localStorage.getItem('theme')||'light')}()</script>
%(appcss)s
%(dscss)s
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
%(fonts)s
<style>%(css)s</style>
</head>
<body>
<!-- Згенеровано tools/biudzhet1934/build.py — не редагуйте вручну -->
%(header)s

%(cover)s

<main class="bd" id="bd">
<div class="ds-wrap">
%(body)s<div style="height:4rem"></div>
</div>
</main>

%(viewer)s

%(footer)s

%(appjs)s
<script>%(scans)s</script>
<script>%(js)s</script>
</body>
</html>
'''

out = PAGE % {
    'gtag': GTAG, 'title': e(TITLE), 'desc': e(DESC), 'appcss': APPCSS, 'dscss': DSCSS, 'fonts': FONTS, 'css': CSS,
    'header': HEADER, 'cover': COVER, 'body': S1 + S2 + S3 + S4 + S5 + S6 + S7 + S8 + S9 + S10 + S11 + S12,
    'viewer': VIEWER, 'footer': FOOTER, 'appjs': APPJS, 'scans': SCANS_JS, 'js': JS,
}
open(OUT, 'w', encoding='utf-8').write(out)
print('biudzhet-1934.html:', len(out.encode()), 'bytes; видатків', len(WYD), 'рядків, доходів', len(DOCH), ', список', WYK_N,
      '; Winien %.2f, Ma %.2f; помилок у сумах: %d' % (WIN, MA, len(ERRS)))
