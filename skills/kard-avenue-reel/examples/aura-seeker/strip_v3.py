import sys, json
want = json.loads(sys.argv[1]); out = sys.argv[2]
sys.argv = ['kard_reel.py', 'reel.json', 'x']
import kard_reel as K
K.load('reel.json')
from PIL import Image, ImageDraw, ImageFont
c = K.CFG; st = []; t0 = 0
for s in c['scenes']: st.append(t0); t0 += s['dur']
tiles = []
for shot, lt in want:
    t = st[shot - 1] + round(lt * 30) / 30
    tiles.append((shot, lt, K.frame(t).convert('RGB').resize((360, 640))))
cols = 6; rows = (len(tiles) + cols - 1) // cols
sh = Image.new('RGB', (cols * 366, rows * 676), (10, 10, 10)); d = ImageDraw.Draw(sh); f = ImageFont.truetype('fonts/Telegraf-UltraBold.otf', 24)
for j, (i, lt, im) in enumerate(tiles):
    x, y = (j % cols) * 366 + 3, (j // cols) * 676
    sh.paste(im, (x, y + 34)); d.text((x + 4, y + 4), f'shot {i}  +{lt:.2f}s', fill=(250, 250, 250), font=f)
sh.save(out, quality=86); print(sh.size)
