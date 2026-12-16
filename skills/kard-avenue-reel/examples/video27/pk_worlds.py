"""pk_worlds.py - Video 27 "Top 5 Pikachu" worlds (retro 2D console-game genre), on top of cf_worlds.py (v3.9.3).

python3 pk_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]   (config from env REEL or reel.json)
Genre: the countdown plays as a retro console game. All game graphics are original (pixel type made from Telegraf,
an original pixel collector, drawn map/blocks/slabs); colour only from the real cards and boxes.
  hook   - binder pages riffle (cf binder3) + game HUD "TOP 5 ?" with five slots
  map    - dot-matrix overworld map: pin on Tokyo, dotted route ticks south to Jakarta, checkpoints, TOP 5 LOADING bar
  stage  - "STAGE n" title card on a retro grid floor, upcoming card blurred behind
  score  - HI-SCORE table (most-traded Pikachu, Japan) with a NEW RECORD entry, card spinning above
  cal    - macro glide on a card + flipping pixel calendar (release date)
  noirflip / standup / hero - card reveals in noir / ink / arena worlds
  box    - 3D game box slides in, the bonus card slides out from behind it (+1 BONUS!)
  ispy   - full-card search: loupe finds hidden Pokemon, FOUND! pops
  views  - card + floating eye icons, "#1 MOST-VIEWED" (Kard Avenue)
  boxes  - card in front, two game covers slide in behind
  boss   - WARNING / BOSS STAGE: hazard stripes, blacked-out card shaking
  slabs  - graded slabs rain down and pile up behind the card, counter rolls
  towers - slab towers per card (PSA counts) with thumbnails
  nopack - three cards + a blank booster pack crossed out, "3 / 5"
  platform - side-scrolling 2D platformer: the collector hits ? blocks, game boxes / a burger box pop out with cards
  select - SELECT YOUR PIKACHU grid with a hopping cursor
"""
import sys, os, math, json
import numpy as np, cv2
from PIL import Image
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, over, screen, card3d, text_rgba, put_rgba, bw,
                    bg_noir, bg_ink, bg_studio, bg_arena, shuchusen, vignette, grain, cache, footer, noise, A, eback)
import worlds as WD
import cf_worlds as CF
from cf_worlds import SC, S_photo, photo_frame, mp, eio, bigtext, fmt, _loupe, _binder_page, _rings, S_binder3, CX, CY, ring
from op16_worlds import label, flash, put_stamp, mhit, RED, S_cardhit, S_cardw

GREY = (.62, .62, .64)


# ---------------------------------------------------------------- pixel type + retro FX
def pix(text, px=8, size=14, col=(250, 250, 250), track=1):
    """Pixel lettering: Telegraf rendered tiny, hard-thresholded, scaled up with nearest neighbour."""
    def mk():
        t = text_rgba(text, size, fill=col, track=track)
        a = t[..., 3]; ys, xs = np.where(a > .35)
        if len(xs) == 0: return np.zeros((4, 4, 4), np.float32)
        t = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        t[..., 3] = (t[..., 3] > .45).astype(np.float32); t[..., :3] = np.array(col, np.float32) / 255
        t = cv2.resize(t, None, fx=px, fy=px, interpolation=cv2.INTER_NEAREST)
        return np.pad(t, ((px, px), (px, px), (0, 0)))
    return cache(f'pix_{text}_{px}_{size}_{col}_{track}', mk)


def ptext(c, text, x, y, a=1., px=8, size=14, col=(250, 250, 250), shadow=True, scale=1., track=1):
    if a <= 0: return c
    im = pix(text, px, size, col, track)
    while im.shape[1] * scale > 1000 and px > 2:
        px -= 1; im = pix(text, px, size, col, track)
    if shadow:
        sh = im.copy(); sh[..., :3] = 0; c = put_rgba(c, sh, x + px * .8, y + px * .8, a * .85, scale)
    return put_rgba(c, im, x, y, a, scale)


def scan(c, k=.16):
    return c * (1 - k * ((gy.astype(np.int32) % 4) < 2)[..., None])


def rgb_split(c, n):
    if n < 1: return c
    c = c.copy(); c[..., 0] = np.roll(c[..., 0], n, 1); c[..., 2] = np.roll(c[..., 2], -n, 1); return c


def grid_floor(t, hz=760, speed=1.2, a=.55, top=False):
    """Retro perspective grid floor (monochrome), scrolling toward camera."""
    c = np.full((H, W, 3), .025, np.float32)
    d = gy - hz
    below = d > 2
    z = 260. / np.maximum(d, 2)
    u = (gx - W / 2) * z / 260.
    lx = np.abs(((u * 3.2) % 1) - .5); lz = np.abs(((z * 2.2 + t * speed) % 1) - .5)
    line = (np.clip(1 - lx * 14 / np.maximum(z, .35), 0, 1) + np.clip(1 - lz * 9 / np.maximum(z * .9, .3), 0, 1)) * below
    fade = np.clip(d / 700, 0, 1) * below
    c = c + np.clip(line, 0, 1)[..., None] * fade[..., None] * a
    glow = np.exp(-((gy - hz) / 60) ** 2)[..., None] * .25
    c = screen(c, np.dstack([glow[..., 0]] * 3))
    if top:
        d2 = hz - gy; ab = d2 > 2
        z2 = 260. / np.maximum(d2, 2); u2 = (gx - W / 2) * z2 / 260.
        l2 = (np.clip(1 - np.abs(((u2 * 3.2) % 1) - .5) * 14 / np.maximum(z2, .35), 0, 1) + np.clip(1 - np.abs(((z2 * 2.2 + t * speed) % 1) - .5) * 9 / np.maximum(z2 * .9, .3), 0, 1)) * ab
        c = c + np.clip(l2, 0, 1)[..., None] * (np.clip(d2 / 700, 0, 1) * ab)[..., None] * a * .5
    return c


def pixel_stars(t, seed=3, n=90):
    def mk():
        rng = np.random.default_rng(seed); return rng.uniform(0, 1, (n, 4))
    P = cache(f'pstars{seed}', mk); m = np.zeros((H, W), np.float32)
    for x, y, s, ph in P:
        b = .35 + .65 * (math.sin(t * (2 + 4 * s) + ph * 9) > 0)
        sz = 4 if s < .7 else 8
        X = int(x * W) // 4 * 4; Y = int(y * H * .7) // 4 * 4
        m[Y:Y + sz, X:X + sz] = b * (.4 + .6 * s)
    return m


def blur_bg(img, h=2000, k=40, dim=.28, dx=0., dy=0.):
    def mk():
        im = rgba(img, h); bg = np.zeros((H, W, 3), np.float32)
        bg = put_rgba(bg, im, W / 2, H / 2); return cv2.GaussianBlur(bg, (0, 0), k) * dim
    b = cache(f'blurbg_{img}_{h}_{k}_{dim}', mk)
    if dx or dy: b = np.roll(np.roll(b, int(dx), 1), int(dy), 0)
    return b


def pin(c, x, y, a=1., r=18):
    if a <= 0: return c
    m = np.zeros((H, W), np.float32)
    s = int(r)
    pts = np.int32([[x, y], [x - s, y - s * 1.6], [x - s, y - s * 2.6], [x + s, y - s * 2.6], [x + s, y - s * 1.6]])
    cv2.fillPoly(m, [pts], 1.)
    g = cv2.GaussianBlur(m, (0, 0), 18) * .7
    c = screen(c, np.dstack([g] * 3), a)
    return c * (1 - m[..., None] * a) + m[..., None] * a * .97


def hazard(c, y0, y1, t, a=1.):
    band = ((gy >= y0) & (gy < y1)).astype(np.float32)
    st = (((gx + gy - t * 240) // 46) % 2 == 0).astype(np.float32)
    col = np.dstack([st * np.float32(RED[0]) + (1 - st) * .05, st * np.float32(RED[1]) + (1 - st) * .05, st * np.float32(RED[2]) + (1 - st) * .05])
    return c * (1 - band[..., None] * a) + col * band[..., None] * a



def put4(dst, src, cx, cy, a=1.):
    """RGBA-over-RGBA paste for sprite canvases (bounds from dst, not the frame)."""
    h, w = src.shape[:2]; Hd, Wd = dst.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(Wd, x0 + w), min(Hd, y0 + h)
    if xe <= xs or ye <= ys: return dst
    sub = src[ys - y0:ye - y0, xs - x0:xe - x0]; sa = sub[..., 3:4] * a; d = dst[ys:ye, xs:xe]
    da = d[..., 3:4]; oa = sa + da * (1 - sa)
    rgb = (sub[..., :3] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    dst[ys:ye, xs:xe] = np.concatenate([rgb, oa], 2); return dst

# ---------------------------------------------------------------- 1. hook: binder + game HUD
BACK9 = ('31_greyfelthat_085.png', '33_gg30.png', '35_vmax_046_184.png', '37_cherryblossom_211SMP.png', '39_pikachuv_TG16.png',
         '41_wcs23_001_030.png', '43_30th_167_130.png', 'batik_2.png', '40_pikazekrom_100_095.png')


def S_hook(t, dur=3.3, pages=(), flips=((.12, .78), (.84, 1.5)), q_at=1.6, foot=('YOUR BINDER', 'HOW MANY PIKACHU MADE THE TOP 5?')):
    cache('pg_back3', lambda: _rings(np.ascontiguousarray(_binder_page(list(BACK9))[0][:, ::-1])) * .9)
    c = S_binder3(t, dur=dur + .8, pages=pages, fakes=(4,), flips=flips, fake_at=dur + .3, foot=('', ''))
    # game HUD
    a = eo3(prog(t, q_at, q_at + .25))
    if a > 0:
        c = c * (1 - .55 * a)
        c = scan(c, .2 * a)
        g = 1 - prog(t, q_at, q_at + .2)
        c = rgb_split(c, int(14 * g))
        c = ptext(c, 'TOP 5 ?', W / 2, 640, a, px=13, size=14, scale=lerp(1.5, 1, eo3(prog(t, q_at, q_at + .3))))
        for k in range(5):
            ak = eo3(prog(t, q_at + .18 + k * .11, q_at + .32 + k * .11))
            if ak <= 0: continue
            x = 540 + (k - 2) * 190; y = 960
            box = np.zeros((H, W), np.float32); cv2.rectangle(box, (int(x - 74), int(y - 104)), (int(x + 74), int(y + 104)), 1., 8)
            c = c * (1 - box[..., None] * ak) + box[..., None] * ak * .95
            blink = .55 + .45 * (math.sin(t * 18 + k) > -.2)
            c = ptext(c, '?', x, y - 6, ak * blink, px=10, size=14)
            c = ptext(c, str(5 - k), x, y + 150, ak * .8, px=5, size=14)
    c = grain(c, t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 2. dot-matrix map, Tokyo -> Jakarta
K_, LON0, LAT0 = 80, 92., 44.
MW, MH = int((150 - LON0) * K_), int((LAT0 + 16) * K_)
POLYS = [
 [(130.9,33.9),(132.5,34.3),(135,34.6),(136.9,35.1),(139.8,35.0),(140.9,36.9),(141.5,38.3),(141.9,40.5),(141.4,41.4),(140.0,40.8),(139.8,39.0),(138.5,37.8),(136.8,37.3),(135.9,35.6),(133,35.5),(131.0,34.4)],
 [(140,41.5),(141.5,42.6),(143.5,42.0),(145.5,43.3),(144.3,44.2),(141.9,45.4),(141.3,43.3),(140.2,42.7)],
 [(129.7,33.2),(130.9,33.9),(131.9,33.0),(131.3,31.4),(130.2,31.2),(129.8,32.6)],
 [(132.5,33.9),(134.6,34.2),(134.7,33.6),(133.7,33.4),(132.9,32.8)],
 [(126.1,34.4),(126.5,37.7),(125.2,37.9),(124.7,39.6),(124.3,40.0),(128.4,38.6),(129.4,36.0),(129.2,35.2),(127.5,34.6)],
 [(92,44),(128,44),(130.5,42.6),(124.3,40.0),(121.5,41),(122,40),(121,38.8),(122.5,37.4),(120.5,36),(119.2,35.0),(120.8,32.5),(121.9,31),(121.5,29.5),(119.6,26),(117.5,23.6),(114,22.3),(110.5,21.0),(108.5,21.6),(106.5,20),(105.7,18.8),(106.8,17),(108.8,15.3),(109.3,12),(107.5,10.5),(105.2,8.6),(104.8,10.4),(103,11),(100.9,13.4),(100,12),(99.2,10),(100.3,7.5),(101.3,6.8),(103.4,4.5),(104.2,1.4),(103.4,1.3),(101.3,2.9),(100.3,5.4),(98.3,8.2),(98.5,10.5),(97.7,15.5),(95,16),(94.2,16.5),(92,21)],
 [(120.1,23.0),(120.7,22.0),(121.6,23.5),(121.9,25.0),(121.0,25.1),(120.2,24.0)],
 [(108.6,19.2),(110.1,20.1),(111.0,19.6),(110.0,18.3),(108.7,18.5)],
 [(120.0,16.0),(120.6,18.5),(122.2,18.5),(122.0,16.3),(121.6,14.2),(123.9,13.5),(124.0,12.7),(122.5,13.2),(120.7,13.9),(120.6,14.8)],
 [(122,7),(123.5,7.8),(125.4,9.8),(126.6,7.3),(126.2,6.2),(125.3,5.6),(124.0,6.6),(122.2,6.9)],
 [(122,10.5),(124,10.2),(125.8,11.8),(124.5,12.5),(122.8,11.6)],
 [(118.0,8.3),(119.5,10.4),(119.9,11.3),(118.8,9.8)],
 [(109.0,1.5),(110.3,1.7),(111.5,2.6),(113.0,3.2),(114.6,4.6),(116.0,6.9),(117.6,6.4),(119.0,5.2),(118.0,4.3),(117.7,1.0),(118.8,0.8),(117.5,-0.9),(116.5,-2.6),(116.0,-3.6),(114.5,-3.6),(111.6,-3.4),(110.2,-2.9),(109.4,-0.9)],
 [(95.3,5.6),(97.5,5.2),(100.3,2.4),(103.7,-0.9),(106.0,-3.2),(105.8,-5.8),(104.4,-5.6),(102.3,-4.0),(100.9,-2.0),(98.7,1.6),(96.5,3.6)],
 [(105.2,-6.8),(106.0,-5.9),(108.3,-6.3),(110.4,-6.9),(112.6,-6.9),(114.5,-7.8),(114.4,-8.6),(112,-8.3),(108.5,-7.8),(106.4,-7.4)],
 [(114.5,-8.2),(115.7,-8.4),(116.2,-8.9),(115,-8.8)], [(116.4,-8.4),(117.0,-8.3),(119.0,-8.5),(117.5,-9.0)], [(119.8,-8.4),(122.8,-8.2),(123.0,-8.8),(120,-8.9)],
 [(118.8,-2.6),(119.5,0.0),(120.1,0.7),(124.9,1.5),(121,1),(120.3,-1),(123.2,-1),(121.5,-1.9),(122.9,-4.6),(121.6,-4.9),(121.2,-2.9),(120.4,-2.9),(120.4,-5.5),(119.5,-5.6)],
 [(127.5,-3.2),(128.2,-3.6),(127.9,-3.9),(126.0,-3.3)], [(127.6,1.8),(128.5,2.2),(128.0,0.5),(127.7,1.0)],
 [(131,-1.0),(134,-0.8),(138,-1.6),(141,-2.6),(145,-4.5),(150,-6),(150,-16),(141,-9),(138,-8.4),(137.8,-5),(135,-4.4),(132.5,-4.0),(132,-2.8)],
 [(125,-14.5),(129.5,-14.9),(130.8,-12.4),(132.6,-11.5),(136.8,-12.2),(135.9,-15),(139.3,-17.4),(141.6,-12.6),(142.5,-10.7),(145,-14.5),(146,-16),(150,-16),(150,-17),(115,-17),(122,-17.5)],
]
TOKYO, JAKARTA = (139.7, 35.7), (106.8, -6.2)


def wxy(lon, lat): return ((lon - LON0) * K_, (LAT0 - lat) * K_)


def _map():
    def mk():
        m = np.zeros((MH, MW), np.uint8)
        for P in POLYS: cv2.fillPoly(m, [np.int32([wxy(*p) for p in P])], 255)
        img = np.zeros((MH, MW), np.uint8); sp = 30
        for y in range(sp // 2, MH, sp):
            for x in range(sp // 2, MW, sp):
                if m[y, x]: cv2.circle(img, (x, y), 10, 175, -1, cv2.LINE_AA)
                else: cv2.circle(img, (x, y), 3, 34, -1, cv2.LINE_AA)
        return img
    return cache('dotmap', mk)


def bez(p0, p1, p2, s): return ((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s * s * p2[0], (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s * s * p2[1])


def S_map(t, dur=5.0, walk=(.3, 1.75), pull=(1.75, 2.6), cps=(.3, .62), load=(3.5, 4.6),
          foot=('TOKYO → JAKARTA', 'JAPAN SALES · PSA GRADING · KARD AVENUE VIEWS')):
    mp_ = _map()
    p0 = wxy(*TOKYO); p2 = wxy(*JAKARTA); p1 = wxy(131.5, 12.0)
    s = eio(prog(t, walk[0], walk[1])); mx, my = bez(p0, p1, p2, s)
    # camera: follow the walker close, then pull back over the whole route, then drift toward Jakarta
    q = eio(prog(t, pull[0], pull[1])); r = eio(prog(t, pull[1], dur + .5))
    midx, midy = 2500, (p0[1] + p2[1]) / 2
    cx = lerp(mx, midx, q); cy = lerp(my, midy, q)
    vh = lerp(lerp(2600, 3400, s), 6000, q) * lerp(1, .97, r)
    k = H / vh; Mx = np.float32([[k, 0, W / 2 - k * cx], [0, k, 860 - k * cy]])
    g = cv2.warpAffine(mp_, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
    c = np.dstack([g * 1.0, g * 1.0, g * 1.04]) + .018
    S = lambda X, Y: (Mx[0, 0] * X + Mx[0, 2], Mx[1, 1] * Y + Mx[1, 2])
    # route dashes up to the walker (pixel squares)
    m = np.zeros((H, W), np.float32); N = 46
    for i in range(N + 1):
        si = i / N
        if si > s + 1e-6: break
        if i % 2: continue
        X, Y = S(*bez(p0, p1, p2, si)); z = max(4, int(7 * k / .45))
        cv2.rectangle(m, (int(X - z), int(Y - z)), (int(X + z), int(Y + z)), 1., -1)
    c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 6) * .6] * 3)); c = c * (1 - m[..., None]) + m[..., None] * .96
    # checkpoints along the route
    names = [('CHECKPOINT 1', 'SALES · JAPAN'), ('CHECKPOINT 2', 'PSA GRADING')]
    for j, cpos in enumerate(cps):
        X, Y = S(*bez(p0, p1, p2, cpos)); lit = s >= cpos
        if not lit: continue
        a = eo3(prog(t, walk[0] + (walk[1] - walk[0]) * cpos, walk[0] + (walk[1] - walk[0]) * cpos + .25))
        c = ring(c, np.float32([[1, 0, 0], [0, 1, 0]]), X, Y, 26, a)
        c = ptext(c, names[j][1], min(max(X - 200, 260), 820), max(Y - 60, 300), a, px=4, size=14)
    # city pins + labels
    tx_, ty_ = S(*p0); jx_, jy_ = S(*p2)
    c = pin(c, tx_, ty_, eo3(prog(t, 0, .2)), 20)
    c = ptext(c, 'TOKYO', min(max(tx_ - 40, 200), 880), ty_ - 110, eo3(prog(t, .05, .3)), px=6, size=14)
    aj = eo3(prog(t, walk[1] - .05, walk[1] + .2))
    c = pin(c, jx_, jy_, aj, 20)
    c = ptext(c, 'JAKARTA', min(max(jx_ + 60, 270), 850), jy_ - 110, aj, px=6, size=14)
    c = ptext(c, 'VIEWS · KARD AVENUE', min(max(jx_ + 60, 410), 730), jy_ + 60, eo3(prog(t, walk[1] + .1, walk[1] + .35)) * q, px=4, size=14)
    # walker: glowing card icon
    if s < 1:
        wm = np.zeros((H, W), np.float32); cv2.rectangle(wm, (int(mx * k + Mx[0, 2] - 16), int(my * k + Mx[1, 2] - 24)), (int(mx * k + Mx[0, 2] + 16), int(my * k + Mx[1, 2] + 24)), 1., -1)
        c = screen(c, np.dstack([cv2.GaussianBlur(wm, (0, 0), 14)] * 3), .8); c = c * (1 - wm[..., None]) + wm[..., None]
    # TOP 5 LOADING bar
    la = eo3(prog(t, load[0] - .2, load[0]))
    if la > 0:
        fill = prog(t, load[0], load[1])
        band = np.exp(-((gy - 860) / 150) ** 2)[..., None]; c = c * (1 - .82 * band * la)
        c = ptext(c, 'TOP 5 LOADING', W / 2, 810, la, px=5, size=14)
        bx = np.zeros((H, W), np.float32); cv2.rectangle(bx, (240, 870), (840, 930), 1., 6)
        n = int(fill * 10 + 1e-6)
        for i in range(n): cv2.rectangle(bx, (254 + i * 58, 884), (254 + i * 58 + 48, 916), 1., -1)
        c = c * (1 - bx[..., None] * la) + bx[..., None] * la * .97
    c = scan(c, .1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 3. STAGE title card
def S_stage(t, dur=.75, n='5', title='', img=None, foot=('', '')):
    c = grid_floor(t, hz=1060, speed=2.0, a=.45, top=True)
    if img: c = screen(c, blur_bg(img, 1900, 30, .32, dx=-40 * t))
    a = eo3(prog(t, .0, .14)); s = lerp(2.4, 1., eback(prog(t, 0, .22)))
    c = ptext(c, 'STAGE', W / 2, 640, eo3(prog(t, 0, .1)), px=8, size=14)
    c = ptext(c, n, W / 2, 860, a, px=22, size=14, scale=s)
    nch = int(len(title) * prog(t, .18, .5))
    if nch: c = ptext(c, title[:nch], W / 2, 1080, 1., px=5, size=14)
    sh = 18 * (1 - prog(t, .14, .4)) * (t >= .12)
    if sh: c = np.roll(c, int(sh * math.sin(t * 90)), 1)
    c = rgb_split(c, int(10 * (1 - prog(t, 0, .15))))
    c = scan(c, .18)
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- generic hero card (rise / flip / stand-up)
def S_hero(t, dur=3.0, img='', world='arena', h=(980, 1080), y=(1000, 860), yaw=(.35, -.06), pitch=(.0, .0), roll=(0, 0),
           flip=None, punch=None, sweep=(.4, 1.6), glow=None, impact=(), lines=False, rise=None, sparkle=False, foot=('', ''), tag=None):
    p = ease(min(1, t / dur))
    if world == 'arena': c = bg_arena(t) * .85
    elif world == 'noir': c = bg_noir(t) * .9
    elif world == 'studio': c = bg_studio(t)
    elif world == 'ink': c = np.roll(cache('pk_ink', lambda: bg_ink(2.0, (.3, .3, .3), seed=31) * .8), int(-24 * t), 0)
    else: c = grid_floor(t, hz=1150, speed=.8, a=.35)
    if lines:
        fl = cache('pk_sl', lambda: shuchusen(0, cy=860, n=150, seed=17)); c = c * (1 - fl[..., None] * .55)
    hh = lerp(h[0], h[1], p)
    if punch is not None: hh *= 1 + .08 * eo3(prog(t, punch, punch + .25))
    yy = lerp(y[0], y[1], eo3(prog(t, rise[0], rise[1])) if rise else p)
    yw = lerp(yaw[0], yaw[1], p)
    if flip: yw = lerp(flip[2], yw, eo3(prog(t, flip[0], flip[1])))
    pt = lerp(pitch[0], pitch[1], eio(prog(t, 0, dur * .55)) if pitch[0] > .5 else p)
    c, _ = card3d(c, img, 540, yy, hh, yw, pt, lerp(roll[0], roll[1], p), thick=12, shadow=.7,
                  sweep=lerp(-.3, 1.3, prog(t, sweep[0], sweep[1])), glow=glow, reflect=(yy + hh / 2 + 6) if world in ('studio', 'grid') else None)
    if sparkle:
        rng = np.random.default_rng(int(t * 10)); m = np.zeros((H, W), np.float32)
        for k in range(14):
            X, Y = rng.uniform(140, 940), rng.uniform(320, 1380); r = rng.uniform(3, 9)
            cv2.line(m, (int(X - r * 3), int(Y)), (int(X + r * 3), int(Y)), 1., 2); cv2.line(m, (int(X), int(Y - r * 3)), (int(X), int(Y + r * 3)), 1., 2)
        c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 1.5)] * 3), .7)
    if tag: c = ptext(c, tag[0], W / 2, tag[2], eo3(prog(t, tag[1], tag[1] + .2)), px=5, size=14)
    for hit in impact: c = mhit(c, t, hit)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 4. HI-SCORE table
def S_score(t, dur=4.4, img='05_pikachuex_sar_M2a234.png', rows=(), rec_at=1.5, per_at=2.7, foot=('', '')):
    pa_ = lambda tt: eo3(prog(tt, per_at, per_at + .25))
    c = grid_floor(t, hz=1500, speed=.6, a=.3)
    c = screen(c, blur_bg(img, 2100, 45, .22))
    # spinning card above
    c, _ = card3d(c, img, 540, 540, 540, .55 * math.sin(t * 1.1 + .4), .05, 0, thick=10, shadow=.6, sweep=lerp(-.3, 1.3, prog(t, .3, 1.5)))
    c = c * 1.0
    rec = t >= rec_at
    bl_ = 1. if (not rec or t > rec_at + 1.0) else (.35 + .65 * (math.sin(t * 22) > 0))
    c = ptext(c, 'NEW RECORD!' if rec else 'HI-SCORE', W / 2, 880, eo3(prog(t, .0, .2)) * bl_, px=8, size=14)
    c = ptext(c, 'MOST-TRADED PIKACHU · JAPAN', W / 2, 965, eo3(prog(t, .08, .3)) * (1 - pa_(t)), px=3, size=14)
    for i, name in enumerate(rows):
        y = 1110 + i * 66
        if i == 0:
            a = eo3(prog(t, rec_at, rec_at + .3)); x = lerp(1400, 540, a)
            if a <= 0:
                c = ptext(c, '1.  ? ? ?', 540, y, eo3(prog(t, .6, .8)) * (.5 + .5 * (math.sin(t * 16) > 0)), px=4, size=14)
                continue
            bl = 1. if t > rec_at + 1.0 else (.4 + .6 * (math.sin(t * 22) > 0))
            hl = np.zeros((H, W), np.float32); cv2.rectangle(hl, (90, int(y - 34)), (990, int(y + 34)), 1., -1)
            c = c * (1 - hl[..., None] * .85 * a) + hl[..., None] * .92 * a
            c = ptext(c, '1.  ' + name, x, y, 1., px=4, size=14, col=(12, 12, 12), shadow=False)
        else:
            a = eo3(prog(t, .25 + (len(rows) - i) * .09, .45 + (len(rows) - i) * .09))
            c = ptext(c, f'{i + 1}.  ' + name, 540, y, a * .8, px=4, size=14)
    pa = eo3(prog(t, per_at, per_at + .25))
    if pa > 0:
        c = ptext(c, 'JAN – JUN 2026', W / 2, 1030, pa, px=4, size=14, col=(250, 250, 250))
    c = scan(c, .14)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 5. macro glide + flipping calendar
def calendar(c, t, at, month='NOV', year='2025', day=28, x=830, y=560, a=1.):
    if a <= 0: return c
    w, h = 240, 270
    card = np.zeros((h, w, 4), np.float32); m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (0, 0), (w - 1, h - 1), 1., -1); card[..., 3] = m; card[..., :3] = .96
    card[:74, :, :3] = .06
    hd = pix(f'{month} {year}', 4, 14); hh_, hw = hd.shape[:2]
    card = put_rgba(card.copy(), hd, w / 2, 37) if False else card
    sh = card.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12) * .7
    c = put_rgba(c, sh, x + 10, y + 16, a); c = put_rgba(c, card, x, y, a)
    c = ptext(c, f'{month} {year}', x, y - h / 2 + 37, a, px=4, size=14, shadow=False)
    d = int(lerp(1, day, eo3(prog(t, at, at + .8))))
    flipk = (t * 22) % 1 if prog(t, at, at + .8) < 1 else 0
    c = ptext(c, str(d), x, y + 34 - 10 * flipk, a, px=9, size=14, col=(12, 12, 12), shadow=False)
    return c


def S_cal(t, dur=1.6, img='05_pikachuex_sar_M2a234_hd_k.jpg', path=(), at=.15, cal=('NOV', '2025', 28), foot=('', ''), stamp_at=1.0):
    c = S_photo(t, dur=dur, img=img, path=path, foot=('', ''), wobble=True)
    a = eo3(prog(t, at - .12, at + .1))
    c = calendar(c, t, at, *cal, a=a)
    if t >= stamp_at: c = ptext(c, 'RELEASED', 830, 760, eo3(prog(t, stamp_at, stamp_at + .15)), px=4, size=14)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 6. game box + bonus card
def S_box(t, dur=3.7, box='52b_box_detective_returns_JP.png', card='04_detective_098SVP_hires.png', pop_at=.6, tag_at=2.9, boxh=920,
          cardh=760, tags=('PRE-ORDER BONUS', 'NINTENDO SWITCH · JAPAN · 2023'), foot=('', '')):
    c = bg_studio(t) * .8
    # floating dust (parallax layers)
    def dust(seed, n, sp, sz, a):
        rng = np.random.default_rng(seed); m = np.zeros((H, W), np.float32)
        for _ in range(n):
            X = (rng.uniform(0, W) - t * sp) % W; Y = rng.uniform(200, 1500) + 20 * math.sin(t + rng.uniform(0, 6)); cv2.circle(m, (int(X), int(Y)), sz, 1., -1)
        return screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), sz) * a] * 3))
    c = dust(5, 40, 30, 3, .5)
    z = lerp(1.0, 1.08, ease(t / dur))
    bi = eo3(prog(t, 0, .45)); bx = lerp(1350, 640, bi); byaw = lerp(.75, .22, bi) - .05 * ease(t / dur)
    pc = eo3(prog(t, pop_at, pop_at + .55))
    cx_ = lerp(600, 320, pc); cy_ = lerp(880, 820, pc); cyaw = lerp(.22, -.18, pc)
    cs = lambda v, o: o + (v - o) * z
    c, _ = card3d(c, card, cs(cx_, 540), cs(cy_, 880), cardh * z, cyaw, .02, lerp(0, -.04, pc), thick=10, shadow=.6, sweep=lerp(-.3, 1.3, prog(t, pop_at + .4, pop_at + 1.4)))
    c, _ = card3d(c, box, cs(bx + 110 * pc, 540), cs(880, 880), boxh * z, byaw, .02, 0, thick=36, shadow=.75)
    c = dust(9, 18, 80, 5, .35)
    if pc > 0:
        up = prog(t, pop_at + .2, pop_at + 1.2)
        c = ptext(c, '+1 BONUS!', cs(300, 540), cs(lerp(430, 360, up), 880), eo3(prog(t, pop_at + .15, pop_at + .35)) * (1 - prog(t, pop_at + 1.3, pop_at + 1.6)), px=6, size=14)
        c = ptext(c, tags[0], W / 2, 1330, eo3(prog(t, pop_at + .5, pop_at + .75)), px=5, size=14)
    c = ptext(c, tags[1], W / 2, 1400, eo3(prog(t, tag_at, tag_at + .25)), px=3, size=14)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 7. I-spy
def S_ispy(t, dur=3.4, img='03_151ar_173_hd_k.jpg', sh=3420, cx=800, finds=(), wander=(), pull=2.6, foot=('', '')):
    """finds = [[t, sx, sy, name, lx, ly], ...] source px; wander = [[t, sx, sy], ...] loupe path before the finds."""
    cyw = lerp(1110, 1130, ease(t / dur))
    c, M = photo_frame(img, cx, cyw, lerp(sh, sh * .97, ease(t / dur)), .4 * math.sin(t * .8))
    im = CF._src(img)[0]; k = M[0, 0]
    dim = eo3(prog(t, .05, .4)) * (1 - eo3(prog(t, pull, pull + .4)))
    c = c * (1 - .5 * dim)
    keys = [list(w) for w in wander] + [kk for f in finds for kk in ([f[0], f[1], f[2]], [f[0] + .38, f[1], f[2]])]
    if keys:
        L = [[kk[0], [kk[1], kk[2]]] for kk in keys]
        sx, sy = CF._kf(t, L)
        la = dim
        x, y = mp(M, sx, sy)
        x = min(max(x, 250), 830); y = min(max(y, 420), 1300)
        c = _loupe(c, im, k, x, y, sx, sy, 210, 2.5, la)
    for j, f in enumerate(finds):
        if t >= f[0] + .05:
            a = eo3(prog(t, f[0] + .05, f[0] + .25)); x, y = mp(M, f[1], f[2])
            c = ring(c, M, f[1], f[2], 150, a * (1 - dim * .0))
            c = ptext(c, 'FOUND!', f[4], f[5], a * (1 - .3 * (math.sin(t * 20) > 0) * (t < f[0] + .6)), px=6, size=14)
            c = ptext(c, f[3], f[4], f[5] + 70, a, px=4, size=14)
    c = ptext(c, f'{sum(t >= f[0] + .05 for f in finds)} / {len(finds)} FOUND', W / 2, 330, dim * prog(t, .2, .4), px=4, size=14)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 8. most viewed (eyes)
def eye_icon(s=60):
    def mk():
        im = np.zeros((s, int(s * 1.6), 4), np.float32); m = np.zeros(im.shape[:2], np.float32)
        cv2.ellipse(m, (int(s * .8), s // 2), (int(s * .74), int(s * .38)), 0, 0, 360, 1., 5, cv2.LINE_AA)
        cv2.circle(m, (int(s * .8), s // 2), int(s * .2), 1., -1, cv2.LINE_AA)
        im[..., :3] = 1.; im[..., 3] = m; return im
    return cache(f'eye{s}', mk)


def S_views(t, dur=2.9, img='03_151ar_173.png', top_at=1.4, foot=('', '')):
    c = grid_floor(t, hz=1250, speed=.9, a=.35)
    rng = np.random.default_rng(7)
    for i in range(34):
        x0 = rng.uniform(80, 1000); sp = rng.uniform(260, 520); ph = rng.uniform(0, 1); s = rng.uniform(.5, 1.2)
        y = 1500 - ((t * sp + ph * 1500) % 1500); a = np.clip((1500 - abs(y - 860) * 1.6) / 1500, 0, 1) * .55
        c = put_rgba(c, eye_icon(), x0 + 20 * math.sin(t * 2 + i), y, a, s)
    c, _ = card3d(c, img, 540, 930, lerp(860, 920, ease(t / dur)), .32 * math.sin(t * .9 + 1.2), .03, 0, thick=12, shadow=.7,
                  sweep=lerp(-.3, 1.3, prog(t, .2, 1.4)), reflect=1400)
    a = eo3(prog(t, top_at, top_at + .25))
    if a > 0:
        band = np.exp(-((gy - 330) / 110) ** 2)[..., None]; c = c * (1 - .6 * band * a)
        c = ptext(c, '#1 MOST-VIEWED', W / 2, 300, a, px=7, size=14, scale=lerp(1.4, 1, a))
        c = ptext(c, 'PIKACHU ON KARD AVENUE', W / 2, 390, a, px=4, size=14)
    c = scan(c, .08)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 9. card + two covers behind
def S_boxes(t, dur=2.6, img='02_sv_001SVP.png', a='50_box_scarlet.png', b='51_box_violet.png', at=(.15, .35), tag_at=1.1,
            tag='PRE-ORDER BONUS · 2022', foot=('', '')):
    c = bg_arena(t) * .8
    p = ease(t / dur)
    for j, (bx, side) in enumerate(((a, -1), (b, 1))):
        e = eo3(prog(t, at[j], at[j] + .5))
        x = lerp(540 + side * 900, 540 + side * 290, e); yw = side * lerp(.9, .42, e)
        c, _ = card3d(c, bx, x - side * 15 * p, 820, 900, yw, .03, 0, thick=30, shadow=.7, alpha=e)
    c, _ = card3d(c, img, 540, 880, lerp(960, 1020, p), lerp(.18, -.08, p), .03, 0, thick=12, shadow=.75, sweep=lerp(-.3, 1.3, prog(t, .3, 1.5)))
    c = ptext(c, tag, W / 2, 1460, eo3(prog(t, tag_at, tag_at + .25)), px=5, size=14)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 10. BOSS STAGE warning
def S_boss(t, dur=1.9, img='01_mcd_020MP.png', foot=('', '')):
    c = grid_floor(t, hz=1100, speed=3.0, a=.4)
    pulse = .5 + .5 * math.sin(t * 16)
    c = c + np.array(RED, np.float32) * (.10 + .12 * pulse) * np.clip(1 - np.exp(-(((gx - W / 2) / 700) ** 2 + ((gy - 900) / 1100) ** 2)), 0, 1)[..., None]
    c = hazard(c, 250, 330, t); c = hazard(c, 1490, 1570, -t)
    im = rgba(img, 760).copy(); im[..., :3] *= .03
    sh = 6 + 14 * prog(t, 0, dur)
    c, fr = card3d(c, None, 540 + sh * math.sin(t * 70), 1040 + sh * .5 * math.cos(t * 55), 760, .05 * math.sin(t * 3), .02, 0, img=im, thick=10, shadow=.8,
                   glow=(.45, .06, .06))
    c = ptext(c, '?', 540, 1040, .9, px=16, size=14)
    blink = 1. if (t * 4) % 1 < .62 else .15
    c = ptext(c, 'WARNING!', W / 2, 470, blink, px=11, size=14, col=(235, 40, 45))
    c = ptext(c, 'BOSS STAGE', W / 2, 600, eo3(prog(t, .15, .3)), px=7, size=14)
    c = rgb_split(c, int(8 * pulse))
    c = scan(c, .2)
    c = grain(vignette(c, .65), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- graded slab sprite (generic holder, no grader logo)
def slab(img, h=520):
    def mk():
        w = int(h * .6); im = np.zeros((h, w, 4), np.float32)
        m = np.zeros((h, w), np.float32); cv2.rectangle(m, (0, 0), (w - 1, h - 1), 1., -1)
        im[..., :3] = .78; im[..., 3] = m * .55
        inner = np.zeros((h, w), np.float32); cv2.rectangle(inner, (10, 10), (w - 11, h - 11), 1., 3); im[..., :3] += inner[..., None] * .2; im[..., 3] = np.maximum(im[..., 3], inner * .9)
        lab = int(h * .17); im[14:14 + lab, 14:w - 14, :3] = .96; im[14:14 + lab, 14:w - 14, 3] = 1.
        tx = pix('GEM MINT 10', max(1, h // 260), 14, (20, 20, 20)); im = put4(im, tx, w / 2, 14 + lab / 2)
        ch = int(h * .7); cd = rgba(img, ch); im = put4(im, cd, w / 2, 14 + lab + 16 + ch / 2)
        return im
    return cache(f'slab_{img}_{h}', mk)


def S_slabs(t, dur=3.0, img='01_mcd_020MP.png', n=70, count=(.2, 2.4), num=300295, foot=('', ''), sub='GRADED AT PSA · MAY 2026'):
    c = bg_studio(t) * .7
    rng = np.random.default_rng(12); sl = slab(img, 300)
    cols = 9; land = []
    for i in range(n):
        col = i % cols; row = i // cols
        x = 70 + col * 118 + rng.uniform(-14, 14) + (row % 2) * 40; y = 1330 - row * 105 + rng.uniform(-10, 10)
        t0 = .05 + i * (count[1] - .4) / n + rng.uniform(-.05, .05); rot = rng.uniform(-14, 14)
        land.append((x, y, t0, rot, rng.uniform(.82, 1.0)))
    for x, y, t0, rot, s in sorted(land, key=lambda q: -q[1]):
        if t < t0: continue
        f = prog(t, t0, t0 + .35); yy = lerp(-200, y, f * f); r = rot * (1 + (1 - f) * 2)
        M = cv2.getRotationMatrix2D((sl.shape[1] / 2, sl.shape[0] / 2), r, s)
        im = cv2.warpAffine(sl, M, (sl.shape[1], sl.shape[0]), flags=cv2.INTER_LINEAR)
        c = put_rgba(c, im, x, yy, .85)
    c = c * (1 - .35 * np.exp(-(((gx - 540) / 600) ** 2 + ((gy - 950) / 700) ** 2))[..., None] * 0)
    c, _ = card3d(c, img, 540, 980, lerp(820, 880, ease(t / dur)), .2 * math.sin(t * .9), .03, 0, thick=12, shadow=.85, sweep=lerp(-.3, 1.3, prog(t, .2, 1.4)), glow=(.25, .2, .05))
    e = eo3(prog(t, count[0], count[1])); vis = prog(t, count[0] - .1, count[0] + .05)
    if vis > 0:
        band = np.exp(-((gy - 360) / 150) ** 2)[..., None]; c = c * (1 - .65 * band * vis)
        v = int(num * e); txt = fmt(v) + ('+' if e >= 1 else '')
        c = ptext(c, txt if e < 1 else '300.000+', W / 2, 330, vis, px=10, size=14)
        c = ptext(c, sub, W / 2, 440, eo3(prog(t, count[0] + .3, count[0] + .6)), px=4, size=14)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 11. towers
def S_towers(t, dur=2.6, cols=(), unit=10000, top_at=1.6, step=21, foot=('', '')):
    """cols = [[img, count, label], ...] one slab per `unit` graded."""
    c = grid_floor(t, hz=1500, speed=.5, a=.3)
    n = len(cols); xs = [540 + (i - (n - 1) / 2) * 230 for i in range(n)]
    # camera: start high on the tallest tower, glide down/out to the whole chart
    q = eio(prog(t, 0, dur)); zoom = lerp(1.14, 1., q); oy = 0
    layer = np.zeros((H, W, 4), np.float32)
    for i, (img, cnt, lab) in enumerate(cols):
        k = int(round(cnt / unit)); sl = slab(img, 150); grow = eo3(prog(t, .05 + i * .1, .9 + i * .1))
        for j in range(int(k * grow)):
            y = 1290 - j * step
            layer = put4(layer, sl, xs[i] + (j % 2) * 6 - 3, y, 1.)
        layer = put4(layer, rgba(img, 170), xs[i], 1450, 1.)
        tv = int(cnt * grow)
        tx = pix(fmt(tv), 3, 14); layer = put4(layer, tx, xs[i], 1290 - int(k * grow) * step - 110, 1.)
    M = np.float32([[zoom, 0, (1 - zoom) * 540], [0, zoom, (1 - zoom) * 900 - oy * zoom * 0 + oy]])
    lw = cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_LINEAR)
    c = over(c, lw[..., :3], lw[..., 3:4])
    a = eo3(prog(t, top_at, top_at + .25))
    c = ptext(c, 'NO OTHER PIKACHU', W / 2, 300, a, px=6, size=14)
    c = ptext(c, 'IS GRADED MORE', W / 2, 390, a, px=6, size=14)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 12. not from a booster pack
def pack_sprite(h=560):
    def mk():
        w = int(h * .56); im = np.zeros((h, w, 4), np.float32); m = np.zeros((h, w), np.float32)
        cv2.rectangle(m, (0, int(h * .05)), (w - 1, int(h * .95)), 1., -1)
        for x in range(0, w, 14):
            cv2.line(m, (x, 0), (x + 7, int(h * .05)), 1., 7); cv2.line(m, (x, h - 1), (x + 7, int(h * .95)), 1., 7)
        im[..., 3] = m
        u = np.linspace(0, 1, w)[None, :]; v = np.linspace(0, 1, h)[:, None]
        foil = .62 + .22 * np.sin((u * 1.2 + v * .8) * 5) + .08 * np.sin((u - v) * 9)
        im[..., :3] = np.clip(foil, 0, 1)[..., None] * np.array([.82, .83, .86])
        band = np.zeros((h, w), np.float32); cv2.rectangle(band, (0, int(h * .12)), (w, int(h * .14)), 1., -1); cv2.rectangle(band, (0, int(h * .86)), (w, int(h * .88)), 1., -1)
        im[..., :3] = im[..., :3] * (1 - band[..., None] * .5)
        return im
    return cache(f'pack{h}', mk)


def S_nopack(t, dur=2.9, cards=('01_mcd_020MP.png', '02_sv_001SVP.png', '04_detective_098SVP_hires.png'), n_at=.6, x_at=2.1, foot=('', '')):
    c = np.roll(cache('pk_ink2', lambda: bg_ink(2.0, (.28, .28, .28), seed=44) * .75), int(-20 * t), 0)
    c = ptext(c, '3 / 5', W / 2, 330, eo3(prog(t, n_at, n_at + .2)), px=12, size=14, scale=lerp(1.6, 1, eo3(prog(t, n_at, n_at + .25))))
    for i, im in enumerate(cards):
        e = eo3(prog(t, .2 + i * .14, .6 + i * .14)); x = 540 + (i - 1) * 320
        c, _ = card3d(c, im, x, lerp(1000, 720, e), 420, (i - 1) * -.18 + .06 * math.sin(t + i), .03, 0, thick=8, shadow=.7, alpha=e)
    pe = eo3(prog(t, .5, .9))
    c, fr = card3d(c, None, 540, 1250, 280, .1 * math.sin(t * .8), .05, 0, img=pack_sprite(300), thick=0, shadow=.7, alpha=pe)
    c = ptext(c, 'BOOSTER PACK', 540, 1425, pe * .85, px=3, size=14)
    xa = eo3(prog(t, x_at, x_at + .12))
    if xa > 0:
        m = np.zeros((H, W), np.float32); r = 150 * lerp(1.4, 1, xa)
        cv2.line(m, (int(540 - r), int(1250 - r)), (int(540 + r), int(1250 + r)), 1., 30); cv2.line(m, (int(540 + r), int(1250 - r)), (int(540 - r), int(1250 + r)), 1., 30)
        c = c * (1 - m[..., None] * xa) + m[..., None] * np.array(RED, np.float32) * xa
        c = ptext(c, 'NOT FROM A BOOSTER PACK', W / 2, 1015, xa, px=4, size=14)
        if t < x_at + .45: c = np.roll(c, int(14 * (1 - prog(t, x_at, x_at + .45)) * math.sin(t * 90)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 13. 2D platformer
HERO = ["....XXXXX...", "...XXXXXXXX.", "...XXOOO....", "..XOOOOXOO..", "..XOOOOOOO..", "...OOOOOO...", "..XXXXXXXX..", ".XXXXXXXXXX.",
        ".OOXXXXXXOO.", ".OO.XXXX.OO.", "....XXXX....", "...XX..XX...", "..XX....XX..", "..XXX..XXX.."]
HERO2 = HERO[:11] + ["...XX.XX....", "....XXXX....", "....XXX....."]


def hero_sprite(fr, px=8):
    def mk():
        rows = HERO if fr == 0 else HERO2; hh, ww = len(rows), len(rows[0])
        im = np.zeros((hh, ww, 4), np.float32)
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch == 'X': im[y, x] = (.95, .95, .95, 1)
                elif ch == 'O': im[y, x] = (.55, .55, .57, 1)
        return cv2.resize(im, None, fx=px, fy=px, interpolation=cv2.INTER_NEAREST)
    return cache(f'hero{fr}_{px}', mk)


def qblock(px=8, used=False):
    def mk():
        s = 14 * px; im = np.zeros((s, s, 4), np.float32); im[..., 3] = 1; im[..., :3] = .22 if used else .85
        im[:px, :, :3] = .97; im[:, :px, :3] = .97; im[-px:, :, :3] = .1; im[:, -px:, :3] = .1
        if not used:
            q = pix('?', px - 1, 14, (20, 20, 20)); im = put4(im, q, s / 2, s / 2)
        return im
    return cache(f'qb{px}{used}', mk)


def burger_box(h=230):
    def mk():
        w = int(h * 1.15); im = np.zeros((h, w, 4), np.float32); m = np.zeros((h, w), np.float32)
        cv2.rectangle(m, (0, int(h * .3)), (w - 1, h - 1), 1., -1)
        cv2.fillPoly(m, [np.int32([[8, int(h * .3)], [w // 2 - 20, 0], [w // 2 + 20, 0], [w - 8, int(h * .3)]])], 1.)
        im[..., 3] = m; im[..., :3] = .93
        ln = np.zeros((h, w), np.float32)
        cv2.ellipse(ln, (w // 2, int(h * .62)), (int(w * .26), int(h * .1)), 0, 180, 360, 1., 6)
        cv2.line(ln, (int(w * .24), int(h * .66)), (int(w * .76), int(h * .66)), 1., 6)
        cv2.line(ln, (int(w * .25), int(h * .74)), (int(w * .75), int(h * .74)), 1., 10)
        cv2.ellipse(ln, (w // 2, int(h * .8)), (int(w * .26), int(h * .06)), 0, 0, 180, 1., 6)
        im[..., :3] = im[..., :3] * (1 - ln[..., None] * .85)
        return im
    return cache(f'burger{h}', mk)


def S_platform(t, dur=4.35, hits=(.45, 1.1, 2.92), wob=(1.76, 2.7), items=(), hx=((0, 120), (.45, 250), (1.1, 540), (2.0, 740), (2.92, 830), (4.35, 990)),
               labels=('SWITCH BONUS', 'SWITCH BONUS', 'HAPPY SET'), foot=('', '')):
    c = np.full((H, W, 3), .02, np.float32)
    st = pixel_stars(t, 5, 70); c = screen(c, np.dstack([st] * 3), .6)
    # far pixel hills (parallax)
    hills = cache('hills', lambda: (lambda m: m)(np.zeros((H, W * 2), np.float32)))
    if not hills.any():
        for x in range(0, W * 2, 8):
            y = int(1060 + 90 * math.sin(x / 140) + 50 * math.sin(x / 57)) // 8 * 8; hills[y:1300, x:x + 8] = 1
    sx = int(t * 40) % W; hl = hills[:, sx:sx + W]
    c = c * (1 - hl[..., None] * .9) + hl[..., None] * .07
    # ground tiles
    gt = (gy >= 1300).astype(np.float32); tile = ((((gx // 64) + (gy // 64)) % 2) * .05 + .16)
    edge = ((gy.astype(np.int32) % 64) < 6) | ((gx.astype(np.int32) % 64) < 6)
    c = c * (1 - gt[..., None]) + (tile + edge * .1)[..., None] * gt[..., None]
    bxs = [k[1] for k in hx if any(abs(k[0] - h_) < 1e-6 for h_ in hits)]
    # items pop out of blocks
    for i, (bt, bxp) in enumerate(zip(hits, bxs)):
        e = eo3(prog(t, bt + .03, bt + .45))
        if e > 0:
            it = items[i]
            yb = lerp(900, 600, e)
            if it[0] == 'burger': c = put_rgba(c, burger_box(190), bxp - 58, yb + 50, 1.)
            else: c, _ = card3d(c, it[0], bxp - 58, yb + 25, 240, .18, 0, 0, thick=10, shadow=.5)
            c, _ = card3d(c, it[1], bxp + 52, yb - 5, 300, -.12 + .05 * math.sin(t * 2 + i), 0, 0, thick=6, shadow=.5, sweep=lerp(-.3, 1.3, prog(t, bt + .3, bt + 1.2)))
            c = ptext(c, labels[i], bxp, 410, eo3(prog(t, bt + .3, bt + .5)), px=2, size=14)
            if t < bt + .5: c = ptext(c, '+1', bxp, lerp(860, 560, prog(t, bt, bt + .5)), 1 - prog(t, bt + .3, bt + .5), px=6, size=14)
    # blocks
    for i, (bt, bxp) in enumerate(zip(hits, bxs)):
        used = t >= bt; bump = 18 * math.sin(math.pi * prog(t, bt, bt + .18)) if bt <= t <= bt + .18 else 0
        wv = 0
        if i == 2 and wob[0] <= t <= wob[1]: wv = 6 * math.sin(t * 40)
        c = put_rgba(c, qblock(11, used), bxp + wv, 1000 - bump, 1.)
    nh = sum(t >= bt for bt in hits)
    c = ptext(c, f'BONUS ITEMS  {nh}/3', W / 2, 290, 1., px=5, size=14)
    # hero
    X = float(np.interp(t, [k[0] for k in hx], [k[1] for k in hx]))
    jump = 0.
    for bt in hits:
        if bt - .3 <= t <= bt + .3: jump = max(jump, math.sin(math.pi * prog(t, bt - .3, bt + .3)) * 150)
    moving = any(abs(np.interp(t + .05, [k[0] for k in hx], [k[1] for k in hx]) - X) > 1 for _ in [0])
    fr = (int(t * 10) % 2) if (moving and jump == 0) else 1
    c = put_rgba(c, hero_sprite(fr, 11), X, 1300 - 77 - jump, 1.)
    c = scan(c, .1)
    c = grain(vignette(c, .45), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 14. SELECT YOUR PIKACHU
def S_select(t, dur=2.05, cards=(), hops=(), foot=('', '')):
    c = grid_floor(t, hz=1560, speed=.4, a=.25)
    c = ptext(c, 'SELECT YOUR PIKACHU', W / 2, 330, eo3(prog(t, 0, .2)), px=5, size=14)
    cw, ch = 220, 300; cols = 4; ox = 540 - (cols - 1) * cw * 1.05 / 2; oy = 560
    z = lerp(1., 1.06, ease(t / dur))
    pos = []; selbox = None
    for i, im in enumerate(cards):
        r, cc = divmod(i, cols); x = ox + cc * cw * 1.05; y = oy + r * ch * 1.06
        x = 540 + (x - 540) * z; y = 900 + (y - 900) * z; pos.append((x, y))
        e = eo3(prog(t, .02 * i, .25 + .02 * i))
        sel = 0
        cur = None
        for ht, idx in hops:
            if t >= ht: cur = idx
        if cur == i: sel = 1
        c, fr_ = card3d(c, im, x, y + 30 * (1 - e), ch * z * (1.08 if sel else 1), 0. if sel else .05 * math.sin(t + i), 0. if sel else .02, 0, thick=0 if sel else 6, shadow=.5, alpha=e * (1 if sel or cur is None else .75))
        if sel: selbox = fr_
    cur = None; last = 0
    for ht, idx in hops:
        if t >= ht: cur = idx; last = ht
    if cur is not None and selbox is not None:
        bl = 1 if (t - last) < .2 or (t * 6) % 1 < .7 else .3
        m = np.zeros((H, W), np.float32); x0, y0 = selbox.min(0); x1, y1 = selbox.max(0)
        cv2.rectangle(m, (int(x0 - 10), int(y0 - 10)), (int(x1 + 10), int(y1 + 10)), 1., 9)
        c = c * (1 - m[..., None] * bl) + m[..., None] * bl
        c = ptext(c, '▶', x - w2 - 40, y, bl, px=5, size=14) if False else c
    c = scan(c, .1)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


def S_zoomsel(t, dur=2.6, img='30_batik_154SVP_hd_k.jpg', path=(), sel_at=.05, lab_at=1.4, lab=('500+ PIKACHU CARDS', 'ON KARD AVENUE'), foot=('', '')):
    c = S_photo(t, dur=dur, img=img, path=path, foot=('', ''), wobble=True)
    a = eo3(prog(t, sel_at, sel_at + .15)) * (1 - prog(t, sel_at + .7, sel_at + .9))
    c = ptext(c, 'SELECT!', W / 2, 420, a, px=9, size=14)
    b = eo3(prog(t, lab_at, lab_at + .25))
    if b > 0:
        band = np.exp(-((gy - 380) / 130) ** 2)[..., None]; c = c * (1 - .6 * band * b)
        c = ptext(c, lab[0], W / 2, 340, b, px=5, size=14); c = ptext(c, lab[1], W / 2, 425, b, px=5, size=14)
    return footer(c, foot[0], foot[1])


def S_photo2(t, foot=('', ''), tag=None, **k):
    c = S_photo(t, foot=('', ''), **k)
    if tag: c = ptext(c, tag[0], W / 2, tag[2], eo3(prog(t, tag[1], tag[1] + .2)), px=5, size=14)
    return footer(c, foot[0], foot[1])


SC.update({'cardhit': S_cardhit, 'hook': S_hook, 'map': S_map, 'stage': S_stage, 'hero': S_hero, 'score': S_score, 'cal': S_cal, 'box': S_box, 'ispy': S_ispy,
           'views': S_views, 'boxes': S_boxes, 'boss': S_boss, 'slabs': S_slabs, 'towers': S_towers, 'nopack': S_nopack,
           'platform': S_platform, 'select': S_select, 'zoomsel': S_zoomsel, 'photo2': S_photo2})

# ---------------------------------------------------------------- 1b. hook v2: CRT power-on, inventory scroll, falling slots
INV = ('31_greyfelthat_085.png', '32_crownzenith_160.png', '33_gg30.png', '34_chr_073_071.png', '35_vmax_046_184.png', '36_pikachuex_238_191.png',
       '37_cherryblossom_211SMP.png', '38_nagaba_208SP.png', '39_pikachuv_TG16.png', '40_pikazekrom_100_095.png', '41_wcs23_001_030.png', '42_promo_133MP.png',
       '43_30th_167_130.png', '30_batik_154SVP.png', 'batik_1.png', 'batik_3.png', 'batik_4.png', 'batik_2.png')


def _inv_strip():
    def mk():
        cw, ch, gap = 300, 418, 34; rows = (len(INV) + 2) // 3
        hh = rows * (ch + gap) + gap; im = np.zeros((hh, W, 4), np.float32); P = []
        for i, n in enumerate(INV):
            r, k = divmod(i, 3); x = 540 + (k - 1) * (cw + gap); y = gap + r * (ch + gap) + ch / 2
            cd = rgba(n, ch); im = put4(im, cd, x, y)
            ys, xs = np.where(cd[..., 3] > .5); P.append((x - cd.shape[1] / 2 + xs.min(), y - ch / 2 + ys.min(), x - cd.shape[1] / 2 + xs.max(), y - ch / 2 + ys.max(), k))
        return im, ch + gap, ch, P
    return cache('invstrip', mk)


def crt_on(c, t, t0=0.):
    """Old-TV power-on: dark static, a bright dot, a white line with bloom snaps open, the picture blows in overexposed,
    rolls and flickers while heavy static fades out."""
    u = t - t0
    if u > .95: return c
    rng = np.random.default_rng(int(u * 1000) + 7)
    nz = cv2.resize(rng.random((H // 3, W // 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    if u < .07:   # dark screen with faint static, a dot warming up
        d = np.exp(-(((gx - 540) / 40) ** 2 + ((gy - 880) / 30) ** 2)) * eo3(u / .07)
        out = np.dstack([nz * .06] * 3) + d[..., None] * 1.2
        return np.clip(out, 0, 1)
    if u < .15:   # horizontal line snaps across, with bloom
        p = eo3((u - .07) / .08); wid = W * p
        m = (np.abs(gx - 540) < wid / 2) * np.exp(-((gy - 880) / 5) ** 2)
        bloom = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 28) * 2.2
        out = np.dstack([nz * .05] * 3) + (m * 1.4 + bloom)[..., None]
        return np.clip(out, 0, 1)
    # vertical open: picture blows in overexposed, then settles
    p = eo3(prog(u, .15, .30)); hgt = max(6, H * p)
    m = (np.abs(gy - 880) < hgt / 2).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 6)
    over_ = (1 - eo3(prog(u, .17, .60))) * 1.1            # overexposure flash
    roll = int(140 * (1 - prog(u, .2, .7)) * math.sin(u * 37)) if u < .7 else 0
    if roll: c = np.roll(c, roll, 0)
    flick = 1 + .18 * math.sin(u * 90) * (1 - prog(u, .3, .9))
    st = (1 - eo3(prog(u, .2, .95))) * .55                 # static fading out
    c = c * flick * (1 - st) + nz[..., None] * st + over_
    band = np.exp(-(((gy - (880 + 900 * math.sin(u * 7))) / 40) ** 2))[..., None] * .25 * (1 - prog(u, .3, .9))
    c = c + band
    c = rgb_split(np.clip(c, 0, 1.2), int(10 * (1 - prog(u, .2, .7))))
    return np.clip(c * m[..., None], 0, 1)


def S_hook2(t, dur=3.3, q_at=1.6, foot=('YOUR BINDER', 'HOW MANY PIKACHU MADE THE TOP 5?')):
    strip, step, ch, CP = _inv_strip(); sh_ = strip.shape[0]
    c = np.full((H, W, 3), .02, np.float32)
    # inventory scrolls fast, eases to a stop on the glitch
    sp = 1500 * (1 - eo3(prog(t, q_at - .5, q_at + .1))) + 60
    off = (t * 1500 - 1500 * max(0, t - (q_at - .5)) + 60 * max(0, t - (q_at - .5))) if False else None
    pos = 0.; tt = 0.; dt = 1 / 60
    while tt < t: pos += (1500 * (1 - eo3(prog(tt, q_at - .55, q_at + .05))) + 50) * dt; tt += dt
    y0 = 420 - (pos % sh_)
    for k in range(2):
        c = put_rgba(c, strip, W / 2, y0 + sh_ / 2 + k * sh_ - 0, 1.)
    # menu chrome: title bar + cursor hopping row to row
    top = np.zeros((H, W), np.float32); top[:400] = 1; top[1450:] = 1
    c = c * (1 - .85 * cv2.GaussianBlur(top, (0, 0), 30)[..., None])
    c = ptext(c, 'YOUR BINDER', W / 2, 320, eo3(prog(t, .25, .45)), px=6, size=14)
    cur = int(t * 7) % 3
    if t < q_at:   # cursor locks onto the real card nearest the middle of its column and rides with it
        best = None
        for kk in range(2):
            for (x0, y0_, x1, y1, col) in CP:
                if col != cur: continue
                yy0 = y0_ + y0 + kk * sh_; yy1 = y1 + y0 + kk * sh_; d = abs((yy0 + yy1) / 2 - 860)
                if best is None or d < best[0]: best = (d, x0, yy0, x1, yy1)
        if best:
            _, x0, yy0, x1, yy1 = best; m = np.zeros((H, W), np.float32)
            cv2.rectangle(m, (int(x0 - 9), int(yy0 - 9)), (int(x1 + 9), int(yy1 + 9)), 1., 8)
            c = c * (1 - m[..., None]) + m[..., None] * .97
    # camera: slow push into the screen with a little roll
    z = lerp(1.0, 1.12, eio(prog(t, 0, dur))); rot = lerp(-1.2, .6, eio(prog(t, 0, dur)))
    M = cv2.getRotationMatrix2D((540, 880), rot, z); c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_CONSTANT)
    # HUD: glitch, TOP 5 ?, five slots fall like blocks
    a = eo3(prog(t, q_at, q_at + .25))
    if a > 0:
        c = c * (1 - .6 * a)
        g = 1 - prog(t, q_at, q_at + .25); c = rgb_split(c, int(18 * g))
        if g > .3: c = np.roll(c, int(30 * g * math.sin(t * 80)), 0)
        c = ptext(c, 'TOP 5 ?', W / 2, 600, a, px=13, size=14, scale=lerp(1.5, 1, eo3(prog(t, q_at, q_at + .3))))
        for k in range(5):
            t0 = q_at + .15 + k * .1; f = prog(t, t0, t0 + .22)
            if f <= 0: continue
            x = 540 + (k - 2) * 190; y = lerp(-150, 980, f * f) + (10 * math.sin(math.pi * prog(t, t0 + .22, t0 + .36)) if t > t0 + .22 else 0)
            box = np.zeros((H, W), np.float32); cv2.rectangle(box, (int(x - 74), int(y - 104)), (int(x + 74), int(y + 104)), 1., 8)
            fillb = np.zeros((H, W), np.float32); cv2.rectangle(fillb, (int(x - 70), int(y - 100)), (int(x + 70), int(y + 100)), 1., -1)
            c = c * (1 - fillb[..., None] * .55)
            c = c * (1 - box[..., None]) + box[..., None] * .95
            blink = .55 + .45 * (math.sin(t * 18 + k) > -.2) if f >= 1 else 1.
            c = ptext(c, '?', x, y - 6, blink, px=10, size=14)
            if f >= 1: c = ptext(c, str(5 - k), x, y + 150, .8, px=5, size=14)
    c = crt_on(c, t)
    c = scan(c, .2)
    cr = np.clip(((gx - 540) / 620) ** 4 + ((gy - 900) / 1050) ** 4, 0, 1)[..., None]
    c = c * (1 - .85 * cr)
    c = grain(c, t)
    return footer(c, foot[0], foot[1])


SC.update({'hook2': S_hook2})

# ---------------------------------------------------------------- trial hook: OPEN BINDER? -> silhouettes -> WANTED
TOP5 = ('05_pikachuex_sar_M2a234.png', '04_detective_098SVP_hires.png', '03_151ar_173.png', '02_sv_001SVP.png', '01_mcd_020MP.png')


def tri(c, x, y, s, a=1.):
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.int32([[x - s * .5, y - s * .6], [x - s * .5, y + s * .6], [x + s * .55, y]])], 1., cv2.LINE_AA)
    return c * (1 - m[..., None] * a) + m[..., None] * a


def S_tprompt(t, dur=1.64, click=1.1, foot=('YOUR BINDER', 'OPEN IT NOW')):
    c = grid_floor(t, hz=1250, speed=1.4, a=.4)
    c = screen(c, blur_bg('31_greyfelthat_085.png', 2200, 38, .25, dx=-30 * t))
    a = eback(prog(t, .05, .3)); z = lerp(.6, 1, a) * lerp(1, 1.04, prog(t, .3, dur))
    bw_, bh_ = 900 * z, 420 * z; x0, y0 = 540 - bw_ / 2, 880 - bh_ / 2
    box = np.zeros((H, W), np.float32); cv2.rectangle(box, (int(x0), int(y0)), (int(x0 + bw_), int(y0 + bh_)), 1., -1)
    edge = np.zeros((H, W), np.float32); cv2.rectangle(edge, (int(x0), int(y0)), (int(x0 + bw_), int(y0 + bh_)), 1., max(2, int(10 * z)))
    cv2.rectangle(edge, (int(x0 + 18 * z), int(y0 + 18 * z)), (int(x0 + bw_ - 18 * z), int(y0 + bh_ - 18 * z)), 1., max(1, int(4 * z)))
    al = min(1, a * 1.2)
    c = c * (1 - box[..., None] * .9 * al); c = c * (1 - edge[..., None] * al) + edge[..., None] * al * .96
    c = ptext(c, 'OPEN YOUR BINDER?', 540, 880 - 70 * z, al, px=4, size=14, scale=z)
    yes_x, no_x, oy = 540 - 160 * z, 540 + 190 * z, 880 + 80 * z
    clicked = t >= click
    if clicked and t < click + .3:
        hl = np.zeros((H, W), np.float32); cv2.rectangle(hl, (int(yes_x - 100 * z), int(oy - 44 * z)), (int(yes_x + 110 * z), int(oy + 44 * z)), 1., -1)
        fl = 1 if int((t - click) * 20) % 2 == 0 else 0; c = c * (1 - hl[..., None] * al) + hl[..., None] * al * fl
        col = (12, 12, 12) if fl else (250, 250, 250)
    else: col = (250, 250, 250)
    c = ptext(c, 'YES', yes_x + 30 * z, oy, al, px=5, size=14, col=col, shadow=False, scale=z)
    c = ptext(c, 'NO', no_x, oy, al * (1 - .6 * clicked), px=5, size=14, shadow=False, scale=z)
    bl = 1 if (t * 5) % 1 < .65 or clicked else 0
    if not clicked or t < click + .3: c = tri(c, yes_x - 70 * z, oy, 34 * z, al * bl)
    if t > click + .25:
        zz = lerp(1, 3.0, eo3(prog(t, click + .25, dur + .05))); M = cv2.getRotationMatrix2D((yes_x, oy), 0, zz)
        c = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR)
    c = scan(c, .16)
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


def _fan(c, t, sil=1., glint=None, flip_at=None, q=True, push=1.):
    qs = []
    for i, img in enumerate(TOP5):
        k = i - 2; x = 540 + k * 205 * push; y = 900 + k * k * 18; rot = math.radians(k * 6); hh = 340 * push
        yw = 0.
        if flip_at is not None:
            f = eo3(prog(t, flip_at + i * .26, flip_at + i * .26 + .35))
            if f <= 0: continue
            yw = lerp(1.15, 0., f); y += 60 * (1 - f)
        im = cache(f'sil2_{img}', lambda img=img: (lambda a: np.dstack([cv2.GaussianBlur(bw(a)[..., :3], (0, 0), 9) * .16, a[..., 3:]]))(rgba(img, 700)))
        c, _ = card3d(c, None, x, y, hh, yw, 0., rot, img=im, thick=8, shadow=.8, glow=(.3, .3, .33))
        g = 0. if glint is None else math.exp(-((t - (glint + i * .13)) / .11) ** 2) * .75
        if g > .02:
            c, _ = card3d(c, img, x, y, hh, yw, 0., rot, thick=0, shadow=0, alpha=g)
        if q and yw < .4: qs.append((x, y, .95 * (1 - g)))
    for x, y, qa in qs: c = ptext(c, '?', x, y - 10, qa, px=9, size=14)
    return c


def S_tsil(t, dur=2.94, flip_at=.2, glint=1.75, foot=('TOP 5 PIKACHU', 'DO YOU HAVE ONE?')):
    c = np.full((H, W, 3), .02, np.float32)
    sp = np.exp(-(((gx - 540) / 520) ** 2 + ((gy - 860) / 640) ** 2))[..., None] * .22
    rays = np.clip(np.cos(np.arctan2(gy + 300, gx - 540) * 14 + t * .4) ** 10, 0, 1) * np.clip(1 - gy / 1500, 0, 1)
    c = c + sp + np.dstack([rays * .07] * 3)
    c = _fan(c, t, flip_at=flip_at, glint=glint, push=lerp(1., 1.06, ease(t / dur)))
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


def reticle(c, x, y, r, a, rot=0.):
    if a <= 0: return c
    m = np.zeros((H, W), np.float32); cv2.circle(m, (int(x), int(y)), int(r), 1., 6, cv2.LINE_AA)
    for k in range(4):
        ang = rot + k * math.pi / 2; x1, y1 = x + math.cos(ang) * r * .55, y + math.sin(ang) * r * .55; x2, y2 = x + math.cos(ang) * r * 1.25, y + math.sin(ang) * r * 1.25
        cv2.line(m, (int(x1), int(y1)), (int(x2), int(y2)), 1., 6, cv2.LINE_AA)
    cv2.circle(m, (int(x), int(y)), 6, 1., -1, cv2.LINE_AA)
    col = np.array(RED, np.float32)
    g = cv2.GaussianBlur(m, (0, 0), 10) * .6
    c = screen(c, g[..., None] * col * a)
    return c * (1 - m[..., None] * a) + m[..., None] * col * a


def S_twanted(t, dur=2.77, lock=(.2, .18), stamp=1.55, foot=('MOST WANTED', 'THE 5 PIKACHU COLLECTORS ARE HUNTING')):
    c = grid_floor(t, hz=1250, speed=2.4, a=.32)
    pulse = .5 + .5 * math.sin(t * 9)
    c = c + np.array(RED, np.float32) * (.05 + .05 * pulse) * np.clip(((gx - 540) / 600) ** 2 + ((gy - 900) / 900) ** 2, 0, 1)[..., None]
    z = lerp(1.0, 1.1, eio(prog(t, 0, dur)))
    c = _fan(c, t, glint=None, push=z)
    for i in range(5):
        k = i - 2; x = 540 + k * 205 * z; y = 900 + k * k * 18 - 10
        f = eo3(prog(t, lock[0] + i * lock[1], lock[0] + i * lock[1] + .22))
        c = reticle(c, x, y, lerp(240, 110, f) * z, f, lerp(1.2, 0, f) + (t * .6 if f >= 1 else 0))
    sa = eo3(prog(t, stamp, stamp + .12))
    if sa > 0:
        sc_ = lerp(1.8, 1., eback(prog(t, stamp, stamp + .2)))
        c = ptext(c, 'WANTED!', 540, 470, sa, px=15, size=14, col=(235, 40, 45), scale=sc_)
        c = ptext(c, 'BY COLLECTORS', 540, 600, eo3(prog(t, stamp + .15, stamp + .35)), px=5, size=14)
        c = mhit(c, t, stamp)
        rng = np.random.default_rng(5)
        for j in range(6):
            ft = stamp + .1 + j * .12; fa = math.exp(-((t - ft) / .05) ** 2)
            if fa > .03:
                fx, fy = rng.uniform(120, 960), rng.uniform(600, 1300)
                c = screen(c, np.exp(-(((gx - fx) / 170) ** 2 + ((gy - fy) / 170) ** 2))[..., None] * fa * 1.2)
            else: rng.uniform(); rng.uniform()
    c = scan(c, .12)
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


SC.update({'tprompt': S_tprompt, 'tsil': S_tsil, 'twanted': S_twanted})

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
