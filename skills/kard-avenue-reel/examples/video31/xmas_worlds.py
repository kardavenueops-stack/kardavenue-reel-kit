"""xmas_worlds.py - Video 31 revision worlds (14 Dec 2026 notes). Chain: ... <- salju_worlds.py <- toon_worlds.py <- xmas_worlds.py
python3 xmas_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]
  worldmap  dot-matrix world map on a tilted 3D plane: the five countries light up gold one by one, then fade out as snow blows over
  gifts     a corridor of wrapped gift boxes (cream paper, deep-red ribbon) receding in 3D; lids pop open with gold light as the
            camera dollies past, DAY counter 01 -> 25
  pikafly   four Pikachu promos standing in 3D space, one per year, the camera flies past each with the year behind it
  novcal2   November 2026 wall calendar hung by red ribbons under gold string lights, camera glides down the rows as days are
            crossed off, pulls back for the NO NEW CALENDAR stamp
"""
import sys, os, math, json
import numpy as np, cv2
import salju_worlds as SW, toon_worlds as TW
from salju_worlds import (W, H, FPS, gx, gy, eio, eo3, lerp, prog, rgba, cache, footer, grain, vignette, snowfall, bg_snow, screen, over, put_rgba,
                          text_rgba, label, chip, bigtext, put_stamp, noise, Cam, SC, GOLD, RIBBON, CX, CY, toplabel, sparkle)

# ================================================================ world map
LON0, LON1, LAT0, LAT1, PPD = -172., 60., -12., 84., 12.   # map window + pixels per degree
MW, MH = int((LON1 - LON0) * PPD), int((LAT1 - LAT0) * PPD)


def ll(lon, lat): return (lon - LON0) * PPD, (LAT1 - lat) * PPD


def _masks():
    wd = json.load(open(SW.A + 'world110.json')); land = np.zeros((MH, MW), np.uint8); per = {}
    for nm, polys in wd.items():
        m = np.zeros((MH, MW), np.uint8)
        for poly in polys:
            pts = np.int32([[ll(x, y) for x, y in poly[0]]]); cv2.fillPoly(land, pts, 255); cv2.fillPoly(m, pts, 255)
        per[nm] = m
    return land, per


def map_tex(lit, fade=0., t=0.):
    """lit = {country: amount 0..1}. Dot-matrix land in grey, lit countries in gold."""
    land, per = cache('mapmasks', _masks)
    step, rad = 11, 3.2
    def grid():
        ys, xs = np.mgrid[step // 2:MH:step, step // 2:MW:step]; return ys.ravel(), xs.ravel()
    ys, xs = cache('mapgrid', grid)
    tex = np.zeros((MH, MW, 4), np.float32)
    base = cache('mapbase', lambda: _dots(land, ys, xs, step, rad))
    tex[..., :3] = base[..., None] * .42; tex[..., 3] = 1
    tex[..., :3] += .035   # dark sea so the plane reads as a surface
    for nm, a in lit.items():
        if a <= 0: continue
        dm = cache('mapdots' + nm, lambda nm=nm: _dots(per[nm], ys, xs, step, rad * 1.15))
        k = a * (1 - fade)
        glow = cache('mapglow' + nm, lambda nm=nm: cv2.GaussianBlur(per[nm].astype(np.float32) / 255, (0, 0), 14))
        tex[..., :3] = tex[..., :3] * (1 - dm[..., None] * k) + dm[..., None] * k * np.array(GOLD, np.float32) * 1.1
        tex[..., :3] += glow[..., None] * .35 * k * np.array(GOLD, np.float32)
    return np.clip(tex, 0, 1.2)


def _dots(mask, ys, xs, step, rad):
    m = np.zeros(mask.shape, np.float32)
    on = mask[ys, xs] > 0
    for y, x in zip(ys[on], xs[on]): cv2.circle(m, (int(x), int(y)), int(round(rad)), 1., -1, cv2.LINE_AA)
    return m


CENT = {'Canada': (-100, 58), 'Norway': (9.5, 61.5), 'Germany': (10.4, 51.2), 'Netherlands': (5.4, 52.3), 'Belgium': (4.6, 50.6)}


def S_worldmap(t, dur=2.7, order=('Canada', 'Norway', 'Germany', 'Netherlands', 'Belgium'), times=(.2, .9, 1.02, 1.14, 1.26), vanish_at=1.9,
               foot=('', ''), lab=None):
    c = bg_snow(t, seed=31, moon=(820, 260), haze=.5, amt=.5, near=False) * .8
    lit = {nm: eo3(prog(t, tt, tt + .25)) for nm, tt in zip(order, times)}
    fade = eio(prog(t, vanish_at, vanish_at + .7))
    tex = map_tex(lit, fade, t)
    # camera: start over Canada, glide east across the Atlantic to Europe, pull back on the vanish
    ca = ll(-96, 56); eu = ll(9, 54)
    p = eio(prog(t, .35, 1.15))
    tx, ty = lerp(ca[0], eu[0], p), lerp(ca[1], eu[1], p)
    D = lerp(1500, 1250, eio(prog(t, 0, .35))) + 300 * math.sin(math.pi * p) + 700 * eio(prog(t, vanish_at - .1, dur))
    tx = lerp(tx, (ca[0] + eu[0]) / 2, eio(prog(t, vanish_at - .1, dur)))
    cam = Cam(tx, ty, D, .62 + .05 * math.sin(t * .7), -.08 + .1 * p, 0, cy=920)
    c = cam.quad(c, tex[..., :3], [[0, 0, 0], [MW, 0, 0], [MW, MH, 0], [0, MH, 0]])
    # pins + labels
    for nm, tt in zip(order, times):
        a = lit[nm] * (1 - fade)
        if a <= 0: continue
        P, z = cam.proj([list(ll(*CENT[nm])) + [0]]); x, y = P[0]
        if not (-100 < x < W + 100 and -100 < y < H + 100): continue
        ring = np.zeros((H, W), np.float32); rr = 18 + 50 * prog(t, tt, tt + .6)
        cv2.circle(ring, (int(x), int(y)), int(rr), 1., 3, cv2.LINE_AA)
        c = screen(c, ring[..., None] * (1 - prog(t, tt, tt + .6)) * np.array(GOLD, np.float32))
        off = {'Canada': (0, -90), 'Norway': (-40, -110), 'Germany': (170, -10), 'Netherlands': (-190, -60), 'Belgium': (-170, 40)}[nm]
        cv2.line(c, (int(x), int(y)), (int(x + off[0] * .75), int(y + off[1] * .75)), (.9, .9, .9), 2, cv2.LINE_AA)
        c = chip(c, nm.upper(), x + off[0], y + off[1], a, 'real', 30)
    if fade > 0:   # snow blows over the map
        c = snowfall(c, t * 2.5, seed=33, amt=1.2 * fade, wind=400)
    c = snowfall(c, t + 1, seed=32, amt=.3)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)) * (1 - fade))
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ corridor of gifts
def gift_face(top=False):
    def mk():
        s = 320; f = np.zeros((s, s, 3), np.float32) + np.array((.90, .88, .84), np.float32)
        f -= noise(s, s, 12, 5, 2)[..., None] * .04
        rng = np.random.default_rng(2)
        for _ in range(14):   # tiny gold flakes on the paper
            fi = SW.flake_icon(30, col=(1., .78, .45), w=2); x, y = rng.integers(0, s - 30, 2)
            f[y:y + 30, x:x + 30] = over(f[y:y + 30, x:x + 30], fi, fi[..., 3:4] * .7)
        rb = np.array(RIBBON, np.float32)
        f[:, s // 2 - 26:s // 2 + 26] = rb
        if top: f[s // 2 - 26:s // 2 + 26] = rb; cv2.circle(f, (s // 2, s // 2), 46, tuple(float(v) for v in rb * 1.3), -1, cv2.LINE_AA)
        return f
    return cache(f'giftface{top}', mk)


def draw_gift(c, cam, x, z, s, Yf, lid=0., shade=1.):
    hs = s / 2; y0, y1 = Yf - s, Yf
    f = gift_face(); tp = gift_face(True)
    if cam.C[0] > x + hs: c = cam.quad(c, f, [[x + hs, y0, z + hs], [x + hs, y0, z - hs], [x + hs, y1, z - hs], [x + hs, y1, z + hs]], shade * .62)
    if cam.C[0] < x - hs: c = cam.quad(c, f, [[x - hs, y0, z - hs], [x - hs, y0, z + hs], [x - hs, y1, z + hs], [x - hs, y1, z - hs]], shade * .62)
    c = cam.quad(c, f, [[x - hs, y0, z + hs], [x + hs, y0, z + hs], [x + hs, y1, z + hs], [x - hs, y1, z + hs]], shade * .9)
    ly = y0 - lid * s * 1.3; lx = x + lid * s * .35
    if lid > .02:
        c = cam.quad(c, np.zeros((8, 8, 3), np.float32) + .05, [[x - hs, y0, z - hs], [x + hs, y0, z - hs], [x + hs, y0, z + hs], [x - hs, y0, z + hs]], 1.)
    c = cam.quad(c, tp, [[lx - hs * 1.04, ly, z - hs * 1.04], [lx + hs * 1.04, ly, z - hs * 1.04], [lx + hs * 1.04, ly, z + hs * 1.04], [lx - hs * 1.04, ly, z + hs * 1.04]], shade)
    return c


def S_gifts(t, dur=2.2, n=25, cnt=(.1, 1.75), foot=('', '')):
    c = bg_snow(t, seed=34, moon=(540, 420), haze=.9, amt=.6, near=False) * .85
    gap, s, Yf = 520, 230, 260
    zc = lerp(600, -gap * 7.5, eio(prog(t, 0, dur + .3)))
    cam = Cam(30 * math.sin(t * .8), -60, 1000, -.42, .0, .01 * math.sin(t), tz=zc - 900)
    floor = np.zeros((H, W), np.float32)
    P, z = cam.proj([[-3000, Yf, 2000], [3000, Yf, 2000], [3000, Yf, -9000], [-3000, Yf, -9000]])
    cv2.fillPoly(floor, [np.int32(P)], 1.); c = c * (1 - floor[..., None] * .35) + floor[..., None] * .35 * np.array((.82, .83, .86), np.float32) * .5
    items = []
    for i in range(n):
        side = -1 if i % 2 == 0 else 1; x = side * 330; zz = -i * gap / 2 - 200
        items.append((zz, i, x))
    k_open = int(round(lerp(1, n, eio(prog(t, *cnt)))))
    for zz, i, x in sorted(items):   # far first
        dz = cam.C[2] - zz
        if dz < 150 or dz > 9000: continue
        lid = eo3(min(1, max(0, (k_open - i) * .5))) if i < k_open else 0.
        fogk = max(.25, min(1., 1.6 - dz / 4500))
        c = draw_gift(c, cam, x, zz, s, Yf, lid, fogk)
        if lid > .1:
            P, _ = cam.proj([[x, Yf - s - 10, zz]]); r = 2.6e5 / dz
            c = screen(c, np.exp(-(((gx - P[0, 0]) / r) ** 2 + ((gy - P[0, 1]) / (r * 1.3)) ** 2))[..., None] * .55 * lid * fogk * np.array(GOLD, np.float32))
    c = snowfall(c, t + 3, seed=35, amt=.4)
    k = int(round(lerp(1, 25, eio(prog(t, *cnt)))))
    c = c * (1 - .3 * np.exp(-(((gx - CX) / 380) ** 2 + ((gy - 520) / 180) ** 2)))[..., None]
    c = bigtext(c, f'DAY {k:02d}', CX, 470, 1., size=150, track=6)
    c = label(c, 'DAYS OF SURPRISES', CX, 590, eo3(prog(t, .2, .5)), size=34, track=10)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ Pikachu every year, a fly-past in 3D
def S_pikafly(t, dur=2.3, cards=('c16.png', 'c17.png', 'c18.png', 'c19.png'), years=('2022', '2023', '2024', '2025'), gap=900, foot=('', '')):
    c = bg_snow(t, seed=36, moon=(540, 300), haze=.9, amt=.7)
    rng = np.random.default_rng(7); m = np.zeros((H // 2, W // 2), np.float32)   # gold bokeh
    for i in range(26):
        x, y, r = rng.uniform(0, W // 2), rng.uniform(0, H // 2), rng.uniform(6, 22)
        cv2.circle(m, (int((x + t * 12 * (r / 10)) % (W // 2)), int(y)), int(r), .5 + .5 * math.sin(t * 2 + i), -1, cv2.LINE_AA)
    c = screen(c, cv2.resize(cv2.GaussianBlur(m, (0, 0), 4), (W, H))[..., None] * .35 * np.array(GOLD, np.float32))
    n = len(cards); pos = [((-1) ** i * 240, -i * gap) for i in range(n)]
    p = eio(prog(t, 0, dur)) * (n - 1) + .0
    i0 = min(int(p), n - 2); fr = p - i0
    tx = lerp(pos[i0][0], pos[i0 + 1][0], eio(fr)) * .8; tz = lerp(pos[i0][1], pos[i0 + 1][1], fr)
    cam = Cam(tx, 0, 1350, -.04, -.10 * math.sin(p * 1.6), .015 * math.sin(t * 1.3), tz=tz - 250)
    ch = 620; cw = ch * .716
    for i in reversed(range(n)):
        x, z = pos[i]; dz = cam.C[2] - z
        if dz < 120: continue
        yt = text_rgba(years[i], 260, track=-4); m_ = yt[..., 3]; ol = cv2.dilate(m_, np.ones((7, 7), np.uint8)) - m_
        ytx = np.zeros(yt.shape, np.float32); ytx[..., :3] = 1; ytx[..., 3] = np.clip(ol, 0, 1) * .55
        th, tw = ytx.shape[:2]; xx = x - (-1) ** i * 180
        c = cam.quad(c, ytx, [[xx - tw / 2, -ch / 2 - 40, z - 260], [xx + tw / 2, -ch / 2 - 40, z - 260], [xx + tw / 2, -ch / 2 - 40 + th, z - 260], [xx - tw / 2, -ch / 2 - 40 + th, z - 260]])
        im = rgba(cards[i], ch); ang = (-1) ** i * .25
        ca, sa = math.cos(ang) * cw / 2, math.sin(ang) * cw / 2
        P = [[x - ca, -ch / 2, z + sa], [x + ca, -ch / 2, z - sa], [x + ca, ch / 2, z - sa], [x - ca, ch / 2, z + sa]]
        sh = np.zeros((H, W), np.float32); Q, _ = cam.proj([[q[0] + 30, q[1] + 40, q[2] - 30] for q in P]); cv2.fillPoly(sh, [np.int32(Q)], 1.)
        c = c * (1 - .5 * cv2.GaussianBlur(sh, (0, 0), 24)[..., None])
        fog = max(.35, min(1., 1.5 - dz / 3600))
        c = cam.quad(c, im, P, fog)
    c = snowfall(c, t + 2, seed=37, amt=.35)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)


# ================================================================ November 2026 wall calendar, filled frame
def S_novcal2(t, dur=3.6, cross=(.25, 1.7), stamp_at=2.0, foot=('', ''), lab=None):
    c = bg_snow(t, seed=38, moon=(860, 260), haze=.5, amt=.5, near=False) * .75
    pg = SW._cal_page(t, cross, circle_at=cross[1]); PH_, PW_ = pg.shape[:2]
    # camera: close on the top rows, glide down with the crosses, then pull back for the stamp
    row = lerp(330, 900, eio(prog(t, cross[0], cross[1])))
    pb = eio(prog(t, cross[1] - .1, stamp_at + .2))
    ty = lerp(row, PH_ * .52, pb); tx = lerp(PW_ * .5 + 60 * math.sin(t * .8), PW_ * .5, pb)
    D = lerp(980, 1520, pb) + 20 * math.sin(t)
    cam = Cam(tx, ty, D, lerp(.32, .12, pb), lerp(-.18, -.06, pb), lerp(-.02, .01, pb), cy=lerp(860, 940, pb))
    P, _ = cam.proj([[0, 0, 0], [PW_, 0, 0], [PW_, PH_, 0], [0, PH_, 0]])
    sh = np.zeros((H, W), np.float32); cv2.fillPoly(sh, [np.int32(P + [26, 40])], 1.); c = c * (1 - .6 * cv2.GaussianBlur(sh, (0, 0), 30)[..., None])
    # red ribbons up to a nail
    nail, _ = cam.proj([[PW_ / 2, -260, 0]])
    for k in (.25, .75):
        q, _ = cam.proj([[PW_ * k, 0, 0]]); cv2.line(c, (int(q[0, 0]), int(q[0, 1])), (int(nail[0, 0]), int(nail[0, 1])), tuple(float(v) for v in RIBBON), 16, cv2.LINE_AA)
    cv2.circle(c, (int(nail[0, 0]), int(nail[0, 1])), 14, (.7, .7, .72), -1, cv2.LINE_AA)
    c = cam.quad(c, pg[..., :3], [[0, 0, 0], [PW_, 0, 0], [PW_, PH_, 0], [0, PH_, 0]])
    # gold string lights draped across the top of the frame
    m = np.zeros((H, W), np.float32)
    for i in range(14):
        x = i * 85 + 10; y = 120 + 70 * math.sin(math.pi * x / W) + 4 * math.sin(t * 2 + i)
        cv2.circle(m, (int(x), int(y + 160)), 9, .6 + .4 * math.sin(t * 3 + i * 1.3), -1, cv2.LINE_AA)
    xs = np.arange(0, W, 6); ys = 120 + 70 * np.sin(np.pi * xs / W) + 160
    cv2.polylines(c, [np.int32(np.stack([xs, ys], 1))], False, (.25, .25, .25), 2, cv2.LINE_AA)
    c = screen(c, np.clip(cv2.GaussianBlur(m, (0, 0), 10) * 1.6 + m, 0, 1)[..., None] * np.array(GOLD, np.float32))
    c = put_stamp(c, 'NO NEW CALENDAR', CX, 1060, t, stamp_at, rot=-9, size=72, col=(.08, .08, .09), seed=4)
    f = (1 - prog(t, stamp_at + .1, stamp_at + .35)) * (t >= stamp_at + .1)
    if f: c = np.roll(c, int(10 * f * math.sin(t * 95)), 1)
    c = snowfall(c, t + 4, seed=39, amt=.3)
    if lab: c = toplabel(c, lab[0], eo3(prog(t, lab[1], lab[1] + .3)), y=290)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)


SC.update({'worldmap': S_worldmap, 'gifts': S_gifts, 'pikafly': S_pikafly, 'novcal2': S_novcal2})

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
