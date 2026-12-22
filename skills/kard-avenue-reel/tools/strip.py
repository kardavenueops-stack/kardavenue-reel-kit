"""Stills strip for approval: one key frame per shot, in order, numbered with its time.
Run from work/ (next to kard_reel.py, fonts/ and the config):
    python3 strip.py reel.json stills_v1.jpg [cols]
Uses each scene's last `keys` time (or its midpoint). Post the JPG before any full render."""
import sys
cfg = sys.argv[1] if len(sys.argv) > 1 else 'reel.json'
out = sys.argv[2] if len(sys.argv) > 2 else 'stills.jpg'
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 10
sys.argv = ['kard_reel.py', cfg, 'x']
import kard_reel as K
from PIL import Image, ImageDraw, ImageFont
K.load(cfg)
c = K.CFG; t0 = 0; tiles = []
for i, s in enumerate(c['scenes']):
    k = s['keys'][-1][0] if s.get('keys') else s['dur'] * .5
    if s['type'] == 'end_card': k = 1.2
    t = t0 + min(k, s['dur'] - .05)
    tiles.append((i + 1, t, K.frame(t).convert('RGB').resize((300, 533))))
    t0 += s['dur']
rows = (len(tiles) + cols - 1) // cols
sh = Image.new('RGB', (cols * 306, rows * 568), (10, 10, 10)); d = ImageDraw.Draw(sh)
f = ImageFont.truetype('fonts/Telegraf-UltraBold.otf', 22)
for j, (i, t, im) in enumerate(tiles):
    x, y = (j % cols) * 306 + 3, (j // cols) * 568
    sh.paste(im, (x, y + 32)); d.text((x + 4, y + 4), f'{i}  {t:.1f}s', fill=(250, 250, 250), font=f)
sh.save(out, quality=86); print(out, sh.size)
