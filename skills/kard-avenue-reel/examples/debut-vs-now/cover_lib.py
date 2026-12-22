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
