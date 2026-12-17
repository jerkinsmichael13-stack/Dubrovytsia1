"""side-by-side v5 | v6 images with captions: python3 v6_pairs.py <dir v5> <dir v6> <out dir> [crop_h]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
a, b, o = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(o, exist_ok=True)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
for n in sorted(os.listdir(b)):
    if not n.endswith('.png'): continue
    A = Image.open(os.path.join(a, n)).convert('RGB'); B = Image.open(os.path.join(b, n)).convert('RGB')
    h = min(A.size[1], B.size[1])
    # drop the empty page strip below the map
    def maph(im):
        px = im.load(); w, hh = im.size
        for y in range(hh - 1, 0, -1):
            if px[w // 2, y] != (248, 245, 240) and px[w // 2, y] != (249, 246, 241): return y + 1
        return hh
    h = min(maph(A), maph(B))
    A = A.crop((0, 0, A.size[0], h)); B = B.crop((0, 0, B.size[0], h))
    C = Image.new('RGB', (A.size[0] + B.size[0] + 12, h + 34), (40, 32, 22)); C.paste(A, (0, 34)); C.paste(B, (A.size[0] + 12, 34))
    d = ImageDraw.Draw(C); d.text((10, 6), 'v5 (було)', fill=(240, 220, 160), font=f); d.text((A.size[0] + 22, 6), 'v6 (стало)', fill=(240, 220, 160), font=f)
    C.save(os.path.join(o, n.replace('.png', '_v5_v6.jpg')), quality=86)
print('ok')
