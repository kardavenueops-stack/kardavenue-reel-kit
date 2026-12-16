"""toon_worlds.py - flat 2D cartoon scenes for Video 31 (an original blocky kid, a snowy town, a lit window), drawn with cairo.

Chain: worlds.py <- op16_worlds.py <- cf_worlds.py <- salju_worlds.py <- toon_worlds.py
python3 toon_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]   (config from env REEL or reel.json)
Worlds: toon  modes  morning (town at dawn -> push through the lit window -> kid opens door 1, gold light, real card inside)
                     gone    (same room at night: the calendar's spot on the table is an empty dashed outline; kid pats thin air)
                     google  (grown-up kid at a laptop, real card in hand, search bar types the question, "?")
Palette: black / white / greys + warm gold light + deep-red ribbon and cap. Real card art is the only other colour.
Never draws Pokémon: the only character is an original blocky kid.
"""
import sys, os, math, json
import numpy as np, cv2, cairocffi as cairo
import salju_worlds as SW
from salju_worlds import (W, H, FPS, eio, eo3, lerp, prog, rgba, cache, footer, grain, vignette, snowfall, SC, GOLD, RIBBON, label, put_rgba)

SKIN = (.93, .86, .78); HOOD = (.46, .46, .48); HOOD_D = (.36, .36, .38); DARK = (.07, .07, .08); CREAM = (.93, .92, .89)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Telegraf-UltraBold.otf')


# ---------------------------------------------------------------- cairo helpers
def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)


def to_np(s):
    s.flush(); a = np.ndarray((H, W, 4), np.uint8, s.get_data()).astype(np.float32) / 255
    return np.ascontiguousarray(a[..., [2, 1, 0]])


def rr(cx, x, y, w, h, r):
    cx.new_sub_path(); cx.arc(x + w - r, y + r, r, -math.pi / 2, 0); cx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cx.close_path()


def fill(cx, col, a=1.): cx.set_source_rgba(*col, a); cx.fill()


def _glyphs(s, size, col):
    def mk():
        im = SW.text_rgba(s, int(size), fill=tuple(int(v * 255) for v in col)); al = im[..., 3:4]
        ys, xs = np.where(im[..., 3] > .02); im = im[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]; al = im[..., 3:4]
        return np.ascontiguousarray((np.concatenate([im[..., [2, 1, 0]] * al, al], 2) * 255).astype(np.uint8))
    return cache(f'gl{s}{size}{col}', mk)


def text(cx, s, x, y, size, col=(.98, .98, .98), a=1., anchor='c'):
    g = _glyphs(s, size, col); h, w = g.shape[:2]
    img = cairo.ImageSurface.create_for_data(memoryview(g).cast('B'), cairo.FORMAT_ARGB32, w, h)
    x0 = x - w / 2 if anchor == 'c' else x
    cx.save(); cx.set_source_surface(img, x0, y - h / 2); cx.paint_with_alpha(a); cx.restore()


def flake_dots(cx, t, rect, n=70, seed=3, speed=60, r=(2, 5), a=.8):
    x0, y0, w, h = rect; rng = np.random.default_rng(seed)
    for i in range(n):
        x = x0 + (rng.uniform(0, w) + 18 * math.sin(t * .9 + i)) % w; y = y0 + (rng.uniform(0, h) + t * speed * rng.uniform(.6, 1.4)) % h
        cx.arc(x, y, rng.uniform(*r), 0, 2 * math.pi); fill(cx, (1, 1, 1), a * rng.uniform(.4, 1))


# ---------------------------------------------------------------- the kid (original blocky character)
def kid(cx, x, y, s=1., hand=None, blink=False, mouth='smile', grown=False, look=-1):
    """x, y = centre of the shoulders. hand = (hx, hy) for the reaching arm, else resting."""
    tw, th = (190 if grown else 170) * s, (260 if grown else 210) * s
    # back arm + torso (hoodie)
    rr(cx, x - tw / 2, y, tw, th, 34 * s); fill(cx, HOOD)
    cx.move_to(x - 30 * s, y + 6 * s); cx.line_to(x, y + 46 * s); cx.line_to(x + 30 * s, y + 6 * s); cx.set_source_rgba(*HOOD_D); cx.set_line_width(6 * s); cx.stroke()
    rr(cx, x - tw * .28, y + th * .55, tw * .56, th * .2, 14 * s); fill(cx, HOOD_D)   # hoodie pocket
    # head
    hs = 150 * s; hx, hy = x - hs / 2, y - hs - 8 * s
    rr(cx, hx + 6 * s, hy + 10 * s, hs, hs, 26 * s); fill(cx, (0, 0, 0), .25)
    rr(cx, hx, hy, hs, hs, 26 * s); fill(cx, SKIN)
    # cap (deep red) with brim on the looking side
    rr(cx, hx - 4 * s, hy - 18 * s, hs + 8 * s, 62 * s, 22 * s); fill(cx, RIBBON)
    bx = hx - 46 * s if look < 0 else hx + hs - 20 * s
    rr(cx, bx, hy + 30 * s, 72 * s, 18 * s, 8 * s); fill(cx, (.40, .03, .06))
    cx.arc(x, hy - 18 * s, 9 * s, 0, 2 * math.pi); fill(cx, (.66, .08, .12))
    # face, turned towards `look`
    fx = x + look * 22 * s; ey = hy + 82 * s
    for dx in (-26, 26):
        if blink: cx.move_to(fx + (dx - 9) * s, ey); cx.line_to(fx + (dx + 9) * s, ey); cx.set_source_rgba(*DARK); cx.set_line_width(4 * s); cx.stroke()
        else: cx.arc(fx + dx * s, ey, 8 * s, 0, 2 * math.pi); fill(cx, DARK)
    my = hy + 118 * s
    if mouth == 'smile': cx.arc(fx, my - 6 * s, 14 * s, .2, math.pi - .2); cx.set_source_rgba(*DARK); cx.set_line_width(4 * s); cx.stroke()
    elif mouth == 'o': cx.arc(fx, my, 8 * s, 0, 2 * math.pi); fill(cx, DARK)
    else: cx.move_to(fx - 12 * s, my); cx.line_to(fx + 12 * s, my); cx.set_source_rgba(*DARK); cx.set_line_width(4 * s); cx.stroke()
    # front arm
    sx, sy = x + look * tw * .38, y + 40 * s
    hx_, hy_ = hand if hand else (sx + look * 10 * s, sy + 150 * s)
    mx, my_ = (sx + hx_) / 2 + 10 * s, (sy + hy_) / 2 + 30 * s
    cx.move_to(sx, sy); cx.curve_to(mx, my_, mx, my_, hx_, hy_); cx.set_source_rgba(*HOOD_D); cx.set_line_width(44 * s); cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.stroke()
    cx.move_to(sx, sy); cx.curve_to(mx, my_, mx, my_, hx_, hy_); cx.set_source_rgba(*HOOD); cx.set_line_width(36 * s); cx.stroke()
    cx.arc(hx_, hy_, 22 * s, 0, 2 * math.pi); fill(cx, SKIN)


# ---------------------------------------------------------------- the room and the town
def window(cx, t, rect, night=True, dawn=0.):
    x, y, w, h = rect
    g = cairo.LinearGradient(0, y, 0, y + h)
    top, bot = ((.05, .055, .07), (.14, .14, .16)) if night else ((.20, .21, .25), (.42, .38, .34))
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); cx.rectangle(x, y, w, h); cx.set_source(g); cx.fill()
    if dawn: rg = cairo.RadialGradient(x + w * .5, y + h, 10, x + w * .5, y + h, h * .9); rg.add_color_stop_rgba(0, *GOLD, .55 * dawn); rg.add_color_stop_rgba(1, *GOLD, 0)
    else: rg = cairo.RadialGradient(x + w * .78, y + h * .2, 10, x + w * .78, y + h * .2, 260); rg.add_color_stop_rgba(0, *GOLD, .35); rg.add_color_stop_rgba(1, *GOLD, 0)
    cx.rectangle(x, y, w, h); cx.set_source(rg); cx.fill()
    if not dawn: cx.arc(x + w * .78, y + h * .2, 38, 0, 2 * math.pi); fill(cx, (1., .93, .78))
    cx.save(); cx.rectangle(x, y, w, h); cx.clip()
    rng = np.random.default_rng(9)   # distant houses
    hx = x - 20
    while hx < x + w:
        bw = rng.uniform(90, 150); bh = rng.uniform(110, 200); by = y + h - bh
        cx.rectangle(hx, by, bw, bh); fill(cx, (.10, .10, .11) if night else (.24, .23, .24))
        cx.move_to(hx - 8, by); cx.line_to(hx + bw / 2, by - bw * .45); cx.line_to(hx + bw + 8, by); cx.close_path(); fill(cx, (.85, .86, .88))
        for k in range(int(rng.integers(1, 3))):
            cx.rectangle(hx + 18 + k * 44, by + 34, 24, 30); fill(cx, GOLD, .85 if night else .6)
        hx += bw + rng.uniform(4, 20)
    flake_dots(cx, t, rect, 80, 4, 55)
    cx.restore()
    cx.set_source_rgba(.62, .62, .64); cx.set_line_width(22); cx.rectangle(x, y, w, h); cx.stroke()
    cx.set_line_width(12); cx.move_to(x + w / 2, y); cx.line_to(x + w / 2, y + h); cx.move_to(x, y + h / 2); cx.line_to(x + w, y + h / 2); cx.stroke()
    cx.rectangle(x - 30, y + h + 8, w + 60, 26); fill(cx, (.55, .55, .57))


def room(cx, t, night=True, dawn=0.):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .10, .10, .11); g.add_color_stop_rgb(1, .05, .05, .06)
    cx.rectangle(0, 0, W, H); cx.set_source(g); cx.fill()
    for xx in range(0, W, 90): cx.rectangle(xx, 0, 3, 1180); fill(cx, (1, 1, 1), .025)
    window(cx, t, (150, 300, 780, 620), night, dawn)
    # warm lamp glow on the wall
    rg = cairo.RadialGradient(880, 560, 20, 880, 560, 700); rg.add_color_stop_rgba(0, *GOLD, .10); rg.add_color_stop_rgba(1, *GOLD, 0)
    cx.rectangle(0, 0, W, H); cx.set_source(rg); cx.fill()


def table(cx):
    cx.move_to(-40, 1210); cx.line_to(W + 40, 1210); cx.line_to(W + 40, 1260); cx.line_to(-40, 1260); cx.close_path(); fill(cx, (.30, .29, .29))
    cx.rectangle(-40, 1260, W + 80, H - 1260); fill(cx, (.16, .16, .17))
    cx.rectangle(-40, 1260, W + 80, 8); fill(cx, (0, 0, 0), .35)


CAL = (250, 760, 520, 450)   # calendar on the table: x, y, w, h
DOORS = [(r, c) for r in range(3) for c in range(4)]
NUMS = [9, 3, 12, 6, 8, 11, 4, 1, 5, 10, 2, 7]


def door_rect(i):
    x, y, w, h = CAL; r, c = DOORS[i]; dw, dh = 96, 96
    return x + 34 + c * (dw + 22), y + 120 + r * (dh + 26), dw, dh


def calendar(cx, t, open_i=None, op=0., card=None, glow=1.):
    x, y, w, h = CAL
    rr(cx, x + 14, y + 18, w, h, 16); fill(cx, (0, 0, 0), .35)
    rr(cx, x, y, w, h, 16); fill(cx, CREAM)
    cx.rectangle(x, y + 60, w, 30); fill(cx, RIBBON)                 # ribbon band
    for sg in (-1, 1):
        cx.save(); cx.translate(x + w / 2 + sg * 34, y + 70); cx.rotate(sg * .35); cx.scale(1, .5); cx.arc(0, 0, 40, 0, 2 * math.pi); cx.restore(); fill(cx, (.60, .06, .10))
    cx.arc(x + w / 2, y + 74, 14, 0, 2 * math.pi); fill(cx, (.68, .09, .13))
    text(cx, 'DECEMBER', x + w / 2, y + 32, 30, (.18, .18, .2))
    for i, (r, c) in enumerate(DOORS):
        dx, dy, dw, dh = door_rect(i)
        if i == open_i and op > 0:
            rr(cx, dx, dy, dw, dh, 8); fill(cx, (.05, .05, .06))         # slot
            rg = cairo.RadialGradient(dx + dw / 2, dy + dh / 2, 4, dx + dw / 2, dy + dh / 2, 80); rg.add_color_stop_rgba(0, *GOLD, .9 * glow * op); rg.add_color_stop_rgba(1, *GOLD, 0)
            rr(cx, dx, dy, dw, dh, 8); cx.set_source(rg); cx.fill()
            if card is not None:
                ch, cw = card.shape[:2]; img = cairo.ImageSurface.create_for_data(memoryview(card).cast('B'), cairo.FORMAT_ARGB32, cw, ch)
                cx.save(); cx.translate(dx + dw / 2 - cw / 2, dy + dh / 2 - ch / 2); cx.set_source_surface(img, 0, 0); cx.paint_with_alpha(min(1, op * 1.5)); cx.restore()
            ow = dw * math.cos(op * math.pi * .55)                       # the door folds back on its left hinge
            if ow > 2:
                rr(cx, dx, dy, ow, dh, 6); fill(cx, (.80, .79, .76))
                cx.set_source_rgba(.5, .5, .5); cx.set_line_width(2); rr(cx, dx, dy, ow, dh, 6); cx.stroke()
            continue
        rr(cx, dx, dy, dw, dh, 8); fill(cx, (.86, .85, .82)); cx.set_source_rgba(.62, .62, .6); cx.set_line_width(2); cx.set_dash([7, 5]); rr(cx, dx, dy, dw, dh, 8); cx.stroke(); cx.set_dash([])
        text(cx, str(NUMS[i]), dx + dw / 2, dy + dh / 2, 46, (.16, .16, .18))


def card_bgra(name, h):
    def mk():
        im = rgba(name, h); a = im[..., 3:4]; pm = np.concatenate([im[..., [2, 1, 0]] * a, a], 2)
        return np.ascontiguousarray((pm * 255).astype(np.uint8))
    return cache(f'cb{name}{h}', mk)


def town(cx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .07, .07, .09); g.add_color_stop_rgb(.7, .22, .20, .20); g.add_color_stop_rgb(1, .30, .27, .25)
    cx.rectangle(0, 0, W, H); cx.set_source(g); cx.fill()
    rg = cairo.RadialGradient(W / 2, 1350, 20, W / 2, 1350, 900); rg.add_color_stop_rgba(0, *GOLD, .35); rg.add_color_stop_rgba(1, *GOLD, 0)
    cx.rectangle(0, 0, W, H); cx.set_source(rg); cx.fill()
    for layer, (base, col, sc) in enumerate(((1250, (.16, .16, .17), .7), (1420, (.11, .11, .12), 1.0))):
        rng = np.random.default_rng(20 + layer); hx = -60
        while hx < W + 60:
            bw = rng.uniform(150, 230) * sc; bh = rng.uniform(180, 300) * sc; by = base - bh
            cx.rectangle(hx, by, bw, bh + 600); fill(cx, col)
            cx.move_to(hx - 12, by); cx.line_to(hx + bw / 2, by - bw * .42); cx.line_to(hx + bw + 12, by); cx.close_path(); fill(cx, (.88, .89, .9))
            for k in range(2):
                cx.rectangle(hx + bw * .2 + k * bw * .38, by + bh * .3, bw * .22, bh * .22); fill(cx, GOLD, .8)
            hx += bw + rng.uniform(10, 40)
    # the hero house, centre, with the big lit window
    cx.rectangle(330, 1020, 420, 700); fill(cx, (.09, .09, .10))
    cx.move_to(300, 1020); cx.line_to(540, 820); cx.line_to(780, 1020); cx.close_path(); fill(cx, (.92, .93, .94))
    cx.rectangle(430, 1130, 220, 200); fill(cx, GOLD, .95)
    cx.set_source_rgba(.6, .6, .62); cx.set_line_width(10); cx.rectangle(430, 1130, 220, 200); cx.stroke()
    cx.move_to(540, 1130); cx.line_to(540, 1330); cx.stroke()
    cx.rectangle(0, 1700, W, 220); fill(cx, (.86, .87, .89))      # snowy ground
    flake_dots(cx, t, (0, 0, W, H), 160, 6, 70, (2, 6))


def zoom(img, z, cx_, cy_, ox=W / 2, oy=860):
    M = np.float32([[z, 0, ox - z * cx_], [0, z, oy - z * cy_]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# ---------------------------------------------------------------- scenes
def S_toon(t, dur=3.0, mode='morning', open_at=2.4, open_dur=.7, cut=1.35, card='c01.png', q='snowflake on pokemon card?', type_=(.2, 1.4), q_at=1.5,
           foot=('', '')):
    if mode == 'morning':
        if t < cut + .25:   # outside: push towards the lit window
            s, cx = surf(); town(cx, t); ext = to_np(s)
            z = 1 + 4.2 * eio(prog(t, .1, cut + .25)) ** 2.2; ext = zoom(ext, z, 540, 1230, W / 2, lerp(1230, 860, min(1, z / 3)))
        s, cx = surf(); room(cx, t, night=False, dawn=.8); table(cx)
        op = eio(prog(t, open_at, open_at + open_dur)); calendar(cx, t, 7, op, card_bgra(card, 86))
        dx, dy, dw, dh = door_rect(7)
        wk = prog(t, cut - .1, open_at - .55); kx = lerp(1300, 880, eo3(wk)); walking = 0 < wk < 1
        bob = abs(math.sin(t * 9.5)) * 14 * (1 - wk) if walking else 4 * math.sin(t * 3)
        reach = eio(prog(t, open_at - .45, open_at))
        rest = (kx - 60 + 16 * math.sin(t * 9.5) * walking, 1100 + 6 * math.cos(t * 9.5) * walking)
        hand = (lerp(rest[0], dx + dw * math.cos(op * math.pi * .55) - 6, reach), lerp(rest[1], dy + dh * .5, reach))
        kid(cx, kx, 930 - bob, 1.0, hand, blink=(open_at - .9 < t < open_at - .82), mouth='o' if op > .4 else 'smile')
        inn = to_np(s)
        zi = lerp(1.6, 1.38, eio(prog(t, cut, cut + .7))) + .05 * eio(prog(t, cut + .7, dur)); inn = zoom(inn, zi, 620, 1000, W / 2, 1080)
        if t < cut + .25: a = eio(prog(t, cut - .05, cut + .25)); c = ext * (1 - a) + inn * a
        else: c = inn
        dxc, dyc = W / 2 + (dx + dw / 2 - 620) * zi, 1080 + (dy + dh / 2 - 1000) * zi
        if op > .3: c = SW.sparkle(c, dxc, dyc, math.sin(math.pi * prog(t, open_at + .2, open_at + .8)) * .9, r=120)
    elif mode == 'gone':
        s, cx = surf(); room(cx, t, night=True); table(cx)
        x, y, w, h = CAL; cx.set_source_rgba(.6, .6, .62, .8); cx.set_line_width(5); cx.set_dash([18, 12]); rr(cx, x, y, w, h, 16); cx.stroke(); cx.set_dash([])
        text(cx, '2026', x + w / 2, y + h / 2, 64, (.55, .55, .58), .6)
        pat = (math.sin(t * 14) * .5 + .5) * prog(t, .15, .35) * (1 - prog(t, .75, .9))
        hand = (lerp(780, 690 + 18 * pat, eio(prog(t, 0, .35))), lerp(1100, 1010 + 14 * pat, eio(prog(t, 0, .35))))
        kid(cx, 850, 930, 1.0, hand, blink=(.85 < t < .95), mouth='flat')
        if t > .55:   # deadpan dots
            for k in range(3):
                if t > .55 + k * .12: cx.arc(850 - 30 + k * 30, 700, 8, 0, 2 * math.pi); fill(cx, (.9, .9, .92))
        c = zoom(to_np(s), 1.38 + .05 * eio(t / dur), 620, 1000, W / 2, 1080)
    else:   # google
        s, cx = surf(); room(cx, t, night=True); table(cx)
        # laptop: side view, screen faces the kid
        cx.move_to(250, 1205); cx.line_to(600, 1205); cx.line_to(620, 1215); cx.line_to(240, 1215); cx.close_path(); fill(cx, (.55, .55, .57))
        cx.move_to(260, 1205); cx.line_to(320, 900); cx.line_to(340, 905); cx.line_to(285, 1205); cx.close_path(); fill(cx, (.35, .35, .37))
        rg = cairo.RadialGradient(330, 1000, 20, 330, 1000, 560); rg.add_color_stop_rgba(0, .85, .9, 1., .28); rg.add_color_stop_rgba(1, .85, .9, 1., 0)
        cx.rectangle(0, 0, W, H); cx.set_source(rg); cx.fill()
        typing = t < type_[1] + .1
        tap = math.sin(t * 26) * 7 * typing
        lift = eo3(prog(t, type_[1] + .05, q_at))            # lifts the card up to look at it
        lean = 10 * math.sin(t * 1.7) + 18 * (1 - lift)      # leans in while typing
        look = -1 if lift < .5 else 1
        hand = (lerp(600, 840, lift) + tap * .4, lerp(1150 + tap, 1080, lift))
        kid(cx, 760 - lean * .6, 900 + lean * .3 + 3 * math.sin(t * 4), 1.05, hand, blink=(1.15 < t < 1.22),
            mouth='flat' if t < q_at else 'o', grown=True, look=look)
        # screen glow flickers with the typing
        rg = cairo.RadialGradient(330, 1000, 20, 330, 1000, 420); rg.add_color_stop_rgba(0, .85, .9, 1., .10 + .05 * abs(math.sin(t * 13)) * typing); rg.add_color_stop_rgba(1, .85, .9, 1., 0)
        cx.rectangle(0, 0, W, H); cx.set_source(rg); cx.fill()
        c = to_np(s)
        # real card: comes up from below the table into view, tilts toward him
        cb = rgba(card, 300); cyc = lerp(1420, 1000, lift) + 6 * math.sin(t * 2.4); ang = lerp(-12, 8, lift) + 2 * math.sin(t * 2)
        M = cv2.getRotationMatrix2D((cb.shape[1] / 2, cb.shape[0] / 2), ang, 1.); cr = cv2.warpAffine(cb, M, (cb.shape[1], cb.shape[0]))
        if lift > 0:
            c = put_rgba(c, cv2.GaussianBlur(np.dstack([np.zeros(cb.shape[:2] + (3,), np.float32), cb[..., 3:] * .6]), (0, 0), 10), 912, cyc + 12, lift)
            c = put_rgba(c, cr, 900, cyc, min(1., lift * 1.6))
        c = SW.sparkle(c, 900 + 64, cyc - 14, math.sin(math.pi * prog(t, q_at - .05, q_at + .55)), r=90)
        c = zoom(c, 1.22 + .12 * eio(t / dur), 620 + 40 * eio(prog(t, type_[1], dur)), 980, W / 2 + 10 * math.sin(t * .9), 1060)
        # the search bar
        s3, cx3 = surf(); cx3.set_source_rgba(0, 0, 0, 0); cx3.paint()
        ab = eo3(prog(t, 0, .25)); rr(cx3, 70, 400, W - 140, 116, 58); fill(cx3, (.97, .97, .97), ab)
        cx3.arc(150, 452, 20, 0, 2 * math.pi); cx3.set_source_rgba(.2, .2, .22, ab); cx3.set_line_width(5); cx3.stroke()
        cx3.move_to(164, 468); cx3.line_to(180, 484); cx3.stroke()
        n = int(len(q) * prog(t, *type_)); tx = q[:n] + ('|' if (t * 2.2) % 1 < .55 or n < len(q) else '')
        if tx: text(cx3, tx, 210, 458, 44, (.1, .1, .12), ab, 'l')
        a = eo3(prog(t, q_at, q_at + .25))
        if a > 0:
            bnc = abs(math.sin((t - q_at) * 7)) * 30 * (1 - prog(t, q_at, q_at + 1.0)); text(cx3, '?', 860, 640 - 30 * (1 - a) - bnc, int(150 + 40 * a), (.98, .98, .98), a)
        ov = to_np(s3); al = (ov.max(2, keepdims=True) > .03).astype(np.float32); al = cv2.GaussianBlur(al, (0, 0), .8)[..., None]
        c = c * (1 - al) + ov * al
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)


SC.update({'toon': S_toon})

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
