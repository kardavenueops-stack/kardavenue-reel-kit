"""v31_toon.py - Video 31 cartoon-clip layer on top of v31_worlds.
Look for this video: "the artist's museum" - NOW cards hang in a gallery, DEBUT cards sit dusty in the archive.
Text UI = museum exhibit placard (cream paper, brass pins, swings in) - not the V30 game quest box.
Cartoon clips: flat colours + thick ink outlines (toon()).
python3 v31_toon.py NAME OUTDIR [--part k/n] [t ...]"""
import sys, os, math, json
import numpy as np, cv2
import v31_worlds as V
from v31_worlds import *  # noqa
from v31_worlds import SC, INK, SKIN, SKIN_D, hand, warp_rgba, lay, _windmill, _funnel, env_pasture, lightning, env_storm, env_stage, _cardback, fin, chipT, motes, YEL, WARM
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, bw, screen, card3d, text_rgba, put_rgba, over, vignette, grain, cache, footer)
from cf_worlds import CX, bigtext
from op16_worlds import flash, put_stamp
import st2_worlds as S2
from worlds_ctr import put_c

PAPER = np.array([.95, .92, .85], np.float32)


# ---------------------------------------------------------------- toon painter
def toon(c, m, col, ow=9, k=1., shade=None):
    """fill mask m with flat colour (optional vertical shade) and a thick ink outline"""
    if k <= 0: return c
    col = np.asarray(col, np.float32)
    if shade is not None:
        y0, y1, s = shade; g = np.clip((gy - y0) / max(1, y1 - y0), 0, 1)[..., None]
        col = col * (1 - s * g)
    ol = cv2.dilate(m, np.ones((ow, ow), np.uint8)) - m
    c = c * (1 - m[..., None] * k) + col * m[..., None] * k
    return c * (1 - np.clip(ol, 0, 1)[..., None] * k) + INK * np.clip(ol, 0, 1)[..., None] * k


def Z(): return np.zeros((H, W), np.float32)


def person(c, x, y, s=1., body=(.25, .35, .55), hair=(.15, .10, .08), arm=0., side=1, k=1., cap=None):
    """cartoon visitor seen from behind (feet below frame): shoulders + back of head; arm>0 raises one arm"""
    b = Z(); cv2.ellipse(b, (int(x), int(y + 150 * s)), (int(150 * s), int(170 * s)), 0, 180, 360, 1., -1, cv2.LINE_AA)
    cv2.rectangle(b, (int(x - 150 * s), int(y + 150 * s)), (int(x + 150 * s), int(y + 600 * s)), 1., -1)
    if arm > 0:
        ax = x + side * 120 * s; ay = y + 60 * s; L = 260 * s * arm
        ex, ey = ax + side * 50 * s, ay - L
        a = Z(); cv2.line(a, (int(ax), int(ay + 60 * s)), (int(ex), int(ey)), 1., int(64 * s), cv2.LINE_AA)
        c = toon(c, a, body, k=k)
        hd = Z(); cv2.circle(hd, (int(ex), int(ey - 10 * s)), int(38 * s), 1., -1, cv2.LINE_AA); c = toon(c, hd, SKIN, k=k)
    c = toon(c, b, body, k=k, shade=(y, y + 500 * s, .35))
    nk = Z(); cv2.rectangle(nk, (int(x - 30 * s), int(y - 10 * s)), (int(x + 30 * s), int(y + 40 * s)), 1., -1); c = toon(c, nk, SKIN_D, k=k)
    for ex_ in (-1, 1):
        e = Z(); cv2.ellipse(e, (int(x + ex_ * 78 * s), int(y - 70 * s)), (int(18 * s), int(26 * s)), 0, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, e, SKIN, ow=7, k=k)
    h = Z(); cv2.circle(h, (int(x), int(y - 85 * s)), int(85 * s), 1., -1, cv2.LINE_AA); c = toon(c, h, hair, k=k)
    if cap is not None:
        cp = Z(); cv2.ellipse(cp, (int(x), int(y - 120 * s)), (int(88 * s), int(60 * s)), 0, 180, 360, 1., -1, cv2.LINE_AA); c = toon(c, cp, cap, k=k)
    return c


# ---------------------------------------------------------------- museum exhibit placard (this video's text UI)
def _tight(im):
    al = im[..., 3]; ys = np.where(al.max(1) > .05)[0]; xs = np.where(al.max(0) > .05)[0]
    return im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def _placard_img(text, sub, kicker, w=860):
    tx = _tight(text_rgba(text, 64, fill=(24, 20, 18), track=3))
    sb = _tight(text_rgba(sub, 24, fill=(110, 100, 88), track=6)) if sub else None
    kk = _tight(text_rgba(kicker, 21, fill=(165, 42, 32), track=8))
    pw = max(w, tx.shape[1] + 130); ph = 46 + kk.shape[0] + 22 + tx.shape[0] + (18 + sb.shape[0] if sb is not None else 0) + 44
    im = np.zeros((ph, pw, 4), np.float32)
    nz = cache('pl_nz', lambda: np.random.default_rng(5).normal(0, 1, (400, 1400)).astype(np.float32))
    tex = cv2.GaussianBlur(cv2.resize(nz, (pw, ph)), (0, 0), 1.2) * .012
    im[..., :3] = PAPER * (1 - .06 * np.linspace(0, 1, ph)[:, None, None]) + tex[..., None]; im[..., 3] = 1
    m = np.zeros((ph, pw), np.float32); cv2.rectangle(m, (16, 16), (pw - 17, ph - 17), 1., 2)
    im[..., :3] = im[..., :3] * (1 - m[..., None] * .55) + np.array([.55, .45, .30]) * m[..., None] * .55
    def paste(src, x0, y0):
        h, w_ = src.shape[:2]; im[y0:y0 + h, x0:x0 + w_, :3] = over(im[y0:y0 + h, x0:x0 + w_, :3], src, src[..., 3:4])
    L = 58; y = 46
    paste(kk, L, y)
    r = np.zeros((ph, pw), np.float32); cv2.line(r, (L + kk.shape[1] + 18, y + kk.shape[0] // 2), (pw - 58, y + kk.shape[0] // 2), 1., 2)
    im[..., :3] = im[..., :3] * (1 - r[..., None] * .5) + np.array([.65, .17, .12]) * r[..., None] * .5
    y += kk.shape[0] + 22; paste(tx, L, y); y += tx.shape[0] + 18
    if sb is not None: paste(sb, L, y)
    for px in (40, pw - 40):  # brass pins
        p = np.zeros((ph, pw), np.float32); cv2.circle(p, (px, 30), 9, 1., -1, cv2.LINE_AA)
        hl = np.zeros((ph, pw), np.float32); cv2.circle(hl, (px - 3, 27), 3, 1., -1, cv2.LINE_AA)
        im[..., :3] = im[..., :3] * (1 - p[..., None]) + np.array([.72, .56, .26]) * p[..., None]
        im[..., :3] = im[..., :3] * (1 - hl[..., None]) + np.array([1., .93, .7]) * hl[..., None]
    return im


def placard(c, t, text, sub=None, at=0., kicker='NOW SHOWING', y=480, x=CX):
    a = eo3(prog(t, at, at + .22))
    if a <= 0: return c
    im = cache('pl_' + text + str(sub) + kicker, lambda: _placard_img(text, sub, kicker))
    u = max(0., t - at); ang = 6. * math.exp(-5 * u) * math.cos(13 * u)
    h, w = im.shape[:2]; P = 60; big = np.zeros((h + 2 * P, w + 2 * P, 4), np.float32); big[P:P + h, P:P + w] = im
    M = cv2.getRotationMatrix2D(((w + 2 * P) / 2, P + 30), ang, 1.)
    big = cv2.warpAffine(big, M, (w + 2 * P, h + 2 * P), flags=cv2.INTER_LINEAR)
    sh = big.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(big[..., 3], (0, 0), 14) * .75
    yy = y - 90 * (1 - a)
    c = put_rgba(c, sh, x + 10, yy + 18, a)
    return put_rgba(c, big, x, yy, a)


# ---------------------------------------------------------------- gallery world (NOW cards as exhibits)
def env_gallery(t, cam=0.):
    c = cache('gal_bg', lambda: _gal_bg())
    c = np.roll(c, int(cam), 1).copy()
    return c


def _gal_bg():
    wall = np.array([.30, .22, .20], np.float32) * (1 - gy[..., None] / H * .35)
    c = np.broadcast_to(wall, (H, W, 3)).copy()
    nz = np.random.default_rng(9).normal(0, 1, (H // 8, W // 8)).astype(np.float32)
    c += cv2.resize(cv2.GaussianBlur(nz, (0, 0), 1.5), (W, H))[..., None] * .012
    m = (gy > 1330).astype(np.float32); fl = np.array([.18, .12, .09], np.float32) * (1 - (gy[..., None] - 1330) / 900 * .4)
    c = c * (1 - m[..., None]) + fl * m[..., None]
    for yy in range(1360, H, 70): c[yy:yy + 3] *= .7
    c[1318:1332] = np.array([.42, .32, .26]); c[1330:1336] = .06
    return np.clip(c, 0, 1).astype(np.float32)


def spot(c, x, top, y, r, k=1.):
    m = Z(); cv2.fillPoly(m, [np.int32([[x - 40, top], [x + 40, top], [x + r, y], [x - r, y]])], 1.)
    m = cv2.GaussianBlur(m, (0, 0), 30)
    pool = Z(); cv2.ellipse(pool, (int(x), int(y)), (int(r * 1.1), int(r * .55)), 0, 0, 360, 1., -1); pool = cv2.GaussianBlur(pool, (0, 0), 50)
    return screen(c, (m * .22 + pool * .55)[..., None] * np.array([1., .9, .7], np.float32) * k)


def framed(c, name, x, y, h, a=1., yaw=0., gold=True):
    """card hung in a thick cartoon frame on the gallery wall"""
    w = h * .716; fw = 46
    m = Z(); cv2.rectangle(m, (int(x - w / 2 - fw), int(y - h / 2 - fw)), (int(x + w / 2 + fw), int(y + h / 2 + fw)), 1., -1)
    sh = cv2.GaussianBlur(np.roll(np.roll(m, 22, 0), 14, 1), (0, 0), 18)
    c = c * (1 - sh[..., None] * .6 * a)
    c = toon(c, m, (.78, .60, .25) if gold else (.12, .10, .09), ow=7, k=a, shade=(y - h / 2, y + h / 2, .35))
    mt = Z(); cv2.rectangle(mt, (int(x - w / 2 - 14), int(y - h / 2 - 14)), (int(x + w / 2 + 14), int(y + h / 2 + 14)), 1., -1)
    c = c * (1 - mt[..., None] * a) + PAPER * mt[..., None] * a
    c, _ = card3d(c, name, x, y, h, yaw, 0, 0, thick=4, shadow=.25, alpha=a)
    return c


def S_museum(t, dur=2.0, foot=('DEBUT VS NOW', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO')):
    cam = lerp(60, -60, eio(prog(t, 0, dur)))
    c = env_gallery(t, cam)
    ex = [('torn.png', 190, 1010, 440), ('belli.png', 540, 975, 520), ('clef.png', 890, 1010, 440)]
    for i, (n, x, y, h) in enumerate(ex):
        c = spot(c, x + cam, 0, y + h / 2 + 330, 240)
    for i, (n, x, y, h) in enumerate(ex):
        a = eo3(prog(t, .05 + i * .12, .35 + i * .12))
        c = framed(c, n, x + cam, y + 30 * (1 - a), h, a)
    c = motes(c, t, 5, 60, .45)
    # visitors walk in from the sides and stop to look; one points at the middle card
    px = cam * 1.6
    c = person(c, lerp(-200, 250, eo3(prog(t, 0, .9))) + px, 1500, 1.25, body=(.20, .40, .62), hair=(.12, .08, .06), arm=eo3(prog(t, .9, 1.3)) * .9, side=1)
    c = person(c, lerp(1300, 820, eo3(prog(t, .2, 1.1))) + px, 1530, 1.15, body=(.78, .35, .25), hair=(.35, .20, .10), cap=(.95, .80, .25))
    c = placard(c, t, 'THEIR NEWEST CARDS', 'WHITE FLARE · ASCENDED HEROES', at=.1, kicker='NOW SHOWING · 2025–26')
    return fin(c, t, foot)


SC['museum'] = S_museum


# ---------------------------------------------------------------- archive box: the DEBUT cards under dust, a cartoon breath blows it off
def _kraft():
    c = np.broadcast_to(np.array([.20, .13, .08], np.float32), (H, W, 3)).copy()
    nz = np.random.default_rng(3).normal(0, 1, (H // 6, W // 6)).astype(np.float32)
    c += cv2.resize(cv2.GaussianBlur(nz, (0, 0), 1), (W, H))[..., None] * .02
    for x in range(0, W, 180): c[:, x:x + 6] *= .7  # floor planks
    return c


def _dust():
    rg = np.random.default_rng(8); n = rg.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    d = cv2.resize(cv2.GaussianBlur(n, (0, 0), 6), (W, H)); d = (d - d.min()) / (d.max() - d.min())
    sp = (rg.uniform(0, 1, (H, W)) > .985).astype(np.float32) * .5
    return np.clip(.55 + .45 * d + sp, 0, 1).astype(np.float32)


def S_attic(t, dur=2.4, blow=(.7, 1.5), foot=('THEIR FIRST CARDS', 'AQUAPOLIS 2003 · BW PROMO 2010 · HGSS 2010')):
    z = lerp(1.0, 1.06, eio(prog(t, 0, dur)))
    c = cache('kraft', _kraft).copy()
    # open cardboard box (top-down): walls + flaps
    bx0, by0, bx1, by1 = 110, 760, 970, 1480
    box = Z(); cv2.rectangle(box, (bx0, by0), (bx1, by1), 1., -1)
    c = c * (1 - cv2.GaussianBlur(np.roll(box, 30, 0), (0, 0), 25)[..., None] * .6)
    c = toon(c, box, (.62, .44, .26), ow=9)
    inner = Z(); cv2.rectangle(inner, (bx0 + 50, by0 + 50), (bx1 - 50, by1 - 50), 1., -1)
    c = toon(c, inner, (.36, .24, .14), ow=5, shade=(by0, by1, -.3))
    for fl in ([[bx0, by0], [bx1, by0], [bx1 - 60, by0 - 150], [bx0 + 60, by0 - 150]], [[bx0, by1], [bx1, by1], [bx1 - 70, by1 + 130], [bx0 + 70, by1 + 130]]):
        f = Z(); cv2.fillPoly(f, [np.int32(fl)], 1.); c = toon(c, f, (.70, .52, .32), ow=9)
    lab = text_rgba('ARCHIVE · 2003–2010', 30, fill=(60, 40, 25), track=6); c = put_c(c, lab, CX, by0 - 75, .9)
    # dusty debut cards lying in the box
    cards = [('mil03.png', 330, 1110, 7), ('arc.png', 750, 1080, -6), ('pansage.png', 540, 1150, 2)]
    dust = cache('dust', _dust)
    for i, (n, x, y, r) in enumerate(cards):
        c, q = card3d(c, n, x, y, 560, 0, 0, math.radians(r), thick=5, shadow=.7)
    # dust layer over the cards, cleared by the breath from the left
    u = prog(t, *blow); edge = lerp(-200, 1300, eio(u))
    clear = np.clip((edge - gx - .25 * (gy - 1000)) / 160, 0, 1)
    dm = inner * (1 - clear)
    gray = c.mean(2, keepdims=True)
    c = c * (1 - dm[..., None] * .82) + (gray * .35 + np.array([.66, .62, .55]) * dust[..., None] * .65) * dm[..., None] * .82
    # dust particles lifted off the cards and blown away by the gust (front moves left -> right with the clear edge)
    P = cache('dustP', lambda: np.random.default_rng(12).uniform(0, 1, (2200, 5)).astype(np.float32))
    pm = np.zeros((H // 2, W // 2), np.float32); pb = np.zeros((H // 2, W // 2), np.float32)
    for x0, y0, s_, sp, ph in P:
        px = 140 + x0 * 800; py = 820 + y0 * 600
        tp = (px + .25 * (py - 1000) + 200) / 1500 * (blow[1] - blow[0]) + blow[0]   # when the edge passes
        dt = t - tp
        if dt < -.05 or dt > 1.4: continue
        if dt < 0: continue
        v = 700 + 900 * sp; xx = px + v * dt + 40 * math.sin(ph * 9 + dt * 6); yy = py - (220 + 300 * ph) * dt + 60 * dt * dt * 0 + 30 * math.sin(dt * 5 + ph * 7)
        a = (1 - dt / 1.4) * (.5 + .5 * s_)
        r = 3 + 7 * s_ * s_
        tgt = pb if s_ > .7 else pm
        cv2.circle(tgt, (int(xx / 2), int(yy / 2)), max(1, int(r / 2 * (3 if s_ > .7 else 1))), float(a), -1, cv2.LINE_AA)
    pm = cv2.resize(pm, (W, H)); pb = cv2.resize(cv2.GaussianBlur(pb, (0, 0), 6), (W, H)) * 1.5
    dcol = np.array([.92, .86, .74], np.float32)
    c = screen(c, (np.clip(pm * 1.6, 0, 1) + np.clip(pb, 0, 1) * .8)[..., None] * dcol)
    # faint wind streaks with the gust
    if 0 < u < 1:
        wl = Z()
        for j in range(7):
            yy = 760 + j * 110; x0 = lerp(-400, 1100, u) - (j % 3) * 120
            cv2.line(wl, (int(x0), yy), (int(x0 + 340), yy - 70), 1., 3, cv2.LINE_AA)
        c = screen(c, cv2.GaussianBlur(wl, (0, 0), 2)[..., None] * .35 * math.sin(u * math.pi))
    # dust specks kicked into the air after the blow
    c = motes(c, t, 9, 160 if t > blow[0] else 60, .8 if t > blow[0] else .4, drift=(120 if t > blow[0] else 6, -30), col=np.array([.9, .85, .75], np.float32))
    # sparkle on the clean cards
    if u >= 1:
        f = 1 - prog(t, blow[1], blow[1] + .35)
        for (n, x, y, r) in cards: c = flash(c, x, y, f, 220, 300, .25)
    if z != 1: c = cv2.resize(c, None, fx=z, fy=z)[int((H * z - H) / 2):int((H * z - H) / 2) + H, int((W * z - W) / 2):int((W * z - W) / 2) + W]
    c = placard(c, t, 'THEIR FIRST CARDS?', 'BLOW OFF THE DUST', at=.15, kicker='FROM THE ARCHIVE', y=440)
    return fin(c, t, foot)


SC['attic'] = S_attic


def eio(x): return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- cartoon bedroom for the pack rip
def _room():
    c = np.broadcast_to(np.array([.36, .40, .58], np.float32), (H, W, 3)).copy() * (1 - gy[..., None] / H * .3)
    # wallpaper stripes
    for x in range(0, W, 90): c[:900, x:x + 40] *= 1.05
    # window with night sky + moon
    win = Z(); cv2.rectangle(win, (90, 330), (470, 760), 1., -1)
    sky = np.array([.10, .12, .28], np.float32); c = toon(c, win, sky, ow=13)
    mo = Z(); cv2.circle(mo, (360, 440), 55, 1., -1, cv2.LINE_AA); c = toon(c, mo, (1., .95, .75), ow=5)
    rg = np.random.default_rng(2)
    for _ in range(14): cv2.circle(c, (int(rg.uniform(110, 450)), int(rg.uniform(350, 740))), 3, (1., 1., .9), -1)
    fr = Z(); cv2.line(fr, (280, 330), (280, 760), 1., 12); cv2.line(fr, (90, 545), (470, 545), 1., 12); c = c * (1 - fr[..., None]) + np.array([.95, .92, .85]) * fr[..., None]
    # shelf with toy boxes
    sh = Z(); cv2.rectangle(sh, (600, 690), (1040, 720), 1., -1); c = toon(c, sh, (.55, .36, .22), ow=7)
    for i, (w_, h_, col) in enumerate([(90, 150, (.9, .3, .25)), (70, 110, (.25, .6, .9)), (110, 190, (.95, .8, .25)), (80, 130, (.4, .75, .4))]):
        x0 = 620 + sum([90, 70, 110, 80][:i]) + i * 14; b = Z(); cv2.rectangle(b, (x0, 690 - h_), (x0 + w_, 690), 1., -1); c = toon(c, b, col, ow=7)
    # poster
    po = Z(); cv2.rectangle(po, (640, 250), (960, 470), 1., -1); c = toon(c, po, (.98, .85, .35), ow=9)
    st = Z(); cv2.fillPoly(st, [np.int32([[800, 280], [830, 350], [905, 360], [850, 405], [865, 450], [800, 425], [735, 450], [750, 405], [695, 360], [770, 350]])], 1.); c = toon(c, st, (.95, .45, .25), ow=6)
    # desk
    d = (gy > 1180).astype(np.float32); c = toon(c, d, (.62, .40, .24), ow=11, shade=(1180, H, .45))
    for yy in (1300, 1450, 1620): c[yy:yy + 4] *= .75
    return np.clip(c, 0, 1).astype(np.float32)


def S_rip2(t, dur=2.9, foot=('WHITE FLARE · ASCENDED HEROES', 'POKÉMON TCG · 2025–2026')):
    bob = 10 * math.sin(t * 2.2)
    c = np.roll(cache('room', _room), int(bob), 0).copy()
    # lamp glow
    c = screen(c, cv2.GaussianBlur((np.hypot(gx - 900, gy - 1100) < 500).astype(np.float32), (0, 0), 120)[..., None] * np.array([.35, .28, .15], np.float32))
    packs = (('pack_wf.png', ('galv', 'hilda'), 'WHITE FLARE', 0., 1.0, 1.45), ('pack_ah.png', ('belli', 'clef'), 'ASCENDED HEROES', 1.55, 1.9, 2.25))
    c = _rip_core(c, t, packs)
    return fin(c, t, foot)


SLEEVE = np.array([.85, .30, .28], np.float32)


def _rip_core(c, t, packs):
    for pi, (pk, cards, name, t_in, t_rip, t_lab) in enumerate(packs):
        nxt = packs[pi + 1][3] if pi + 1 < len(packs) else 99
        if t < t_in or t > nxt + .35: continue
        e_in = eo3(prog(t, t_in, t_in + .3)); e_out = eo3(prog(t, nxt, nxt + .3))
        ox = lerp(900, 0, e_in) - 1000 * e_out
        P = rgba(pk, 1000); ph, pw = P.shape[:2]; cut = int(ph * .075)
        body = P.copy(); body[:cut, :, 3] = 0
        top = P.copy(); top[cut:, :, 3] = 0
        for x in range(0, pw, 14):
            j = 10 if (x // 14) % 2 else -6
            body[cut:cut + max(0, j), x:x + 14, 3] = 0
        # anticipation: squash + shake right before the rip
        ant = prog(t, t_rip - .3, t_rip)
        wob = (2.5 * math.sin(t * 7) + 4 * ant * math.sin(t * 60)) * (1 - prog(t, t_rip, t_rip + .2))
        cx, cy = CX + ox, 1000 + 10 * math.sin(t * 1.5)
        r = eo3(prog(t, t_rip, t_rip + .3))
        def cardsL(c, front):
            for i, nm in enumerate(cards):
                q = prog(t, t_rip + .1 + i * .1, t_rip + .6 + i * .1)
                if q <= 0 or (q >= .45) != front: continue
                o = i - (len(cards) - 1) / 2; u = eo3(q); hh = lerp(440, 620, u); xx = cx + o * lerp(0, 320, u); yy = lerp(cy - 150, 900 - i * 30, u)
                if front and q < 1:  # motion trail
                    tr = Z(); cv2.line(tr, (int(xx), int(yy + 200)), (int(lerp(cx, xx, .3)), int(cy - 100)), 1., 60, cv2.LINE_AA)
                    c = screen(c, cv2.GaussianBlur(tr, (0, 0), 20)[..., None] * .35 * (1 - q))
                c, _ = card3d(c, nm + '.png', xx, yy, hh, o * .3 * (1 - u), .1 * (1 - u), o * .2, thick=8, shadow=.5, alpha=min(1, q * 4) * (1 - e_out))
            return c
        c = cardsL(c, False)
        sh = warp_rgba(np.dstack([np.zeros((ph, pw, 3), np.float32), body[..., 3]]), cx + 26, cy + 40, wob)
        c = c * (1 - cv2.GaussianBlur(sh[..., 3], (0, 0), 24)[..., None] * .6)
        # pack with ink outline
        bl = warp_rgba(body, cx, cy, wob); olm = cv2.dilate(bl[..., 3], np.ones((11, 11), np.uint8)) - bl[..., 3]
        c = c * (1 - olm[..., None]) + INK * olm[..., None]; c = lay(c, bl)
        tx, ty = cx - pw / 2 + 40, cy - ph / 2 + cut + 70
        # sleeves (hoodie cuffs) reaching in from the bottom corners
        for sx, sy, ex, ey in ((-120, H + 100, tx - 120, ty + 140), ):
            s_ = Z(); cv2.line(s_, (int(sx), int(sy)), (int(ex), int(ey)), 1., 190, cv2.LINE_AA); c = toon(c, s_, SLEEVE, ow=11)
        paint, m, th = hand(c, tx - 40, ty, -8, -1)
        c = paint(c, m)
        tsx = cx + lerp(0, 300, r); tsy = cy - ph / 2 + cut / 2 - lerp(0, 240, r); ta = wob + lerp(0, -24, r)
        s2 = Z(); cv2.line(s2, (W + 140, H + 100), (int(tsx + pw / 2 + 110), int(tsy + 150)), 1., 190, cv2.LINE_AA); c = toon(c, s2, SLEEVE, ow=11)
        c = lay(c, warp_rgba(top, tsx, tsy + ph / 2 - cut / 2, ta), 1 - prog(t, t_rip + .5, t_rip + .7))
        paint2, m2, th2 = hand(c, tsx + pw / 2 - 40, tsy + 10, ta + 8, 1)
        c = paint2(c, m2); c = paint(c, th); c = paint2(c, th2)
        f = 1 - prog(t, t_rip, t_rip + .4)
        y0 = int(cy - ph / 2 + cut)
        if t >= t_rip and f > 0:
            # comic burst behind the onomatopoeia + radial speed lines
            sp = Z(); rg = np.random.default_rng(int(t_rip * 10))
            for _ in range(46):
                a_ = rg.uniform(0, 6.283); r0 = rg.uniform(160, 260); r1 = r0 + rg.uniform(200, 520)
                cv2.line(sp, (int(cx + r0 * math.cos(a_)), int(y0 + r0 * math.sin(a_))), (int(cx + r1 * math.cos(a_)), int(y0 + r1 * math.sin(a_))), 1., 4, cv2.LINE_AA)
            c = c * (1 - sp[..., None] * .7 * f) + np.array([1., .97, .85]) * sp[..., None] * .7 * f
            c = flash(c, cx, y0, f, 500, 260, .35)
        # RIIIP! comic text
        k = eo3(prog(t, t_rip, t_rip + .12)) * (1 - prog(t, t_rip + .5, t_rip + .65))
        if k > 0:
            o = cache('ripT', lambda: V.D.outline_text('RIIIP!', 150, 10))
            ft = text_rgba('RIIIP!', 150, fill=(255, 216, 77), track=4)
            sc_ = lerp(1.6, 1., k) if prog(t, t_rip, t_rip + .12) < 1 else 1 + .03 * math.sin(t * 40)
            c = put_rgba(c, ft, cx + 150, y0 - 150, k, sc_); c = put_rgba(c, o, cx + 150, y0 - 150, k, sc_)
        c = cardsL(c, True)
        c = placard(c, t, name, 'OPEN A PACK…', at=t_lab, kicker='PACK OPENING', y=400) if e_out < .5 else c
    return c


SC['rip2'] = S_rip2


# ---------------------------------------------------------------- storm field, fuller ground (barn, fence, flying hay)
def S_storm2(t, dur=1.85, foot=('', ''), ch=None, txt='HIS BIGGEST', txt2='RECENT CARD'):
    d = eo3(prog(t, 0, 1.0))
    c = env_pasture(t)
    sky = np.array([.20, .24, .22], np.float32) * (1 - gy[..., None] / H * .4)
    k = (d * (gy < 1000) * .85)[..., None]
    c = c * (1 - k) + sky * k
    c = c * (1 - .35 * d)
    cl = cache('sf_cl', lambda: V._noise(17, 3, 2))
    cm = np.roll(np.clip(cl - .45, 0, 1) * 2, int(t * 160), 1) * (gy < 760) * d
    c = c * (1 - cm[..., None] * .6) + np.array([.30, .32, .30], np.float32) * cm[..., None] * .6
    # barn (left, mid-ground)
    bn = Z(); cv2.fillPoly(bn, [np.int32([[90, 1210], [370, 1210], [370, 1010], [230, 900], [90, 1010]])], 1.); c = toon(c, bn, (.62, .20, .16), ow=9, shade=(900, 1210, .3))
    dr = Z(); cv2.rectangle(dr, (180, 1080), (280, 1210), 1., -1); c = toon(c, dr, (.92, .88, .80), ow=7)
    xx_ = Z(); cv2.line(xx_, (180, 1080), (280, 1210), 1., 8); cv2.line(xx_, (280, 1080), (180, 1210), 1., 8); c = c * (1 - xx_[..., None]) + INK * xx_[..., None]
    c = _windmill(c, t, 860, 1120, .95, spin=lerp(1.5, 14, d))
    c = _funnel(c, t, 560, 700, 1250, prog(t, .3, 1.3))
    # dust ring where the funnel touches ground
    g = prog(t, 1.0, 1.4)
    if g > 0:
        dm = Z(); cv2.ellipse(dm, (560 + int(40 * math.sin(t * 3)), 1250), (int(220 * g), int(50 * g)), 0, 0, 360, 1., -1, cv2.LINE_AA)
        c = toon(c, cv2.GaussianBlur(dm, (0, 0), 2), (.55, .50, .40), ow=5, k=.8)
    # fence posts in the foreground, wobbling in the wind
    fm = Z()
    for i, x in enumerate(range(40, W, 130)):
        lean = 6 * math.sin(t * 6 + i) * d
        cv2.line(fm, (x, 1560), (int(x + lean), 1360), 1., 26)
    cv2.line(fm, (0, 1420), (W, 1410 + int(8 * math.sin(t * 5) * d)), 1., 16); cv2.line(fm, (0, 1500), (W, 1495), 1., 16)
    c = toon(c, fm, (.78, .66, .48), ow=7)
    # hay + leaves whipping across
    c = S2.leaves(c, t * 2.5, seed=21, n=30, k=1.)
    rg = np.random.default_rng(5)
    hm = Z()
    for j in range(14):
        sp = rg.uniform(500, 1100); xx = (rg.uniform(0, W) + t * sp * d) % (W + 200) - 100; yy = rg.uniform(700, 1400) + 40 * math.sin(t * 4 + j)
        a_ = t * 8 + j; L = 40
        cv2.line(hm, (int(xx - L * math.cos(a_)), int(yy - L * math.sin(a_))), (int(xx + L * math.cos(a_)), int(yy + L * math.sin(a_))), 1., 7, cv2.LINE_AA)
    c = c * (1 - hm[..., None] * d) + np.array([.95, .82, .45]) * hm[..., None] * d
    c = lightning(c, t, .25, 41, 300, 640); c = lightning(c, t, 1.25, 77, 760, 420)
    c = bigtext(c, txt, CX, 450, prog(t, .3, .5), size=96); c = bigtext(c, txt2, CX, 565, prog(t, .45, .65), size=96)
    return fin(c, t, foot, ch)


SC['storm2'] = S_storm2


# ---------------------------------------------------------------- "still hunted": cartoon collectors with flashlights sweep the vault
def S_hunt(t, dur=2.95, **kw):
    c = V.S_hero(t, dur, **kw)
    for i, (x0, ph) in enumerate(((140, 0.), (940, 1.7), (540, 3.1))):
        ang = -1.57 + .5 * math.sin(t * 1.6 + ph) * (1 - prog(t, 1.5, 1.9)); ang = lerp(ang, math.atan2(900 - 1650, 540 - x0), prog(t, 1.5, 1.9))
        bm = Z(); L = 1500; sp = .16
        cv2.fillPoly(bm, [np.int32([[x0, 1650], [x0 + L * math.cos(ang - sp), 1650 + L * math.sin(ang - sp)], [x0 + L * math.cos(ang + sp), 1650 + L * math.sin(ang + sp)]])], 1.)
        c = screen(c, cv2.GaussianBlur(bm, (0, 0), 16)[..., None] * np.array([.34, .31, .22], np.float32))
    for x, s, bd, hr, cap in ((120, 1.0, (.25, .30, .40), (.10, .08, .07), (.85, .25, .2)), (960, 1.05, (.30, .25, .20), (.35, .22, .12), None)):
        c = person(c, x, 1650 + 6 * math.sin(t * 3 + x), s * .85, body=bd, hair=hr, arm=.55, side=1 if x < 540 else -1, cap=cap)
    return c


SC['hunt'] = S_hunt


# ---------------------------------------------------------------- most wanted: crowd of cartoon fans reaching for the mystery cards
def S_crowd(t, dur=2.95, foot=('', ''), ch=None):
    c = V.ENV['arena'](t)
    c = bigtext(c, 'MOST WANTED', CX, 520, prog(t, .3, .5), size=104)
    c = bigtext(c, 'TRAINER CARDS', CX, 640, prog(t, .45, .65), size=70)
    for i, x in enumerate([260, 540, 820]):
        e = eo3(prog(t, .2 + i * .15, .6 + i * .15)); hh = 520
        im = cache('cback', _cardback)
        if e > 0: c, q = card3d(c, None, x, lerp(1700, 980, e) + 6 * math.sin(t + i), hh, (1 - i) * .25 + .1 * math.sin(t * 1.3 + i), .06, 0, img=cv2.resize(im, (int(hh * .716), hh)), thick=8, shadow=.7)
    cols = [(.20, .40, .62), (.78, .35, .25), (.35, .55, .30), (.55, .30, .55), (.85, .65, .25), (.25, .25, .30)]
    hairs = [(.12, .08, .06), (.35, .20, .10), (.05, .05, .05), (.60, .40, .20)]
    for j, (x, yb, s) in enumerate(((80, 1430, .95), (330, 1460, 1.0), (590, 1440, .95), (850, 1470, 1.0), (1040, 1430, .9), (200, 1560, 1.15), (720, 1580, 1.15))):
        jump = abs(math.sin(t * 5 + j * 1.3)) * 25 * prog(t, .5, .8)
        c = person(c, x, yb - jump, s, body=cols[j % 6], hair=hairs[j % 4], arm=.6 + .4 * abs(math.sin(t * 4 + j)) * prog(t, .4, .8), side=1 if j % 2 else -1)
    return fin(c, t, foot, ch)


SC['crowd'] = S_crowd


# ---------------------------------------------------------------- outro: collection wall (all cards framed) + placard
def S_wall(t, dur=3.2, foot=('YOUR COLLECTION?', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO')):
    cam = lerp(-40, 40, eio(prog(t, 0, dur)))
    c = env_gallery(t, cam)
    grid = [('mil03', 'torn', 'mario'), ('pansage', 'belli', 'gold'), ('arc', 'hilda', 'clef')]
    for r, row in enumerate(grid):
        for k, n in enumerate(row):
            x, y = 230 + k * 310 + cam, 820 + r * 320
            a = eo3(prog(t, .1 + (r * 3 + k) * .06, .35 + (r * 3 + k) * .06))
            if a > 0: c = framed(c, n + '.png', x, y + 20 * (1 - a), 250, a, gold=(k != 0))
    c = spot(c, CX + cam, 0, 1400, 500, .6)
    c = person(c, lerp(-200, 260, eo3(prog(t, .3, 1.2))), 1640, 1.0, body=(.20, .40, .62), hair=(.12, .08, .06), arm=eo3(prog(t, 1.2, 1.6)) * .8, side=1)
    c = person(c, 860, 1670, .95, body=(.85, .65, .25), hair=(.35, .20, .10), cap=(.25, .45, .75))
    c = placard(c, t, 'IN YOUR BINDER?', 'WHICH ONES DO YOU HAVE?', at=.1, kicker='YOUR COLLECTION', y=400)
    return fin(c, t, foot)


SC['wall'] = S_wall


# ---------------------------------------------------------------- comments: cartoon hands holding a phone, comments pop up
def S_phone(t, dur=1.3, foot=('SPILL IN THE COMMENTS', 'KARD AVENUE')):
    c = cache('room', _room).copy() * .7
    c = cv2.GaussianBlur(c, (0, 0), 6)
    e = eo3(prog(t, 0, .25)); y = lerp(1500, 1060, e)
    ph = Z(); cv2.rectangle(ph, (250, int(y - 520)), (830, int(y + 560)), 1., -1)
    c = toon(c, ph, (.08, .08, .10), ow=11)
    sc = Z(); cv2.rectangle(sc, (275, int(y - 480)), (805, int(y + 520)), 1., -1)
    c = c * (1 - sc[..., None]) + np.array([.96, .95, .93]) * sc[..., None]
    for i, (msg, at, ac) in enumerate((('KOUKI TORNADUS!!', .15, (.85, .35, .25)), ('I HAVE THE BELLIBOLT SAR', .35, (.25, .5, .8)), ('HILDA SAR <3', .55, (.4, .65, .35)), ('NEED THE ARCANINE', .75, (.85, .65, .2)))):
        a = eo3(prog(t, at, at + .15))
        if a <= 0: continue
        yy = y - 380 + i * 170
        av = Z(); cv2.circle(av, (330, int(yy)), 32, 1., -1, cv2.LINE_AA); c = toon(c, av, ac, ow=5, k=a)
        bb = Z(); cv2.rectangle(bb, (380, int(yy - 40)), (785, int(yy + 40)), 1., -1); c = toon(c, bb, (.88, .88, .90), ow=3, k=a)
        tx = text_rgba(msg, 27, fill=(15, 15, 15), track=1); c = put_c(c, tx, 582, yy, a)
        c = flash(c, 582, yy, (1 - prog(t, at, at + .25)) * (t > at), 220, 60, .2)
    # hands on both sides of the phone
    for side in (-1, 1):
        s_ = Z(); cv2.line(s_, (int(CX + side * 700), H + 50), (int(CX + side * 330), int(y + 420)), 1., 200, cv2.LINE_AA); c = toon(c, s_, SLEEVE, ow=11)
        hm = Z(); cv2.ellipse(hm, (int(CX + side * 300), int(y + 300)), (70, 130), side * 10, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, hm, SKIN, ow=9)
        th = Z(); cv2.ellipse(th, (int(CX + side * 260), int(y + 150)), (26, 60), -side * 25, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, th, SKIN, ow=7)
    c = placard(c, t, 'SPILL IT!', 'TELL US IN THE COMMENTS', at=0., kicker='YOUR TURN', y=400)
    return fin(c, t, foot)


SC['phone'] = S_phone


# ---------------------------------------------------------------- DEBUT vs NOW split, lowered away from the logo
def S_vs2(t, dur=2.2, top='mil03.png', bot='torn.png', foot=('DEBUT VS NOW', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO'), h=600):
    D = V.D
    c = D.G.world('noir', t, dur) * .8
    m = Z(); cv2.line(m, (-50, 1330), (W + 50, 720), 1., 4, cv2.LINE_AA)
    d = eo3(prog(t, .1, .5)); c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 3) * d * .9 + cv2.GaussianBlur(m, (0, 0), 24) * d * 1.5] * 3))
    ea = eo3(prog(t, 0, .4)); dr = 8 * math.sin(t * 1.1)
    xa, ya = lerp(-300, 330, ea) + dr, 700
    k = prog(t, .35, .75)
    ia = rgba(top, h); ia = bw(ia, 1.15) * k + ia * (1 - k)
    c, _ = card3d(c, None, xa, ya, h, .32, .04, -.05, img=ia, thick=10, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .2, 1.2)))
    c = D.tag(c, 'DEBUT · 2003', xa + 400, ya - 60, eo3(prog(t, .25, .55)), size=28)
    eb = eo3(prog(t, .35, .7))
    if eb > 0:
        c, _ = card3d(c, bot, lerp(1400, 750, eb) - dr, 1170, lerp(h * 1.15, h, eb), -.30, .04, .05, thick=10, shadow=.7,
                      glow=(.22, .22, .22), sweep=lerp(-.3, 1.3, prog(t, .65, 1.75)))
        f = (1 - prog(t, .65, .9)) * (t >= .65)
        if f > 0: c = flash(c, 750, 1170, f, 500, 600, .5)
    c = D.tag(c, 'NOW · 2025', 330, 1210, eo3(prog(t, .55, .85)), size=28)
    c = bigtext(c, 'DEBUT', CX, 860, prog(t, .7, .9), size=150, track=8); c = bigtext(c, 'VS NOW', CX, 1030, prog(t, .85, 1.05), size=150, track=8)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC['vs2'] = S_vs2


# ---------------------------------------------------------------- DEBUT vs NOW: archive half | gallery half, cards side by side, VS seal, title below
def _vs3_bg():
    L = cache('kraft', _kraft) * np.array([1.3, 1.12, .9], np.float32)
    R = _gal_bg()
    m = np.clip((gx - CX) / 6 + .5, 0, 1)[..., None]
    c = L * (1 - m) + R * m
    d = cache('dust', _dust); c = c * (1 - (1 - m) * .25) + (1 - m) * .25 * d[..., None] * np.array([.6, .55, .48])
    return np.clip(c, 0, 1).astype(np.float32)


def S_vs3(t, dur=2.2, top='mil03.png', bot='torn.png', foot=('DEBUT VS NOW', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO')):
    c = cache('vs3bg', _vs3_bg).copy()
    c = spot(c, 810, 0, 1250, 260, eo3(prog(t, .3, .6)))
    c = motes(c, t, 9, 70, .5, drift=(6, -18), col=np.array([.9, .85, .75], np.float32))
    ea = eo3(prog(t, 0, .35)); eb = eo3(prog(t, .3, .65)); fl = 6 * math.sin(t * 1.2)
    h = 560
    if ea > 0:
        im = rgba(top, h); g = .6; dz = cv2.resize(cache('dust', _dust), (im.shape[1], im.shape[0]))[..., None]
        im = np.concatenate([(bw(im, 1.1)[..., :3] * g + im[..., :3] * (1 - g)) * .75 + dz * np.array([.62, .58, .5]) * .25, im[..., 3:]], 2)
        c, _ = card3d(c, None, 275, lerp(560, 860, ea) + fl, h, .18, .03, -.04, img=im, thick=8, shadow=.7, alpha=ea)
    if eb > 0:
        c, _ = card3d(c, bot, 805, lerp(1160, 860, eb) - fl, h, -.18, .03, .04, thick=8, shadow=.7, glow=(.25, .22, .15), alpha=eb,
                      sweep=lerp(-.3, 1.3, prog(t, .6, 1.6)))
        f = (1 - prog(t, .6, .85)) * (t >= .6)
        if f > 0: c = flash(c, 805, 860, f, 380, 480, .4)
    c = placard(c, t, 'DEBUT', '2003 · AQUAPOLIS', at=.2, kicker='THEN', y=1250, x=275) if False else c
    c = chipT(c, 'DEBUT · 2003', 275, 1205, eo3(prog(t, .2, .4)), 28)
    c = chipT(c, 'NOW · 2025', 805, 1205, eo3(prog(t, .5, .7)), 28)
    # VS seal between the cards
    v = eo3(prog(t, .75, .95))
    if v > 0:
        sm = Z(); cv2.circle(sm, (CX, 860), 78, 1., -1, cv2.LINE_AA); c = toon(c, sm, (.70, .17, .12), ow=9, k=v)
        c = put_c(c, text_rgba('VS', 66, fill=(250, 245, 235), track=2), CX, 860, v, lerp(1.6, 1, v))
        f = (1 - prog(t, .75, 1.0)) * (t >= .75)
        if f > 0: c = flash(c, CX, 860, f, 300, 300, .4)
    c = bigtext(c, 'DEBUT VS NOW', CX, 470, prog(t, .85, 1.05), size=112, track=6)
    c = put_c(c, text_rgba('3 ILLUSTRATORS · 2003 → 2025', 30, fill=(235, 225, 205), track=8), CX, 1350, eo3(prog(t, 1.0, 1.2)))
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC['vs3'] = S_vs3


# ---------------------------------------------------------------- DEBUT vs NOW: museum cross-section. Close on the dusty ARCHIVE room (debut card in a glass case),
# camera pulls back, the NOW room below lights up with its own storm screen + pedestal.
S_ = 2  # big-canvas scale


def _P(pts): return np.int32([[x * S_, y * S_] for x, y in pts])


def _rect(c, x0, y0, x1, y1, col, ow=6):
    cv2.rectangle(c, (int(x0 * S_), int(y0 * S_)), (int(x1 * S_), int(y1 * S_)), tuple(float(v) for v in col), -1)
    if ow: cv2.rectangle(c, (int(x0 * S_), int(y0 * S_)), (int(x1 * S_), int(y1 * S_)), tuple(float(v) for v in INK), ow * S_ // 2 + 2, cv2.LINE_AA)


def _xsec():
    B = np.zeros((H * S_, W * S_, 3), np.float32)
    gyb = np.mgrid[0:H * S_, 0:W * S_][0].astype(np.float32) / S_
    B[:] = np.array([.10, .07, .06])                                  # building shell (dark brick)
    for y in range(0, H, 36):
        B[y * S_:y * S_ + 3] *= .6
        off = 0 if (y // 36) % 2 else 40
        for x in range(off, W, 80): B[y * S_:(y + 36) * S_, x * S_:x * S_ + 3] *= .6
    # ---------------- ARCHIVE room
    _rect(B, 30, 250, 1050, 1000, (.44, .35, .24), 8)
    for x in range(30, 1050, 70): cv2.line(B, (x * S_, 250 * S_), (x * S_, 1000 * S_), (.36, .28, .19), 4)
    _rect(B, 30, 905, 1050, 1000, (.30, .20, .13), 6)                 # floor boards
    for x in range(30, 1050, 120): cv2.line(B, (x * S_, 905 * S_), ((x - 40) * S_, 1000 * S_), tuple(float(v) for v in INK), 3)
    rg = np.random.default_rng(4)
    for sx0 in (55, 760):                                             # shelves with boxes / binders / scrolls
        _rect(B, sx0, 300, sx0 + 265, 900, (.33, .22, .14), 6)
        for k, sy in enumerate((440, 590, 740, 890)):
            _rect(B, sx0 + 8, sy - 8, sx0 + 257, sy + 6, (.55, .38, .24), 4)
            x = sx0 + 16
            while x < sx0 + 240:
                kind = rg.integers(0, 3); w = int(rg.integers(34, 70))
                if x + w > sx0 + 250: break
                if kind == 0:
                    h = int(rg.integers(70, 110)); _rect(B, x, sy - 8 - h, x + w, sy - 8, (.66, .50, .32), 4)
                    _rect(B, x + 8, sy - 8 - h + 18, x + w - 8, sy - 8 - h + 36, (.92, .88, .78), 2)
                elif kind == 1:
                    h = int(rg.integers(95, 128)); col = [(.45, .18, .14), (.20, .28, .40), (.25, .35, .22)][int(rg.integers(0, 3))]
                    _rect(B, x, sy - 8 - h, x + 24, sy - 8, col, 4); w = 26
                else:
                    cv2.ellipse(B, ((x + w // 2) * S_, (sy - 30) * S_), (w // 2 * S_, 22 * S_), 0, 0, 360, (.88, .82, .66), -1)
                    cv2.ellipse(B, ((x + w // 2) * S_, (sy - 30) * S_), (w // 2 * S_, 22 * S_), 0, 0, 360, tuple(float(v) for v in INK), 5)
                x += w + 6
    _rect(B, 300, 880, 780, 915, (.55, .36, .22), 6)                  # table
    for lx in (320, 740): _rect(B, lx, 915, lx + 22, 1000, (.45, .30, .18), 4)
    _rect(B, 365, 345, 715, 880, (.20, .22, .22), 7)                  # glass case (dark interior)
    _rect(B, 350, 860, 730, 885, (.62, .48, .26), 5)                  # brass base
    for cx0, cy0 in ((30, 250), (1050, 250)):                         # cobwebs
        for r in (40, 80, 120):
            cv2.ellipse(B, (cx0 * S_, cy0 * S_), (r * S_, r * S_), 0, 0 if cx0 < 500 else 90, 90 if cx0 < 500 else 180, (.85, .82, .75), 2)
    cv2.line(B, (540 * S_, 250 * S_), (540 * S_, 300 * S_), tuple(float(v) for v in INK), 6)   # lamp cord
    cv2.fillPoly(B, [_P([[495, 300], [585, 300], [610, 335], [470, 335]])], (.30, .40, .30)); cv2.polylines(B, [_P([[495, 300], [585, 300], [610, 335], [470, 335]])], True, tuple(float(v) for v in INK), 6)
    # ---------------- slab
    _rect(B, 0, 1000, W, 1065, (.52, .50, .47), 8)
    # ---------------- NOW room
    _rect(B, 30, 1065, 1050, 1840, (.07, .09, .16), 8)
    gl = (gyb > 1740) & (gyb < 1840)
    B[gl] = B[gl] * .5 + np.array([.12, .14, .22]) * .5
    _rect(B, 110, 1120, 970, 1560, (.03, .03, .05), 8)                # big screen frame
    _rect(B, 420, 1620, 660, 1840, (.62, .62, .68), 7)                # pedestal
    cv2.ellipse(B, (540 * S_, 1620 * S_), (120 * S_, 22 * S_), 0, 0, 360, (.80, .80, .86), -1); cv2.ellipse(B, (540 * S_, 1620 * S_), (120 * S_, 22 * S_), 0, 0, 360, tuple(float(v) for v in INK), 6)
    return B


def _view(B, cx, cy, z):
    w, h = W / z, H / z; x0, y0 = (cx - w / 2) * S_, (cy - h / 2) * S_
    M = np.float32([[W / (w * S_), 0, -x0 * W / (w * S_)], [0, H / (h * S_), -y0 * H / (h * S_)]])
    return cv2.warpAffine(B, M, (W, H), flags=cv2.INTER_AREA if z < 1.9 else cv2.INTER_LINEAR, borderValue=(.08, .06, .05))


def S_xsec(t, dur=2.2, top='mil03.png', bot='torn.png', foot=('DEBUT VS NOW', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO')):
    B = cache('xsec', _xsec)
    p = eio(prog(t, .55, 1.35)); z = lerp(2.05, 1.0, p); cx = 540 + 10 * math.sin(t * 1.3) * (1 - p); cy = lerp(615, 1040, p)
    c = _view(B, cx, cy, z)
    T = lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)
    # NOW screen content: storm world, switched on at 1.2
    on = eo3(prog(t, 1.15, 1.35))
    x0, y0 = T(118, 1128); x1, y1 = T(962, 1552)
    if on > 0 and y0 < H:
        xi0, yi0, xi1, yi1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
        if xi1 > xi0 and yi1 > yi0:
            st = cv2.resize(V.env_storm(t), (int(x1 - x0), int(y1 - y0)))
            sub = st[yi0 - int(y0):yi1 - int(y0), xi0 - int(x0):xi1 - int(x0)]
            hh_, ww_ = sub.shape[:2]; c[yi0:yi0 + hh_, xi0:xi0 + ww_] = c[yi0:yi0 + hh_, xi0:xi0 + ww_] * (1 - on) + sub * on
    # lights: archive bulb (always), NOW led strip + spot (after switch-on)
    bx, by = T(540, 345)
    c = screen(c, cv2.GaussianBlur((np.hypot(gx - bx, (gy - by) * .7) < 320 * z).astype(np.float32), (0, 0), 90)[..., None] * np.array([.30, .22, .10], np.float32) * (.85 + .15 * math.sin(t * 9)))
    led = Z(); ly = T(0, 1085)[1]; cv2.line(led, (int(T(40, 0)[0]), int(ly)), (int(T(1040, 0)[0]), int(ly)), 1., max(2, int(6 * z)))
    c = screen(c, (cv2.GaussianBlur(led, (0, 0), 8) * 2 + led)[..., None] * np.array([.3, .8, 1.], np.float32) * on)
    sx, sy = T(540, 1620); c = spot(c, sx, int(T(0, 1070)[1]), sy, 200 * z, on * .9)
    # cards
    ha = 430 * z; ax, ay = T(540, 610)
    im = rgba(top, int(ha)); g = .55; dz = cv2.resize(cache('dust', _dust), (im.shape[1], im.shape[0]))[..., None]
    im = np.concatenate([(bw(im, 1.1)[..., :3] * g + im[..., :3] * (1 - g)) * .78 + dz * np.array([.62, .58, .5]) * .22, im[..., 3:]], 2)
    c, _ = card3d(c, None, ax, ay + 4 * math.sin(t), ha, .06 * math.sin(t * .8), 0, 0, img=im, thick=5, shadow=.6)
    # glass reflections over the case
    gx0, gy0 = T(365, 345); gx1, gy1 = T(715, 880); gm = Z()
    for k in (0, 1):
        o = k * 90 * z + lerp(-200, 200, prog(t, 0, dur)) * z
        cv2.line(gm, (int(gx0 + 60 * z + o), int(gy1 - 40 * z)), (int(gx0 + 260 * z + o), int(gy0 + 40 * z)), 1., int(14 * z))
    cm = Z(); cv2.rectangle(cm, (int(gx0), int(gy0)), (int(gx1), int(gy1)), 1., -1)
    c = screen(c, (cv2.GaussianBlur(gm, (0, 0), 4) * cm * .22)[..., None])
    cv2.rectangle(c, (int(gx0), int(gy0)), (int(gx1), int(gy1)), (.75, .8, .8), max(1, int(3 * z)), cv2.LINE_AA)
    # dust in the archive room
    arch = Z(); a0 = T(30, 250); a1 = T(1050, 1000); cv2.rectangle(arch, (int(a0[0]), int(a0[1])), (int(a1[0]), int(a1[1])), 1., -1)
    d = motes(np.zeros_like(c), t, 9, 140, .9, drift=(6, -16), col=np.array([.95, .88, .72], np.float32))
    c = np.clip(c + d * arch[..., None], 0, 1)
    c = put_c(c, text_rgba('ARCHIVE · 2003', int(22 * z), fill=(60, 40, 20), track=6), *T(540, 872), 1.)
    # NOW card rises on the pedestal
    e = eo3(prog(t, 1.15, 1.5))
    if e > 0:
        bx_, by_ = T(540, 1370)
        c, _ = card3d(c, bot, bx_, lerp(by_ + 220 * z, by_, e) + 5 * math.sin(t * 2), 420 * z, -.12 * math.sin(t * .9), .02, 0, thick=7, shadow=.6,
                      glow=(.3, .35, .4), alpha=e, sweep=lerp(-.3, 1.3, prog(t, 1.4, 2.2)))
        f = (1 - prog(t, 1.2, 1.45)) * (t >= 1.2)
        if f > 0: c = flash(c, bx_, by_, f, 420, 420, .45)
        c = V.lightning(c, t, 1.25, 63, 300, 760) if False else c
    # labels
    _dx, _dy = T(540, 320); c = chipT(c, 'DEBUT · 2003', _dx, max(_dy, 330), eo3(prog(t, .1, .3)) * (1 - p * .0), int(28 * min(z, 1.4) / 1.4 * 1.4))
    c = chipT(c, 'NOW · 2025', *T(540, 1690), eo3(prog(t, 1.35, 1.55)), 28)
    for vx, bd, hr, cap, arm in ((190, (.78, .35, .25), (.12, .08, .06), None, .7), (890, (.30, .55, .35), (.35, .20, .10), (.95, .80, .25), 0.)):
        px, py = T(vx, 1700)
        if py < H + 200 and on > 0: c = person(c, px, py + 8 * math.sin(t * 3 + vx), .62 * z, body=bd, hair=hr, cap=cap, arm=arm * eo3(prog(t, 1.5, 1.8)), side=1 if vx < 540 else -1, k=on)
    # title plate on the slab
    q = eo3(prog(t, 1.4, 1.6))
    if q > 0:
        sx0, sy0 = T(150, 1004); sx1, sy1 = T(930, 1062)
        c = bigtext(c, 'DEBUT VS NOW', CX, (sy0 + sy1) / 2, prog(t, 1.4, 1.6), size=104, track=6)
    c = grain(vignette(c, .45), t)
    return footer(c, foot[0], foot[1])


SC['xsec'] = S_xsec


# ---------------------------------------------------------------- chapter card with the artist as hero (cut-out, rim light, shadow) or a framed profile icon
def _hero_person(c, name, cx, top, hgt, a, rimcol, push=1.):
    im = rgba(name, int(hgt * push)); h, w = im.shape[:2]
    big = np.zeros((H, W, 4), np.float32)
    x0, y0 = int(cx - w / 2), int(top + (1 - a) * 160)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + w), min(H, y0 + h)
    if xe <= xs or ye <= ys: return c
    big[ys:ye, xs:xe] = im[ys - y0:ye - y0, xs - x0:xe - x0]
    al = big[..., 3] * a
    yb = min(H, y0 + h); fade = np.clip((gy - (yb - h * .28)) / (h * .26), 0, 1)[..., None]
    big[..., :3] = big[..., :3] * (1 - fade * .97) + np.array([.03, .02, .02]) * fade * .97
    rc = np.asarray(rimcol, np.float32)
    # backlight halo so the person separates from the world
    halo = cv2.GaussianBlur(cv2.dilate(al, np.ones((25, 25), np.uint8)), (0, 0), 60)
    c = screen(c, (halo * .45)[..., None] * rc)
    sh = cv2.GaussianBlur(np.roll(np.roll(al, 30, 0), 26, 1), (0, 0), 30); c = c * (1 - sh[..., None] * .6)
    # grade: slight desat + contrast, scene-tinted key light from the upper right, darker on the far side
    rgb = big[..., :3]; lum = rgb.mean(2, keepdims=True)
    rgb = lum + (rgb - lum) * .85; rgb = np.clip((rgb - .5) * 1.08 + .5, 0, 1)
    key = np.clip(((gx - (cx - w / 2)) / max(1, w)) * .6 + (1 - np.clip((gy - y0) / max(1, h), 0, 1)) * .4, 0, 1)[..., None]
    rgb = rgb * (.70 + .38 * key) * (.8 + .2 * rc)
    rgb = screen(rgb, key ** 3 * rc * .18)
    c = c * (1 - al[..., None]) + rgb * al[..., None]
    er = cv2.erode(al, np.ones((9, 9), np.uint8)); edge = np.clip(al - er, 0, 1) * (1 - fade[..., 0])
    lit = np.clip((W - gx) / W, 0, 1) * .4 + .6
    c = screen(c, (cv2.GaussianBlur(edge, (0, 0), 3) * 1.1 * lit * key[..., 0])[..., None] * rc)
    return c


def S_chap4(t, dur=1.6, num='01', n1='KOUKI', n2='SAITOU', sub='POKÉMON TCG · SINCE 2003', env='storm', img='torn.png', photo='kouki_cut.png',
            ph=(540, 300, 1050), icon=None, rimc=(1., .9, .7), ch=None, foot=('', '')):
    c = V.ENV[env](t) * .75
    p = eio(prog(t, 0, dur)); e = eo3(prog(t, 0, .45))
    o = cache('ch' + num, lambda: V.D.outline_text(num, 700, 6)); c = put_rgba(c, o, 250 + 30 * p, 700, .55 * e)
    c, q = card3d(c, img, lerp(1150, 820, e), 760 + 10 * math.sin(t), 600, -.42 + .1 * p, .06, .08, thick=10, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .2, 1.4)))
    if photo:
        c = _hero_person(c, photo, ph[0] - 20 * p, ph[1], ph[2], eo3(prog(t, .05, .45)), rimc, push=lerp(1., 1.04, p))
    if icon:
        a = eo3(prog(t, .05, .4)); fx, fy, s = 470, 720 + 40 * (1 - a), 520
        fm = Z(); cv2.rectangle(fm, (int(fx - s / 2 - 50), int(fy - s / 2 - 50)), (int(fx + s / 2 + 50), int(fy + s / 2 + 50)), 1., -1)
        c = c * (1 - cv2.GaussianBlur(np.roll(np.roll(fm, 26, 0), 20, 1), (0, 0), 22)[..., None] * .6 * a)
        c = toon(c, fm, (.78, .60, .25), ow=9, k=a, shade=(fy - s / 2, fy + s / 2, .35))
        ic = cv2.resize(rgba(icon), (s, s)); c = put_rgba(c, ic, fx, fy, a)
        c = chipT(c, 'PROFILE ICON', fx, fy + s / 2 + 95, eo3(prog(t, .3, .5)), 24)
    c = V.D.bottom_dark(c, 1120, 1700, .95)
    c = put_c(c, text_rgba(n1, 54, track=8), CX, 1250, eo3(prog(t, .12, .4)))
    c = put_c(c, text_rgba(n2, 118, track=6), CX, 1350, eo3(prog(t, .2, .48)))
    c = chipT(c, sub, CX, 1462, eo3(prog(t, .35, .6)), 28)
    c = flash(c, CX, 860, 1 - prog(t, 0, .3), 600, 900, .4)
    return fin(c, t, foot, ch)


SC['chap4'] = S_chap4


# ================================================================ v3 additions
# ---- shot 7: Aquapolis underwater city (cartoon)
def _aqua_bg():
    c = (np.array([.05, .30, .48], np.float32) * (1.15 - .75 * gy[..., None] / H)).astype(np.float32)
    # domed city at the bottom centre
    m = Z(); cv2.ellipse(m, (CX, 1330), (420, 300), 0, 180, 360, 1., -1, cv2.LINE_AA); cv2.rectangle(m, (120, 1330), (960, 1420), 1., -1)
    c = c * (1 - m[..., None] * .35) + np.array([.55, .85, .95]) * m[..., None] * .35
    ol = Z(); cv2.ellipse(ol, (CX, 1330), (420, 300), 0, 180, 360, 1., 7, cv2.LINE_AA); c = c * (1 - ol[..., None]) + INK * ol[..., None]
    for i, (x, w, h, col) in enumerate([(300, 70, 170, (.95, .80, .40)), (390, 60, 240, (.90, .55, .45)), (470, 90, 300, (.95, .92, .85)), (580, 70, 260, (.45, .75, .90)),
                                        (680, 80, 200, (.95, .70, .35)), (770, 60, 140, (.70, .85, .55))]):
        b = Z(); cv2.rectangle(b, (x - w // 2, 1330 - h), (x + w // 2, 1330), 1., -1); cv2.ellipse(b, (x, 1330 - h), (w // 2, w // 2), 0, 180, 360, 1., -1)
        c = toon(c, b, col, ow=7)
        for wy in range(1330 - h + 40, 1310, 46): cv2.rectangle(c, (x - 12, wy), (x + 12, wy + 18), (1., .95, .6), -1)
    sand = (gy > 1400).astype(np.float32); c = toon(c, sand, (.85, .72, .45), ow=9, shade=(1400, H, .45))
    return np.clip(c, 0, 1).astype(np.float32)


def env_aqua(t):
    c = cache('aqua_bg', _aqua_bg).copy()
    ang = gx * .004 + t * .6
    rays = np.clip(np.sin(gx * .012 + np.sin(gy * .004 + t) * 1.5 + t * .8), 0, 1) ** 6 * np.clip(1 - gy / 1300, 0, 1)
    c = screen(c, rays[..., None] * np.array([.6, .9, 1.], np.float32) * .25)
    # seaweed swaying at the sides
    sw = Z()
    for i, bx in enumerate((60, 140, 960, 1030)):
        pts = [(bx + 30 * math.sin(t * 2 + i + k * .5) * k / 8, 1500 - k * 70) for k in range(10)]
        for k in range(9): cv2.line(sw, (int(pts[k][0]), int(pts[k][1])), (int(pts[k + 1][0]), int(pts[k + 1][1])), 1., 26 - k * 2, cv2.LINE_AA)
    c = toon(c, sw, (.25, .65, .35), ow=7)
    # fish swimming across
    for j, (y, sp, col, dr) in enumerate(((880, 160, (1., .6, .25), 1), (1060, 120, (1., .85, .3), -1), (760, 200, (.95, .45, .5), 1))):
        x = ((t * sp * dr + j * 400) % 1400) - 160 if dr > 0 else 1240 - ((t * sp + j * 400) % 1400)
        f = Z(); cv2.ellipse(f, (int(x), y), (44, 26), 0, 0, 360, 1., -1, cv2.LINE_AA)
        cv2.fillPoly(f, [np.int32([[x - 40 * dr, y], [x - 80 * dr, y - 26], [x - 80 * dr, y + 26]])], 1.)
        c = toon(c, f, col, ow=6); cv2.circle(c, (int(x + 22 * dr), y - 6), 5, tuple(float(v) for v in INK), -1)
    # bubbles
    P = cache('bub', lambda: np.random.default_rng(3).uniform(0, 1, (60, 3)).astype(np.float32))
    bm = Z()
    for x, y, z in P:
        yy = (y * H - t * (90 + 200 * z)) % H; xx = x * W + 18 * math.sin(t * 3 + y * 20)
        cv2.circle(bm, (int(xx), int(yy)), int(4 + 12 * z), 1., 3, cv2.LINE_AA)
    c = screen(c, bm[..., None] * np.array([.8, .95, 1.], np.float32) * .7)
    return np.clip(c, 0, 1)


V.ENV['aqua'] = env_aqua


# ---- impact burst used on every card entry (balances effects across all three artists)
def burst(c, t, at, x=CX, y=900, col=(1., .95, .8), r0=200):
    return c  # disabled: Arsya found impact rings too busy (18 Dec)
    f = prog(t, at, at + .45)
    if f <= 0 or f >= 1: return c
    m = Z(); cv2.circle(m, (int(x), int(y)), int(r0 + 650 * eo3(f)), 1., int(26 * (1 - f)) + 2, cv2.LINE_AA)
    rg = np.random.default_rng(int(at * 100))
    for _ in range(36):
        a_ = rg.uniform(0, 6.283); ra = r0 + 380 * eo3(f) + rg.uniform(0, 120); L = 120 * (1 - f) + 30
        cv2.line(m, (int(x + ra * math.cos(a_)), int(y + ra * math.sin(a_))), (int(x + (ra + L) * math.cos(a_)), int(y + (ra + L) * math.sin(a_))), 1., 4, cv2.LINE_AA)
    return screen(c, (cv2.GaussianBlur(m, (0, 0), 2) * (1 - f) * .9)[..., None] * np.asarray(col, np.float32))


# ---- props drawn in front of the hero card
def _pipe(c, x=540, ytop=1270):
    b = Z(); cv2.rectangle(b, (x - 150, ytop + 70), (x + 150, H), 1., -1); c = toon(c, b, (.25, .70, .30), ow=11)
    hl = Z(); cv2.rectangle(hl, (x - 110, ytop + 80), (x - 70, H), 1., -1); c = c * (1 - hl[..., None] * .35) + np.array([.6, .95, .6]) * hl[..., None] * .35
    l = Z(); cv2.rectangle(l, (x - 185, ytop), (x + 185, ytop + 80), 1., -1); c = toon(c, l, (.30, .78, .35), ow=11)
    return c


def _bricks(c, y0, y1, x0=0, x1=W, col=(.78, .40, .22)):
    m = Z(); cv2.rectangle(m, (x0, y0), (x1, y1), 1., -1); c = toon(c, m, col, ow=9)
    for yy in range(y0, y1, 50):
        cv2.line(c, (x0, yy), (x1, yy), tuple(float(v) for v in INK), 4)
        off = 0 if ((yy - y0) // 50) % 2 else 50
        for xx in range(x0 + off, x1, 100): cv2.line(c, (xx, yy), (xx, min(y1, yy + 50)), tuple(float(v) for v in INK), 4)
    return c


def _platform_bg():
    c = (np.array([.40, .65, 1.], np.float32) * (1 - .25 * gy[..., None] / H) + 0 * gx[..., None]).astype(np.float32)
    for x, y, s in ((200, 420, 1.), (820, 560, .8), (600, 300, .6)):
        m = Z()
        for dx, dy, r in ((-60, 0, 55), (0, -30, 70), (60, 0, 55), (0, 15, 60)): cv2.circle(m, (int(x + dx * s), int(y + dy * s)), int(r * s), 1., -1, cv2.LINE_AA)
        c = toon(c, m, (1., 1., 1.), ow=7)
    for x, y, s in ((130, 1290, 1.3), (960, 1300, 1.)):   # green hills
        m = Z(); cv2.ellipse(m, (x, y + 200), (int(200 * s), int(260 * s)), 0, 180, 360, 1., -1, cv2.LINE_AA); c = toon(c, m, (.35, .75, .35), ow=9)
    c = _bricks(c, 1460, H)
    c = _bricks(c, 560, 610, 80, 280); c = _bricks(c, 660, 710, 800, 1000)
    return np.clip(c, 0, 1).astype(np.float32)


def env_platform(t):
    return np.roll(cache('plat_bg', _platform_bg), int(-t * 30), 1).copy()


V.ENV['platform'] = env_platform


def coin(c, x, y, t, k=1.):
    w = abs(math.cos(t * 9)) * 34 + 6
    m = Z(); cv2.ellipse(m, (int(x), int(y)), (int(w), 44), 0, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, m, (1., .82, .20), ow=7, k=k)
    s_ = Z(); cv2.ellipse(s_, (int(x), int(y)), (max(1, int(w * .3)), 26), 0, 0, 360, 1., -1); return c * (1 - s_[..., None] * .4 * k) + np.array([1., .95, .6]) * s_[..., None] * .4 * k


def S_mario(t, dur=3.15, foot=('', ''), ch=None, **kw):
    kw.update(env='platform', y=(1750, 820), h=(820, 880), enter=(.15, .75), tags=(), stamps=())
    c = V.S_hero(t, dur, foot=foot, ch=ch, **kw)
    c = _pipe(c)
    for j in range(5):  # coins pop out of the pipe
        at = .2 + j * .22; q = prog(t, at, at + .7)
        if 0 < q < 1: c = coin(c, 540 + (j - 2) * 90 * q, 1250 - 520 * q + 700 * q * q, t + j, 1 - prog(q, .8, 1))
    c = burst(c, t, .75, 540, 820, (1., .95, .6))
    for x, s_, bd, hr, cap, ph in ((150, .9, (.85, .25, .2), (.12, .08, .06), (.85, .2, .15), 0.), (930, .9, (.25, .45, .85), (.35, .2, .1), (.25, .6, .3), 1.)):
        jump = abs(math.sin(t * 5 + ph)) * 60 * prog(t, .8, 1.1)
        c = person(c, x, 1600 - jump, s_, body=bd, hair=hr, cap=cap, arm=.8, side=1 if x < 540 else -1)
    c = put_stamp(c, 'STILL HUNTED', 760, 1360, t, 1.6, rot=-9, size=64, col=V.O.RED, seed=7)
    return footer(c, foot[0], foot[1])


SC['mario2'] = S_mario


# ---- shot 8: bright pasture debut, cards bounce in with pops, hero rises with a burst
def S_debut2(t, dur=2.35, side=('oct.png', 'rap.png'), side_at=(.1, .7), hero='mil03.png', hero_at=1.5, stamp='DEBUT · 2003', foot=('', ''), ch=None, env='desk'):
    z = lerp(1., 1.05, eio(prog(t, 0, dur)))
    c = V.ENV[env](t)
    c = screen(c, cv2.GaussianBlur((np.hypot(gx - 800, gy - 300) < 260).astype(np.float32), (0, 0), 140)[..., None] * np.array([.35, .3, .15], np.float32))
    for i, (im, at) in enumerate(zip(side, side_at)):
        q = prog(t, at, at + .45)
        if q <= 0: continue
        bounce = abs(math.sin(q * math.pi * 2.2)) * (1 - q) * 220
        x = [290, 790][i]; y = 930 - bounce
        dim = 1 - .25 * prog(t, hero_at, hero_at + .3)
        c2, _ = card3d(c.copy(), im, x, y, 620, [.3, -.3][i], .05, [-.1, .1][i], thick=10, shadow=.7)
        c = c * (1 - dim) + c2 * dim
        if q > .2: c = burst(c, t, at + .1, x, 1240, (1., 1., .85), 80)
    e = eo3(prog(t, hero_at, hero_at + .35))
    if e > 0:
        c, q = card3d(c, hero, CX, lerp(1750, 940, e) + 6 * math.sin(t), lerp(900, 960, prog(t, hero_at, dur)), lerp(.3, -.05, prog(t, hero_at, dur)), .04, 0, thick=12, shadow=.75,
                      sweep=lerp(-.3, 1.3, prog(t, hero_at + .2, dur)))
        c = V.rim(c, q, WARM, .5)
        c = burst(c, t, hero_at + .3, CX, 940, (1., .95, .75))
        c = put_stamp(c, stamp, 760, 1360, t, hero_at + .4, rot=-9, size=60, col=V.O.RED, seed=4)
    if z != 1: c = cv2.resize(c, None, fx=z, fy=z)[int((H * z - H) / 2):int((H * z - H) / 2) + H, int((W * z - W) / 2):int((W * z - W) / 2) + W]
    return fin(c, t, foot, ch)


SC['debut2'] = S_debut2


# ---- shot 12: clear same-Pokémon comparison: big years, two big cards, +22 YEARS arrow
def S_pair3(t, dur=2.1, a='mil03.png', b='mil25.png', b_at=.45, foot=('', ''), ch=None):
    c = V.env_pasture(t)
    ea = eo3(prog(t, 0, .35)); eb = eo3(prog(t, b_at, b_at + .35))
    c = bigtext(c, '2003', 290, 470, prog(t, .05, .25), size=110, track=4)
    c, _ = card3d(c, a, lerp(-250, 290, ea), 1000, 680, .22, .04, -.04, thick=10, shadow=.7)
    if eb > 0:
        c = bigtext(c, '2025', 790, 470, prog(t, b_at, b_at + .2), size=110, track=4)
        c, q = card3d(c, b, lerp(1350, 790, eb), 1000, 680, -.22, .04, .04, thick=10, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, b_at + .2, dur)))
        c = V.rim(c, q, WARM, .6); c = burst(c, t, b_at + .3, 790, 1000)
    g = eo3(prog(t, b_at + .45, b_at + .7))
    if g > 0:
        ar = Z(); cv2.fillPoly(ar, [np.int32([[300, 1400], [700, 1400], [700, 1360], [800, 1430], [700, 1500], [700, 1460], [300, 1460]])], 1.)
        ar = ar * (gx < 300 + 520 * g)
        c = toon(c, ar, (1., .85, .3), ow=9)
        c = put_c(c, text_rgba('+22 YEARS', 40, fill=(30, 20, 10), track=4), 500, 1430, g)
    c = put_stamp(c, 'SAME POKÉMON', CX, 595, t, b_at + .6, rot=-6, size=58, col=V.O.RED, seed=2)
    return fin(c, t, foot, ch)


SC['pair3'] = S_pair3


# ---- generic hero with entry burst + optional front prop (chest, podium) + scenery envs
def _desert_bg():
    c = (np.array([1., .70, .40], np.float32) * (1 - .35 * gy[..., None] / H)).astype(np.float32)
    for k, (base, col) in enumerate(((1250, (.92, .66, .38)), (1380, (.84, .56, .30)), (1520, (.72, .46, .24)))):
        yy = base + 70 * np.sin(np.arange(W) / (220 - 40 * k) + k * 2)
        m = (gy > yy[None, :]).astype(np.float32); c = toon(c, m, col, ow=7)
    for x, y, s in ((140, 1300, 1.), (930, 1360, .8)):
        m = Z(); cv2.rectangle(m, (int(x - 26 * s), int(y - 260 * s)), (int(x + 26 * s), int(y)), 1., -1)
        cv2.rectangle(m, (int(x - 90 * s), int(y - 170 * s)), (int(x - 60 * s), int(y - 90 * s)), 1., -1); cv2.rectangle(m, (int(x - 90 * s), int(y - 110 * s)), (int(x), int(y - 80 * s)), 1., -1)
        cv2.rectangle(m, (int(x + 60 * s), int(y - 210 * s)), (int(x + 90 * s), int(y - 130 * s)), 1., -1); cv2.rectangle(m, (int(x), int(y - 150 * s)), (int(x + 90 * s), int(y - 120 * s)), 1., -1)
        c = toon(c, m, (.30, .62, .35), ow=7)
    return np.clip(c, 0, 1).astype(np.float32)


def env_desert(t):
    c = cache('des_bg', _desert_bg).copy()
    ang = np.arctan2(gy - 520, gx - CX)
    rays = np.clip(np.sin(ang * 12 + t * .8), 0, 1) ** 3 * np.clip(1 - np.hypot(gx - CX, gy - 520) / 1400, 0, 1) * (gy < 1250)
    c = screen(c, rays[..., None] * np.array([1., .95, .8], np.float32) * .35)
    sun = Z(); cv2.circle(sun, (CX, 520), 230, 1., -1, cv2.LINE_AA); c = toon(c, sun, (1., .88, .45), ow=9)
    c = motes(c, t, 5, 80, .5, drift=(80, -6), col=np.array([1., .9, .7], np.float32))
    return c


V.ENV['desert'] = env_desert


def _chest(c, t, at, x=540, y=1590):
    o = eo3(prog(t, at, at + .25))
    b = Z(); cv2.rectangle(b, (x - 260, y - 120), (x + 260, y + 160), 1., -1); c = toon(c, b, (.55, .32, .15), ow=11)
    for xx in (x - 180, x + 180): s_ = Z(); cv2.rectangle(s_, (xx - 22, y - 120), (xx + 22, y + 160), 1., -1); c = toon(c, s_, (.95, .75, .25), ow=7)
    lid = np.int32([[x - 270, y - 120], [x + 270, y - 120], [x + 250 - 20 * o, y - 200 - 90 * o], [x - 250 + 20 * o, y - 200 - 90 * o]])
    l = Z(); cv2.fillPoly(l, [lid], 1.); c = toon(c, l, (.62, .36, .17), ow=11)
    lk = Z(); cv2.rectangle(lk, (x - 34, y - 140), (x + 34, y - 60), 1., -1); c = toon(c, lk, (.95, .80, .30), ow=7)
    for j in range(8):
        q = prog(t, at + j * .06, at + .7 + j * .06)
        if 0 < q < 1: c = coin(c, x + (j - 3.5) * 60 * q * 1.6, y - 150 - 700 * q + 900 * q * q, t + j, 1 - prog(q, .85, 1))
    return c


def _podium(c, t, at, x=540, y=1290):
    e = eo3(prog(t, at, at + .3))
    yy = y + (1 - e) * 500
    b = Z(); cv2.rectangle(b, (x - 230, int(yy)), (x + 230, 1760), 1., -1); c = toon(c, b, (.95, .78, .25), ow=11, shade=(yy, 1760, .3))
    l = Z(); cv2.rectangle(l, (x - 210, int(yy + 30)), (x + 210, int(yy + 160)), 1., -1); c = toon(c, l, (.98, .90, .55), ow=6)
    c = put_c(c, text_rgba('#1', 110, fill=(120, 60, 10), track=4), x, yy + 95, e)
    return c


def S_hero2(t, dur=2.0, front=None, burst_at=None, bcol=(1., .95, .8), **kw):
    kw = dict(kw); kw['tags'] = ()
    c = V.S_hero(t, dur, **kw)
    e1 = kw.get('enter', (0, .55))[1]
    c = burst(c, t, burst_at if burst_at is not None else e1, CX, 900, bcol)
    if front == 'chest': c = _chest(c, t, .0)
    if front == 'podium': c = _podium(c, t, .1)
    if front: f_ = kw.get('foot', ('', '')); c = footer(c, f_[0], f_[1])
    return c


SC['hero2'] = S_hero2


# ---- shot 7 v2: 2003 bedroom, tear-off calendar flips 1996 -> 2003
def _room03():
    c = np.broadcast_to(np.array([.55, .72, .70], np.float32), (H, W, 3)).copy() * (1 - gy[..., None] / H * .25)
    for y in range(0, 1300, 60): c[y:y + 24] *= 1.04
    # poster + shelf
    po = Z(); cv2.rectangle(po, (60, 330), (250, 600), 1., -1); c = toon(c, po, (.95, .55, .35), ow=8)
    st = Z(); cv2.circle(st, (155, 450), 60, 1., -1, cv2.LINE_AA); c = toon(c, st, (1., .9, .4), ow=6)
    sh = Z(); cv2.rectangle(sh, (830, 640), (1040, 665), 1., -1); c = toon(c, sh, (.55, .36, .22), ow=6)
    for i, (w_, h_, col) in enumerate(((40, 120, (.85, .3, .25)), (34, 100, (.25, .5, .85)), (46, 130, (.95, .8, .3)), (38, 110, (.35, .7, .4)))):
        x0 = 845 + sum((40, 34, 46, 38)[:i]) + i * 6; b = Z(); cv2.rectangle(b, (x0, 640 - h_), (x0 + w_, 640), 1., -1); c = toon(c, b, col, ow=5)
    # desk
    d = (gy > 1240).astype(np.float32); c = toon(c, d, (.62, .42, .26), ow=11, shade=(1240, H, .45))
    # CRT monitor (beige, chunky)
    m = Z(); cv2.rectangle(m, (70, 930), (470, 1250), 1., -1); c = toon(c, m, (.88, .84, .74), ow=9, shade=(930, 1250, .2))
    s_ = Z(); cv2.rectangle(s_, (105, 965), (435, 1195), 1., -1); c = toon(c, s_, (.15, .25, .30), ow=6)
    bs = Z(); cv2.rectangle(bs, (210, 1250), (330, 1290), 1., -1); c = toon(c, bs, (.80, .76, .66), ow=7)
    # flip phone (open)
    ph = Z(); cv2.rectangle(ph, (700, 1150), (770, 1260), 1., -1); c = toon(c, ph, (.70, .72, .78), ow=6)
    ph2 = Z(); cv2.rectangle(ph2, (705, 1260), (765, 1350), 1., -1); c = toon(c, ph2, (.62, .64, .70), ow=6)
    sc = Z(); cv2.rectangle(sc, (712, 1165), (758, 1220), 1., -1); c = toon(c, sc, (.55, .85, .95), ow=3)
    # stack of cards + binder
    for k in range(6):
        cd = Z(); cv2.rectangle(cd, (830 + k * 3, 1300 - k * 9), (990 + k * 3, 1360 - k * 9), 1., -1); c = toon(c, cd, (.95, .85, .35) if k % 2 else (.35, .45, .80), ow=4)
    bd = Z(); cv2.rectangle(bd, (520, 1330), (680, 1430), 1., -1); c = toon(c, bd, (.30, .30, .55), ow=7)
    return np.clip(c, 0, 1).astype(np.float32)


def _calpage(year, w=560, h=430):
    im = np.zeros((h, w, 4), np.float32); im[..., :3] = PAPER; im[..., 3] = 1
    im[:90, :, :3] = np.array([.80, .18, .14])
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (0, 0), (w - 1, h - 1), 1., 6); im[..., :3] = im[..., :3] * (1 - m[..., None]) + INK * m[..., None]
    t1 = _tight(text_rgba('YEAR', 34, fill=(250, 245, 235), track=10)); t2 = _tight(text_rgba(str(year), 165, fill=(25, 20, 18), track=2))
    for tt, cy in ((t1, 45), (t2, 255)):
        hh, ww = tt.shape[:2]; y0, x0 = cy - hh // 2, (w - ww) // 2
        im[y0:y0 + hh, x0:x0 + ww, :3] = over(im[y0:y0 + hh, x0:x0 + ww, :3], tt, tt[..., 3:4])
    for x in range(60, w, 80): cv2.circle(im, (x, 18), 9, (.2, .2, .2, 1.), -1)
    return im


def S_cal(t, dur=2.6, y0=1996, y1=2003, roll=(.05, 1.5), tagtxt='AQUAPOLIS · 2003', foot=('', ''), ch=None, **kw):
    c = cache('room03', _room03).copy()
    # sunlight from the window side
    c = screen(c, cv2.GaussianBlur(((gx - gy * .4) > 500).astype(np.float32), (0, 0), 80)[..., None] * np.array([.12, .10, .05], np.float32))
    n = y1 - y0; u = prog(t, *roll) * n; k = int(min(n, math.floor(u)))
    cx, cy = CX, 690
    # nail + current (next) page underneath
    c = put_rgba(c, cache('cal%d' % (y0 + min(n, k + 1)), lambda: _calpage(y0 + min(n, k + 1))), cx, cy) if k < n else c
    cur = cache('cal%d' % (y0 + k), lambda: _calpage(y0 + k))
    if k < n:
        f = u - k  # tearing page flies off up-right with spin
        im = cur; hh, ww = im.shape[:2]; P = 200; big = np.zeros((hh + 2 * P, ww + 2 * P, 4), np.float32); big[P:P + hh, P:P + ww] = im
        M = cv2.getRotationMatrix2D(((ww + 2 * P) / 2, P), -40 * f, 1. - .3 * f); big = cv2.warpAffine(big, M, (ww + 2 * P, hh + 2 * P))
        c = put_rgba(c, big, cx + 700 * f * f, cy - 260 * f + 40, 1 - f * .3)
    else:
        c = put_rgba(c, cur, cx, cy)
        fz = 1 - prog(t, roll[1], roll[1] + .3)
        if fz > 0: c = flash(c, cx, cy, fz, 500, 400, .5); c = burst(c, t, roll[1], cx, cy, (1., .95, .7))
    cv2.circle(c, (cx, cy - 235), 12, tuple(float(v) for v in INK), -1)
    c = chipT(c, tagtxt, CX, 965, eo3(prog(t, roll[1], roll[1] + .25)), 32)
    c = motes(c, t, 4, 50, .4, drift=(10, -12))
    return fin(c, t, foot, ch)


SC['cal'] = S_cal


# ---- trainer scenes: cartoon battle stadium (field, stands with crowd, floodlights)
def _arena_bg():
    c = (np.array([.20, .30, .62], np.float32) * (1 - .3 * gy[..., None] / 900) + np.array([.25, .12, .2]) * np.clip(gy / 900, 0, 1)[..., None] * .6).astype(np.float32)
    # stands (tiers) with crowd dots
    st = ((gy > 760) & (gy < 1180)).astype(np.float32); c = toon(c, st, (.22, .20, .30), ow=7)
    rg = np.random.default_rng(6); cols = [(.95, .35, .30), (.30, .60, .95), (.98, .85, .30), (.45, .80, .45), (.95, .95, .95), (.85, .45, .85)]
    for row, y in enumerate(range(800, 1170, 46)):
        cv2.line(c, (0, y + 22), (W, y + 22), (.15, .13, .2), 3)
        for x in range(10 + (row % 2) * 20, W, 40):
            col = cols[int(rg.integers(0, len(cols)))]
            cv2.circle(c, (x, y), 13, tuple(float(v) for v in col), -1, cv2.LINE_AA); cv2.circle(c, (x, y), 13, tuple(float(v) for v in INK), 2, cv2.LINE_AA)
    # field with perspective lines
    f = (gy > 1180).astype(np.float32); c = toon(c, f, (.30, .62, .32), ow=9, shade=(1180, H, .35))
    for k in range(0, 9):
        x0 = 540 + (k - 4) * 150; cv2.line(c, (x0, 1180), (int(540 + (x0 - 540) * 3.2), H), (.36, .70, .38), 50)
    lm = Z(); cv2.line(lm, (0, 1500), (W, 1500), 1., 8); cv2.ellipse(lm, (540, 1500), (300, 90), 0, 0, 360, 1., 8, cv2.LINE_AA); cv2.rectangle(lm, (40, 1220), (W - 40, H + 20), 1., 8)
    c = c * (1 - lm[..., None] * .85) + np.array([.95, .97, .95]) * lm[..., None] * .85
    # floodlight towers
    for x in (110, 970):
        p = Z(); cv2.rectangle(p, (x - 12, 360), (x + 12, 800), 1., -1); c = toon(c, p, (.55, .55, .6), ow=5)
        hd = Z(); cv2.rectangle(hd, (x - 80, 290), (x + 80, 370), 1., -1); c = toon(c, hd, (.35, .35, .4), ow=6)
        for i in range(3):
            for j in range(2): cv2.circle(c, (x - 50 + i * 50, 310 + j * 38), 14, (1., 1., .85), -1, cv2.LINE_AA)
    return np.clip(c, 0, 1).astype(np.float32)


def env_arena(t, lights=3, k=1.):
    c = cache('arena_bg', _arena_bg).copy()
    for x in (110, 970):
        g = cv2.GaussianBlur((np.hypot(gx - x, gy - 330) < 120).astype(np.float32), (0, 0), 70)
        c = screen(c, g[..., None] * np.array([1., 1., .85], np.float32) * .8)
        beam = Z(); tx = CX + (x - CX) * .1 + 120 * math.sin(t * .8 + x)
        cv2.fillPoly(beam, [np.int32([[x - 40, 330], [x + 40, 330], [tx + 260, 1500], [tx - 260, 1500]])], 1.)
        c = screen(c, cv2.GaussianBlur(beam, (0, 0), 40)[..., None] * np.array([1., 1., .9], np.float32) * .16)
    # crowd flashes (camera phones)
    rg = np.random.default_rng(int(t * 8))
    fm = Z()
    for _ in range(6): cv2.circle(fm, (int(rg.uniform(0, W)), int(rg.uniform(800, 1170))), 10, 1., -1)
    c = screen(c, cv2.GaussianBlur(fm, (0, 0), 6)[..., None] * 1.2)
    return np.clip(c, 0, 1)


V.ENV['arena'] = env_arena
V.ENV['stage'] = env_arena


# ---- per-card backdrops built from the card's own art (blurred, graded) + a matching effect
def _artbg(img):
    im = rgba(img, H)[..., :3]; w = im.shape[1]
    sc = max(W / w, 1.) * 1.15; im = cv2.resize(im, None, fx=sc, fy=sc)
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    im = cv2.GaussianBlur(im, (0, 0), 38)
    lum = im.mean(2, keepdims=True); im = lum + (im - lum) * 1.25
    return np.clip(im * .62, 0, 1).astype(np.float32)


def env_art(t, img, fx):
    z = 1 + .04 * math.sin(t * .5)
    c = cache('abg' + img, lambda: _artbg(img)).copy()
    c = cv2.resize(c, None, fx=z, fy=z)[int((H * z - H) / 2):int((H * z - H) / 2) + H, int((W * z - W) / 2):int((W * z - W) / 2) + W]
    c = c * (.55 + .45 * np.clip(1 - np.hypot(gx - CX, gy - 900) / 1300, 0, 1))[..., None]
    if fx == 'fire':
        c = np.clip(c + V.env_ember(t, .9) * .55, 0, 1)
        if int(t * 6) % 4 == 0: c = V.lightning(c, t, int(t * 6) / 6, 30 + int(t * 6), 120, 380, col=(1., .95, .6))
    elif fx == 'mist':
        sw = V._swirl(t, 33, .6); c = screen(c, (sw if sw.ndim == 3 else sw[..., None]) * np.array([.55, .35, .85], np.float32) * .6)
        c = motes(c, t, 11, 90, .6, drift=(-10, -30), col=np.array([.85, .7, 1.], np.float32))
    elif fx == 'stars':
        c = c * np.array([.85, .8, 1.], np.float32)
        P = cache('stars', lambda: np.random.default_rng(21).uniform(0, 1, (120, 3)).astype(np.float32))
        sm = Z()
        for x, y, z_ in P:
            tw = .5 + .5 * math.sin(t * 6 + z_ * 30); r = 2 + int(5 * z_ * tw)
            cv2.line(sm, (int(x * W) - r * 2, int(y * 1300)), (int(x * W) + r * 2, int(y * 1300)), tw, 2); cv2.line(sm, (int(x * W), int(y * 1300) - r * 2), (int(x * W), int(y * 1300) + r * 2), tw, 2)
            cv2.circle(sm, (int(x * W), int(y * 1300)), r // 2 + 1, tw, -1)
        c = screen(c, cv2.GaussianBlur(sm, (0, 0), 1.2)[..., None] * np.array([1., .9, 1.], np.float32))
        mo = Z(); cv2.circle(mo, (860, 380), 110, 1., -1, cv2.LINE_AA); c = screen(c, cv2.GaussianBlur(mo, (0, 0), 30)[..., None] * np.array([1., .9, .95], np.float32) * .7)
        c = c * (1 - mo[..., None] * .9) + np.array([1., .97, .9]) * mo[..., None] * .9
    return np.clip(c, 0, 1)


V.ENV['art_hilda'] = lambda t: env_art(t, 'hilda.png', 'fire')
V.ENV['art_gwynn'] = lambda t: env_art(t, 'gwynn.png', 'mist')
V.ENV['art_clef'] = lambda t: env_art(t, 'clef.png', 'stars')


# ---- Komayama: cartoon art studio full of plants (from her plant profile icon)
def _plant(c, x, y, s=1., sway=0., col=(.16, .55, .30), pot=(.80, .90, .88)):
    p = Z(); cv2.fillPoly(p, [np.int32([[x - 70 * s, y - 120 * s], [x + 70 * s, y - 120 * s], [x + 50 * s, y], [x - 50 * s, y]])], 1.); c = toon(c, p, pot, ow=7)
    for k in range(7):
        a = -2.4 + k * .55 + .08 * math.sin(sway + k)
        L = (150 + 40 * (k % 3)) * s; lx = x + math.cos(a) * L; ly = y - 120 * s + math.sin(a) * L
        st = Z(); cv2.line(st, (int(x), int(y - 120 * s)), (int(lx), int(ly)), 1., max(2, int(8 * s)), cv2.LINE_AA); c = toon(c, st, (.12, .40, .22), ow=3)
        lf = Z(); cv2.ellipse(lf, (int(lx), int(ly)), (int(70 * s), int(44 * s)), math.degrees(a), 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, lf, col if k % 2 else (.22, .65, .36), ow=6)
        vn = Z(); cv2.line(vn, (int(lx - math.cos(a) * 55 * s), int(ly - math.sin(a) * 55 * s)), (int(lx + math.cos(a) * 55 * s), int(ly + math.sin(a) * 55 * s)), 1., 3, cv2.LINE_AA)
        c = c * (1 - vn[..., None] * .6) + np.array([.10, .35, .18]) * vn[..., None] * .6
    return c


def _studio_bg():
    c = np.broadcast_to(np.array([.98, .82, .38], np.float32), (H, W, 3)).copy() * (1 - gy[..., None] / H * .25)   # her icon's yellow
    for x in range(0, W, 120): c[:, x:x + 4] *= .93
    win = Z(); cv2.rectangle(win, (600, 300), (1010, 820), 1., -1); c = toon(c, win, (.62, .85, .98), ow=12)
    for cx_, cy_, r in ((700, 420, 50), (900, 520, 40)):
        cl = Z(); [cv2.circle(cl, (cx_ + dx, cy_ + dy), r, 1., -1, cv2.LINE_AA) for dx, dy in ((-40, 0), (0, -20), (40, 0))]; c = toon(c, cl, (1., 1., 1.), ow=5)
    fr = Z(); cv2.line(fr, (805, 300), (805, 820), 1., 12); cv2.line(fr, (600, 560), (1010, 560), 1., 12); c = c * (1 - fr[..., None]) + np.array([.98, .96, .9]) * fr[..., None]
    sh = Z(); cv2.rectangle(sh, (60, 520), (500, 545), 1., -1); c = toon(c, sh, (.55, .36, .22), ow=6)
    for i, (w_, h_, col) in enumerate(((34, 140, (.85, .3, .25)), (40, 120, (.25, .5, .85)), (30, 150, (.3, .7, .4)), (44, 110, (.95, .95, .9)), (36, 130, (.6, .35, .7)))):
        x0 = 80 + sum((34, 40, 30, 44, 36)[:i]) + i * 6; b = Z(); cv2.rectangle(b, (x0, 520 - h_), (x0 + w_, 520), 1., -1); c = toon(c, b, col, ow=5)
    d = (gy > 1300).astype(np.float32); c = toon(c, d, (.62, .42, .26), ow=11, shade=(1300, H, .45))
    tb = Z(); cv2.rectangle(tb, (260, 1330), (820, 1470), 1., -1); c = toon(c, tb, (.18, .18, .22), ow=8)
    sc = Z(); cv2.rectangle(sc, (300, 1350), (780, 1450), 1., -1); c = toon(c, sc, (.30, .32, .40), ow=3)
    pen = Z(); cv2.line(pen, (830, 1340), (960, 1500), 1., 16, cv2.LINE_AA); c = toon(c, pen, (.2, .2, .25), ow=5)
    mug = Z(); cv2.rectangle(mug, (90, 1340), (190, 1460), 1., -1); c = toon(c, mug, (.95, .55, .35), ow=7)
    return np.clip(c, 0, 1).astype(np.float32)


def env_studio(t):
    c = cache('studio_bg', _studio_bg).copy()
    c = screen(c, cv2.GaussianBlur(((gx + gy * .5) > 1100).astype(np.float32) * ((gy < 1300)).astype(np.float32), (0, 0), 60)[..., None] * np.array([.18, .15, .06], np.float32))
    c = _plant(c, 150, 1330, 1.1, t * 2)
    c = _plant(c, 990, 1330, .9, t * 2 + 1)
    # hanging plant swinging from the ceiling
    hx = 120 + 14 * math.sin(t * 1.5); cv2.line(c, (120, 150), (int(hx), 460), tuple(float(v) for v in INK), 4)
    c = _plant(c, hx, 530, .5, t * 2 + 2, pot=(.95, .55, .35))
    c = motes(c, t, 6, 60, .5, drift=(-20, -8))
    return np.clip(c, 0, 1)


V.ENV['studio'] = env_studio
V.ENV['retro'] = env_studio
V.ENV['art_galv'] = lambda t: env_art(t, 'galv.png', 'mist')


V.ENV['art_pansage'] = lambda t: S2.leaves(env_art(t, 'pansage.png', 'none'), t, seed=8, n=26, k=1.)
V.ENV['art_magby'] = lambda t: env_art(t, 'magby.png', 'fire')


# ---- real-life settings for each artist's DEBUT cards (different from the hook's museum/archive)
def _wood(col=(.70, .50, .30), seed=2):
    c = np.broadcast_to(np.asarray(col, np.float32), (H, W, 3)).copy()
    n = np.random.default_rng(seed).normal(0, 1, (H // 8, W // 2)).astype(np.float32)
    g = cv2.resize(cv2.GaussianBlur(n, (0, 0), sigmaX=8, sigmaY=.6), (W, H))
    return np.clip(c * (1 + g[..., None] * .06), 0, 1)


def _desk_bg():   # Kouki 2003: school desk, top-down
    c = _wood((.78, .58, .36), 4)
    for y in range(0, H, 240): c[y:y + 3] *= .8
    nb = Z(); cv2.rectangle(nb, (40, 300), (470, 760), 1., -1); c = toon(c, nb, (.96, .95, .90), ow=7)
    for y in range(350, 760, 34): cv2.line(c, (60, y), (450, y), (.55, .70, .90), 2)
    cv2.line(c, (110, 300), (110, 760), (.9, .4, .4), 2)
    dd = Z(); cv2.circle(dd, (300, 480), 60, 1., 4, cv2.LINE_AA); cv2.line(dd, (250, 600), (420, 560), 1., 4, cv2.LINE_AA); c = c * (1 - dd[..., None] * .7) + np.array([.3, .3, .5]) * dd[..., None] * .7
    pc = Z(); cv2.line(pc, (600, 330), (1000, 420), 1., 26, cv2.LINE_AA); c = toon(c, pc, (1., .82, .25), ow=6)
    tip = Z(); cv2.fillPoly(tip, [np.int32([[1000, 408], [1000, 432], [1050, 430]])], 1.); c = toon(c, tip, (.95, .80, .60), ow=4)
    er = Z(); cv2.rectangle(er, (820, 1500), (960, 1580), 1., -1); c = toon(c, er, (.98, .62, .66), ow=6)
    ru = Z(); cv2.rectangle(ru, (60, 1560), (700, 1620), 1., -1); c = toon(c, ru, (.75, .90, .95), ow=6)
    for x in range(80, 700, 30): cv2.line(c, (x, 1560), (x, 1575 + (10 if x % 150 == 80 else 0)), tuple(float(v) for v in INK), 2)
    st = Z(); cv2.circle(st, (880, 760), 50, 1., -1, cv2.LINE_AA); c = toon(c, st, (1., .85, .3), ow=6)
    c = put_c(c, text_rgba('2003', 26, fill=(120, 60, 10), track=2), 880, 760)
    return c.astype(np.float32)


def _cork_bg():   # Komayama 2010-11: cork board with polaroids, sticky notes, pins
    c = np.broadcast_to(np.array([.72, .52, .32], np.float32), (H, W, 3)).copy()
    rg = np.random.default_rng(7); sp = (rg.uniform(0, 1, (H, W)) > .94).astype(np.float32)
    c = c * (1 - sp[..., None] * .25)
    fr = Z(); cv2.rectangle(fr, (0, 0), (W, H), 1., 70); c = toon(c, fr, (.45, .28, .16), ow=6)
    for x, y, a, col in ((150, 420, -8, (.55, .75, .95)), (900, 460, 7, (.95, .75, .55)), (170, 1460, 6, (.65, .85, .55)), (910, 1440, -5, (.90, .60, .75))):
        P = np.zeros((300, 260, 4), np.float32); P[..., :3] = .97; P[..., 3] = 1; P[20:210, 20:240, :3] = col
        cv2.circle(P, (90, 90), 30, (1., 1., .85, 1.), -1); cv2.rectangle(P, (20, 150), (240, 210), tuple(v * .8 for v in col) + (1.,), -1)
        M = cv2.getRotationMatrix2D((130, 150), a, 1.); P = cv2.warpAffine(P, M, (260, 300))
        c = put_rgba(c, np.dstack([np.zeros_like(P[..., :3]), cv2.GaussianBlur(P[..., 3], (0, 0), 8) * .5]), x + 10, y + 12)
        c = put_rgba(c, P, x, y)
        pin = Z(); cv2.circle(pin, (x, y - 125), 16, 1., -1, cv2.LINE_AA); c = toon(c, pin, (.9, .25, .2), ow=4)
    for x, y, col in ((420, 1620, (1., .92, .45)), (680, 330, (.55, .95, .75))):
        n = Z(); cv2.rectangle(n, (x - 80, y - 80), (x + 80, y + 80), 1., -1); c = toon(c, n, col, ow=4)
        for k in range(3): cv2.line(c, (x - 55, y - 35 + k * 30), (x + 40 - k * 15, y - 35 + k * 30), (.35, .3, .3), 3)
    st = Z(); cv2.line(st, (150, 300), (680, 260), 1., 3, cv2.LINE_AA); cv2.line(st, (680, 260), (900, 340), 1., 3, cv2.LINE_AA); c = c * (1 - st[..., None] * .8) + np.array([.8, .15, .15]) * st[..., None] * .8
    return c.astype(np.float32)


def _shop_bg():   # Naoki 2010: card shop, one eye-level perspective (shelves behind, table receding)
    c = np.broadcast_to(np.array([.22, .17, .24], np.float32), (H, W, 3)).copy() * (1 - gy[..., None] / H * .2)
    for y in (360, 600, 840):
        sh = Z(); cv2.rectangle(sh, (0, y), (W, y + 22), 1., -1); c = toon(c, sh, (.50, .34, .22), ow=5)
        x = 10; rg = np.random.default_rng(y)
        while x < W - 40:
            w_ = int(rg.integers(90, 150)); h_ = int(rg.integers(130, 200)); col = [(.85, .25, .25), (.25, .45, .85), (.95, .80, .25), (.35, .70, .40), (.65, .35, .75)][int(rg.integers(0, 5))]
            b = Z(); cv2.rectangle(b, (x, y - h_), (x + w_, y), 1., -1); c = toon(c, b, col, ow=5)
            cv2.rectangle(c, (x + 12, y - h_ + 14), (x + w_ - 12, y - h_ + 40), (.97, .97, .95), -1)
            x += w_ + 8
    # table top in perspective (horizon ~ y 900)
    tb = np.int32([[-200, 940], [W + 200, 940], [W + 900, H + 400], [-900, H + 400]]); t_ = Z(); cv2.fillPoly(t_, [tb], 1.); c = toon(c, t_, (.55, .36, .22), ow=9, shade=(940, H, -.25))
    for k in range(-6, 7):
        cv2.line(c, (int(CX + k * 160), 940), (int(CX + k * 600), H + 400), (.47, .30, .18), 3)
    pm = np.int32([[170, 990], [910, 990], [1150, 1900], [-70, 1900]]); m = Z(); cv2.fillPoly(m, [pm], 1.); c = toon(c, m, (.12, .30, .45), ow=8)
    zl = Z()
    for (a, b_) in (((220, 1010), (330, 1110)), ((750, 1010), (860, 1110))): cv2.rectangle(zl, a, b_, 1., 3)
    cv2.line(zl, (110, 1260), (970, 1260), 1., 3)
    c = c * (1 - zl[..., None] * .6) + np.array([.55, .75, .90]) * zl[..., None] * .6
    # deck box (left, mid-depth), booster pack (right), dice front-left, coin
    db = Z(); cv2.fillPoly(db, [np.int32([[60, 1180], [200, 1170], [210, 1330], [55, 1345]])], 1.); c = toon(c, db, (.85, .25, .25), ow=6)
    tp = Z(); cv2.fillPoly(tp, [np.int32([[60, 1180], [200, 1170], [215, 1140], [75, 1150]])], 1.); c = toon(c, tp, (.95, .40, .38), ow=5)
    bp = Z(); cv2.fillPoly(bp, [np.int32([[880, 1150], [1040, 1160], [1060, 1400], [870, 1390]])], 1.); c = toon(c, bp, (.95, .80, .30), ow=6)
    cv2.line(c, (885, 1185), (1045, 1195), (.85, .3, .2), 18)
    for (x, y) in ((120, 1500), (225, 1545)):
        d = Z(); cv2.rectangle(d, (x - 40, y - 40), (x + 40, y + 40), 1., -1); c = toon(c, d, (.97, .97, .97), ow=6); cv2.circle(c, (x, y), 8, tuple(float(v) for v in INK), -1)
    cn = Z(); cv2.ellipse(cn, (965, 1530), (62, 36), 0, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, cn, (.85, .85, .9), ow=6)
    return c.astype(np.float32)


def env_desk(t):
    c = cache('desk_bg', _desk_bg).copy()
    c = screen(c, cv2.GaussianBlur((np.hypot(gx - 820, gy - 260) < 320).astype(np.float32), (0, 0), 150)[..., None] * np.array([.25, .2, .1], np.float32))
    return motes(c, t, 3, 40, .35, drift=(8, -6))


def env_cork(t):
    c = cache('cork_bg', _cork_bg).copy()
    return screen(c, cv2.GaussianBlur((np.hypot(gx - 300, gy - 200) < 400).astype(np.float32), (0, 0), 160)[..., None] * np.array([.2, .17, .1], np.float32))


def env_shop(t):
    c = cache('shop_bg', _shop_bg).copy()
    c = screen(c, cv2.GaussianBlur((np.hypot(gx - CX, gy - 1100) < 420).astype(np.float32), (0, 0), 130)[..., None] * np.array([.30, .25, .15], np.float32))
    return motes(c, t, 8, 50, .4)


V.ENV.update({'desk': env_desk, 'cork': env_cork, 'shop': env_shop})


def pin(c, x, y, a=1., col=(.2, .45, .9)):
    if a <= 0: return c
    m = Z(); cv2.circle(m, (int(x), int(y)), 20, 1., -1, cv2.LINE_AA)
    c = c * (1 - cv2.GaussianBlur(np.roll(np.roll(m, 8, 0), 8, 1), (0, 0), 5)[..., None] * .5 * a)
    c = toon(c, m, col, ow=5, k=a); cv2.circle(c, (int(x - 6), int(y - 6)), 5, (1., 1., 1.), -1)
    return c


def S_yearP(t, dur=2.6, pins=(), **kw):
    c = V.S_yearO(t, dur, **kw)
    for (x, y, at) in pins: c = pin(c, x, y, eo3(prog(t, at, at + .15)))
    return c


SC['yearP'] = S_yearP


# ---- DEBUT scenes: old cards physically in a real place, under dust, then cleaned (wipe / fall / brush)
def _cloth_hand(c, x, y, ang=0.):
    cl = Z(); cv2.ellipse(cl, (int(x), int(y)), (130, 80), ang, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, cl, (.98, .86, .35), ow=8)
    for k in range(3):
        cv2.line(c, (int(x - 90 + k * 60), int(y - 40)), (int(x - 60 + k * 60), int(y + 40)), (.85, .7, .25), 4, cv2.LINE_AA)
    sl = Z(); cv2.line(sl, (int(x + 60), int(y + 30)), (int(x + 420), int(y + 520)), 1., 150, cv2.LINE_AA); c = toon(c, sl, (.30, .45, .75), ow=10)
    hd = Z(); cv2.ellipse(hd, (int(x + 30), int(y + 10)), (95, 70), ang - 20, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, hd, SKIN, ow=8)
    return c


def _brush(c, x, y, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    ex, ey = x + ca * 380, y + sa * 380
    sl = Z(); cv2.line(sl, (int(ex + 40), int(ey + 40)), (W + 200, H + 200), 1., 170, cv2.LINE_AA); c = toon(c, sl, (.85, .30, .28), ow=10)
    h_ = Z(); cv2.line(h_, (int(x), int(y)), (int(x + ca * 380), int(y + sa * 380)), 1., 34, cv2.LINE_AA); c = toon(c, h_, (.55, .32, .18), ow=7)
    fe = Z(); cv2.line(fe, (int(x), int(y)), (int(x + ca * 60), int(y + sa * 60)), 1., 60, cv2.LINE_AA); c = toon(c, fe, (.75, .75, .78), ow=6)
    br = Z(); cv2.ellipse(br, (int(x - ca * 50), int(y - sa * 50)), (70, 40), math.degrees(ang), 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, br, (.92, .85, .70), ow=6)
    hd = Z(); cv2.ellipse(hd, (int(x + ca * 300), int(y + sa * 300)), (80, 62), math.degrees(ang), 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, hd, SKIN, ow=8)
    th = Z(); cv2.ellipse(th, (int(x + ca * 250), int(y + sa * 250 - 40)), (40, 20), math.degrees(ang) - 30, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, th, SKIN, ow=6)
    return c


def _holder(c, q):
    """left hand holding the card by its left edge (palm under, thumb over the card)"""
    lx = (q[0][0] + q[3][0]) / 2; ly = (q[0][1] + q[3][1]) / 2 + 60
    sl = Z(); cv2.line(sl, (int(lx - 120), int(ly + 40)), (-200, H + 200), 1., 170, cv2.LINE_AA); c = toon(c, sl, (.85, .30, .28), ow=10)
    pm = Z(); cv2.ellipse(pm, (int(lx - 60), int(ly + 10)), (90, 120), 15, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, pm, SKIN, ow=8)
    th = Z(); cv2.ellipse(th, (int(lx + 30), int(ly - 40)), (60, 26), -20, 0, 360, 1., -1, cv2.LINE_AA); c = toon(c, th, SKIN, ow=7)
    return c


def S_dusty(t, dur=2.4, env='desk', cards=(), method='wipe', clears=(), light=(800, 300, (1., .9, .7)), stamp=None, year=None, chip=None,
            pins=False, enter=.25, hold=False, foot=('', ''), ch=None, tool_on=True):
    c = V.ENV[env](t)
    quads = []
    if year:
        y0, y1, r0, r1 = year; v = lerp(y0, y1, ease(prog(t, r0, r1)))
        c = V.D.odometer(c, v, CX, 470, 200)
        f = (1 - prog(t, r1, r1 + .3)) * (t >= r1)
        if f > 0: c = flash(c, CX, 470, f, 500, 260, .5)
    dust = cache('dust', _dust)
    P = cache('dustP2', lambda: np.random.default_rng(31).uniform(0, 1, (700, 4)).astype(np.float32))
    pm = np.zeros((H // 2, W // 2), np.float32)
    tool = None
    for i, (img, x, y, h, yaw, pitch, roll) in enumerate(cards):
        a = eo3(prog(t, i * .08, i * .08 + enter))
        if a <= 0: continue
        c, q = card3d(c, img, x, y + (1 - a) * 40, h, yaw, pitch, math.radians(roll), thick=4, shadow=.45 * a, alpha=a)
        m = Z(); cv2.fillPoly(m, [np.int32(q)], 1.)
        t0, t1 = clears[i]; u = eio(prog(t, t0, t1))
        xs, ys = q[:, 0], q[:, 1]; x0, x1, yt, yb = xs.min(), xs.max(), ys.min(), ys.max()
        if method == 'fall': edge = yt + (yb - yt + 120) * u; cl = np.clip((edge - gy - 30 * np.sin(gx * .03)) / 40, 0, 1)
        else: edge = x0 - 80 + (x1 - x0 + 160) * u; cl = np.clip((edge - gx - .35 * (gy - y) - 25 * np.sin(gy * .04)) / 50, 0, 1)
        dm = m * (1 - cl) * a
        gray = c.mean(2, keepdims=True)
        c = c * (1 - dm[..., None] * .8) + (gray * .3 + np.array([.70, .66, .58]) * dust[..., None] * .7) * dm[..., None] * .8
        if 0 < u < 1:
            # particles released along the moving edge
            for k, (px, py, s_, ph) in enumerate(P[i * 200:(i + 1) * 200]):
                tp = t0 + px * (t1 - t0); dt = t - tp
                if dt < 0 or dt > .9: continue
                if method == 'fall':
                    sx = x0 + ph * (x1 - x0); sy = yt + (yb - yt + 120) * eio(px)
                    xx, yy = sx + 30 * math.sin(dt * 4 + k), sy + 380 * dt + 600 * dt * dt
                elif method == 'brush':
                    sx = x0 - 80 + (x1 - x0 + 160) * eio(px); sy = yt + ph * (yb - yt)
                    xx, yy = sx + 500 * dt * (.5 + s_), sy - 260 * dt * ph + 200 * dt * dt
                else:
                    sx = x0 - 80 + (x1 - x0 + 160) * eio(px); sy = yt + ph * (yb - yt)
                    xx, yy = sx + 420 * dt * (.4 + s_), sy - 180 * dt * (.5 + ph)
                aa = (1 - dt / .9) * (.6 + .4 * s_)
                cv2.circle(pm, (int(xx / 2), int(yy / 2)), max(1, int(1 + 2.5 * s_ * s_)), float(aa), -1, cv2.LINE_AA)
            if method == 'wipe': tool = ('wipe', edge + 30, y + 60 * math.sin(t * 14))
            elif method == 'brush': tool = ('brush', edge + 20, y - 40 + 120 * math.sin(t * 16))
        if pins: c = pin(c, x, yt + 30, a)
        quads.append(q)
    c = screen(c, np.clip(cv2.resize(pm, (W, H)) * 1.5, 0, 1)[..., None] * np.array([.92, .86, .74], np.float32))
    if hold and quads: c = _holder(c, quads[0])
    if tool and tool_on:
        if tool[0] == 'wipe': c = _cloth_hand(c, tool[1], tool[2])
        else: c = _brush(c, tool[1], tool[2], .45)
    # one scene light over everything so the cards sit in the place
    lx, ly, lc = light
    L = np.clip(1 - np.hypot(gx - lx, gy - ly) / 1500, 0, 1)[..., None]
    c = c * (.72 + .38 * L) * (np.asarray(lc, np.float32) * .25 + .75)
    if chip: c = chipT(c, chip[0], CX, chip[1], eo3(prog(t, chip[2], chip[2] + .25)), 30)
    if stamp: c = put_stamp(c, stamp[0], stamp[1], stamp[2], t, stamp[3], rot=-8, size=60, col=V.O.RED, seed=4)
    c = motes(c, t, 13, 50, .35, drift=(6, -10), col=np.array([.95, .9, .78], np.float32))
    return fin(c, t, foot, ch)


SC['dusty'] = S_dusty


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
        if s.get('fx'): fr = energy(fr, t, s['fx'])
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
