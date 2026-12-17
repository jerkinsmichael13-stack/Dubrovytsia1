"""contact sheets of audit squares: python3 v6_sheets.py <dir> <grid.json> <outprefix> [cols rows px] [--only names.txt]"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
d, gj, pre = sys.argv[1], sys.argv[2], sys.argv[3]
cols, rows, px = (int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 and sys.argv[4].isdigit() else (4, 3, 400)
G = json.load(open(gj))
if '--only' in sys.argv: keep = set(open(sys.argv[sys.argv.index('--only') + 1]).read().split()); G = [g for g in G if g['name'] in keep]
G.sort(key=lambda g: (g['row'], g['col']))
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
except Exception: font = ImageFont.load_default()
n = cols * rows; k = 0
for s in range(0, len(G), n):
    sh = Image.new('RGB', (cols * px, rows * px), 'white'); dr = ImageDraw.Draw(sh)
    for i, g in enumerate(G[s:s + n]):
        im = Image.open(os.path.join(d, g['name'] + '.png')).convert('RGB')
        w, h = im.size; c = 404 if w >= 480 else w   # central 150 m square at z18
        im = im.crop(((w - c) // 2 - 20, (h - c) // 2 - 20, (w + c) // 2 + 20, (h + c) // 2 + 20)).resize((px - 4, px - 4))
        x, y = (i % cols) * px, (i // cols) * px; sh.paste(im, (x + 2, y + 2))
        dr.rectangle([x + 4, y + 4, x + 84, y + 32], fill='black'); dr.text((x + 8, y + 6), g['name'], fill='yellow', font=font)
    sh.save(f'{pre}_{k:02d}.jpg', quality=82); k += 1
print(k)
