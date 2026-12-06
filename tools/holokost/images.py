# -*- coding: utf-8 -*-
"""Зображення для holokost.html (папка hk/) і вклейок книжки.

Джерела (не в репозиторії):
  /mnt/user-data/uploads/Bandnummer N/  — скани BArch B 162/7286–7289 (з диска D)
  /mnt/user-data/uploads/*-image.png    — фото Хаїма Сигала й обкладинка справи, надіслані в чаті

    python3 tools/holokost/images.py
"""
import glob, os
import cv2
import numpy as np
from PIL import Image, ImageOps

R = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../..') + '/'
OUT = R + 'hk/'
UP = '/mnt/user-data/uploads'
VOL = {1: '7286', 2: '7287', 3: '7288', 4: '7289'}

# темне чорнило й папір — тони, у які переводимо архівні аркуші, щоб вони сиділи в палітрі сайту
INK = np.array([28, 22, 14], float)
PAPER = np.array([243, 235, 217], float)


def scan(v, s):
    f = glob.glob(f'{UP}/Bandnummer {v}/bundesarchiv-b_162_{VOL[v]}_{s}_*.jpg')
    assert f, (v, s)
    return cv2.imread(f[0], cv2.IMREAD_GRAYSCALE)


def run(m):
    best = (0, 0); st = None
    for i, x in enumerate(list(m) + [False]):
        if x and st is None: st = i
        if not x and st is not None:
            if i - st > best[1] - best[0]: best = (st, i)
            st = None
    return best


def sheet(g):
    """Межі аркуша без чорної рамки плівки й без наклейки з шифром."""
    h, w = g.shape
    y0, y1 = run(np.percentile(g[:, int(w * .15):int(w * .85)], 70, axis=1) > 90)
    x0, x1 = run(np.percentile(g[int(h * .15):int(h * .85), :], 70, axis=0) > 90)
    if w > h:  # аркуш, повернутий у переглядачі (EXIF), — наклейка збоку, межі беремо як є
        return g[y0 + 10:y1 - 10, x0 + 10:x1 - 10]
    if y0 < 250 or y1 - y0 < h * .7: y0, y1 = 340, min(h - 100, 3685)
    if x1 - x0 < w * .8: x0, x1 = 125, w - 90
    return g[y0 + 10:y1 - 10, x0 + 10:x1 - 10]


def duotone(g, lift=1.0):
    t = (g.astype(float) / 255.0) ** lift
    rgb = INK[None, None, :] * (1 - t[..., None]) + PAPER[None, None, :] * t[..., None]
    return Image.fromarray(rgb.clip(0, 255).astype('uint8'))


def photo_enh(g, gamma, clip, h=12):
    g = cv2.medianBlur(g, 3)
    d = cv2.fastNlMeansDenoising(g, None, h=h, templateWindowSize=7, searchWindowSize=21)
    d = cv2.LUT(d, np.array([((i / 255.0) ** gamma) * 255 for i in range(256)]).astype('uint8'))
    d = cv2.createCLAHE(clipLimit=clip, tileGridSize=(6, 6)).apply(d)
    bl = cv2.GaussianBlur(d, (0, 0), 1.6)
    return cv2.addWeighted(d, 1.6, bl, -0.6, 0)


def save(im, name, full=1800, thumb=760):
    os.makedirs(OUT, exist_ok=True)
    a = im.copy(); a.thumbnail((full, full), Image.LANCZOS); a.save(OUT + name + '.webp', quality=82, method=6)
    b = im.copy(); b.thumbnail((thumb, thumb * 2), Image.LANCZOS); b.save(OUT + name + '-t.webp', quality=78, method=6)
    return a.size, b.size


def doc(v, s, name, rotate=0):
    g = sheet(scan(v, s))
    g = cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX)
    im = duotone(g, 1.15)
    if rotate: im = im.rotate(rotate, expand=True)
    return save(im, name)


def build():
    sizes = {}
    # документи
    for v, s, name, rot in [
        (1, '0007', 'bronfin-1', 0), (1, '0009', 'bronfin-3', 0), (1, '0016', 'bronfin-konvert', 0),
        (1, '0163', 'huala-lyst', 0), (1, '0121', 'felske', 0), (2, '0074', 'mayer', 0),
        (2, '0107', 'ekshumatsiia', 0), (2, '0110', 'syhal-dopyt', 0), (3, '0143', 'fabricius', 0),
        (3, '0165', 'shlein', 0), (3, '0192', 'vypadok-5', 0), (3, '0087', 'koln', 0), (4, '0010', 'its', -90)]:
        sizes[name] = doc(v, s, name, rot)
    # ДАРО, ф. Р-534, оп. 1, спр. 4 — копії, надіслані архівом 2012 року (Висоцьк)
    for src, name in [('de467db5', 'daro-vysnovok'), ('f44f183a', 'daro-vysnovok-2'), ('2d2580b0', 'daro-akt'),
                      ('f1246601', 'daro-borovyk'), ('94f3d425', 'daro-borovyk-2'), ('5049ba74', 'daro-dovidka')]:
        g = cv2.imread(f'{UP}/{src}-image.jpg', cv2.IMREAD_GRAYSCALE)
        ys, xs = np.where(g < 150)                      # межі тексту й штампів, без порожнього низу аркуша
        pad = 40
        g = g[max(0, ys.min() - pad):ys.max() + pad, max(0, xs.min() - pad):xs.max() + pad]
        g = cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX)
        sizes[name] = save(duotone(g, 1.1), name)
    # Гуала: фотокопії фотографій — прибираємо пил і растр, піднімаємо тіні, тонуємо
    g = scan(1, '0165')[1262:2768, 196:2474]
    sizes['huala-1941'] = save(duotone(photo_enh(g, 0.62, 2.6)), 'huala-1941')
    d = cv2.resize(g[760 - 0:1506, 1420:2200], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    sizes['huala-1941-det'] = save(duotone(photo_enh(d, 0.6, 2.8, h=18)), 'huala-1941-det')
    g = scan(1, '0166')[895:3060, 215:1735]
    sizes['huala-1942'] = save(duotone(photo_enh(g, 1.3, 2.4)), 'huala-1942')
    # Сигал: фото й обкладинка справи — лише рівні й легке підсилення різкості
    for src, name in [('a366dd93', 'syhal-1951'), ('1f505786', 'syhal-1941'), ('deb1dbd5', 'syhal-portret'), ('2f853155', 'sprava-9607')]:
        im = Image.open(f'{UP}/{src}-image.png').convert('RGB')
        im = ImageOps.autocontrast(im, cutoff=(0.3, 0.3))
        if im.width < 600:  # маленькі знімки збільшуємо вдвічі, щоб не розсипалися на великому екрані
            a = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
            a = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            a = cv2.fastNlMeansDenoisingColored(a, None, 4, 4, 7, 21)
            bl = cv2.GaussianBlur(a, (0, 0), 1.4); a = cv2.addWeighted(a, 1.45, bl, -0.45, 0)
            im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))
        sizes[name] = save(im, name)
    return sizes


def og():
    """Картинка для соцмереж (og:image): два знімки на тлі ескізу, назва сторінки."""
    from PIL import ImageDraw, ImageFont, ImageFilter
    F = '/home/claude/book/fonts/merged/'
    W, H = 1200, 630
    bg = Image.new('RGB', (W, H), (27, 21, 13))
    g = Image.new('L', (W, H)); d = ImageDraw.Draw(g)
    for r in range(900, 0, -6):
        d.ellipse((960 - r, 120 - r, 960 + r, 120 + r), fill=int(60 * (1 - r / 900)))
    bg = Image.composite(Image.new('RGB', (W, H), (58, 47, 29)), bg, g)
    doc = Image.open(OUT + 'felske.webp').convert('RGB'); doc.thumbnail((560, 560))
    doc = doc.rotate(5, expand=True, fillcolor=(27, 21, 13))
    bg.paste(Image.blend(Image.new('RGB', doc.size, (27, 21, 13)), doc, .38), (640, 60))

    def print_(src, w, rot):
        im = Image.open(OUT + src).convert('RGB'); im.thumbnail((w, 2000))
        card = Image.new('RGB', (im.width + 16, im.height + 16), (242, 233, 212)); card.paste(im, (8, 8))
        sh = Image.new('RGBA', (card.width + 60, card.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle((30, 40, card.width + 30, card.height + 40), fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.paste(card, (30, 30))
        return sh.rotate(rot, expand=True, resample=Image.BICUBIC)
    p2 = print_('syhal-1941.webp', 230, -3.5); bg.paste(p2, (900, 40), p2)
    p1 = print_('huala-1941-det.webp', 300, 3); bg.paste(p1, (640, 200), p1)
    d = ImageDraw.Draw(bg)
    d.text((70, 120), 'Дубровиця, 1941–1944', font=ImageFont.truetype(F + 'PTSansNarrow-700.ttf', 30), fill=(212, 178, 90))
    big = ImageFont.truetype(F + 'Literata-400-normal.ttf', 78)
    d.text((66, 170), 'Голокост', font=big, fill=(244, 233, 200)); d.text((66, 260), 'у Дубровиці', font=big, fill=(244, 233, 200))
    d.text((70, 385), '26 серпня 1942 року', font=ImageFont.truetype(F + 'Literata-400-normal.ttf', 34), fill=(212, 178, 90))
    small = ImageFont.truetype(F + 'PTSansNarrow-400.ttf', 26)
    d.text((70, 455), 'Книга пам\'яті «Сефер Домбровіца» (1964)', font=small, fill=(220, 208, 178))
    d.text((70, 490), 'і західнонімецька слідча справа (1963–1976)', font=small, fill=(220, 208, 178))
    d.text((70, 560), 'dubrovytsia.site', font=ImageFont.truetype(F + 'PTSansNarrow-400.ttf', 22), fill=(160, 145, 110))
    bg.save(OUT + 'og.jpg', quality=86)


if __name__ == '__main__':
    import json
    s = build()
    json.dump({k: {'full': v[0], 'thumb': v[1]} for k, v in s.items()}, open(OUT + 'sizes.json', 'w'), indent=0)
    for k, v in s.items(): print(k, v)
    og()
