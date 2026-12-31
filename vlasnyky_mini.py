#!/usr/bin/env python3
"""Мініатюри для розділу «Князі й власники» → vlasnyky-scans/mini/
  <id>.webp        — аркуш для списків, 200 px завширшки (3:4)
  v-<назва>.webp   — вирізи для головної, шкали й обкладинок (VYRIZY)
  s-<скан>.webp    — скан цілком, до 640 px, для ілюстрацій біля тексту
Викликає build_vlasnyky.py; наявні файли не перероблює. Щоб перегенерувати все: python3 vlasnyky_mini.py --all"""
import json, os, sys
from PIL import Image, ImageOps

SC = 'vlasnyky-scans/'
OUT = SC + 'mini/'

# назва: (скан, (x0, y0, x1, y1) у частках або None, ширина)
VYRIZY = {
    'szk': ('szk-1', (.06, .05, .90, .60), 760), 'kameni': ('mezhi-1', (.08, .03, .84, .50), 700),
    'pokhid': ('1184-svod-5', (.05, .07, .965, .652), 820),
    'kniazi': ('1184-svod-1', (.045, .225, .967, .773), 820),
    'richka': ('1184-svod-2', None, 820),
    'bytva': ('1184-bytva-1', (.0, .03, .95, .80), 900),
    'kalka1': ('1223-kalka-svod-1', None, 560), 'kalka2': ('1223-kalka-svod-2', None, 560), 'kalka3': ('1223-kalka-svod-3', None, 560),
    'kalka4': ('1223-kalka-svod-4', None, 560), 'kalka5': ('1223-kalka-svod-5', None, 560), 'kalka6': ('1223-kalka-svod-6', None, 820),
    'yelyzaveta': ('portret-yelyzaveta-radzyvilivna-dubrovytska', (.10, .06, .90, .80), 640),
    'yelyzaveta-h': ('portret-yelyzaveta-radzyvilivna-dubrovytska', (.015, .01, .985, .86), 970),
    'servatsii': ('portret-mykhailo-servatsii-vyshnevetskyi', (.10, .06, .90, .66), 640),
    'syhnet1701': ('pechatka-1701-vyshnevetskyi', None, 760),
    'syhnet1707': ('pechatka-1707-dolska', None, 560),
    'dolska': ('pechatka-1707-pidpys', (.08, .10, .94, .92), 774),
    'syhnet1710': ('pechatka-1710-chorna', None, 280),
    'syhnet1591': ('pechatka-1591-zofiia', None, 480),
    'semen': ('1556-zapovit-semena-pechatky', (.03, .02, .97, .52), 760),
    'zapovit': ('1537-zapovit-yuriia-1', (.17, .455, .51, .755), 900),
    'vilno': ('1528-dim-u-vilni-1', (.04, .03, .97, .60), 760),
    'avhust': ('1703-okhoronnyi-lyst-avhusta', (.01, .02, .99, .90), 900),
    'zhinka1606': ('1606-dozhyvottia-1', (.02, .01, .98, .50), 700),
    'borek': ('1650-rechi-boreka-pinsk-1', (.08, .02, .95, .72), 700),
    'skarha': ('1642-skarha-yevfrosynii-1', (.15, .06, .86, .62), 700),
    'dolskyi': ('1693-lyst-z-dubrovytsi-1', (.02, .02, .98, .62), 700),
    'platery': ('1780-dvoryk-13', (.02, .06, .98, .95), 900),
    'pryizd': ('1773-plater-pryizd', (.02, .0, .98, .55), 700),
    'inventar1712': ('1712-inv-02', (.03, .02, .97, .55), 700),
    'inventar1644': ('1644-inv-02', (.03, .02, .97, .62), 700),
    'muzyka': ('1866-muzyka', (.04, .02, .97, .55), 700),
    'heometr': ('1862-heom-2', (.02, .02, .98, .75), 900),
    'stryikovskyi': ('1582-stryikovskyi-1', (.03, .02, .97, .72), 700),
    'mostytsia': ('1005-hramota-3', None, 700),
    'ipat': ('1184-litopys-2', None, 700),
    'synod': ('1223-kalka-1', (.0, .0, 1, .82), 900),
    'olshanytsia': ('1527-olshanytsia-1', (.05, .08, .95, .62), 700),
    'volodymyr': ('1540-lyst-volodymyra-2', None, 700),
    'mytnytsia1561': ('1561-mytnytsia-1', (.03, .02, .97, .62), 700),
    'bobry1644': ('1644-bobry-1', (.03, .02, .97, .62), 700),
}

# аркуш документа, який краще показує його, ніж перший скан
KRASHCHYI = {
    '1184-knyaz-hlib-u-litopysi': '1184-litopys-2', '1005-turivska-hramota': '1005-hramota-1', '1223-oleksandr-dubrovytskyi-na-kaltsi': '1223-kalka-3',
    '1184-pokhid-hliba-shist-maliunkiv': '1184-svod-5', '1223-kalka-u-maliunkakh': '1223-kalka-svod-6', '1184-bytva-z-polovtsiamy-u-maliunkakh': '1184-bytva-1',
    '1701-lyst-z-pechatkoiu': 'pechatka-1701-vyshnevetskyi', '1707-zapovit-anny-dolskoi': 'pechatka-1707-dolska', '1712-inventar-dubrovytsi': '1712-inv-02',
    '1644-inventar-polovyny-mista': '1644-inv-02', '1862-heometrychnyi-inventar': '1862-heom-2', '1780-istoriia-odnoho-dvoryka': '1780-dvoryk-13',
    '1540-lyst-volodymyra-dubrovytskoho': '1540-lyst-volodymyra-2', '1537-zapovit-kniazia-yuriia': '1537-zapovit-yuriia-2',
}
# де починати вертикальний аркуш 3:4 (частка висоти), коли верх порожній
ZSUV = {'1184-pokhid-hliba-shist-maliunkiv': .07, '1223-kalka-u-maliunkakh': .03}


def bez_poliv(im):
    """Обрізає чорне тло й смугу з назвою архіву: лишається сам аркуш."""
    g = ImageOps.grayscale(im); w, h = g.size
    s = g.resize((100, 100)); px = s.load()
    row = [sum(px[x, y] for x in range(100)) / 100 for y in range(100)]
    col = [sum(px[x, y] for y in range(100)) / 100 for x in range(100)]
    top = sorted(row)[70]; lim = max(38, top * .52)
    ys = [i for i, v in enumerate(row) if v > lim]; xs = [i for i, v in enumerate(col) if v > max(38, sorted(col)[70] * .52)]
    if not ys or not xs or top < 60: return im
    x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
    if (x1 - x0) < 35 or (y1 - y0) < 35: return im
    k = lambda a, n: int(a * n / 100)
    return im.crop((k(x0, w), k(y0, h), k(x1, w), k(y1, h)))


def save(im, name, q):
    im.convert('RGB').save(OUT + name + '.webp', quality=q, method=6)


def dokument(d, force=False):
    """Мініатюра документа для списків; повертає шлях або '' коли місцевого скана немає."""
    out = OUT + d['id'] + '.webp'
    if os.path.exists(out) and not force: return out
    src = KRASHCHYI.get(d['id'])
    src = SC + src + '.webp' if src else next((s for s in d.get('scans') or [] if not s.startswith('http')), '')
    if not src or not os.path.exists(src): return ''
    im = Image.open(src).convert('RGB')
    if 'svod' not in src and 'bytva' not in src: im = bez_poliv(im)
    w, h = im.size
    if w / h > .75:                                   # розгорнута книга: беремо праву сторінку, широкий виріз — середину
        cw = int(h * .75); x = w - cw if 1.15 < w / h < 1.5 and 'pechatka' not in src else (w - cw) // 2
        im = im.crop((x, 0, x + cw, h))
    else:
        ch = int(w / .75); y = int(h * ZSUV.get(d['id'], 0)); im = im.crop((0, y, w, min(h, y + ch)))
    save(im.resize((200, 267), Image.LANCZOS), d['id'], 62)
    return out


def vyriz(n, force=False):
    out = OUT + 'v-' + n + '.webp'
    if not os.path.exists(out) or force:
        src, box, width = VYRIZY[n]
        im = Image.open(SC + src + '.webp').convert('RGB'); w, h = im.size
        if n.startswith('kalka') or n == 'richka': box = maliunok(im)
        if box: im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
        if n == 'zapovit': im = ImageOps.autocontrast(im, cutoff=(.5, 0), preserve_tone=True)
        if im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        save(im, 'v-' + n, 74)
    return out


def maliunok(im):
    """Межі малюнка на аркуші Лицьового зводу: рамка кольорового поля над текстом."""
    s = im.convert('HSV').resize((120, 230)); px = s.load()
    def farba(y): return sum(1 for x in range(8, 112) if px[x, y][1] > 60 and px[x, y][2] < 215) / 104
    rows = [y for y in range(230) if farba(y) > .42]
    best = (0, 0); a = p = rows[0]
    for y in rows[1:] + [999]:
        if y - p > 5:
            if p - a > best[1] - best[0]: best = (a, p)
            a = y
        p = y
    return (.045, max(0, best[0] / 230 - .015), .955, best[1] / 230)


def skan(src, force=False):
    """Скан цілком, без чорних полів, до 640 px."""
    n = os.path.basename(src)[:-5]; out = OUT + 's-' + n + '.webp'
    if not os.path.exists(out) or force:
        im = Image.open(src).convert('RGB')
        if 'svod' not in src and 'bytva' not in src: im = bez_poliv(im)
        im.thumbnail((640, 760), Image.LANCZOS); save(im, 's-' + n, 60)
    return out


def opys(z, n, width=620, force=False):
    """Виріз за описом редактора: {fail, vyriz: [x, y, ширина, висота]}."""
    out = OUT + 'o-' + n + '.webp'
    if not os.path.exists(out) or force:
        im = Image.open(z['fail']).convert('RGB'); v = z.get('vyriz')
        if v: im = im.crop((v[0], v[1], min(im.width, v[0] + v[2]), min(im.height, v[1] + v[3])))
        if im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        save(im, 'o-' + n, 70)
    return out


def usi(docs, force=False):
    os.makedirs(OUT, exist_ok=True)
    for d in docs: dokument(d, force)
    for n in VYRIZY: vyriz(n, force)


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    usi(json.load(open('vlasnyky-akty.json', encoding='utf-8')), '--all' in sys.argv)
    H = json.load(open('vlasnyky_holovne.json', encoding='utf-8'))
    for v in H['vlasnyky'] + H['period']:
        if v.get('zobrazhennia'): opys(v['zobrazhennia'], v['id'], force='--all' in sys.argv)
    fs = [OUT + f for f in os.listdir(OUT)]
    print(len(fs), 'файлів,', round(sum(map(os.path.getsize, fs)) / 1e6, 2), 'МБ')
