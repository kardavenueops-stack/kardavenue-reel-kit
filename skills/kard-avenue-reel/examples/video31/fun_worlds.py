"""fun_worlds.py - Video 31 v3 worlds. Chain: ... <- toon_worlds.py <- xmas_worlds.py <- fun_worlds.py
  cardout   continues the cartoon hook: zoom into door 1's slot, the real card lifts out of the cartoon into the snowy night
  worldmap2 dot map + a gold delivery arc flying Canada -> Europe, pins drop with a bounce, camera chases the arc, gold blows away as snow
  giftpop   a wrapped gift drops and bounces, the lid blasts off on "Delibird", the card springs out; on "koinnya" the coin flips out and lands
  globe     a big snow globe: Pikachu inside; each shake swirls the snow and flips to the next year's Pikachu, brass plate ticks 2022 -> 2025
  chart3d   the price line as a glowing 3D ribbon over a tilted grid, camera tracks the line head, then pulls back on +105%
"""
import sys, os, math, json
import numpy as np, cv2
import salju_worlds as SW, toon_worlds as TW, xmas_worlds as XW
from salju_worlds import (W, H, FPS, gx, gy, eio, eo3, lerp, prog, rgba, cache, footer, grain, vignette, snowfall, bg_snow, screen, over, put_rgba,
                          text_rgba, label, chip, bigtext, put_stamp, noise, Cam, SC, GOLD, RIBBON, CX, CY, toplabel, sparkle, card3d, card_point, mhit, trim)


def ob(t, a, b, k=2.2):
    """overshoot spring 0 -> 1 between a and b."""
    x = prog(t, a, b)
    return 1 - math.exp(-6 * x) * math.cos(k * math.pi * x) if x > 0 else 0.


# ================================================================ card out of the cartoon
def S_cardout(t, dur=2.3, img='c01.png', src=None, stamp=(.86, .45), glint=(1.25, 1.75), foot=('', ''), lab=None):
    src = src or {}
    base = cache('toonlast', lambda: TW.S_toon(src['t'], dur=src['t'], mode='morning', open_at=src['open_at'], open_dur=.7, cut=1.35, card=img, foot=('', '')))
    sx, sy, sh = src.get('slot', (634., 1151., 123.))
    z = math.exp(lerp(0, math.log(1040 / sh), eio(prog(t, 0, .85))))
    cxp, cyp = lerp(sx, CX, eio(prog(t, 0, .85))), lerp(sy, 880, eio(prog(t, 0, .85)))
    M = np.float32([[z, 0, cxp - z * sx], [0, z, cyp - z * sy]])
    bgz = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    bgz = cv2.GaussianBlur(bgz, (0, 0), .1 + 14 * prog(t, .1, .7))
    snow = bg_snow(t, seed=2, moon=(820, 280))
    k = eio(prog(t, .3, .85)); c = bgz * (1 - k) + snow * k
    c = screen(c, np.exp(-(((gx - cxp) / (220 + 400 * k)) ** 2 + ((gy - cyp) / (260 + 400 * k)) ** 2))[..., None] * .5 * (1 - prog(t, .6, 1.2)) * np.array(GOLD, np.float32))
    h = sh * z * (1 + .05 * prog(t, .85, dur))
    yaw = lerp(0, .32, eio(prog(t, .2, .6))) * (1 - eio(prog(t, .6, 1.3))) - .04 * eio(prog(t, 1.3, dur))
    c, fr = card3d(c, img, cxp, cyp, int(h), yaw, .03 * prog(t, .3, 1.), 0, t=t, thick=8 if h > 400 else 3, shadow=.6 * k,
                   glow=(.30, .30, .33), sweep=lerp(-.4, 1.4, prog(t, .8, dur)))
    gx_, gy_ = card_point(fr, *stamp)
    c = sparkle(c, gx_, gy_, math.sin(math.pi * prog(t, *glint)), r=110)
    c = snowfall(c, t + 5, seed=9, amt=.3 * k)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ world map with a delivery arc
def S_worldmap2(t, dur=2.7, order=('Canada', 'Norway', 'Germany', 'Netherlands', 'Belgium'), times=(.2, .95, 1.1, 1.22, 1.34), vanish_at=1.9, foot=('', '')):
    c = bg_snow(t, seed=31, moon=(820, 260), haze=.5, amt=.5, near=False) * .8
    pin = {nm: ob(t, tt, tt + .45) for nm, tt in zip(order, times)}
    lit = {nm: eo3(prog(t, tt, tt + .25)) for nm, tt in zip(order, times)}
    fade = eio(prog(t, vanish_at, vanish_at + .6))
    tex = XW.map_tex(lit, fade, t)
    ca = XW.ll(*XW.CENT['Canada']); eu = XW.ll(*XW.CENT['Norway'])
    # the delivery arc: Canada -> Norway (flight), then small hops
    a1 = eio(prog(t, .25, .95))
    def arc_pt(u, p0, p1, hgt):
        return lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u), -hgt * 4 * u * (1 - u)
    hx, hy, hz = arc_pt(a1, ca, eu, 520)
    # camera chases the arc head, then settles over Europe; pulls up and back on the vanish
    tx, ty = lerp(ca[0], hx, min(1, t / .3)), lerp(ca[1], hy, min(1, t / .3))
    eu_c = XW.ll(7, 53); s2 = eio(prog(t, .95, 1.4)); tx, ty = lerp(tx, eu_c[0], s2), lerp(ty, eu_c[1], s2)
    v = eio(prog(t, vanish_at - .1, dur))
    D = 1200 + 380 * math.sin(math.pi * a1) - 150 * s2 + 900 * v
    pit = .70 - .12 * math.sin(math.pi * a1) + .1 * v; yaw = lerp(-.35, .18, eio(prog(t, 0, 1.5))) + .05 * math.sin(t)
    cam = Cam(tx, ty, D, pit, yaw, .02 * math.sin(t * 1.3), cy=980)
    c = cam.quad(c, tex[..., :3], [[0, 0, 0], [XW.MW, 0, 0], [XW.MW, XW.MH, 0], [0, XW.MH, 0]])
    # arc line (3D, drawn as it flies) + hops in Europe
    m = np.zeros((H, W), np.float32)
    if a1 > 0:
        us = np.linspace(0, a1, 60); P, _ = cam.proj([list(arc_pt(u, ca, eu, 520)) for u in us])
        cv2.polylines(m, [np.int32(P)], False, 1., 5, cv2.LINE_AA)
    for nm in order[2:]:
        u = eio(prog(t, times[order.index(nm)] - .12, times[order.index(nm)] + .05))
        if u > 0:
            p1 = XW.ll(*XW.CENT[nm]); us = np.linspace(0, u, 20); P, _ = cam.proj([list(arc_pt(w_, eu, p1, 90)) for w_ in us])
            cv2.polylines(m, [np.int32(P)], False, 1., 3, cv2.LINE_AA)
    k_arc = 1 - fade
    c = screen(c, (cv2.GaussianBlur(m, (0, 0), 7) * 1.2 + m)[..., None] * .9 * k_arc * np.array(GOLD, np.float32))
    if 0 < a1 < 1:   # the gift riding the arc head
        P, _ = cam.proj([[hx, hy, hz]]); fi = SW.flake_icon(64, col=(1., .9, .7), w=4)
        c = sparkle(c, P[0, 0], P[0, 1], .8, r=60); c = put_rgba(c, fi, P[0, 0], P[0, 1], 1., 1 + .2 * math.sin(t * 20))
    # pins that drop and bounce, with labels
    offs = {'Canada': (0, -95), 'Norway': (-60, -120), 'Germany': (190, -10), 'Netherlands': (-200, -70), 'Belgium': (-150, 60)}
    for nm in order:
        a = min(1., pin[nm]) * (1 - fade)
        if pin[nm] <= 0: continue
        P, _ = cam.proj([list(XW.ll(*XW.CENT[nm])) + [0]]); x, y = P[0]
        if not (-100 < x < W + 100 and -100 < y < H + 100): continue
        drop = (1 - pin[nm]) * 140
        cv2.line(c, (int(x), int(y - drop)), (int(x), int(y - 46 - drop)), (.95, .95, .95), 3, cv2.LINE_AA)
        cv2.circle(c, (int(x), int(y - 52 - drop)), 13, (1., .80, .48), -1, cv2.LINE_AA)
        ring = np.zeros((H, W), np.float32); tt = times[order.index(nm)]; rr = 16 + 70 * prog(t, tt + .2, tt + .8)
        cv2.ellipse(ring, (int(x), int(y)), (int(rr), int(rr * .45)), 0, 0, 360, 1., 3, cv2.LINE_AA)
        c = screen(c, ring[..., None] * (1 - prog(t, tt + .2, tt + .8)) * np.array(GOLD, np.float32))
        o = offs[nm]; c = chip(c, nm.upper(), x + o[0], y + o[1] - drop, a, 'real', 30)
    if fade > 0:
        c = snowfall(c, t * 2.5, seed=33, amt=1.4 * fade, wind=520)
        c = np.roll(c, int(6 * math.sin(t * 70) * (1 - prog(t, vanish_at, vanish_at + .4)) * (t > vanish_at)), 1)
    c = snowfall(c, t + 1, seed=32, amt=.3)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ gift drops, Delibird springs out, coin flips out
def S_giftpop(t, dur=3.4, card='c15.png', coin='c14.png', pop_at=.2, coin_at=2.3, foot=('', ''), lab=None):
    c = bg_snow(t, seed=41, moon=(820, 260), haze=.9, amt=.7)
    # floor
    fl = cache('gp_floor', lambda: np.clip((gy - 1250) / 300, 0, 1).astype(np.float32))
    c = c * (1 - fl[..., None] * .5) + fl[..., None] * .5 * np.array((.78, .79, .82), np.float32) * .55
    # camera shake on impacts
    sh = 0.
    for a in (.3, pop_at, coin_at + .65): sh += 16 * max(0, 1 - (t - a) / .25) * (t > a)
    drop = ob(t, 0, .45, 1.6); Yf = 330
    cam = Cam(0, 60, 2500 - 200 * eio(t / dur), -.30 - .05 * eio(t / dur), .25 * math.sin(t * .5) - .1, 0, cy=1180 + sh * math.sin(t * 90))
    s = 520; lidp = eo3(prog(t, pop_at, pop_at + .35))
    y_off = lerp(-1500, 0, min(drop, 1.2))
    c = XW.draw_gift(c, cam, 0, 0, s, Yf + y_off, 0., 1.)
    # the lid flies off, spinning away
    if lidp > 0:
        P, _ = cam.proj([[0, Yf - s, 0]]); x0, y0 = P[0]
        lid = cv2.resize(XW.gift_face(True), (300, 300)); lid = np.dstack([lid, np.ones((300, 300, 1), np.float32)])
        M = cv2.getRotationMatrix2D((150, 150), 520 * lidp, lerp(1., .6, lidp)); lid = cv2.warpAffine(lid, M, (300, 300))
        c = put_rgba(c, lid, x0 + 520 * lidp, y0 - 900 * lidp + 600 * lidp ** 2, 1 - prog(t, pop_at + .3, pop_at + .45))
    # gold burst + streamers from the open box
    P, _ = cam.proj([[0, Yf - s, 0]]); bx, by = P[0]
    bu = prog(t, pop_at, pop_at + .6)
    if 0 < bu < 1:
        rng = np.random.default_rng(3); m = np.zeros((H, W), np.float32)
        for i in range(70):
            ang = rng.uniform(-math.pi * .95, -math.pi * .05); sp = rng.uniform(300, 900)
            x = bx + math.cos(ang) * sp * bu; y = by + math.sin(ang) * sp * bu + 500 * bu ** 2
            cv2.circle(m, (int(x), int(y)), int(rng.uniform(3, 8)), 1 - bu, -1, cv2.LINE_AA)
        c = screen(c, cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] * np.array((1., .88, .62), np.float32))
        for i in range(6):   # red ribbon streamers
            ang = -math.pi / 2 + (i - 2.5) * .35; L = 500 * eo3(bu)
            pts = np.int32([[bx + math.cos(ang) * L * k + 30 * math.sin(k * 9 + i), by + math.sin(ang) * L * k + 200 * k * k * bu] for k in np.linspace(0, 1, 16)])
            cv2.polylines(c, [pts], False, tuple(float(v) for v in RIBBON), 9, cv2.LINE_AA)
    # Delibird springs out of the box (jack-in-the-box)
    sp = ob(t, pop_at + .05, pop_at + .75, 2.6)
    if sp > 0:
        hh = int(720 * min(1.08, sp)); yy = by - hh * .40 + (1 - min(sp, 1)) * 300
        c, fr = card3d(c, card, bx + 10 * math.sin(t * 2), yy - 40 * prog(t, coin_at, coin_at + .3), hh, .12 * math.sin(t * 2.2), .05, math.radians(5 * math.sin(t * 3.1)),
                       t=t, thick=8, shadow=.5, glow=(.32, .30, .26), sweep=lerp(-.4, 1.4, prog(t, pop_at + .4, coin_at)))
    c = screen(c, np.exp(-(((gx - bx) / 380) ** 2 + ((gy - by) / 160) ** 2))[..., None] * .45 * lidp * np.array(GOLD, np.float32))
    # the coin flips out of the box and lands in front
    cu = prog(t, coin_at, coin_at + .65)
    if cu > 0:
        R = 160; x = lerp(bx + 120, 760, cu); y = lerp(by - 40, 1450, cu) - 900 * 4 * cu * (1 - cu) * .55
        spin = 7 * math.pi * min(cu, 1) + (.2 * math.sin(t * 6) * (1 - prog(t, coin_at + .65, coin_at + 1.2)) if cu >= 1 else 0)
        sx_ = max(.08, abs(math.cos(spin)))
        im = rgba(coin, 2 * R)
        for k in range(10, 0, -1):
            rim = np.zeros((H, W), np.float32); cv2.ellipse(rim, (int(x + k * 1.3), int(y + k * .5)), (int(R * sx_), R), 0, 0, 360, 1., -1, cv2.LINE_AA)
            c = c * (1 - rim[..., None]) + rim[..., None] * (.25 + .025 * k)
        face = cv2.resize(im, (max(4, int(2 * R * sx_)), 2 * R), interpolation=cv2.INTER_AREA)
        if math.cos(spin) < 0: face = face[:, ::-1]
        shd = np.zeros((H, W), np.float32); cv2.ellipse(shd, (int(x + 20), 1450 + R - 10), (int(R * .9), 26), 0, 0, 360, 1., -1); shd = cv2.GaussianBlur(shd, (0, 0), 14)
        c = c * (1 - .5 * shd[..., None] * cu)
        c = put_rgba(c, face, x, y, 1.)
        if cu >= 1: c = sparkle(c, x - R * .3, y - R * .4, math.sin(math.pi * prog(t, coin_at + .7, coin_at + 1.15)), r=90)
    c = snowfall(c, t + 2, seed=42, amt=.35)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)), y=300)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ snow globe
def S_globe(t, dur=2.3, cards=('c16.png', 'c17.png', 'c18.png', 'c19.png'), years=('2022', '2023', '2024', '2025'), swaps=(.1, .65, 1.2, 1.75), foot=('', '')):
    c = bg_snow(t, seed=43, moon=(540, 300), haze=.9, amt=.6)
    rng = np.random.default_rng(8); m = np.zeros((H // 2, W // 2), np.float32)
    for i in range(30):
        x, y, r = rng.uniform(0, W // 2), rng.uniform(0, H // 2), rng.uniform(6, 22)
        cv2.circle(m, (int(x), int(y)), int(r), .5 + .5 * math.sin(t * 2.4 + i), -1, cv2.LINE_AA)
    c = screen(c, cv2.resize(cv2.GaussianBlur(m, (0, 0), 5), (W, H))[..., None] * .3 * np.array(GOLD, np.float32))
    k = sum(1 for s_ in swaps if t >= s_) - 1; k = max(0, k)
    shake = sum(math.exp(-(t - s_) * 9) * math.sin((t - s_) * 46) for s_ in swaps if t >= s_)
    ang = 4 * shake; push = 1 + .06 * eio(t / dur)
    G = 1180; cvs = np.zeros((G, G, 3), np.float32) + .04; al = np.zeros((G, G), np.float32)
    gc, R = (G // 2, 470), 420
    cv2.circle(al, gc, R, 1., -1, cv2.LINE_AA)
    # inside: dark blue-grey night + the card
    inner = np.zeros((G, G, 3), np.float32) + .07
    cd = cards[k]; flip = prog(t, swaps[k], swaps[k] + .3)
    im = rgba(cd, 640)
    wsc = abs(math.cos(math.pi * (1 - flip))) if flip < 1 else 1.
    if k > 0 and flip < .5: im = rgba(cards[k - 1], 640)
    im = cv2.resize(im, (max(2, int(im.shape[1] * wsc)), im.shape[0]))
    sub = inner[gc[1] - 330:gc[1] - 330 + im.shape[0], gc[0] - im.shape[1] // 2:gc[0] - im.shape[1] // 2 + im.shape[1]]
    sub[:] = over(sub, im, im[..., 3:4])
    # snow swirl inside
    sm = np.zeros((G, G), np.float32); r2 = np.random.default_rng(4)
    energy = 1 + 3 * sum(math.exp(-(t - s_) * 3) for s_ in swaps if t >= s_)
    for i in range(160):
        a0, rr, sp = r2.uniform(0, 6.28), r2.uniform(40, R - 20), r2.uniform(.5, 1.5)
        a_ = a0 + t * sp * energy * .6; fall = (r2.uniform(0, 1) + t * .15) % 1
        x = gc[0] + math.cos(a_) * rr * .9; y = gc[1] + math.sin(a_) * rr * .5 + (fall - .5) * 200
        if (x - gc[0]) ** 2 + (y - gc[1]) ** 2 < (R - 12) ** 2: cv2.circle(sm, (int(x), int(y)), int(r2.uniform(2, 6)), 1., -1, cv2.LINE_AA)
    inner = screen(inner, cv2.GaussianBlur(sm, (0, 0), 1.)[..., None] * .9)
    cvs = cvs * (1 - al[..., None]) + inner * al[..., None]
    # glass: rim, highlights, refraction tint
    gl = np.zeros((G, G), np.float32); cv2.circle(gl, gc, R, 1., 6, cv2.LINE_AA)
    cv2.ellipse(gl, (gc[0] - 150, gc[1] - 190), (170, 90), -35, 200, 300, 1., 14, cv2.LINE_AA)
    cv2.ellipse(gl, (gc[0] + 210, gc[1] + 120), (120, 200), 20, -40, 30, .6, 8, cv2.LINE_AA)
    cvs = screen(cvs, cv2.GaussianBlur(gl, (0, 0), 3)[..., None] * .85)
    edge = np.clip(1 - (np.hypot(*np.meshgrid(np.arange(G) - gc[0], np.arange(G) - gc[1])) / R), 0, 1)
    cvs = cvs * (1 - al[..., None] * .18 * (1 - edge[..., None]) ** 3)
    # base: dark wood + brass plate with the year
    by0 = gc[1] + R - 40
    base = np.zeros((G, G), np.float32); cv2.ellipse(base, (gc[0], by0), (380, 70), 0, 0, 360, 1., -1, cv2.LINE_AA)
    cv2.rectangle(base, (gc[0] - 380, by0), (gc[0] + 380, by0 + 220), 1., -1); cv2.ellipse(base, (gc[0], by0 + 220), (380, 70), 0, 0, 180, 1., -1, cv2.LINE_AA)
    cvs = cvs * (1 - base[..., None]) + base[..., None] * .13; al = np.maximum(al, base)
    cv2.rectangle(cvs, (gc[0] - 200, by0 + 70), (gc[0] + 200, by0 + 180), tuple(float(v) for v in np.array(GOLD) * .85), -1)
    cv2.rectangle(cvs, (gc[0] - 200, by0 + 70), (gc[0] + 200, by0 + 180), (.55, .42, .22), 4)
    yt = trim(text_rgba(years[k], 84, fill=(40, 28, 14), track=6)); th, tw = yt.shape[:2]
    sub = cvs[by0 + 125 - th // 2:by0 + 125 - th // 2 + th, gc[0] - tw // 2:gc[0] - tw // 2 + tw]; sub[:] = over(sub, yt, yt[..., 3:4])
    rb = np.array(RIBBON, np.float32); cv2.rectangle(cvs, (gc[0] - 380, by0 + 20), (gc[0] + 380, by0 + 48), tuple(float(v) for v in rb), -1)
    al[by0 + 20:by0 + 49, gc[0] - 380:gc[0] + 381] = 1
    img = np.dstack([cvs, al])
    M = cv2.getRotationMatrix2D((gc[0], by0 + 200), ang, push * 1.0)
    img = cv2.warpAffine(img, M, (G, G), flags=cv2.INTER_LINEAR)
    shd = cv2.GaussianBlur(np.dstack([np.zeros((G, G, 3), np.float32), img[..., 3:] * .7]), (0, 0), 30)
    c = put_rgba(c, shd, CX + 20, 940 + 40, 1.); c = put_rgba(c, img, CX, 940, 1.)
    c = sparkle(c, CX - 140, 940 - 470 + 280, .5 + .3 * math.sin(t * 5), r=70)
    c = snowfall(c, t + 2, seed=44, amt=.3)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ 3D price chart
def S_chart3d(t, dur=3.6, img='a20b.jpg', draw=(.2, 2.3), pct=105, foot=('', ''), labels=('13 AUG', '8 NOV 2026')):
    c = bg_snow(t, seed=45, moon=(820, 260), haze=.6, amt=.5, near=False) * .85
    CW_, CH_ = 1600, 1100; x0, x1 = 120, 1480; v0, v1 = 900, 260   # value 100 -> y=v0, 205 -> y=v1 (texture px)
    u = eio(prog(t, *draw))
    def mk():
        g = np.zeros((CH_, CW_, 3), np.float32) + .05
        for y in range(100, CH_, 100): cv2.line(g, (0, y), (CW_, y), (.18, .18, .19), 2, cv2.LINE_AA)
        for x in range(0, CW_, 100): cv2.line(g, (x, 0), (x, CH_), (.12, .12, .13), 2, cv2.LINE_AA)
        cv2.line(g, (x0, CH_ - 120), (CW_ - 40, CH_ - 120), (.7, .7, .72), 4, cv2.LINE_AA)
        for txt, xx in ((labels[0], x0), (labels[1], x1)):
            tt = trim(text_rgba(txt, 46, track=4)); th, tw = tt.shape[:2]
            xx = int(min(max(xx, tw // 2 + 10), CW_ - tw // 2 - 10))
            sub = g[CH_ - 90:CH_ - 90 + th, xx - tw // 2:xx - tw // 2 + tw]; sub[:] = over(sub, tt, tt[..., 3:4])
        return g
    tex = cache('chartgrid', mk).copy()
    xe, ye = lerp(x0, x1, u), lerp(v0, v1, u)
    # area under the line (gold, translucent) + line + head dot, drawn into the plane
    poly = np.int32([[x0, CH_ - 120], [x0, v0], [xe, ye], [xe, CH_ - 120]]); ar = np.zeros((CH_, CW_), np.float32); cv2.fillPoly(ar, [poly], 1.)
    tex = tex * (1 - ar[..., None] * .25) + ar[..., None] * .25 * np.array(GOLD, np.float32) * .6
    ln = np.zeros((CH_, CW_), np.float32); cv2.line(ln, (x0, v0), (int(xe), int(ye)), 1., 12, cv2.LINE_AA)
    tex = screen(tex, (cv2.GaussianBlur(ln, (0, 0), 16) * .8 + ln)[..., None] * np.array(GOLD, np.float32))
    cv2.circle(tex, (x0, v0), 18, (1, 1, 1), -1, cv2.LINE_AA)
    if u > .02: cv2.circle(tex, (int(xe), int(ye)), 22, (1, .95, .85), -1, cv2.LINE_AA)
    # camera: low, side-on, chasing the head; pull back to a 3/4 view at the end
    pb = eio(prog(t, draw[1] - .2, dur))
    tx = lerp(xe - 120, CW_ * .5, pb); ty = lerp(ye + 60, CH_ * .5, pb)
    D = lerp(1100, 2350, pb); pit = lerp(.55, .28, pb) + .04 * math.sin(t); yaw = lerp(-.55, -.22, pb) + .05 * math.sin(t * .8)
    cam = Cam(tx, ty, D, pit, yaw, lerp(.05, .0, pb), cy=lerp(900, 980, pb))
    # the plane stands up: map texture (x, y) -> world (x, y, 0); draw a floor reflection-ish shadow first
    c = cam.quad(c, tex, [[0, 0, 0], [CW_, 0, 0], [CW_, CH_, 0], [0, CH_, 0]])
    P, _ = cam.proj([[xe, ye, 0]]); hx, hy = P[0]
    c = sparkle(c, hx, hy, .6 + .4 * math.sin(t * 9), r=90)
    k = int(round(pct * u))
    c = bigtext(c, f'+{k}%', CX, 380, eo3(prog(t, draw[0], draw[0] + .3)), size=170, track=2)
    a = eo3(prog(t, draw[1] - .1, draw[1] + .3))
    if a > 0:
        pr, _ = SW._print_img(img, 170); c = put_rgba(c, pr, hx - 40, hy + 170, a)
        c = chip(c, 'MORE THAN DOUBLED', CX, 520, prog(t, draw[1], draw[1] + .2), 'real', 32)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)


SC.update({'cardout': S_cardout, 'worldmap2': S_worldmap2, 'giftpop': S_giftpop, 'globe': S_globe, 'chart3d': S_chart3d})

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
