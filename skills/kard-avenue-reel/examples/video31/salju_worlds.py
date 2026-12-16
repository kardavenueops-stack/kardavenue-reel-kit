"""salju_worlds.py - prerender worlds for Video 31 "Kepingan Salju" (the Christmas snowflake stamp), engine v3.9.3.

Chain: worlds.py <- op16_worlds.py (op16_reel2) <- cf_worlds.py (video25) <- salju_worlds.py
python3 salju_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]   (config from env REEL or reel.json)

New worlds (all drawn in code, monochrome night + snow; colour only from the cards):
  advent    3D advent-calendar board (24 numbered doors, hinged doors swing open in true 3D, recess with a card,
            light spilling out). modes: pov (morning POV, door 1 opens), empty (door opens onto nothing),
            tour (orbit of the closed board, then doors 1-23 open one by one with a DEC counter), door24 (night, the
            last door opens slowly with light pouring out)
  cardsnow  a card pulled back out of the dark into a snowy night, glint on its stamp
  stampmac  macro camera on a card's snowflake stamp (pull-back or push-in), sparkle, label
  years     timeline track of calendar boxes 2022-2025 ticking, ending on an empty dashed 2026 slot
  vanish    archive print + country chips, then the print dissolves into snow
  binderS   cf binder3 (curling pages, frog-eye -> POV) with a soft white highlight on the snowflake cards
  search    a plain search bar types the question, card + loupe + "?"
  vstamp    top/bottom split: 2008 stamp vs 2022 stamp macros ("INSPIRED BY")
  coin      holiday card lands, a 3D coin spins in and settles in front
  storm     25 stamped cards circling in a snow vortex + DAY counter
  pikarow   four Pikachu promos land into a fan, one per year
  novcal    November 2026 wall calendar: days crossed off, stamp NO NEW CALENDAR
  chart     sealed-box price line Aug -> Nov, +105% counter, box thumbnail
  wall      stamped cards fill a wall (once per video), comment bubble
  payoff    Delibird ID hero + JP AR + Falkner's Delibird, snow, moon
  chapS     year/date slam (cf chap with own labels)
"""
import sys, os, math, json, inspect
import numpy as np, cv2
import cf_worlds as CF
from cf_worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, over, screen, card3d, text_rgba, put_rgba,
                       bg_ink, bg_noir, shuchusen, vignette, grain, cache, footer, noise, A, label, flash, put_stamp, mhit,
                       CX, CY, WHITE, eio, chip, bigtext, SC, _kf, _binder_page, _rings, _print_img, _src)
from worlds import quad_warp

INK = (.06, .06, .07)
GOLD = (1.0, .80, .48)      # warm gold light (approved Christmas accent)
RIBBON = (.50, .04, .07)    # deep-red ribbon (approved Christmas accent)


# ================================================================ shared: night + snow
def _grad():
    k = np.clip(gy / H, 0, 1)
    return np.dstack([.075 - .055 * k] * 3).astype(np.float32)


def _flakes(seed, n):
    return np.random.default_rng(seed).uniform(0, 1, (n, 5)).astype(np.float32)


def snowfall(c, t, seed=1, amt=1., wind=22., near=True):
    layers = [(int(170 * amt), 1.0, .5, 2.2, 70), (int(70 * amt), 1.8, .7, 3.8, 125)]
    if near: layers.append((int(11 * amt), 6.0, .5, 14, 230))
    for li, (n, blur, alpha, rad, spd) in enumerate(layers):
        F = cache(f'fl{seed}_{li}_{n}', lambda li=li, n=n: _flakes(seed * 10 + li, n))
        m = np.zeros((H // 2, W // 2), np.float32)
        for x, y, z, ph, wb in F:
            yy = ((y * (H + 240) + t * spd * (.7 + .6 * z)) % (H + 240)) - 120
            xx = (x * W + wind * t * (.6 + z) + 28 * math.sin(t * (.5 + wb) + ph * 6.28)) % W
            cv2.circle(m, (int(xx / 2), int(yy / 2)), max(1, int(rad * (.6 + .6 * z) / 2)), 1., -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), blur / 2 + .2)
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        c = screen(c, np.dstack([m * alpha] * 3))
    return c


def bg_snow(t, seed=1, moon=(780, 330), haze=1., amt=1., near=True):
    c = cache('sgrad', _grad).copy()
    mx, my = moon
    g = cache(f'moon{mx}_{my}', lambda: np.exp(-(((gx - mx) / 430) ** 2 + ((gy - my) / 430) ** 2)) * .20 +
              np.exp(-(((gx - mx) / 70) ** 2 + ((gy - my) / 70) ** 2)) * .35)
    c = screen(c, g[..., None] * haze * np.array(GOLD, np.float32))
    hz = cache('shaze2', lambda: noise(H, W, 300, 9, 3))
    c = screen(c, np.dstack([hz * .05] * 3))
    return snowfall(c, t, seed, amt, near=near)


def flake_icon(size, col=(1, 1, 1), w=None):
    def mk():
        s = size; m = np.zeros((s, s), np.float32); c0 = s / 2; ww = w or max(2, s // 26)
        for k in range(6):
            a = k * math.pi / 3; L = s * .46
            cv2.line(m, (int(c0), int(c0)), (int(c0 + math.cos(a) * L), int(c0 + math.sin(a) * L)), 1., ww, cv2.LINE_AA)
            for f, l in ((.55, .17), (.8, .12)):
                bx, by = c0 + math.cos(a) * L * f, c0 + math.sin(a) * L * f
                for sg in (-1, 1):
                    b = a + sg * math.pi / 4
                    cv2.line(m, (int(bx), int(by)), (int(bx + math.cos(b) * s * l), int(by + math.sin(b) * s * l)), 1., ww, cv2.LINE_AA)
        return np.dstack([np.ones((s, s, 3), np.float32) * np.array(col, np.float32), m])
    return cache(f'flake{size}{col}{w}', mk)


def sparkle(c, x, y, a, r=90):
    """4-point star glint."""
    if a <= 0: return c
    m = np.zeros((H, W), np.float32)
    for ang, L in ((0, r), (math.pi / 2, r), (math.pi / 4, r * .45), (-math.pi / 4, r * .45)):
        dx, dy = math.cos(ang) * L, math.sin(ang) * L
        cv2.line(m, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), 1., 3, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 2.2) * 1.6 + np.exp(-(((gx - x) ** 2 + (gy - y) ** 2) / (2 * (r * .18) ** 2))) * 1.2
    return screen(c, np.clip(m, 0, 1)[..., None] * a * np.array((1., .93, .78), np.float32))


def trim(im):
    ys, xs = np.where(im[..., 3] > .03)
    return im if not len(ys) else np.ascontiguousarray(im[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def chip(c, text, x, y, a, kind='real', size=34):
    """Pill badge with the text optically centred (glyph box trimmed, equal padding)."""
    if a <= 0: return c
    fg = (.04, .04, .04) if kind == 'real' else WHITE; bgc = WHITE if kind == 'real' else CF.RED
    tx = trim(text_rgba(text, size, fill=tuple(int(v * 255) for v in fg), track=4))
    th, tw = tx.shape[:2]; padv = int(size * .42); ph = th + 2 * padv; pw = tw + 2 * int(size * .8) if tw + ph > 0 else ph
    pw = max(pw, ph)
    pill = np.zeros((ph, pw, 4), np.float32); m = np.zeros((ph, pw), np.float32)
    cv2.rectangle(m, (ph // 2, 0), (pw - ph // 2, ph - 1), 1., -1)
    cv2.circle(m, (ph // 2, ph // 2), ph // 2, 1., -1, cv2.LINE_AA); cv2.circle(m, (pw - 1 - ph // 2, ph // 2), ph // 2, 1., -1, cv2.LINE_AA)
    pill[..., :3] = bgc; pill[..., 3] = m
    y0, x0 = (ph - th) // 2, (pw - tw) // 2
    pill[y0:y0 + th, x0:x0 + tw, :3] = over(pill[y0:y0 + th, x0:x0 + tw, :3], tx, tx[..., 3:4])
    sh = pill.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 8) * .7
    e = eo3(min(1, a)); s = lerp(.6, 1, e)
    c = put_rgba(c, sh, x + 3, y + 7, e, s); return put_rgba(c, pill, x, y, e, s)


def toplabel(c, txt, a, y=330, size=34):
    return label(c, txt, W / 2, y, a, size=size, track=7)


# ================================================================ 3D camera (pinhole, look-at), from cf binder3
class Cam:
    def __init__(s, tx, ty, D, pit=0., yaw=0., roll=0., fl=1500., cx=CX, cy=CY, tz=0.):
        T = np.array([tx, ty, tz]); s.C = T + D * np.array([math.sin(pit) * math.sin(yaw), math.sin(pit) * math.cos(yaw), math.cos(pit)])
        F = T - s.C; F /= np.linalg.norm(F); Uw = np.array([math.sin(roll), -math.cos(roll), 0.])
        R = np.cross(Uw, F); R /= np.linalg.norm(R); s.U = np.cross(F, R); s.F, s.R, s.fl, s.cx, s.cy = F, R, fl, cx, cy

    def proj(s, P):
        P = np.atleast_2d(np.asarray(P, np.float64)) - s.C
        zc = P @ s.F; zs = np.maximum(zc, 5.)
        return np.clip(np.stack([s.cx + s.fl * (P @ s.R) / zs, s.cy - s.fl * (P @ s.U) / zs], 1), -20000, 20000).astype(np.float32), zc

    def quad(s, c, tex, P3, shade=1., add=0., a=1.):
        dst, zc = s.proj(P3)
        if (zc < 20).any(): return c
        e_ = max(np.linalg.norm(dst[1] - dst[0]), np.linalg.norm(dst[2] - dst[1]) * tex.shape[1] / max(tex.shape[0], 1), 1.)
        lv = int(max(0, min(4, math.floor(math.log2(max(tex.shape[1] / e_, 1.) / 1.2 + 1e-6))))) if tex.shape[1] / e_ > 1.2 else 0
        if lv: tex = mip(tex, lv)
        h, w = tex.shape[:2]; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: return c
        M = cv2.getPerspectiveTransform(src, np.float32(dst - [x0, y0]))
        rgba_ = tex.shape[2] == 4
        wr = cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT if rgba_ else cv2.BORDER_REPLICATE)
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.int32(np.round((dst - [x0, y0]) * 4))], 255, cv2.LINE_AA, shift=2)
        m = (m / 255.)[..., None].astype(np.float32)
        if rgba_: m = m * wr[..., 3:4]; wr = wr[..., :3]
        c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - m * a) + (wr * shade + add) * m * a
        return c


_MIP = {}


def mip(tex, lv):
    k = (id(tex), lv)
    if k not in _MIP:
        if len(_MIP) > 400: _MIP.clear()
        m = tex
        for _ in range(lv): m = cv2.resize(m, (max(2, m.shape[1] // 2), max(2, m.shape[0] // 2)), interpolation=cv2.INTER_AREA)
        _MIP[k] = (tex, m)
    return _MIP[k][1]


def cam_at(t, keys, hand=1., cy=CY):
    """keys = [[t, [tx, ty, D, pit, yaw, roll]], ...] eased; handheld drift on top so the camera never stops."""
    v = _kf(t, keys)
    hh = lambda w_, ph: math.sin(t * w_ + ph) + .5 * math.sin(t * w_ * 2.3 + ph * 1.7)
    v[0] += 5 * hh(1.1, .3) * hand; v[1] += 4 * hh(.9, 1.1) * hand; v[4] += .006 * hh(.8, 2.) * hand; v[5] += .004 * hh(.7, .7) * hand
    return Cam(*v, cy=cy)


# ================================================================ advent calendar board
BW_, BH_ = 1200, 1800
DW, DH, GX_, GY_, BX0, BY0 = 240, 240, 32, 32, 72, 170
ROWS = [[13, 7, 21, 2], [18, 10, 4, 16], [9, 1, 23, 12], [6, 20, 14, 3], [15, 22, 11, 19], [5, 17, 8, 24]]
DOOR = {n: (BX0 + ci * (DW + GX_), BY0 + ri * (DH + GY_)) for ri, r in enumerate(ROWS) for ci, n in enumerate(r)}


def door_center(n): x0, y0 = DOOR[n]; return x0 + DW / 2, y0 + DH / 2


def _board():
    b = np.zeros((BH_, BW_, 3), np.float32) + .115
    b += noise(BH_, BW_, 40, 31, 2)[..., None] * .03 - .015
    b *= (1 - .25 * (np.linspace(0, 1, BH_)[:, None, None]))
    rng = np.random.default_rng(5)
    for _ in range(46):   # faint snowflake print
        s = int(rng.uniform(40, 110)); fi = flake_icon(s, w=2); x, y = int(rng.uniform(0, BW_ - s)), int(rng.uniform(0, BH_ - s))
        b[y:y + s, x:x + s] = over(b[y:y + s, x:x + s], fi, fi[..., 3:4] * .07)
    cv2.rectangle(b, (22, 22), (BW_ - 23, BH_ - 23), (.5, .5, .5), 2, cv2.LINE_AA)
    hd = text_rgba('DECEMBER', 46, track=22); h_, w_ = hd.shape[:2]; x, y = BW_ // 2 - w_ // 2, 82 - h_ // 2
    b[y:y + h_, x:x + w_] = over(b[y:y + h_, x:x + w_], hd, hd[..., 3:4] * .85)
    rb = np.array(RIBBON, np.float32); cv2.rectangle(b, (0, 126), (BW_, 152), tuple(float(v) for v in rb), -1)
    for sg in (-1, 1):
        cv2.ellipse(b, (BW_ // 2 + sg * 46, 132), (52, 26), sg * 18, 0, 360, tuple(float(v) for v in rb * 1.15), -1, cv2.LINE_AA)
        cv2.ellipse(b, (BW_ // 2 + sg * 46, 132), (52, 26), sg * 18, 0, 360, (.66, .08, .12), 3, cv2.LINE_AA)
    cv2.circle(b, (BW_ // 2, 136), 18, (.62, .07, .11), -1, cv2.LINE_AA)
    for n, (x0, y0) in DOOR.items():
        cv2.rectangle(b, (x0, y0), (x0 + DW, y0 + DH), (.145, .145, .15), -1)
        m = np.zeros((BH_, BW_), np.float32)
        for k in range(0, DW, 18):   # perforation dashes
            cv2.line(m, (x0 + k, y0), (x0 + min(k + 9, DW), y0), 1., 2); cv2.line(m, (x0 + k, y0 + DH), (x0 + min(k + 9, DW), y0 + DH), 1., 2)
        for k in range(0, DH, 18):
            cv2.line(m, (x0, y0 + k), (x0, y0 + min(k + 9, DH)), 1., 2); cv2.line(m, (x0 + DW, y0 + k), (x0 + DW, y0 + min(k + 9, DH)), 1., 2)
        b = b * (1 - m[..., None] * .75) + m[..., None] * .75 * .8
        nt = trim(text_rgba(str(n), 118, fill=(255, 214, 150))); nh, nw = nt.shape[:2]; xx, yy = x0 + DW // 2 - nw // 2, y0 + DH // 2 - nh // 2
        b[yy:yy + nh, xx:xx + nw] = over(b[yy:yy + nh, xx:xx + nw], nt, nt[..., 3:4] * .93)
        fi = flake_icon(40, w=2); b[y0 + 14:y0 + 54, x0 + DW - 54:x0 + DW - 14] = over(b[y0 + 14:y0 + 54, x0 + DW - 54:x0 + DW - 14], fi, fi[..., 3:4] * .55)
    return b


def board(): return cache('advent_board', _board)


def door_tex(n):
    def mk():
        x0, y0 = DOOR[n]; d = board()[y0:y0 + DH, x0:x0 + DW].copy()
        d[:3] = .55; d[-3:] = .55; d[:, :3] = .55; d[:, -3:] = .55
        return d
    return cache(f'door{n}', mk)


def door_back():
    def mk():
        d = np.zeros((DH, DW, 3), np.float32) + .2; d += noise(DH, DW, 20, 3, 2)[..., None] * .04
        cv2.rectangle(d, (10, 10), (DW - 11, DH - 11), (.28, .28, .28), 2); return d
    return cache('doorback', mk)


def recess_tex(card=None, glow=1.):
    def mk():
        r = np.zeros((DH, DW, 3), np.float32) + .02
        v = np.minimum.outer(np.minimum(np.arange(DH), DH - 1 - np.arange(DH)), np.minimum(np.arange(DW), DW - 1 - np.arange(DW))).astype(np.float32)
        r += (np.clip(v / 60, 0, 1) * .10)[..., None]
        r += np.exp(-(((np.arange(DH)[:, None] - DH / 2) / 70) ** 2 + ((np.arange(DW)[None] - DW / 2) / 70) ** 2))[..., None] * .22 * glow * np.array(GOLD, np.float32)
        if card:
            ch = int(DH * .86); im = rgba(card, ch); cw = im.shape[1]; xx, yy = DW // 2 - cw // 2, DH // 2 - ch // 2
            r[yy:yy + ch, xx:xx + cw] = over(r[yy:yy + ch, xx:xx + cw], im, im[..., 3:4])
        return r
    return cache(f'recess{card}{glow}', mk)


BD = 110   # board thickness


def side_tex():
    def mk():
        s_ = np.zeros((BH_, BD, 3), np.float32) + .10; s_ += noise(BH_, BD, 20, 7, 2)[..., None] * .03
        s_[126:152] = np.array(RIBBON, np.float32) * .85; return s_
    return cache('sidetex', mk)


def top_tex():
    def mk():
        s_ = np.zeros((BD, BW_, 3), np.float32) + .16; s_[:, 584:616] = np.array(RIBBON, np.float32); return s_
    return cache('toptex', mk)


BULBS = [(x, 6) for x in np.linspace(30, BW_ - 30, 15)] + [(BW_ - 6, y) for y in np.linspace(60, BH_ - 60, 20)] + [(6, y) for y in np.linspace(60, BH_ - 60, 20)]


def draw_board(c, cam, opens=None, cards=None, shade=1., t=0., lights=1.):
    C_ = cam.C
    if C_[0] > BW_: c = cam.quad(c, side_tex(), [[BW_, 0, 0], [BW_, 0, -BD], [BW_, BH_, -BD], [BW_, BH_, 0]], shade * .6)
    if C_[0] < 0: c = cam.quad(c, np.ascontiguousarray(side_tex()[:, ::-1]), [[0, 0, -BD], [0, 0, 0], [0, BH_, 0], [0, BH_, -BD]], shade * .6)
    if C_[1] < 0: c = cam.quad(c, top_tex(), [[0, 0, -BD], [BW_, 0, -BD], [BW_, 0, 0], [0, 0, 0]], shade * .8)
    if C_[1] > BH_: c = cam.quad(c, top_tex(), [[0, BH_, 0], [BW_, BH_, 0], [BW_, BH_, -BD], [0, BH_, -BD]], shade * .45)
    c = cam.quad(c, board(), [[0, 0, 0], [BW_, 0, 0], [BW_, BH_, 0], [0, BH_, 0]], shade)
    if lights:   # warm fairy lights along the frame, twinkling
        P, z = cam.proj([[x, y, 4] for x, y in BULBS]); m = np.zeros((H // 2, W // 2), np.float32)
        for i, (p, zz) in enumerate(zip(P, z)):
            if zz < 30: continue
            r = max(1.5, 3200 / zz); a = .65 + .35 * math.sin(t * 3.1 + i * 1.7)
            cv2.circle(m, (int(p[0] / 2), int(p[1] / 2)), int(max(1, r / 2)), a, -1, cv2.LINE_AA)
        m = cv2.resize(m, (W, H)); g = cv2.GaussianBlur(m, (0, 0), 9) * 1.4 + m
        c = screen(c, np.clip(g, 0, 1)[..., None] * np.array(GOLD, np.float32) * lights)
    for n, a in (opens or {}).items():
        if a <= 0.002: continue
        x0, y0 = DOOR[n]
        c = cam.quad(c, recess_tex((cards or {}).get(n)), [[x0, y0, -1], [x0 + DW, y0, -1], [x0 + DW, y0 + DH, -1], [x0, y0 + DH, -1]], shade)
        ca, sa = math.cos(a), math.sin(a)
        P = [[x0, y0, 0], [x0 + DW * ca, y0, DW * sa], [x0 + DW * ca, y0 + DH, DW * sa], [x0, y0 + DH, 0]]
        if a < math.pi / 2: c = cam.quad(c, door_tex(n), P, shade * (.7 + .3 * ca))
        else: c = cam.quad(c, np.ascontiguousarray(door_back()[:, ::-1]), P, shade * (.55 + .25 * abs(ca)))
    return c


def S_advent(t, dur=3.0, mode='pov', door=1, open_at=2.4, open_dur=.8, seq=(2.1, 4.5), cards=(), card=None,
             foot=('', ''), counter=None, lab=None):
    opens = {}; cmap = {}; shade = 1.; dim = 0.
    if mode == 'pov':
        cx_, cy_ = door_center(door)
        keys = [[0, [cx_ + 120, cy_ + 40, 1500, -.36, .34, .02]], [dur, [cx_ + 10, cy_ - 6, 760, -.14, .12, 0.]]]
        opens[door] = math.radians(108) * eio(prog(t, open_at, open_at + open_dur)); cmap[door] = card
    elif mode == 'empty':
        cx_, cy_ = door_center(door)
        keys = [[0, [cx_ - 40, cy_ - 30, 980, -.12, -.10, 0]], [dur, [cx_, cy_, 760, -.05, -.02, 0]]]
        opens[door] = math.radians(112) * eio(prog(t, open_at, open_at + open_dur)); shade = .8
    elif mode == 'tour':
        keys = [[0, [600, 880, 2900, .42, .52, .03]], [seq[0], [600, 870, 2450, .12, .16, 0]], [dur, [600, 860, 2350, .05, .04, 0]]]
        for i in range(1, 24):
            st = lerp(seq[0], seq[1], (i - 1) / 22)
            opens[i] = math.radians(104) * eio(prog(t, st, st + .32)); cmap[i] = cards[(i - 1) % len(cards)] if cards else None
    elif mode == 'door24':
        cx_, cy_ = door_center(24)
        keys = [[0, [600, 860, 2350, .05, .04, 0]], [open_at, [cx_ - 60, cy_ - 80, 1250, .10, -.10, 0]], [dur, [cx_, cy_, 800, .06, -.05, 0]]]
        for i in range(1, 24): opens[i] = math.radians(104); cmap[i] = cards[(i - 1) % len(cards)] if cards else None
        opens[24] = math.radians(100) * eio(prog(t, open_at, open_at + open_dur)); cmap[24] = card
    cam = cam_at(t, keys, cy=960 if mode in ('door24', 'empty') else CY)
    c = bg_snow(t, seed=3, moon=(820, 300), haze=.6, amt=.5, near=False) * .8
    sh = np.zeros((H, W), np.float32)   # soft shadow of the board on the dark behind
    P, _ = cam.proj([[30, 40, -BD], [BW_ + 30, 40, -BD], [BW_ + 30, BH_ + 40, -BD], [30, BH_ + 40, -BD]])
    cv2.fillPoly(sh, [np.int32(P + [30, 40])], 1.); c = c * (1 - .6 * cv2.GaussianBlur(sh, (0, 0), 40)[..., None])
    c = draw_board(c, cam, opens, cmap, shade, t)
    # light spilling from opened doors
    for n, a in opens.items():
        if a <= 0: continue
        p, _ = cam.proj([door_center(n) + (0,)])
        k = min(1., a / 1.2) * (1.05 if (mode == 'door24' and n == 24) else .7 if mode == 'pov' else .25)
        if mode == 'empty': k = .18 * min(1., a / 1.2)
        r = 210 if (mode != 'tour' and not (mode == 'door24' and n != 24)) else 90
        lc = np.array((.75, .8, .9) if mode == 'empty' else GOLD, np.float32)
        c = screen(c, np.exp(-(((gx - p[0, 0]) / r) ** 2 + ((gy - p[0, 1]) / r) ** 2))[..., None] * k * lc)
        if mode == 'door24' and n == 24 and a > .2:   # light rays pouring out
            ang = np.arctan2(gy - p[0, 1], gx - p[0, 0]); rays = (.5 + .5 * np.sin(ang * 14 + t * 1.5)) ** 6
            dd = np.sqrt((gx - p[0, 0]) ** 2 + (gy - p[0, 1]) ** 2)
            c = screen(c, (rays * np.exp(-dd / 700) * .4 * min(1, (a - .2) / 1.2))[..., None] * np.array(GOLD, np.float32))
    if mode == 'empty' and opens[door] > .3:   # cold dust drifting out of the empty slot
        p, _ = cam.proj([door_center(door) + (20,)]); rng = np.random.default_rng(4); m = np.zeros((H, W), np.float32)
        for i in range(90):
            u = (rng.uniform(0, 1) + (t - open_at) * .35 * rng.uniform(.5, 1.5)) % 1
            x = p[0, 0] + rng.normal(0, 70) + u * 260 * rng.uniform(-1, 1); y = p[0, 1] + rng.normal(0, 70) - u * 200
            cv2.circle(m, (int(x), int(y)), int(rng.uniform(1, 3)), (1 - u) * .9, -1, cv2.LINE_AA)
        c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 1.2)] * 3))
        c = c * .95 + c.mean(2, keepdims=True) * .05
    # depth of field around the screen centre
    if mode in ('pov', 'empty', 'door24'):
        dd = np.sqrt((gx - CX) ** 2 + ((gy - CY) * .8) ** 2); dm = np.clip((dd - 430) / 500, 0, 1)[..., None]
        c = c * (1 - dm) + cv2.GaussianBlur(c, (0, 0), 6) * dm
    c = snowfall(c, t + 3, seed=8, amt=.35)   # snow in front of the lens
    if counter:   # [prefix, label, y]
        n_open = sum(1 for a in opens.values() if a > .8)
        if t > seq[0] - .1: c = bigtext(c, f'{counter[0]} {max(1, n_open):02d}', W / 2, counter[2], 1., size=84, track=8)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)), y=lab[2] if len(lab) > 2 else 330)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)


# ================================================================ card out of the dark into the snow
def card_point(front, u, v):
    """screen position of card-fraction (u, v) on a card3d quad (front corners TL TR BR BL)."""
    Mp = cv2.getPerspectiveTransform(np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]), np.float32(front))
    p = cv2.perspectiveTransform(np.float32([[[u, v]]]), Mp)[0, 0]; return float(p[0]), float(p[1])


def S_cardsnow(t, dur=2.3, img='c01.png', stamp=(.86, .45), glint=(1.2, 1.7), foot=('', ''), lab=None):
    c = bg_snow(t, seed=2, moon=(820, 280))
    e = eo3(prog(t, 0, 1.1))
    h = lerp(2300, 1040, e) + 50 * prog(t, 1.1, dur)
    y = lerp(1100, 880, e)
    c, fr = card3d(c, img, CX + lerp(-80, 0, e), y, int(h), lerp(.34, -.04, eio(prog(t, 0, dur))), lerp(.12, .03, e), lerp(-.03, 0, e),
                   t=t, thick=8, shadow=.6, glow=(.30, .30, .33), sweep=lerp(-.4, 1.4, prog(t, .5, dur)))
    c = c * lerp(.25, 1., eo3(prog(t, 0, .45)))
    sx, sy = card_point(fr, *stamp)
    g = math.sin(math.pi * prog(t, glint[0], glint[1]))
    c = sparkle(c, sx, sy, g, r=110)
    c = snowfall(c, t + 5, seed=9, amt=.3)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)))
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ macro on the snowflake stamp
def _plate(img, k=3.0):
    def mk():
        im = rgba(img); h, w = im.shape[:2]; s = (1400 * k) / h if h < 1400 * k else 1.
        p = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
        b = cv2.GaussianBlur(p[..., :3], (0, 0), 2.2); p[..., :3] = np.clip(p[..., :3] * 1.45 - b * .45, 0, 1)
        return p
    return cache(f'plate{img}{k}', mk)


def plate_view(c, img, u, v, zoom, rot=0., cxs=CX, cys=CY, out=(W, H), shadow=True):
    """Card plate drawn so card-fraction (u, v) lands on (cxs, cys); zoom = card height / 1050 px."""
    p = _plate(img); ph, pw = p.shape[:2]; s = 1050 * zoom / ph
    M = cv2.getRotationMatrix2D((u * pw, v * ph), rot, s); M[0, 2] += cxs - u * pw; M[1, 2] += cys - v * ph
    w = cv2.warpAffine(p, M, out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(w[..., 3], 30, 0), 18, 1), (0, 0), 26)[..., None]
        c = c * (1 - .6 * sh)
    return over(c, w, w[..., 3:4]), M


def _kz(path, t):
    if t <= path[0][0]: return path[0][1:]
    for a, b in zip(path, path[1:]):
        if t <= b[0]:
            e = eio((t - a[0]) / (b[0] - a[0])); u, v, z, r = [lerp(p, q, e) for p, q in zip(a[1:], b[1:])]
            z = math.exp(lerp(math.log(a[3]), math.log(b[3]), e)); return [u, v, z, r]
    return path[-1][1:]


def S_stampmac(t, dur=2.0, img='c07.png', stamp=(.86, .45), keys=(), glints=(), labs=(), foot=('', ''), drop=None, chipq=None):
    """keys = [[t, u, v, zoom, rot], ...]; drop = t0 -> card slams in from above at full view."""
    c = bg_snow(t, seed=4, moon=(300, 330), haze=.7, amt=.6, near=False)
    u, v, z, r = _kz(keys, t)
    z *= 1 + .015 * t; r += .4 * math.sin(t * .7)
    yoff = 0; sc_ = 1.
    if drop is not None:
        e = eo3(prog(t, drop, drop + .28)); yoff = lerp(-260, 0, e); sc_ = lerp(1.25, 1, e)
    c, M = plate_view(c, img, u, v, z * sc_, r, CX, CY + yoff)
    if drop is not None: c = mhit(c, t, drop + .24, .5)
    p = _plate(img); sx = M[0, 0] * stamp[0] * p.shape[1] + M[0, 1] * stamp[1] * p.shape[0] + M[0, 2]
    sy = M[1, 0] * stamp[0] * p.shape[1] + M[1, 1] * stamp[1] * p.shape[0] + M[1, 2]
    for g0, g1 in glints: c = sparkle(c, sx, sy, math.sin(math.pi * prog(t, g0, g1)), r=150)
    # moving light across the macro
    d = (gx / W * .7 + gy / H * .5) - ((t * .5) % 1.8 - .3); c = screen(c, np.dstack([np.exp(-(d / .08) ** 2) * .12] * 3))
    c = vignette(c, .55)
    for L in labs: c = toplabel(c, L[0], eo3(prog(t, L[1], L[1] + .3)) * (1 - prog(t, L[2], L[2] + .2) if len(L) > 2 and L[2] else 1))
    if chipq: c = chip(c, chipq[0], W / 2, chipq[2] if len(chipq) > 2 else 1360, prog(t, chipq[1], chipq[1] + .2))
    c = grain(c, t)
    return footer(c, *foot)


# ================================================================ timeline of calendar boxes
def box_icon(year, kind='full'):
    def mk():
        bw_, bh_ = 400, 540; im = np.zeros((bh_ + 120, bw_, 4), np.float32)
        m = np.zeros((bh_ + 120, bw_), np.float32)
        if kind == 'full':
            cv2.rectangle(m, (6, 6), (bw_ - 7, bh_ - 7), 1., -1)
            im[..., :3] = .17; im[..., 3] = m
            lm = np.zeros_like(m); cv2.rectangle(lm, (6, 6), (bw_ - 7, bh_ - 7), 1., 3, cv2.LINE_AA)
            for r in range(6):
                for cl in range(4):
                    x0, y0 = 38 + cl * 84, 120 + r * 66; cv2.rectangle(lm, (x0, y0), (x0 + 70, y0 + 54), 1., 2, cv2.LINE_AA)
            im[..., :3] = im[..., :3] * (1 - lm[..., None] * .8) + lm[..., None] * .8 * .85
            fi = flake_icon(76, w=3); im[24:100, bw_ // 2 - 38:bw_ // 2 + 38] = np.dstack([over(im[24:100, bw_ // 2 - 38:bw_ // 2 + 38, :3], fi, fi[..., 3:4]), np.ones((76, 76, 1), np.float32)])
        else:
            for k in range(0, 2 * (bw_ + bh_), 30):   # dashed outline
                for a_, b_ in ((k, k + 16),):
                    def pt(s):
                        s %= 2 * (bw_ + bh_)
                        if s < bw_: return (6 + s * (bw_ - 12) / bw_, 6)
                        s -= bw_
                        if s < bh_: return (bw_ - 7, 6 + s * (bh_ - 12) / bh_)
                        s -= bh_
                        if s < bw_: return (bw_ - 7 - s * (bw_ - 12) / bw_, bh_ - 7)
                        s -= bw_; return (6, bh_ - 7 - s * (bh_ - 12) / bh_)
                    p0, p1 = pt(a_), pt(b_); cv2.line(m, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), 1., 4, cv2.LINE_AA)
            im[..., :3] = .75; im[..., 3] = m
            q = trim(text_rgba('?', 230)); qh, qw = q.shape[:2]; y0, x0 = bh_ // 2 - qh // 2, bw_ // 2 - qw // 2
            im[y0:y0 + qh, x0:x0 + qw] = np.dstack([over(im[y0:y0 + qh, x0:x0 + qw, :3], q, q[..., 3:4]), np.maximum(im[y0:y0 + qh, x0:x0 + qw, 3:], q[..., 3:] * .9)])
        yt = trim(text_rgba(year, 92, track=4)); th, tw = yt.shape[:2]; y0, x0 = bh_ + 30, bw_ // 2 - tw // 2
        sub = im[y0:y0 + th, x0:x0 + tw]; sub[..., :3] = over(sub[..., :3], yt, yt[..., 3:4]); sub[..., 3] = np.maximum(sub[..., 3], yt[..., 3])
        return im
    return cache(f'box{year}{kind}', mk)


def tick_icon(s=90):
    def mk():
        m = np.zeros((s, s), np.float32); cv2.circle(m, (s // 2, s // 2), s // 2 - 3, 1., -1, cv2.LINE_AA)
        k = np.zeros((s, s), np.float32); cv2.polylines(k, [np.int32([[s * .27, s * .52], [s * .44, s * .68], [s * .74, s * .34]])], False, 1., max(3, s // 12), cv2.LINE_AA)
        im = np.zeros((s, s, 4), np.float32); im[..., :3] = .97; im[..., :3] = im[..., :3] * (1 - k[..., None]) + k[..., None] * .05; im[..., 3] = m
        return im
    return cache(f'tick{s}', mk)


def S_years(t, dur=4.0, years=('2022', '2023', '2024', '2025'), ticks=(.5, 1.1, 1.7, 2.3), empty_at=2.9, foot=('', '')):
    c = bg_snow(t, seed=6, moon=(540, 260), haze=.5, amt=.6)
    n = len(years) + 1; gap = 700
    camx = lerp(0, gap * (n - 1), eio(prog(t, 0, empty_at + .2))) + 14 * math.sin(t * .9) * (1 - prog(t, empty_at - .3, empty_at + .2))
    items = []
    for i in range(n):
        x = CX + i * gap - camx; d = abs(x - CX) / 900
        sc = lerp(1.3, .85, min(d, 1)); a = lerp(1., .25, min(d, 1))
        items.append((d, i, x, sc, a))
    for d, i, x, sc, a in sorted(items, reverse=True):
        if i < len(years):
            lit = prog(t, ticks[i], ticks[i] + .2)
            im = box_icon(years[i]).copy(); im[..., :3] *= lerp(.55, 1.05, lit)
            c = put_rgba(c, cv2.GaussianBlur(np.dstack([np.zeros(im.shape[:2] + (3,), np.float32), im[..., 3:]]), (0, 0), 20), x + 14, 900, a * .8, sc)
            c = put_rgba(c, im, x, 880, a, sc)
            if lit > 0:
                tk = tick_icon(); e = eo3(lit); c = put_rgba(c, tk, x + 160 * sc, 880 - 300 * sc, a * e, sc * lerp(1.6, 1, e))
        else:
            ea = eo3(prog(t, empty_at - .3, empty_at + .2)); fl_ = .8 + .2 * math.sin(t * 9)
            c = put_rgba(c, box_icon('2026', 'empty'), x, 880, a * ea * fl_, sc * lerp(1.15, 1., ea))
    c = vignette(c, .55)
    c = grain(c, t)
    return footer(c, *foot)


# ================================================================ archive print dissolves into snow
def S_vanish(t, dur=2.7, img='a12.png', h=520, countries=('CANADA', 'GERMANY', 'NORWAY', 'BELGIUM', 'NETHERLANDS'), at=.15, gap=.16, vanish_at=1.9,
             foot=('', '')):
    c = bg_snow(t, seed=7, moon=(800, 300), haze=.6)
    pr, bh = _print_img(img, h); ph, pw = pr.shape[:2]
    p = eio(t / dur)
    vm = prog(t, vanish_at, vanish_at + .8)
    if vm > 0:
        nz = cache('vn_' + img, lambda: cv2.resize(noise(ph, pw, 30, 13, 3), (pw, ph)))
        thr = vm * 1.15 - .05 + (np.linspace(0, 1, pw)[None] * .25)
        keep = np.clip((nz - thr) * 12, 0, 1); edge = np.clip(1 - np.abs(nz - thr) * 16, 0, 1) * (vm > 0)
        pr = pr.copy(); pr[..., :3] = screen(pr[..., :3], np.dstack([edge] * 3)); pr[..., 3] *= keep
    c, q = card3d(c, None, CX + lerp(-10, 10, p), 820, ph, lerp(.12, -.06, p), lerp(.06, .02, p), lerp(-.03, .02, p), img=pr, thick=3,
                  shadow=.7 * (1 - vm), sweep=lerp(-.4, 1.4, prog(t, .1, 1.8)))
    pos = [(250, 430), (820, 470), (210, 1200), (850, 1160), (540, 1290)]
    for i, (nm, (x, y)) in enumerate(zip(countries, pos)):
        a = prog(t, at + i * gap, at + i * gap + .2) * (1 - prog(t, vanish_at + .1 + i * .05, vanish_at + .45 + i * .05))
        c = chip(c, nm, x, y - 30 * prog(t, vanish_at, vanish_at + .6), a, 'real', 32)
    if vm > 0:   # flakes released from the print
        rng = np.random.default_rng(12); m = np.zeros((H, W), np.float32)
        for i in range(260):
            sx, sy = rng.uniform(q[:, 0].min(), q[:, 0].max()), rng.uniform(q[:, 1].min(), q[:, 1].max())
            st = rng.uniform(0, .7); u = max(0., (t - vanish_at - st))
            if u <= 0 or rng.uniform() > vm * 1.3: continue
            x = sx + u * rng.uniform(80, 260) + 30 * math.sin(u * 4 + i); y = sy - u * rng.uniform(60, 220)
            cv2.circle(m, (int(x), int(y)), int(rng.uniform(2, 5)), max(0., 1 - u * .8), -1, cv2.LINE_AA)
        c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 1.5)] * 3))
    c = snowfall(c, t + 2, seed=11, amt=.3)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ binder: cf binder3, highlight the snowflake cards
_src_b = inspect.getsource(CF.S_binder3)
_src_b = (_src_b.replace('def S_binder3(', 'def S_binderS(')
          .replace("cache('pg_back3', lambda: _rings(np.ascontiguousarray(_binder_page(['back_official_c.png'] * 9)[0][:, ::-1])) * .9)",
                   "cache('pg_backS' + '_'.join(backs), lambda: _rings(np.ascontiguousarray(_binder_page(list(backs))[0][:, ::-1])) * .9)")
          .replace("foot=('YOUR COLLECTION', 'HOW MANY ARE REAL?')):", "foot=('', ''), backs=()):")
          .replace('if g0 <= t <= g0 + .26:', 'if False:')
          .replace('c = c + np.array(RED, np.float32) * .35 * fl_', 'c = c + np.array(GLOW, np.float32) * .16 * fl_')
          .replace('if fl_ > .3:', 'if False:')
          .replace('np.array(RED, np.float32) * a * dk', 'np.array(GLOW, np.float32) * a * dk')
          .replace("c = put_stamp(c, 'FAKE',", "c = c if True else put_stamp(c, 'FAKE',")
          .replace('* .22 * mask * dk', '* .45 * mask * dk')
          .replace('pit = lerp(1.20, .10, e1)', 'pit = lerp(.62, .12, e1)')
          .replace('D = lerp(2500, 1300, e1)', 'D = lerp(1750, 1300, e1)')
          .replace('yaw = lerp(.28, .02, e1)', 'yaw = lerp(.16, .02, e1)'))
GLOW = (1.0, .97, .9)
_ns = dict(CF.__dict__); _ns['GLOW'] = GLOW
exec(_src_b, _ns)
_S_binder_raw = _ns['S_binderS']


def S_binderS(t, dur=3.6, glints=(), **k):
    c = _S_binder_raw(t, dur=dur, **k)
    c = snowfall(c * .97, t, seed=14, amt=.25, near=False)
    return c


# ================================================================ search bar question
def S_search(t, dur=2.7, q='snowflake on pokemon card?', type_=(.15, 1.6), img='c01.png', stamp=(.86, .45), q_at=1.7, foot=('', '')):
    c = bg_snow(t, seed=15, moon=(820, 260), haze=.5, amt=.5, near=False) * .85
    # card below, dimmed, with a loupe ring on the stamp
    e = eo3(prog(t, 0, .6))
    c, fr = card3d(c, img, CX + 20, 1050 + lerp(60, 0, e), 760, lerp(.22, .06, eio(t / dur)), .05, -.04, t=t, thick=6, shadow=.6, alpha=e,
                   sweep=lerp(-.4, 1.4, prog(t, .3, dur)))
    sx, sy = card_point(fr, *stamp)
    a = eo3(prog(t, q_at, q_at + .25))
    if a > 0:
        m = np.zeros((H, W), np.float32); cv2.circle(m, (int(sx), int(sy)), int(lerp(150, 70, a)), 1., 6, cv2.LINE_AA)
        c = c * (1 - m[..., None] * a) + m[..., None] * a * .98
        c = sparkle(c, sx, sy, a * (.6 + .4 * math.sin(t * 8)), r=70)
        c = bigtext(c, '?', sx + 150, sy - 120, a, size=200, track=0)
    # the search bar (plain, unbranded)
    by = 470; bx0, bx1 = 70, W - 70; bh = 116
    bar = np.zeros((H, W), np.float32); cv2.rectangle(bar, (bx0 + bh // 2, by - bh // 2), (bx1 - bh // 2, by + bh // 2), 1., -1)
    cv2.circle(bar, (bx0 + bh // 2, by), bh // 2, 1., -1, cv2.LINE_AA); cv2.circle(bar, (bx1 - bh // 2, by), bh // 2, 1., -1, cv2.LINE_AA)
    ab = eo3(prog(t, 0, .25)); sh = cv2.GaussianBlur(bar, (0, 0), 18)
    c = c * (1 - (sh * .6 * ab)[..., None]); c = c * (1 - (bar * ab)[..., None]) + (bar * ab)[..., None] * .96
    mg = np.zeros((H, W), np.float32); cv2.circle(mg, (bx0 + 66, by - 6), 20, 1., 5, cv2.LINE_AA); cv2.line(mg, (bx0 + 80, by + 9), (bx0 + 96, by + 25), 1., 6, cv2.LINE_AA)
    c = c * (1 - (mg * ab)[..., None] * .8)
    n = int(len(q) * prog(t, type_[0], type_[1])); txt = q[:n]
    if txt:
        tx = text_rgba(txt, 46, fill=(20, 20, 22)); c = put_rgba(c, tx, bx0 + 130 + tx.shape[1] / 2, by + 2, ab)
        cw = bx0 + 130 + tx.shape[1] - 20
    else: cw = bx0 + 140
    if (t * 2.2) % 1 < .55 or n < len(q):
        cv2.line(c, (int(cw), by - 30), (int(cw), by + 30), (.1, .1, .12), 4)
    # result skeleton lines
    for i in range(3):
        a2 = prog(t, type_[1] + .05 + i * .08, type_[1] + .3 + i * .08)
        if a2 <= 0: continue
        y = by + 120 + i * 46; w_ = [760, 620, 700][i]; sh_ = .35 + .1 * math.sin(t * 6 + i)
        cv2.rectangle(c, (bx0 + 40, y), (bx0 + 40 + int(w_ * a2), y + 20), (sh_, sh_, sh_ + .02), -1)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)


# ================================================================ 2008 stamp vs 2022 stamp
def S_vstamp(t, dur=2.0, top=('c01.png', (.86, .45), 3.4, '2008'), bot=('c16.png', (.855, .40), 2.3, '2022'), mid='INSPIRED BY', foot=('', '')):
    c = np.zeros((H, W, 3), np.float32) + .04
    hh = H // 2
    for j, (img, (u, v), z, yr) in enumerate((top, bot)):
        half = bg_snow(t + j, seed=20 + j, moon=(800, 300), haze=.5, amt=.4, near=False)[:hh] * .8
        dz = 1 + .06 * eio(t / dur); du = (.012 if j == 0 else -.012) * eio(t / dur)
        cy_ = 520 if j == 0 else 1250 - hh
        half, _ = plate_view(np.ascontiguousarray(half), img, u + du, v, z * dz, .6 * math.sin(t * .6 + j), CX, cy_, out=(W, hh), shadow=False)
        # glint
        half_full = np.zeros((H, W, 3), np.float32); half_full[:hh] = half
        g = math.sin(math.pi * prog(t, .35 + j * .5, .95 + j * .5))
        half_full = sparkle(half_full, CX, cy_, g, r=130)
        c[j * hh:(j + 1) * hh] = half_full[:hh]
    cv2.line(c, (0, hh), (W, hh), (.96, .96, .96), 4)
    c = vignette(c, .5)
    c = bigtext(c, '2008', 230, 420, eo3(prog(t, .05, .3)), size=110, track=6)
    c = bigtext(c, '2022', 230, hh + 120, eo3(prog(t, .45, .7)), size=110, track=6)
    c = chip(c, mid, W / 2, hh, eo3(prog(t, .7, .9)), 'real', 34)
    c = grain(c, t)
    return footer(c, *foot)


# ================================================================ Delibird card + coin
def S_coin(t, dur=3.3, card='c15.png', coin='c14.png', hit_at=.12, coin_at=2.3, foot=('', ''), lab=None):
    c = bg_snow(t, seed=21, moon=(820, 280), haze=.8)
    e = eo3(prog(t, hit_at, hit_at + .3))
    c, fr = card3d(c, card, CX - 110 + 20 * eio(t / dur), 800 + lerp(-200, 0, e), 900, lerp(.20, .08, eio(t / dur)), .04, -.035,
                   t=t, thick=8, shadow=.6, alpha=e, glow=(.3, .3, .32), sweep=lerp(-.4, 1.4, prog(t, hit_at + .2, coin_at)))
    c = mhit(c, t, hit_at + .26, .45)
    ce = prog(t, coin_at, coin_at + .55)
    if ce > 0:
        ee = eo3(ce); R = 185
        x = lerp(1000, 810, ee); y = lerp(300, 1110, ee) - 60 * math.sin(math.pi * ce)
        spin = lerp(4.5 * math.pi, 0, ee) + .25 * math.sin(t * 1.3) * (ce >= 1)
        sx_ = max(.06, abs(math.cos(spin)))
        im = rgba(coin, 2 * R)
        for k in range(12, 0, -1):   # rim thickness
            rim = np.zeros((H, W), np.float32)
            cv2.ellipse(rim, (int(x + k * 1.5 * math.copysign(1, math.sin(spin) + 1e-6)), int(y + k * .6)), (int(R * sx_), R), 0, 0, 360, 1., -1, cv2.LINE_AA)
            c = c * (1 - rim[..., None]) + rim[..., None] * (.25 + .02 * k)
        face = cv2.resize(im, (max(4, int(2 * R * sx_)), 2 * R), interpolation=cv2.INTER_AREA)
        if math.cos(spin) < 0: face = face[:, ::-1]
        sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (int(x + 24), int(y + 34)), (int(R * sx_), R), 0, 0, 360, 1., -1); sh = cv2.GaussianBlur(sh, (0, 0), 20)
        c = c * (1 - .55 * sh[..., None])
        c = put_rgba(c, face, x, y, 1.)
        c = sparkle(c, x - R * .35 * sx_, y - R * .45, math.sin(math.pi * prog(t, coin_at + .5, coin_at + 1.0)), r=90)
        sk = (1 - prog(t, coin_at + .52, coin_at + .75)) * (t > coin_at + .52); c = np.roll(c, int(8 * sk * math.sin(t * 90)), 0) if sk else c
    c = snowfall(c, t + 4, seed=22, amt=.3)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)))
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ 25 days: cards in a snow vortex + counter
def S_storm(t, dur=2.2, cards=(), n=25, cnt=(.15, 1.7), foot=('', '')):
    c = bg_snow(t, seed=23, moon=(540, 860), haze=.9, amt=.9)
    items = []
    for i in range(n):
        ang = 2 * math.pi * i / n + t * .85; z = math.sin(ang)
        x = CX + math.cos(ang) * 470; y = 900 + (i - n / 2) * 22 + 60 * math.sin(ang * 2 + i)
        items.append((z, i, x, y))
    for z, i, x, y in sorted(items):
        s = lerp(.5, 1.05, (z + 1) / 2); hh = int(300 * s)
        im = rgba(cards[i % len(cards)], hh).copy()
        dk = lerp(.35, 1., (z + 1) / 2); im[..., :3] *= dk
        if z < -.3: im = cv2.GaussianBlur(im, (0, 0), 3)
        M = cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), 18 * math.sin(i * 1.7 + t), 1.)
        im = cv2.warpAffine(im, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
        c = put_rgba(c, im, x, y, 1.)
    k = int(round(lerp(1, 25, eio(prog(t, *cnt)))))
    c = c * (1 - .35 * np.exp(-(((gx - CX) / 420) ** 2 + ((gy - 860) / 260) ** 2)))[..., None]
    c = bigtext(c, f'{k:02d}', CX, 800, 1., size=330, track=-4)
    c = label(c, 'DAYS OF SURPRISES', CX, 1010, eo3(prog(t, .2, .5)), size=40, track=10)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ Pikachu every year
def S_pikarow(t, dur=2.3, cards=('c16.png', 'c17.png', 'c18.png', 'c19.png'), years=('2022', '2023', '2024', '2025'), at=.12, gap=.3, foot=('', '')):
    c = bg_snow(t, seed=24, moon=(540, 300), haze=.7)
    push = 1 + .05 * eio(t / dur)
    n = len(cards)
    for i, (cd, yr) in enumerate(zip(cards, years)):
        st = at + i * gap; e = eo3(prog(t, st, st + .3))
        if e <= 0: continue
        off = i - (n - 1) / 2; x = CX + off * 200 * push; y = 880 + abs(off) * 30
        roll = math.radians(off * 6); h = int(500 * push)
        c, fr = card3d(c, cd, x, y + lerp(-320, 0, e), h, -.05 * off, .03, roll, t=t, thick=7, shadow=.6, alpha=min(1, e * 1.5),
                       sweep=lerp(-.4, 1.4, prog(t, st + .2, st + 1.4)))
        c = chip(c, yr, x, 1240 + abs(off) * 30, prog(t, st + .15, st + .35), 'real', 36)
    c = flash(c, CX, 880, 1 - prog(t, at, at + .25), k=.25)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ November 2026 wall calendar
def _cal_page(t, cross=(.2, 1.9), days=30, first=0, circle_at=1.9):
    PW_, PH_ = 880, 1040; p = np.zeros((PH_, PW_, 4), np.float32); p[..., :3] = .95; p[..., 3] = 1
    p[..., :3] -= noise(PH_, PW_, 30, 4, 2)[..., None] * .03
    p[:170, :, :3] = .08
    for k, (txt, s, y, x) in enumerate((('NOVEMBER', 92, 92, PW_ / 2), )):
        tx = text_rgba(txt, s, track=10); th, tw = tx.shape[:2]; y0, x0 = int(y - th / 2), int(x - tw / 2)
        p[y0:y0 + th, x0:x0 + tw, :3] = over(p[y0:y0 + th, x0:x0 + tw, :3], tx, tx[..., 3:4])
    yr = text_rgba('2026', 40, fill=(140, 140, 140), track=12); th, tw = yr.shape[:2]; y0, x0 = 140 - th // 2, PW_ // 2 - tw // 2
    p[y0:y0 + th, x0:x0 + tw, :3] = over(p[y0:y0 + th, x0:x0 + tw, :3], yr, yr[..., 3:4])
    cw, chh, gx0, gy0 = 112, 128, 48, 250
    for i, dn in enumerate('SMTWTFS'):
        tx = text_rgba(dn, 30, fill=(90, 90, 90)); th, tw = tx.shape[:2]; x0 = int(gx0 + i * cw + cw / 2 - tw / 2)
        p[gy0 - 40 - th // 2:gy0 - 40 - th // 2 + th, x0:x0 + tw, :3] = over(p[gy0 - 40 - th // 2:gy0 - 40 - th // 2 + th, x0:x0 + tw, :3], tx, tx[..., 3:4])
    for d in range(1, days + 1):
        k = first + d - 1; r, col = divmod(k, 7); x, y = gx0 + col * cw, gy0 + r * chh
        cv2.rectangle(p, (x + 4, y + 4), (x + cw - 4, y + chh - 4), (.85, .85, .85, 1), 2)
        tx = text_rgba(str(d), 44, fill=(30, 30, 32)); th, tw = tx.shape[:2]
        p[y + 12:y + 12 + th, x + 12:x + 12 + tw, :3] = over(p[y + 12:y + 12 + th, x + 12:x + 12 + tw, :3], tx, tx[..., 3:4])
        u = prog(t, lerp(cross[0], cross[1], (d - 1) / days), lerp(cross[0], cross[1], (d - 1) / days) + .12)
        if u > 0 and d < days:
            a0, b0 = (x + 22, y + 26), (x + cw - 22, y + chh - 22)
            cv2.line(p, a0, (int(lerp(a0[0], b0[0], u)), int(lerp(a0[1], b0[1], u))), (.16, .16, .18, 1), 6, cv2.LINE_AA)
            if u > .5:
                u2 = (u - .5) * 2; a1, b1 = (x + cw - 22, y + 26), (x + 22, y + chh - 22)
                cv2.line(p, a1, (int(lerp(a1[0], b1[0], u2)), int(lerp(a1[1], b1[1], u2))), (.16, .16, .18, 1), 6, cv2.LINE_AA)
        if d == days:
            u = prog(t, circle_at, circle_at + .35)
            if u > 0: cv2.ellipse(p, (x + cw // 2, y + chh // 2), (cw // 2 - 6, chh // 2 - 8), -90, 0, 360 * u, (.06, .06, .07, 1), 6, cv2.LINE_AA)
    return p


def S_novcal(t, dur=3.6, cross=(.2, 1.7), stamp_at=2.0, foot=('', ''), lab=None):
    c = bg_snow(t, seed=25, moon=(860, 300), haze=.5, amt=.6, near=False) * .85
    pg = _cal_page(t, cross, circle_at=cross[1])
    ph, pw = pg.shape[:2]; p = eio(t / dur)
    cs = corners3d_s(pw * .9, ph * .9, CX, 930, lerp(.16, -.04, p), lerp(.10, .03, p), lerp(-.03, .01, p))
    sh = quad_warp(np.dstack([np.zeros((ph, pw, 3), np.float32), pg[..., 3]]), cs + [26, 40])[..., 3]
    c = c * (1 - .65 * cv2.GaussianBlur(sh, (0, 0), 28)[..., None])
    wp = quad_warp(pg, cs); c = over(c, wp, wp[..., 3:4])
    for k in range(4):   # binding rings
        x = lerp(cs[0][0], cs[1][0], (k + .5) / 4); y = lerp(cs[0][1], cs[1][1], (k + .5) / 4)
        cv2.ellipse(c, (int(x), int(y) - 6), (16, 30), 0, 180, 360, (.6, .6, .62), 7, cv2.LINE_AA)
    c = put_stamp(c, 'NO NEW CALENDAR', CX, 1080, t, stamp_at, rot=-9, size=70, col=(.07, .07, .08), seed=4)
    f = (1 - prog(t, stamp_at + .1, stamp_at + .35)) * (t >= stamp_at + .1)
    if f: c = np.roll(c, int(10 * f * math.sin(t * 95)), 1)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)))
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


def corners3d_s(w, h, cx, cy, yaw, pitch, roll):
    from worlds import corners3d
    return corners3d(w, h, cx, cy, yaw, pitch, roll)


# ================================================================ price line
def S_chart(t, dur=3.6, img='a20.png', draw=(.15, 1.9), pct=105, foot=('', ''), labels=('13 AUG', '8 NOV 2026')):
    c = bg_snow(t, seed=26, moon=(820, 280), haze=.5, amt=.5, near=False) * .85
    x0, x1, yb = 150, 930, 1250; y0v, y1v = 1120, 560   # value 100 -> y0v, value 205 -> y1v
    ax = np.zeros((H, W), np.float32)
    cv2.line(ax, (x0, yb), (x1 + 20, yb), 1., 3, cv2.LINE_AA); cv2.line(ax, (x0, yb), (x0, 480), 1., 3, cv2.LINE_AA)
    for yy in range(500, yb, 150): cv2.line(ax, (x0, yy), (x1, yy), .25, 1, cv2.LINE_AA)
    c = screen(c, np.dstack([ax * .7 * eo3(prog(t, 0, .25))] * 3))
    u = eio(prog(t, *draw))
    xe, ye = lerp(x0, x1, u), lerp(y0v, y1v, u)
    ln = np.zeros((H, W), np.float32); cv2.line(ln, (x0, y0v), (int(xe), int(ye)), 1., 7, cv2.LINE_AA)
    c = screen(c, np.dstack([cv2.GaussianBlur(ln, (0, 0), 10) * .5 + ln] * 3))
    for (px, py, a) in ((x0, y0v, prog(t, 0, .2)), (x1, y1v, prog(t, draw[1] - .05, draw[1] + .15))):
        if a > 0: cv2.circle(c, (int(px), int(py)), int(14 * a), (.98, .98, .98), -1, cv2.LINE_AA)
    c = label(c, labels[0], x0 + 40, yb + 50, eo3(prog(t, .1, .35)), size=30, track=4)
    c = label(c, labels[1], x1 - 60, yb + 50, eo3(prog(t, draw[1] - .3, draw[1])), size=30, track=4)
    k = int(round(pct * u))
    c = bigtext(c, f'+{k}%', 640, 420, eo3(prog(t, draw[0], draw[0] + .3)), size=150, track=2)
    # box thumbnail riding the line end
    a = eo3(prog(t, .3, .7))
    if a > 0:
        pr, _ = _print_img(img, 200); c = put_rgba(c, pr, 700, 1040, a * .95)
    c = chip(c, 'MORE THAN DOUBLED', x1 - 150, y1v + 80, prog(t, draw[1], draw[1] + .2), 'real', 32)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)


# ================================================================ the snowflake wall + comments
def bubble(s=150):
    def mk():
        m = np.zeros((s, int(s * 1.3)), np.float32); w_ = m.shape[1]
        cv2.rectangle(m, (s // 5, 4), (w_ - s // 5, int(s * .72)), 1., -1); cv2.circle(m, (s // 5, s // 5), s // 5 - 2, 1., -1, cv2.LINE_AA)
        cv2.circle(m, (w_ - s // 5, s // 5), s // 5 - 2, 1., -1, cv2.LINE_AA); cv2.rectangle(m, (4, s // 5), (w_ - 4, int(s * .72) - s // 5), 1., -1)
        cv2.circle(m, (s // 5, int(s * .72) - s // 5), s // 5 - 2, 1., -1, cv2.LINE_AA); cv2.circle(m, (w_ - s // 5, int(s * .72) - s // 5), s // 5 - 2, 1., -1, cv2.LINE_AA)
        cv2.fillPoly(m, [np.int32([[s * .35, s * .65], [s * .3, s * .98], [s * .62, s * .68]])], 1., cv2.LINE_AA)
        im = np.zeros(m.shape + (4,), np.float32); im[..., :3] = .97; im[..., 3] = m
        fi = flake_icon(int(s * .5), col=(.05, .05, .06), w=4); fh = fi.shape[0]; y0, x0 = int(s * .36 - fh / 2), int(w_ / 2 - fh / 2)
        im[y0:y0 + fh, x0:x0 + fh, :3] = over(im[y0:y0 + fh, x0:x0 + fh, :3], fi, fi[..., 3:4])
        return im
    return cache(f'bubble{s}', mk)


def S_wall(t, dur=3.2, cards=(), cols=4, ch=330, at=.1, gap=.07, bubble_at=1.6, foot=('', ''), lab=None):
    c = bg_snow(t, seed=27, moon=(540, 300), haze=.5, amt=.5, near=False) * .8
    rows = (len(cards) + cols - 1) // cols; cw = int(ch * .716); gpx, gpy = 22, 22
    TWW, THH = cols * cw + (cols - 1) * gpx + 80, rows * ch + (rows - 1) * gpy + 80
    tex = np.zeros((THH, TWW, 4), np.float32)
    order = sorted(range(len(cards)), key=lambda i: ((i % cols - (cols - 1) / 2) ** 2 + (i // cols - (rows - 1) / 2) ** 2))
    for k, i in enumerate(order):
        a = eo3(prog(t, at + k * gap, at + k * gap + .25))
        if a <= 0: continue
        r, cl = divmod(i, cols); x, y = 40 + cl * (cw + gpx), 40 + r * (ch + gpy)
        im = rgba(cards[i], ch); im = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA)
        s = lerp(.7, 1, a); im2 = cv2.resize(im, (max(2, int(cw * s)), max(2, int(ch * s)))); hh_, ww_ = im2.shape[:2]
        xx, yy = x + (cw - ww_) // 2, y + (ch - hh_) // 2
        sub = tex[yy:yy + hh_, xx:xx + ww_]; al = im2[..., 3:4] * a
        sub[..., :3] = sub[..., :3] * (1 - al) + im2[..., :3] * al; sub[..., 3:4] = np.maximum(sub[..., 3:4], al)
    p = eio(t / dur)
    cs = corners3d_s(TWW * .93, THH * .93, CX, 900, lerp(.14, -.10, p), lerp(.16, .08, p), lerp(.04, -.02, p))
    sh = quad_warp(np.dstack([np.zeros(tex.shape[:2] + (3,), np.float32), tex[..., 3]]), cs + [20, 30])[..., 3]
    c = c * (1 - .5 * cv2.GaussianBlur(sh, (0, 0), 22)[..., None])
    wp = quad_warp(tex, cs); c = over(c, wp, wp[..., 3:4])
    d = (gx / W * .7 + gy / H * .5) - ((t * .55) % 1.8 - .3); c = screen(c, np.dstack([np.exp(-(d / .07) ** 2) * .14 * (wp[..., 3] > .1)] * 3))
    ab = eo3(prog(t, bubble_at, bubble_at + .3))
    if ab > 0:
        bb = bubble(190); c = put_rgba(c, cv2.GaussianBlur(np.dstack([np.zeros(bb.shape[:2] + (3,), np.float32), bb[..., 3:] * .8]), (0, 0), 12), W - 190, 1260, ab)
        c = put_rgba(c, bb, W - 200, 1245 - 10 * math.sin(t * 3), ab, lerp(1.5, 1, ab))
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)))
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ payoff: Delibird at Kard Avenue
def S_payoffD(t, dur=3.3, hero='c21.png', left='c22.png', right='c23.png', at=.12, side_at=.45, foot=('', ''), lab=None, chips=()):
    c = bg_snow(t, seed=28, moon=(540, 300), haze=1.0, amt=.9)
    sp = eo3(prog(t, side_at, side_at + .4))
    for nm, x, rl in ((left, 230, -8), (right, 850, 8)):
        if sp <= 0: continue
        c, _ = card3d(c, nm, x + (-1 if x < CX else 1) * lerp(-200, 0, sp), 860, 740, (.12 if x < CX else -.12), .04, math.radians(rl),
                      t=t, thick=7, shadow=.5, alpha=sp, glow=(.28, .28, .3))
    c = c * lerp(1, .82, sp)
    e = eo3(prog(t, at, at + .4))
    c, fr = card3d(c, hero, CX, 880 + lerp(320, 0, e), int(880 + 30 * eio(t / dur)), lerp(.28, -.04, eio(t / dur)), .04, 0, t=t, thick=9, shadow=.65,
                   alpha=min(1, e * 1.4), glow=(.30, .30, .32), sweep=lerp(-.4, 1.4, prog(t, at + .3, dur)))
    c = mhit(c, t, at + .36, .35)
    for ch_ in chips: c = chip(c, ch_[0], ch_[2], ch_[3], prog(t, ch_[1], ch_[1] + .2), 'real', 32)
    c = snowfall(c, t + 6, seed=29, amt=.35)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)))
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ year / date slam (cf chap with own labels)
def S_chapS(t, dur=1.9, n='2008', title='OCTOBER', img=None, imgh=980, yaw=(.9, -.25), sub='', seed=5, foot=('', '')):
    c = bg_snow(t, seed=seed, moon=(820, 300), haze=.5, amt=.7)
    if img:
        im = rgba(img, imgh).copy(); im[..., :3] *= .5
        c, _ = card3d(c, None, CX + lerp(60, -40, t / dur), CY + 40, imgh, lerp(yaw[0], yaw[1], eo3(prog(t, 0, dur))), .06, -.05, img=im, thick=10, shadow=.6,
                      sweep=lerp(-.3, 1.3, prog(t, .2, dur)))
        c = c * .82
    e = eo3(prog(t, .02, .2))
    num = text_rgba(n, 300, track=-6); m = num[..., 3]
    ol = cv2.dilate(m, np.ones((9, 9), np.uint8)) - m; o = np.zeros_like(num); o[..., :3] = 1; o[..., 3] = np.clip(ol, 0, 1)
    fill = num.copy(); fill[..., 3] *= .2
    s = lerp(1.8, 1, e)
    c = put_rgba(c, fill, CX, 640, e, s); c = put_rgba(c, o, CX, 640, e, s)
    tt = text_rgba(title, 92, track=6); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12)
    a2 = eo3(prog(t, .15, .4))
    c = put_rgba(c, sh, CX + (1 - a2) * 300, 930 + 8, a2); c = put_rgba(c, tt, CX + (1 - a2) * 300, 930, a2)
    if sub: c = label(c, sub, CX, 1040, eo3(prog(t, .3, .55)), size=30, track=8)
    c = mhit(c, t, .02, .6)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


SC.update({'advent': S_advent, 'cardsnow': S_cardsnow, 'stampmac': S_stampmac, 'years': S_years, 'vanish': S_vanish, 'binderS': S_binderS,
           'search': S_search, 'vstamp': S_vstamp, 'coin': S_coin, 'storm': S_storm, 'pikarow': S_pikarow, 'novcal': S_novcal, 'chart': S_chart,
           'wall': S_wall, 'payoffD': S_payoffD, 'chapS': S_chapS})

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
