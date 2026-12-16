"""Video 31 cover: hero Pikachu DP16 (silver snowflake) straight + Bidoof / Glaceon mirrored +-8 deg with glow,
blurred 3D advent-calendar background with gold fairy lights, gold kicker + two-line title."""
import numpy as np, cv2, math
import salju_worlds as SW
from salju_worlds import (W, H, CX, Cam, draw_board, card3d, rgba, over, put_rgba, text_rgba, trim, screen, vignette, grain, bg_snow, snowfall, GOLD, RIBBON, gx, gy, sparkle)
C08 = ['c02.png', 'c03.png', 'c04.png', 'c05.png', 'c06.png', 'c09.png', 'c10.png', 'c11.png', 'c07.png', 'c01.png']
c = bg_snow(1.0, seed=3, moon=(540, 700), haze=.7, amt=.4, near=False) * .8
cam = Cam(600, 800, 1500, .30, .22, .03)
opens = {i: math.radians(104) for i in range(1, 24)}; cards = {i: C08[(i - 1) % len(C08)] for i in range(1, 24)}
c = draw_board(c, cam, opens, cards, 1., 1.3, 1.4)
c = cv2.GaussianBlur(c, (0, 0), 9) * .62
c = screen(c, np.exp(-(((gx - CX) / 520) ** 2 + ((gy - 820) / 520) ** 2))[..., None] * .42 * np.array(GOLD, np.float32))
g = np.clip((gy - 1010) / 600, 0, 1)[..., None]; c = c * (1 - .85 * g)          # black gradient for the title
c = c * (1 - .55 * np.clip((180 - np.minimum(gx, W - gx)) / 180, 0, 1)[..., None])   # dark side edges
for nm, x, rl in (('c01.png', 225, -8), ('c07.png', 855, 8)):
    c, fr = card3d(c, nm, x, 860, 760, .12 if x < CX else -.12, .03, math.radians(rl), t=0, thick=7, shadow=.6, glow=(.42, .38, .30))
c, fr = card3d(c, 'c08.png', CX, 790, 900, 0, 0, 0, t=0, thick=9, shadow=.75)
sx, sy = SW.card_point(fr, .85, .45); c = sparkle(c, sx, sy, 1., r=120)
c = snowfall(c, 2.0, seed=8, amt=.5)
def put_text(c, txt, size, y, col, track):
    tx = trim(text_rgba(txt, size, fill=col, track=track)); sh = tx.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 10) * .8
    c = put_rgba(c, sh, CX + 3, y + 6, 1.); return put_rgba(c, tx, CX, y, 1.)
c = put_text(c, 'SNOWFLAKE STAMP · 2008-2026', 34, 1315, (255, 205, 125), 9)
LINES = ['TAHUN INI GA ADA', 'KARTU POKÉMON', 'NATAL?']
sz = 118
while max(trim(text_rgba(x, sz, track=2)).shape[1] for x in LINES) > 980: sz -= 2
lh = int(sz * .98)
for i, ln in enumerate(LINES): c = put_text(c, ln, sz, 1405 + i * lh, (250, 250, 250), 2)
print('size', sz)
logo = rgba('07_kard_logo.png'); lw = 370; logo = cv2.resize(logo, (lw, int(logo.shape[0] * lw / logo.shape[1])), interpolation=cv2.INTER_AREA)
c = put_rgba(c, logo, CX, 150, 1.)
c = grain(vignette(c, .45), 0)
cv2.imwrite('out/Video31_Kepingan_Salju_cover.png', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
