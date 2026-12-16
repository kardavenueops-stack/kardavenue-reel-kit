"""op16_worlds.py - immersive prerender scenes for Video 19 (OP-16 The Time of Battle), built on worlds.py (v3.9).

python3 op16_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]
Monochrome worlds, colour only from the cards. The engine adds captions, badges, logo and transitions.
"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, bw, over, screen, card3d, text_rgba, put_rgba,
                    ink_burst, bg_manga, bg_noir, bg_ink, bg_arena, bg_studio, shuchusen, vignette, grain, cache, footer, noise)


def label(c, txt, x, y, a, size=28, track=4):
    if a <= 0: return c
    tx = text_rgba(txt, size, track=track); sh = tx.copy(); sh[..., :3] = 0
    c = put_rgba(c, cv2.GaussianBlur(sh, (0, 0), 9), x, y + 4 + 20 * (1 - a), a)
    return put_rgba(c, tx, x, y + 20 * (1 - a), a)


def flash(c, x, y, f, rx=520, ry=760, k=.45):
    if f <= 0: return c
    return screen(c, np.dstack([np.exp(-(((gx - x) / rx) ** 2 + ((gy - y) / ry) ** 2)) * f * k] * 3))


# ---------------------------------------------------------------- 1. hook: the card turns out of the dark
def S_hook(t, dur=2.67, img='teach_l.png', foot=('MARSHALL.D.TEACH · OP16-080', 'BLACKBEARD PIRATES · THE TIME OF BATTLE'), speed=1.0, hit=None):
    """Blackbeard L stands edge-on in a black ink world; a light flash catches it and the camera orbits round to the
    front while pushing in (edge -> face), studio light sweeping the foil. Different from the reversed fly-over."""
    base = cache('hook_bg', lambda: bg_ink(2.0, (.3, .3, .3), seed=11) * .85)
    c = np.roll(base, int(-18 * t), 0)
    fl = cache('hook_sl', lambda: shuchusen(0, cy=860, n=120, seed=5))
    c = c * (1 - fl[..., None] * .55 * eo3(prog(t, .55, 1.2)))
    o = eo3(prog(t * speed, .1, 1.9))
    yaw = lerp(1.32, .10, o) - .06 * ease(prog(t, 1.55, dur))
    pitch = lerp(.16, .03, o); roll = lerp(-.10, -.02, o)
    h = lerp(720, 1080, o) + 50 * ease(prog(t, 1.55, dur))
    lit = lerp(.18, 1, eo3(prog(t, .35, .95)))
    im = rgba(img, int(h)).copy(); im[..., :3] *= lit
    c = flash(c, 540, 860, (1 - prog(t, .45, 1.1)) * (t >= .45), k=.5)
    c, _ = card3d(c, None, 540, 860, h, yaw, pitch, roll, img=im, thick=12, shadow=.75, reflect=860 + h / 2,
                  sweep=lerp(-.3, 1.35, prog(t, 1.05, 2.35)), glow=(.20, .20, .20) if t > .6 else None)
    if hit is not None:
        f = (1 - prog(t, hit, hit + .3)) * (t >= hit)
        if f > 0: c = flash(c, 540, 860, f, 600, 800, .6); c = np.roll(c, int(16 * f * math.sin(t * 90)), 1)
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 2. the biggest war: manga space, banner inks to colour
def S_war(t, dur=3.35, at=1.15, img='op16_banner_art.png', h0=900, foot=('THE PARAMOUNT WAR · MARINEFORD', 'PIRATES VS MARINES')):
    c = bg_manga(t, dur) * .9
    fl = cache('war_sl', lambda: shuchusen(0, cy=880, n=160, seed=9))
    c = c * (1 - fl[..., None] * .75)
    push = lerp(1.0, 1.10, ease(t / dur))
    h = int(h0 * push); im = rgba(img, h)
    p = eo3(prog(t, at, at + .55))
    yaw = lerp(.16, -.10, ease(t / dur)); bob = 10 * math.sin(t * 2.1)
    if p < 1:
        c, _ = card3d(c, None, 540 + 40 * math.sin(t * .8), 860 + bob, h, yaw, .04, -.02, img=bw(im, 1.3), thick=0, shadow=.6, alpha=1 - p ** 3)
    m = ink_burst(540, 860, prog(t, at - .05, at + .45), 41, r=620)
    if m is not None: c = c * (1 - m[..., None] * (1 - p) * .95)
    if p > 0:
        c, _ = card3d(c, None, 540 + 40 * math.sin(t * .8), 860 + bob, h, yaw, .04, -.02, img=im, thick=0, shadow=.6, alpha=p,
                      sweep=lerp(-.3, 1.3, prog(t, at + .2, at + 1.6)))
    shake = (1 - prog(t, at + .05, at + .4)) * (t >= at + .05)
    if shake > 0: c = np.roll(c, int(12 * shake * math.sin(t * 80)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- 3. the great escape: prison bars lift
def bars(t, lift, sway=0.):
    m = np.zeros((H, W), np.float32)
    off = -lift * H * 1.1
    for k in range(9):
        x = int(60 + k * 120 + sway)
        cv2.rectangle(m, (x - 16, int(off - 40)), (x + 16, int(H + off)), 1., -1)
    for y in (380, 1340):
        cv2.rectangle(m, (0, int(y + off - 18)), (W, int(y + off + 18)), 1., -1)
    hi = np.roll(m, -6, 1) - m
    return cv2.GaussianBlur(m, (0, 0), 2.2), np.clip(hi, 0, 1)


def S_escape(t, dur=6.93, tr_at=3.65, card2=None):
    """Noir prison: Buggy behind bars; the bars lift on 'kabur' and the card pushes forward; on the Treasure Rare line
    the (TR) card swings to the front with a light sweep and glow."""
    c = bg_noir(t) * .9
    pa = eo3(prog(t, 0, .7)); h = lerp(900, 960, ease(t / dur))
    two = card2 if card2 else 'buggy_l.png'
    sw = eo3(prog(t, tr_at - .15, tr_at + .55))
    yaw = lerp(.22, -.05, ease(prog(t, 0, tr_at))) if sw <= 0 else lerp(-.05, .0, sw) - .04 * ease(prog(t, tr_at + .55, dur))
    if card2 and sw > 0:
        c, _ = card3d(c, 'buggy_l.png', lerp(540, 170, sw), lerp(935, 960, sw), lerp(h, 660, sw), lerp(yaw, .35, sw), .04, -.03, alpha=lerp(1, .55, sw), thick=10, shadow=.6)
        c, _ = card3d(c, two, lerp(900, 560, sw), 935, lerp(660, 940, sw), lerp(-.35, -.03, sw), .04, .01, alpha=sw, thick=10, shadow=.7,
                      sweep=lerp(-.3, 1.35, prog(t, tr_at + .2, tr_at + 1.5)), glow=(.26, .26, .26))
    else:
        g = (.26, .26, .26) if sw > 0 else None
        c, _ = card3d(c, 'buggy_l.png', 540, 935, h * lerp(.92, 1, pa), yaw, .04, -.02, alpha=pa, thick=10, shadow=.7,
                      sweep=lerp(-.3, 1.35, prog(t, tr_at + .1, tr_at + 1.4)) if sw > 0 else None, glow=g)
    lift = ease(prog(t, .55, 1.45))
    if lift < 1:
        m, hi = bars(t, lift, 6 * math.sin(t * 1.3))
        c = c * (1 - m[..., None] * .92) + np.dstack([hi] * 3) * .18
    c = flash(c, 540, 935, (1 - prog(t, tr_at, tr_at + .4)) * (t >= tr_at), k=.35)
    c = grain(vignette(c, .6), t)
    return footer(c, 'PRISONER OF IMPEL DOWN · OP16-042', 'TREASURE RARE · JAPAN\'S FIRST')


# ---------------------------------------------------------------- 4. fire vs magma: split screen
def S_split(t, dur=3.52, hit=None):
    GAP = 10; HW = (W - GAP) // 2
    out = np.full((H, W, 3), .02, np.float32)
    p = t / dur; sw = math.sin((p - .5) * math.pi)
    halves = [dict(img='ace_l.png', h=2800, fx=.47, fy=.30, x0=0, dir=1, hold=True, pan0=160), dict(img='sakazuki_manga.png', h=2800, fx=.50, fy=.29, x0=HW + GAP, dir=-1, hold=True, pan0=-160)]
    for k, hv in enumerate(halves):
        c = np.full((H, W, 3), .03, np.float32)
        im = rgba(hv['img'], hv['h']); hh, ww = im.shape[:2]
        if hv.get('hold'):   # continuous glide from the outer side to the face, mirrored, same speed both halves
            st = 1 - (.7 * p + .3 * ease(p)); pan = 170 * st * hv['dir'] * -1; yaw_ = .12 * st * hv['dir'] * -1
        else: pan = 110 * sw * hv['dir']; yaw_ = .10 * sw * hv['dir']
        cx = hv['x0'] + HW / 2 - (hv['fx'] - .5) * ww + pan; cy = H * .47 - (hv['fy'] - .5) * hh
        c, _ = card3d(c, None, cx, cy, hh, yaw_, .03, 0, img=im, thick=0, shadow=0, sweep=lerp(-.2, 1.2, p))
        a = eo3(prog(t, 0, .45))
        xs, xe = hv['x0'], hv['x0'] + HW
        sl = int((1 - a) * HW * hv['dir'] * -1)
        seg = c[:, xs:xe]
        if sl: seg = np.roll(seg, sl, 1); seg[:, :max(0, sl)] = .02; seg[:, HW + min(0, sl):] = .02
        out[:, xs:xe] = seg
    out = vignette(out, .5)
    v = eo3(prog(t, .35, .6))
    out = label(out, 'VS', W / 2, 860, v, size=64, track=2)
    out = out * (1 - .92 * np.clip((gy - 1620) / 140, 0, 1))[..., None]   # fade the card text out of the credit band
    out = label(out, 'FIRE', HW / 2, 1420, eo3(prog(t, .5, .85)))
    out = label(out, 'MAGMA', HW + GAP + HW / 2, 1420, eo3(prog(t, .6, .95)))
    if hit is not None: out = mhit(out, t, hit)
    out = grain(out, t, .014)
    return footer(out, 'ACE VS AKAINU', 'MARINEFORD · CHAPTER 574')


# ---------------------------------------------------------------- 5. last stand: numbers, then he stands alone
def S_stand(t, dur=5.64, die=2.72):
    c = bg_arena(t) * .8
    h = lerp(930, 1010, ease(t / dur)); yaw = .10 * math.sin(t * .5)
    c, q = card3d(c, 'newgate.png', 540, 935, h, yaw, .04, 0, t=t, thick=12, shadow=.7, reflect=935 + h / 2, sweep=lerp(-.3, 1.3, prog(t, die + .3, die + 2.0)))
    for txt, sub, y, t0 in [('267', 'SWORD WOUNDS', 620, .15), ('152', 'BULLETS', 910, .75), ('46', 'CANNONBALLS', 1200, 1.35)]:
        a = eo3(prog(t, t0, t0 + .35)) * (1 - eo3(prog(t, die - .2, die + .25)))
        if a <= 0: continue
        sh = 1 - prog(t, t0, t0 + .25)
        c = c * (1 - .35 * a)
        c = label(c, txt, 540 + 8 * sh * math.sin(t * 70), y, a, size=170, track=6)
        c = label(c, sub, 540, y + 112, a, size=30, track=6)
    s = eo3(prog(t, die, die + .9))
    if s > 0:
        spot = np.exp(-(((gx - 540) / lerp(900, 430, s)) ** 2 + ((gy - 935) / lerp(1300, 700, s)) ** 2))
        c = c * (1 - s * .75 * (1 - spot[..., None]))
    c = grain(vignette(c, .6), t)
    return footer(c, 'EDWARD.NEWGATE · OP16-003', "WHITEBEARD'S LAST STAND · CHAPTER 576")


# ---------------------------------------------------------------- 6. legacy: the OP-02 pack inks into the OP-16 box
def S_legacy(t, dur=3.89, at=1.75):
    c = bg_studio(t)
    p = eo3(prog(t, at, at + .5)); yaw = lerp(.22, -.12, ease(t / dur)); bob = 8 * math.sin(t * 1.8)
    a0 = eo3(prog(t, 0, .45))
    if p < 1:
        im = rgba('op02_pack_jp.png', 900)
        im = bw(im, 1.2) if t > at - .6 else im
        c, _ = card3d(c, None, 540, 920 + bob, 900, yaw, .04, 0, img=im, thick=4, shadow=.6, reflect=920 + 450, alpha=a0 * (1 - p ** 3))
    m = ink_burst(540, 920, prog(t, at - .05, at + .45), 52, r=540)
    if m is not None: c = c * (1 - m[..., None] * (1 - p) * .95)
    if p > 0:
        c, _ = card3d(c, 'op16_box_jp.png', 540, 920 + bob, 880, yaw, .04, 0, thick=14, shadow=.6, reflect=920 + 440, alpha=p,
                      sweep=lerp(-.3, 1.3, prog(t, at + .2, at + 1.4)))
    c = label(c, 'OP-02 · 2022', 540, 1440, eo3(prog(t, .3, .6)) * (1 - p))
    c = label(c, 'OP-16 · 2026', 540, 1440, p)
    c = grain(vignette(c, .5), t)
    return footer(c, 'THE PARAMOUNT WAR, AGAIN', 'ONE PIECE CARD GAME · OP-02 → OP-16')


# ---------------------------------------------------------------- 7. payoff: three Manga Rares on a turning ring, then a fan
def S_payoff(t, dur=5.16, at=(.2, .7, 1.2), fan=1.8, cards=('jp_kuzan_manga.png', 'jp_sakazuki_manga.png', 'jp_borsalino_manga.png'), sub='KUZAN · SAKAZUKI · BORSALINO · MANGA RARE'):
    c = bg_studio(t)
    keys = [(0, .7)]
    for i, a in enumerate(at): keys += [(a, -i * 2 * math.pi / 3 + .04), (a + .55, -i * 2 * math.pi / 3 - .04)]
    def ring(t):
        if t <= keys[0][0]: return keys[0][1]
        for (ta, va), (tb, vb) in zip(keys, keys[1:]):
            if t <= tb: return lerp(va, vb, ease(prog(t, ta, tb)))
        return keys[-1][1] - .06 * (t - keys[-1][0])
    base = ring(t); opn = ease(prog(t, fan, fan + .8)); intro = eo3(prog(t, 0, .6))
    items = []
    for i in range(3):
        th = base + i * 2 * math.pi / 3; z = math.cos(th)
        rx, ry = 540 + 330 * math.sin(th), 880 - 80 * (1 - z) / 2
        rh = lerp(420, 900, ((z + 1) / 2) ** 1.6) * lerp(.85, 1, intro); ryaw = -.7 * math.sin(th)
        ax = [250, 540, 830][i] + 14 * math.sin(t * .7); ay = [900, 860, 900][i] + 10 * math.sin(t * 1.5 + i)
        ah = [600, 680, 600][i]; ayaw = [.30, 0, -.30][i] + .05 * math.sin(t * 1.1 + i)
        x, y, h, yaw = lerp(rx, ax, opn), lerp(ry, ay, opn), lerp(rh, ah, opn), lerp(ryaw, ayaw, opn)
        items.append((lerp(z, [0, .6, .1][i], opn), i, x, y, h, yaw))
    for depth, i, x, y, h, yaw in sorted(items):
        fade = lerp(.45, 1, (depth + 1) / 2)
        im = rgba(cards[i], int(h)).copy(); im[..., :3] *= lerp(fade, 1, opn)
        c, _ = card3d(c, None, x, y, h, yaw, .06, 0, img=im, thick=10, shadow=.5, alpha=intro,
                      sweep=lerp(-.3, 1.4, prog(t, fan + .9, fan + 1.9)) if opn >= 1 else None, glow=(.22, .22, .22) if depth > .8 else None)
    c = grain(vignette(c, .45), t, .012)
    return footer(c, 'IN STOCK AT KARD AVENUE', sub)



# ---------------------------------------------------------------- 8. betrayal: split screen, top / bottom
def S_splitv(t, dur=3.42, imgs=('teach_l.png', 'ace_l.png'), names=('BLACKBEARD', 'ACE'), mid='TRADED FOR A WARLORD SEAT', mid_at=1.6, foot=('BANARO ISLAND', 'BLACKBEARD BEATS ACE')):
    """Top panel = Blackbeard close-up panning left->right, bottom panel = Ace panning right->left; panels slide in
    from opposite sides, a thin seam with the label between them."""
    out = np.full((H, W, 3), .02, np.float32)
    P = [(250, 930, imgs[0], .44, .21, 1), (990, 1500, imgs[1], .50, .20, -1)]
    p = t / dur; sw = math.sin((p - .5) * math.pi)
    for k, (y0, y1, img, fx, fy, dr) in enumerate(P):
        ph = y1 - y0; c = np.full((H, W, 3), .03, np.float32)
        im = rgba(img, 2300); hh, ww = im.shape[:2]
        cx = W / 2 - (fx - .5) * ww + 120 * sw * dr; cy = (y0 + y1) / 2 - (fy - .5) * hh + 30 * sw
        c, _ = card3d(c, None, cx, cy, hh, .05 * sw * dr, .06 * sw * dr, 0, img=im, thick=0, shadow=0, sweep=lerp(-.2, 1.2, p))
        a = eo3(prog(t, k * .14, .5 + k * .14)); sl = int((1 - a) * W * dr)
        seg = c[y0:y1].copy()
        if sl: seg = np.roll(seg, sl, 1); seg[:, :max(0, sl)] = .02; seg[:, W + min(0, sl):] = .02
        seg = vignette_band(seg)
        out[y0:y1] = seg
        out = label(out, names[k], 540, [y1 - 40, y0 + 40][k], eo3(prog(t, .5 + k * .1, .85 + k * .1)), size=30)
    if mid: out = label(out, mid, 540, 960, eo3(prog(t, mid_at, mid_at + .35)), size=26, track=5)
    out = grain(vignette(out, .45), t, .014)
    return footer(out, foot[0], foot[1])


def vignette_band(seg):
    h = seg.shape[0]; y = np.linspace(-1, 1, h)[:, None, None]
    return seg * (1 - .45 * np.abs(y) ** 3)


# ---------------------------------------------------------------- 9. arcade card battle (Akainu vs Aokiji)
def bolt(m, p0, p1, seed, w=3, jag=40, n=14):
    rng = np.random.default_rng(seed); pts = [p0]
    for i in range(1, n):
        f = i / n; x = lerp(p0[0], p1[0], f) + rng.uniform(-jag, jag); y = lerp(p0[1], p1[1], f) + rng.uniform(-jag, jag); pts.append((x, y))
    pts.append(p1)
    cv2.polylines(m, [np.array(pts, np.int32)], False, 1., w, cv2.LINE_AA)
    return m


def S_battle(t, dur=6.27, win=4.27, q=4.87):
    """Arcade card-battle intro: both cards slam into scanner slots and a beam reads them, a diagonal lightning split
    shows each fighter, then the cards charge and clash again and again while a DAY counter climbs to 10; on 'Akainu
    menang' Akainu rises in a white burst while Aokiji's card cracks and drops away."""
    c = np.full((H, W, 3), .025, np.float32)
    hz = cache('bt_hz', lambda: noise(H, W, 200, 31, 3))
    c = c + (hz[..., None] * .05)
    A, B = 'sakazuki_manga.png', 'kuzan_manga.png'
    shake = 0
    # phase 1: slam + scan (0 - .9)
    s1 = eo3(prog(t, 0, .28)); s2 = eo3(prog(t, .14, .42))
    split = eo3(prog(t, .85, 1.2))          # diagonal split screen
    fight = prog(t, 1.45, win - .15)        # clash loop
    if t < 1.45:
        if split < 1:
            for k, (img, x0, y0, x1, y1, s, tsc) in enumerate([(A, -500, 300, 320, 880, s1, .3), (B, 1580, 1500, 760, 880, s2, .45)]):
                x, y = lerp(x0, x1, s), lerp(y0, y1, s); h = lerp(880, 640, s)
                c, fr = card3d(c, img, x, y, h, [.25, -.25][k], .05, [-.08, .08][k], thick=10, shadow=.6, alpha=(1 - split) * min(1, s * 3))
                b = prog(t, tsc, tsc + .4)                    # scanner beam crossing the card
                if 0 < b < 1:
                    yy = y - h / 2 + h * b
                    beam = np.exp(-((gy - yy) / 10) ** 2) * (np.abs(gx - x) < h * .38)
                    c = screen(c, np.dstack([beam * .9] * 3)); c = screen(c, np.dstack([cv2.GaussianBlur(beam, (0, 0), 18) * .6] * 3))
            if s1 > .95 and t < .4: shake = 10 * (1 - prog(t, .28, .4))
        if split > 0:   # diagonal halves: Akainu upper-left, Aokiji lower-right
            d = (gx - 540) * .55 + (gy - 880)
            side = np.clip(d / 6 + .5, 0, 1)[..., None]
            ca = np.full((H, W, 3), .03, np.float32); cb = ca.copy()
            ca, _ = card3d(ca, A, lerp(330, 400, prog(t, .85, 1.6)), 1040, 2000, .06, .02, 0, thick=0, shadow=0)
            cb, _ = card3d(cb, B, lerp(800, 700, prog(t, .85, 1.6)), 1640, 2000, -.06, .02, 0, thick=0, shadow=0)
            mix = ca * (1 - side) + cb * side
            c = c * (1 - split) + mix * split
            m = bolt(np.zeros((H, W), np.float32), (-60, 880 + 540 * .55 + 60), (1140, 880 - 600 * .55), int(t * 20) % 5 + 3, w=4, jag=26)
            c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 1.2) + cv2.GaussianBlur(m, (0, 0), 14) * .8] * 3), split)
            c = label(c, 'AKAINU', 270, 300, eo3(prog(t, 1.0, 1.25)), size=46, track=4)
            c = label(c, 'AOKIJI', 810, 1450, eo3(prog(t, 1.1, 1.35)), size=46, track=4)
    else:
        # phase 2: clash loop, 5 hits; DAY counter 1 -> 10
        hits = [1.75, 2.25, 2.7, 3.15, 3.6]
        def gap(tt):
            g = 1.0
            for hh in hits: g = min(g, abs(tt - hh) / .25)
            return g
        g = gap(t)
        dx = lerp(30, 250, ease(g))
        out_ = eo3(prog(t, win - .1, win + .45))
        ya, yb = 880 - 40 * out_, 880 + 160 * eo3(prog(t, win, win + .7))
        rollb = .45 * eo3(prog(t, win, win + .7))
        ha = lerp(760, 980, out_); hb = lerp(760, 680, out_)
        c, _ = card3d(c, B, 540 + dx + 60 * out_, yb, hb, -.35 + .2 * out_, .06, .05 + rollb, thick=10, shadow=.6, alpha=1 - .55 * out_)
        if out_ > 0:   # cracks + frost-grey drain on the loser
            cr = np.zeros((H, W), np.float32)
            for k in range(6): cr = bolt(cr, (540 + dx + 60 * out_, yb), (540 + dx + 60 * out_ + math.cos(k * 1.1) * 330, yb + math.sin(k * 1.1) * 440), 90 + k, w=2, jag=30, n=8)
            c = screen(c, np.dstack([cr] * 3), .8 * out_)
        c, _ = card3d(c, A, 540 - dx * (1 - out_), ya, ha, .35 * (1 - out_), .06, -.05 * (1 - out_), thick=10, shadow=.6,
                      sweep=lerp(-.3, 1.3, prog(t, win, win + 1.0)) if out_ > 0 else None, glow=(.35, .35, .35) if out_ > .3 else None)
        for hh in hits:
            f = (1 - prog(t, hh, hh + .22)) * (t >= hh)
            if f > 0:
                c = flash(c, 540, 880, f, 260, 320, .9)
                ring = np.exp(-((np.hypot(gx - 540, gy - 880) - 900 * prog(t, hh, hh + .35)) / 18) ** 2) * f
                c = screen(c, np.dstack([ring] * 3), .7)
                shake = max(shake, 16 * f)
        day = 1 + int(9 * min(1, prog(t, 1.6, win - .3)))
        dv = eo3(prog(t, 1.5, 1.8)) * (1 - eo3(prog(t, win - .1, win + .2)))
        c = label(c, f'DAY {day}', 540, 420, dv, size=72, track=6)
        f = (1 - prog(t, win, win + .5)) * (t >= win)
        if f > 0: c = flash(c, 540, 860, f, 700, 1000, .8)
        c = label(c, 'FLEET ADMIRAL', 540, 1430, eo3(prog(t, win + .2, win + .55)), size=34, track=6)
    if shake: c = np.roll(c, int(shake * math.sin(t * 90)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, 'AKAINU VS AOKIJI · PUNK HAZARD', 'THE FLEET ADMIRAL SEAT')


SCENES = {'hook': S_hook, 'war': S_war, 'escape': S_escape, 'split': S_split, 'stand': S_stand, 'legacy': S_legacy, 'payoff': S_payoff, 'splitv': S_splitv, 'battle': S_battle}


# ---------------------------------------------------------------- anime clip panel (Reel 1)
def S_clip(t, dur=5.2, src='c1', push=(1.0, 1.05), credit=('ONE PIECE · MARINEFORD ARC', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION')):
    """A 16:9 anime clip shown whole (its burned-in subtitle stays readable) over a blurred, darkened copy of itself."""
    fs = cache('clipfiles_' + src, lambda: sorted(os.listdir(f'clipfr/{src}')))
    i = min(len(fs) - 1, int(t * FPS))
    fr = cv2.cvtColor(cv2.imread(f'clipfr/{src}/{fs[i]}'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    fh, fw = fr.shape[:2]
    sc = H / fh; bg = cv2.resize(fr, (int(fw * sc), H)); x0 = (bg.shape[1] - W) // 2; bg = bg[:, x0:x0 + W]
    bg = cv2.GaussianBlur(bg, (0, 0), 28) * .32
    k = lerp(push[0], push[1], ease(t / dur)); w2 = int(W * k); h2 = int(fh * w2 / fw)
    fg = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_LANCZOS4)
    c = bg.copy(); y0 = int(900 - h2 / 2); xa = (w2 - W) // 2
    c[y0:y0 + h2] = fg[:, xa:xa + W]
    edge = np.clip(1 - np.abs(gy - 900) / (h2 / 2), 0, 1)
    c = c * (1 - .0 * edge[..., None])
    c = vignette(c, .45)
    return footer(c, credit[0], credit[1])

SCENES.update({'clip': S_clip})


def S_duel(t, dur=6.4, a='jp_ace_l.png', b='jp_sakazuki_manga.png', names=('ACE', 'AKAINU'), vs_at=.5):
    """Two big cards on a studio floor turned toward each other, sliding in from the sides; VS between; light sweeps."""
    c = bg_studio(t)
    ia = eo3(prog(t, 0, .6)); ib = eo3(prog(t, .1, .7)); dr = 14 * math.sin(t * .9)
    c, _ = card3d(c, a, lerp(-300, 285, ia) + dr, 880, 780, .42 - .06 * ease(t / dur), .04, -.02, thick=12, shadow=.75, reflect=880 + 390,
                  sweep=lerp(-.3, 1.3, prog(t, 1.2, 2.6)), glow=(.30, .18, .10))
    c, _ = card3d(c, b, lerp(1380, 795, ib) - dr, 880, 780, -.42 + .06 * ease(t / dur), .04, .02, thick=12, shadow=.75, reflect=880 + 390,
                  sweep=lerp(-.3, 1.3, prog(t, 1.4, 2.8)), glow=(.22, .14, .22))
    v = eo3(prog(t, vs_at, vs_at + .3))
    c = flash(c, 540, 880, (1 - prog(t, vs_at, vs_at + .35)) * (t >= vs_at), 260, 320, .7)
    c = label(c, 'VS', 540, 880, v, size=72, track=2)
    c = label(c, names[0], 300, 1390, eo3(prog(t, .6, .9)), size=30)
    c = label(c, names[1], 780, 1390, eo3(prog(t, .7, 1.0)), size=30)
    c = grain(vignette(c, .5), t, .012)
    return footer(c, 'OP16-001 · OP16-065', 'JAPANESE PRINTS · THE TIME OF BATTLE')

SCENES.update({'duel': S_duel})


def S_clipfull(t, dur=2.0, src='k1', off=0.0, push=(1.0, 1.05), pan=0.0, rate=1.0, impact=(), lines=False, fh0=1150, fx=.5, hit=None, subs=True):
    """Anime insert, almost full screen: the 16:9 frame scaled to ~1150px tall (fh0, light crop; fx picks the horizontal focus) (sides cropped), slow push,
    black gradients over the top and bottom edges (also hides the burned-in subtitles)."""
    fs = cache('clip2_' + src, lambda: sorted(os.listdir(f'clip2fr/{src}')))
    i = min(len(fs) - 1, int((off + t * rate) * FPS))
    fr = cv2.cvtColor(cv2.imread(f'clip2fr/{src}/{fs[i]}'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    fh, fw = fr.shape[:2]
    k = lerp(push[0], push[1], ease(t / dur)); h2 = int(fh0 * k); w2 = int(fw * h2 / fh)
    fg = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_CUBIC)
    fg = cv2.addWeighted(fg, 1.5, cv2.GaussianBlur(fg, (0, 0), 2.2), -.5, 0)
    c = np.zeros((H, W, 3), np.float32)
    x0 = int(np.clip((w2 - W) * fx + pan * (w2 - W) / 2 * (ease(t / dur) - .5) * 2, 0, w2 - W)); y0 = int(900 - h2 / 2)
    ys, ye = max(0, y0), min(H, y0 + h2)
    c[ys:ye] = fg[ys - y0:ye - y0, x0:x0 + W]
    top = np.clip((900 - h2 / 2 + 230 - gy) / 230, 0, 1); yb = y0 + h2 * (.81 if subs else .985); bot = np.clip((gy - (yb - 170)) / 170, 0, 1)
    c = c * (1 - np.maximum(top, bot) ** 1.3)[..., None]
    sh = 0
    for hit in impact:
        f = (1 - prog(t, hit, hit + .28)) * (t >= hit)
        if f > 0:
            c = flash(c, 540, 900, f, 700, 900, .75); sh = max(sh, 22 * f)
            if lines:
                fl = cache('cf_sl', lambda: shuchusen(0, cy=900, n=150, seed=3)); c = c * (1 - fl[..., None] * .8 * f)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1); c = np.roll(c, int(sh * .5 * math.cos(t * 70)), 0)
    if hit is not None: c = mhit(c, t, hit)
    c = grain(vignette(c, .35), t, .012)
    return footer(c, 'ONE PIECE · MARINEFORD ARC', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION')

SCENES.update({'clipfull': S_clipfull})


def S_cardhit(t, dur=2.0, img='ace_l.png', bg='noir', h=(980, 1160), yaw=(.30, -.06), y=900, impact=(), lines_at=None, glow=(.25, .2, .14), foot=('', ''), drop=False):
    """Card shot for the fast cut: card3d in a monochrome world, quick push + yaw swing, impact flashes with shake and
    optional focus lines; drop=True slams the card in from above."""
    if bg == 'noir': c = bg_noir(t) * .85
    elif bg == 'arena': c = bg_arena(t) * .8
    elif bg == 'ink':
        base = cache('ch_ink', lambda: bg_ink(2.0, (.3, .3, .3), seed=23) * .8); c = np.roll(base, int(-30 * t), 0)
    else: c = bg_studio(t)
    if lines_at is not None:
        fl = cache('ch_sl', lambda: shuchusen(0, cy=y, n=150, seed=8)); c = c * (1 - fl[..., None] * .7 * eo3(prog(t, lines_at, lines_at + .2)))
    p = ease(t / dur); e = eo3(prog(t, 0, .35))
    hh = lerp(h[0], h[1], p) * lerp(1.18, 1, e); yy = y - (1 - eo3(prog(t, 0, .28))) * 900 if drop else y
    c, _ = card3d(c, img, 540, yy, hh, lerp(yaw[0], yaw[1], eo3(prog(t, 0, dur * .8))), .04, 0, thick=12, shadow=.75, reflect=yy + hh / 2,
                  sweep=lerp(-.3, 1.35, prog(t, .25, min(dur, 1.6))), glow=glow)
    sh = 0
    for hit in impact:
        f = (1 - prog(t, hit, hit + .25)) * (t >= hit)
        if f > 0: c = flash(c, 540, y, f, 520, 700, .55); sh = max(sh, 18 * f)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])

SCENES.update({'cardhit': S_cardhit})


def mhit(c, t, at, k=1.0):
    """Manga impact frames: 2 frames of inverted high-contrast b/w, 2 frames of white, then a decaying shake."""
    d = t - at
    if 0 <= d < 2 / FPS:
        l = c.mean(2, keepdims=True); return np.repeat((l < .45).astype(np.float32) * .95 + .02, 3, 2)
    if 2 / FPS <= d < 4 / FPS: return c * .2 + .8
    if 4 / FPS <= d < .45:
        a = (1 - (d - 4 / FPS) / .4) * 22 * k
        return np.roll(np.roll(c, int(a * math.sin(d * 95)), 1), int(a * .5 * math.cos(d * 80)), 0)
    return c


def S_cardw(t, dur=3.0, img='ace_l.png', world='noir', h=(1000, 1180), yaw=(.28, -.06), pitch=(.05, .02), x=(560, 540), y=(880, 880),
            lines=False, punch=None, hit=None, sweep=(.6, 1.8), foot=('', ''), glow=None, card=True, dim=1.0):
    """Generic v3.9 card shot: a 3D card in a monochrome world, continuous camera move, optional focus lines,
    punch-in, manga impact frames and light sweep."""
    p = ease(t / dur)
    if world == 'noir': c = bg_noir(t) * .9
    elif world == 'arena': c = bg_arena(t) * .85
    elif world == 'studio': c = bg_studio(t)
    else: c = cache('cw_ink', lambda: bg_ink(2.0, (.3, .3, .3), seed=23) * .8); c = np.roll(c, int(-20 * t), 0)
    if lines:
        fl = cache('cw_sl', lambda: shuchusen(0, cy=880, n=150, seed=13)); c = c * (1 - fl[..., None] * .6)
    hh = lerp(h[0], h[1], p)
    if punch is not None: hh *= 1 + .10 * eo3(prog(t, punch, punch + .25))
    im = rgba(img, int(hh)).copy(); im[..., :3] *= dim
    c, _ = card3d(c, None, lerp(x[0], x[1], p), lerp(y[0], y[1], p), hh, lerp(yaw[0], yaw[1], p), lerp(pitch[0], pitch[1], p), 0,
                  img=im, thick=12 if card else 0, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, sweep[0], sweep[1])), glow=glow)
    if hit is not None: c = mhit(c, t, hit)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


def S_inkcard(t, dur=2.1, img='jp_ace_l.png', at=.35):
    """From white: the card appears in b/w, then an ink burst floods it into colour."""
    c = bg_studio(t); p = eo3(prog(t, at, at + .45)); h = lerp(1000, 1080, ease(t / dur))
    im = rgba(img, int(h))
    c, _ = card3d(c, None, 540, 880, h, lerp(.25, -.05, ease(t / dur)), .04, 0, img=bw(im, 1.2), thick=12, shadow=.6, reflect=880 + h / 2, alpha=1 - p ** 3)
    m = ink_burst(540, 880, prog(t, at - .05, at + .4), 61, r=600)
    if m is not None: c = c * (1 - m[..., None] * (1 - p) * .95)
    if p > 0: c, _ = card3d(c, None, 540, 880, h, lerp(.25, -.05, ease(t / dur)), .04, 0, img=im, thick=12, shadow=.6, reflect=880 + h / 2, alpha=p, sweep=lerp(-.3, 1.3, prog(t, at + .3, at + 1.5)))
    w = 1 - eo3(prog(t, 0, .3))
    c = c * (1 - w) + w
    c = grain(vignette(c, .5), t)
    return footer(c, 'PORTGAS.D.ACE · OP16-001', 'JAPANESE PRINT · THE TIME OF BATTLE')


def S_rule(t, dur=5.8, split=3.95):
    """Ace's effect text in close-up: everything dims except the text box; on the second half the camera pushes
    to the 'with 8000 power or more, gains Rush' lines and only those stay lit."""
    c = np.full((H, W, 3), .02, np.float32)
    s2 = eo3(prog(t, split - .2, split + .4)); p = ease(t / dur)
    hh = lerp(1560, 1640, p) * lerp(1, 1.04, s2)
    fy = lerp(.69, .725, s2); fx = lerp(.48, .52, p)
    im = rgba('ace_l.png', int(hh)); ih, iw = im.shape[:2]
    cx = 540 + (.5 - fx) * iw; cy = 860 + (.5 - fy) * ih
    c, _ = card3d(c, None, cx, cy, ih, lerp(.06, -.04, p), .03, 0, img=im, thick=0, shadow=0)
    def band(y0f, y1f):
        y0 = cy - ih / 2 + y0f * ih; y1 = cy - ih / 2 + y1f * ih
        m = np.zeros((H, W), np.float32); cv2.rectangle(m, (20, int(y0)), (W - 20, int(y1)), 1., -1)
        return cv2.GaussianBlur(m, (0, 0), 14)
    lit = band(.62, .757) * (1 - s2) + band(.688, .757) * s2
    c = c * (.22 + .78 * lit[..., None])
    c = grain(vignette(c, .5), t, .012)
    return footer(c, 'PORTGAS.D.ACE · OP16-001', 'LEADER EFFECT · RUSH')

SCENES.update({'cardw': S_cardw, 'inkcard': S_inkcard, 'rule': S_rule})


def S_deal(t, dur=4.12, cards=('jp_sakazuki_manga.png', 'jp_ace_l.png', 'jp_sengoku_l.png', 'jp_kuzan_manga.png', 'jp_impel_down_tr.png', 'jp_borsalino_manga.png'),
           order=(1, 0, 2, 4, 3, 5), at0=.08, gap=.2, foot=('OP-16 · THE TIME OF BATTLE', 'JAPANESE PRINTS · KARD AVENUE')):
    """Cards dealt onto the table: each one spins in from off-screen and slams into a 3x2 grid (impact flash + shake
    on landing), then the camera eases in while a light sweep crosses the whole spread."""
    c = bg_arena(t) * .8
    fl = cache('dl_sl', lambda: shuchusen(0, cy=880, n=150, seed=21)); c = c * (1 - fl[..., None] * .45)
    k = lerp(1.0, 1.07, ease(prog(t, 1.4, dur)))
    hh = 430 * k; cw = hh * .716; gx_ = cw + 26 * k
    sh = 0; land = {}
    for n, i in enumerate(order): land[i] = at0 + n * gap
    for i in sorted(range(len(cards)), key=lambda i: land[i]):
        a = land[i]; p = eo3(prog(t, a - .22, a))
        if t < a - .22: continue
        col, row = i % 3, i // 3
        x = 540 + (col - 1) * gx_; y = 880 + (row - .5) * (hh + 40 * k)
        sx = [-1, 0, 1][col] * 700 + (0 if col != 1 else (-700 if row else 700))
        xx = lerp(x + sx, x, p); yy = lerp(y - 500, y, p)
        rot = lerp([-.6, .5][row], [-.03, .03][(i % 2)], p); yaw = lerp(.9, -.05 + .04 * col, p)
        c, _ = card3d(c, None, xx, yy, hh * lerp(1.25, 1, p), yaw, .04, rot, img=rgba(cards[i], int(hh * lerp(1.25, 1, p))), thick=8, shadow=.75,
                      sweep=lerp(-.3, 1.3, prog(t, 1.6 + col * .12, 2.8 + col * .12)))
        f = (1 - prog(t, a, a + .22)) * (t >= a)
        if f > 0: c = flash(c, x, y, f, 300, 400, .45); sh = max(sh, 12 * f)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])

SCENES.update({'deal': S_deal})

if __name__ == '__main__':
    name, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    args = sys.argv[3:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL','reel.json'))); s = [x for x in cfg['scenes'] if x.get('frames', '').endswith('w_' + name)][0]
    kw = dict(s.get('world', {})); dur = s['dur']; kw['dur'] = dur
    fn = lambda t: SCENES[s.get('world_fn', name)](t, **kw)
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(dur * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = fn(t)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
