"""cover_v19.py - Video 19 cover in the approved card-focused layout (Video 13): hero card straight in the centre, two cards
mirrored ±8° behind running off the edges, blurred 3D card wall lit by a glow from the hero's colours, rays, bokeh,
yellow kicker + two-line white title, logo top centre."""
import math, numpy as np, cv2
from PIL import Image
from worlds import W, H, gx, gy, rgba, over, screen, card3d, text_rgba, put_rgba, quad_warp, corners3d, vignette

# background: the ice / fire split-screen clip (episode 1114), top = Aokiji's ice side, bottom = Akainu's fire side
import os, sys
sys.path.insert(0, '.'); from op16_worlds import _crop
fr = cv2.cvtColor(cv2.imread('clip2fr/c_icefire_cl/f_0075.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
fh, fw = fr.shape[:2]; HH = (H - 6) // 2
c = np.zeros((H, W, 3), np.float32)
c[:HH] = _crop(fr, fw * .2, fh * .5, fh * .62, W, HH)
c[HH + 6:HH + 6 + HH] = _crop(fr, fw * .84, fh * .66, fh * .58, W, HH)
c[HH:HH + 6] = .9
c = np.clip(c, 0, 1)
c = cv2.GaussianBlur(c, (0, 0), 2) * .9
c[:HH] = c[:HH] * np.array([.85, .95, 1.15], np.float32)      # push the ice half bluer                                  # soft + dimmed so the cards lead
glow = np.exp(-(((gx - W / 2) / 520) ** 2 + ((gy - H * .44) / 700) ** 2))[..., None]
c = screen(c, glow * np.array([.2, .4, .68], np.float32), .35)
# edge shadow closing in
c = vignette(c, .55)
# side cards, mirrored ±8°, then the hero
for img, x, roll, yaw in [('sakazuki_manga.png', 150, -math.radians(8), .22), ('teach_l.png', 930, math.radians(8), -.22)]:
    c, _ = card3d(c, img, x, 890, 980, yaw, .03, roll, thick=10, shadow=.8, glow=(.28, .24, .30))
c, _ = card3d(c, 'kuzan_manga.png', 540, 870, 1040, 0, .02, 0, thick=12, shadow=.85, sweep=.45, glow=(.22, .4, .62))
# bottom fade for the title block
c = c * (1 - .5 * np.clip((gy - 1340) / 260, 0, 1))[..., None]
kick = text_rgba('ONE PIECE CARD GAME · OP-16 THE TIME OF BATTLE', 26, fill=(255, 216, 74), track=4)
c = put_rgba(c, kick, W / 2, 1462, 1)
for line, y in [('AOKIJI vs AKAINU!', 1548)]:
    fs = 120
    while text_rgba(line, fs).shape[1] > 960: fs -= 4
    t = text_rgba(line, fs); s = t.copy(); s[..., :3] = 0
    c = put_rgba(c, cv2.GaussianBlur(s, (0, 0), 12), W / 2, y + 6, .8); c = put_rgba(c, t, W / 2, y, 1)
logo = rgba('07_kard_logo.png'); sc = 300 / logo.shape[1]
c = put_rgba(c, logo, W / 2, 110, 1, scale=sc)
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save('cover_reel2.png')
print('cover_reel2.png')
