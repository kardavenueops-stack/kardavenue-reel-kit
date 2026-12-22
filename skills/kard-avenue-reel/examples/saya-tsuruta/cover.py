import numpy as np, cv2
from worlds import W, H, gx, gy, rgba, card3d, text_rgba, put_rgba, screen, vignette, grain, bg_noir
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
c = bg_noir(0) * .8
pr, bh = C._print_img('rowlet_flat.png', 1020)
c, q = card3d(c, None, 540, 840, pr.shape[0], -.14, .10, -.05, img=pr, thick=3, shadow=.85, sweep=.3)
src, _ = C._src('rowlet_flat.png'); sh_, sw_ = src.shape[:2]; ph, pw = pr.shape[:2]
inner = np.float32([[bh, bh], [pw - bh, bh], [pw - bh, ph - bh], [bh, ph - bh]])
Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw_, 0], [sw_, sh_], [0, sh_]]),
     cv2.perspectiveTransform(inner[None], cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), q.astype(np.float32)))[0])
pt = cv2.perspectiveTransform(np.float32([[[640, 393]]]), Hm)[0, 0]; sc = np.linalg.norm(cv2.perspectiveTransform(np.float32([[[740, 393]]]), Hm)[0, 0] - pt) / 100
c = C._loupe(c, src, sc, 760, 560, 640, 393, 200, 3.4, 1.)
c = vignette(c, .5); c = c * (1 - .85 * np.clip((gy - 1405) / 240, 0, 1)[..., None])
c = title(c, 'SAYA TSURUTA', 'POKÉ BALL TERSEMBUNYI', 1475, 1560, size=118)
c = logo(grain(c, 0, .012))
cv2.imwrite('cover.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
