import numpy as np, cv2, math
import v31_toon as T
from worlds import W, H, gx, gy, text_rgba, vignette
from worlds_ctr import put_c
from cover_lib import logo, txt
# Kouki's desk: debut Miltank mid-wipe (left), NOW Tornadus clean (right)
t = .8
c = T.S_dusty(t, env='desk', method='wipe',
              cards=[['mil03.png', 305, 770, 650, 0, 0, -5], ['torn.png', 780, 760, 680, 0, 0, 4]],
              clears=[[.2, 1.4], [-1, -.9]], enter=.01, light=[760, 420, [1., .9, .7]], foot=('', ''), ch=None, tool_on=False)
# warm glow behind the NOW card
g = cv2.GaussianBlur(((np.abs(gx - 790) < 330) & (np.abs(gy - 760) < 420)).astype(np.float32), (0, 0), 60)[..., None]
c = 1 - (1 - c) * (1 - g * np.array([.22, .16, .06], np.float32) * .6)
sm = T.Z(); cv2.circle(sm, (545, 1110), 80, 1., -1, cv2.LINE_AA); c = T.toon(c, sm, (.70, .17, .12), ow=10)
c = put_c(c, text_rgba('VS', 70, fill=(250, 245, 235), track=2), 545, 1110)
c = c * (1 - np.clip((gy - 1190) / 180, 0, 1)[..., None])
c = c * (1 - .35 * np.clip((260 - gy) / 260, 0, 1)[..., None])
c = vignette(c, .45)
c = txt(c, 'DEBUT VS NOW · 3 ILLUSTRATOR', 50, 1305, fill=(255, 216, 77), track=12, blur=10)
c = txt(c, 'KARTU PERTAMA', 132, 1425)
c = txt(c, 'VS SEKARANG', 132, 1560)
c = logo(c)
cv2.imwrite('out/cover_v2.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
