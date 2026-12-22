import numpy as np, cv2, math
from worlds import W, H, gx, gy, rgba, text_rgba, put_rgba, card3d, vignette, screen
from worlds_ctr import put_c
import v32_worlds as V, v32_chara as C
def logo(c):
    lg = rgba('07_kard_logo.png'); lg = cv2.resize(lg, (370, int(lg.shape[0] * 370 / lg.shape[1])), interpolation=cv2.INTER_AREA)
    return put_rgba(c, lg, 540, 163)
def txt(c, s, size, y, fill=(250, 250, 250), track=2, blur=16):
    t = text_rgba(s, size, fill=fill, track=track)
    if t.shape[1] > 1010: t = cv2.resize(t, (1010, int(t.shape[0] * 1010 / t.shape[1])), interpolation=cv2.INTER_AREA)
    sh = t.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), blur); c = put_c(c, sh, 540, y + 8, .95)
    return put_c(c, t, 540, y)
c = V.env_party(1.0, blur=True) * .8
c = V.rays(c, 540, 700, .45, t=.5, col=(1., .85, .5))
c = V.put_img(c, V.P_PACK, 185, 770, 600, 1., 9, .5, glow=(.5, .35, .2))
c, _ = card3d(c, V.P_LUG, 880, 780, 620, -.25, .05, math.radians(10), thick=8, shadow=.5, glow=(.4, .5, .5), sweep=.5)
c, _ = C.draw(c, 540, 585, 1.25, 'mc', expr='grin', arms='hold', hold=(540, 1045), gaze=(0, .4), light=(0, -1), rimc=(1., .9, .7), rimk=.6)
c, _ = card3d(c, V.P_UMB, 540, 1010, 470, .05, .03, 0, thick=8, shadow=.5, glow=(.5, .42, .15), sweep=.35)
c = V.sparkles(c, .3, [(260, 420), (860, 400), (370, 1000), (720, 1030)], 3)
c = c * (1 - .92 * np.clip((gy - 1230) / 200, 0, 1)[..., None])
c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
c = vignette(c, .5)
base = c.copy()
VARS = [('', 'NATAL SUDAH DEKAT', 'KADO TERBAIK', 'BUAT TAHUN INI!', 128)]
for tag, kick, l1, l2, sz in VARS:
    c = base.copy()
    c = V.ribbon(c, 5., kick, 0., 1312, size=42)
    c = txt(c, l1, sz, 1440)
    c = txt(c, l2, sz, 1557)
    c = logo(c)
    cv2.imwrite(f'/mnt/project-files/kard-reel-kit/video32-xmas/cover_final{tag}.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
