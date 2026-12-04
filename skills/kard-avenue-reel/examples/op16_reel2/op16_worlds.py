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


def S_duel(t, dur=6.4, a='jp_ace_l.png', b='jp_sakazuki_manga.png', names=('ACE', 'AKAINU'), vs_at=.5, foot=('OP16-001 · OP16-065', 'JAPANESE PRINTS · THE TIME OF BATTLE')):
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
    return footer(c, foot[0], foot[1])

SCENES.update({'duel': S_duel})


def S_clipfull(t, dur=2.0, src='k1', off=0.0, push=(1.0, 1.05), pan=0.0, rate=1.0, impact=(), lines=False, fh0=1150, fx=.5, hit=None, subs=True, stamps=(), tag=None, subcut=.81, ybot=None, foot=('ONE PIECE · MARINEFORD ARC', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION')):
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
    x0 = int(np.clip((w2 - W) * fx + pan * (w2 - W) / 2 * (ease(t / dur) - .5) * 2, 0, w2 - W))
    y0 = int(max(110, ybot - (subcut if subs else 1.) * h2)) if ybot else int(900 - h2 / 2)
    ys, ye = max(0, y0), min(H, y0 + h2)
    c[ys:ye] = fg[ys - y0:ye - y0, x0:x0 + W]
    tg = .13 * h2; bg_ = .1 * h2
    top = np.clip((y0 + tg - gy) / (tg - .075 * h2), 0, 1); yb = y0 + h2 * (subcut if subs else .985); bot = np.clip((gy - (yb - bg_)) / bg_, 0, 1)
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
    for st in stamps: c = put_stamp(c, st[0], st[2] if len(st) > 2 else 540, st[3] if len(st) > 3 else 900, t, st[1], rot=-9, size=96, col=tuple(st[4]) if len(st) > 4 else RED, seed=3)
    if tag: c = label(c, tag[0], 540, 330, eo3(prog(t, tag[1], tag[1] + .3)), size=32)
    c = grain(vignette(c, .35), t, .012)
    return footer(c, foot[0], foot[1])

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


def S_inkcard(t, dur=2.1, img='jp_ace_l.png', at=.35, foot=('PORTGAS.D.ACE · OP16-001', 'JAPANESE PRINT · THE TIME OF BATTLE')):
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
    return footer(c, foot[0], foot[1])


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


# ================================================================ Reel 2 (Es Lawan Magma): office-story worlds
RED = (.86, .13, .12)

def stamp_img(text, size=70, col=RED, seed=1):
    """Rubber stamp, solid: a worn ink block in `col` with the tracked caps knocked out in white, plus an outer rule."""
    def mk():
        tx = text_rgba(text, size, track=6); a = tx[..., 3]
        ys, xs = np.where(a > .2); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        pad = int(size * .42); h, w = a.shape[0] + 2 * pad, a.shape[1] + 2 * pad
        bw_ = max(5, size // 12)
        blk = np.zeros((h, w), np.float32); cv2.rectangle(blk, (bw_ * 3, bw_ * 3), (w - bw_ * 3 - 1, h - bw_ * 3 - 1), 1., -1)
        rule = np.zeros((h, w), np.float32); cv2.rectangle(rule, (bw_, bw_), (w - bw_ - 1, h - bw_ - 1), 1., bw_)
        txt = np.zeros((h, w), np.float32); txt[pad:pad + a.shape[0], pad:pad + a.shape[1]] = a
        rng = np.random.default_rng(seed); n = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 1.6)
        wear = np.clip((n - .22) * 3.5, .55, 1)
        im = np.zeros((h, w, 4), np.float32)
        ink = np.clip(blk + rule, 0, 1) * wear
        im[..., :3] = np.array(col, np.float32) * (1 - txt[..., None]) + txt[..., None] * .98
        im[..., 3] = np.clip(ink, 0, 1) * .96
        return im
    return cache('stamp_' + text + str(size) + str(col), mk)


def put_stamp(c, text, x, y, t, at, rot=-12, size=70, col=RED, seed=1, overlay=0.):
    """Slam a stamp in at time `at`: drops from 2.2x scale to 1x in 0.12 s, ink spreads, then sits."""
    if t < at: return c
    p = eo3(prog(t, at, at + .12)); sc = lerp(2.2, 1., p)
    im = stamp_img(text, size, col, seed); h, w = im.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, sc); cs, sn = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * sn + w * cs) + 4, int(h * cs + w * sn) + 4; M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    r = cv2.warpAffine(im, M, (nw, nh), flags=cv2.INTER_LINEAR)
    sh = np.zeros_like(r); sh[..., 3] = cv2.GaussianBlur(r[..., 3], (0, 0), 10) * .9
    sh = cv2.copyMakeBorder(sh, 30, 30, 30, 30, cv2.BORDER_CONSTANT); sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 8)
    if overlay:   # see-through: no drop shadow, ink blended over the picture (overlay/multiply mix) so the clip shows through
        base = c.copy(); top = put_rgba(np.zeros_like(c), r, x, y, 1.); m = put_rgba(np.zeros((H, W, 3), np.float32), np.dstack([np.ones(r.shape[:2] + (3,), np.float32), r[..., 3:]]), x, y, 1.)[..., :1]
        ov = np.where(base < .5, 2 * base * top, 1 - 2 * (1 - base) * (1 - top))
        mixd = ov * .55 + top * .45
        return base * (1 - m * overlay * min(1., p * 1.4)) + mixd * m * overlay * min(1., p * 1.4)
    c = put_rgba(c, sh, x + 4, y + 8, min(1., p * 1.4) * .85)
    return put_rgba(c, r, x, y, min(1., p * 1.4))


def stage(kind, t):
    if kind == 'noir': return bg_noir(t) * .85
    if kind == 'arena': return bg_arena(t) * .8
    if kind == 'studio': return bg_studio(t)
    base = cache('r2_ink', lambda: bg_ink(2.0, (.3, .3, .3), seed=29) * .8); return np.roll(base, int(-24 * t), 0)


def S_vacant(t, dur=4.95, boss='jp_sengoku_l.png', a='kuzan_manga.png', b='sakazuki_manga.png', drop=2.05, vac=2.3, come=2.85, clash=3.45):
    """Hook: the boss's card sits in a spotlight, then falls away (retired); VACANT stamp; two coworkers' cards slide in
    from both sides and clash in the empty spot."""
    c = bg_noir(t) * .7
    cone = cache('r2_cone', lambda: np.clip(1 - np.abs(gx - 540) / (260 + (gy / H) * 420), 0, 1) ** 1.6 * np.clip(1 - gy / 1700, 0, 1))
    c = c * .55 + cone[..., None] * .22
    if t < drop + .9:
        f = prog(t, drop, drop + .7); y = 860 + 1500 * f ** 2.2; roll = .5 * f ** 1.5
        h = lerp(960, 1020, ease(min(t, drop) / drop)) * lerp(1.1, 1, eo3(prog(t, 0, .5)))
        c, _ = card3d(c, boss, 540, y, h, .18 - .14 * ease(min(t, drop) / drop), .04, roll, thick=12, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .3, 1.6)), glow=(.2, .2, .22))
    c = put_stamp(c, 'VACANT', 540, 860, t, vac, rot=-9, size=110, col=RED, seed=4) if t < come + .25 else c
    if t >= come:
        ia = eo3(prog(t, come, clash)); bounce = 30 * math.sin(prog(t, clash, clash + .5) * math.pi) * (t >= clash)
        c, _ = card3d(c, a, lerp(-420, 330, ia) - bounce, 900, 820, .40, .04, -.03, thick=12, shadow=.75, glow=(.16, .22, .3))
        c, _ = card3d(c, b, lerp(1500, 750, ia) + bounce, 900, 820, -.40, .04, .03, thick=12, shadow=.75, glow=(.3, .14, .12))
        c = flash(c, 540, 900, (1 - prog(t, clash, clash + .3)) * (t >= clash), 300, 600, .8)
        if t >= clash:
            fl = cache('r2_sl', lambda: shuchusen(0, cy=900, n=150, seed=17)); c = c * (1 - fl[..., None] * .55)
        c = mhit(c, t, clash)
    c = grain(vignette(c, .6), t)
    return footer(c, 'MARINE HQ · FLEET ADMIRAL SEAT', 'AFTER THE MARINEFORD WAR')


def S_stampcard(t, dur=3.0, img='kuzan_manga.png', world='noir', h=(1020, 1150), yaw=(.28, -.06), x=(540, 540), y=880,
                stamps=(), hits=(), lines=False, drain=None, frost=False, glow=(.2, .2, .22), foot=('', ''), drop=False, labels=()):
    """Candidate file: a 3D card in a mono world with rubber stamps slammed on it (CANDIDATE #1, HIRED, RESIGNED...);
    optional drain to b/w with frost creeping in (the loser)."""
    c = stage(world, t)
    if lines:
        fl = cache('r2_sl2', lambda: shuchusen(0, cy=y, n=150, seed=31)); c = c * (1 - fl[..., None] * .6)
    p = ease(t / dur); e = eo3(prog(t, 0, .35))
    hh = lerp(h[0], h[1], p) * lerp(1.15, 1, e); yy = y - (1 - eo3(prog(t, 0, .28))) * 900 if drop else y
    im = rgba(img, int(hh)).copy()
    if drain is not None:
        d = ease(prog(t, drain, drain + 1.0)); g = im[..., :3].mean(2, keepdims=True)
        im[..., :3] = im[..., :3] * (1 - d) + (g * .8) * d
        if frost:
            fh, fw = im.shape[:2]
            fm = cache(f'r2_frost{fh}', lambda: cv2.GaussianBlur(np.random.default_rng(5).random((fh, fw)).astype(np.float32), (0, 0), 6))
            def _edge():
                yy_, xx_ = np.mgrid[0:fh, 0:fw].astype(np.float32)
                d_ = np.minimum(np.minimum(xx_, fw - xx_) / fw, np.minimum(yy_, fh - yy_) / fh)
                return np.clip(1 - d_ * 5, 0, 1)
            edge = cache(f'r2_edge{fh}', _edge)
            fr = np.clip((fm * .6 + edge * .8) - (1 - d) * 1.1, 0, 1)[..., None]
            im[..., :3] = im[..., :3] * (1 - fr * .7) + np.array([.82, .9, 1.0], np.float32) * fr * .7
    c, _ = card3d(c, None, lerp(x[0], x[1], p), yy, hh, lerp(yaw[0], yaw[1], eo3(prog(t, 0, dur * .8))), .04, 0, img=im, thick=12, shadow=.75,
                  reflect=yy + hh / 2, sweep=lerp(-.3, 1.35, prog(t, .25, min(dur, 1.6))), glow=glow)
    sh = 0
    for st in stamps:
        txt, at = st[0], st[1]; sx, sy = (st[2], st[3]) if len(st) > 3 else (610, 1150); rot = st[4] if len(st) > 4 else -12
        col = tuple(st[5]) if len(st) > 5 else RED; sz = st[6] if len(st) > 6 else 80
        c = put_stamp(c, txt, sx, sy, t, at, rot=rot, size=sz, col=col, seed=len(txt))
        f = (1 - prog(t, at + .1, at + .3)) * (t >= at + .1); sh = max(sh, 10 * f)
    for hit in hits:
        f = (1 - prog(t, hit, hit + .25)) * (t >= hit)
        if f > 0: c = flash(c, 540, y, f, 520, 700, .55); sh = max(sh, 18 * f)
    for txt, at, ly in labels: c = label(c, txt, 540, ly, eo3(prog(t, at, at + .3)), size=34)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


def S_days(t, dur=2.0, a='kuzan_manga.png', b='sakazuki_manga.png', n=10, t0=.08):
    """'No breaks, no days off': DAY counter slams 1→10 while the two cards trade blows (alternate jolts + flashes)."""
    c = bg_arena(t) * .7
    fl = cache('r2_sl3', lambda: shuchusen(0, cy=1000, n=150, seed=7)); c = c * (1 - fl[..., None] * .45)
    step = (dur - t0 - .3) / (n - 1); k = int(np.clip((t - t0) // step, 0, n - 1)) if t >= t0 else 0; tk = t - t0 - k * step
    j = (1 - prog(tk, 0, .14)) * (t >= t0)
    ja = 40 * j if k % 2 == 0 else 0; jb = 40 * j if k % 2 == 1 else 0
    c, _ = card3d(c, a, 300 + ja, 1040, 720, .42, .04, -.04 - .05 * (ja > 0), thick=12, shadow=.75, glow=(.16, .22, .3))
    c, _ = card3d(c, b, 780 - jb, 1040, 720, -.42, .04, .04 + .05 * (jb > 0), thick=12, shadow=.75, glow=(.3, .14, .12))
    c = flash(c, 540, 1040, j * .8, 260, 420, .7)
    num = 'DAY %d' % (k + 1); sc = lerp(1.35, 1, eo3(prog(tk, 0, .1))) if t >= t0 else 1
    tx = cache('r2_day' + num, lambda: text_rgba(num, 150, track=4)); sh_ = tx.copy(); sh_[..., :3] = 0
    a_ = eo3(prog(t, 0, .1))
    c = put_rgba(c, cv2.GaussianBlur(sh_, (0, 0), 14), 540, 470, a_ * .9, sc); c = put_rgba(c, tx, 540, 460, a_, sc)
    c = label(c, 'NO BREAKS · NO DAYS OFF', 540, 590, eo3(prog(t, .2, .45)), size=30)
    if k == n - 1: c = flash(c, 540, 460, (1 - prog(tk, 0, .3)), 420, 160, .6)
    c = np.roll(c, int(10 * j * math.sin(t * 90)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, 'PUNK HAZARD · TEN-DAY DUEL', 'ICE VS MAGMA')


def S_fireice(t, dur=2.1, a='kuzan_manga.png', b='sakazuki_manga.png', at=.15):
    """The island split in two: a diagonal seam opens across the frame, ice world (blue-white, snow) on Aokiji's side,
    fire world (orange, rising embers) on Akainu's side; both cards push in."""
    base = bg_noir(t) * .5
    sl = cache('r2_seam', lambda: ((gx - 540) + (gy - 900) * .38).astype(np.float32))
    op = eo3(prog(t, at, at + .5)); gap = 26 * op
    ice = base * .35 + np.array([.55, .72, .92], np.float32) * (.45 + .2 * np.clip(1 - gy / H, 0, 1))[..., None]
    fire = base * .35 + np.array([.95, .36, .08], np.float32) * (.5 + .25 * np.clip(gy / H, 0, 1))[..., None]
    fl = .9 + .1 * np.sin(gy / 37 + t * 9)[..., None] * np.sin(gx / 53 - t * 7)[..., None]; fire = fire * fl
    mi = np.clip((-sl - gap) / 6, 0, 1)[..., None]; mf = np.clip((sl - gap) / 6, 0, 1)[..., None]
    c = base * (1 - mi - mf) * .2 + ice * mi * op + fire * mf * op + base * (mi + mf) * (1 - op)
    glowl = np.exp(-(np.abs(sl) / (18 + 30 * op)) ** 2)[..., None]
    c = c + glowl * np.array([1., .9, .8], np.float32) * .55 * op
    rng = np.random.default_rng(3); P = cache('r2_pts', lambda: rng.random((90, 3)))
    pm = np.zeros((H, W), np.float32)
    for i, (px, py, ps) in enumerate(P):
        if i % 2 == 0:  # snow falls on the ice side
            x = px * 700; y = (py * H + t * 260 * (.6 + ps)) % H
            if (x - 540) + (y - 900) * .38 < -gap: cv2.circle(pm, (int(x), int(y)), int(2 + 3 * ps), 1., -1)
        else:           # embers rise on the fire side
            x = 380 + px * 700; y = (py * H - t * 320 * (.6 + ps)) % H
            if (x - 540) + (y - 900) * .38 > gap: cv2.circle(pm, (int(x), int(y)), int(2 + 2 * ps), .9, -1)
    c = screen(c, np.dstack([cv2.GaussianBlur(pm, (0, 0), 1.5)] * 3) * op, .8)
    p = ease(t / dur)
    c, _ = card3d(c, a, 300 - 20 * p, 820, lerp(760, 820, p), .34, .04, -.04, thick=12, shadow=.7, glow=(.4, .55, .7), sweep=lerp(-.3, 1.3, prog(t, .4, 1.6)))
    c, _ = card3d(c, b, 780 + 20 * p, 1000, lerp(760, 820, p), -.34, .04, .04, thick=12, shadow=.7, glow=(.7, .3, .1), sweep=lerp(-.3, 1.3, prog(t, .5, 1.7)))
    c = mhit(c, t, at)
    c = label(c, 'HALF FROZEN', 280, 330, eo3(prog(t, at + .3, at + .6)), size=32)
    c = label(c, 'HALF BURNING', 800, 1500, eo3(prog(t, at + .45, at + .75)), size=32)
    c = grain(vignette(c, .5), t)
    return footer(c, 'PUNK HAZARD', 'SPLIT BY THE DUEL')


def S_tenth(t, dur=2.4, boss='teach_l.png', img='kuzan_manga.png', at=.9):
    """Blackbeard's card towers behind; Kuzan's card slides in front, then a '10TH SHIP' stamp."""
    c = bg_noir(t) * .8
    p = ease(t / dur); e = eo3(prog(t, 0, .4))
    c, _ = card3d(c, boss, lerp(600, 640, p), 760, lerp(1040, 1100, p), -.18, .05, .03, thick=12, shadow=.6, glow=(.3, .25, .1), alpha=.95)
    c = c * .8 + np.array([.0, .0, .0], np.float32)
    ie = eo3(prog(t, .1, .55))
    c, _ = card3d(c, img, lerp(-300, 380, ie), 1000, lerp(840, 880, p), .30 - .1 * p, .04, -.05, thick=12, shadow=.8, glow=(.25, .32, .4),
                  sweep=lerp(-.3, 1.3, prog(t, .6, 1.8)))
    c = flash(c, 380, 1000, (1 - prog(t, .55, .8)) * (t >= .55), 300, 420, .6)
    c = put_stamp(c, '10TH SHIP', 470, 1420, t, at, rot=-8, size=96, col=RED, seed=10)
    c = np.roll(c, int(10 * (1 - prog(t, at + .1, at + .3)) * (t >= at + .1) * math.sin(t * 95)), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, 'KUZAN · BLACKBEARD PIRATES', 'CAPTAIN OF THE TENTH SHIP')


def S_rule2(t, dur=5.5, img='kuzan_manga.png', phases=(), foot=('KUZAN · OP16-063', 'COST 7 · POWER 8000')):
    """Card-text spotlight in phases: each phase sets camera focus (fx, fy), card height and the lit rectangles; the rest
    of the card dims. Moves between phases with an ease."""
    c = np.full((H, W, 3), .02, np.float32)
    i = 0
    for k, ph in enumerate(phases):
        if t >= ph['at']: i = k
    a = phases[i]; b = phases[min(i + 1, len(phases) - 1)]
    m = eo3(prog(t, b['at'] - .25, b['at'] + .3)) if i + 1 < len(phases) else 0
    cur = a if m == 0 else None
    def mix(key): return lerp(a[key], b[key], m)
    drift = ease(t / dur)
    hh = mix('h') * (1 + .03 * drift); fx = mix('fx'); fy = mix('fy')
    im = rgba(img, int(hh)); ih, iw = im.shape[:2]
    cx = 540 + (.5 - fx) * iw; cy = 860 + (.5 - fy) * ih
    c, _ = card3d(c, None, cx, cy, ih, lerp(.05, -.04, drift), .03, 0, img=im, thick=0, shadow=0)
    def lit(rects):
        mm = np.zeros((H, W), np.float32)
        for x0, y0, x1, y1 in rects:
            X0 = cx - iw / 2 + x0 * iw; X1 = cx - iw / 2 + x1 * iw; Y0 = cy - ih / 2 + y0 * ih; Y1 = cy - ih / 2 + y1 * ih
            cv2.rectangle(mm, (int(X0), int(Y0)), (int(X1), int(Y1)), 1., -1)
        return cv2.GaussianBlur(mm, (0, 0), 14)
    L = lit(a['rects']) * (1 - m) + lit(b['rects']) * m
    on = eo3(prog(t, .1, .5))
    c = c * ((1 - .78 * on) + .78 * on * L[..., None])
    c = grain(vignette(c, .5), t, .012)
    return footer(c, foot[0], foot[1])

SCENES.update({'vacant': S_vacant, 'stampcard': S_stampcard, 'days': S_days, 'fireice': S_fireice, 'tenth': S_tenth, 'rule2': S_rule2})


def _crop(fr, cx, cy, rh, ow, oh):
    """Crop a region rh px tall at (cx, cy) with the output aspect, clamp inside the frame, resize to ow x oh."""
    fh, fw = fr.shape[:2]; rh = min(rh, fh); rw = rh * ow / oh
    if rw > fw: rw = fw; rh = rw * oh / ow
    x0 = np.clip(cx - rw / 2, 0, fw - rw); y0 = np.clip(cy - rh / 2, 0, fh - rh)
    M = np.float32([[ow / rw, 0, -x0 * ow / rw], [0, oh / rh, -y0 * oh / rh]])
    out = cv2.warpAffine(fr, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(out, 1.35, cv2.GaussianBlur(out, (0, 0), 2.0), -.35, 0)


def S_clipfs(t, dur=2.0, src='c_akainu', off=0.0, rate=1.0, fx=.5, fy=.5, push=(1.0, 1.06), pan=0.0, split=None, impact=(), lines=False,
             hit=None, stamps=(), tag=None, band=None, fxs=None, animesub=(), foot=('ONE PIECE', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION')):
    """Anime insert, FULL SCREEN: the frame fills 1080x1920 (crop around the subject, fx/fy), slow push, light black
    gradients for depth only. split=[{cx, cy, h}, {...}] turns it into a top/bottom split screen, each half framed on
    its own subject (h = share of the frame height shown)."""
    fs = cache('clipfs_' + src, lambda: sorted(os.listdir(f'clip2fr/{src}')))
    i = min(len(fs) - 1, int((off + t * rate) * FPS))
    fr = cv2.cvtColor(cv2.imread(f'clip2fr/{src}/{fs[i]}'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    fh, fw = fr.shape[:2]; k = lerp(push[0], push[1], ease(t / dur)); pp = (ease(t / dur) - .5) * 2
    if fxs: fx = fxs[0] if i < fxs[2] else fxs[1]
    if band:   # wider view: a tall band showing more of the frame, over a blurred, dimmed fill of the same shot
        bh = int(H * band); c = cv2.GaussianBlur(_crop(fr, fw * fx, fh * fy, fh / 1.4, W // 4, H // 4), (0, 0), 6)
        c = cv2.resize(c, (W, H)) * .45
        fg = _crop(fr, fw * (fx + pan * .12 * pp), fh * fy, fh / k, W, bh); y0b = 880 - bh // 2
        e = np.ones((bh, 1), np.float32); r = 60; e[:r, 0] = np.linspace(0, 1, r); e[-r:, 0] = np.linspace(1, 0, r)
        c[y0b:y0b + bh] = c[y0b:y0b + bh] * (1 - e[..., None]) + fg * e[..., None]
    elif not split:
        c = _crop(fr, fw * (fx + pan * .12 * pp), fh * fy, fh / k, W, H)
    else:
        HH = (H - 6) // 2; c = np.zeros((H, W, 3), np.float32)
        for j, r in enumerate(split):
            e = eo3(prog(t, .05 * j, .3 + .05 * j)); dx = int((1 - e) * W * (1 if j else -1))
            half = _crop(fr, fw * (r['cx'] + r.get('pan', 0) * pp * .03), fh * r['cy'], fh * r['h'] / k, W, HH)
            y0 = 0 if j == 0 else HH + 6
            if dx: half = np.roll(half, dx, 1); half[:, :max(0, dx)] = 0; half[:, W + min(0, dx):] = 0
            c[y0:y0 + HH] = half
        c[HH:HH + 6] = .95 * eo3(prog(t, .2, .4))
    g = np.maximum(np.clip((330 - gy) / 330, 0, 1) * .5, np.clip((gy - 1380) / 540, 0, 1) * .62)
    c = c * (1 - g[..., None])
    sh = 0
    for hi in impact:
        f = (1 - prog(t, hi, hi + .28)) * (t >= hi)
        if f > 0:
            c = flash(c, 540, 900, f, 700, 900, .7); sh = max(sh, 22 * f)
            if lines:
                fl = cache('cfs_sl', lambda: shuchusen(0, cy=900, n=150, seed=3)); c = c * (1 - fl[..., None] * .7 * f)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1); c = np.roll(c, int(sh * .5 * math.cos(t * 70)), 0)
    if hit is not None: c = mhit(c, t, hit)
    for st in stamps: c = put_stamp(c, st[0], st[2] if len(st) > 2 else 540, st[3] if len(st) > 3 else 900, t, st[1], rot=-9, size=96, col=RED, seed=3, overlay=st[4] if len(st) > 4 else 0.)
    if tag: c = label(c, tag[0], 540, 300, eo3(prog(t, tag[1], tag[1] + .3)), size=32)
    for txt, a0, a1, sy in animesub:      # anime-style subtitle: white text, thick black outline, pops on/off with the line
        if a0 <= t < a1:
            def mk():
                tx = text_rgba(txt, 44); a = tx[..., 3]; pad = 12
                a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
                ol = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
                im = np.zeros(a.shape + (4,), np.float32); im[..., :3] = a[..., None]; im[..., 3] = np.maximum(a, ol)
                return im
            c = put_rgba(c, cache('asub' + txt, mk), 540, sy, 1.)
    c = grain(vignette(c, .3), t, .012)
    return footer(c, foot[0], foot[1])

SCENES.update({'clipfs': S_clipfs})


def _ring(c, x, y, r, w, a, col=(1., 1., 1.)):
    """Additive shockwave ring."""
    m = np.zeros((H, W), np.float32); cv2.circle(m, (int(x), int(y)), int(r), 1., int(max(2, w)), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), max(1.5, w * .35))
    return screen(c, np.dstack([m * a * col[0], m * a * col[1], m * a * col[2]]))


def _particles(t, seed, n, side, op, col, speed=280, up=True, size=3):
    """Snow (side=-1, falls) or embers (side=1, rise) drifting on one half of the frame."""
    P = cache(f'pt{seed}', lambda: np.random.default_rng(seed).random((n, 3)))
    m = np.zeros((H, W), np.float32)
    for px, py, ps in P:
        x = (px * 620) if side < 0 else (460 + px * 620)
        y = (py * H + (-1 if up else 1) * t * speed * (.5 + ps)) % H
        x += 18 * math.sin(t * 2 + py * 9)
        cv2.circle(m, (int(x), int(y)), int(1 + size * ps), 1., -1)
    m = cv2.GaussianBlur(m, (0, 0), 1.3) * op
    return np.dstack([m * col[0], m * col[1], m * col[2]])


def S_vacant2(t, dur=5.02, boss='jp_sengoku_l.png', a='kuzan_manga.png', b='sakazuki_manga.png', crack=2.0, vac=2.25, come=2.7, clash=3.35):
    """Cinematic hook. Black → lightning flash reveals a rainy noir hall with letterbox bars; the boss's card rises out
    of smoke under a spotlight and slowly pushes in; on 'pensiun' it shatters into flying shards with a shockwave;
    VACANT slams on the empty spot; then an ice storm from the left and a fire storm from the right carry the two
    candidates' cards in; they collide under a lightning bolt (impact frames, shockwave, focus lines) and lock."""
    c = bg_noir(t) * .75
    # ---------- storms (behind everything) ----------
    st = eo3(prog(t, come - .15, come + .45))
    if st > 0:
        ice = np.clip(1 - gx / (300 + 520 * st), 0, 1) ** 1.5; fire = np.clip(1 - (W - gx) / (300 + 520 * st), 0, 1) ** 1.5
        fl = .85 + .15 * np.sin(gy / 41 + t * 11) * np.sin(gx / 67 - t * 8)
        c = screen(c, np.dstack([ice * .45, ice * .7, ice * 1.0]) * st)
        c = screen(c, np.dstack([fire * 1.0 * fl, fire * .45 * fl, fire * .1]) * st)
        c = screen(c, _particles(t, 41, 70, -1, st, (.85, .92, 1.), 230, up=False, size=4))
        c = screen(c, _particles(t, 43, 70, 1, st, (1., .55, .15), 300, up=True, size=3))
    # ---------- spotlight cone ----------
    cone = cache('r2_cone2', lambda: np.clip(1 - np.abs(gx - 540) / (200 + (gy / H) * 460), 0, 1) ** 1.8 * np.clip(1 - gy / 1750, 0, 1))
    lamp = eo3(prog(t, .2, .9)) * (1 - .6 * eo3(prog(t, come, come + .4)))
    c = c * (.6 + .4 * lamp) + cone[..., None] * .28 * lamp
    # ---------- boss card: rises from smoke, then shatters ----------
    if t < crack:
        rise = eo3(prog(t, .15, 1.0)); h = lerp(880, 1000, ease(t / crack))
        y = lerp(1250, 860, rise)
        c, _ = card3d(c, boss, 540, y, h, .22 - .2 * ease(t / crack), lerp(.35, .04, rise), 0, thick=12, shadow=.8, alpha=rise,
                      sweep=lerp(-.3, 1.3, prog(t, .9, 1.9)), glow=(.25, .2, .3))
        smoke = cache('r2_smoke', lambda: cv2.GaussianBlur(np.random.default_rng(9).random((H // 8, W // 8)).astype(np.float32), (0, 0), 3))
        sm = cv2.resize(np.roll(smoke, int(t * 6), 1), (W, H)) * np.clip((gy - 1000) / 600, 0, 1) * (1 - .5 * rise)
        c = screen(c, np.dstack([sm * .35] * 3))
    else:
        im = cache('r2_bossim', lambda: rgba(boss, 1000)); ih, iw = im.shape[:2]; n_r, n_c = 9, 6
        rng = np.random.default_rng(12); V = cache('r2_shards', lambda: rng.uniform(-1, 1, (n_r * n_c, 3)))
        d = t - crack
        if d < 1.2:
            for r in range(n_r):
                for q in range(n_c):
                    k = r * n_c + q; vx, vy, vr = V[k]
                    tile = im[r * ih // n_r:(r + 1) * ih // n_r, q * iw // n_c:(q + 1) * iw // n_c]
                    cx0 = 540 - iw / 2 + (q + .5) * iw / n_c; cy0 = 860 - ih / 2 + (r + .5) * ih / n_r
                    ex = (cx0 - 540) / iw * 2; ey = (cy0 - 860) / ih * 2
                    x = cx0 + (ex * 900 + vx * 380) * d; y = cy0 + (ey * 700 + vy * 300) * d + 900 * d * d
                    ang = vr * 400 * d; tl = tile
                    if abs(ang) > 1:
                        hh_, ww_ = tile.shape[:2]; M = cv2.getRotationMatrix2D((ww_ / 2, hh_ / 2), ang, 1.)
                        tl = cv2.warpAffine(tile, M, (ww_, hh_))
                    c = put_rgba(c, tl, x, y, max(0, 1 - d / 1.1))
        c = _ring(c, 540, 860, 80 + 1500 * eo3(prog(t, crack, crack + .6)), 26 * (1 - prog(t, crack, crack + .6)), 1 - prog(t, crack, crack + .6))
        c = flash(c, 540, 860, (1 - prog(t, crack, crack + .25)), 500, 700, .9)
    c = mhit(c, t, crack)
    # ---------- VACANT ----------
    if vac <= t < come + .2:
        c = put_stamp(c, 'VACANT', 540, 860, t, vac, rot=-9, size=120, col=RED, seed=4)
    # ---------- the two candidates charge in and collide ----------
    if t >= come:
        ia = eo3(prog(t, come, clash)); post = t - clash
        jit = 6 * math.sin(t * 60) * (t >= clash) * (1 - prog(t, clash, clash + 1.2))
        push = 22 * math.sin(prog(t, clash, clash + .35) * math.pi) * (t >= clash)
        c, _ = card3d(c, a, lerp(-450, 345, ia) - push + jit, 900, lerp(760, 860, ia), .46, .04, lerp(-.15, -.03, ia), thick=12, shadow=.75, glow=(.3, .45, .7))
        c, _ = card3d(c, b, lerp(1530, 735, ia) + push - jit, 900, lerp(760, 860, ia), -.46, .04, lerp(.15, .03, ia), thick=12, shadow=.75, glow=(.75, .3, .1))
        if t >= clash:
            f = 1 - prog(t, clash, clash + .5)
            m = np.zeros((H, W), np.float32)
            if f > .05 or (int(t * 30) % 4 == 0 and post < 1.4):
                bolt(m, (540, 80), (540, 1750), seed=int(t * 30) % 7 + 3, w=5, jag=55, n=18)
                c = screen(c, np.dstack([m, m, m * 1.05]) * .95)
                c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 16)] * 3) * .8)
            c = _ring(c, 540, 900, 60 + 1300 * eo3(prog(t, clash, clash + .55)), 30 * f, f, (1., .95, .9))
            fl_ = cache('r2_sl4', lambda: shuchusen(0, cy=900, n=170, seed=19)); c = c * (1 - fl_[..., None] * .6 * max(f, .35))
        c = mhit(c, t, clash, 1.4)
    # ---------- letterbox bars + grade ----------
    bar = int(150 * eo3(prog(t, 0, .5)))
    if bar: c[:bar] *= .0; c[H - bar:] *= .0
    if t < .15: c = c * 0
    c = flash(c, 540, 500, (1 - prog(t, .15, .4)) * (t >= .15), 900, 900, .9)
    c = grain(vignette(c, .65), t, .02)
    return footer(c, 'MARINE HQ · FLEET ADMIRAL SEAT', 'AFTER THE MARINEFORD WAR')


def S_bigbattle(t, dur=3.6, top=('jp_kuzan_manga.png', 'jp_sengoku_l.png', 'jp_sakazuki_manga.png'), bot=('jp_ace_l.png', 'jp_impel_down_tr.png'),
                clash=.62, foot=('OP-16 · THE TIME OF BATTLE', 'JAPANESE PRINTS · KARD AVENUE')):
    """Big battle payoff: the Marines' cards charge down from the top, the pirates' cards charge up from the bottom;
    they meet mid-frame under a horizontal lightning bolt with impact frames and a shockwave, then hold the line,
    trembling, while the camera slowly pushes in and a light sweep runs across both armies."""
    c = bg_arena(t) * .7
    fl = cache('r2_bb_sl', lambda: shuchusen(0, cy=905, n=180, seed=23)); c = c * (1 - fl[..., None] * .45)
    red = np.clip((gy - 905) / 900, 0, 1); blu = np.clip((905 - gy) / 900, 0, 1)
    c = screen(c, np.dstack([red * .35 + blu * .1, red * .12 + blu * .2, blu * .38]) * eo3(prog(t, 0, .6)))
    k = lerp(1., 1.05, ease(prog(t, clash, dur)))
    def P(x, y): return 540 + (x - 540) * k, 905 + (y - 905) * k
    shake = 14 * (1 - prog(t, clash, clash + .5)) * (t >= clash) * math.sin(t * 90)
    tremble = 3 * math.sin(t * 45) * (t >= clash)
    xs_t = [215, 540, 865]; xs_b = [335, 745]
    for i, img in enumerate(top):
        e = eo3(prog(t, .05 * i, clash)); x, y = P(xs_t[i], lerp(-500, 585, e) + (tremble if i % 2 else -tremble))
        hh = 500 * k * (1.08 if i == 1 else 1)
        c, _ = card3d(c, img, x, y, hh, [.25, 0, -.25][i], -.12, 0, thick=10, shadow=.7, glow=(.2, .3, .5),
                      sweep=lerp(-.3, 1.3, prog(t, 1.4 + .1 * i, 2.4 + .1 * i)))
    for i, img in enumerate(bot):
        e = eo3(prog(t, .08 + .05 * i, clash)); x, y = P(xs_b[i], lerp(2400, 1225, e) + (-tremble if i else tremble))
        c, _ = card3d(c, img, x, y, 550 * k, [.2, -.2][i], .12, 0, thick=10, shadow=.7, glow=(.6, .25, .1),
                      sweep=lerp(-.3, 1.3, prog(t, 1.5 + .1 * i, 2.5 + .1 * i)))
    if t >= clash:
        f = 1 - prog(t, clash, clash + .45)
        m = np.zeros((H, W), np.float32)
        if f > .05 or int(t * 30) % 5 == 0:
            bolt(m, (-20, 905), (1100, 905), seed=int(t * 30) % 6 + 11, w=5, jag=38, n=20)
            c = screen(c, np.dstack([m, m, m]) * .95); c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 14)] * 3) * .7)
        c = _ring(c, 540, 905, 60 + 1300 * eo3(prog(t, clash, clash + .55)), 26 * f, f)
    c = label(c, 'VS', 540, 905, eo3(prog(t, clash + .05, clash + .3)), size=78, track=2)
    c = label(c, 'MARINES', 540, 270, eo3(prog(t, clash + .3, clash + .6)), size=28)
    c = label(c, 'PIRATES', 540, 1535, eo3(prog(t, clash + .35, clash + .65)), size=28)
    c = mhit(c, t, clash)
    if shake: c = np.roll(c, int(shake), 1)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])

SCENES.update({'vacant2': S_vacant2, 'bigbattle': S_bigbattle})


def S_mangaglide(t, dur=2.0, img='kuzan_manga.png', path=((.28, .1, 2900), (.78, .33, 2900), (.5, .5, 1150)), times=(0, .55, 1.0), foot=('KUZAN · OP16-063', 'MANGA RARE · COMIC PARALLEL')):
    """Macro glide across a Manga Rare's comic-panel background: camera keys (fx, fy, card height) at fractions of the
    shot, eased between keys, with a light sweep; ends pulled back on the whole card."""
    c = bg_studio(t) * .6
    u = t / dur; j = 0
    while j + 1 < len(times) - 1 and u > times[j + 1]: j += 1
    a, b = path[j], path[j + 1]; m = ease(np.clip((u - times[j]) / (times[j + 1] - times[j]), 0, 1))
    fx, fy, hh = lerp(a[0], b[0], m), lerp(a[1], b[1], m), lerp(a[2], b[2], m)
    im = rgba(img, int(hh)); ih, iw = im.shape[:2]
    cx = 540 + (.5 - fx) * iw; cy = 880 + (.5 - fy) * ih
    c, _ = card3d(c, None, cx, cy, ih, lerp(.06, -.04, u), .03, 0, img=im, thick=10 if hh < 1500 else 0, shadow=.6 if hh < 1500 else 0,
                  sweep=lerp(-.3, 1.3, prog(t, .1, dur * .9)), reflect=cy + ih / 2 if hh < 1500 else None)
    c = grain(vignette(c, .45), t, .012)
    return footer(c, foot[0], foot[1])

SCENES.update({'mangaglide': S_mangaglide})


def S_vault(t, dur=7.44, img='kuzan_manga.png', want=5.85):
    """Collector's vault, cinematic: black room, a crack of light, volumetric beams sweeping through dust; a Manga Rare
    floats inside a glass display case on a pedestal and slowly turns as the camera orbits; on 'paling diburu kolektor'
    a red targeting reticle locks on, a scan line passes and camera flashes go off all around it."""
    c = np.full((H, W, 3), .012, np.float32)
    on = eo3(prog(t, .15, .9))
    # floor + pedestal glow
    fl = np.clip((gy - 1240) / 500, 0, 1) * .06 * on
    c += fl[..., None]
    # volumetric beams (3 cones from above, slowly sweeping)
    beams = np.zeros((H, W), np.float32)
    for k, (x0, sp, ph, w0) in enumerate([(540, .10, 0., .10), (180, .18, 1.3, .07), (900, .16, 2.4, .07)]):
        ang = math.sin(t * sp * 2 + ph) * .22 + (0 if k == 0 else (.35 if k == 1 else -.35))
        dx = (gx - x0) - np.tan(ang) * gy
        beams += np.clip(1 - np.abs(dx) / (40 + w0 * gy), 0, 1) ** 2 * np.clip(1 - gy / 1900, 0, 1) * np.clip((gy - 160) / 200, 0, 1) * (1. if k == 0 else .5)
    dust = cache('vault_dust', lambda: np.random.default_rng(31).random((160, 3)))
    dm = np.zeros((H, W), np.float32)
    for px, py, ps in dust:
        x = (px * W + 14 * math.sin(t * .7 + py * 20)) % W; y = (py * H - t * 22 * (.3 + ps)) % H
        cv2.circle(dm, (int(x), int(y)), int(1 + 2 * ps), 1., -1)
    dm = cv2.GaussianBlur(dm, (0, 0), 1.2)
    c = screen(c, np.dstack([beams * .22] * 3) * on * np.array([1., .97, .9], np.float32))
    c = screen(c, np.dstack([dm * beams * 1.6] * 3) * on)
    # pedestal
    ped = np.zeros((H, W), np.float32); cv2.rectangle(ped, (330, 1395), (750, 1560), 1., -1)
    c = c * (1 - ped[..., None] * .7) + ped[..., None] * .05
    c[1393:1399, 330:750] = c[1393:1399, 330:750] * .3 + .5 * on
    # the card turning inside the case
    orb = prog(t, .9, dur); yaw = lerp(-.55, .55, ease(orb)) + .05 * math.sin(t * 1.3)
    h = lerp(980, 1060, ease(orb)) * lerp(.94, 1, on)
    c, q = card3d(c, img, 540, 860 + 10 * math.sin(t * 1.6), h, yaw, .04, 0, thick=12, shadow=.0, alpha=on,
                  sweep=lerp(-.3, 1.3, (t * .35) % 1.6), glow=(.12, .16, .24), reflect=1395)
    # glass case: two outlines (front + back) with a faint pane
    bw_, bh_ = 420, 560
    for d_, a_ in [(0, .55), (26, .25)]:
        pts = np.array([[540 - bw_ + d_, 860 - bh_ - d_], [540 + bw_ + d_, 860 - bh_ - d_], [540 + bw_ + d_, 1390 - d_], [540 - bw_ + d_, 1390 - d_]], np.int32)
        m = np.zeros((H, W), np.float32); cv2.polylines(m, [pts], True, 1., 2, cv2.LINE_AA)
        c = screen(c, np.dstack([m * a_ * on] * 3))
    # crack of light at the start
    if t < .6:
        cr = np.exp(-((gx - 540) / (6 + 400 * prog(t, .15, .6))) ** 2) * (t > .15)
        c = screen(c, np.dstack([cr * (1 - prog(t, .3, .6))] * 3))
    # MOST WANTED: reticle lock + scan + flashes
    if t >= want:
        r_ = lerp(900, 330, eo3(prog(t, want, want + .35))); a_ = eo3(prog(t, want, want + .2))
        m = np.zeros((H, W), np.float32)
        cv2.circle(m, (540, 860), int(r_), 1., 4, cv2.LINE_AA); cv2.circle(m, (540, 860), int(r_ * .72), 1., 2, cv2.LINE_AA)
        for ax, ay in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            cv2.line(m, (int(540 + ax * r_ * .55), int(860 + ay * r_ * .55)), (int(540 + ax * r_ * 1.15), int(860 + ay * r_ * 1.15)), 1., 3, cv2.LINE_AA)
        red = np.dstack([m * .95, m * .12, m * .1]) * a_
        c = screen(c, red); c = screen(c, np.dstack([cv2.GaussianBlur(m, (0, 0), 8) * .5, cv2.GaussianBlur(m, (0, 0), 8) * .05, 0 * m]) * a_)
        sy = 300 + 1250 * prog(t, want + .3, want + .9)
        if want + .3 < t < want + .9:
            ln_ = np.exp(-((gy - sy) / 6) ** 2) * np.clip(1 - np.abs(gx - 540) / 470, 0, 1)
            c = screen(c, np.dstack([ln_ * .9, ln_ * .15, ln_ * .1]))
        for k, (fx_, fy_, ft) in enumerate([(160, 420, .35), (930, 520, .5), (120, 1200, .62), (960, 1150, .72), (300, 260, .85), (820, 1450, .95), (540, 230, 1.08)]):
            f = (1 - prog(t, want + ft, want + ft + .18)) * (t >= want + ft)
            if f > 0: c = flash(c, fx_, fy_, f, 260, 260, .9); c = c * (1 - .0) + f * .08
        c = label(c, 'MOST WANTED', 540, 330, eo3(prog(t, want + .2, want + .45)), size=34)
    else:
        c = label(c, 'AMONG THE RAREST', 540, 330, eo3(prog(t, 1.9, 2.3)) * (1 - prog(t, want - .3, want)), size=34)
    c = grain(vignette(c, .7), t, .018)
    bars = int(120 * on)
    if bars: c[:bars] = 0; c[H - bars:] = 0
    return footer(c, 'MANGA RARE · COMIC PARALLEL', 'ONE PIECE CARD GAME')


def S_comicpage(t, dur=1.99, img='kuzan_manga.png'):
    """'Like a comic page turned into a card': the Manga Rare is cut into manga panels that fly in from the dark in
    black-and-white with thick gutters, lock into a page, then the gutters close and colour floods top to bottom."""
    c = cache('cp_paper', lambda: (np.full((H, W, 3), .9, np.float32) - .05 * (((gx // 9 + gy // 9) % 2) == 0)[..., None]))
    dark = eo3(prog(t, 1.2, 1.7)); c = c * (1 - dark * .92)
    h = 1180; im = rgba(img, h); ih, iw = im.shape[:2]; X0 = 540 - iw / 2; Y0 = 860 - ih / 2
    rows = [0, .3, .62, 1.]; cols = [[0, .55, 1.], [0, .38, 1.], [0, .62, 1.]]
    k = 0; P = cache('cp_rnd', lambda: np.random.default_rng(4).uniform(-1, 1, (12, 3)))
    gut = 14 * (1 - eo3(prog(t, 1.15, 1.45)))
    colr = np.clip((t - 1.25) / .4 * ih - np.arange(ih)[:, None], 0, 60) / 60
    g_ = im[..., :3].mean(2, keepdims=True); gray = np.concatenate([np.repeat(np.clip((g_ - .5) * 1.5 + .5, 0, 1), 3, 2), im[..., 3:]], 2)
    mix = gray.copy(); mix[..., :3] = gray[..., :3] * (1 - colr[..., None]) + im[..., :3] * colr[..., None]
    for r in range(3):
        for q in range(len(cols[r]) - 1):
            y0, y1 = int(rows[r] * ih), int(rows[r + 1] * ih); x0, x1 = int(cols[r][q] * iw), int(cols[r][q + 1] * iw)
            tile = mix[y0:y1, x0:x1].copy()
            if gut > .5:
                g = int(gut); tile[:g, :, 3] = 0; tile[-g:, :, 3] = 0; tile[:, :g, 3] = 0; tile[:, -g:, 3] = 0
            vx, vy, vr = P[k]; e = eo3(prog(t, .05 + k * .09, .55 + k * .09)); k += 1
            cx = X0 + (x0 + x1) / 2 + (1 - e) * vx * 700; cy = Y0 + (y0 + y1) / 2 + (1 - e) * (vy * 600 - 300)
            sc = lerp(1.8, 1., e); ang = (1 - e) * vr * 25
            th, tw = tile.shape[:2]; M = cv2.getRotationMatrix2D((tw / 2, th / 2), ang, sc)
            ca, sa = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(th * sa + tw * ca) + 2, int(th * ca + tw * sa) + 2
            M[0, 2] += nw / 2 - tw / 2; M[1, 2] += nh / 2 - th / 2
            tl = cv2.warpAffine(tile, M, (nw, nh))
            sh = tl.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12) * .6
            c = put_rgba(c, sh, cx + 10, cy + 16, e); c = put_rgba(c, tl, cx, cy, min(1, e * 2))
            if .9 < e < .999: c = flash(c, cx, cy, (1 - e) * 8, 220, 220, .3)
    if t > 1.45:
        c = flash(c, 540, 860, (1 - prog(t, 1.45, 1.75)), 600, 700, .5)
    c = grain(vignette(c, .45), t, .012)
    return footer(c, 'KUZAN · OP16-063', 'MANGA RARE · A COMIC PAGE ON A CARD')

SCENES.update({'vault': S_vault, 'comicpage': S_comicpage})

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
