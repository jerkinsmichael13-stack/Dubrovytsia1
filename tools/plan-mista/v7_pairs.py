"""before|after pairs. usage: v7_pairs.py views.json outdir [render flags...]  (renders f84bd91 worktree and audit2 worktree)"""
import sys, os, json, subprocess, glob
from PIL import Image, ImageDraw, ImageFont
vf, outd = sys.argv[1], sys.argv[2]; flags = sys.argv[3:]
os.makedirs(outd, exist_ok=True)
tmpb, tmpa = outd + '/_b', outd + '/_a'
R = '/home/claude/plan-mista/scripts/v7_render.py'
subprocess.run(['python3', R, '/home/claude/wt-base', os.environ.get('PB','8831'), vf, tmpb] + flags, stdout=subprocess.DEVNULL)
subprocess.run(['python3', R, '/home/claude/wt-audit2', os.environ.get('PA','8832'), vf, tmpa] + flags, stdout=subprocess.DEVNULL)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
for v in json.load(open(vf)):
    n = v['name']; a = Image.open(f'{tmpb}/{n}.png').convert('RGB'); b = Image.open(f'{tmpa}/{n}.png').convert('RGB')
    if '--mobile' not in flags and not v.get('full'):
        hh = min(a.height, 724 if v.get('h', 900) > 724 else a.height); a = a.crop((0, 0, a.width, hh)); b = b.crop((0, 0, b.width, hh))
    sc = 1.0 if a.width <= 900 else 900 / a.width
    if sc < 1: a = a.resize((int(a.width * sc), int(a.height * sc)), Image.LANCZOS); b = b.resize((int(b.width * sc), int(b.height * sc)), Image.LANCZOS)
    S = Image.new('RGB', (a.width * 2 + 12, a.height + 30), 'white'); S.paste(a, (0, 30)); S.paste(b, (a.width + 12, 30))
    d = ImageDraw.Draw(S); d.text((6, 7), 'було: f84bd91 (main)', fill='black', font=F); d.text((a.width + 18, 7), 'стало: plan-mista-audit2', fill='black', font=F)
    if v.get('info'): d.text((a.width - 4 - d.textlength(v['info'], font=F), 7), v['info'], fill='#7a2622', font=F)
    S.save(f'{outd}/{n}.jpg', quality=86)
print('ok', len(json.load(open(vf))))
