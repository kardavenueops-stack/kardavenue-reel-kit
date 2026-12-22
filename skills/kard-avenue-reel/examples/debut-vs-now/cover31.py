import numpy as np, cv2, math
import v31_toon as T
from worlds import W, H, gx, gy, rgba, text_rgba, put_rgba, card3d, bw, vignette
from worlds_ctr import put_c
from cover_lib import logo, txt
c = T.S_xsec(2.15)
c = cv2.GaussianBlur(c, (0, 0), 3) * .55
c = T.spot(c, 790, 0, 1150, 300, .8)
im = rgba('mil03.png', 700); dz = cv2.resize(T.cache('dust', T._dust), (im.shape[1], im.shape[0]))[..., None]
im = np.concatenate([(bw(im, 1.1)[..., :3] * .55 + im[..., :3] * .45) * .78 + dz * np.array([.62, .58, .5]) * .22, im[..., 3:]], 2)
c, _ = card3d(c, None, 300, 760, 700, .22, .04, -.06, img=im, thick=8, shadow=.8)
c, _ = card3d(c, 'torn.png', 785, 770, 720, -.22, .04, .06, thick=8, shadow=.8, glow=(.3, .3, .35), sweep=.45)
sm = T.Z(); cv2.circle(sm, (540, 770), 88, 1., -1, cv2.LINE_AA); c = T.toon(c, sm, (.70, .17, .12), ow=10)
c = put_c(c, text_rgba('VS', 76, fill=(250, 245, 235), track=2), 540, 770)
c = T.chipT(c, 'DEBUT · 2003', 300, 1170, 1., 30); c = T.chipT(c, 'NOW · 2025', 785, 1170, 1., 30)
c = c * (1 - .92 * np.clip((gy - 1220) / 200, 0, 1)[..., None])
c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
c = vignette(c, .5)
c = txt(c, 'DEBUT VS NOW · 3 ILLUSTRATOR', 50, 1305, fill=(255, 216, 77), track=12, blur=10)
c = txt(c, 'KARTU PERTAMA', 132, 1425)
c = txt(c, 'VS SEKARANG', 132, 1560)
c = logo(c)
cv2.imwrite('out/cover_v1.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
