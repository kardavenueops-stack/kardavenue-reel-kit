"""ns_worlds.py - Video 26 "Nintendo resmi di Indonesia" (Pokémon news reel), on top of cf_worlds.py + dvn_worlds.py (v3.9.3).

python3 ns_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]   (config from env REEL or reel.json)
New explainer worlds (drawn in code, monochrome; colour only from product renders and cards):
  shop   - drawn phone with a generic shop page (original UI); CHECKOUT is tapped and the box flies out at the camera
  cal    - 3D desk calendar: page 09 tears away to 10 DES, white Switch logo slams in, OFFICIAL stamp
  slam   - big title slam over a dimmed 3D object (pop-up store / first launch)
  price  - product box with a swinging drawn price tag (Rp ...), string + hole, label
  ticket - 3D event pass flies in, tilts, date strip punches in
  route  - dotted 3D floor-map with glowing pins and a flight arc; cards pop at pins
  fan    - cards deal in one by one, then open into a drifting fan (labels per card)
"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, over, screen, card3d, text_rgba, put_rgba,
                    bg_noir, bg_ink, bg_studio, shuchusen, vignette, grain, cache, footer, A, eback)
import op16_worlds as O
from op16_worlds import label, flash, put_stamp, mhit, RED
import cf_worlds as CF
import dvn_worlds as D
import glow_worlds as G

CX, CY = 540, 860
WHT = (.97, .97, .97)
SC = {}
SC.update(O.SCENES); SC.update(D.SCENES); SC.update(CF.SC)


def rrect(w, h, r, col=(1, 1, 1), a=1.):
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - 1 - r, h - 1), 255, -1); cv2.rectangle(m, (0, r), (w - 1, h - 1 - r), 255, -1)
    for x, y in [(r, r), (w - 1 - r, r), (r, h - 1 - r), (w - 1 - r, h - 1 - r)]: cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = col; out[..., 3] = m / 255 * a
    return out


def paste(dst, src, x, y):
    """alpha-paste src (RGBA) into dst (RGBA) with top-left x,y"""
    h, w = src.shape[:2]; H_, W_ = dst.shape[:2]
    xs, ys = max(0, x), max(0, y); xe, ye = min(W_, x + w), min(H_, y + h)
    if xe <= xs or ye <= ys: return dst
    s = src[ys - y:ye - y, xs - x:xe - x]; d = dst[ys:ye, xs:xe]; a = s[..., 3:4]
    d[..., :3] = d[..., :3] * (1 - a) + s[..., :3] * a; d[..., 3:4] = a + d[..., 3:4] * (1 - a)
    return dst


def tcenter(dst, txt, size, y, col=(.97, .97, .97), track=0, x=None):
    tx = text_rgba(txt, size, fill=tuple(int(v * 255) for v in col), track=track)
    xx = (dst.shape[1] - tx.shape[1]) // 2 if x is None else x
    return paste(dst, tx, xx, y)


def wbg(name, t, dur=3.0):
    return G.world(name, t, dur)


# ---------------------------------------------------------------- 1. shop (hook)
def _heart(sz, fill):
    m = np.zeros((sz, sz), np.uint8); r = sz // 4
    cv2.circle(m, (r + 3, r + 6), r, 255, -1, cv2.LINE_AA); cv2.circle(m, (sz - r - 3, r + 6), r, 255, -1, cv2.LINE_AA)
    cv2.fillPoly(m, [np.array([[3, r + 12], [sz - 3, r + 12], [sz // 2, sz - 6]], np.int32)], 255, cv2.LINE_AA)
    if not fill: m = cv2.subtract(m, cv2.erode(m, np.ones((9, 9), np.uint8)))
    out = np.zeros((sz, sz, 4), np.float32); out[..., :3] = .97; out[..., 3] = m / 255
    return out


def _phone_tex(tap, btn='CHECKOUT', heart=None):
    """Generic dark shop page (original UI, no real app branding)."""
    PW, PH = 720, 1460
    ph = rrect(PW, PH, 90, (.03, .03, .03))
    sc = rrect(PW - 44, PH - 44, 70, (.075, .075, .075))
    paste(ph, sc, 22, 22)
    notch = rrect(220, 46, 23, (.0, .0, .0)); paste(ph, notch, (PW - 220) // 2, 40)
    # product photo card
    card = rrect(620, 620, 36, (.14, .14, .14)); paste(ph, card, 50, 140)
    box = rgba('sw_box_x4.png', 560); paste(ph, box, 50 + (620 - box.shape[1]) // 2, 170)
    tcenter(ph, 'Nintendo Switch', 46, 800, x=60)
    tcenter(ph, 'Pikachu & Eevee Edition', 40, 858, col=(.75, .75, .75), x=60)
    for k in range(5): paste(ph, rrect(26, 26, 13, (.85, .85, .85)), 60 + k * 36, 930)
    tcenter(ph, 'OFFICIAL · LIMITED', 26, 968, col=(.6, .6, .6), track=4, x=60)
    for k in range(3): paste(ph, rrect(600 - k * 120, 16, 8, (.22, .22, .22)), 60, 1040 + k * 34)
    # checkout button
    g = .97 - .25 * tap
    bt = rrect(620, 120, 60, (g, g, g)); paste(ph, bt, 50, 1230)
    tx = text_rgba(btn, 44 if len(btn) > 9 else 50, fill=(10, 10, 10), track=6); paste(ph, tx, (PW - tx.shape[1]) // 2, 1252)
    if heart is not None: paste(ph, _heart(84, heart > .5), PW - 150, 800)
    return ph


def S_shop(t, dur=2.8, tap_at=1.9, fly=(2.1, 2.8), btn='CHECKOUT', heart_at=None, foot=('NINTENDO SWITCH · PIKACHU & EEVEE EDITION', 'COMING TO INDONESIA · 10.12.2026')):
    c = wbg('bokeh', t, dur) * .8
    p = ease(t / dur)
    tap = eo3(prog(t, tap_at, tap_at + .08)) * (1 - prog(t, tap_at + .18, tap_at + .4))
    hv = None if heart_at is None else float(t >= heart_at)
    ph = cache(f'ph{int(tap * 10)}{hv}{btn}', lambda: _phone_tex(tap, btn, hv))
    hh = lerp(1240, 1330, p)
    c, _ = card3d(c, None, lerp(560, 540, p), CY + 40, hh, lerp(.32, .08, eo3(prog(t, 0, dur))), lerp(.12, .04, p), lerp(-.04, .0, p),
                  img=cv2.resize(ph, (int(ph.shape[1] * hh / ph.shape[0]), int(hh))), thick=14, shadow=.75, sweep=lerp(-.3, 1.3, prog(t, .2, 1.6)))
    # tap ring on the button (button sits at ~87% of the phone height)
    if t >= tap_at:
        q = prog(t, tap_at, tap_at + .45); by = CY + 40 + (1290 / 1460 - .5) * hh
        m = np.zeros((H, W), np.float32); cv2.circle(m, (540, int(by)), int(40 + 140 * eo3(q)), 1., 6, cv2.LINE_AA)
        c = screen(c, np.dstack([m * (1 - q)] * 3))
    # box flies out of the screen at the camera
    if t >= fly[0]:
        q = eo3(prog(t, fly[0], fly[1])); bh = lerp(420, 1900, q)
        c = c * (1 - .45 * q)
        c, _ = card3d(c, None, 540, lerp(CY - 160, CY, q), bh, lerp(.0, -.18, q), lerp(.1, .0, q), 0, img=rgba('sw_box_x4.png', int(bh)), thick=0, shadow=.6,
                      alpha=min(1, q * 3))
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 2. calendar
def _cal_page(day, month='DESEMBER 2026', w=640, h=760):
    pg = rrect(w, h, 34, (.95, .95, .93))
    head = rrect(w, 170, 34, (.08, .08, .08)); paste(pg, head, 0, 0); paste(pg, np.dstack([np.full((40, w, 3), .08, np.float32), np.ones((40, w, 1), np.float32)]), 0, 130)
    tcenter(pg, month, 54, 52, track=6)
    tcenter(pg, day, 400, 220, col=(.06, .06, .06), track=-10)
    tcenter(pg, 'KAMIS' if day == '10' else 'RABU', 44, 650, col=(.35, .35, .35), track=10)
    for k in range(4):   # rings
        r = rrect(26, 70, 13, (.55, .55, .55)); paste(pg, r, 110 + k * 140, -20 + 20)
    return pg


def S_cal(t, dur=1.25, tear=(.05, .45), foot=('NINTENDO · OFFICIAL LAUNCH', 'INDONESIA · 10 DESEMBER 2026')):
    c = wbg('paper', t, dur) * .55
    p = ease(t / dur)
    h = lerp(900, 990, p); yaw = lerp(-.22, -.08, p)
    base = cache('cal10', lambda: _cal_page('10'))
    c, _ = card3d(c, None, 540, CY, h, yaw, .10, 0, img=cv2.resize(base, (int(base.shape[1] * h / base.shape[0]), int(h))), thick=26, shadow=.8,
                  sweep=lerp(-.3, 1.3, prog(t, .4, dur)))
    q = prog(t, *tear)
    if q < 1:
        top = cache('cal09', lambda: _cal_page('09'))
        im = cv2.resize(top, (int(top.shape[1] * h / top.shape[0]), int(h)))
        c, _ = card3d(c, None, 540 + 260 * q ** 2, CY - 520 * eo3(q), h, yaw + .4 * q, .10 + 1.2 * q, .5 * q, img=im, thick=4, shadow=.5, alpha=1 - prog(q, .6, 1))
    c = flash(c, 540, CY, (1 - prog(t, tear[1], tear[1] + .3)) * (t >= tear[1]), 600, 600, .35)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


def S_official(t, dur=2.6, logo_at=.05, stamp_at=.9, foot=('NINTENDO · OFFICIAL LAUNCH', 'INDONESIA · 10 DESEMBER 2026')):
    c = wbg('ring', t, dur) * .75
    fl = cache('ns_sl', lambda: shuchusen(0, cy=CY - 60, n=160, seed=17)); c = c * (1 - fl[..., None] * .45 * prog(t, 0, .4))
    e = eback(prog(t, logo_at, logo_at + .35)); s = lerp(1.0, 1.12, ease(t / dur))
    lg = rgba('logo_switch_w.png', int(560 * s))
    c = put_rgba(c, lg, 540, CY - 90, min(1, e * 1.4), lerp(1.6, 1., min(1, e)))
    c = label(c, 'NINTENDO SWITCH · NINTENDO SWITCH 2', 540, CY + 300, eo3(prog(t, logo_at + .3, logo_at + .6)), size=32, track=6)
    c = put_stamp(c, 'OFFICIAL', 540, CY + 430, t, stamp_at, rot=-8, size=104, col=RED, seed=4)
    sh = 12 * (1 - prog(t, stamp_at + .08, stamp_at + .35)) * (t >= stamp_at + .08)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    c = mhit(c, t, logo_at + .02, .5)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 3. title slam
def S_slam(t, dur=2.0, big='1ST', title='OFFICIAL LAUNCH', sub='', img=None, imgh=700, yaw=(.7, -.2), world='halftone', foot=('', '')):
    c = wbg(world, t, dur) * .7
    fl = cache('ns_sl2', lambda: shuchusen(0, cy=CY, n=170, seed=9)); c = c * (1 - fl[..., None] * .5)
    if img:
        im = rgba(img, imgh).copy(); im[..., :3] *= .5
        c, _ = card3d(c, None, CX + lerp(60, -40, t / dur), CY + 260, imgh * im.shape[1] / im.shape[1], lerp(yaw[0], yaw[1], eo3(prog(t, 0, dur))), .05, -.03,
                      img=im, thick=0, shadow=.6, sweep=lerp(-.3, 1.3, prog(t, .2, dur)))
    e = eo3(prog(t, .02, .2))
    num = text_rgba(big, 330, track=-4); s = lerp(1.8, 1, e) * lerp(1, 1.05, t / dur) * min(1., 900 / num.shape[1]); m = num[..., 3]
    ol = cv2.dilate(m, np.ones((9, 9), np.uint8)) - m; o = np.zeros_like(num); o[..., :3] = 1; o[..., 3] = np.clip(ol, 0, 1)
    fill = num.copy(); fill[..., 3] *= .18
    c = put_rgba(c, fill, CX, 560, e, s); c = put_rgba(c, o, CX, 560, e, s)
    tt = text_rgba(title, 84, track=6); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12)
    a2 = eo3(prog(t, .15, .4))
    c = put_rgba(c, sh, CX + (1 - a2) * 300, 830 + 8, a2); c = put_rgba(c, tt, CX + (1 - a2) * 300, 830, a2)
    if sub: c = label(c, sub, CX, 930, eo3(prog(t, .3, .55)), size=32, track=8)
    c = mhit(c, t, .02, .6)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 8b. price tag
def _tag_tex(price, sub):
    w, h = 600, 360
    tg = rrect(w, h, 30, (.96, .96, .94))
    al = np.ascontiguousarray(tg[..., 3]); cv2.circle(al, (w // 2, 44), 18, 0, -1, cv2.LINE_AA); tg[..., 3] = al
    tcenter(tg, sub, 30, 90, col=(.35, .35, .35), track=8)
    tcenter(tg, price, 70, 160, col=(.05, .05, .05))
    tcenter(tg, 'HARGA RETAIL YANG DISARANKAN', 24, 284, col=(.45, .45, .45), track=4)
    return tg


def S_price(t, dur=3.2, img='sw_box_x4.png', price='Rp 4.450.000', sub='BUNDLE', tag_at=.25, foot=('BUNDLE + LET\'S GO, PIKACHU!', 'HARGA RETAIL YANG DISARANKAN · NINTENDO')):
    c = wbg('studio', t, dur) * .85
    p = ease(t / dur)
    bh = lerp(980, 1060, p)
    c, _ = card3d(c, None, lerp(370, 350, p), CY + 60, bh, lerp(.30, .14, p), .05, 0, img=rgba(img, int(bh)), thick=0, shadow=.75, reflect=CY + 60 + bh / 2,
                  sweep=lerp(-.3, 1.3, prog(t, .5, 2.2)))
    q = prog(t, tag_at, tag_at + .5)
    if q > 0:
        sw = math.sin((t - tag_at) * 5.5) * .18 * math.exp(-(t - tag_at) * 1.3) + .06
        ax, ay = 730, 300 - 600 * (1 - eback(q))
        tg = cache('tag', lambda: _tag_tex(price, sub))
        L = 330; tx, ty = ax + math.sin(sw) * L, ay + math.cos(sw) * L      # hole position
        m = np.zeros((H, W), np.float32); cv2.line(m, (int(ax), int(ay)), (int(tx), int(ty)), 1., 3, cv2.LINE_AA)
        c = screen(c, np.dstack([m * .8] * 3))
        im = tg; ang = math.degrees(sw) * .8; hx, hy = im.shape[1] / 2, 44
        pad = 400; big = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
        M = cv2.getRotationMatrix2D((hx + pad, hy + pad), ang, 1.)
        rim = cv2.warpAffine(big, M, (big.shape[1], big.shape[0]), flags=cv2.INTER_LINEAR)
        ox, oy = tx - (hx + pad), ty - (hy + pad)      # top-left so that the hole sits on (tx, ty)
        cxr, cyr = ox + rim.shape[1] / 2, oy + rim.shape[0] / 2
        shd = rim.copy(); shd[..., :3] = 0; shd[..., 3] = cv2.GaussianBlur(shd[..., 3], (0, 0), 18) * .6
        c = put_rgba(c, shd, cxr + 20, cyr + 30); c = put_rgba(c, rim, cxr, cyr)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 10b. event pass
def _pass_tex():
    w, h = 820, 480
    ps = rrect(w, h, 36, (.95, .95, .93))
    band = rrect(w, 120, 36, (.07, .07, .07)); paste(ps, band, 0, 0); paste(ps, np.dstack([np.full((40, w, 3), .07, np.float32), np.ones((40, w, 1), np.float32)]), 0, 80)
    tcenter(ps, 'NINTENDO SWITCH & SWITCH 2 EXPERIENCE', 30, 26, track=3)
    tcenter(ps, '+ PIKACHU\'S INDONESIA JOURNEY', 26, 70, col=(.7, .7, .7), track=3)
    tcenter(ps, 'CENTRAL PARK MALL', 62, 160, col=(.06, .06, .06), track=2)
    tcenter(ps, 'JAKARTA', 40, 240, col=(.35, .35, .35), track=14)
    al = np.ascontiguousarray(ps[..., 3])
    for x in range(30, w - 30, 28): cv2.line(al, (x, 318), (x + 14, 318), 0., 3)
    ps[..., 3] = al
    tcenter(ps, '10.12.2026 – 03.01.2027', 54, 352, col=(.06, .06, .06), track=2)
    tcenter(ps, '10:00 – 22:00', 28, 425, col=(.4, .4, .4), track=6)
    return ps


def S_ticket(t, dur=3.0, at=.05, date_at=.9, foot=('CENTRAL PARK MALL · JAKARTA', '10 DESEMBER 2026 – 3 JANUARI 2027')):
    c = wbg('stars', t, dur) * .8
    q = eo3(prog(t, at, at + .5)); p = ease(t / dur)
    h = lerp(560, 620, p)
    ps = cache('pass', _pass_tex)
    im = cv2.resize(ps, (int(ps.shape[1] * h / ps.shape[0]), int(h)))
    c, _ = card3d(c, None, lerp(1200, 540, q), CY - 40 + 40 * (1 - q), h, lerp(-.9, .0, q) + lerp(.14, -.08, p), lerp(.25, .06, q), lerp(.3, -.03, q),
                  img=im, thick=8, shadow=.75, sweep=lerp(-.3, 1.3, prog(t, .6, 2.4)))
    if t >= date_at:
        f = 1 - prog(t, date_at, date_at + .3)
        c = flash(c, 540, CY + 60, f, 520, 160, .5)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 10a / 12a. route map
def _floor_dots():
    """dotted 3D floor grid (perspective) as an RGB layer"""
    m = np.zeros((H, W), np.float32)
    for gz in range(0, 46):
        z = 1 + gz * .22; y = 560 + 900 / z
        for gx_ in range(-30, 31):
            x = 540 + gx_ * 120 / z
            if 0 <= x < W and 0 <= y < H: cv2.circle(m, (int(x), int(y)), max(1, int(5 / z)), .5 / z ** .3, -1, cv2.LINE_AA)
    return m


def _proj(px, pz, cam):
    """floor point (px, pz) -> screen, cam = (ox, oz, zoom)"""
    ox, oz, zm = cam; z = 1 + (pz - oz) * .22
    return 540 + (px - ox) * 120 * zm / z, 560 + 900 * zm / z


def S_route(t, dur=4.0, pins=(('TAIPEI', -6, 6), ('JAKARTA', 5, 1)), arc=(1.1, 2.2), cards=(), cam0=(-6, 0, 1.0), cam1=(4, -1, 1.15),
            foot=('PIKACHU\'S INDONESIA JOURNEY', 'THE POKÉMON COMPANY')):
    c = bg_noir(t) * .55
    p = ease(t / dur); cam = tuple(lerp(a, b, p) for a, b in zip(cam0, cam1))
    m = np.zeros((H, W), np.float32)
    for gz in range(-2, 40):
        for gxx in range(-24, 25):
            x, y = _proj(gxx, gz * .9, cam)
            if 0 <= x < W and 300 <= y < H:
                z = 1 + (gz * .9 - cam[1]) * .22
                if z > .3: cv2.circle(m, (int(x), int(y)), max(2, int(7 / z)), 1. / max(z, .5) ** .5, -1, cv2.LINE_AA)
    c = screen(c, np.dstack([m * .42] * 3))
    P = [(_proj(px, pz, cam), nm) for nm, px, pz in pins]
    # arc between first two pins
    if len(P) > 1:
        (x0, y0), (x1, y1) = P[0][0], P[1][0]; q = eo3(prog(t, *arc)); am = np.zeros((H, W), np.float32); last = None
        for k in range(61):
            s = k / 60 * q; x = lerp(x0, x1, s); y = lerp(y0, y1, s) - math.sin(math.pi * s) * 380
            if last and k % 2 == 0: cv2.line(am, last, (int(x), int(y)), 1., 4, cv2.LINE_AA)
            last = (int(x), int(y))
        c = screen(c, np.dstack([am * .9] * 3))
        if 0 < q < 1: c = flash(c, last[0], last[1], .9, 80, 80, .9)
    for i, ((x, y), nm) in enumerate(P):
        pa = eo3(prog(t, .1 + i * (arc[1] - .1), .4 + i * (arc[1] - .1)))
        pul = (t * 1.6 + i * .5) % 1
        pm = np.zeros((H, W), np.float32); cv2.ellipse(pm, (int(x), int(y)), (int(40 + 130 * pul), int(14 + 44 * pul)), 0, 0, 360, 1., 4, cv2.LINE_AA)
        c = screen(c, np.dstack([pm * (1 - pul) * pa] * 3))
        pin = np.zeros((H, W), np.float32); cv2.circle(pin, (int(x), int(y) - 110), 34, 1., -1, cv2.LINE_AA); cv2.line(pin, (int(x), int(y) - 110), (int(x), int(y)), 1., 7, cv2.LINE_AA)
        c = c * (1 - pin[..., None] * pa) + pin[..., None] * pa * .97
        c = flash(c, x, y, pa * .6, 260, 90, .5); c = label(c, nm, x, y + 70, pa, size=40, track=8)
    for img, i, at, hh in cards:
        q = prog(t, at, at + .45)
        if q > 0:
            (x, y), _ = P[i]; e = eback(q)
            h_ = hh * lerp(.3, 1, e)
            c, _ = card3d(c, None, x, max(y - 150 - h_ / 2, 300 + h_ / 2), h_, lerp(.5, .08, e) + .05 * math.sin(t), .05, 0, img=rgba(img, int(h_)), thick=10, shadow=.6,
                          alpha=min(1, q * 3), sweep=lerp(-.3, 1.3, prog(t, at + .3, at + 1.5)))
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 12b / 13. fan
def S_fan(t, dur=3.0, cards=(), at=.1, gap=.2, open_at=1.2, labels=(), world='halftone', foot=('', ''), h=640, spread=1.0, stamp=None):
    c = wbg(world, t, dur) * .7
    n = len(cards); o = eo3(prog(t, open_at, open_at + .6)); p = ease(t / dur)
    for i, img in enumerate(cards):
        q = prog(t, at + i * gap, at + i * gap + .3)
        if q <= 0: continue
        e = eback(q); k = i - (n - 1) / 2
        x = 540 + k * lerp(70, 205 * spread, o) + lerp(0, 0, p)
        y = CY + 20 + abs(k) * lerp(10, 40, o) - (1 - e) * 900
        hh = h * lerp(1, .95, o)
        c, _ = card3d(c, None, x + 20 * math.sin(t * .8 + i), y, hh, k * lerp(.05, .22, o) * -1 + .03 * math.sin(t + i), .04, k * lerp(.02, .09, o),
                      img=rgba(img, int(hh)), thick=10, shadow=.6, sweep=lerp(-.3, 1.3, (t * .5 + i * .2) % 1.6))
        if e > .9 and labels: c = label(c, labels[i], x, y + hh / 2 + 50, eo3(prog(t, open_at + .3, open_at + .6)), size=24, track=3)
    if stamp: c = put_stamp(c, stamp[0], 540, stamp[2] if len(stamp) > 2 else CY, t, stamp[1], rot=-8, size=90, col=WHT, seed=6)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC.update({'shop': S_shop, 'cal': S_cal, 'official': S_official, 'slam': S_slam, 'price': S_price, 'ticket': S_ticket, 'route': S_route, 'fan': S_fan})


def S_ring2(t, dur=3.0, cards=(), world='studio', foot=('', ''), q=None):
    """3D showcase ring of cards (no stamp), optional question label."""
    c = (bg_studio(t) * .85) if world == 'studio' else wbg(world, t, dur) * .7
    n = len(cards); spin = lerp(.0, 1.1, ease(t / dur)) * 2 * math.pi / n * 2
    items = []
    for k, nm in enumerate(cards):
        a = k * 2 * math.pi / n + spin; items.append((math.cos(a), a, nm))
    for z, a, nm in sorted(items):
        h = int(lerp(430, 720, (z + 1) / 2)); x = CX + math.sin(a) * 380; y = CY + 40 - z * 30
        im = rgba(nm, h).copy(); im[..., :3] *= lerp(.35, 1.0, (z + 1) / 2)
        c, _ = card3d(c, None, x, y, h, -math.sin(a) * .7, .04, 0, img=im, thick=10, shadow=.55, reflect=y + h / 2, sweep=lerp(-.3, 1.3, (t * .7 + z) % 1.6))
    if q: c = label(c, q[0], 540, 420, eo3(prog(t, q[1], q[1] + .3)), size=44, track=8)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC.update({'ring2': S_ring2})


def S_logo(t, dur=2.4, img='logo_pokemon.png', h=(330, 370), lab='', lab_at=.3, world='stars', foot=('', '')):
    c = wbg(world, t, dur) * .7
    fl = cache('ns_sl3', lambda: shuchusen(0, cy=CY - 80, n=150, seed=23)); c = c * (1 - fl[..., None] * .35)
    p = ease(t / dur); hh = lerp(h[0], h[1], p)
    c, _ = card3d(c, None, 540, CY - 80, hh, lerp(.25, -.08, p), .05, 0, img=rgba(img, int(hh)), thick=0, shadow=.6, sweep=lerp(-.3, 1.3, prog(t, .3, 1.4)))
    if lab:
        a = eo3(prog(t, lab_at, lab_at + .35))
        tt = text_rgba(lab, 58, track=6); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12)
        sc = min(1., 960 / tt.shape[1])
        c = put_rgba(c, sh, 540, CY + 200 + 8, a, sc); c = put_rgba(c, tt, 540 + (1 - a) * 200, CY + 200, a, sc)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC.update({'logo': S_logo})

def S_tm2(t, dur=3.96, y0=1996, y1=2026, roll=(.1, 3.1), cards=(), stamp_txt=None, stamp_at=None, foot=('', ''), land_flash=True, oy=520):
    c = G.world('tunnel', t, dur)
    for i, (img, at, yr) in enumerate(cards):          # card rushes from the vanishing point past the camera
        q = prog(t, at - .55, at + .55)
        if 0 < q < 1:
            z = q ** 2.2; hh = lerp(120, 2600, z); a = min(1, q * 4) * (1 - prog(q, .82, 1))
            ang = (-1) ** i * .35
            x = 540 + math.sin(ang) * z * 520; y = 860 + z * 160
            im = rgba(img, int(hh)) if hh < 1800 else rgba(img, 1800)
            if hh >= 1800: im = cv2.resize(im, None, fx=hh / 1800, fy=hh / 1800)
            k = prog(q, .2, .55)
            im = D.bw(im, 1.2) * (1 - k) + im * k
            c, _ = card3d(c, None, x, y, im.shape[0], ang * .8, .05, ang * .3, img=im, thick=8, shadow=.5, alpha=a)
            c = G.tag(c, f'{yr}', x, y - im.shape[0] / 2 - 40, a * (q < .7), size=26)
    v = lerp(y0, y1, ease(prog(t, *roll)) ** 1.15)
    c = D.odometer(c, v, 540, oy, 220)
    if land_flash:
        f = (1 - prog(t, roll[1], roll[1] + .35)) * (t >= roll[1])
        if f > 0: c = flash(c, 540, oy, f, 700, 300, .7); c = np.roll(c, int(12 * f * math.sin(t * 95)), 0)
    if stamp_txt:
        c = G.stamp(c, stamp_txt, 540, 980, prog(t, stamp_at, stamp_at + .22), size=40)
        f = (1 - prog(t, stamp_at + .2, stamp_at + .45)) * (t >= stamp_at + .2)
        if f > 0: c = np.roll(c, int(10 * f * math.sin(t * 95)), 1)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])



SC.update({'tm2': S_tm2})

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
