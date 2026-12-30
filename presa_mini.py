"""Мініатюри вирізок для списку «Преси»: presa-img/x.webp -> presa-img/mini/x.webp (верх сторінки, 360 px)."""
import glob, os
from PIL import Image

W = 360
def main():
    os.makedirs('presa-img/mini', exist_ok=True)
    n = 0
    for f in glob.glob('presa-img/*'):
        if not os.path.isfile(f) or not f.lower().endswith(('.webp', '.jpg', '.jpeg', '.png')):
            continue
        out = 'presa-img/mini/' + os.path.splitext(os.path.basename(f))[0] + '.webp'
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(f):
            continue
        im = Image.open(f).convert('RGB')
        im = im.crop((0, 0, im.width, min(im.height, int(im.width * 1.7))))
        if im.width > W:
            im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
        im.save(out, 'WEBP', quality=62, method=6)
        n += 1
    print('мініатюр створено:', n)

if __name__ == '__main__':
    main()
