"""town_worlds.py - Video 30 "Christmas Wishlist": blocky "In This Town" toy-town scenes (~70 %) + Kard Avenue card shots (~30 %).

python3 town_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]     (config from env REEL or reel.json)
Look: snowy night, black/grey toy town, warm gold lights + deep red ribbons only; colour otherwise only from the real cards.
Never draws Pokémon: every Pokémon on screen is real card art."""
import sys, os, math, json
import numpy as np, cv2
from worlds import W, H, FPS, ease, eo3, lerp, prog, rgba, over, screen, card3d, text_rgba, put_rgba, footer, cache, eback
from toy3d import *

CX, CY = 540, 860


def eio(x): x = min(max(x, 0.), 1.); return .5 - .5 * math.cos(math.pi * x)


def kf(t, keys):
    """Catmull-Rom through [(t, v...)]: smooth, never stops at inner keys."""
    ts = [k[0] for k in keys]; V = [np.array(k[1:], float) for k in keys]
    if t <= ts[0]: return V[0]
    if t >= ts[-1]: return V[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    u = (t - ts[i]) / (ts[i + 1] - ts[i])
    p0 = V[max(i - 1, 0)]; p1 = V[i]; p2 = V[i + 1]; p3 = V[min(i + 2, len(V) - 1)]
    u2, u3 = u * u, u * u * u
    return .5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)


def camk(t, keys, f=1250, roll=0.):
    v = kf(t, keys); return Cam(v[:3], v[3:6], f=f if len(v) < 7 else v[6], roll=roll)


def fin(img, t, l1, l2, snow=1., vig=.5):
    """uint8 town render -> float frame with snow, vignette, credit footer."""
    if snow: img = snowfall(img, t, snow)
    c = img.astype(np.float32) / 255
    if vig:
        v = cache('vig', lambda: (1 - vig * np.clip(((np.mgrid[0:H, 0:W][1] - W / 2) / (W * .75)) ** 2 + ((np.mgrid[0:H, 0:W][0] - H * .45) / (H * .75)) ** 2, 0, 1))[..., None].astype(np.float32))
        c = c * v
    # dark band behind the footer for legibility
    band = cache('band', lambda: (np.clip((np.arange(H) - 1560) / 260, 0, 1) ** 1.4)[:, None, None].astype(np.float32))
    c = c * (1 - .55 * band)
    return footer(c, l1, l2)


def put_tex(c, tex, cx, cy, a=1., scale=1.): return put_rgba(c, tex, cx, cy, a, scale)


def pop(t, t0, d=.35): return eback(prog(t, t0, t0 + d)) if t >= t0 else 0.


def bubble(c, text, cx, cy, t, t0, size=60, out=None):
    k = pop(t, t0)
    if k <= 0: return c
    if out is not None and t > out: k *= max(0., 1 - (t - out) / .2)
    return put_tex(c, bubble_tex(text, size), cx, cy - 20 * (1 - k), min(1, k), max(.05, k))


def card_on(S, name, p, w, yaw=0., pitch=0., roll=0., alpha=1., emit=0., h=700):
    tex = card_tex(name, h); hh, ww = tex.shape[:2]; ht = w * hh / ww
    R = rot(yaw, pitch, roll); p = np.asarray(p, float)
    x = R @ np.array([w / 2, 0, 0]); y = R @ np.array([0, ht / 2, 0])
    S.quad([p - x + y, p + x + y, p + x - y, p - x - y], tex, alpha, emit)


# ================================================================ TOWN SCENES
def S_hook(t, dur=4.0, **k):
    """Snowy toy-town street at night; townsfolk carry gifts; the kid stops at a shop window: one glowing card (back) inside."""
    cam = camk(t, [(0, 0, 5.0, 12.5, .5, 1.8, -4), (2.0, .2, 3.0, 6.0, 2.4, 1.6, -4.4), (dur, .7, 1.95, -3.7, 4.7, 1.45, -4.9)])
    S = Scene(cam); ground(S)
    for i, (x, z) in enumerate([(-5, -1), (-5, -6.5), (-5, -12), (5.2, 3), (5.2, -12)]):
        house(S, x, z, yaw=(1.57 if x < 0 else -1.57), seed=i, w=3.6, d=3.4, h=2.8 + (i % 2) * .7)
    # shop with big window (right side)
    R = rot(-1.57); sx, sz = 4.6, -4.6
    S.box(T((sx + .9, 1.9, sz), R), (5.0, 3.8, 1.4), (58, 54, 60))
    S.box(T((sx + .9, 3.95, sz), R), (5.4, .3, 1.8), SNOW)
    S.quad([(sx + .19, 3.35, sz - 1.6), (sx + .19, 3.35, sz + 1.6), (sx + .19, 2.85, sz + 1.6), (sx + .19, 2.85, sz - 1.6)], sign_tex('KARTU · CARDS', 70, bg=(26, 24, 30), border=GOLDD), 1., emit=.25)
    S.face([(sx + .12, 2.55, sz + 1.5), (sx + .12, 2.55, sz - 1.5), (sx + .12, .55, sz - 1.5), (sx + .12, .55, sz + 1.5)], (110, 88, 60), emit=.15, shade=False)
    glow = .7 + .3 * math.sin(t * 4)
    card_on(S, 'c_back.png', (sx + .06, 1.55, sz), 1.15, yaw=-1.57, emit=.35 * glow)
    S.box(T((sx + .1, .5, sz)), (.1, .1, 3.1), (40, 34, 30))
    lamp(S, -2.4, -3); lamp(S, 2.6, 1.2); tree(S, -1.2, -14, s=1.5, t=t)
    # townsfolk walking past with gifts
    for i, (x0, z0, yaw, sp) in enumerate([(-2.2, 2, 3.14, 1.), (-1, -9, 0, 1.), (1.4, -11, 3.14, .9), (-3, -2, 1.57, .8)]):
        z = z0 + (t * sp * (1 if abs(yaw) < 1 else -1) if abs(yaw - 1.57) > .1 else 0); x = x0 + (t * sp if abs(yaw - 1.57) < .1 else 0)
        folk(S, i, x, z, yaw=yaw, t=t + i, walk=1, arms=(-.9, -.9, .1, -.1)); blob(S, x, z)
        gift(S, x + .0, .95, z + (.35 if abs(yaw) < 1 else -.35), s=.42, col=[RED, GOLDD, (200, 200, 205), RED][i], yaw=yaw)
    # the kid walks in and stops at the window, turns to it
    kx = lerp(-.2, 3.4, eio(prog(t, 0, 2.6))); kz = lerp(-1.5, -5.5, eio(prog(t, 0, 2.6)))
    yaw = lerp(.9, 1.57, prog(t, 1.8, 2.8))
    kid(S, kx, kz, yaw=yaw, t=t, walk=1 - prog(t, 2.2, 2.7), look=-.15 * prog(t, 2.6, 3.2)); blob(S, kx, kz)
    img = S.render(sky(moon=(830, 300, 62)))
    c = fin(img, t, 'WISHLIST NATAL 2026', 'KARD AVENUE · CHRISTMAS EDITION')
    c = bubble(c, '✦', 790, 860, t, 2.9, 70) if False else c
    return c


def letter_tex(t, lines, dood=4, filled=0.):
    """Paper letter: handwritten lines revealed by progress `t` in characters."""
    def base():
        im = np.ones((1100, 820, 4), np.float32); im[..., :3] = np.array([.96, .94, .88])
        for y in range(170, 1000, 64): cv2.line(im, (60, y), (760, y), (.78, .82, .9, 1), 2, cv2.LINE_AA)
        cv2.line(im, (110, 0), (110, 1100), (.85, .55, .55, 1), 2, cv2.LINE_AA)
        return im
    im = cache('letterbase', base).copy()
    y = 150; n = int(t)
    for ln in lines:
        s = ln[:max(0, n)]; n -= len(ln)
        if s:
            tx = text_rgba(s, 54, fill=(40, 36, 60), track=0)
            h, w = tx.shape[:2]; w = min(w, 720)
            im[y - h // 2:y - h // 2 + h, 120:120 + w, :3] = im[y - h // 2:y - h // 2 + h, 120:120 + w, :3] * (1 - tx[:, :w, 3:4]) + tx[:, :w, :3] * tx[:, :w, 3:4]
        y += 128
    return im


def S_letter(t, dur=3.05, **k):
    """Kid at a desk by the frosty window writes 'Dear Santa'; four empty doodle frames with '?' on the letter."""
    cam = camk(t, [(0, -1.9, 2.5, .3, -.1, .8, -.6), (dur, -1.35, 2.15, -.1, -.1, .8, -.62)], f=1300)
    S = Scene(cam, fog=None)
    # room
    S.face([(-6, 0, 3), (6, 0, 3), (6, 0, -4), (-6, 0, -4)], (60, 52, 50), outline=False, n=np.array([0, 1., 0]), bias=1000)
    S.box(T((0, 2, -1.8)), (8, 4, .2), (48, 46, 56))
    S.face([(-1.4, 2.7, -1.68), (1.4, 2.7, -1.68), (1.4, 1.2, -1.68), (-1.4, 1.2, -1.68)], (30, 36, 58), shade=False, outline=False)
    S.box(T((0, 1.95, -1.66)), (2.9, .1, .1), (200, 200, 206)); S.box(T((0, 1.95, -1.66)), (.1, 1.6, .1), (200, 200, 206))
    # desk + candle
    S.box(T((0, .74, -.6)), (2.4, .1, 1.2), (120, 80, 52)); S.box(T((-1.05, .37, -.6)), (.12, .74, 1.0), (96, 62, 40)); S.box(T((1.05, .37, -.6)), (.12, .74, 1.0), (96, 62, 40))
    fl = .8 + .2 * math.sin(t * 13) * math.sin(t * 7)
    S.box(T((.85, .9, -.75)), (.12, .22, .12), (236, 230, 216)); S.box(T((.85, 1.05, -.75), rot(0, 0, .785)), (.05, .08, .05), GOLD, emit=1.6 * fl, outline=False)
    # letter on desk
    nch = 30 * prog(t, .2, 2.4)
    tex = letter_tex(nch, ['Dear Santa,', 'tahun ini aku', 'mau...'])
    L = [(-.42, .8, -.95), (.18, .8, -.95), (.18, .8, -.15), (-.42, .8, -.15)]
    S.quad([(-.5, .8, -1.05), (.12, .8, -1.05), (.12, .8, -.2), (-.5, .8, -.2)], tex, 1., two=True)
    # doodle frames: small empty card outlines with '?'
    q = sign_tex('?', 40, fg=(60, 54, 80), bg=(240, 236, 226), pad=18, border=(60, 54, 80))
    for i in range(4):
        a = prog(t, 1.0 + i * .28, 1.25 + i * .28)
        if a > 0: S.quad([(-.48 + i * .15, .802, -.5), (-.36 + i * .15, .802, -.5), (-.36 + i * .15, .802, -.33), (-.48 + i * .15, .802, -.33)], q, a, two=True)
    # kid seated, writing hand moving
    hx = -.2 + .22 * math.sin(t * 9) * .4
    kid(S, -.05, .45, yaw=3.14159, t=t, arms=(-.5, -1.05 + .08 * math.sin(t * 9), .1, -.2), y0=-.25, look=.0, lean=.3)
    S.box(T((.05, 1.0, -.45), rot(0, 0, .6)), (.03, .22, .03), GOLDD)
    img = S.render(sky(top=(14, 16, 26), bot=(24, 28, 42), stars=False), glow_k=1.2)
    c = fin(img, t, 'DEAR SANTA,', 'WISHLIST NATAL 2026', snow=0)
    return c


def cinema_sign():
    return sign_tex('BIOSKOP · 1999', 86, fg=(255, 220, 150), bg=(20, 18, 22), border=GOLD)


def S_cinema(t, dur=4.75, **k):
    """1999 cinema at night: marquee bulbs chase, kids queue with tickets; camera cranes down to the kid holding a movie booklet."""
    cam = camk(t, [(0, -2.5, 4.6, 10.5, 0, 3.0, -3), (2.4, -.8, 3.0, 7.0, .2, 2.2, -2.4), (dur, .5, 1.95, 3.6, .55, 1.55, -1.2)])
    S = Scene(cam); ground(S)
    # building
    S.box(T((0, 3, -5)), (9, 6, 3), (52, 46, 54)); S.box(T((0, 6.15, -5)), (9.4, .3, 3.4), SNOW)
    S.box(T((0, 4.3, -3.3)), (7.2, 1.3, .4), (24, 20, 24))
    S.quad([(-3.3, 4.8, -3.08), (3.3, 4.8, -3.08), (3.3, 3.8, -3.08), (-3.3, 3.8, -3.08)], cinema_sign(), 1., emit=.6)
    for i in range(22):     # chasing bulbs
        x = -3.5 + i * 7 / 21; on = .25 + .75 * (((i + int(t * 8)) % 3) == 0)
        for y in (5.02, 3.58): S.box(T((x, y, -3.08)), (.12, .12, .1), GOLD, emit=1.3 * on, outline=False)
    S.face([(-1.4, 2.6, -3.48), (1.4, 2.6, -3.48), (1.4, 0, -3.48), (-1.4, 0, -3.48)], (240, 190, 110), emit=.7, shade=False, bias=.6)
    for x in (-3.2, 3.2):   # poster frames: silhouette posters (no characters)
        S.box(T((x, 1.7, -3.45)), (1.3, 1.9, .08), (30, 26, 30))
        S.quad([(x - .55, 2.55, -3.4), (x + .55, 2.55, -3.4), (x + .55, .85, -3.4), (x - .55, .85, -3.4)], sign_tex('★', 120, fg=GOLD, bg=(40, 30, 36), pad=60), 1., emit=.3)
    lamp(S, -5, -1.5); lamp(S, 5, -1.5)
    for i, x in enumerate([-1.6, -.9, -.2, .5, 1.2]):
        z = -2.2 + .55 * i * 0
        folk(S, i, x * .9, -2.1 - (i % 2) * .3, yaw=3.14, t=t + i * .7, bob=.03 * math.sin(t * 3 + i)); blob(S, x * .9, -2.1)
    # the kid walks out of the queue holding the booklet
    kx = lerp(1.6, .6, eio(prog(t, 0, 3.0))); kz = lerp(-1.6, -.4, eio(prog(t, 0, 3.0)))
    hc = kid(S, kx, kz, yaw=lerp(3.14, .35, eio(prog(t, .4, 2.2))), t=t, walk=1 - prog(t, 2.6, 3.2), arms=(-1.1, -1.1, .2, -.2))
    R = rot(lerp(3.14, .35, eio(prog(t, .4, 2.2))))
    bp = np.array([kx, 1.0, kz]) + R @ np.array([0, 0, .48])
    S.box(T(bp, R @ rot(0, -.5)), (.42, .56, .04), (40, 30, 70))
    S.quad([bp + R @ np.array([-.18, .25, .03]), bp + R @ np.array([.18, .25, .03]), bp + R @ np.array([.18, -.15, .03]), bp + R @ np.array([-.18, -.15, .03])], sign_tex('1999', 60, fg=GOLD, bg=(40, 30, 70), pad=20), 1.)
    img = S.render(sky(moon=None))
    return fin(img, t, 'JEPANG · 1999', 'FILM POKÉMON KEDUA DI BIOSKOP')


def booklet_tex(name):
    def mk():
        im = np.ones((1000, 1500, 4), np.float32); im[..., :3] = np.array([.93, .9, .82])
        cv2.line(im, (750, 0), (750, 1000), (.7, .66, .58, 1), 6, cv2.LINE_AA)
        for y in range(160, 900, 46): cv2.line(im, (90, y), (650, y), (.72, .7, .66, 1), 10, cv2.LINE_AA)
        c = rgba(name, 760); h, w = c.shape[:2]; x0, y0 = 1125 - w // 2, 500 - h // 2
        sh = np.zeros((1000, 1500), np.float32); sh[y0 + 14:y0 + h + 14, x0 + 10:x0 + w + 10] = c[..., 3]; sh = cv2.GaussianBlur(sh, (0, 0), 12)[..., None]
        im[..., :3] *= (1 - .35 * sh)
        im[y0:y0 + h, x0:x0 + w, :3] = im[y0:y0 + h, x0:x0 + w, :3] * (1 - c[..., 3:4]) + c[..., :3] * c[..., 3:4]
        return im
    return cache(('booklet', name), mk)


def S_booklet(t, dur=2.0, card='c_mew_ka.png', l1='ANCIENT MEW (JP)', l2='DI DALAM BUKU FILM · 1999', **k):
    """POV: hands open a booklet; the real card sits inside; camera pushes onto it."""
    cam = camk(t, [(0, 0, 2.6, 1.1, 0, 0, -.1), (dur, .25, 1.6, .55, .25, 0, -.05)], f=1400)
    S = Scene(cam, fog=None)
    S.face([(-5, -.02, 4), (5, -.02, 4), (5, -.02, -4), (-5, -.02, -4)], (40, 34, 38), outline=False, n=np.array([0, 1., 0]), bias=1000)
    op = eo3(prog(t, 0, .6))
    tex = booklet_tex(card)
    hw, hd = .75, .5
    # right page flat, left page swings open around the spine
    rt = tex[:, 750:].copy(); lt = tex[:, :750].copy()
    S.quad([(0, 0, -hd), (hw, 0, -hd), (hw, 0, hd), (0, 0, hd)], rt, 1., two=True)
    a = (1 - op) * 3.0
    S.quad([(-hw * math.cos(a), hw * math.sin(a), -hd), (0, 0, -hd), (0, 0, hd), (-hw * math.cos(a), hw * math.sin(a), hd)], lt, 1., two=True)
    for sx in (-.95, .95):   # thumbs
        S.box(T((sx * .8, .05, .45), rot(0, 0, 0)), (.16, .1, .3), SKIN)
    glow = prog(t, .5, 1.1)
    img = S.render(sky(top=(30, 26, 30), bot=(22, 20, 24), stars=False))
    c = fin(img, t, l1, l2, snow=0)
    if glow > 0:   # warm sparkle on reveal
        g = np.zeros((H // 4, W // 4), np.float32); cv2.circle(g, (int(W * .62 / 4), int(H * .47 / 4)), 70, 1., -1); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 30), (W, H))
        c = screen(c, g[..., None] * np.array([1, .78, .42], np.float32), .35 * glow * (1 - .5 * prog(t, 1.4, dur)))
    return c


def S_feast(t, dur=3.65, pop_at=2.3, **k):
    """Christmas feast table: blocky family stuffing their faces; a gift on the table bursts and the real Snorlax card springs out."""
    cam = camk(t, [(0, -1.8, 2.9, 4.6, 0, 1.0, -.3), (pop_at, -.4, 2.3, 3.5, 0, 1.15, -.4), (dur, 0, 1.75, 2.6, 0, 1.35, -.4)])
    S = Scene(cam, fog=None)
    S.face([(-8, 0, 6), (8, 0, 6), (8, 0, -6), (-8, 0, -6)], (64, 48, 42), outline=False, n=np.array([0, 1., 0]), bias=1000)
    S.box(T((0, 2.3, -3)), (12, 4.6, .2), (52, 44, 50))
    for x in (-3.2, 3.2): S.face([(x - .9, 2.8, -2.88), (x + .9, 2.8, -2.88), (x + .9, 1.4, -2.88), (x - .9, 1.4, -2.88)], (28, 32, 52), shade=False, bias=.6)
    tree(S, 4.6, -2.2, s=.9, t=t)
    # table
    S.box(T((0, .8, -.6)), (4.2, .12, 1.6), (230, 226, 216), top=(236, 232, 224)); S.box(T((0, .82, -.6)), (4.24, .02, .5), RED)
    for x in (-1.9, 1.9): S.box(T((x, .4, -.6)), (.14, .8, 1.3), (110, 74, 48))
    # food: drumsticks, plates, roast
    S.box(T((-.9, .96, -.7)), (.6, .26, .4), (170, 100, 50)); S.box(T((.9, .95, -.55)), (.5, .22, .5), (200, 160, 80))
    for x in (-1.5, -.5, .5, 1.5): S.box(T((x, .87, -.15)), (.36, .02, .36), (250, 250, 250))
    # people around, arms pumping (eating)
    for i, (x, z, yaw) in enumerate([(-1.5, -1.45, 0), (-.5, -1.45, 0), (.5, -1.45, 0), (1.5, -1.45, 0)]):
        e = math.sin(t * 9 + i * 1.3)
        folk(S, i + 1, x, z, yaw=yaw, t=t, arms=(-1.4 - .5 * max(0, e), -.4, .1, -.1), y0=-.28, mouth='o' if e > 0 else 'flat')
        S.box(T((x - .2, 1.15 + .25 * max(0, e), z + .45)), (.1, .3, .1), (180, 110, 60))
    kid(S, -2.3, -.2, yaw=1.57, t=t, y0=-.28, arms=(-1.0, -1.0, .1, -.1), mouth='o')
    # the gift that bursts
    lid = eo3(prog(t, pop_at, pop_at + .35)) * 1.6
    gift(S, .1, .86, -.55, s=.42, col=RED, lid=lid, lid_spin=lid * 1.4)
    sp = prog(t, pop_at, pop_at + .5)
    if sp > 0:
        y = .9 + eback(sp) * .95 + .02 * math.sin(t * 6)
        card_on(S, 'c_snor_ka.png', (.1, y, -.45), .8 * eback(min(1, sp * 1.2)), yaw=.15 * math.sin(t * 2), emit=.15)
    img = S.render(sky(top=(20, 18, 24), bot=(28, 24, 30), stars=False), glow_k=1.1)
    c = fin(img, t, 'HUNGRY SNORLAX (JP)', 'SNORLAX GEMBUL · PROMO 1997', snow=0)
    return c


def S_shop(t, dur=3.65, **k):
    """December 1997: toy electronics shop window with stacked new-console boxes (generic, no logos); kid walks out carrying one."""
    cam = camk(t, [(0, 2.8, 2.6, 7.5, .3, 1.8, -2), (dur, 1.0, 1.9, 4.6, .4, 1.4, -1.5)])
    S = Scene(cam); ground(S)
    S.box(T((0, 2.3, -4)), (7, 4.6, 2), (60, 58, 66)); S.box(T((0, 4.75, -4)), (7.4, .3, 2.4), SNOW)
    S.quad([(-2.6, 4.25, -2.98), (2.6, 4.25, -2.98), (2.6, 3.55, -2.98), (-2.6, 3.55, -2.98)], sign_tex('TOKO MAINAN', 80, fg=(255, 220, 150), bg=(22, 20, 26), border=GOLDD), 1., emit=.4)
    S.face([(-3.0, 3.1, -2.98), (-.4, 3.1, -2.98), (-.4, .6, -2.98), (-3.0, .6, -2.98)], (90, 70, 44), emit=.45, shade=False, bias=.6)
    for i in range(6):   # stacked console boxes in the window
        x = -2.6 + (i % 3) * .8; y = .9 + (i // 3) * .62
        S.box(T((x + .3, y, -2.85)), (.7, .55, .3), (200, 200, 206))
        S.quad([(x + .02, y + .2, -2.69), (x + .58, y + .2, -2.69), (x + .58, y - .02, -2.69), (x + .02, y - .02, -2.69)], sign_tex('KONSOL BARU', 40, fg=(250, 250, 250), bg=RED, pad=10), 1.)
    S.quad([(.2, 2.9, -2.97), (2.8, 2.9, -2.97), (2.8, 1.9, -2.97), (.2, 1.9, -2.97)], sign_tex('DESEMBER 1997', 70, fg=(20, 18, 22), bg=(250, 246, 236), border=RED), 1.)
    S.box(T((1.5, 1.0, -2.95)), (1.0, 2.0, .1), (120, 30, 36))
    lamp(S, -3.8, -1.5); tree(S, 4.5, -3, s=1.0, t=t)
    for i, (x, z) in enumerate([(-4, 1), (3.5, 1.5)]):
        xx = x + t * .8 * (1 if i == 0 else -1); folk(S, i + 2, xx, z, yaw=1.57 if i == 0 else -1.57, t=t, walk=1); blob(S, xx, z)
    kx = lerp(1.5, .6, eio(prog(t, .2, 2.8))); kz = lerp(-2.6, -.6, eio(prog(t, .2, 2.8)))
    kid(S, kx, kz, yaw=lerp(2.6, .25, eio(prog(t, .2, 1.4))), t=t, walk=1 - prog(t, 2.4, 3.0), arms=(-1.25, -1.25, .25, -.25), mouth='smile'); blob(S, kx, kz)
    R = rot(lerp(2.6, .25, eio(prog(t, .2, 1.4))))
    bp = np.array([kx, 1.05, kz]) + R @ np.array([0, 0, .5])
    S.box(T(bp, R), (.72, .52, .3), (200, 200, 206))
    S.box(T(bp + R @ np.array([0, .0, .155]), R), (.5, .14, .01), RED, outline=False)
    img = S.render(sky(moon=(240, 260, 54)))
    return fin(img, t, 'JEPANG · DESEMBER 1997', 'BONUS UNTUK PEMBELI NINTENDO 64')


def token_tex():
    def mk():
        im = np.zeros((300, 300, 4), np.float32)
        cv2.circle(im, (150, 150), 140, (.85, .62, .24, 1), -1, cv2.LINE_AA); cv2.circle(im, (150, 150), 112, (.98, .86, .52, 1), -1, cv2.LINE_AA)
        cv2.circle(im, (150, 150), 140, (.55, .36, .1, 1), 8, cv2.LINE_AA)
        # fork + knife icon (original drawing)
        cv2.line(im, (118, 90), (118, 210), (.45, .28, .1, 1), 14, cv2.LINE_AA)
        for dx in (-18, 0, 18): cv2.line(im, (118 + dx, 86), (118 + dx, 128), (.45, .28, .1, 1), 8, cv2.LINE_AA)
        cv2.ellipse(im, (184, 128), (16, 42), 0, 0, 360, (.45, .28, .1, 1), -1, cv2.LINE_AA); cv2.line(im, (184, 150), (184, 212), (.45, .28, .1, 1), 14, cv2.LINE_AA)
        return im
    return cache('token', mk)


def S_tokens(t, dur=1.9, **k):
    """Food tokens rain down over the feast; townsfolk catch them, mouths open."""
    cam = camk(t, [(0, 0, 2.2, 3.8, 0, 1.6, -.5), (dur, .3, 2.0, 3.2, .1, 1.7, -.5)])
    S = Scene(cam, fog=None)
    S.face([(-8, 0, 6), (8, 0, 6), (8, 0, -6), (-8, 0, -6)], (64, 48, 42), outline=False, n=np.array([0, 1., 0]), bias=1000)
    S.box(T((0, 2.3, -3)), (12, 4.6, .2), (52, 44, 50))
    S.box(T((0, .8, -.6)), (4.2, .12, 1.6), (230, 226, 216)); S.box(T((0, .82, -.6)), (4.24, .02, .5), RED)
    for i, x in enumerate([-1.4, -.4, .6, 1.6]):
        folk(S, i + 1, x, -1.45, yaw=0, t=t, arms=(-2.7, -2.7, .35, -.35), y0=-.28, look=0, mouth='o')
    kid(S, -.0, .4, yaw=3.14, t=t, arms=(-2.8, -2.8, .3, -.3))
    rng = np.random.default_rng(4); tok = token_tex()
    for j in range(16):
        x = rng.uniform(-2.2, 2.2); z = rng.uniform(-1.3, .5); t0 = rng.uniform(-.6, 1.2); sp = rng.uniform(2.5, 3.6)
        y = 4.2 - (t - t0) * sp
        if y < .9: y = .9
        a = (t - t0) * rng.uniform(4, 8)
        S.quad([(x - .17, y + .17, z), (x + .17, y + .17, z), (x + .17, y - .17, z), (x - .17, y - .17, z)], tok, 1., two=True) if True else None
    img = S.render(sky(top=(20, 18, 24), bot=(28, 24, 30), stars=False))
    return fin(img, t, 'TOKEN MAKANAN', 'IKUT DI DALAM BUKLET · 1997', snow=0)


def S_rooftop(t, dur=3.95, name_at=2.95, **k):
    """Rooftops under a full moon: fans gather and look up; '??' bubbles, then everyone shouts the nickname."""
    cam = camk(t, [(0, 0, 1.6, 7.5, 0, 3.2, -6), (dur, .4, 1.3, 5.2, .1, 3.6, -6)])
    S = Scene(cam, fog=(10, 40, (30, 34, 50)))
    ground(S, col=(150, 156, 170))
    for i, (x, z, h) in enumerate([(-3.5, -2, 2.6), (0, -3.5, 3.2), (3.4, -2.2, 2.4), (-6, -6, 3.8), (6, -7, 4.2), (1.5, -9, 5.0)]):
        house(S, x, z, w=3.0, d=2.8, h=h, seed=i + 3)
    folks = [(-3.9, -1.6, 2.6 + .9), (-3.0, -2.3, 3.5), (-.6, -3.2, 4.1), (.5, -3.7, 4.1), (3.0, -1.9, 3.3), (3.9, -2.4, 3.3)]
    for i, (x, z, y) in enumerate(folks):
        e = prog(t, name_at, name_at + .3)
        folk(S, i, x, z, yaw=3.14 + .2 * (x > 0) - .2 * (x < 0), t=t, y0=y - .0, arms=(-2.6 * e - .2 * (1 - e), -2.6 * e - .4 * (1 - e), .3, -.3), look=0, bob=.05 * e * abs(math.sin(t * 10 + i)))
    kid(S, .1, -.6, yaw=3.14, t=t, look=0)
    img = S.render(sky(moon=(540, 470, 110)))
    c = fin(img, t, 'MOONBREON', 'JULUKAN DARI PARA FANS')
    pts = [(230, 880), (540, 700), (850, 880)]
    for i, (x, y) in enumerate(pts):
        if t < name_at: c = bubble(c, '?', x, y, t, .5 + i * .3, 70, out=name_at - .05)
        else: c = bubble(c, 'MOONBREON!', x, y, t, name_at + i * .08, 46)
    return c


def S_fans(t, dur=4.35, swap_at=1.65, **k):
    """A billboard shows the official name; fans slap a 'MOONBREON ♥' banner over it; hearts float up."""
    cam = camk(t, [(0, -1.0, 2.2, 6.2, 0, 2.6, -2.5), (swap_at, -.3, 2.0, 5.0, 0, 2.6, -2.5), (dur, .5, 1.8, 4.2, .2, 2.5, -2.5)])
    S = Scene(cam); ground(S)
    house(S, -5, -4, seed=7); house(S, 5, -4.5, seed=8, h=3.4)
    # billboard
    for x in (-1.6, 1.6): S.box(T((x, 1.3, -2.6)), (.18, 2.6, .18), G1)
    S.box(T((0, 3.2, -2.65)), (4.4, 2.0, .16), (32, 30, 36))
    S.quad([(-2.0, 4.0, -2.55), (2.0, 4.0, -2.55), (2.0, 2.4, -2.55), (-2.0, 2.4, -2.55)], sign_tex('UMBREON VMAX', 100, fg=(230, 230, 236), bg=(40, 40, 50), pad=40), 1.)
    sw = eo3(prog(t, swap_at, swap_at + .35))
    if sw > 0:
        y0 = lerp(5.5, 4.05, sw)
        S.quad([(-2.1, y0, -2.5), (2.1, y0, -2.5), (2.1, y0 - 1.7, -2.5), (-2.1, y0 - 1.7, -2.5)], sign_tex('MOONBREON ♥', 104, fg=(255, 220, 140), bg=(18, 16, 22), pad=44, border=GOLD), 1., emit=.35)
    lamp(S, -2.8, -1.6); lamp(S, 2.8, -1.6)
    for i, (x, z) in enumerate([(-1.6, -.9), (-.6, -.4), (.6, -.5), (1.6, -1.0), (-2.4, .3), (2.3, .2)]):
        cheer = prog(t, swap_at + .3, swap_at + .6)
        folk(S, i, x, z, yaw=3.14, t=t, arms=(-2.7 * cheer - .1, -2.7 * cheer - .1, .3, -.3), bob=.07 * cheer * abs(math.sin(t * 9 + i)))
        blob(S, x, z)
    kid(S, .0, 1.2, yaw=3.14, t=t, arms=(-2.8 * prog(t, swap_at + .3, swap_at + .6), -.2, .3, -.1))
    img = S.render(sky(moon=(860, 260, 60)))
    c = fin(img, t, 'BUKAN NAMA RESMI', 'NAMA DARI KOLEKTOR YANG JATUH CINTA')
    if t > swap_at + .3:   # hearts float up
        rng = np.random.default_rng(9); ht = label_tex('♥', 70, fg=(220, 40, 52))
        for j in range(10):
            t0 = swap_at + .3 + j * .22
            if t < t0: continue
            u = t - t0; x = rng.uniform(150, 930); y = 1350 - u * 380
            if y > 300: c = put_tex(c, ht, x + 25 * math.sin(u * 4 + j), y, max(0, 1 - u / 2.2), .8 + .4 * rng.random())
    return c


def batik_tex():
    """Original kawung-like batik pattern: interlocking ovals, dark brown + gold + deep red (no copied motif)."""
    def mk():
        n = 512; im = np.zeros((n, n, 4), np.float32); im[..., :3] = np.array([.30, .17, .10]); im[..., 3] = 1
        st = 64
        for y in range(0, n + st, st):
            for x in range(0, n + st, st):
                for a in (45, 135):
                    cv2.ellipse(im, (x, y), (30, 13), a, 0, 360, (.86, .64, .30, 1), -1, cv2.LINE_AA)
                    cv2.ellipse(im, (x, y), (30, 13), a, 0, 360, (.20, .10, .06, 1), 3, cv2.LINE_AA)
                cv2.circle(im, (x, y), 5, (.62, .12, .14, 1), -1, cv2.LINE_AA)
                cv2.circle(im, (x + st // 2, y + st // 2), 7, (.95, .8, .5, 1), -1, cv2.LINE_AA)
        return im
    return cache('batik', mk)


def S_home(t, dur=3.2, pop_at=1.95, **k):
    """Warm living room, tree with lights; a gift wrapped in batik paper unwraps and the real Batik Pikachu card rises."""
    cam = camk(t, [(0, 1.2, 2.2, 3.6, -.4, .7, -.8), (pop_at, .6, 1.8, 2.6, -.1, .7, -.8), (dur, .25, 1.35, 1.5, 0, .85, -.7)])
    S = Scene(cam, fog=None)
    S.face([(-8, 0, 6), (8, 0, 6), (8, 0, -6), (-8, 0, -6)], (92, 64, 48), outline=False, n=np.array([0, 1., 0]), bias=1000)
    S.box(T((0, 2.3, -3)), (12, 4.6, .2), (70, 58, 56))
    S.face([(-3.6, 2.9, -2.88), (-1.8, 2.9, -2.88), (-1.8, 1.3, -2.88), (-3.6, 1.3, -2.88)], (26, 30, 50), shade=False, bias=.6)
    tree(S, 1.9, -1.8, s=1.0, t=t)
    S.box(T((-2.8, .5, -2.4)), (1.8, 1.0, .7), (110, 70, 52))   # sofa back
    for i, (x, z, yaw) in enumerate([(-2.6, -1.4, .6), (-1.9, -1.7, .4)]):
        folk(S, i + 3, x, z, yaw=yaw, t=t, arms=(-.3, -.3, .1, -.1), mouth='smile')
    kid(S, -1.1, -.5, yaw=1.2, t=t, arms=(-1.3, -1.3, .2, -.2), mouth='smile', lean=.15)
    # batik gift
    op = eo3(prog(t, pop_at, pop_at + .45))
    bt = batik_tex(); gx, gy, gz, s = 0, 0, -.7, .7
    if op < 1:
        k = 1 - op
        S.box(T((gx, s * .42 * k, gz)), (s, s * .84 * k + .001, s), (110, 60, 30))
        for P in ([(gx - s / 2, s * .84 * k, gz + s / 2 + .002), (gx + s / 2, s * .84 * k, gz + s / 2 + .002), (gx + s / 2, 0, gz + s / 2 + .002), (gx - s / 2, 0, gz + s / 2 + .002)],):
            S.quad(P, bt, 1.)
        S.box(T((gx, s * .86 * k, gz)), (s * .16, .03, s * 1.02), RED)
    # paper flaps fall open
    for ang, sx in ((-1, -1), (1, 1)):
        a = op * 1.4
        S.quad([(gx + sx * s / 2, .01, gz - s / 2), (gx + sx * (s / 2 + s * .8 * math.cos(a) * 0 + .6 * op), .01, gz - s / 2), (gx + sx * (s / 2 + .6 * op), .01, gz + s / 2), (gx + sx * s / 2, .01, gz + s / 2)], bt, op, two=True)
    sp = prog(t, pop_at + .1, pop_at + .6)
    if sp > 0:
        card_on(S, 'c_b154.png', (gx, .3 + eback(sp) * .7 + .02 * math.sin(t * 5), gz + .05), .72 * eback(min(1, sp * 1.3)), yaw=.1 * math.sin(t * 2), emit=.15)
    img = S.render(sky(top=(30, 22, 20), bot=(40, 30, 26), stars=False), glow_k=1.2)
    return fin(img, t, 'PIKACHU BERKEMEJA BATIK', 'EKSKLUSIF INDONESIA', snow=0)


def S_cheer(t, dur=2.0, **k):
    """Town square: everyone in batik-pattern shirts cheering around the big tree."""
    cam = camk(t, [(0, -2.5, 2.4, 7.0, 0, 2.0, -2), (dur, -.8, 2.0, 5.6, 0, 2.1, -2)])
    S = Scene(cam); ground(S)
    tree(S, 0, -3.5, s=1.6, t=t)
    for i, x in enumerate([-5.5, 5.5]): house(S, x, -4, yaw=(1.57 if x < 0 else -1.57), seed=i + 11)
    bt = batik_tex()
    for i, (x, z) in enumerate([(-2.4, -1.4), (-1.3, -.6), (0, -.2), (1.3, -.6), (2.4, -1.4), (-3.3, -2.6), (3.3, -2.6)]):
        j = abs(math.sin(t * 8 + i * 1.1))
        folk(S, i, x, z, yaw=3.14 + math.atan2(x, 3) * .3, t=t, arms=(-2.7, -2.7 + .4 * j, .35, -.35), bob=.18 * j, shirt_tex=bt, scarf=None, jacket=(76, 44, 26))
        blob(S, x, z)
    kid(S, .0, 1.3, yaw=3.14, t=t, arms=(-2.8, -2.8, .35, -.35), bob=.18 * abs(math.sin(t * 8)), jacket=(76, 44, 26), scarf=RED, shirt_tex=bt)
    img = S.render(sky(moon=(230, 260, 52)))
    c = fin(img, t, 'KADO NATAL YANG "KITA" BANGET', 'SELAMAT NATAL DARI KARD AVENUE')
    return c


def S_tree4(t, dur=3.7, **k):
    """The big tree with four open gifts, each holding a real card; the kid turns to camera, '?' bubble. Camera pushes in."""
    cam = camk(t, [(0, 0, 2.4, 6.0, 0, 1.4, -1.2), (dur, .3, 1.6, 3.3, .3, 1.1, -.9)])
    S = Scene(cam); ground(S)
    tree(S, 0, -2.6, s=1.5, t=t)
    for i, x in enumerate([-5.5, 5.5]): house(S, x, -4, yaw=(1.57 if x < 0 else -1.57), seed=i + 21)
    cards = ['c_mew_ka.png', 'c_snor_ka.png', 'c_moon_jp.png', 'c_b154.png']
    for i, (x, z) in enumerate([(-1.65, -.9), (-.55, -.6), (.55, -.6), (1.65, -.9)]):
        a = prog(t, .25 + i * .25, .7 + i * .25)
        gift(S, x, 0, z, s=.6, col=[RED, GOLDD, (200, 200, 206), RED][i], lid=1.2 * eo3(a), lid_spin=eo3(a))
        if a > 0: card_on(S, cards[i], (x, .55 + .55 * eback(a), z + .05), .62 * eback(a), yaw=.12 * math.sin(t * 2 + i), emit=.12)
    turn = eio(prog(t, 1.6, 2.2))
    kid(S, 2.5, .3, yaw=lerp(3.6, .3, turn), t=t, look=0); blob(S, 2.5, .3)
    img = S.render(sky(moon=(860, 260, 58)))
    c = fin(img, t, 'PILIH SATU', 'TULIS DI KOMEN')
    c = bubble(c, '?', 905, 930, t, 2.3, 80)
    return c


# ================================================================ KARD AVENUE CARD SHOTS (the usual style)
def town_plate():
    im = cv2.imread(os.environ.get('ITT_OUT', '.') + '/r_hook/b_0000.jpg')   # Blender hook frame (styles/in-this-town/blender/shots.py output); falls back to a toy3d plate
    if im is not None:
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        small = cv2.GaussianBlur(cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6)
        g = np.clip(1 - (np.arange(H) - H * .45) / (H * .55), .4, 1)[:, None, None]
        return (cv2.resize(small, (W, H)) * .5 * g).astype(np.float32)
    cam = Cam((0, 2.2, 7.5), (0, 2.4, -4), f=1100)
    S = Scene(cam); ground(S)
    for i, (x, z) in enumerate([(-4.6, -1), (4.6, -1), (-4.6, -6), (4.6, -6), (-4.6, -11), (4.6, -11)]):
        house(S, x, z, yaw=(1.57 if x < 0 else -1.57), seed=i + 30, w=3.4, d=3.2, h=2.8 + (i % 2) * .8)
    tree(S, 0, -5, s=1.9, t=.7); lamp(S, -2.3, 1); lamp(S, 2.3, 1)
    img = S.render(sky(moon=(800, 330, 60))).astype(np.float32) / 255
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 7)
    g = np.clip(1 - (np.arange(H) - H * .45) / (H * .55), .35, 1)[:, None, None]
    return (cv2.resize(small, (W, H)) * .3 * g).astype(np.float32)


def ka_bg(t, tint=(1., .8, .45)):
    base = cache('townplate', town_plate)
    # slow parallax drift of the blurred town so the backdrop is alive
    dx = 18 * math.sin(t * .4); s = 1.06 + .01 * t
    M = np.float32([[s, 0, W / 2 * (1 - s) + dx], [0, s, H / 2 * (1 - s)]])
    c = cv2.warpAffine(base, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    # drifting gold bokeh
    rng = np.random.default_rng(12); g = np.zeros((H // 4, W // 4), np.float32)
    for j in range(26):
        x = (rng.uniform(0, W / 4) + t * rng.uniform(-6, 6)) % (W / 4); y = (rng.uniform(0, H / 4) - t * rng.uniform(2, 8)) % (H / 4)
        cv2.circle(g, (int(x), int(y)), int(rng.uniform(5, 18)), float(rng.uniform(.25, .8)), -1, cv2.LINE_AA)
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 3), (W, H))[..., None]
    c = screen(c, g * np.array(tint, np.float32), .5)
    rad = cache('karad', lambda: np.exp(-(((np.mgrid[0:H, 0:W][1] - W / 2) / 520.) ** 2 + ((np.mgrid[0:H, 0:W][0] - CY) / 700.) ** 2))[..., None].astype(np.float32))
    c = screen(c, rad * np.array(tint, np.float32), .22)
    return c


def snow_f(c, t, amount=.8):
    u = snowfall((c * 255).astype(np.uint8), t, amount)
    return u.astype(np.float32) / 255


def S_ka_reveal(t, dur=3.2, card='c_mew_ka.png', name='ANCIENT MEW', l1='ANCIENT MEW (JP)', l2='MOVIE PROMO · 1999', title_at=2.15, **k):
    """List line '1.' then the real card: reversed fly-over (starts close, pulls back, tips away into place), gold glow."""
    c = ka_bg(t)
    u = eo3(prog(t, 0, 1.6))
    h = lerp(1900, 1020, u); pitch = lerp(.55, .04, u) + .02 * math.sin(t * 1.3); yaw = lerp(-.35, .08, u) + .05 * math.sin(t * .9)
    c, _ = card3d(c, card, CX, CY - 20 + lerp(220, 0, u), h, yaw, pitch, .0, t, sweep=lerp(-.3, 1.4, prog(t, 1.2, 2.6)), thick=12, glow=(1., .75, .35), reflect=None)
    c = snow_f(c, t, .7)
    if title_at is not None:
        a = eo3(prog(t, title_at, title_at + .3))
        if a > 0: c = put_tex(c, label_tex(name, 70), W / 2, 1460 + 20 * (1 - a), a)
    return footer(c, l1, l2)


def S_runes(t, dur=4.0, **k):
    """Macro on the real Ancient Mew scan: camera glides over the rune line; three runes light up gold and decode to M · E · W."""
    im = card_tex('c_mew.png', 1600); ih, iw = im.shape[:2]
    # camera path in card px: (cx, cy, view height)
    v = kf(t, [(0, 520, 560, 1500), (1.2, 330, 230, 760), (2.6, 300, 180, 520), (dur, 520, 200, 600)])
    cx, cy, vh = v; s = H / vh * .55
    M = np.float32([[s, 0, CX - cx * s], [0, s, CY - cy * s]])
    fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    c = ka_bg(t)
    c = over(c, fr)
    # dim everything but the rune band, then light the runes in order
    band = np.zeros((H, W), np.float32)
    y0, y1 = 70, 210; p0 = M @ np.array([60, y0, 1]); p1 = M @ np.array([1100, y1, 1])
    cv2.rectangle(band, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), 1., -1); band = cv2.GaussianBlur(band, (0, 0), 30)[..., None]
    dim = prog(t, .4, 1.0); c = c * (1 - .55 * dim * (1 - band))
    runes = [(115, 210, 'M'), (215, 290, 'E'), (295, 395, 'W')]
    for i, (x0, x1, L) in enumerate(runes):
        a = eo3(prog(t, 1.2 + i * .45, 1.5 + i * .45))
        if a <= 0: continue
        q0 = M @ np.array([x0, 82, 1]); q1 = M @ np.array([x1, 205, 1])
        m = np.zeros((H, W), np.float32); cv2.rectangle(m, (int(q0[0]), int(q0[1])), (int(q1[0]), int(q1[1])), 1., -1)
        g = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
        c = screen(c, g * np.array([1, .78, .35], np.float32), .55 * a)
        c = put_tex(c, label_tex(L, 96, fg=(255, 214, 120)), (q0[0] + q1[0]) / 2, q0[1] - 70 - 20 * (1 - a), a)
    if t > 2.8:
        a = eo3(prog(t, 2.8, 3.1)); c = put_tex(c, label_tex('= MEW', 64), W / 2, 1320, a)
    return footer(c, 'ANCIENT MEW · HURUF KUNO', 'BISA DITERJEMAHKAN: M · E · W')


def S_eat(t, dur=1.75, hl_at=.75, **k):
    """Editorial: close on the real Snorlax card text; the yellow highlighter sweeps the attack name; label EAT."""
    im = card_tex('c_snor.png', 1600)
    v = kf(t, [(0, 560, 900, 1100), (dur, 470, 1000, 520)])
    cx, cy, vh = v; s = H / vh * .55
    M = np.float32([[s, 0, CX - cx * s], [0, s, CY - cy * s]])
    fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    c = ka_bg(t, (.9, .9, .9)); c = over(c, fr)
    spot = np.zeros((H, W), np.float32); p = M @ np.array([470, 995, 1]); cv2.ellipse(spot, (int(p[0]), int(p[1])), (520, 220), 0, 0, 360, 1., -1)
    spot = cv2.GaussianBlur(spot, (0, 0), 60)[..., None]; c = c * (.35 + .65 * spot)
    c = c * cache('topband2', lambda: (.28 + .72 * np.clip((np.arange(H) - 200) / 260., 0, 1) ** 1.5)[:, None, None].astype(np.float32))   # dark band under the logo
    a = prog(t, hl_at - .3, hl_at + .05)
    if a > 0:   # marker exactly over たべる (card px x 392-556, y 960-1028)
        q0 = M @ np.array([388, 960, 1]); q1 = M @ np.array([388 + (172 * a), 1030, 1])
        m = np.zeros((H, W), np.float32); cv2.rectangle(m, (int(q0[0]), int(q0[1])), (int(q1[0]), int(q1[1])), 1., -1)
        m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]
        c = c * (1 - m * .55) + m * .55 * np.array([1., .86, .2], np.float32) * c / np.maximum(c.mean(-1, keepdims=True), .25) * 1.15
    b = eo3(prog(t, hl_at, hl_at + .25))
    if b > 0: c = put_tex(c, sign_tex('= MAKAN (EAT)', 58, fg=(16, 16, 18), bg=(255, 214, 70), pad=18), W / 2, 1440 + 15 * (1 - b), b)
    return footer(c, 'HUNGRY SNORLAX (JP)', 'SERANGANNYA: MAKAN')


def S_moon(t, dur=3.45, **k):
    """Moonbreon: snowy night card world; slow 3D glide; macro on the moon + Umbreon (English print, same art), then the JP card settles."""
    c = ka_bg(t, (.75, .85, 1.0))
    u = eio(prog(t, 0, dur))
    if t < 1.9:   # macro glide over the art (scan)
        im = card_tex('c_moon.png', 1600)
        v = kf(t, [(0, 440, 585, 410), (1.9, 640, 590, 425)]); cx, cy, vh = v; s = H / vh * .55
        M = np.float32([[s, 0, CX - cx * s], [0, s, CY - cy * s]])
        fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
        c = over(c, fr)
        fade = prog(t, 1.6, 1.9)
        if fade > 0:
            c2 = ka_bg(t, (.75, .85, 1.0)); c2, _ = card3d(c2, 'c_moon_jp.png', CX, CY + 50, 1300, -.1, .05, 0, t, thick=12, glow=(.6, .75, 1.))
            c = c * (1 - fade) + c2 * fade
    else:
        k2 = eo3(prog(t, 1.9, 3.0))
        c, _ = card3d(c, 'c_moon_jp.png', CX, CY + lerp(50, 20, k2), lerp(1300, 1020, k2), lerp(-.1, .1, k2) + .03 * math.sin(t), .05, 0, t, sweep=lerp(-.2, 1.3, prog(t, 2.2, dur)), thick=12, glow=(.6, .75, 1.))
    c = snow_f(c, t, .9)
    return footer(c, 'UMBREON VMAX (JP) · EEVEE HEROES', 'ILLUS. KEIICHIRO ITO · 2021')


BATIK = [('c_b101.png', 'MOTIF PIKACHU'), ('c_b154.png', 'MOTIF XATU'), ('c_b155.png', 'MOTIF STARYU'), ('c_b190.png', 'MOTIF BUNGA')]


def S_batik4(t, dur=3.6, **k):
    """Showcase one by one: each edition swings in big at centre under a spotlight with its motif chip,
    then glides back into a shelf row behind; the next one takes the stage."""
    c = ka_bg(t)
    n = len(BATIK); per = (dur - .2) / n
    # shelf slots (back row), drawn first = behind
    slots = [(CX - 345 + j * 230, 1440) for j in range(n)]
    cur = min(n - 1, int(t / per)); u = (t - cur * per) / per
    for j in range(n):
        if j < cur or (j == cur and u > .78 and cur < n - 1):
            back = 1. if j < cur else eio((u - .78) / .22)
            if j == cur and u <= .78: continue
            x = lerp(CX, slots[j][0], back); y = lerp(CY - 150, slots[j][1], back); hh = lerp(900, 300, back)
            c, _ = card3d(c, BATIK[j][0], x, y, hh, .18 * (1 - back) + .05 * math.sin(t + j), .02, 0, t, thick=6, shadow=.45)
    if u <= .78 or cur == n - 1:
        a = eo3(min(1, u / .25)); hold = cur == n - 1 and u > .78
        yaw = lerp(-1.1, .06 * math.sin(t * 1.5), a); x = lerp(CX + 420, CX, a)
        hh = 1080 if not hold else 1080
        sp = np.exp(-(((np.mgrid[0:H, 0:W][1] - CX) / 360.) ** 2 + ((np.mgrid[0:H, 0:W][0] - (CY - 40)) / 620.) ** 2))[..., None].astype(np.float32) if False else cache('spot16', lambda: np.exp(-(((np.mgrid[0:H, 0:W][1] - CX) / 380.) ** 2 + ((np.mgrid[0:H, 0:W][0] - (CY - 150)) / 600.) ** 2))[..., None].astype(np.float32))
        c = screen(c, sp * np.array([1., .85, .55], np.float32), .28 * a)
        c, _ = card3d(c, BATIK[cur][0], x, CY - 150, 900, yaw, .03, 0, t, sweep=lerp(-.3, 1.4, min(1, u / .7)), thick=10, glow=(1., .8, .45))
        b = eo3(prog(u, .2, .4))
        c = put_tex(c, sign_tex(f'EDISI {cur + 1}/4 · ' + BATIK[cur][1], 36, fg=(16, 16, 18), bg=(250, 250, 250), pad=14), W / 2, 1230 + 14 * (1 - b), b)
    c = snow_f(c, t, .5)
    return footer(c, "PIKACHU'S INDONESIA JOURNEY", 'EKSKLUSIF INDONESIA · ADA DI KARD AVENUE')


def S_batik_macro(t, dur=2.2, **k):
    """Macro glide across the four batik shirts (one continuous pan, cards side by side)."""
    c = ka_bg(t)
    strip = cache('bstrip', lambda: np.concatenate([np.pad(card_tex(n, 1600)[260:900, 250:900], ((0, 0), (0, 40), (0, 0))) for n, _ in BATIK], 1))
    sh, sw = strip.shape[:2]
    x = lerp(280, sw - 330, eio(prog(t, 0, dur))); vh = 760; s = H / vh * .5
    M = np.float32([[s, 0, CX - x * s], [0, s, CY - sh / 2 * s]])
    fr = cv2.warpAffine(strip, M, (W, H), flags=cv2.INTER_LINEAR)
    c = over(c, fr)
    idx = min(3, int(x / (sw / 4)))
    c = put_tex(c, sign_tex(BATIK[idx][1], 40, fg=(16, 16, 18), bg=(250, 250, 250), pad=14), W / 2, 1380, 1.)
    return footer(c, 'TIAP EDISI, MOTIF BATIKNYA BEDA', 'PIKACHU · XATU · STARYU · BUNGA')


LINEUP = [('c_mew_ka.png', 'ANCIENT MEW'), ('c_snor_ka.png', 'SNORLAX'), ('c_moon_jp.png', 'MOONBREON'), ('c_b154.png', 'PIKA BATIK')]


def S_lineup_old(t, dur=2.7, comment_at=1.6, **k):
    """All four real cards straight in a row with gift tags 'ADA DI KARD AVENUE'; comment bubble pops."""
    c = ka_bg(t)
    drift = .04 * math.sin(t * 1.1)
    for i, (nm, lab) in enumerate(LINEUP):
        a = eo3(prog(t, i * .12, .35 + i * .12))
        x = CX + (i - 1.5) * 258; y = CY + 20
        c, _ = card3d(c, nm, x, y + (1 - a) * 120, 370, drift, .02, 0, t, sweep=lerp(-.3, 1.4, prog(t, .4 + i * .1, 1.6 + i * .1)), thick=6, shadow=.5, alpha=a)
        c = put_tex(c, sign_tex(lab, 20, fg=(250, 250, 250), bg=RED, pad=9, track=2), x, y + 270, a)
    b = eo3(prog(t, .5, .8))
    c = put_tex(c, sign_tex('ADA DI KARD AVENUE', 44, fg=(16, 16, 18), bg=(255, 214, 120), pad=18), W / 2, 1290, b)
    c = bubble(c, 'TULIS DI KOMEN!', W / 2, 520, t, comment_at, 54)
    c = snow_f(c, t, .5)
    return footer(c, 'SEMUA ADA DI KARD AVENUE', 'TULIS KARTU WISHLIST-MU DI KOMEN')


def S_batik_swap(t, dur=2.2, **k):
    """One whole card spins on its axis; every half turn it lands on the next edition's batik motif."""
    c = ka_bg(t)
    n = len(BATIK); per = dur / n
    i = min(n - 1, int(t / per)); u = (t - i * per) / per
    spin = math.pi * eio((u - .5) / .5) if i < n - 1 else 0.
    yaw = spin if spin < math.pi / 2 else spin - math.pi
    nm = BATIK[i][0] if spin < math.pi / 2 else BATIK[min(n - 1, i + 1)][0]
    if i == n - 1: nm, yaw = BATIK[i][0], .06 * math.sin(t * 2)
    c, _ = card3d(c, nm, CX, CY, 1040, yaw, .04, 0, t, thick=10, glow=(1., .8, .45))
    lab = BATIK[i][1] if spin < math.pi / 2 else BATIK[min(n - 1, i + 1)][1]
    c = put_tex(c, sign_tex(lab, 40, fg=(16, 16, 18), bg=(250, 250, 250), pad=14), W / 2, 1460, 1.)
    c = snow_f(c, t, .5)
    return footer(c, 'TIAP EDISI, MOTIF BATIKNYA BEDA', 'PIKACHU · XATU · STARYU · BUNGA')


def S_lineup(t, dur=2.7, comment_at=1.6, **k):
    """3D showcase: the four cards stand on a curved stage in depth, the whole arc rotates slowly so each card
    sweeps to the front; mirror floor, light beams, gift boxes and the blurred town behind; tags float under."""
    c = ka_bg(t)
    # light beams from above
    beams = cache('beams20', lambda: np.clip(sum(np.exp(-((np.mgrid[0:H, 0:W][1] - (x0 + (np.mgrid[0:H, 0:W][0]) * k)) / 60.) ** 2) for x0, k in ((200, .12), (540, 0.), (880, -.12))) * np.clip(1 - np.mgrid[0:H, 0:W][0] / 1500., 0, 1), 0, 1)[..., None].astype(np.float32))
    c = screen(c, beams * np.array([1., .85, .55], np.float32), .16)
    # floor glow line
    fl = 1210
    flo = cache('floor20', lambda: (np.exp(-((np.mgrid[0:H, 0:W][0] - fl) / 160.) ** 2) * np.exp(-((np.mgrid[0:H, 0:W][1] - W / 2) / 520.) ** 2))[..., None].astype(np.float32))
    c = screen(c, flo * np.array([1., .8, .45], np.float32), .35)
    rotk = -.5 + 1.0 * eio(prog(t, 0, dur))          # arc turns: first card leaves front, last arrives
    items = []
    for i, (nm, lab) in enumerate(LINEUP):
        th = (i - 1.5) * .62 + rotk * .62
        x = CX + 520 * math.sin(th); z = math.cos(th)   # z=1 front
        sc = .62 + .38 * z; y = fl - 300 * sc
        items.append((z, i, nm, lab, x, y, sc, th))
    for z, i, nm, lab, x, y, sc, th in sorted(items):
        a = eo3(prog(t, i * .1, .4 + i * .1))
        hh = 560 * sc
        c, fr = card3d(c, nm, x, y + (1 - a) * 200, hh, -th * .55, .03, 0, t, sweep=lerp(-.3, 1.4, prog(t, .2 + i * .15, 1.4 + i * .15)), thick=8, reflect=fl + 4, shadow=.45, alpha=a, glow=(1., .8, .45) if z > .9 else None)
    zf, i_, nm_, lab_, x_, *_ = max(items)
    c = put_tex(c, sign_tex(lab_, 34, fg=(250, 250, 250), bg=RED, pad=12, track=2), x_, fl + 70, 1.)
    b = eo3(prog(t, .5, .8))
    c = put_tex(c, sign_tex('ADA DI KARD AVENUE', 46, fg=(16, 16, 18), bg=(255, 214, 120), pad=18), W / 2, 1420 + 16 * (1 - b), b)
    c = bubble(c, 'TULIS DI KOMEN!', W / 2, 470, t, comment_at, 56)
    c = snow_f(c, t, .6)
    return footer(c, 'SEMUA ADA DI KARD AVENUE', 'TULIS KARTU WISHLIST-MU DI KOMEN')


SC = dict(batik_swap=S_batik_swap, hook=S_hook, letter=S_letter, cinema=S_cinema, booklet=S_booklet, feast=S_feast, shop=S_shop, tokens=S_tokens,
          rooftop=S_rooftop, fans=S_fans, home=S_home, cheer=S_cheer, tree4=S_tree4,
          ka_reveal=S_ka_reveal, runes=S_runes, eat=S_eat, moon=S_moon, batik4=S_batik4, batik_macro=S_batik_macro, lineup=S_lineup)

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
