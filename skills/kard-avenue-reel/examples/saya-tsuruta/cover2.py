import numpy as np, cv2
from worlds import W, H, gx, gy, rgba, text_rgba, put_rgba, vignette, grain
import st2_worlds as S, hud as HUD
from worlds_ctr import put_c
exec(open('cover.py').read().split('c = bg_noir')[0].split('import cf_worlds as C')[1])   # logo(), title()
c = S.S_fpv(3.95, found_at=99, bare=True)            # binder + loupe on the hidden ball
c = HUD.hud(c, 4.6)                                    # LV 1 ROWLET, first ball found
c = S._textbox(c, 3, 'CAN YOU SPOT IT?', sub='FIND THE HIDDEN POKÉ BALL', blink=False)
c = c * (1 - .88 * np.clip((gy - 1330) / 260, 0, 1)[..., None])
c = title(c, 'SAYA TSURUTA', 'POKÉ BALL TERSEMBUNYI', 1475, 1560, size=118)
c = logo(c)
cv2.imwrite('cover_v2.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
