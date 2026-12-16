"""rianti_worlds.py - prerender worlds for the Rianti Hidayat reel ("Coretan di Buku Tulis"), on top of
worlds.py <- op16_worlds.py <- cf_worlds.py (engine v3.9.3).

python3 rianti_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]   (config from env REEL or reel.json)
New worlds: desk (lamp-lit school desk, notebook doodles that draw themselves, ruler slam, polaroid, ink -> card rises),
sleeve, nameplate (RPG name card), crt (old TV + dialog box), jobs (job board flicker), plane (paper plane through
clouds), badge (lanyard ID flip), shelf (game cases pulled from a shelf), tablet (drawing-tablet POV + SUBMIT),
sheets (entry sheets storm + counter -> one sheet turns into the winning art), flyimp (reversed fly-over + credit
lift), pika (3D ring of 30 numbered slots -> #19 -> card -> 19/30 mark), master (framed grid + name chips),
volt (card glide with crackling lightning), credits (end-credits roll + highlight + quest box), cabinet (glass
display cabinet, items slide forward, "?" bubbles).
"""
import sys, os, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, over, screen, card3d, text_rgba, put_rgba, corners3d,
                    quad_warp, bg_noir, bg_studio, vignette, grain, cache, footer, noise, shuchusen, A, FT)
from op16_worlds import label, flash, put_stamp, mhit
from cf_worlds import chip, bigtext, fmt, eio, SC

CX, CY = 540, 860
WHITE = (.98, .98, .98)
YEL = (1., .85, .3)
GOLD = np.array([1., .86, .42], np.float32)


def ov4(d, s_):
    out = d.copy(); out[..., :3] = over(d[..., :3], s_, s_[..., 3:4]); out[..., 3:4] = np.maximum(d[..., 3:4], s_[..., 3:4]); return out


def rot_sprite(im, ang, sc):
    h, w = im.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); cs, sn = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * sn + w * cs) + 2, int(h * cs + w * sn) + 2; M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(im, M, (max(2, nw), max(2, nh)), flags=cv2.INTER_LINEAR)


def kf(t, keys):
    """Eased keyframes: keys = [(t, v0, v1, ...), ...] -> tuple of values."""
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            x = eio((t - a[0]) / max(1e-6, b[0] - a[0]))
            return tuple(lerp(p, q, x) for p, q in zip(a[1:], b[1:]))
    return keys[-1][1:]


def plane(c, tex, cx, cy, yaw=0., pitch=0., roll=0., z=0., F=2400., a=1.):
    """Draw an RGBA texture as a 3D plane (its own size in pixels); returns canvas + projected corners."""
    h, w = tex.shape[:2]
    pts = corners3d(w, h, cx, cy, yaw, pitch, roll, z=z, F=F)
    wp = quad_warp(tex, pts)
    return over(c, wp, wp[..., 3:4] * a), pts


def tex_map(pts, w, h):
    src = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    return cv2.getPerspectiveTransform(src, pts.astype(np.float32))


def mapp(M, x, y):
    v = M @ np.array([x, y, 1.], np.float32); return v[0] / v[2], v[1] / v[2]


def soft_shadow(c, pts, k=.6, blur=30, off=(20, 34)):
    m = np.zeros((H, W), np.float32); cv2.fillConvexPoly(m, np.int32(pts + off), 1., cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), blur); return c * (1 - k * m[..., None])


def wstamp(c, text, x, y, t, at, rot=-8, size=110, col=WHITE, seed=1):
    """Outlined rubber stamp in white (readable on dark): text + double rule, worn ink, slams in from 2x scale."""
    if t < at: return c
    p = eo3(prog(t, at, at + .12)); sc = lerp(2.2, 1., p)
    def mk():
        tx = text_rgba(text, size, track=6); a = tx[..., 3]; ys, xs = np.where(a > .2); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        pad = int(size * .38); h, w = a.shape[0] + 2 * pad, a.shape[1] + 2 * pad; bw_ = max(5, size // 11)
        m = np.zeros((h, w), np.float32); m[pad:pad + a.shape[0], pad:pad + a.shape[1]] = a
        cv2.rectangle(m, (bw_, bw_), (w - bw_ - 1, h - bw_ - 1), 1., bw_); cv2.rectangle(m, (bw_ * 3, bw_ * 3), (w - bw_ * 3 - 1, h - bw_ * 3 - 1), 1., max(2, bw_ // 3))
        rng = np.random.default_rng(seed); n = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 1.4)
        m = m * np.clip((n - .2) * 3.5, .35, 1)
        return np.dstack([np.full_like(m, col[0]), np.full_like(m, col[1]), np.full_like(m, col[2]), m])
    im = cache(('wst', text, size, seed, col), mk)
    r = rot_sprite(im, rot, sc); sh = r.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12) * .9
    c = put_rgba(c, sh, x + 4, y + 8, min(1., p * 1.4)); return put_rgba(c, r, x, y, min(1., p * 1.4))


def typed(s, t, t0, cps=22):
    n = int(max(0, (t - t0) * cps)); return s[:n]


def ttext(c, s, x, y, size, a=1., fill=(250, 250, 250), track=0, shadow=True):
    if not s or a <= 0: return c
    tx = text_rgba(s, size, fill=fill, track=track)
    if shadow:
        sh = tx.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 10) * .9
        c = put_rgba(c, sh, x, y + 6, a)
    return put_rgba(c, tx, x, y, a)


def ltext(c, s, x0, y, size, a=1., fill=(250, 250, 250), track=0):
    """Left-aligned text (x0 = left edge)."""
    if not s or a <= 0: return c
    tx = text_rgba(s, size, fill=fill, track=track); return put_rgba(c, tx, x0 + tx.shape[1] / 2 - 10, y, a)


_MOTES = np.random.default_rng(31).random((90, 4)).astype(np.float32)
def atmos(c, t, k=1.):
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, y, z, ph in _MOTES:
        px = (x * W + 40 * math.sin(t * .4 + ph * 6) + t * 14 * (z - .5)) % W; py = (y * H - t * 30 * (.4 + z)) % H
        cv2.circle(m, (int(px / 2), int(py / 2)), int(1 + z * 3), float(.35 + .65 * z), -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.2), (W, H))
    ray = cache('toprays', lambda: np.clip(1 - np.abs(gx - 540 - (gy * .22)) / 520, 0, 1) ** 2 * np.clip(1 - gy / 1500, 0, 1) * .10)
    return screen(c, np.dstack([m * .28 * k + ray * k] * 3))


def finish(c, t, foot, vig=.55, g=.016):
    c = atmos(np.clip(c, 0, 1), t)
    c = grain(vignette(np.clip(c, 0, 1), vig), t, g)
    return footer(c, foot[0], foot[1])


def lamp(cx, cy, rx, ry):
    return np.exp(-(((gx - cx) / rx) ** 2 + ((gy - cy) / ry) ** 2))[..., None]


# ================================================================ desk + notebook
NBW, NBH = 1000, 1340
def _doodles():
    """Margin doodles + a big star sketch in the page: list of polylines in notebook coords (drawn progressively)."""
    rng = np.random.default_rng(4); L = []
    for k in range(8):
        x, y = 70 + rng.uniform(-8, 8), 200 + k * 140
        if k % 3 == 0:
            L.append([(x + 34 * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else .45),
                       y + 34 * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else .45)) for a in range(11)])
        elif k % 3 == 1:
            L.append([(x - 6, y - 36), (x + 18, y - 2), (x - 2, y), (x + 24, y + 38)])
        else:
            L.append([(x + 28 * math.cos(a) * (1 - a / 14), y + 28 * math.sin(a) * (1 - a / 14)) for a in np.linspace(0, 12, 40)])
    # big sketchy star-ball in the page (Togedemaru-ish round spiky ball, abstract: circle + spikes)
    cxs, cys = 560, 700
    L.append([(cxs + 150 * math.cos(a), cys + 150 * math.sin(a)) for a in np.linspace(0, math.tau, 60)])
    L.append([(cxs + 155 * math.cos(a) * (1.0 + .32 * (i % 2)), cys + 155 * math.sin(a) * (1.0 + .32 * (i % 2))) for i, a in enumerate(np.linspace(0, math.tau, 25))])
    L.append([(cxs - 60, cys - 20), (cxs - 30, cys - 30)]); L.append([(cxs + 30, cys - 30), (cxs + 60, cys - 20)])
    L.append([(cxs - 40, cys + 50), (cxs, cys + 70), (cxs + 40, cys + 50)])
    return L
DOODLES = _doodles()[:8]   # margin doodles only (pre-drawn); the page sketch is her Togedemaru art

SKX, SKY, SKW, SKH = 170, 380, 760, 466
def _sketch_src():
    im = np.asarray(Image.open(A + 'togedemaru.png').convert('RGB')).astype(np.float32) / 255
    art = im[212:912, 132:1293]; art = cv2.resize(art, (SKW, SKH), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor((art * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    ed = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 2.4), 40, 115).astype(np.float32) / 255
    ed = np.clip(cv2.GaussianBlur(cv2.dilate(ed, np.ones((2, 2), np.uint8)), (0, 0), .7) * 1.4, 0, 1)
    yy, xx = np.mgrid[0:SKH, 0:SKW]; hatch = ((xx + yy) % 9 < 2).astype(np.float32)          # pencil hatching in the darks
    shade = np.clip((.62 - g.astype(np.float32) / 255) * 2.2, 0, 1) * hatch * .7 + np.clip((.5 - g / 255.) * 1.2, 0, 1) * .25
    return np.clip(ed + shade, 0, 1)

def sketch_path(u):
    rows = 6; r = min(rows - 1e-6, u * rows); k = int(r); f = r - k
    x = f if k % 2 == 0 else 1 - f
    return SKX + 20 + x * (SKW - 40), SKY + (k + .5) / rows * SKH + 18 * math.sin(f * 9)

def sketch(im, u):
    if u <= 0: return im, None
    src = cache('sk_src', _sketch_src); m = np.zeros((SKH, SKW), np.float32)
    for v in np.linspace(0, u, max(2, int(u * 220))):
        x, y = sketch_path(v); cv2.circle(m, (int(x - SKX), int(y - SKY)), 52, 1., -1)
    m = cv2.GaussianBlur(m, (0, 0), 10)
    a = (src * m)[..., None]; R_ = im[SKY:SKY + SKH, SKX:SKX + SKW]
    R_[..., :3] = R_[..., :3] * (1 - a * .82) + .12 * a * .82
    return im, sketch_path(min(u, .999))


def notebook(p, dusk=False):
    """Notebook page texture (RGBA float), doodles drawn up to progress p (0..1)."""
    def base():
        im = np.zeros((NBH, NBW, 4), np.float32); im[..., :3] = .70; im[..., 3] = 1
        n = noise(NBH, NBW, 60, 9, 3)[..., None]; im[..., :3] = im[..., :3] * (.93 + .07 * n)
        for y in range(150, NBH, 58): cv2.line(im, (0, y), (NBW, y), (.62, .66, .72, 1), 2, cv2.LINE_AA)
        cv2.line(im, (150, 0), (150, NBH), (.70, .45, .45, 1), 3, cv2.LINE_AA)
        for y in range(60, NBH, 64): cv2.circle(im, (40, y), 11, (.12, .12, .12, 1), -1, cv2.LINE_AA)  # spiral holes
        im[..., :3] *= (1 - .12 * np.linspace(1, 0, NBW)[None, :, None] ** 3) * (1 - .1 * np.linspace(0, 1, NBH)[:, None, None] ** 2)
        rng = np.random.default_rng(3)  # handwriting scribble rows
        for k in range(14):
            y = 208 + k * 58 + 18
            if 520 < y < 900: continue
            x = 190; x1 = 190 + rng.integers(320, 700)
            pts = [(xx, y - 10 + 8 * math.sin(xx * .09 + k) * rng.uniform(.6, 1)) for xx in range(x, x1, 6)]
            cv2.polylines(im, [np.int32(pts)], False, (.32, .32, .34, 1), 2, cv2.LINE_AA)
        return im
    im = cache('nb_base', base).copy()
    segs = cache('nb_segs', lambda: [(np.array(a, np.float32), np.array(b, np.float32), float(np.hypot(*(np.array(b) - np.array(a)))))
                                     for l in DOODLES for a, b in zip(l, l[1:])])
    tot = sum(L for _, _, L in segs); left = p * tot if p <= 1 else p; tip = None   # p <= 1: fraction, else absolute length
    for a, b, L in segs:
        if left <= 0: break
        u = min(1., left / max(L, 1e-3)); e = a + (b - a) * u; left -= L
        cv2.line(im, tuple(np.int32(a)), tuple(np.int32(e)), (.2, .2, .21, 1), 5, cv2.LINE_AA)
        cv2.line(im, tuple(np.int32(a + 2)), tuple(np.int32(e + 2)), (.42, .42, .44, 1), 2, cv2.LINE_AA); tip = tuple(e)
    if dusk: im[..., :3] *= np.array([1.0, .93, .84], np.float32)
    return im, tip


def desk_tex():
    def mk():
        DW, DH = 1800, 1800
        g = noise(DH, DW, 40, 12, 3)
        stretch = cv2.resize(cv2.resize(g, (DW // 60, DH)), (DW, DH))
        lines = (np.sin(np.linspace(0, 160, DH))[:, None] * .5 + .5) ** 6
        v = .09 + .06 * stretch + .03 * lines
        im = np.dstack([v * 1.05, v, v * .95, np.ones_like(v)]).astype(np.float32)
        def obj(pts, col, sh=.6):
            m = np.zeros((DH, DW), np.float32); cv2.fillPoly(m, [np.int32(pts)], 1., cv2.LINE_AA)
            sm = cv2.GaussianBlur(np.roll(np.roll(m, 22, 0), 16, 1), (0, 0), 14)
            im[..., :3] = im[..., :3] * (1 - sh * sm[..., None]); im[..., :3] = im[..., :3] * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
        obj([(60, 380), (300, 340), (360, 1300), (110, 1340)], (.13, .13, .14))
        obj([(80, 400), (285, 365), (340, 1260), (125, 1295)], (.2, .2, .21))
        obj([(1480, 1120), (1600, 1100), (1615, 1165), (1495, 1185)], (.78, .78, .76))
        obj([(1470, 560), (1700, 520), (1730, 610), (1500, 650)], (.1, .1, .11))
        rng = np.random.default_rng(8)
        for k in range(9):
            x, y = 1440 + rng.integers(-60, 120), 1300 + rng.integers(-40, 120)
            cv2.ellipse(im, (int(x), int(y)), (14, 8), int(rng.integers(0, 180)), 0, 300, (.55, .5, .44, 1), 3, cv2.LINE_AA)
        return im
    return cache('desk_tex', mk)


def S_desk(t, dur=6.9, dusk=False, foot=('SCHOOL DESK', 'SOMEWHERE IN BANDUNG')):
    """Hook. 0-2.7 low-angle slide while doodles draw themselves, 2.75 ruler slam + DITEGUR!, 3.9 cut to top-down,
    polaroid drops, 4.7 push into the page, ink floods the sketch and the real card rises out of the paper."""
    T_SLAM, T_TOP, T_POL, T_INK, T_RISE = 2.88, 3.9, 3.98, 4.75, 5.0
    if dusk: T_SLAM = T_TOP = T_POL = T_INK = T_RISE = 99
    c = cache('desk_wall', _wall).copy()
    p = 1. if (dusk or t >= T_TOP) else 1.001 + 1000 * t   # constant pencil speed: px of stroke per second
    nb, _ = notebook(1., dusk); sk = 1. if (dusk or t >= T_TOP) else min(1., t / 2.8); nb, tip = sketch(nb, sk)
    D = desk_tex().copy(); DW = D.shape[1]
    ox, oy = (DW - NBW) // 2, (DW - NBH) // 2 + 80
    for k in range(6, 0, -1):   # page stack edge under the top sheet
        g = .5 - k * .05; cv2.rectangle(D, (ox + 6 + k * 3, oy + 10 + k * 4), (ox + NBW + k * 3, oy + NBH + k * 4), (g, g, g * .98, 1), -1)
    shd = cache('nb_shadow', lambda: cv2.GaussianBlur(cv2.rectangle(np.zeros((DW, DW), np.float32), (ox + 20, oy + 40), (ox + NBW + 40, oy + NBH + 50), 1., -1), (0, 0), 30))
    D[..., :3] *= 1 - .55 * shd[..., None]
    D[oy:oy + NBH, ox:ox + NBW] = ov4(D[oy:oy + NBH, ox:ox + NBW], nb)
    for y in range(60, NBH, 64):   # spiral wire loops
        cv2.ellipse(D, (ox + 22, oy + y), (34, 14), 0, 180, 360, (.08, .08, .08, 1), 9, cv2.LINE_AA)
        cv2.ellipse(D, (ox + 22, oy + y - 2), (34, 14), 0, 190, 350, (.75, .75, .78, 1), 5, cv2.LINE_AA)
    # polaroid on the page
    if t >= T_POL or dusk:
        pol = cache('polaroid', _polaroid)
        e = 1 if dusk else eo3(prog(t, T_POL, T_POL + .22))
        sc = lerp(1.35, 1., e); ph, pw = pol.shape[:2]
        M = cv2.getRotationMatrix2D((pw / 2, ph / 2), 8, sc); M[0, 2] += 620 - pw / 2; M[1, 2] += 290 - ph / 2
        R = D[oy:oy + NBH, ox:ox + NBW]
        wp = cv2.warpAffine(pol, M, (NBW, NBH))
        sh = cv2.GaussianBlur(wp[..., 3], (0, 0), 16)[..., None]
        R[..., :3] = R[..., :3] * (1 - .55 * np.roll(np.roll(sh, 18, 0), 12, 1) * e)
        R[..., :3] = over(R[..., :3], wp, wp[..., 3:4] * min(1, e * 2))
    # pencil lying on the page at the doodle tip, ruler slamming onto the page: drawn in texture space -> true perspective
    if tip is not None and t < T_TOP and not dusk:
        sh = np.zeros(D.shape[:2], np.float32); tx_, ty_ = ox + tip[0], oy + tip[1]
        cv2.line(sh, (int(tx_), int(ty_)), (int(tx_ + 330), int(ty_ + 260)), 1., 34, cv2.LINE_AA)
        sh = cv2.GaussianBlur(sh, (0, 0), 14); D[..., :3] *= 1 - .42 * sh[..., None]
    if T_SLAM - .08 <= t < T_TOP:
        _tex_ruler(D, ox - 120, oy + 1010, NBW + 260, eo3(prog(t, T_SLAM - .08, T_SLAM)))
    # camera
    if t < T_TOP:
        pitch, cx, cy, roll = kf(t, [(0, -.66, 560, 900, .12), (2.7, -.54, 520, 900, -.02), (3.9, -.5, 500, 890, -.04)])
        zoff = kf(t, [(0, 380), (2.7, -380), (3.9, -480)])[0]
    elif dusk:
        pitch, cx, cy, roll = kf(t, [(0, -.62, 560, 980, .04), (dur, -.48, 520, 1020, .0)]); zoff = kf(t, [(0, -300), (dur, -700)])[0]
    else:
        pitch, cx, cy, roll = kf(t, [(T_TOP, -.32, 520, 900, .05), (T_INK, -.28, 500, 940, .02), (T_RISE + .6, -.2, 470, 1180, 0)])
        zoff = kf(t, [(T_TOP, -150), (T_INK, -350), (T_RISE + .6, -1250)])[0]
    c, pts = plane(c, D, cx, cy, 0, pitch, roll, z=zoff, F=1500)
    Mtx = tex_map(pts, DW, DW)
    # lamp pool + falloff
    lp = mapp(Mtx, ox + NBW * .55, oy + NBH * .45)
    light = .16 + .95 * lamp(lp[0], lp[1], 640, 760) + (.22 if dusk else 0)
    c = c * light
    if dusk: c = c * np.array([1.08, .95, .8], np.float32)
    if t < T_TOP:   # depth of field: the far desk falls out of focus
        m = np.clip((520 - gy) / 420, 0, 1)[..., None]; c = c * (1 - m) + cv2.GaussianBlur(c, (0, 0), 7) * m
        if tip is not None and not dusk:
            sx_, sy_ = mapp(Mtx, ox + tip[0], oy + tip[1]); c = _pencil_up(c, sx_, sy_, t)
    rng = np.random.default_rng(12)   # dust drifting in the lamp light
    for k in range(40):
        x = (rng.uniform(0, W) + t * rng.uniform(-20, 20)) % W; y = (rng.uniform(0, H) - t * rng.uniform(10, 40)) % H
        cv2.circle(c, (int(x), int(y)), int(rng.integers(1, 4)), (.45, .45, .45), -1, cv2.LINE_AA)
    # ruler slam
    if T_SLAM <= t < T_TOP:
        c = mhit(c, t, T_SLAM, .9)
        lines = cache('desk_sl', lambda: shuchusen(0, cy=980, n=150, seed=3)); f = 1 - prog(t, T_SLAM, T_SLAM + .5)
        c = screen(c, np.dstack([lines * .5 * f] * 3)) if f > 0 else c
        c = wstamp(c, 'DITEGUR!', 540, 420, t, T_SLAM + .05, rot=-8, size=120, seed=7)
    # ink floods the sketch, card rises out of the page
    if t >= T_INK and not dusk:
        sx, sy = mapp(Mtx, ox + SKX + SKW / 2, oy + SKY + SKH / 2)
        r = 40 + 1500 * eo3(prog(t, T_INK, T_INK + .9))
        m = np.clip(1 - (np.hypot(gx - sx, gy - sy) - r) / 80, 0, 1)[..., None]
        ink = cache('desk_ink', lambda: noise(H, W, 90, 21, 3))[..., None]
        c = c * (1 - m * (.82 + .1 * ink))
        rr = eo3(prog(t, T_RISE, T_RISE + 1.0)); pitch_c = lerp(1.35, .04, rr)
        yaw_c = lerp(.0, -.12, rr) + .05 * math.sin((t - T_RISE) * 1.3) * rr
        c = flash(c, CX, CY, (1 - prog(t, T_RISE + .9, T_RISE + 1.4)) * rr * .9, 500, 700, .4)
        c, _ = card3d(c, 'togedemaru.png', lerp(sx, CX, rr), lerp(sy, CY - 10, rr), lerp(500, 1120, rr), yaw_c, pitch_c, 0., thick=10,
                      shadow=.5 * rr, alpha=min(1, prog(t, T_RISE, T_RISE + .25)), sweep=lerp(-.4, 1.4, prog(t, T_RISE + .6, dur)), glow=(1., .85, .4) if rr > .5 else None)
    return finish(c, t, foot if t < T_INK or dusk else ('TOGEDEMARU · STELLAR CROWN 054/142', 'ILLUS. RIANTI HIDAYAT'), .6)


def _wall():
    """Dim classroom behind the desk: wall, a window of soft daylight, blurred."""
    c = np.full((H, W, 3), .03, np.float32) + (1 - gy / H)[..., None] * .03
    m = np.zeros((H, W), np.float32)
    for k in range(3): cv2.rectangle(m, (80 + k * 330, 140), (360 + k * 330, 720), 1., -1)
    m = cv2.GaussianBlur(m, (0, 0), 40)
    c = screen(c, np.dstack([m * .16] * 3))
    return cv2.GaussianBlur(c, (0, 0), 6)


def _polaroid():
    p = Image.open(A + 'rianti.png').convert('RGBA'); p = p.crop(p.getbbox())
    ph = 470; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
    fw, fh = 430, 560
    fr = Image.new('RGBA', (fw, fh), (238, 236, 230, 255)); win = Image.new('RGBA', (fw - 50, 420), (52, 52, 54, 255))
    win.alpha_composite(p, ((win.width - p.width) // 2, 20)); fr.alpha_composite(win.crop((0, 0, fw - 50, 420)), (25, 25))
    d = ImageDraw.Draw(fr); d.text((fw / 2, 500), 'RIANTI', font=ImageFont.truetype(FT, 46), fill=(30, 30, 30), anchor='mm')
    return np.asarray(fr).astype(np.float32) / 255


def _tex_pencil(D, x, y, ang):
    """Pencil lying on the paper, tip at (x, y) in texture coords; soft contact shadow."""
    L, Wd = 620, 44; a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    def P(u, v): return (x + ux * u + nx * v, y + uy * u + ny * v)
    sh = np.zeros(D.shape[:2], np.float32)
    cv2.fillConvexPoly(sh, np.int32([P(0, 0), P(60, -Wd / 2), P(L, -Wd / 2), P(L, Wd / 2), P(60, Wd / 2)]), 1., cv2.LINE_AA)
    sh = cv2.GaussianBlur(np.roll(np.roll(sh, 22, 0), 14, 1), (0, 0), 12)[..., None]
    D[..., :3] *= 1 - .5 * sh
    body = [P(60, -Wd / 2), P(L - 60, -Wd / 2), P(L - 60, Wd / 2), P(60, Wd / 2)]
    cv2.fillConvexPoly(D, np.int32(body), (.9, .9, .87, 1), cv2.LINE_AA)
    cv2.fillConvexPoly(D, np.int32([P(60, -Wd / 4), P(L - 60, -Wd / 4), P(L - 60, Wd / 6), P(60, Wd / 6)]), (.97, .97, .95, 1), cv2.LINE_AA)
    cv2.fillConvexPoly(D, np.int32([P(L - 60, -Wd / 2), P(L, -Wd / 2), P(L, Wd / 2), P(L - 60, Wd / 2)]), (.55, .55, .58, 1), cv2.LINE_AA)
    cv2.fillConvexPoly(D, np.int32([P(0, 0), P(60, -Wd / 2), P(60, Wd / 2)]), (.8, .7, .58, 1), cv2.LINE_AA)
    cv2.fillConvexPoly(D, np.int32([P(0, 0), P(18, -7), P(18, 7)]), (.08, .08, .08, 1), cv2.LINE_AA)


def _tex_ruler(D, x0, y0, L, e):
    """Ruler landing on the page: shadow tightens and darkens as it drops (e: 0 in the air -> 1 on the paper)."""
    Wd = 110; lift = (1 - e) * 120
    sh = np.zeros(D.shape[:2], np.float32); cv2.rectangle(sh, (int(x0), int(y0)), (int(x0 + L), int(y0 + Wd)), 1., -1)
    sh = cv2.GaussianBlur(np.roll(sh, int(14 + lift * .6), 0), (0, 0), 8 + lift * .3)[..., None]
    D[..., :3] *= 1 - (.35 + .3 * e) * sh
    y = int(y0 - lift)
    cv2.rectangle(D, (int(x0), y), (int(x0 + L), y + Wd), (.78, .78, .76, 1), -1)
    cv2.rectangle(D, (int(x0), y), (int(x0 + L), y + 6), (.95, .95, .93, 1), -1)
    for i in range(0, int(L), 22): cv2.line(D, (int(x0 + i), y + 6), (int(x0 + i), y + (32 if i % 110 else 52)), (.18, .18, .18, 1), 3)


def _pencil_up(c, x, y, t):
    """Pencil standing on its tip (seen from a 3/4 overhead camera): hexagonal body with three lit faces, wood cone,
    graphite point, metal ferrule, eraser. Leans a little and wobbles as it draws."""
    L = 560; lean = .32 + .05 * math.sin(t * 7)
    ux, uy = math.sin(lean), -math.cos(lean); nx, ny = -uy, ux
    def P(u, v): return (x + ux * u + nx * v, y + uy * u + ny * v)
    wR = 34
    sh = np.zeros((H, W), np.float32)
    def poly(pts, col):
        cv2.fillConvexPoly(c, np.int32(pts), col, cv2.LINE_AA)
    poly([P(0, 0), P(70, -wR * .75), P(70, wR * .75)], (.82, .72, .58))                      # wood cone
    poly([P(0, 0), P(22, -wR * .25), P(22, wR * .25)], (.08, .08, .08))                      # graphite
    for v0, v1, col in ((-1, -.33, (.62, .62, .6)), (-.33, .33, (.95, .95, .92)), (.33, 1, (.78, .78, .75))):  # 3 faces
        poly([P(70, wR * v0 * .75), P(L - 100, wR * v0), P(L - 100, wR * v1), P(70, wR * v1 * .75)], col)
    poly([P(L - 100, -wR), P(L - 40, -wR), P(L - 40, wR), P(L - 100, wR)], (.6, .6, .63))      # ferrule
    for k in range(3): cv2.line(c, tuple(np.int32(P(L - 92 + k * 20, -wR))), tuple(np.int32(P(L - 92 + k * 20, wR))), (.4, .4, .42), 3, cv2.LINE_AA)
    poly([P(L - 40, -wR), P(L + 10, -wR * .9), P(L + 10, wR * .9), P(L - 40, wR)], (.72, .7, .7))  # eraser
    return c


def _pencil(c, x, y, t):
    L = 560; im = np.zeros((70, L, 4), np.float32)
    cv2.rectangle(im, (70, 16), (L - 50, 54), (.93, .93, .9, 1), -1); cv2.rectangle(im, (L - 50, 16), (L, 54), (.6, .6, .62, 1), -1)
    cv2.fillConvexPoly(im, np.int32([(70, 16), (70, 54), (8, 35)]), (.83, .74, .62, 1), cv2.LINE_AA)
    cv2.fillConvexPoly(im, np.int32([(28, 27), (28, 43), (8, 35)]), (.1, .1, .1, 1), cv2.LINE_AA)
    cv2.line(im, (70, 30), (L - 50, 30), (1, 1, 1, 1), 3)
    ang = -38 + 4 * math.sin(t * 9)
    M = cv2.getRotationMatrix2D((8, 35), ang, 1.0); M[0, 2] += x - 8; M[1, 2] += y - 35
    wp = cv2.warpAffine(im, M, (W, H))
    sh = cv2.GaussianBlur(wp[..., 3], (0, 0), 9)[..., None]
    c = c * (1 - .45 * np.roll(np.roll(sh, 28, 0), 20, 1))
    return over(c, wp, wp[..., 3:4])


def _ruler(c, a, b, lift, e):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    r = np.zeros((96, int(L), 4), np.float32); r[..., :3] = .78; r[..., 3] = .96
    for i in range(0, int(L), 24): cv2.line(r, (i, 0), (i, 26 if i % 120 else 44), (.15, .15, .15, 1), 3)
    cv2.line(r, (0, 2), (int(L), 2), (1, 1, 1, 1), 3)
    M = cv2.getRotationMatrix2D((0, 48), -ang, 1.); M[0, 2] += a[0]; M[1, 2] += a[1] + lift - 48
    wp = cv2.warpAffine(r, M, (W, H)); sh = cv2.GaussianBlur(wp[..., 3], (0, 0), 14)[..., None]
    c = c * (1 - .5 * e * np.roll(sh, int(30 - lift * .3), 0))
    return over(c, wp, wp[..., 3:4])


# ================================================================ sleeve
def S_sleeve(t, dur=.92, img='togedemaru.png', foot=('IN YOUR BINDER?', 'TOGEDEMARU · STELLAR CROWN 054/142')):
    c = bg_studio(t + 3) * .9
    h = 980; yaw = lerp(-.12, .02, eio(t / dur)); cx, cy = CX, CY + 20
    c, fr = card3d(c, img, cx, cy, h, yaw, .03, 0., thick=10, shadow=.55, sweep=lerp(.1, 1.2, t / dur), glow=(1., .85, .4), reflect=cy + h / 2)
    e = eo3(prog(t, 0, .42))
    sw, sh_ = int(h * .735 + 40), h + 50
    sl = np.zeros((sh_, sw, 4), np.float32); sl[..., :3] = 1; sl[..., 3] = .07
    cv2.rectangle(sl, (2, 2), (sw - 3, sh_ - 3), (1, 1, 1, .55), 4)
    uu = np.linspace(0, 1, sw)[None, :]; vv = np.linspace(0, 1, sh_)[:, None]
    band = np.exp(-(((uu * .8 + vv * .6) - lerp(-.2, 1.4, prog(t, .3, dur))) / .07) ** 2)
    sl[..., 3] = np.clip(sl[..., 3] + band * .5, 0, 1)
    pts = corners3d(sw, sh_, cx, lerp(cy - 1500, cy - 22, e), yaw, .03, 0., z=-6)
    wp = quad_warp(sl, pts); c = screen(c, wp[..., :3] * wp[..., 3:4])
    c = bigtext(c, 'IN YOUR BINDER?', CX, 290, eo3(prog(t, .05, .3)), size=78, track=4)
    return finish(c, t, foot)


# ================================================================ nameplate (RPG name card)
def _portrait(h):
    def mk():
        p = Image.open(A + 'rianti.png').convert('RGBA'); p = p.crop(p.getbbox())
        p = p.resize((int(p.width * h / p.height), h), Image.LANCZOS); a = np.asarray(p).astype(np.float32) / 255
        al = a[..., 3]; ed = np.clip(al - cv2.erode(al, np.ones((9, 9), np.uint8)), 0, 1)
        rim = cv2.GaussianBlur(ed, (0, 0), 6)
        a[..., :3] = screen(a[..., :3], np.dstack([rim * .9] * 3) * np.clip(1 - np.linspace(0, 1, a.shape[0])[:, None, None] * 1.2, 0, 1))
        return a
    return cache(('portrait', h), mk)


def S_name(t, dur=3.71, name_at=.25, sub_at=2.3, foot=('RIANTI HIDAYAT · @KIHA_KI', 'ILLUSTRATOR · CONCEPT ARTIST')):
    def back():
        c = np.full((H, W, 3), .03, np.float32)
        for i, (n, x, y, h, r) in enumerate([('electivire.png', 170, 520, 900, -.12), ('pikachu35.png', 930, 640, 880, .1),
                                            ('impidimp.png', 120, 1420, 760, .08), ('togedemaru.png', 980, 1450, 760, -.1), ('bouffalant_en.png', 560, 300, 640, 0)]):
            c, _ = card3d(c, n, x, y, h, r, .0, r * .5, thick=6, shadow=.3)
        c = cv2.GaussianBlur(c, (0, 0), 14) * .42
        return c
    bk = cache('name_bk', back)
    s = 1.04 + .05 * eio(t / dur); dx = lerp(30, -30, eio(t / dur))
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s); M[0, 2] += dx
    c = cv2.warpAffine(bk, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    c = screen(c, np.dstack([lamp(540, 700, 420, 520)[..., 0] * .22] * 3))
    p = _portrait(900); ph, pw = p.shape[:2]
    px = CX - dx * 1.8; py = 1300 - ph / 2 + lerp(14, 0, eio(t / dur))
    sh = p.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 24) * .8
    c = put_rgba(c, sh, px + 26, py + 20, 1.); c = put_rgba(c, p, px, py, 1.)
    c = c * (1 - np.clip((gy - 1150) / 260, 0, 1)[..., None] * .85)   # fade the cut-out's lower edge into black
    # RPG nameplate
    e = eo3(prog(t, name_at - .1, name_at + .2))
    if e > 0:
        bx0, by0, bx1, by1 = 120, 1215, 960, 1415
        box = np.zeros((by1 - by0, bx1 - bx0, 4), np.float32); box[..., :3] = .04; box[..., 3] = .9
        cv2.rectangle(box, (4, 4), (bx1 - bx0 - 5, by1 - by0 - 5), (1, 1, 1, 1), 5); cv2.rectangle(box, (14, 14), (bx1 - bx0 - 15, by1 - by0 - 15), (1, 1, 1, .35), 2)
        c = put_rgba(c, box, (bx0 + bx1) / 2, (by0 + by1) / 2 + 30 * (1 - e), e)
        c = ttext(c, typed('RIANTI HIDAYAT', t, name_at + .1, 18), CX, 1290 + 30 * (1 - e), 80, e, shadow=False)
        sub = typed('BANDUNG  ·  INDONESIA', t, sub_at, 26)
        c = ttext(c, sub, CX, 1372 + 30 * (1 - e), 36, e, fill=(205, 205, 205), track=6, shadow=False)
        if int(t * 3) % 2 == 0 and t > name_at: cv2.rectangle(c, (915, 1385), (935, 1398), (1, 1, 1), -1)
    return finish(c, t, foot)


# ================================================================ crt (Suikoden dream)
def _pixel_heart(s=14):
    P = ['01100110', '11111111', '11111111', '11111111', '01111110', '00111100', '00011000']
    im = np.zeros((len(P) * s, 8 * s, 4), np.float32)
    for r, row in enumerate(P):
        for k, ch in enumerate(row):
            if ch == '1': im[r * s:(r + 1) * s, k * s:(k + 1) * s] = (1, 1, 1, 1)
    return im


def S_crt(t, dur=4.3, title_at=1.95, heart_at=2.35, dream_at=3.0, foot=('SUIKODEN · PLAYSTATION', 'THE GAME THAT STARTED THE DREAM')):
    s = lerp(1.0, 1.12, eio(t / dur))
    c = np.full((H, W, 3), .018, np.float32)
    def room():
        r = np.full((H, W, 3), .02, np.float32)
        r += noise(H, W, 120, 31, 3)[..., None] * .025
        fl = np.clip((gy - 1250) / 8, 0, 1)[..., None]; r = r * (1 - fl) + (.03 + .02 * noise(H, W, 30, 2, 2)[..., None]) * fl
        return r
    c = room().copy() if False else cache('crt_room', room).copy()
    flick = .9 + .1 * math.sin(t * 37) * math.sin(t * 11)
    glow_ = lamp(540, 820, 620 * s, 520 * s) * .55 * flick
    c = screen(c, np.dstack([glow_[..., 0] * .75, glow_[..., 0] * .82, glow_[..., 0]]))
    # TV body
    bw_, bh = int(980 * s), int(760 * s); x0, y0 = int(540 - bw_ / 2), int(840 - bh / 2)
    cv2.rectangle(c, (x0 + 30, y0 + bh), (x0 + bw_ - 30, y0 + bh + int(60 * s)), (.05, .05, .055), -1)
    body = np.zeros((H, W), np.float32); cv2.rectangle(body, (x0, y0), (x0 + bw_, y0 + bh), 1., -1); body = cv2.GaussianBlur(body, (0, 0), 3)
    c = c * (1 - body[..., None]) + body[..., None] * (.085 + .04 * (gy - y0) / bh)[..., None] * (1 - .3 * ((gy - y0) / bh))[..., None]
    sx0, sy0, sx1, sy1 = x0 + int(70 * s), y0 + int(60 * s), x0 + bw_ - int(70 * s), y0 + bh - int(70 * s)
    scr = np.zeros((sy1 - sy0, sx1 - sx0, 3), np.float32)
    yy, xx = np.mgrid[0:sy1 - sy0, 0:sx1 - sx0]
    d = np.hypot((xx - (sx1 - sx0) / 2) / (sx1 - sx0), (yy - (sy1 - sy0) / 2) / (sy1 - sy0))
    scr += (np.clip(.55 - d, 0, 1) * .5)[..., None] * np.array([.62, .7, .8], np.float32) * flick
    if t < title_at:
        rng_ = np.random.default_rng(int(t * 30)); scr = scr + rng_.random(scr.shape[:2]).astype(np.float32)[..., None] * .22 * (1 - prog(t, title_at - .3, title_at))
    c[sy0:sy1, sx0:sx1] = scr
    cx_, cy_ = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    a1 = prog(t, title_at, title_at + .15)
    if a1 > 0:
        c = ttext(c, 'SUIKODEN', cx_, cy_ - 60 * s, int(118 * s), a1, track=8)
        c = ttext(c, 'PLAYSTATION  ·  RPG', cx_, cy_ + 40 * s, int(30 * s), prog(t, title_at + .3, title_at + .5), fill=(210, 218, 228), track=8, shadow=False)
    if t >= heart_at:
        e = eo3(prog(t, heart_at, heart_at + .25)); hs = _pixel_heart(int(10 * s))
        c = put_rgba(c, hs, cx_ + 260 * s, cy_ - 150 * s - 40 * e, min(1, e * 2), lerp(1.8, 1, e))
    # scanlines + curvature vignette on the screen
    sl = (np.sin(gy * math.pi / 3.2) * .5 + .5)[..., None]
    inside = np.zeros((H, W), np.float32); cv2.rectangle(inside, (sx0, sy0), (sx1, sy1), 1., -1); inside = inside[..., None]
    c = c * (1 - inside * .18 * sl)
    # dialog box under the TV
    if t >= dream_at:
        e = eo3(prog(t, dream_at, dream_at + .2))
        box = np.zeros((170, 900, 4), np.float32); box[..., :3] = .03; box[..., 3] = .93
        cv2.rectangle(box, (4, 4), (895, 165), (1, 1, 1, 1), 5)
        c = put_rgba(c, box, 540, 1320 + 30 * (1 - e), e)
        c = ltext(c, typed('DREAM:', t, dream_at + .05, 30), 120, 1290 + 30 * (1 - e), 34, e, fill=(200, 200, 200), track=4)
        c = ltext(c, typed('MAKE GAMES LIKE THIS ONE.', t, dream_at + .25, 30), 120, 1348 + 30 * (1 - e), 44, e)
        if int(t * 3) % 2 == 0: cv2.fillConvexPoly(c, np.int32([(930, 1370), (960, 1370), (945, 1388)]), (1, 1, 1), cv2.LINE_AA)
    dv = eio(prog(t, dur - .55, dur + .1))
    if dv > 0:
        M = cv2.getRotationMatrix2D((540, 760), 0, lerp(1, 3.2, dv)); c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        c = c * (1 - dv) + dv * .06
    return finish(c, t, foot, .65)


# ================================================================ job board
def S_jobs(t, dur=2.72, stamp_at=1.75, foot=('INDONESIA · BACK THEN', 'NO GAME INDUSTRY YET, SHE SAYS')):
    c = bg_noir(t) * .55
    yaw, pitch, cx = kf(t, [(0, .22, .1, 600), (dur, -.12, .04, 480)])
    tile = np.zeros((300, 260, 4), np.float32); tile[..., :3] = .07; tile[..., 3] = 1
    cv2.rectangle(tile, (3, 3), (256, 296), (.45, .45, .45, 1), 4)
    board = np.zeros((1100, 900, 4), np.float32); board[..., :3] = .035; board[..., 3] = 1
    cv2.rectangle(board, (6, 6), (893, 1093), (.3, .3, .3, 1), 6)
    bt = text_rgba('LOWONGAN · GAME ARTIST', 40, track=4); hh, ww = bt.shape[:2]
    board[40:40 + hh, 450 - ww // 2:450 - ww // 2 + ww] = ov4(board[40:40 + hh, 450 - ww // 2:450 - ww // 2 + ww], bt)
    rng = np.random.default_rng(5)
    for i in range(6):
        x, y = 80 + (i % 3) * 270, 170 + (i // 3) * 440
        tl = tile.copy(); fl = prog(t, .25 + i * .18, .3 + i * .18)
        if fl < 1 and int(t * 24 + i) % 2 == 0 and fl > 0: tl[..., :3] += .15
        q = text_rgba('?' if fl >= 1 else 'GAME', 150 if fl >= 1 else 46, fill=(120, 120, 120) if fl >= 1 else (200, 200, 200))
        qh, qw = q.shape[:2]; tl[150 - qh // 2:150 - qh // 2 + qh, 130 - qw // 2:130 - qw // 2 + qw] = ov4(tl[150 - qh // 2:150 - qh // 2 + qh, 130 - qw // 2:130 - qw // 2 + qw], q)
        board[y:y + 300, x:x + 260] = tl
    c = soft_shadow(c, corners3d(900, 1100, cx, CY, yaw, pitch, 0., F=1800), .6)
    c, pts = plane(c, board, cx, CY, yaw, pitch, 0., F=1800)
    c = c * (.45 + .75 * lamp(540, 820, 620, 760))
    c = wstamp(c, 'NOT YET', 540, 860, t, stamp_at, rot=-10, size=130, seed=4)
    return finish(c, t, foot, .6)


# ================================================================ paper plane
def S_plane(t, dur=1.55, foot=('BANDUNG  —  TOKYO', 'STUDYING IN JAPAN')):
    c = np.dstack([np.full((H, W), .24, np.float32) - gy / H * .16] * 3)
    rng = np.random.default_rng(9)
    for k in range(60):  # cloud layers rushing toward camera
        z = ((rng.uniform(0, 1) - t * .55) % 1.0) + .05; s = 1 / z
        x = 540 + (rng.uniform(-1, 1) * 700) * s * .6; y = 900 + rng.uniform(-.8, .8) * 900 * s * .35
        r = int(np.clip(120 * s, 10, 900))
        if -r < x < W + r and -r < y < H + r:
            cl = cache('cloud', _cloud); a = np.clip(.5 * (1 - z), 0, .5)
            c = put_rgba(c, cl, x, y, a, r / 200)
    # plane (drawn) flying, slight bank
    px, py = lerp(380, 640, eio(t / dur)), lerp(1150, 820, eio(t / dur)); ang = lerp(.25, -.1, t / dur) + .08 * math.sin(t * 6)
    sc = lerp(2.1, 1.4, eio(t / dur))
    P1 = np.array([[-190, 40], [210, -60], [-40, 75]], np.float32) * sc; P2 = np.array([[-40, 75], [210, -60], [-60, 135]], np.float32) * sc
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]], np.float32)
    for P, col in ((P2, (.72, .72, .7)), (P1, (.96, .96, .94))):
        Q = P @ R.T + [px, py]
        sh = np.zeros((H, W), np.float32); cv2.fillConvexPoly(sh, np.int32(Q + [40, 160]), 1., cv2.LINE_AA)
        c = c * (1 - .18 * cv2.GaussianBlur(sh, (0, 0), 30)[..., None])
        cv2.fillConvexPoly(c, np.int32(Q), col, cv2.LINE_AA)
    for k in range(18):  # dashed trail
        u = t / dur - k * .035
        if u < 0: break
        x, y = lerp(380, 640, eio(u)) - 190 * sc, lerp(1150, 820, eio(u)) + 50 * sc
        if k % 2 == 0: cv2.circle(c, (int(x), int(y)), 5, (.95, .95, .95), -1, cv2.LINE_AA)
    e = eo3(prog(t, .1, .35))
    c = _route_chip(c, e)
    return finish(c, t, foot, .45)


def _cloud():
    m = np.zeros((300, 520), np.float32); cv2.ellipse(m, (260, 150), (200, 90), 0, 0, 360, 1., -1); m = cv2.GaussianBlur(m, (0, 0), 40)
    return np.dstack([np.full_like(m, .92)] * 3 + [m])


def _route_chip(c, e):
    if e <= 0: return c
    a = text_rgba('BANDUNG', 44, fill=(10, 10, 10), track=4); b = text_rgba('TOKYO', 44, fill=(10, 10, 10), track=4)
    wd = a.shape[1] + b.shape[1] + 150; ht = a.shape[0] + 16
    pill = np.zeros((ht, wd, 4), np.float32); pill[..., :3] = .97; pill[..., 3] = 1
    pill[8:8 + a.shape[0], 10:10 + a.shape[1]] = ov4(pill[8:8 + a.shape[0], 10:10 + a.shape[1]], a)
    x2 = wd - b.shape[1] - 10; pill[8:8 + b.shape[0], x2:x2 + b.shape[1]] = ov4(pill[8:8 + b.shape[0], x2:x2 + b.shape[1]], b)
    mx = a.shape[1] + 20; cy = ht // 2
    cv2.line(pill, (mx + 10, cy), (mx + 110, cy), (.05, .05, .05, 1), 5, cv2.LINE_AA)
    cv2.fillConvexPoly(pill, np.int32([(mx + 112, cy), (mx + 92, cy - 14), (mx + 92, cy + 14)]), (.05, .05, .05, 1), cv2.LINE_AA)
    return put_rgba(c, pill, CX, 380 + 30 * (1 - e), e)


# ================================================================ lanyard badge
def _badge(front=True):
    def mk():
        bw_, bh = 560, 820
        b = Image.new('RGBA', (bw_, bh), (240, 240, 236, 255)); d = ImageDraw.Draw(b)
        d.rectangle((0, 0, bw_, 150), fill=(12, 12, 12)); f = lambda s: ImageFont.truetype(FT, s)
        d.text((bw_ / 2, 78), 'STUDENT' if front else 'STAFF', font=f(64), fill=(250, 250, 250), anchor='mm')
        d.rounded_rectangle((235, 20, 325, 44), radius=10, fill=(60, 60, 60))
        p = Image.open(A + 'rianti.png').convert('RGBA'); p = p.crop(p.getbbox()); ph = 380; p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
        win = Image.new('RGBA', (320, 360), (70, 70, 72, 255)); win.alpha_composite(p, ((320 - p.width) // 2, 16)); b.alpha_composite(win, (120, 190))
        if not front:
            b = b.convert('RGBA'); g = Image.fromarray((np.asarray(b.convert('L'))).astype('uint8')).convert('RGBA'); b = g if False else b
        d = ImageDraw.Draw(b)
        d.text((bw_ / 2, 620), 'TOKYO' if front else 'CONCEPT ARTIST', font=f(56 if front else 52), fill=(14, 14, 14), anchor='mm')
        d.text((bw_ / 2, 690), 'UNIVERSITY STUDENT' if front else 'JAPAN · GAME INDUSTRY', font=ImageFont.truetype(FT.replace('UltraBold', 'Regular'), 28), fill=(80, 80, 80), anchor='mm')
        for k in range(18): d.rectangle((60 + k * 24, 745, 60 + k * 24 + (8 if k % 3 else 14), 790), fill=(30, 30, 30))
        return np.asarray(b).astype(np.float32) / 255
    return cache(('badge', front), mk)


def S_badge(t, dur=3.3, flip=(.55, 1.0), tag_at=1.3, foot=('STUDENT  ›  CONCEPT ARTIST', "JAPAN'S GAME INDUSTRY")):
    c = bg_studio(t + 1) * .85
    bo = cache('badge_bokeh', lambda: cv2.GaussianBlur((noise(H, W, 40, 77, 1) > .78).astype(np.float32), (0, 0), 18))
    c = screen(c, np.dstack([np.roll(bo, int(t * 20), 1) * .25] * 3))
    roll = .14 * math.exp(-t * 1.1) * math.sin(t * 4.2) + .02
    fp = eio(prog(t, *flip)); yaw = fp * math.pi + .1 * math.sin(t * .8)
    front = math.cos(yaw) > 0
    tex = _badge(front)
    if not front: tex = tex[:, ::-1].copy()
    cy = 960 + 10 * math.sin(t * 2); s = lerp(1.0, 1.08, eio(t / dur))
    pts = corners3d(560 * s, 820 * s, CX, cy, yaw, .02, roll, F=2200)
    # lanyard from top to the badge's top edge
    top = (pts[0] + pts[1]) / 2
    for dx in (-60, 60):
        cv2.line(c, (int(CX + dx * .4), -10), (int(top[0] + dx * .45), int(top[1] + 6)), (.06, .06, .07), 26, cv2.LINE_AA)
        cv2.line(c, (int(CX + dx * .4), -10), (int(top[0] + dx * .45), int(top[1] + 6)), (.22, .22, .24), 18, cv2.LINE_AA)
    c = soft_shadow(c, pts, .55)
    t2 = cv2.resize(tex, (int(560 * s), int(820 * s)))
    wp = quad_warp(t2, pts.astype(np.float32))
    sh = abs(math.cos(yaw)) * .5 + .5
    c = over(c, wp * np.array([sh, sh, sh, 1], np.float32), wp[..., 3:4])
    gl = np.exp(-(((gx - lerp(200, 900, prog(t, 1.2, 2.4))) * .7 + (gy - 900) * .4) / 60) ** 2) * (wp[..., 3] > .5)
    c = screen(c, np.dstack([gl * .25] * 3))
    c = label(c, 'CONCEPT ARTIST · JAPAN', CX, 330, eo3(prog(t, tag_at, tag_at + .3)), size=40, track=6)
    return finish(c, t, foot)


# ================================================================ game shelf
def _case(img):
    def mk():
        im = Image.open(A + img).convert('RGBA'); h = 1000; im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255; a[..., 3] = 1
        a[:8] = (.85, .85, .87, 1); a[-8:] = (.85, .85, .87, 1); a[:, :8] = (.85, .85, .87, 1); a[:, -8:] = (.85, .85, .87, 1)
        return a
    return cache(('case', img), mk)


def S_shelf(t, dur=3.53, a_at=.88, b_at=2.8, swap=1.95, foot=None):
    c = np.full((H, W, 3), .03, np.float32)
    # shelf of spines in perspective (background)
    def spines():
        s = np.zeros((900, 2400, 4), np.float32); s[..., :3] = .05; s[..., 3] = 1
        rng = np.random.default_rng(2); x = 0
        while x < 2400:
            w = int(rng.integers(52, 70)); g = rng.uniform(.06, .16)
            cv2.rectangle(s, (x + 2, 40), (x + w - 2, 860), (g, g, g, 1), -1); cv2.rectangle(s, (x + 2, 40), (x + w - 2, 120), (g * 1.8, g * .4 + .05, g * .4 + .05, 1), -1)
            cv2.line(s, (x + 6, 140), (x + 6, 840), (g + .1, g + .1, g + .1, 1), 2); x += w
        cv2.rectangle(s, (0, 860), (2400, 900), (.12, .12, .12, 1), -1)
        return s
    sp = cache('spines', spines)
    off = lerp(-300, 300, t / dur)
    c, _ = plane(c, sp, CX + off, 520, .55, .05, 0., z=900, F=1600)
    c, _ = plane(c, sp[:, ::-1].copy(), CX + off - 200, 1500, .55, .05, 0., z=1100, F=1600)
    c = cv2.GaussianBlur(c, (0, 0), 6) * .7
    c = screen(c, np.dstack([lamp(540, 860, 600, 700)[..., 0] * .14] * 3))
    which = 'zelda.jpg' if t < swap else 'ninjala.jpg'; at = a_at if t < swap else b_at; st = 0 if t < swap else swap
    e = eio(prog(t, st, at)); out_ = eio(prog(t, swap - .25, swap)) if t < swap else 0
    yaw = lerp(1.25, -.04, e) + .03 * math.sin(t * 1.5); x = lerp(CX + (380 if t < swap else -380), CX, e) - out_ * 1400
    push = eio(prog(t, at + .35, (swap if t < swap else dur) - .05))
    h = lerp(1080, 1500, push * .5); cy = CY + lerp(0, -260, push * .5)
    c, _ = card3d(c, None, x, cy, h, yaw, .02, 0., img=cv2.resize(_case(which), (int(_case(which).shape[1] * h / 1000), int(h))), thick=34, shadow=.6,
                  sweep=lerp(-.3, 1.3, prog(t, st + .2, st + 1.6)))
    tag = 'PRODUCTION ART' if t < swap else 'CHARACTER DESIGN'
    c = chip(c, tag, CX, 1330, prog(t, at + .25, at + .45), 'real', 40)
    f = ('THE LEGEND OF ZELDA: BREATH OF THE WILD', 'NINTENDO · 2017 · PRODUCTION ART') if t < swap else ('NINJALA', 'GUNGHO · 2020 · CHARACTER DESIGN')
    return finish(c, t, f)


# ================================================================ drawing tablet POV
def _strokes():
    rng = np.random.default_rng(14); S = []
    for k in range(26):
        x0, y0 = rng.uniform(.25, .75), rng.uniform(.2, .8); a = rng.uniform(0, math.tau); L = rng.uniform(.08, .28)
        pts = [(x0 + math.cos(a + .6 * math.sin(u * 3)) * L * u, y0 + math.sin(a + .6 * math.sin(u * 3)) * L * u) for u in np.linspace(0, 1, 20)]
        S.append(pts)
    return S
STROKES = _strokes()


def S_tablet(t, dur=3.38, year_at=.08, click=2.38, foot=('2ND ILLUSTRATION GRAND PRIX · 2020', "THEME: POKÉMON'S COOL MOMENTS")):
    c = bg_noir(t) * .5
    TW, TH = 1000, 1340
    tab = np.zeros((TH, TW, 4), np.float32); tab[..., :3] = .05; tab[..., 3] = 1
    cv2.rectangle(tab, (0, 0), (TW - 1, TH - 1), (.16, .16, .17, 1), 10)
    sx0, sy0, sx1, sy1 = 50, 50, TW - 50, TH - 50
    scr = tab[sy0:sy1, sx0:sx1]; scr[..., :3] = .13
    sw, sh = sx1 - sx0, sy1 - sy0
    p = min(1, t / 2.0); tot = len(STROKES); n = p * tot; tip = None
    for i, s in enumerate(STROKES):
        if i >= n: break
        k = int(min(1, n - i) * (len(s) - 1)) + 1
        pts = np.int32([(x * sw, y * sh) for x, y in s[:k]]); cv2.polylines(scr, [pts], False, (.92, .92, .9, 1), 4 if i % 4 else 8, cv2.LINE_AA); tip = pts[-1]
    # SUBMIT button + cursor
    bx, by = sw - 330, sh - 130
    clicked = t >= click
    cv2.rectangle(scr, (bx, by), (bx + 280, by + 90), (.98, .98, .98, 1) if not clicked else (1., .85, .3, 1), -1)
    lb = text_rgba('SUBMIT' if not clicked else 'SENT', 40, fill=(10, 10, 10), track=4)
    lh, lw = lb.shape[:2]; scr[by + 45 - lh // 2:by + 45 - lh // 2 + lh, bx + 140 - lw // 2:bx + 140 - lw // 2 + lw] = ov4(scr[by + 45 - lh // 2:by + 45 - lh // 2 + lh, bx + 140 - lw // 2:bx + 140 - lw // 2 + lw], lb)
    tab[sy0:sy1, sx0:sx1] = scr
    yaw, pitch, roll, cx, cy = kf(t, [(0, .06, .42, -.04, 540, 900), (dur, -.04, .3, .03, 540, 920)])
    sc = lerp(.95, 1.03, t / dur); tab2 = cv2.resize(tab, (int(TW * sc), int(TH * sc)))
    pts = corners3d(tab2.shape[1], tab2.shape[0], cx, cy, yaw, pitch, roll, F=1900)
    c = soft_shadow(c, pts, .7, 40)
    wp = quad_warp(tab2, pts); c = over(c, wp, wp[..., 3:4])
    M = tex_map(pts, tab2.shape[1], tab2.shape[0])
    if tip is not None and t < 2.05:   # stylus
        x, y = mapp(M, (sx0 + tip[0]) * sc, (sy0 + tip[1]) * sc)
        cv2.line(c, (int(x + 30), int(y + 60)), (int(x + 330), int(y + 560)), (.02, .02, .02), 44, cv2.LINE_AA)
        cv2.line(c, (int(x), int(y)), (int(x + 300), int(y + 520)), (.15, .15, .16), 30, cv2.LINE_AA)
        cv2.line(c, (int(x + 6), int(y + 10)), (int(x + 290), int(y + 505)), (.45, .45, .48), 4, cv2.LINE_AA)
    else:   # cursor glides to SUBMIT
        u = eio(prog(t, 2.05, click - .05)); tx_, ty_ = (sx0 + bx + 150) * sc, (sy0 + by + 50) * sc
        x, y = mapp(M, lerp(tx_ - 400, tx_, u), lerp(ty_ - 360, ty_, u))
        cur = np.int32([(x, y), (x, y + 60), (x + 15, y + 46), (x + 28, y + 74), (x + 38, y + 69), (x + 25, y + 42), (x + 44, y + 42)])
        cv2.fillConvexPoly(c, cur[[0, 1, 2, 6]], (1, 1, 1), cv2.LINE_AA); cv2.polylines(c, [cur], True, (0, 0, 0), 3, cv2.LINE_AA)
        if clicked:
            r = 30 + 160 * eo3(prog(t, click, click + .4)); cv2.circle(c, (int(x), int(y)), int(r), (1, 1, 1), 3, cv2.LINE_AA)
    c = c * (.5 + .7 * lamp(540, 880, 700, 900))
    c = wstamp(c, '2020', 540, 330, t, year_at, rot=-6, size=140, seed=11)
    return finish(c, t, foot)


# ================================================================ entry sheets -> winning art
def _sheet():
    def mk():
        s = np.zeros((240, 180, 4), np.float32); s[..., :3] = .82; s[..., 3] = 1
        rng = np.random.default_rng(6)
        for k in range(7):
            pts = np.int32([(rng.integers(20, 160), rng.integers(20, 220)) for _ in range(4)]); cv2.polylines(s, [pts], False, (.3, .3, .32, 1), 2, cv2.LINE_AA)
        cv2.rectangle(s, (0, 0), (179, 239), (.6, .6, .6, 1), 2)
        return s
    return cache('sheet', mk)


def S_sheets(t, dur=3.97, count=(.05, 1.35), n=4050, dark_at=1.45, turn=1.62, award=3.3,
             foot=('2ND ILLUSTRATION GRAND PRIX · 2020', 'ZACIAN · RIANTI HIDAYAT · JUDGE\'S AWARD')):
    c = bg_noir(t + 2) * .5
    rng = np.random.default_rng(3); sp = _sheet()
    dark = eio(prog(t, dark_at, dark_at + .3))
    lay = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W, 1), np.float32)
    items = []
    for k in range(140):
        z = rng.uniform(.35, 1.6); ang0 = rng.uniform(0, 360); spin = rng.uniform(-90, 90)
        x0 = rng.uniform(-200, W + 200); fall = rng.uniform(250, 700)
        y = (rng.uniform(-400, H) + t * fall / z) % (H + 500) - 250
        items.append((z, x0, y, ang0 + spin * t))
    for z, x, y, ang in sorted(items, key=lambda q: -q[0]):
        spr = rot_sprite(sp, ang, .9 / z); sh = 1.15 - .55 * z; spr = spr * np.array([sh, sh, sh, 1], np.float32)
        h_, w_ = spr.shape[:2]; x0_, y0_ = int(x - w_ / 2), int(y - h_ / 2)
        xs, ys, xe, ye = max(0, x0_), max(0, y0_), min(W, x0_ + w_), min(H, y0_ + h_)
        if xe > xs and ye > ys:
            sub = spr[ys - y0_:ye - y0_, xs - x0_:xe - x0_]
            lay[ys:ye, xs:xe] = over(lay[ys:ye, xs:xe], sub, sub[..., 3:4]); al[ys:ye, xs:xe] = np.maximum(al[ys:ye, xs:xe], sub[..., 3:4])
    c = over(c, np.dstack([lay, al[..., 0]]), al * (1 - dark * .88))
    # counter
    if t < dark_at + .3:
        v = n * eo3(prog(t, *count)); a = 1 - dark
        c = bigtext(c, fmt(v), CX, 760, a, size=210, track=2)
        c = label(c, 'ENTRIES', CX, 900, a * eo3(prog(t, .1, .3)), size=40, track=12)
    # the one sheet: glows, turns into the winning art
    if t >= dark_at:
        e = eio(prog(t, dark_at, turn + .55))
        zw = cache('zac', lambda: _zframe())
        yaw = lerp(math.pi, 0, eio(prog(t, turn, turn + .5)))
        hh = lerp(330, 640, e)
        img = zw if math.cos(yaw) > 0 else cv2.resize(_sheet(), (zw.shape[1], zw.shape[0]))
        c = flash(c, CX, CY, (1 - prog(t, turn + .3, turn + .9)) * e, 600, 500, .5)
        push = lerp(1., 1.08, prog(t, turn + .5, dur))
        c, _ = card3d(c, None, CX, CY - 20, hh * push, yaw if math.cos(yaw) > 0 else yaw - math.pi, .02, -.02 * e, img=cv2.resize(img, (int(img.shape[1] * hh * push / img.shape[0]), int(hh * push))),
                      thick=6, shadow=.6, glow=(.55, .7, 1.) if e > .6 else None, sweep=lerp(-.3, 1.3, prog(t, turn + .5, dur)))
    c = put_stamp(c, "JUDGE'S AWARD", CX, 1260, t, award, rot=-6, size=92, col=YEL, seed=5)
    if t >= award: c = mhit(c, t, award, .4)
    return finish(c, t, foot)


def _zframe():
    z = np.asarray(Image.open(A + 'zacian.png').convert('RGBA')).astype(np.float32) / 255
    h, w = z.shape[:2]; b = 18
    f = np.ones((h + 2 * b, w + 2 * b, 4), np.float32); f[..., :3] = .95; f[b:b + h, b:b + w] = z
    return f


# ================================================================ Impidimp: reversed fly-over + credit lift
def S_flyimp(t, dur=2.8, img='impidimp.png', lift_at=1.35, spot=(.154, .925), tag='1ST CARD', glow=(.8, .5, 1.),
             foot=('IMPIDIMP · BRILLIANT STARS 092/172', 'FEB 2022 · HER FIRST POKÉMON CARD')):
    c = bg_noir(t + 5) * .6
    h0 = 1020
    if t < lift_at:
        e = eio(prog(t, 0, 1.0))
        h = lerp(2700, h0, e); pitch = lerp(-.55, .03, e); yaw = lerp(.35, -.06, e); roll = lerp(-.12, 0, e)
        cx, cy = lerp(700, CX, e), lerp(1100, CY + 30, e)
    else:
        e = eio(prog(t, lift_at, lift_at + .7))
        h = lerp(h0, 3600, e); yaw = lerp(-.06, .02, e); pitch = lerp(.03, .0, e); roll = 0
        fx, fy = lerp(.5, spot[0], e), lerp(.5, spot[1], e); hw = h * .7327
        cx = CX - (fx - .5) * hw; cy = lerp(CY + 30, CY + 40, e) - (fy - .5) * h
    c, fr = card3d(c, img, cx, cy, h, yaw, pitch, roll, thick=10, shadow=.55, sweep=lerp(-.3, 1.3, prog(t, .4, 1.4)), glow=glow if t < lift_at else None, reflect=(cy + h / 2) if h < 1300 else None)
    if t >= lift_at + .55:   # editorial lift: dim everything but the credit line, yellow marker under it
        a = eo3(prog(t, lift_at + .55, lift_at + .85))
        bx, by = CX, CY + 40
        m = np.zeros((H, W), np.float32); cv2.rectangle(m, (bx - 470, by - 70), (bx + 470, by + 70), 1., -1); m = cv2.GaussianBlur(m, (0, 0), 30)
        c = c * (1 - (1 - m[..., None]) * .55 * a)
        k = lerp(1.25, 1., eo3(prog(t, lift_at + .6, lift_at + .9))); w2, h2 = int(470 * k), int(80 * k); L = 60
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = bx + sx * w2, by + sy * h2
            cv2.line(c, (x, y), (x - sx * L, y), (a, a, a), 7, cv2.LINE_AA); cv2.line(c, (x, y), (x, y - sy * L), (a, a, a), 7, cv2.LINE_AA)
    else:
        c = bigtext(c, tag, CX, 290, eo3(prog(t, .15, .4)), size=96, track=6)
    return finish(c, t, foot)


# ================================================================ 30 Pikachu ring -> #19 -> card -> 19/30
def _slot(n, hl=False):
    def mk():
        w, h = 300, 418; s = np.zeros((h, w, 4), np.float32); s[..., :3] = .08; s[..., 3] = 1
        cv2.rectangle(s, (4, 4), (w - 5, h - 5), (1, .86, .3, 1) if hl else (.55, .55, .55, 1), 7)
        tx = text_rgba(f'{n:02d}', 150, fill=(255, 220, 77) if hl else (235, 235, 235)); th, tw = tx.shape[:2]
        s[h // 2 - th // 2:h // 2 - th // 2 + th, w // 2 - tw // 2:w // 2 - tw // 2 + tw] = ov4(s[h // 2 - th // 2:h // 2 - th // 2 + th, w // 2 - tw // 2:w // 2 - tw // 2 + tw], tx)
        tx2 = text_rgba('/30', 40, fill=(160, 160, 160)); th, tw = tx2.shape[:2]
        s[330:330 + th, w // 2 - tw // 2:w // 2 - tw // 2 + tw] = ov4(s[330:330 + th, w // 2 - tw // 2:w // 2 - tw // 2 + tw], tx2)
        return s
    return cache(('slot', n, hl), mk)


def S_pika(t, dur=6.35, stop=3.84, flip=5.12, mark=(.34, .955), foot=None):
    c = bg_studio(t) * .6
    # rotation: fast -> brake -> #19 (index 18) faces camera at `stop`
    turns = 2.4
    u = eio(prog(t, 0, stop)) if t < stop else 1.
    th_final = -(18 / 30) * math.tau
    th = th_final - turns * math.tau * (1 - u) ** 1.6
    R = 1500; focus = t >= stop
    slots = []
    for i in range(30):
        a = i / 30 * math.tau + th
        x, z = R * math.sin(a), R * (1 - math.cos(a))
        slots.append((z, i, x, a))
    dimk = eio(prog(t, stop, stop + .3))
    camz = lerp(0, -260, eio(prog(t, stop, stop + .8)))
    for z, i, x, a in sorted(slots, key=lambda q: -q[0]):
        if i == 18 and t >= flip: continue
        im = _slot(i + 1, i == 18 and focus)
        yaw = -a
        sh = 1 - z / (2 * R) * .7
        if focus and i != 18: sh *= 1 - .75 * dimk
        col = im.copy(); col[..., :3] *= sh
        pts = corners3d(300, 418, CX + x, CY + 40 + .05 * z, yaw, -.08, 0., z=z + camz, F=2000)
        if math.cos(yaw) < .25: continue
        wp = quad_warp(col, pts); c = over(c, wp, wp[..., 3:4])
    if t < stop:
        c = bigtext(c, '30 PIKACHU', CX, 330, eo3(prog(t, .15, .4)), size=100, track=4)
        c = label(c, '30 ILLUSTRATORS · ONE IN EVERY PACK', CX, 430, eo3(prog(t, 1.4, 1.7)), size=32, track=5)
    if focus:
        c = c * (1 - .5 * dimk * (1 - lamp(CX, CY, 520, 700)))
        if t < flip: c = bigtext(c, '19/30', CX, 330, eo3(prog(t, stop + .05, stop + .3)), size=150, track=4, col=YEL)
    if t >= flip:   # slot 19 flips into the real card, then push onto its 19/30 mark
        e = eio(prog(t, flip, flip + .4)); yaw = lerp(math.pi / 2, 0, e)
        p = eio(prog(t, flip + .55, dur))
        h = lerp(1080, 2600, p); fx, fy = lerp(.5, mark[0], p), lerp(.5, mark[1], p); hw = h * .716
        cx = CX - (fx - .5) * hw; cy = CY + 20 - (fy - .5) * h
        c = flash(c, CX, CY, (1 - prog(t, flip, flip + .5)) * .9, 400, 600, .6)
        c, _ = card3d(c, 'pikachu35.png', cx, cy, h, yaw, 0., 0., thick=10, shadow=.6, glow=(1., .85, .35), sweep=lerp(-.3, 1.3, prog(t, flip + .2, dur)))
        if p > .9:
            cv2.ellipse(c, (CX, CY + 20), (230, 95), 0, 0, 360, (1, 1, 1), 5, cv2.LINE_AA)
    f = ('30TH CELEBRATION · SEPTEMBER 2026', '30 PIKACHU · 30 ILLUSTRATORS') if t < flip else ('PIKACHU · 30TH CELEBRATION 035/103 (JP)', 'ILLUS. RIANTI HIDAYAT · 19/30')
    return finish(c, t, f, .55)


# ================================================================ master set grid + name chips
def S_master(t, dur=2.85, a_at=.95, b_at=2.15, foot=('MASTER SET PIKACHU 30TH CELEBRATION (ID)', 'ALL 30 PIKACHU · AT KARD AVENUE')):
    c = bg_studio(t + 4) * .8
    e = eio(prog(t, 0, dur))
    m = cache('ms', lambda: np.asarray(Image.open(A + 'masterset.jpg').convert('RGBA')).astype(np.float32) / 255)
    h = lerp(2100, 1060, eio(prog(t, 0, 1.6))); yaw = lerp(.16, -.05, e); pitch = lerp(.12, .03, e)
    img = cv2.resize(m, (int(m.shape[1] * h / m.shape[0]), int(h)))
    c, _ = card3d(c, None, CX, CY + 70, h, yaw, pitch, 0., img=img, thick=14, shadow=.6, sweep=lerp(-.2, 1.3, prog(t, .6, dur)), reflect=CY + 70 + h / 2)
    c = chip(c, 'KEN SUGIMORI · 01/30', 290, 300, prog(t, a_at, a_at + .2), 'real', 30)
    c = chip(c, 'ATSUKO NISHIDA · 25/30', 790, 300, prog(t, b_at, b_at + .2), 'real', 30)
    return finish(c, t, foot)


# ================================================================ Electivire: glide + crackling lightning
def _bolt(rng, x0, y0, x1, y1, n=9, jit=40):
    pts = [(x0, y0)]
    for i in range(1, n):
        u = i / n; pts.append((lerp(x0, x1, u) + rng.normal(0, jit), lerp(y0, y1, u) + rng.normal(0, jit)))
    pts.append((x1, y1)); return np.int32(pts)


def S_volt(t, dur=3.62, img='electivire.png', foot=('ELECTIVIRE · DELTA REIGN 108/103', 'ILLUSTRATION RARE · NOVEMBER 2026')):
    c = bg_noir(t + 7) * .45
    # glide: close top-left -> lightning -> pull back to the whole card -> set-code close-up
    keys = [(0, 1250, .5, .5, -.45, .08), (1.0, 1120, .5, .5, .15, -.03), (1.75, 1150, .5, .5, .02, .0), (2.05, 3300, .64, .30, 0., 0.), (dur, 3300, .40, .30, 0., 0.)]   # full card first, then a slow right-to-left close-up
    h, fx, fy, yaw, pitch = kf(t, keys)
    hw = h * .7163
    cx, cy = CX - (fx - .5) * hw, CY - (fy - .5) * h
    c, fr = card3d(c, 'electivire_up.png' if h > 2000 else img, cx, cy + 20, h, yaw, pitch, 0., thick=10, shadow=.6, glow=(1., .8, .3) if h < 1600 else None, sweep=lerp(-.3, 1.3, prog(t, 1.6, 2.9)), reflect=(cy + 20 + h / 2) if h < 1300 else None)
    # crackling lightning around the card (heavy effect)
    rng = np.random.default_rng(int(t * 12))
    bolts = np.zeros((H, W), np.float32)
    for k in range(5):
        side = rng.integers(0, 4); P = fr
        a, b = P[side], P[(side + 1) % 4]; u = rng.uniform(.1, .9)
        x0, y0 = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
        x1, y1 = x0 + rng.normal(0, 260), y0 + rng.normal(0, 260)
        cv2.polylines(bolts, [_bolt(rng, x0, y0, x1, y1)], False, 1., 3, cv2.LINE_AA)
    glowb = cv2.GaussianBlur(bolts, (0, 0), 10) * 1.4 + bolts
    k = .65 + .35 * math.sin(t * 50)
    c = screen(c, np.dstack([glowb * k, glowb * k * .9, glowb * k * .55]))
    for at in (0.05, 1.32):
        c = flash(c, CX, CY, (1 - prog(t, at, at + .18)) * .9, 700, 900, .5)
    if h > 2000:   # close-up: keep logo, caption and credit line readable over the bright art
        g = np.clip((gy - 1380) / 300, 0, 1) * .85 + np.clip((300 - gy) / 260, 0, 1) * .75; c = c * (1 - g[..., None])
    return finish(c, t, foot)


# ================================================================ end-credits roll
def S_credits(t, dur=4.99, hl=(.9, 1.6), chip_at=2.75, quest_at=3.85, foot=('EIYUDEN CHRONICLE: HUNDRED HEROES · 2024', 'RABBIT & BEAR STUDIOS · BACKGROUND CONCEPT ART')):
    c = np.full((H, W, 3), .015, np.float32)
    rows = [('EIYUDEN CHRONICLE', 74, 1), ('HUNDRED HEROES', 44, .8), ('', 0, 0), ('DIRECTOR', 30, .55), ('YOSHITAKA MURAYAMA', 50, .9), ('', 0, 0),
            ('BACKGROUND CONCEPT ARTISTS', 30, .55), ('RIANTI HIDAYAT', 66, 1), ('', 0, 0), ('· · ·', 40, .4), ('', 0, 0), ('THANK YOU FOR PLAYING', 34, .55)]
    y0 = lerp(1250, 250, t / dur)
    y = y0
    for txt, sz, br in rows:
        if txt:
            if txt == 'RIANTI HIDAYAT':
                a = eo3(prog(t, *hl)); tx = text_rgba(txt, sz, track=4); tw = tx.shape[1]
                x1 = int(lerp(CX - tw / 2, CX + tw / 2, a))
                if a > 0:
                    cv2.rectangle(c, (int(CX - tw / 2 - 10), int(y - 42)), (x1 + 10, int(y + 42)), YEL, -1)
                c = put_rgba(c, text_rgba(txt, sz, fill=(12, 12, 12) if a > .5 else (250, 250, 250), track=4), CX, y, 1.)
            else:
                c = put_rgba(c, text_rgba(txt, sz, fill=tuple(int(250 * br) for _ in range(3)), track=4 if sz < 50 else 2), CX, y, 1.)
        y += (sz * 1.6 if sz else 70)
    c = c * np.clip(1 - np.abs(gy - 900) / 900, 0, 1)[..., None] ** .6
    c = chip(c, 'BY SUIKODEN CREATOR YOSHITAKA MURAYAMA', CX, 1180, prog(t, chip_at, chip_at + .2), 'real', 28)
    if t >= quest_at:
        e = eo3(prog(t, quest_at, quest_at + .2))
        box = np.zeros((170, 900, 4), np.float32); box[..., :3] = .03; box[..., 3] = .95; cv2.rectangle(box, (4, 4), (895, 165), (1, 1, 1, 1), 5)
        c = put_rgba(c, box, CX, 1340 + 30 * (1 - e), e)
        c = ttext(c, typed('QUEST COMPLETE.', t, quest_at + .05, 24), CX, 1340 + 30 * (1 - e), 64, e, shadow=False)
    return finish(c, t, foot, .5)


# ================================================================ glass display cabinet
def S_cabinet(t, dur=3.89, ats=(.15, .45, .75, 1.05), q_at=2.62, foot=('KARD AVENUE', 'AUTHENTIC · GUARANTEED')):
    c = np.full((H, W, 3), .03, np.float32)
    s = lerp(1.06, 1.0, eio(t / dur))
    x0, x1, y0, ym, y1 = 70, 1010, 250, 860, 1470
    def cab():
        k = np.full((H, W, 3), .035, np.float32)
        cv2.rectangle(k, (x0, y0), (x1, y1), (.06, .06, .065), -1)
        for yy in (ym, y1): cv2.rectangle(k, (x0, yy - 14), (x1, yy + 4), (.25, .25, .27), -1)
        cv2.rectangle(k, (x0, y0), (x1, y1), (.4, .4, .42), 8)
        for xx in (x0 + 470,): cv2.line(k, (xx, y0), (xx, y1), (.3, .3, .32), 6)
        return k
    c = cache('cab', cab).copy()
    for i, (n, col) in enumerate([('electivire_jp.png', (1., .8, .3)), ('masterset.jpg', None), ('zapdos_jp.png', (1., .6, .3)), ('bouffalant_jp.png', (.5, .9, .6))]):
        cx = 305 + (i % 2) * 470; cy = 560 + (i // 2) * 610
        e = eo3(prog(t, ats[i], ats[i] + .35))
        h = lerp(400, 500, e)
        im = None
        if n.endswith('.jpg'):
            m = cache('ms', lambda: np.asarray(Image.open(A + 'masterset.jpg').convert('RGBA')).astype(np.float32) / 255)
            im = cv2.resize(m, (int(m.shape[1] * h / m.shape[0]), int(h)))
        spot = cache(('cabl', cx, cy), lambda: lamp(cx, cy - 200, 180, 300)[..., 0])
        c = screen(c, np.dstack([spot * .35 * e] * 3))
        c, _ = card3d(c, None if im is not None else n, cx, cy + lerp(30, 0, e), h, lerp(.2, -.03, e) + .02 * math.sin(t + i), .02, 0., img=im, thick=8,
                      shadow=.6, alpha=min(1, e * 1.6), glow=col if e > .8 else None, sweep=lerp(-.3, 1.3, prog(t, ats[i] + .2, ats[i] + 1.5)))
        lab = ['ELECTIVIRE AR (JP)', '30 PIKACHU (ID)', 'GALARIAN ZAPDOS AR (JP)', 'BOUFFALANT EX SAR (JP)'][i]
        c = label(c, lab, cx, cy + 290, e, size=22, track=3)
        if t >= q_at + i * .1:
            c = bigtext(c, '?', cx + 175, cy - 270, prog(t, q_at + i * .1, q_at + i * .1 + .2), size=110, col=YEL)
    gl = np.clip(1 - np.abs((gx - lerp(0, 1100, prog(t, .3, 2.6))) + (gy - 900) * .35) / 120, 0, 1)
    c = screen(c, np.dstack([gl * .08] * 3))
    M = cv2.getRotationMatrix2D((CX, CY), 0, s); c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return finish(c, t, foot, .5)


SC.update({'desk': S_desk, 'sleeve': S_sleeve, 'name': S_name, 'crt': S_crt, 'jobs': S_jobs, 'plane': S_plane, 'badge': S_badge,
           'shelf': S_shelf, 'tablet': S_tablet, 'sheets': S_sheets, 'flyimp': S_flyimp, 'pika': S_pika, 'master': S_master,
           'volt': S_volt, 'credits': S_credits, 'cabinet': S_cabinet})

# ================================================================ v2: retro-RPG journey (pixel worlds, mono) + desk props
LW, LH, PX = 180, 320, 6
def up(im): return cv2.resize(im, (W, H), interpolation=cv2.INTER_NEAREST)

def spr(rows, pal):
    h, w = len(rows), len(rows[0]); im = np.zeros((h, w, 4), np.float32)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal: im[y, x] = pal[ch] + (1.,)
    return im

PAL = {'k': (.04, .04, .04), 'd': (.25, .25, .26), 'g': (.55, .55, .56), 'w': (.95, .95, .93), 's': (.8, .74, .68)}
HERO = [['..kkkk..', '.kkkkkk.', 'kkssssk.', 'kwkswks.', 'kssssss.', '.kssss..', '..dwwd..', '.dwwwwd.', '.dwwwwd.', '..dddd..', '..k..k..', '..k..k..'],
        ['..kkkk..', '.kkkkkk.', 'kkssssk.', 'kwkswks.', 'kssssss.', '.kssss..', '..dwwd..', '.dwwwwd.', '.dwwwwd.', '..dddd..', '..k...k.', '.k....k.']]
PLANE = ['....w....', '....w....', '...www...', 'wwwwwwwww', '.wwwwwww.', '....w....', '...www...']
CHEST_C = ['.kkkkkkkkkkkkkk.', 'kddddddddddddddk', 'kdggggggggggggdk', 'kkkkkkkwwkkkkkkk', 'kddddddwwddddddk', 'kdggggggggggggdk', 'kdggggggggggggdk', 'kddddddddddddddk', 'kkkkkkkkkkkkkkkk']
CHEST_O = ['kkkkkkkkkkkkkkkk', 'kddddddddddddddk', 'k..............k', 'kkkkkkkkkkkkkkkk', 'kddddddddddddddk', 'kdggggggggggggdk', 'kdggggggggggggdk', 'kddddddddddddddk', 'kkkkkkkkkkkkkkkk']

def blit(c, s_, x, y, k=1):
    if k != 1: s_ = cv2.resize(s_, (s_.shape[1] * k, s_.shape[0] * k), interpolation=cv2.INTER_NEAREST)
    h, w = s_.shape[:2]; x, y = int(x), int(y)
    xs, ys, xe, ye = max(0, x), max(0, y), min(c.shape[1], x + w), min(c.shape[0], y + h)
    if xe <= xs or ye <= ys: return c
    sub = s_[ys - y:ye - y, xs - x:xe - x]; c[ys:ye, xs:xe] = over(c[ys:ye, xs:xe], sub, sub[..., 3:4]); return c

def grass(t=0, seed=1, ox=0):
    def mk():
        c = np.full((LH * 2, LW * 2, 3), .16, np.float32); rng = np.random.default_rng(seed)
        for _ in range(900):
            x, y = rng.integers(0, LW * 2), rng.integers(0, LH * 2); c[y, x] = .24 if rng.random() < .7 else .1
        return c
    g = cache(('grass', seed), mk); ox = int(ox) % LW; return g[:LH, ox:ox + LW].copy()

def dialog(c, lines, t, t0, y=1250, h=210, cps=26):
    if t < t0: return c
    e = eo3(prog(t, t0, t0 + .15))
    box = np.zeros((h, 940, 4), np.float32); box[..., :3] = .03; box[..., 3] = .95
    cv2.rectangle(box, (5, 5), (934, h - 6), (1, 1, 1, 1), 6); cv2.rectangle(box, (16, 16), (923, h - 17), (1, 1, 1, .3), 2)
    c = put_rgba(c, box, CX, y + 20 * (1 - e), e)
    tt = t0 + .1
    for i, (s_, sz, col) in enumerate(lines):
        c = ltext(c, typed(s_, t, tt, cps), 110, y - h / 2 + 55 + i * (sz + 22) + 20 * (1 - e), sz, e, fill=col, track=3); tt += len(s_) / cps
    if int(t * 3) % 2 == 0: cv2.fillConvexPoly(c, np.int32([(965, y + h / 2 - 40), (995, y + h / 2 - 40), (980, y + h / 2 - 22)]), (1, 1, 1), cv2.LINE_AA)
    return c

def town(c, x, y, sign):
    b = spr(['....kkkk....', '...kddddk...', '..kddddddk..', '.kddddddddk.', 'kkkkkkkkkkkk', '.kwwwwwwwwk.', '.kwkkwwkkwk.', '.kwkkwwkkwk.', '.kwwwkkwwwk.', '.kwwwkkwwwk.', '.kkkkkkkkkk.'], PAL)
    return blit(c, b, x, y, 2)

def S_world(t, dur=2.72, q=(.5, 1.0, 1.5), found_at=1.45, foot=('BANDUNG · INDONESIA', 'BACK THEN: NO GAME INDUSTRY, SHE SAYS')):
    c = grass(t, 1, t * 6)
    for i, x in enumerate((6, 66, 126)): c = blit(c, spr(['....kkkk....', '...kddddk...', '..kddddddk..', '.kddddddddk.', 'kkkkkkkkkkkk', '.kwwwwwwwwk.', '.kwkkwwkkwk.', '.kwkkwwkkwk.', '.kwwwkkwwwk.', '.kwwwkkwwwk.', '.kkkkkkkkkk.'], PAL), x, 104 - (i % 2) * 16, 4)
    hx = lerp(10, 140, eio(t / dur)); fr = HERO[int(t * 8) % 2]
    c = blit(c, spr(fr, PAL), hx, 176, 4)
    big = up(c)
    for i, x in enumerate((6, 66, 126)):
        a = eo3(prog(t, q[i], q[i] + .15)); y0 = 104 - (i % 2) * 16
        big = bigtext(big, '?', (x + 24) * PX, (y0 - 12) * PX, a, size=130, col=YEL)
        big = label(big, 'GAME STUDIO', (x + 24) * PX, (y0 + 50) * PX, eo3(prog(t, .1 + i * .1, .3 + i * .1)), size=24, track=2)
    big = dialog(big, [('GAME STUDIO?', 40, (200, 200, 200)), ('...NOT FOUND.', 56, (250, 250, 250))], t, found_at, y=1300, h=220)
    big = label(big, 'BANDUNG', CX, 330, eo3(prog(t, 0, .2)), size=56, track=10)
    return finish(big, t, foot, .45)

ISL_ID = [[(14, 262), (40, 258), (70, 262), (96, 268), (92, 274), (60, 272), (30, 270), (12, 268)], [(4, 210), (20, 222), (34, 240), (28, 246), (12, 230), (2, 220)], [(60, 200), (82, 196), (90, 214), (76, 232), (62, 222)]]
ISL_JP = [[(150, 40), (160, 46), (158, 58), (148, 54)], [(146, 64), (154, 70), (150, 92), (140, 110), (128, 118), (122, 112), (134, 98), (142, 78)], [(116, 120), (124, 124), (116, 132), (108, 128)]]
def S_flight(t, dur=1.55, foot=('BANDUNG  —  TOKYO', 'OFF TO STUDY IN JAPAN')):
    c = np.full((LH, LW, 3), .07, np.float32)
    rng = np.random.default_rng(4)
    for _ in range(140):
        x, y = rng.integers(0, LW), rng.integers(0, LH); x2 = (x + int(t * 10)) % LW; c[y, x2:x2 + 3] = .16
    for P in ISL_ID + ISL_JP:
        cv2.fillPoly(c, [np.int32(P)], (.42, .42, .43)); cv2.polylines(c, [np.int32(P)], True, (.75, .75, .76), 1)
    a, b = np.array([40., 262.]), np.array([136., 96.])
    u = eio(prog(t, .1, dur - .15))
    for k in range(int(u * 26)):
        p = a + (b - a) * (k / 26) + np.array([-20, 0]) * math.sin(math.pi * k / 26)
        if k % 2 == 0: c[int(p[1]):int(p[1]) + 2, int(p[0]):int(p[0]) + 2] = .95
    p = a + (b - a) * u + np.array([-20, 0]) * math.sin(math.pi * u)
    c = blit(c, spr(PLANE, PAL), p[0] - 4, p[1] - 3, 1)
    for q in (a, b): cv2.rectangle(c, (int(q[0]) - 2, int(q[1]) - 2), (int(q[0]) + 2, int(q[1]) + 2), (1, 1, 1), -1)
    big = up(c)
    big = label(big, 'BANDUNG', a[0] * PX + 80, a[1] * PX - 70, 1., size=34, track=6)
    big = label(big, 'TOKYO', b[0] * PX - 170, b[1] * PX, eo3(prog(t, dur - .35, dur - .15)), size=34, track=6)
    big = label(big, 'INDONESIA', 330, 1680 - 290, .55, size=24, track=8); big = label(big, 'JAPAN', 870, 300, .55, size=24, track=8)
    if u >= .98: big = flash(big, b[0] * PX, b[1] * PX, 1 - prog(t, dur - .15, dur + .1), 200, 200, .8)
    return finish(big, t, foot, .4)

def _pixface():
    p = Image.open(A + 'rianti.png').convert('RGBA'); p = p.crop(p.getbbox()); p = p.crop((0, 0, p.width, int(p.width * 1.0)))
    p = p.resize((36, 36), Image.BILINEAR).convert('LA').convert('RGBA'); a = np.asarray(p).astype(np.float32) / 255
    a[..., :3] = np.round(a[..., :3] * 5) / 5; return a

def S_status(t, dur=3.3, change=.75, foot=("JAPAN'S GAME INDUSTRY", 'STUDENT  >  CONCEPT ARTIST')):
    c = np.full((LH, LW, 3), .05, np.float32)
    cv2.rectangle(c, (8, 52), (171, 232), (.95, .95, .95), 1); cv2.rectangle(c, (10, 54), (169, 230), (.3, .3, .3), 1)
    c = blit(c, _pixface(), 14, 62, 1)
    for i in range(4):  # stat bars fill
        cv2.rectangle(c, (60, 150 + i * 16), (164, 156 + i * 16), (.2, .2, .2), -1)
        f = eo3(prog(t, change + .2 + i * .12, change + .6 + i * .12)); L = int((.4 + .15 * i) * 104 + f * (.55 - .12 * i) * 104 * (t > change))
        cv2.rectangle(c, (60, 150 + i * 16), (60 + min(104, L), 156 + i * 16), (.95, .95, .95), -1)
    big = up(c)
    if t >= change: big = flash(big, CX, 800, 1 - prog(t, change, change + .35), 700, 700, .7)
    cls = 'STUDENT' if t < change else 'CONCEPT ARTIST'
    big = ltext(big, 'RIANTI HIDAYAT', 330, 420, 46, 1., track=3)
    big = ltext(big, 'CLASS', 330, 500, 26, 1., fill=(160, 160, 160), track=6)
    big = ltext(big, cls, 330, 560, 50 if t >= change else 44, 1., fill=(255, 216, 77) if t >= change else (230, 230, 230), track=2)
    big = ltext(big, 'BASE', 330, 640, 26, 1., fill=(160, 160, 160), track=6); big = ltext(big, 'TOKYO, JAPAN', 330, 690, 36, 1., track=3)
    for i, s_ in enumerate(['DRAWING', 'CONCEPT ART', 'CHARACTERS', 'WORLDS']):
        big = ltext(big, s_, 70, (150 + i * 16) * PX + 18, 26, 1., fill=(200, 200, 200), track=2)
    big = bigtext(big, 'CLASS CHANGE!', CX, 300, eo3(prog(t, change, change + .2)), size=86, track=4, col=YEL)
    return finish(big, t, foot, .4)

def S_itemget(t, dur=3.53, a_at=.87, b_at=2.8, swap=1.95, foot=None):
    first = t < swap; at = a_at if first else b_at; t0 = 0 if first else swap
    open_ = t >= at - .35
    c = np.full((LH, LW, 3), .05, np.float32)
    for y in range(200, LH, 12): c[y:y + 1] = .1
    c = blit(c, spr(CHEST_O if open_ else CHEST_C, PAL), 58, 208, 4)
    big = up(c)
    rays = cache('rays', lambda: np.clip(np.cos(np.arctan2(gy - 1250, gx - CX) * 14), 0, 1) ** 6 * np.exp(-np.hypot(gx - CX, gy - 1250) / 900))
    if open_: big = screen(big, np.dstack([rays * eo3(prog(t, at - .35, at)) * .55] * 3))
    e = eio(prog(t, at - .35, at + .15)); out_ = eio(prog(t, swap - .25, swap)) if first else 0
    name = 'zelda.jpg' if first else 'ninjala.jpg'; h = lerp(300, 840, e)
    if open_:
        img = cv2.resize(_case(name), (int(_case(name).shape[1] * h / 1000), int(h)))
        big, _ = card3d(big, None, CX + out_ * 1300, lerp(1230, 830, e), h, .12 * math.sin(t * 2.2), .02, 0., img=img, thick=24, shadow=.5, alpha=min(1, e * 3), sweep=lerp(-.3, 1.3, prog(t, at, at + 1.)))
    tag = 'PRODUCTION ART' if first else 'CHARACTER DESIGN'
    big = bigtext(big, 'ITEM GET!', CX, 305, eo3(prog(t, at, at + .2)) * (1 - out_), size=96, track=4, col=YEL)
    big = chip(big, tag, CX, 1320, prog(t, at + .15, at + .35) * (1 - out_), 'real', 40)
    f = ('THE LEGEND OF ZELDA: BREATH OF THE WILD', 'NINTENDO · 2017 · PRODUCTION ART') if first else ('NINJALA', 'GUNGHO · 2020 · CHARACTER DESIGN')
    return finish(big, t, f, .45)

SC.update({'world': S_world, 'flight': S_flight, 'status': S_status, 'itemget': S_itemget})


if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w_' + name)][0]
    kw = dict(s.get('world', {})); kw['dur'] = s['dur']
    fn = lambda t: SC[s['world_fn']](t, **kw)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(s['dur'] * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = fn(t)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
