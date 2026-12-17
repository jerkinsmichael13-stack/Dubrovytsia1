"""contact sheet: v7_sheet.py out.jpg cols img1 img2 ... (labels = file names)"""
import sys
from PIL import Image, ImageDraw
out, cols, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert('RGB') for f in fs]
w = max(i.width for i in ims); h = max(i.height for i in ims)
rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * (h + 18)), 'white'); d = ImageDraw.Draw(S)
for k, (im, f) in enumerate(zip(ims, fs)):
    x = (k % cols) * w; y = (k // cols) * (h + 18)
    S.paste(im, (x, y + 18)); d.text((x + 4, y + 3), f.split('/')[-1][:60], fill='black')
S.save(out, quality=85)
