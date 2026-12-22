"""v32_chara.py - cartoon character rig for Video 32 (front / back views, POV sleeves).
Cel shading from one key-light direction + rim light on the lit edge, thick ink outline.
Main character (kamu): red knit beanie + white pompom, mustard scarf, forest-green sweater with a red zigzag knit band.
Partner: long brown hair with a red bow clip, teal cardigan over a cream turtleneck."""
import math
import numpy as np, cv2
from worlds import W, H

INK = np.array([.07, .05, .05], np.float32)
SKIN = np.array([.96, .80, .66], np.float32)

LOOKS = {
    'mc': dict(skin=(.96, .80, .66), hair=(.16, .10, .07), hairstyle='short', top=(.10, .40, .26), band=(.82, .14, .14), band2=(.98, .94, .86),
               hat='beanie', hatc=(.84, .13, .13), scarf=(.95, .72, .20), collar=None, brow=(.16, .10, .07)),
    'partner': dict(skin=(.97, .83, .72), hair=(.36, .20, .11), hairstyle='long', top=(.16, .55, .55), band=None, band2=None,
                    hat='bow', hatc=(.85, .15, .18), scarf=None, collar=(.97, .94, .86), brow=(.30, .17, .09), lash=True),
    'g1': dict(skin=(.86, .66, .50), hair=(.08, .06, .05), hairstyle='spiky', top=(.80, .30, .24), band=(.98, .94, .86), band2=None, hat='santa', hatc=(.82, .12, .12), scarf=None, collar=None, brow=(.08, .06, .05)),
    'g2': dict(skin=(.98, .86, .74), hair=(.55, .35, .15), hairstyle='bun', top=(.95, .78, .30), band=None, band2=None, hat=None, scarf=None, collar=(.98, .98, .96), brow=(.45, .28, .12), lash=True),
    'g3': dict(skin=(.76, .56, .42), hair=(.12, .08, .06), hairstyle='curly', top=(.30, .42, .62), band=(.95, .95, .95), band2=None, hat=None, scarf=None, collar=None, brow=(.12, .08, .06)),
    'g4': dict(skin=(.94, .78, .64), hair=(.20, .12, .08), hairstyle='short', top=(.55, .32, .48), band=None, band2=None, hat='santa', hatc=(.82, .12, .12), scarf=(.85, .85, .85), collar=None, brow=(.2, .12, .08)),
}


class Rig:
    def __init__(self, x0, y0, x1, y1, light=(-.7, -.7), rimc=(1., .85, .6), rimk=.45):
        self.x0, self.y0 = int(max(0, x0)), int(max(-400, y0)); self.x1, self.y1 = int(min(W, x1)), int(min(H + 400, y1))
        self.w, self.h = max(2, self.x1 - self.x0), max(2, self.y1 - self.y0)
        if self.x1 <= self.x0: self.x1 = self.x0 + 2
        self.c = np.zeros((self.h, self.w, 3), np.float32); self.a = np.zeros((self.h, self.w), np.float32)
        self.L = np.array(light, np.float32) / (np.hypot(*light) + 1e-6); self.rimc = np.array(rimc, np.float32); self.rimk = rimk
    def Z(self): return np.zeros((self.h, self.w), np.float32)
    def p(self, x, y): return (int(round(x - self.x0)), int(round(y - self.y0)))
    def ell(self, x, y, rx, ry, ang=0, a0=0, a1=360, m=None):
        m = self.Z() if m is None else m; cv2.ellipse(m, self.p(x, y), (max(1, int(rx)), max(1, int(ry))), ang, a0, a1, 1., -1, cv2.LINE_AA); return m
    def poly(self, pts, m=None):
        m = self.Z() if m is None else m; cv2.fillPoly(m, [np.int32([self.p(x, y) for x, y in pts])], 1., cv2.LINE_AA); return m
    def line(self, x0, y0, x1, y1, w, m=None):
        m = self.Z() if m is None else m; cv2.line(m, self.p(x0, y0), self.p(x1, y1), 1., max(1, int(w)), cv2.LINE_AA); return m
    def paint(self, m, col, ow=7, sh=.26, rim=True, s=1.):
        col = np.asarray(col, np.float32); o = max(2, int(16 * s))
        dx, dy = int(self.L[0] * o), int(self.L[1] * o)
        cov = np.roll(np.roll(m, -dy, 0), -dx, 1)  # mask pushed away from the light
        shade = np.clip(m - np.roll(np.roll(m, dy, 0), dx, 1), 0, 1)  # far side crescent
        lit = np.clip(m - cov, 0, 1) if rim else 0
        shade = cv2.GaussianBlur(shade, (0, 0), 1.2) * m
        col_img = col * (1 - sh * shade[..., None])
        if rim: col_img = col_img + self.rimc * (cv2.GaussianBlur(lit, (0, 0), 1.5) * m)[..., None] * self.rimk
        ol = np.clip(cv2.dilate(m, np.ones((ow, ow), np.uint8)) - m, 0, 1)
        self.c = self.c * (1 - m[..., None]) + col_img * m[..., None]
        self.c = self.c * (1 - ol[..., None]) + INK * ol[..., None]
        self.a = np.maximum(self.a, np.clip(m + ol, 0, 1))
    def flat(self, m, col, k=1.):
        self.c = self.c * (1 - m[..., None] * k) + np.asarray(col, np.float32) * m[..., None] * k
    def comp(self, c, k=1., shadow=.45):
        if self.x1 - self.x0 < 4 or self.x0 >= W or self.x1 <= 0: return c
        y0, y1 = max(0, self.y0), min(H, self.y1); sy0 = y0 - self.y0; sy1 = sy0 + (y1 - y0)
        if y1 <= y0: return c
        a = self.a[sy0:sy1] * k; rgb = self.c[sy0:sy1]
        if shadow > 0:
            M = np.float32([[1, 0, int(-self.L[0] * 22)], [0, 1, 18]])
            s = cv2.GaussianBlur(cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), borderValue=0), (0, 0), 16) * shadow
            c[y0:y1, self.x0:self.x1] *= (1 - s[..., None])
        c[y0:y1, self.x0:self.x1] = c[y0:y1, self.x0:self.x1] * (1 - a[..., None]) + rgb * a[..., None]
        return c


def _zigzag(R, x0, x1, y, amp, col, w, s):
    pts = []; n = int((x1 - x0) / (28 * s)) + 1
    for i in range(n + 1): pts.append((x0 + i * (x1 - x0) / n, y + (amp if i % 2 else -amp)))
    m = R.Z(); cv2.polylines(m, [np.int32([R.p(*q) for q in pts])], False, 1., max(2, int(w)), cv2.LINE_AA); return m


def _torso(R, L, x, y, s, back=False):
    """sweater body from the shoulders down (head centre at x,y)"""
    sy = y + 150 * s
    m = R.ell(x - 105 * s, sy + 55 * s, 95 * s, 70 * s); R.ell(x + 105 * s, sy + 55 * s, 95 * s, 70 * s, m=m)
    R.poly([(x - 195 * s, sy + 60 * s), (x + 195 * s, sy + 60 * s), (x + 215 * s, sy + 900 * s), (x - 215 * s, sy + 900 * s)], m=m)
    R.ell(x, sy + 30 * s, 120 * s, 50 * s, m=m)
    R.paint(m, L['top'], s=s)
    if L.get('band') is not None:
        bm = R.Z(); cv2.rectangle(bm, R.p(x - 230 * s, sy + 170 * s), R.p(x + 230 * s, sy + 250 * s), 1., -1); bm *= m
        R.flat(bm, L['band'])
        R.flat(_zigzag(R, x - 230 * s, x + 230 * s, sy + 210 * s, 18 * s, 0, 9 * s, s) * m, L['band2'] if L.get('band2') is not None else np.asarray(L['top']) * .8)
        for yy in (sy + 170 * s, sy + 250 * s): R.flat(R.line(x - 230 * s, yy, x + 230 * s, yy, 4 * s) * m, INK, .5)
    # knit rib texture lines
    rb = R.Z()
    for k in range(-6, 7): cv2.line(rb, R.p(x + k * 32 * s, sy + 290 * s), R.p(x + k * 34 * s, sy + 900 * s), 1., max(1, int(2 * s)))
    R.flat(rb * m, np.asarray(L['top']) * .82, .5)
    if L.get('collar') is not None and not back:
        R.paint(R.ell(x, sy + 5 * s, 78 * s, 44 * s), L['collar'], ow=6, s=s)
        if L.get('hairstyle') == 'long':  # open cardigan edges
            for sd in (-1, 1): R.paint(R.poly([(x + sd * 30 * s, sy + 40 * s), (x + sd * 80 * s, sy + 40 * s), (x + sd * 70 * s, sy + 900 * s), (x + sd * 20 * s, sy + 900 * s)]), L['collar'], ow=5, s=s)
            for k in range(3): R.paint(R.ell(x - 45 * s, sy + (180 + k * 110) * s, 11 * s, 11 * s), (.85, .7, .4), ow=4, s=s)


def _scarf(R, L, x, y, s, back=False):
    if L.get('scarf') is None: return
    sy = y + 150 * s; col = L['scarf']
    R.paint(R.ell(x, sy + 10 * s, 120 * s, 46 * s), col, s=s)
    if back:
        R.paint(R.ell(x - 20 * s, sy + 30 * s, 34 * s, 26 * s), col, s=s); return
    tail = R.poly([(x + 40 * s, sy + 20 * s), (x + 100 * s, sy + 20 * s), (x + 115 * s, sy + 260 * s), (x + 55 * s, sy + 270 * s)])
    R.paint(tail, col, s=s)
    for k in range(3):
        yy = sy + (90 + 50 * k) * s
        R.flat(R.line(x - 60 * s, yy, x + 130 * s, yy + 4 * s, 7 * s) * tail, (.80, .20, .15), .9)


def _arm(R, L, x0, y0, x1, y1, s, hand=True):
    m = R.line(x0, y0, x1, y1, 70 * s); R.ell(x0, y0, 36 * s, 36 * s, m=m)
    R.paint(m, L['top'], s=s)
    ang = math.atan2(y1 - y0, x1 - x0); cx_, cy_ = x1 - math.cos(ang) * 22 * s, y1 - math.sin(ang) * 22 * s
    cf = R.line(cx_ - math.cos(ang) * 14 * s, cy_ - math.sin(ang) * 14 * s, cx_ + math.cos(ang) * 10 * s, cy_ + math.sin(ang) * 10 * s, 78 * s)
    R.paint(cf, L['band'] if L.get('band') is not None else np.asarray(L['top']) * .85, ow=5, s=s)
    if hand:
        hx, hy = x1 + math.cos(ang) * 28 * s, y1 + math.sin(ang) * 28 * s
        hm = R.ell(hx, hy, 34 * s, 38 * s, math.degrees(ang))
        R.ell(hx + math.cos(ang + 1.2) * 30 * s, hy + math.sin(ang + 1.2) * 30 * s, 14 * s, 22 * s, math.degrees(ang) + 40, m=hm)
        R.paint(hm, L['skin'], ow=6, s=s)


def _hair_back(R, L, x, y, s):
    st = L['hairstyle']; col = L['hair']
    if st == 'long': R.paint(R.poly([(x - 120 * s, y - 40 * s), (x + 120 * s, y - 40 * s), (x + 150 * s, y + 230 * s), (x - 150 * s, y + 230 * s)]), col, s=s)
    if st == 'bun': R.paint(R.ell(x, y - 130 * s, 55 * s, 50 * s), col, s=s)


def _face(R, L, x, y, s, expr='smile', gaze=(0, 0), blink=0.):
    skin = L['skin']
    for sd in (-1, 1): R.paint(R.ell(x + sd * 104 * s, y + 12 * s, 22 * s, 30 * s), skin, ow=6, s=s)
    R.paint(R.ell(x, y, 106 * s, 118 * s), skin, s=s)
    # cheeks
    for sd in (-1, 1): R.flat(cv2.GaussianBlur(R.ell(x + sd * 58 * s, y + 50 * s, 22 * s, 13 * s), (0, 0), 5 * s + .1), (.96, .52, .50), .55)
    # eyes
    for sd in (-1, 1):
        ex, ey = x + sd * 40 * s, y + 8 * s
        if expr in ('happy', 'joy') or blink > .5:
            m = R.Z(); cv2.ellipse(m, R.p(ex, ey + 6 * s), (int(18 * s), int(13 * s)), 0, 200, 340, 1., max(2, int(6 * s)), cv2.LINE_AA); R.flat(m, INK)
        else:
            R.paint(R.ell(ex, ey, 17 * s, 22 * s), (1., 1., 1.), ow=5, rim=False, s=s)
            px, py = ex + gaze[0] * 6 * s, ey + 3 * s + gaze[1] * 6 * s
            R.flat(R.ell(px, py, 10 * s, 14 * s), (.18, .11, .07)); R.flat(R.ell(px - 3 * s, py - 5 * s, 4 * s, 4 * s), (1, 1, 1))
            if L.get('lash'): R.flat(R.line(ex + sd * 14 * s, ey - 16 * s, ex + sd * 26 * s, ey - 24 * s, 5 * s), INK)
        bw = R.Z(); up = -6 if expr in ('wow', 'o') else 0
        tilt = -sd * 16 if expr == 'sad' else sd * 8
        cv2.ellipse(bw, R.p(ex, ey - 34 * s + up * s), (int(22 * s), int(9 * s)), tilt, 200, 340, 1., max(2, int(7 * s)), cv2.LINE_AA); R.flat(bw, L['brow'])
    nm = R.Z(); cv2.ellipse(nm, R.p(x, y + 38 * s), (int(9 * s), int(7 * s)), 0, 0, 180, 1., max(2, int(4 * s)), cv2.LINE_AA); R.flat(nm, np.asarray(skin) * .7)
    if expr in ('o', 'wow'):
        R.paint(R.ell(x, y + 72 * s, 17 * s, 22 * s), (.45, .10, .12), ow=5, rim=False, s=s)
    elif expr in ('joy', 'grin'):
        m = R.ell(x, y + 64 * s, 36 * s, 30 * s, 0, 0, 180); R.paint(m, (.50, .12, .14), ow=5, rim=False, s=s)
        R.flat(R.ell(x, y + 64 * s + 2, 30 * s, 9 * s, 0, 0, 180), (1, 1, 1))
    elif expr == 'sad':
        m = R.Z(); cv2.ellipse(m, R.p(x, y + 78 * s), (int(22 * s), int(12 * s)), 0, 200, 340, 1., max(2, int(6 * s)), cv2.LINE_AA); R.flat(m, INK)
    else:
        m = R.Z(); cv2.ellipse(m, R.p(x, y + 58 * s), (int(30 * s), int(18 * s)), 0, 15, 165, 1., max(2, int(6 * s)), cv2.LINE_AA); R.flat(m, INK)


def _hair_front(R, L, x, y, s):
    st = L['hairstyle']; col = L['hair']
    if st == 'short':
        m = R.ell(x, y - 60 * s, 112 * s, 72 * s, 0, 180, 360)
        R.poly([(x - 110 * s, y - 60 * s), (x - 60 * s, y - 20 * s), (x - 20 * s, y - 50 * s), (x + 30 * s, y - 22 * s), (x + 80 * s, y - 48 * s), (x + 112 * s, y - 40 * s), (x + 110 * s, y - 70 * s), (x - 110 * s, y - 70 * s)], m=m)
        R.paint(m, col, s=s)
    elif st == 'spiky':
        pts = [(x - 115 * s, y - 20 * s)] + [(x + (-100 + 25 * k) * s, y - (150 if k % 2 else 95) * s) for k in range(9)] + [(x + 115 * s, y - 20 * s), (x + 60 * s, y - 55 * s), (x - 60 * s, y - 55 * s)]
        R.paint(R.poly(pts), col, s=s)
    elif st == 'curly':
        m = R.Z()
        for k in range(9):
            a = math.pi * (1.05 + k * .11); R.ell(x + 108 * s * math.cos(a), y - 30 * s + 100 * s * math.sin(a), 42 * s, 42 * s, m=m)
        R.paint(m, col, s=s)
    elif st in ('long', 'bun'):
        m = R.ell(x, y - 55 * s, 115 * s, 80 * s, 0, 180, 360)
        R.poly([(x - 115 * s, y - 55 * s), (x - 20 * s, y - 25 * s), (x + 10 * s, y - 60 * s), (x + 115 * s, y - 55 * s)], m=m)
        if st == 'long':
            for sd in (-1, 1): R.poly([(x + sd * 100 * s, y - 70 * s), (x + sd * 128 * s, y - 40 * s), (x + sd * 130 * s, y + 160 * s), (x + sd * 95 * s, y + 140 * s)], m=m)
        R.paint(m, col, s=s)


def _hat(R, L, x, y, s, back=False):
    h = L.get('hat')
    if h == 'beanie':
        dome = R.ell(x, y - 70 * s, 118 * s, 110 * s, 0, 180, 360); R.paint(dome, L['hatc'], s=s)
        rb = R.Z()
        for k in range(-5, 6): cv2.line(rb, R.p(x + k * 20 * s, y - 75 * s), R.p(x + k * 14 * s, y - 170 * s), 1., max(1, int(3 * s)))
        R.flat(rb * dome, np.asarray(L['hatc']) * .78, .7)
        cuff = R.Z(); cv2.rectangle(cuff, R.p(x - 124 * s, y - 92 * s), R.p(x + 124 * s, y - 48 * s), 1., -1); R.ell(x - 120 * s, y - 70 * s, 14 * s, 22 * s, m=cuff); R.ell(x + 120 * s, y - 70 * s, 14 * s, 22 * s, m=cuff)
        R.paint(cuff, (.98, .94, .86), s=s)
        for k in range(-5, 6): R.flat(R.line(x + k * 22 * s, y - 88 * s, x + k * 22 * s, y - 52 * s, 3 * s), (.85, .80, .72))
        pm = R.Z()
        for a in range(0, 360, 45): R.ell(x + 22 * s * math.cos(math.radians(a)), y - 192 * s + 22 * s * math.sin(math.radians(a)), 22 * s, 22 * s, m=pm)
        R.ell(x, y - 192 * s, 34 * s, 34 * s, m=pm); R.paint(pm, (1., 1., 1.), s=s)
    elif h == 'santa':
        R.paint(R.poly([(x - 110 * s, y - 70 * s), (x + 110 * s, y - 70 * s), (x + 160 * s, y - 170 * s), (x + 40 * s, y - 210 * s)]), L['hatc'], s=s)
        R.paint(R.ell(x + 165 * s, y - 165 * s, 30 * s, 30 * s), (1, 1, 1), s=s)
        R.paint(R.poly([(x - 125 * s, y - 95 * s), (x + 125 * s, y - 95 * s), (x + 125 * s, y - 55 * s), (x - 125 * s, y - 55 * s)]), (1, 1, 1), s=s)
    elif h == 'bow':
        bx, by = x + 80 * s, y - 100 * s
        for sd in (-1, 1): R.paint(R.poly([(bx, by), (bx + sd * 50 * s, by - 32 * s), (bx + sd * 50 * s, by + 32 * s)]), L['hatc'], ow=5, s=s)
        R.paint(R.ell(bx, by, 13 * s, 13 * s), np.asarray(L['hatc']) * .8, ow=5, s=s)


def draw(c, x, y, s=1., look='mc', view='front', expr='smile', arms='down', gaze=(0, 0), light=(-.7, -.7), rimc=(1., .85, .6), rimk=.45, k=1., arm_t=1., hold=None, blink=0.):
    """character with head centre at (x,y). arms: down | up | hold | phone | point | wave. Returns (canvas, info)"""
    L = LOOKS[look] if isinstance(look, str) else look
    R = Rig(x - 470 * s, y - 520 * s, x + 470 * s, y + 1100 * s, light, rimc, rimk)
    info = {}
    sy = y + 150 * s
    back = view == 'back'
    # arms behind body for down / hold
    if not back: _hair_back(R, L, x, y, s)
    if arms == 'down':
        for sd in (-1, 1): _arm(R, L, x + sd * 170 * s, sy + 70 * s, x + sd * 200 * s, sy + 420 * s, s)
    _torso(R, L, x, y, s, back)
    R.paint(R.poly([(x - 40 * s, y + 80 * s), (x + 40 * s, y + 80 * s), (x + 44 * s, sy + 20 * s), (x - 44 * s, sy + 20 * s)]), np.asarray(L['skin']) * .86, ow=5, s=s)
    _scarf(R, L, x, y, s, back)
    if back:
        for sd in (-1, 1): R.paint(R.ell(x + sd * 104 * s, y + 12 * s, 22 * s, 30 * s), L['skin'], ow=6, s=s)
        hm = R.ell(x, y - 5 * s, 112 * s, 124 * s)
        if L['hairstyle'] == 'long': R.poly([(x - 120 * s, y - 20 * s), (x + 120 * s, y - 20 * s), (x + 150 * s, y + 240 * s), (x - 150 * s, y + 240 * s)], m=hm)
        if L['hairstyle'] == 'bun': R.ell(x, y - 130 * s, 55 * s, 50 * s, m=hm)
        R.paint(hm, L['hair'], s=s)
        if L['hairstyle'] == 'long':
            for kk in range(-3, 4): R.flat(R.line(x + kk * 30 * s, y - 60 * s, x + kk * 36 * s, y + 220 * s, 4 * s) * hm, np.asarray(L['hair']) * .75, .8)
        if L['hairstyle'] == 'curly':
            m = R.Z()
            for kk in range(12):
                a = kk / 12 * 2 * math.pi; R.ell(x + 100 * s * math.cos(a), y - 10 * s + 110 * s * math.sin(a), 40 * s, 40 * s, m=m)
            R.paint(m, L['hair'], s=s)
        _hat(R, L, x, y, s, True)
    else:
        _face(R, L, x, y, s, expr, gaze, blink)
        _hair_front(R, L, x, y, s)
        _hat(R, L, x, y, s)
    a = arm_t
    if arms == 'up':
        for sd in (-1, 1): _arm(R, L, x + sd * 170 * s, sy + 70 * s, x + sd * (230 + 40 * a) * s, sy + (60 - 380 * a) * s, s)
    elif arms == 'hold':
        hx = hold or (x, sy + 300 * s)
        for sd in (-1, 1): _arm(R, L, x + sd * 170 * s, sy + 70 * s, hx[0] + sd * 150 * s, hx[1], s)
        info['hands'] = [(hx[0] - 150 * s, hx[1]), (hx[0] + 150 * s, hx[1])]
    elif arms == 'phone':
        _arm(R, L, x - 170 * s, sy + 70 * s, x - 200 * s, sy + 420 * s, s)
        ex, ey = x + 250 * s, sy + (60 - 330 * a) * s; _arm(R, L, x + 170 * s, sy + 70 * s, ex, ey, s, hand=False)
        info['phone'] = (ex + 20 * s, ey - 80 * s)
    elif arms == 'point':
        _arm(R, L, x - 170 * s, sy + 70 * s, x - 200 * s, sy + 420 * s, s)
        _arm(R, L, x + 170 * s, sy + 70 * s, x + 40 * s, sy + 150 * s, s)
    elif arms == 'wave':
        _arm(R, L, x - 170 * s, sy + 70 * s, x - 200 * s, sy + 420 * s, s)
        _arm(R, L, x + 170 * s, sy + 70 * s, x + 280 * s, sy - 200 * s * a, s)
    c = R.comp(c, k)
    return c, info


def pov_sleeve(c, wx, wy, side=1, look='mc', s=1., ang=None, light=(-.7, -.7)):
    """first-person sleeve from off-screen bottom corner to the wrist (wx,wy), knit cuff at the wrist"""
    L = LOOKS[look]
    ex, ey = wx + side * 160 * s, H + 300
    R = Rig(min(wx, ex) - 200 * s, min(wy, ey) - 200 * s, max(wx, ex) + 200 * s, H + 10, light)
    m = R.line(wx, wy, ex, ey, 180 * s); R.paint(m, L['top'], s=s)
    a = math.atan2(ey - wy, ex - wx); cx_, cy_ = wx + math.cos(a) * 40 * s, wy + math.sin(a) * 40 * s
    cf = R.line(cx_ - math.cos(a) * 30 * s, cy_ - math.sin(a) * 30 * s, cx_ + math.cos(a) * 40 * s, cy_ + math.sin(a) * 40 * s, 200 * s)
    R.paint(cf, L['band'] if L.get('band') is not None else np.asarray(L['top']) * .8, s=s)
    if L.get('band2') is not None:
        z = R.Z(); n = 8
        px, py = -math.sin(a), math.cos(a)
        pts = [(cx_ + px * (-95 + 190 * i / n) * s + math.cos(a) * (12 if i % 2 else -12) * s, cy_ + py * (-95 + 190 * i / n) * s + math.sin(a) * (12 if i % 2 else -12) * s) for i in range(n + 1)]
        cv2.polylines(z, [np.int32([R.p(*q) for q in pts])], False, 1., max(2, int(8 * s)), cv2.LINE_AA); R.flat(z * cf, L['band2'])
    return R.comp(c, 1., .3)
