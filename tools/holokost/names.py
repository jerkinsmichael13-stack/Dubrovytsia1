# -*- coding: utf-8 -*-
"""Список загиблих із «Сефер Домбровіца», с. 856–869 (український переклад) → names.json.

    python3 tools/holokost/names.py /home/claude/sefer/sefer_raw.txt
"""
import json, os, re, sys

T = os.path.dirname(os.path.abspath(__file__)) + '/'
RLE, PDF = '‫', '‬'
UP = 'А-ЯІЇЄҐ'
HEB = re.compile(r'\s*\[' + RLE + r'\s*\]([^' + PDF + r'\]]*)' + PDF)
START = re.compile(r'^([' + UP + r'][\w\-ʼ’\']*(?: \([^)]*\))?) \[' + RLE)
HEAD = re.compile(r'^([а-яіїєґ]{1,3}) \[' + RLE + r'\]([^' + PDF + r']+)' + PDF + r'\s*$')


def heb(s):
    return re.sub(r'\s+', '', s)


def parse(raw):
    L = raw.split('\n')
    a = next(i for i, l in enumerate(L) if l.lstrip('\f').startswith('PDF 860 '))
    b = next(i for i, l in enumerate(L) if l.lstrip('\f').startswith('PDF 874 '))
    lines, page, skip = [], 856, False
    for l in L[a:b]:
        l = l.strip('\f').rstrip()
        m = re.match(r'PDF \d+ · с\. (\d+)', l)
        if m:
            page = int(m.group(1)); continue
        if skip:
            if l.endswith(']'): skip = False
            continue
        if re.match(r'^\[(Прим\. перекл\.|Фото):', l):
            skip = not l.endswith(']'); continue
        if not l or re.fullmatch(r'\d{3}', l) or 'колонтитул' in l.lower() or l == '*':
            continue
        lines.append((page, l))
    groups, cur, extra = [], None, False
    entries = []
    for page, l in lines:
        h = re.match(r'^([а-яіїєґ]{1,3}) \[', l)
        if h and len(l) < 14:
            he = re.sub(r'[^\u0590-\u05FF]', '', l)
            cur = {'uk': h.group(1), 'he': 'פֿ' if he == '\u05bf' else he, 'items': []}
            groups.append(cur); continue
        if l.startswith('Додатковий список'):
            cur = {'uk': '', 'he': '', 'extra': True, 'items': []}
            groups.append(cur); extra = True; continue
        new = bool(START.match(l)) or (extra and re.match('^[' + UP + ']', l) and not entries_cont(cur))
        if new or not cur['items']:
            cur['items'].append({'p': page, 't': l})
        else:
            prev = cur['items'][-1]
            if prev['t'].endswith('‐'):
                prev['t'] = prev['t'][:-1] + ('-' if re.match('[' + UP + ']', l) else '') + l
            else:
                prev['t'] += ' ' + l
    # дві записи, злиті в один рядок: «… Лейбл. Бік [‫ ]ביק‬Яаков …»
    for g in groups:
        if g.get('extra'):
            continue
        out = []
        for it in g['items']:
            parts = re.split(r'(?<=\.) (?=[' + UP + r'][\w\-ʼ’\']* \[' + RLE + ')', it['t'])
            out += [{'p': it['p'], 't': x} for x in parts]
        g['items'] = out
    for g in groups:
        for it in g['items']:
            t = it.pop('t').replace('‐', '-')
            m = re.match(r'^([' + UP + r'][\w\-ʼ’\']*) ?(?=\[' + RLE + ')', t)
            it['s'], it['h'] = '', ''
            if m:
                it['s'] = m.group(1)
                it['h'], rest = bracket(t[m.end():])
            elif g.get('extra') and re.match(r'^(Фішман|Фельдман|Шмуц) ', t):
                it['s'], rest = t.split(' ', 1)
            else:
                rest = t
            # написання їдишем усередині запису (подружнє прізвище, назва вулиці чи села)
            while '[' + RLE in rest:
                i = rest.index('[' + RLE)
                h, tail = bracket(rest[i:])
                rest = rest[:i].rstrip() + ' ' + tail
            rest = rest.replace('…у той час, як у Дубровиці йшло життя.', '…').replace('дочка Ашера, …', 'дочка Ашера…')
            rest = re.sub(r'\s*' + RLE + r'\s*\)\][^' + PDF + ']*' + PDF, ') ', rest)
            rest = re.sub(r'\[Друга колонка[^\]]*\]', '', rest)
            rest = re.sub(r'([а-яіїєґ])([А-ЯІЇЄҐ][а-яіїєґ])', r'\1-\2', rest)   # «ХаяШейндл» → «Хая-Шейндл»
            rest = re.sub(r'\)(?=[А-Яа-яІіЇїЄєҐґ])', ') ', rest)
            rest = re.sub(r'\s+', ' ', rest).strip()
            rest = re.sub(r' ([,.;:)])', r'\1', rest)
            rest = re.sub(r'\( ', '(', rest)
            rest = re.sub(r'^,\s*', '', rest)
            it['r'] = rest
            it['h'] = re.sub('[\u0591-\u05C7]', '', it['h'])      # без голосних знаків: у витягу з PDF вони зсунуті
        if g['uk'] == 'п': g['he'] = '\u05e4\u05bc'
        if g['uk'] == 'ф': g['he'] = '\u05e4\u05bf'
    return groups


def bracket(t):
    """t починається з «[‫ … ]…‬»: повертає (написання їдишем, решта тексту).
    Перенесені в дужки розділові знаки («—», «(», «)», «?») повертаються в текст."""
    assert t.startswith('[' + RLE), t[:20]
    i = 1
    while True:
        j = t.index(PDF, i)
        if t[j + 1:j + 3] == '-' + RLE:
            i = j + 3; continue
        break
    reg, rest = t[1:j], t[j + 1:]
    h = re.sub(r'[^\u0590-\u05FF\uFB1D-\uFB4F\-]', '', reg).strip('-')
    pre = ''
    if '?' in reg: pre += '[?] '
    if '(' in reg: pre += '('
    if ')' in reg: pre += ')'
    if '—' in reg: pre += '— '
    return h, (pre + rest).lstrip() if pre else rest


def entries_cont(g):
    """У додатковому списку новий запис починається з великої літери, якщо попередній закінчився крапкою."""
    return bool(g and g['items'] and not g['items'][-1]['t'].rstrip().endswith('.'))


if __name__ == '__main__':
    raw = open(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/sefer/sefer_raw.txt', encoding='utf-8').read()
    G = parse(raw)
    json.dump(G, open(T + 'names.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    n = sum(len(g['items']) for g in G)
    print(len(G), 'груп,', n, 'записів')
