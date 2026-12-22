import sys, numpy as np, cv2
sys.argv = ['x']
import v33_worlds as V
from v33_worlds import *
from v33_worlds import _sil_quad
from worlds_ctr import put_c
def logo(c):
    lg = rgba('07_kard_logo.png'); lg = cv2.resize(lg, (370, int(lg.shape[0] * 370 / lg.shape[1])), interpolation=cv2.INTER_AREA)
    return put_rgba(c, lg, 540, 163)
def txt(c, s, size, y, fill=(250, 250, 250), track=2, blur=16):
    t = text_rgba(s, size, fill=fill, track=track)
    if t.shape[1] > 1000: t = cv2.resize(t, (1000, int(t.shape[0] * 1000 / t.shape[1])), interpolation=cv2.INTER_AREA)
    sh = t.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), blur); c = put_c(c, sh, 540, y + 8, .95)
    return put_c(c, t, 540, y)
t = 1.3
c = env(t, col=(.4, .85, 1.), bounce=(CX, 760), bk=.6)
for nm, x, y, h, roll, col, sd in [('wake', 250, 800, 600, -.17, C_WAKE, 51), ('gold', 830, 800, 600, .17, C_GOLD, 52)]:
    c = aura(c, _sil_quad(x, y, h), t, col, .6, seed=sd, size=.7)
    c, _ = card3d(c, P[nm], x, y, h, 0, 0, roll, shadow=.6)
c = c * .62
c = aura(c, _sil_quad(CX, 760, 820), t, C_SAR, 1.1, seed=53)
c, _ = card3d(c, P['sar'], CX, 760, 820, 0, 0, 0, shadow=.7)
c = sparks(c, t, CX, 800, 900, 1000, (.5, .9, 1.), .8, n=50, seed=12, speed=140)
c = c * (1 - .93 * np.clip((gy - 1150) / 220, 0, 1)[..., None])
c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
c = vignette(np.clip(c, 0, 1), .5)
c = txt(c, 'AURA SEEKER · POKÉMON TCG', 50, 1305, fill=(255, 216, 77), track=8, blur=10)
c = txt(c, 'KARTU PALING DICARI', 120, 1425)
c = txt(c, 'DI SET TERBARU!', 120, 1560)
c = logo(c)
cv2.imwrite('cover_v1.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
