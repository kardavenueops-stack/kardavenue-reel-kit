"""cover_alt.py - two alternative covers for Video 25: A detective magnifier, B split screen."""
import sys, math
sys.path.insert(0, '/home/claude/v25/work')
import numpy as np, cv2
from worlds import W, H, gx, gy, rgba, card3d, text_rgba, put_rgba, screen, vignette, grain, lerp, bg_noir
import cf_worlds as C

def logo(c):
    lg = rgba('07_kard_logo.png'); s = 370 / lg.shape[1]; lg = cv2.resize(lg, (370, int(lg.shape[0] * s)), interpolation=cv2.INTER_AREA)
    return put_rgba(c, lg, 540, 150)

def title(c, kick, ttl, yk, yt, size=124):
    k = text_rgba(kick, 36, fill=(255, 216, 77), track=8)
    sh = k.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 10); c = put_rgba(c, sh, 540, yk + 5, .9); c = put_rgba(c, k, 540, yk)
    t1 = text_rgba(ttl, size, track=2)
    if t1.shape[1] > 1000: t1 = cv2.resize(t1, (1000, int(t1.shape[0] * 1000 / t1.shape[1])), interpolation=cv2.INTER_AREA)
    sh = t1.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 16); c = put_rgba(c, sh, 540, yt + 10, .95)
    return put_rgba(c, t1, 540, yt)

def save(c, name):
    cv2.imwrite(name, cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])

# ---------- A: detective magnifier over the fake Jolteon
c = C._swarm_bg(0).copy(); c = C.swarm_layer(c, 2.4, n=230, seed=4); c = cv2.GaussianBlur(c, (0, 0), 3.5) * .62
c = screen(c, np.exp(-((gx - 540) / 560) ** 2 - ((gy - 800) / 620) ** 2)[..., None] * np.array([.16, .18, .26], np.float32))
pr, bh = C._print_img('jol_c.png', 1020)
c, q = card3d(c, None, 540, 865, pr.shape[0], -.14, .10, -.06, img=pr, thick=3, shadow=.85, sweep=.3)
src, _ = C._src('jol_c.png'); sh_, sw_ = src.shape[:2]; ph, pw = pr.shape[:2]
inner = np.float32([[bh, bh], [pw - bh, bh], [pw - bh, ph - bh], [bh, ph - bh]])
Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw_, 0], [sw_, sh_], [0, sh_]]),
                                 cv2.perspectiveTransform(inner[None], cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), q.astype(np.float32)))[0])
pt = cv2.perspectiveTransform(np.float32([[[474, 150]]]), Hm)[0, 0]; sc = np.linalg.norm(cv2.perspectiveTransform(np.float32([[[574, 150]]]), Hm)[0, 0] - pt) / 100
# red scan line across the print
ys = 1155; ln = np.exp(-((gy - ys) / 4) ** 2) + .4 * np.exp(-((gy - ys) / 46) ** 2) * (gy > ys)
inside = (gx > q[:, 0].min()) & (gx < q[:, 0].max()); a = ln * inside * .9
c = c * (1 - a[..., None] * .3) + np.array(C.RED, np.float32) * a[..., None]
c = C.put_stamp(c, 'FAKE', 250, 1255, 1, 0, rot=-12, size=96, col=C.RED, seed=4)
c = C._loupe(c, src, sc, 800, 475, 474, 150, 185, 2.4, 1.)
c = vignette(c, .5); c = c * (1 - .85 * np.clip((gy - 1405) / 240, 0, 1)[..., None])
c = title(c, '5 CARA CEK KARTU PALSU', 'KARTUMU ASLI?', 1475, 1553)
c = logo(grain(c, 0, .012)); save(c, '/home/claude/v25/work/cover_A.jpg')

# ---------- B: split screen fake / real Jirachi with twin magnifiers, title on the divider
src, _ = C._src('jir_c.png'); k = W / 560
c = np.zeros((H, W, 3), np.float32)
for top, bot, fy, (sx, sy) in ((0, 900, 520, (420, 478)), (1020, H, 1400, (1162, 470))):
    M = np.float32([[k, 0, W / 2 - k * sx], [0, k, fy - k * sy]])
    v = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 12, 13)).astype(np.float32) / 255
    band = ((gy >= top) & (gy < bot)).astype(np.float32)[..., None]; c = c * (1 - band) + v * band
    c = C._loupe(c, src, k, W / 2, fy, sx, sy, 210, 2.0, 1.)
c = C.chip(c, 'FAKE', 120, 300, 1, 'fake', 40); c = C.chip(c, 'REAL', 120, 1090, 1, 'real', 40)
mid = np.exp(-((gy - 960) / 70) ** 6)[..., None]; c = c * (1 - .95 * mid)
c = c * (1 - .5 * np.clip((330 - gy) / 330, 0, 1)[..., None]) * (1 - .55 * np.clip((gy - 1600) / 320, 0, 1)[..., None])
c = vignette(c, .45)
c = title(c, '5 CARA CEK KARTU PALSU', 'KARTUMU ASLI?', 915, 1000, size=112)
c = logo(grain(c, 0, .012)); save(c, '/home/claude/v25/work/cover_B.jpg')
print('ok')
