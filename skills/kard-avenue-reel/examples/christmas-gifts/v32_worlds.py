"""v32_worlds.py - Video 32 Christmas gifts ("Tiga kado, tiga orang").
Look for this video: a cartoon Christmas (flat colours + ink outlines, toon()), wrapping-paper worlds,
text UI = kraft gift tags hanging on red/white baker's twine + red satin ribbon banners (new for this video).
Hook = ribbon-pull: the screen is a wrapped present, the ribbon slides off and the paper tears open.
python3 v32_worlds.py NAME OUTDIR [--part k/n] [t ...]"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, bw, screen, card3d, text_rgba, put_rgba, over,
                    vignette, grain, cache, footer)
from cf_worlds import CX, bigtext
from op16_worlds import flash, put_stamp
from st2_worlds import motes, energy
from worlds_ctr import put_c
from v31_toon import toon, Z, person, eio, INK, SKIN, SKIN_D, _tight
from v31_worlds import hand, warp_rgba, _cardback
import v32_chara as C

SC = {}
LIT_BED = dict(light=(.65, -.55), rimc=(1., .82, .5), rimk=.55)


def mc_hand(c, x, y, ang, side):
    """first-person hand with the main character's green sleeve + zigzag cuff"""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    wx, wy = x + side * 150 * ca - 60 * sa, y + side * 150 * sa + 60 * ca
    c = C.pov_sleeve(c, wx + side * 30, wy + 40, side, 'mc', .9)
    return hand(c, x, y, ang, side)
RED = np.array([.80, .12, .12], np.float32); RED_D = np.array([.52, .06, .07], np.float32)
GRN = np.array([.10, .42, .24], np.float32); GRN_D = np.array([.05, .25, .14], np.float32)
GOLD = np.array([.95, .74, .26], np.float32); CREAM = np.array([.97, .94, .86], np.float32)
KRAFT = np.array([.80, .62, .41], np.float32); SNOW = np.array([1., 1., 1.], np.float32)
WARM = np.array([1., .86, .60], np.float32)
P_UMB, P_LUG, P_GRE = '01_umbreon_sar_jp.png', '12_lugia_30th_id.png', '14_mega_greninja_sir_en.png'
P_PACK, P_BOXID, P_BOXCR = 'pack_cr.png', 'box_id.png', 'box_cr.png'


def mk(fn, *a, **k):
    m = Z(); fn(m, *a, **k); return m


def ell(m, x, y, rx, ry, ang=0, a0=0, a1=360): cv2.ellipse(m, (int(x), int(y)), (max(1, int(rx)), max(1, int(ry))), ang, a0, a1, 1., -1, cv2.LINE_AA)
def rect(m, x0, y0, x1, y1): cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1., -1)
def poly(m, pts): cv2.fillPoly(m, [np.int32(pts)], 1., cv2.LINE_AA)
def rrect(m, x0, y0, x1, y1, r):
    x0, y0, x1, y1, r = int(x0), int(y0), int(x1), int(y1), int(r)
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1., -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 1., -1)
    for cx_, cy_ in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(m, (cx_, cy_), r, 1., -1, cv2.LINE_AA)


def fill(c, m, col, k=1.):
    return c * (1 - m[..., None] * k) + np.asarray(col, np.float32) * m[..., None] * k


def shadow(c, m, dx=18, dy=26, blur=22, k=.55):
    s = cv2.GaussianBlur(np.roll(np.roll(m, dy, 0), dx, 1), (0, 0), blur)
    return c * (1 - s[..., None] * k)


def cam(c, z=1., dx=0., dy=0., rot=0., cy=900):
    if abs(z - 1) < 1e-4 and dx == 0 and dy == 0 and rot == 0: return c
    M = cv2.getRotationMatrix2D((CX, cy), rot, z); M[0, 2] -= dx; M[1, 2] -= dy
    return cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def gaze(t, dur, z0=1., z1=1.06, amp=6.):
    """natural slow push + tiny drift (no hard moves)"""
    return lerp(z0, z1, eio(prog(t, 0, dur))), amp * math.sin(t * 1.1), amp * .7 * math.sin(t * .8 + 1)


def put_img(c, name, x, y, h, a=1., rot=0., sh=.55, img=None, glow=None):
    """product shot (box/pack) with a soft floor shadow; never stretched"""
    im = rgba(name, int(h)) if img is None else img
    L = warp_rgba(im, x, y, rot, 1.)
    if sh > 0:
        s = cv2.GaussianBlur(np.roll(np.roll(L[..., 3], int(h * .05), 0), int(h * .03), 1), (0, 0), max(4, h * .04))
        c = c * (1 - s[..., None] * sh * a)
    if glow is not None:
        g = cv2.GaussianBlur(L[..., 3], (0, 0), h * .12)
        c = screen(c, g[..., None] * np.asarray(glow, np.float32) * a)
    return c * (1 - L[..., 3:4] * a) + L[..., :3] * L[..., 3:4] * a


def sparkle(c, x, y, r, k=1., col=(1., .95, .8)):
    if k <= 0: return c
    m = Z()
    cv2.line(m, (int(x - r), int(y)), (int(x + r), int(y)), 1., 3, cv2.LINE_AA); cv2.line(m, (int(x), int(y - r)), (int(x), int(y + r)), 1., 3, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 2) + np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / (r * .3) ** 2) * .8
    return screen(c, m[..., None] * np.array(col, np.float32) * k)


def sparkles(c, t, pts, seed=1, k=1.):
    rg = np.random.default_rng(seed)
    for i, (x, y) in enumerate(pts):
        ph = rg.uniform(0, 6); v = max(0., math.sin(t * 5 + ph)) ** 3
        c = sparkle(c, x, y, 30 + 20 * rg.uniform(), v * k)
    return c


def snow(c, t, seed=3, n=140, k=.9, speed=110, size=(2, 7), mask=None):
    P = cache(f'sn{seed}{n}', lambda: np.random.default_rng(seed).uniform(0, 1, (n, 4)).astype(np.float32))
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, y, z, ph in P:
        r = lerp(size[0], size[1], z) / 2
        xx = (x * W + 40 * math.sin(t * 1.3 + ph * 7) * (.5 + z)) % W / 2
        yy = (y * H + speed * t * (.5 + z)) % H / 2
        cv2.circle(m, (int(xx), int(yy)), max(1, int(r)), float(.5 + .5 * z), -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), .8), (W, H))
    if mask is not None: m = m * mask
    return c * (1 - m[..., None] * k) + SNOW * m[..., None] * k


def blurbg(key, fn, s=14):
    return cache(key + '_bl', lambda: cv2.GaussianBlur(fn(), (0, 0), s))


# ================================================================ UI: kraft gift tag on twine + satin ribbon banner
def _tag_img(l1, l2=None, w0=520):
    t1 = _tight(text_rgba(l1, 62, fill=(60, 34, 18), track=2))
    t2 = _tight(text_rgba(l2, 25, fill=(176, 28, 28), track=6)) if l2 else None
    tw = max(t1.shape[1], t2.shape[1] if t2 is not None else 0)
    w = max(w0, tw + 200); h = t1.shape[0] + (t2.shape[0] + 22 if t2 is not None else 0) + 96
    im = np.zeros((h, w, 4), np.float32)
    m = np.zeros((h, w), np.float32); n = int(h * .32)
    cv2.fillPoly(m, [np.int32([[96, 0], [w - 1, 0], [w - 1, h - 1], [96, h - 1], [0, h - 1 - n], [0, n]])], 1., cv2.LINE_AA)
    cv2.circle(m, (54, h // 2), 15, 0., -1, cv2.LINE_AA)
    nz = cache('tagnz', lambda: np.random.default_rng(4).normal(0, 1, (300, 1400)).astype(np.float32))
    fib = cv2.GaussianBlur(cv2.resize(nz, (w, h)), (0, 0), 1.1)
    streak = cv2.GaussianBlur(cv2.resize(nz[:20], (w, h)), (0, 0), 3)
    im[..., :3] = KRAFT * (1 - .10 * np.linspace(0, 1, h)[:, None, None]) + fib[..., None] * .025 + streak[..., None] * .03
    # stitched inner border
    st = np.zeros((h, w), np.float32); x = 120
    while x < w - 30:
        cv2.line(st, (x, 16), (x + 14, 16), 1., 2); cv2.line(st, (x, h - 17), (x + 14, h - 17), 1., 2); x += 26
    y = 30
    while y < h - 30: cv2.line(st, (w - 17, y), (w - 17, y + 14), 1., 2); y += 26
    im[..., :3] = im[..., :3] * (1 - st[..., None] * .45) + np.array([.45, .30, .18]) * st[..., None] * .45
    # brass grommet
    g = np.zeros((h, w), np.float32); cv2.circle(g, (54, h // 2), 22, 1., 7, cv2.LINE_AA)
    im[..., :3] = im[..., :3] * (1 - g[..., None]) + np.array([.80, .64, .30]) * g[..., None]
    def paste(src, x0, y0):
        hh, ww = src.shape[:2]; im[y0:y0 + hh, x0:x0 + ww, :3] = over(im[y0:y0 + hh, x0:x0 + ww, :3], src, src[..., 3:4])
    paste(t1, 128 + (w - 150 - t1.shape[1]) // 2, 46)
    if t2 is not None: paste(t2, 128 + (w - 150 - t2.shape[1]) // 2, 46 + t1.shape[0] + 22)
    ed = cv2.dilate(m, np.ones((3, 3), np.uint8)) - cv2.erode(m, np.ones((3, 3), np.uint8))
    im[..., :3] = im[..., :3] * (1 - ed[..., None] * .5) + np.array([.35, .22, .12]) * ed[..., None] * .5
    im[..., 3] = m
    return im


def gtag(c, t, l1, l2=None, at=0., y=470, x=None, ang=-4., drop=True):
    """gift tag dropping in on its twine, swinging and settling (fixed UI: drawn after the camera)"""
    a = eo3(prog(t, at, at + .3))
    if a <= 0: return c
    im = cache('tag' + l1 + str(l2), lambda: _tag_img(l1, l2))
    h, w = im.shape[:2]
    x = CX if x is None else x
    hx = x - w / 2 + 54; hy = y
    if drop: hy = lerp(y - 520, y, a)
    u = max(0., t - at); an = ang + 9. * math.exp(-4.2 * u) * math.cos(10.5 * u) + 1.2 * math.sin(t * 1.4)
    M = cv2.getRotationMatrix2D((54, h / 2), an, 1.); M[0, 2] += hx - 54; M[1, 2] += hy - h / 2
    L = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    s = cv2.GaussianBlur(np.roll(np.roll(L[..., 3], 22, 0), 12, 1), (0, 0), 14)
    c = c * (1 - s[..., None] * .55)
    c = c * (1 - L[..., 3:4]) + L[..., :3] * L[..., 3:4]
    # baker's twine from the grommet up and off the left edge
    pts = [(hx + (hx - 40 - hx) * k ** 1.3 - 120 * k * k, hy - (hy + 40) * k) for k in np.linspace(0, 1, 22)]
    for i in range(len(pts) - 1):
        col = (.85, .12, .12) if i % 2 == 0 else (.97, .95, .92)
        tw = Z(); cv2.line(tw, (int(pts[i][0]), int(pts[i][1])), (int(pts[i + 1][0]), int(pts[i + 1][1])), 1., 7, cv2.LINE_AA)
        c = fill(c, tw, col)
    lp = Z(); cv2.ellipse(lp, (int(hx), int(hy)), (26, 18), an + 30, 0, 360, 1., 5, cv2.LINE_AA); c = fill(c, lp, (.85, .12, .12))
    return c


def _ribbon_img(txt, size=34, col=RED):
    tx = _tight(text_rgba(txt, size, fill=(255, 255, 255), track=5))
    th, tw = tx.shape[:2]; w = tw + 120; h = th + 44; E = 70
    im = np.zeros((h + 24, w + 2 * E, 4), np.float32); H2, W2 = im.shape[:2]
    col = np.asarray(col, np.float32); dk = col * .55
    tails = np.zeros((H2, W2), np.float32)
    cv2.fillPoly(tails, [np.int32([[0, 24], [E + 30, 24], [E + 30, h + 24], [0, h + 24], [26, 24 + h // 2]])], 1., cv2.LINE_AA)
    cv2.fillPoly(tails, [np.int32([[W2 - 1, 24], [W2 - E - 30, 24], [W2 - E - 30, h + 24], [W2 - 1, h + 24], [W2 - 27, 24 + h // 2]])], 1., cv2.LINE_AA)
    fold = np.zeros((H2, W2), np.float32)
    cv2.fillPoly(fold, [np.int32([[E, h], [E + 30, h + 24], [E + 30, h]])], 1.); cv2.fillPoly(fold, [np.int32([[W2 - E, h], [W2 - E - 30, h + 24], [W2 - E - 30, h]])], 1.)
    band = np.zeros((H2, W2), np.float32); cv2.rectangle(band, (E, 0), (W2 - E, h), 1., -1)
    sheen = np.clip(1 - np.abs(np.linspace(-1, 1, H2) + .35) * 1.6, 0, 1)[:, None] * .22
    im[..., :3] = dk * tails[..., None]
    im[..., :3] = im[..., :3] * (1 - fold[..., None]) + col * .35 * fold[..., None]
    im[..., :3] = im[..., :3] * (1 - band[..., None]) + (col + sheen[..., None]) * band[..., None]
    st = np.zeros((H2, W2), np.float32)
    for yy in (7, h - 8):
        x = E + 10
        while x < W2 - E - 20: cv2.line(st, (x, yy), (x + 12, yy), 1., 2); x += 22
    im[..., :3] = im[..., :3] * (1 - st[..., None] * .5) + GOLD * st[..., None] * .5
    im[..., 3] = np.clip(tails + band + fold, 0, 1)
    im[(h - th) // 2:(h - th) // 2 + th, (W2 - tw) // 2:(W2 - tw) // 2 + tw, :3] = over(im[(h - th) // 2:(h - th) // 2 + th, (W2 - tw) // 2:(W2 - tw) // 2 + tw, :3], tx, tx[..., 3:4])
    return im


def ribbon(c, t, txt, at, y, x=CX, size=34, col=RED, out=None):
    a = eo3(prog(t, at, at + .22))
    if out is not None: a *= 1 - eo3(prog(t, out, out + .2))
    if a <= 0: return c
    im = cache('rb' + txt + str(size) + str(tuple(np.round(col, 2))), lambda: _ribbon_img(txt, size, col))
    sc = lerp(.6, 1., a) + .06 * math.sin(min(1, prog(t, at, at + .45)) * math.pi)
    sh = im.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(im[..., 3], (0, 0), 10) * .6
    c = put_rgba(c, sh, x + 8, y + 14, a, sc)
    return put_rgba(c, im, x, y, a, sc)


def big(c, t, txt, at, y, size=120, x=CX, col=(1., 1., 1.)):
    return bigtext(c, txt, x, y, prog(t, at, at + .22), size=size, track=6, col=np.array(col, np.float32))


def mood(c, t, kind, k=1.):
    """chapter grade applied over the whole frame: romance (chapter 2) / lonely (start of chapter 3)"""
    if k <= 0 or not kind: return c
    o = c
    if kind == 'romance':
        c = c * np.array([1.06, .97, .92], np.float32) + np.array([.035, .008, .02], np.float32)
        lum = c.mean(2); br = cv2.GaussianBlur(np.clip(lum - .55, 0, 1) / .45, (0, 0), 28)
        c = screen(c, br[..., None] * np.array([1., .78, .62], np.float32) * .55)
        P = cache('rbok', lambda: np.random.default_rng(31).uniform(0, 1, (18, 4)).astype(np.float32)); bm = Z()
        for x, y, z, ph in P:
            yy = (y * H - 40 * t * (.5 + z)) % H; xx = x * W + 30 * math.sin(t * .8 + ph * 6)
            cv2.circle(bm, (int(xx), int(yy)), int(30 + 60 * z), float(.5 + .5 * z), -1, cv2.LINE_AA)
        c = screen(c, cv2.GaussianBlur(bm, (0, 0), 6)[..., None] * np.array([1., .7, .6], np.float32) * .22)
        lk = np.exp(-((gx + 100) ** 2 + (gy - 300) ** 2) / 700 ** 2) * (.6 + .4 * math.sin(t * 1.7))
        c = screen(c, lk[..., None] * np.array([1., .55, .3], np.float32) * .45)
        rad = np.clip((np.hypot((gx - CX) / W, (gy - 900) / H) - .32) * 3, 0, 1)[..., None]
        c = c * (1 - rad * .7) + cv2.GaussianBlur(c, (0, 0), 7) * rad * .7
    elif kind == 'lonely':
        g = c.mean(2, keepdims=True)
        c = c * .35 + g * .65
        c = c * np.array([.92, .97, 1.0], np.float32) * .88 + .03
    return np.clip(o * (1 - k) + c * k, 0, 1)


def fin(c, t, foot, v=.42):
    c = grain(vignette(c, v), t, .014)
    return footer(c, foot[0], foot[1])


# ================================================================ cartoon props
def santa_hat(c, x, y, s=1., k=1.):
    m = mk(poly, [[x - 95 * s, y], [x + 95 * s, y], [x + 150 * s, y - 120 * s], [x + 40 * s, y - 190 * s]])
    c = toon(c, m, RED, k=k)
    c = toon(c, mk(ell, x + 150 * s, y - 120 * s, 30 * s, 30 * s), CREAM, k=k)
    c = toon(c, mk(rrect, x - 110 * s, y - 25 * s, x + 110 * s, y + 25 * s, 24 * s), CREAM, k=k)
    return c


def face(c, x, y, s=1., skin=SKIN, hair=(.15, .1, .08), mouth='o', k=1., body=(.2, .5, .3), hat=False, arms=0.):
    """front-facing cartoon guest (simple: head, hair cap, dot eyes, mouth) with shoulders below"""
    b = mk(ell, x, y + 230 * s, 170 * s, 140 * s, 0, 180, 360); rect(b, x - 170 * s, y + 230 * s, x + 170 * s, y + 700 * s)
    if arms > 0:
        for sd in (-1, 1):
            a = Z(); cv2.line(a, (int(x + sd * 140 * s), int(y + 260 * s)), (int(x + sd * (200 + 40 * arms) * s), int(y + (200 - 300 * arms) * s)), 1., int(66 * s), cv2.LINE_AA)
            c = toon(c, a, body, k=k)
            c = toon(c, mk(ell, x + sd * (200 + 40 * arms) * s, y + (190 - 300 * arms) * s, 40 * s, 40 * s), skin, k=k)
    c = toon(c, b, body, k=k, shade=(y + 100 * s, y + 600 * s, .3))
    c = toon(c, mk(ell, x, y, 92 * s, 104 * s), skin, k=k)
    hr = mk(ell, x, y - 40 * s, 98 * s, 80 * s, 0, 180, 360); c = toon(c, hr, hair, k=k)
    for sd in (-1, 1):
        e = mk(ell, x + sd * 34 * s, y + 10 * s, 9 * s, 13 * s); c = fill(c, e, INK, k)
        ch = mk(ell, x + sd * 56 * s, y + 46 * s, 16 * s, 10 * s); c = fill(c, cv2.GaussianBlur(ch, (0, 0), 4), (.95, .5, .45), k * .6)
    if mouth == 'o': c = toon(c, mk(ell, x, y + 60 * s, 16 * s, 20 * s), (.45, .1, .1), ow=5, k=k)
    else:
        mm = Z(); cv2.ellipse(mm, (int(x), int(y + 48 * s)), (int(30 * s), int(20 * s)), 0, 10, 170, 1., int(6 * s), cv2.LINE_AA); c = fill(c, mm, INK, k)
    if hat: c = santa_hat(c, x, y - 85 * s, s * .9, k)
    return c


def giftbox(c, x, y, w, h, paper=RED, rib=GOLD, lid=0., lid_rot=0., bow=True, k=1., stripes=None):
    """front view present: body + lid (lid lifts by `lid` px) + ribbon + bow"""
    body = mk(rect, x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    c = shadow(c, body, 14, 22, 18, .45 * k)
    c = toon(c, body, paper, k=k, shade=(y - h / 2, y + h / 2, .25))
    if stripes is not None:
        sm = Z()
        for xx in range(int(x - w / 2) - 400, int(x + w / 2), 60): cv2.line(sm, (xx, int(y + h / 2)), (xx + 300, int(y - h / 2)), 1., 18)
        c = fill(c, sm * body, stripes, .6 * k)
    rb = mk(rect, x - w * .08, y - h / 2, x + w * .08, y + h / 2); c = toon(c, rb, rib, ow=5, k=k)
    ly = y - h / 2 - lid
    lm = Z(); cv2.fillPoly(lm, [np.int32(cv2.boxPoints(((x, ly - h * .09), (w * 1.1, h * .2), lid_rot)))], 1., cv2.LINE_AA)
    c = toon(c, lm, np.asarray(paper) * 1.08, k=k)
    lr = Z(); cv2.fillPoly(lr, [np.int32(cv2.boxPoints(((x, ly - h * .09), (w * .16, h * .2), lid_rot)))], 1., cv2.LINE_AA)
    c = toon(c, lr, rib, ow=5, k=k)
    if bow:
        by = ly - h * .2; s = w / 400
        for sd in (-1, 1):
            c = toon(c, mk(ell, x + sd * 70 * s, by - 40 * s, 80 * s, 48 * s, sd * -25 + lid_rot), rib, ow=7, k=k)
            c = toon(c, mk(poly, [[x, by], [x + sd * 40 * s, by + 110 * s], [x + sd * 85 * s, by + 95 * s]]), np.asarray(rib) * .85, ow=5, k=k)
        c = toon(c, mk(ell, x, by - 10 * s, 32 * s, 28 * s), np.asarray(rib) * .9, ow=6, k=k)
    return c


def tumbler(c, x, y, s, col, k=1.):
    m = mk(poly, [[x - 70 * s, y - 150 * s], [x + 70 * s, y - 150 * s], [x + 55 * s, y + 150 * s], [x - 55 * s, y + 150 * s]])
    c = shadow(c, m, 10, 16, 12, .4 * k)
    c = toon(c, m, col, k=k, shade=(y - 150 * s, y + 150 * s, .25))
    hl = mk(rect, x - 45 * s, y - 120 * s, x - 28 * s, y + 110 * s); c = fill(c, hl, (1, 1, 1), .25 * k)
    lid = mk(rrect, x - 80 * s, y - 200 * s, x + 80 * s, y - 145 * s, 14 * s); c = toon(c, lid, (.92, .92, .9), k=k)
    st = mk(rect, x + 20 * s, y - 280 * s, x + 34 * s, y - 195 * s); c = toon(c, st, (.95, .95, .95), ow=5, k=k)
    return c


def phone(c, x, y, w, h, k=1., scr=(.97, .97, .96)):
    m = mk(rrect, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 60 * w / 600)
    c = shadow(c, m, 20, 30, 26, .6 * k)
    c = toon(c, m, (.08, .08, .09), ow=7, k=k)
    p = 22 * w / 600
    s = mk(rrect, x - w / 2 + p, y - h / 2 + p, x + w / 2 - p, y + h / 2 - p, 44 * w / 600)
    c = fill(c, s, scr, k)
    nt = mk(rrect, x - 70 * w / 600, y - h / 2 + p + 14, x + 70 * w / 600, y - h / 2 + p + 50, 18); c = fill(c, nt, (.08, .08, .09), k)
    return c, (x - w / 2 + p, y - h / 2 + p, x + w / 2 - p, y + h / 2 - p), s


def binder(c, x, y, w, h, col=(.78, .16, .14), k=1., opened=False, rot=0.):
    """old childhood binder: front cover with sticker stars; opened = two pages of card slots with card backs"""
    if not opened:
        m = Z(); cv2.fillPoly(m, [np.int32(cv2.boxPoints(((x, y), (w, h), rot)))], 1., cv2.LINE_AA)
        c = shadow(c, m, 14, 20, 16, .5 * k); c = toon(c, m, col, k=k, shade=(y - h / 2, y + h / 2, .3))
        sp = Z(); cv2.fillPoly(sp, [np.int32(cv2.boxPoints(((x - w / 2 + w * .07, y), (w * .14, h), rot)))], 1., cv2.LINE_AA); c = toon(c, sp, np.asarray(col) * .7, ow=5, k=k)
        rg = np.random.default_rng(7)
        for i in range(5):
            sx, sy = x - w * .2 + rg.uniform(0, w * .55), y - h * .35 + rg.uniform(0, h * .7); r = 26 + 22 * rg.uniform()
            st = mk(poly, [[sx + r * math.cos(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else .45), sy - r * math.sin(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else .45)] for j in range(10)])
            c = toon(c, st, [GOLD, (.95, .95, .95), (.35, .75, .95), (.98, .6, .2), GOLD][i], ow=5, k=k)
        lb = mk(rect, x - w * .15, y - h * .08, x + w * .38, y + h * .08); c = toon(c, lb, CREAM, ow=5, k=k)
        tx = text_rgba('MY CARDS', int(h * .05), fill=(60, 34, 18), track=3); c = put_c(c, tx, x + w * .115, y, k)
        return c
    m = mk(rect, x - w / 2, y - h / 2, x + w / 2, y + h / 2); c = shadow(c, m, 14, 20, 16, .5 * k); c = toon(c, m, col, k=k)
    for sd in (-1, 1):
        pg = mk(rect, x + (sd < 0) * (-w / 2 + 16) + (sd > 0) * 8, y - h / 2 + 16, x + (sd < 0) * -8 + (sd > 0) * (w / 2 - 16), y + h / 2 - 16)
        c = toon(c, pg, (.92, .92, .9), ow=4, k=k)
    cw = (w / 2 - 40) / 3; chh = (h - 40) / 3
    for sd in (-1, 1):
        x0 = x - w / 2 + 26 if sd < 0 else x + 18
        for i in range(3):
            for j in range(3):
                cx_ = x0 + cw * (i + .5); cy_ = y - h / 2 + 22 + chh * (j + .5)
                cm = mk(rrect, cx_ - cw * .42, cy_ - chh * .44, cx_ + cw * .42, cy_ + chh * .44, 6)
                hue = [(.30, .42, .70), (.78, .55, .25), (.35, .6, .35), (.75, .3, .3)][(i + j * 3 + (sd > 0)) % 4]
                c = toon(c, cm, hue, ow=3, k=k * .9)
                c = fill(c, mk(ell, cx_, cy_, cw * .22, chh * .16), (.95, .9, .7), .7 * k)
    return c


# ================================================================ environments
def _party_bg():
    c = np.broadcast_to(np.array([.14, .30, .22], np.float32), (H, W, 3)).copy() * (1 - gy[..., None] / H * .25)
    for x in range(0, W, 120): c[:1260, x:x + 54] *= 1.06
    # wainscot + floor
    c = fill(c, mk(rect, 0, 1040, W, 1260), (.55, .14, .12)); c[1036:1046] = .08
    fl = mk(rect, 0, 1260, W, H); c = toon(c, fl, (.52, .33, .19), ow=9, shade=(1260, H, .45))
    for yy in (1360, 1500, 1680): c[yy:yy + 4] *= .78
    # window with night + snowy sill
    c = toon(c, mk(rect, 70, 420, 420, 880), (.06, .07, .09), ow=13)
    c = fill(c, mk(ell, 330, 520, 50, 50), (1., .95, .78))
    fr = Z(); cv2.line(fr, (245, 420), (245, 880), 1., 12); cv2.line(fr, (70, 650), (420, 650), 1., 12); c = fill(c, fr, CREAM)
    c = toon(c, mk(rrect, 50, 872, 440, 900, 12), (.98, .98, .98), ow=7)
    # wall details: damask dots, framed pictures, garland swag, fireplace with stockings
    dm = Z()
    for j, yy in enumerate(range(380, 1040, 90)):
        for xx in range(40 + (j % 2) * 60, W, 120): cv2.circle(dm, (xx, yy), 7, 1., -1, cv2.LINE_AA)
    c = fill(c, dm, (.24, .44, .32), .7)
    for (fx0, fy0, fx1, fy1, inner) in ((480, 430, 600, 560, (.85, .70, .45)), (620, 460, 700, 560, (.55, .75, .85))):
        c = toon(c, mk(rect, fx0, fy0, fx1, fy1), GOLD, ow=6); c = toon(c, mk(rect, fx0 + 14, fy0 + 14, fx1 - 14, fy1 - 14), inner, ow=4)
        c = toon(c, mk(ell, (fx0 + fx1) / 2, fy1 - 30, 30, 20, 0, 180, 360), np.array(inner) * .7, ow=3)
    sw = Z()
    for k in range(5):
        x0_ = -60 + k * 240; pts = np.int32([[x0_ + i * 24, 960 + 60 * math.sin(i / 10 * math.pi)] for i in range(11)])
        cv2.polylines(sw, [pts], False, 1., 30, cv2.LINE_AA)
    c = toon(c, sw, GRN_D, ow=6)
    rgo = np.random.default_rng(13)
    for k in range(5):
        xo = -60 + k * 240 + 120; c = toon(c, mk(ell, xo, 1035, 22, 22), [RED, GOLD, CREAM][k % 3], ow=5)
        c = toon(c, mk(ell, xo - 60, 1005, 14, 14), [GOLD, RED, CREAM][k % 3], ow=4)
    fx = 470
    c = toon(c, mk(rect, fx - 220, 760, fx + 220, 1260), (.80, .74, .66), ow=9)
    for yy in range(800, 1260, 50):
        for xx in range(fx - 220 + (yy // 50 % 2) * 40, fx + 220, 80): cv2.rectangle(c, (xx, yy), (xx + 76, yy + 46), (.70, .62, .54), 3)
    c = toon(c, mk(rect, fx - 260, 730, fx + 260, 780), (.45, .26, .14), ow=8)
    c = toon(c, mk(rect, fx - 130, 900, fx + 130, 1260), (.10, .06, .05), ow=8)
    for k, col in enumerate((RED, CREAM, GRN, RED)):
        sx_ = fx - 180 + k * 120
        st_ = mk(poly, [[sx_ - 28, 780], [sx_ + 28, 780], [sx_ + 30, 880], [sx_ + 70, 900], [sx_ + 60, 940], [sx_ - 28, 930]])
        c = toon(c, st_, col, ow=6); c = toon(c, mk(rect, sx_ - 34, 776, sx_ + 34, 806), CREAM if col is not CREAM else RED, ow=5)
    for k in (-1, 1): c = toon(c, mk(rect, fx + k * 200 - 12, 650, fx + k * 200 + 12, 730), CREAM, ow=5); c = toon(c, mk(ell, fx + k * 200, 640, 9, 16), GOLD, ow=4)
    # tree
    tx = 830
    c = toon(c, mk(rect, tx - 40, 1120, tx + 40, 1230), (.45, .26, .14))
    c = toon(c, mk(poly, [[tx - 130, 1240], [tx + 130, 1240], [tx + 95, 1290], [tx - 95, 1290]]), RED)
    for i, (yb, wdt, ht) in enumerate([(1140, 230, 260), (960, 190, 230), (790, 150, 210)]):
        c = toon(c, mk(poly, [[tx - wdt, yb], [tx + wdt, yb], [tx, yb - ht]]), GRN, shade=(yb - ht, yb, .35))
    st = mk(poly, [[tx + 52 * math.cos(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else .45), 575 - 52 * math.sin(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else .45)] for j in range(10)])
    c = toon(c, st, GOLD, ow=7)
    rg = np.random.default_rng(5)
    for i in range(14):
        yy = rg.uniform(660, 1110); half = lerp(40, 220, (yy - 620) / 520); xx = tx + rg.uniform(-half, half) * .8
        c = toon(c, mk(ell, xx, yy, 17, 17), [RED, GOLD, CREAM, (.3, .6, .9)][i % 4], ow=5)
    # presents under the tree
    c = giftbox(c, 690, 1240, 120, 90, paper=(.25, .5, .85), rib=CREAM, bow=False)
    c = giftbox(c, 980, 1250, 140, 110, paper=GOLD, rib=RED, bow=False)
    return np.clip(c, 0, 1).astype(np.float32)


BULBS = [(.98, .25, .2), (.25, .85, .35), (1., .8, .25), (.98, .98, .9)]


def lights(c, t, y0=310, sag=70, n=11, k=1.):
    """string of party lights drooping across the top (well below the logo), twinkling"""
    xs = np.linspace(-20, W + 20, 60); ys = y0 + sag * np.sin(np.linspace(0, math.pi, 60))
    wm = Z(); cv2.polylines(wm, [np.int32(np.stack([xs, ys], 1))], False, 1., 4, cv2.LINE_AA); c = fill(c, wm, (.1, .1, .1), k)
    glow = Z()
    for i in range(n):
        u = (i + .5) / n; x = lerp(-20, W + 20, u); y = y0 + sag * math.sin(u * math.pi) + 22
        on = .55 + .45 * math.sin(t * 6 + i * 2.1)
        col = BULBS[i % 4]
        c = toon(c, mk(ell, x, y, 13, 19), np.array(col) * (.6 + .4 * on), ow=4, k=k)
        g = Z(); cv2.circle(g, (int(x), int(y)), 34, on, -1); glow += g
    return screen(c, cv2.GaussianBlur(glow, (0, 0), 22)[..., None] * np.array([1., .85, .6], np.float32) * .55 * k)


def env_party(t, blur=False):
    c = (blurbg('party', _party_bg) if blur else cache('party', _party_bg)).copy()
    win = cache('winm', lambda: mk(rect, 76, 426, 414, 874))
    c = snow(c, t, 4, 60, .9, 70, (2, 6), mask=win)
    if not blur:
        rg = np.random.default_rng(6)
        for i in range(12):
            yy = rg.uniform(680, 1110); half = lerp(40, 220, (yy - 620) / 520); xx = 830 + rg.uniform(-half, half) * .8
            v = max(0, math.sin(t * 4 + i)) ** 2
            if v > .05: c = sparkle(c, xx, yy, 18, v * .7, BULBS[i % 4])
    fire = Z(); fx = 470; fl = .8 + .2 * math.sin(t * 13) * math.sin(t * 7.3)
    for k in range(5):
        cv2.ellipse(fire, (fx - 80 + k * 40, int(1180 - 30 * math.sin(t * 9 + k))), (26, int(70 + 30 * math.sin(t * 11 + k * 2))), 0, 0, 360, 1., -1, cv2.LINE_AA)
    if not blur:
        c = toon(c, fire, (1., .55, .15), ow=5, k=1.)
        c = fill(c, cv2.erode(fire, np.ones((25, 25), np.uint8)), (1., .9, .5))
    c = screen(c, np.exp(-((gx - fx) ** 2 + (gy - 1150) ** 2) / 420 ** 2)[..., None] * np.array([.55, .30, .10], np.float32) * fl)
    c = lights(c, t)
    return c


def _bed_bg():
    c = np.broadcast_to(np.array([.62, .44, .32], np.float32), (H, W, 3)).copy() * (1 - gy[..., None] / H * .3)
    for x in range(0, W, 70): c[:1150, x:x + 3] *= .9
    c = toon(c, mk(rect, 640, 380, 990, 800), (.06, .07, .09), ow=13)
    fr = Z(); cv2.line(fr, (815, 380), (815, 800), 1., 12); cv2.line(fr, (640, 590), (990, 590), 1., 12); c = fill(c, fr, CREAM)
    # wreath on the wall
    wr = Z(); cv2.circle(wr, (250, 560), 120, 1., 46, cv2.LINE_AA); c = toon(c, wr, GRN, ow=7)
    c = toon(c, mk(ell, 250, 680, 38, 26), RED, ow=6)
    for a in range(0, 360, 45): c = toon(c, mk(ell, 250 + 120 * math.cos(math.radians(a)), 560 + 120 * math.sin(math.radians(a)), 12, 12), RED, ow=4)
    # bed
    c = toon(c, mk(rect, 0, 1100, W, H), (.40, .22, .15), ow=9)
    c = toon(c, mk(rrect, -40, 1150, W + 40, H + 100, 60), (.93, .90, .84), ow=9, shade=(1150, H, .3))
    for x in range(-40, W, 140): c = fill(c, mk(rect, x, 1160, x + 60, H), (.85, .25, .22), .25)
    c = toon(c, mk(rrect, 60, 1020, 420, 1200, 50), CREAM, ow=8)
    # shelf with books + teddy, framed poster, fairy lights
    c = toon(c, mk(rect, 40, 870, 470, 900), (.45, .28, .16), ow=6)
    rgb_ = np.random.default_rng(21); x_ = 60
    for k in range(7):
        bw_ = int(rgb_.uniform(26, 44)); bh_ = int(rgb_.uniform(90, 140))
        c = toon(c, mk(rect, x_, 870 - bh_, x_ + bw_, 870), [(.75, .2, .2), (.2, .45, .35), (.9, .75, .3), (.35, .45, .7), (.85, .55, .3)][k % 5], ow=5); x_ += bw_ + 4
    c = toon(c, mk(ell, 400, 800, 48, 52), (.62, .42, .26), ow=6); c = toon(c, mk(ell, 400, 735, 36, 34), (.62, .42, .26), ow=6)
    for sd in (-1, 1): c = toon(c, mk(ell, 400 + sd * 28, 708, 13, 13), (.62, .42, .26), ow=5)
    c = fill(c, mk(ell, 390, 735, 5, 5), INK); c = fill(c, mk(ell, 410, 735, 5, 5), INK); c = fill(c, mk(ell, 400, 748, 8, 6), (.3, .18, .1))
    c = toon(c, mk(rect, 470, 380, 610, 560), CREAM, ow=6); c = toon(c, mk(rect, 488, 398, 592, 542), (.85, .35, .3), ow=4)
    c = toon(c, mk(ell, 540, 470, 30, 30), CREAM, ow=4)
    fl_ = Z(); pts_ = np.int32([[x, 320 + 50 * math.sin(x / W * math.pi)] for x in range(-20, W + 20, 20)]); cv2.polylines(fl_, [pts_], False, 1., 3, cv2.LINE_AA); c = fill(c, fl_, (.15, .12, .1))
    for x in range(20, W, 70): c = fill(c, mk(ell, x, 334 + 50 * math.sin(x / W * math.pi), 8, 11), (1., .9, .55))
    c = screen(c, cv2.GaussianBlur(sum(mk(ell, x, 334 + 50 * math.sin(x / W * math.pi), 20, 20) for x in range(20, W, 70)), (0, 0), 14)[..., None] * np.array([.8, .65, .3], np.float32) * .6)
    # rug pattern on the quilt
    for k in range(4): c = fill(c, mk(rect, -40, 1300 + k * 120, W + 40, 1312 + k * 120), (.95, .80, .35), .5)
    # lamp
    c = toon(c, mk(rect, 1000, 820, 1020, 1100), (.2, .15, .1))
    c = toon(c, mk(poly, [[930, 820], [1080, 820], [1040, 700], [970, 700]]), (.98, .85, .55))
    return np.clip(c, 0, 1).astype(np.float32)


def env_bed(t, blur=False):
    c = (blurbg('bed', _bed_bg) if blur else cache('bed', _bed_bg)).copy()
    c = screen(c, np.exp(-((gx - 1000) ** 2 + (gy - 760) ** 2) / 380 ** 2)[..., None] * np.array([.5, .38, .2], np.float32))
    win = cache('winb', lambda: mk(rect, 646, 386, 984, 794))
    return snow(c, t, 5, 50, .9, 60, (2, 6), mask=win)


def _paper(base, dots, kind='dots', seed=1):
    c = np.broadcast_to(np.asarray(base, np.float32), (H, W, 3)).copy()
    m = Z()
    if kind == 'dots':
        for j, y in enumerate(range(-40, H + 80, 110)):
            for x in range(-40 + (j % 2) * 55, W + 80, 110): cv2.circle(m, (x, y), 15, 1., -1, cv2.LINE_AA)
    elif kind == 'stripes':
        for x in range(-H, W, 120): cv2.line(m, (x, H), (x + H, 0), 1., 34, cv2.LINE_AA)
    elif kind == 'stars':
        for j, y in enumerate(range(0, H + 160, 160)):
            for x in range((j % 2) * 80, W + 160, 160):
                cv2.fillPoly(m, [np.int32([[x + 26 * math.cos(math.pi / 2 + q * math.pi / 5) * (1 if q % 2 == 0 else .45), y - 26 * math.sin(math.pi / 2 + q * math.pi / 5) * (1 if q % 2 == 0 else .45)] for q in range(10)])], 1., cv2.LINE_AA)
    c = fill(c, m, dots, .9)
    nz = np.random.default_rng(seed).normal(0, 1, (H // 6, W // 6)).astype(np.float32)
    c += cv2.resize(cv2.GaussianBlur(nz, (0, 0), 1), (W, H))[..., None] * .015
    return np.clip(c, 0, 1).astype(np.float32)


PAPERS = {'red': (RED, (.97, .92, .85), 'dots'), 'green': (GRN, (.95, .78, .3), 'stars'), 'gold': ((.86, .62, .22), (.98, .92, .7), 'stripes'),
          'cream': ((.94, .90, .82), (.85, .2, .2), 'stars'), 'dred': (RED_D, (.75, .14, .14), 'stripes')}


def env_paper(t, name='red', shift=(0, 30)):
    b, d, kd = PAPERS[name]
    c = cache('pp' + name, lambda: _paper(b, d, kd))
    return np.roll(c, (int(shift[1] * t) % H, int(shift[0] * t) % W), (0, 1)).copy()


def _kraft_desk():
    c = np.broadcast_to(KRAFT * .85, (H, W, 3)).copy()
    nz = np.random.default_rng(3).normal(0, 1, (H // 3, W // 3)).astype(np.float32)
    c += cv2.resize(cv2.GaussianBlur(nz, (0, 0), 1.), (W, H))[..., None] * .02
    # ribbon spool, scissors-free: twine coil + pine sprigs + a candy cane
    c = toon(c, mk(ell, 140, 1500, 110, 110), RED, ow=8); c = toon(c, mk(ell, 140, 1500, 40, 40), (.75, .6, .4), ow=6)
    for i in range(6):
        a = math.radians(-30 + i * 25); n = Z()
        cv2.ellipse(n, (int(960 + 120 * math.cos(a)), int(560 + 120 * math.sin(a))), (70, 18), math.degrees(a), 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, n, GRN, ow=5)
    c = toon(c, mk(ell, 960, 560, 26, 26), RED, ow=5)
    cc = Z(); cv2.ellipse(cc, (150, 520), (60, 60), 0, 180, 360, 1., 26, cv2.LINE_AA); cv2.line(cc, (90, 520), (90, 760), 1., 26); c = toon(c, cc, CREAM, ow=5)
    for yy in range(470, 770, 40): c = fill(c, mk(rect, 78, yy, 102, yy + 16), RED, .9)
    return np.clip(c, 0, 1).astype(np.float32)


def env_kraft(t): return cache('kraft32', _kraft_desk).copy()


def _sea():
    c = (np.array([.05, .42, .45], np.float32) * (1 - gy[..., None] / H * .8) + np.array([.0, .05, .07], np.float32)).astype(np.float32)
    c = np.broadcast_to(c, (H, W, 3)).copy()
    # distant domed city (Aquapolis vibe) as toon silhouettes
    for x, w_, h_ in ((150, 160, 260), (380, 220, 340), (640, 180, 280), (900, 240, 380)):
        m = mk(ell, x, 1500, w_ / 2, h_ / 2, 0, 180, 360); rect(m, x - w_ / 2, 1500, x + w_ / 2, 1600)
        c = toon(c, m, (.04, .26, .30), ow=6)
        c = fill(c, mk(ell, x, 1500, w_ * .32, h_ * .32, 0, 180, 360), (.10, .45, .48), .5)
        sp = Z(); cv2.line(sp, (x, int(1500 - h_ / 2)), (x, int(1500 - h_ / 2 - 90)), 1., 8); c = toon(c, sp, (.04, .26, .30), ow=4)
    c = toon(c, mk(rect, 0, 1560, W, H), (.06, .22, .22), ow=7)
    return np.clip(c, 0, 1).astype(np.float32)


def env_sea(t):
    c = cache('sea', _sea).copy()
    ray = Z()
    for i in range(6):
        x = 120 + i * 180 + 60 * math.sin(t * .6 + i)
        cv2.fillPoly(ray, [np.int32([[x - 30, -10], [x + 30, -10], [x + 160, 1500], [x - 40, 1500]])], .5 + .5 * math.sin(t * .9 + i * 1.7))
    c = screen(c, cv2.GaussianBlur(ray, (0, 0), 30)[..., None] * np.array([.5, .9, .85], np.float32) * .28)
    # bubbles rising
    P = cache('bub', lambda: np.random.default_rng(8).uniform(0, 1, (40, 3)).astype(np.float32))
    bm = Z()
    for x, y, z in P:
        yy = (y * H - 160 * t * (.5 + z)) % H; xx = x * W + 18 * math.sin(t * 2 + y * 9)
        cv2.circle(bm, (int(xx), int(yy)), int(6 + 16 * z), 1., 3, cv2.LINE_AA)
    return c * (1 - bm[..., None] * .7) + np.array([.8, 1., 1.]) * bm[..., None] * .7


def _night():
    c = np.broadcast_to(np.array([.06, .06, .07], np.float32), (H, W, 3)).copy()
    c = c + (np.array([.10, .10, .09], np.float32) * (1 - gy[..., None] / H))
    c = screen(c, np.exp(-((gx - 540) ** 2 + (gy - 760) ** 2) / 520 ** 2)[..., None] * np.array([.55, .50, .32], np.float32))
    c = toon(c, mk(ell, 540, 760, 330, 330), (.98, .94, .78), ow=9)
    for x, y, r in ((440, 680, 50), (640, 860, 36), (600, 640, 24)): c = fill(c, mk(ell, x, y, r, r), (.88, .84, .66), .8)
    rg = np.random.default_rng(3)
    for _ in range(60): cv2.circle(c, (int(rg.uniform(0, W)), int(rg.uniform(250, 1200))), int(rg.uniform(1, 3)), (1., 1., .9), -1, cv2.LINE_AA)
    # snowy rooftops
    for x0, w_, h_ in ((-40, 360, 1330), (300, 300, 1270), (560, 330, 1350), (850, 300, 1290)):
        m = mk(poly, [[x0, h_ + 80], [x0 + w_ / 2, h_ - 60], [x0 + w_, h_ + 80], [x0 + w_, H], [x0, H]])
        c = toon(c, m, (.16, .10, .09), ow=7)
        c = toon(c, mk(poly, [[x0 - 10, h_ + 90], [x0 + w_ / 2, h_ - 72], [x0 + w_ + 10, h_ + 90], [x0 + w_ - 30, h_ + 98], [x0 + w_ / 2, h_ - 30], [x0 + 30, h_ + 98]]), (.96, .96, .98), ow=6)
        c = toon(c, mk(rect, x0 + w_ / 2 - 40, h_ + 180, x0 + w_ / 2 + 40, h_ + 270), (1., .82, .45), ow=6)
    return np.clip(c, 0, 1).astype(np.float32)


def env_night(t):
    c = cache('night', _night).copy()
    return snow(c, t, 9, 120, .85, 90)


def _studio():
    c = np.broadcast_to(np.array([.10, .07, .06], np.float32), (H, W, 3)).copy()
    c = screen(c, np.exp(-((gx - 540) ** 2 / 600 ** 2 + (gy - 900) ** 2 / 800 ** 2))[..., None] * np.array([.30, .18, .10], np.float32))
    rg = np.random.default_rng(12); m = Z()
    for _ in range(26):
        cv2.circle(m, (int(rg.uniform(0, W)), int(rg.uniform(300, 1500))), int(rg.uniform(20, 70)), float(rg.uniform(.3, 1)), -1, cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(m, (0, 0), 9)[..., None] * np.array([.9, .55, .25], np.float32) * .35)
    c = toon(c, mk(rect, 0, 1330, W, H), (.30, .16, .10), ow=8, shade=(1330, H, .5))
    return np.clip(c, 0, 1).astype(np.float32)


def env_studio(t):
    c = cache('studio', _studio).copy()
    return motes(c, t, 3, 70, .5, col=WARM)


ENV = {'party': env_party, 'bed': env_bed, 'sea': env_sea, 'night': env_night, 'studio': env_studio, 'kraft': env_kraft}


# ================================================================ shared bits for scenes
def table(c, y0=1240, col=(.50, .30, .17)):
    m = mk(ell, CX, y0 + 420, 900, 470); c = shadow(c, m, 0, 30, 30, .5)
    return toon(c, m, col, ow=10, shade=(y0, y0 + 700, .4))


GUESTS = [dict(body=(.85, .25, .22), hair=(.15, .10, .08)), dict(body=(.20, .45, .70), hair=(.35, .20, .10)), dict(body=(.95, .75, .25), hair=(.08, .06, .05)),
          dict(body=(.25, .55, .35), hair=(.55, .35, .15)), dict(body=(.60, .30, .55), hair=(.12, .08, .06))]


def flypiece(c, im, x, y, ang, a=1.):
    L = warp_rgba(im, x, y, ang)
    return c * (1 - L[..., 3:4] * a) + L[..., :3] * L[..., 3:4] * a


def confetti(c, t, t0, x=CX, y=900, n=60, seed=2, spread=900, k=1.):
    u = t - t0
    if u < 0 or u > 1.8: return c
    rg = np.random.default_rng(seed)
    for i in range(n):
        a = rg.uniform(0, 2 * math.pi); v = rg.uniform(.4, 1.) * spread
        xx = x + math.cos(a) * v * (1 - math.exp(-3 * u)); yy = y + math.sin(a) * v * .8 * (1 - math.exp(-3 * u)) + 260 * u * u
        col = [RED, GOLD, CREAM, GRN, (.3, .6, .95)][i % 5]
        m = Z(); cv2.fillPoly(m, [np.int32(cv2.boxPoints(((xx, yy), (22, 12), u * 600 + i * 40)))], 1.)
        c = fill(c, m, col, k * (1 - prog(u, 1.2, 1.8)))
    return c


def burst_lines(c, x, y, f, n=26, r0=120, r1=520, col=(1., .95, .75), seed=3):
    if f <= 0: return c
    rg = np.random.default_rng(seed); m = Z()
    for i in range(n):
        a = i / n * 2 * math.pi + rg.uniform(-.1, .1)
        cv2.line(m, (int(x + r0 * math.cos(a)), int(y + r0 * math.sin(a))), (int(x + r1 * math.cos(a)), int(y + r1 * math.sin(a))), 1., 8, cv2.LINE_AA)
    return screen(c, (cv2.GaussianBlur(m, (0, 0), 3) + m * .5)[..., None] * np.array(col, np.float32) * f)


def rays(c, x, y, k, n=14, col=(1., .9, .55), t=0.):
    m = Z()
    for i in range(n):
        a = i / n * 2 * math.pi + t * .4
        cv2.fillPoly(m, [np.int32([[x, y], [x + 1400 * math.cos(a - .06), y + 1400 * math.sin(a - .06)], [x + 1400 * math.cos(a + .06), y + 1400 * math.sin(a + .06)]])], 1.)
    m = cv2.GaussianBlur(m, (0, 0), 12) * np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / 700 ** 2)
    return screen(c, m[..., None] * np.array(col, np.float32) * k)


def cardimg(name, h): return rgba(name, int(h))


# ================================================================ 1 hook: ribbon pull, paper tears open on the gift swap
LIT_PARTY = dict(light=(-.55, -.6), rimc=(1., .75, .45), rimk=.5)


def _party_scene(c, t, lean=0., faces=True, cheer=0.):
    if faces:
        for i, (x, lk) in enumerate(zip((230, 540, 850), ('g1', 'g2', 'g4'))):
            xx = x + (CX - x) * .25 * lean
            ex = 'wow' if lean > .3 else ('joy' if cheer else ['smile', 'joy', 'smile'][i])
            c, _ = C.draw(c, xx, 860 + 6 * math.sin(t * 3 + i), .72, lk, expr=ex, arms='up' if cheer else 'down', gaze=((CX - xx) / 300, .6), **LIT_PARTY)
    c = table(c)
    for i, (x, y, w_, col, rb) in enumerate(((330, 1300, 150, GOLD, RED), (560, 1330, 180, RED, GOLD), (790, 1300, 140, (.25, .5, .85), CREAM))):
        c = giftbox(c, x, y, w_, w_ * .75, paper=col, rib=rb)
    return c


def _front_people(c, t, lean=0., arm=0., phones=False, k=1.):
    for i, (x, lk) in enumerate(zip((170, 910), ('g3', 'mc'))):
        sd = 1 if x < CX else -1
        c, inf = C.draw(c, x + sd * 70 * lean, 1430 + 6 * math.sin(t * 2.4 + i), 1.05, lk, view='back', arms='phone' if phones else 'down', arm_t=arm, k=k, **LIT_PARTY)
        if phones and 'phone' in inf:
            c, _, _ = phone(c, inf['phone'][0], inf['phone'][1], 120, 220, k, scr=(.2, .22, .25))
    return c


def S_hook(t, dur=2.65, foot=('GIFT 01 · THE GIFT SWAP', 'MERRY CHRISTMAS FROM KARD AVENUE')):
    c = env_party(t)
    c = _party_scene(c, t)
    c = _front_people(c, t)
    z, dx, dy = gaze(t, dur, 1.10, 1.02, 4); c = cam(c, z, dx, dy)
    # the screen is a wrapped present: ribbon slides off, paper tears down the middle
    p1 = eio(prog(t, .30, .70)); p2 = eio(prog(t, .62, 1.10))
    if p2 < 1:
        pap = cache('pp_hook', lambda: _paper(RED, (.97, .92, .85), 'dots', 5))
        zig = np.abs(((gy / 46) % 2) - 1) * 40 - 20
        left = (gx < CX + zig).astype(np.float32)
        out = c.copy()
        for sd, m in ((-1, left), (1, 1 - left)):
            dxp = sd * 760 * p2; ang = sd * 7 * p2
            M = cv2.getRotationMatrix2D((CX, H), ang, 1.); M[0, 2] += dxp
            pm = cv2.warpAffine(m, M, (W, H)); pc = cv2.warpAffine(pap, M, (W, H))
            edge = np.clip(cv2.dilate(pm, np.ones((15, 15), np.uint8)) - pm, 0, 1) * (p2 > 0)
            out = out * (1 - cv2.GaussianBlur(edge, (0, 0), 14)[..., None] * .4)
            out = out * (1 - pm[..., None]) + pc * pm[..., None]
            out = fill(out, edge, CREAM)
        c = out
        if p1 < 1:
            hb = mk(rect, -10 + 1500 * p1, 840, W + 10 + 1500 * p1, 960); c = toon(c, hb, GRN, ow=6)
            vb = mk(rect, CX - 60, -10 - 2200 * p1, CX + 60, H + 10 - 2200 * p1); c = toon(c, vb * (1 - (p2 > 0)), GRN, ow=6)
            bx = CX + 1500 * p1; by = 900
            for sd in (-1, 1):
                c = toon(c, mk(ell, bx + sd * 120, by - 60, 140, 80, -sd * 25), GRN, ow=8)
                c = toon(c, mk(poly, [[bx, by], [bx + sd * 70, by + 220], [bx + sd * 150, by + 190]]), GRN_D, ow=6)
            c = toon(c, mk(ell, bx, by - 15, 55, 48), GRN_D, ow=7)
    c = burst_lines(c, CX, 900, (1 - prog(t, .62, .9)) * (t > .62), r0=200, r1=900)
    c = gtag(c, t, 'GIFT SWAP', 'BUDGET ~RP100K', at=.08, y=470)
    return fin(c, t, foot)


SC['hook'] = S_hook


# ================================================================ 2 tumblers pop out of every gift
def S_tumblers(t, dur=1.42, foot=('GIFT 01 · THE GIFT SWAP', 'BUDGET ~RP100K')):
    c = env_party(t, blur=True) * .8
    c = toon(c, mk(rect, -20, 1000, W + 20, H + 20), (.50, .30, .17), ow=10, shade=(1000, H, .45))
    spots = [(250, 1060, .78), (540, 1040, .78), (830, 1060, .78), (390, 1330, .95), (700, 1330, .95)]
    cols = [(.30, .70, .80), (.95, .55, .65), (.20, .25, .30), (.95, .85, .70), (.55, .80, .45)]
    n = 0
    for i, (x, y, s) in enumerate(spots):
        at = .05 + .19 * i
        if t < at: c = giftbox(c, x, y + 60 * s, 200 * s, 160 * s, paper=[RED, GOLD, GRN, (.25, .5, .85), RED][i], rib=[GOLD, RED, GOLD, CREAM, CREAM][i])
        else:
            n += 1; u = t - at; b = 1 + .25 * math.exp(-8 * u) * math.sin(u * 30)
            c = tumbler(c, x, y - 30 * s * (b - 1) * 4, s * b, cols[i])
            if u < .3:
                pm = Z()
                for j in range(9):
                    a = j / 9 * 2 * math.pi; rr = 60 + 260 * u
                    cv2.circle(pm, (int(x + rr * math.cos(a)), int(y + rr * math.sin(a) * .7)), int(50 * (1 - u / .3) + 10), 1., -1, cv2.LINE_AA)
                c = toon(c, pm, CREAM, ow=5, k=1 - u / .3)
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z, dx, dy)
    if n: c = ribbon(c, t, f'TUMBLER ×{n}', .1, 520, size=40)
    return fin(c, t, foot)


SC['tumblers'] = S_tumblers


# ================================================================ 3 "Kamu?" spotlight
def S_you(t, dur=.78, foot=('GIFT 01 · THE GIFT SWAP', 'BUDGET ~RP100K')):
    c = env_party(t, blur=True) * .4
    cone = mk(poly, [[CX - 60, 0], [CX + 60, 0], [CX + 420, H], [CX - 420, H]])
    c = screen(c, cv2.GaussianBlur(cone, (0, 0), 30)[..., None] * np.array([.55, .46, .30], np.float32) * eo3(prog(t, 0, .12)))
    c, _ = C.draw(c, CX, 860, 1.45, 'mc', expr='grin', arms='hold', hold=(CX, 1290), gaze=(0, .2), light=(0, -1), rimc=(1., .9, .7), rimk=.6)
    c = giftbox(c, CX, 1310, 300, 200, paper=RED, rib=GOLD)
    for x, lk in ((-60, 'g1'), (1140, 'g3')):
        c, _ = C.draw(c, x, 1300, 1.6, lk, view='back', k=1., light=(0, -1), rimk=.2)
    c = fill(c, (np.abs(gx - CX) > 330).astype(np.float32) * (gy > 1000), (0, 0, 0), .35)
    z = lerp(1.0, 1.06, eio(prog(t, 0, dur))); c = cam(c, z, 0, 40)
    c = big(c, t, 'YOU?', .04, 390, 170)
    return fin(c, t, foot)


SC['you'] = S_you


# ================================================================ 4 unwrap: the gift is a Chaos Rising pack
def S_unwrap(t, dur=3.15, foot=('CHAOS RISING · ENGLISH BOOSTER PACK', 'POKÉMON TCG · MEGA EVOLUTION SERIES')):
    c = env_party(t, blur=True) * .75
    ph = 820; cx, cy = CX, 960 + 8 * math.sin(t * 1.6); rot = 2 * math.sin(t * 1.2)
    P = cardimg(P_PACK, ph); pw = P.shape[1]
    paint, m, th = mc_hand(c, cx - pw / 2 - 20, cy + 120, -10, -1)
    paint2, m2, th2 = mc_hand(c, cx + pw / 2 + 20, cy + 120, 10, 1)
    c = paint(c, m); c = paint2(c, m2)
    c = put_img(c, P_PACK, cx, cy, ph, 1., rot, .6, glow=(.5, .35, .2) if t > .8 else None)
    # wrapping paper peels down off the pack
    p = eio(prog(t, .25, .85))
    if p < 1:
        top = cy - ph / 2 - 30 + (ph + 80) * p
        wm = mk(rect, cx - pw / 2 - 30, top, cx + pw / 2 + 30, cy + ph / 2 + 30)
        pap = cache('pp_wrap', lambda: _paper(RED, (.97, .92, .85), 'dots', 6))
        c = c * (1 - wm[..., None]) + pap * wm[..., None]
        c = fill(c, wm * mk(rect, cx - 55, 0, cx + 55, H), GRN)
        curl = mk(ell, cx, top, pw / 2 + 30, 40 + 40 * (1 - p)); c = toon(c, curl * (gy < top + 80), CREAM, ow=6, k=1 - prog(p, .9, 1))
    if .25 < t < 1.2:
        rg = np.random.default_rng(4)
        for i in range(10):
            u = t - .25 - i * .05
            if u <= 0: continue
            sx = cx + rg.uniform(-300, 300) + rg.uniform(-500, 500) * u; sy = cy - 300 + rg.uniform(-200, 200) - 600 * u + 900 * u * u
            sm = Z(); cv2.fillPoly(sm, [np.int32(cv2.boxPoints(((sx, sy), (70, 50), u * 500 + i * 40)))], 1.)
            c = toon(c, sm, RED, ow=4, k=1 - prog(u, .6, .9))
    c = paint(c, th); c = paint2(c, th2)
    c = sparkles(c, t, [(cx - 250, cy - 300), (cx + 260, cy - 120), (cx - 220, cy + 280)], 3, prog(t, .8, 1.1))
    z, dx, dy = gaze(t, dur, 1.0, 1.06, 5); c = cam(c, z, dx, dy)
    c = gtag(c, t, 'CHAOS RISING', 'ENGLISH BOOSTER PACK', at=.9, y=420)
    c = ribbon(c, t, '~RP100K', 2.3, 1390, size=44)
    return fin(c, t, foot)


SC['unwrap'] = S_unwrap


# ================================================================ 5 rip at the party, the whole room crowds in
def S_rip(t, dur=2.42, foot=('CHAOS RISING · ENGLISH BOOSTER PACK', 'OPENED AT THE GIFT SWAP')):
    lean = eio(prog(t, 1.3, 2.1))
    c = env_party(t)
    extra = eo3(prog(t, 1.3, 1.9))
    if extra > 0:
        for i, (x0, x1) in enumerate(((-200, 80), (1280, 1000))):
            c, _ = C.draw(c, lerp(x0, x1, extra), 900, .7, ['g3', 'partner'][i] if False else ['g3', 'g1'][i], expr='wow', gaze=(-(i * 2 - 1), .5), **LIT_PARTY)
    c = _party_scene(c, t, lean)
    ph = 640; cx, cy = CX, 1060
    P = cardimg(P_PACK, ph); pw = P.shape[1]; cut = int(ph * .1)
    body = P.copy(); body[:cut, :, 3] = 0
    for x in range(0, pw, 14):
        j = 9 if (x // 14) % 2 else 0
        body[cut:cut + j, x:x + 14, 3] = 0
    topp = P.copy(); topp[cut:, :, 3] = 0
    r = eo3(prog(t, .7, 1.05))
    c = rays(c, cx, cy - ph / 2 + cut, .55 * prog(t, .8, 1.1), t=t)
    c = put_img(c, None, cx, cy, ph, 1., 0, .6, img=body)
    if r < 1: c = flypiece(c, topp, cx + 380 * r, cy - 330 * r, -30 * r, 1 - prog(r, .7, 1))
    paint, m, th = mc_hand(c, cx - pw / 2 - 10, cy + 60, -10, -1); c = paint(c, m); c = paint(c, th)
    paint2, m2, th2 = mc_hand(c, cx + pw / 2 + 10 + 300 * r, cy - ph / 2 + 40 - 260 * r, 10 - 20 * r, 1); c = paint2(c, m2); c = paint2(c, th2)
    f = (1 - prog(t, .75, 1.05)) * (t > .75)
    c = burst_lines(c, cx, cy - ph / 2 + cut, f, r0=80, r1=420); c = flash(c, cx, cy - ph / 2, f, 400, 260, .5)
    c = _front_people(c, t, lean)
    z, dx, dy = gaze(t, dur, 1.02, 1.10, 4); c = cam(c, z, dx, dy + 40 * lean)
    c = ribbon(c, t, 'THE WHOLE ROOM CROWDS IN', 1.45, 470, size=34)
    return fin(c, t, foot)


SC['rip'] = S_rip


# ================================================================ 6 Mega Greninja bursts out in a cartoon splash
def S_gren(t, dur=1.94, foot=('MEGA GRENINJA EX · CHAOS RISING 116/086', 'SPECIAL ILLUSTRATION RARE · ILLUS. SUSUMU MAEYA')):
    c = env_party(t, blur=True) * .35
    c = screen(c, np.exp(-((gx - CX) ** 2 + (gy - 1000) ** 2) / 600 ** 2)[..., None] * np.array([.05, .35, .5], np.float32))
    e = eo3(prog(t, .0, .45))
    for i in range(3):  # splash rings
        u = prog(t, .1 + i * .18, .9 + i * .18)
        if 0 < u < 1:
            rm = Z(); cv2.ellipse(rm, (CX, 1350), (int(120 + 520 * u), int(40 + 150 * u)), 0, 0, 360, 1., int(26 * (1 - u)) + 2, cv2.LINE_AA)
            c = toon(c, rm, (.45, .85, 1.), ow=5, k=1 - u)
    rg = np.random.default_rng(5); dm = Z()
    for i in range(26):
        u = t - .1 - rg.uniform(0, .25)
        if u <= 0: continue
        a = rg.uniform(math.pi * 1.05, math.pi * 1.95); v = rg.uniform(500, 1100)
        xx = CX + math.cos(a) * v * u; yy = 1350 + math.sin(a) * v * u + 900 * u * u
        if yy < H: cv2.circle(dm, (int(xx), int(yy)), int(rg.uniform(10, 26)), 1., -1, cv2.LINE_AA)
    c = toon(c, dm, (.45, .85, 1.), ow=5)
    hh = lerp(900, 980, ease(prog(t, 0, dur)))
    c, q = card3d(c, P_GRE, CX, lerp(1900, 960, e) + 6 * math.sin(t * 2), hh, lerp(.4, -.06, e), lerp(.3, .03, e), lerp(.1, 0, e), thick=10, shadow=.6,
                  glow=(.1, .35, .5), sweep=lerp(-.3, 1.3, prog(t, .4, 1.6)))
    f = (1 - prog(t, .4, .7)) * (t > .4); c = flash(c, CX, 960, f, 600, 700, .45)
    z, dx, dy = gaze(t, dur, 1.0, 1.04, 4); c = cam(c, z, dx, dy)
    c = gtag(c, t, 'MEGA GRENINJA EX', 'CHAOS RISING · 116/086', at=.5, y=330)
    return fin(c, t, foot)


SC['gren'] = S_gren


# ================================================================ 7 phones up, SIR + price tag
def S_gren2(t, dur=2.88, foot=('MEGA GRENINJA EX · CHAOS RISING 116/086', 'SPECIAL ILLUSTRATION RARE · ILLUS. SUSUMU MAEYA')):
    c = env_party(t, blur=True) * .5
    c = rays(c, CX, 950, .35, t=t)
    hh = lerp(980, 1080, ease(prog(t, 0, dur)))
    c, q = card3d(c, P_GRE, CX, 960 + 6 * math.sin(t * 1.4), hh, .12 * math.sin(t * .9), .03, 0, thick=10, shadow=.6, glow=(.15, .3, .4), sweep=lerp(-.3, 1.3, prog(t, .2, 1.6)))
    arm = eo3(prog(t, .05, .4))
    c = _front_people(c, t, .3, arm=arm, phones=True)
    for i, at in enumerate((.6, 1.25, 2.0)):
        f = (1 - prog(t, at, at + .2)) * (t >= at)
        if f > 0: c = flash(c, [300, 780, 300][i], 1150, f, 260, 260, .9)
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z, dx, dy)
    c = ribbon(c, t, 'SPECIAL ILLUSTRATION RARE', .25, 400, size=32)
    c = gtag(c, t, '~RP2 JUTA', 'MARKET PRICE · DEC 2026', at=.85, y=1330, x=640)
    return fin(c, t, foot)


SC['gren2'] = S_gren2


# ================================================================ 8 small odds: a table of packs, one glows
def S_odds(t, dur=1.86, foot=('CHAOS RISING · ENGLISH BOOSTER PACK', 'ONE CHASE CARD, MANY PACKS')):
    """a heap of packs on the party table; a searching spotlight sweeps, your hand hovers, one pack pops up"""
    c = env_party(t, blur=True) * .55
    c = toon(c, mk(ell, CX, 1350, 760, 520), (.45, .27, .15), ow=10, shade=(830, 1870, .45))
    P = cache('oddspts', lambda: [(CX + r * math.cos(a), 1250 + r * .55 * math.sin(a), d) for r, a, d in
                                  zip(np.random.default_rng(3).uniform(0, 560, 26), np.random.default_rng(4).uniform(0, 2 * math.pi, 26), np.random.default_rng(5).uniform(-40, 40, 26))])
    P = sorted(P, key=lambda q: q[1])
    hi = min(range(len(P)), key=lambda i: abs(P[i][0] - 700) + abs(P[i][1] - 1180))
    sx = lerp(230, P[hi][0], eio(prog(t, 0, .95))) + 60 * math.sin(t * 5) * (1 - prog(t, .6, .95))
    sy = P[hi][1] + 40 * math.sin(t * 3) * (1 - prog(t, .6, .95))
    up = eo3(prog(t, 1.0, 1.35))
    lay = c.copy()
    for k, (x, y, d) in enumerate(P):
        if k == hi: continue
        j = 6 * math.sin(t * 7 + k) * (1 - prog(t, .9, 1.1))
        lay = put_img(lay, P_PACK, x, y + j, 300, 1., d + j * .5, .5)
    spot_ = np.exp(-((gx - sx) ** 2 / 230 ** 2 + (gy - sy) ** 2 / 170 ** 2))
    c = lay * (.55 + .6 * spot_[..., None])
    x, y, d = P[hi]
    c = put_img(c, P_PACK, x, y - 260 * up, 300 * (1 + .35 * up), 1., d * (1 - up), .6, glow=(.9, .7, .3) if up > 0 else None)
    c = screen(c, (cv2.GaussianBlur(mk(poly, [[sx - 40, 0], [sx + 40, 0], [sx + 240, sy], [sx - 240, sy]]), (0, 0), 40) * .25)[..., None] * np.array([1., .9, .6], np.float32))
    c = sparkles(c, t, [(x - 150, y - 420), (x + 150, y - 300), (x - 90, y - 120)], 7, up)
    hx = lerp(sx + 120, x + 150, up); hy = lerp(sy - 150, y - 300, up) + 20 * math.sin(t * 4)
    paint, m, th = mc_hand(c, hx, hy, 15, 1); c = paint(c, m); c = paint(c, th)
    z = lerp(1.0, 1.08, eio(prog(t, 0, dur))); c = cam(c, z, (sx - CX) * .08, (sy - 1100) * .1)
    c = ribbon(c, t, 'THE ODDS ARE SMALL', .2, 400, size=40)
    return fin(c, t, foot)


SC['odds'] = S_odds


# ================================================================ 9 the moment: flash -> polaroid
def _polaroid():
    t = 0.
    c = cache('party', _party_bg).copy()
    c = lights(c, 0.)
    for i, (x, lk) in enumerate(zip((190, 890), ('g1', 'g2'))):
        c, _ = C.draw(c, x, 860, .8, lk, expr='joy', arms='up', **LIT_PARTY)
    c, _ = C.draw(c, CX, 840, .85, 'mc', expr='joy', arms='hold', hold=(CX, 1200), **LIT_PARTY)
    c, _ = card3d(c, P_GRE, CX, 1150, 460, 0, 0, 0, thick=6, shadow=.5)
    c = table(c, 1380)
    ph = c[330:1530, 60:1020]
    ph = cv2.resize(ph, (720, 900)) * 1.05
    im = np.zeros((900 + 60 + 190, 720 + 120, 4), np.float32); im[..., :3] = .97; im[..., 3] = 1
    im[60:960, 60:780, :3] = np.clip(ph, 0, 1)
    tx = _tight(text_rgba('GIFT SWAP · 2026', 40, fill=(40, 40, 40), track=4)); hh, ww = tx.shape[:2]
    y0 = 960 + (190 - hh) // 2; x0 = (840 - ww) // 2
    im[y0:y0 + hh, x0:x0 + ww, :3] = over(im[y0:y0 + hh, x0:x0 + ww, :3], tx, tx[..., 3:4])
    return im


def S_moment(t, dur=1.26, foot=('MEGA GRENINJA EX · SPECIAL ILLUSTRATION RARE', 'THE PULL EVERYONE REMEMBERS')):
    c = env_kraft(t)
    im = cache('polaroid', _polaroid)
    e = eo3(prog(t, .0, .35)); s = lerp(1.05, .82, e) + .01 * t; rot = lerp(-12, -4, e)
    L = warp_rgba(cv2.resize(im, None, fx=s, fy=s), CX + 20 * (1 - e), 860, rot)
    c = c * (1 - cv2.GaussianBlur(np.roll(L[..., 3], 30, 0), (0, 0), 20)[..., None] * .55)
    c = c * (1 - L[..., 3:4]) + L[..., :3] * L[..., 3:4]
    f = 1 - prog(t, 0, .3); c = c * (1 - f) + f
    c = ribbon(c, t, 'EVERYONE REMEMBERS', .3, 1400, size=40)
    return fin(c, t, foot)


SC['moment'] = S_moment


# ================================================================ chapter cards: a present pops open
def S_chap(t, dur=2.09, num='02', l1='FOR YOUR PARTNER', l2='GIFT 02 OF 03', paper='green', box=RED, rib=GOLD, pop=.3, foot=('', ''), tag_at=.45):
    c = env_paper(t, paper)
    c = fill(c, Z() + 1, (0, 0, 0), .25)
    e = eo3(prog(t, pop, pop + .25)); lid = 210 * e; lr = -14 * e
    if t > pop: c = rays(c, CX, 900, .7 * e, t=t)
    c = giftbox(c, CX, 1060, 470, 380, paper=box, rib=rib, lid=lid, lid_rot=lr)
    c = confetti(c, t, pop, CX, 850, 50, int(num))
    sq = 1 + .06 * math.exp(-6 * max(0, t - pop)) * math.sin(max(0, t - pop) * 25)
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z * sq, dx, dy)
    c = big(c, t, 'GIFT ' + num, .05, 420, 150)
    c = gtag(c, t, l1, l2, at=tag_at, y=1380)
    return fin(c, t, foot)


SC['chap'] = S_chap


# ================================================================ budget wallet
def S_wallet(t, dur=.95, txt='BUDGET ~RP1 JUTA', foot=('GIFT 02 · FOR YOUR PARTNER', 'BUDGET ~RP1 JUTA')):
    c = env_paper(t, 'cream')
    p = eo3(prog(t, .0, .3))
    wx, wy = CX, 960
    back = mk(rrect, wx - 330, wy - 220, wx + 330, wy + 220, 40); c = shadow(c, back); c = toon(c, back, (.45, .26, .14))
    for i in range(3):
        nm = Z(); cv2.fillPoly(nm, [np.int32(cv2.boxPoints(((wx - 40 + i * 40, wy - 140 - 160 * p - i * 20), (420, 220), -8 + i * 8)))], 1.)
        c = toon(c, nm, (.55, .75, .55), ow=5); c = fill(c, mk(ell, wx - 40 + i * 40, wy - 140 - 160 * p - i * 20, 50, 50), (.75, .9, .7), .8)
    fr = mk(rrect, wx - 330, wy - 60, wx + 330, wy + 220, 40); c = toon(c, fr, (.55, .33, .18))
    c = toon(c, mk(rrect, wx + 170, wy - 20, wx + 330, wy + 80, 20), (.40, .22, .12), ow=5)
    c = toon(c, mk(ell, wx + 230, wy + 30, 18, 18), GOLD, ow=4)
    z = lerp(1.08, 1.0, eo3(prog(t, 0, .3))); c = cam(c, z)
    c = ribbon(c, t, txt, .08, 1330, size=46)
    return fin(c, t, foot)


SC['wallet'] = S_wallet


# ================================================================ partner + thought bubble of the old binder
def S_thought(t, dur=2.28, foot=('GIFT 02 · FOR YOUR PARTNER', 'THE BINDER FROM ELEMENTARY SCHOOL')):
    c = env_bed(t)
    c, _ = C.draw(c, 330, 1250, 1.15, 'partner', view='back', **LIT_BED)
    b = eo3(prog(t, .25, .65))
    for i, (x, y, r) in enumerate(((500, 1060, 22), (560, 980, 34))):
        if b > i * .3: c = toon(c, mk(ell, x, y, r, r), (.98, .98, .98), ow=6)
    if b > .5:
        k = eo3(prog(b, .5, 1)); cx_, cy_ = 680, 720; s = lerp(.3, 1, k)
        cm = Z()
        for a in range(0, 360, 40):
            ell(cm, cx_ + 250 * s * math.cos(math.radians(a)), cy_ + 190 * s * math.sin(math.radians(a)), 110 * s, 100 * s)
        ell(cm, cx_, cy_, 260 * s, 200 * s)
        c = toon(c, cm, (.98, .98, .98), ow=8)
        if k > .5: c = binder(c, cx_, cy_ + 5 * math.sin(t * 3), 250 * s, 320 * s, k=prog(k, .5, 1), rot=-6)
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z, dx, dy)
    c = ribbon(c, t, 'NEVER SAID A WORD…', .12, 330, size=32, out=1.05)
    c = ribbon(c, t, 'THEIR CHILDHOOD BINDER', 1.15, 330, size=32)
    return fin(c, t, foot)


SC['thought'] = S_thought


# ================================================================ wardrobe doors swing open on the binder
def S_closet(t, dur=1.29, foot=('GIFT 02 · FOR YOUR PARTNER', 'STILL IN THE WARDROBE')):
    c = env_bed(t, blur=True) * .7
    x0, x1, y0, y1 = 140, 940, 360, 1440
    c = toon(c, mk(rect, x0 - 30, y0 - 30, x1 + 30, y1 + 30), (.45, .28, .16), ow=10)
    c = fill(c, mk(rect, x0, y0, x1, y1), (.12, .08, .06))
    c = toon(c, mk(rect, x0, 760, x1, 790), (.55, .36, .22), ow=5)
    for i, col in enumerate([(.8, .3, .3), (.3, .5, .7), (.9, .8, .6), (.35, .6, .4)]):
        x = 260 + i * 180; hg = Z(); cv2.line(hg, (x, 830), (x, 860), 1., 5); c = fill(c, hg, (.7, .7, .7))
        c = toon(c, mk(poly, [[x - 75, 880], [x + 75, 880], [x + 85, 1350], [x - 85, 1350]]), col, ow=6)
    gl = .6 + .2 * math.sin(t * 6)
    c = screen(c, np.exp(-((gx - CX) ** 2 + (gy - 590) ** 2) / 260 ** 2)[..., None] * np.array([.8, .6, .3], np.float32) * gl)
    c = binder(c, CX, 590, 280, 330, rot=-4)
    p = eio(prog(t, .05, .5)); dw = (CX - x0) * (1 - p) + 30 * p
    for sd in (-1, 1):
        if sd < 0: dm = mk(rect, x0, y0, x0 + dw, y1)
        else: dm = mk(rect, x1 - dw, y0, x1, y1)
        c = toon(c, dm, np.array([.62, .40, .24], np.float32) * (1 - .25 * p), ow=8)
        kx = x0 + dw - 40 if sd < 0 else x1 - dw + 40
        c = toon(c, mk(ell, kx, 900, 14, 14), GOLD, ow=4, k=1 - p)
    c = motes(c, t, 9, 60, .6, drift=(10, -20), col=WARM)
    z = lerp(1.0, 1.07, eio(prog(t, 0, dur))); c = cam(c, z, 0, -60 * p)
    c = ribbon(c, t, 'STILL IN THE WARDROBE', .35, 1380, size=34)
    return fin(c, t, foot)


SC['closet'] = S_closet


# ================================================================ option A: 30th Celebration ID box
def S_boxA(t, dur=2.03, foot=('30TH CELEBRATION · BOOSTER BOX', 'INDONESIAN PRINT · POKÉMON TCG')):
    c = env_studio(t)
    e = eo3(prog(t, 0, .45))
    c = rays(c, CX, 1000, .3 * e, t=t)
    c = put_img(c, P_BOXID, CX, lerp(1500, 1000, e) + 8 * math.sin(t * 1.5), 400, 1., 2 * math.sin(t), .6, glow=(.6, .45, .2))
    c = sparkles(c, t, [(260, 820), (820, 860), (330, 1200), (790, 1220)], 4, e)
    z, dx, dy = gaze(t, dur, 1.0, 1.06, 5); c = cam(c, z, dx, dy)
    c = gtag(c, t, 'OPTION A', '30TH CELEBRATION BOX · ID', at=.25, y=420)
    return fin(c, t, foot)


SC['boxA'] = S_boxA


# ================================================================ opening it together
def S_together(t, dur=1.54, foot=('30TH CELEBRATION · BOOSTER BOX', 'OPEN IT TOGETHER')):
    """FPV: face to face with your partner, both of you holding the box, lid lifting between you"""
    c = env_bed(t)
    lid = eo3(prog(t, .25, .75)); lean = eio(prog(t, .1, .7))
    c, _ = C.draw(c, CX, 700 + 20 * lean + 5 * math.sin(t * 2.2), 1.25, 'partner', expr='joy' if t > .55 else 'smile', arms='hold', hold=(CX, 1110 - 60 * lid), gaze=(0, .8), **LIT_BED)
    bx, by = CX, 1230
    c = rays(c, bx, by - 120, .55 * lid, t=t, col=(1., .85, .5))
    c = put_img(c, P_BOXID, bx, by, 300, 1., 0, .5, glow=(.6, .45, .2))
    paint, m, th = mc_hand(c, bx - 300, by + 150, -15, -1); c = paint(c, m); c = paint(c, th)
    paint2, m2, th2 = mc_hand(c, bx + 300, by + 150, 15, 1); c = paint2(c, m2); c = paint2(c, th2)
    c = sparkles(c, t, [(bx - 220, by - 230), (bx + 200, by - 280), (bx, by - 360)], 2, prog(t, .4, .7))
    for i in range(3):
        u = prog(t, .6 + i * .2, 1.5 + i * .2)
        if 0 < u < 1:
            hx_, hy_ = CX + (i - 1) * 220 + 30 * math.sin(t * 3 + i), lerp(1060, 800, u); r = 22
            hm = mk(ell, hx_ - r * .55, hy_, r * .7, r * .7); ell(hm, hx_ + r * .55, hy_, r * .7, r * .7); poly(hm, [[hx_ - r * 1.2, hy_ + 5], [hx_ + r * 1.2, hy_ + 5], [hx_, hy_ + r * 1.6]])
            c = toon(c, hm, (.92, .25, .30), ow=5, k=1 - prog(u, .7, 1))
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z, dx, dy)
    c = ribbon(c, t, 'OPEN IT TOGETHER', .1, 330, size=40)
    return fin(c, t, foot)


SC['together'] = S_together


# ================================================================ option B: Lugia rises through the sunken city
def S_lugia(t, dur=3.01, foot=('LUGIA · 30TH CELEBRATION 173/130 (ID)', 'AQUAPOLIS CLASSIC REPRINT · ILLUS. NAOYO KIMURA')):
    c = env_sea(t)
    e = eo3(prog(t, 0, .6))
    hh = lerp(900, 960, ease(prog(t, 0, dur)))
    sw = Z()
    for i in range(3):
        a0 = t * 140 + i * 120; cv2.ellipse(sw, (CX, 1000), (int(520 + i * 40), int(180 + i * 20)), -8, a0, a0 + 140, 1., 10, cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(sw, (0, 0), 4)[..., None] * np.array([.6, 1., .95], np.float32) * .5 * e)
    c, q = card3d(c, P_LUG, CX, lerp(1900, 1000, e) + 10 * math.sin(t * 1.3), hh, lerp(-.4, .05, e) + .05 * math.sin(t * .8), lerp(.3, .03, e), 0, thick=10, shadow=.5,
                  glow=(.4, .6, .6), sweep=lerp(-.3, 1.3, prog(t, .5, 2.0)))
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 5); c = cam(c, z, dx, dy)
    c = gtag(c, t, 'OPTION B', 'LUGIA · AQUAPOLIS CLASSIC', at=.45, y=400)
    c = ribbon(c, t, 'REPRINTED FOR THE 30TH CELEBRATION', 1.7, 1400, size=26)
    return fin(c, t, foot)


SC['lugia'] = S_lugia


# ================================================================ close-up: the card text is in Bahasa Indonesia
def S_idtext(t, dur=2.05, foot=('LUGIA · 30TH CELEBRATION 173/130 (ID)', 'PRINTED IN BAHASA INDONESIA')):
    c = env_sea(t) * .45
    hh = 2350; f = lerp(.56, .70, eio(prog(t, 0, dur)))
    cy = 880 - (f - .5) * hh
    c, q = card3d(c, P_LUG, CX + 20 * math.sin(t), cy, hh, -.05 + .04 * math.sin(t * .9), .02, 0, thick=10, shadow=.5, sweep=lerp(-.2, 1.2, prog(t, .1, 1.8)))
    c = put_stamp(c, 'BAHASA INDONESIA', CX, 1300, t, .45, rot=-7, size=62, seed=4)
    return fin(c, t, foot)


SC['idtext'] = S_idtext


# ================================================================ balance scale: both ~1 juta
def S_scale(t, dur=1.67, foot=('BOX OR CARD?', 'BOTH AROUND RP1 JUTA')):
    c = env_paper(t, 'green') * .9
    ang = 9 * math.exp(-2.2 * t) * math.cos(7 * t)
    px, py = CX, 640; L = 360; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    c = toon(c, mk(rect, px - 18, py, px + 18, 1400), (.78, .6, .26), ow=7)
    c = toon(c, mk(ell, px, 1420, 220, 50), (.65, .48, .2), ow=8)
    bm = Z(); cv2.line(bm, (int(px - L * ca), int(py - L * sa)), (int(px + L * ca), int(py + L * sa)), 1., 26, cv2.LINE_AA); c = toon(c, bm, (.85, .68, .3), ow=7)
    c = toon(c, mk(ell, px, py, 36, 36), GOLD, ow=6)
    for sd in (-1, 1):
        ex, ey = px + sd * L * ca, py + sd * L * sa; pyy = ey + 380
        st = Z(); cv2.line(st, (int(ex), int(ey)), (int(ex - 150), int(pyy)), 1., 4, cv2.LINE_AA); cv2.line(st, (int(ex), int(ey)), (int(ex + 150), int(pyy)), 1., 4, cv2.LINE_AA)
        c = fill(c, st, INK)
        if sd < 0: c = put_img(c, P_BOXID, ex, pyy - 90, 170, 1., 0, .4)
        else: c, _ = card3d(c, P_LUG, ex, pyy - 160, 330, 0, 0, 0, thick=5, shadow=.4)
        c = toon(c, mk(ell, ex, pyy, 190, 40, 0, 0, 180), (.85, .68, .3), ow=7)
        c = ribbon(c, t, '~RP1 JUTA', .35 + (sd > 0) * .12, pyy + 120, x=ex, size=30)
    z, dx, dy = gaze(t, dur, 1.0, 1.04, 4); c = cam(c, z, dx, dy)
    c = big(c, t, 'SAME BUDGET', .05, 400, 92)
    return fin(c, t, foot)


SC['scale'] = S_scale


# ================================================================ you pick Lugia
def S_pick(t, dur=1.7, foot=('LUGIA · 30TH CELEBRATION 173/130 (ID)', 'YOUR PICK')):
    c = env_kraft(t)
    g = eo3(prog(t, .5, .8))
    c = put_img(c, P_BOXID, 290 - 200 * g, 960, 220, 1 - .6 * g, -4, .5)
    lx = lerp(790, CX, g); lh = lerp(560, 760, g)
    c, q = card3d(c, P_LUG, lx, 960, lh, -.08 * (1 - g), .02, 0, thick=8, shadow=.55, glow=(.5, .45, .2) if g > 0 else None, sweep=lerp(-.3, 1.3, prog(t, .5, 1.4)))
    hp = eo3(prog(t, .05, .45)) * (1 - eo3(prog(t, .6, .9)))
    if hp > 0:
        hx, hy = lx + 40, lerp(2100, 1240, hp)
        c = C.pov_sleeve(c, hx, hy + 120, 1, 'mc', .85)
        c = toon(c, mk(rrect, hx - 95, hy - 40, hx + 95, hy + 120, 45), SKIN)
        c = toon(c, mk(rrect, hx - 22, hy - 200, hx + 22, hy + 10, 22), SKIN, ow=7)
    f = (1 - prog(t, .5, .75)) * (t > .5); c = flash(c, lx, 960, f, 400, 500, .45)
    z = lerp(1.0, 1.06, eio(prog(t, 0, dur))); c = cam(c, z)
    c = put_stamp(c, 'YOUR PICK', CX + 170, 1310, t, .62, rot=-9, size=64, seed=3)
    return fin(c, t, foot)


SC['pick'] = S_pick


# ================================================================ the gift: Lugia next to the old binder
def S_gift2(t, dur=2.94, foot=('LUGIA · 30TH CELEBRATION 173/130 (ID)', 'FROM THEIR CHILDHOOD, NOW IN THEIR LANGUAGE')):
    c = env_bed(t)
    c = binder(c, 820, 1230, 460, 360, opened=True)
    bx, by = 330, 1120
    bm = mk(rect, bx - 240, by - 290, bx + 240, by + 290); c = shadow(c, bm); c = toon(c, bm, RED_D)
    for sd in (-1, 1): c = toon(c, mk(poly, [[bx, by - 250], [bx + sd * 260, by - 330], [bx + sd * 230, by + 40]]), CREAM, ow=5)
    c, q = card3d(c, P_LUG, bx, by - 10 + 6 * math.sin(t * 1.4), 480, .05 * math.sin(t), .02, math.radians(-5), thick=8, shadow=.5, glow=(.4, .35, .2), sweep=lerp(-.3, 1.3, prog(t, .3, 1.8)))
    c = sparkles(c, t, [(bx - 150, by - 260), (bx + 170, by - 120), (bx - 120, by + 220), (820, 1060)], 5)
    z, dx, dy = gaze(t, dur, 1.0, 1.06, 5); c = cam(c, z, dx, dy)
    c = gtag(c, t, 'FROM THEIR CHILDHOOD', 'NOW IN BAHASA INDONESIA', at=1.3, y=440)
    return fin(c, t, foot)


SC['gift2'] = S_gift2


# ================================================================ gift 03: alone among gifts for everyone else
def S_alone(t, dur=2.8, foot=('GIFT 03 · FOR YOU', 'THE ONE WE ALWAYS FORGET')):
    c = env_bed(t) * .5
    c = screen(c, np.exp(-((gx - CX) ** 2 / 380 ** 2 + (gy - 1180) ** 2 / 260 ** 2))[..., None] * np.array([.45, .36, .22], np.float32))
    c, _ = C.draw(c, CX, 990, .62, 'mc', expr='sad', arms='hold', hold=(CX, 1250), gaze=(0, 1), light=(.4, -1), rimc=(1., .85, .6), rimk=.35)
    c = put_img(c, P_BOXID, CX, 1275, 70, 1., 0, .3) if False else c
    gifts = [(150, 1250, 170, RED, GOLD, 'MOM'), (330, 1330, 150, GRN, CREAM, 'DAD'), (760, 1320, 160, GOLD, RED, 'RARA'), (930, 1240, 150, (.25, .5, .85), CREAM, 'DIMAS'),
             (220, 1470, 190, (.85, .45, .55), GOLD, 'SASA'), (870, 1460, 190, RED, CREAM, 'TEAM'), (560, 1500, 140, GRN, GOLD, 'BOSS')]
    for (x, y, w_, pc, rb, nm) in gifts:
        c = giftbox(c, x, y, w_, w_ * .8, paper=pc, rib=rb, bow=True)
        tg = mk(rrect, x + w_ * .1, y - w_ * .05, x + w_ * .1 + 96, y + w_ * .05 + 30, 8); c = toon(c, tg, KRAFT, ow=4)
        c = put_c(c, _tight(text_rgba(nm, 20, fill=(60, 34, 18), track=2)), x + w_ * .1 + 48, y + w_ * .05 + 2)
    # the lone blank tag on the floor in front
    c = put_rgba(c, cv2.resize(cache('tagq', lambda: _tag_img('TO: ?', None)), None, fx=.45, fy=.45), CX + 30, 1350)
    c = snow(c, t, 5, 50, .7, 50, (2, 5), mask=cache('winb', lambda: mk(rect, 646, 386, 984, 794)))
    z = lerp(1.0, 1.16, eio(prog(t, 0, dur))); c = cam(c, z, 0, 140 * eio(prog(t, 0, dur)))
    c = gtag(c, t, 'GIFT 03', 'FOR EVERYONE… BUT YOU?', at=.35, y=420)
    return fin(c, t, foot)


SC['alone'] = S_alone


# ================================================================ "to: you" tag flip
def S_tome(t, dur=1.59, foot=('GIFT 03 · FOR YOU', 'THE ONE YOU ALWAYS FORGET')):
    c = env_paper(t, 'gold') * .85
    p = prog(t, .1, .5); sx = abs(math.cos(math.pi * p)); front = p < .5
    im = cache('tagbig' + str(front), lambda: _tag_img('TO: ?' if front else 'TO: YOU', 'GIFT 03 OF 03' if front else 'FROM: YOU'))
    s = 1.5; im2 = cv2.resize(im, None, fx=s * max(.02, sx), fy=s)
    c, _ = C.draw(c, CX, 1060, 1.15, 'mc', expr='wow' if front else 'grin', arms='point', gaze=(0, -1) if front else (0, .3), light=(0, -1), rimc=(1., .9, .6), rimk=.6)
    im2 = cv2.resize(im2, None, fx=.8, fy=.8)
    sh = im2.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(im2[..., 3], (0, 0), 16) * .6
    c = put_rgba(c, sh, CX + 16, 560 + 24); c = put_rgba(c, im2, CX, 560 + 10 * math.sin(t * 2))
    if not front: c = confetti(c, t, .5, CX, 900, 50, 9)
    c = sparkles(c, t, [(200, 500), (880, 620), (220, 900), (860, 880)], 8, prog(t, .5, .7))
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z, dx, dy)
    return fin(c, t, foot)


SC['tome'] = S_tome


# ================================================================ bonus notification
def S_bonus(t, dur=1.2, foot=('GIFT 03 · FOR YOU', 'YEAR-END BONUS')):
    c = env_bed(t, blur=True) * .55
    c = C.pov_sleeve(c, 760, 1500, 1, 'mc', 1.)
    c, (x0, y0, x1, y1), sm = phone(c, CX, 980, 620, 1180, scr=(.10, .11, .12))
    c = toon(c, mk(ell, 830, 1300, 70, 110, -20), SKIN, ow=7)
    c = fill(c, sm * np.exp(-((gx - CX) ** 2 + (gy - 700) ** 2) / 500 ** 2), (.35, .25, .15), .6)
    c = put_c(c, text_rgba('20:45', 150), CX, y0 + 230, .95)
    c = put_c(c, text_rgba('DECEMBER', 30, track=8), CX, y0 + 340, .7)
    for i, (a1, a2, at) in enumerate((('YEAR-END BONUS', 'Received · just now', .08), ('CHRISTMAS BUDGET', 'Unlocked · ~Rp10 juta', .45))):
        e = eo3(prog(t, at, at + .25))
        if e <= 0: continue
        yy = lerp(y0 - 120, y0 + 470 + i * 190, e)
        nm = mk(rrect, x0 + 24, yy - 75, x1 - 24, yy + 75, 32); c = shadow(c, nm, 0, 12, 12, .5 * e); c = fill(c, nm, (.97, .97, .96), e)
        c = fill(c, mk(rrect, x0 + 50, yy - 45, x0 + 140, yy + 45, 20), [GRN, RED][i], e)
        c = put_c(c, _tight(text_rgba('+' if i == 0 else '★', 50)), x0 + 95, yy, e)
        t1 = _tight(text_rgba(a1, 30, fill=(20, 20, 20), track=2)); c = put_rgba(c, t1, x0 + 170 + t1.shape[1] / 2, yy - 22, e)
        t2 = _tight(text_rgba(a2, 24, fill=(100, 100, 100))); c = put_rgba(c, t2, x0 + 170 + t2.shape[1] / 2, yy + 24, e)
    c = confetti(c, t, .5, CX, 800, 40, 4)
    z = lerp(1.05, 1.0, eo3(prog(t, 0, .4))); c = cam(c, z)
    return fin(c, t, foot)


SC['bonus'] = S_bonus


# ================================================================ budget 10 juta counter
def S_budget10(t, dur=1.5, foot=('GIFT 03 · FOR YOU', 'BUDGET ~RP10 JUTA')):
    c = env_paper(t, 'dred')
    c = rays(c, CX, 900, .45, t=t, col=(1., .8, .4))
    n = int(round(lerp(0, 10, eo3(prog(t, .0, .75)))))
    tx = text_rgba(f'~RP{n} JUTA', 150); s = 1 + .08 * math.exp(-8 * max(0, t - .75)) * (t > .75)
    sh = tx.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(tx[..., 3], (0, 0), 14) * .8
    c = put_c(c, sh, CX + 8, 930, 1., s); c = put_c(c, tx, CX, 920, 1., s)
    c = ribbon(c, t, 'BUDGET', .05, 720, size=40, col=GRN)
    c = confetti(c, t, .75, CX, 900, 60, 6)
    c = motes(c, t, 5, 80, .7, col=np.array([1., .85, .4], np.float32))
    return fin(c, t, foot)


SC['budget10'] = S_budget10


# ================================================================ boxes stack into a tower
def _aisle():
    """toy-store aisle in one-point perspective, shelves stacked with booster boxes"""
    vx, vy = CX, 760
    c = np.broadcast_to(np.array([.93, .88, .78], np.float32), (H, W, 3)).copy()
    c = fill(c, mk(poly, [[vx - 150, vy + 120], [vx + 150, vy + 120], [W + 400, H], [-400, H]]), (.78, .70, .58))
    for k in range(1, 9):  # floor tiles
        y = vy + 120 + (H - vy - 120) * (k / 8) ** 1.8; ln = Z(); cv2.line(ln, (0, int(y)), (W, int(y)), 1., 3); c = fill(c, ln, (.6, .52, .42), .5)
    c = fill(c, mk(rect, vx - 150, vy - 260, vx + 150, vy + 120), (.55, .14, .12))  # back wall banner
    c = put_c(c, text_rgba('SALE', 70, fill=(250, 240, 220), track=6), vx, vy - 70, 1.)
    for sd in (-1, 1):
        x0 = vx + sd * 150; x1 = W / 2 + sd * (W / 2 + 60)
        wall = mk(poly, [[x0, vy - 260], [x1, -200], [x1, H + 50], [x0, vy + 120]]); c = toon(c, wall, (.62, .40, .24), ow=8)
        rows = 6
        for r in range(rows):
            for k in range(5):
                u0 = k / 5; u1 = (k + .92) / 5
                def P(u, v):  # u along depth (0 near vanishing), v row height fraction
                    x = lerp(x0, x1, u ** 1.6); top = lerp(vy - 260, -200, u ** 1.6); bot = lerp(vy + 120, H + 50, u ** 1.6)
                    return x, lerp(top, bot, v)
                v0 = (r + .04) / rows; v1 = (r + .97) / rows
                pts = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                bw_ = abs(xs[1] - xs[0]); bh = (ys[3] - ys[0]) * .9
                if bw_ < 8 or bh < 8: continue
                im = rgba([P_BOXCR, P_BOXID][(r + k) % 2], max(8, int(bh)))
                ww = im.shape[1]; scale = min(1., bw_ / ww)
                c = put_rgba(c, im, (xs[0] + xs[1]) / 2, (ys[0] + ys[3]) / 2, .95, scale)
            sl = Z(); a_ = P(0, (r + 1) / rows); b_ = P(1, (r + 1) / rows); cv2.line(sl, (int(a_[0]), int(a_[1])), (int(b_[0]), int(b_[1])), 1., 10, cv2.LINE_AA); c = fill(c, sl, (.40, .24, .14))
    return np.clip(c, 0, 1).astype(np.float32)


def S_tower(t, dur=1.68, foot=('AS MANY BOXES AS POSSIBLE?', 'CHAOS RISING · 30TH CELEBRATION')):
    """FPV: you push a shopping cart down a toy-store aisle, booster boxes keep landing in it"""
    z = lerp(1.0, 1.12, eio(prog(t, 0, dur))); bob = 5 * math.sin(t * 9)
    bg = cache('aisle_bl', lambda: cv2.GaussianBlur(_aisle(), (0, 0), 7) * .72)
    c = cam(bg, z, 0, -40 + bob, 0, 760)
    c = screen(c, np.exp(-((gx - CX) ** 2 / 500 ** 2 + (gy - 1050) ** 2 / 500 ** 2))[..., None] * np.array([.35, .25, .12], np.float32))
    bx0, bx1, by0, by1 = 130, 950, 980, 1400
    # basket back + side walls (behind the boxes)
    bkm = mk(poly, [[bx0 + 60, by0 + 80], [bx1 - 60, by0 + 80], [bx1 - 110, by1 - 40], [bx0 + 110, by1 - 40]])
    c = fill(c, bkm, (.18, .18, .2), .35)
    gw = Z()
    for k in range(10): xx = lerp(bx0 + 60, bx1 - 60, k / 9); cv2.line(gw, (int(xx), by0 + 80), (int(lerp(bx0 + 110, bx1 - 110, k / 9)), by1 - 40), 1., 4, cv2.LINE_AA)
    for k in range(5): yy = lerp(by0 + 80, by1 - 40, k / 4); cv2.line(gw, (int(bx0 + 60 + 50 * k / 4), int(yy)), (int(bx1 - 60 - 50 * k / 4), int(yy)), 1., 4, cv2.LINE_AA)
    cv2.line(gw, (bx0 + 60, by0 + 80), (bx1 - 60, by0 + 80), 1., 10, cv2.LINE_AA)
    c = fill(c, gw * bkm + gw * 0, (.62, .63, .66), .9)
    drops = [(P_BOXID, 170, 395, 1210, 0), (P_BOXID, 170, 685, 1210, 0), (P_BOXCR, 220, 445, 1020, 0), (P_BOXCR, 220, 635, 1020, 0), (P_BOXID, 160, 540, 865, 0)]
    n = 0; shake = 0.
    for i, (nm, h_, x, y, r) in enumerate(drops):
        at = .1 + i * .22; e = prog(t, at - .2, at)
        if e <= 0: continue
        if t >= at: n += 1; shake += 6 * math.exp(-14 * (t - at))
        u = max(0., t - at); sq = 1 + .06 * math.exp(-10 * u) * math.sin(u * 40)
        c = put_img(c, nm, x, lerp(-250, y, e * e), h_ * sq, 1., (1 - e) * 20 * (1 if i % 2 else -1), .45)
        if 0 < u < .22: c = burst_lines(c, x, y - h_ * .45, 1 - u / .22, n=12, r0=h_ * .45, r1=h_ * .85, seed=i)
    # wire grid over the front of the basket
    wg = Z()
    for k in range(9):
        x = lerp(bx0 + 70, bx1 - 70, k / 8); xt = lerp(bx0, bx1, k / 8); cv2.line(wg, (int(xt), by0 + 230), (int(x), by1), 1., 7, cv2.LINE_AA)
    for k in range(4):
        y = lerp(by0 + 230, by1, k / 3); cv2.line(wg, (int(bx0 + 70 * k / 3), int(y)), (int(bx1 - 70 * k / 3), int(y)), 1., 7, cv2.LINE_AA)
    cv2.line(wg, (bx0, by0 + 230), (bx1, by0 + 230), 1., 14, cv2.LINE_AA)
    c = fill(c, wg, (.75, .76, .78)); c = fill(c, np.clip(cv2.dilate(wg, np.ones((5, 5), np.uint8)) - wg, 0, 1), INK, .8)
    hb = mk(rrect, 40, 1430, 1040, 1490, 28); c = toon(c, hb, RED, ow=8)
    for hx in (250, 830):  # your fists gripping the handle, sleeves running off the bottom
        c = C.pov_sleeve(c, hx, 1500, -1 if hx < CX else 1, 'mc', .95)
        c = toon(c, mk(rrect, hx - 105, 1395, hx + 105, 1530, 50), SKIN, ow=8)
        for f in range(4):
            fm = Z(); cv2.ellipse(fm, (int(hx - 72 + f * 48), 1405), (26, 34), 0, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, fm, SKIN, ow=6)
    if shake: c = cam(c, 1., shake * math.sin(t * 70), shake * .6 * math.cos(t * 60))
    c = ribbon(c, t, 'AS MANY BOXES AS YOU CAN?', .05, 400, size=36)
    if n: c = ribbon(c, t, f'BOX ×{n}', .1, 640, size=36, col=GRN)
    return fin(c, t, foot)


SC['tower'] = S_tower


# ================================================================ or one dream card
def S_one(t, dur=1.68, foot=('OR ONE DREAM CARD?', 'GIFT 03 · FOR YOU')):
    c = env_night(t) * .25
    cone = mk(poly, [[CX - 60, 0], [CX + 60, 0], [CX + 420, 1500], [CX - 420, 1500]])
    c = screen(c, cv2.GaussianBlur(cone, (0, 0), 30)[..., None] * np.array([.45, .40, .3], np.float32))
    c = screen(c, np.exp(-((gx - CX) ** 2 / 420 ** 2 + (gy - 1480) ** 2 / 80 ** 2))[..., None] * np.array([.6, .5, .35], np.float32))
    cb = cache('cb32', _cardback)
    c, _ = card3d(c, None, CX, 1000 + 10 * math.sin(t * 1.5), 780, .5 * math.sin(t * 1.4), .04, 0, img=cb, thick=8, shadow=.5, glow=(.3, .25, .15))
    z, dx, dy = gaze(t, dur, 1.0, 1.06, 4); c = cam(c, z, dx, dy)
    c = big(c, t, 'ONE DREAM CARD?', .2, 420, 92)
    return fin(c, t, foot)


SC['one'] = S_one


# ================================================================ Umbreon under the moon
def S_umb(t, dur=2.17, foot=('UMBREON EX · SV8A 217/187 (JP)', 'SPECIAL ART RARE · ILLUS. YASHIRO NANACO')):
    c = env_night(t)
    e = eo3(prog(t, 0, .5))
    rm = Z()
    for i in range(3):
        u = (t * .6 + i / 3) % 1; cv2.circle(rm, (CX, 960), int(300 + 500 * u), 1. - u, 6, cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(rm, (0, 0), 3)[..., None] * np.array([1., .85, .35], np.float32) * .5 * e)
    hh = lerp(940, 1000, ease(prog(t, 0, dur)))
    c, q = card3d(c, P_UMB, CX, lerp(1900, 980, e) + 8 * math.sin(t * 1.3), hh, lerp(.35, -.05, e), lerp(.3, .03, e), lerp(.08, 0, e), thick=10, shadow=.5,
                  glow=(.5, .42, .15), sweep=lerp(-.3, 1.3, prog(t, .5, 1.9)))
    f = (1 - prog(t, .45, .75)) * (t > .45); c = flash(c, CX, 980, f, 600, 700, .5)
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z, dx, dy)
    c = gtag(c, t, 'UMBREON EX', 'SPECIAL ART RARE · JAPANESE', at=.5, y=400)
    return fin(c, t, foot)


SC['umb'] = S_umb


# ================================================================ macro over the art: Yashiro Nanaco
def S_nanaco(t, dur=2.29, foot=('UMBREON EX · SV8A 217/187 (JP)', 'SPECIAL ART RARE · ILLUS. YASHIRO NANACO')):
    c = env_night(t) * .4
    p = eio(prog(t, 0, dur)); hh = lerp(2000, 2150, p)
    c, q = card3d(c, P_UMB, lerp(620, 470, p), lerp(1240, 820, p), hh, -.04 + .03 * math.sin(t), .02, 0, thick=10, shadow=.5, sweep=lerp(-.2, 1.2, prog(t, .1, 2.0)))
    c = ribbon(c, t, 'ILLUSTRATED BY YASHIRO NANACO', .25, 1390, size=30)
    return fin(c, t, foot)


SC['nanaco'] = S_nanaco


# ================================================================ price tag tied to the card
def S_price(t, dur=1.63, foot=('UMBREON EX · SV8A 217/187 (JP)', 'PRICE ON KARD AVENUE · DEC 2026')):
    c = env_kraft(t)
    c, q = card3d(c, P_UMB, CX, 900, 880, 0, 0, math.radians(4 + 1.5 * math.sin(t)), thick=6, shadow=.6, sweep=lerp(-.3, 1.3, prog(t, .1, 1.4)))
    z, dx, dy = gaze(t, dur, 1.0, 1.06, 4); c = cam(c, z, dx, dy)
    c = gtag(c, t, '~RP7–8 JUTA', 'ON KARD AVENUE', at=.15, y=1320, x=600)
    return fin(c, t, foot)


SC['price'] = S_price


# ================================================================ phone gallery full of saved screenshots
def S_gallery(t, dur=2.7, foot=('UMBREON EX · SPECIAL ART RARE', 'SAVED IN YOUR GALLERY FOR YEARS')):
    c = env_bed(t, blur=True) * .5
    c = C.pov_sleeve(c, 790, 1520, 1, 'mc', 1.)
    c, (x0, y0, x1, y1), sm = phone(c, CX, 990, 660, 1260)
    scr = np.ones((H, W, 3), np.float32) * .97
    off = lerp(0, 520, eio(prog(t, .2, dur)))
    tw = (x1 - x0 - 40) / 3
    for j in range(9):
        for i in range(3):
            xx = x0 + 20 + tw * (i + .5); yy = y0 + 250 + j * (tw * 1.3) - off + tw * .65
            if yy < y0 - 300 or yy > y1 + 300: continue
            if (i + j) % 4 != 3:
                scr, _ = card3d(scr, P_UMB, xx, yy, tw * 1.2, 0, 0, 0, thick=0, shadow=0.)
                hm = mk(ell, xx + tw * .32, yy + tw * .45, 16, 14); scr = fill(scr, hm, (.9, .2, .25))
            else: scr = fill(scr, mk(rect, xx - tw * .45, yy - tw * .6, xx + tw * .45, yy + tw * .6), (.80, .82, .84))
    hd = mk(rect, x0, y0, x1, y0 + 190); scr = fill(scr, hd, (.97, .97, .96))
    scr = put_rgba(scr, _tight(text_rgba('Saved', 54, fill=(20, 20, 20))), x0 + 150, y0 + 130)
    scr = put_rgba(scr, _tight(text_rgba('1,284 items', 24, fill=(120, 120, 120))), x1 - 120, y0 + 138)
    c = c * (1 - sm[..., None]) + scr * sm[..., None]
    c = toon(c, mk(ell, 870, 1330, 70, 110, -20), SKIN, ow=7)
    th_ = Z(); cv2.ellipse(th_, (int(lerp(760, 700, (math.sin(t * 5) + 1) / 2)), 1240), (30, 55), -30, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, th_, SKIN, ow=6)
    z, dx, dy = gaze(t, dur, 1.0, 1.04, 4); c = cam(c, z, dx, dy)
    return fin(c, t, foot)


SC['gallery'] = S_gallery


# ================================================================ now it is in your hands
def S_hold(t, dur=2.45, foot=('UMBREON EX · SPECIAL ART RARE', 'NOW IT IS YOURS')):
    c = env_bed(t, blur=True) * .8
    c = rays(c, CX, 900, .3, t=t, col=(1., .85, .5))
    hh = 900; cx, cy = CX, 900 + 8 * math.sin(t * 1.3); w = hh * .716
    paint, m, th = mc_hand(c, cx - w / 2 - 40, cy + 220, -10, -1); paint2, m2, th2 = mc_hand(c, cx + w / 2 + 40, cy + 220, 10, 1)
    c = paint(c, m); c = paint2(c, m2)
    c, q = card3d(c, P_UMB, cx, cy, hh, .08 * math.sin(t * .9), .03, 0, thick=10, shadow=.5, glow=(.5, .42, .2), sweep=lerp(-.3, 1.3, prog(t, .2, 1.8)))
    c = paint(c, th); c = paint2(c, th2)
    f = (1 - prog(t, 0, .3)); c = flash(c, cx, cy, f, 700, 800, .5)
    c = sparkles(c, t, [(cx - 380, cy - 400), (cx + 380, cy - 300), (cx - 360, cy + 380), (cx + 360, cy + 420)], 6)
    z, dx, dy = gaze(t, dur, 1.0, 1.06, 5); c = cam(c, z, dx, dy)
    c = ribbon(c, t, 'FINALLY IN YOUR HANDS', .9, 1400, size=34)
    return fin(c, t, foot)


SC['hold'] = S_hold


# ================================================================ snow globe: Christmas is days away
def S_days(t, dur=1.4, foot=('CHRISTMAS IS DAYS AWAY', 'MERRY CHRISTMAS FROM KARD AVENUE')):
    c = env_party(t, blur=True) * .45
    gx0, gy0, R = CX, 960, 330; rot = 6 * math.exp(-3 * t) * math.sin(t * 14)
    inner = np.broadcast_to(np.array([.20, .38, .45], np.float32) * (1 - (gy[..., None] - 630) / 700 * .4), (H, W, 3)).copy()
    inner = toon(inner, mk(ell, gx0, gy0 + 260, 300, 90), (.97, .97, .98), ow=6)
    for i, (yb, wd, ht) in enumerate([(1190, 150, 200), (1060, 120, 180), (940, 90, 160)]):
        inner = toon(inner, mk(poly, [[gx0 - wd, yb], [gx0 + wd, yb], [gx0, yb - ht]]), GRN, ow=6)
    inner = toon(inner, mk(ell, gx0, 780, 26, 26), GOLD, ow=5)
    inner = snow(inner, t * 2.5, 13, 120, 1., 120 * (1 + 3 * math.exp(-2 * t)), (3, 9))
    gm = mk(ell, gx0, gy0, R, R)
    M = cv2.getRotationMatrix2D((gx0, 1330), rot, 1.)
    inner = cv2.warpAffine(inner, M, (W, H), borderMode=cv2.BORDER_REFLECT); gm2 = cv2.warpAffine(gm, M, (W, H))
    c = shadow(c, gm2, 10, 30, 30, .5)
    c = c * (1 - gm2[..., None]) + inner * gm2[..., None]
    ol = np.clip(cv2.dilate(gm2, np.ones((9, 9), np.uint8)) - gm2, 0, 1); c = fill(c, ol, INK)
    hl = Z(); cv2.ellipse(hl, (gx0 - 140, gy0 - 150), (60, 150), 35, 0, 360, 1., -1, cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(cv2.warpAffine(hl, M, (W, H)), (0, 0), 8)[..., None] * .5)
    base = mk(poly, [[gx0 - 300, 1250], [gx0 + 300, 1250], [gx0 + 360, 1420], [gx0 - 360, 1420]]); c = toon(c, cv2.warpAffine(base, M, (W, H)), (.50, .28, .15), ow=8)
    c = big(c, t, 'CHRISTMAS IS', .05, 380, 96); c = big(c, t, 'DAYS AWAY', .15, 500, 96)
    return fin(c, t, foot)


SC['days'] = S_days


# ================================================================ card or box: diagonal ribbon split
def S_vs(t, dur=2.55, foot=('THE CARD OR THE BOX?', 'TELL US IN THE COMMENTS')):
    """POV: one hand holds the Umbreon (the sure thing), the other the Chaos Rising box (full of surprises); you weigh them"""
    c = env_party(t, blur=True) * .5
    w1 = eo3(prog(t, .05, .4)); w2 = eo3(prog(t, 1.2, 1.55))
    # weighing: card hand rises first, then the box hand takes over
    bal = lerp(-1, 1, eio(prog(t, 1.1, 1.6)))
    lyc = 820 + 90 * bal + 10 * math.sin(t * 2.3); lyb = 1000 - 90 * bal + 10 * math.sin(t * 2.1 + 1)
    c = screen(c, np.exp(-((gx - 300) ** 2 + (gy - lyc) ** 2) / 380 ** 2)[..., None] * np.array([.55, .45, .18], np.float32) * w1 * (1.2 - .5 * w2))
    c = screen(c, np.exp(-((gx - 790) ** 2 + (gy - lyb) ** 2) / 380 ** 2)[..., None] * np.array([.25, .45, .6], np.float32) * w2)
    # left hand: the card
    if w1 > 0:
        cx_ = lerp(-300, 310, w1)
        paint, m, th = mc_hand(c, cx_ - 230, lyc + 260, -10, -1); c = paint(c, m)
        c, _ = card3d(c, P_UMB, cx_, lyc, 640, .12 * math.sin(t * 1.3) - .1, .03, math.radians(-6), thick=8, shadow=.5, glow=(.5, .42, .15), sweep=lerp(-.3, 1.3, prog(t, .2, 1.4)))
        c = paint(c, th)
        rm = Z(); cv2.circle(rm, (int(cx_), int(lyc)), int(380 + 30 * math.sin(t * 3)), 1., 6, cv2.LINE_AA)
        c = screen(c, cv2.GaussianBlur(rm, (0, 0), 6)[..., None] * np.array([1., .85, .4], np.float32) * .5 * w1)
    # right hand: the box, shaking with surprises, light leaking out
    if w2 > 0:
        bx = lerp(1400, 790, w2); u = max(0, t - 1.55); jig = 6 * math.sin(t * 40) * math.exp(-3 * u) * (t > 1.55)
        paint2, m2, th2 = mc_hand(c, bx + 220, lyb + 230, 10, 1); c = paint2(c, m2)
        c = rays(c, bx, lyb - 150, .45 * w2, n=10, col=(.7, .85, 1.), t=t)
        c = put_img(c, P_BOXCR, bx + jig, lyb, 480, 1., 5 + jig * .3, .5, glow=(.3, .45, .6))
        c = paint2(c, th2)
        rg = np.random.default_rng(int(t * 10) + 3)
        for k in range(8):
            q = ((t * 1.4 + k / 8) % 1)
            c = sparkle(c, bx + rg.uniform(-200, 200) * 0 + 220 * math.cos(k * 2.4) * q, lyb - 200 - 300 * q, 22, (1 - q) * w2, (.8, .9, 1.))
    for at, x, y in ((.3, 300, 820), (1.45, 790, 1000)):
        f = (1 - prog(t, at, at + .25)) * (t > at); c = flash(c, x, y, f, 380, 460, .4)
    z, dx, dy = gaze(t, dur, 1.0, 1.05, 4); c = cam(c, z, dx + lerp(-60, 60, eio(prog(t, .9, 1.6))), dy)
    return fin(c, t, foot)


SC['vs'] = S_vs


# ================================================================ comments roll in
COMMENTS = [('rara.collects', 'CARD. no debate.', (.85, .3, .3)), ('dimas_tcg', 'box!! the rip IS the gift', (.3, .55, .8)), ('nadia.pkmn', 'umbreon or nothing', (.35, .6, .4)),
            ('kevin_k', 'card > box, every time', (.9, .7, .25)), ('sasa', 'why not both?', (.6, .35, .6))]


def S_comment(t, dur=3.14, foot=('CARD OR BOX?', 'WRITE YOUR PICK IN THE COMMENTS')):
    c = env_party(t, blur=True) * .5
    c, (x0, y0, x1, y1), sm = phone(c, CX, 1000, 700, 1300)
    c = put_rgba(c, _tight(text_rgba('Comments', 44, fill=(20, 20, 20))), x0 + 160, y0 + 110, 1.)
    c = fill(c, mk(rect, x0 + 20, y0 + 165, x1 - 20, y0 + 168), (.85, .85, .85))
    for i, (nm, tx, col) in enumerate(COMMENTS):
        at = .15 + i * .42; e = eo3(prog(t, at, at + .25))
        if e <= 0: continue
        yy = y0 + 260 + i * 170 + 30 * (1 - e)
        c = fill(c, mk(ell, x0 + 80, yy, 38, 38), col, e)
        n_ = _tight(text_rgba(nm, 24, fill=(120, 120, 120))); c = put_rgba(c, n_, x0 + 140 + n_.shape[1] / 2, yy - 22, e)
        t_ = _tight(text_rgba(tx, 32, fill=(20, 20, 20))); c = put_rgba(c, t_, x0 + 140 + t_.shape[1] / 2, yy + 22, e)
        hm = mk(ell, x1 - 60, yy, 14, 12); c = fill(c, hm, (.9, .2, .25) if i % 2 == 0 else (.75, .75, .75), e)
    ib = mk(rrect, x0 + 30, y1 - 130, x1 - 30, y1 - 40, 45); c = fill(c, ib, (.93, .93, .93))
    full = 'Card or box? I pick…'; n = int(len(full) * prog(t, 1.9, 2.9))
    ty = _tight(text_rgba(full[:n] + ('|' if int(t * 4) % 2 == 0 else ' '), 30, fill=(60, 60, 60))) if n else _tight(text_rgba('Add a comment…', 30, fill=(150, 150, 150)))
    c = put_rgba(c, ty, x0 + 70 + ty.shape[1] / 2, y1 - 85)
    z, dx, dy = gaze(t, dur, 1.0, 1.04, 4); c = cam(c, z, dx, dy)
    return fin(c, t, foot)


SC['comment'] = S_comment


# ================================================================ every gift is on the Kard Avenue app
def S_app(t, dur=2.91, foot=('FIND EVERY GIFT ON THE KARD AVENUE APP', 'APP STORE · GOOGLE PLAY')):
    c = env_paper(t, 'red') * .8
    c, (x0, y0, x1, y1), sm = phone(c, CX, 1000, 680, 1280, scr=(.06, .06, .06))
    lg = rgba('07_kard_logo.png'); lg = cv2.resize(lg, (int(lg.shape[1] * 46 / lg.shape[0]), 46))
    c = put_rgba(c, lg, CX, y0 + 120)
    sb = mk(rrect, x0 + 30, y0 + 175, x1 - 30, y0 + 255, 40); c = fill(c, sb, (.16, .16, .16))
    c = put_rgba(c, _tight(text_rgba('Search cards, packs, boxes', 26, fill=(150, 150, 150))), x0 + 250, y0 + 215)
    items = [(P_PACK, 'CHAOS RISING', 'English booster pack'), (P_LUG, 'LUGIA 173/130', '30th Celebration · ID'), (P_UMB, 'UMBREON EX SAR', 'Terastal Festival · JP')]
    for i, (img, a1, a2) in enumerate(items):
        at = .25 + i * .3; e = eo3(prog(t, at, at + .3))
        if e <= 0: continue
        yy = y0 + 420 + i * 270; dx = 700 * (1 - e)
        tm = mk(rrect, x0 + 30 + dx, yy - 115, x1 - 30 + dx, yy + 115, 26); c = fill(c, tm, (.97, .97, .96))
        im = rgba(img, 200)
        c = put_rgba(c, im, x0 + 120 + dx, yy)
        t1 = _tight(text_rgba(a1, 32, fill=(15, 15, 15), track=2)); c = put_rgba(c, t1, x0 + 230 + dx + t1.shape[1] / 2, yy - 24)
        t2 = _tight(text_rgba(a2, 22, fill=(110, 110, 110))); c = put_rgba(c, t2, x0 + 230 + dx + t2.shape[1] / 2, yy + 22)
    c = snow(c, t, 21, 70, .6, 80)
    z, dx_, dy = gaze(t, dur, 1.0, 1.04, 4); c = cam(c, z, dx_, dy)
    return fin(c, t, foot)


SC['app'] = S_app


# ================================================================ v2 shot 33: two display plinths, no hands
def _plinth(c, x, top, w, velvet=(.62, .10, .12), k=1.):
    """round pedestal: cream column, gold trim, red velvet cushion top"""
    hgt = 330
    col = mk(rect, x - w * .42, top + 30, x + w * .42, top + hgt)
    c = shadow(c, col, 30, 10, 30, .35)
    c = toon(c, col, (.93, .88, .80), ow=6, shade=None)
    # column shading (cylinder): darker at the sides, light on the left
    sh = np.clip(np.abs(gx - (x - w * .1)) / (w * .42), 0, 1) ** 2
    c = c * (1 - (col * sh * .38)[..., None]) 
    for yy, hh_ in ((top + 30, 26), (top + 120, 10)):
        g = mk(rect, x - w * .44, yy, x + w * .44, yy + hh_); c = toon(c, g, GOLD * .95, ow=4)
    # cushion top (ellipse) with soft highlight
    cu = mk(ell, x, top + 14, w * .5, w * .13); c = toon(c, cu, velvet, ow=6)
    hl = np.exp(-((gx - (x - w * .12)) ** 2 / (w * .22) ** 2 + (gy - (top + 6)) ** 2 / (w * .05) ** 2))
    c = screen(c, (hl * cu)[..., None] * np.array([.5, .25, .25], np.float32))
    return c


def _spot(c, x, top, k, col=(1., .9, .65)):
    if k <= 0: return c
    # cone of light from above + pool on the cushion
    cone = np.clip(1 - np.abs(gx - x) / (120 + (gy + 200) * .28), 0, 1) * (gy < top + 40)
    cone = cv2.GaussianBlur(cone.astype(np.float32), (0, 0), 25)
    c = screen(c, cone[..., None] * np.array(col, np.float32) * .22 * k)
    pool = np.exp(-((gx - x) ** 2 / 260 ** 2 + (gy - top) ** 2 / 60 ** 2))
    return screen(c, pool[..., None] * np.array(col, np.float32) * .35 * k)


def S_vs2(t, dur=2.95, foot=('THE CARD OR THE BOX?', 'TELL US IN THE COMMENTS')):
    """card on a display plinth (the sure thing) vs the box on its plinth, light leaking out (full of surprises)"""
    c = env_party(t, blur=True) * .42
    # warm table/floor
    fl = np.clip((gy - 1230) / 300, 0, 1)[..., None]
    c = c * (1 - fl * .55) + np.array([.22, .12, .07], np.float32) * fl * .55
    kc = 1.0 - .55 * eio(prog(t, 1.25, 1.6)); kb = eio(prog(t, 1.25, 1.6))
    XC, XB, TOP = 290, 800, 1190
    tb = mk(rect, 0, TOP + 330, W, H); c = toon(c, tb, (.36, .20, .12), ow=6, shade=(TOP + 330, H, .55))
    c = screen(c, mk(rect, 0, TOP + 336, W, TOP + 342)[..., None] * np.array([.25, .16, .08], np.float32))
    c = _spot(c, XC, TOP, .6 + .6 * kc, (1., .88, .55))
    c = _spot(c, XB, TOP, .25 + .9 * kb, (.7, .85, 1.))
    c = _plinth(c, XC, TOP, 360)
    c = _plinth(c, XB, TOP, 400, velvet=(.10, .30, .22))
    # card in a clear acrylic stand
    e = eo3(prog(t, 0, .45))
    cy = TOP - 255 - 30 * (1 - e) + 6 * math.sin(t * 1.6)
    c, q = card3d(c, P_UMB, XC, cy, 470, .14 * math.sin(t * 1.1) - .08, .04, 0, thick=7, shadow=.45,
                  glow=(.45, .38, .15) if kc > .5 else None, sweep=lerp(-.3, 1.3, prog(t, .15, 1.3)))
    stand = mk(poly, [(XC - 120, TOP - 22), (XC + 120, TOP - 22), (XC + 100, TOP + 4), (XC - 100, TOP + 4)])
    c = c * (1 - stand[..., None] * .15) + np.array([.85, .92, 1.], np.float32) * stand[..., None] * .15
    c = screen(c, mk(rect, XC - 110, TOP - 22, XC + 110, TOP - 18)[..., None] * np.array([.6, .6, .6], np.float32))
    # box: settles, then little jumps with light leaking from the lid
    u = max(0., t - 1.55); jig = 5 * math.sin(t * 34) * math.exp(-2.5 * u) * (t > 1.55)
    hop = -18 * abs(math.sin(u * 9)) * math.exp(-2 * u) * (t > 1.55)
    bx, by = XB + jig, TOP - 165 + hop
    c = rays(c, bx, by - 130, .08 + .25 * kb, n=10, col=(.7, .85, 1.), t=t)
    c = put_img(c, P_BOXCR, bx, by, 340, 1., jig * .4, .45, glow=(.25, .4, .55) if kb > .3 else None)
    for i in range(9):
        qq = ((t * 1.2 + i / 9) % 1)
        c = sparkle(c, bx + 170 * math.cos(i * 2.4) * qq, by - 180 - 240 * qq, 20, (1 - qq) * kb, (.85, .92, 1.))
    sparkles_k = kc * .8
    c = sparkles(c, t, [(XC - 230, cy - 300), (XC + 220, cy - 180), (XC + 200, cy + 230)], seed=4, k=sparkles_k)
    # camera: close on the card, glide to the box, settle a little wider
    pan = eio(prog(t, 1.15, 1.75))
    z = lerp(1.10, 1.08, pan) - .05 * eio(prog(t, 1.9, dur))
    dx = lerp(-110, 110, pan) * (z - 1) / .1 + 4 * math.sin(t * 1.1)
    c = cam(c, z, dx, 4 * math.sin(t * .8), cy=1000)
    return fin(c, t, foot)


SC['vs'] = S_vs2


if __name__ == '__main__':
    cv2.setNumThreads(1)
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w_' + name)][0]
    kw = dict(s.get('world', {})); kw['dur'] = s['dur']; md = kw.pop('mood', None); mk_ = kw.pop('mood_k', None)
    def fn(t):
        fr = SC[s['world_fn']](t, **kw)
        k = 1. if not mk_ else 1 - prog(t, mk_[0], mk_[1])
        return mood(fr, t, md, k)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(s['dur'] * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = fn(t)
        if s.get('fx'): fr = energy(fr, t, s['fx'])
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
