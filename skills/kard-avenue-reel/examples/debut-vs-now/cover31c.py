import numpy as np, cv2, math
import v31_toon as T
from worlds import W, H, gx, gy, rgba, text_rgba, card3d, vignette
from worlds_ctr import put_c
from cover_lib import logo, txt
c = T.V.ENV['desk'](.5)
c = cv2.GaussianBlur(c, (0, 0), 6) * .5
c = T.screen(c, cv2.GaussianBlur((np.hypot(gx - 540, gy - 600) < 380).astype(np.float32), (0, 0), 160)[..., None] * np.array([.35, .26, .14], np.float32))
# Kouki left, Naoki right as photo heroes, graded warm
c = T._hero_person(c, 'kouki_cut.png', 215, 320, 820, 1., (1., .85, .6))
c = T._hero_person(c, 'naoki_cut.png', 870, 450, 560, 1., (1., .7, .4))
# Komayama: plant icon in a round gold frame (no public photo)
ic = rgba('koma_icon.png', 250); r = 125
mk = np.zeros(ic.shape[:2], np.float32); cv2.circle(mk, (ic.shape[1] // 2, ic.shape[0] // 2), r - 4, 1., -1, cv2.LINE_AA)
ic[..., 3] = ic[..., 3] * mk
cx, cy = 545, 500
sh = T.Z(); cv2.circle(sh, (cx + 16, cy + 22), r + 18, 1., -1, cv2.LINE_AA); c = c * (1 - cv2.GaussianBlur(sh, (0, 0), 18)[..., None] * .6)
ring = T.Z(); cv2.circle(ring, (cx, cy), r + 18, 1., -1, cv2.LINE_AA); c = T.toon(c, ring, (.85, .66, .28), ow=8)
c = put_c(c, ic, cx, cy)
c = c * (1 - .55 * np.clip((gy - 700) / 300, 0, 1)[..., None])
# their debut cards on the desk in front
for img, x, y, rl in (('mil03.png', 215, 1035, -6), ('pansage.png', 540, 1010, 0), ('arc.png', 865, 1035, 6)):
    c, _ = card3d(c, img, x, y, 330, 0, 0, math.radians(rl), thick=4, shadow=.6)
def name(c, s, x, y):
    t = text_rgba(s, 28, fill=(250, 245, 235), track=6)
    s_ = t.copy(); s_[..., :3] = 0; s_[..., 3] = cv2.GaussianBlur(s_[..., 3], (0, 0), 7)
    c = put_c(c, s_, x, y + 3, 1.); c = put_c(c, s_, x, y + 3, 1.); return put_c(c, t, x, y)
c = name(c, 'KOUKI SAITOU', 215, 812)
c = name(c, 'AKIRA KOMAYAMA', 545, 660)
c = name(c, 'NAOKI SAITO', 865, 812)
c = c * (1 - np.clip((gy - 1220) / 160, 0, 1)[..., None])
c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
c = vignette(c, .45)
c = txt(c, 'DEBUT VS NOW · 3 ILLUSTRATOR', 50, 1305, fill=(255, 216, 77), track=12, blur=10)
c = txt(c, 'KARTU PERTAMA', 132, 1425)
c = txt(c, 'VS SEKARANG', 132, 1560)
c = logo(c)
cv2.imwrite('out/cover_v3.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
