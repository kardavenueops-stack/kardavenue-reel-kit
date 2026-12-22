import sys, numpy as np, cv2
sys.argv = ['x']
import v33_worlds as V
from v33_worlds import *
from worlds_ctr import put_c
def logo(c):
    lg = rgba('07_kard_logo.png'); lg = cv2.resize(lg, (370, int(lg.shape[0] * 370 / lg.shape[1])), interpolation=cv2.INTER_AREA)
    return put_rgba(c, lg, 540, 163)
def lines(c, specs):
    ts = [text_rgba(s, size, fill=f, track=tr) for s, size, f, tr, y in specs]
    sc = min(1., min(960 / t.shape[1] for t in ts[1:]))   # both title lines share one scale
    for (s, size, f, tr, y), t in zip(specs, ts):
        if t is not ts[0] and sc < 1: t = cv2.resize(t, (int(t.shape[1] * sc), int(t.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        sh = t.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14); c = put_c(c, sh, 540, y + 8, .95)
        c = put_c(c, t, 540, y)
    return c
t = 1.3
bg = rgba('stadium_bg.jpg')[..., :3].copy()
c = cv2.GaussianBlur(bg, (0, 0), 9) * .42
c = screen(c, np.exp(-((gx - CX) ** 2 / 560 ** 2 + (gy - 845) ** 2 / 700 ** 2))[..., None] * np.array([.25, .6, .9], np.float32) * .55)
c = rays(c, CX, 505, .3, n=18, col=(.5, .95, 1.), t=t)
for nm, x, y, h, yaw, roll, col, sd in [('wake', 215, 900, 700, .25, -.12, C_WAKE, 51), ('gold', 865, 900, 700, -.25, .12, C_GOLD, 52)]:
    tmp, _ = acard(c.copy(), P[nm], x, y, h, yaw, .02, roll, t=t, col=col, k=.8, seed=sd, size=.8, shadow=.6)
    c = c * .3 + tmp * .7
c = c * .8
c = rocks(c, t, CX, 1265, C_SAR, 1., n=22, seed=5, spread=640, rise=420)
c, q = acard(c, P['sar'], CX, 830, 990, .04, .02, 0, t=t, col=C_SAR, k=1.0, seed=81, size=1.05, shadow=.7)
c = sparks(c, t, CX, 865, 1000, 1100, C_SAR, .9, n=70, seed=12, speed=160)
c = c * (1 - .93 * np.clip((gy - 1255) / 180, 0, 1)[..., None])
c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
c = vignette(np.clip(c, 0, 1), .45)
c = lines(c, [('TOP 5 KARTU · POKÉMON TCG', 46, (255, 216, 77), 3, 1373),
              ('PALING DICARI', 140, (250, 250, 250), 0, 1462),
              ('DI AURA SEEKER!', 140, (250, 250, 250), 0, 1556)])
c = logo(c)
cv2.imwrite('out/cover_v2.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
