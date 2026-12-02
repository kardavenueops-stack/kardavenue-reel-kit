"""Video 20 cover v2: card-focused layout + the six artists. New background: a stage portal - concentric teal/gold halo
rings and radial light streaks behind the hero, halftone dots fading in from the edges, sparkles (no card wall)."""
import math, numpy as np, cv2
from PIL import Image
from worlds import W, H, gx, gy, rgba, over, screen, card3d, text_rgba, put_rgba, vignette
import glow_worlds as G
CY = 795
# background: one card full screen, blurred, under a black gradient
art = rgba('n1_lucario.png', int(H / .88 * 1.04))                # tall enough that the screen starts below the name bar
ah, aw = art.shape[:2]; y0 = int(ah * .115); x0 = (aw - W) // 2
crop = art[y0:y0 + H, x0:x0 + W, :3]; assert crop.shape[:2] == (H, W)
c = cv2.GaussianBlur(crop, (0, 0), 8.4) * .55
grad = np.clip(1 - np.abs(gy - CY) / 1050, 0, 1) ** .8                     # dark top and bottom, a little light in the middle
c = c * (.25 + .75 * grad[..., None])
c = c * (1 - .85 * np.clip((gy - 1250) / 380, 0, 1))[..., None]           # black gradient under the title block
c = c * (1 - .55 * np.clip((360 - gy) / 360, 0, 1))[..., None]            # and behind the logo
c = vignette(c, .7)
# cards behind: a symmetric fan of five NOW cards (a hand of cards) opening behind him
FAN = [('g3.png', -1), ('n1_lucario.png', 0), ('n6_greninja.png', 1)]
PX, PY, R = 540, 1700, 940
for img, k in sorted(FAN, key=lambda f: -abs(f[1])):
    th = math.radians(16 * k)
    x, y = PX + R * math.sin(th), PY - R * math.cos(th)
    c, _ = card3d(c, img, x, y + (40 if k == 0 else 0), 1010 if k == 0 else 820, -.10 * k, .03, th, thick=8, shadow=.75, glow=(.40, .64, .68) if k == 0 else (.32, .50, .56), sweep=.45 if k == 0 else None)
# Tetsuo Hara, full body cut-out, front and centre, fading into the dark at the bottom
hp = rgba('hara_cut.png', 1300).copy(); hh, hw = hp.shape[:2]
fade = np.clip((1450 - (300 + np.arange(hh))) / 260, 0, 1)[:, None] ** 1.2
sh = hp.copy(); sh[..., :3] = 0
c = put_rgba(c, cv2.GaussianBlur(sh, (0, 0), 26), 540 + 30, 300 + hh / 2 + 30, .85)
glw = hp.copy(); glw[..., :3] = np.array([.30, .55, .58], np.float32)
c = put_rgba(c, hp, 540, 300 + hh / 2, 1)
c = c * (1 - np.clip((gy - 1280) / 300, 0, 1) ** 1.1)[..., None]      # black gradient from the bottom (he stays solid; it hides the photo's lower edge)
# two more artists as big stickers, card-sized presence
for key, nm, x, y, tl in [('a1', 'REND', 170, 1175, -7), ('a6', 'SUSUMU MAEYA', 910, 1175, 7)]:
    c = G.chip(c, key, x, y, 300, 1.0, tl, None, 0)
    c = put_rgba(c, text_rgba(nm, 26, track=3), x, y + 190, .95)
c = put_rgba(c, text_rgba('TETSUO HARA', 30, track=4), 540, 1385, .95)
kick = text_rgba('GLOW UP ILUSTRATOR · POKÉMON TCG', 28, fill=(255, 216, 74), track=4)
c = put_rgba(c, kick, W / 2 + 12, 1500, 1)
for line, y in [('DEBUT VS NOW!', 1590)]:
    t = text_rgba(line, 116); s = t.copy(); s[..., :3] = 0
    c = put_rgba(c, cv2.GaussianBlur(s, (0, 0), 12), W / 2 + 25, y + 6, .8); c = put_rgba(c, t, W / 2 + 25, y, 1)
logo = rgba('07_kard_logo.png'); sc = 300 / logo.shape[1]
c = put_rgba(c, logo, W / 2, 110, 1, scale=sc)
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save('cover_v6.png'); print('ok')
