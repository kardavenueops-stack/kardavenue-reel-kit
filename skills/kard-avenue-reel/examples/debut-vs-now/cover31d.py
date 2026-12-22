import numpy as np, cv2, math, os, json
import v31_toon as T
from worlds import W, H, gx, gy, rgba, text_rgba, card3d, vignette, bw
from worlds_ctr import put_c
from st2_worlds import chipT
from cover_lib import logo, txt
# dark warm wall + halftone dots that fade out from the centre
c = np.broadcast_to(np.array([.07, .055, .05], np.float32), (H, W, 3)).copy()
d = T.Z(); R = np.hypot(gx - 540, gy - 560)
for y in range(0, 1300, 22):
    for x in range(0, W, 22):
        r = 9 * max(0., 1 - math.hypot(x - 540, y - 560) / 760)
        if r > .8: cv2.circle(d, (x + (11 if (y // 22) % 2 else 0), y), int(r), 1., -1, cv2.LINE_AA)
c = c + d[..., None] * np.array([.10, .085, .07], np.float32)
# ghost type behind the heads
for s_, x, y in (('2003', 250, 280), ('2025', 840, 380)):
    g = text_rgba(s_, 150, fill=(255, 235, 200), track=4); g[..., 3] *= .13; c = put_c(c, g, x, y)
# museum spotlights from above
c = T.spot(c, 250, 0, 900, 330, .9); c = T.spot(c, 860, 0, 900, 330, .9); c = T.spot(c, 545, 0, 640, 220, .7)
# artists as heroes
c = T._hero_person(c, 'kouki_cut.png', 245, 300, 960, 1., (1., .78, .5))
c = T._hero_person(c, 'naoki_cut.png', 860, 300, 570, 1., (1., .78, .5))
# Komayama: plant icon in a gold frame, hung between them
ic = rgba('koma_icon.png', 230); r = 115
mk = np.zeros(ic.shape[:2], np.float32); cv2.circle(mk, (ic.shape[1] // 2, ic.shape[0] // 2), r - 3, 1., -1, cv2.LINE_AA); ic[..., 3] *= mk
cx, cy = 545, 450
sh = T.Z(); cv2.circle(sh, (cx + 18, cy + 26), r + 20, 1., -1, cv2.LINE_AA); c = c * (1 - cv2.GaussianBlur(sh, (0, 0), 20)[..., None] * .7)
ring = T.Z(); cv2.circle(ring, (cx, cy), r + 20, 1., -1, cv2.LINE_AA); c = T.toon(c, ring, (.88, .68, .28), ow=8)
c = put_c(c, ic, cx, cy)
c = T.screen(c, cv2.GaussianBlur((np.hypot(gx - cx + 40, gy - cy + 50) < 60).astype(np.float32), (0, 0), 30)[..., None] * np.array([.25, .22, .15], np.float32))
# floor shadow under the cards
c = c * (1 - .85 * np.clip((gy - 760) / 200, 0, 1)[..., None])
# fan of their debut cards, dusty, tilted in 3D, the dust being blown off
dust = T.cache('dust', T._dust)
def dusty(name, k, h):
    im = rgba(name, h); dz = cv2.resize(dust, (im.shape[1], im.shape[0]))[..., None]
    half = np.clip((np.arange(im.shape[1])[None, :, None] / im.shape[1] - k) * 4, 0, 1)
    old = (bw(im, 1.1)[..., :3] * .5 + im[..., :3] * .5) * .8 + dz * np.array([.62, .58, .5]) * .2
    return np.concatenate([im[..., :3] * (1 - half) + old * half, im[..., 3:]], 2)
c, _ = card3d(c, None, 215, 1140, 330, .42, .08, math.radians(-12), img=dusty('mil03.png', .45, 540), thick=8, shadow=.9, sweep=.3)
c, _ = card3d(c, None, 865, 1140, 330, -.42, .08, math.radians(12), img=dusty('arc.png', .55, 540), thick=8, shadow=.9, sweep=.5)
c, _ = card3d(c, None, 540, 1140, 400, 0, -.12, math.radians(1), img=dusty('pansage.png', .5, 540), thick=8, shadow=.9, glow=(.3, .28, .2), sweep=.4)
# dust motes catching the light
rg = np.random.default_rng(5); pm = T.Z()
for _ in range(260):
    x, y = rg.uniform(60, 1020), rg.uniform(800, 1300); cv2.circle(pm, (int(x), int(y)), int(rg.uniform(1, 4)), float(rg.uniform(.3, 1)), -1, cv2.LINE_AA)
c = T.screen(c, cv2.GaussianBlur(pm, (0, 0), 1.2)[..., None] * np.array([.95, .88, .72], np.float32))
# name pills
c = chipT(c, 'KOUKI SAITOU', 230, 845, 1., 21)
c = chipT(c, 'AKIRA KOMAYAMA', 543, 845, 1., 21)
c = chipT(c, 'NAOKI SAITO', 855, 845, 1., 21)
base = c.copy()
opts = json.load(open('headlines.json'))
for i, (kick, l1, l2) in enumerate(opts):
    c = base * (1 - .88 * np.clip((gy - 1250) / 170, 0, 1)[..., None])
    c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
    c = vignette(c, .5)
    c = txt(c, kick, 50, 1305, fill=(255, 216, 77), track=12, blur=10)
    c = txt(c, l1, 132, 1425)
    c = txt(c, l2, 132, 1560)
    c = logo(c)
    cv2.imwrite(f'out/cover_v6_{i + 1}.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
