"""toy3d.py - tiny flat-shaded 3D renderer for the blocky "In This Town" toy-town scenes (Video 30).
Boxes (any rotation), textured quads (cards, signs, posters), emissive faces with glow, near-plane clipping,
painter's sort, anti-aliased fills on a uint8 canvas. Characters are built from boxes (kid(), folk())."""
import math
import numpy as np, cv2
from worlds import W, H, rgba, text_rgba, cache

SH = 4                       # cv2 subpixel shift
SC = float(1 << SH)
LIGHT = np.array([-.45, .8, .55]); LIGHT /= np.linalg.norm(LIGHT)


def rot(yaw=0., pitch=0., roll=0.):
    cy, sy = math.cos(yaw), math.sin(yaw); cp, sp = math.cos(pitch), math.sin(pitch); cr, sr = math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def T(pos=(0, 0, 0), R=None):
    M = np.eye(4)
    if R is not None: M[:3, :3] = R
    M[:3, 3] = pos
    return M


class Cam:
    def __init__(self, pos, tgt, f=1350., roll=0., cx=W / 2, cy=H / 2):
        self.p = np.array(pos, float); fw = np.array(tgt, float) - self.p; fw /= np.linalg.norm(fw)
        up = np.array([0, 1, 0.]); rt = np.cross(fw, up); rt /= np.linalg.norm(rt); u = np.cross(rt, fw)
        cr, sr = math.cos(roll), math.sin(roll); rt, u = rt * cr + u * sr, -rt * sr + u * cr
        self.R = np.stack([rt, u, fw]); self.f = f; self.cx = cx; self.cy = cy

    def cam(self, P): return (np.asarray(P, float) - self.p) @ self.R.T

    def proj(self, Pc):
        z = np.maximum(Pc[:, 2], 1e-3)
        return np.stack([self.cx + self.f * Pc[:, 0] / z, self.cy - self.f * Pc[:, 1] / z], 1)


def clip_near(Pc, zn=.08):
    out = []; n = len(Pc)
    for i in range(n):
        a, b = Pc[i], Pc[(i + 1) % n]; ia, ib = a[2] >= zn, b[2] >= zn
        if ia: out.append(a)
        if ia != ib:
            k = (zn - a[2]) / (b[2] - a[2]); out.append(a + (b - a) * k)
    return np.array(out) if len(out) >= 3 else None


class Scene:
    """Collects faces; render() sorts far->near and draws."""
    def __init__(self, cam, fog=(14., 46., (34, 38, 54))): self.cam = cam; self.items = []; self.fog = fog

    def face(self, P, col, emit=0., outline=True, shade=True, n=None, bias=0.):
        P = np.asarray(P, float)
        if n is None:
            n = np.cross(P[1] - P[0], P[2] - P[0]); ln = np.linalg.norm(n); n = n / ln if ln > 0 else n
        c = P.mean(0)
        if np.dot(n, self.cam.p - c) <= 0: return          # back face
        Pc = self.cam.cam(P); Pc = clip_near(Pc)
        if Pc is None: return
        d = np.linalg.norm(c - self.cam.p)
        dd = d + bias
        if shade and not emit:
            k = .42 + .58 * max(0., float(np.dot(n, LIGHT)))
            k += .08 * n[1]
            col = tuple(min(255, int(v * k)) for v in col)
        if self.fog:
            f0, f1, fc = self.fog; a = min(max((d - f0) / (f1 - f0), 0.), 1.) * .85
            col = tuple(int(c * (1 - a) + q * a) for c, q in zip(col, fc))
        self.items.append((dd, 'f', self.cam.proj(Pc), col, emit, outline))

    def box(self, M, size, col, emit=0., outline=True, faces='all', top=None):
        sx, sy, sz = [s / 2 for s in size]
        L = np.array([[-sx, -sy, -sz], [sx, -sy, -sz], [sx, sy, -sz], [-sx, sy, -sz], [-sx, -sy, sz], [sx, -sy, sz], [sx, sy, sz], [-sx, sy, sz]])
        P = L @ M[:3, :3].T + M[:3, 3]
        F = {'front': [4, 5, 6, 7], 'back': [1, 0, 3, 2], 'left': [0, 4, 7, 3], 'right': [5, 1, 2, 6], 'top': [7, 6, 2, 3], 'bottom': [0, 1, 5, 4]}
        for k, idx in F.items():
            if faces != 'all' and k not in faces: continue
            c = top if (k == 'top' and top is not None) else col
            self.face(P[idx], c, emit, outline)
        return P

    def quad(self, P, tex, alpha=1., emit=0., two=False, shade=1.):
        """Textured quad, P = 4 world points (tl, tr, br, bl). tex = float RGBA."""
        P = np.asarray(P, float)
        n = np.cross(P[3] - P[0], P[1] - P[0]); n /= np.linalg.norm(n) + 1e-9
        c = P.mean(0)
        if not two and np.dot(n, self.cam.p - c) <= 0: return
        Pc = self.cam.cam(P)
        if (Pc[:, 2] < .1).any(): return
        self.items.append((np.linalg.norm(c - self.cam.p), 'q', self.cam.proj(Pc), tex, alpha, emit, shade))

    def sprite(self, pos, w, h, tex, alpha=1., emit=0., yaw=None):
        """Upright billboard-ish quad at pos (bottom centre), facing the camera unless yaw given."""
        if yaw is None:
            v = self.cam.p - np.asarray(pos, float); yaw = math.atan2(v[0], v[2])
        R = rot(yaw); x = R @ np.array([w / 2, 0, 0]); y = np.array([0, h, 0]); p = np.asarray(pos, float)
        self.quad([p - x + y, p + x + y, p + x, p - x], tex, alpha, emit, two=True)

    def render(self, base, glow_k=1.):
        img = base.copy(); gl = np.zeros((H // 4, W // 4, 3), np.float32)
        for it in sorted(self.items, key=lambda r: -r[0]):
            if it[1] == 'f':
                _, _, pts, col, emit, outl = it
                ip = np.round(pts * SC).astype(np.int32)
                cv2.fillConvexPoly(img, ip, col, cv2.LINE_AA, SH)
                if outl and len(ip) > 2:
                    oc = tuple(int(v * .55) for v in col)
                    cv2.polylines(img, [ip], True, oc, 2, cv2.LINE_AA, SH)
                if emit:
                    cv2.fillConvexPoly(gl, np.round(pts * SC / 4).astype(np.int32), tuple(v / 255 * emit for v in col), cv2.LINE_AA, SH)
            else:
                _, _, pts, tex, alpha, emit, shade = it
                x0, y0 = np.floor(pts.min(0)).astype(int) - 2; x1, y1 = np.ceil(pts.max(0)).astype(int) + 2
                x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
                if x1 <= x0 or y1 <= y0: continue
                h, w = tex.shape[:2]
                Mx = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), (pts - [x0, y0]).astype(np.float32))
                wp = cv2.warpPerspective(tex, Mx, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
                a = wp[..., 3:4] * alpha; sub = img[y0:y1, x0:x1].astype(np.float32)
                sub = sub * (1 - a) + wp[..., :3] * 255 * shade * a
                img[y0:y1, x0:x1] = np.clip(sub, 0, 255).astype(np.uint8)
                if emit:
                    s = cv2.resize(wp[..., :3] * a, ((x1 - x0) // 4 + 1, (y1 - y0) // 4 + 1))
                    gx0, gy0 = x0 // 4, y0 // 4; hh, ww = min(s.shape[0], gl.shape[0] - gy0), min(s.shape[1], gl.shape[1] - gx0)
                    gl[gy0:gy0 + hh, gx0:gx0 + ww] += s[:hh, :ww] * emit
        if glow_k:
            g = cv2.GaussianBlur(gl, (0, 0), 9) * 1.3 + cv2.GaussianBlur(gl, (0, 0), 30) * 1.1
            g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * glow_k
            img = np.clip(img.astype(np.float32) + g * 255, 0, 255).astype(np.uint8)
        return img


# ---------------------------------------------------------------- palette
INK = (14, 15, 20); SNOW = (222, 228, 236); GOLD = (255, 196, 92); GOLDD = (214, 150, 52); RED = (190, 30, 40); REDD = (130, 18, 26)
SKIN = (236, 196, 146); G1 = (46, 50, 60); G2 = (70, 74, 86); G3 = (98, 102, 114); G4 = (140, 144, 154)


def sky(top=(10, 12, 20), bot=(30, 34, 50), moon=None, stars=True):
    def mk():
        v = np.linspace(0, 1, H)[:, None, None]
        im = (np.array(top) * (1 - v) + np.array(bot) * v) * np.ones((1, W, 1))
        if stars:
            rng = np.random.default_rng(5)
            for _ in range(220):
                x, y = rng.integers(0, W), rng.integers(0, int(H * .55)); b = rng.uniform(80, 230)
                cv2.circle(im, (int(x), int(y)), int(rng.choice([1, 1, 1, 2])), (b, b, b * 1.02), -1, cv2.LINE_AA)
        if moon:
            mx, my, mr = moon
            g = np.zeros((H, W), np.float32); cv2.circle(g, (mx, my), mr, 1, -1, cv2.LINE_AA)
            halo = cv2.GaussianBlur(g, (0, 0), mr * .9)
            im = im + halo[..., None] * np.array([255, 226, 170]) * .55
            im = im * (1 - g[..., None]) + g[..., None] * np.array([255, 244, 214])
        return np.clip(im, 0, 255).astype(np.uint8)
    return cache(('sky', top, bot, moon, stars), mk)


def snowfall(img, t, amount=1., seed=3, speed=1.):
    rng = np.random.default_rng(seed); s = np.zeros((H // 2, W // 2), np.float32)
    n = int(180 * amount)
    X = rng.uniform(0, W / 2, n); Y = rng.uniform(0, H / 2, n); Z = rng.uniform(.35, 1.7, n); P = rng.uniform(0, 6.28, n)
    xs = (X + 14 * np.sin(t * .9 + P) * Z) % (W / 2); ys = (Y + t * 46 * Z * speed) % (H / 2)
    for x, y, z in zip(xs, ys, Z): cv2.circle(s, (int(x), int(y)), max(1, int(1.6 * z)), float(min(1, .55 * z)), -1, cv2.LINE_AA)
    s = cv2.resize(cv2.GaussianBlur(s, (0, 0), .9), (W, H))[..., None]
    return np.clip(img.astype(np.float32) * (1 - s * .9) + 245 * s * .9, 0, 255).astype(np.uint8)


def sign_tex(text, size=90, fg=(255, 214, 140), bg=(30, 30, 36), pad=26, track=4, border=None):
    def mk():
        t = text_rgba(text, size, fill=fg, track=track)
        ys, xs = np.where(t[..., 3] > .05); t = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h, w = t.shape[:2]; im = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32); im[..., :3] = np.array(bg) / 255; im[..., 3] = 1
        if border is not None: cv2.rectangle(im, (5, 5), (im.shape[1] - 6, im.shape[0] - 6), (*[c / 255 for c in border], 1), 5, cv2.LINE_AA)
        im[pad:pad + h, pad:pad + w, :3] = im[pad:pad + h, pad:pad + w, :3] * (1 - t[..., 3:4]) + t[..., :3] * t[..., 3:4]
        return im
    return cache(('sign', text, size, fg, bg, pad, track, border), mk)


def label_tex(text, size=60, fg=(250, 250, 250), track=2):
    def mk():
        t = text_rgba(text, size, fill=fg, track=track); ys, xs = np.where(t[..., 3] > .05)
        return t[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    return cache(('lbl', text, size, fg, track), mk)


def card_tex(name, h=900): return rgba(name, h)


# ---------------------------------------------------------------- buildings & props
def house(S, x, z, w=3.2, d=3., h=2.6, col=G2, roof=SNOW, yaw=0., win=GOLD, lit=1., door=REDD, seed=0):
    M = T((x, h / 2, z), rot(yaw)); S.box(M, (w, h, d), col)
    R = rot(yaw)
    # snowy roof slab + gable
    S.box(T((x, h + .18, z), R), (w + .35, .36, d + .35), roof)
    S.box(T((x, h + .55, z), R), (w * .7, .4, d * .7), roof)
    rng = np.random.default_rng(seed)
    fz = d / 2 + .02
    for i, wx in enumerate([-w * .28, w * .28]):
        on = lit * (.6 + .4 * rng.random())
        p = R @ np.array([wx, h * .58, fz]) + [x, 0, z]
        S.box(T(p, R), (.62, .62, .06), tuple(int(c * (.35 + .65 * on)) for c in win), emit=on * .9, outline=True)
        S.box(T(p + R @ np.array([0, -.36, .05]), R), (.76, .1, .14), roof)
    p = R @ np.array([0, .55, fz]) + [x, 0, z]
    S.box(T(p, R), (.66, 1.1, .08), door)


def tree(S, x, z, s=1., lights=True, t=0., star=True):
    S.box(T((x, .35 * s, z)), (.3 * s, .7 * s, .3 * s), (74, 52, 36))
    cols = [(34, 56, 46), (40, 66, 54), (48, 78, 62)]
    for i, (y, w) in enumerate([(1.0, 1.9), (1.75, 1.45), (2.45, 1.0), (3.05, .55)]):
        S.box(T((x, y * s, z), rot(i * .4)), (w * s, .62 * s, w * s), cols[i % 3], top=(210, 220, 228))
    if lights:
        rng = np.random.default_rng(abs(int(x * 10 + z * 7)))
        for k in range(14):
            a = rng.uniform(0, 6.28); yy = rng.uniform(.9, 3.0); r = (1.9 - (yy - .9) * .62) * .52
            on = .55 + .45 * math.sin(t * 3 + k * 1.7)
            col = GOLD if k % 3 else RED
            S.box(T((x + r * math.cos(a) * s, yy * s, z + r * math.sin(a) * s)), (.1 * s, .1 * s, .1 * s), col, emit=on, outline=False)
    if star:
        S.box(T((x, 3.5 * s, z), rot(t, 0, .785)), (.32 * s, .32 * s, .1 * s), GOLD, emit=1.2, outline=False)


def lamp(S, x, z, t=0., h=2.6):
    S.box(T((x, h / 2, z)), (.12, h, .12), G1)
    S.box(T((x, h + .15, z)), (.4, .3, .4), GOLD, emit=1.3)
    S.box(T((x, h + .38, z)), (.5, .12, .5), SNOW)


def ground(S, col=(196, 202, 214), y=0., ext=60., cx=0., cz=0.):
    n = 6; step = ext * 2 / n
    for i in range(n):
        for j in range(n):
            x0 = cx - ext + i * step; z0 = cz - ext + j * step
            S.face([(x0, y, z0 + step), (x0 + step, y, z0 + step), (x0 + step, y, z0), (x0, y, z0)], col, outline=False, n=np.array([0, 1., 0]), bias=1000.)


def gift(S, x, y, z, s=.6, col=RED, rib=GOLD, yaw=0., lid=0., lid_spin=0.):
    R = rot(yaw)
    S.box(T((x, y + s * .42, z), R), (s, s * .84, s), col)
    S.box(T((x, y + s * .42, z), R), (s * 1.01, s * .85, s * .16), rib, outline=False)
    S.box(T((x, y + s * .42, z), R), (s * .16, s * .85, s * 1.01), rib, outline=False)
    ly = y + s * .9 + lid
    S.box(T((x, ly, z), rot(yaw + lid_spin, lid_spin * .3)), (s * 1.1, s * .16, s * 1.1), col)
    S.box(T((x, ly + .02, z), rot(yaw + lid_spin, lid_spin * .3)), (s * .18, s * .18, s * 1.12), rib, outline=False)


# ---------------------------------------------------------------- characters
def person(S, x, z, yaw=0., t=0., walk=0., wave=0., arms=None, look=0., bob=0., scale=1.,
           jacket=(52, 58, 74), pants=(38, 40, 48), hat=RED, pom=SNOW, scarf=RED, skin=SKIN, mouth='flat', eyes=True,
           hat_kind='beanie', hold=None, y0=0., lean=0., shirt_tex=None):
    """Blocky toy person (natural proportions: arms reach mid-thigh). Origin = feet centre."""
    s = scale; R0 = rot(yaw, lean); base = np.array([x, y0, z], float)
    sw = math.sin(t * 7.5) * walk
    by = abs(math.sin(t * 7.5)) * .04 * walk + bob
    def P(v): return base + R0 @ (np.array(v) * s)
    # legs
    for side, a in ((-1, sw), (1, -sw)):
        Rl = R0 @ rot(0, a * .55); hip = P((side * .14, .74 + by / s, 0))
        S.box(T(hip + Rl @ np.array([0, -.35 * s, 0]), Rl), (.24 * s, .72 * s, .28 * s), pants)
        S.box(T(hip + Rl @ np.array([0, -.7 * s, .05 * s]), Rl), (.26 * s, .12 * s, .36 * s), INK)
    # torso
    tc = P((0, 1.13 + by / s, 0))
    S.box(T(tc, R0), (.62 * s, .78 * s, .34 * s), jacket)
    if shirt_tex is not None:
        q = [P((-.29, 1.5 + by / s, .175)), P((.29, 1.5 + by / s, .175)), P((.29, .78 + by / s, .175)), P((-.29, .78 + by / s, .175))]
        S.quad(q, shirt_tex, 1.)
    if scarf:
        S.box(T(P((0, 1.52 + by / s, 0)), R0), (.56 * s, .14 * s, .4 * s), scarf)
        S.box(T(P((.16, 1.32 + by / s, .2)), R0 @ rot(0, .15)), (.14 * s, .36 * s, .06 * s), scarf)
    # arms (shoulder pivot); arms = (left_pitch, right_pitch, left_roll, right_roll)
    if arms is None:
        arms = (-sw * .7, sw * .7, .06, -.06)
        if wave: arms = (arms[0], -2.6 + .35 * math.sin(t * 10), arms[2], -.35)
    for side, pa, ra in ((-1, arms[0], arms[2]), (1, arms[1], arms[3])):
        Ra = R0 @ rot(0, pa, ra * side * -1 if False else ra)
        sh = P((side * .43, 1.46 + by / s, 0))
        S.box(T(sh + Ra @ np.array([0, -.33 * s, 0]), Ra), (.22 * s, .7 * s, .24 * s), jacket)
        S.box(T(sh + Ra @ np.array([0, -.72 * s, 0]), Ra), (.2 * s, .14 * s, .22 * s), skin)
    # head
    Rh = R0 @ rot(look)
    hc = P((0, 1.83 + by / s, 0))
    S.box(T(hc, Rh), (.52 * s, .5 * s, .48 * s), skin)
    if eyes:
        for ex in (-.11, .11):
            S.box(T(hc + Rh @ np.array([ex * s, .04 * s, .245 * s]), Rh), (.07 * s, .1 * s, .02 * s), INK, outline=False)
        if mouth == 'flat': S.box(T(hc + Rh @ np.array([0, -.12 * s, .245 * s]), Rh), (.14 * s, .03 * s, .02 * s), (120, 60, 50), outline=False)
        elif mouth == 'o': S.box(T(hc + Rh @ np.array([0, -.12 * s, .245 * s]), Rh), (.1 * s, .1 * s, .02 * s), (90, 30, 30), outline=False)
        elif mouth == 'smile':
            for mx, my in ((-.07, -.1), (0, -.13), (.07, -.1)):
                S.box(T(hc + Rh @ np.array([mx * s, my * s, .245 * s]), Rh), (.07 * s, .03 * s, .02 * s), (120, 50, 45), outline=False)
    if hat_kind == 'beanie' and hat:
        S.box(T(hc + Rh @ np.array([0, .3 * s, 0]), Rh), (.56 * s, .18 * s, .52 * s), hat)
        S.box(T(hc + Rh @ np.array([0, .22 * s, 0]), Rh), (.58 * s, .08 * s, .54 * s), pom)
        S.box(T(hc + Rh @ np.array([0, .46 * s, 0]), Rh), (.16 * s, .14 * s, .16 * s), pom)
    elif hat_kind == 'santa':
        S.box(T(hc + Rh @ np.array([0, .3 * s, 0]), Rh), (.56 * s, .2 * s, .52 * s), RED)
        S.box(T(hc + Rh @ np.array([.1 * s, .48 * s, -.05 * s]), Rh @ rot(0, 0, -.5)), (.3 * s, .22 * s, .3 * s), RED)
        S.box(T(hc + Rh @ np.array([0, .2 * s, 0]), Rh), (.6 * s, .1 * s, .56 * s), SNOW)
        S.box(T(hc + Rh @ np.array([.26 * s, .5 * s, -.05 * s]), Rh), (.14 * s, .14 * s, .14 * s), SNOW)
    elif hat_kind == 'hair':
        S.box(T(hc + Rh @ np.array([0, .26 * s, -.03 * s]), Rh), (.56 * s, .12 * s, .54 * s), hat)
    return hc


FOLK = [dict(jacket=(64, 70, 84), hat=(196, 150, 60), scarf=None, hat_kind='beanie', pom=(230, 230, 230)),
        dict(jacket=(90, 40, 44), hat=(40, 40, 46), scarf=GOLDD, hat_kind='hair'),
        dict(jacket=(120, 124, 132), hat=RED, scarf=None, hat_kind='beanie'),
        dict(jacket=(40, 60, 56), hat=(60, 44, 34), scarf=RED, hat_kind='hair'),
        dict(jacket=(150, 120, 70), hat=G1, scarf=SNOW, hat_kind='beanie', pom=G3),
        dict(jacket=(70, 50, 80), hat=(30, 26, 24), scarf=None, hat_kind='hair')]
SKINS = [(236, 196, 146), (214, 166, 120), (190, 140, 100), (240, 206, 166), (176, 124, 86)]


def folk(S, i, x, z, **kw):
    d = dict(FOLK[i % len(FOLK)]); d['skin'] = SKINS[i % len(SKINS)]; d.update(kw)
    return person(S, x, z, **d)


def kid(S, x, z, **kw):
    """The narrator: original blocky kid - green knitted beanie, red scarf, dark coat."""
    d = dict(jacket=(46, 52, 66), hat=(46, 96, 72), pom=SNOW, scarf=RED, hat_kind='beanie')
    d.update(kw); return person(S, x, z, **d)


def bubble_tex(text, size=64, bg=(250, 250, 250), fg=(16, 16, 18)):
    def mk():
        t = text_rgba(text, size, fill=fg, track=1); ys, xs = np.where(t[..., 3] > .05); t = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h, w = t.shape[:2]; pw, ph = w + 60, h + 44
        im = np.zeros((ph + 30, pw, 4), np.float32)
        col = (*[c / 255 for c in bg], 1.)
        cv2.rectangle(im, (16, 0), (pw - 17, ph), col, -1); cv2.rectangle(im, (0, 16), (pw, ph - 16), col, -1)
        for cx, cy in ((16, 16), (pw - 17, 16), (16, ph - 16), (pw - 17, ph - 16)): cv2.circle(im, (cx, cy), 16, col, -1, cv2.LINE_AA)
        cv2.fillConvexPoly(im, np.int32([[pw // 2 - 18, ph - 2], [pw // 2 + 14, ph - 2], [pw // 2 - 10, ph + 28]]), col, cv2.LINE_AA)
        im[22:22 + h, 30:30 + w, :3] = im[22:22 + h, 30:30 + w, :3] * (1 - t[..., 3:4]) + t[..., :3] * t[..., 3:4]
        return im
    return cache(('bub', text, size, bg, fg), mk)


def blob(S, x, z, r=.45, col=(150, 156, 170), y=.012):
    a = np.linspace(0, 6.283, 13)[:-1]
    S.face([(x + r * math.cos(v), y, z - r * .8 * math.sin(v)) for v in a][::-1], col, outline=False, shade=False, n=np.array([0, 1., 0]), bias=500.)
