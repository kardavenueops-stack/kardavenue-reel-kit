"""glow_worlds.py - prerender scenes for "Debut vs Sekarang: Glow Up Ilustrator Pokemon TCG" (engine v3.9.2 worlds).

python3 glow_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]
Monochrome worlds; colour only from the cards and the artists' own avatars. The engine adds captions, badges,
logo, transitions. Every artist beat: DEBUT card + artist chip -> glow-up -> NOW card.
"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, bw, over, screen, card3d, text_rgba, put_rgba,
                    ink_burst, bg_manga, bg_noir, bg_ink, bg_arena, bg_studio, bg_gallery, framed, shuchusen, vignette,
                    grain, cache, footer, noise, focus_blur)
from op16_worlds import label, flash, mhit, SCENES as OPS

SCENES = dict(OPS)
CW = .716   # card width / height


# ---------------------------------------------------------------- shared pieces
def bg_bokeh(t, seed=4):
    """Charcoal bokeh: soft grey discs drifting upward on near-black (monochrome)."""
    base = cache('bk_base', lambda: np.dstack([.03 + .02 * noise(H, W, 300, 9, 2)] * 3).astype(np.float32))
    c = base.copy(); rng = np.random.default_rng(seed)
    lay = np.zeros((H, W), np.float32)
    for k in range(26):
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H); r = rng.uniform(30, 120); sp = rng.uniform(10, 35); a = rng.uniform(.05, .16)
        y = (y0 - sp * t) % (H + 300) - 150; x = x0 + 18 * math.sin(t * .4 + k)
        cv2.circle(lay, (int(x), int(y)), int(r), a, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 9)
    return screen(c, np.dstack([lay] * 3))


def bg_stars(t, seed=7):
    """Night studio for Jirachi: black, slow star field + a soft moon-pool glow (monochrome)."""
    c = np.full((H, W, 3), .025, np.float32)
    pts = cache('st_pts', lambda: np.random.default_rng(seed).uniform(0, 1, (220, 3)))
    lay = np.zeros((H, W), np.float32)
    for x, y, s in pts:
        tw = .5 + .5 * math.sin(t * (1 + 3 * s) + x * 40)
        cv2.circle(lay, (int(x * W), int((y * H + 14 * t * (s + .3)) % H)), 1 + int(2 * s), .25 + .6 * tw * s, -1, cv2.LINE_AA)
    lay = lay + cv2.GaussianBlur(lay, (0, 0), 4) * 1.5
    pool = np.exp(-(((gx - W / 2) / 560) ** 2 + ((gy - 860) / 700) ** 2)) * .16
    return screen(c, np.dstack([lay + pool] * 3))


# ---------------------------------------------------------------- per-illustrator worlds (all monochrome)
def bg_paper(t):
    """Drafting paper (art school): charcoal sheet, fine blueprint grid, faint pencil gesture strokes drifting."""
    tex = cache('pp_tex', lambda: noise(H, W, 60, 41, 3))
    c = np.dstack([.07 + .03 * tex] * 3).astype(np.float32)
    g = cache('pp_grid', lambda: _grid())
    st = cache('pp_str', lambda: _strokes())
    c = screen(c, np.dstack([g * .10] * 3))
    c = screen(c, np.dstack([np.roll(st, int(10 * t), 1) * .16] * 3))
    pool = np.exp(-(((gx - W / 2) / 600) ** 2 + ((gy - 860) / 760) ** 2)) * .10
    return screen(c, np.dstack([pool] * 3))


def _grid():
    m = np.zeros((H, W), np.float32)
    for x in range(0, W, 36): cv2.line(m, (x, 0), (x, H), .35 if x % 180 else 1., 1)
    for y in range(0, H, 36): cv2.line(m, (0, y), (W, y), .35 if y % 180 else 1., 1)
    return m


def _strokes():
    m = np.zeros((H, W), np.float32); rng = np.random.default_rng(5)
    for k in range(22):
        x, y = rng.uniform(0, W), rng.uniform(0, H); pts = []
        for j in range(12):
            pts.append((x, y)); x += rng.uniform(-30, 60); y += rng.uniform(-40, 40)
        cv2.polylines(m, [np.array(pts, np.int32)], False, rng.uniform(.4, 1.), 2, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), .8)


def bg_forest(t):
    """Fantasy forest at night: layered trunk silhouettes with parallax, ground fog, rising motes (monochrome)."""
    c = np.full((H, W, 3), .03, np.float32)
    glow = np.exp(-(((gx - W / 2) / 700) ** 2 + ((gy - 700) / 900) ** 2)) * .20
    c = screen(c, np.dstack([glow] * 3))
    for layer, (n, wd, sh, sp, seed) in enumerate([(9, 46, .10, 6, 1), (6, 80, .06, 14, 2), (4, 140, .02, 26, 3)]):
        m = cache(f'fr_l{layer}', lambda n=n, wd=wd, seed=seed: _trunks(n, wd, seed))
        mm = np.roll(m, int(sp * t), 1)
        c = c * (1 - mm[..., None]) + mm[..., None] * sh
    fog = cache('fr_fog', lambda: noise(H, W, 260, 77, 3))
    f = np.clip((gy - 1150) / 700, 0, 1) * (.10 + .10 * np.roll(fog, int(-30 * t), 1))
    c = screen(c, np.dstack([f] * 3))
    lay = np.zeros((H, W), np.float32); rng = np.random.default_rng(9)
    for k in range(40):
        x = rng.uniform(0, W) + 20 * math.sin(t * .6 + k); y = (rng.uniform(0, H) - 40 * t * rng.uniform(.4, 1.2)) % H
        cv2.circle(lay, (int(x), int(y)), int(rng.uniform(2, 5)), rng.uniform(.3, .8), -1, cv2.LINE_AA)
    return screen(c, np.dstack([cv2.GaussianBlur(lay, (0, 0), 2.5) * .6] * 3))


def _trunks(n, wd, seed):
    m = np.zeros((H, W), np.float32); rng = np.random.default_rng(seed)
    for k in range(n):
        x = rng.uniform(-50, W + 50); w = wd * rng.uniform(.7, 1.3); lean = rng.uniform(-60, 60)
        pts = np.array([[x - w / 2, H], [x + w / 2, H], [x + w / 4 + lean, -20], [x - w / 4 + lean, -20]], np.int32)
        cv2.fillPoly(m, [pts], 1.)
        for b in range(3):
            y0 = rng.uniform(200, 1100); cv2.line(m, (int(x + lean * (1 - y0 / H)), int(y0)), (int(x + rng.choice([-1, 1]) * rng.uniform(120, 260)), int(y0 - rng.uniform(80, 200))), 1., max(3, int(w / 6)))
    return cv2.GaussianBlur(m, (0, 0), 1.5)


def bg_water(t):
    """Underwater light: moving caustic network over deep black, light shafts from the surface (monochrome)."""
    def ca(tt):
        a = cv2.resize(noise(H // 4, W // 4, 34, 11, 2), (W, H)); return a
    n1 = cache('wt_n1', lambda: ca(0)); n2 = cache('wt_n2', lambda: cv2.resize(noise(H // 4, W // 4, 22, 12, 2), (W, H)))
    ph = np.sin((np.roll(n1, int(20 * t), 0) * 9 + np.roll(n2, int(-14 * t), 1) * 7 + t * .9) * math.pi)
    cs = np.clip(1 - np.abs(ph) * 6, 0, 1) ** 2
    c = np.dstack([.02 + cs * .12 * np.clip(1 - gy / H, .3, 1)] * 3).astype(np.float32)
    rays = np.zeros((H, W), np.float32)
    for k in range(6):
        x0 = 120 + k * 170 + 40 * math.sin(t * .3 + k)
        cv2.fillPoly(rays, [np.array([[x0 - 30, -10], [x0 + 30, -10], [x0 + 160, H], [x0 + 40, H]], np.int32)], .5)
    rays = cv2.GaussianBlur(rays, (0, 0), 40) * np.clip(1 - gy / (H * .9), 0, 1)
    return screen(c, np.dstack([rays * .22] * 3))


def bg_ring(t):
    """Wrestling ring: three ropes in perspective, turnbuckle posts, top spotlight cone, flashbulb crowd (monochrome)."""
    c = np.full((H, W, 3), .025, np.float32)
    crowd = cache('rg_cr', lambda: noise(H, W, 18, 61, 2))
    c = c + np.dstack([crowd * .04 * (gy < 1000)] * 3)
    m = np.zeros((H, W), np.float32)
    for k, y in enumerate((1180, 1300, 1420)):
        cv2.line(m, (-40, y - 120), (W + 40, y + 60), 1., 7 + 2 * k, cv2.LINE_AA)
    for x in (70, 1010): cv2.rectangle(m, (x - 16, 1000), (x + 16, H), .6, -1)
    c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 1.5) * .45] * 3))
    cone = np.clip(1 - np.abs(gx - W / 2) / (90 + gy * .40), 0, 1) ** 1.4 * np.clip(1 - gy / (H * 1.05), 0, 1)
    c = screen(c, np.dstack([cone * .28] * 3))
    fb = np.zeros((H, W), np.float32); rng = np.random.default_rng(int(t * 6) % 50)
    for k in range(6):
        cv2.circle(fb, (int(rng.uniform(0, W)), int(rng.uniform(150, 950))), int(rng.uniform(6, 14)), 1., -1)
    return screen(c, np.dstack([cv2.GaussianBlur(fb, (0, 0), 6) * .9] * 3))


def bg_sun(t):
    """Beach day in black and white: slowly turning sun rays from the top right, horizon line, glittering sea."""
    ang = np.arctan2(gy - 200, gx - 880) + t * .04
    rays = (np.cos(ang * 22) * .5 + .5) ** 6 * np.exp(-np.hypot(gx - 880, gy - 200) / 1400)
    c = np.dstack([.05 + .10 * np.clip(1 - gy / H, 0, 1)] * 3).astype(np.float32)
    c = screen(c, np.dstack([rays * .20 + np.exp(-np.hypot(gx - 880, gy - 200) / 160) * .5] * 3))
    sea = (gy > 1250).astype(np.float32)
    gl = cache('sn_gl', lambda: noise(H, W, 6, 5, 1))
    sp = np.clip((np.roll(gl, int(40 * t), 1) - .82) * 8, 0, 1) * sea * np.clip(1 - np.abs(gx - 880) / 700, 0, 1)
    c = c * (1 - sea[..., None] * .35) + np.dstack([sp * .5] * 3)
    return c


def bg_halftone(t):
    """Manga screentone: big halftone dots fading across the frame, black ink speed lines (Fist of the North Star)."""
    d = cache('ht_d', lambda: _halftone())
    c = np.dstack([.04 + d * .16] * 3).astype(np.float32)
    fl = cache('ht_sl', lambda: shuchusen(0, cy=820, n=180, seed=31))
    c = c * (1 - fl[..., None] * .7)
    c = screen(c, np.dstack([np.exp(-(((gx - 560) / 520) ** 2 + ((gy - 800) / 640) ** 2)) * .22] * 3))
    return np.roll(c, int(6 * math.sin(t * 2)), 0)


def _halftone():
    m = np.zeros((H, W), np.float32)
    for y in range(0, H, 22):
        for x in range((y // 22) % 2 * 11, W, 22):
            r = 9 * np.clip(1 - (x + y) / (W + H) * 1.3, .05, 1)
            cv2.circle(m, (x, y), int(r), 1., -1, cv2.LINE_AA)
    return m


def world(name, t, dur=3.0):
    if name == 'noir': return bg_noir(t) * .9
    if name == 'arena': return bg_arena(t) * .85
    if name == 'studio': return bg_studio(t)
    if name == 'gallery': return bg_gallery(t)
    if name == 'manga': return bg_manga(t, dur) * .85
    if name == 'bokeh': return bg_bokeh(t)
    if name == 'stars': return bg_stars(t)
    if name == 'paper': return bg_paper(t)
    if name == 'forest': return bg_forest(t)
    if name == 'water': return bg_water(t)
    if name == 'ring': return bg_ring(t)
    if name == 'sun': return bg_sun(t)
    if name == 'halftone': return bg_halftone(t)
    c = cache('gw_ink', lambda: bg_ink(2.0, (.3, .3, .3), seed=23) * .8); return np.roll(c, int(-20 * t), 0)


_CH = {}
def chip(c, key, cx, cy, size, a, tilt=0., name=None, t=0.):
    """Artist avatar sticker: bordered square, pops in with a little overshoot, soft shadow, slight bob."""
    if a <= 0: return c
    if key not in _CH: _CH[key] = rgba(key + '.png')
    im = _CH[key]; s = size / im.shape[0] * lerp(.55, 1, eback(a))
    m = cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), tilt + 4 * (1 - a), s)
    ww, hh = int(im.shape[1] * s * 1.25), int(im.shape[0] * s * 1.25)
    m[0, 2] += ww / 2 - im.shape[1] / 2; m[1, 2] += hh / 2 - im.shape[0] / 2
    r = cv2.warpAffine(im, m, (ww, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    cy = cy + 6 * math.sin(t * 1.6)
    sh = r.copy(); sh[..., :3] = 0; sh = cv2.GaussianBlur(sh, (0, 0), 16)
    c = put_rgba(c, sh, cx + 14, cy + 22, .7 * min(1, a * 2))
    c = put_rgba(c, r, cx, cy, min(1, a * 2))
    if name: c = label(c, name, cx, cy + size / 2 + 34, eo3(prog(a, .5, 1)), size=26, track=4)
    return c


def eback(x, s=1.70158):
    x = min(max(x, 0), 1) - 1; return x * x * ((s + 1) * x + s) + 1


def tag(c, txt, cx, cy, a, size=26, inv=True):
    """Small solid pill (white on black) e.g. DEBUT · 2022 / NOW · 2026."""
    if a <= 0: return c
    tx = text_rgba(txt, size, fill=(12, 12, 12) if inv else (250, 250, 250), track=4)
    th, tw = tx.shape[:2]
    pill = np.zeros((th + 6, tw + 20, 4), np.float32)
    pm = np.zeros(pill.shape[:2], np.uint8); cv2.rectangle(pm, (8, 8), (pill.shape[1] - 9, pill.shape[0] - 9), 255, -1)
    pm = cv2.GaussianBlur(pm.astype(np.float32) / 255, (0, 0), 1.0)
    pill[..., :3] = .98 if inv else .05; pill[..., 3] = pm
    c = put_rgba(c, pill, cx, cy + 10 * (1 - a), a)
    return put_rgba(c, tx, cx, cy + 10 * (1 - a), a)


def stamp(c, txt, cx, cy, a, rot=-8, size=44):
    """Rubber-stamp slam: white outlined box with text, scales down onto the card."""
    if a <= 0: return c
    tx = text_rgba(txt, size, track=5); th, tw = tx.shape[:2]
    box = np.zeros((th + 40, tw + 40, 4), np.float32)
    box[10:-10, 10:-10, :3] = .04; box[10:-10, 10:-10, 3] = .82                       # dark plate so the stamp reads on busy art
    sub = box[20:-20, 20:-20]; a_ = tx[..., 3:4]; sub[..., :3] = sub[..., :3] * (1 - a_) + tx[..., :3] * a_; sub[..., 3:4] = np.maximum(sub[..., 3:4], a_)
    m = np.zeros(box.shape[:2], np.float32); cv2.rectangle(m, (8, 8), (box.shape[1] - 9, box.shape[0] - 9), 1., 6)
    box[..., :3] = np.maximum(box[..., :3], m[..., None]); box[..., 3] = np.maximum(box[..., 3], m)
    s = lerp(1.9, 1, eo3(a))
    M = cv2.getRotationMatrix2D((box.shape[1] / 2, box.shape[0] / 2), rot, s)
    ww, hh = int(box.shape[1] * 2.2), int(box.shape[0] * 2.6); M[0, 2] += ww / 2 - box.shape[1] / 2; M[1, 2] += hh / 2 - box.shape[0] / 2
    r = cv2.warpAffine(box, M, (ww, hh))
    sh = r.copy(); sh[..., :3] = 0; c = put_rgba(c, cv2.GaussianBlur(sh, (0, 0), 10), cx + 6, cy + 10, .8 * min(1, a * 1.5))
    return put_rgba(c, r, cx, cy, min(1, a * 1.5))


# ---------------------------------------------------------------- 1. hook A: the debut cards slam in, black and white
DEBUT = ['d1_arcanine.png', 'd2_palafin.png', 'd3_crobat.png', 'd4_escavalier.png', 'd5_galvantula.png', 'd6_deerling.png']
NOW = ['n1_lucario.png', 'n2_crasher.png', 'n3_hawlucha.png', 'n4_blastoise.png', 'n5_hatterene.png', 'n6_greninja.png']


def grid_xy(i, h, gap=26, cy=880):
    col, row = i % 3, i // 3; w = h * CW
    return 540 + (col - 1) * (w + gap), cy + (row - .5) * (h + gap * 1.6)


def S_hook1(t, dur=2.42, vs=1.05):
    """Manga world, focus lines; the 8 DEBUT cards slam into a 4x2 grid one by one in b/w (flash + shake each),
    on 'versus' a big VS hits with manga impact frames."""
    c = world('manga', t, dur) * .8
    fl = cache('hk_sl', lambda: shuchusen(0, cy=880, n=160, seed=4)); c = c * (1 - fl[..., None] * .55)
    k = lerp(1.0, 1.06, ease(t / dur)); h = 430 * k; sh = 0
    for i, img in enumerate(DEBUT):
        a = .08 + i * .13; p = eo3(prog(t, a - .16, a))
        if t < a - .16: continue
        x, y = grid_xy(i, h)
        hh = h * lerp(1.6, 1, p)
        im = bw(rgba(img, int(hh)), 1.25)
        c, _ = card3d(c, None, x + (1 - p) * (x - 540) * .6, y - (1 - p) * 260, hh, lerp(.6, .04 * (i % 2 * 2 - 1), p), .04, lerp([-.3, .3][i % 2], 0, p),
                      img=im, thick=6, shadow=.7, alpha=min(1, p * 2))
        f = (1 - prog(t, a, a + .2)) * (t >= a)
        if f > 0: c = flash(c, x, y, f, 220, 300, .5); sh = max(sh, 9 * f)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    v = eo3(prog(t, vs, vs + .22))
    if v > 0:
        c = c * (1 - .45 * v)
        c = label(c, 'VS', 540, 880, v, size=int(lerp(260, 170, v)), track=4)
    c = mhit(c, t, vs)
    c = grain(vignette(c, .55), t)
    return footer(c, 'DEBUT VS NOW', 'SIX POKÉMON TCG ILLUSTRATORS')


SCENES['hook1'] = S_hook1


# ---------------------------------------------------------------- 2. hook B: ink floods the grid into the NOW cards, grid opens to a fan
def S_hook2(t, dur=2.77, at=.12, fan=1.0):
    c = world('sun', t, dur) * .8
    fl = cache('hk2_sl', lambda: shuchusen(0, cy=880, n=140, seed=12)); c = c * (1 - fl[..., None] * .35)
    p = eo3(prog(t, at, at + .5)); o = ease(prog(t, fan, fan + 1.2)); push = lerp(1, 1.05, ease(t / dur))
    m = ink_burst(540, 880, prog(t, at - .05, at + .45), 77, r=700)
    items = []
    for i in range(6):
        gxp, gyp = grid_xy(i, 430)
        th = (i - 2.5) * .27; fx, fy = 540 + 1150 * math.sin(th) * .56, 1000 - 260 * math.cos(th * 1.6) + 120
        x, y = lerp(gxp, fx, o), lerp(gyp, fy, o); h = lerp(430, 640, o) * push
        rot = lerp(0, th * .9, o); yaw = lerp(0, -th * .5, o) + .03 * math.sin(t * 1.3 + i)
        items.append((abs(i - 2.5), i, x, y, h, rot, yaw))
    for _, i, x, y, h, rot, yaw in sorted(items, reverse=True):
        if p < 1:
            c, _ = card3d(c, None, x, y, h, yaw, .04, rot, img=bw(rgba(DEBUT[i], int(h)), 1.25), thick=6, shadow=.6, alpha=1 - p ** 2)
        if p > 0:
            c, _ = card3d(c, NOW[i], x, y, h, yaw, .04, rot, thick=8, shadow=.6, alpha=p,
                          sweep=lerp(-.3, 1.35, prog(t, fan + .3 + i * .05, fan + 1.3 + i * .05)), glow=(.14, .14, .14) if o > .5 else None)
    if m is not None: c = c * (1 - m[..., None] * (1 - p) * .95)
    c = flash(c, 540, 880, (1 - prog(t, at, at + .4)) * (t >= at), 700, 900, .5)
    c = grain(vignette(c, .55), t)
    return footer(c, 'THE GLOW UP', 'FIRST CARD → LATEST WORK')


SCENES['hook2'] = S_hook2


# ---------------------------------------------------------------- 3. artist intro: DEBUT card in a world + avatar chip
def S_intro(t, dur=3.0, img='d1_arcanine.png', key='a1', who='REND', yr='DEBUT · 2022', worldn='gallery', move='rise', h=(940, 1000),
            chip_at=.35, chip_xy=(250, 1210), chip_tilt=-6, frame=False, plaque=None, plaque_at=1.2, bwc=False, bwc_to=None, foot=('', ''), stamp_txt=None, stamp_at=None):
    c = world(worldn, t, dur)
    p = ease(t / dur); e = eo3(prog(t, 0, .6))
    if move == 'rise':     yaw, pitch, x, y = lerp(.30, -.05, p), lerp(.22, .03, e), 560, lerp(940, 860, e)
    elif move == 'orbit':  yaw, pitch, x, y = lerp(-.42, .08, eo3(prog(t, 0, dur))), .05, lerp(600, 540, e), 870
    elif move == 'drift':  yaw, pitch, x, y = .10 * math.sin(t * .7) - .06, lerp(-.14, .02, e), 540, lerp(820, 870, e)
    elif move == 'push':   yaw, pitch, x, y = lerp(.14, -.10, p), .04, 545, 870
    else:                  yaw, pitch, x, y = lerp(-.26, .06, p), lerp(.10, .02, p), 540, 870
    hh = lerp(h[0], h[1], p) * lerp(1.12, 1, e)
    if frame:
        im = framed(img, int(hh * .86))
        c, _ = card3d(c, None, x, y, im.shape[0], yaw * .5, pitch * .5, 0, img=im, thick=6, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .4, 2.2)))
    else:
        im = rgba(img, int(hh))
        if bwc:   # starts b/w, colour bleeds in at bwc_to
            k = eo3(prog(t, bwc_to, bwc_to + .5)) if bwc_to is not None else 0
            im = bw(im, 1.2) * (1 - k) + im * k
        c, _ = card3d(c, None, x, y, hh, yaw, pitch, 0, img=im, thick=10, shadow=.72, reflect=y + hh / 2 if worldn in ('studio', 'arena') else None,
                      sweep=lerp(-.3, 1.3, prog(t, .5, min(dur, 2.4))), glow=(.16, .16, .16))
    if plaque:
        c = tag(c, plaque, 540, y + hh * (.86 if frame else 1) / 2 + 44, eo3(prog(t, plaque_at, plaque_at + .35)), size=24)
    c = tag(c, yr, x + hh * CW / 2 - 120, y - hh / 2 + 6 if not frame else y - hh * .43 - 20, eo3(prog(t, .2, .5)), size=24)
    if stamp_txt: c = stamp(c, stamp_txt, 560, y + 60, prog(t, stamp_at, stamp_at + .22))
    if stamp_txt and stamp_at is not None:
        f = (1 - prog(t, stamp_at + .2, stamp_at + .45)) * (t >= stamp_at + .2)
        if f > 0: c = np.roll(c, int(10 * f * math.sin(t * 95)), 1)
    c = chip(c, key, chip_xy[0], chip_xy[1], 230, prog(t, chip_at, chip_at + .45), chip_tilt, who, t)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SCENES['intro'] = S_intro


# ---------------------------------------------------------------- 4. macro on the art (the yawning Arcanine)
def S_macro(t, dur=1.7, img='d1_arcanine.png', fx=(.60, .66), fy=(.30, .27), h=(2200, 2550), yaw=(.10, -.06), worldn='gallery', foot=('', ''), focus=.5):
    c = world(worldn, t, dur) * .7
    p = ease(t / dur); hh = lerp(h[0], h[1], p)
    im = rgba(img, int(hh)); ih, iw = im.shape[:2]
    cx = 540 + (.5 - lerp(fx[0], fx[1], p)) * iw; cy = 860 + (.5 - lerp(fy[0], fy[1], p)) * ih
    c, _ = card3d(c, None, cx, cy, ih, lerp(yaw[0], yaw[1], p), .03, 0, img=im, thick=0, shadow=0, sweep=lerp(-.2, 1.2, p))
    c = focus_blur(c, 'y', .45, focus, lerp(10, 5, p))
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


SCENES['macro'] = S_macro


# ---------------------------------------------------------------- 5. Escavalier -> Blastoise: battlefield / vacation pair
def S_pair(t, dur=1.65, a='d4_escavalier.png', b='n4_blastoise.png', la='BATTLEFIELD', lb='VACATION', b_at=.55, foot=('', '')):
    c = world('noir', t, dur) * .85
    ia = eo3(prog(t, 0, .4)); ib = eo3(prog(t, b_at, b_at + .4)); dr = 10 * math.sin(t * .9)
    c, _ = card3d(c, None, lerp(-200, 300, ia) + dr, 880, 700, .36, .04, -.03, img=bw(rgba(a, 700), 1.15) * (1 - ib * .0) if ib > 0 else rgba(a, 700),
                  thick=10, shadow=.7, alpha=lerp(1, .8, ib))
    if ib > 0:
        c, _ = card3d(c, b, lerp(1300, 780, ib) - dr, 880, lerp(700, 760, ib), -.30, .04, .03, thick=10, shadow=.7, glow=(.2, .2, .2), sweep=lerp(-.3, 1.3, prog(t, b_at + .3, dur + .4)))
    c = label(c, la, 300, 1310, eo3(prog(t, .2, .45)), size=30, track=6)
    c = label(c, lb, 780, 1330, ib, size=30, track=6)
    arr = eo3(prog(t, b_at - .1, b_at + .2))
    if arr > 0: c = label(c, '→', 540, 880, arr, size=90, track=0)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SCENES['pair'] = S_pair


# ---------------------------------------------------------------- 6. connecting art: cards join into one picture
def row_draw(c, imgs, xs, y, h, yaws, rolls, alphas, sweep=None, glow=None):
    for img, x, yw, r, a in zip(imgs, xs, yaws, rolls, alphas):
        if a <= 0: continue
        c, _ = card3d(c, img, x, y, h, yw, .03, r, thick=8, shadow=.6, alpha=a, sweep=sweep, glow=glow)
    return c


def seam_glow(c, xs, y, h, f):
    if f <= 0: return c
    m = np.zeros((H, W), np.float32)
    for a, b in zip(xs, xs[1:]):
        sx = int((a + b) / 2); cv2.line(m, (sx, int(y - h / 2)), (sx, int(y + h / 2)), 1., 6)
    m = cv2.GaussianBlur(m, (0, 0), 14) * 2.2 + cv2.GaussianBlur(m, (0, 0), 2)
    return screen(c, np.dstack([m] * 3), .8 * f)


def S_join(t, dur=5.3, imgs=('x6_froakie.png', 'x6_frogadier.png', 'n6_greninja.png'), hero=2, hero_at=.15, join_at=1.3, pan_at=3.2,
           worldn='studio', mode='slide', foot=('', ''), names=None):
    """mode 'slide': the hero slams in alone, then the other cards slide in from the left and lock edge to edge
    (seams glow on the join), camera pulls back to show the whole picture, then pushes in and pans along it.
    mode 'drop': the cards drop in from above one by one at angles, snap level edge to edge, a light sweeps the
    continuous horizon, then the camera glides along the joined picture."""
    c = world(worldn, t, dur)
    n = len(imgs); hs = 500                                     # joined size that fits the width
    w = hs * CW; xs_j = [540 + (i - (n - 1) / 2) * w for i in range(n)]
    pa = ease(prog(t, pan_at, dur + .4))                         # panorama push + pan
    sh = 0
    if mode == 'slide':
        hp = eo3(prog(t, hero_at - .2, hero_at)); jp = eo3(prog(t, join_at, join_at + .75))
        h = lerp(960, hs, jp); h = lerp(h, 1020, ease(pa))
        if jp <= 0:
            c, _ = card3d(c, imgs[hero], 540, 880 - (1 - hp) * 500, lerp(1150, 960, hp) + 40 * ease(prog(t, hero_at, join_at)), lerp(.2, -.04, hp), .04, 0,
                          thick=10, shadow=.7, reflect=880 + 480, glow=(.2, .2, .2), sweep=lerp(-.3, 1.3, prog(t, hero_at + .1, join_at)))
            f = (1 - prog(t, hero_at, hero_at + .25)) * (t >= hero_at)
            if f > 0: c = flash(c, 540, 880, f, 500, 700, .5); sh = 12 * f
        else:
            ww = h * CW; span = ww * (n - 1)
            off = lerp(0, -span / 2 + span * ease(prog(t, pan_at, dur + .4)), ease(pa)) if pa > 0 else 0
            base = [540 + (i - (n - 1) / 2) * ww - off for i in range(n)]
            xs = [lerp(-ww * (n - i), b, jp) if i != hero else lerp(540, b, jp) for i, b in enumerate(base)]
            c = row_draw(c, imgs, xs, 880, h, [0.0] * n, [0.0] * n, [1 if i == hero else min(1, jp * 2) for i in range(n)],
                         sweep=lerp(-.3, 1.3, prog(t, join_at + .7, join_at + 1.8)))
            c = seam_glow(c, xs, 880, h, (1 - prog(t, join_at + .7, join_at + 1.3)) * (t >= join_at + .6))
    else:
        h = lerp(hs, 1000, ease(pa)); ww = h * CW; span = ww * (n - 1)
        off = -span / 2 + span * ease(prog(t, pan_at, dur + .4)) if pa > 0 else 0
        xs = [540 + (i - (n - 1) / 2) * ww - off * ease(pa) for i in range(n)]
        ys, yaws, rolls, al = [], [], [], []
        for i in range(n):
            a = hero_at + i * .3; p = eo3(prog(t, a - .3, a)); s = ease(prog(t, join_at, join_at + .5))
            ys.append(lerp(880 - 1300, lerp(880 + [40, -30, 50][i % 3], 880, s), p)); rolls.append(lerp([-.5, .4, -.35][i % 3], lerp([-.06, .05, -.04][i % 3], 0, s), p))
            yaws.append(lerp(.5, 0, p)); al.append(min(1, p * 3))
            f = (1 - prog(t, a, a + .2)) * (t >= a)
            if f > 0: sh = max(sh, 9 * f)
        for i in range(n):
            if al[i] > 0:
                c, _ = card3d(c, imgs[i], xs[i], ys[i], h, yaws[i], .03, rolls[i], thick=8, shadow=.6, alpha=al[i],
                              sweep=lerp(-.3, 1.4, prog(t, join_at + .4 + i * .15, join_at + 1.4 + i * .15)))
        c = seam_glow(c, xs, 880, h, (1 - prog(t, join_at + .35, join_at + .9)) * (t >= join_at + .3))
    if names:
        for i, nm in enumerate(names):
            c = label(c, nm, xs_j[i], 880 + hs / 2 + 50, eo3(prog(t, join_at + .8 + i * .12, join_at + 1.1 + i * .12)) * (1 - prog(t, pan_at - .2, pan_at + .1)), size=24, track=4)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SCENES['join'] = S_join



# ---------------------------------------------------------------- Tetsuo Hara: full photo cut-out in a screentone world
def S_hara(t, dur=2.7, img='d2_palafin.png', foot=('TETSUO HARA', 'FIST OF THE NORTH STAR · SINCE 1983')):
    """Halftone manga world with speed lines; Palafin (b/w) tilted behind; the traced cut-out of Tetsuo Hara holding
    his Crasher Wake painting rises in big from the bottom with a slow push; bottom edge fades into the dark."""
    c = world('halftone', t, dur)
    p = ease(t / dur); e = eo3(prog(t, 0, .55))
    c, _ = card3d(c, None, lerp(330, 300, p), 760, 760, .42, .05, -.10, img=bw(rgba(img, 760), 1.2), thick=8, shadow=.7, alpha=.85 * e)
    k = lerp(1.0, 1.06, p); ph = int(1500 * k)
    im = rgba('hara_cut.png', ph).copy()
    hh, ww = im.shape[:2]
    fade = np.clip((hh - np.arange(hh)) / (hh * .16), 0, 1)[:, None] ** 1.3
    im[..., 3] *= fade
    sh = im.copy(); sh[..., :3] = 0; sh = cv2.GaussianBlur(sh, (0, 0), 22)
    x = 640 - 30 * p; y = 1920 - hh / 2 + lerp(260, 40, e) + 60
    c = put_rgba(c, sh, x + 26, y + 30, .8 * e)
    c = put_rgba(c, im, x, y, e)
    c = mhit(c, t, .05, .5)
    c = c * (1 - .55 * np.clip((gy - 1430) / 220, 0, 1))[..., None]
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SCENES['hara'] = S_hara


def S_hit(t, dur=2.0, img='ace_l.png', worldn='noir', h=(980, 1160), yaw=(.30, -.06), y=900, impact=(), lines_at=None, glow=(.2, .2, .2), foot=('', ''), drop=False):
    """cardhit in any of this reel's worlds."""
    c = world(worldn, t, dur)
    if lines_at is not None:
        fl = cache('sh_sl', lambda: shuchusen(0, cy=y, n=150, seed=8)); c = c * (1 - fl[..., None] * .7 * eo3(prog(t, lines_at, lines_at + .2)))
    p = ease(t / dur); e = eo3(prog(t, 0, .35))
    hh = lerp(h[0], h[1], p) * lerp(1.18, 1, e); yy = y - (1 - eo3(prog(t, 0, .28))) * 900 if drop else y
    c, _ = card3d(c, img, 540, yy, hh, lerp(yaw[0], yaw[1], eo3(prog(t, 0, dur * .8))), .04, 0, thick=12, shadow=.75, reflect=yy + hh / 2,
                  sweep=lerp(-.3, 1.35, prog(t, .25, min(dur, 1.6))), glow=glow)
    sh = 0
    for hit in impact:
        f = (1 - prog(t, hit, hit + .25)) * (t >= hit)
        if f > 0: c = flash(c, 540, y, f, 520, 700, .55); sh = max(sh, 18 * f)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SCENES['hit'] = S_hit

if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w_' + name)][0]
    kw = dict(s.get('world', {})); dur = s['dur']; kw['dur'] = dur
    kw = {k: (tuple(v) if isinstance(v, list) and k not in ('impact', 'imgs', 'cards', 'names') else v) for k, v in kw.items()}
    if 'imgs' in kw: kw['imgs'] = tuple(kw['imgs'])
    fn = lambda t: SCENES[s.get('world_fn', name)](t, **kw)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(dur * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = fn(t)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
