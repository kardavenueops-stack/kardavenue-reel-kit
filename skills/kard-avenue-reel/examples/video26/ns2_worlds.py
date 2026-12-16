"""ns2_worlds.py - Video 26 v2 worlds (on top of ns_worlds.py). New self-made animations:
  notify  - hook: phone wishlist page, notification storm stacks up, screen cracks, the box bursts out (heavy effect)
  cal2    - calendar pages flip 01 -> 10 at speed, lands with a slam
  calr    - two-month calendar (DES 2026 / JAN 2027): the launch range 10.12 -> 03.01 fills day by day, "25 HARI"
  dmap    - dot-matrix map from real land data (global_land_mask): camera keys, pins, footsteps walking Taipei -> Jakarta, cards at pins
  game    - handheld built from the real Joy-Con renders + a drawn screen running an original monochrome 2D platformer;
            mode 'hh' (handheld, 3D) or 'fs' (full-screen portrait level: years fly by, goal flag INDONESIA, STAGE CLEAR)
  rewind  - VHS rewind over a photo: tracking noise, chroma split, scanlines, REWIND HUD, year counting back
  shutter - pop-up store: shop shutter rolls up, light spills out, white Switch logo inside
"""
import sys, os, math, json, datetime
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, over, screen, card3d, text_rgba, put_rgba,
                    bg_noir, bg_studio, shuchusen, vignette, grain, cache, footer, A, eback)
from op16_worlds import label, flash, put_stamp, mhit, RED
import ns_worlds as N
from ns_worlds import rrect, paste, tcenter, wbg, CX, CY
import cf_worlds as CF

SC = dict(N.SC)
WD = ['SENIN', 'SELASA', 'RABU', 'KAMIS', 'JUMAT', 'SABTU', 'MINGGU']


def eio(x): x = min(max(x, 0.), 1.); return .5 - .5 * math.cos(math.pi * x)


def kf(keys, t):
    """keys [[t, v1, v2, ...]] eased (cosine) interpolation"""
    if t <= keys[0][0]: return list(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = eio((t - a[0]) / (b[0] - a[0])); return [lerp(x, y, u) for x, y in zip(a[1:], b[1:])]
    return list(keys[-1][1:])


def shake(c, amt, t, axis=1):
    return np.roll(c, int(amt * math.sin(t * 97)), axis) if amt >= 1 else c


# ================================================================ 1. notify (hook)
NOTES = [(.10, 'WISHLIST', 'Switch Pikachu & Eevee masih di wishlist-mu'), (.50, 'PENGINGAT', 'Udah kamu lihat 47x minggu ini'),
         (.85, 'WISHLIST', 'Masih ngidam?'), (1.15, 'PENGINGAT', 'Kapan checkout?'), (1.40, 'WISHLIST', 'Masih ngidam?!'),
         (1.60, 'WISHLIST', 'MASIH NGIDAM?!!'), (1.76, 'PENGINGAT', 'Sejak 2018 lho...')]


def _banner(title, body, w=860, h=128):
    def mk():
        b = rrect(w, h, 34, (.13, .13, .13), .96)
        ic = rrect(76, 76, 20, (.96, .96, .96)); paste(b, ic, 26, 26); paste(b, N._heart(44, True) * np.array([0, 0, 0, 1], np.float32) + np.array([.08, .08, .08, 0], np.float32), 42, 44)
        paste(b, text_rgba(title, 24, fill=(150, 150, 150), track=5), 120, 18)
        paste(b, text_rgba('sekarang', 22, fill=(120, 120, 120)), w - 150, 18)
        paste(b, text_rgba(body, 34, fill=(245, 245, 245)), 120, 56)
        return b
    return cache('ban' + title + body, mk)


def _crack(seed=7, cx=540, cy=980):
    rng = np.random.default_rng(seed); m = np.zeros((H, W), np.float32)
    for k in range(13):
        a = k / 13 * 2 * math.pi + rng.uniform(-.2, .2); x, y = cx, cy; L = rng.uniform(260, 700)
        pts = [(x, y)]
        for s in range(9):
            a += rng.uniform(-.35, .35); step = L / 9; x += math.cos(a) * step; y += math.sin(a) * step; pts.append((x, y))
            if rng.random() < .3:
                b = a + rng.choice([-1, 1]) * rng.uniform(.5, 1.0); bx, by = x + math.cos(b) * step * 1.5, y + math.sin(b) * step * 1.5
                cv2.line(m, (int(x), int(y)), (int(bx), int(by)), 1., 2, cv2.LINE_AA)
        cv2.polylines(m, [np.int32(pts)], False, 1., 3, cv2.LINE_AA)
    for r in (40, 75):   # rings around the impact
        cv2.circle(m, (cx, cy), r, .8, 2, cv2.LINE_AA)
    return m


def S_notify(t, dur=2.83, crack_at=2.2, burst_at=2.42, foot=('NINTENDO SWITCH · PIKACHU & EEVEE EDITION', 'MASIH DI WISHLIST-MU?')):
    c = wbg('bokeh', t, dur) * .55
    p = ease(t / dur)
    ph = cache('ph_wish', lambda: N._phone_tex(0, 'ADD TO WISHLIST', 1.0))
    hh = lerp(1420, 1560, p) * (1 + .03 * eo3(prog(t, crack_at, crack_at + .15)))
    c, _ = card3d(c, None, 540, CY + 120, hh, lerp(.22, .05, p), lerp(.10, .03, p), lerp(-.07, .02, p),
                  img=cv2.resize(ph, (int(ph.shape[1] * hh / ph.shape[0]), int(hh))), thick=14, shadow=.75, sweep=lerp(-.3, 1.3, prog(t, .1, 1.6)))
    # notification storm: newest on top, older ones pushed down
    live = [(at, a, b) for at, a, b in NOTES if t >= at]
    for i, (at, a, b) in enumerate(reversed(live)):
        if i > 5: break
        q = eback(prog(t, at, at + .22)); y = 360 + i * 165 - (1 - q) * 180
        bn = _banner(a, b); s = lerp(1.3, 1.18, q) * (1 - .04 * i)
        sh = bn.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 16) * .7
        c = put_rgba(c, sh, 540, y + 14, min(1, q * 2), s); c = put_rgba(c, bn, 540, y, min(1, q * 2) * (1 - .12 * i), s)
    # zoom-shake builds up
    amt = 6 * prog(t, 1.2, crack_at)
    if t >= crack_at:
        cr = cache('crack', _crack); a = eo3(prog(t, crack_at, crack_at + .08))
        c = c * (1 - cr[..., None] * .9 * a) + cr[..., None] * .95 * a
        c = flash(c, 540, 980, 1 - prog(t, crack_at, crack_at + .25), 500, 500, .7)
        amt = 22 * (1 - prog(t, crack_at, crack_at + .35))
    if t >= burst_at:
        q = eo3(prog(t, burst_at, dur + .1)); bh = lerp(500, 2300, q)
        c = c * (1 - .5 * q)
        c, _ = card3d(c, None, 540, lerp(980, 900, q), bh, lerp(.05, -.2, q), lerp(.15, 0, q), lerp(.1, -.05, q), img=rgba('sw_box_x4.png', int(bh)), thick=0, shadow=.6)
    c = shake(c, amt, t)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ================================================================ 2. calendars
def _cal_day(day, month='DESEMBER 2026', y=2026, m=12):
    def mk():
        w, h = 640, 760
        pg = rrect(w, h, 34, (.95, .95, .93))
        head = rrect(w, 170, 34, (.08, .08, .08)); paste(pg, head, 0, 0)
        paste(pg, np.dstack([np.full((40, w, 3), .08, np.float32), np.ones((40, w, 1), np.float32)]), 0, 130)
        tcenter(pg, month, 54, 52, track=6)
        tcenter(pg, f'{day:02d}', 400, 220, col=(.06, .06, .06), track=-10)
        tcenter(pg, WD[datetime.date(y, m, day).weekday()], 44, 650, col=(.35, .35, .35), track=10)
        return pg
    return cache(f'cd{day}', mk)


def S_cal2(t, dur=1.14, flips=(.0, .62), land=10, foot=('NINTENDO · OFFICIAL LAUNCH', 'KAMIS, 10 DESEMBER 2026')):
    c = wbg('paper', t, dur) * .5
    fl = cache('ns2_sl', lambda: shuchusen(0, cy=CY, n=140, seed=31)); c = c * (1 - fl[..., None] * .3)
    q = prog(t, *flips); d = max(1, min(land, 1 + int(q * land)))
    p = ease(t / dur); h = lerp(860, 960, p) * (1 + .06 * (1 - eo3(prog(t, flips[1], flips[1] + .2))) * (t >= flips[1]))
    pg = _cal_day(d)
    c, _ = card3d(c, None, 540, CY, h, lerp(-.25, -.06, p), .10, 0, img=cv2.resize(pg, (int(pg.shape[1] * h / pg.shape[0]), int(h))), thick=26, shadow=.8,
                  sweep=lerp(-.3, 1.3, prog(t, .3, dur)))
    if t < flips[1]:   # the page being torn off
        fq = (q * land) % 1; prev = _cal_day(max(1, d - 1)) if d > 1 else None
        if prev is not None and fq < .6:
            im = cv2.resize(prev, (int(prev.shape[1] * h / prev.shape[0]), int(h)))
            c, _ = card3d(c, None, 540 + 200 * fq, CY - 500 * fq, h, -.2 + .5 * fq, .1 + 1.3 * fq, .4 * fq, img=im, thick=4, shadow=.4, alpha=1 - fq / .6)
    c = mhit(c, t, flips[1] + .01, .5)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


def _month_grid(y, m, sel, w=880):
    """month grid texture; sel = set of highlighted day numbers -> returns RGBA + cell centres"""
    cw = w // 7; first = datetime.date(y, m, 1); nd = ((datetime.date(y + (m == 12), m % 12 + 1, 1)) - first).days
    rows = (first.weekday() + nd + 6) // 7; h = 120 + 60 + rows * cw
    g = rrect(w, h, 28, (.95, .95, .93))
    hd = rrect(w, 110, 28, (.08, .08, .08)); paste(g, hd, 0, 0); paste(g, np.dstack([np.full((30, w, 3), .08, np.float32), np.ones((30, w, 1), np.float32)]), 0, 80)
    names = ['JANUARI', 'FEBRUARI', 'MARET', 'APRIL', 'MEI', 'JUNI', 'JULI', 'AGUSTUS', 'SEPTEMBER', 'OKTOBER', 'NOVEMBER', 'DESEMBER']
    tcenter(g, f'{names[m - 1]} {y}', 48, 30, track=6)
    for i, wd in enumerate(['S', 'S', 'R', 'K', 'J', 'S', 'M']):
        tx = text_rgba(wd, 30, fill=(110, 110, 110)); ys_, xs_ = np.where(tx[..., 3] > .05); tx = tx[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
        paste(g, tx, i * cw + (cw - tx.shape[1]) // 2, 140)
    cells = {}
    for d in range(1, nd + 1):
        k = first.weekday() + d - 1; r, cc = divmod(k, 7); x0, y0 = cc * cw, 180 + r * cw
        cells[d] = (x0 + cw / 2, y0 + cw / 2)
        if d in sel: paste(g, rrect(cw - 12, cw - 12, 18, (.07, .07, .07)), x0 + 6, y0 + 6)
        tx = text_rgba(str(d), 40, fill=(245, 245, 245) if d in sel else (30, 30, 30))
        ys_, xs_ = np.where(tx[..., 3] > .05); tx = tx[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]   # trim padding -> true centre
        paste(g, tx, x0 + (cw - tx.shape[1]) // 2, y0 + (cw - tx.shape[0]) // 2)
    return g, cells


def S_calr(t, dur=2.42, sweep=(.15, 1.6), foot=('CENTRAL PARK MALL · JAKARTA', '10 DESEMBER 2026 – 3 JANUARI 2027')):
    c = wbg('stars', t, dur) * .7
    days = [(2026, 12, d) for d in range(10, 32)] + [(2027, 1, d) for d in range(1, 4)]
    n = int(round(prog(t, *sweep) * len(days)))
    on = days[:n]
    sd = {d for y, m, d in on if m == 12}; sj = {d for y, m, d in on if m == 1}
    gd, _ = cache(f'gd{len(sd)}', lambda: _month_grid(2026, 12, sd, 760))
    gj, _ = cache(f'gj{len(sj)}', lambda: _month_grid(2027, 1, sj, 760))
    p = ease(t / dur); s = lerp(.98, 1.04, p)
    hd = gd.shape[0] * s * .78; hj = gj.shape[0] * s * .78
    c, _ = card3d(c, None, lerp(560, 530, p), 520 + 40 * (1 - p), hd, lerp(.18, .06, p), .08, -.02, img=cv2.resize(gd, (int(gd.shape[1] * hd / gd.shape[0]), int(hd))), thick=10, shadow=.75)
    c, _ = card3d(c, None, lerp(520, 550, p), 520 + hd / 2 + hj / 2 + 40, hj, lerp(-.18, -.06, p), .08, .02, img=cv2.resize(gj, (int(gj.shape[1] * hj / gj.shape[0]), int(hj))), thick=10, shadow=.75)
    a = eo3(prog(t, sweep[1], sweep[1] + .3))
    if a > 0:
        c = put_stamp(c, '25 HARI', 760, 1330, t, sweep[1], rot=-8, size=74, col=RED, seed=9)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


# ================================================================ 3. dot-matrix map
def _dots(lon0=92, lon1=146, lat0=-14, lat1=34, st=.32):
    def mk():
        from global_land_mask import globe
        lo, la = np.meshgrid(np.arange(lon0, lon1, st), np.arange(lat0, lat1, st))
        m = globe.is_land(la, lo)
        return np.stack([lo[m], la[m]], 1).astype(np.float32)
    return cache('dots', mk)


def _mp(lon, lat, cam):
    clon, clat, k = cam; return 540 + (lon - clon) * k, CY - (lat - clat) * k


def _bez(pts, n=400):
    """smooth path through control points (Catmull-Rom) -> (n,2) + cumulative length"""
    P = np.array(pts, np.float32); out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for s in np.linspace(0, 1, n // (len(P) - 1), endpoint=False):
            s2, s3 = s * s, s * s * s
            out.append(.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s2 + (-p0 + 3 * p1 - 3 * p2 + p3) * s3))
    out.append(P[-1]); out = np.array(out)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    return out, L


TPE, JKT = (121.56, 25.03), (106.83, -6.2)
ROUTE = [TPE, (120.9, 18.5), (119.0, 11.5), (116.2, 5.2), (112.5, -1.0), JKT]


def step_times(walk, n_steps=24):
    return [lerp(walk[0], walk[1], (i + .5) / n_steps) for i in range(n_steps)]


def S_dmap(t, dur=4.0, cam=((0, 115, 10, 22),), pins=(), walk=None, n_steps=24, cards=(), tags=(), foot=('', ''), pulse=None):
    c = bg_noir(t) * .45
    cm = kf([list(k) for k in cam], t)
    D = _dots(); x = 540 + (D[:, 0] - cm[0]) * cm[2]; y = CY - (D[:, 1] - cm[1]) * cm[2]
    ok = (x > -10) & (x < W + 10) & (y > -10) & (y < H + 10)
    m = np.zeros((H, W), np.float32); r = max(1, int(cm[2] * .12))
    for xx, yy in zip(x[ok].astype(int), y[ok].astype(int)): cv2.circle(m, (xx, yy), r, 1., -1, cv2.LINE_AA if r < 4 else cv2.LINE_8)
    # sweep light across the land
    sl = np.exp(-(((gx - lerp(-300, 1400, (t / dur) % 1.2)) * .7 + (gy - 900) * .3) / 260) ** 2)
    c = screen(c, np.dstack([m * (.42 + .35 * sl)] * 3))
    # footsteps walking Taipei -> Jakarta
    if walk:
        P, L = cache('route', lambda: _bez([list(p) for p in ROUTE]))
        stt = step_times(walk, n_steps); fm = np.zeros((H, W), np.float32)
        for i, st in enumerate(stt):
            if t < st: break
            s = (i + .5) / n_steps * L[-1]; j = min(np.searchsorted(L, s), len(P) - 1)
            px, py = P[j]; dx, dy = P[min(j + 3, len(P) - 1)] - P[max(j - 3, 0)]; ang = math.atan2(-dy, dx)
            side = 1 if i % 2 else -1; off = .55
            fx, fy = _mp(px - math.sin(ang) * off * side * .0 + math.cos(ang + math.pi / 2) * off * side, py + math.sin(ang + math.pi / 2) * off * side, cm)
            a = eo3(prog(t, st, st + .12)); sz = max(9, cm[2] * .55) * lerp(1.6, 1, a)
            cv2.ellipse(fm, (int(fx), int(fy)), (max(2, int(sz * .45)), max(3, int(sz * .8))), -math.degrees(ang) + 90, 0, 360, 1., -1, cv2.LINE_AA)
            tx, ty = fx + math.cos(-ang) * sz * .95, fy + math.sin(-ang) * sz * .95
            cv2.circle(fm, (int(tx), int(ty)), max(2, int(sz * .28)), 1., -1, cv2.LINE_AA)
        c = c * (1 - fm[..., None]) + fm[..., None] * .97
    for name, lon, lat, at in pins:
        pa = eback(prog(t, at, at + .35))
        if t < at or pa <= 1e-3: continue
        px, py = _mp(lon, lat, cm); pul = (t * 1.4) % 1
        pm = np.zeros((H, W), np.float32); cv2.ellipse(pm, (int(px), int(py)), (int(30 + 120 * pul), int(12 + 40 * pul)), 0, 0, 360, 1., 4, cv2.LINE_AA)
        c = screen(c, np.dstack([pm * (1 - pul) * min(pa, 1)] * 3))
        pin = np.zeros((H, W), np.float32); hgt = 100 * min(pa, 1.1)
        cv2.line(pin, (int(px), int(py)), (int(px), int(py - hgt)), 1., 6, cv2.LINE_AA); cv2.circle(pin, (int(px), int(py - hgt)), 26, 1., -1, cv2.LINE_AA)
        c = c * (1 - pin[..., None]) + pin[..., None] * .97
        c = flash(c, px, py, min(pa, 1) * .5, 200, 80, .6)
        c = label(c, name, px, py + 60, min(1, pa), size=38, track=8)
    for img, lon, lat, at, h_, dy in cards:
        q = prog(t, at, at + .4)
        if q <= 0: continue
        e = eback(q); px, py = _mp(lon, lat, cm); hh = h_ * lerp(.3, 1, e) * min(1., cm[2] / 40) ** .8
        cy_ = max(py - dy - hh / 2, 300 + hh / 2)
        c, _ = card3d(c, None, px, cy_, hh, lerp(.6, .06, e) + .05 * math.sin(t * 1.3), .05, 0, img=rgba(img, int(hh)), thick=10, shadow=.6, alpha=min(1, q * 3),
                      sweep=lerp(-.3, 1.3, prog(t, at + .3, at + 1.4)))
    for txt, at, yy, sz in tags:
        c = label(c, txt, 540, yy, eo3(prog(t, at, at + .3)), size=sz, track=10)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


# ================================================================ 4. the handheld game
HERO = ["....XXXX....", "..XXXXXXXX..", ".XXXXXXXXXX.", ".XX.XXXX.XX.", ".XX.XXXX.XX.", ".XXXXXXXXXX.", "RRRRRRRRRRRR", ".XXXXXXXXXXR",
        ".XXXXXXXXXXR", "..XXXXXXXX..", "..XX....XX..", ".XXX....XXX."]
HERO2 = HERO[:10] + ["...XX..XX...", "..XXX..XXX.."]


def _sprite(rows, k):
    h, w = len(rows), len(rows[0]); im = np.zeros((h, w, 4), np.float32)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == 'X': im[y, x] = (.95, .95, .95, 1)
            elif ch == 'R': im[y, x] = (.86, .13, .12, 1)
    return cv2.resize(im, (w * k, h * k), interpolation=cv2.INTER_NEAREST)


def _speed(mode):
    return (lambda t: 60 + 30 * t) if mode == 'hh' else (lambda t: 90 + 260 * eio(prog(t, .1, 1.2)) - 220 * eio(prog(t, 2.0, 2.6)))


def _xpos(t, mode):
    f = _speed(mode); n = max(1, int(t * 60)); ts = np.linspace(0, t, n + 1)
    return float(np.trapezoid([f(u) for u in ts], ts)) if t > 0 else 0.


def ptext(f, txt, org, sc, col):
    m = np.zeros(f.shape[:2], np.uint8); cv2.putText(m, txt, (int(org[0]), int(org[1])), cv2.FONT_HERSHEY_PLAIN, sc, 255, 1, cv2.LINE_8)
    f[m > 0] = col


def _paste_np(dst, src, x, y):
    return paste(dst, src, int(x), int(y))


def game_frame(t, gw, gh, mode='hh', y0=2018, y1=2026, flags=(), goal=None, title_at=None, title_img='lg_key.png', hud=True):
    """low-res monochrome platformer frame (gw x gh, RGB float)"""
    X = _xpos(t, mode)
    if goal: X = min(X, goal[0])
    f = np.zeros((gh, gw, 3), np.float32) + .07
    gyl = int(gh * .78)
    # far mountains / near hills (parallax)
    xs = np.arange(gw)
    far = (gyl - 60 - 30 * np.sin((xs + X * .2) / 37.) - 18 * np.sin((xs + X * .2) / 13.)).astype(int)
    near = (gyl - 22 - 14 * np.sin((xs + X * .5) / 21.)).astype(int)
    for x in range(gw):
        f[far[x]:gyl, x] = .16; f[near[x]:gyl, x] = .24
    # stars / clouds
    rng = np.random.default_rng(3)
    for k in range(40):
        sx, sy = rng.integers(0, 2000), rng.integers(4, gyl - 80); px = int((sx - X * .1) % (gw + 20)) - 10
        if 0 <= px < gw: f[sy, px] = .5
    # ground tiles
    f[gyl:, :] = .42
    for x in range(-16, gw + 16, 16):
        xx = int(x - X % 16)
        f[gyl:gyl + 2, max(0, xx):max(0, xx + 15)] = .75
        if 0 <= xx < gw: f[gyl:, xx] = .3
    f[gyl + 8::8, :] *= .8
    # flags (world x, text)
    for wx, txt in flags:
        sx = int(wx - X + gw * .3)
        if -40 < sx < gw + 40:
            f[gyl - 46:gyl, max(0, sx):max(0, sx + 2)] = .8
            bx0, bx1 = sx + 2, sx + 30
            if bx1 > 0 and bx0 < gw: f[gyl - 46:gyl - 34, max(0, bx0):min(gw, bx1)] = .9
            ptext(f, txt, (sx - 8, gyl - 52), .8, (.9, .9, .9))
    if goal:
        wx = goal[0]; sx = int(wx - X + gw * .3)
        if sx < gw + 60:
            f[gyl - 90:gyl, max(0, sx):max(0, sx + 3)] = .9
            fx0, fx1 = sx + 3, sx + 51
            if fx1 > 0:
                f[gyl - 90:gyl - 76, max(0, fx0):max(0, min(gw, fx1))] = (.86, .13, .12)
                f[gyl - 76:gyl - 62, max(0, fx0):max(0, min(gw, fx1))] = (.97, .97, .97)
            ptext(f, 'INDONESIA', (sx - 26, gyl - 98), .9, (.97, .97, .97))
    # hero: runs, hops every ~0.45 s (a big jump over each flag)
    hx = gw * .3; k = 2
    stop = goal and (goal[0] - X) < 4
    ph = (t * 2.2) % 1; hop = 0 if stop else abs(math.sin(ph * math.pi)) * 10
    for wx, _ in flags:
        d = wx - X
        if -30 < d < 30: hop = max(hop, 34 * math.cos(d / 30 * math.pi / 2))
    sp = _sprite(HERO if (int(t * 10) % 2 or stop) else HERO2, k)
    hy = gyl - sp.shape[0] - hop
    fr = np.dstack([f, np.ones(f.shape[:2] + (1,), np.float32)]); _paste_np(fr, sp, hx - sp.shape[1] / 2, hy); f = fr[..., :3]
    if mode == 'fs' and not stop:   # speed lines
        v = _speed(mode)(t)
        if v > 150:
            for k2 in range(10):
                yy = int(rng.integers(10, gyl)); xx = int((rng.integers(0, 3000) - t * 900) % (gw + 60)) - 30; L = int(v / 8)
                f[yy, max(0, xx):max(0, min(gw, xx + L))] = .55
    if hud:
        passed = sum(1 for wx, _ in flags if X > wx); yr = min(y1, y0 + passed) if flags else y0
        hy_ = 14 if mode == 'hh' else int(gh * .2)
        ptext(f, f'YEAR {yr}', (6, hy_), .9 if mode == 'hh' else 1.1, (.95, .95, .95))
        ptext(f, 'x' + str(int(X / 10)).zfill(4), (gw - 54, hy_), .9, (.7, .7, .7))
    if title_at is not None and t >= title_at:
        a = eo3(prog(t, title_at, title_at + .25))
        ti = rgba(title_img).copy()[..., :3]; ti = cv2.resize(ti, (gw, int(gw * ti.shape[0] / ti.shape[1])), interpolation=cv2.INTER_AREA)
        y0_ = (gh - ti.shape[0]) // 2; sub = f.copy(); sub[max(0, y0_):y0_ + ti.shape[0]] = ti[max(0, -y0_):max(0, -y0_) + min(gh, ti.shape[0])]
        f = f * (1 - a) + sub * a
    if goal and t >= goal[1]:
        a = eo3(prog(t, goal[1], goal[1] + .2))
        ptext(f, 'STAGE CLEAR', (gw // 2 - 50, int(gh * .32)), 1.2, (a * .97,) * 3)
    return f


def _handheld(scr, w=1060):
    """real Joy-Con renders on both sides of a drawn screen (scr = RGB screen content)"""
    jc = rgba('sw_joycon_x4.png')
    L = jc[0:1400, 840:1510]; R = jc[0:1400, 2000:2660]
    sh = 560; Lr = cv2.resize(L, (int(L.shape[1] * sh / L.shape[0]), sh)); Rr = cv2.resize(R, (int(R.shape[1] * sh / R.shape[0]), sh))
    bw = w - Lr.shape[1] - Rr.shape[1] + 20
    body = rrect(bw, sh, 18, (.11, .11, .12))
    sw_, sh_ = bw - 60, int((bw - 60) * 9 / 16)
    s = cv2.resize(scr, (sw_, sh_), interpolation=cv2.INTER_NEAREST)
    body[(sh - sh_) // 2:(sh - sh_) // 2 + sh_, 30:30 + sw_, :3] = s
    out = np.zeros((sh, Lr.shape[1] + bw + Rr.shape[1] - 20, 4), np.float32)
    paste(out, Lr, 0, 0); paste(out, Rr, out.shape[1] - Rr.shape[1], 0); paste(out, body, Lr.shape[1] - 10, 0)
    return out


def S_game(t, dur=3.7, mode='hh', flags=(), goal=None, title_at=None, foot=('', ''), y0=2018, y1=2026, dive=None):
    if mode == 'hh':
        c = wbg('studio', t, dur) * .7
        scr = game_frame(t, 320, 180, 'hh', y0, y1, flags, None, title_at)
        hh_im = _handheld(scr)
        p = ease(t / dur); s = lerp(.96, 1.06, p)
        hh = hh_im.shape[0] * s
        c, _ = card3d(c, None, 540, CY + 20, hh, lerp(-.30, .12, p), lerp(.12, .04, p), lerp(-.04, .02, p), img=cv2.resize(hh_im, (int(hh_im.shape[1] * s), int(hh))),
                      thick=16, shadow=.8, reflect=CY + 20 + hh / 2, sweep=lerp(-.3, 1.3, prog(t, .2, 1.8)))
        c = label(c, '16 NOV 2018', 540, 520, eo3(prog(t, .25, .5)) * (1 - prog(t, title_at - .2 if title_at else 99, title_at if title_at else 99)), size=46, track=10)
    else:
        c = np.zeros((H, W, 3), np.float32) + .05
        fr = game_frame(t, 216, 384, 'fs', y0, y1, flags, goal, None)
        big = cv2.resize(fr, (W, int(W * 384 / 216)), interpolation=cv2.INTER_NEAREST)
        y0_ = (H - big.shape[0]) // 2; c[max(0, y0_):max(0, y0_) + min(H, big.shape[0])] = big[:min(H, big.shape[0])]
        # scanlines + LCD pixel grid
        c[::4] *= .86
        if dive:   # zoom in from the handheld screen at the start
            q = eo3(prog(t, 0, dive)); z = lerp(1.6, 1., q)
            M = cv2.getRotationMatrix2D((540, 900), 0, z); c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        if goal and t >= goal[1]:
            c = flash(c, 540, 700, 1 - prog(t, goal[1], goal[1] + .3), 700, 700, .5)
            c = put_stamp(c, 'INDONESIA · 2026', 540, 1280, t, goal[1] + .15, rot=-6, size=64, col=RED, seed=11)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ================================================================ 5. VHS rewind
def S_rewind(t, dur=2.16, img='sw_box_ph.jpg', path=((0, 1674, 1200, 2300, 0), (2.2, 1674, 1206, 2700, 0)), ya=2026, yb=2018, roll=(.4, 1.8),
             foot=('SAME DESIGN', 'FIRST RELEASED IN 2018')):
    cx, cy, sh, rot = CF.path_at([list(p) for p in path], t)
    c, _ = CF.photo_frame(img, cx, cy, sh, rot)
    g = c.mean(2, keepdims=True); c = c * .45 + g * .55   # washed-out tape colour
    rng = np.random.default_rng(int(t * 30))
    # tracking: rows jitter, a noise band crawls up
    band = int((1 - (t * .9) % 1) * H)
    off = (rng.standard_normal(H) * 3).astype(int); bw_ = slice(max(0, band - 60), min(H, band + 60))
    off[bw_] += (rng.standard_normal(off[bw_].shape[0]) * 30).astype(int)
    idx = (np.arange(W)[None, :] - off[:, None]) % W; c = c[np.arange(H)[:, None], idx]
    nz = rng.random((H, W)).astype(np.float32); m = np.zeros((H, 1), np.float32); m[bw_] = .6
    c = c * (1 - m[..., None]) + nz[..., None] * m[..., None]
    c[..., 0] = np.roll(c[..., 0], 6, 1); c[..., 2] = np.roll(c[..., 2], -6, 1)
    c[::3] *= .8
    # HUD: rewind triangles + REWIND, year counter
    hud = np.zeros((H, W), np.float32)
    for k in range(2):
        x0 = 120 + k * 46; pts = np.array([[x0 + 44, 330], [x0 + 44, 390], [x0, 360]], np.int32); cv2.fillPoly(hud, [pts], 1., cv2.LINE_AA)
    c = c * (1 - hud[..., None]) + hud[..., None] * (.95 if int(t * 4) % 2 == 0 else .7)
    c = put_rgba(c, text_rgba('REWIND', 58, track=6), 370, 362, 1.)
    yr = int(round(lerp(ya, yb, eio(prog(t, *roll)))))
    tx = text_rgba(str(yr), 200, track=6); c = put_rgba(c, tx, 540, 1250, 1.)
    c = put_rgba(c, text_rgba('PLAY  ◄◄' if False else 'TAPE · KARD AVENUE', 26, track=6), 540, 1380, .6)
    c = grain(vignette(c, .6), t, .03)
    return footer(c, foot[0], foot[1])


# ================================================================ 6. pop-up shutter
def S_shutter(t, dur=2.47, open_=(.2, 1.3), foot=('NINTENDO POP-UP STORE · LAGUNA ATRIUM', 'CENTRAL PARK MALL · 10.12.2026 – 03.01.2027')):
    c = bg_noir(t) * .5
    p = ease(t / dur); z = lerp(1.0, 1.08, p)
    # store front (drawn): frame, sign, interior light, shutter
    fx0, fx1, fy0, fy1 = 90, 990, 560, 1500
    q = eio(prog(t, *open_))
    inside = np.exp(-(((gx - 540) / 420) ** 2 + ((gy - 1080) / 520) ** 2))[..., None]
    lit = np.zeros((H, W), np.float32); lit[fy0:fy1, fx0:fx1] = 1
    c = c * (1 - lit[..., None] * q) + (inside * .85 + .08) * lit[..., None] * q
    lg = rgba('logo_switch_w.png', 300); c2 = put_rgba(c * 0, lg, 540, 1000, 1.)
    lgm = (c2.mean(2, keepdims=True) > 0).astype(np.float32)
    c = c * (1 - lgm * q) + np.float32([.06, .06, .06]) * lgm * q   # dark logo on the bright wall
    c = label(c, 'FIRST IN INDONESIA', 540, 1260, q, size=36, track=10)
    sh_top = fy0; sh_bot = int(lerp(fy1, fy0 + 30, q))
    if sh_bot > sh_top:
        sm = np.zeros((H, W), np.float32); sm[sh_top:sh_bot, fx0:fx1] = 1
        slat = .30 + .06 * (((gy - sh_bot) % 34) < 3) + .03 * np.sin(gx / 9)
        c = c * (1 - sm[..., None]) + (slat * sm)[..., None] * np.float32([1, 1, 1.02])
        cv2.line(c, (fx0, sh_bot), (fx1, sh_bot), (.6, .6, .6), 6)
    fr = np.zeros((H, W), np.float32); cv2.rectangle(fr, (fx0 - 16, fy0 - 16), (fx1 + 16, fy1), 1., 16)
    c = c * (1 - fr[..., None] * .9) + fr[..., None] * .22
    sign = rrect(900, 150, 20, (.95, .95, .93)); tcenter(sign, 'POP-UP STORE', 76, 30, col=(.05, .05, .05), track=10)
    c = put_rgba(c, sign, 540, 440)
    c = flash(c, 540, 1050, q * (1 - prog(t, open_[1], open_[1] + .5)) * .8, 500, 500, .5)
    M = cv2.getRotationMatrix2D((540, 960), 0, z); c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


def S_logo2(t, dur=2.26, img='logo_pokemon.png', card='c_batik_101.png', lab='PIKACHU\'S INDONESIA JOURNEY', lab_at=.35, foot=('', '')):
    c = wbg('bokeh', t, dur) * .6
    p = ease(t / dur)
    q = eback(prog(t, .15, .6)); ch = 760 * lerp(.6, 1, q)
    im = rgba(card, int(ch)).copy(); im[..., :3] *= .55
    c, _ = card3d(c, None, 540 + 30 * math.sin(t), CY + 220 + (1 - q) * 500, ch, lerp(.3, -.1, p), .06, .05, img=im, thick=10, shadow=.6, alpha=min(1, q * 2))
    hh = lerp(300, 330, p)
    c, _ = card3d(c, None, 540, 520, hh, lerp(.25, -.08, p), .05, 0, img=rgba(img, int(hh)), thick=0, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .3, 1.4)))
    a = eo3(prog(t, lab_at, lab_at + .35))
    tt = text_rgba(lab, 58, track=6); sc = min(1., 960 / tt.shape[1]); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12)
    c = put_rgba(c, sh, 540, 740 + 8, a, sc); c = put_rgba(c, tt, 540 + (1 - a) * 200, 740, a, sc)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC.update({'notify': S_notify, 'cal2': S_cal2, 'calr': S_calr, 'dmap': S_dmap, 'game': S_game, 'rewind': S_rewind, 'shutter': S_shutter, 'logo2': S_logo2})

if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w2_' + name)][0]
    kw = dict(s.get('world', {})); kw['dur'] = s['dur']
    fn = lambda t: SC[s['world_fn']](t, **kw)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(s['dur'] * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = fn(t)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
