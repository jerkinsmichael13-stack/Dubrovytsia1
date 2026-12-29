"""Особи, місця й терміни документа: розбір списків, пошук згадок у тексті перекладу, спільні імена між документами.

Згадку позначаємо лише тоді, коли сумніву немає: або збіглися щонайменше два слова імені,
або одне слово, яке в списках цього документа має тільки одна особа й ніде в тексті не стоїть із чужим іменем.
"""
import re, html as H, collections
import slovnyk

plain = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', s or ''))).strip()
WD = re.compile(r"[А-ЯҐЄІЇа-яґєії]+(?:[’'ʼ-][А-ЯҐЄІЇа-яґєії]+)*")
TITUL = set('''князь княгиня княжна княжич король королева пан пані панна панове граф графиня воєвода воєводина каштелян староста старостина єпископ архієпископ митрополит ксьондз отець
піп священник брат сестра цар царь великий гетьман маршалок маршалкова канцлер підканцлер підкоморій писар возний суддя підсудок хорунжий стольник чашник боярин боярини земянин земяни міщанин міщани
мосьпане ваша його її їхня милість святий святого святої свята блаженний старший молодший покійний підкоморіна канцлерова хорунжич воєводич каштелянич ясновельможний ясновельможна вельможний вельможна
шляхетний шляхетна пфальцграф імператор імператриця принц принцеса барон лорд гравець управитель намісник державець урядник а і й та за при перед після коли якщо той та це цей ця тоді також далі але бо діти дружина вдова син донька дочка мати великого литовського коронний литовський родина слуги'''.split())
VID = re.compile(r'(ович|йович|евич|євич|івна|ївна|овна|евна)$')

ZAK = ['ському', 'ського', 'ською', 'ській', 'ських', 'ським', 'ськими', 'ськую', 'ська', 'ську', 'ське', 'ські', 'ський', 'ські']
END = sorted('ові еві єві ами ями ого ому ої ою ею єю ам ям ом ем єм ах ях ів їв ей а я у ю і ї и е є о й ь ий ій им ім их іх'.split(), key=len, reverse=True)


def osnova(w):
    """Основа слова без відмінкового закінчення."""
    w = w.lower().replace("’", "'").replace('ʼ', "'")
    m = re.match(r'(.+?[сзц]ьк)(ий|ого|ому|им|ім|а|ої|ій|у|ою|е|і|их|ими)$', w)
    if m: return m.group(1)
    for e in ('ією', 'ії', 'ія', 'ію', 'ієм', 'ієві', 'ій', 'ії'):
        if w.endswith(e) and len(w) - len(e) >= 2: return w[:-len(e)]
    for e in END:
        if w.endswith(e) and len(w) - len(e) >= 3: w = w[:-len(e)]; break
    return w.rstrip('ьй')


def varianty(w):
    """Основа + чергування голосних: Федір/Федора, Турів/Турова, Городець/Городця."""
    o = osnova(w); r = {o}
    lw = w.lower()
    if re.search(r'[бвгґджзйклмнпрстфхцчшщь]$', lw):
        base = lw.rstrip('ь')
        r.add(base)
        for a, b in (('і', 'о'), ('і', 'е'), ('ї', 'є'), ('е', ''), ('о', ''), ('є', 'й')):
            k = base.rfind(a)
            if k >= 1 and len(base) - k == 2: r.add(base[:k] + b + base[k + 1:])
    if re.search(r'[ая]нин$', lw): r.add(lw[:-2])
    return {x.replace('ьц', 'ц') for x in r if len(x) >= 2}


def rid(w):
    """Рід прикметникового прізвища: ч, ж, мн або '' (не прикметник чи непевно)."""
    m = re.search(r'(?:[сзц]ьк|цьк|[а-яґєії]н|[оеє]в)(ий|ого|ому|им|а|ої|ій|у|ою|і|их|ими)$', w.lower())
    if not m or not re.search(r'[сзц]ьк', w.lower()): return ''
    return {'ий': 'ч', 'ого': 'ч', 'ому': 'ч', 'им': 'ч', 'а': 'ж', 'ої': 'ж', 'ій': 'ж', 'у': 'ж', 'ою': 'ж'}.get(m.group(1), 'мн')


def spysok(h, vyd):
    """Розбір <li><p><strong>Назва</strong> — пояснення</p></li>."""
    out = []
    for m in re.finditer(r'<li>(.*?)</li>', h or '', re.S):
        b = re.search(r'<strong>(.*?)</strong>(.*)', m.group(1), re.S)
        if b: n, t = plain(b.group(1)), re.sub(r'</?p>', '', b.group(2)).strip()
        else: n, _, t = plain(m.group(1)).partition(' — ')
        t = re.sub(r'^\s*[—–:-]\s*', '', t).strip()
        out.append({'v': vyd, 'n': n.rstrip('.:'), 't': t})
    return out


def imena(n):
    """Слова імені без титулів і без дужок."""
    s = re.sub(r'\(.*?\)|«.*?»|\[.*?\]', ' ', n)
    s = re.split(r'\s(?:з|із|зі|на|в|у|до|від)\s', s.split(' — ')[0])[0]
    return [w for w in WD.findall(s) if w[0].isupper() and w.lower() not in TITUL]


def dodatkovi(n):
    return [w for x in re.findall(r'\((.*?)\)', n) for w in WD.findall(x) if w[0].isupper()]


def biha(t):
    """Ланцюжки слів із великої літери: [(слово, поч, кін, чи початок речення), …]."""
    out, cur = [], []
    for m in WD.finditer(t):
        w = m.group(0)
        gap = t[cur[-1][2]:m.start()] if cur else ''
        up = w[0].isupper()
        st = not re.search(r'[^\s«„"“\(\[—–-]', t[max(0, m.start() - 3):m.start()]) if m.start() < 3 else bool(re.search(r'(^|[.!?…:]["”»\)\]]?\s+["“«„(\[]*)$', t[max(0, m.start() - 6):m.start()]))
        if up and cur and gap == ' ': cur.append((w, m.start(), m.end(), st))
        elif up:
            if cur: out.append(cur)
            cur = [(w, m.start(), m.end(), st)]
        else:
            if cur: out.append(cur)
            cur = []
    if cur: out.append(cur)
    # титул на початку речення не частина імені
    r = []
    for c in out:
        while c and c[0][0].lower() in TITUL: c = c[1:]
        if c: r.append(c)
    return r


def zhadky(d, B):
    """B — список текстів блоків перекладу. Повертає (список статей, {блок: [(поч, кін, № статті), …]})."""
    P = spysok(d['persons'], 'o'); M = spysok(d['placesIdx'], 'm'); T = spysok(d['subjects'], 't')
    E = P + M + T
    hit = collections.defaultdict(list)
    kn = [(i, [varianty(w) for w in imena(e['n'])], [varianty(w) for w in dodatkovi(e['n'])], imena(e['n'])) for i, e in enumerate(P)]
    same = lambda w, v: osnova(w) in v or w.lower() in v
    owners = collections.defaultdict(set)
    for i, vs, ds, ws in kn:
        for v in vs + ds:
            for x in v: owners[x].add(i)
    pl_st = {x for e in M for w in imena(e['n']) for x in varianty(w)}
    runs = [(b, r) for b, t in enumerate(B) for r in biha(t)]
    # чужі імена: слово стоїть поруч зі словом, якого немає в цій статті
    foreign = collections.defaultdict(int); cand = []
    for b, r in runs:
        ws = [x[0] for x in r]
        best = []
        for i, vs, ds, _ in kn:
            idx = [k for k, w in enumerate(ws) if any(same(w, v) for v in vs + ds)]
            if idx: best.append((len({next(q for q, v in enumerate(vs + ds) if same(ws[k], v)) for k in idx}), len(idx), i, idx))
        if not best: continue
        best.sort(reverse=True)
        n, _, i, idx = best[0]
        tie = len(best) > 1 and best[1][0] == n
        rest = [w for k, w in enumerate(ws) if k not in idx]
        cand.append((b, r, n, i, idx, tie, rest))
        if n == 1 and rest: 
            for k in idx: foreign[(i, osnova(ws[k]))] += 1
        for nn, _, ii, ix in best[1:]:
            pass
    for b, r, n, i, idx, tie, rest in cand:
        a, z = r[idx[0]][1], r[idx[-1]][2]
        cont = idx[-1] - idx[0] + 1 == len(idx)
        nw = kn[i][3]
        er = {rid(x) for x in nw} - {''}; tr = {rid(r[k][0]) for k in idx} - {''}
        if er and tr and not er & tr: continue   # «Курбської» — це не Андрій Курбський
        if n >= 2 and not tie and cont and (not rest or n >= 3 or n >= len(nw) or all(x.lower() in TITUL for x in rest)): hit[b].append((a, z, i)); continue
        if n == 1 and len(r) == 1 and not tie:
            w, x, y, st = r[0]; o = osnova(w)
            own = owners.get(o, set()) | owners.get(w.lower(), set())
            if len(own) != 1 or o in pl_st or foreign.get((i, o)): continue
            if VID.search(w.lower()) and len(kn[i][3]) > 1 and osnova(kn[i][3][-1]) != o: continue
            if re.search(r'[сзц]ьк$', o) and st: continue
            if len(o) < 3 and w.lower() not in ('юрій',): 
                if o not in ('юр', 'мар', 'ол', 'іл'): continue
            hit[b].append((x, y, i))
    def free(b, a, z): return all(z <= x or a >= y for x, y, _ in hit[b])
    # місця: назва з великої літери, лише іменникові закінчення
    for k, e in enumerate(M):
        i = len(P) + k
        s = re.sub(r'\(.*?\)|«|»', ' ', e['n'])
        for part in re.split(r',| й | і | та |/', s):
            ws = [w for w in WD.findall(part) if w.lower() not in ('річка', 'село', 'місто', 'містечко', 'маєток', 'двір', 'замок', 'фільварок', 'урочище', 'волость', 'повіт', 'церква', 'монастир')]
            if not ws or not ws[0][0].isupper(): continue
            vs = [varianty(w) for w in ws]
            for b, t in enumerate(B):
                W = [(m.group(0), m.start(), m.end()) for m in WD.finditer(t)]
                for q in range(len(W) - len(ws) + 1):
                    if not W[q][0][0].isupper(): continue
                    if any(not same(W[q + n][0], vs[n]) for n in range(len(ws))): continue
                    if len(ws) == 1:
                        w = W[q][0].lower()
                        if len(osnova(w)) < 3: continue
                        if re.search(r'(ий|ого|ому|их|ими|ій|им)$', w) and not re.search(r'(ий|ого|ому|их|ими|ій|им|[нвл]е)$', ws[0].lower()): continue
                        if re.search(r'ськ$', ws[0].lower()) and not re.search(r'ськ(|а|у|ом|ові|ем)$', w): continue
                        nx = t[W[q][2]:W[q][2] + 2]
                        if q + 1 < len(W) and W[q + 1][0][0].isupper() and nx.startswith(' ') and re.search(r'[сзц]ьк', osnova(W[q][0])) is None and W[q + 1][0].lower() not in TITUL and nx != '  ' and osnova(W[q][0]) in owners: continue
                    a, z = W[q][1], W[q + len(ws) - 1][2]
                    if free(b, a, z): hit[b].append((a, z, i))
    # терміни: усі слова підряд
    for k, e in enumerate(T):
        i = len(P) + len(M) + k
        g = slovnyk.shuk(e['n'])
        if g:          # слово зі словника сайту або з приміток: шукаємо його виразом, у кожному абзаці один раз
            for b, t in enumerate(B):
                for a, z in g(t):
                    if free(b, a, z): hit[b].append((a, z, i)); break
            continue
        s = re.sub(r'\(.*?\)|«|»|\[.*?\]', ' ', e['n'])
        for part in re.split(r',|/| або ', s):
            ws = WD.findall(part)
            if not ws or len(ws) > 4 or len(ws) == 1 and len(ws[0]) < 4: continue
            vs = [varianty(w) for w in ws]
            verb = len(ws) == 1 and re.search(r'(ти|тися)$', ws[0])
            for b, t in enumerate(B):
                W = [(m.group(0), m.start(), m.end()) for m in WD.finditer(t)]
                for q in range(len(W) - len(ws) + 1):
                    if verb and W[q][0].lower() != ws[0].lower(): continue
                    if any(not same(W[q + n][0], vs[n]) for n in range(len(ws))): continue
                    if len(ws) == 1 and len(osnova(ws[0])) < 4 and W[q][0].lower() != ws[0].lower(): continue
                    a, z = W[q][1], W[q + len(ws) - 1][2]
                    if len(ws) > 1 and re.search(r'[.;:!?]', t[a:z]): continue
                    if free(b, a, z): hit[b].append((a, z, i))
    return E, {b: sorted(v) for b, v in hit.items()}


def kliuch(n):
    """Ключ імені для пошуку тієї самої особи в інших документах."""
    ws = [osnova(w) for w in imena(n)]
    return frozenset(ws)


if __name__ == '__main__':
    import json, sys
    from akt_paralel import blocks
    D = json.load(open('vlasnyky-akty.json', encoding='utf-8')); D.sort(key=lambda d: d['sort'])
    tot = ent = 0
    for n, d in enumerate(D):
        B = [b['t'] for b in blocks(d['translation'])]
        E, h = zhadky(d, B)
        by = collections.defaultdict(list)
        for b, v in h.items():
            for a, z, i in v: by[i].append(B[b][a:z])
        tot += len(E); ent += len(by)
        if len(sys.argv) > 1 and str(n) in sys.argv[1:]:
            print('==', n, d['id'])
            for i, e in enumerate(E): print('  ', e['v'], e['n'][:60], '→', dict(collections.Counter(by.get(i, []))))
    print('статей', tot, 'зі згадками', ent)
