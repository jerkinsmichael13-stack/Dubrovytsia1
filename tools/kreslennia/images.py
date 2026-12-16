#!/usr/bin/env python3
"""Готує зображення для kreslennia.html з TIFF-сканів ДАВО.

Запуск:  python3 tools/kreslennia/images.py [/шлях/до/тек/зі/сканами]
Тека за замовчуванням: /mnt/user-data/uploads (у ній підтеки F46_6-2312 тощо).
Список сканів і розмірів береться з data.json (поле scans: file, kind).
Креслення й мапи — довша сторона до 3000 px, текстові аркуші — до 2000, обкладинки — до 1400; webp, якість 78.
Мініатюри — kreslennia-img/th/, довша сторона 360 px; ще cover.webp (обкладинка) і preview.jpg (og:image). TIFF у репозиторій не додаються.
"""
import json, os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads'
OUT = os.path.join(ROOT, 'kreslennia-img')
LONG = {'drawing': 3000, 'text': 2000, 'cover': 1400}
os.makedirs(os.path.join(OUT, 'th'), exist_ok=True)

def fit(im, n):
    w, h = im.size
    k = n / max(w, h)
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS) if k < 1 else im

data = json.load(open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
tot = 0
for d in data['docs']:
    for s in d['scans']:
        src = os.path.join(SRC, d['folder'], 'image%05d.tif' % s['n'])
        name = '%s-%02d.webp' % (d['id'], s['n'])
        out, th = os.path.join(OUT, name), os.path.join(OUT, 'th', name)
        if os.path.exists(out) and os.path.exists(th) and '--force' not in sys.argv:
            tot += os.path.getsize(out) + os.path.getsize(th); continue
        im = Image.open(src).convert('RGB')
        fit(im, LONG[s['kind']]).save(out, 'WEBP', quality=78, method=6)
        fit(im, 360).save(th, 'WEBP', quality=72, method=6)
        tot += os.path.getsize(out) + os.path.getsize(th)
        print(name, os.path.getsize(out) // 1024, 'KB')
# прев'ю для соцмереж (og:image)
pv = data.get('preview')
if pv:
    d = next(x for x in data['docs'] if x['id'] == pv['doc'])
    im = Image.open(os.path.join(SRC, d['folder'], 'image%05d.tif' % pv['n'])).convert('RGB')
    W, H = im.size; x0, y0, x1, y1 = pv['box']
    im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    im = im.resize((1200, round(1200 * im.height / im.width)), Image.LANCZOS)
    if im.height > 630: t = (im.height - 630) // 2; im = im.crop((0, t, 1200, t + 630))
    im.save(os.path.join(OUT, 'preview.jpg'), quality=82)
# обкладинка сторінки (менша копія одного креслення)
cv = data.get('cover')
if cv:
    d = next(x for x in data['docs'] if x['id'] == cv['doc'])
    im = Image.open(os.path.join(SRC, d['folder'], 'image%05d.tif' % cv['n'])).convert('RGB')
    fit(im, cv.get('long', 1100)).save(os.path.join(OUT, 'cover.webp'), 'WEBP', quality=76, method=6)
print('total MB', round(tot / 1e6, 2))
