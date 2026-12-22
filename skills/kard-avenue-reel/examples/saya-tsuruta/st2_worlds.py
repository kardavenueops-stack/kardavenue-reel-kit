"""st2_worlds.py - Video 30 v2: themed hide-and-seek worlds (each line gets its own drawn scene, particles, depth).
Chain: worlds <- op16_worlds <- cf_worlds <- st_worlds <- st2_worlds.   python3 st2_worlds.py NAME OUTDIR [--part k/n] [t ...]"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, screen, card3d, text_rgba, put_rgba, over,
                    bg_noir, bg_ink, bg_studio, shuchusen, vignette, grain, cache, footer, noise, A)
import op16_worlds as O
from op16_worlds import label, flash, put_stamp, mhit
import cf_worlds as CF
from cf_worlds import CX, CY, eio, bigtext, chip, _print_img, _src, _loupe
import st_worlds as ST

WARM = np.array([1.0, .93, .80], np.float32)
SC = dict(ST.SC)


# ---------------------------------------------------------------- shared layers
def motes(c, t, seed=1, n=90, k=.55, drift=(8, -22), size=(1.5, 5.5), col=WARM):
    """drifting bokeh dust in depth (near ones bigger + softer)"""
    P = cache(f'mo{seed}{n}', lambda: np.random.default_rng(seed).uniform(0, 1, (n, 5)).astype(np.float32))
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, y, z, ph, fl in P:
        r = lerp(size[0], size[1], z) / 2
        xx = (x * W + drift[0] * t * (.4 + z) + 30 * math.sin(t * .7 + ph * 6)) % W / 2
        yy = (y * H + drift[1] * t * (.4 + z)) % H / 2
        a = (.35 + .65 * z) * (.6 + .4 * math.sin(t * 2 + fl * 9))
        cv2.circle(m, (int(xx), int(yy)), max(1, int(r)), float(a), -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.2), (W, H))
    return screen(c, m[..., None] * col * k)


def lamp(c, x, y, rx=700, ry=800, k=.35, col=WARM):
    return screen(c, np.exp(-((gx - x) / rx) ** 2 - ((gy - y) / ry) ** 2)[..., None] * col * k)


def snowfall(c, t, seed=3, n=260, k=1., speed=1.):
    P = cache(f'sn{seed}{n}', lambda: np.random.default_rng(seed).uniform(0, 1, (n, 4)).astype(np.float32))
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, y, z, ph in P:
        yy = (y * H + t * speed * (60 + 260 * z)) % H; xx = (x * W + 40 * math.sin(t * (.6 + z) + ph * 6)) % W
        cv2.circle(m, (int(xx / 2), int(yy / 2)), max(1, int(.6 + 3.2 * z ** 2)), float(.45 + .55 * z), -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), .8), (W, H))
    return screen(c, m[..., None] * k)


def leaves(c, t, seed=5, n=34, k=1.):
    P = cache(f'lv{seed}{n}', lambda: np.random.default_rng(seed).uniform(0, 1, (n, 5)).astype(np.float32))
    for x, y, z, ph, s in P:
        yy = (y * H + t * (80 + 220 * z)) % (H + 200) - 100; xx = (x * W + 90 * math.sin(t * (1 + z) + ph * 6) + t * 40) % W
        L = int(14 + 40 * z ** 1.5); ang = (t * (60 + 120 * s) + ph * 360) % 360
        sq = abs(math.cos(math.radians(ang * 1.3)))
        col = np.array([.16, .26, .17], np.float32) * (.6 + .8 * z) + .03
        m = np.zeros((H, W), np.float32)
        cv2.ellipse(m, (int(xx), int(yy)), (L, max(2, int(L * .42 * sq + 2))), ang, 0, 360, 1., -1, cv2.LINE_AA)
        if z < .35: m = cv2.GaussianBlur(m, (0, 0), 3)
        if z > .85: m = cv2.GaussianBlur(m, (0, 0), 4)
        c = c * (1 - m[..., None] * k) + col * m[..., None] * k
    return c


def finish(c, t, foot, mo=True, v=.55, seed=1):
    if mo: c = motes(c, t, seed)
    c = grain(vignette(c, v), t)
    return footer(c, foot[0], foot[1])


def card_quad_loupe(c, img, q, sx, sy, r, zm, a, lx=None, ly=None):
    """loupe over a card drawn by card3d (q = its screen quad); source px of the flat image"""
    src, _ = _src(img); h_, w_ = src.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q.astype(np.float32))
    x, y = cv2.perspectiveTransform(np.float32([[[sx, sy]]]), Hm)[0, 0]
    k = np.linalg.norm(cv2.perspectiveTransform(np.float32([[[sx + 50, sy]]]), Hm)[0, 0] - (x, y)) / 50
    return _loupe(c, src, k, x if lx is None else lx, y if ly is None else ly, sx, sy, r, zm, a), (x, y)


def chipT(c, txt, x, y, a, size=30):
    """white pill with the label optically centred (tight text box, even padding)"""
    if a <= 0: return c
    tx = text_rgba(txt, size, fill=(10, 10, 10), track=4); al = tx[..., 3]
    ys = np.where(al.max(1) > .05)[0]; xs = np.where(al.max(0) > .05)[0]; tx = tx[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    th, tw = tx.shape[:2]; padx, pady = int(size * .9), int(size * .5); ph, pw = th + 2 * pady, tw + 2 * padx
    m = np.zeros((ph, pw), np.float32); r = ph // 2
    cv2.rectangle(m, (r, 0), (pw - r, ph - 1), 1., -1); cv2.circle(m, (r, r), r, 1., -1, cv2.LINE_AA); cv2.circle(m, (pw - r - 1, r), r, 1., -1, cv2.LINE_AA)
    pill = np.zeros((ph, pw, 4), np.float32); pill[..., :3] = .96; pill[..., 3] = m
    pill[pady:pady + th, padx:padx + tw, :3] = over(pill[pady:pady + th, padx:padx + tw, :3], tx, tx[..., 3:4])
    sh = pill.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 8) * .7
    e = eo3(min(1, a)); s_ = lerp(.6, 1, e)
    c = put_rgba(c, sh, x + 3, y + 7, e, s_); return put_rgba(c, pill, x, y, e, s_)


# ---------------------------------------------------------------- 1 hook / 15 end: binder under a warm desk lamp
def S_binderL(t, **kw):
    foot = kw.pop('foot', ('', '')); kw['foot'] = ('', '')
    c = ST.S_binderST(t, **kw)
    c = lamp(c, 300, 420, 650, 700, .28)
    c = motes(c, t, 2, 110, .7)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- tease / Goodra / Wooper: evid with a drawn environment
def _env_desk(t):
    c = cache('env_desk', lambda: (lambda b: b * (.5 + .5 * noise(H, W, 220, 4)[..., None]))(np.full((H, W, 3), [.10, .085, .07], np.float32)))
    return lamp(c, 260, 300, 800, 900, .30)


def _env_cave(t):
    def mk():
        rng = np.random.default_rng(12); c = np.zeros((H, W, 3), np.float32) + np.array([.035, .05, .05], np.float32)
        n = noise(H, W, 160, 7)[..., None]; c = c + n * np.array([.05, .08, .08], np.float32)
        for k in range(26):   # stalactites (top) + stalagmites (bottom), two depth layers
            x = rng.uniform(-40, W + 40); w = rng.uniform(40, 130); L = rng.uniform(200, 620); d = rng.uniform(.4, 1)
            col = np.array([.02, .028, .03], np.float32) * (1.6 - d)
            if k % 2 == 0: pts = np.int32([[x - w, -10], [x + w, -10], [x + rng.uniform(-15, 15), L * d]])
            else: pts = np.int32([[x - w, H + 10], [x + w, H + 10], [x + rng.uniform(-15, 15), H - L * .7 * d]])
            m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1., cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 6 * (1.2 - d) + .5)[..., None]
            c = c * (1 - m) + col * m
        return c
    c = cache('env_cave', mk).copy()
    c = screen(c, np.exp(-((gx - CX) / 600) ** 2 - ((gy - CY) / 700) ** 2)[..., None] * np.array([.10, .22, .20], np.float32))
    mist = cache('cave_mist', lambda: noise(H, W * 2, 260, 8))
    off = int(t * 40) % W; c = screen(c, mist[:, off:off + W][..., None] * np.array([.10, .16, .15], np.float32) * .6)
    for i in range(7):   # water drips
        x = 90 + i * 150 + 30 * math.sin(i * 7); ph = (t * .9 + i * .37) % 1.6
        if ph < 1.0:
            y = 200 + ph ** 2 * 1500; c = np.ascontiguousarray(c, np.float32); cv2.circle(c, (int(x), int(y)), 5, (.55, .75, .72), -1, cv2.LINE_AA)
    return c


def _env_swamp(t):
    def mk():
        c = np.zeros((H, W, 3), np.float32) + np.array([.04, .05, .045], np.float32)
        c = c + noise(H, W, 200, 21)[..., None] * np.array([.05, .07, .05], np.float32)
        rng = np.random.default_rng(4)
        for k in range(40):   # reeds
            x = rng.uniform(0, W); top = rng.uniform(1150, 1500); d = rng.uniform(.3, 1)
            c = np.ascontiguousarray(c, np.float32); cv2.line(c, (int(x), H), (int(x + rng.uniform(-30, 30)), int(top)), tuple(float(v) for v in np.array([.03, .06, .035]) * (1.5 - d)), int(3 + 5 * d), cv2.LINE_AA)
        return c
    c = cache('env_swamp', mk).copy()
    for i in range(6):   # ripples on the water
        ph = (t * .6 + i * .31) % 1.4; r = int(30 + ph * 260); a = max(0, 1 - ph / 1.4) * .5
        m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(120 + i * 170), int(1500 + 60 * math.sin(i))), (r, int(r * .28)), 0, 0, 360, float(a), 2, cv2.LINE_AA)
        c = screen(c, m[..., None] * np.array([.7, .8, .75], np.float32))
    return motes(c, t, 31, 40, .9, drift=(14, -6), size=(2, 7), col=np.array([.85, 1., .6], np.float32))   # fireflies


ENVS = {'desk': _env_desk, 'cave': _env_cave, 'swamp': _env_swamp}


def S_evidE(t, env='desk', roll_out=None, foot=('', ''), **kw):
    orig = CF.cache
    e = ENVS[env](t)
    CF.cache = lambda k, mk: e / .85 if k == 'evid_bg' else orig(k, mk)
    try: c = CF.S_evid(t, foot=('', ''), **kw)
    finally: CF.cache = orig
    if roll_out:   # dashed circle rolling out past the frame edge (no drawn IP object, just an outline)
        t0, x0, y0, x1, y1, r = roll_out; u = eio(prog(t, t0, t0 + 1.4))
        if t >= t0:
            x, y = lerp(x0, x1, u), lerp(y0, y1, u) - 60 * math.sin(math.pi * u); a = eo3(prog(t, t0, t0 + .2))
            m = np.zeros((H, W), np.float32); n = 14; rot = u * 6
            for i in range(n):
                a0 = math.degrees(rot) + i * 360 / n
                cv2.ellipse(m, (int(x), int(y)), (r, r), 0, a0, a0 + 360 / n * .55, 1., 6, cv2.LINE_AA)
            c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 1)] * 3), a)
            tail = np.zeros((H, W), np.float32); cv2.line(tail, (int(x0), int(y0)), (int(x - r), int(y)), 1., 3, cv2.LINE_AA)
            c = screen(c, np.dstack([cv2.GaussianBlur(tail, (0, 0), 2)] * 3), .25 * a)
    c = motes(c, t, 7, 60, .45)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 3 name: polaroid on a sketch desk + ID panel
def _sketch_paper(seed=3, w=W, h=H, tone=(.86, .85, .82)):
    rng = np.random.default_rng(seed); p = np.zeros((h, w, 3), np.float32) + np.array(tone, np.float32)
    p = p * (.92 + .08 * noise(h, w, 90, seed)[..., None])
    for y in range(40, h, 46): cv2.line(p, (0, y), (w, y), (.78, .80, .82), 1, cv2.LINE_AA)
    for k in range(26):   # loose pencil strokes
        pts = np.cumsum(rng.normal(0, 14, (18, 2)), 0) + rng.uniform([0, 0], [w, h])
        cv2.polylines(p, [np.int32(pts)], False, tuple([.45 + rng.uniform(0, .2)] * 3), 2, cv2.LINE_AA)
    return p


def _pencil(c, x, y, ang, L=520):
    m = np.zeros((H, W), np.float32); dx, dy = math.cos(ang), math.sin(ang)
    p0 = (x, y); p1 = (x + dx * L, y + dy * L); p2 = (p1[0] + dx * 60, p1[1] + dy * 60)
    sh = np.zeros((H, W), np.float32); cv2.line(sh, (int(p0[0] + 20), int(p0[1] + 30)), (int(p2[0] + 20), int(p2[1] + 30)), 1., 30); c = c * (1 - .45 * cv2.GaussianBlur(sh, (0, 0), 12)[..., None])
    cv2.line(m, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), 1., 26, cv2.LINE_AA)
    c = c * (1 - m[..., None]) + np.array([.08, .08, .085], np.float32) * m[..., None]
    hl = np.zeros((H, W), np.float32); cv2.line(hl, (int(p0[0] - 5 * dy), int(p0[1] + 5 * dx)), (int(p1[0] - 5 * dy), int(p1[1] + 5 * dx)), 1., 4, cv2.LINE_AA)
    c = screen(c, hl[..., None] * .35)
    tip = np.zeros((H, W), np.float32); cv2.fillPoly(tip, [np.int32([[p1[0] - 13 * dy, p1[1] + 13 * dx], [p1[0] + 13 * dy, p1[1] - 13 * dx], p2])], 1., cv2.LINE_AA)
    return c * (1 - tip[..., None]) + np.array([.78, .70, .58], np.float32) * tip[..., None]



def _popout_pol(pol, ph_h, m):
    def mk():
        fh, fw = pol.shape[:2]; hero = _saya_cut(); ex = int(ph_h * .30)
        out = np.zeros((fh + ex, fw, 4), np.float32); out[ex:] = pol
        win = out[ex + m:ex + m + ph_h, m:fw - m]
        g = win[..., :3].mean(2, keepdims=True); win[..., :3] = g * np.array([.55, .52, .5], np.float32) * .8
        s = ph_h * 1.22 / hero.shape[0]; hr = cv2.resize(hero, None, fx=s, fy=s)
        # place so her body bottom sits on the photo's bottom edge
        by = ex + m + ph_h; y0 = by - hr.shape[0]; x0 = (fw - hr.shape[1]) // 2 + 8
        al = hr[..., 3].copy(); yy = np.arange(hr.shape[0])[:, None] + y0
        al[yy[:, 0] >= by] = 0                                   # nothing below the photo window
        xx = np.arange(hr.shape[1])[None, :] + x0; inside = (xx >= m) & (xx < fw - m)
        al *= np.where(yy < ex + m, 1., inside)                   # sides clipped inside the window, head free above
        ed = np.clip(cv2.dilate(al, np.ones((7, 7), np.uint8)) - al, 0, 1); ed = cv2.GaussianBlur(ed, (0, 0), 3)
        ys, ye = max(0, y0), min(out.shape[0], y0 + hr.shape[0]); xs, xe = max(0, x0), min(fw, x0 + hr.shape[1])
        sub = out[ys:ye, xs:xe]; hs = hr[ys - y0:ye - y0, xs - x0:xe - x0]; a = al[ys - y0:ye - y0, xs - x0:xe - x0, None]; e = ed[ys - y0:ye - y0, xs - x0:xe - x0, None]
        # soft shadow of her head onto the frame
        sha = cv2.GaussianBlur(al, (0, 0), 10)[ys - y0:ye - y0, xs - x0:xe - x0, None]
        sub[..., :3] *= 1 - .35 * sha * (sub[..., 3:] > 0)
        sub[..., :3] = sub[..., :3] * (1 - a) + hs[..., :3] * a
        sub[..., :3] = 1 - (1 - sub[..., :3]) * (1 - e * .8 * WARM)       # rim light
        sub[..., 3:] = np.maximum(sub[..., 3:], np.maximum(a, e * .8))
        return out
    return cache('popout_pol', mk)

def S_name2(t, dur=3.75, roles=(('ILLUSTRATOR', 2.0), ('GAME FREAK DESIGNER', 2.9)), foot=('SAYA TSURUTA', 'POKÉMON TCG ILLUSTRATOR · GAME FREAK')):
    p = eio(t / dur)
    desk = cache('nm2_desk', lambda: _sketch_paper(3) * .55)
    z = lerp(1.0, 1.08, p); M = cv2.getRotationMatrix2D((CX, CY), lerp(-2, 1, p), z)
    c = cv2.warpAffine(desk, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    c = lamp(c, 760, 380, 600, 700, .25)
    c = _pencil(c, lerp(-60, -40, p), 1480, -.42)
    c = _pencil(c, 1180, lerp(1180, 1160, p), 3.6, 420)
    # polaroid: white frame with thick bottom, tape on top
    ph = rgba('saya.png', 520); fw, fh = ph.shape[1] + 50, ph.shape[0] + 150
    pol3 = np.ones((fh, fw, 3), np.float32) * .96; pol3[25:25 + ph.shape[0], 25:25 + ph.shape[1]] = ph[..., :3]
    pol3 = put_rgba(pol3, text_rgba('SAYA', 40, fill=(40, 40, 44), track=6), fw / 2, 25 + ph.shape[0] + 62)
    pol = np.dstack([pol3, np.ones((fh, fw), np.float32)])
    # pop-out: her cut-out breaks out over the top of the polaroid; photo inside goes moody b/w
    pol = _popout_pol(pol, ph.shape[0], 25)
    e = eo3(prog(t, 0, .45))
    ex = pol.shape[0] - fh
    c, q = card3d(c, None, CX + lerp(30, -10, p), 640 - (1 - e) * 120, pol.shape[0] * .94 * lerp(1.12, 1.0, e), lerp(.18, -.08, p), .08, lerp(-.10, -.05, p), img=pol, thick=2, shadow=.75,
                  sweep=lerp(-.3, 1.3, prog(t, .3, 1.8)))
    tape = np.zeros((60, 200, 4), np.float32); tape[..., :3] = .88; tape[..., 3] = .55; f = ex / pol.shape[0]
    for (A_, B_), ang in (((q[0], q[3]), 38), ((q[1], q[2]), -38)):
        tx_, ty_ = [float(A_[k] + (B_[k] - A_[k]) * f) for k in (0, 1)]
        c = put_rgba(c, cv2.warpAffine(tape, cv2.getRotationMatrix2D((100, 30), ang, 1), (200, 60)), tx_, ty_, e)
    # ID panel
    a = eo3(prog(t, .45, .75))
    c = c * (1 - .55 * a * np.exp(-((gy - 1215) / 190) ** 4)[..., None])
    name = text_rgba('SAYA TSURUTA', 104, track=4); sh = name.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14)
    c = put_rgba(c, sh, CX, 1130, a, lerp(1.5, 1, a)); c = put_rgba(c, name, CX, 1120, a, lerp(1.5, 1, a))
    c = mhit(c, t, .45, .5)
    for i, (r, at) in enumerate(roles): c = chipT(c, r, CX, 1225 + i * 70, eo3(prog(t, at, at + .25)), 34)
    return finish(c, t, foot, v=.5)


# ---------------------------------------------------------------- 4 Lotad: card floating on a drawn pond + 2007 flip
def _pond(t):
    base = cache('pond_b', lambda: np.zeros((H, W, 3), np.float32) + np.array([.04, .09, .10], np.float32))
    n1 = cache('pond_n', lambda: noise(H, W * 2, 120, 33))
    o = int(t * 30) % W; ca = n1[:, o:o + W]; ca2 = n1[:, (W - o) % W:(W - o) % W + W] if (W - o) % W + W <= 2 * W else n1[:, :W]
    caust = np.clip((ca * ca2 - .25) * 3, 0, 1)
    c = base + caust[..., None] * np.array([.10, .20, .20], np.float32)
    rng = np.random.default_rng(8)
    for k in range(9):   # lily pads, slow drift
        x = rng.uniform(0, W) + 12 * math.sin(t * .5 + k); y = rng.uniform(150, H - 150); r = rng.uniform(70, 150); cut = rng.uniform(0, 360)
        m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(x), int(y)), (int(r), int(r * .62)), rng.uniform(-20, 20), cut + 25, cut + 360, 1., -1, cv2.LINE_AA)
        sh = cv2.GaussianBlur(np.roll(m, 14, 0), (0, 0), 8); c = c * (1 - .5 * sh[..., None])
        c = c * (1 - m[..., None]) + np.array([.10, .26, .13], np.float32) * (.8 + .4 * rng.uniform()) * m[..., None]
    for i in range(4):   # rings
        ph = (t * .5 + i * .25) % 1; r = int(40 + ph * 420)
        m = np.zeros((H, W), np.float32); cv2.ellipse(m, (CX, 860), (r, int(r * .55)), 0, 0, 360, float((1 - ph) * .5), 3, cv2.LINE_AA)
        c = screen(c, m[..., None] * np.array([.8, .95, .95], np.float32))
    return c


def S_lotad2(t, dur=3.0, img='lotad.png', year_at=1.3, foot=('LOTAD · SECRET WONDERS 92/132', 'HER FIRST POKÉMON TCG CARD · 2007')):
    c = _pond(t); p = eio(t / dur)
    bob = 10 * math.sin(t * 2.4)
    e = eo3(prog(t, 0, .5))
    c, _ = card3d(c, img, CX, 800 + bob + (1 - e) * 200, lerp(980, 1060, p), .10 * math.sin(t * 1.3), lerp(.42, .30, p), .03 * math.sin(t * 1.7), thick=10, shadow=.75,
                  sweep=lerp(-.3, 1.3, prog(t, .4, 2.2)), glow=(.15, .3, .3))
    a = eo3(prog(t, year_at, year_at + .2)); s = lerp(2.2, 1, a)
    if a > 0 and year_at < 50:
        c = c * (1 - .5 * a * np.exp(-((gy - 1380) / 160) ** 4)[..., None])
        # flip-counter: years roll up to 2007
        yr = 1996 + int(round(11 * eio(prog(t, year_at - .45, year_at)))) if t < year_at else 2007
        tt = text_rgba(str(yr), 200, track=4); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 16)
        c = put_rgba(c, sh, CX, 1390, a, s); c = put_rgba(c, tt, CX, 1380, a, s)
        c = chipT(c, 'FIRST CARD', CX, 1505, eo3(prog(t, year_at + .3, year_at + .55)), 32)
        c = mhit(c, t, year_at, .6)
    return finish(c, t, foot, seed=4)


# ---------------------------------------------------------------- 5 Audino: character-design sheet desk
def S_design(t, dur=4.17, img='audino.png', names=(('AUDINO', 1.1), ('GALVANTULA', 2.3)), stamp_at=3.0, foot=('AUDINO · GALVANTULA', 'POKÉMON DESIGNS BY SAYA TSURUTA')):
    p = eio(t / dur)
    sheet = cache('ds_sheet', lambda: _sketch_paper(9, tone=(.90, .90, .88)))
    M = cv2.getRotationMatrix2D((CX, CY), lerp(3, -1, p), lerp(1.06, 1.14, p)); c = cv2.warpAffine(sheet, M, (W, H), borderMode=cv2.BORDER_REFLECT) * .62
    # blueprint-ish grid header + label
    c = c * (1 - .35 * np.exp(-((gy - 330) / 80) ** 4)[..., None])
    c = label(c, 'CHARACTER DESIGN SHEET', CX, 330, eo3(prog(t, .1, .4)), size=40, track=10)
    # construction circles drawn on (pencil reveal)
    m = np.zeros((H, W), np.float32)
    for i, (x, y, r) in enumerate([(300, 760, 230), (800, 980, 180), (560, 1260, 120)]):
        u = eio(prog(t, .2 + i * .25, 1.2 + i * .25)); cv2.ellipse(m, (x, y), (r, r), -90, 0, 360 * u, 1., 3, cv2.LINE_AA)
    c = c * (1 - .7 * m[..., None])
    c = _pencil(c, lerp(980, 900, p), lerp(1450, 1380, p), 3.9, 380)
    e = eo3(prog(t, 0, .5))
    c, q = card3d(c, img, lerp(520, 540, p), 860 + (1 - e) * 160, lerp(900, 980, p), lerp(-.25, .08, p), .05, lerp(-.06, .02, p), thick=10, shadow=.8, sweep=lerp(-.3, 1.3, prog(t, .4, 2.6)))
    tape = np.zeros((60, 200, 4), np.float32); tape[..., :3] = .9; tape[..., 3] = .55
    c = put_rgba(c, tape, float(q[0][0] + q[1][0]) / 2, float(q[0][1] + q[1][1]) / 2, e)
    for i, (n, at) in enumerate(names): c = chipT(c, n, 300 if i == 0 else 790, 1380, eo3(prog(t, at, at + .25)), 34)
    c = put_stamp(c, 'DESIGNED BY TSURUTA', CX, 1250, t, stamp_at, rot=-8, size=64, col=O.RED, seed=5)
    return finish(c, t, foot, seed=5)


# ---------------------------------------------------------------- 6 storm of her cards + counter
def S_storm(t, dur=3.39, cards=(), n=130, a=.2, b=2.7, foot=('SAYA TSURUTA', '130+ POKÉMON TCG ILLUSTRATIONS')):
    c = CF._swarm_bg(t).copy()
    P = cache('stm_p', lambda: (lambda r: dict(x=r.uniform(-2.2, 2.2, 70), y=r.uniform(-3.0, 3.0, 70), z=r.uniform(.8, 12, 70), a=r.uniform(-40, 40, 70), w=r.uniform(-70, 70, 70)))(np.random.default_rng(3)))
    z = (P['z'] - t * 2.4) % 12 + .7
    for i in np.argsort(-z):
        zi = z[i]; h = 1000 / zi
        if h < 14: continue
        sx = CX + P['x'][i] * 520 / zi * 2.2; sy = CY + P['y'][i] * 520 / zi * 2.2
        if sx < -h or sx > W + h or sy < -h or sy > H + h: continue
        hq = max(12, int(h / 8) * 8); nm = cards[i % len(cards)]
        sp = cache(f'stm_{nm}_{hq}', lambda: rgba(nm, hq).copy())
        sp = CF._rot_sprite(sp, P['a'][i] + P['w'][i] * t * .4).copy(); sp[..., :3] *= np.clip(1.15 - zi / 10, .15, 1)
        if h > 140:
            sh = sp.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 10) * .6; c = put_rgba(c, sh, sx + 14, sy + 22)
        c = put_rgba(c, sp, sx, sy)
    c = c * (1 - .55 * np.exp(-((gy - 1320) / 170) ** 4)[..., None])
    v = int(round(n * eio(prog(t, a, b)))); txt = f'{v}{"+" if t >= b else ""}'
    c = bigtext(c, txt, CX, 1310, eo3(prog(t, a - .1, a + .1)), size=190, track=4)
    c = chipT(c, 'CARD ILLUSTRATIONS', CX, 1450, eo3(prog(t, a + .2, a + .5)), 34)
    if t >= b: c = flash(c, CX, 1310, 1 - prog(t, b, b + .3), 500, 200, .5)
    return finish(c, t, foot, seed=6)


# ---------------------------------------------------------------- 7 Gengar: fog + lightning
def S_fog(t, dur=2.97, img='gengar.png', hit=.12, bolts=(.12, 1.6), foot=('GENGAR · XY8 024/059', 'JAPANESE PRINT · ILLUS. SAYA TSURUTA')):
    c = np.zeros((H, W, 3), np.float32) + .03
    f1 = cache('fog1', lambda: noise(H, W * 2, 300, 41)); f2 = cache('fog2', lambda: noise(H, W * 2, 180, 42))
    o1 = int(t * 60) % W; o2 = int(W - (t * 35) % W) % W
    c = screen(c, f1[:, o1:o1 + W][..., None] * .22); c = screen(c, f2[:, o2:o2 + W][..., None] * .12)
    L = max([(1 - prog(t, b, b + .25)) * (t >= b) for b in bolts] + [0])
    if L > 0:
        c = screen(c, np.full((H, W, 1), .35 * L, np.float32))
        m = np.zeros((H, W), np.float32); rng = np.random.default_rng(int(bolts.index(max([b for b in bolts if t >= b])) * 7 + 3))
        pts = [(rng.uniform(100, 980), 0)]
        while pts[-1][1] < 900: pts.append((pts[-1][0] + rng.uniform(-90, 90), pts[-1][1] + rng.uniform(50, 120)))
        cv2.polylines(m, [np.int32(pts)], False, 1., 4, cv2.LINE_AA); c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 2) + cv2.GaussianBlur(m, (0, 0), 18) * 2] * 3), L)
    e = eo3(prog(t, 0, .14)); p = eio(t / dur)
    c, _ = card3d(c, img, CX, 880 - (1 - e) * 900, lerp(1030, 1150, p), lerp(.35, -.10, p), lerp(-.22, -.12, p), lerp(.06, -.03, p), thick=12, shadow=.8, reflect=880 + 540, sweep=lerp(-.3, 1.3, prog(t, .3, 1.8)), glow=(.25, .25, .25))
    fr = cache('fog_front', lambda: noise(H, W * 2, 220, 43)); o3 = int(t * 90) % W
    c = screen(c, (fr[:, o3:o3 + W] * np.clip((gy - 1150) / 500, 0, 1))[..., None] * .35)
    c = mhit(c, t, hit)
    return finish(c, t, foot, seed=7, mo=False)


# ---------------------------------------------------------------- 8 seek game: spotlight scans a grid of her cards, FOUND ticks
def S_seek(t, dur=4.48, cards=(), order=(4, 0, 8, 2, 6, 1, 5, 3, 7), t0=.5, gap=.36, foot=('SAYA TSURUTA', 'A HIDDEN POKÉ BALL IN ALMOST EVERY ARTWORK')):
    pg, pos = CF._binder_page(list(cards))
    pg = np.dstack([pg, np.ones(pg.shape[:2], np.float32)])
    p = eio(t / dur)
    c = cache('seek_bg', lambda: bg_studio(0) * .5).copy()
    c, q = card3d(c, None, CX, 900, lerp(1240, 1320, p), lerp(-.10, .06, p), lerp(.30, .22, p), 0, img=pg, thick=0, shadow=.8)
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [pg.shape[1], 0], [pg.shape[1], pg.shape[0]], [0, pg.shape[0]]]), q.astype(np.float32))
    S = lambda x, y: cv2.perspectiveTransform(np.float32([[[x, y]]]), Hm)[0, 0]
    k = min(len(order) - 1, max(0, int((t - t0) / gap)))
    a_ = S(*pos[order[max(0, k - 1)]][:2]); b_ = S(*pos[order[k]][:2]); u = eio(prog(t, t0 + k * gap - gap * .6, t0 + k * gap)) if k else 1
    sx, sy = lerp(a_[0], b_[0], u), lerp(a_[1], b_[1], u)
    spot = np.exp(-((gx - sx) ** 2 + (gy - sy) ** 2) / (2 * 170 ** 2))[..., None]
    dk = eo3(prog(t, 0, t0))
    c = c * (1 - .72 * dk * (1 - spot)) + screen(c, spot * WARM * .25) * 0
    c = screen(c, spot * WARM * .15 * dk)
    found = 0
    for j, i in enumerate(order):
        ft = t0 + j * gap + .05
        if t >= ft:
            found += 1; x, y = S(*pos[i][:2]); a = eo3(prog(t, ft, ft + .15))
            mk = np.zeros((84, 84, 4), np.float32); ca = np.zeros((84, 84), np.float32); cv2.circle(ca, (42, 42), 38, 1., -1, cv2.LINE_AA)
            tk = np.zeros((84, 84), np.float32); cv2.polylines(tk, [np.int32([[22, 44], [36, 58], [62, 28]])], False, 1., 8, cv2.LINE_AA)
            mk[..., :3] = (1 - tk[..., None]) * .98 + tk[..., None] * .04; mk[..., 3] = ca
            c = put_rgba(c, mk, x + 70, y - 100, a, lerp(1.6, 1, a))
    c = c * (1 - .5 * np.exp(-((gy - 300) / 90) ** 4)[..., None])
    c = label(c, 'HIDE & SEEK', CX, 370, eo3(prog(t, .05, .3)), size=58, track=10)
    c = chipT(c, f'FOUND {found} / {len(order)}', CX, 450, eo3(prog(t, .2, .4)), 32)
    return finish(c, t, foot, seed=8)


# ---------------------------------------------------------------- 9a/9b snow + forest scenes with loupe on the real ball
def _snowland(t):
    def mk():
        c = np.zeros((H, W, 3), np.float32) + np.linspace(.10, .22, H)[:, None, None] * np.array([.85, .9, .95], np.float32)
        rng = np.random.default_rng(2)
        for layer, (y0, amp, col) in enumerate([(820, 260, .30), (980, 200, .42), (1180, 150, .62)]):
            xs = np.linspace(-50, W + 50, 14); ys = y0 - rng.uniform(0, amp, 14)
            pts = np.int32(np.concatenate([np.stack([xs, ys], 1), [[W + 50, H], [-50, H]]]))
            m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1., cv2.LINE_AA)
            c = c * (1 - m[..., None]) + np.array([col, col * 1.02, col * 1.06], np.float32) * m[..., None]
        return c
    return cache('snowland', mk)


def _forest(t):
    def mk():
        c = np.ascontiguousarray((np.zeros((H, W, 3), np.float32) + np.linspace(.05, .11, H)[:, None, None] * np.array([.8, .95, .9], np.float32)).astype(np.float32))
        c = np.ascontiguousarray(screen(c, np.exp(-((gx - 760) / 260) ** 2 - ((gy - 330) / 260) ** 2)[..., None] * .35).astype(np.float32))   # moon glow
        rng = np.random.default_rng(6)
        for layer, (n, col, s) in enumerate([(16, .07, .7), (12, .045, 1.0), (8, .02, 1.5)]):
            for k in range(n):
                x = rng.uniform(-60, W + 60); base = H - rng.uniform(0, 300) * (1 - layer * .3); hh = rng.uniform(700, 1200) * s; w = hh * .26
                for j in range(5):   # stacked triangles = pine
                    y1 = base - hh * (j + 1) / 5; y0 = y1 + hh * .34; ww = w * (1 - j * .16)
                    cv2.fillPoly(c, [np.int32([[x - ww, y0], [x + ww, y0], [x, y1 - hh * .08]])], (float(col), float(col * 1.3), float(col * 1.1)), cv2.LINE_AA)
        return c
    return cache('forest', mk)


def S_scene(t, dur=1.4, world='snow', img='avalugg.png', flat='avalugg_flat.png', ball=(70, 450), loupe_at=.35, tag='IN THE SNOW', yaw=(.22, -.05), pitch=.05, roll=0., foot=('', '')):
    p = eio(t / dur)
    if world == 'snow': c = _snowland(t).copy(); c = snowfall(c, t, 3, 200, .8, .7)
    elif world == 'swamp': c = _env_swamp(t).copy()
    elif world == 'cave': c = _env_cave(t).copy()
    else: c = _forest(t).copy(); c = leaves(c, t, 5, 16, .9)
    c, q = card3d(c, img, CX + lerp(20, -20, p), 820, lerp(860, 920, p), lerp(*yaw, p), pitch, roll, thick=12, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .1, 1.3)))
    a = eo3(prog(t, loupe_at, loupe_at + .25))
    c, (bx, by) = card_quad_loupe(c, flat, q, ball[0], ball[1], int(165 * a) + 1, 3.2, a)
    if world == 'snow': c = snowfall(c, t, 4, 70, 1., 1.0)
    elif world == 'forest': c = leaves(c, t, 9, 10, 1.)
    c = c * (1 - .5 * a * np.exp(-((gy - 1420) / 80) ** 4)[..., None])
    c = bigtext(c, tag, CX, 1420, max(a, eo3(prog(t, .2, .4)) if loupe_at > 50 else 0), size=70, track=4)
    return finish(c, t, foot, mo=False, seed=9)


# ---------------------------------------------------------------- 10 profile panel: designed -> drew
def S_profile(t, dur=4.09, img='indeedee.png', items=(('AUDINO', .4), ('GALVANTULA', .65), ('GOOMY · GOODRA', .9), ('INDEEDEE', 1.15)), drew_at=2.3,
              foot=('INDEEDEE · SHINING FATES SV059/SV122', 'DESIGNED AND DRAWN BY SAYA TSURUTA')):
    c = cache('pf_bg', lambda: bg_studio(0) * .45).copy(); c = lamp(c, CX, 600, 700, 800, .12)
    p = eio(t / dur)
    # panel (game-UI style frame)
    x0, y0, x1, y1 = 90, 560, 990, 1070; a = eo3(prog(t, 0, .3))
    m = np.zeros((H, W), np.float32); cv2.rectangle(m, (x0, y0), (x1, y1), 1., -1); c = c * (1 - .55 * a * m[..., None])
    r = np.zeros((H, W), np.float32); cv2.rectangle(r, (x0, y0), (x1, y1), 1., 3); c = screen(c, r[..., None] * .9 * a)
    ph = rgba('saya.png', 200); c = put_rgba(c, ph, x0 + 140, y0 + 140, a)
    c = put_rgba(c, text_rgba('SAYA TSURUTA', 46, track=4), 640, y0 + 80, a)
    c = put_rgba(c, text_rgba('POKÉMON SHE DESIGNED', 28, fill=(255, 216, 77), track=6), 640, y0 + 140, a)
    for i, (n, at) in enumerate(items):
        k = eo3(prog(t, at, at + .2)); y = y0 + 210 + i * 62
        if k > 0:
            tx = text_rgba(n, 34, track=4); c = put_rgba(c, tx, 300 + tx.shape[1] / 2 + (1 - k) * 80, y, k)
            ba = np.zeros((40, 40), np.float32); cv2.rectangle(ba, (2, 2), (37, 37), 1., 3); bx = np.dstack([np.full((40, 40, 3), .95, np.float32), ba]); c = put_rgba(c, bx, 260, y, k)
            if t >= at + .15:
                ta = np.zeros((40, 40), np.float32); cv2.polylines(ta, [np.int32([[8, 20], [17, 30], [33, 9]])], False, 1., 5, cv2.LINE_AA); tk = np.dstack([np.full((40, 40, 3), .98, np.float32), ta])
                c = put_rgba(c, tk, 260, y, eo3(prog(t, at + .15, at + .3)))
    # the card slides in once "...dia gambar langsung di kartunya"
    e = eo3(prog(t, drew_at, drew_at + .45))
    if e > 0:
        c, _ = card3d(c, img, lerp(1500, 560, e), 1180, lerp(700, 760, p), lerp(-.6, -.12, e), .04, lerp(.2, .02, e), thick=10, shadow=.8, sweep=lerp(-.3, 1.3, prog(t, drew_at + .3, dur)))
        c = put_stamp(c, 'AND DREW IT', 800, 1480, t, drew_at + .5, rot=-8, size=60, col=O.RED, seed=7)
    return finish(c, t, foot, seed=10)


# ---------------------------------------------------------------- 13 quest: searchlights over a dark stage
def S_quest2(t, dur=1.33, foot=('SAYA TSURUTA', 'HIDDEN POKÉ BALLS · POKÉMON TCG')):
    c = ST.S_quest(t, dur=dur, foot=('', ''))
    for k, (x0, sp) in enumerate([(200, 1.4), (880, -1.1)]):
        ang = math.radians(90 + 22 * math.sin(t * sp + k)); m = np.zeros((H, W), np.float32)
        tip = (x0 + math.cos(ang) * 2200, 1900 - math.sin(ang) * 2200 * -1)
        cv2.fillPoly(m, [np.int32([[x0 - 30, H], [x0 + 30, H], [x0 + math.cos(ang - .09) * 2400, H - math.sin(ang - .09) * 2400], [x0 + math.cos(ang + .09) * 2400, H - math.sin(ang + .09) * 2400]])], 1.)
        c = screen(c, cv2.GaussianBlur(m, (0, 0), 25)[..., None] * WARM * .16)
    return finish(c, t, foot, seed=13)


def _wrapmo(fn, seed):
    def g(t, foot=('', ''), **kw):
        c = fn(t, foot=('', ''), **kw); c = motes(c, t, seed, 70, .5); return footer(c, foot[0], foot[1])
    return g


SC.update({'binderL': S_binderL, 'evidE': S_evidE, 'name2': S_name2, 'lotad2': S_lotad2, 'design': S_design, 'storm': S_storm, 'fog': S_fog,
           'seek': S_seek, 'scene': S_scene, 'profile': S_profile, 'quest2': S_quest2, 'pairMo': _wrapmo(ST.SC['pairM'], 11)})


# ---------------------------------------------------------------- energy pass (applied to every frame from the config "fx")
def _shu(seed):
    return cache(f'fx_shu{seed}', lambda: shuchusen(0, cy=CY, n=170, seed=seed))


def energy(c, t, fx):
    for p in fx.get('punch', [0]):
        d = t - p
        if 0 <= d < .45:
            k = 1 - _mj(d / .45); s = 1 + .05 * k
            M = cv2.getRotationMatrix2D((CX, CY), 0, s); z = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            M2 = cv2.getRotationMatrix2D((CX, CY), 0, s * 1.03); z2 = cv2.warpAffine(c, M2, (W, H), borderMode=cv2.BORDER_REFLECT)
            c = z * (1 - .4 * k) + z2 * .4 * k
            sh = int(3 * (1 - prog(d, 0, .16)))
            if sh: c[..., 0] = np.roll(c[..., 0], sh, 1); c[..., 2] = np.roll(c[..., 2], -sh, 1)
    for a, b in fx.get('lines', []):
        if a <= t < b:
            f = eo3(prog(t, a, a + .1)) * (1 - prog(t, b - .15, b)); m = _shu(int(t * FPS) % 3 + 40)
            c = c * (1 - m[..., None] * .35 * f) + m[..., None] * .9 * f * .15
    for b in fx.get('burst', []):   # [t, x, y]
        d = t - b[0]
        if 0 <= d < .55:
            rng = np.random.default_rng(int(b[0] * 100)); m = np.zeros((H, W), np.float32); u = eo3(d / .55)
            for i in range(46):
                ang = rng.uniform(0, 2 * math.pi); r0 = 40 + 500 * u * rng.uniform(.5, 1.2); L = 40 + 90 * (1 - u)
                x0, y0 = b[1] + math.cos(ang) * r0, b[2] + math.sin(ang) * r0
                cv2.line(m, (int(x0), int(y0)), (int(x0 + math.cos(ang) * L), int(y0 + math.sin(ang) * L)), float(1 - u), 3, cv2.LINE_AA)
            ring = np.zeros((H, W), np.float32); cv2.circle(ring, (int(b[1]), int(b[2])), int(60 + 520 * u), float(1 - u), 6, cv2.LINE_AA)
            c = screen(c, np.dstack([cv2.GaussianBlur(m + ring, (0, 0), 1.5)] * 3) * WARM)
            c = flash(c, b[1], b[2], 1 - prog(d, 0, .25), 400, 400, .6)
    sh = 0
    for p in fx.get('shake', []):
        d = t - p
        if 0 <= d < .5: sh = max(sh, 6 * (1 - _mj(d / .5)))
    if sh: c = np.roll(np.roll(c, int(round(sh * math.sin(t * 38))), 1), int(round(sh * .6 * math.cos(t * 31))), 0)
    return c


# ---------------------------------------------------------------- hook: "CAN YOU SPOT IT?" 3-2-1 challenge on Rowlet's art
def S_spot(t, dur=2.92, img='rowlet_flat.png', path=((0, 360, 300, 560, 0), (.55, 360, 300, 560, 0), (.75, 180, 230, 330, -4), (1.3, 200, 250, 330, -2), (1.5, 520, 200, 330, 4), (2.1, 500, 230, 340, 2), (2.3, 360, 320, 520, 0), (2.92, 360, 320, 480, 0)),
           count=((.15, '3'), (1.15, '2'), (2.15, '1')), foot=('CAN YOU SPOT IT?', 'ROWLET · COSMIC ECLIPSE 18/236 · ILLUS. SAYA TSURUTA')):
    cx, cy, vh, rot = CF.path_at(path, t)
    c, _ = CF.photo_frame(img, cx, cy, vh, rot)
    c = vignette(c, .45)
    c = c * (1 - .55 * np.exp(-((gy - 300) / 120) ** 4)[..., None])
    c = bigtext(c, 'CAN YOU SPOT IT?', CX, 385, eo3(prog(t, 0, .2)), size=84, track=4)
    k = 0
    for i, (at, n) in enumerate(count):
        if t >= at: k = i
    at, n = count[k]; d = t - at
    if d >= 0:
        a = eo3(prog(d, 0, .12)) * (1 - prog(d, .8, .98)); s = lerp(1.8, 1, eo3(prog(d, 0, .18)))
        c = c * (1 - .45 * a * np.exp(-((gx - CX) ** 2 + (gy - 1250) ** 2) / (2 * 220 ** 2))[..., None])
        num = text_rgba(n, 380, track=0); m = num[..., 3]
        ol = cv2.dilate(m, np.ones((9, 9), np.uint8)) - m; o = np.zeros_like(num); o[..., :3] = 1; o[..., 3] = np.clip(ol, 0, 1)
        fill = num.copy(); fill[..., 3] *= .35
        c = put_rgba(c, fill, CX, 1250, a, s); c = put_rgba(c, o, CX, 1250, a, s)
        ring = np.zeros((H, W), np.float32); cv2.ellipse(ring, (CX, 1250), (230, 230), -90, 0, 360 * (1 - prog(d, 0, 1.0)), 1., 10, cv2.LINE_AA)
        c = screen(c, ring[..., None] * .9 * a)
    c = grain(c, t, .02)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- reveal: loupe slams on the ball + FOUND IT
def S_found(t, dur=3.33, img='rowlet_flat.png', ball=(640, 393), at=.25, foot=('ROWLET · COSMIC ECLIPSE 18/236', 'ILLUS. SAYA TSURUTA')):
    p = eio(t / dur)
    c = _env_desk(t).copy()
    c, q = card3d(c, 'rowlet.png', CX + lerp(-30, 20, p), 860, lerp(1150, 1250, p), lerp(.16, -.06, p), .06, lerp(-.03, .02, p), thick=12, shadow=.85,
                  sweep=lerp(-.3, 1.3, prog(t, .3, 2.0)))
    a = eo3(prog(t, at, at + .14)); r = int(lerp(320, 190, a))
    src, _ = _src(img); h_, w_ = src.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q.astype(np.float32))
    bx, by = cv2.perspectiveTransform(np.float32([[[*ball]]]), Hm)[0, 0]
    c = c * (1 - .5 * a * (1 - np.exp(-((gx - bx) ** 2 + (gy - by) ** 2) / (2 * 260 ** 2))))[..., None] if a > 0 else c
    if a > 0:
        k = np.linalg.norm(cv2.perspectiveTransform(np.float32([[[ball[0] + 50, ball[1]]]]), Hm)[0, 0] - (bx, by)) / 50
        c = _loupe(c, src, k, bx, by, ball[0], ball[1], r, lerp(5.0, 3.6, prog(t, at, dur)), a)
    c = put_stamp(c, 'FOUND IT!', CX, 1330, t, at + .35, rot=-8, size=96, col=O.RED, seed=9)
    c = label(c, 'A HIDDEN POKÉ BALL', CX, 1450, eo3(prog(t, at + .8, at + 1.1)), size=38, track=8)
    return finish(c, t, foot, seed=14)


# ---------------------------------------------------------------- word slam over the design sheet (no card image needed)

def _sticker(c, x, y, wd, a=1., rot=0., path=None, flip=False):
    st = cache('galv_st', lambda: np.load(A + 'galv_sticker.npy'))
    if flip: st = st[:, ::-1].copy()
    s_ = wd / st.shape[1]; im = cv2.resize(st, None, fx=s_, fy=s_, interpolation=cv2.INTER_AREA)
    if rot: im = cv2.warpAffine(im, cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), rot, 1), (im.shape[1], im.shape[0]))
    sh = im.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * .75
    c = put_rgba(c, sh, x + 16, y + 22, a); return put_rgba(c, im, x, y, a)

def S_word(t, dur=2.0, word='GALVANTULA', sub='ALSO DESIGNED BY TSURUTA', stamp_at=1.2, foot=('AUDINO · GALVANTULA', 'POKÉMON DESIGNS BY SAYA TSURUTA'), sticker_at=None):
    sheet = cache('ds_sheet', lambda: _sketch_paper(9, tone=(.90, .90, .88)))
    M = cv2.getRotationMatrix2D((CX, CY), lerp(-4, 2, t / dur), lerp(1.25, 1.1, eio(t / dur))); c = cv2.warpAffine(sheet, M, (W, H), borderMode=cv2.BORDER_REFLECT) * .5
    m = np.zeros((H, W), np.float32)
    for i, (x, y, r) in enumerate([(540, 820, 330), (300, 1050, 150), (800, 1080, 170)]):
        u = eio(prog(t, i * .15, .7 + i * .15)); cv2.ellipse(m, (x, y), (r, r), -90, 0, 360 * u, 1., 4, cv2.LINE_AA)
    c = c * (1 - .8 * m[..., None])
    e = eo3(prog(t, .05, .25))
    c = bigtext(c, word, CX + (1 - e) * 500, 860, e, size=120, track=4)
    c = chipT(c, sub, CX, 980, eo3(prog(t, .35, .6)), 32)
    if sticker_at is not None and t >= sticker_at:
        d = t - sticker_at; k = 1 + .25 * math.exp(-d * 9) * math.cos(d * 22)   # pop with a soft overshoot
        c = _sticker(c, CX + 10, 560 + 10 * math.sin(t * 2.4), 470 * k * eo3(prog(d, 0, .12)) + 1, eo3(prog(d, 0, .1)), rot=lerp(4, -3, prog(t, sticker_at, dur)))
    c = put_stamp(c, 'DESIGNER', CX, 1200, t, stamp_at, rot=-9, size=80, col=O.RED, seed=11)
    c = mhit(c, t, .05, .6)
    return finish(c, t, foot, seed=15)


# ---------------------------------------------------------------- card slam + stamp in a chosen world
def S_slamstamp(t, dur=1.7, img='indeedee.png', bg='ink', stamp='AND DREW IT', stamp_at=.5, foot=('', '')):
    c = O.S_cardhit(t, dur=dur, img=img, bg=bg, h=(1000, 1080), y=860, impact=[.08], lines_at=.06, drop=True, foot=('', ''))
    c = put_stamp(c, stamp, CX, 1380, t, stamp_at, rot=-8, size=84, col=O.RED, seed=12)
    return finish(c, t, foot, seed=16)


SC.update({'spot': S_spot, 'found': S_found, 'word': S_word, 'slamstamp': S_slamstamp, 'deal': O.S_deal})


# ---------------------------------------------------------------- 10 profile v3: her photo as the hero (cut-out, rim light, halftone poster wall, designed cards orbiting)
def _saya_cut():
    im = cv2.imread(A + 'saya_cut.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    rgb = cv2.cvtColor(np.ascontiguousarray(im[..., :3]), cv2.COLOR_BGR2RGB); al = im[..., 3]
    g = rgb.mean(2, keepdims=True); rgb = np.clip(g + (rgb - g) * .8, 0, 1)            # slightly calmer colour
    rgb = np.clip((rgb - .5) * 1.12 + .52, 0, 1)
    return np.dstack([rgb, al]).astype(np.float32)


def _poster_bg():
    im = cv2.imread(A + 'saya.png').astype(np.float32) / 255
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    s = H / g.shape[0] * 1.05; g = cv2.resize(g, None, fx=s, fy=s); ox = (g.shape[1] - W) // 2 + 60
    g = g[:H, ox:ox + W]; g = cv2.GaussianBlur(g, (0, 0), 6)
    # halftone: dot radius follows brightness
    cell = 16; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    small = cv2.resize(g, (W // cell + 1, H // cell + 1), interpolation=cv2.INTER_AREA)
    lum = cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST)
    d = np.hypot((xx % cell) - cell / 2, (yy % cell) - cell / 2)
    dots = np.clip((lum * cell * .62 - d) * .9, 0, 1)
    out = g * .22 + dots * .28
    return np.dstack([out] * 3).astype(np.float32) * WARM


def S_profile(t, dur=2.42, img='indeedee.png', items=(('AUDINO', .4), ('GALVANTULA', .65), ('GOOMY · GOODRA', .9), ('INDEEDEE', 1.15)), drew_at=99,
              foot=('SAYA TSURUTA', 'POKÉMON SHE DESIGNED · GAME FREAK'), bare=False, galv=False):
    p = eio(t / dur)
    bg = cache('pf3_bg', _poster_bg)
    M = cv2.getRotationMatrix2D((CX, CY), lerp(1.5, -1, p), lerp(1.12, 1.04, p)); c = cv2.warpAffine(bg, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    c = lamp(c, CX, 700, 520, 620, .28)
    # god rays from top-left
    for k, (x0, wv) in enumerate([(120, .09), (420, .06), (760, .05)]):
        m = np.zeros((H, W), np.float32); dx = 60 * math.sin(t * .8 + k)
        cv2.fillPoly(m, [np.int32([[x0 - 40 + dx, 0], [x0 + 40 + dx, 0], [x0 + 520 + dx, H], [x0 + 260 + dx, H]])], 1.)
        c = screen(c, cv2.GaussianBlur(m, (0, 0), 30)[..., None] * WARM * wv)
    # giant name behind her
    a0 = eo3(prog(t, 0, .35))
    for i, (w_, y_) in enumerate([('SAYA', 470), ('TSURUTA', 700)]):
        tx = text_rgba(w_, 250, track=10); tx[..., 3] *= .2
        c = put_rgba(c, tx, CX + lerp(-80, 40, p) * (1 if i else -1), y_, a0)
    # back cards (behind her, soft)
    back = [('audino.png', 'AUDINO', 205, 860, .45, -.15, items[0][1]), ('goodra.png', 'GOOMY · GOODRA', 880, 820, -.5, .12, items[2][1])]
    lay = c.copy(); qs = []
    for nm, lb, x, y, yw, rl, at in back:
        e = eo3(prog(t, at - .15, at + .2))
        if e <= 0: qs.append(None); continue
        lay, q = card3d(lay, nm, x + (1 - e) * (-300 if x < CX else 300), y + math.sin(t * 2 + x) * 12, 400, yw + .1 * math.sin(t * 1.3), .06, rl, thick=8, shadow=.7, alpha=e,
                        sweep=lerp(-.3, 1.3, prog(t, at, at + 1.2)))
        qs.append((q, lb, at))
    c = cv2.GaussianBlur(lay, (0, 0), 1.4)
    # hero: cut-out with rim light + shadow, breaking forward
    hero = cache('pf3_hero', _saya_cut); hh = 1060
    s = hh / hero.shape[0]; hr = cv2.resize(hero, None, fx=s * lerp(1.0, 1.05, p), fy=s * lerp(1.0, 1.05, p))
    al = hr[..., 3]
    hx, hy = CX + lerp(20, -10, p), 1380 - hr.shape[0] / 2 + lerp(30, 0, eo3(prog(t, 0, .4)))
    # shadow
    sh = np.zeros_like(hr); sh[..., 3] = cv2.GaussianBlur(al, (0, 0), 22) * .8
    c = put_rgba(c, sh, hx + 34, hy + 26, a0)
    # rim light: outer edge glow (cool white on left, warm on right)
    ed = np.clip(cv2.dilate(al, np.ones((9, 9), np.uint8)) - al, 0, 1); ed = cv2.GaussianBlur(ed, (0, 0), 4)
    lr = np.linspace(1, .55, hr.shape[1], dtype=np.float32)[None, :]
    rim = np.dstack([np.full(al.shape + (3,), 1, np.float32) * WARM, np.clip(ed * 1.6 * lr, 0, 1)])
    # inner rim: brighten the edge of her body from the left lamp
    inner = np.clip(al - cv2.erode(al, np.ones((15, 15), np.uint8)), 0, 1); inner = cv2.GaussianBlur(inner, (0, 0), 5) * lr
    body = hr.copy(); body[..., :3] = 1 - (1 - body[..., :3]) * (1 - inner[..., None] * .45 * WARM)
    # fade her bottom into black (never fade the person out: gradient from the bottom)
    fy = np.linspace(0, 1, hr.shape[0], dtype=np.float32)[:, None]; body[..., 3] *= (1 - np.clip((fy - .62) / .36, 0, 1))
    c = put_rgba(c, body, hx, hy, a0); c = put_rgba(c, rim, hx, hy, a0)
    c = c * (1 - .8 * np.clip((gy - 1250) / 300, 0, 1)[..., None])
    # header
    hd = text_rgba('POKÉMON SHE DESIGNED', 44, fill=(255, 216, 77), track=8); c = put_rgba(c, hd, CX, 365, 0 if bare else eo3(prog(t, .1, .35)))
    # front card: Indeedee, big, in front of her (depth)
    e = eo3(prog(t, items[3][1] - .15, items[3][1] + .2))
    if e > 0:
        c, qf = card3d(c, img, lerp(1300, 840, e), 1200 + math.sin(t * 2.2) * 10, 520, lerp(-.7, -.32, e), .05, .1, thick=10, shadow=.85,
                       sweep=lerp(-.3, 1.3, prog(t, items[3][1], dur)))
        qs.append((qf, 'INDEEDEE', items[3][1]))
    # Galvantula: no card shown, a floating tick chip upper-left
    for q in qs:
        if q is None: continue
        qd, lb, at = q; x = float(np.mean([v[0] for v in qd])); y = float(min(v[1] for v in qd)) - 40
        x = min(max(x, 190), W - 230)
        sz = 30
        if galv and lb.startswith('GOOMY'): lb = 'GOODRA'   # shorter label keeps her face clear on the cover
        c = chipT(c, lb, x, y, eo3(prog(t, at + .1, at + .3)), sz)
    if galv:
        eg = eo3(prog(t, items[1][1] - .1, items[1][1] + .2))
        c = _sticker(c, 205, 1150 + math.sin(t * 2) * 8, 450, eg, rot=-5, flip=True)
        c = chipT(c, 'GALVANTULA', 220, 965, eg, 30)
    else:
        c = chipT(c, 'GALVANTULA', 230, 1120, eo3(prog(t, items[1][1], items[1][1] + .2)), 30)
    if bare: return grain(vignette(motes(c, t, 10), .45), t)
    return finish(c, t, foot, seed=10, v=.5)


SC.update({'profile': S_profile})


# ---------------------------------------------------------------- hook v3: FPV binder on a desk, natural gaze (fixations + smooth head-like gaze shifts)
FPV_L = ['audino', 'gengar', 'avalugg', 'slowpoke', 'goodra', 'ribombee', 'horsea', 'mudbray', 'skiddo']
FPV_R = ['volbeat', 'koffing', 'smoochum', 'morelull', 'rowlet', 'mareanie', 'indeedee', 'brionne', 'lotad']
CH, CWD, GAP, MAR, SPN = 700, 502, 34, 46, 110
PW = 3 * CWD + 4 * GAP; PH = 3 * CH + 4 * GAP
BW, BH = 2 * PW + SPN + 2 * MAR, PH + 2 * MAR
TW, TH = BW + 1500, BH + 1300
BX0, BY0 = (TW - BW) // 2, (TH - BH) // 2 - 150


def fpv_slot(page, r, c):
    x0 = BX0 + MAR + (0 if page == 0 else PW + SPN)
    return x0 + GAP + c * (CWD + GAP), BY0 + MAR + GAP + r * (CH + GAP)


def _fpv_tex(LL=None, RR=None):
    LL = LL or FPV_L; RR = RR or FPV_R
    rng = np.random.default_rng(5)
    # desk: dark warm wood grain
    yy = np.arange(TH, dtype=np.float32)[:, None]; xx = np.arange(TW, dtype=np.float32)[None, :]
    n = cv2.resize(rng.uniform(0, 1, (TH // 40, TW // 6)).astype(np.float32), (TW, TH), interpolation=cv2.INTER_CUBIC)
    grain = .5 + .5 * np.sin(yy / 9 + n * 7 + np.sin(xx / 400) * 2)
    desk = (.055 + .035 * grain + .02 * n)[..., None] * np.array([1.0, .78, .58], np.float32) * 1.4
    T = desk.astype(np.float32)
    # binder shadow + cover
    m = np.zeros((TH, TW), np.float32); cv2.rectangle(m, (BX0 + 30, BY0 + 50), (BX0 + BW + 30, BY0 + BH + 60), 1., -1)
    T *= (1 - .75 * cv2.GaussianBlur(m, (0, 0), 45))[..., None]
    cov = np.full((BH, BW, 3), .045, np.float32) * (1 + .25 * cv2.resize(rng.uniform(0, 1, (BH // 8, BW // 8)).astype(np.float32), (BW, BH))[..., None])
    T[BY0:BY0 + BH, BX0:BX0 + BW] = cov
    for pg in (0, 1):
        x0 = BX0 + MAR + (0 if pg == 0 else PW + SPN); y0 = BY0 + MAR
        T[y0:y0 + PH, x0:x0 + PW] = np.array([.10, .10, .105], np.float32)
        for i, nm in enumerate(LL if pg == 0 else RR):
            r, c = divmod(i, 3); sx, sy = fpv_slot(pg, r, c)
            im = cv2.imread(A + nm + '_flat.png')[..., ::-1]; im = cv2.resize(im, (CWD, CH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            T[sy:sy + CH, sx:sx + CWD] = im
            # pocket sleeve: lighter rim + diagonal sheen
            pk = np.zeros((CH + 2 * 12, CWD + 2 * 12), np.float32); cv2.rectangle(pk, (2, 2), (CWD + 21, CH + 21), 1., 3)
            T[sy - 12:sy + CH + 12, sx - 12:sx + CWD + 12] = 1 - (1 - T[sy - 12:sy + CH + 12, sx - 12:sx + CWD + 12]) * (1 - pk[..., None] * .22)
            g = np.clip(1 - np.abs((np.arange(CWD)[None, :] - np.arange(CH)[:, None] * .55 - (CWD * .2 + 140 * pg + 60 * r)) / 90), 0, 1) * .10
            T[sy:sy + CH, sx:sx + CWD] = 1 - (1 - T[sy:sy + CH, sx:sx + CWD]) * (1 - g[..., None])
    # spine + rings
    sx0 = BX0 + MAR + PW; T[BY0:BY0 + BH, sx0:sx0 + SPN] *= .55
    for k in range(3):
        cy = BY0 + BH * (.22 + .28 * k); cx = sx0 + SPN // 2
        ring = np.zeros((TH, TW), np.float32); cv2.ellipse(ring, (int(cx), int(cy)), (95, 34), 0, 0, 360, 1., 16, cv2.LINE_AA)
        T = T * (1 - ring[..., None]) + ring[..., None] * np.array([.62, .62, .64], np.float32)
        hl = np.zeros((TH, TW), np.float32); cv2.ellipse(hl, (int(cx), int(cy) - 6), (88, 28), 0, 200, 330, 1., 5, cv2.LINE_AA); T = screen(T, hl[..., None] * .7)
    # lamp from the top-left
    T = T * (.55 + .75 * np.exp(-(((xx - TW * .3) / (TW * .55)) ** 2 + ((yy - TH * .25) / (TH * .6)) ** 2)))[..., None]
    return np.clip(T * 255, 0, 255).astype(np.uint8)


def _mj(u):  # minimum-jerk profile: bell-shaped velocity, like a real head/eye gaze shift
    u = min(max(u, 0.), 1.); return u ** 3 * (10 - 15 * u + 6 * u * u)


def _gaze(t, fix):
    x, y, d, th = fix[0][1:]
    for (t0, fx, fy, fd, fth, sd) in [(*f[:5], f[5] if len(f) > 5 else .38) for f in fix[1:]]:
        u = _mj((t - t0) / sd); x, y, d, th = x + (fx - x) * u, y + (fy - y) * u, d + (fd - d) * u, th + (fth - th) * u
    # fixational drift + breathing: slow, small, never stops
    k = 2600 / d
    x += (5 * math.sin(t * 1.7) + 3 * math.sin(t * 3.1 + 1)) / k; y += (4 * math.sin(t * 1.3 + 2) + 3 * math.sin(t * 2.6)) / k
    roll = .5 * math.sin(t * .9) + .25 * math.sin(t * 2.1)
    return x, y, d, th, roll


def _fpv_H(x, y, d, th, roll, F=2600.):
    th = math.radians(th); C = np.array([x, y + d * math.sin(th), d * math.cos(th)])
    f = np.array([x, y, 0.]) - C; f /= np.linalg.norm(f); r = np.array([1., 0, 0]); dn = -np.cross(f, r)
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    def pr(P):
        p = np.array([P[0], P[1], 0.]) - C; xc, yc, zc = p @ r, p @ dn, p @ f
        u, v = F * xc / zc, F * yc / zc
        return [CX + u * cr - v * sr, CY + 95 + u * sr + v * cr]   # view centred between quest box (556) and caption (~1555)
    src = np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]]); dst = np.float32([pr(P) for P in src])
    return cv2.getPerspectiveTransform(src, dst)


def _textbox(c, t, text, sub=None, digit=None, col=(250, 250, 250), at=0., blink=True):
    from worlds_ctr import put_c, put_l
    x0, y0, x1, y1 = 90, 392, 990, 556; my = (y0 + y1) // 2; a = eo3(prog(t, at, at + .2))
    if a <= 0: return c
    YL = np.array([1, 216 / 255, 77 / 255], np.float32)
    m = np.zeros((H, W), np.float32); cv2.rectangle(m, (x0, y0), (x1, y1), 1., -1)
    c = c * (1 - .84 * a * cv2.GaussianBlur(m, (0, 0), 1.5)[..., None])
    sh = np.zeros((H, W), np.float32); cv2.rectangle(sh, (x0 + 12, y1), (x1 + 12, y1 + 16), 1., -1); c = c * (1 - .45 * a * cv2.GaussianBlur(sh, (0, 0), 7)[..., None])
    b = np.zeros((H, W), np.float32); cv2.rectangle(b, (x0, y0), (x1, y1), 1., 5); cv2.rectangle(b, (x0 + 13, y0 + 13), (x1 - 13, y1 - 13), 1., 2)
    c = c * (1 - b[..., None] * a) + b[..., None] * a * .97
    tb = np.zeros((H, W), np.float32); cv2.rectangle(tb, (x0 + 30, y0 - 32), (x0 + 200, y0 + 2), 1., -1)
    c = c * (1 - tb[..., None] * a) + tb[..., None] * a * YL
    c = put_c(c, text_rgba('QUEST', 24, fill=(12, 12, 12), track=6), x0 + 115, y0 - 15, a)
    n = len(text); k = max(1, int(math.ceil(n * prog(t, at + .05, at + .45))))
    lx = x0 + 46
    c = put_l(c, text_rgba(text[:k], 60, fill=col, track=4), lx, my - (20 if sub else 0), a)
    if sub: c = put_l(c, text_rgba(sub, 25, fill=(205, 205, 205), track=6), lx + 2, my + 38, a * eo3(prog(t, at + .35, at + .55)))
    if digit:
        dg, d0 = digit; e = eo3(prog(t, d0, d0 + .18)); rx = x1 - 100
        tr = np.zeros((H, W), np.float32); cv2.circle(tr, (rx, my), 52, 1., 5, cv2.LINE_AA)
        c = c * (1 - tr[..., None] * a * .35) + tr[..., None] * a * .35 * .6
        ci = np.zeros((H, W), np.float32); cv2.ellipse(ci, (rx, my), (52, 52), -90, 0, 360 * (1 - prog(t, d0, d0 + .9)), 1., 5, cv2.LINE_AA)
        c = c * (1 - ci[..., None] * a) + ci[..., None] * a * YL
        c = put_c(c, text_rgba(dg, 58, fill=(255, 216, 77)), rx, my, a * e, lerp(1.4, 1, e))
    elif blink and (int(t * 2.5) % 2 == 0):
        tri = np.zeros((H, W), np.float32); cv2.fillPoly(tri, [np.int32([[x1 - 62, y1 - 42], [x1 - 36, y1 - 42], [x1 - 49, y1 - 27]])], 1.)
        c = c * (1 - tri[..., None] * a) + tri[..., None] * a
    return c


def S_fpv(t, dur=4.45, fix=None, ball=(640, 393), loupe_at=3.19, found_at=3.52, count=((.15, '3'), (1.05, '2'), (1.95, '1')),
          foot=('CAN YOU SPOT IT?', 'ROWLET · COSMIC ECLIPSE 18/236 · ILLUS. SAYA TSURUTA'), bare=False):
    tex = cache('fpv_tex', _fpv_tex)
    rx, ry = fpv_slot(1, 1, 1); rcx, rcy = rx + CWD / 2, ry + CH / 2
    fix = fix or [(0, BX0 + BW / 2, BY0 + BH * .55, 2600 / .42, 34),
                  (.30, *[v + o for v, o in zip(fpv_slot(0, 0, 0), (CWD / 2, CH / 2))], 2600 / .62, 30, .42),
                  (.85, *[v + o for v, o in zip(fpv_slot(0, 1, 1), (CWD / 2, CH / 2))], 2600 / .64, 30, .36),
                  (1.32, *[v + o for v, o in zip(fpv_slot(1, 0, 2), (CWD / 2, CH / 2))], 2600 / .62, 30, .42),
                  (1.82, *[v + o for v, o in zip(fpv_slot(1, 2, 0), (CWD / 2, CH / 2))], 2600 / .64, 30, .38),
                  (2.28, rcx, rcy, 2600 / .72, 28, .40),
                  (2.68, rx + ball[0] * CWD / 717, ry + ball[1] * CH / 1000 + 40, 2600 / 1.45, 20, .62),
                  (3.45, rx + ball[0] * CWD / 717, ry + ball[1] * CH / 1000 + 30, 2600 / 1.62, 19, .9)]
    def frame(tt):
        x, y, d, th, roll = _gaze(tt, fix)
        Hm = _fpv_H(x, y, d, th, roll)
        fr = cv2.warpPerspective(tex, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return fr.astype(np.float32) / 255, Hm, d
    c, Hm, d = frame(t)
    # a touch of motion blur only while the gaze is travelling
    # depth of field: what we are not looking at goes soft (stronger when leaning in)
    k = 2600 / d; sig = lerp(1.5, 5, prog(k, .35, 1.5))
    bl = cv2.GaussianBlur(c, (0, 0), sig); dm = np.clip((np.hypot((gx - CX) / 700, (gy - CY - 95) / 900) - .35) / .6, 0, 1)
    c = c * (1 - dm[..., None]) + bl * dm[..., None]
    c = lamp(c, 300, 300, 800, 900, .10)
    # loupe on the hidden ball (screen quad of the Rowlet card from the same camera)
    q = cv2.perspectiveTransform(np.float32([[[rx, ry]], [[rx + CWD, ry]], [[rx + CWD, ry + CH]], [[rx, ry + CH]]]), Hm)[:, 0]
    a = eo3(prog(t, loupe_at, loupe_at + .22))
    if a > 0:
        c, (bx, by) = card_quad_loupe(c, 'rowlet_flat.png', q, ball[0], ball[1], int(lerp(60, 175, a)), lerp(2.2, 3.0, prog(t, loupe_at, dur)), a)
        df = t - found_at
        if 0 <= df < .6:
            rg = np.zeros((H, W), np.float32); cv2.circle(rg, (int(bx), int(by)), int(190 + 320 * eo3(df / .6)), float(1 - df / .6), 6, cv2.LINE_AA)
            c = screen(c, cv2.GaussianBlur(rg, (0, 0), 2)[..., None] * WARM); c = flash(c, bx, by, 1 - prog(df, 0, .3), 360, 360, .5)
    c = grain(vignette(c, .55), t)
    if bare: return c
    # fixed game UI (never moves with the camera)
    if t < found_at:
        dg = [x for x in count if x[0] <= t]
        c = _textbox(c, t, 'CAN YOU SPOT IT?', sub='FIND THE HIDDEN POKÉ BALL', digit=(dg[-1][1], dg[-1][0]) if dg else None, at=0.)
    else:
        c = _textbox(c, t, 'FOUND IT!', sub='A HIDDEN POKÉ BALL · +1', col=(255, 216, 77), at=found_at)
    c = put_stamp(c, 'FOUND IT!', CX, 1340, t, found_at + .05, rot=-8, size=90, col=O.RED, seed=9) if t >= found_at else c
    ft = ('A BINDER OF SAYA TSURUTA CARDS', 'EVERY CARD HERE · ILLUS. SAYA TSURUTA') if t < 2.3 else ('ROWLET · COSMIC ECLIPSE 18/236', 'ILLUS. SAYA TSURUTA')
    return footer(c, ft[0], ft[1])


SC.update({'fpv': S_fpv})


# ---------------------------------------------------------------- bonus: top-down binder, one smooth page turn (no zoom pulses)
def _proj3(x, y, d, th, roll, F=2600.):
    th = math.radians(th); C = np.array([x, y + d * math.sin(th), d * math.cos(th)])
    f = np.array([x, y, 0.]) - C; f /= np.linalg.norm(f); r = np.array([1., 0, 0]); dn = -np.cross(f, r)
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    def pr(P):
        p = np.array(P, float) - C; xc, yc, zc = p @ r, p @ dn, p @ f
        u, v = F * xc / zc, F * yc / zc
        return [CX + u * cr - v * sr, CY + 95 + u * sr + v * cr]
    return pr


def S_topflip(t, dur=1.65, flip=(.2, 1.3), L2=('mareanie', 'audino', 'horsea', 'koffing', 'rowlet', 'volbeat', 'cloyster', 'skiddo', 'smoochum'),
              R2=('slowpoke', 'gengar', 'avalugg', 'goodra', 'brionne', 'ribombee', 'mudbray', 'lotad', 'morelull'), foot=('YOUR BINDER', 'CHECK IT NOW')):
    A_ = cache('fpv_tex', _fpv_tex); B_ = cache('fpv_texB', lambda: _fpv_tex(list(L2), list(R2)))
    spx = BX0 + MAR + PW + SPN / 2; py0, py1 = BY0 + MAR, BY0 + MAR + PH
    base = cache('topflip_base', lambda: np.concatenate([A_[:, :int(spx)], B_[:, int(spx):]], 1))
    u = _mj(t / dur)
    x, y = spx + lerp(260, 120, u), BY0 + BH / 2 + lerp(30, -20, u); d = 2600 / lerp(.44, .50, u); th = lerp(9, 5, u)
    roll = lerp(-7, 2, u) + .3 * math.sin(t * 1.7)
    x += 3 * math.sin(t * 1.6) * d / 2600; y += 3 * math.sin(t * 1.2 + 1) * d / 2600
    pr = _proj3(x, y, d, th, roll)
    src = np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]])
    Hm = cv2.getPerspectiveTransform(src, np.float32([pr((P[0], P[1], 0)) for P in src]))
    c = cv2.warpPerspective(base, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    # turning sheet (right page of A rotates over the spine to the left)
    ph = math.pi * _mj(prog(t, *flip))
    rx0, rx1 = int(BX0 + MAR + PW + SPN), int(BX0 + MAR + 2 * PW + SPN)
    if True:
        front = ph < math.pi / 2
        if front: pg = A_[py0:py1, rx0:rx1]; xs = [rx0 - spx, rx1 - spx]
        else:
            lx0 = int(BX0 + MAR); pg = B_[py0:py1, lx0:lx0 + PW]; xs = [-(spx - lx0), -(spx - lx0 - PW)]
        def P3(dx, yy):   # dx = distance from spine in the page plane before rotation
            return pr((spx + dx * math.cos(ph) if front else spx - abs(dx) * math.cos(math.pi - ph), yy, abs(dx) * math.sin(ph) * 1.0))
        if front: q = [P3(rx0 - spx, py0), P3(rx1 - spx, py0), P3(rx1 - spx, py1), P3(rx0 - spx, py1)]
        else: q = [P3(-(spx - lx0), py0), P3(-(spx - lx0 - PW), py0), P3(-(spx - lx0 - PW), py1), P3(-(spx - lx0), py1)]
        hh, ww = pg.shape[:2]
        Hs = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), np.float32(q))
        sh = cv2.warpPerspective(pg, Hs, (W, H)).astype(np.float32) / 255
        m = cv2.warpPerspective(np.ones((hh, ww), np.float32), Hs, (W, H))
        lit = .55 + .45 * abs(math.cos(ph))
        # soft shadow the sheet casts on the pages
        smk = cv2.GaussianBlur(m, (0, 0), 30) * .45 * math.sin(ph)
        c = c * (1 - smk[..., None])
        c = c * (1 - m[..., None]) + sh * lit * m[..., None]
        c = screen(c, (m * max(0, math.cos(ph * 2 - .4)) * .12)[..., None] * WARM)   # glint as it passes the light
    bl = cv2.GaussianBlur(c, (0, 0), 3); dm = np.clip((np.hypot((gx - CX) / 760, (gy - CY - 95) / 980) - .45) / .5, 0, 1)
    c = c * (1 - dm[..., None]) + bl * dm[..., None]
    c = lamp(c, 300, 300, 800, 900, .10)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SC.update({'topflip': S_topflip})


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
        if 'hud_t0' in s:
            import hud as HUD; fr = HUD.hud(fr, s['hud_t0'] + t)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
