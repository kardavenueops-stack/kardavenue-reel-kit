import numpy as np
from worlds import put_rgba


def put_c(c, im, x, y, a=1., scale=1.):
    """place an RGBA image so its visible (alpha) box is centred on (x, y)"""
    al = im[..., 3]; ys = np.where(al.max(1) > .08)[0]; xs = np.where(al.max(0) > .08)[0]
    if len(xs) == 0: return c
    ox = (xs[0] + xs[-1]) / 2 - im.shape[1] / 2; oy = (ys[0] + ys[-1]) / 2 - im.shape[0] / 2
    return put_rgba(c, im, x - ox * scale, y - oy * scale, a, scale)


def put_l(c, im, x0, y, a=1.):
    """visible left edge at x0, visible vertical centre at y"""
    al = im[..., 3]; ys = np.where(al.max(1) > .08)[0]; xs = np.where(al.max(0) > .08)[0]
    if len(xs) == 0: return c
    return put_rgba(c, im, x0 - xs[0] + im.shape[1] / 2, y - ((ys[0] + ys[-1]) / 2 - im.shape[0] / 2), a)
