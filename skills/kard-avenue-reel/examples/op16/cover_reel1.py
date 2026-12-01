"""cover_v19.py - Video 19 cover in the approved card-focused layout (Video 13): hero card straight in the centre, two cards
mirrored ±8° behind running off the edges, blurred 3D card wall lit by a glow from the hero's colours, rays, bokeh,
yellow kicker + two-line white title, logo top centre."""
import math, numpy as np, cv2
from PIL import Image
from worlds import W, H, gx, gy, rgba, over, screen, card3d, text_rgba, put_rgba, quad_warp, corners3d, vignette

WALL = ['ace_l.png', 'luffy_l.png', 'buggy_l.png', 'newgate.png', 'kuzan_manga.png', 'borsalino_manga.png', 'yamato_l.png', 'sakazuki_manga.png']
c = np.full((H, W, 3), .03, np.float32)
# card wall: big tiles, brick grid, tilted plane
th = 620; tw = int(th * .716); plane = np.zeros((H * 2, W * 2, 4), np.float32); k = 0
for r in range(-1, 6):
    for q in range(-1, 6):
        x = q * (tw + 30) + (r % 2) * (tw // 2) - 200; y = r * (th + 30) - 200
        im = rgba(WALL[k % len(WALL)], th); k += 1
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(plane.shape[1], x + im.shape[1]), min(plane.shape[0], y + im.shape[0])
        if x1 > x0 and y1 > y0: plane[y0:y1, x0:x1] = im[y0 - y:y1 - y, x0 - x:x1 - x]
q = corners3d(plane.shape[1] * .62, plane.shape[0] * .62, W / 2, H * .47, .18, .34, -.08)
wall = quad_warp(plane, q)
wall = cv2.GaussianBlur(wall, (0, 0), 9)
c = over(c, wall, wall[..., 3:4] * .55)
glow = np.exp(-(((gx - W / 2) / 520) ** 2 + ((gy - H * .44) / 700) ** 2))[..., None]
c = screen(c, glow * np.array([.62, .30, .12], np.float32), .55)          # fire orange from Ace's card
ang = np.arctan2(gy - H * .30, gx - W / 2)
rays = (np.sin(ang * 22) > .6).astype(np.float32) * np.clip(1 - np.hypot(gx - W / 2, gy - H * .3) / 1300, 0, 1)
c = screen(c, np.dstack([cv2.GaussianBlur(rays, (0, 0), 6) * .10] * 3))
rng = np.random.default_rng(7); bk = np.zeros((H, W), np.float32)
for i in range(26):
    cv2.circle(bk, (int(rng.uniform(0, W)), int(rng.uniform(0, H * .85))), int(rng.uniform(8, 34)), rng.uniform(.25, .7), -1)
c = screen(c, np.dstack([cv2.GaussianBlur(bk, (0, 0), 7)] * 3), .5)
sp = np.zeros((H, W), np.float32)
for i in range(40): cv2.circle(sp, (int(rng.uniform(0, W)), int(rng.uniform(150, H * .8))), 2, 1., -1)
c = screen(c, np.dstack([cv2.GaussianBlur(sp, (0, 0), 1.2)] * 3), .7)
# edge shadow closing in
c = vignette(c, .8)
# side cards, mirrored ±8°, then the hero
for img, x, roll, yaw in [('sakazuki_manga.png', 150, -math.radians(8), .22), ('luffy_l.png', 930, math.radians(8), -.22)]:
    c, _ = card3d(c, img, x, 840, 980, yaw, .03, roll, thick=10, shadow=.8, glow=(.28, .24, .30))
c, _ = card3d(c, 'ace_l.png', 540, 820, 1040, 0, .02, 0, thick=12, shadow=.85, sweep=.45, glow=(.55, .26, .10))
# bottom fade for the title block
c = c * (1 - .75 * np.clip((gy - 1290) / 260, 0, 1))[..., None]
kick = text_rgba('ONE PIECE CARD GAME · OP-16 THE TIME OF BATTLE', 26, fill=(255, 216, 74), track=4)
c = put_rgba(c, kick, W / 2, 1418, 1)
for line, y in [('ACE vs AKAINU!', 1530)]:
    fs = 120
    while text_rgba(line, fs).shape[1] > 960: fs -= 4
    t = text_rgba(line, fs); s = t.copy(); s[..., :3] = 0
    c = put_rgba(c, cv2.GaussianBlur(s, (0, 0), 12), W / 2, y + 6, .8); c = put_rgba(c, t, W / 2, y, 1)
logo = rgba('07_kard_logo.png'); sc = 300 / logo.shape[1]
c = put_rgba(c, logo, W / 2, 110, 1, scale=sc)
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save('cover_reel1.png')
print('cover_reel1.png')
