import numpy as np, cv2
from worlds import W, H, gx, gy, rgba, text_rgba, put_rgba
import st2_worlds as S
from worlds_ctr import put_c
def logo(c):
    lg = rgba('07_kard_logo.png'); lg = cv2.resize(lg, (370, int(lg.shape[0] * 370 / lg.shape[1])), interpolation=cv2.INTER_AREA)
    return put_rgba(c, lg, 540, 163)
def txt(c, s, size, y, fill=(250, 250, 250), track=2, blur=16):
    t = text_rgba(s, size, fill=fill, track=track)
    if t.shape[1] > 1010: t = cv2.resize(t, (1010, int(t.shape[0] * 1010 / t.shape[1])), interpolation=cv2.INTER_AREA)
    sh = t.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), blur); c = put_c(c, sh, 540, y + 8, .95)
    return put_c(c, t, 540, y)
c = S.S_profile(2.3, bare=True, galv=True)
s_ = 1.12; M = np.float32([[s_, 0, 540 * (1 - s_)], [0, s_, 330 * (1 - s_) - 5]]); bg0 = S.cache('pf3_bg', S._poster_bg).copy()
mk = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H)); mk = cv2.GaussianBlur(cv2.erode(mk, np.ones((61, 61), np.uint8)), (0, 0), 22)[..., None]
c = cv2.warpAffine(c, M, (W, H)) * mk + bg0 * (1 - mk)   # lift the scene so the title has room
c = c * (1 - .92 * np.clip((gy - 1190) / 220, 0, 1)[..., None])
c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
from worlds import vignette
c = vignette(c, .6)
c = txt(c, 'SAYA TSURUTA', 54, 1345, fill=(255, 216, 77), track=14, blur=10)
c = txt(c, 'ADA POKÉ BALL', 132, 1465)
c = txt(c, 'DI KARTU KAMU?', 132, 1600)
c = logo(c)
cv2.imwrite('cover_v3.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
