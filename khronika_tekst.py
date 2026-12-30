"""Суцільний текст хроніки дубровицьких піарів (khronika_dani.json): розділи, пояснення, позначки сторінок рукопису.

akt_storinka.doc() бере звідси рядки «переклад | оригінал» і зміст замість звичайних, коли id документа — ID.
Кожен блок даних дорівнює одному абзацу поля translation, тож номери uk-N однакові тут, у пошуку й у цитатах.
"""
import json, re, html as H, os

T0 = 10 ** 6
ID = '1700-khronika-dubrovytskykh-piiariv'
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'khronika_dani.json'), encoding='utf-8'))
ZH = {int(k): [tuple(x) for x in v] for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'khronika_zhadky.json'))).items()}   # згадки людей і місць
esc = lambda s: H.escape(str(s), quote=True)


def posyl(s):
    """[[адреса|слова]] → посилання; адреса без http — id документа на сайті."""
    return re.sub(r'\[\[([^|\]]+)\|([^\]]+)\]\]', lambda m: '<a href="%s"%s>%s</a>' % (
        (m.group(1), ' target="_blank" rel="noopener"', m.group(2)) if m.group(1).startswith('http') else ('akt-%s.html' % m.group(1), '', m.group(2))), H.escape(s, quote=False))


def pereklad():
    """Поле translation: один <p> на блок."""
    o = ''
    for b in D:
        k = b['k']
        if k == 'part': o += '<p class="kh-part">%s</p>' % esc(b['uk'])
        elif k == 'h': o += '<p class="ak-ptitle">%s</p>' % esc(b['uk'])
        elif k == 'rem': o += '<p class="kh-rem">%s</p>' % ' '.join(posyl(x) for x in b['l'])
        else: o += '<p>%s</p>' % esc(b['uk'])
    return o


def nomer(yak):
    """Номер блока (uk-N) для якоря розділу."""
    return next(i + 1 for i, b in enumerate(D) if b.get('id') == yak)


def zmist():
    return [(i + 1, b['uk'], b['k'] == 'part', b.get('d', '')) for i, b in enumerate(D) if b['k'] in ('part', 'h')]


VSTUP = [
    ('Яка це війна', 'Велика Північна війна 1700–1721 років: шведський король Карл XII проти російського царя Петра I та Августа II, який був курфюрстом Саксонії й королем Польщі. Воювали на польських і литовських землях, тож і на Поліссі. Сама Польща розкололася: одні стояли за Августа, інші за Станіслава Лещинського, якого посадили на трон шведи.'),
    ('Що це означало для Дубровиці', 'Власник міста, князь Михайло Вишневецький, двічі опинявся не на тому боці: 1706 року шведи палять його маєтки й місто, а 1709-го росіяни забирають його самого в полон. Усі армії стають на постій, беруть хліб, коней і гроші.'),
    ('Чому 1711 року тут цар', 'Після поразки під Полтавою Карл XII утік до Туреччини, і та оголосила Росії війну. Петро I повів армію на південь, до річки Прут. Шлях ішов через Полісся: тому в Дубровиці з’являються сам цар, фельдмаршал Шереметєв, князь Рєпнін і полк за полком.'),
]


def vstup():
    u = '<div class="kh-rem kh-vstup"><b>Перед читанням</b>%s</div>' % ''.join('<p><strong>%s.</strong> %s</p>' % (esc(a), esc(t)) for a, t in VSTUP)
    return '<div class="ak-row kh-r"><div class="uk" lang="uk">%s</div><div class="or" lang="la"></div></div>\n' % u


def riadky(hit, vstav):
    """hit: {номер блока: [(від, до, номер у довідці)]} — згадки людей і місць у перекладі."""
    seen, out, orr = set(), vstup(), 0
    pg = lambda p: '<button type="button" class="ak-pg" data-s="%d" title="Показати цей аркуш">с. %d</button> ' % (p - 1, p)
    for i, b in enumerate(D):
        n, k = i + 1, b['k']
        if k == 'part':
            u = '<h2 class="kh-part" id="uk-%d">%s<span>%s</span></h2>' % (n, esc(b['uk']), esc(b['d'])); o = '<p class="kh-part" aria-hidden="true">%s</p>' % esc(b['uk'])
        elif k == 'h':
            u = '<h3 id="uk-%d"><span class="kh-a" id="%s"></span>%s</h3><p class="kh-d"><b>%s.</b> %s</p>' % (n, b['id'], esc(b['uk']), esc(b['d']), posyl(b['pro']))
            o = '<h3 class="kh-o">%s</h3><p class="kh-d kh-o"><b>%s</b></p>' % (esc(b['uk']), esc(b['d']))
        elif k == 'rem':
            u = '<div class="kh-rem" id="uk-%d"><b>Пояснення</b>%s</div>' % (n, ''.join('<p>%s</p>' % posyl(x) for x in b['l'])); o = ''
        else:
            ev = {}
            for a, z, g in hit.get(i, []):
                f_ = g not in seen; c = (' f' if f_ else '') + (' tm' if g >= T0 else ''); seen.add(g)
                ev[z] = ev.get(z, '') + '</span>'
                ev[a] = ev.get(a, '') + '<span class="g%s" data-g="%d"%s>' % (c, g, ' tabindex="0" role="button"' if f_ else '')
            for p, s in b['pu']:
                if any(a < p < z for a, z, _ in hit.get(i, [])): p = next(a for a, z, _ in hit[i] if a < p < z)
                m = re.match(r'(?:</span>)*', ev.get(p, '')).group(0)
                ev[p] = m + pg(s) + ev.get(p, '')[len(m):]
            u = '<p id="uk-%d">%s</p>' % (n, vstav(esc(b['uk']), ev))
            orr += 1
            o = '<p id="or-%d">%s</p>' % (orr, vstav(esc(b['la']), {p: pg(s) for p, s in b['pl']}))
        out += '<div class="ak-row%s"><div class="uk" lang="uk">%s</div><div class="or" lang="la">%s</div></div>\n' % ('' if k == 'p' else ' kh-r', u, o)
    return out


# хроніку колись було поділено на п'ять сторінок: старі адреси ведуть до відповідних розділів
STARI = {'1702-viina-ochyma-piiariv': 'pochatok', '1706-pozhezha-kolehii-piiariv': 'pozhezha', '1709-khronika-piiariv': 'stan',
         '1710-otets-mavrykii': 'postachalnyk', '1711-petro-i-u-dubrovytsi': 'petro'}


def stari(gtag=''):
    for old, yak in STARI.items():
        b = next(x for x in D if x.get('id') == yak); u = 'akt-%s.html#uk-%d' % (ID, nomer(yak))
        open('akt-%s.html' % old, 'w', encoding='utf-8').write("""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%s — Хроніка дубровицьких піарів</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="https://dubrovytsia.site/akt-%s.html">
<meta http-equiv="refresh" content="0; url=%s">
<link rel="icon" type="image/x-icon" href="favicon.ico">
</head>
<body style="font:18px/1.6 Georgia,serif;margin:3rem auto;max-width:36rem;padding:0 1.2rem">
<p>Хроніку дубровицьких піарів зібрано на одній сторінці. <a href="%s">Перейти до розділу «%s»</a></p>
</body>
</html>
""" % (esc(b['uk']), ID, u, u, esc(b['uk'])))
