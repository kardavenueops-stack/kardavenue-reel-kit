"""v33_worlds.py - Video 33 "Aura Seeker: lima kartu paling dicari".
Look for this video (new): a night DOJO lit by paper lanterns; every top card carries its own AURA (living flame
in the card's colour, rising sparks). Text UI = black sumi-ink brush bands + red hanko seals; ranks = huge
brush-textured numerals. Story props: a sealed foil pack that tears, a group-chat phone, a shoji screen that hides
"the other card" (silhouette) and slides open for #1.
python3 v33_worlds.py NAME OUTDIR [--part k/n] [t ...]"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, screen, card3d, text_rgba, put_rgba, over,
                    vignette, grain, cache, footer, noise, manga_panels, shuchusen)
from op16_worlds import flash, put_stamp, mhit, _ring
from st2_worlds import motes
from worlds_ctr import put_c
from v31_toon import toon, Z, eio
from v32_worlds import mk, rect, rrect, poly, ell, fill, shadow, cam, sparkle, rays, put_img

CX = W / 2
SC = {}
C_ABS = np.array([.95, .18, .32], np.float32)   # crimson
C_CHO = np.array([1., .45, .12], np.float32)    # orange speed
C_GOLD = np.array([1., .80, .30], np.float32)
C_WAKE = np.array([.35, .75, 1.], np.float32)   # water-blue
C_SAR = np.array([.30, .95, 1.], np.float32)    # cyan aura
INKC = np.array([.03, .03, .035], np.float32)
HANKO = (.78, .10, .10)
P = dict(absol='c_absol.png', chomp='c_chomp.png', gold='c_gold.png', wake='c_wake.png', sar='c_sar.png')
COMMONS = ['m7_1.png', 'm7_12.png', 'm7_23.png', 'm7_34.png', 'm7_45.png', 'm7_66.png', 'm7_70.png', 'm7_57.png']
FT_B = 'fonts/Telegraf-UltraBold.otf'
FOOT = {
 'pack': ('AURA SEEKER · M7 EXPANSION PACK', 'POKÉMON CARD GAME · JAPAN · 27 NOV 2026'),
 'wake': ("CRASHER WAKE'S FERVOR · 113/078 SAR", 'ILLUS. TETSUO HARA · AURA SEEKER'),
 'set': ('AURA SEEKER · M7', 'THE 5 MOST-WANTED CARDS'),
 'absol': ('MEGA ABSOL Z EX · 108/078 SAR', 'ILLUS. DOM · AURA SEEKER'),
 'chomp': ('MEGA GARCHOMP Z EX · 111/078 SAR', 'ILLUS. AKAGI · AURA SEEKER'),
 'gold': ('MEGA LUCARIO Z EX · 114/078 MUR', 'ILLUS. TAKUYOA · AURA SEEKER'),
 'sar': ('MEGA LUCARIO Z EX · 110/078 SAR', 'ILLUS. REND · AURA SEEKER'),
 'chat': ('AURA SEEKER · M7', 'THE PULL YOU POST IN THE GROUP'),
 'other': ('AURA SEEKER · M7', '"YANG SATUNYA"'),
 'end': ('AURA SEEKER · M7', 'THE CARD YOU CAN’T STOP THINKING ABOUT'),
}


def fin(c, t, foot, v=.45):
    c = grain(vignette(np.clip(c, 0, 1), v), t, .016)
    return footer(c, foot[0], foot[1]) if foot else c


# ================================================================ environment: night dojo
def _dojo():
    c = np.zeros((H, W, 3), np.float32)
    hz = 1180
    # back wall: dark wood with shoji panels (warm paper glow)
    wall = np.array([.10, .065, .045], np.float32)
    c[:hz] = wall
    n = noise(H, W, 90, 7)[..., None]
    c[:hz] *= (.8 + .4 * n[:hz])
    paper = np.array([.95, .82, .60], np.float32)
    for i, x0 in enumerate([-60, 300, 660, 1020]):
        x1 = x0 + 330
        m = mk(rect, x0 + 14, 300, x1 - 14, hz - 120)
        glow = (.16 + .10 * (i % 2)) * (1 - np.clip((gy - 300) / 900, 0, 1) * .4)
        c = c * (1 - m[..., None]) + (paper * glow[..., None]) * m[..., None]
        for k in range(1, 5): c[300:hz - 120, max(0, x0 + 14 + k * 63):max(0, x0 + 14 + k * 63) + 6] *= .35
        for y in range(300 + 95, hz - 120, 95): c[y:y + 6, max(0, x0 + 14):max(0, x1 - 14)] *= .35
        c[290:hz - 110, max(0, x0):max(0, x0 + 16)] = wall * .6; c[290:hz - 110, max(0, x1 - 16):max(0, x1)] = wall * .6
    c[260:300] = wall * .55; c[hz - 120:hz] = wall * .5
    # pillars
    for x in (40, 1040):
        c[:hz + 30, x - 40:x + 40] = np.array([.07, .045, .03], np.float32) * (.9 + .3 * n[:hz + 30, x - 40:x + 40])
    # floor: polished planks in perspective with reflection
    yy = np.arange(hz, H)
    fl = np.array([.20, .12, .07], np.float32)
    c[hz:] = fl * (.55 + .45 * ((yy - hz) / (H - hz)))[:, None, None]
    for k in range(-14, 15):
        xb = CX + k * 140; xt = CX + k * 30
        cv2.line(c, (int(xt), hz), (int(xb), H), (.06, .035, .02), 3, cv2.LINE_AA)
    c[hz:] *= (.85 + .3 * noise(H - hz, W, 40, 3)[..., None])
    # floor reflects the wall
    ref = c[hz - (H - hz):hz][::-1] * .28
    c[hz:] = c[hz:] + cv2.GaussianBlur(ref, (0, 0), 6)
    return np.clip(c, 0, 1)


def lanterns(c, t, k=1., pts=((170, 230), (910, 260))):
    for i, (x, y) in enumerate(pts):
        sw = 6 * math.sin(t * 1.3 + i)
        x = x + sw
        cv2.line(c, (int(x - sw), 0), (int(x), int(y - 70)), (.02, .02, .02), 3, cv2.LINE_AA)
        m = mk(ell, x, y, 62, 80)
        g = np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / 260 ** 2)[..., None]
        c = screen(c, g * np.array([1., .55, .2], np.float32) * .55 * k)
        c = fill(c, m, np.array([1., .62, .28], np.float32) * (.95 + .05 * math.sin(t * 9 + i)), k)
        for yy in range(int(y - 60), int(y + 70), 22): cv2.line(c, (int(x - 58), yy), (int(x + 58), yy), (.75, .32, .1), 2, cv2.LINE_AA)
        c[int(y - 84):int(y - 74), int(x - 34):int(x + 34)] = .05; c[int(y + 76):int(y + 86), int(x - 34):int(x + 34)] = .05
    return c


def mist(c, t, col=(.6, .65, .75), k=.35, y0=900):
    n1 = cache('mist1', lambda: cv2.resize(noise(H // 4, W // 2, 50, 11), (W * 2, H)))
    off = int(t * 40) % W
    m = n1[:, off:off + W] * np.clip((gy - y0) / 500, 0, 1)
    return screen(c, m[..., None] * np.asarray(col, np.float32) * k)


def env(t, col=(1., 1., 1.), bounce=(CX, 900), bk=.45, lan=1., dark=0.):
    c = cache('dojo33', _dojo).copy()
    c = lanterns(c, t, lan)
    g = np.exp(-((gx - bounce[0]) ** 2 / 520 ** 2 + (gy - bounce[1]) ** 2 / 760 ** 2))[..., None]
    c = screen(c, g * np.asarray(col, np.float32) * bk)
    c = mist(c, t, k=.22)
    if dark: c = c * (1 - dark)
    return c


# ================================================================ aura + sparks
def quad_mask(q, grow=0):
    m = Z(); cv2.fillPoly(m, [np.int32(q)], 1., cv2.LINE_AA)
    return m


def aura(c, q, t, col, k=1., seed=1, size=1.):
    """living flame around a card quad: blurred silhouette stretched by rising noise, in the card's colour"""
    if k <= 0: return c
    m = quad_mask(q)
    sm = cv2.resize(m, (W // 4, H // 4))
    base = cv2.GaussianBlur(sm, (0, 0), 9 * size)
    nz = cache(f'an{seed}', lambda: noise(H // 2, W // 4, 18, seed + 40))
    off = int(t * 90) % (H // 4)
    fl = nz[off:off + H // 4]
    up = np.roll(base, -int(10 * size), 0)
    flame = np.clip((base * 1.7 + up * 1.2) * (fl * 1.4) - .12, 0, 1.4)
    inner = cv2.GaussianBlur(sm, (0, 0), 3) * (.8 + .2 * math.sin(t * 7 + seed))
    a = cv2.resize(flame * .9 + inner * .7, (W, H), interpolation=cv2.INTER_LINEAR)
    a = a * (1 - m * .92)
    col = np.asarray(col, np.float32)
    hot = np.clip(a - .7, 0, 1)[..., None]
    return screen(c, (a[..., None] * col + hot * .6) * k)


def sparks(c, t, x, y, w, h, col, k=1., n=40, seed=2, speed=260, size=(2, 6)):
    if k <= 0: return c
    P = cache(f'sp{seed}{n}', lambda: np.random.default_rng(seed).uniform(0, 1, (n, 4)).astype(np.float32))
    m = np.zeros((H // 2, W // 2), np.float32)
    for px, ph, z, wob in P:
        life = (t * (.5 + z) * speed / h + ph) % 1
        xx = x + (px - .5) * w + 30 * math.sin(t * 3 + wob * 9)
        yy = y + h / 2 - life * h * 1.3
        a = (1 - life) * (.5 + .5 * z)
        cv2.circle(m, (int(xx / 2), int(yy / 2)), max(1, int(lerp(*size, z) / 2)), float(a), -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.), (W, H))
    return screen(c, m[..., None] * np.asarray(col, np.float32) * 1.3 * k)


def ripples(c, t, x, y, col, k=1., n=4, period=1.1, rmax=520):
    for i in range(n):
        p = ((t / period) + i / n) % 1
        c = _ring(c, x, y, 60 + p * rmax, 6 + 10 * p, (1 - p) * .55 * k, tuple(col))
    return c


# ================================================================ ink UI: brush band, ranks, hanko
def _brush_band(w, h, seed=1):
    rg = np.random.default_rng(seed)
    m = np.zeros((h + 60, w + 80), np.float32)
    for i in range(26):
        y = 30 + rg.uniform(.05, .95) * h; th = rg.uniform(.15, .35) * h
        x0 = 40 + rg.uniform(0, .05) * w; x1 = 40 + w * rg.uniform(.9, 1.02)
        cv2.line(m, (int(x0), int(y)), (int(x1), int(y + rg.uniform(-6, 6))), 1., max(2, int(th)), cv2.LINE_AA)
    n = noise(h + 60, w + 80, 6, seed)
    m = np.clip(m * (n > .25) + cv2.GaussianBlur(m, (0, 0), 2) * .3, 0, 1)
    # dry-brush streaks at the tail
    tail = np.clip((np.arange(w + 80) - w * .8) / (w * .25), 0, 1)[None, :]
    m = m * (1 - tail * (noise(h + 60, w + 80, 3, seed + 5) < .55))
    return m


def band(c, t, txt, at, y, size=56, w=None, x=CX, sub=None, col=INKC, tcol=(250, 250, 250)):
    """black sumi brush stroke swipes in left->right, then the text pops on it"""
    if t < at: return c
    if y > 1200 or 400 < y < 600: y = 335
    tx = text_rgba(txt, size, fill=tcol, track=4)
    ww = w or tx.shape[1] + 120; hh = int(size * 1.7)
    m = cache(f'bb{ww}{hh}{txt[:6]}', lambda: _brush_band(ww, hh, seed=len(txt)))
    p = eo3(prog(t, at, at + .22))
    cut = (np.arange(m.shape[1])[None, :] < p * m.shape[1]).astype(np.float32)
    rgba_ = np.dstack([np.broadcast_to(col, m.shape + (3,)), m * cut])
    c = put_rgba(c, rgba_, x, y, 1.)
    ta = eo3(prog(t, at + .12, at + .3))
    c = put_c(c, tx, x, y, ta, lerp(1.12, 1., ta))
    if sub:
        st = text_rgba(sub, int(size * .48), fill=(230, 230, 230), track=3)
        c = put_c(c, st, x, y + hh * .62, eo3(prog(t, at + .25, at + .45)) * .9)
    return c


def _rank_img(n, size=520):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(FT_B, size)
    im = Image.new('L', (int(size * 1.4), int(size * 1.35)), 0); d = ImageDraw.Draw(im)
    bb = f.getbbox(str(n)); d.text(((im.width - (bb[2] - bb[0])) / 2 - bb[0], (im.height - (bb[3] - bb[1])) / 2 - bb[1]), str(n), font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255
    h, w = a.shape
    sd = n if isinstance(n, int) else 7
    nz = noise(h, w, 5, sd + 3); nz2 = noise(h, w, 30, sd + 9)
    er = cv2.erode(a, np.ones((9, 9), np.uint8))
    a = np.clip(a * (nz > .2) * (.85 + .3 * nz2) + er * .5, 0, 1)
    # dry brush streaks going right
    k = np.zeros((1, 41), np.float32); k[0, 20:] = 1 / 21
    streak = cv2.filter2D(a, -1, k) * (noise(h, w, 2, sd) > .6)
    return np.clip(np.maximum(a, streak * .8), 0, 1)


def rank(c, t, n, at, x=270, y=560, col=(1., 1., 1.), size=520, glow=None):
    """giant brush numeral slams in (scale 1.5 -> 1), ink splatter, slow drift"""
    if t < at: return c
    a = cache(f'rk{n}{size}', lambda: _rank_img(n, size))
    p = eo3(prog(t, at, at + .16)); s = lerp(1.5, 1., p) * (1 + .02 * (t - at))
    im = np.dstack([np.broadcast_to(np.asarray(col, np.float32), a.shape + (3,)), a])
    if glow is not None:
        g = np.dstack([np.broadcast_to(np.asarray(glow, np.float32), a.shape + (3,)), cv2.GaussianBlur(a, (0, 0), 22)])
        c = put_rgba(c, g, x, y, .9 * p, s)
    sh = im.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(a, (0, 0), 10)
    c = put_rgba(c, sh, x + 14, y + 18, .7 * p, s)
    c = put_rgba(c, im, x, y, p, s)
    return c


def hanko(c, t, txt, at, x, y, rot=-8, size=46):
    return put_stamp(c, txt, x, y, t, at, rot=rot, size=size, col=HANKO, seed=len(txt))


# ================================================================ props
def _pack_img(h=900):
    """placeholder foil pack until Arsya's pack scan arrives (generic, no logos)"""
    w = int(h * .56)
    im = np.zeros((h, w, 4), np.float32)
    gyp, gxp = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.array([.10, .22, .48], np.float32)
    shine = np.exp(-((gxp / w - .35 + gyp / h * .3) / .12) ** 2)[..., None]
    im[..., :3] = base * (.7 + .6 * (1 - gyp / h))[..., None] + shine * .5
    im[..., 3] = 1
    for yy in (0, h - 46):
        for x in range(0, w, 14): cv2.line(im, (x, yy + 4), (x, yy + 40), (.85, .85, .9, 1.), 2)
        im[yy:yy + 46, :, :3] = im[yy:yy + 46, :, :3] * .6 + .35
    tx = text_rgba('AURA SEEKER', int(w * .12), track=4)
    th, tw = tx.shape[:2]; y0 = int(h * .7); x0 = (w - tw) // 2
    if x0 < 0: tx = cv2.resize(tx, (w - 20, int(th * (w - 20) / tw))); th, tw = tx.shape[:2]; x0 = 10
    sub = im[y0:y0 + th, x0:x0 + tw]; sub[..., :3] = sub[..., :3] * (1 - tx[..., 3:4]) + tx[..., :3] * tx[..., 3:4]
    ring = Z()[:h, :w] * 0; cv2.circle(ring, (w // 2, int(h * .4)), int(w * .3), 1., 10, cv2.LINE_AA)
    im[..., :3] = screen(im[..., :3], cv2.GaussianBlur(ring, (0, 0), 6)[..., None] * np.array([.4, .9, 1.], np.float32))
    return im


def pack(c, t, x, y, h, rot=0., tear=0., a=1., glow=None):
    im = cache(f'pack{int(h)}', lambda: _pack_img(int(h))).copy()
    if os.path.exists('assets/pack_as.png'): im = rgba('pack_as.png', int(h)).copy()
    if tear > 0:
        hh = im.shape[0]; cut = int(hh * .09)
        im[:cut, :int(im.shape[1] * tear), 3] = 0
    return put_img(c, None, x, y, h, a, rot, .5, img=im, glow=glow)


def chat_phone(c, t, msgs, x=CX, y=1000, w=640, h=1060, k=1., title='GRUP KOLEKTOR', scroll=0.):
    """original messenger look (no real app branding): dark UI, bubbles + avatars"""
    m = mk(rrect, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 70)
    c = shadow(c, m, 26, 40, 30, .65 * k)
    c = fill(c, m, (.06, .06, .07), k)
    s = mk(rrect, x - w / 2 + 22, y - h / 2 + 22, x + w / 2 - 22, y + h / 2 - 22, 52)
    c = fill(c, s, (.11, .12, .14), k)
    hb = mk(rect, x - w / 2 + 22, y - h / 2 + 22, x + w / 2 - 22, y - h / 2 + 150) * s
    c = fill(c, hb, (.16, .17, .20), k)
    c = put_c(c, text_rgba(title, 30, track=3), x, y - h / 2 + 100, k)
    c = fill(c, mk(ell, x - w / 2 + 80, y - h / 2 + 100, 28, 28), (.35, .75, .95), k)
    yy = y - h / 2 + 200 - scroll
    for msg in msgs:
        kind, at = msg[0], msg[1]
        if t < at: continue
        p = eo3(prog(t, at, at + .25))
        mine = msg[2] if len(msg) > 2 else False
        bx = x + (120 if mine else -120)
        if kind == 'img':
            bw_, bh_ = 260, 360
            bm = mk(rrect, bx - bw_ / 2, yy, bx + bw_ / 2, yy + bh_, 26)
            c = fill(c, bm, (.20, .45, .38) if mine else (.22, .23, .27), k * p)
            c, _ = card3d(c, msg[3], bx, yy + bh_ / 2, bh_ - 40, 0, 0, 0, shadow=0, alpha=k * p)
            yy += bh_ + 24
        elif kind == 'react':
            for j, e in enumerate(msg[3]):
                c = sparkle(c, bx - 60 + j * 60, yy - 10, 18, p * k, (1., .6, .3))
            yy += 10
        else:
            tx = text_rgba(msg[3], 30, fill=(245, 245, 245))
            bw_ = min(w - 140, tx.shape[1] + 20); bh_ = tx.shape[0] + 26
            bxx = (x + w / 2 - 50 - bw_ / 2) if mine else (x - w / 2 + 110 + bw_ / 2)
            if not mine: c = fill(c, mk(ell, x - w / 2 + 70, yy + 30, 24, 24), (.95, .55, .35), k * p)
            bm = mk(rrect, bxx - bw_ / 2, yy, bxx + bw_ / 2, yy + bh_, 24)
            c = fill(c, bm, (.20, .45, .38) if mine else (.24, .25, .29), k * p)
            c = put_c(c, tx, bxx, yy + bh_ / 2, k * p, lerp(.9, 1, p))
            if len(msg) > 4: c = put_c(c, text_rgba(msg[4], 20, fill=(180, 190, 200)), bxx - bw_ / 2 + 60, yy - 16, k * p)
            yy += bh_ + 30
    return c


def typing(c, t, x, y, k=1.):
    for i in range(3):
        b = .5 + .5 * math.sin(t * 9 - i * 1.1)
        c = fill(c, mk(ell, x + i * 34, y - 6 * b, 10, 10), (.8, .82, .86), k * (.5 + .5 * b))
    return c


def shoji(c, t, open_=0., col=(1., .8, .5), sil=None, sil_k=1., glow=1., inner=None):
    """a big lit shoji door; a card silhouette shows through the paper; slides apart with open_ 0..1 revealing `inner`"""
    x0, x1, y0, y1 = 120, 960, 330, 1500
    back = Z(); back[y0:y1, x0:x1] = 1
    if inner is not None: c = c * (1 - back[..., None]) + inner * back[..., None]
    sl = eio(open_) * 430
    paper = np.array([.96, .86, .66], np.float32) * np.asarray(col, np.float32) ** .3
    lit = (.45 + .55 * np.exp(-((gx - CX) ** 2 / 450 ** 2 + (gy - 900) ** 2 / 650 ** 2)))[..., None] * glow
    pap = paper * lit
    if sil is not None:
        qm = quad_mask(sil); ss = cv2.GaussianBlur(qm, (0, 0), 14)
        # the backlit card: soft shadow on the paper, its art faintly bleeding through, a hot aura rim around it
        art = cache('shoji_art', lambda: cv2.GaussianBlur(card3d(np.zeros((H, W, 3), np.float32), P['sar'], CX, 900, 760, 0, 0, 0, shadow=0)[0], (0, 0), 9))
        cy_ = (sil[0][1] + sil[2][1]) / 2; art_s = np.roll(art, int(cy_ - 900), 0)
        pap = pap * (1 - ss[..., None] * .62 * sil_k) + art_s * ss[..., None] * .35 * sil_k
        rim = np.clip(cv2.GaussianBlur(qm, (0, 0), 45) * 1.6 - ss, 0, 1)
        fl = .8 + .2 * math.sin(t * 7) * math.sin(t * 3.1)
        pap = screen(pap, rim[..., None] * np.asarray(col, np.float32) * .9 * fl * sil_k)
    fib = cache('shoji_fib', lambda: cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2))
    pap = pap * (1 + .05 * fib[..., None])
    for side in (-1, 1):
        px0 = (CX - 420 if side < 0 else CX) + side * sl; px1 = px0 + 420
        pm = (mk(rect, px0, y0, px1, y1) * back)[..., None]
        c = c * (1 - pm) + pap * pm
        for k in range(1, 6):
            xx = int(px0 + k * 70)
            if 0 < xx < W - 8: c[y0:y1, xx:xx + 7] *= (1 - .75 * pm[y0:y1, xx:xx + 7])
        for yy in range(y0 + 98, y1, 98):
            xa, xb = max(0, int(px0)), min(W, int(px1))
            if xb > xa: c[yy:yy + 7, xa:xb] *= (1 - .75 * pm[yy:yy + 7, xa:xb])
        frm = np.clip(mk(rect, px0, y0, px1, y1) - mk(rect, px0 + 16, y0 + 16, px1 - 16, y1 - 16), 0, 1) * back
        c = fill(c, frm, (.09, .055, .035))
    fr = np.clip(mk(rect, x0 - 24, y0 - 24, x1 + 24, y1 + 24) - back, 0, 1)
    return fill(c, fr, (.07, .045, .03))


# ---------------------------------------------------------------- v2 core: aura that wraps the real card + static UI
from worlds import corners3d
_UI = []
M7 = sorted([f'm7/{f}' for f in os.listdir('assets/m7')], key=lambda s: int(s.split('_')[-1][:-4])) if os.path.isdir('assets/m7') else COMMONS
M7_POKE = [m for m in M7 if int(m.split('_')[-1][:-4]) <= 73]


def _tpl(w=144, h=200, r=.05):
    m = np.zeros((h, w), np.float32)
    rr = int(w * r)
    cv2.rectangle(m, (rr, 0), (w - 1 - rr, h - 1), 1., -1); cv2.rectangle(m, (0, rr), (w - 1, h - 1 - rr), 1., -1)
    for cx_, cy_ in ((rr, rr), (w - 1 - rr, rr), (rr, h - 1 - rr), (w - 1 - rr, h - 1 - rr)): cv2.circle(m, (cx_, cy_), rr, 1., -1, cv2.LINE_AA)
    return m


def aura(c, q, t, col, k=1., seed=1, size=1.):
    """aura that hugs the card's real outline (rounded corners): tight hot rim + flame tongues rising + soft halo.
    q = the card's actual front corners (from corners3d / card3d), so it moves, tilts and scales with the card."""
    if k <= 0: return c
    S = 4; w4, h4 = W // S, H // S
    tp = cache('atpl', _tpl)
    src = np.float32([[0, 0], [tp.shape[1], 0], [tp.shape[1], tp.shape[0]], [0, tp.shape[0]]])
    M = cv2.getPerspectiveTransform(src, (np.asarray(q, np.float32) / S).astype(np.float32))
    m = cv2.warpPerspective(tp, M, (w4, h4), flags=cv2.INTER_LINEAR)
    s = max(.4, size)
    g1 = cv2.GaussianBlur(m, (0, 0), 1.6 * s); g2 = cv2.GaussianBlur(m, (0, 0), 5 * s); g3 = cv2.GaussianBlur(m, (0, 0), 16 * s)
    nz = cache(f'an2{seed}', lambda: (noise(h4 * 2, w4, 10, seed + 40), noise(h4 * 2, w4, 6, seed + 77)))
    off = int(t * 60 * (1 + .3 * s)) % h4
    nA = nz[0][off:off + h4]; nB = nz[1][off:off + h4]
    yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
    mx = xx + (nB - .5) * 10 * s
    my = yy + nA * 22 * s
    fl = cv2.remap(g2 * 1.9, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    tongues = np.clip(fl * (.35 + 1.1 * nB) - m * 1.5, 0, 1.3)
    rim = np.clip(g1 * 2.4 - m * 1.9, 0, 1) * (.85 + .15 * math.sin(t * 9 + seed))
    a = tongues * .95 + rim * 1.05 + g3 * .38 * (1 - m)
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    col = np.asarray(col, np.float32)
    hot = np.clip(a - .85, 0, 1)[..., None]
    return screen(c, (a[..., None] * col + hot * .75) * k)


def cardq(name, x, y, h, yaw=0., pitch=0., roll=0.):
    im = rgba(name, int(h))
    return corners3d(im.shape[1], im.shape[0], x, y, yaw, pitch, roll)


def acard(c, name, x, y, h, yaw=0., pitch=0., roll=0., t=0., col=C_SAR, k=1., seed=1, size=1., **kw):
    """card + its aura, always computed from the same pose, so the aura sticks to the card"""
    q = cardq(name, x, y, h, yaw, pitch, roll)
    c = aura(c, q, t, col, k, seed, size)
    c, q = card3d(c, name, x, y, h, yaw, pitch, roll, **kw)
    return c, q


def band(c, t, txt, at, y, size=56, w=None, x=CX, sub=None, col=INKC, tcol=(250, 250, 250)):
    """headline UI: queued and drawn in fin() after the camera, so it never moves (like a game HUD title)"""
    if t >= at: _UI.append((txt, at, y, size, w, x, sub, col, tcol))
    return c


def _draw_band(c, t, txt, at, y, size, w, x, sub, col, tcol):
    if y > 1200 or 400 < y < 600: y = 335
    tx = text_rgba(txt, size, fill=tcol, track=4)
    ww = w or tx.shape[1] + 120; hh = int(size * 1.7)
    m = cache(f'bb{ww}{hh}{txt[:6]}', lambda: _brush_band(ww, hh, seed=len(txt)))
    a = eo3(prog(t, at, at + .15))
    c = put_rgba(c, np.dstack([np.broadcast_to(col, m.shape + (3,)), m]), x, y, a)
    c = put_c(c, tx, x, y, a)
    if sub:
        st = text_rgba(sub, int(size * .48), fill=(230, 230, 230), track=3)
        c = put_c(c, st, x, y + hh * .62, a * .9)
    return c


def fin(c, t, foot, v=.45):
    c = grain(vignette(np.clip(c, 0, 1), v), t, .016)
    for u in _UI: c = _draw_band(c, t, *u)
    _UI.clear()
    return footer(c, foot[0], foot[1]) if foot else c


def _rock_rgba(rr, ang, sh, col, seed):
    P_ = int(rr * 3.2) | 1; cx_ = P_ / 2
    m = np.zeros((P_, P_), np.float32)
    pts = np.int32([[cx_ + rr * (.65 + .35 * math.sin(j * 2.3 + sh * 9)) * math.cos(ang + j * .9), cx_ + rr * (.6 + .4 * math.cos(j * 1.9 + sh * 5)) * math.sin(ang + j * .9)] for j in range(7)])
    cv2.fillPoly(m, [pts], 1., cv2.LINE_AA)
    tex = cache(f'rtex{seed % 6}', lambda: noise(160, 160, 7, seed % 6 + 50))
    tx = cv2.resize(tex, (P_, P_))
    yy = np.linspace(1.15, .45, P_, dtype=np.float32)[:, None]
    base = np.array([.36, .29, .23], np.float32)
    rgb = base * (yy * (.55 + .7 * tx))[..., None]
    inner = cv2.erode(m, np.ones((5, 5), np.uint8))
    edge = np.clip(m - inner, 0, 1)
    rgb = rgb * (1 - edge[..., None] * .5)
    rim = np.clip(cv2.GaussianBlur(m, (0, 0), max(2, rr * .18)) * 1.6 - m * 1.2, 0, 1)
    rgba_ = np.dstack([rgb * m[..., None] + np.asarray(col, np.float32) * rim[..., None], np.clip(m + rim * .8, 0, 1)])
    hl = np.clip((yy - 1.0) * 4, 0, 1) * m * inner * .35
    rgba_[..., :3] += hl[..., None]
    return rgba_


def rocks(c, t, x, y, col, k=1., n=26, seed=5, spread=520, rise=260, near=False):
    """levitating stones with a stony texture, top light and an aura rim, rising and turning slowly"""
    if k <= 0: return c
    P_ = cache(f'rk2{seed}{n}', lambda: np.random.default_rng(seed).uniform(0, 1, (n, 6)).astype(np.float32))
    order = np.argsort(P_[:, 2])
    for idx in order:
        px, py, z, ph, sh, rs = P_[idx]
        rr = (12 + 40 * z ** 2) * (3.4 if near else 1.)
        life = (t * (.25 + .3 * z) + ph) % 1
        xx = (x + math.copysign(330 + abs(px - .5) * 2 * spread * (1 + life * .8), px - .5)) if near else x + (px - .5) * spread * 2; yy = y + (py - .3) * spread - life * rise
        a = min(1., life * 6, (1 - life) * 4) * k
        im = _rock_rgba(rr, t * (.6 + 1.5 * rs) + ph * 6, sh, col, int(idx) + seed)
        if near and z > .5: im = cv2.GaussianBlur(im, (0, 0), 1.5 + 3 * z)
        c = put_rgba(c, im, xx, yy, a)
    return c


# ================================================================ scenes
def S_reveal(t, dur=3.47):
    """last card flips -> Crasher Wake erupts in blue aura; manga focus lines, impact on 'Hokuto no Ken'"""
    c = env(t, col=C_WAKE, bk=.25 + .5 * prog(t, .5, 1.2), dark=.3)
    flip = eio(prog(t, .2, .75))
    yaw = lerp(math.pi, 0, flip)
    nm = P['wake'] if flip > .5 else COMMONS[6]
    yy = yaw if flip > .5 else yaw - math.pi
    h = lerp(820, 960, eo3(prog(t, .6, 1.3)))
    k = prog(t, .7, 1.1)
    if k > 0:
        ml = shuchusen(t, CX, 880, 140, 5)
        c = c * (1 - ml[..., None] * .55 * k) + ml[..., None] * C_WAKE * .25 * k
    c, q = acard(c, nm, CX, 940, h, (math.sin(yy) * .9 if abs(yy) > 1e-3 else 0) + .05 * math.sin(t * 1.5), .02, 0, t=t, col=C_WAKE, k=k * 1.1, seed=4, size=1.3, sweep=lerp(-.3, 1.3, prog(t, 1.0, 2.2)), shadow=.5)
    c = sparks(c, t, CX, 900, 900, 1100, C_WAKE, k, n=60, seed=6, speed=320)
    c = ripples(c, t, CX, 880, C_WAKE, k * .7, n=3, period=1.3, rmax=700)
    c = band(c, t, 'TETSUO HARA', 1.75, 1450, 58, sub='CREATOR OF FIST OF THE NORTH STAR')
    c = cam(c, lerp(1.0, 1.06, eio(prog(t, .8, dur))), 0, 0)
    c = mhit(c, t, .75, .8)
    return fin(c, t, FOOT['wake'])


def _sil_quad(x=CX, y=900, h=760):
    return np.array([[x - h * .36, y - h / 2], [x + h * .36, y - h / 2], [x + h * .36, y + h / 2], [x - h * .36, y + h / 2]], np.float32)


def dimc(c, name, x, y, h, b=.2, rot=0., sat=.35, a=1.):
    """a real card sitting in shadow: darkened + desaturated, still readable as art"""
    base = cache(f'dimb{name}', lambda: rgba(name, 1100).copy())
    hh = max(4, int(h)); ww = max(2, round(base.shape[1] * hh / base.shape[0]))
    im = cv2.resize(base, (ww, hh), interpolation=cv2.INTER_AREA)
    g = im[..., :3].mean(2, keepdims=True)
    im[..., :3] = (g + (im[..., :3] - g) * sat) * b
    return put_img(c, None, x, y, h, a, rot, .0, img=im)


def S_mystery(t, dur=3.8):
    c = env(t, col=(1., .7, .4), bk=.35)
    y = 900 + 10 * math.sin(t * 1.2)
    c = shoji(c, t, 0., col=(1., .78, .45), sil=_sil_quad(CX, y, 760), glow=.9 + .1 * math.sin(t * 3))
    c = band(c, t, '"YANG SATUNYA"', .5, 1580, 54)
    c = motes(c, t, seed=4, n=60, k=.5)
    c = cam(c, lerp(1.06, 1.0, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['other'])


def _crop_macro(name, fx, fy, fh, out_h=1920):
    im = rgba(name, 1100)
    h, w = im.shape[:2]; ch = int(h * fh); cw = int(ch * W / H)
    x0 = int(np.clip(fx * w - cw / 2, 0, w - cw)); y0 = int(np.clip(fy * h - ch / 2, 0, h - ch))
    cr = im[y0:y0 + ch, x0:x0 + cw, :3]
    return cv2.resize(cr, (W, H), interpolation=cv2.INTER_CUBIC)


def S_macro(t, dur=2.0, card='absol', path=((.5, .25, .32), (.55, .22, .26)), col=None, txt=None, foot=None, rip=None):
    """slow glide across the art (sharpened crop), aura glow at the edges"""
    col = np.asarray(col if col is not None else C_ABS, np.float32)
    p = eio(prog(t, 0, dur))
    fx, fy, fh = [lerp(a, b, p) for a, b in zip(*path)]
    c = _crop_macro(P[card], fx, fy, fh)
    edge = np.clip(np.hypot((gx - CX) / W, (gy - 900) / H) * 2.2 - .5, 0, 1)[..., None]
    c = screen(c * (1 - edge * .5), edge * col * .55)
    if rip: c = ripples(c, t, rip[0], rip[1], col, .8, n=4, period=1.0, rmax=600)
    c = sparks(c, t, CX, 900, 1000, 1400, col, .7, n=40, seed=17)
    if txt: c = band(c, t, txt, .25, 1560, 50)
    return fin(c, t, foot or FOOT[card])


def _cracks():
    rg = np.random.default_rng(7); m = Z()
    for i in range(14):
        a = rg.uniform(0, 2 * math.pi); x, y = 600., 950.
        for s in range(8):
            a += rg.uniform(-.5, .5); L = rg.uniform(40, 110)
            nx, ny = x + math.cos(a) * L, y + math.sin(a) * L
            cv2.line(m, (int(x), int(y)), (int(nx), int(ny)), 1., max(1, int(6 - s * .6)), cv2.LINE_AA); x, y = nx, ny
    return m


def S_hall(t, dur=1.5):
    """dolly down a corridor of hanging cards from the set; each slot keeps its own card (no popping)"""
    c = cache('dojo33', _dojo).copy() * .5
    zz = t * 1.6; base = int(zz)
    for i in range(9, -1, -1):
        d = (i - zz % 1) + 1
        if d < .35: continue
        s = 1 / d; slot = i + base
        fade = np.clip((d - .35) / .45, 0, 1) * (1 - d / 11)
        for side in (-1, 1):
            x = CX + side * 520 * s; y = 840; hh = 560 * s
            if hh > 1900: continue
            nm = M7_POKE[(slot * 7 + (side > 0) * 31) % len(M7_POKE)]
            cv2.line(c, (int(x), 0), (int(x), int(y - hh / 2)), (.05, .04, .03), max(1, int(3 * s)), cv2.LINE_AA)
            c = dimc(c, nm, x, y, hh, .5 * fade, sat=.75, a=1.)
            lx, ly = x - side * 70 * s, y - hh * .62
            c = screen(c, np.exp(-((gx - lx) ** 2 + (gy - ly) ** 2) / (80 * s) ** 2)[..., None] * np.array([1., .55, .2], np.float32) * .7 * fade)
    hq = 300 + 140 * t
    q = cardq(P['sar'], CX, 840, hq)
    c = screen(c, cv2.GaussianBlur(quad_mask(q), (0, 0), 30)[..., None] * np.array([1., .8, .5], np.float32) * .6)
    c = aura(c, q, t, (1., .82, .45), 1., seed=9, size=.9)
    c = dimc(c, P['sar'], CX, 840, hq, .22, sat=.35)
    c = mist(c, t, k=.25, y0=700)
    c = cam(c, 1. + .06 * t, 0, 0)
    return fin(c, t, FOOT['other'])


def _ribbon(c, t, cx, cy, rx, ry, a0, span, col, wid, k=1., tilt=-15):
    """a swooshing aura ribbon (like the set's key art) sweeping around a point"""
    m = Z()
    for j in range(5):
        cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), tilt, math.degrees(a0) + j * span / 5, math.degrees(a0) + (j + 1) * span / 5,
                    1. - j * .17, max(2, int(wid * (1 - j * .18))), cv2.LINE_AA)
    return screen(c, cv2.GaussianBlur(m, (0, 0), 2.5)[..., None] * np.asarray(col, np.float32) * k)


def S_title(t, dur=2.5):
    """the set on stage: the official stadium behind (blurred), the box lands in the centre, packs pop in one by one
    on both sides, green/pink/cyan aura ribbons swirl around like the key art, stadium lights flare"""
    bg = cache('stad', lambda: rgba('stadium_bg.jpg')[..., :3].copy())
    z = lerp(1.08, 1.0, eio(prog(t, 0, dur)))
    c = cam(bg.copy(), z, 0, 0)
    c = cv2.GaussianBlur(c, (0, 0), 7) * .55
    c = screen(c, np.exp(-((gx - CX) ** 2 / 600 ** 2 + (gy - 950) ** 2 / 700 ** 2))[..., None] * np.array([.2, .5, .7], np.float32) * .6)
    for i, (lx, ly) in enumerate(((150, 520), (930, 470), (420, 380), (760, 600))):
        fl = .5 + .5 * math.sin(t * 5 + i * 2)
        c = sparkle(c, lx, ly, 26 + 10 * fl, .5 + .4 * fl, (1., .97, .9))
    c = screen(c, np.exp(-((gx - CX) ** 2 / 420 ** 2 + (gy - 1290) ** 2 / 50 ** 2))[..., None] * C_SAR * .5)
    # ribbons behind the box
    sp = t * 2.2
    c = _ribbon(c, t, CX, 980, 470, 300, sp, 150, (.25, .95, .45), 30, .85)
    c = _ribbon(c, t, CX, 980, 520, 340, sp + 3.1, 140, (1., .25, .55), 26, .85)
    # 3 beats: BOX big -> PACK big -> both settle into the line-up (box centre, packs fanned, same size)
    A = prog(t, .0, .25); B = prog(t, .72, .9); Cq = eo3(prog(t, 1.38, 1.7))
    if t < .9:   # box hero
        k = 1 - B
        c = put_img(c, 'box_open_as.png', CX, 960, lerp(960, 900, eio(prog(t, 0, .9))) * lerp(1.12, 1., eo3(A)), a=k * eo3(A), glow=(.25, .6, .9))
    if .72 < t < 1.5:   # pack hero
        k = eo3(B) * (1 - prog(t, 1.35, 1.5))
        c = pack(c, t, CX, 960, lerp(1000, 940, prog(t, .72, 1.4)) * lerp(1.12, 1., eo3(B)) * lerp(1., .7, prog(t, 1.35, 1.5)), rot=-3, a=k, glow=(.2, .5, .8))
    if Cq > 0:
        for j, (side, k_) in enumerate([(-1, 2), (1, 2), (-1, 1), (1, 1), (-1, 0), (1, 0)]):
            p = prog(t, 1.45 + (2 - k_) * .08, 1.8 + (2 - k_) * .08)
            if p <= 0: continue
            x = lerp(CX, CX + side * (270 + k_ * 75), eo3(p)); y = 1060 + k_ * 10
            c = pack(c, t, x, y, 400, rot=-side * (8 + k_ * 9) * eo3(p), a=min(1, p * 3), glow=(.15, .4, .6))
        c = put_img(c, 'box_open_as.png', CX, 970, lerp(420, 560, Cq), a=min(1, Cq * 2), glow=(.25, .6, .9))
    # ribbons in front, crossing over the box
    c = _ribbon(c, t, CX, 1000, 560, 260, sp + 1.6, 90, (.3, .95, 1.), 18, .8, tilt=10)
    c = sparks(c, t, CX, 950, 1000, 1100, (1., .95, .8), .8, n=60, seed=12, speed=180)
    c = band(c, t, 'AURA SEEKER', .1, 335, 88, sub='THE AURA HUNTER')
    c = cam(c, lerp(1.0, 1.05, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['set'])


def S_five(t, dur=2.45):
    """five pedestals in a V: each card waits in shadow, then ignites in its own aura under a spotlight"""
    c = env(t, col=(.8, .85, 1.), bk=.12, dark=.45)
    lay = [('wake', 320, 800, C_WAKE), ('sar', 760, 800, C_SAR), ('chomp', 170, 1150, C_CHO), ('gold', CX, 1150, C_GOLD), ('absol', 910, 1150, C_ABS)]
    order = [2, 4, 3, 0, 1]
    for idx in range(5):
        nm, x, y, col = lay[idx]
        at = .2 + order.index(idx) * .32; k = eo3(prog(t, at, at + .35))
        h = 500
        cone = mk(poly, [(x - 30, 0), (x + 30, 0), (x + 220, y + 300), (x - 220, y + 300)])
        c = screen(c, cv2.GaussianBlur(cone, (0, 0), 30)[..., None] * col * .18 * k)
        c = fill(c, mk(ell, x, y + 285, 170, 26), (.06, .04, .03))
        c = screen(c, np.exp(-((gx - x) ** 2 / 160 ** 2 + (gy - y - 285) ** 2 / 26 ** 2))[..., None] * col * .7 * k)
        c = dimc(c, P[nm], x, y, h, .14, sat=.3)
        if k > 0:
            c = aura(c, cardq(P[nm], x, y, h), t, col, k * .9, seed=20 + idx, size=.8)
            c, _ = card3d(c, P[nm], x, y, h, 0, 0, 0, shadow=0, alpha=k)
    y0 = 1460; hh = 360
    ref = c[y0 - hh:y0][::-1].copy(); fade = np.linspace(.3, 0, hh, dtype=np.float32)[:, None, None]
    c[y0:y0 + hh] = screen(c[y0:y0 + hh], cv2.GaussianBlur(ref, (0, 0), 6) * fade)
    c = band(c, t, '5 AURA', .05, 335, 70, sub='THE 5 MOST-WANTED CARDS')
    c = cam(c, lerp(1.0, 1.04, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['set'])


def S_rank(t, dur=1.8, card='absol', n=5, col=None, entry='rise', bx=None, foot=None):
    col = np.asarray(col if col is not None else C_ABS, np.float32)
    c = env(t, col=col, bk=.5, dark=.2)
    cx, cy, h = 600, 940, 980; roll = 0.
    if entry == 'rise':
        e = eo3(prog(t, 0, .55)); y = lerp(1500, cy, e); yaw = lerp(.5, .12, e)
    elif entry == 'zip':
        e = eo3(prog(t, 0, .4)); y = cy; cx = lerp(1500, 600, e); yaw = lerp(-.6, .1, e); roll = lerp(-.2, 0, e)
    else:
        e = eo3(prog(t, 0, .25)); y = cy; yaw = .08; h = lerp(1400, 980, e)
    yaw += .03 * math.sin(t * 1.3)
    c, q = acard(c, P[card], cx, y, h, yaw, .03, roll, t=t, col=col, k=1., seed=n * 3, size=1.2, sweep=lerp(-.3, 1.3, prog(t, .3, 1.5)), shadow=.5)
    c = sparks(c, t, cx, y, 800, 1000, col, .9, n=50, seed=n)
    c = rank(c, t, n, .25, 230, 700, glow=col)
    c = hanko(c, t, f'NO.{n}', .45, 250, 1010, -10, 40)
    c = cam(c, lerp(1.04, 1.0, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, foot or FOOT[card])


def S_absol_aura(t, dur=2.1):
    c = env(t, col=C_ABS, bk=.6, dark=.35)
    c = c * np.array([.7, .75, 1.], np.float32)
    yaw = lerp(-.35, .25, eio(prog(t, 0, dur)))
    c, q = acard(c, P['absol'], CX, 900, 1050, yaw, .02, 0, t=t, col=C_ABS, k=1.1, seed=31, size=1.5, sweep=lerp(1.3, -.3, prog(t, 0, dur)), shadow=.5)
    c = motes(c, t, seed=9, n=70, k=.8, drift=(30, -10), col=C_ABS)
    c = mist(c, t, col=(.7, .2, .3), k=.35, y0=600)
    c = band(c, t, 'DINGIN & MISTERIUS', .2, 335, 50)
    return fin(c, t, FOOT['absol'])


def S_chomp_fly(t, dur=3.1):
    """speed: the card shoots in and then rides steady through the wind; the world streams past, not the card"""
    sky = cache('sky33', lambda: (lambda g: np.dstack([g * .9 + .1, g * .45 + .12, g * .25 + .2]))(np.clip(1 - gy / H, 0, 1) ** 1.4).astype(np.float32))
    c = sky.copy()
    nz = cache('cl33', lambda: noise(H, W * 2, 120, 5))
    off = int(t * 900) % W
    c = screen(c, (np.clip(nz[:, off:off + W] - .5, 0, 1) * 1.4)[..., None] * np.array([1., .6, .4], np.float32))
    rg = np.random.default_rng(3); m = Z()
    for i in range(60):
        y = rg.uniform(0, H); L = rg.uniform(200, 700); x = (rg.uniform(0, W * 2) - t * 2600 * rg.uniform(.7, 1.3)) % (W * 2) - W / 2
        cv2.line(m, (int(x), int(y)), (int(x + L), int(y)), float(rg.uniform(.3, 1)), int(rg.integers(2, 6)), cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(m, (0, 0), 2)[..., None] * np.array([1., .85, .7], np.float32) * .6)
    e = eo3(prog(t, 0, .45))
    x = lerp(-350, 560, e); y = 900; roll = lerp(-.12, -.05, e)
    if e < 1:   # motion trail while it shoots in
        for j in range(1, 4):
            xx = lerp(-350, 560, eo3(prog(t - .03 * j, 0, .45)))
            cc, _ = card3d(c.copy(), P['chomp'], xx, y, 1000, -.22, .04, roll, shadow=0)
            c = c * (1 - .18) + cc * .18
    c, q = acard(c, P['chomp'], x, y, 1000, -.22, .04, roll, t=t, col=C_CHO, k=1., seed=41, size=1.4, sweep=lerp(-.3, 1.3, prog(t, .4, 1.6)), shadow=0)
    c = band(c, t, 'KECEPATAN', .35, 335, 60, sub="CYNTHIA'S ACE · SINNOH")
    c = cam(c, lerp(1.03, 1.07, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['chomp'])


def S_gold(t, dur=2.8):
    c = env(t, col=C_GOLD, bk=.7, dark=.15)
    c = c * np.array([1.05, .95, .75], np.float32)
    c = rays(c, CX, 300, .45, n=16, col=(1., .85, .45), t=t)
    e = eo3(prog(t, 0, .8)); y = lerp(250, 920, e)
    c, q = acard(c, P['gold'], 600, y, 1000, .1 + .04 * math.sin(t), .03, 0, t=t, col=C_GOLD, k=.95, seed=51, size=1.2, sweep=lerp(-.3, 1.3, prog(t, .6, 2.2)), shadow=.5, glow=(.6, .45, .1))
    c = sparks(c, t, 600, 900, 900, 1200, C_GOLD, 1., n=70, seed=52, speed=90, size=(2, 7))
    c = rank(c, t, 3, .55, 220, 700, col=(1., .9, .6), glow=C_GOLD)
    c = hanko(c, t, 'NO.3', .75, 240, 1010, -10, 40)
    c = cam(c, lerp(1.0, 1.05, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['gold'])


def S_gold_only(t, dur=2.75):
    c = env(t, col=C_GOLD, bk=.35, dark=.4)
    names = [M7_POKE[i] for i in (8, 26)] + [P['gold']] + [M7_POKE[i] for i in (40, 60)]
    xs = [60, 300, CX, 780, 1020]
    dr = eio(prog(t, .5, 1.1))
    for i, (nm, x) in enumerate(zip(names, xs)):
        if i == 2: continue
        tmp2, _ = card3d(c.copy(), nm, x, 930, 560, (x - CX) / 1500, 0, 0, shadow=.4)
        g = tmp2.mean(2, keepdims=True)
        c = tmp2 * (1 - dr * .8) + g * .5 * dr * .8
    c, q = acard(c, P['gold'], CX, 900, 820 + 120 * dr, .05 * math.sin(t * 1.4), 0, 0, t=t, col=C_GOLD, k=.4 + .6 * dr, seed=55, sweep=lerp(-.3, 1.3, prog(t, .3, 2.)), shadow=.5, glow=(.6, .45, .1))
    c = band(c, t, 'FULL EMAS · SATU-SATUNYA', 1.2, 335, 46)
    return fin(c, t, FOOT['gold'])


def S_wake_rank(t, dur=2.1):
    pans = manga_panels()
    c = np.ones((H, W, 3), np.float32) * .93
    for i, pnl in enumerate(pans[:9]):
        x = (i % 3) * 360 + 180; y = (i // 3) * 640 + 320 - 30 * t
        c = put_rgba(c, pnl, x, y, .9, 1.)
    c = c * .55
    e = eo3(prog(t, 0, .3))
    h = lerp(1500, 1000, e)
    c, q = acard(c, P['wake'], 600, 930, h, .1, .02, -.04, t=t, col=C_WAKE, k=prog(t, .9, 1.2), seed=62, size=1.2, shadow=.6)
    c = rank(c, t, 2, 1.05, 220, 700, col=(1., 1., 1.), glow=C_WAKE)
    c = hanko(c, t, 'NO.2', 1.25, 240, 1010, -10, 40)
    c = mhit(c, t, 1.05, .8)
    return fin(c, t, FOOT['wake'])


def S_wake_name(t, dur=2.4):
    c = env(t, col=C_WAKE, bk=.5, dark=.3)
    ml = shuchusen(t, CX, 820, 160, 9)
    c = c * (1 - ml[..., None] * .4) + ml[..., None] * C_WAKE * .2
    yaw = lerp(.4, -.15, eio(prog(t, 0, dur)))
    c, q = acard(c, P['wake'], CX, 860, 1000, yaw, .03, 0, t=t, col=C_WAKE, k=1., seed=61, size=1.3, sweep=lerp(-.3, 1.3, prog(t, .2, 1.6)), shadow=.5)
    c = band(c, t, 'TETSUO HARA', .9, 335, 62, sub='FIST OF THE NORTH STAR')
    return fin(c, t, FOOT['wake'])


def S_wake_punch(t, dur=3.55):
    """whole card in a raging aura; speed lines suck in toward the fist; on 'nembus' the fist bursts OUT of the card"""
    hit = 2.2
    c = env(t, col=C_WAKE, bk=.6, dark=.35)
    ml = shuchusen(t, 530, 1030, 120, 21)
    c = c * (1 - ml[..., None] * .5) + ml[..., None] * C_WAKE * .3
    X, Y, Hh = CX, 900, 1160
    rage = 1.2 + .6 * prog(t, 1.2, hit)
    c, q = acard(c, P['wake'], X, Y, Hh, .03, .02, 0, t=t, col=C_WAKE, k=rage, seed=64, size=1.8, shadow=.5)
    # fist pop-out: the fist region lifts off the card toward the camera
    im = rgba(P['wake'], Hh); hh_, ww_ = im.shape[:2]
    fx, fy = X - ww_ / 2 + ww_ * .42, Y - hh_ / 2 + hh_ * .62
    pop = eo3(prog(t, hit - .05, hit + .12)) * (1 - .15 * prog(t, hit + .3, dur))
    if pop > 0:
        r = int(ww_ * .19)
        x0, y0 = int(ww_ * .42 - r), int(hh_ * .62 - r)
        crop = im[max(0, y0):y0 + 2 * r, max(0, x0):x0 + 2 * r].copy()
        yy, xx = np.mgrid[0:crop.shape[0], 0:crop.shape[1]].astype(np.float32)
        d = np.hypot(xx - r, yy - r) / r
        crop[..., 3] *= np.clip((1 - d) * 4, 0, 1)
        s = 1 + .32 * pop
        sh = crop.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 18) * .7
        c = put_rgba(c, sh, fx + 30 * pop, fy + 40 * pop, pop, s)
        c = screen(c, np.exp(-((gx - fx) ** 2 + (gy - fy) ** 2) / (r * s * 1.1) ** 2)[..., None] * C_WAKE * .55 * pop)
        c = put_rgba(c, crop, fx, fy, 1., s)
        c = ripples(c, t - hit, fx, fy, C_WAKE, 1. - prog(t, hit + .5, hit + 1.2), n=3, period=.7, rmax=900)
        cr = cache('crack33', lambda: _cracks())
        crk = np.roll(np.roll(cr, int(fy - 950), 0), int(fx - 600), 1)
        c = c * (1 - crk[..., None] * eo3(prog(t, hit, hit + .08)) * .5) + crk[..., None] * C_WAKE * .5 * eo3(prog(t, hit, hit + .08))
    c = sparks(c, t, CX, 900, 1000, 1400, C_WAKE, .9, n=60, seed=63, speed=420)
    z = lerp(1.0, 1.08, eio(prog(t, 0, hit)))
    c = cam(c, z, (fx - CX) * (z - 1) * .8, (fy - 900) * (z - 1) * .8)
    c = mhit(c, t, hit, 1.)
    return fin(c, t, FOOT['wake'])


def S_open(t, dur=2.75):
    c = env(t, col=C_SAR, bk=.3, dark=.2)
    o = eio(prog(t, .9, 2.0))
    y = 900
    inner = env(t, col=C_SAR, bk=.9, dark=0.)
    inner, _ = acard(inner, P['sar'], CX, y, 760, 0, 0, 0, t=t, col=C_SAR, k=1.2 * o, seed=71, size=1.3, shadow=.4)
    c = shoji(c, t, o, col=(.6, .95, 1.), sil=_sil_quad(CX, y, 760), glow=1. + .3 * o, inner=inner)
    c = flash(c, CX, y, prog(t, 1.3, 1.7) * (1 - prog(t, 1.7, 2.3)), 420, 700, .25)
    c = cam(c, lerp(1.0, 1.08, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['other'])


def S_sar(t, dur=2.35):
    """#1 - aura farming: the card stands still in the middle of a storm of its own aura; rocks lift off the floor"""
    c = env(t, col=C_SAR, bk=.85, dark=.15)
    c = rays(c, 600, 700, .35, n=20, col=(.5, .95, 1.), t=t)
    c = ripples(c, t, 600, 1420, C_SAR, .7, n=4, period=1.1, rmax=700)
    c = rocks(c, t, 600, 1250, C_SAR, eo3(prog(t, .1, .6)), n=16, seed=5, spread=560, rise=500)
    e = eo3(prog(t, 0, .35)); h = lerp(1250, 1040, e)
    c, q = acard(c, P['sar'], 600, 900, h, .08, .03, 0, t=t, col=C_SAR, k=1.5, seed=81, size=2., sweep=lerp(-.3, 1.3, prog(t, .3, 1.6)), shadow=.5)
    c = sparks(c, t, 600, 920, 900, 1200, C_SAR, 1.1, n=80, seed=82, speed=300)
    c = rank(c, t, 1, .15, 210, 700, col=(1., 1., 1.), glow=C_SAR)
    c = hanko(c, t, 'NO.1', .35, 240, 1010, -10, 40)
    c = band(c, t, 'REND', 1.95, 335, 60, sub='SPECIAL ART RARE')
    c = cam(c, lerp(1.0, 1.05, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['sar'])


def _sar_crop(fx, fy, fh): return _crop_macro(P['sar'], fx, fy, fh)


def S_sar_spin(t, dur=1.1):
    """'Lucario lagi muter' - close on Lucario, the frame itself turns with the spin, cyan swirl arcs wrap around"""
    p = eio(prog(t, 0, dur))
    c = _sar_crop(.45, lerp(.33, .31, p), lerp(.42, .36, p))
    rot = lerp(-14, 4, p)
    c = cam(c, 1.12, 0, 0, rot=rot, cy=760)
    m = Z()
    for j in range(5):
        a0 = t * 7 + j * 1.25
        cv2.ellipse(m, (int(CX - 40), 760), (380 + j * 40, 230 + j * 25), -20, math.degrees(a0), math.degrees(a0) + 110, 1., 6 + j, cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(m, (0, 0), 3)[..., None] * C_SAR * .9)
    c = sparks(c, t, CX, 800, 1000, 1200, C_SAR, .7, n=40, seed=17)
    return fin(c, t, FOOT['sar'])


def S_sar_rocks(t, dur=1.15):
    """'batu beterbangan' - the whole card in its aura; stones burst out of the art and fly past the camera, dust kicks up"""
    p = eio(prog(t, 0, dur))
    c = env(t, col=C_SAR, bk=.7, dark=.25)
    c = mist(c, t, col=(.6, .5, .4), k=.45, y0=900)
    c = rocks(c, t, CX, 1250, C_SAR, 1., n=14, seed=11, spread=650, rise=700)
    c, q = acard(c, P['sar'], CX, 880, lerp(980, 1060, p), -.05, .02, 0, t=t, col=C_SAR, k=1.3, seed=84, size=1.6, shadow=.5)
    c = rocks(c, t + 1.3, CX, 1000, C_SAR, 1., n=18, seed=8, spread=520, rise=900, near=True)
    c = sparks(c, t, CX, 1100, 1000, 900, (.85, .75, .55), .7, n=50, seed=18, speed=520)
    return fin(c, t, FOOT['sar'])


def S_sar_air(t, dur=1.0):
    """'udaranya sampai bergetar' - the whole card; heat-haze shock rings ripple the air around it"""
    c = env(t, col=C_SAR, bk=.8, dark=.2)
    c, q = acard(c, P['sar'], CX, 900, 1180, 0, .02, 0, t=t, col=C_SAR, k=1.3, seed=83, size=1.8, shadow=.5)
    # air distortion: travelling ring displacement
    yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    r = np.hypot(xx - CX / 2, yy - 450)
    disp = np.zeros_like(r)
    for j in range(3):
        R = ((t * 1.4 + j / 3) % 1) * 700
        disp += np.exp(-((r - R) / 26) ** 2) * 7
    dx = cv2.resize(disp * (xx - CX / 2) / (r + 1), (W, H)); dy = cv2.resize(disp * (yy - 450) / (r + 1), (W, H))
    c = cv2.remap(c, gx + dx * 2, gy + dy * 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    c = ripples(c, t, CX, 900, C_SAR, .5, n=3, period=1/1.4, rmax=1400)
    c = cam(c, lerp(1.02, 1.0, prog(t, 0, dur)), 0, 0)
    return fin(c, t, FOOT['sar'])


def S_freeze(t, dur=2.2):
    """'Ini bukan pose,' (still) 'ini satu detik' (1 DETIK) 'sebelum pukulan' (impact)"""
    hit = 1.75
    p = eio(prog(t, .2, hit))
    c = _crop_macro(P['sar'], lerp(.5, .38, p), lerp(.33, .34, p), lerp(.42, .28, p))
    fr = prog(t, .1, .4) * (t < hit)
    g = c.mean(2, keepdims=True); c = c * (1 - fr * .7) + g * fr * .7
    c = sparks(c, min(t, .3), CX, 900, 1000, 1400, C_SAR, .9, n=60, seed=91, speed=300)
    ta = eo3(prog(t, .95, 1.1)) * (t < hit)
    if ta > 0: c = _ring(c, 420, 700, 120 + 500 * prog(t, .95, 1.6), 5, (1 - prog(t, .95, 1.6)) * .6, tuple(C_SAR))
    if t > hit:
        c = ripples(c, t - hit, 420, 700, C_SAR, 1., n=3, period=.6, rmax=900)
        c = flash(c, 420, 700, 1 - prog(t, hit, hit + .3), 500, 700, .35)
    c = mhit(c, t, hit, 1.)
    return fin(c, t, FOOT['sar'])


def S_why(t, dur=1.55):
    """gold vs SAR facing each other; their auras collide in the middle; on 'yang emas' the gold flares"""
    c = env(t, col=(.8, .9, 1.), bk=.3, dark=.4)
    fl = eo3(prog(t, .6, .85)) * (1 - .5 * prog(t, 1.0, 1.5))
    seam = Z(); cv2.line(seam, (int(CX), 450), (int(CX), 1350), 1., 18, cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(seam, (0, 0), 40 + 10 * math.sin(t * 9))[..., None] * (C_GOLD * .5 + C_SAR * .5) * .9)
    for x, nm, col, yaw, sd, kk in ((290, P['gold'], C_GOLD, .32, 201, .8 + .7 * fl), (790, P['sar'], C_SAR, -.32, 202, .9)):
        c, _ = acard(c, nm, x, 880, 620, yaw, .02, 0, t=t, col=col, k=kk, seed=sd, size=1.3, shadow=.5)
    c = sparks(c, t, CX, 900, 220, 900, (1., .95, .8), .9, n=40, seed=203, speed=380)
    c = bigq(c, t, .15)
    c = cam(c, lerp(1.0, 1.04, prog(t, 0, dur)), -40 * fl, 0)
    return fin(c, t, FOOT['gold'])


def bigq(c, t, at):
    if t < at: return c
    a = cache('rkq', lambda: _rank_img('?', 300))
    p = eo3(prog(t, at, at + .16))
    im = np.dstack([np.ones(a.shape + (3,), np.float32), a])
    return put_rgba(c, im, CX, 1380, p)


def _glass_case(c, x, y, w, h, k=1.):
    m = mk(rect, x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    c = c * (1 - m[..., None] * .12 * k) + m[..., None] * np.array([.6, .7, .8], np.float32) * .05 * k
    e = np.clip(m - mk(rect, x - w / 2 + 6, y - h / 2 + 6, x + w / 2 - 6, y + h / 2 - 6), 0, 1)
    c = screen(c, e[..., None] * np.array([.8, .9, 1.], np.float32) * .55 * k)
    st = mk(poly, [(x - w / 2 + 40, y - h / 2), (x - w / 2 + 110, y - h / 2), (x - w / 2 + 10, y + h / 2), (x - w / 2 - 60 + 40, y + h / 2)]) * m
    c = screen(c, st[..., None] * .10 * k)
    c = fill(c, mk(rect, x - w / 2 - 30, y + h / 2, x + w / 2 + 30, y + h / 2 + 70), (.10, .07, .05), k)
    return c


def _showroom():
    """collector's showroom wall: rows of framed cards from the set, each under its own small picture light"""
    c = np.zeros((H, W, 3), np.float32) + np.array([.06, .07, .09], np.float32)
    c = c * (.8 + .4 * noise(H, W, 120, 41)[..., None])
    k = 0
    for r in range(5):
        for q in range(4):
            x = 150 + q * 260 + (r % 2) * 40 - 20; y = 330 + r * 330
            fm = mk(rect, x - 105, y - 140, x + 105, y + 140)
            c = shadow(c, fm, 10, 14, 12, .6); c = fill(c, fm, (.13, .09, .06)); c = fill(c, mk(rect, x - 92, y - 127, x + 92, y + 127), (.85, .83, .78))
            c = dimc(c, M7_POKE[(k * 5 + 3) % len(M7_POKE)], x, y, 230, .9, sat=.9)
            c = screen(c, np.exp(-((gx - x) ** 2 / 120 ** 2 + (gy - y + 120) ** 2 / 90 ** 2))[..., None] * np.array([1., .8, .55], np.float32) * .35)
            c = fill(c, mk(rect, x - 40, y - 168, x + 40, y - 158), (.55, .45, .3))
            k += 1
    c = c * (1 - .55 * np.clip((gy - 1350) / 500, 0, 1)[..., None])
    return np.clip(c, 0, 1)


def S_collect(t, dur=3.05):
    """'Karena kolektor nggak cuma nyari yang langka' - the gold sits in a glass vault under a cold spot (LANGKA stamp);
    on 'langka' the vault dims and slides aside while the SAR behind steps forward into focus, its aura swelling"""
    sr = cache('showroom', _showroom)
    c = cam(sr.copy(), 1.06, lerp(-30, 30, prog(t, 0, dur)), 0)
    c = cv2.GaussianBlur(c, (0, 0), 6) * .62
    rk = eio(prog(t, 2.1, 2.9))
    # background SAR: out of focus and small -> sharp, centred, bigger
    sx, sy, sh_ = lerp(760, 600, rk), lerp(880, 960, rk), lerp(700, 960, rk)
    bgc, _ = acard(c.copy(), P['sar'], sx, sy, sh_, lerp(-.15, -.04, rk), .02, 0, t=t, col=C_SAR, k=.5 + 1. * rk, seed=211, size=1.3 + .6 * rk, shadow=.4)
    c = cv2.GaussianBlur(bgc, (0, 0), lerp(14, .1, rk) + .01)
    if rk < 1:
        fg = c.copy()
        gx_ = lerp(380, 120, rk)
        spot = np.exp(-((gx - gx_) ** 2 / 300 ** 2 + (gy - 1000) ** 2 / 520 ** 2))[..., None]
        fg = screen(fg, spot * np.array([.9, .85, .6], np.float32) * .35 * (1 - rk))
        fg, _ = acard(fg, P['gold'], gx_, 1000, 760, .14, .02, 0, t=t, col=C_GOLD, k=.55 * (1 - rk), seed=212, size=.9, sweep=lerp(-.3, 1.3, prog(t, .2, 1.8)), shadow=.5)
        fg = _glass_case(fg, gx_, 1000, 620, 880)
        fg = hanko(fg, t, 'LANGKA', 1.35, gx_, 1330, -8, 46)
        fg = cv2.GaussianBlur(fg, (0, 0), 10 * rk + .01) * (1 - .5 * rk) + c * .5 * rk
        a = 1 - rk
        c = fg * a + c * (1 - a)
    c = sparks(c, t, 600, 960, 900, 1100, C_SAR, rk, n=50, seed=213, speed=260)
    c = band(c, t, 'BUKAN CUMA LANGKA', .3, 335, 50)
    c = cam(c, lerp(1.0, 1.04, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['sar'])


def S_must(t, dur=3.7):
    """calm, slow and big: the SAR alone, a steady breathing aura; the line lands on 'aku harus punya ini'"""
    c = env(t, col=C_SAR, bk=.6, dark=.25)
    p = eio(prog(t, 0, dur)); h = lerp(980, 1120, p)
    br = .5 + .5 * math.sin(t * 2.2)
    c, q = acard(c, P['sar'], CX, 880, h, .04 * math.sin(t * .8), .02, 0, t=t, col=C_SAR, k=1.1 + .15 * br, seed=111, size=1.6, sweep=lerp(-.3, 1.3, prog(t, .5, 2.4)), shadow=.5)
    c = motes(c, t, seed=113, n=40, k=.5, col=(.6, .95, 1.))
    return fin(c, t, FOOT['sar'])


def _sheet():
    n = noise(H, W, 140, 21); n2 = noise(H, W, 40, 22)
    folds = np.sin((gx * .6 + gy * .9) / 70 + n * 6) * .5 + .5
    v = .07 + .05 * folds + .03 * n2
    return np.dstack([v * .8, v * .85, v * 1.25]).astype(np.float32)


def S_night(t, dur=1.25):
    """'Kamu pasti tahu rasanya.' - top-down on a dark bedsheet: a phone lies face-up at 02:14, the SAR on screen
    lighting the fabric around it"""
    c = cache('sheet33', _sheet).copy()
    x, y, w, h = CX, 930, 560, 1080
    glow = np.exp(-((gx - x) ** 2 / 520 ** 2 + (gy - y) ** 2 / 760 ** 2))[..., None]
    c = screen(c, glow * C_SAR * .28)
    c, sc, sm = __import__('v32_worlds').phone(c, x, y, w, h, 1., (.03, .05, .08))
    c, _ = card3d(c, P['sar'], x, y + 70, 700, 0, 0, 0, shadow=0, thick=0)
    c = put_c(c, text_rgba('02:14', 96, fill=(235, 240, 245)), x, y - h / 2 + 170)
    c = put_c(c, text_rgba('SELASA, 22 DESEMBER', 22, fill=(200, 210, 220), track=3), x, y - h / 2 + 95)
    c = motes(c, t, seed=31, n=30, k=.3, col=(.6, .8, 1.))
    c = cam(c, lerp(1.0, 1.04, prog(t, 0, dur)), 0, 0, rot=lerp(-3, -1.5, prog(t, 0, dur)))
    return fin(c, t, FOOT['end'])


FAN_STACK = None


def fan_stack():
    return [M7_POKE[i] for i in (21, 33, 11, 45, 3)] + [COMMONS[6]]


def _draw_stack(c, cards, X, Y, Hh, yaw=0., pit=.02, shadow_=.35):
    for j, nm in reversed(list(enumerate(cards))):
        c, _ = card3d(c, nm, X + 5 * j, Y + 6 * j, Hh, yaw, pit, 0, shadow=shadow_ if j == len(cards) - 1 else 0, thick=6)
    return c


def _jag(w, seed=3):
    rg = np.random.default_rng(seed)
    return np.cumsum(rg.uniform(-2.2, 2.2, w)).astype(np.float32)


def S_hook(t, dur=2.58):
    """real pack opening: hold the pack, tear the top strip off along the crimp, the card stack slides up out of it,
    the pack drops away and the stack settles exactly where shot 2 picks it up"""
    c = env(t, col=(.3, .7, 1.), bounce=(CX, 880), bk=.4, dark=.3)
    PH = 1150; X = CX
    drop = eio(prog(t, 1.95, 2.5))
    PY = 900 + 18 * math.sin(t * 1.4) * (1 - prog(t, .9, 1.1)) + drop * 1300
    im = rgba('pack_as.png', PH).copy(); ph, pw = im.shape[:2]
    cut = int(ph * .085)
    jag = _jag(pw) + cut
    rows = np.arange(ph)[:, None].astype(np.float32)
    tear = eio(prog(t, .95, 1.5))
    edge_x = tear * pw   # tear runs left -> right
    xs = np.arange(pw)[None, :]
    strip_m = ((rows < jag[None, :]) & (xs < edge_x)).astype(np.float32)
    # 1) cards inside the pack (drawn first so the pack body hides their lower part)
    rise = eio(prog(t, 1.45, 2.2))
    if rise > 0:
        top = PY - ph / 2 + cut
        CH = lerp(760, 840, eio(prog(t, 1.9, 2.58)))
        cy_ = lerp(top + 420, 930, rise)
        cy_ = lerp(cy_, 930, drop)
        c = _draw_stack(c, fan_stack(), X, cy_, CH)
    # 2) pack body (everything below the torn line once torn)
    body = im.copy(); body[..., 3] *= (1 - strip_m)
    if drop < 1:
        c = put_img(c, None, X, PY, PH, 1., 0., .45, img=body, glow=(.15, .45, .75))
    # 3) the strip: attached part stays, torn part peels up and flies off to the upper right
    if tear < 1 or t < 1.9:
        st = im.copy(); st[..., 3] *= strip_m
        ang = -28 * eio(prog(t, 1.15, 1.7)); fly = eio(prog(t, 1.4, 1.9))
        sx = X + fly * 520; sy = PY - ph / 2 + cut / 2 - fly * 520
        sub = st[:int(cut + 40)]
        if sub[..., 3].max() > 0:
            c = put_img(c, None, sx, sy + (cut + 40) / 2 - cut / 2, cut + 40, 1. - fly * .3, ang, .2, img=sub)
    # foil glints along the tear
    if 0 < tear < 1:
        gx0 = X - pw / 2 + edge_x; gy0 = PY - ph / 2 + cut
        c = flash(c, gx0, gy0, .7, 90, 60, .6)
        c = sparks(c, t, gx0, gy0, 120, 160, (.8, .95, 1.), .9, n=24, seed=5, speed=260)
    if t < 1.0:   # light sweep across the foil while it's held
        sw = prog(t, .1, .9)
        band_ = np.exp(-(((gx - X) * .6 + (gy - PY) * .3 - lerp(-500, 500, sw)) / 60) ** 2)
        pm = quad_mask(np.float32([[X - pw / 2, PY - ph / 2], [X + pw / 2, PY - ph / 2], [X + pw / 2, PY + ph / 2], [X - pw / 2, PY + ph / 2]]))
        c = screen(c, (band_ * pm)[..., None] * .35)
    c = sparks(c, t, CX, 900, 700, 900, (.5, .85, 1.), .4, n=40, seed=2, speed=120)
    c = cam(c, lerp(1.06, 1.0, eio(prog(t, 0, 1.9))), 0, 0)
    return fin(c, t, FOOT['pack'], .5)


def S_fan(t, dur=1.2):
    """continues straight from the hook: swipe the FRONT card aside and tuck it behind, one by one"""
    c = env(t, col=(.3, .7, 1.), bounce=(CX, 880), bk=.4, dark=.3)
    stack = fan_stack()
    SW = .2; n = min(5, int(t / SW)); f = (t - n * SW) / SW if n < 5 else 1.
    X, Y, Hh = CX, 930, 840
    yaw, pit = 0., .02
    rest = stack[n + 1:] if n < 5 else stack[5:]
    if n >= 5: return fin(_draw_stack(c, rest, X, Y, Hh), t, FOOT['pack'])
    nm = stack[n]
    if f < .6:
        e = eio(f / .6); c = _draw_stack(c, rest, X, Y, Hh)
        c, _ = card3d(c, nm, X - 470 * e, Y + 30 * math.sin(e * math.pi), Hh, yaw + .1 * e, pit, -.10 * e, shadow=.4, thick=6)
    else:
        e = eio((f - .6) / .4)
        c, _ = card3d(c, nm, X - 470 * (1 - e) + 10, Y + 8, Hh, yaw, pit, -.10 * (1 - e), shadow=.3, thick=6)
        c = _draw_stack(c, rest, X, Y, Hh)
    c = sparks(c, t, CX, 900, 700, 900, (.5, .85, 1.), .4, n=40, seed=2, speed=120)
    return fin(c, t, FOOT['pack'])


def _mblur(c, k):
    if k < .05: return c
    n = int(5 + 60 * k); ker = np.zeros((1, n), np.float32); ker[0] = 1 / n
    return cv2.filter2D(c, -1, ker)


def _room_morning(t, u):
    c = np.zeros((H, W, 3), np.float32) + np.array([.38, .24, .16], np.float32)
    c = c * (.8 + .35 * cache('wn33', lambda: noise(H, W, 90, 31))[..., None])
    win = mk(rect, 160, 250, 920, 980)
    sky = np.dstack([np.full((H, W), 1., np.float32), .72 + .2 * (gy / H), .45 + .3 * (gy / H)]).astype(np.float32)
    sky = sky * (1 - .4 * np.clip((gy - 250) / 700, 0, 1)[..., None])
    c = c * (1 - win[..., None]) + sky * win[..., None]
    c = screen(c, np.exp(-((gx - 560) ** 2 + (gy - 760) ** 2) / 160 ** 2)[..., None] * np.array([1., .9, .6], np.float32))
    c = rays(c, 560, 760, .35, n=14, col=(1., .85, .55), t=t)
    for xx in (540,): c = fill(c, mk(rect, xx - 8, 250, xx + 8, 980), (.25, .15, .1))
    c = fill(c, mk(rect, 160, 607, 920, 621), (.25, .15, .1))
    c = fill(c, mk(rect, 100, 980, 980, 1040), (.55, .38, .25)); c = fill(c, mk(rect, 100, 1040, 980, 1070), (.32, .2, .13))
    c, _ = acard(c, P['sar'], 560, 820, 520, .25, -.05, 0, t=t, col=C_SAR, k=.6, seed=141, size=.9, shadow=.5)
    c = motes(c, t, seed=142, n=50, k=.6, col=(1., .9, .7))
    return cam(c, 1.06, lerp(-50, 50, u), 0)


def _room_desk(t, u):
    wood = cache('wood33', lambda: (lambda n: np.dstack([.42 + .18 * n, .27 + .12 * n, .16 + .07 * n]))(np.sin(gy / 9 + noise(H, W, 60, 7) * 14) * .5 + .5).astype(np.float32))
    c = wood.copy()
    lap = mk(rrect, 60, 150, 1020, 760, 26); c = shadow(c, lap, 16, 22, 18, .5); c = fill(c, lap, (.12, .12, .14))
    scr = mk(rrect, 90, 180, 990, 730, 12); c = fill(c, scr, (.05, .08, .12))
    c, _ = card3d(c, P['sar'], 540, 455, 500, 0, 0, 0, shadow=0, thick=0)   # the card is on the laptop screen
    c = screen(c, scr[..., None] * np.array([.05, .12, .16], np.float32))
    mug = mk(ell, 860, 1260, 120, 120); c = shadow(c, mug, 12, 16, 14, .5); c = fill(c, mug, (.92, .9, .86)); c = fill(c, mk(ell, 860, 1260, 96, 96), (.28, .16, .09))
    c, _ = acard(c, P['sar'], 420, 1180, 560, 0, .35, -.18, t=t, col=C_SAR, k=.5, seed=143, size=.8, shadow=.5)
    pen = mk(poly, [(640, 1500), (980, 1380), (990, 1400), (650, 1520)]); c = fill(c, pen, (.95, .75, .15))
    return cam(c, lerp(1.0, 1.1, u), 0, 0, rot=lerp(3, 0, u))


def _room_night(t, u):
    c = np.zeros((H, W, 3), np.float32) + np.array([.04, .05, .10], np.float32)
    win = mk(rect, 620, 220, 980, 700); c = fill(c, win, (.08, .12, .24))
    c = fill(c, mk(ell, 880, 330, 46, 46), (.85, .88, .95))
    c = fill(c, mk(rect, 792, 220, 808, 700), (.02, .02, .04)); c = fill(c, mk(rect, 620, 452, 980, 468), (.02, .02, .04))
    c = fill(c, mk(rect, 0, 1180, W, H), (.09, .10, .18))
    c = fill(c, mk(ell, 300, 1180, 280, 100), (.16, .18, .28))
    c = fill(c, mk(rect, 700, 1080, 1000, 1120), (.12, .09, .07)); c = fill(c, mk(rect, 720, 1120, 980, 1500), (.08, .06, .05))
    c, q = acard(c, P['sar'], 850, 880, 380, -.2, 0, 0, t=t, col=C_SAR, k=1., seed=144, size=1., shadow=.4)
    c = screen(c, np.exp(-((gx - 850) ** 2 + (gy - 600) ** 2) / 520 ** 2)[..., None] * C_SAR * .35)
    c = motes(c, t, seed=145, n=40, k=.4, col=(.6, .9, 1.))
    return cam(c, 1.04, 0, lerp(-90, 0, u))


def S_days(t, dur=2.05):
    """'Satu kartu, kepikiran berhari-hari.' - three quick moments, the same card everywhere: morning on the window sill,
    day on the desk (and on the laptop screen), night glowing on the nightstand; whip cuts between them"""
    cuts = [0, .68, 1.36, dur + .5]
    k = 0 if t < cuts[1] else (1 if t < cuts[2] else 2)
    u = (t - cuts[k]) / (cuts[k + 1] - cuts[k])
    c = [_room_morning, _room_desk, _room_night][k](t, min(1, u))
    near = min(abs(t - cuts[1]), abs(t - cuts[2]))
    c = _mblur(c, max(0, 1 - near / .08))
    return fin(c, t, FOOT['end'])


def S_cta(t, dur=1.2):
    """'Kamu suka cerita kaya gini?' - the five cards orbit the camera in a ring of aura, in the stadium"""
    bg = cache('stad', lambda: rgba('stadium_bg.jpg')[..., :3].copy())
    c = cv2.GaussianBlur(bg, (0, 0), 8) * .45
    c = screen(c, np.exp(-((gx - CX) ** 2 / 500 ** 2 + (gy - 960) ** 2 / 600 ** 2))[..., None] * np.array([.3, .6, .9], np.float32) * .5)
    names = [P['absol'], P['chomp'], P['gold'], P['wake'], P['sar']]
    cols = [C_ABS, C_CHO, C_GOLD, C_WAKE, C_SAR]
    base = t * 1.7 + 1.2
    items = []
    for i in range(5):
        a = base + i * 2 * math.pi / 5
        z = math.cos(a); x = CX + 420 * math.sin(a); y = 960 + 60 * z
        items.append((z, i, x, y, a))
    for z, i, x, y, a in sorted(items):
        s = .62 + .38 * (z + 1) / 2
        cc, _ = acard(c.copy(), names[i], x, y, 640 * s, -math.sin(a) * .5, 0, 0, t=t, col=cols[i], k=.5 + .5 * (z + 1) / 2, seed=150 + i, size=.8, shadow=.3)
        dim = .55 + .45 * (z + 1) / 2
        c = c * (1 - dim) + cc * dim if z < 0 else cc
    c = ripples(c, t, CX, 1400, C_SAR, .5, n=3, period=.8, rmax=600)
    c = sparks(c, t, CX, 950, 1000, 1100, (1., .95, .8), .7, n=50, seed=151, speed=220)
    c = cam(c, lerp(1.0, 1.08, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['set'])


import v32_chara as CH
CH.LOOKS['me'] = dict(skin=(.95, .78, .64), hair=(.12, .08, .06), hairstyle='short', top=(.16, .24, .44), band=None, band2=None,
                      hat=None, hatc=(0, 0, 0), scarf=None, collar=(.92, .92, .95), brow=(.12, .08, .06))
CH.LOOKS['raka'] = dict(skin=(.82, .62, .46), hair=(.08, .06, .05), hairstyle='spiky', top=(.88, .56, .16), band=None, band2=None,
                        hat=None, hatc=(0, 0, 0), scarf=None, collar=None, brow=(.08, .06, .05))


def txt_left(c, s, size, x, y, fill=(240, 240, 240), a=1.):
    tx = text_rgba(s, size, fill=fill)
    return put_rgba(c, tx, x + tx.shape[1] / 2 - 10, y, a), tx.shape[1] - 20


def phone_ui(c, x, y, w, h, t, msgs, k=1., header=True):
    """clean messenger screen inside a phone body: header (avatar, group name, members), messages with proper spacing"""
    m = mk(rrect, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 64 * w / 640)
    c = shadow(c, m, 26, 40, 30, .6 * k); c = fill(c, m, (.05, .05, .06), k)
    p = 20 * w / 640
    L, T, R_, B = x - w / 2 + p, y - h / 2 + p, x + w / 2 - p, y + h / 2 - p
    s = mk(rrect, L, T, R_, B, 48 * w / 640); c = fill(c, s, (.10, .11, .13), k)
    sc = w / 640
    if header:
        hb = mk(rect, L, T, R_, T + 150 * sc) * s; c = fill(c, hb, (.15, .16, .19), k)
        c = fill(c, mk(ell, L + 80 * sc, T + 92 * sc, 34 * sc, 34 * sc), (.30, .62, .95), k)
        c = put_c(c, text_rgba('AS', int(26 * sc), fill=(255, 255, 255)), L + 80 * sc, T + 92 * sc, k)
        c, _ = txt_left(c, 'Grup Kolektor', int(32 * sc), L + 132 * sc, T + 76 * sc, (245, 245, 245), k)
        c, _ = txt_left(c, '5 anggota', int(22 * sc), L + 132 * sc, T + 112 * sc, (160, 168, 178), k)
    yy = T + 190 * sc
    for msg in msgs:
        kind, at, mine = msg[0], msg[1], msg[2]
        if t < at: continue
        pp = eo3(prog(t, at, at + .22)); dy = 30 * (1 - pp) * sc
        if kind == 'img':
            bw_, bh_ = 270 * sc, 370 * sc
            bx = R_ - 30 * sc - bw_ / 2 if mine else L + 100 * sc + bw_ / 2
            bm = mk(rrect, bx - bw_ / 2, yy + dy, bx + bw_ / 2, yy + dy + bh_, 24 * sc)
            c = fill(c, bm, (.16, .42, .34) if mine else (.22, .23, .27), k * pp)
            c, _ = card3d(c, msg[3], bx, yy + dy + bh_ / 2, bh_ - 36 * sc, 0, 0, 0, shadow=0, thick=0, alpha=k * pp)
            yy += bh_ + 26 * sc
        else:
            name = msg[4] if len(msg) > 4 else None
            if name and not mine:
                c, _ = txt_left(c, name, int(22 * sc), L + 100 * sc, yy + 10 * sc + dy, (240, 160, 110), k * pp); yy += 34 * sc
            txs = [text_rgba(ln_, int(30 * sc), fill=(245, 245, 245)) for ln_ in msg[3].split('\n')]
            tw = max(x_.shape[1] for x_ in txs) - 20; lh = 40 * sc
            bw_ = tw + 44 * sc; bh_ = 66 * sc + lh * (len(txs) - 1)
            bx0 = (R_ - 30 * sc - bw_) if mine else (L + 100 * sc)
            if not mine: c = fill(c, mk(ell, L + 52 * sc, yy + 33 * sc + dy, 26 * sc, 26 * sc), msg[5] if len(msg) > 5 else (.95, .55, .35), k * pp)
            bm = mk(rrect, bx0, yy + dy, bx0 + bw_, yy + dy + bh_, 22 * sc)
            c = fill(c, bm, (.16, .42, .34) if mine else (.22, .23, .27), k * pp)
            for li, tx in enumerate(txs):
                c = put_rgba(c, tx, bx0 + 22 * sc + (tx.shape[1] - 20) / 2, yy + dy + 33 * sc + li * lh, k * pp)
            yy += bh_ + 20 * sc
    return c, (L, T, R_, B)


def notif_banner(c, x, y, w, k, sc=1.):
    """clean lock-screen notification: icon | group name + time on one line, sender: message on two lines below"""
    bh = 190 * sc
    bm = mk(rrect, x - w / 2, y, x + w / 2, y + bh, 30 * sc)
    c = shadow(c, bm, 10, 14, 12, .4 * k); c = fill(c, bm, (.22, .24, .28), .97 * k)
    c = fill(c, mk(rrect, x - w / 2 + 24 * sc, y + 28 * sc, x - w / 2 + 88 * sc, y + 92 * sc, 16 * sc), (.30, .62, .95), k)
    c = put_c(c, text_rgba('AS', int(22 * sc), fill=(255, 255, 255)), x - w / 2 + 56 * sc, y + 60 * sc, k)
    lx = x - w / 2 + 110 * sc
    c, _ = txt_left(c, 'Grup Kolektor', int(26 * sc), lx, y + 46 * sc, (245, 245, 245), k)
    tx = text_rgba('sekarang', int(20 * sc), fill=(170, 176, 186)); c = put_rgba(c, tx, x + w / 2 - 24 * sc - tx.shape[1] / 2 + 10, y + 46 * sc, k)
    c, _ = txt_left(c, 'Raka: Kalau aku sih, lebih pengen', int(26 * sc), lx, y + 100 * sc, (225, 228, 232), k)
    c, _ = txt_left(c, 'yang satunya...', int(26 * sc), lx, y + 140 * sc, (225, 228, 232), k)
    return c


def hand_hold(c, x, y, w, h, side=-1, look='me', k=1.):
    """a cartoon hand gripping the phone edge from below: palm behind, fingers over the far edge, thumb on the near edge"""
    L_ = CH.LOOKS[look]; skin = np.asarray(L_['skin'], np.float32)
    R = CH.Rig(0, 0, W, H)
    ex = x + side * w / 2
    # sleeve from bottom corner
    sl = R.line(ex - side * 40, y + h * .32, ex + side * 160, H + 200, 200); R.paint(sl, L_['top'])
    cuff = R.line(ex - side * 30, y + h * .30, ex + side * 10, y + h * .40, 210); R.paint(cuff, np.asarray(L_['top']) * .8, ow=6)
    palm = R.ell(ex, y + h * .22, 70, 120, -side * 10); R.paint(palm, skin, ow=7)
    for j in range(3):
        R.paint(R.ell(x - side * (w / 2 - 6), y + h * (.05 + .1 * j), 34, 22), skin * .97, ow=6)
    R.paint(R.ell(ex + side * 6, y - h * .06, 26, 60, side * 25), skin, ow=6)
    return R.comp(c, k, .3)


def thumb_tap(c, tx_, ty_, look='me', k=1.):
    L_ = CH.LOOKS[look]; skin = np.asarray(L_['skin'], np.float32)
    R = CH.Rig(0, 0, W, H)
    R.paint(R.line(tx_ + 60, ty_ + 60, tx_ + 380, H + 200, 190), L_['top'])
    R.paint(R.line(tx_ + 20, ty_ + 20, tx_ + 160, ty_ + 260, 96), skin, ow=7)
    R.paint(R.ell(tx_, ty_, 44, 56, -35), skin, ow=7)
    R.flat(R.ell(tx_ - 8, ty_ - 18, 22, 16, -35), np.array([1., .9, .86], np.float32), .6)
    return R.comp(c, k, .3)


def _bedroom(warm=1.):
    c = np.zeros((H, W, 3), np.float32) + np.array([.10, .11, .18], np.float32)
    c = c * (.85 + .3 * noise(H, W, 100, 61)[..., None])
    c = fill(c, mk(rect, 640, 260, 1000, 760), (.07, .10, .22))
    c = fill(c, mk(rect, 812, 260, 828, 760), (.03, .03, .05)); c = fill(c, mk(rect, 640, 502, 1000, 518), (.03, .03, .05))
    for i, (x, col) in enumerate(((140, (.8, .3, .3)), (300, (.3, .5, .85)))):
        c = fill(c, mk(rect, x - 70, 330, x + 70, 520), (.85, .82, .75)); c = fill(c, mk(rect, x - 60, 340, x + 60, 510), col)
    c = screen(c, np.exp(-((gx - 120) ** 2 + (gy - 1100) ** 2) / 520 ** 2)[..., None] * np.array([1., .7, .4], np.float32) * .35 * warm)
    c = fill(c, mk(rect, 0, 1350, W, H), (.18, .12, .08))
    return np.clip(c, 0, 1)


CHAT_PRE = [('txt', -1, False, 'siapa yang udah buka\nAura Seeker?', 'Dimas', (.45, .75, .40))]


def S_chat(t, dur=2.3):
    """'Tangan gemeteran, langsung pamer ke grup.' - (a) you, eyes wide, the card trembling in your hands;
    (b) your phone: the photo goes into the group chat with 'LIAT INI GUYS!!'"""
    if t < 1.0:
        c = cache('bed33d', _bedroom_day).copy()
        jx, jy = 5 * math.sin(t * 61), 4 * math.cos(t * 53)
        hx, hy = CX + jx, 1260 + jy
        c, _ = CH.draw(c, CX, 760, 1.25, 'me', 'front', 'wow', 'hold', hold=(hx, hy), light=(-.6, -.7), rimc=(.5, .8, 1.), rimk=.55)
        c, _ = acard(c, P['wake'], hx, hy - 90, 520, 0, .08, .03 * math.sin(t * 40), t=t, col=C_WAKE, k=.9, seed=171, size=.9, shadow=.4)
        for sd in (-1, 1):   # thumbs over the card edges
            c = fill(c, mk(ell, hx + sd * 175, hy - 40, 26, 40), CH.LOOKS['me']['skin'])
        c = sparks(c, t, hx, hy - 90, 500, 600, C_WAKE, .7, n=30, seed=172, speed=200)
        c = cam(c, lerp(1.0, 1.06, prog(t, 0, 1.0)), 0, 60)
    else:
        u = t - 1.0
        c = cv2.GaussianBlur(cache('bed33d', _bedroom_day), (0, 0), 14) * .85
        jx = 3 * math.sin(t * 47); px, py, pw, ph = CX + jx, 930, 700, 1220
        msgs = CHAT_PRE + [('img', 1.2, True, P['wake']), ('txt', 1.6, True, 'LIAT INI GUYS!!')]
        c, box = phone_ui(c, px, py, pw, ph, t, msgs)
        c = hand_hold(c, px, py + 200, pw, ph, side=-1)
        tap = prog(t, 1.05, 1.25) * (1 - prog(t, 1.25, 1.5)) + prog(t, 1.45, 1.6) * (1 - prog(t, 1.6, 1.8))
        c = thumb_tap(c, px + 180 + 30 * (1 - tap), py + 470 + 40 * (1 - tap))
        if 1.2 < t < 1.5: c = flash(c, px + 120, py + 100, 1 - prog(t, 1.2, 1.5), 200, 260, .2)
        c = cam(c, lerp(1.04, 1.0, eio(prog(u, 0, 1.3))), 0, 0)
    return fin(c, t, FOOT['chat'])


def S_reply(t, dur=3.65):
    """'Terus satu temen bales' - (a) Raka in his room, phone light on his face, smirks and types;
    (b) your lock screen: his notification drops in, you tap it, the chat opens on his reply"""
    if t < 1.25:
        c = cache('bed33r', lambda: _bedroom_day(.8, wall=(.62, .76, .70), flip=True, seed=3))
        c, info = CH.draw(c, CX - 40, 780, 1.25, 'raka', 'front', 'smile', 'phone', gaze=(.8, .6), arm_t=1., light=(.6, -.4), rimc=(.6, .85, 1.), rimk=.6)
        ph_x, ph_y = info.get('phone', (CX + 300, 900))
        c = fill(c, mk(rrect, ph_x - 70, ph_y - 120, ph_x + 70, ph_y + 120, 18), (.05, .05, .06))
        c = fill(c, mk(rrect, ph_x - 60, ph_y - 108, ph_x + 60, ph_y + 108, 14), (.35, .55, .75))
        c = screen(c, np.exp(-((gx - ph_x) ** 2 + (gy - ph_y) ** 2) / 260 ** 2)[..., None] * np.array([.3, .5, .8], np.float32) * .5)
        if .3 < t < 1.2:
            bx_, by_ = ph_x - 250, ph_y - 40
            bm_ = mk(rrect, bx_ - 80, by_ - 34, bx_ + 80, by_ + 34, 34)
            c = shadow(c, bm_, 6, 8, 8, .4); c = fill(c, bm_, (.95, .96, .98), .95)
            for i in range(3):
                b = .5 + .5 * math.sin(t * 9 - i * 1.1)
                c = fill(c, mk(ell, bx_ - 40 + i * 40, by_ - 6 * b, 11, 11), (.35, .38, .45), .5 + .5 * b)
        c = cam(c, lerp(1.0, 1.06, prog(t, 0, 1.25)), 0, 0)
    else:
        u = t - 1.25
        bg = cv2.GaussianBlur(cache('bed33d', _bedroom_day), (0, 0), 14) * .85
        px, py, pw, ph = CX, 930, 700, 1220
        open_ = eio(prog(t, 1.95, 2.15))
        if open_ < 1:
            a = bg.copy()
            m = mk(rrect, px - pw / 2, py - ph / 2, px + pw / 2, py + ph / 2, 64)
            a = shadow(a, m, 26, 40, 30, .6); a = fill(a, m, (.05, .05, .06))
            s_ = mk(rrect, px - pw / 2 + 20, py - ph / 2 + 20, px + pw / 2 - 20, py + ph / 2 - 20, 48)
            wp = np.dstack([np.full((H, W), .05, np.float32), np.full((H, W), .10, np.float32), np.full((H, W), .17, np.float32)]) + np.exp(-((gx - CX) ** 2 + (gy - 1250) ** 2) / 380 ** 2)[..., None] * np.array([.1, .45, .55], np.float32)
            a = a * (1 - s_[..., None]) + wp * s_[..., None]
            a = put_c(a, text_rgba('13:20', 160, fill=(235, 240, 245)), px, py - ph / 2 + 230)
            a = put_c(a, text_rgba('SENIN, 21 DESEMBER', 26, fill=(200, 210, 220), track=3), px, py - ph / 2 + 120)
            bn = eo3(prog(t, 1.3, 1.55))
            if bn > 0: a = notif_banner(a, px, py - ph / 2 + lerp(250, 360, bn), pw - 80, bn)
            a = hand_hold(a, px, py + 200, pw, ph, side=-1)
            tap = prog(t, 1.75, 1.92) * (1 - prog(t, 1.92, 2.1))
            a = thumb_tap(a, px + 40 + 60 * (1 - tap), py - ph / 2 + 470 + 80 * (1 - tap))
        if open_ > 0:
            b = bg.copy()
            msgs = CHAT_PRE + [('img', 0, True, P['wake']), ('txt', 0, True, 'LIAT INI GUYS!!'),
                               ('txt', 2.05, False, 'Kalau aku sih, lebih pengen', 'Raka'), ('txt', 2.2, False, 'yang satunya...', None)]
            b, box = phone_ui(b, px, py, pw, ph, t, msgs)
            b = hand_hold(b, px, py + 200, pw, ph, side=-1)
            z = lerp(1.0, 1.07, eio(prog(t, 2.4, 3.6)))
            b = cam(b, z, 0, 0)
            a = b if open_ >= 1 else a * (1 - open_) + b * open_
        c = a
    return fin(c, t, FOOT['chat'])



# ---------- v3b: shot 16 luxury, shot 18 ink, shot 19 charge ----------
def _bokeh(t, col, n=26, seed=7, k=1.):
    h4, w4 = H // 4, W // 4
    m = np.zeros((h4, w4, 3), np.float32); rg = np.random.default_rng(seed)
    for i in range(n):
        x = (rg.uniform(0, w4) + t * rg.uniform(-6, 6)) % w4; y = (rg.uniform(0, h4) - t * rg.uniform(2, 9)) % h4
        r = rg.uniform(6, 28); a = rg.uniform(.15, .5) * (.7 + .3 * math.sin(t * 2 + i))
        cv2.circle(m, (int(x), int(y)), int(r), tuple(float(v) * a for v in col), -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.5)
    return cv2.resize(m, (W, H)) * k


def S_gold_only(t, dur=2.75):
    """luxury reveal: dark velvet showroom, two key lights clack on, the gold card turns slowly on a black mirror plinth"""
    base = cache('velvet33', lambda: (np.dstack([np.full((H, W), .05), np.full((H, W), .03), np.full((H, W), .02)]) +
                                       noise(H, W, 6, 3)[..., None] * np.array([.03, .02, .01])).astype(np.float32))
    c = base.copy()
    L1 = eo3(prog(t, .12, .3)); L2 = eo3(prog(t, .38, .56))
    # warm back glow + gold bokeh
    c = screen(c, np.exp(-((gx - CX) ** 2 / 520 ** 2 + (gy - 820) ** 2 / 700 ** 2))[..., None] * np.array([.45, .3, .08], np.float32) * (.25 + .75 * L2))
    c = screen(c, _bokeh(t, (1., .78, .35), k=.6 * (.3 + .7 * L2)))
    # key light cones from top-left and top-right
    for sx, L in ((140, L1), (940, L2)):
        cone = cache(f'cone33_{sx}', lambda sx=sx: cv2.GaussianBlur(mk(poly, [(sx - 40, 0), (sx + 40, 0), (CX + 330, 1400), (CX - 330, 1400)]), (0, 0), 40))
        c = screen(c, cone[..., None] * np.array([1., .85, .55], np.float32) * .2 * L)
    # black mirror plinth
    fy = 1395
    c = fill(c, mk(ell, CX, fy, 420, 60), (.015, .012, .01))
    c = screen(c, np.exp(-((gx - CX) ** 2 / 400 ** 2 + (gy - fy) ** 2 / 30 ** 2))[..., None] * np.array([.6, .45, .15], np.float32) * L1)
    # the card: slow premium turntable
    yaw = lerp(-.42, .3, eio(prog(t, 0, dur))); y = 870 - 12 * math.sin(t * 1.6)
    k = .25 + .75 * max(L1, L2)
    c, q = acard(c, P['gold'], CX, y, 1000, yaw, .02, 0, t=t, col=C_GOLD, k=.55 * k, seed=55, size=.9,
                 sweep=lerp(-.3, 1.3, prog(t, .6, 1.9)), shadow=.6, glow=(.6, .45, .1))
    # mirror reflection on the plinth
    hh = 360; ref = c[fy - hh:fy][::-1].copy()
    fade = np.linspace(.42, 0, hh, dtype=np.float32)[:, None, None]
    c[fy:fy + hh] = c[fy:fy + hh] * (1 - fade * .6) + cv2.GaussianBlur(ref, (0, 0), 4) * fade
    # slow falling gold dust
    c = motes(c, t, seed=57, n=90, k=.9 * k, drift=(6, 40), size=(1.5, 4.5), col=(1., .82, .4))
    c = c * np.array([1.04, 1., .9], np.float32)
    c = cam(c, lerp(1.0, 1.07, eio(prog(t, 0, dur))), lerp(-18, 18, eio(prog(t, 0, dur))), 0)
    return fin(c, t, FOOT['gold'])


def _ink_slash(seed, w=1400, h=260):
    rg = np.random.default_rng(seed)
    m = np.zeros((h, w), np.float32)
    for i in range(10):
        yy = h / 2 + rg.normal(0, h * .18); th = int(rg.uniform(8, 50))
        cv2.line(m, (int(rg.uniform(0, 80)), int(yy)), (int(w - rg.uniform(0, 160)), int(yy + rg.normal(0, 20))), 1., th, cv2.LINE_AA)
    nz = noise(h, w, 18, seed)
    m = (cv2.GaussianBlur(m, (0, 0), 3) * (.6 + nz) > .55).astype(np.float32)
    return m


def S_wake_name(t, dur=2.4):
    """Hokuto no Ken page: ink slashes on paper, the card lands in black & white, colour floods out from the centre on the name"""
    c = np.ones((H, W, 3), np.float32) * np.array([.94, .92, .87], np.float32)
    # radial screen-tone dots
    ht = cache('ht33', lambda: (lambda d: ((np.sin(gx * .35) * np.sin(gy * .35)) > (1 - 2 * np.clip(d, 0, 1))).astype(np.float32) * .5)(np.hypot(gx - CX, gy - 880) / 1100))
    c = c * (1 - ht[..., None] * .55)
    ml = shuchusen(t, CX, 880, 200, 19)
    c = c * (1 - ml[..., None] * .85)
    # two ink slashes sweep across
    for j, (at, ang, yy) in enumerate(((.0, -18, 560), (.12, 14, 1260))):
        p = eo3(prog(t, at, at + .22))
        if p <= 0: continue
        sl = cache(f'slash33_{j}', lambda j=j: _ink_slash(30 + j))
        hs, ws = sl.shape
        M = cv2.getRotationMatrix2D((ws / 2, hs / 2), ang, 1.); M[0, 2] += CX - ws / 2; M[1, 2] += yy - hs / 2
        m = cv2.warpAffine(sl, M, (W, H))
        reveal = np.clip((gx - lerp(-200, W + 200, p) ) / -120, 0, 1) if j == 0 else np.clip((lerp(W + 200, -200, p) - gx) / -120, 0, 1)
        c = c * (1 - (m * reveal)[..., None] * .92)
    # colour flood on the name beat
    fl = eo3(prog(t, .85, 1.35))
    e = eo3(prog(t, .05, .32)); h = lerp(1350, 1000, e)
    yaw = lerp(.25, -.12, eio(prog(t, 0, dur)))
    wash = cache('wash33', lambda: np.dstack([np.clip(1.1 - gy / H * .5, 0, 1), .35 + .25 * gy / H, .3 + .5 * gy / H]).astype(np.float32))
    col = c * wash * .8
    col = screen(col, np.exp(-((gx - CX) ** 2 / 500 ** 2 + (gy - 870) ** 2 / 700 ** 2))[..., None] * C_WAKE * .35)
    col, q = acard(col, P['wake'], CX, 870, h, yaw, .03, 0, t=t, col=C_WAKE, k=1.1, seed=61, size=1.3, sweep=lerp(-.3, 1.3, prog(t, 1.1, 2.2)), shadow=.5)
    bw, _ = card3d(c.copy(), P['wake'], CX, 870, h, yaw, .03, 0, shadow=.6)
    g = bw.mean(2, keepdims=True); bw = np.clip((g - .5) * 1.6 + .5, 0, 1).repeat(3, 2)
    bw = c * 0 + bw
    if fl > 0:
        nz = cache('flood33', lambda: noise(H, W, 40, 9))
        rad = fl * 1500
        msk = np.clip((rad + (nz - .5) * 380 - np.hypot(gx - CX, gy - 870)) / 40, 0, 1)[..., None]
        out = bw * (1 - msk) + col * msk
    else:
        out = bw
    out = c * (out == out) * 0 + out
    out = mhit(out, t, .3, .6)
    out = band(out, t, 'TETSUO HARA', .9, 335, 62, sub='FIST OF THE NORTH STAR')
    out = cam(out, lerp(1.08, 1.0, eio(prog(t, 0, .6))) * lerp(1., 1.03, prog(t, .6, dur)), 0, 0, rot=lerp(5, -1.5, eio(prog(t, 0, dur))))
    return fin(out, t, FOOT['wake'])


_S_wake_punch_old = S_wake_punch


def S_wake_punch(t, dur=3.55):
    """charge-up: low angle, energy streams into the fist, debris lifts; hit: shockwave, colour split, camera snap"""
    hit = 2.2
    c = _S_wake_punch_old(t, dur)
    X, Y = CX, 900
    fx, fy = X - 1160 * .714 / 2 + 1160 * .714 * .42, Y - 1160 / 2 + 1160 * .62
    # energy streams converging on the fist before the hit
    if t < hit:
        ch = prog(t, .3, hit)
        rg = np.random.default_rng(91); m = Z()
        for i in range(70):
            a = rg.uniform(0, 2 * math.pi); sp = rg.uniform(.8, 1.6)
            ph = (t * sp + rg.uniform(0, 1)) % 1
            r1 = lerp(900, 60, ph ** 1.6); r0 = r1 + 90 + 160 * ph
            p0 = (int(fx + math.cos(a) * r0), int(fy + math.sin(a) * r0)); p1 = (int(fx + math.cos(a) * r1), int(fy + math.sin(a) * r1))
            cv2.line(m, p0, p1, float(.4 + .6 * ph), 3, cv2.LINE_AA)
        c = screen(c, cv2.GaussianBlur(m, (0, 0), 2.5)[..., None] * C_WAKE * 1.8 * ch)
        c = screen(c, m[..., None] * np.array([1., 1., 1.], np.float32) * .5 * ch)
        c = screen(c, np.exp(-((gx - fx) ** 2 + (gy - fy) ** 2) / (40 + 90 * ch) ** 2)[..., None] * np.array([1., .9, .7], np.float32) * ch)
    # floor debris lifts while it charges, blasts away on the hit
    c = rocks(c, t, CX, 1350, C_WAKE, eo3(prog(t, .5, hit)) * (1 - prog(t, hit + .6, dur)), n=14, seed=93, spread=620, rise=380)
    # chromatic split + shockwave ring on impact
    sp = 1 - prog(t, hit, hit + .25)
    if t >= hit and sp > 0:
        d = int(18 * sp)
        c = np.dstack([np.roll(c[..., 0], d, 1), c[..., 1], np.roll(c[..., 2], -d, 1)])
        rr = lerp(80, 1300, eo3(prog(t, hit, hit + .45)))
        ring = np.exp(-((np.hypot(gx - fx, gy - fy) - rr) ** 2) / 30 ** 2)
        c = screen(c, ring[..., None] * np.array([1., .85, .6], np.float32) * (1 - prog(t, hit, hit + .45)))
    rot = lerp(-4, 0, eio(prog(t, 0, hit))) + (3 * math.exp(-(t - hit) * 6) * math.cos((t - hit) * 30) if t >= hit else 0)
    c = cam(c, 1.02, 0, 0, rot=rot)
    return c



def _photo_pov(t):
    """POV: phone held up over the card on the bedsheet, camera app framing it; shutter tap at 1.12"""
    sc_ = cache('sheet33d', _sheet_day).copy()
    jx, jy = 4 * math.sin(t * 37), 3 * math.cos(t * 29)
    sc_, _ = acard(sc_, P['wake'], CX + 20, 900, 980, 0, .02, -.05, t=t, col=C_WAKE, k=.7, seed=173, size=.9, shadow=.5)
    world = cv2.GaussianBlur(sc_, (0, 0), 10) * .9
    px, py, pw, ph = CX + jx, 960 + jy, 640, 1120
    m = mk(rrect, px - pw / 2, py - ph / 2, px + pw / 2, py + ph / 2, 60)
    c = shadow(world, m, 26, 40, 30, .6); c = fill(c, m, (.05, .05, .06))
    s_ = mk(rrect, px - pw / 2 + 18, py - ph / 2 + 18, px + pw / 2 - 18, py + ph / 2 - 18, 44)
    # viewfinder: the same scene, sharp and slightly magnified, focus settling
    fz = 1 - prog(t, .78, 1.0)
    vf = cam(sc_, 1.12, -jx * 3, 60 - jy * 3)
    if fz > 0: vf = cv2.GaussianBlur(vf, (0, 0), .1 + 6 * fz)
    c = c * (1 - s_[..., None]) + vf * s_[..., None]
    # camera UI
    L, T, R_, B = px - pw / 2 + 18, py - ph / 2 + 18, px + pw / 2 - 18, py + ph / 2 - 18
    c = fill(c, mk(rect, L, T, R_, T + 110) * s_, (0, 0, 0), .55); c = fill(c, mk(rect, L, B - 200, R_, B) * s_, (0, 0, 0), .55)
    g = Z()
    for f in (1 / 3, 2 / 3):
        cv2.line(g, (int(L + (R_ - L) * f), int(T + 110)), (int(L + (R_ - L) * f), int(B - 200)), 1., 2)
        cv2.line(g, (int(L), int(T + 110 + (B - 310 - T) * f)), (int(R_), int(T + 110 + (B - 310 - T) * f)), 1., 2)
    c = screen(c, g[..., None] * .25)
    fk = eo3(prog(t, .8, .95)); bx_ = (CX + 20 - 330, 900 - 470, CX + 20 + 330, 900 + 470)
    if fk > 0:   # yellow focus box locks on the card
        s = lerp(1.15, 1., fk); cx_, cy_ = px, py - 40; hw, hh = 210 * s, 300 * s
        b = Z(); cv2.rectangle(b, (int(cx_ - hw), int(cy_ - hh)), (int(cx_ + hw), int(cy_ + hh)), 1., 4)
        c = c * (1 - b[..., None]) + b[..., None] * np.array([1., .85, .2], np.float32)
    c = put_c(c, text_rgba('FOTO', 26, fill=(255, 210, 60), track=3), px, B - 165)
    c = fill(c, mk(ell, px, B - 85, 52, 52), (1., 1., 1.))
    press = prog(t, 1.02, 1.12) * (1 - prog(t, 1.12, 1.25))
    c = fill(c, mk(ell, px, B - 85, 42 - 6 * press, 42 - 6 * press), (.85, .85, .85) if press > 0 else (1., 1., 1.))
    c = fill(c, mk(rrect, L + 40, B - 120, L + 110, B - 50, 12), (.3, .3, .32))
    fl = (1 - prog(t, 1.12, 1.24)) * .55
    if t >= 1.12 and fl > 0: c = c * (1 - s_[..., None] * fl) + s_[..., None] * fl
    c = hand_hold(c, px, py + 200, pw, ph, side=-1)
    c = thumb_tap(c, px + 30 + 40 * (1 - press), B - 75 + 60 * (1 - press))
    return cam(c, lerp(1.06, 1.0, eio(prog(t, .7, 1.4))), 0, 0)


def S_chat(t, dur=2.3):
    """'Tangan gemeteran, langsung pamer ke grup.' - (a) you, eyes wide, the card trembling; (b) you photograph it;
    (c) the photo lands in the group chat with 'LIAT INI GUYS!!'"""
    if t < .7:
        c = cache('bed33d', _bedroom_day).copy()
        jx, jy = 5 * math.sin(t * 61), 4 * math.cos(t * 53)
        hx, hy = CX + jx, 1260 + jy
        c, _ = CH.draw(c, CX, 760, 1.25, 'me', 'front', 'wow', 'hold', hold=(hx, hy), light=(-.6, -.7), rimc=(.5, .8, 1.), rimk=.55)
        c, _ = acard(c, P['wake'], hx, hy - 90, 520, 0, .08, .03 * math.sin(t * 40), t=t, col=C_WAKE, k=.9, seed=171, size=.9, shadow=.4)
        for sd in (-1, 1):
            c = fill(c, mk(ell, hx + sd * 175, hy - 40, 26, 40), CH.LOOKS['me']['skin'])
        c = sparks(c, t, hx, hy - 90, 500, 600, C_WAKE, .7, n=30, seed=172, speed=200)
        c = cam(c, lerp(1.0, 1.05, prog(t, 0, .7)), 0, 60)
    elif t < 1.38:
        c = _photo_pov(t)
    else:
        c = cv2.GaussianBlur(cache('bed33d', _bedroom_day), (0, 0), 14) * .85
        jx = 3 * math.sin(t * 47); px, py, pw, ph = CX + jx, 930, 700, 1220
        msgs = CHAT_PRE + [('img', 1.62, True, P['wake']), ('txt', 1.95, True, 'LIAT INI GUYS!!')]
        c, box = phone_ui(c, px, py, pw, ph, t, msgs)
        c = hand_hold(c, px, py + 200, pw, ph, side=-1)
        tap = prog(t, 1.45, 1.58) * (1 - prog(t, 1.58, 1.72))
        c = thumb_tap(c, px + 250 + 30 * (1 - tap), py + 520 + 40 * (1 - tap))
        c = cam(c, lerp(1.04, 1.0, eio(prog(t, 1.38, 2.3))), 0, 0)
    return fin(c, t, FOOT['chat'])



def _bedroom_day(warm=1., wall=(.80, .74, .64), flip=False, seed=0):
    """detailed daytime room: window + curtains + sky, card-binder shelf, posters, desk + lamp, plant, wooden floor, rug"""
    rg = np.random.default_rng(seed)
    c = np.zeros((H, W, 3), np.float32) + np.array(wall, np.float32)
    c = c * (.93 + .1 * noise(H, W, 100, 61 + seed)[..., None])
    c = fill(c, mk(rect, 0, 1330, W, 1350), np.array(wall) * .75)   # skirting
    # wooden floor planks
    fl = np.zeros((H, W, 3), np.float32) + np.array([.58, .40, .25], np.float32)
    fl = fl * (.9 + .15 * noise(H, W, 18, 70 + seed)[..., None])
    for k in range(9):
        cv2.line(fl, (int(-400 + k * 220), H), (int(CX + (k - 4) * 40), 1350), (.42, .28, .17), 3, cv2.LINE_AA)
    fm = mk(rect, 0, 1350, W, H); c = c * (1 - fm[..., None]) + fl * fm[..., None]
    c = fill(c, mk(ell, CX, 1700, 520, 150), (.75, .35, .30), .9); c = fill(c, mk(ell, CX, 1700, 440, 115), (.88, .78, .62), .9)
    # window + curtains (right)
    sky = np.dstack([.55 + .25 * gy / H, .78 + .12 * gy / H, np.full((H, W), .98)]).astype(np.float32)
    win = mk(rect, 640, 260, 1000, 760)
    c = c * (1 - win[..., None]) + sky * win[..., None]
    for cx_, cy_, r in ((760, 420, 70), (900, 380, 50)):
        c = screen(c, np.exp(-((gx - cx_) ** 2 / (r * 2) ** 2 + (gy - cy_) ** 2 / r ** 2))[..., None] * win[..., None] * .5)
    c = fill(c, mk(ell, 700, 700, 160, 60), (.45, .65, .45), 1.) if False else c
    for r_ in ((640, 260, 1000, 274), (640, 746, 1000, 760), (812, 260, 828, 760), (640, 502, 1000, 518), (640, 260, 654, 760), (986, 260, 1000, 760)):
        c = fill(c, mk(rect, *r_), (.97, .96, .93))
    c = fill(c, mk(rect, 600, 228, 1040, 242), (.35, .25, .18))
    for x0, x1 in ((590, 680), (960, 1050)):
        cm = mk(poly, [(x0, 236), (x1, 236), (x1 + 20, 900), (x0 - 20, 900)])
        c = shadow(c, cm, 8, 0, 14, .25); c = fill(c, cm, (.85, .45, .35))
        for k in range(4):
            c = fill(c, mk(rect, x0 + 12 + k * 22, 240, x0 + 18 + k * 22, 900), (.7, .35, .28), .6)
    beam = cv2.GaussianBlur(mk(poly, [(640, 260), (1000, 260), (760, 1920), (200, 1920)]), (0, 0), 40)
    # desk + lamp + mug under the window
    c = shadow(c, mk(rect, 640, 1000, 1080, 1030), 0, 16, 14, .35)
    c = fill(c, mk(rect, 640, 1000, 1080, 1030), (.45, .30, .20)); c = fill(c, mk(rect, 660, 1030, 690, 1350), (.38, .25, .16)); c = fill(c, mk(rect, 1030, 1030, 1060, 1350), (.38, .25, .16))
    c = fill(c, mk(rect, 700, 900, 720, 1000), (.2, .2, .22)); c = fill(c, mk(poly, [(660, 900), (760, 900), (735, 850), (685, 850)]), (.95, .75, .3))
    c = fill(c, mk(rrect, 900, 940, 950, 1000, 8), (.95, .95, .95)); c = fill(c, mk(rect, 760, 960, 880, 1000), (.3, .4, .7))
    for k in range(3): c = fill(c, mk(rect, 765, 960 - k * 14, 875 - k * 10, 972 - k * 14), ((.8, .3, .3), (.95, .8, .3), (.3, .6, .4))[k])
    # plant (front right corner)
    c = fill(c, mk(poly, [(940, 1640), (1060, 1640), (1040, 1800), (960, 1800)]), (.75, .45, .3))
    for k in range(9):
        a = -2.4 + k * .2; L = rg.uniform(160, 260)
        lm = mk(ell, 1000 + math.cos(a) * L * .5, 1640 + math.sin(a) * L * .5, L * .5, 26, math.degrees(a))
        c = fill(c, lm, (.25 + .1 * (k % 2), .55, .3))
    # shelf with card binders + plush (left)
    c = shadow(c, mk(rect, 20, 600, 420, 620), 0, 14, 12, .3)
    c = fill(c, mk(rect, 20, 600, 420, 620), (.45, .30, .20)); c = fill(c, mk(rect, 20, 860, 420, 880), (.45, .30, .20))
    xx = 40
    for k in range(8):
        w_ = int(rg.uniform(32, 46)); h_ = int(rg.uniform(170, 220)); col = rg.choice([(.2, .3, .6), (.7, .2, .2), (.15, .15, .17), (.9, .7, .2), (.25, .5, .35)])
        c = fill(c, mk(rect, xx, 860 - h_, xx + w_, 860), col); c = fill(c, mk(rect, xx + 6, 860 - h_ + 30, xx + w_ - 6, 860 - h_ + 50), (.95, .93, .88), .8)
        xx += w_ + 4
    c = fill(c, mk(ell, 330, 560, 44, 40), (.9, .3, .3)); c = fill(c, mk(rect, 286, 556, 374, 566), (.1, .1, .1)); c = fill(c, mk(ell, 330, 600, 44, 4), (.0, .0, .0), .0)
    c = fill(c, mk(ell, 330, 561, 14, 14), (.97, .97, .97))
    c = fill(c, mk(ell, 220, 552, 50, 48), (.95, .85, .4))
    # posters + clock (left wall)
    for x, col in ((90, (.85, .3, .3)), (240, (.25, .5, .85)), (380, (.95, .75, .3))):
        pm = mk(rect, x - 60, 260, x + 60, 430)
        c = shadow(c, pm, 6, 8, 8, .25); c = fill(c, pm, (.97, .96, .93)); c = fill(c, mk(rect, x - 50, 270, x + 50, 420), col)
        c = fill(c, mk(ell, x, 330, 28, 34), (1., 1., 1.), .35)
    c = fill(c, mk(ell, 520, 180, 42, 42), (.97, .97, .97)); c = fill(c, mk(rect, 518, 150, 523, 182), (.1, .1, .1)); c = fill(c, mk(rect, 520, 178, 540, 183), (.1, .1, .1))
    c = screen(c, beam[..., None] * np.array([1., .9, .7], np.float32) * .2 * warm)
    c = c * (.95 + .05 * noise(H, W, 30, 62)[..., None])
    if flip: c = c[:, ::-1].copy()
    return np.clip(c, 0, 1)


def _sheet_day():
    n = noise(H, W, 140, 21); n2 = noise(H, W, 40, 22)
    folds = np.sin((gx * .6 + gy * .9) / 70 + n * 6) * .5 + .5
    v = .72 + .12 * folds + .05 * n2
    c = np.dstack([v * .98, v * .96, v * .92]).astype(np.float32)
    return screen(c, np.exp(-((gx - 900) ** 2 + (gy - 200) ** 2) / 900 ** 2)[..., None] * np.array([.25, .2, .1], np.float32))



def _days_room(day):
    """static room layer under the window, lit for day (1) or night (0)"""
    c = np.zeros((H, W, 3), np.float32) + (np.array([.78, .72, .62], np.float32) if day else np.array([.16, .17, .26], np.float32))
    c = c * (.93 + .1 * noise(H, W, 100, 81)[..., None])
    wf = (.97, .96, .93) if day else (.35, .36, .45)
    for r_ in ((170, 240, 910, 262), (170, 888, 910, 910), (530, 240, 550, 910), (170, 240, 192, 910), (888, 240, 910, 910), (170, 565, 910, 585)):
        c = fill(c, mk(rect, *r_), wf)
    c = fill(c, mk(rect, 140, 905, 940, 935), (.85, .82, .76) if day else (.28, .28, .36))   # sill
    cur = (.85, .45, .35) if day else (.30, .18, .22)
    for x0, x1 in ((90, 190), (890, 990)):
        cm = mk(poly, [(x0, 210), (x1, 210), (x1 + 25, 1000), (x0 - 25, 1000)]); c = fill(c, cm, cur)
        for k in range(4): c = fill(c, mk(rect, x0 + 14 + k * 24, 214, x0 + 20 + k * 24, 1000), np.array(cur) * .8, .7)
    c = fill(c, mk(rect, 70, 196, 1010, 212), (.35, .25, .18) if day else (.12, .1, .1))
    wood = np.array([.55, .37, .23] if day else [.17, .13, .12], np.float32)
    c = fill(c, mk(rect, 0, 1260, W, 1300), wood * 1.15); c = fill(c, mk(rect, 0, 1300, W, H), wood * .8)
    dm = np.zeros((H, W, 3), np.float32) + wood
    dm = dm * (.9 + .15 * noise(H, W, 16, 83)[..., None]); m = mk(rect, 0, 1300, W, H)
    c = c * (1 - m[..., None]) + dm * .85 * m[..., None]
    # desk front: drawers, handles, dark knee space, floor + rug below
    df = wood * .95
    c = fill(c, mk(rect, 30, 1300, 1050, 1720), df)
    c = fill(c, mk(rect, 380, 1330, 700, 1720), wood * .35)
    for x0 in (60, 720):
        for k in range(3):
            y0 = 1330 + k * 128
            c = fill(c, mk(rect, x0, y0, x0 + 300, y0 + 114), wood * 1.08)
            c = fill(c, mk(rrect, x0 + 110, y0 + 50, x0 + 190, y0 + 64, 6), (.85, .8, .7) if day else (.3, .28, .28))
    c = fill(c, mk(rect, 0, 1720, W, H), np.array([.42, .30, .22] if day else [.10, .08, .09]))
    c = fill(c, mk(ell, CX, 1850, 560, 110), (.75, .35, .3) if day else (.22, .1, .1))
    # shelf + binders right wall, posters left
    c = fill(c, mk(rect, 960, 1080, W, 1096), wood)
    rg = np.random.default_rng(4); xx = 965
    for k in range(3):
        col = np.array(((.2, .3, .6), (.7, .2, .2), (.9, .7, .2))[k]) * (1 if day else .35)
        c = fill(c, mk(rect, xx, 920, xx + 34, 1080), col); xx += 38
    for x, col in ((40, (.85, .3, .3)),):
        c = fill(c, mk(rect, 0, 1000, 70, 1180), np.array(col) * (1 if day else .35))
    # books + binder on desk
    for k, col in enumerate(((.3, .4, .7), (.95, .8, .3), (.3, .6, .4))):
        c = fill(c, mk(rect, 760 + k * 6, 1250 - k * 22, 930 - k * 6, 1268 - k * 22), np.array(col) * (1 if day else .4))
    c = fill(c, mk(poly, [(120, 1262), (190, 1262), (180, 1180), (130, 1180)]), np.array((.75, .45, .3)) * (1 if day else .4))
    for k in range(7):
        a = -2.5 + k * .3; L = 140
        c = fill(c, mk(ell, 155 + math.cos(a) * L * .45, 1180 + math.sin(a) * L * .45, L * .45, 20, math.degrees(a)), np.array((.25 + .1 * (k % 2), .55, .3)) * (1 if day else .35))
    mc = np.array((.93, .93, .95) if day else (.33, .33, .38), np.float32)
    mug = mk(rrect, 845, 1170, 905, 1250, 10)
    c = shadow(c, mug, 8, 6, 8, .35)
    c = fill(c, mk(ell, 908, 1208, 20, 24), mc * .9); c = fill(c, mk(ell, 908, 1208, 10, 14), np.array([.78, .72, .62] if day else [.16, .17, .26]) * .9)
    shade = np.clip(1.15 - np.abs(gx - 862) / 70, .6, 1.15)[..., None] * mug[..., None]
    c = c * (1 - mug[..., None]) + mc * shade
    c = fill(c, mk(rect, 845, 1200, 905, 1214), (.85, .3, .3) if day else (.3, .12, .12))
    c = fill(c, mk(ell, 875, 1172, 30, 7), (.35, .2, .1)); c = fill(c, mk(ell, 868, 1170, 8, 2), (1., 1., 1.), .4)
    return np.clip(c * (.95 + .05 * noise(H, W, 30, 84)[..., None]), 0, 1)


def S_days(t, dur=2.05, night=False):
    """time-lapse in one room: moon -> sun -> moon over the window, the light swings, clock spins, calendar flips;
    the card on its stand stays the one thing you keep looking at"""
    per = 1.0
    ph = 0.0 if night else (t / per) % 1.0                         # 0 moon(midnight) .5 sun(noon)
    dl = float(np.clip(.5 - .5 * math.cos(2 * math.pi * ph), 0, 1)); dl = dl ** .8
    dusk = math.exp(-((dl - .35) ** 2) / .03)
    c = cache('dayR', lambda: _days_room(1)) * dl + cache('ngtR', lambda: _days_room(0)) * (1 - dl)
    # sky in the window panes
    top = np.array([.08, .1, .25]) * (1 - dl) + np.array([.35, .6, .95]) * dl
    bot = np.array([.15, .15, .3]) * (1 - dl) + np.array([.75, .88, 1.]) * dl + np.array([.6, .25, .0]) * dusk * .6
    v = np.clip((gy - 260) / 630, 0, 1)[..., None]
    sky = (top * (1 - v) + bot * v).astype(np.float32)
    win = cache('win33', lambda: np.clip(sum(mk(rect, *r) for r in ((192, 262, 530, 565), (550, 262, 888, 565), (192, 585, 530, 888), (550, 585, 888, 888))), 0, 1))
    st = cache('stars33', lambda: (noise(H, W, 2, 85) > .82).astype(np.float32) * .8)
    sky = screen(sky, st[..., None] * (1 - dl) * .8)
    # city skyline silhouette
    sk = cache('sky33l', lambda: (lambda m: m)(np.clip(sum(mk(rect, 180 + i * 70, 888 - h_, 240 + i * 70, 888) for i, h_ in enumerate((120, 200, 90, 160, 230, 110, 180, 140, 210, 100))), 0, 1)))
    sky = sky * (1 - sk[..., None]) + sk[..., None] * (np.array([.1, .1, .16]) * (1 - dl) + np.array([.45, .55, .7]) * dl)
    lw = cache('lwin33', lambda: (np.random.default_rng(6).random((H, W)) > .997).astype(np.float32))
    lw = cv2.dilate(lw, np.ones((7, 5), np.uint8)) * sk if 'lwd' not in globals() else globals()['lwd']
    globals()['lwd'] = lw
    sky = screen(sky, lw[..., None] * np.array([1., .85, .45]) * (1 - dl))
    # sun / moon on an arc across the window
    isun = .25 < ph < .75
    a = math.pi * (((ph - .25) % .5) / .5)   # body rises at left, peaks at the top, sets at right
    bx, by = 540 - 380 * math.cos(a), 900 - 560 * math.sin(a)
    if isun:
        sky = screen(sky, np.exp(-((gx - bx) ** 2 + (gy - by) ** 2) / 160 ** 2)[..., None] * np.array([1., .85, .5], np.float32) * .7)
        sky = fill(sky, mk(ell, bx, by, 52, 52), (1., .95, .7))
    else:
        sky = screen(sky, np.exp(-((gx - bx) ** 2 + (gy - by) ** 2) / 110 ** 2)[..., None] * np.array([.6, .7, 1.], np.float32) * .35)
        sky = fill(sky, mk(ell, bx, by, 42, 42), (.95, .95, .9)); sky = fill(sky, mk(ell, bx + 16, by - 10, 36, 36), top)
    c = c * (1 - win[..., None]) + sky * win[..., None]
    # sunlight patch sliding across the desk + wall
    if dl > .05:
        sx = 540 + 600 * math.cos(a) * (1 if isun else 0)
        patch = cv2.GaussianBlur(mk(poly, [(sx - 300, 1000), (sx + 260, 1000), (sx + 420, 1420), (sx - 160, 1420)]), (0, 0), 30)
        c = screen(c, patch[..., None] * np.array([1., .85, .55], np.float32) * .25 * dl)
    # desk lamp: on at night
    ln = 1 - dl
    c = fill(c, mk(rect, 255, 1110, 270, 1262), (.15, .15, .17)); c = fill(c, mk(poly, [(210, 1110), (320, 1110), (295, 1050), (235, 1050)]), (.95, .75, .3) if ln > .5 else (.8, .65, .35))
    c = screen(c, np.exp(-((gx - 265) ** 2 / 260 ** 2 + (gy - 1200) ** 2 / 160 ** 2))[..., None] * np.array([1., .7, .35], np.float32) * .5 * ln)
    # wall clock spinning + calendar flipping
    cx_, cy_ = 1010, 420
    c = fill(c, mk(ell, cx_, cy_, 52, 52), (.97, .97, .95) if dl > .3 else (.6, .6, .62)); c = fill(c, mk(ell, cx_, cy_, 6, 6), (.1, .1, .1))
    m = Z(); ha = t / per * 2 * math.pi * 2; ma = ha * 12
    cv2.line(m, (cx_, cy_), (int(cx_ + 26 * math.sin(ha)), int(cy_ - 26 * math.cos(ha))), 1., 5, cv2.LINE_AA)
    cv2.line(m, (cx_, cy_), (int(cx_ + 40 * math.sin(ma)), int(cy_ - 40 * math.cos(ma))), 1., 3, cv2.LINE_AA)
    c = c * (1 - m[..., None] * .9)
    c = fill(c, mk(rect, 960, 600, 1060, 720), (.97, .96, .93) if dl > .3 else (.55, .55, .58)); c = fill(c, mk(rect, 960, 600, 1060, 628), (.85, .25, .25))
    day_n = 22 + int(t / per + .5)
    c = put_c(c, text_rgba(str(day_n), 52, fill=(30, 30, 30)), 1010, 672)
    if night:   # 02:14: the phone stands on the desk, the card photo glowing on its screen
        x, y, w, h = CX, 1010, 300, 560
        c = screen(c, np.exp(-((gx - x) ** 2 / 420 ** 2 + (gy - y) ** 2 / 520 ** 2))[..., None] * C_SAR * .3)
        c, sc, sm = __import__('v32_worlds').phone(c, x, y, w, h, 1., (.03, .05, .08))
        c, _ = card3d(c, P['sar'], x, y + 40, 360, 0, 0, 0, shadow=0, thick=0)
        c = put_c(c, text_rgba('02:14', 56, fill=(235, 240, 245)), x, y - h / 2 + 80)
        c = fill(c, mk(poly, [(x - 60, 1262), (x + 60, 1262), (x + 40, 1240), (x - 40, 1240)]), (.15, .15, .17))
        c = motes(c, t, seed=31, n=30, k=.3, col=(.6, .8, 1.))
        c = cam(c, lerp(1.22, 1.16, eio(prog(t, 0, dur))), 0, lerp(-60, -40, prog(t, 0, dur)))
        return fin(c, t, FOOT['end'])
    # card on a stand on the desk, the one constant
    c = fill(c, mk(poly, [(CX - 70, 1262), (CX + 70, 1262), (CX + 40, 1236), (CX - 40, 1236)]), (.2, .2, .22))
    c, q = acard(c, P['sar'], CX, 1000, 470, .06 * math.sin(t * .8), .03, 0, t=t, col=C_SAR, k=.6 + .5 * (1 - dl), seed=191, size=.9, shadow=.5)
    c = screen(c, np.exp(-((gx - CX) ** 2 / 300 ** 2 + (gy - 1260) ** 2 / 40 ** 2))[..., None] * C_SAR * .35 * (1 - dl))
    c = motes(c, t, seed=192, n=40, k=.35 * dl + .1, col=(1., .9, .7))
    c = cam(c, lerp(1.0, 1.06, eio(prog(t, 0, dur))), 0, lerp(0, 40, eio(prog(t, 0, dur))))
    return fin(c, t, FOOT['end'] if 'end' in FOOT else FOOT['set'])



def S_night(t, dur=1.25):
    return S_days(t, dur, night=True)


# ---------- v4: smooth aura flow, shot 12 mane+stare, shot 14 chase, shot 16 no flare, shot 31 bigger ring ----------
def aura(c, q, t, col, k=1., seed=1, size=1.):
    """same as before, but the flame noise scrolls with sub-pixel interpolation (integer quarter-res steps made it judder)"""
    if k <= 0: return c
    S = 4; w4, h4 = W // S, H // S
    tp = cache('atpl', _tpl)
    src = np.float32([[0, 0], [tp.shape[1], 0], [tp.shape[1], tp.shape[0]], [0, tp.shape[0]]])
    M = cv2.getPerspectiveTransform(src, (np.asarray(q, np.float32) / S).astype(np.float32))
    m = cv2.warpPerspective(tp, M, (w4, h4), flags=cv2.INTER_LINEAR)
    s = max(.4, size)
    g1 = cv2.GaussianBlur(m, (0, 0), 1.6 * s); g2 = cv2.GaussianBlur(m, (0, 0), 5 * s); g3 = cv2.GaussianBlur(m, (0, 0), 16 * s)
    nz = cache(f'an2{seed}', lambda: (noise(h4 * 2, w4, 10, seed + 40), noise(h4 * 2, w4, 6, seed + 77)))
    of = (t * 60 * (1 + .3 * s)) % h4; i0 = int(of); fr = of - i0
    nA = nz[0][i0:i0 + h4] * (1 - fr) + nz[0][i0 + 1:i0 + 1 + h4] * fr
    nB = nz[1][i0:i0 + h4] * (1 - fr) + nz[1][i0 + 1:i0 + 1 + h4] * fr
    yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
    mx = xx + (nB - .5) * 10 * s
    my = yy + nA * 22 * s
    fl = cv2.remap(g2 * 1.9, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    tongues = np.clip(fl * (.35 + 1.1 * nB) - m * 1.5, 0, 1.3)
    rim = np.clip(g1 * 2.4 - m * 1.9, 0, 1) * (.85 + .15 * math.sin(t * 9 + seed))
    a = tongues * .95 + rim * 1.05 + g3 * .38 * (1 - m)
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
    col = np.asarray(col, np.float32)
    hot = np.clip(a - .85, 0, 1)[..., None]
    return screen(c, (a[..., None] * col + hot * .75) * k)


def _mj(p): return p * p * p * (10 - 15 * p + 6 * p * p)   # minimum-jerk


def S_absol_stare(t, dur=2.0):
    """'Surai merah, tatapan tajam.' (a) the camera glides along the red mane while crimson wind streams through it;
    (b) a stepped crash-zoom locks onto the eye: three snaps, focus lines close in, a glint flashes in the pupil"""
    col = np.asarray(C_ABS, np.float32)
    ex, ey = .49, .31
    if t < .95:
        p = _mj(prog(t, 0, .95))
        fx, fy, fh = lerp(.25, .36, p), lerp(.37, .33, p), lerp(.46, .42, p)
    else:
        steps = [(.95, .42, .34), (1.18, .34, .29), (1.42, .29, .25)]
        fh = .42; fx, fy = .36, .33
        for at, a0, a1 in steps:
            q = _mj(prog(t, at, at + .14))
            if t >= at: fh = lerp(a0, a1, q); fx = lerp(fx, ex, q if at == .95 else 1); fy = lerp(fy, ey, q if at == .95 else 1)
        fh -= .015 * prog(t, 1.56, dur)
    c = _crop_macro(P['absol'], fx, fy, fh)
    c = cv2.addWeighted(c, 1.35, cv2.GaussianBlur(c, (0, 0), 2), -.35, 0)
    if t < 1.05:   # crimson wind streaming along the mane (right to left, slightly up)
        k = 1 - prog(t, .85, 1.05)
        rg = np.random.default_rng(121); m = Z()
        for i in range(46):
            y = rg.uniform(200, 1700); L = rg.uniform(160, 520); sp = rg.uniform(900, 1700)
            x = (rg.uniform(0, W + 600) - t * sp) % (W + 600) - 300
            cv2.line(m, (int(x), int(y)), (int(x + L), int(y + L * .18)), float(rg.uniform(.3, 1)), int(rg.integers(2, 6)), cv2.LINE_AA)
        c = screen(c, cv2.GaussianBlur(m, (0, 0), 2.5)[..., None] * col * .9 * k)
        c = motes(c, t, seed=122, n=60, k=.8 * k, drift=(-260, -40), size=(2, 7), col=(1., .35, .4))
    else:   # focus lines close in on the eye, red vignette, glint
        k = prog(t, .95, 1.1)
        ml = shuchusen(t, CX, 900, 170, 23)
        c = c * (1 - ml[..., None] * .55 * k) + ml[..., None] * col * .35 * k
        vg = np.clip(np.hypot((gx - CX) / W, (gy - 900) / H) * 2.0 - .35, 0, 1)[..., None]
        c = c * (1 - vg * .6 * k) + vg * col * .25 * k
        for at in (1.0, 1.23, 1.47):   # a small white snap on each step
            f = 1 - prog(t, at, at + .08)
            if t >= at and f > 0: c = c * (1 - .25 * f) + .25 * f
        g = math.sin(math.pi * prog(t, 1.55, 1.9))
        if g > 0:
            st = Z()
            for ang, L in ((0, 260), (90, 260), (45, 110), (135, 110)):
                a = math.radians(ang)
                cv2.line(st, (int(CX - math.cos(a) * L * g), int(900 - math.sin(a) * L * g)), (int(CX + math.cos(a) * L * g), int(900 + math.sin(a) * L * g)), 1., 5, cv2.LINE_AA)
            st = cv2.GaussianBlur(st, (0, 0), 3) * 1.5 + np.exp(-((gx - CX) ** 2 + (gy - 900) ** 2) / 50 ** 2)
            c = screen(c, st[..., None] * np.array([1., .9, .95], np.float32) * g)
    return fin(c, t, FOOT['absol'])


def S_chomp_fly(t, dur=3.1):
    """chase cam: the card shoots in, cruises through rushing cloud layers, a sonic boom cone bursts around it,
    the camera swings round to its front and on 'trauma' the screen snaps red"""
    sky = cache('sky33', lambda: (lambda g: np.dstack([g * .9 + .1, g * .45 + .12, g * .25 + .2]))(np.clip(1 - gy / H, 0, 1) ** 1.4).astype(np.float32))
    c = sky.copy()
    nz = cache('cl33', lambda: noise(H, W * 2, 120, 5)); nz2 = cache('cl33b', lambda: noise(H, W * 2, 60, 6))
    sp = 1 + .8 * prog(t, 1.6, 2.2)
    for lay, spd, kk in ((nz, 700, 1.2), (nz2, 1600, .8)):
        of = t * spd * sp; i0 = int(of) % W
        c = screen(c, (np.clip(lay[:, i0:i0 + W] - .5, 0, 1) * 1.4 * kk)[..., None] * np.array([1., .6, .4], np.float32))
    rg = np.random.default_rng(3); m = Z()
    for i in range(70):
        y = rg.uniform(0, H); L = rg.uniform(200, 800) * sp; x = (rg.uniform(0, W * 2) - t * 2800 * sp * rg.uniform(.7, 1.3)) % (W * 2) - W / 2
        cv2.line(m, (int(x), int(y)), (int(x + L), int(y)), float(rg.uniform(.3, 1)), int(rg.integers(2, 6)), cv2.LINE_AA)
    c = screen(c, cv2.GaussianBlur(m, (0, 0), 2)[..., None] * np.array([1., .85, .7], np.float32) * .6)
    e = _mj(prog(t, 0, .45))
    sw = _mj(prog(t, 1.6, 2.2))                 # camera swings to the front
    x = lerp(-350, 560, e) + lerp(0, -20, sw); y = 950 + 40 * math.sin(math.pi * prog(t, .45, 1.6))   # one smooth dip and rise
    yaw = lerp(-.22, .04, sw); h = lerp(1000, 1080, sw)
    if e < 1:
        for j in range(1, 4):
            xx = lerp(-350, 560, _mj(prog(t - .03 * j, 0, .45)))
            cc, _ = card3d(c.copy(), P['chomp'], xx, y, 1000, -.22, .04, -.05, shadow=0)
            c = c * .82 + cc * .18
    boom = prog(t, .95, 1.5)
    if 0 < boom < 1:   # sonic boom cone behind the card
        r = lerp(150, 900, _mj(boom))
        ring = np.exp(-((np.hypot((gx - x - 280) * 1.6, gy - y) - r) ** 2) / 26 ** 2)
        c = screen(c, ring[..., None] * np.array([1., .9, .8], np.float32) * (1 - boom) * .9)
    c, q = acard(c, P['chomp'], x, y, h, yaw, .04, -.05 * (1 - sw), t=t, col=C_CHO, k=1. + .4 * sw, seed=41, size=1.4,
                 sweep=lerp(-.3, 1.3, prog(t, .4, 1.6)), shadow=0)
    hit = 2.25
    if t >= hit:   # 'trauma': red snap + decaying shake
        f = 1 - prog(t, hit, hit + .35)
        c = c * (1 - .35 * f) + np.array([.9, .1, .05], np.float32) * .35 * f
        c = mhit(c, t, hit, .6)
    c = band(c, t, 'KECEPATAN', .35, 335, 60, sub="CYNTHIA'S ACE · SINNOH")
    c = cam(c, lerp(1.03, 1.08, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['chomp'])


def S_cta(t, dur=1.2):
    """five cards orbit in a tilted ring that fills the frame; each grows as it swings to the front-centre"""
    bg = cache('stad', lambda: rgba('stadium_bg.jpg')[..., :3].copy())
    c = cv2.GaussianBlur(bg, (0, 0), 8) * .5
    c = screen(c, np.exp(-((gx - CX) ** 2 / 560 ** 2 + (gy - 900) ** 2 / 760 ** 2))[..., None] * np.array([.3, .6, .9], np.float32) * .5)
    names = [P['absol'], P['chomp'], P['gold'], P['wake'], P['sar']]
    cols = [C_ABS, C_CHO, C_GOLD, C_WAKE, C_SAR]
    base = t * 1.9 + .9
    items = []
    for i in range(5):
        a = base + i * 2 * math.pi / 5
        z = math.cos(a); x = CX + 470 * math.sin(a)
        f_ = ((z + 1) / 2) ** 3; y = lerp(1010, 900, f_)
        items.append((z, i, x, y, a))
    for z, i, x, y, a in sorted(items):
        f = ((z + 1) / 2) ** 3
        s = .55 + .65 * f
        cc, _ = acard(c.copy(), names[i], x, y, 860 * s, -math.sin(a) * .45, 0, 0, t=t, col=cols[i], k=.4 + .7 * f, seed=150 + i, size=.8, shadow=.3)
        dim = .5 + .5 * f
        c = c * (1 - dim) + cc * dim if z < .3 else cc
    c = sparks(c, t, CX, 900, 1050, 1300, (1., .95, .8), .7, n=60, seed=151, speed=220)
    c = cam(c, lerp(1.0, 1.05, eio(prog(t, 0, dur))), 0, 0)
    return fin(c, t, FOOT['set'])



def S_warp(t, dur=1., fn='sar', od=1., **kw):
    """play a world at a new length: time is stretched so its beats land on the real VO words"""
    return SC[fn](t * od / dur, dur=od, **kw)

for k, v in dict(hook=S_hook, fan=S_fan, reveal=S_reveal, chat=S_chat, reply=S_reply, mystery=S_mystery, hall=S_hall,
                 title=S_title, five=S_five, rank=S_rank, absol_aura=S_absol_aura, macro=S_macro, chomp_fly=S_chomp_fly,
                 gold=S_gold, gold_only=S_gold_only, wake_rank=S_wake_rank, wake_name=S_wake_name, wake_punch=S_wake_punch,
                 open=S_open, sar=S_sar, freeze=S_freeze, why=S_why, collect=S_collect, must=S_must, night=S_night,
                 days=S_days, cta=S_cta, sar_spin=S_sar_spin, sar_rocks=S_sar_rocks, sar_air=S_sar_air, absol_stare=S_absol_stare, warp=S_warp).items():
    SC[k] = v


if __name__ == '__main__':
    cv2.setNumThreads(1)
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w_' + name)][0]
    kw = dict(s.get('world', {})); kw['dur'] = s['dur']
    for kk in ('col',):
        if kk in kw and kw[kk] is not None: kw[kk] = np.array(kw[kk], np.float32)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(s['dur'] * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = SC[s['world_fn']](t, **kw)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
