"""cover_v27.py - Video 27 cover: Video 13 card-focused layout. McDonald's Pikachu hero straight and higher, Pikachu ex SAR +
151 AR mirrored ±8° behind running off the edges, blurred Pikachu card wall lit warm yellow over a retro grid floor, pixel sparkles."""
import numpy as np, cv2, math
from PIL import Image
import pk_worlds as P
from worlds import W, H, gx, gy, rgba, card3d, screen, vignette, put_rgba, text_rgba, cache
c = P.grid_floor(0.0, hz=1450, speed=0, a=.28)
# blurred card wall, tilted, lit in the hero's yellow
wall = np.zeros((H + 600, W + 900, 4), np.float32); names = list(P.INV) + ['02_sv_001SVP.png', '04_detective_098SVP_hires.png']
k = 0
for r in range(5):
    for q in range(6):
        x = 120 + q * 470 + (r % 2) * 230; y = 160 + r * 640
        wall = P.put4(wall, rgba(names[k % len(names)], 600), x, y); k += 1
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W + 900, 0], [W + 900, H + 600], [0, H + 600]]), np.float32([[-260, -120], [W + 260, -120], [W + 520, H + 80], [-520, H + 80]]))
wl = cv2.warpPerspective(wall, M, (W, H)); wl = cv2.GaussianBlur(wl, (0, 0), 16)
c = c * (1 - wl[..., 3:4] * .9) + wl[..., :3] * wl[..., 3:4] * .30
glow = np.exp(-(((gx - 540) / 620) ** 2 + ((gy - 760) / 720) ** 2))[..., None] * np.array([1., .82, .25], np.float32)
c = screen(c, glow * .38)
rays = np.clip(np.cos((np.arctan2(gy - 600, gx - 540)) * 18) ** 8, 0, 1) * np.exp(-((np.hypot(gx - 540, gy - 600)) / 900) ** 2)
c = screen(c, np.dstack([rays * .10] * 3))
# side cards behind (mirrored ±8°)
for img, x, sgn in (('05_pikachuex_sar_M2a234.png', 150, -1), ('03_151ar_173.png', 930, 1)):
    c, _ = card3d(c, img, x, 830, 860, sgn * .42, 0., math.radians(sgn * 8), thick=12, shadow=.85, glow=(.55, .45, .15))
# hero
c, _ = card3d(c, '01_mcd_020MP.png', 540, 760, 940, 0., 0., 0., thick=14, shadow=.9, sweep=.38)
# pixel sparkles
rng = np.random.default_rng(3); m = np.zeros((H, W), np.float32)
for _ in range(28):
    x, y, s = rng.uniform(40, 1040), rng.uniform(220, 1300), int(rng.choice([4, 8, 8, 12]))
    m[int(y) - s // 2:int(y) + s // 2, int(x) - s * 2:int(x) + s * 2] = 1; m[int(y) - s * 2:int(y) + s * 2, int(x) - s // 2:int(x) + s // 2] = 1
c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 1.2)] * 3), .55)
c = vignette(c, .55)
fade = np.clip((gy - 1150) / 260, 0, 1)[..., None]; c = c * (1 - .7 * fade)
# game strip in the bottom space: pixel ground, five ? blocks, the collector mid-jump
gt = (gy >= 1830).astype(np.float32); tile = ((((gx // 48) + (gy // 48)) % 2) * .05 + .14)
edge = ((gy.astype(np.int32) % 48) < 5) | ((gx.astype(np.int32) % 48) < 5)
c = c * (1 - gt[..., None]) + (tile + edge * .09)[..., None] * gt[..., None]
for i, x in enumerate((330, 450, 570, 690, 810)):
    c = put_rgba(c, P.qblock(7, i == 0), x, 1700, 1.)
c = put_rgba(c, P.hero_sprite(1, 8), 215, 1830 - 56 - 60, 1.)
# kicker + title
def tline(c, txt, y, size, col=(250, 250, 250), track=0):
    tx = text_rgba(txt, size, fill=col, track=track); sh = tx.copy(); sh[..., :3] = 0
    sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * .9
    ys, xs = np.where(tx[..., 3] > .1); dx = W / 2 - (xs.min() + xs.max()) / 2 - (W / 2 - tx.shape[1] / 2)
    c = put_rgba(c, sh, W / 2 + dx, y + 8); return put_rgba(c, tx, W / 2 + dx, y)
c = tline(c, 'DARI TOKYO SAMPAI JAKARTA', 1305, 34, (255, 210, 40), 6)
c = tline(c, 'TOP 5 PIKACHU', 1412, 118)
c = tline(c, 'TAHUN INI!', 1532, 118)
im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
lg = Image.open('assets/07_kard_logo.png').convert('RGBA'); lg = lg.resize((370, int(lg.height * 370 / lg.width)), Image.LANCZOS)
im.alpha_composite(lg, (355, 150))
im.convert('RGB').save('../cover_v27.png'); print('ok')
