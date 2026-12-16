"""cover_v26.py - Video 26 cover (card-focused Video 13 layout): box hero straight and bigger, dock + console back mirrored
±8° behind running off the edges, glowing dot-matrix Asia map background (new for this cover), yellow kicker + 2-line title."""
import numpy as np, cv2
from PIL import Image
from worlds import W, H, card3d, rgba, text_rgba, put_rgba, screen, vignette, gx, gy
import ns2_worlds as N2

c = np.zeros((H, W, 3), np.float32) + .035
# background: dot map of Asia, blurred a little, lit from the centre in the box's yellow
D = N2._dots(); cm = (114, 6, 21)
m = np.zeros((H, W), np.float32)
for lo, la in D:
    x, y = 760 + (lo - cm[0]) * cm[2], 560 - (la - cm[1]) * cm[2]
    if -10 < x < W + 10 and -10 < y < H + 10: cv2.circle(m, (int(x), int(y)), 3, 1., -1, cv2.LINE_AA)
m = cv2.GaussianBlur(m, (0, 0), 1.6)
glow = np.exp(-(((gx - 540) / 560) ** 2 + ((gy - 760) / 640) ** 2))
c = screen(c, np.dstack([m * (.10 + .30 * glow)] * 3))
c = screen(c, glow[..., None] * np.array([.30, .22, .04], np.float32) * .55)
# rays
ang = np.arctan2(gy - 380, gx - 540); rays = (np.sin(ang * 22) * .5 + .5) ** 6 * np.exp(-((gy - 700) / 900) ** 2)
c = screen(c, np.dstack([rays * .05] * 3))
# hero: the box behind, the Switch (console in its Pikachu & Eevee dock) in front, centred
hh = 640
c, _ = card3d(c, None, 540, 650, hh, 0., 0., 0., img=rgba('sw_box_x4.png', hh), thick=0, shadow=.9, glow=(.35, .28, .06), sweep=.35)
# two cards: in front of the box, behind the Switch (Pikachu left, Eevee right), mirrored ±8°
for img, x, rot, yaw in (('c_batik_101.png', 180, -8, .22), ('c_eevee_class.png', 900, 8, -.22)):
    c, _ = card3d(c, None, x, 790, 470, yaw, .03, np.radians(rot), img=rgba(img, 470), thick=10, shadow=.85, glow=(.28, .22, .05), sweep=.3)
dh = 440
im = rgba('sw_dock_x4.png', dh).copy(); im[..., :3] = np.clip((im[..., :3] - .5) * 1.06 + .52, 0, 1)
c, _ = card3d(c, None, 540, 1050, dh, 0., 0., 0., img=im, thick=0, shadow=.95, glow=(.3, .24, .05))
# bottom fade for the text block
fade = np.clip((gy - 1290) / 140, 0, 1)[..., None]
c = c * (1 - .88 * fade)
c = vignette(c, .55)
# logo (same size and place as the FOLLOW US! poster)
lg = np.asarray(Image.open('assets/07_kard_logo.png').convert('RGBA').resize((370, int(Image.open('assets/07_kard_logo.png').height * 370 / Image.open('assets/07_kard_logo.png').width)), Image.LANCZOS)).astype(np.float32) / 255
c = put_rgba(c, lg, 540, 150 + lg.shape[0] / 2)
# kicker + title (tight two lines, centred block)
k = text_rgba('SWITCH PIKACHU & EEVEE · 10.12.2026', 34, fill=(255, 205, 40), track=6)
t1 = text_rgba('RESMI MASUK', 132); t2 = text_rgba('INDONESIA!', 132)
s = min(1., 980 / max(t1.shape[1], t2.shape[1]))
y0 = 1350
for im, y, sc in ((k, y0, 1.), (t1, y0 + 104, s), (t2, y0 + 104 + int(106 * s), s)):
    sh = im.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * .8
    c = put_rgba(c, sh, 540, y + 8, 1., sc); c = put_rgba(c, im, 540, y, 1., sc)
out = (np.clip(c, 0, 1) * 255).astype(np.uint8)
cv2.imwrite('Video26_cover.png', cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
print('ok')
