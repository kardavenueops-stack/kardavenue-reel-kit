"""dvn_worlds.py - Debut vs Now Vol. 1 (Arita / Ooyama / Egawa). Prerender worlds on top of glow_worlds.

python3 dvn_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]
New look vs Video 20: big chapter numbers + full colour artist cut-outs, a time-machine counter between debut and now,
a diagonal THEN/NOW split, a retro scanner for Ooyama's Pikachu and an eye-opening reveal for Mega Darkrai ex.
"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, bw, screen, card3d, text_rgba, put_rgba,
                    shuchusen, vignette, grain, cache, footer, noise)
from op16_worlds import label, flash, mhit
import glow_worlds as G
from glow_worlds import world, tag, stamp, eback

SCENES = dict(G.SCENES)
GREEN = (.45, 1., .55)


# ---------------------------------------------------------------- helpers
def person(name, h):
    """Cut-out scaled to height h, with its head centre x (from the top 18 % of the alpha)."""
    def mk():
        im = rgba(name)
        a = im[..., 3]; rows = np.where(a.max(1) > .5)[0]; y0, y1 = rows[0], rows[-1]
        band = a[y0:y0 + int((y1 - y0) * .18)]; cols = np.where(band.max(0) > .5)[0]
        return im, y0, (cols[0] + cols[-1]) / 2
    im, y0, hx = cache('pp_' + name, mk)
    s = h / im.shape[0]; r = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return r, y0 * s, hx * s


def outline_text(txt, size, w=5):
    tx = text_rgba(txt, size)
    a = tx[..., 3]; o = np.clip(cv2.dilate(a, np.ones((w * 2 + 1, w * 2 + 1), np.uint8)) - a, 0, 1)
    r = np.zeros_like(tx); r[..., :3] = 1; r[..., 3] = o
    return r


def bottom_dark(c, y0=1300, y1=1920, k=.85):
    return c * (1 - k * np.clip((gy - y0) / (y1 - y0), 0, 1) ** 1.2)[..., None]


def mono_text(txt, size, col=GREEN, track=3):
    tx = text_rgba(txt, size, fill=tuple(int(v * 255) for v in col), track=track); return tx


# ---------------------------------------------------------------- extra worlds
def bg_tunnel(t, speed=1.0):
    """Time tunnel: rounded frames rushing toward the camera + radial streaks (monochrome)."""
    c = np.full((H, W, 3), .02, np.float32)
    lay = np.zeros((H, W), np.float32)
    for k in range(14):
        z = ((k / 14 + t * .55 * speed) % 1.0); s = .04 + z ** 2.2 * 1.6
        w2, h2 = int(W * s * .55), int(H * s * .42)
        cv2.rectangle(lay, (540 - w2, 860 - h2), (540 + w2, 860 + h2), float(z * .9), max(1, int(1 + z * 6)), cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.2)
    fl = shuchusen(t, cx=540, cy=860, n=120, seed=int(t * 12) % 6 + 40)
    c = screen(c, np.dstack([lay * .55 + fl * .12] * 3))
    core = np.exp(-(((gx - 540) / 260) ** 2 + ((gy - 860) / 340) ** 2)) * .25
    return screen(c, np.dstack([core] * 3))


def bg_crt(t):
    """Retro scanner screen: near-black green, fine scanlines, slow rolling band, dot grid."""
    base = np.zeros((H, W, 3), np.float32); base[..., 0] = .010; base[..., 1] = .035; base[..., 2] = .018
    sl = cache('crt_sl', lambda: ((np.arange(H) % 4) < 2).astype(np.float32)[:, None] * np.ones((1, W), np.float32))
    roll = np.exp(-(((gy - ((t * 380) % (H + 400) - 200)) / 90) ** 2)) * .06
    grid = cache('crt_g', lambda: _dots())
    g = sl * .025 + roll + grid * .05
    return base + np.dstack([g * .35, g, g * .5])


def _dots():
    m = np.zeros((H, W), np.float32)
    for y in range(30, H, 60):
        for x in range(30, W, 60): cv2.circle(m, (x, y), 2, 1., -1)
    return m


def bg_blue(t):
    """Blueprint: graphite sheet, major/minor grid, slow construction circles."""
    c = G.bg_paper(t) * .9
    m = np.zeros((H, W), np.float32)
    for k, (x, y, r) in enumerate([(220, 420, 160), (860, 1300, 220), (900, 350, 90)]):
        a0 = (t * 40 + k * 90) % 360
        cv2.ellipse(m, (x, y), (r, r), 0, a0, a0 + 250, 1., 2, cv2.LINE_AA)
        cv2.line(m, (x - r - 30, y), (x + r + 30, y), .6, 1); cv2.line(m, (x, y - r - 30), (x, y + r + 30), .6, 1)
    return screen(c, np.dstack([m * .14] * 3))


_W0 = G.world
def world2(name, t, dur=3.):
    if name == 'tunnel': return bg_tunnel(t)
    if name == 'crt': return bg_crt(t)
    if name == 'blue': return bg_blue(t)
    if name == 'pmanga': return bg_pmanga(t)
    return _W0(name, t, dur)
G.world = world2


# ---------------------------------------------------------------- 1. hook A: three illustrators, three panels
def S_trio(t, dur=2.83, cuts=('cut_arita.png', 'cut_ooyama.png', 'cut_egawa.png'), names=('MITSUHIRO ARITA', 'KOUICHI OOYAMA', 'AKIRA EGAWA'),
           years=('SINCE 1996', 'CO-DESIGNER', 'SINCE 2019'), hs=(1250, 950, 1500)):
    """Three tall panels slam in one by one (alternating from top / bottom), each with a full colour cut-out over
    a b/w world; white seams; slow push."""
    c = G.world('halftone', t, dur) * .55
    pw = W / 3; push = lerp(1, 1.04, ease(t / dur))
    for i in range(3):
        a = .05 + i * .28; p = eo3(prog(t, a, a + .32))
        if p <= 0: continue
        x0 = int(i * pw); x1 = int((i + 1) * pw)
        panel = np.zeros((H, x1 - x0, 3), np.float32)
        tone = cache(f'tr_tone{i}', lambda i=i: np.dstack([.05 + .07 * noise(H, int(pw) + 1, 90, 50 + i, 3)[:, :x1 - x0]] * 3).astype(np.float32))
        panel += tone + np.exp(-(((np.arange(x1 - x0)[None, :] - pw / 2) / 220) ** 2 + ((np.arange(H)[:, None] - 760) / 520) ** 2))[..., None] * .14
        im, top, hx = person(cuts[i], int(hs[i] * push))
        sub = np.zeros((H, x1 - x0, 4), np.float32)
        ox = int(pw / 2 - hx); oy = int(470 - top)
        ys, xs = max(0, oy), max(0, ox); ye, xe = min(H, oy + im.shape[0]), min(x1 - x0, ox + im.shape[1])
        if ye > ys and xe > xs: sub[ys:ye, xs:xe] = im[ys - oy:ye - oy, xs - ox:xe - ox]
        al = sub[..., 3:4]
        panel = panel * (1 - al) + sub[..., :3] * al
        panel = panel * (1 - .8 * np.clip((np.arange(H)[:, None, None] - 1150) / 450, 0, 1))
        dy = int((1 - p) * (H if i % 2 == 0 else -H) * .6)
        sl = np.roll(panel, dy, 0)
        if dy > 0: sl[:dy] = c[:dy, x0:x1]
        elif dy < 0: sl[dy:] = c[dy:, x0:x1]
        c[:, x0:x1] = sl
        f = (1 - prog(t, a + .28, a + .5)) * (t >= a + .28)
        if f > 0: c = flash(c, (x0 + x1) / 2, 800, f, 260, 700, .5)
        c = label(c, names[i].split()[0], (x0 + x1) / 2, 1250, eo3(prog(t, a + .25, a + .5)), size=34, track=3)
        c = label(c, names[i].split()[1], (x0 + x1) / 2, 1300, eo3(prog(t, a + .3, a + .55)), size=46, track=3)
        c = tag(c, years[i], (x0 + x1) / 2, 1372, eo3(prog(t, a + .35, a + .6)), size=20)
    for i in (1, 2):
        c[:, int(i * pw) - 3:int(i * pw) + 3] = .95 * eo3(prog(t, .1 + i * .28, .4 + i * .28)) + c[:, int(i * pw) - 3:int(i * pw) + 3] * (1 - eo3(prog(t, .1 + i * .28, .4 + i * .28)))
    c = grain(vignette(c, .45), t)
    return footer(c, 'DEBUT VS NOW · VOL. 1', 'THREE ILLUSTRATORS · THREE GENERATIONS')


SCENES['trio'] = S_trio


# ---------------------------------------------------------------- 2. hook B: Ooyama's Pikachu, the box is redacted
def S_tease(t, dur=3.58, q_at=2.4):
    c = G.world('pmanga', t, dur) * .85
    fl = cache('te_sl', lambda: shuchusen(0, cy=880, n=150, seed=9)); c = c * (1 - fl[..., None] * .25)
    c = c * (1 - .35 * np.exp(-(((gx - 540) / 520) ** 2 + ((gy - 880) / 700) ** 2)))[..., None]
    p = ease(t / dur); e = eo3(prog(t, 0, .45))
    hh = lerp(1080, 1180, p) * lerp(1.25, 1, e); cy = 880 + lerp(40, -80, ease(prog(t, q_at - .4, dur)))
    im = rgba('o1_card.png', int(hh)).copy(); ih, iw = im.shape[:2]
    bx0, by0, bx1, by1 = [int(v * ih / 1000) for v in (402, 792, 692, 948)]
    k = eo3(prog(t, .5, .8))
    if k > 0:   # black redaction plate over the self-portrait box, '?' on it
        pl = im[by0:by1, bx0:bx1]; pl[..., :3] = pl[..., :3] * (1 - k) + .04 * k
        q = text_rgba('?', int((by1 - by0) * .8)); qh, qw = q.shape[:2]
        cx0, cy0 = (bx0 + bx1) // 2 - qw // 2, (by0 + by1) // 2 - qh // 2 + 6
        qp = .6 + .4 * math.sin(t * 9) if t > q_at else 1.
        reg = im[max(0, cy0):cy0 + qh, max(0, cx0):cx0 + qw]; qq = q[:reg.shape[0], :reg.shape[1]]
        reg[..., :3] = reg[..., :3] * (1 - qq[..., 3:4] * k * qp) + qq[..., :3] * qq[..., 3:4] * k * qp
    c, _ = card3d(c, None, 540, cy, ih, lerp(-.28, .05, eo3(prog(t, 0, dur * .7))), .04, 0, img=im, thick=10, shadow=.75,
                  sweep=lerp(-.3, 1.3, prog(t, .3, 1.6)), glow=(.18, .18, .18))
    f = (1 - prog(t, .5, .7)) * (t >= .5)
    if f > 0: c = np.roll(c, int(10 * f * math.sin(t * 95)), 1)
    c = mhit(c, t, q_at, .6)
    c = grain(vignette(c, .55), t)
    return footer(c, "OOYAMA'S PIKACHU (JP)", 'WHO IS IN THE BOX?')


SCENES['tease'] = S_tease


# ---------------------------------------------------------------- 3. chapter card: big number + full colour cut-out
def S_chapter(t, dur=1.8, num='01', name=('MITSUHIRO', 'ARITA'), sub='POKÉMON TCG · SINCE 1996', cut='cut_arita.png', ph=1500, side=1,
              worldn='paper', foot=('', ''), top=470):
    c = G.world(worldn, t, dur) * .75
    p = ease(t / dur); e = eo3(prog(t, 0, .45))
    n = cache('ch_' + num, lambda: outline_text(num, 760, 6))
    c = put_rgba(c, n, 540 - side * 150 + side * 40 * p, 640, .55 * e)
    im, tp, hx = person(cut, int(ph * lerp(1., 1.05, p)))
    x = 540 + side * 170 - hx + im.shape[1] / 2; y = top - tp + im.shape[0] / 2 + lerp(220, 0, e)
    im = im.copy(); hh = im.shape[0]
    fade = np.clip((top - tp + hh - (1920 - 520) - np.arange(hh) * 0) * 0 + 1, 0, 1)
    sh = im.copy(); sh[..., :3] = 0; sh = cv2.GaussianBlur(sh, (0, 0), 20)
    c = put_rgba(c, sh, x + 22, y + 26, .8 * e)
    c = put_rgba(c, im, x, y, e)
    c = bottom_dark(c, 1180, 1700, .92)
    ax = 540 - side * 250
    c = label(c, name[0], ax, 1150 - 10, eo3(prog(t, .15, .45)), size=50, track=6)
    c = label(c, name[1], ax, 1220, eo3(prog(t, .22, .52)), size=96, track=4)
    c = tag(c, sub, ax, 1310, eo3(prog(t, .35, .65)), size=22)
    c = flash(c, 540, 860, (1 - prog(t, 0, .3)), 600, 900, .4)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SCENES['chapter'] = S_chapter


# ---------------------------------------------------------------- 4. year slam: giant year stamps behind a rising b/w card
def S_year(t, dur=5.4, year='1996', img='A1_Charizard_EN_BaseSet-004.png', at=.25, worldn='blue', tg='POKÉMON TCG · 1996', foot=('', '')):
    c = G.world(worldn, t, dur) * .8
    s = eo3(prog(t, at, at + .25)); p = ease(t / dur)
    if s > 0:
        y = text_rgba(year, 330, track=10)
        c = put_rgba(c, y, 540, 520, .9 * s, scale=lerp(1.8, 1, s) * lerp(1, 1.06, p))
    f = (1 - prog(t, at + .25, at + .5)) * (t >= at + .25)
    if f > 0: c = np.roll(c, int(14 * f * math.sin(t * 95)), 0); c = flash(c, 540, 520, f, 600, 300, .5)
    e = eo3(prog(t, .6, 1.5)); hh = lerp(820, 900, p)
    c, _ = card3d(c, None, 540, lerp(1700, 1080, e), hh, lerp(.35, -.08, ease(prog(t, .6, dur))), lerp(.3, .05, e), lerp(.12, 0, e),
                  img=bw(rgba(img, int(hh)), 1.25), thick=10, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, 1.6, 3.6)))
    c = tag(c, tg, 540, 330, eo3(prog(t, at + .3, at + .6)), size=24)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SCENES['year'] = S_year


# ---------------------------------------------------------------- 5. time machine: counter rolls, cards rush past
def S_tm(t, dur=3.96, y0=1996, y1=2026, roll=(.1, 3.1), cards=(), stamp_txt=None, stamp_at=None, foot=('', ''), land_flash=True):
    c = G.world('tunnel', t, dur)
    for i, (img, at, yr) in enumerate(cards):          # card rushes from the vanishing point past the camera
        q = prog(t, at - .55, at + .55)
        if 0 < q < 1:
            z = q ** 2.2; hh = lerp(120, 2600, z); a = min(1, q * 4) * (1 - prog(q, .82, 1))
            ang = (-1) ** i * .35
            x = 540 + math.sin(ang) * z * 520; y = 860 + z * 160
            im = rgba(img, int(hh)) if hh < 1800 else rgba(img, 1800)
            if hh >= 1800: im = cv2.resize(im, None, fx=hh / 1800, fy=hh / 1800)
            k = prog(q, .2, .55)
            im = bw(im, 1.2) * (1 - k) + im * k
            c, _ = card3d(c, None, x, y, im.shape[0], ang * .8, .05, ang * .3, img=im, thick=8, shadow=.5, alpha=a)
            c = tag(c, f'{yr}', x, y - im.shape[0] / 2 - 40, a * (q < .7), size=26)
    v = lerp(y0, y1, ease(prog(t, *roll)) ** 1.15)
    c = odometer(c, v, 540, 330, 220)
    if land_flash:
        f = (1 - prog(t, roll[1], roll[1] + .35)) * (t >= roll[1])
        if f > 0: c = flash(c, 540, 330, f, 700, 300, .7); c = np.roll(c, int(12 * f * math.sin(t * 95)), 0)
    if stamp_txt:
        c = stamp(c, stamp_txt, 540, 980, prog(t, stamp_at, stamp_at + .22), size=40)
        f = (1 - prog(t, stamp_at + .2, stamp_at + .45)) * (t >= stamp_at + .2)
        if f > 0: c = np.roll(c, int(10 * f * math.sin(t * 95)), 1)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


def odometer(c, v, cx, cy, size):
    n0 = int(math.floor(v)); fr = v - n0
    a = text_rgba(str(n0), size, track=8); b = text_rgba(str(n0 + 1), size, track=8)
    hh = int(size * 1.05); band = np.zeros((hh, max(a.shape[1], b.shape[1]), 4), np.float32)
    def paste(im, dy):
        y = int((hh - im.shape[0]) / 2 + dy); x = (band.shape[1] - im.shape[1]) // 2
        ys, ye = max(0, y), min(hh, y + im.shape[0])
        if ye > ys: band[ys:ye, x:x + im.shape[1]] = np.maximum(band[ys:ye, x:x + im.shape[1]], im[ys - y:ye - y])
    fr = ease(min(1, fr * 1.6))
    paste(a, -fr * hh); paste(b, (1 - fr) * hh)
    fm = np.clip(np.minimum(np.arange(hh), hh - 1 - np.arange(hh)) / (hh * .12), 0, 1)[:, None]
    band[..., 3] *= fm
    plate = np.zeros((hh + 40, band.shape[1] + 80, 4), np.float32); plate[..., :3] = .02; plate[..., 3] = .7
    c = put_rgba(c, plate, cx, cy)
    c = put_rgba(c, band, cx, cy)
    m = np.zeros((H, W), np.float32); cv2.rectangle(m, (int(cx - plate.shape[1] / 2), int(cy - plate.shape[0] / 2)), (int(cx + plate.shape[1] / 2), int(cy + plate.shape[0] / 2)), 1., 3)
    return screen(c, np.dstack([m * .8] * 3))


SCENES['tm'] = S_tm


# ---------------------------------------------------------------- 6. THEN / NOW diagonal split
def S_split(t, dur=3.47, top='A1_Charizard_EN_BaseSet-004.png', bot='A5_Koraidon_EN_30thCelebration-086.png', ttag='THEN · 1996', btag='NOW · 2026',
            bot_at=.9, worldn='noir', foot=('', ''), h=700):
    c = G.world(worldn, t, dur) * .8
    m = np.zeros((H, W), np.float32); cv2.line(m, (-50, 1250), (W + 50, 620), 1., 4, cv2.LINE_AA)
    d = eo3(prog(t, .1, .5)); c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 3) * d * .9 + cv2.GaussianBlur(m, (0, 0), 24) * d * 1.5] * 3))
    ea = eo3(prog(t, 0, .4)); dr = 8 * math.sin(t * 1.1)
    xa, ya = lerp(-300, 330, ea) + dr, 560
    k = prog(t, bot_at, bot_at + .4)
    ia = rgba(top, h); ia = ia * (1 - .0) if k == 0 else bw(ia, 1.15) * k + ia * (1 - k)
    c, _ = card3d(c, None, xa, ya, h, .32, .04, -.05, img=ia, thick=10, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .2, 1.2)))
    c = tag(c, ttag, xa + 400, ya - 40, eo3(prog(t, .25, .55)), size=28)
    if bot is None:
        q = eo3(prog(t, bot_at, bot_at + .3))
        if q > 0:
            c = put_rgba(c, outline_text('?', 520, 5), 760, 1080, q)
    else:
        eb = eo3(prog(t, bot_at, bot_at + .35))
        if eb > 0:
            c, _ = card3d(c, bot, lerp(1400, 750, eb) - dr, 1090, lerp(h * 1.15, h, eb), -.30, .04, .05, thick=10, shadow=.7,
                          glow=(.22, .22, .22), sweep=lerp(-.3, 1.3, prog(t, bot_at + .3, bot_at + 1.4)))
            f = (1 - prog(t, bot_at + .3, bot_at + .55)) * (t >= bot_at + .3)
            if f > 0: c = flash(c, 750, 1090, f, 500, 600, .5); c = np.roll(c, int(12 * f * math.sin(t * 95)), 1)
    c = tag(c, btag, 330, 1110, eo3(prog(t, bot_at + .2, bot_at + .5)), size=28)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SCENES['split'] = S_split


# ---------------------------------------------------------------- 7. blueprint: Ooyama co-designs the game
def S_design(t, dur=2.6, cards=('O4_MrMime_JP_SV2a-122.png', 'O2_MagikarpWailordGX_JP_SM9-099.png'), tg='CO-DESIGNER · POKÉMON TCG', foot=('', '')):
    c = G.world('blue', t, dur)
    p = ease(t / dur)
    for i, img in enumerate(cards):
        e = eo3(prog(t, .1 + i * .25, .6 + i * .25)); x = [330, 760][i]; y = [820, 960][i] + lerp(40, -30, p) * (1 if i else -1)
        hh = 640
        c, rect = card3d(c, None, x + (1 - e) * (x - 540) * 1.2, y, hh, [.28, -.28][i], .05, [-.06, .06][i], img=bw(rgba(img, hh), 1.2),
                         thick=8, shadow=.6, alpha=e)
        q = eo3(prog(t, .7 + i * .25, 1.2 + i * .25))
        if q > 0:   # measurement lines
            m = np.zeros((H, W), np.float32); x0, x1 = int(x - hh * .36), int(x + hh * .36); yb = int(y + hh / 2 + 40)
            cv2.line(m, (x0, yb), (int(lerp(x0, x1, q)), yb), 1., 2); cv2.line(m, (x0, yb - 14), (x0, yb + 14), 1., 2)
            if q > .95: cv2.line(m, (x1, yb - 14), (x1, yb + 14), 1., 2)
            c = screen(c, np.dstack([m * .7] * 3))
    c = tag(c, tg, 540, 330, eo3(prog(t, .3, .6)), size=28)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SCENES['design'] = S_design


# ---------------------------------------------------------------- 8. retro: Ooyama's photo as an 8-bit mosaic (EarthBound art director)
def S_pixel(t, dur=2.6, cut='cut_ooyama.png', tg='ART DIRECTOR · EARTHBOUND (1994)', tg_at=1.2, foot=('', '')):
    c = G.world('crt', t, dur) * .9
    im, tp, hx = person(cut, 1250)
    blk = int(lerp(34, 4, ease(prog(t, .2, 1.6)))) if t < 1.6 else 0
    if blk > 1:
        small = cv2.resize(im, (max(1, im.shape[1] // blk), max(1, im.shape[0] // blk)), interpolation=cv2.INTER_AREA)
        q = np.round(small[..., :3] * 5) / 5; small = np.dstack([q, (small[..., 3:] > .5).astype(np.float32)])
        im = cv2.resize(small, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST)
    e = eo3(prog(t, 0, .35))
    x = 540 - hx + im.shape[1] / 2; y = 520 - tp + im.shape[0] / 2 + lerp(120, 0, e)
    c = put_rgba(c, im, x, y, e)
    c = bottom_dark(c, 1150, 1650, .92)
    sl = ((np.arange(H) % 4) < 2).astype(np.float32)[:, None, None]
    c = c * (1 - .12 * sl)
    c = tag(c, tg, 540, 1290, eo3(prog(t, tg_at, tg_at + .3)), size=26)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SCENES['pixel'] = S_pixel


# ---------------------------------------------------------------- 9. the scanner (Ooyama's Pikachu)
def S_dex(t, dur=5.56, lock=1.0, push=(1.0, 2.6), glitch=(2.9, 3.7), snap=3.72, photo_at=4.1):
    c = bg_crt(t)
    # camera: full card -> box
    z = ease(prog(t, *push)); hh = lerp(1150, 2700, z)
    im = rgba('o1_card.png', int(hh)).copy(); ih, iw = im.shape[:2]
    bx, by = 560 / 716, 872 / 1000
    cx = lerp(540, 540 - (bx - .5) * iw, z); cy = lerp(860, 800 - (by - .5) * ih, z)
    # scan beam over the card (pre-lock)
    sb = prog(t, .15, lock)
    c, _ = card3d(c, None, cx, cy, ih, lerp(-.05, 0, z), .02, 0, img=im, thick=6 * (1 - z), shadow=.6 * (1 - z))
    c = c * np.array([.88, 1., .9])          # green cast
    if 0 < sb < 1:
        yb = cy - ih / 2 + sb * ih
        band = np.exp(-((gy - yb) / 14) ** 2) + np.exp(-((gy - yb) / 70) ** 2) * .35
        band *= (np.abs(gx - cx) < iw / 2)
        c = screen(c, np.dstack([band * GREEN[0] * .7, band * GREEN[1] * .9, band * GREEN[2] * .7]))
    # lock box around the info box
    bx0, by0, bx1, by1 = [v * ih / 1000 for v in (400, 790, 694, 950)]
    X0, Y0, X1, Y1 = cx - iw / 2 + bx0, cy - ih / 2 + by0, cx - iw / 2 + bx1, cy - ih / 2 + by1
    lk = eo3(prog(t, lock, lock + .3))
    gl = glitch[0] <= t < glitch[1]
    if lk > 0:
        m = np.zeros((H, W), np.float32); pad = lerp(80, 14, lk); L = 46
        for (px, py, sx, sy) in [(X0 - pad, Y0 - pad, 1, 1), (X1 + pad, Y0 - pad, -1, 1), (X0 - pad, Y1 + pad, 1, -1), (X1 + pad, Y1 + pad, -1, -1)]:
            cv2.line(m, (int(px), int(py)), (int(px + sx * L), int(py)), 1., 5); cv2.line(m, (int(px), int(py)), (int(px), int(py + sy * L)), 1., 5)
        blink = 1 if not gl else (.3 + .7 * (int(t * 20) % 2))
        c = screen(c, np.dstack([m * GREEN[0], m * GREEN[1], m * GREEN[2]]), lk * blink)
    # portrait lift on snap
    sp = eo3(prog(t, snap, snap + .35))
    if sp > 0:
        pm = np.load('lc/portrait.npy'); pm = cv2.resize(pm, (iw, ih))
        ys, xs = np.where(pm > .5); y0_, y1_, x0_, x1_ = ys.min(), ys.max(), xs.min(), xs.max()
        crop = im[y0_:y1_ + 1, x0_:x1_ + 1].copy(); crop[..., 3] = pm[y0_:y1_ + 1, x0_:x1_ + 1]
        pcx = cx - iw / 2 + (x0_ + x1_) / 2; pcy = cy - ih / 2 + (y0_ + y1_) / 2
        # dim the card around it
        c = c * (1 - .55 * sp)
        s = lerp(1, 1.18, sp)
        sh = crop.copy(); sh[..., :3] = 0
        c = put_rgba(c, cv2.GaussianBlur(sh, (0, 0), 14), pcx + 16, pcy + 22 - 30 * sp, .8 * sp, scale=s)
        rim = crop.copy(); rim[..., :3] = 1; rim[..., 3] = cv2.dilate(crop[..., 3], np.ones((11, 11), np.uint8))
        c = put_rgba(c, rim, pcx, pcy - 30 * sp, sp, scale=s)
        c = put_rgba(c, crop, pcx, pcy - 30 * sp, 1, scale=s)
    if t >= snap: c = mhit(c, t, snap, .8)
    # photo pops in beside
    pp = prog(t, photo_at, photo_at + .4)
    if pp > 0:
        r, tp, hx = person('cut_ooyama.png', 520)
        fr = np.zeros((360, 340, 4), np.float32); fr[..., :3] = .96; fr[..., 3] = 1
        ins = np.zeros((330, 310, 4), np.float32); ins[..., :3] = .08; ins[..., 3] = 1
        fr[15:345, 15:325] = ins
        ox = int(155 - hx); oy = int(40 - tp)
        sub = np.zeros((330, 310, 4), np.float32)
        ys, xs = max(0, oy), max(0, ox); ye, xe = min(330, oy + r.shape[0]), min(310, ox + r.shape[1])
        sub[ys:ye, xs:xe] = r[ys - oy:ye - oy, xs - ox:xe - ox]
        a_ = sub[..., 3:4]; fr[15:345, 15:325, :3] = fr[15:345, 15:325, :3] * (1 - a_) + sub[..., :3] * a_
        M = cv2.getRotationMatrix2D((170, 180), 6 - 10 * (1 - eback(pp)), lerp(.6, 1, eback(pp)))
        M[0, 2] += 60; M[1, 2] += 60
        fr2 = cv2.warpAffine(fr, M, (460, 480))
        sh = fr2.copy(); sh[..., :3] = 0
        c = put_rgba(c, cv2.GaussianBlur(sh, (0, 0), 14), 830 + 14, 380 + 20, .8 * min(1, pp * 2))
        c = put_rgba(c, fr2, 830, 380, min(1, pp * 2))
        c = label(c, 'THE REAL ONE', 830, 600, eo3(prog(t, photo_at + .3, photo_at + .6)), size=24, track=4)
    # readout panel (top left)
    pnl = np.zeros((150, 600, 4), np.float32); pnl[..., 1] = .05; pnl[..., 3] = .78
    m = np.zeros((150, 600), np.float32); cv2.rectangle(m, (2, 2), (597, 147), 1., 2); pnl[..., :3] += m[..., None] * np.array(GREEN) * .9; pnl[..., 3] = np.maximum(pnl[..., 3], m)
    ra = eo3(prog(t, .1, .4))
    c = put_rgba(c, pnl, 330, 330 if t < photo_at else lerp(330, 300, prog(t, photo_at, photo_at + .3)), ra)
    blinkon = int(t * 3) % 2 == 0
    if t < lock:
        l1, l2 = ('SCANNING' + ('.' * (int(t * 4) % 4)), 'CARD · No. 025')
    elif t < glitch[0]:
        full = 'ENTRY No. 025 · PIKACHU'; n = int(len(full) * prog(t, lock + .1, lock + .9))
        l1, l2 = ('MATCH FOUND', full[:n] + ('_' if blinkon else ''))
    elif t < snap:
        rng = np.random.default_rng(int(t * 30)); chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#@%&'
        l1 = 'ERROR · ' + ''.join(rng.choice(list(chars), 4)); l2 = ''.join(rng.choice(list(chars), 22))
    else:
        l1, l2 = ('ENTRY OVERWRITTEN', 'KOUICHI OOYAMA (ARTIST)')
    c = put_rgba(c, mono_text(l1, 24, track=3), 330, 290 if t < photo_at else 260, ra * (.7 if t < glitch[0] else 1))
    c = put_rgba(c, mono_text(l2, 30 if len(l2) < 24 else 26, (1, 1, 1) if t >= snap else GREEN, track=2), 330, 345 if t < photo_at else 315, ra)
    if gl:   # glitch: row shifts + RGB split + a blip
        rng = np.random.default_rng(int(t * 40))
        for _ in range(9):
            y0 = rng.integers(0, H - 60); hgt = rng.integers(8, 60); c[y0:y0 + hgt] = np.roll(c[y0:y0 + hgt], rng.integers(-60, 60), 1)
        c[..., 0] = np.roll(c[..., 0], 8, 1); c[..., 2] = np.roll(c[..., 2], -8, 1)
        if int(t * 15) % 3 == 0: c = c * .7
    sl = ((np.arange(H) % 4) < 2).astype(np.float32)[:, None, None]; c = c * (1 - .08 * sl)
    c = grain(vignette(c, .5), t)
    return footer(c, "OOYAMA'S PIKACHU · VENDING SERIES 3 (JP)", 'ILLUS. KOUICHI OOYAMA')


SCENES['dex'] = S_dex


# ---------------------------------------------------------------- 10. the eye opens (Mega Darkrai ex)
def S_eye(t, dur=4.76, img='E5_MegaDarkraiex_JP_M5-114.png', open_at=(.15, 1.0), full_at=(1.6, 2.4), foot=('', '')):
    c = G.world('noir', t, dur) * .5
    p = ease(t / dur)
    hh = lerp(1120, 1180, p);
    c, _ = card3d(c, img, 540, 860, hh, lerp(-.06, .05, p), .03, 0, thick=10, shadow=.75, glow=(.25, .25, .25), sweep=lerp(-.3, 1.3, prog(t, full_at[1], dur)))
    o = ease(prog(t, *open_at)); fa = ease(prog(t, *full_at))
    hy = lerp(4, 330, o) + fa * 1400; hx = lerp(560, 640, o) + fa * 900
    m = np.zeros((H, W), np.float32)
    pts = []
    for k in range(64):
        u = k / 63 * 2 - 1; x = 540 + u * hx; y = 860 - (1 - u * u) ** .9 * hy; pts.append((x, y))
    for k in range(64):
        u = 1 - k / 63 * 2; x = 540 + u * hx; y = 860 + (1 - u * u) ** .9 * hy; pts.append((x, y))
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1.); m = cv2.GaussianBlur(m, (0, 0), 6)
    edge = cv2.GaussianBlur(np.clip(cv2.dilate(m, np.ones((9, 9), np.uint8)) - cv2.erode(m, np.ones((9, 9), np.uint8)), 0, 1), (0, 0), 8)
    dark = np.full((H, W, 3), .015, np.float32)
    c = c * m[..., None] + dark * (1 - m[..., None])
    c = screen(c, np.dstack([edge * (1 - fa) * .8] * 3))
    f = (1 - prog(t, full_at[0], full_at[0] + .35)) * (t >= full_at[0])
    if f > 0: c = flash(c, 540, 860, f, 700, 900, .4)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SCENES['eye'] = S_eye


# ---------------------------------------------------------------- manga panels filled with the Pokémon from this video's cards
PANEL_ART = [('A1_Charizard_EN_BaseSet-004.png', (.09, .11, .91, .47)), ('A5_Koraidon_JP_M6a-072.png', (.07, .10, .93, .50)),
             ('O5_Pikachu_JP_M6a-037.png', (.07, .10, .93, .50)), ('E1_Riolu_EN_UnifiedMinds-116.png', (.08, .11, .92, .47)),
             ('A3_Squirtle_JP_SV2a-170.png', (.04, .10, .96, .62)), ('E5_MegaDarkraiex_JP_M5-114.png', (.04, .12, .96, .60)),
             ('A4_Blastoiseex_JP_SV2a-202.png', (.04, .12, .96, .60)), ('O4_MrMime_JP_SV2a-122.png', (.04, .10, .96, .62)),
             ('O2_MagikarpWailordGX_JP_SM9-099.png', (.04, .10, .96, .60)), ('E3_Charizardex_JP_SV4a-349.png', (.04, .12, .96, .60)),
             ('E4_MegaLatiasex_JP_M1S-088.png', (.04, .12, .96, .60)), ('A2_Pikachu_JP_S8a-001.png', (.07, .10, .93, .50))]


def poke_panels():
    from PIL import Image
    import worlds as WD
    out = []
    for name, (x0, y0, x1, y1) in PANEL_ART:
        im = Image.open(WD.A + name).convert('RGB'); w, h = im.size
        cr = np.asarray(im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))).astype(np.float32) / 255
        g = cr @ np.array([.299, .587, .114], np.float32)
        g = np.clip((g - .5) * 1.45 + .55, 0, 1)                        # manga contrast
        ed = cv2.Canny((g * 255).astype(np.uint8), 60, 140).astype(np.float32) / 255
        g = np.clip(g - cv2.GaussianBlur(ed, (0, 0), .7) * .55, 0, 1)    # inked outlines
        s = 680 / max(g.shape); g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        hh, ww = g.shape; b = 10
        g[:b] = g[-b:] = 0; g[:, :b] = g[:, -b:] = 0
        out.append(np.dstack([g, g, g, np.ones_like(g)]))
    return out


import worlds as _WD
try:
    _WD._C['panels'] = poke_panels()          # Pokémon panels replace the stock screentone panels for every manga world
except FileNotFoundError:
    pass                                       # PANEL_ART cards not in assets/: keep the stock panels


def bg_pmanga(t):
    """Floating manga panels (Pokémon art from this video's cards), brighter and sharper than bg_manga."""
    P = _WD.cache('panels', _WD.manga_panels); c = np.full((H, W, 3), .05, np.float32); rng = np.random.default_rng(8)
    for i, pnl in enumerate(P):
        z0 = rng.uniform(.5, 2.2); x0 = rng.uniform(-560, 560); y0 = rng.uniform(-900, 900); rot = rng.uniform(-.4, .4)
        z = (z0 - t * .22) % 2.2 + .5; sc = 1.0 / z
        cx, cy = W / 2 + x0 * sc, H * .47 + y0 * sc; hh, ww = pnl.shape[:2]
        q = _WD.corners3d(ww * sc, hh * sc, cx, cy, rot * .6, rot * .3, rot * .4)
        L = _WD.quad_warp(cv2.resize(pnl, (max(2, int(ww * sc)), max(2, int(hh * sc)))), q)
        dim = np.clip(.75 / z, .22, .8); blur = abs(z - 1.0) * 3
        if blur > 1.2: L = cv2.GaussianBlur(L, (0, 0), blur)
        c = _WD.over(c, L, L[..., 3:4] * dim)
    return c


if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w_' + name)][0]
    kw = dict(s.get('world', {})); dur = s['dur']; kw['dur'] = dur
    LIST = ('impact', 'imgs', 'cards', 'names', 'order')
    kw = {k: (tuple(v) if isinstance(v, list) and k not in LIST else v) for k, v in kw.items()}
    if 'cards' in kw and kw['cards'] and isinstance(kw['cards'][0], list): kw['cards'] = tuple(tuple(x) for x in kw['cards'])
    fn = lambda t: SCENES[s.get('world_fn', name)](t, **kw)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(dur * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = fn(t)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
