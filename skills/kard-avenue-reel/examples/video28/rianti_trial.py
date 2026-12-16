"""rianti_trial.py - trial hook world 'coll' (hook D): your collection on a desk -> one card lifts, push to
'Illus. Rianti Hidayat' -> whip to a 3D map of Indonesia, pin drops on Bandung.
python3 rianti_trial.py NAME OUTDIR [--part k/n] [t ...]   (REEL=trial.json)
"""
import sys, os, math, json
import numpy as np, cv2
from PIL import Image
from rianti_v3 import *
import rianti_v3 as R3
from worlds import focus_blur, eback, noise, rgba, corners3d
from op16_worlds import mhit, label

CARDS = ['impidimp.png', 'magearna.png', 'electivire.png', 'turtonator.png', 'pikachu35.png', 'beartic.png', 'zapdos_jp.png', 'togedemaru.png', 'bouffalant_jp.png']
PK = 4                      # index of the hero card (Pikachu 19/30)
DW, DH = 2300, 3000         # desk texture size
CH = 470                    # card height on the desk texture
SLOTS = [(x, y + 500, r) for x, y, r in [(560, 640, -.10), (1150, 600, .05), (1740, 660, .12), (540, 1270, .07), (1150, 1250, -.03), (1760, 1290, -.09),
         (580, 1900, -.05), (1160, 1880, .10), (1750, 1920, .04)]]
SPOT = (.15, .924)          # 'Illus. Rianti Hidayat' on pikachu35.png


def toploader(name, h):
    """Card in a clear toploader: plastic margin, lip at the top, soft sheen."""
    im = rgba(name, h); ch, cw = im.shape[:2]; m = 20; lip = 34
    T = np.zeros((ch + m + lip, cw + 2 * m, 4), np.float32)
    T[..., :3] = .92; T[..., 3] = .10
    T[lip:lip + ch, m:m + cw] = ov4(T[lip:lip + ch, m:m + cw].copy(), im)
    cv2.rectangle(T, (1, 1), (T.shape[1] - 2, T.shape[0] - 2), (1, 1, 1, .55), 3, cv2.LINE_AA)
    cv2.line(T, (6, lip - 8), (T.shape[1] - 7, lip - 8), (1, 1, 1, .35), 2, cv2.LINE_AA)
    yy, xx = np.mgrid[0:T.shape[0], 0:T.shape[1]].astype(np.float32)
    band = np.exp(-(((xx - yy * .55) - T.shape[1] * .15) / 40) ** 2) * .22 + np.exp(-(((xx - yy * .55) - T.shape[1] * .55) / 14) ** 2) * .14
    T[..., :3] = T[..., :3] + band[..., None] * (1 - T[..., :3]); T[..., 3] = np.maximum(T[..., 3], band * .9)
    return T


def desk2():
    def mk():
        g = noise(DH, DW, 30, 21, 3)
        st = cv2.resize(cv2.resize(g, (DW // 80, DH)), (DW, DH))
        fine = cv2.resize(cv2.resize(noise(DH, DW, 6, 5, 2), (DW // 30, DH)), (DW, DH))
        v = .55 + .35 * st + .15 * fine
        col = np.dstack([v * .30, v * .19, v * .11])
        yy, xx = np.mgrid[0:DH, 0:DW].astype(np.float32)
        pool = np.exp(-(((xx - DW * .5) / 1200) ** 2 + ((yy - DH * .6) / 1100) ** 2))[..., None]
        col = col * (.35 + .95 * pool) + np.array([.10, .07, .04]) * pool ** 3
        im = np.dstack([col, np.ones((DH, DW), np.float32)]).astype(np.float32)
        for i, (x, y, r) in enumerate(SLOTS):
            T = toploader(CARDS[i], CH)
            if i == PK: continue          # the hero card is drawn live so it can lift off
            im = _lay(im, T, x, y, r)
        return im
    return cache('desk2', mk)


def _rot(T, r):
    h, w = T.shape[:2]; D = int(math.hypot(w, h)) + 4
    M = cv2.getRotationMatrix2D((w / 2, h / 2), math.degrees(r), 1.); M[:, 2] += [(D - w) / 2, (D - h) / 2]
    return cv2.warpAffine(T, M, (D, D), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))


def _lay(im, T, x, y, r, sh=.7):
    Rt = _rot(T, r); D = Rt.shape[0]
    x0, y0 = int(x - D / 2), int(y - D / 2)
    s = cv2.GaussianBlur(Rt[..., 3], (0, 0), 16) * sh
    sx, sy = x0 + 18, y0 + 30
    sub = im[sy:sy + D, sx:sx + D, :3]; sub *= (1 - s[:sub.shape[0], :sub.shape[1], None])
    im[y0:y0 + D, x0:x0 + D] = ov4(im[y0:y0 + D, x0:x0 + D].copy(), Rt)
    return im


def _pk_tex():
    return cache('pk_tl', lambda: _rot(toploader(CARDS[PK], CH), SLOTS[PK][2]))


# ---------------------------------------------------------------- map
LON0, LON1, LAT0, LAT1, PPD = 92., 144., 10., -22., 60.   # lon/lat window, pixels per degree
BDG = (107.61, -6.91)


def geo(lon, lat): return ((lon - LON0) * PPD, (LAT0 - lat) * PPD)


def map_tex():
    def mk():
        w, h = int((LON1 - LON0) * PPD), int((LAT0 - LAT1) * PPD)
        sea = noise(h, w, 80, 3, 2)
        im = np.dstack([.035 + .02 * sea, .045 + .025 * sea, .06 + .03 * sea, np.ones((h, w))]).astype(np.float32)
        for lo in range(95, 143, 5):
            x = int(geo(lo, 0)[0]); cv2.line(im, (x, 0), (x, h), (.12, .13, .15, 1), 1, cv2.LINE_AA)
        for la in range(-10, 10, 5):
            y = int(geo(0, la)[1]); cv2.line(im, (0, y), (w, y), (.12, .13, .15, 1), 1, cv2.LINE_AA)
        D = json.load(open(A + 'sea_map.json'))
        glow = np.zeros((h, w), np.float32)
        for k, polys in D.items():
            fill = (.62, .62, .64) if k == 'IDN' else (.17, .17, .19)
            line = (.95, .95, .96) if k == 'IDN' else (.3, .3, .32)
            for P in polys:
                q = np.int32([geo(*p) for p in P])
                cv2.fillPoly(im, [q], (*fill, 1), cv2.LINE_AA)
                if k == 'IDN': cv2.fillPoly(glow, [q], 1., cv2.LINE_AA)
                cv2.polylines(im, [q], True, (*line, 1), 3 if k == 'IDN' else 2, cv2.LINE_AA)
        g = cv2.GaussianBlur(glow, (0, 0), 22) * .35
        im[..., :3] = im[..., :3] + g[..., None] * np.array([.9, .9, 1.]) * (1 - glow[..., None])
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        im[..., 3] = np.clip(np.minimum.reduce([xx, w - xx, yy, h - yy]) / 260, 0, 1) ** 1.5   # feathered edges
        return im
    return cache('map_tex', mk)


def _pin(c, x, y, e, t, at):
    d = t - at
    if d < 0: return c
    drop = eback(min(1, d / .22)) if d < .22 else 1.
    py = y - 160 * (1 - drop)
    for k in range(3):     # ripples on the ground
        rp = (d - k * .18) / .7
        if 0 < rp < 1: cv2.ellipse(c, (int(x), int(y)), (int(30 + 170 * rp), int((30 + 170 * rp) * .45)), 0, 0, 360, (1, 1, 1), 3, cv2.LINE_AA) if False else None
        if 0 < rp < 1:
            m = np.zeros((H, W), np.float32)
            cv2.ellipse(m, (int(x), int(y)), (int(30 + 190 * rp), int((30 + 190 * rp) * .42)), 0, 0, 360, 1., 4, cv2.LINE_AA)
            c = screen(c, np.dstack([m * (1 - rp) * .8] * 3))
    sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (int(x), int(y)), (26, 10), 0, 0, 360, 1., -1, cv2.LINE_AA)
    c = c * (1 - cv2.GaussianBlur(sh, (0, 0), 6)[..., None] * .6 * drop)
    # pin: white head + red core + stem
    cv2.line(c, (int(x), int(py)), (int(x), int(py - 70)), (.95, .95, .95), 7, cv2.LINE_AA)
    cv2.circle(c, (int(x), int(py - 96)), 36, (.97, .97, .97), -1, cv2.LINE_AA)
    cv2.circle(c, (int(x), int(py - 96)), 21, (.86, .12, .14), -1, cv2.LINE_AA)
    cv2.circle(c, (int(x - 9), int(py - 106)), 7, (1, 1, 1), -1, cv2.LINE_AA)
    return c


def S_coll(t, dur=4.1, hit=1.6, push=(1.75, 2.6), whip=2.72, pin_at=2.98, foot=('YOUR COLLECTION', 'POKÉMON TCG · ILLUSTRATORS')):
    if t < whip:
        # ---- the desk: high 3/4 view, slow drift, lamp pool, shallow focus
        u = t / whip
        e0 = ease(min(1, t / hit))
        z = lerp(330, 200, e0); yaw = lerp(.07, -.02, e0)
        pitch, roll = -.55, lerp(-.05, .015, e0)
        want = (lerp(CX + 230, CX, e0), lerp(1180, 1020, e0))      # where the Pikachu slot sits on screen
        tex = desk2()
        p0 = corners3d(DW, DH, 0, 0, yaw, pitch, roll, z=z); qx, qy = mapp(tex_map(p0, DW, DH), SLOTS[PK][0], SLOTS[PK][1])
        c = np.zeros((H, W, 3), np.float32)
        c, pts = plane(c, tex, want[0] - qx, want[1] - qy, yaw, pitch, roll, z)
        M = tex_map(pts, DW, DH)
        # hero card on its slot (or lifted)
        hx, hy, hr = SLOTS[PK]; px_, py_ = mapp(M, hx, hy)
        lift = ease(prog(t, hit, hit + .75))
        dim = .38 * eo3(prog(t, hit, hit + .25))
        if lift <= 0:
            T = _pk_tex(); h_, w_ = T.shape[:2]
            P = M @ np.array([[hx - w_ / 2, hy - h_ / 2, 1], [hx + w_ / 2, hy - h_ / 2, 1], [hx + w_ / 2, hy + h_ / 2, 1], [hx - w_ / 2, hy + h_ / 2, 1]], np.float32).T
            q = (P[:2] / P[2]).T
            sh = quad_warp(np.dstack([np.zeros_like(T[..., :3]), cv2.GaussianBlur(T[..., 3], (0, 0), 16) * .7]), q + [12, 24])
            c = c * (1 - sh[..., 3:4]); wp = quad_warp(T, q); c = over(c, wp, wp[..., 3:4])
        c = focus_blur(c, 'y', .53, .34, 10 * (1 - lift))
        c = c * (1 - dim * (1 - lamp(px_, py_, 330, 330) * (1 - lift)))
        if lift > 0:
            # the card lifts off the desk and comes to camera, then pushes onto the illustrator line
            e2 = 0.   # no close-up push (feedback: too fast)
            h0 = lerp(560, 1380, lift) + 60 * prog(t, hit + .75, whip); h = h0
            im = cache('pk_face', lambda: rgba(CARDS[PK], 1500))
            ih = int(h); img = cv2.resize(im, (int(im.shape[1] * ih / im.shape[0]), ih), interpolation=cv2.INTER_AREA if ih < 1500 else cv2.INTER_LINEAR)
            w_ = img.shape[1]
            sx, sy = (SPOT[0] - .5) * w_, (SPOT[1] - .5) * ih
            cx_ = lerp(lerp(px_, CX, lift), CX - sx, e2); cy_ = lerp(lerp(py_, CY - 40, lift), CY - sy, e2)
            yaw_ = lerp(lerp(.0, -.22, lift), .07, e2); pitch_ = lerp(lerp(.55, .08, lift), .03, e2); roll_ = lerp(hr, -.04, lift) * (1 - e2)
            c, fr = card3d(c, None, cx_, cy_, ih, yaw_, pitch_, roll_, img=img, thick=10, shadow=.6 * (1 - e2), sweep=lerp(-.4, 1.4, prog(t, hit + .1, hit + 1.0)), glow=(1., .85, .3) if e2 < .5 else None)
            # marker sweep under the credit line
            mk = eo3(prog(t, hit + .65, hit + .95))
            if mk > 0:
                Mx = tex_map(fr, w_, ih)
                a0 = mapp(Mx, (SPOT[0] - .095) * w_, (SPOT[1] + .012) * ih); a1 = mapp(Mx, (SPOT[0] + .095) * w_, (SPOT[1] + .012) * ih)
                b = (a0[0] + (a1[0] - a0[0]) * mk, a0[1] + (a1[1] - a0[1]) * mk)
                m = np.zeros((H, W), np.float32); cv2.line(m, (int(a0[0]), int(a0[1])), (int(b[0]), int(b[1])), 1., 16, cv2.LINE_AA)
                c = c * (1 - m[..., None] * .9) + m[..., None] * np.array([1., .86, .3]) * .9
        c = mhit(c, t, hit, .6)
        # whip blur out
        wb = prog(t, whip - .1, whip)
        if wb > 0:
            k = int(1 + wb * 120); c = cv2.blur(c, (k, 1))
        return finish(c, t, foot if t < hit else ('ILLUS. RIANTI HIDAYAT', 'PIKACHU 19/30 · 30TH CELEBRATION'), .5)
    # ---- the map: tilted 3D Indonesia, zoom to West Java, pin on Bandung
    d = t - whip; u = ease(min(1, d / (dur - whip)))
    tex = map_tex(); mh, mw = tex.shape[:2]
    s = lerp(.5, 1.15, eo3(min(1, d / .8)) * .7 + u * .3)
    z = 2400 * (1 / s - 1); pitch = lerp(-.25, -.5, u); yaw = lerp(-.08, .03, u); roll = lerp(.05, -.02, u)
    bx, by = geo(*BDG)
    pts = corners3d(mw, mh, 0, 0, yaw, pitch, roll, z=z)
    tx, ty = mapp(tex_map(pts, mw, mh), bx, by)
    gx_, gy_ = CX + lerp(-60, 0, u), 1080
    c = np.zeros((H, W, 3), np.float32) + np.array([.035, .045, .06])
    c, pts = plane(c, tex, gx_ - tx, gy_ - ty, yaw, pitch, roll, z)
    wb = 1 - prog(d, 0, .14)
    if wb > 0: c = cv2.blur(c, (int(1 + wb * 120), 1))
    c = _pin(c, gx_, gy_, 1, t, pin_at)
    c = mhit(c, t, pin_at + .2, .35)
    e = eo3(prog(t, pin_at + .15, pin_at + .4))
    c = label(c, 'BANDUNG', gx_, gy_ - 230, e, size=58, track=10)
    c = label(c, 'WEST JAVA · INDONESIA', gx_, gy_ - 172, e * .8, size=24, track=8)
    return finish(c, t, ('BANDUNG · WEST JAVA', 'INDONESIA'), .45)


SC.update({'coll': S_coll})

if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'trial.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w_' + name)][0]
    kw = dict(s.get('world', {})); kw['dur'] = s['dur']
    fn = lambda t: SC[s['world_fn']](t, **kw)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(s['dur'] * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = fn(t)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
