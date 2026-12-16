"""rianti_v3.py - round-3 worlds for the Rianti Hidayat reel (on top of rianti_worlds.py).
crt2 (animated RPG on the old TV), itemget2 (one chest, one motion, both cases), tablet2 (her Zacian painted in on the
tablet), pika2 (3D ring, centred numbers, earlier flip), master2 (her card + the real #01 / #25 cards from the set),
tvcredits (the same TV on the dusk desk rolls the Eiyuden credits), shop (RPG shop screen with the Kard Avenue listings).
python3 rianti_v3.py NAME OUTDIR [--part k/n] [t ...]
"""
import sys, os, math, json
import numpy as np, cv2
from PIL import Image
from rianti_worlds import *
import rianti_worlds as RW


def ctext(c, s_, x, y, size, a=1., fill=(250, 250, 250), track=0):
    """Text centred exactly on its ink (no padding bias)."""
    if not s_ or a <= 0: return c
    tx = text_rgba(s_, size, fill=fill, track=track); al = tx[..., 3]
    ys, xs = np.where(al > .05); tx = tx[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return put_rgba(c, tx, x, y, a)


# ---------------------------------------------------------------- the old TV, animated
def tv_screen(t, w, h, mode='game', roll=0.):
    """Screen content at pixel resolution: power-on line, then a scrolling RPG world (hills, castle, stars, hero)."""
    lw, lh = 96, int(96 * h / w)
    c = np.full((lh, lw, 3), .06, np.float32)
    rng = np.random.default_rng(5)
    for k in range(40):   # twinkling stars
        x, y = rng.integers(0, lw), rng.integers(0, lh // 2)
        if (int(t * 6) + k) % 5: c[y, x] = .7
    sc = t * 8
    for i, (amp, base, col, sp) in enumerate(((10, .62, .2, .4), (7, .72, .32, 1.))):   # parallax hills
        for x in range(lw):
            yy = int(lh * base + amp * math.sin((x + sc * sp) * .09 + i))
            c[yy:, x] = col
    cx_ = int((lw * .7 - sc * .4) % (lw + 30)) - 15   # castle silhouette
    for dx, hh in ((0, 18), (6, 12), (-6, 12), (3, 22), (-3, 22)):
        x0 = cx_ + dx; c[int(lh * .62) - hh:int(lh * .62), max(0, x0):max(0, x0 + 3)] = .12
    hero = RW.spr(RW.HERO[int(t * 8) % 2], RW.PAL)
    c = RW.blit(c, hero, lw // 2 - 4, int(lh * .72) - 12, 1)
    out = cv2.resize(c, (w, h), interpolation=cv2.INTER_NEAREST)
    return out


def S_crt2(t, dur=4.3, on_at=.25, title_at=1.95, heart_at=2.4, dream_at=2.75, foot=('SUIKODEN · PLAYSTATION', 'THE GAME THAT STARTED THE DREAM')):
    s = lerp(1.0, 1.1, eio(t / dur))
    c = cache('crt_room2', lambda: np.full((H, W, 3), .02, np.float32) + noise(H, W, 120, 31, 3)[..., None] * .025).copy()
    flick = .85 + .15 * math.sin(t * 37) * math.sin(t * 11)
    on = eo3(prog(t, on_at, on_at + .25))
    c = screen(c, np.dstack([lamp(540, 820, 640 * s, 560 * s)[..., 0] * .5 * flick * on] * 3) * np.array([.75, .82, 1.], np.float32))
    bw_, bh = int(840 * s), int(660 * s); x0, y0 = int(540 - bw_ / 2), int(820 - bh / 2)
    cv2.rectangle(c, (x0 + 40, y0 + bh), (x0 + bw_ - 40, y0 + bh + int(70 * s)), (.05, .05, .055), -1)
    body = np.zeros((H, W), np.float32); cv2.rectangle(body, (x0, y0), (x0 + bw_, y0 + bh), 1., -1); body = cv2.GaussianBlur(body, (0, 0), 3)[..., None]
    c = c * (1 - body) + body * .09
    cv2.circle(c, (x0 + bw_ - int(50 * s), y0 + bh - int(36 * s)), int(9 * s), (1., .3, .25) if on > .5 else (.2, .05, .05), -1, cv2.LINE_AA)  # power LED
    sx0, sy0, sx1, sy1 = x0 + int(60 * s), y0 + int(50 * s), x0 + bw_ - int(60 * s), y0 + bh - int(80 * s)
    sw, sh = sx1 - sx0, sy1 - sy0
    scr = tv_screen(t, sw, sh) * (.25 + .75 * flick)
    if on < 1:   # power-on: a bright line opens vertically
        m = np.zeros((sh, sw, 1), np.float32); hh = int(sh * on / 2); m[sh // 2 - hh:sh // 2 + hh + 2] = 1
        scr = scr * m + (1 - m) * .02; scr[sh // 2 - 2:sh // 2 + 2] = 1 if on < .7 else scr[sh // 2 - 2:sh // 2 + 2]
    yy = np.arange(sh)[:, None, None]; scr = scr * (1 - .2 * (np.sin(yy * math.pi / 3) * .5 + .5))
    c[sy0:sy1, sx0:sx1] = scr
    cx_, cy_ = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    a1 = prog(t, title_at, title_at + .15)
    if a1 > 0:
        bar = np.zeros((int(150 * s), sw, 4), np.float32); bar[..., 3] = .55
        c = put_rgba(c, bar, cx_, cy_ - 90 * s, a1)
        c = ctext(c, 'SUIKODEN', cx_, cy_ - 100 * s, int(110 * s), a1, track=8)
        c = ctext(c, 'PLAYSTATION  ·  RPG', cx_, cy_ - 20 * s, int(26 * s), prog(t, title_at + .3, title_at + .5), fill=(210, 218, 228), track=8)
    if t >= heart_at:
        e = eo3(prog(t, heart_at, heart_at + .25)); hs = RW._pixel_heart(int(10 * s))
        for k in range(3):
            c = put_rgba(c, hs, cx_ + (k - 1) * 90 * s, sy0 - 40 - 70 * e - k * 10 * math.sin(t * 6 + k), min(1, e * 2) * (1 - .25 * k), lerp(1.8, 1, e) * (1 - .2 * abs(k - 1)))
    if t >= dream_at:
        c = RW.dialog(c, [('DREAM:', 34, (200, 200, 200)), ('MAKE GAMES LIKE THIS ONE.', 46, (250, 250, 250))], t, dream_at, y=1330, h=200, cps=30)
    dv = eio(prog(t, dur - .55, dur + .1))
    if dv > 0:
        M = cv2.getRotationMatrix2D((cx_, cy_), 0, lerp(1, 3.2, dv)); c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return finish(c, t, foot, .65)


# ---------------------------------------------------------------- one chest, one motion, both cases
def S_itemget2(t, dur=3.53, open_at=.55, a_at=.87, b_at=2.8, swap=None, foot=None):
    c = np.full((LH, LW, 3), .05, np.float32)
    for y in range(205, LH, 12): c[y:y + 1] = .1
    open_ = t >= open_at
    c = RW.blit(c, RW.spr(RW.CHEST_O if open_ else RW.CHEST_C, RW.PAL), 58, 214, 4)
    big = RW.up(c)
    rays = cache('rays2', lambda: np.clip(np.cos(np.arctan2(gy - 1290, gx - CX) * 14), 0, 1) ** 6 * np.exp(-np.hypot(gx - CX, gy - 1290) / 950))
    rot = cv2.warpAffine(rays, cv2.getRotationMatrix2D((CX, 1290), t * 12, 1.), (W, H))
    if open_: big = screen(big, np.dstack([rot * eo3(prog(t, open_at, open_at + .3)) * .55] * 3))
    sw_ = eio(prog(t, 1.7, 2.6))   # Zelda drifts left, Ninjala rises to the right: one continuous move
    ez = eio(prog(t, open_at, a_at + .1)); en = eio(prog(t, b_at - .55, b_at + .1))
    for name, e, x_end, y_end, yaw0, tag, at in (('zelda.jpg', ez, lerp(CX, 300, sw_), lerp(800, 840, sw_), lerp(.0, .22, sw_), 'PRODUCTION ART', a_at),
                                                ('ninjala.jpg', en, 790, 840, -.22, 'CHARACTER DESIGN', b_at)):
        if e <= 0: continue
        h = lerp(260, lerp(820, 700, sw_) if name == 'zelda.jpg' else 700, e)
        img = cv2.resize(RW._case(name), (int(RW._case(name).shape[1] * h / 1000), int(h)))
        x = lerp(CX, x_end, e if name == 'ninjala.jpg' else 1); y = lerp(1240, y_end, e)
        big, _ = card3d(big, None, x, y, h, yaw0 + .05 * math.sin(t * 2), .02, 0., img=img, thick=24, shadow=.5, alpha=min(1, e * 3),
                        sweep=lerp(-.3, 1.3, prog(t, at, at + 1.)))
        big = chip(big, tag, x, y + h / 2 + 45, prog(t, at + .1, at + .3), 'real', 30 if sw_ > .5 else 38)
    big = bigtext(big, 'ITEM GET!', CX, 305, eo3(prog(t, a_at, a_at + .2)), size=96, track=4, col=YEL)
    f = ('THE LEGEND OF ZELDA: BREATH OF THE WILD', 'NINTENDO · 2017 · PRODUCTION ART') if t < b_at - .2 else ('ZELDA: BOTW · NINJALA', 'PRODUCTION ART · CHARACTER DESIGN')
    return finish(big, t, f, .45)


# ---------------------------------------------------------------- tablet: her Zacian painted in
def S_tablet2(t, dur=3.38, year_at=.08, click=2.5, foot=('2ND ILLUSTRATION GRAND PRIX · 2020', "THEME: POKÉMON'S COOL MOMENTS")):
    c = bg_noir(t) * .5
    TW, TH = 1000, 760
    def art():
        z = np.asarray(Image.open(A + 'zacian.png').convert('RGB')).astype(np.float32) / 255
        z = cv2.resize(z, (TW - 100, int((TW - 100) * z.shape[0] / z.shape[1])))
        g = cv2.cvtColor((z * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); ed = cv2.Canny(g, 60, 140).astype(np.float32) / 255
        ed = cv2.dilate(ed, np.ones((2, 2), np.uint8))
        return z, ed
    z, ed = cache('zac_art', art); zh, zw = z.shape[:2]
    # brush path zig-zags across the canvas; reveal = union of discs along the path so far
    def path(u):
        rows = 7; r = min(rows - 1e-6, u * rows); k = int(r); f = r - k
        x = f if k % 2 == 0 else 1 - f
        return x * zw, (k + .5) / rows * zh
    sk = prog(t, .15, 1.35); col = prog(t, 1.0, 2.25)
    def mask(u):
        m = np.zeros((zh, zw), np.float32)
        for v in np.linspace(0, u, max(2, int(u * 160))):
            x, y = path(v); cv2.circle(m, (int(x), int(y)), 70, 1., -1)
        return cv2.GaussianBlur(m, (0, 0), 14)[..., None]
    ms, mc = mask(sk), mask(col)
    canvas = np.full((zh, zw, 3), .13, np.float32)
    canvas = canvas * (1 - ms * ed[..., None]) + ms * ed[..., None] * .92
    canvas = canvas * (1 - mc) + z * mc
    tab = np.zeros((TH, TW, 4), np.float32); tab[..., :3] = .05; tab[..., 3] = 1
    cv2.rectangle(tab, (0, 0), (TW - 1, TH - 1), (.16, .16, .17, 1), 10)
    oy = (TH - zh) // 2 - 20; tab[oy:oy + zh, 50:50 + zw, :3] = canvas
    clicked = t >= click; bx, by = TW - 330, TH - 95
    cv2.rectangle(tab, (bx, by), (bx + 260, by + 70), (.98, .98, .98, 1) if not clicked else (1., .85, .3, 1), -1)
    lb = text_rgba('SUBMIT' if not clicked else 'SENT', 34, fill=(10, 10, 10), track=4); lh_, lw_ = lb.shape[:2]
    tab[by + 35 - lh_ // 2:by + 35 - lh_ // 2 + lh_, bx + 130 - lw_ // 2:bx + 130 - lw_ // 2 + lw_] = RW.ov4(tab[by + 35 - lh_ // 2:by + 35 - lh_ // 2 + lh_, bx + 130 - lw_ // 2:bx + 130 - lw_ // 2 + lw_], lb)
    yaw, pitch, roll = kf(t, [(0, .1, .35, -.05), (dur, -.05, .22, .03)])
    sc = lerp(.98, 1.04, t / dur); tab2 = cv2.resize(tab, (int(TW * sc), int(TH * sc)))
    pts = corners3d(tab2.shape[1], tab2.shape[0], CX, 880, yaw, pitch, roll, F=1900)
    c = RW.soft_shadow(c, pts, .7, 40); wp = quad_warp(tab2, pts); c = over(c, wp, wp[..., 3:4])
    M = RW.tex_map(pts, tab2.shape[1], tab2.shape[0])
    if t < 2.15:   # stylus at the brush head
        u = col if t > 1.35 else sk; x_, y_ = path(min(.999, u))
        x, y = RW.mapp(M, (50 + x_) * sc, (oy + y_) * sc)
        cv2.line(c, (int(x + 30), int(y + 60)), (int(x + 330), int(y + 560)), (.02, .02, .02), 44, cv2.LINE_AA)
        cv2.line(c, (int(x), int(y)), (int(x + 300), int(y + 520)), (.15, .15, .16), 30, cv2.LINE_AA)
        cv2.line(c, (int(x + 6), int(y + 10)), (int(x + 290), int(y + 505)), (.45, .45, .48), 4, cv2.LINE_AA)
    else:
        u = eio(prog(t, 2.15, click - .05)); tx_, ty_ = (bx + 130) * sc, (by + 35) * sc
        x, y = RW.mapp(M, lerp(tx_ - 400, tx_, u), lerp(ty_ - 300, ty_, u))
        cur = np.int32([(x, y), (x, y + 60), (x + 15, y + 46), (x + 28, y + 74), (x + 38, y + 69), (x + 25, y + 42), (x + 44, y + 42)])
        cv2.fillConvexPoly(c, cur[[0, 1, 2, 6]], (1, 1, 1), cv2.LINE_AA); cv2.polylines(c, [cur], True, (0, 0, 0), 3, cv2.LINE_AA)
        if clicked: cv2.circle(c, (int(x), int(y)), int(30 + 160 * eo3(prog(t, click, click + .4))), (1, 1, 1), 3, cv2.LINE_AA)
    c = c * (.5 + .7 * lamp(540, 880, 700, 900))
    c = RW.wstamp(c, '2020', 540, 330, t, year_at, rot=-6, size=140, seed=11)
    return finish(c, t, foot)


# ---------------------------------------------------------------- 30 slots, 3D ring, centred numbers
def _slot2(n, hl=False):
    def mk():
        w, h = 300, 418; s = np.zeros((h, w, 4), np.float32); s[..., :3] = .09; s[..., 3] = 1
        g = np.linspace(.16, .05, h)[:, None, None]; s[..., :3] = g
        cv2.rectangle(s, (6, 6), (w - 7, h - 7), (1, .86, .3, 1) if hl else (.6, .6, .6, 1), 8)
        im = np.ascontiguousarray(s)
        def put(txt, size, col, cy):
            tx = text_rgba(txt, size, fill=col); al = tx[..., 3]; ys, xs = np.where(al > .05); tx = tx[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            th, tw = tx.shape[:2]; y0, x0 = int(cy - th / 2), int(w / 2 - tw / 2)
            im[y0:y0 + th, x0:x0 + tw] = RW.ov4(im[y0:y0 + th, x0:x0 + tw], tx)
        put(f'{n:02d}', 150, (255, 220, 77) if hl else (238, 238, 238), h * .45)
        put('/30', 42, (150, 150, 150), h * .78)
        return im
    return cache(('slot2', n, hl), mk)


def S_pika2(t, dur=6.35, stop=3.84, flip=4.85, mark=(.34, .955), foot=None):
    c = bg_studio(t) * .55
    fl = np.clip((gy - 1180) / 30, 0, 1)[..., None]; c = c * (1 - fl * .4)
    u = eio(prog(t, 0, stop)) if t < stop else 1.
    th = -(18 / 30) * math.tau - 2.4 * math.tau * (1 - u) ** 1.6
    R = 1250; focus = t >= stop; dimk = eio(prog(t, stop, stop + .3))
    slots = []
    for i in range(30):
        a = i / 30 * math.tau + th; slots.append((R * (1 - math.cos(a)), i, R * math.sin(a), a))
    for z, i, x, a in sorted(slots, key=lambda q: -q[0]):
        if i == 18 and t >= flip: continue
        if math.cos(a) < .2: continue
        im = _slot2(i + 1, i == 18 and focus).copy(); sh = 1 - z / (2 * R) * .75
        if focus and i != 18: sh *= 1 - .75 * dimk
        im[..., :3] *= sh
        c, _ = card3d(c, None, CX + x * .95, 900 - z * .22, 380, -a * .9, -.12, 0., img=cv2.resize(im, (272, 380)), thick=14, shadow=.35,
                      reflect=900 - z * .22 + 190 if z < 400 else None)
    if t < stop:
        c = bigtext(c, '30 PIKACHU', CX, 320, eo3(prog(t, .15, .4)), size=100, track=4)
        c = label(c, '30 ILLUSTRATORS · ONE IN EVERY PACK', CX, 420, eo3(prog(t, 1.4, 1.7)), size=32, track=5)
    if focus:
        c = c * (1 - .5 * dimk * (1 - lamp(CX, 900, 520, 700)))
        if t < flip: c = bigtext(c, '19/30', CX, 330, eo3(prog(t, stop + .05, stop + .3)), size=150, track=4, col=YEL)
    if t >= flip:
        e = eio(prog(t, flip, flip + .4)); yaw = lerp(math.pi / 2, 0, e)
        p = eio(prog(t, flip + .8, dur))
        h = lerp(1000, 2400, p); fx, fy = lerp(.5, mark[0], p), lerp(.5, mark[1], p); hw = h * .716
        c = flash(c, CX, 880, (1 - prog(t, flip, flip + .5)) * .9, 400, 600, .6)
        c, _ = card3d(c, 'pikachu35.png', CX - (fx - .5) * hw, 900 - (fy - .5) * h, h, yaw, 0., 0., thick=10, shadow=.6, glow=(1., .85, .35),
                      sweep=lerp(-.3, 1.3, prog(t, flip + .2, dur)))
    f = ('30TH CELEBRATION · SEPTEMBER 2026', '30 PIKACHU · 30 ILLUSTRATORS') if t < flip else ('PIKACHU · 30TH CELEBRATION 035/103 (JP)', 'ILLUS. RIANTI HIDAYAT · 19/30')
    return finish(c, t, f, .55)


# ---------------------------------------------------------------- her card + the real #01 and #25 from the same set
def _cell(n):
    def mk():
        m = np.asarray(Image.open(A + 'masterset.jpg').convert('RGB')).astype(np.float32) / 255
        r, k = (n - 1) // 6, (n - 1) % 6; cw, ch = m.shape[1] / 6, m.shape[0] / 5
        x0, y0 = int(k * cw + 2), int(r * ch + 2); x1, y1 = int((k + 1) * cw - 2), int((r + 1) * ch - 2)
        cell = m[y0:y1, x0:x1]; a = np.ones(cell.shape[:2], np.float32)
        white = cell.min(2) > .86; hh, ww = white.shape
        ff = np.zeros((hh + 2, ww + 2), np.uint8); wm = (white * 255).astype(np.uint8).copy()
        for sx, sy in ((0, 0), (ww - 1, 0), (0, hh - 1), (ww - 1, hh - 1)):
            if white[sy, sx]: cv2.floodFill(wm, ff, (sx, sy), 128)
        a[wm == 128] = 0; ys, xs = np.where(a > 0); cell, a = cell[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        return np.dstack([cell, cv2.GaussianBlur(a, (0, 0), .6)])
    return cache(('cell', n), mk)


def S_master2(t, dur=2.85, a_at=.98, b_at=2.19, foot=('PIKACHU 01/30 · 19/30 · 25/30', 'MASTER SET 30TH CELEBRATION (ID) · AT KARD AVENUE')):
    c = bg_studio(t + 4) * .7
    def wall():   # the other 27 Pikachu, far and soft
        w = np.full((H, W, 3), .03, np.float32)
        for i in range(30):
            if i + 1 in (1, 19, 25): continue
            x, y = 90 + (i % 6) * 180, 200 + (i // 6) * 300
            w = put_rgba(w, cv2.resize(_cell(i + 1), (150, 210)), x, y, .9)
        return cv2.GaussianBlur(w, (0, 0), 10) * .35
    bk = cache('mwall', wall); M = cv2.getRotationMatrix2D((CX, 900), 0, lerp(1.08, 1.0, t / dur)); c = np.maximum(c, cv2.warpAffine(bk, M, (W, H)))
    for n, at, x, yaw, lab, cx_ in ((1, a_at, 205, .42, 'KEN SUGIMORI · 01/30', 250), (25, b_at, 875, -.42, 'ATSUKO NISHIDA · 25/30', 830)):
        e = eio(prog(t, at - .3, at + .15))
        if e <= 0: continue
        img = _cell(n); h = 640
        c, _ = card3d(c, None, lerp(CX, x, e), 940, h, yaw * e, .03, 0., img=cv2.resize(img, (int(img.shape[1] * h / img.shape[0]), h)), thick=8, shadow=.55, alpha=min(1, e * 2))
        c = chip(c, lab.replace('KEN SUGIMORI', 'KEN  SUGIMORI'), cx_, 400, prog(t, at, at + .2), 'real', 26)
    c, _ = card3d(c, 'pikachu35.png', CX, 920, 820, .06 * math.sin(t * 1.2), .02, 0., thick=10, shadow=.6, glow=(1., .85, .35), sweep=lerp(-.3, 1.3, prog(t, .2, dur)))
    c = chip(c, 'RIANTI HIDAYAT · 19/30', CX, 1395, prog(t, .1, .3), 'real', 30)
    return finish(c, t, foot)


# ---------------------------------------------------------------- the same TV, now on the dusk desk, rolls the credits
def _credits_img(w, h, y0, hl):
    c = np.full((H, W, 3), .02, np.float32)   # full-size scratch (put_rgba clamps to W x H), cropped at the end
    rows = [('EIYUDEN CHRONICLE', 46, 1), ('HUNDRED HEROES', 30, .8), ('', 0, 0), ('DIRECTOR', 24, .55), ('YOSHITAKA MURAYAMA', 40, .9), ('', 0, 0),
            ('BACKGROUND CONCEPT ARTISTS', 22, .55), ('RIANTI HIDAYAT', 48, 1), ('', 0, 0), ('THANK YOU FOR PLAYING', 28, .55)]
    y = y0
    for txt, sz, br in rows:
        if txt and -60 < y < h + 60:
            if txt == 'RIANTI HIDAYAT' and hl > 0:
                tx = text_rgba(txt, sz, track=3); tw = tx.shape[1]; x1 = int(lerp(w / 2 - tw / 2, w / 2 + tw / 2, hl))
                cv2.rectangle(c, (int(w / 2 - tw / 2 - 8), int(y - sz * .62)), (x1 + 8, int(y + sz * .62)), YEL, -1)
                c = ctext(c, txt, w / 2, y, sz, 1., fill=(12, 12, 12) if hl > .5 else (250, 250, 250), track=3)
            else:
                c = ctext(c, txt, w / 2, y, sz, 1., fill=tuple(int(250 * br) for _ in range(3)), track=3)
        y += sz * 2.0 if sz else 50
    return c[:h, :w]


def S_tvcredits(t, dur=4.99, hl=(1.0, 1.7), chip_at=3.0, quest_at=4.0, foot=('EIYUDEN CHRONICLE: HUNDRED HEROES · 2024', 'RABBIT & BEAR STUDIOS · BACKGROUND CONCEPT ART')):
    bk = cache('dusk_bg', lambda: cv2.GaussianBlur(RW.S_desk(1.0, dur=1.57, dusk=True, foot=('', '')), (0, 0), 12) * .55)
    s = lerp(1.18, 1.0, eio(prog(t, 0, 1.2))) * lerp(1, 1.04, t / dur)
    M = cv2.getRotationMatrix2D((CX, 1100), 0, s); c = cv2.warpAffine(bk, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    bw_, bh = int(800 * s), int(620 * s); x0, y0 = int(540 - bw_ / 2), int(760 - bh / 2)
    c = RW.soft_shadow(c, np.array([[x0, y0], [x0 + bw_, y0], [x0 + bw_, y0 + bh], [x0, y0 + bh]], np.float32), .7, 40)
    cv2.rectangle(c, (x0 + 40, y0 + bh), (x0 + bw_ - 40, y0 + bh + int(60 * s)), (.05, .05, .055), -1)
    cv2.rectangle(c, (x0, y0), (x0 + bw_, y0 + bh), (.09, .09, .09), -1)
    cv2.rectangle(c, (x0, y0), (x0 + bw_, y0 + bh), (.2, .19, .17), 3)
    cv2.circle(c, (x0 + bw_ - int(46 * s), y0 + bh - int(34 * s)), int(8 * s), (1., .3, .25), -1, cv2.LINE_AA)
    sx0, sy0, sx1, sy1 = x0 + int(55 * s), y0 + int(45 * s), x0 + bw_ - int(55 * s), y0 + bh - int(75 * s)
    sw, sh = sx1 - sx0, sy1 - sy0
    scr = _credits_img(sw, sh, lerp(sh * .75, -sh * .55, t / dur), eo3(prog(t, *hl)))
    yy = np.arange(sh)[:, None, None]; scr = scr * (1 - .18 * (np.sin(yy * math.pi / 3) * .5 + .5))
    c[sy0:sy1, sx0:sx1] = scr + .03
    c = screen(c, np.dstack([lamp(540, 760, 560, 500)[..., 0] * .22] * 3) * np.array([.8, .86, 1.], np.float32))
    c = chip(c, 'BY SUIKODEN CREATOR YOSHITAKA MURAYAMA', CX, 1180, prog(t, chip_at, chip_at + .2), 'real', 26)
    if t >= quest_at: c = RW.dialog(c, [('QUEST COMPLETE.', 56, (250, 250, 250))], t, quest_at, y=1330, h=150, cps=24)
    return finish(c, t, foot, .55)


# ---------------------------------------------------------------- RPG shop: the Kard Avenue listings
def S_shop(t, dur=3.89, ats=(.15, .45, .75, 1.05), q_at=2.6, foot=('KARD AVENUE', 'AUTHENTIC · GUARANTEED')):
    c = np.full((H, W, 3), .03, np.float32)
    c = screen(c, np.dstack([lamp(540, 860, 700, 900)[..., 0] * .1] * 3))
    x0, y0, x1, y1 = 60, 290, 1020, 1450
    cv2.rectangle(c, (x0, y0), (x1, y1), (.035, .035, .04), -1); cv2.rectangle(c, (x0, y0), (x1, y1), (.95, .95, .95), 6)
    cv2.rectangle(c, (x0 + 14, y0 + 14), (x1 - 14, y1 - 14), (.35, .35, .35), 2)
    c = ctext(c, 'KARD AVENUE  ·  SHOP', CX, y0 + 62, 44, 1., track=6)
    cv2.line(c, (x0 + 30, y0 + 110), (x1 - 30, y0 + 110), (.35, .35, .35), 2)
    items = [('electivire_jp.png', 'ELECTIVIRE AR (JP)', (1., .8, .3)), (None, '30 PIKACHU (ID)', None), ('zapdos_jp.png', 'GALARIAN ZAPDOS AR (JP)', (1., .6, .3)), ('bouffalant_jp.png', 'BOUFFALANT EX SAR (JP)', (.5, .9, .6))]
    boxes = []
    for i, (n, lab, glow) in enumerate(items):
        cx = 300 + (i % 2) * 480; cy = 640 + (i // 2) * 500
        e = eo3(prog(t, ats[i], ats[i] + .3)); h = 360
        im = None
        if n is None:
            m = cache('ms', lambda: np.asarray(Image.open(A + 'masterset.jpg').convert('RGBA')).astype(np.float32) / 255)
            im = cv2.resize(m, (int(m.shape[1] * h / m.shape[0]), h))
        bob = 8 * math.sin(t * 2.2 + i)
        c, fr = card3d(c, n if im is None else None, cx, cy + lerp(60, 0, e) + bob, h, .04 * math.sin(t + i), .02, 0., img=im, thick=8, shadow=.55, alpha=min(1, e * 1.5),
                       glow=glow if e > .8 else None, sweep=lerp(-.3, 1.3, prog(t, ats[i] + .2, ats[i] + 1.4)))
        boxes.append(fr); c = label(c, lab, cx, cy + h / 2 + 36, e, size=22, track=3)
    # selection cursor hops onto each item (brackets fit the card's real corners)
    k = min(3, max(0, int((t - ats[0]) / .3))) if t < q_at else int((t - q_at) / .3) % 4
    if t >= ats[0] + .3:
        fr = boxes[k]; bx0, by0 = fr.min(0) - 14; bx1, by1 = fr.max(0) + 14; L = 46
        for (x, y, sx, sy) in ((bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx1, by1, -1, -1), (bx0, by1, 1, -1)):
            cv2.line(c, (int(x), int(y)), (int(x + sx * L), int(y)), (1, .86, .3), 7, cv2.LINE_AA); cv2.line(c, (int(x), int(y)), (int(x), int(y + sy * L)), (1, .86, .3), 7, cv2.LINE_AA)
    if t >= q_at: c = RW.dialog(c, [('WHICH ONE IS YOURS?', 46, (250, 250, 250))], t, q_at, y=1560 - 1560 + 1385, h=130, cps=30) if False else c
    return finish(c, t, foot, .45)


SC.update({'crt2': S_crt2, 'itemget2': S_itemget2, 'tablet2': S_tablet2, 'pika2': S_pika2, 'master2': S_master2, 'tvcredits': S_tvcredits, 'shop': S_shop})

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
