"""v31_worlds.py - Video 31 Debut vs Now: Kouki Saitou / Akira Komayama / Naoki Saito.
Chain: worlds <- op16_worlds <- cf_worlds <- st_worlds <- st2_worlds (FPV binder, quest box) + dvn_worlds (odometer, tunnel).
Look: every artist gets a world built from their NOW card (pasture -> storm, retro CRT -> neon livestream, embers -> trainer stage).
python3 v31_worlds.py NAME OUTDIR [--part k/n] [t ...]"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, bw, screen, card3d, text_rgba, put_rgba, over,
                    shuchusen, vignette, grain, cache, footer)
import op16_worlds as O
from op16_worlds import flash, put_stamp, mhit
from cf_worlds import CX, CY, eio, bigtext
import st2_worlds as S2
from st2_worlds import motes, lamp, chipT, energy, _textbox, _mj
import dvn_worlds as D
from worlds_ctr import put_c

SC = {}
YEL = np.array([1., .85, .30], np.float32)
WARM = np.array([1., .93, .80], np.float32)


def env_glow(c, x, y, rx, ry, col, k):
    return screen(c, np.exp(-((gx - x) / rx) ** 2 - ((gy - y) / ry) ** 2)[..., None] * np.array(col, np.float32) * k)


def _noise(seed, sx, sy, oct_=4):
    r = np.random.default_rng(seed); n = np.zeros((H, W), np.float32); a = 1.
    for o in range(oct_):
        g = r.uniform(0, 1, (max(2, sy * 2 ** o), max(2, sx * 2 ** o))).astype(np.float32)
        n += a * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC); a *= .5
    n -= n.min(); return n / n.max()


# ================================================================ environments
def env_pasture(t):
    sky = cache('past_sky', lambda: (np.array([.98, .86, .62], np.float32) * (1 - gy[..., None] / H * .5) * .9).astype(np.float32))
    c = sky.copy()
    c = env_glow(c, 760, 380, 420, 380, (1., .9, .65), .8)
    cl = cache('past_cl', lambda: _noise(11, 3, 2))
    c = screen(c, np.roll(np.clip(cl - .55, 0, 1) * 1.4, int(t * 14), 1)[..., None] * (gy < 900)[..., None] * .45)
    for k, (base, amp, col, sp) in enumerate([(880, 70, (.36, .55, .26), 6), (1030, 60, (.26, .45, .18), 14), (1210, 50, (.17, .33, .12), 26)]):
        yy = base + amp * np.sin(np.arange(W) / (260 - k * 50) + k * 2 + t * sp / 300) + 25 * np.sin(np.arange(W) / 90 + k)
        m = (gy > yy[None, :]).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 1.5 + (2 - k) * 2)
        shade = (1 - (gy - base) / 1400 * .6)[..., None]
        c = c * (1 - m[..., None]) + np.array(col, np.float32) * shade * m[..., None]
    # foreground grass blades swaying
    P = cache('grass', lambda: np.random.default_rng(4).uniform(0, 1, (170, 4)).astype(np.float32))
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, h_, ph, z in P:
        bx = x * W / 2; by = H / 2; L = (120 + 260 * h_) * (.5 + z) / 2
        sw = math.sin(t * 2.2 + ph * 9) * (18 + 26 * z) / 2
        cv2.line(m, (int(bx), int(by)), (int(bx + sw), int(by - L)), float(.5 + .5 * z), max(1, int(3 * z + 1)), cv2.LINE_AA)
    m = cv2.resize(m, (W, H))
    c = c * (1 - m[..., None] * .95) + np.array([.10, .20, .07], np.float32) * m[..., None] * .95
    c = motes(c, t, 7, 70, .6, drift=(20, -14))
    return np.clip(c, 0, 1)


def _swirl(t, seed=21, k=.5):
    n = cache(f'sw{seed}', lambda: _noise(seed, 4, 6, 5))
    ang = t * k; r = np.hypot(gx - CX, gy - 820) + 1
    M = cv2.getRotationMatrix2D((CX, 820), math.degrees(ang), 1.0)
    a = cv2.warpAffine(n, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    M2 = cv2.getRotationMatrix2D((CX, 820), math.degrees(ang * 1.9), 1.08)
    b = cv2.warpAffine(n, M2, (W, H), borderMode=cv2.BORDER_REFLECT)
    w = np.clip(r / 900, 0, 1)
    return a * w + b * (1 - w)


def bolt(seed, x0, y0, x1, y1, n=12):
    r = np.random.default_rng(seed); pts = [(x0, y0)]
    for i in range(1, n):
        u = i / n; pts.append((lerp(x0, x1, u) + r.normal(0, 60), lerp(y0, y1, u) + r.normal(0, 20)))
    pts.append((x1, y1)); return np.int32(pts)


def lightning(c, t, at, seed, x0=200, x1=700, col=(1., 1., .92)):
    d = t - at
    if not (0 <= d < .35): return c
    a = (1 - d / .35) * (1 if int(d * 30) % 3 else .4)
    m = np.zeros((H, W), np.float32); cv2.polylines(m, [bolt(seed, x0, -20, x1, 1100)], False, 1., 4, cv2.LINE_AA)
    br = bolt(seed + 1, *bolt(seed, x0, -20, x1, 1100)[5], x1 + 260, 760, 6); cv2.polylines(m, [br], False, .7, 2, cv2.LINE_AA)
    g = cv2.GaussianBlur(m, (0, 0), 18) * 2.2 + m
    c = screen(c, g[..., None] * np.array(col, np.float32) * a)
    return c * (1 - .0) + (1 - c) * .22 * a


def env_storm(t, calm=0.):
    s = _swirl(t, 21, .35)
    base = np.array([.20, .24, .22], np.float32)
    c = (base * (.35 + .9 * s[..., None])) * (1 - .55 * gy[..., None] / H)
    c = env_glow(c, CX, 820, 300, 300, (.85, .95, .85), .35 + .15 * math.sin(t * 3))
    # wind streaks spiralling
    P = cache('wind', lambda: np.random.default_rng(8).uniform(0, 1, (90, 4)).astype(np.float32))
    m = np.zeros((H // 2, W // 2), np.float32)
    for r0, ph, sp, z in P:
        r = (150 + 720 * r0) / 2; a0 = ph * 6.28 + t * (1.2 + 2.4 * sp) * (1.4 - r0)
        pts = np.int32([[CX / 2 + r * math.cos(a0 - i * .05), 410 + r * 1.15 * math.sin(a0 - i * .05)] for i in range(int(6 + 10 * z))])
        cv2.polylines(m, [pts], False, float(.25 + .6 * z), 1 + int(z * 2), cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), .7), (W, H))
    c = screen(c, m[..., None] * .55 * (1 - calm))
    # flying leaves (debris)
    c = S2.leaves(c, t * 2.2, seed=13, n=18, k=.9)
    return np.clip(c, 0, 1)


def env_ember(t, k=1.):
    c = cache('emb_bg', lambda: (np.array([.30, .07, .03], np.float32) * (.25 + .9 * (gy / H) ** 1.3)[..., None]).astype(np.float32)).copy()
    hz = cache('emb_n', lambda: _noise(31, 3, 5, 4))
    c = screen(c, np.roll(np.clip(hz - .45, 0, 1), int(-t * 160), 0)[..., None] * np.array([.9, .3, .05], np.float32) * .55 * k)
    P = cache('emb', lambda: np.random.default_rng(9).uniform(0, 1, (140, 4)).astype(np.float32))
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, y, z, ph in P:
        yy = (y * H - t * (120 + 380 * z)) % H; xx = (x * W + 50 * math.sin(t * 2 + ph * 9)) % W
        cv2.circle(m, (int(xx / 2), int(yy / 2)), max(1, int(.5 + 2.6 * z * z)), float(.5 + .5 * z), -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), .9), (W, H))
    c = screen(c, m[..., None] * np.array([1., .6, .22], np.float32) * k)
    return np.clip(c, 0, 1)


def env_vault(t):
    c = np.zeros((H, W, 3), np.float32) + .018
    for i, (x, ang) in enumerate([(240, .22), (540, 0.), (840, -.22)]):
        m = np.zeros((H, W), np.float32)
        top = (x, -40); bx = x + math.tan(ang + .06 * math.sin(t * .8 + i)) * 1500
        cv2.fillPoly(m, [np.int32([[top[0] - 30, -40], [top[0] + 30, -40], [bx + 230, 1500], [bx - 230, 1500]])], 1.)
        m = cv2.GaussianBlur(m, (0, 0), 40) * np.clip(1 - gy / 1700, 0, 1)
        c = screen(c, m[..., None] * WARM * .16)
    fl = np.clip((gy - 1180) / 300, 0, 1); c = c + fl[..., None] * .035
    c = motes(c, t, 3, 120, .55, drift=(6, -10))
    return c


def env_retro(t):
    return D.bg_crt(t) * .9


def env_neon(t, live=True):
    c = cache('neon_bg', lambda: (np.array([.03, .035, .03], np.float32) + 0 * gy[..., None]).astype(np.float32)).copy()
    # perspective grid floor (electric yellow)
    m = np.zeros((H, W), np.float32); hz = 1020
    for i in range(-14, 15):
        cv2.line(m, (CX + i * 26, hz), (CX + i * 260, H + 200), 1., 2, cv2.LINE_AA)
    for k in range(14):
        z = ((k + (t * 1.6) % 1) / 14) ** 2.2; y = int(hz + z * (H - hz + 300))
        cv2.line(m, (0, y), (W, y), 1., 2, cv2.LINE_AA)
    m *= np.clip((gy - hz) / 500, 0, 1)
    c = screen(c, (cv2.GaussianBlur(m, (0, 0), 6) * 1.4 + m)[..., None] * YEL * .38)
    c = env_glow(c, CX, hz, 900, 120, (1., .85, .3), .45)
    # back wall: halftone dots pulse
    d = cache('neon_dots', lambda: ((np.sin(gx / 9) * np.sin(gy / 9)) > .55).astype(np.float32) * (gy < hz))
    c = screen(c, d[..., None] * np.array([.35, .9, .75], np.float32) * (.05 + .03 * math.sin(t * 6)))
    c = env_glow(c, 200, 500, 380, 500, (.3, .9, .75), .22); c = env_glow(c, 880, 420, 380, 500, (1., .85, .3), .22)
    sl = cache('scan', lambda: (.92 + .08 * (np.arange(H) % 4 < 2)).astype(np.float32)[:, None, None])
    return c * sl


def live_ui(c, t, at=0., viewers=8400, chats=()):
    a = eo3(prog(t, at, at + .25))
    if a <= 0: return c
    c = chipT(c, '● LIVE', 190, 305, a, 28)
    v = int(viewers * (1 + .4 * prog(t, at, at + 3)))
    tx = text_rgba(f'{v:,} WATCHING'.replace(',', '.'), 24, track=3); c = put_rgba(c, tx, 420, 262, a * .9)
    for i, (msg, ts) in enumerate(chats):
        e = eo3(prog(t, ts, ts + .25)); age = t - ts
        if e <= 0 or age > 2.2: continue
        y = 1460 - 64 * sum(1 for (_, t2) in chats if ts < t2 <= t) - 30 * (1 - e)
        bx = text_rgba(msg, 26, fill=(12, 12, 12), track=2); al = bx[..., 3]
        ys = np.where(al.max(1) > .05)[0]; xs = np.where(al.max(0) > .05)[0]; bx = bx[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        ph, pw = bx.shape[0] + 22, bx.shape[1] + 40; pill = np.zeros((ph, pw, 4), np.float32); m = np.zeros((ph, pw), np.float32)
        cv2.rectangle(m, (0, 0), (pw - 1, ph - 1), 1., -1); pill[..., :3] = YEL; pill[..., 3] = m * .95
        pill[11:11 + bx.shape[0], 20:20 + bx.shape[1], :3] = over(pill[11:11 + bx.shape[0], 20:20 + bx.shape[1], :3], bx, bx[..., 3:4])
        fa = e * (1 - prog(age, 1.8, 2.2))
        c = put_rgba(c, pill, 110 + pw / 2 + (i % 2) * 30, y, fa)
    return c


def arcs(c, t, cx, cy, r, seed=3, n=5, k=1.):
    m = np.zeros((H, W), np.float32); rg = np.random.default_rng(seed + int(t * 24))
    for i in range(n):
        a0 = rg.uniform(0, 6.28); pts = []
        for j in range(9):
            rr = r * (1 + .25 * j / 8) + rg.normal(0, 14); aa = a0 + j * .09 + rg.normal(0, .03)
            pts.append((cx + rr * math.cos(aa) * .78, cy + rr * math.sin(aa)))
        cv2.polylines(m, [np.int32(pts)], False, 1., 2, cv2.LINE_AA)
    g = cv2.GaussianBlur(m, (0, 0), 10) * 1.8 + m
    return screen(c, g[..., None] * np.array([1., .95, .55], np.float32) * k)


def env_coins(t):
    c = (np.array([.16, .11, .02], np.float32) * (.4 + .8 * (1 - gy / H))[..., None]).astype(np.float32)
    c = env_glow(c, CX, 760, 520, 600, (1., .8, .3), .35)
    P = cache('coins', lambda: np.random.default_rng(14).uniform(0, 1, (70, 5)).astype(np.float32))
    for x, y, z, ph, s in P:
        yy = (y * (H + 300) + t * (300 + 700 * z)) % (H + 300) - 150; xx = x * W
        R = int(10 + 34 * z); sq = abs(math.cos(t * (3 + 4 * s) + ph * 6))
        m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(xx), int(yy)), (max(2, int(R * sq)), R), 0, 0, 360, 1., -1, cv2.LINE_AA)
        if z < .3: m = cv2.GaussianBlur(m, (0, 0), 3)
        col = np.array([1., .78, .25], np.float32) * (.55 + .6 * sq)
        c = c * (1 - m[..., None]) + col * m[..., None]
    return np.clip(c, 0, 1)


def env_web(t):
    c = np.zeros((H, W, 3), np.float32) + np.array([.03, .035, .02], np.float32)
    m = cache('web', lambda: _webmask())
    c = screen(c, m[..., None] * np.array([.75, .78, .6], np.float32) * (.35 + .1 * math.sin(t * 4)))
    rg = np.random.default_rng(int(t * 12))
    sp = np.zeros((H, W), np.float32)
    for _ in range(6):
        a = rg.uniform(0, 6.28); r = rg.uniform(100, 900)
        cv2.circle(sp, (int(CX + r * math.cos(a)), int(820 + r * math.sin(a))), int(rg.uniform(3, 8)), 1., -1, cv2.LINE_AA)
    return screen(c, (cv2.GaussianBlur(sp, (0, 0), 8) * 3 + sp)[..., None] * YEL * .8)


def _webmask():
    m = np.zeros((H, W), np.float32)
    for i in range(16):
        a = i / 16 * 6.28; cv2.line(m, (CX, 820), (int(CX + 1600 * math.cos(a)), int(820 + 1600 * math.sin(a))), 1., 2, cv2.LINE_AA)
    for r in range(90, 1400, 95):
        pts = [(CX + r * math.cos(i / 16 * 6.28) * (1 + .06 * math.sin(i * 3)), 820 + r * math.sin(i / 16 * 6.28)) for i in range(17)]
        cv2.polylines(m, [np.int32(pts)], False, .8, 2, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), 1.2)


def env_sun(t):
    c = (np.array([1., .75, .40], np.float32) * (.9 - .45 * gy[..., None] / H)).astype(np.float32)
    ang = np.arctan2(gy - 520, gx - CX)
    rays = np.clip(np.sin(ang * 14 + t * .6), 0, 1) ** 3 * np.clip(1 - np.hypot(gx - CX, gy - 520) / 1500, 0, 1)
    c = screen(c, rays[..., None] * np.array([1., .95, .8], np.float32) * .25)
    c = env_glow(c, CX, 520, 260, 260, (1., 1., .9), .9)
    for k, (base, col) in enumerate([(1180, (.78, .52, .26)), (1330, (.62, .38, .18))]):
        yy = base + 60 * np.sin(np.arange(W) / (300 - 80 * k) + k + t * .1)
        m = cv2.GaussianBlur((gy > yy[None, :]).astype(np.float32), (0, 0), 2)
        c = c * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
    c = motes(c, t, 5, 60, .4, drift=(40, -6))
    return np.clip(c, 0, 1)


def env_stage(t, lights=3, k=1.):
    c = np.zeros((H, W, 3), np.float32) + .02
    cu = cache('curt', lambda: (.5 + .5 * np.sin(gx / 22) ** 2).astype(np.float32))
    edge = np.clip(1 - np.minimum(gx, W - gx) / 160, 0, 1)
    c = c + (cu * edge)[..., None] * np.array([.28, .05, .04], np.float32)
    for i in range(lights):
        x0 = W * (i + .5) / lights; sw = math.sin(t * (1.1 + .3 * i) + i * 2) * 240
        m = np.zeros((H, W), np.float32)
        cv2.fillPoly(m, [np.int32([[x0 - 20, -30], [x0 + 20, -30], [CX + sw + 260, 1350], [CX + sw - 260, 1350]])], 1.)
        m = cv2.GaussianBlur(m, (0, 0), 30) * np.clip(1 - gy / 1600, .2, 1)
        c = screen(c, m[..., None] * WARM * .22 * k)
        fl = np.exp(-((gx - CX - sw) / 300) ** 2 - ((gy - 1360) / 70) ** 2); c = screen(c, fl[..., None] * WARM * .35 * k)
    fl = np.clip((gy - 1300) / 200, 0, 1)[..., None]; c = c * (1 - fl * .3) + fl * np.array([.06, .05, .05], np.float32)
    return c


def confetti(c, t, at, seed=2, n=90):
    if t < at: return c
    d = t - at; P = cache(f'cf{seed}', lambda: np.random.default_rng(seed).uniform(0, 1, (n, 6)).astype(np.float32))
    for x, vy, vx, ph, z, hue in P:
        xx = CX + (x - .5) * 300 + (vx - .5) * 1400 * min(d, .6) + 40 * math.sin(d * 4 + ph * 6)
        yy = 700 - (600 + 700 * vy) * d + 900 * d * d
        sq = abs(math.cos(d * 8 + ph * 6)); L = int(8 + 14 * z)
        col = [(1., .85, .3), (.98, .98, .98), (.4, .9, .75), (1., .45, .35)][int(hue * 4) % 4]
        m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(xx), int(yy)), (L, max(2, int(L * .5 * sq))), ph * 360 + d * 300, 0, 360, 1., -1)
        c = c * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
    return c


ENV = {'pasture': env_pasture, 'storm': env_storm, 'ember': env_ember, 'vault': env_vault, 'retro': env_retro, 'neon': env_neon,
       'coins': env_coins, 'web': env_web, 'sun': env_sun, 'stage': env_stage, 'tunnel': lambda t: D.G.world('tunnel', t) if False else D.bg_tunnel(t)}


def rim(c, q, col, k=.6):
    """soft rim light around a card quad so it sits in the world"""
    m = np.zeros((H, W), np.float32); cv2.polylines(m, [np.int32(q)], True, 1., 6, cv2.LINE_AA)
    return screen(c, cv2.GaussianBlur(m, (0, 0), 14)[..., None] * np.array(col, np.float32) * k)


def hud(c, t, ch=None):
    """chapter badge: fixed UI under the logo, never shaken"""
    if not ch: return c
    return chipT(c, ch, CX, 305, 1., 26)


def fin(c, t, foot, ch=None, v=.55, mo=None):
    c = grain(vignette(c, v), t)
    c = hud(c, t, ch)
    return footer(c, foot[0], foot[1])


# ================================================================ generic hero card shot
def S_hero(t, dur=2.0, env='storm', img='torn.png', h=(980, 1060), x=(540, 540), y=(1700, 900), yaw=(.35, -.08), pitch=(.25, .04), roll=(.08, 0),
           enter=(0, .55), sweep=(.5, 1.6), glow=None, rimc=None, chips=(), stamps=(), big=None, extra=(), bolts=(), arcs_=None, conf=None,
           hits=(), shu=None, tags=(), foot=('', ''), ch=None, env_k=1., live=None, gray=None):
    c = ENV[env](t) * env_k
    p = ease(t / dur); e = eo3(prog(t, *enter))
    if big:
        txt, bx, by, bsz, at = big; a = eo3(prog(t, at, at + .25))
        if a > 0:
            o = cache('ol_' + txt + str(bsz), lambda: D.outline_text(txt, bsz, 6)); c = put_rgba(c, o, bx, by + 30 * (1 - p), .55 * a, lerp(1.25, 1, a))
    for (im2, ex, ey, eh, eyaw, at) in extra:
        a = eo3(prog(t, at, at + .4))
        if a > 0: c, _ = card3d(c, im2, ex + (1 - a) * (300 if ex > CX else -300), ey, eh, eyaw, .05, eyaw * .2, thick=8, shadow=.6, alpha=a)
    for sd, at in bolts: c = lightning(c, t, at, sd)
    if shu is not None and t >= shu: c = screen(c, shuchusen(t, CX, 880)[..., None] * .5 * (1 - prog(t, shu, shu + 1.2)) if shuchusen(t, CX, 880).ndim == 2 else shuchusen(t, CX, 880) * .5)
    if e > 0:
        hh = lerp(h[0], h[1], p)
        im = None
        if gray is not None:
            k = prog(t, *gray); im = rgba(img, int(hh)); im = bw(im, 1.2) * (1 - k) + im * k
        cx_ = lerp(x[0], x[1], e) + 6 * math.sin(t * 1.3); cy_ = lerp(y[0], y[1], e) + 8 * math.sin(t * 1.1)
        c, q = card3d(c, None if im is not None else img, cx_, cy_, hh, lerp(yaw[0], yaw[1], ease(prog(t, enter[0], dur))),
                      lerp(pitch[0], pitch[1], e), lerp(roll[0], roll[1], e), img=im, thick=12, shadow=.7, glow=glow,
                      sweep=lerp(-.3, 1.3, prog(t, *sweep)))
        if rimc: c = rim(c, q, rimc, .55)
        if arcs_: c = arcs(c, t, cx_, cy_, hh * .55, k=arcs_)
    for at in hits:
        f = (1 - prog(t, at, at + .3)) * (t >= at)
        if f > 0: c = flash(c, CX, 900, f, 600, 800, .45)
    for txt, tx, ty, at in tags: c = chipT(c, txt, tx, ty, eo3(prog(t, at, at + .25)), 30)
    for txt, ty, at in chips: c = bigtext(c, txt, CX, ty, prog(t, at, at + .22), size=70, track=6)
    if conf is not None: c = confetti(c, t, conf)
    if live: c = live_ui(c, t, **live)
    for txt, sx, sy, at, rot in stamps: c = put_stamp(c, txt, sx, sy, t, at, rot=rot, size=64, col=O.RED, seed=7)
    return fin(c, t, foot, ch)


SC['hero'] = S_hero


# ================================================================ hook: FPV binder of their newest cards, then a page turn to their first cards
NEWL = ['belli', 'hilda', 'torn', 'gold', 'clef', 'gwynn', 'galv', 'helio', 'mil25']
NEWR = ['clef', 'torn', 'belli', 'gwynn', 'hilda', 'gold', 'mil25', 'galv', 'helio']
OLDL = ['mil03', 'magby', 'arc', 'oct', 'eevee', 'rap', 'char', 'mario', 'mil03']
OLDR = ['arc', 'rap', 'magby', 'eevee', 'mil03', 'oct', 'mario', 'char', 'arc']
S2.FPV_L, S2.FPV_R = NEWL, NEWR


def S_fpvN(t, dur=2.0, text='THEIR NEWEST CARDS', sub='WHITE FLARE · ASCENDED HEROES', foot=('DEBUT VS NOW', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO')):
    sl = S2.fpv_slot; CWD, CH, BX0, BY0, BW, BH = S2.CWD, S2.CH, S2.BX0, S2.BY0, S2.BW, S2.BH
    ctr = lambda p, r, cc: tuple(v + o for v, o in zip(sl(p, r, cc), (CWD / 2, CH / 2)))
    fix = [(0, BX0 + BW / 2, BY0 + BH * .55, 2600 / .40, 34),
           (.25, *ctr(0, 0, 0), 2600 / .62, 30, .42), (.8, *ctr(0, 1, 1), 2600 / .66, 29, .38), (1.3, *ctr(1, 0, 0), 2600 / .66, 29, .40), (1.75, *ctr(1, 1, 1), 2600 / .70, 28, .40)]
    c = S2.S_fpv(t, dur, fix=fix, loupe_at=99, found_at=99, bare=True)
    c = _textbox(c, t, text, sub=sub, at=.05)
    return footer(c, foot[0], foot[1])


def S_flipOld(t, dur=2.4, foot=('THEIR FIRST CARDS', '2003 · 2010 · 2011')):
    c = S2.S_topflip(t, dur, flip=(.1, 1.0), L2=OLDL, R2=OLDR, foot=('', ''))
    c = _textbox(c, t, 'THEIR FIRST CARDS?', sub='GO BACK TO THE DEBUT', at=.6, col=(255, 216, 77))
    return footer(c, foot[0], foot[1])


SC.update({'fpvN': S_fpvN, 'flipOld': S_flipOld})


# ================================================================ packs: cards burst out of a white-hot rip toward the camera
def S_burst(t, dur=2.6, cards=('hilda', 'torn', 'galv', 'belli', 'clef', 'helio'), labels=(('WHITE FLARE', .55), ('ASCENDED HEROES', 1.45)), foot=('WHITE FLARE · ASCENDED HEROES', 'POKÉMON TCG · 2025–2026')):
    c = env_neon(t) * .5
    c = env_glow(c, CX, 860, 160 + 140 * prog(t, 0, .4), 520, (1., .95, .8), 1.2)
    sh = shuchusen(t, CX, 860); c = screen(c, (sh if sh.ndim == 3 else sh[..., None]) * .35)
    for i, nm in enumerate(cards):
        at = .1 + i * .32; q = prog(t, at, at + 1.3)
        if 0 < q < 1:
            z = q ** 1.6; hh = lerp(160, 1700, z); ang = (i * 2.4) % 6.28
            x = CX + math.cos(ang) * z * 760; y = 860 + math.sin(ang) * z * 900
            c, _ = card3d(c, nm + '.png', x, y, hh, math.cos(ang) * .6 * z, math.sin(ang) * .4 * z, (i % 2 - .5) * .5 * z, thick=8, shadow=.4, alpha=min(1, q * 5) * (1 - prog(q, .8, 1)))
    for i, (txt, at) in enumerate(labels): c = chipT(c, txt, CX, 470 + i * 0, eo3(prog(t, at, at + .2)) * (1 - prog(t, labels[i + 1][1] - .05, labels[i + 1][1]) if i + 1 < len(labels) else 1), 40)
    return fin(c, t, foot)


SC['burst'] = S_burst


# ================================================================ three artists: three panels, each lit by its own world
def S_trio3(t, dur=2.9, foot=('3 ILLUSTRATORS', 'DEBUT VS NOW')):
    c = np.zeros((H, W, 3), np.float32)
    envs = [('storm', 'torn', 'KOUKI', 'SAITOU'), ('neon', 'belli', 'AKIRA', 'KOMAYAMA'), ('ember', 'clef', 'NAOKI', 'SAITO')]
    pw = W // 3
    for i, (en, im, n1, n2) in enumerate(envs):
        at = .1 + i * .28; e = eo3(prog(t, at, at + .4))
        if e <= 0: continue
        sub = ENV[en](t)[:, :]; x0 = i * pw
        panel = np.ascontiguousarray(sub[:, CX - pw // 2:CX + pw // 2 + (W - 3 * pw if i == 2 else 0)])
        pc = np.zeros((H, panel.shape[1], 3), np.float32) + panel
        yo = int((1 - e) * (H if i % 2 == 0 else -H))
        sl = np.roll(pc, yo, 0)
        c[:, x0:x0 + panel.shape[1]] = sl
    for i, (en, im, n1, n2) in enumerate(envs):
        at = .3 + i * .28; e = eo3(prog(t, at, at + .4)); x = pw * i + pw / 2
        if e <= 0: continue
        hh = 500; c, q = card3d(c, im + '.png', x, lerp(1300, 860, e) + 10 * math.sin(t * 1.3 + i), hh, .15 * (1 - i), .05, 0, thick=8, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, at + .3, at + 1.3)))
        a = eo3(prog(t, at + .25, at + .5))
        c = put_c(c, text_rgba(n1, 30, track=4), x, 1170, a); c = put_c(c, text_rgba(n2, 40, track=3), x, 1222, a)
    m = np.zeros((H, W), np.float32)
    for k in (1, 2): cv2.line(m, (k * pw, 0), (k * pw, H), 1., 4)
    c = c * (1 - m[..., None]) + m[..., None] * .96
    return fin(c, t, foot)


SC['trio3'] = S_trio3


# ================================================================ DEBUT vs NOW title slam (diagonal split)
def S_vsT(t, dur=2.2, top='mil03.png', bot='torn.png', foot=('DEBUT VS NOW', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO')):
    c = D.S_split(t, dur, top=top, bot=bot, ttag='DEBUT · 2003', btag='NOW · 2025', bot_at=.35, worldn='noir', foot=('', ''), h=640)
    a = prog(t, .7, .9)
    c = bigtext(c, 'DEBUT', CX, 760, a, size=150, track=8); c = bigtext(c, 'VS NOW', CX, 930, prog(t, .85, 1.05), size=150, track=8)
    f = (1 - prog(t, .9, 1.2)) * (t >= .9)
    if f > 0: c = np.roll(c, int(10 * f * math.sin(t * 95)), 0)
    return footer(c, foot[0], foot[1])


SC['vsT'] = S_vsT


# ================================================================ chapter cards: number + name + their NOW card in their world
def S_chap3(t, dur=1.6, num='01', n1='KOUKI', n2='SAITOU', sub='POKÉMON TCG · SINCE 2003', env='storm', img='torn.png', ch=None, foot=('', '')):
    c = ENV[env](t) * .8
    p = ease(t / dur); e = eo3(prog(t, 0, .4))
    o = cache('ch' + num, lambda: D.outline_text(num, 700, 6)); c = put_rgba(c, o, 330 + 40 * p, 640, .6 * e)
    c, q = card3d(c, img, lerp(1100, 760, e), 760 + 10 * math.sin(t), 820, -.42 + .1 * p, .06, .06, thick=12, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .2, 1.4)))
    c = D.bottom_dark(c, 1100, 1700, .92)
    c = put_c(c, text_rgba(n1, 54, track=8), CX, 1250, eo3(prog(t, .12, .4)))
    c = put_c(c, text_rgba(n2, 118, track=6), CX, 1350, eo3(prog(t, .2, .48)))
    c = chipT(c, sub, CX, 1462, eo3(prog(t, .35, .6)), 28)
    c = flash(c, CX, 860, 1 - prog(t, 0, .3), 600, 900, .4)
    return fin(c, t, foot, ch)


SC['chap3'] = S_chap3


# ================================================================ year odometer over a world, cards dealt after it lands
def S_yearO(t, dur=2.5, env='pasture', y0=1999, y1=2003, roll=(.05, 1.0), cards=(), tagtxt='AQUAPOLIS · 2003', foot=('', ''), ch=None, gray=True):
    c = ENV[env](t) * .85
    v = lerp(y0, y1, ease(prog(t, *roll)))
    c = D.odometer(c, v, CX, 520, 230)
    f = (1 - prog(t, roll[1], roll[1] + .3)) * (t >= roll[1])
    if f > 0: c = flash(c, CX, 520, f, 600, 300, .6)
    c = chipT(c, tagtxt, CX, 720, eo3(prog(t, roll[1], roll[1] + .25)), 32)
    for i, (img, at, x, yaw) in enumerate(cards):
        e = eo3(prog(t, at, at + .4))
        if e > 0:
            hh = 720; im = rgba(img, hh)
            if gray: k = prog(t, at + .3, at + .9); im = bw(im, 1.15) * (1 - k) + im * k
            c, _ = card3d(c, None, x, lerp(1700, 1120, e) + 8 * math.sin(t + i), hh, yaw, .05, yaw * .2, img=im, thick=10, shadow=.7)
    return fin(c, t, foot, ch)


SC['yearO'] = S_yearO


# ================================================================ debut fan: two small cards land, the debut card rises big with a stamp
def S_debut(t, dur=2.4, env='pasture', side=('oct.png', 'rap.png'), side_at=(.05, .45), hero='mil03.png', hero_at=1.25, stamp='DEBUT · 2003', foot=('', ''), ch=None):
    c = ENV[env](t)
    for i, (im, at) in enumerate(zip(side, side_at)):
        e = eo3(prog(t, at, at + .35)); dim = 1 - .45 * prog(t, hero_at, hero_at + .4)
        if e > 0:
            x = [300, 780][i]
            c2, _ = card3d(c.copy(), im, lerp(x + (-500 if i == 0 else 500), x, e), 920, 640, [.35, -.35][i], .05, [-.1, .1][i], thick=10, shadow=.7)
            c = c * (1 - dim) + c2 * dim if dim < 1 else c2
    e = eo3(prog(t, hero_at, hero_at + .4))
    if e > 0:
        c = c * (1 - .35 * e)
        c, q = card3d(c, hero, CX, lerp(1700, 960, e) + 6 * math.sin(t), lerp(900, 980, prog(t, hero_at, dur)), lerp(.3, -.05, prog(t, hero_at, dur)), .04, 0, thick=12, shadow=.75, sweep=lerp(-.3, 1.3, prog(t, hero_at + .2, dur)))
        c = rim(c, q, WARM, .5)
        c = put_stamp(c, stamp, 760, 1350, t, hero_at + .35, rot=-9, size=60, col=O.RED, seed=4)
    return fin(c, t, foot, ch)


SC['debut'] = S_debut


# ================================================================ same Pokémon, 22 years apart
def S_pair2(t, dur=1.9, a='mil03.png', b='mil25.png', ta='2003 · AQUAPOLIS', tb='2025 · MEGA EVOLUTION', b_at=.35, stamp='SAME POKÉMON', foot=('', ''), ch=None):
    c = env_pasture(t) * .75
    ea = eo3(prog(t, 0, .35)); eb = eo3(prog(t, b_at, b_at + .35))
    c, _ = card3d(c, a, lerp(-200, 300, ea), 930, 680, .28, .05, -.05, img=bw(rgba(a, 680), 1.15) if t > b_at + .2 else None, thick=10, shadow=.7)
    if eb > 0:
        c, q = card3d(c, b, lerp(1300, 780, eb), 930, 720, -.28, .05, .05, thick=10, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, b_at + .2, dur)))
        c = rim(c, q, WARM, .6)
    c = chipT(c, ta, 300, 1350, ea, 26); c = chipT(c, tb, 780, 1350, eb, 26)
    c = put_stamp(c, stamp, CX, 520, t, b_at + .5, rot=-6, size=62, col=O.RED, seed=2)
    return fin(c, t, foot, ch)


SC['pair2'] = S_pair2


# ================================================================ time machine 2003 -> 2025
def S_tm2(t, dur=2.1, y0=2003, y1=2025, cards=(('mil03.png', .5, 2003), ('char.png', .9, 2003), ('mario.png', 1.3, 2016)), foot=('', ''), ch=None):
    c = D.S_tm(t, dur, y0=y0, y1=y1, roll=(.05, 1.75), cards=cards, foot=foot)
    c = bigtext(c, '+22 YEARS', CX, 1450, prog(t, 1.75, 1.95), size=84)
    return hud(c, t, ch)


SC['tm2'] = S_tm2


# ================================================================ big hint: "biggest card this year" storm build-up (calm -> storm)
def S_build(t, dur=1.9, foot=('', ''), ch=None, txt='HIS BIGGEST', txt2='RECENT CARD'):
    c = env_storm(t * 1.6)
    c = lightning(c, t, .25, 41, 300, 640); c = lightning(c, t, 1.2, 77, 760, 420)
    c = bigtext(c, txt, CX, 820, prog(t, .3, .5), size=110); c = bigtext(c, txt2, CX, 960, prog(t, .45, .65), size=110)
    sh = shuchusen(t, CX, 880); c = screen(c, (sh if sh.ndim == 3 else sh[..., None]) * .25)
    return fin(c, t, foot, ch)


SC['build'] = S_build


# ================================================================ "Sekarang?" glitch slam
def S_now(t, dur=1.0, env='neon', txt='NOW?', foot=('', ''), ch=None):
    c = ENV[env](t)
    e = prog(t, .02, .18); c = bigtext(c, txt, CX, 880, e, size=260, track=10)
    if t < .35:
        k = int(t * 40) % 3; sh = [(-14, 0), (10, 4), (0, -8)][k]
        c[..., 0] = np.roll(c[..., 0], sh[0], 1); c[..., 2] = np.roll(c[..., 2], sh[1] - 6, 1)
    return fin(c, t, foot, ch)


SC['now'] = S_now


# ================================================================ stage: spotlights hunt, card backs wait
def S_stageIntro(t, dur=2.7, foot=('', ''), ch=None):
    c = env_stage(t)
    c = bigtext(c, 'MOST WANTED', CX, 560, prog(t, .3, .5), size=104)
    c = bigtext(c, 'TRAINER CARDS', CX, 680, prog(t, .45, .65), size=70)
    for i, x in enumerate([260, 540, 820]):
        e = eo3(prog(t, .2 + i * .15, .6 + i * .15)); hh = 560
        im = cache('cback', _cardback)
        if e > 0: c, q = card3d(c, None, x, lerp(1700, 1080, e) + 6 * math.sin(t + i), hh, (1 - i) * .25 + .1 * math.sin(t * 1.3 + i), .06, 0, img=cv2.resize(im, (int(hh * .716), hh)), thick=8, shadow=.7)
    return fin(c, t, foot, ch)


def _cardback():
    w, h = 716, 1000; im = np.zeros((h, w, 4), np.float32)
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (0, 0), (w - 1, h - 1), 1., -1)
    im[..., :3] = .08; im[..., 3] = m
    b = np.zeros((h, w), np.float32); cv2.rectangle(b, (24, 24), (w - 25, h - 25), 1., 6); im[..., :3] += b[..., None] * .85
    q = text_rgba('?', 420); qh, qw = q.shape[:2]; y0, x0 = (h - qh) // 2, (w - qw) // 2
    im[y0:y0 + qh, x0:x0 + qw, :3] = over(im[y0:y0 + qh, x0:x0 + qw, :3], q, q[..., 3:4])
    return im


SC['stageIntro'] = S_stageIntro


# ================================================================ outro grid: 3 debut cards over 3 now cards
def S_grid(t, dur=1.4, top=('mil03', 'magby', 'arc'), bot=('torn', 'belli', 'clef'), foot=('DEBUT VS NOW', 'KOUKI SAITOU · AKIRA KOMAYAMA · NAOKI SAITO')):
    c = env_stage(t, 3, .6)
    for r, row in enumerate((top, bot)):
        for i, nm in enumerate(row):
            at = .05 + (r * 3 + i) * .08; e = eo3(prog(t, at, at + .3)); x = 220 + i * 320; y = [640, 1150][r]
            if e > 0:
                im = rgba(nm + '.png', 430)
                c, _ = card3d(c, None, x, lerp(y + 400, y, e), 430, .08 * (i - 1), .04, 0, img=im, thick=8, shadow=.7, alpha=e)
    c = chipT(c, 'DEBUT', CX, 380, eo3(prog(t, .1, .3)), 30); c = chipT(c, 'NOW', CX, 895, eo3(prog(t, .35, .55)), 30)
    return fin(c, t, foot)


SC['grid'] = S_grid


# ================================================================ comment prompt
def S_comment(t, dur=1.3, foot=('SPILL IN THE COMMENTS', 'KARD AVENUE')):
    c = S2.S_fpv(t + 2.0, 4.0, loupe_at=99, found_at=99, bare=True) * .55
    a = eo3(prog(t, .05, .25))
    c = _textbox(c, t, 'SPILL IT!', sub='TELL US IN THE COMMENTS', at=0., col=(255, 216, 77))
    for i, (msg, at) in enumerate((('KOUKI TORNADUS!!', .2), ('I HAVE THE BELLIBOLT SAR', .45), ('HILDA SAR <3', .7))):
        e = eo3(prog(t, at, at + .2))
        c = chipT(c, msg, CX + (i - 1) * 40, 900 + i * 110, e, 32)
    return footer(c, foot[0], foot[1])


SC['comment'] = S_comment


# ================================================================ cartoon first-person pack rip (White Flare, then Ascended Heroes)
SKIN = np.array([.95, .78, .64], np.float32); SKIN_D = np.array([.80, .58, .45], np.float32); INK = np.array([.07, .05, .05], np.float32)


def warp_rgba(im, cx, cy, ang=0., sc=1.):
    h, w = im.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))


def lay(c, L, a=1.):
    return c * (1 - L[..., 3:4] * a) + L[..., :3] * L[..., 3:4] * a


def hand(c, x, y, ang, side=1, k=1.):
    """cartoon hand pinching a pack edge: palm behind, thumb in front (thick ink outline, soft shading)"""
    m = np.zeros((H, W), np.float32); th = np.zeros((H, W), np.float32)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    R = lambda dx, dy: (int(x + dx * ca - dy * sa), int(y + dx * sa + dy * ca))
    cv2.ellipse(m, R(side * 70, -10), (120, 95), ang, 0, 360, 1., -1, cv2.LINE_AA)            # palm
    for i in range(3): cv2.ellipse(m, R(side * (-10 - i * 4), -70 + i * 48), (70, 26), ang + side * 8, 0, 360, 1., -1, cv2.LINE_AA)   # fingers
    cv2.ellipse(m, R(side * 150, 60), (90, 120), ang + side * 20, 0, 360, 1., -1, cv2.LINE_AA)  # wrist
    cv2.ellipse(th, R(side * 10, 10), (62, 30), ang - side * 25, 0, 360, 1., -1, cv2.LINE_AA)  # thumb (front)
    def paint(c, mk):
        ol = cv2.dilate(mk, np.ones((11, 11), np.uint8)) - mk
        sh = np.clip((gy - y) / 160, -1, 1)[..., None] * .5 + .5
        col = SKIN * (1 - sh * .25) + SKIN_D * sh * .25
        c = c * (1 - mk[..., None] * k) + col * mk[..., None] * k
        return c * (1 - ol[..., None] * k) + INK * ol[..., None] * k
    return paint, m, th


def S_rip(t, dur=2.9, packs=(('pack_wf.png', ('galv', 'hilda'), 'WHITE FLARE', 0., 1.0, 1.45), ('pack_ah.png', ('belli', 'clef'), 'ASCENDED HEROES', 1.55, 1.9, 2.25)),
          foot=('WHITE FLARE · ASCENDED HEROES', 'POKÉMON TCG · 2025–2026')):
    c = env_neon(t) * .55
    c = motes(c, t, 4, 80, .5)
    for pi, (pk, cards, name, t_in, t_rip, t_lab) in enumerate(packs):
        nxt = packs[pi + 1][3] if pi + 1 < len(packs) else 99
        if t < t_in or t > nxt + .35: continue
        e_in = eo3(prog(t, t_in, t_in + .3)); e_out = eo3(prog(t, nxt, nxt + .3))
        ox = lerp(900, 0, e_in) - 1000 * e_out
        P = rgba(pk, 1100); ph, pw = P.shape[:2]; cut = int(ph * .075)
        body = P.copy(); body[:cut, :, 3] = 0
        top = P.copy(); top[cut:, :, 3] = 0
        # jagged tear line
        for x in range(0, pw, 14):
            j = 10 if (x // 14) % 2 else -6
            body[cut:cut + max(0, j), x:x + 14, 3] = 0
        wob = 2.5 * math.sin(t * 7) * (1 - prog(t, t_rip, t_rip + .2))
        cx, cy = CX + ox, 940 + 10 * math.sin(t * 1.5)
        r = eo3(prog(t, t_rip, t_rip + .35))
        def cardsL(c, front):
            for i, nm in enumerate(cards):
                q = prog(t, t_rip + .12 + i * .1, t_rip + .7 + i * .1)
                if q <= 0 or (q >= .45) != front: continue
                o = i - (len(cards) - 1) / 2; u = eo3(q); hh = lerp(480, 720, u); xx = cx + o * lerp(0, 330, u); yy = lerp(cy - 150, 700 - i * 30, u)
                c, _ = card3d(c, nm + '.png', xx, yy, hh, o * .3 * (1 - u), .1 * (1 - u), o * .2, thick=8, shadow=.5, alpha=min(1, q * 4) * (1 - e_out))
            return c
        c = cardsL(c, False)
        sh = warp_rgba(np.dstack([np.zeros((ph, pw, 3), np.float32), body[..., 3]]), cx + 26, cy + 40, wob)
        c = c * (1 - cv2.GaussianBlur(sh[..., 3], (0, 0), 24)[..., None] * .6)
        c = lay(c, warp_rgba(body, cx, cy, wob))
        # left hand holds the pack body; right hand tears the top strip away
        tx, ty = cx - pw / 2 + 40, cy - ph / 2 + cut + 70
        paint, m, th = hand(c, tx - 40, ty, -8, -1)
        c = paint(c, m); 
        tsx = cx + lerp(0, 300, r); tsy = cy - ph / 2 + cut / 2 - lerp(0, 240, r); ta = wob + lerp(0, -24, r)
        c = lay(c, warp_rgba(top, tsx, tsy + ph / 2 - cut / 2, ta), 1 - prog(t, t_rip + .5, t_rip + .7))
        paint2, m2, th2 = hand(c, tsx + pw / 2 - 40, tsy + 10, ta + 8, 1)
        c = paint2(c, m2); c = paint(c, th); c = paint2(c, th2)
        # foil spark along the tear
        f = 1 - prog(t, t_rip, t_rip + .35)
        if t >= t_rip and f > 0:
            sp = np.zeros((H, W), np.float32); y0 = int(cy - ph / 2 + cut)
            cv2.line(sp, (int(cx - pw / 2), y0), (int(cx + pw / 2), y0), 1., 6)
            rg = np.random.default_rng(int(t * 30))
            for _ in range(40):
                a_ = rg.uniform(3.4, 6.0); L = rg.uniform(40, 260) * (1 - f * .3); x0 = rg.uniform(cx - pw / 2, cx + pw / 2)
                cv2.line(sp, (int(x0), y0), (int(x0 + L * math.cos(a_)), int(y0 + L * math.sin(a_))), 1., 2, cv2.LINE_AA)
            c = screen(c, (cv2.GaussianBlur(sp, (0, 0), 9) * 1.6 + sp)[..., None] * np.array([1., .95, .75], np.float32) * f)
            c = flash(c, cx, y0, f, 500, 260, .35)
        c = cardsL(c, True)
        c = chipT(c, name, CX, 300, eo3(prog(t, t_lab, t_lab + .2)) * (1 - e_out), 40)
    return fin(c, t, foot)


SC['rip'] = S_rip


# ================================================================ cartoon storm over the pasture: windmill spins, a tornado funnel forms
def _windmill(c, t, x, y, s=1., spin=1.):
    m = np.zeros((H, W), np.float32); ol = np.zeros((H, W), np.float32)
    tower = np.int32([[x - 34 * s, y], [x + 34 * s, y], [x + 16 * s, y - 260 * s], [x - 16 * s, y - 260 * s]])
    cv2.fillPoly(m, [tower], 1.); cv2.polylines(ol, [tower], True, 1., 6, cv2.LINE_AA)
    hx, hy = x, y - 260 * s; a0 = t * spin
    for k in range(4):
        a = a0 + k * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        bl = np.int32([[hx + ca * 10 * s, hy + sa * 10 * s], [hx + (ca * 190 - sa * 26) * s, hy + (sa * 190 + ca * 26) * s], [hx + (ca * 200 + sa * 14) * s, hy + (sa * 200 - ca * 14) * s]])
        cv2.fillPoly(m, [bl], 1.); cv2.polylines(ol, [bl], True, 1., 5, cv2.LINE_AA)
    cv2.circle(m, (int(hx), int(hy)), int(16 * s), 1., -1); cv2.circle(ol, (int(hx), int(hy)), int(16 * s), 1., 4)
    c = c * (1 - m[..., None]) + np.array([.80, .76, .70], np.float32) * m[..., None]
    return c * (1 - ol[..., None]) + INK * ol[..., None]


def _funnel(c, t, x, ytop, ybot, grow):
    if grow <= 0: return c
    m = np.zeros((H, W), np.float32); ol = np.zeros((H, W), np.float32); n = 12
    for i in range(n):
        u = i / (n - 1); yy = lerp(ytop, lerp(ytop, ybot, grow), u)
        rx = lerp(300, 40, u ** .8) * (.7 + .3 * grow); xx = x + 40 * math.sin(t * 3 + u * 5) * u
        ph = (t * 9 + i * .7) % 6.28
        cv2.ellipse(m, (int(xx), int(yy)), (int(rx), int(rx * .22)), 0, 0, 360, 1., -1, cv2.LINE_AA)
        cv2.ellipse(ol, (int(xx), int(yy)), (int(rx), int(rx * .22)), 0, math.degrees(ph), math.degrees(ph) + 200, 1., 4, cv2.LINE_AA)
    sh = np.clip((gx - x) / 300, -1, 1) * .5 + .5
    col = np.array([.52, .55, .52], np.float32) * (1 - .35 * sh[..., None])
    c = c * (1 - m[..., None] * .95) + col * m[..., None] * .95
    return c * (1 - ol[..., None] * .8) + INK * ol[..., None] * .8


def S_stormfield(t, dur=1.85, foot=('', ''), ch=None, txt='HIS BIGGEST', txt2='RECENT CARD'):
    d = eo3(prog(t, 0, 1.0))
    c = env_pasture(t)
    sky = np.array([.20, .24, .22], np.float32) * (1 - gy[..., None] / H * .4)
    k = (d * (gy < 1000) * .85)[..., None]
    c = c * (1 - k) + sky * k
    c = c * (1 - .35 * d)
    cl = cache('sf_cl', lambda: _noise(17, 3, 2))
    cm = np.roll(np.clip(cl - .45, 0, 1) * 2, int(t * 160), 1) * (gy < 760) * d
    c = c * (1 - cm[..., None] * .6) + np.array([.30, .32, .30], np.float32) * cm[..., None] * .6
    c = _windmill(c, t, 840, 1030, .9, spin=lerp(1.5, 14, d))
    c = _funnel(c, t, 380, 640, 1120, prog(t, .3, 1.4))
    c = S2.leaves(c, t * 2.5, seed=21, n=26, k=1.)
    c = lightning(c, t, .25, 41, 300, 640); c = lightning(c, t, 1.25, 77, 760, 420)
    c = bigtext(c, txt, CX, 470, prog(t, .3, .5), size=96); c = bigtext(c, txt2, CX, 585, prog(t, .45, .65), size=96)
    return fin(c, t, foot, ch)


SC['stormfield'] = S_stormfield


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
