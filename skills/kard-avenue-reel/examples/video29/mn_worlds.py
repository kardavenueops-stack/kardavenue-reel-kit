"""mn_worlds.py - Video 29 Kazuki Minami (illustrator story). Chain: worlds.py <- op16_worlds.py <- cf_worlds.py <- mn_worlds.py.
New motion: sketch (self-drawing pencil line on paper), binder hook (paper -> hidden card -> 3D binder pocket), entry (contest entry card + stamp),
blank (blank canvas, falling paper balls), frames (3D storm of art frames + counter), fdive (dive to the winning frame + GRAND PRIZE),
feed / reply (original comment-feed UI), reveal (year odometer -> hidden card turns into the SIR with gold rays), chase (SIR fan, #1 rises),
dsplit (diagonal 2024 | 2026 split), macro (macro glide over the art), vault (box turntable + card rises out of it), promo (card + chip)."""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, over, screen, card3d, corners3d, quad_warp, text_rgba, put_rgba,
                    bg_noir, bg_studio, bg_ink, shuchusen, vignette, grain, cache, footer, noise, name_title, A)
import op16_worlds as O
from op16_worlds import label, flash, put_stamp, mhit
import cf_worlds as C
from cf_worlds import chip, bigtext, fmt, photo_frame, eio, _rot_sprite, CX, CY

INK = (.06, .06, .06)

def sm(t, a, b): return eio(prog(t, a, b))

# ------------------------------------------------ centred badges (tight text box, no tracking drift, never tilted)
def _tight(tx):
    ys, xs = np.where(tx[..., 3] > .02); return tx[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def chip(c, text, x, y, a, kind='real', size=34, bg=None, fg=None):
    if a <= 0: return c
    fg = fg or (.04, .04, .04); bg = bg or (.98, .98, .98)
    tx = _tight(text_rgba(text, size, fill=tuple(int(v * 255) for v in fg), track=3))
    th, tw = tx.shape[:2]; padx, pady = int(size * .75), int(size * .42); ph, pw = th + 2 * pady, tw + 2 * padx
    pill = np.zeros((ph, pw, 4), np.float32); m = np.zeros((ph, pw), np.float32); r = ph // 2
    cv2.rectangle(m, (r, 0), (pw - r, ph - 1), 1., -1); cv2.circle(m, (r, r), r, 1., -1, cv2.LINE_AA); cv2.circle(m, (pw - r - 1, r), r, 1., -1, cv2.LINE_AA)
    pill[..., :3] = bg; pill[..., 3] = m
    pill[pady:pady + th, padx:padx + tw, :3] = over(pill[pady:pady + th, padx:padx + tw, :3], tx, tx[..., 3:4])
    sh = pill.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 8) * .7
    e = eo3(min(1, a)); s = lerp(.6, 1, e) * (1 + .08 * math.sin(math.pi * min(1, a * 1.6)))   # pop with a tiny overshoot
    c = put_rgba(c, sh, x + 3, y + 7, e, s); return put_rgba(c, pill, x, y, e, s)

def label(c, txt, x, y, a, size=28, track=4):
    if a <= 0: return c
    tx = _tight(text_rgba(txt, size, track=track)); sh = tx.copy(); sh[..., :3] = 0
    sh = cv2.copyMakeBorder(sh, 20, 20, 20, 20, cv2.BORDER_CONSTANT)
    c = put_rgba(c, cv2.GaussianBlur(sh, (0, 0), 9), x, y + 4 + 20 * (1 - a), a)
    return put_rgba(c, tx, x, y + 20 * (1 - a), a)

# ------------------------------------------------ paper + line art
def paper_tex(w, h, seed=3):
    def mk():
        n = noise(h, w, 40, seed, 3); f = noise(h, w, 6, seed + 1, 2)
        v = .90 + .05 * n + .025 * f
        return np.dstack([v * .995, v * .985, v * .965]).astype(np.float32)
    return cache(f'paper{w}{h}{seed}', mk)

def lineart():
    """Pencil line art traced from the winning artwork (Pikachu area only) + a drawing order per pixel."""
    def mk():
        im = cv2.imread(A + 'art.png'); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        g = cv2.bilateralFilter(g, 9, 60, 9)
        e = cv2.Canny(g, 70, 170).astype(np.float32) / 255
        yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
        pm = cv2.imread(A + 'pika_mask.png', 0)
        inner = cv2.erode((pm > 128).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
        outline = cv2.morphologyEx((pm > 128).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
        e = np.clip(e * inner + outline, 0, 1)
        e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2))), (0, 0), .7)
        crop = e[20:580, 370:1010]
        n = noise(crop.shape[0], crop.shape[1], 60, 5, 2)
        order = np.clip((np.mgrid[0:crop.shape[0], 0:crop.shape[1]][0] / crop.shape[0]) * .75 + n * .35, 0, 1)
        return crop, order
    return cache('lineart', mk)

def sketch_sheet(p, w=900, h=1180):
    """Paper sheet RGBA with the line art drawn up to progress p (0..1) and a bright pencil head."""
    pap = paper_tex(w, h); e, order = lineart()
    s = min((w - 120) / e.shape[1], (h - 260) / e.shape[0])
    eh, ew = int(e.shape[0] * s), int(e.shape[1] * s)
    E = cv2.resize(e, (ew, eh)); OR = cv2.resize(order, (ew, eh))
    vis = E * np.clip((p * 1.08 - OR) / .04, 0, 1)
    head = E * np.exp(-((OR - p) / .02) ** 2) * (p < .99)
    im = np.dstack([pap, np.ones((h, w), np.float32)])
    y0, x0 = (h - eh) // 2 - 40, (w - ew) // 2
    reg = im[y0:y0 + eh, x0:x0 + ew, :3]
    reg[:] = reg * (1 - vis[..., None] * .82) + np.array([.16, .16, .17]) * vis[..., None] * .82
    reg[:] = reg * (1 - head[..., None] * .5)
    # faint ruled guide + corner label like a sketchbook page
    im[h - 120:h - 118, 60:w - 60, :3] *= .9
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (0, 0), (w - 1, h - 1), 1., -1); im[..., 3] = m
    return im

def desk_bg(t):
    def mk():
        n = noise(H, W, 220, 8, 3); wood = cv2.resize(cv2.resize(noise(H, W, 30, 9, 2), (W, 40)), (W, H))
        c = np.dstack([.05 + .03 * n + .02 * wood] * 3).astype(np.float32)
        lamp = np.exp(-(((gx - 600) / 700) ** 2 + ((gy - 760) / 820) ** 2))[..., None]
        return c + lamp * .16
    return cache('desk', mk)

# ------------------------------------------------ 1. sketch
def S_sketch(t, dur=1.0, foot=('ILLUSTRATOR STORY', 'KAZUKI MINAMI · POKÉMON TCG')):
    c = desk_bg(t).copy()
    p = eo3(prog(t, 0.0, dur * .95))
    sh = sketch_sheet(p)
    u = ease(t / dur)
    yaw = lerp(-.32, .05, u); pitch = lerp(.48, .2, u); hh = lerp(1500, 1320, u)
    c, q = card3d(c, None, lerp(600, 540, u), lerp(980, 880, u), hh, yaw, pitch, lerp(.10, -.03, u), img=cv2.resize(sh, (int(hh * sh.shape[1] / sh.shape[0]), int(hh))), thick=3, shadow=.6)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# ------------------------------------------------ 2. binder hook
def hidden_card(h):
    def mk():
        im = rgba('rayq.png', h).copy()
        g = im[..., :3].mean(2, keepdims=True)
        im[..., :3] = .03 + g * .06
        # rim + big question mark
        a = im[..., 3]; edge = a - cv2.erode(a, np.ones((9, 9)))
        im[..., :3] += edge[..., None] * .35
        q = text_rgba('?', int(h * .42)); qa = cv2.resize(q, None, fx=1, fy=1)
        qh, qw = qa.shape[:2]; y0, x0 = (h - qh) // 2, (im.shape[1] - qw) // 2
        im[y0:y0 + qh, x0:x0 + qw, :3] = over(im[y0:y0 + qh, x0:x0 + qw, :3], qa, qa[..., 3:4] * .85)
        return im
    return cache(f'hid{h}', mk)

def binder_page(slot_p, foil=0.):
    """3x3 binder page texture (RGBA); centre pocket gets the hidden card sliding in (slot_p 0 -> 1)."""
    PW, PH = 1500, 2040
    base = cache('bpage', lambda: _page_base(PW, PH))
    im = base.copy()
    cw, ch = 420, 588; gxp = (PW - 3 * cw) // 4; gyp = (PH - 3 * ch) // 4
    x0 = gxp * 2 + cw; y0 = gyp * 2 + ch
    hc = hidden_card(ch)
    yy = int(lerp(-ch - 200, y0, slot_p))
    if yy < PH and yy + ch > 0:
        ys, ye = max(0, yy), min(PH, yy + ch)
        sub = hc[ys - yy:ye - yy]
        im[ys:ye, x0:x0 + sub.shape[1], :3] = over(im[ys:ye, x0:x0 + sub.shape[1], :3], sub, sub[..., 3:4])
    # pocket sleeve sheen over everything
    im[..., :3] = screen(im[..., :3], cache('bsheen', lambda: _sheen(PW, PH)))
    return im

def _page_base(PW, PH):
    im = np.zeros((PH, PW, 4), np.float32); im[..., 3] = 1
    im[..., :3] = .07 + noise(PH, PW, 80, 12, 2)[..., None] * .03
    cw, ch = 420, 588; gxp = (PW - 3 * cw) // 4; gyp = (PH - 3 * ch) // 4
    occ = ['golis.png', 'raikou.png', 'lugia30.png', 'golurk.png', None, 'pika30.png', 'aarune.png', 'zinnia.png', 'pika_promo.png']
    for k, nm in enumerate(occ):
        r, cc = divmod(k, 3); x0 = gxp + cc * (cw + gxp); y0 = gyp + r * (ch + gyp)
        cv2.rectangle(im, (x0 - 10, y0 - 10), (x0 + cw + 10, y0 + ch + 10), (.13, .13, .13, 1), -1)
        cv2.rectangle(im, (x0 - 10, y0 - 10), (x0 + cw + 10, y0 + ch + 10), (.22, .22, .22, 1), 3)
        if nm:
            cd = rgba(nm, ch).copy(); cd = cd[:, :cw] if cd.shape[1] > cw else cd
            cd[..., :3] *= .42
            im[y0:y0 + cd.shape[0], x0:x0 + cd.shape[1], :3] = over(im[y0:y0 + cd.shape[0], x0:x0 + cd.shape[1], :3], cd, cd[..., 3:4])
    # three ring holes on the left
    for y in (PH * .2, PH * .5, PH * .8): cv2.circle(im, (40, int(y)), 18, (.0, .0, .0, 1), -1)
    return im

def _sheen(PW, PH):
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    d = (xx / PW * .8 + yy / PH * .6)
    return np.dstack([np.exp(-((d - .55) / .05) ** 2) * .10 + .02] * 3).astype(np.float32)

def S_binder(t, dur=4.0, flip=(.25, .65), drop=(.7, 1.5), want_at=3.0, foot=('ONE CARD EVERYONE WANTS', 'BUT WHICH ONE?'), coloured=False, start_h=1360, start_y=880, start_x=540, bgimg=None):
    c = desk_bg(t).copy() if bgimg is None or t >= drop[0] else bgimg
    if t < drop[0]:
        # the sketch sheet shrinks to card size on the desk, then flips into the hidden card
        s = eo3(prog(t, 0, flip[0] + .1)); hh = lerp(start_h, 900, s)
        f = eio(prog(t, flip[0], flip[1]))
        if f < .5:
            sh = live_sheet(1., colour=1., circles=0, hatch=1) if coloured else sketch_sheet(1.0); w_ = int(lerp(hh * sh.shape[1] / sh.shape[0], hh * .716, s))
            img = cv2.resize(sh, (w_, int(hh))); yaw = f * math.pi
        else:
            img = hidden_card(int(hh)); yaw = (f - 1) * math.pi
        c, _ = card3d(c, None, lerp(start_x, 540, s), lerp(start_y, 840, s), hh, yaw, lerp(.16, .05, s), lerp(-.04, 0, s), img=img, thick=6, shadow=.65)
        c = flash(c, 540, 840, .6 * math.sin(math.pi * prog(t, flip[0], flip[1])))
    else:
        u = prog(t, drop[0], dur)
        slot = eo3(prog(t, drop[0], drop[1]))
        page = binder_page(slot)
        ph = lerp(1700, 2700, eio(prog(t, drop[0] + .2, want_at + .4)))   # camera pushes onto the pocket
        pw = ph * page.shape[1] / page.shape[0]
        yaw = lerp(.42, -.06, eio(u)); pitch = lerp(.30, .10, eio(u)); roll = lerp(-.16, .02, eio(u))
        q = corners3d(pw, ph, 540, 880 + lerp(260, 0, eio(u)) * 0, yaw, pitch, roll)
        # keep the centre pocket at the focus point
        ctr = q.mean(0); q = q + (np.array([540, 860]) - ctr)
        pg = cv2.resize(page, (int(pw), int(ph)), interpolation=cv2.INTER_AREA) if ph < page.shape[0] else page
        wp = quad_warp(pg, q.astype(np.float32))
        sh = cv2.GaussianBlur(wp[..., 3], (0, 0), 30)[..., None]
        c = c * (1 - .6 * np.roll(sh, 30, 0))
        c = over(c, wp, wp[..., 3:4])
        # spotlight on the hidden card
        sp = np.exp(-(((gx - 540) / 330) ** 2 + ((gy - 860) / 430) ** 2))[..., None]
        c = c * (1 - .55 * (1 - sp) * prog(t, want_at - .6, want_at))
        c = chip(c, 'MOST WANTED?', 540, 1330, prog(t, want_at, want_at + .3), size=40)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

# ------------------------------------------------ 3. Minami photo
def S_minami(t, dur=2.2, path=((0, 640, 560, 1083, 0), (2.4, 640, 470, 820, 0)), foot=('KAZUKI MINAMI', 'ILLUSTRATOR · JAPAN'), name_at=.5,
             spot=(640, 330, 260, 420), kicker='ILLUSTRATOR · JAPAN', name='Kazuki Minami'):
    k = C.path_at([list(p) for p in path], t)
    c, M = photo_frame('winners.png', k[0], k[1], k[2], k[3], fill_dim=.3)
    sx, sy = C.mp(M, spot[0], spot[1]); s = H / k[2]
    sp = np.exp(-(((gx - sx) / (spot[2] * s)) ** 2 + ((gy - sy) / (spot[3] * s)) ** 2))[..., None]
    c = c * (.28 + .72 * sp)
    g = c.mean(2, keepdims=True); c = c * .55 + g * .45   # noir, colour kept low
    if name: c = name_title(c, name, kicker, name_at, t, y=1250)
    c = grain(vignette(c, .65), t)
    return footer(c, *foot)

# ------------------------------------------------ 4. contest entry
def entry_card(stamp_t=None):
    def mk():
        w, h = 820, 520; im = np.zeros((h, w, 4), np.float32)
        m = np.zeros((h, w), np.float32); cv2.rectangle(m, (0, 0), (w - 1, h - 1), 1., -1); im[..., 3] = m
        im[..., :3] = paper_tex(w, h, 21)
        im[:14, :, :3] = .1
        for txt, sz, y, tr, a in [('POKÉMON TCG', 30, 70, 6, .7), ('ILLUSTRATION', 74, 150, 2, 1), ('CONTEST 2024', 74, 235, 2, 1),
                                  ('THEME: MAGICAL POKÉMON MOMENTS', 24, 320, 3, .7), ('ENTRANT', 22, 400, 4, .55)]:
            tx = text_rgba(txt, sz, fill=(18, 18, 18), track=tr); hh, ww = tx.shape[:2]
            x0 = 60; im[y - hh // 2:y - hh // 2 + hh, x0:x0 + ww, :3] = over(im[y - hh // 2:y - hh // 2 + hh, x0:x0 + ww, :3], tx, tx[..., 3:4] * a)
        tx = text_rgba('KAZUKI MINAMI', 40, fill=(18, 18, 18), track=3); hh, ww = tx.shape[:2]
        im[440 - hh // 2:440 - hh // 2 + hh, 60:60 + ww, :3] = over(im[440 - hh // 2:440 - hh // 2 + hh, 60:60 + ww, :3], tx, tx[..., 3:4])
        cv2.line(im, (60, 470), (w - 60, 470), (.3, .3, .3, 1), 2)
        return im
    return cache('entry', mk)

def S_entry(t, dur=3.5, year_at=0.0, first_at=1.0, foot=('POKÉMON TCG ILLUSTRATION CONTEST 2024', 'OCT 2023 – JAN 2024')):
    c = desk_bg(t).copy() * .9
    for k, (x, y, r, z) in enumerate([(200, 420, -.3, .55), (880, 360, .25, .5), (150, 1350, .2, .6), (930, 1300, -.35, .55)]):
        im = entry_card().copy(); im[..., :3] *= .35
        c, _ = card3d(c, None, x + 15 * math.sin(t + k), y - 25 * t * z, 520 * z, 0, .35, r, img=cv2.resize(im, (int(820 * .5 * z * 2), int(520 * z))), thick=2, shadow=.5)
    c = cv2.GaussianBlur(c, (0, 0), 5)
    # big 2024 behind, outlined, drifting
    yr = text_rgba('2024', 420, track=10); yr = yr.copy(); yr[..., 3] *= .12
    c = put_rgba(c, yr, 540 - 40 * t, 520, eo3(prog(t, year_at, year_at + .35)), scale=lerp(1.3, 1, eo3(prog(t, year_at, year_at + .35))))
    e = eo3(prog(t, .05, .6)); hh = 520
    img = entry_card()
    c, q = card3d(c, None, 540, lerp(1100, 900, e), hh, lerp(.35, -.12, ease(t / dur)), lerp(.25, .08, ease(t / dur)), lerp(-.12, -.04, e), img=img, thick=4, shadow=.7, alpha=min(1, e * 2))
    c = put_stamp(c, 'FIRST TIME', 760, 1100, t, first_at, rot=-14, size=64, col=INK, seed=3)
    c = mhit(c, t, first_at, .5)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# ------------------------------------------------ 5. blank canvas
def ball_sprite(r, seed):
    def mk():
        s = int(r * 2 + 8); im = np.zeros((s, s, 4), np.float32)
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32); d = np.hypot(xx - s / 2, yy - s / 2)
        n = noise(s, s, max(3, int(r / 4)), seed, 2)
        rr = r * (1 + .12 * (n - .5)); a = np.clip(rr - d, 0, 1)
        sh = .62 + .35 * np.clip(1 - np.hypot(xx - s * .38, yy - s * .35) / (r * 1.4), 0, 1) - .25 * np.abs(cv2.Laplacian(n, cv2.CV_32F) * 6)
        im[..., :3] = np.clip(sh, 0, 1)[..., None]; im[..., 3] = a
        return im
    return cache(f'ball{r}{seed}', mk)

BEAT = [(.18, 'boom'), (.46, 'boom'), (.72, 'cha'), (.87, 'chaa')]
def S_blank(t, dur=2.5, q_at=1.2, beat=BEAT, foot=('BLANK PAGE', 'WHAT DO I DRAW?')):
    """Boom - boom - cha - chaa: two big paper balls slam onto the page, two small ones bounce in quick, then the '?'."""
    c = desk_bg(t).copy() * .85
    # camera punch + shake on every hit
    pz = 0.; sk = 0.
    for t0, kind in beat:
        d = t - t0
        if 0 <= d < .35: k = (1 - d / .35) ** 2 * (1. if kind == 'boom' else .5); pz += .06 * k; sk += (26 if kind == 'boom' else 12) * k * math.sin(d * 90)
    pg = paper_tex(900, 1180, 7); img = np.dstack([pg, np.ones(pg.shape[:2], np.float32)])
    c, q = card3d(c, None, 540, 860, 1200 * (1 + pz), .04 * math.sin(t * .7), .22, -.02, img=img, thick=3, shadow=.5)
    if t < beat[0][0] and (t * 2.2) % 1 < .55: cv2.rectangle(c, (536, 700), (546, 800), (.15, .15, .15), -1)
    spots = {'boom': [(330, 1080, 95), (760, 1160, 100)], 'cha': [(520, 1260, 60)], 'chaa': [(650, 1300, 62)]}
    used = {'boom': 0, 'cha': 0, 'chaa': 0}
    for k, (t0, kind) in enumerate(beat):
        x, yl, r = spots[kind][used[kind]]; used[kind] += 1
        fall = .22 if kind == 'boom' else .14
        ts = t0 - fall
        if t < ts: continue
        d = t - ts
        if t < t0: y = lerp(-140, yl, (d / fall) ** 2); sq = 1.
        else:
            dd = t - t0; amp = 70 if kind != 'boom' else 25
            y = yl - abs(math.sin(dd * 14)) * amp * math.exp(-dd * 7); sq = 1 - .25 * math.exp(-dd * 18)
        sp = _rot_sprite(ball_sprite(r, k + 3), d * 240)
        sp = cv2.resize(sp, (int(sp.shape[1] * (2 - sq)), max(4, int(sp.shape[0] * sq))))
        shd = sp.copy(); shd[..., :3] = 0; shd[..., 3] = cv2.GaussianBlur(shd[..., 3], (0, 0), 12) * .5
        c = put_rgba(c, shd, x + 18, yl + 24); c = put_rgba(c, sp, x, y)
        if t >= t0 and kind == 'boom':   # cartoon impact puff lines
            p = prog(t, t0, t0 + .25)
            for a_ in range(8):
                ang = a_ * math.pi / 4; r0 = r + 20 + 70 * p; r1 = r0 + 40 * (1 - p)
                cv2.line(c, (int(x + r0 * math.cos(ang)), int(yl + r0 * math.sin(ang))), (int(x + r1 * math.cos(ang)), int(yl + r1 * math.sin(ang))), (.95, .95, .95), 6, cv2.LINE_AA)
    c = bigtext(c, '?', 540, 760, prog(t, q_at, q_at + .25), size=380)
    c = mhit(c, t, q_at, .5)
    if sk: c = np.roll(np.roll(c, int(sk), 1), int(sk * .5), 0)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

# ------------------------------------------------ 6. art push (photo world on the artwork)
def S_art(t, dur=4.0, path=((0, 1120, 640, 1360, 0), (1.2, 1060, 560, 900, 0), (2.4, 1040, 470, 620, 0), (3.2, 1300, 520, 640, 0), (4.4, 1320, 540, 600, 0)),
          tag_at=.8, foot=('THE WINNING ARTWORK', 'PIKACHU · KAZUKI MINAMI · 2024')):
    k = C.path_at([list(p) for p in path], t)
    c, M = photo_frame('art2.png', k[0], k[1], k[2], k[3])
    c = label(c, 'INSPIRED BY THEIR DOG', 540, 1380, prog(t, tag_at, tag_at + .3), size=34, track=6)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)

# ------------------------------------------------ 8/9. art-frame storm + dive
def frame_tile(seed, h=600, img=None):
    def mk():
        w = int(h * .8); im = np.zeros((h, w, 4), np.float32); im[..., 3] = 1
        im[..., :3] = .05; cv2.rectangle(im, (18, 18), (w - 19, h - 19), (.85, .85, .83, 1), -1)
        ix0, iy0, ix1, iy1 = 70, 70, w - 70, h - 70
        if img is None:
            n = noise(iy1 - iy0, ix1 - ix0, 50, seed, 3); n2 = noise(iy1 - iy0, ix1 - ix0, 12, seed + 5, 2)
            v = .25 + .5 * n + .15 * n2; im[iy0:iy1, ix0:ix1, :3] = v[..., None]
        else:
            a = cv2.imread(A + img)[..., ::-1].astype(np.float32) / 255; ah, aw = a.shape[:2]
            tw, th = ix1 - ix0, iy1 - iy0; s = max(tw / aw, th / ah); a = cv2.resize(a, (int(aw * s) + 1, int(ah * s) + 1))
            ox = (a.shape[1] - tw) // 2 + int(a.shape[1] * .02); oy = (a.shape[0] - th) // 2
            im[iy0:iy1, ix0:ix1, :3] = a[oy:oy + th, ox:ox + tw]
        return im
    return cache(f'ft{seed}{h}{img}', mk)

def frames_layer(c, t, speed=1.0, n=200, seed=4, dim=1.0, hole=0.):
    P = cache(f'fr_p{seed}{n}', lambda: (lambda r: dict(x=r.uniform(-2.2, 2.2, n), y=r.uniform(-3.0, 3.0, n), z=r.uniform(.8, 14, n),
                                                   a=r.uniform(-25, 25, n), w=r.uniform(-40, 40, n), k=r.integers(0, 6, n)))(np.random.default_rng(seed)))
    z = (P['z'] - t * 2.4 * speed) % 14 + .6
    for i in np.argsort(-z):
        zi = z[i]; h = 900 / zi
        if h < 12: continue
        sx = CX + P['x'][i] * 520 / zi * 2.2; sy = CY + P['y'][i] * 520 / zi * 2.2
        if hole and abs(sx - CX) < 300 * hole and abs(sy - CY) < 420 * hole: continue
        if sx < -h or sx > W + h or sy < -h or sy > H + h: continue
        hq = max(12, int(h / 8) * 8)
        sp = cache(f'fr_s{hq}{P["k"][i]}', lambda: cv2.resize(frame_tile(P['k'][i]), (max(4, int(hq * .8)), hq), interpolation=cv2.INTER_AREA))
        sp = _rot_sprite(sp, P['a'][i] + P['w'][i] * t * .3).copy()
        sp[..., :3] *= np.clip(1.15 - zi / 12, .12, 1) * dim
        if h > 140:
            sh = sp.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 10) * .6; c = put_rgba(c, sh, sx + 14, sy + 22)
        c = put_rgba(c, sp, sx, sy)
    return c

def S_frames(t, dur=4.0, counter=(.4, 2.6), n=10000, foot=('10.830 ENTRIES', 'FROM AROUND THE WORLD · 2024')):
    c = C._swarm_bg(t).copy()
    c = frames_layer(c, t + 1.0)
    c = vignette(c, .6)
    e = eo3(prog(t, counter[0], counter[1])); vis = prog(t, counter[0] - .1, counter[0] + .05)
    band = np.exp(-((gy - 1180) / 220) ** 2)[..., None]; c = c * (1 - .6 * band * vis)
    c = bigtext(c, fmt(round(n * e)) + ('+' if e >= 1 else ''), W / 2, 1180, vis, size=160, track=2)
    c = label(c, 'ENTRIES', W / 2, 1300, eo3(prog(t, counter[0] + .2, counter[0] + .5)), size=38, track=10)
    c = grain(c, t, .016)
    return footer(c, *foot)

def S_fdive(t, dur=3.3, win_at=2.0, foot=('GRAND PRIZE', 'POKÉMON TCG ILLUSTRATION CONTEST 2024')):
    c = C._swarm_bg(t).copy()
    c = frames_layer(c, t + 5.0, speed=.5, hole=eo3(prog(t, 0, .5)), dim=.5)
    c = cv2.GaussianBlur(c, (0, 0), 1 + 4 * eo3(prog(t, 0, .6)))
    c = vignette(c, .65)
    c = cartoon_win(c, t, win_at, 'back')
    hh = lerp(500, 1080, eo3(prog(t, 0, 1.0))) * (1 + .05 * eo3(prog(t, win_at, win_at + .3)))
    img = cv2.resize(frame_tile(99, 1100, 'art.png'), (int(hh * .8), int(hh)), interpolation=cv2.INTER_AREA)
    c, q = card3d(c, None, CX, 820, hh, lerp(.5, .03, eo3(prog(t, 0, 1.2))), .03, 0, img=img, thick=14, shadow=.75,
                  sweep=lerp(-.3, 1.3, prog(t, win_at, win_at + .9)))
    if t >= win_at:
        rays = cache('rays', lambda: np.clip(np.cos(np.arctan2(gy - 820, gx - CX) * 18), 0, 1) ** 6)
        rr = rays * np.exp(-np.hypot(gx - CX, gy - 820) / 900) * eo3(prog(t, win_at, win_at + .4))
        c = screen(c, np.dstack([rr * .35] * 3))
    c = cartoon_win(c, t, win_at, 'front')
    c = put_stamp(c, 'GRAND PRIZE', 560, 1330, t, win_at, rot=-8, size=80, col=(.86, .62, .12), seed=7)
    cs_at = win_at + .45
    if t >= cs_at:   # the official ILLUSTRATION CONTEST 2024 logo slams onto the frame corner
        p = eo3(prog(t, cs_at, cs_at + .14)); st = cache('cst', lambda: (lambda x: np.dstack([x[..., 2::-1], x[..., 3:]]).astype(np.float32) / 255)(cv2.imread(A + 'stamp_layer.png', cv2.IMREAD_UNCHANGED)))
        stc = st.copy(); stc[..., 3] = cv2.GaussianBlur(stc[..., 3], (0, 0), 1)
        bd = 30; plate = np.zeros((stc.shape[0] + 2 * bd, stc.shape[1] + 2 * bd, 4), np.float32); plate[..., :3] = .98
        pm = np.zeros(plate.shape[:2], np.float32); cv2.rectangle(pm, (0, 0), (plate.shape[1] - 1, plate.shape[0] - 1), 1., -1); plate[..., 3] = pm
        plate[bd:-bd, bd:-bd, :3] = over(plate[bd:-bd, bd:-bd, :3], stc, stc[..., 3:4])
        plate = _rot_sprite(cv2.resize(plate, None, fx=.62, fy=.62), 9)
        sc = lerp(2.0, 1.0, p); shp = plate.copy(); shp[..., :3] = 0; shp[..., 3] = cv2.GaussianBlur(shp[..., 3], (0, 0), 10) * .8
        c = put_rgba(c, shp, 790, 470, min(1, p * 1.4) * .8, sc); c = put_rgba(c, plate, 780, 455, min(1, p * 1.4), sc)
        c = mhit(c, t, cs_at, .5)
    c = mhit(c, t, win_at)
    c = grain(c, t, .016)
    return footer(c, *foot)

# ------------------------------------------------ 11/12. comment feed (original UI, not a real platform)
COMMENTS = [('@user_1', 'Ofc the winner has pikachu…'), ('@user_2', 'How the h*ll did that Pikachu win'), ('@user_3', 'captured the pose so well')]

def comment_card(user, text, w=960):
    def mk():
        h = 170; im = np.zeros((h, w, 4), np.float32)
        m = np.zeros((h, w), np.float32); cv2.rectangle(m, (20, 0), (w - 21, h - 1), 1., -1); cv2.rectangle(m, (0, 20), (w - 1, h - 21), 1., -1)
        for x, y in [(20, 20), (w - 21, 20), (20, h - 21), (w - 21, h - 21)]: cv2.circle(m, (x, y), 20, 1., -1)
        im[..., 3] = m; im[..., :3] = .13
        cv2.circle(im, (80, 85), 42, (.32, .32, .32, 1), -1)
        u = text_rgba(user, 30, fill=(170, 170, 170), track=1); tx = text_rgba(text, 42)
        for s_, x0, y0 in [(u, 140, 30), (tx, 140, 80)]:
            hh, ww = s_.shape[:2]; ww = min(ww, w - x0 - 10)
            im[y0:y0 + hh, x0:x0 + ww, :3] = over(im[y0:y0 + hh, x0:x0 + ww, :3], s_[:, :ww], s_[:hh, :ww, 3:4])
        return im
    return cache('cm' + user + text, mk)

def feed_bg(t):
    c = np.zeros((H, W, 3), np.float32) + .03
    g = np.exp(-(((gx - 540) / 700) ** 2 + ((gy - 860) / 900) ** 2))[..., None]
    return c + g * .07

SPAM = ['Ofc the winner has pikachu…', 'How the h*ll did that Pikachu win', 'pikachu AGAIN??', 'ofc it’s pikachu', 'really? a pikachu?', 'not pikachu again',
        'rigged lol', 'pikachu always wins', 'how did that win', 'another pikachu…', 'boring pick', 'pikachu = free win']

def S_feed(t, dur=4.2, at=(.2, 2.3, 9), flood=1.2, foot=('RECREATION OF FAN REACTIONS', 'BASED ON COMMENTS REPORTED BY DEXERTO · 2024')):
    """Comment section that turns into a spam flood: cards pile in faster and faster, the feed scrolls, the post sinks."""
    c = feed_bg(t)
    c, _ = card3d(c, 'pika_promo.png', 540, 560 - 120 * prog(t, flood, dur), 640, .0, .05 * math.sin(t), 0, thick=6, shadow=.6)
    c = c * (1 - .45 * prog(t, flood, flood + 1.5))
    rng = np.random.default_rng(21)
    times = [at[0], at[1]] + list(np.cumsum(np.r_[flood, .32 * np.exp(-np.arange(20) * .13)]))
    scroll = 260 * prog(t, flood, dur) ** 1.4
    for k, t0 in enumerate(times):
        if t < t0 or k >= 22: continue
        e = eo3(prog(t, t0, t0 + .22))
        if k < 2: txt, u, x, y, rot, a = SPAM[k], f'@user_{k + 1}', 540, 1030 + k * 200, 0, 1.0
        else:
            txt = SPAM[(k % (len(SPAM) - 2)) + 2] if k % 4 else SPAM[k % 2]; u = f'@user_{rng.integers(10, 99)}'
            x = 540 + rng.uniform(-90, 90); y = rng.uniform(380, 1460); rot = rng.uniform(-6, 6); a = .9
        cc = comment_card(u, txt)
        if rot: cc = _rot_sprite(cc, rot)
        c = put_rgba(c, cc, x + 160 * (1 - e), y - scroll * (k >= 2) - 60 * (1 - e), a * e, lerp(1.15, 1, e))
    if t > flood:   # pile-up jitter
        sh = int(6 * math.sin(t * 70) * prog(t, flood + 1.5, dur)); c = np.roll(c, sh, 0)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)

def S_reply(t, dur=4.3, type_=(.3, 1.4), erase=(1.8, 2.4), card_at=3.25, foot=('NO REPLY', 'THE ANSWER CAME AS A CARD')):
    c = feed_bg(t)
    for k, tx in enumerate(SPAM[:6]):
        c = put_rgba(c, comment_card(f'@user_{k + 1}', tx), 540 + (k % 2) * 40 - 20, 300 + k * 160, .35 * (1 - prog(t, card_at - .4, card_at)))
    # reply box
    box = np.zeros((130, 880, 4), np.float32); box[..., 3] = 1; box[..., :3] = .16; cv2.rectangle(box, (0, 0), (879, 129), (.35, .35, .35, 1), 3)
    full = 'Reply: well, actually…'
    nchar = int(len(full) * prog(t, *type_)) - int(len(full) * prog(t, *erase))
    s = full[:max(0, nchar)] + ('|' if (t * 2.4) % 1 < .55 else ' ')
    tx = text_rgba(s, 38, fill=(220, 220, 220)); hh, ww = tx.shape[:2]; ww = min(ww, 860)
    box[(130 - hh) // 2:(130 - hh) // 2 + hh, 20:20 + ww, :3] = over(box[(130 - hh) // 2:(130 - hh) // 2 + hh, 20:20 + ww, :3], tx[:, :ww], tx[:, :ww, 3:4])
    c = put_rgba(c, box, 540, 1060, 1 - prog(t, card_at - .4, card_at))
    if t >= card_at - .15:   # glitch, then the hidden card spins in
        e = eo3(prog(t, card_at, card_at + .6)); hh = lerp(400, 960, e)
        c, _ = card3d(c, None, 540, 860, hh, lerp(math.pi * 1.0, 0, e), .05, 0, img=hidden_card(int(hh)), thick=8, shadow=.7)
        if t < card_at + .1:
            sh = int(30 * math.sin(t * 200)); c = np.roll(c, sh, 1); c[::6] *= .6
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)

# ------------------------------------------------ 13. reveal: year odometer -> SIR with gold rays
def S_reveal(t, dur=3.4, yr=(0, .55), rev_at=.75, sir_at=1.8, foot=('MEGA RAYQUAZA EX · 138/103', 'SPECIAL ILLUSTRATION RARE · DELTA REIGN')):
    c = bg_studio(t) * .6
    gold = np.array([1.0, .78, .32], np.float32)
    if t < rev_at + .1:
        u = eo3(prog(t, *yr)); n = 2024 + 2 * u
        s = f'{int(round(n))}'
        c = bigtext(c, s, 540, 860 + 60 * math.sin(math.pi * (n % 1)), 1 - prog(t, rev_at - .1, rev_at + .05), size=300, track=8)
        c = label(c, 'TWO YEARS LATER', 540, 1060, prog(t, .05, .3) * (1 - prog(t, rev_at - .1, rev_at + .05)), size=34, track=10)
    if t >= rev_at - .05:
        e = eo3(prog(t, rev_at, rev_at + .5)); hh = lerp(1500, 1120, e)
        f = prog(t, rev_at, rev_at + .35)
        img = rgba('rayq.png', int(hh)) if f >= .5 else hidden_card(int(hh))
        yaw = (1 - f) * math.pi if f >= .5 else -f * math.pi
        rr = cache('rays2', lambda: np.clip(np.cos(np.arctan2(gy - 860, gx - 540) * 14), 0, 1) ** 4) * np.exp(-np.hypot(gx - 540, gy - 860) / 1100)
        rot = np.roll(rr, int(t * 40), 1)
        c = screen(c, rot[..., None] * gold * .55 * e)
        c, _ = card3d(c, None, 540, 860, hh * (1 + .015 * math.sin(t * 2)), yaw + .06 * math.sin(t * 1.3) * e, .03, 0, img=img, thick=12, shadow=.7,
                      glow=tuple(gold * .5), sweep=lerp(-.3, 1.3, prog(t, rev_at + .4, rev_at + 1.4)))
        c = mhit(c, t, rev_at + .18)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# ------------------------------------------------ 14. chase: SIR fan, Rayquaza rises to #1
def S_chase(t, dur=2.0, foot=('DELTA REIGN · NOVEMBER 2026', 'TOP CHASE CARD')):
    c = bg_noir(t) * .85
    lt = math.exp(-((t - .55) / .05) ** 2) + .5 * math.exp(-((t - .7) / .04) ** 2); c = c + lt * .35
    lg = rgba('dr_logo.png', 170); c = put_rgba(c, lg, 540, 345, eo3(prog(t, 0, .3)))
    others = ['golis.png', 'raikou.png', 'golurk.png', 'aarune.png', 'zinnia.png']
    ang = [-28, -14, 0, 14, 28]
    for k, nm in enumerate(others):
        e = eo3(prog(t, .05 * k, .4 + .05 * k)); a = math.radians(ang[k]) * e
        x = 540 + math.sin(a) * 520; y = 980 - math.cos(a) * 140 + 140
        im = rgba(nm, 560).copy(); im[..., :3] *= .45
        c, _ = card3d(c, None, x, y, 560, -a * .6, .1, a, img=im, thick=6, shadow=.5)
    e = eo3(prog(t, .35, .95)); hh = lerp(560, 900, e)
    c, _ = card3d(c, 'rayq.png', 540, lerp(1120, 920, e), hh, .05 * math.sin(t * 2), .04, 0, thick=10, shadow=.75, glow=(.5, .4, .15),
                  sweep=lerp(-.3, 1.3, prog(t, .6, 1.6)))
    c = chip(c, '#1 CHASE', 540, 1420, prog(t, .9, 1.2), size=40)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# ------------------------------------------------ 15. diagonal split 2024 | 2026
def S_dsplit(t, dur=3.7, b_at=1.4, foot=('2024 → 2026', 'SAME ILLUSTRATOR · KAZUKI MINAMI')):
    d = (gx - 540) * .55 + (gy - 900)           # >0 = lower-right half
    mlow = np.clip(d / 3 + .5, 0, 1)[..., None]
    A_ = bg_studio(t) * .9 + .05
    sun = np.exp(-(((gx - 300) / 500) ** 2 + ((gy - 420) / 500) ** 2))[..., None]; A_ = screen(A_, sun * np.array([1, .95, .8]) * .35)
    B_ = bg_noir(t) * .8
    c = A_ * (1 - mlow) + B_ * mlow
    ln = np.exp(-(d / 3) ** 2) * .9; c = screen(c, np.dstack([ln] * 3))
    e1 = eo3(prog(t, 0, .5))
    c, _ = card3d(c, 'pika_promo.png', lerp(200, 400, e1), 680, 700, .22, .04, -.05, thick=8, shadow=.6, alpha=min(1, e1 * 2))
    e2 = eo3(prog(t, b_at, b_at + .5))
    if e2 > 0:
        c, _ = card3d(c, 'rayq.png', lerp(940, 690, e2), 1170, 740, -.22, .04, .05, thick=10, shadow=.7, glow=(.45, .35, .12), alpha=min(1, e2 * 2),
                      sweep=lerp(-.3, 1.3, prog(t, b_at + .3, b_at + 1.3)))
    c = label(c, '2024', 790, 420, e1, size=64, track=8)
    c = label(c, '2026', 230, 1310, e2, size=64, track=8)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)

# ------------------------------------------------ 16. macro glide
def S_macro(t, dur=3.0, swap=1.55, foot=('DIFFERENT STYLE', 'SAME FEELING')):
    if t < swap + .3:
        u = ease(t / (swap + .3))
        c = np.zeros((H, W, 3), np.float32) + .03
        hh = 4400
        c, _ = card3d(c, 'rayq2.png', lerp(760, 330, u), lerp(1820, 1720, u), hh, lerp(.12, -.05, u), lerp(.18, .05, u), .02, thick=0, shadow=0,
                      sweep=lerp(-.2, 1.2, u))
        A1 = c
    if t > swap - .3:
        k = C.path_at([[swap - .3, 1150, 560, 760, 0], [dur + .3, 1030, 480, 600, 0]], t)
        B1, _ = photo_frame('art2.png', *k)
    if t <= swap - .3: c = A1
    elif t >= swap + .3: c = B1
    else: f = ease(prog(t, swap - .3, swap + .3)); c = A1 * (1 - f) + B1 * f
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# ------------------------------------------------ 17. vault: card rises out of the box, box turns
def S_vault(t, dur=5.1, box_at=3.3, foot=('STORM EMERALDA (JP)', 'MEGA EXPANSION PACK · BOX')):
    c = bg_studio(t) * .75
    beam = np.clip(1 - np.abs(gx - 540) / (260 + 60 * math.sin(t)), 0, 1) * np.clip(1 - gy / 1500, 0, 1)
    c = screen(c, np.dstack([beam * .12] * 3))
    zc = eio(prog(t, box_at - .6, box_at + .5))                   # close-up on the box when the card is gone
    bh = lerp(860, 1300, zc) * (1 + .03 * prog(t, box_at + .5, dur)); yaw = .3 * math.sin(t * .7) * (1 - .6 * zc)
    by = lerp(1120, 1000, zc)
    c, _ = card3d(c, 'box.png', 540, by, bh, yaw * .4, lerp(.1, .04, zc), 0, thick=0, shadow=.75, reflect=by + bh / 2 - 10, sweep=lerp(-.3, 1.3, prog(t, box_at, box_at + 1)))
    e = eo3(prog(t, .1, 1.0)); out = 1 - eo3(prog(t, box_at - .5, box_at))
    if out > 0:
        hh = lerp(300, 560, e)
        c, _ = card3d(c, 'rayq.png', 540 + 320 * (1 - out), lerp(1000, 560, e), hh, .1 * math.sin(t * 1.5), .03, lerp(0, .25, 1 - out), thick=8,
                      shadow=.6, glow=(.45, .35, .12), alpha=out)
    c = chip(c, 'STORM EMERALDA (JP)', 540, 1470, prog(t, .3, .6) * (1 - prog(t, box_at - .2, box_at)), size=36)
    c = chip(c, 'READY AT KARD AVENUE', 540, 1470, prog(t, box_at, box_at + .3), size=38)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# ------------------------------------------------ 18. promo card + pre-order chip
def bokeh_bg(t):
    def mk():
        c = np.zeros((H, W, 3), np.float32) + .03; rng = np.random.default_rng(31); m = np.zeros((H, W), np.float32)
        for _ in range(26): cv2.circle(m, (int(rng.uniform(0, W)), int(rng.uniform(0, H))), int(rng.uniform(30, 110)), float(rng.uniform(.2, .6)), -1)
        return c + cv2.GaussianBlur(m, (0, 0), 14)[..., None] * .22
    return np.roll(cache('bokeh', mk), int(t * 18), 0)

def art_bg(t, dim=.45, blur=18, drift=(0, -30)):
    """The winning artwork, huge and out of focus, as the world behind a card (colour from the art itself)."""
    base = cache(f'artbg{blur}', lambda: cv2.GaussianBlur(cv2.resize(cv2.imread(A + 'art.png')[..., ::-1].astype(np.float32) / 255, (int(H * 1.6), int(H * 1.0))), (0, 0), blur))
    x0 = int(base.shape[1] / 2 - W / 2 + drift[0] * t); y0 = int(max(0, min(base.shape[0] - H, base.shape[0] / 2 - H / 2 + drift[1] * t)))
    return base[y0:y0 + H, x0:x0 + W].copy() * dim

def S_hero(t, dur=4.3, img='pika_promo.png', h=(1000, 1120), yaw=(.3, -.08), sweep=(.4, 1.8), chip_at=None, chip_txt='', foot=('', ''), drift=(0, -30)):
    """Card floating in front of its own artwork (blurred, huge), sun rays + pollen, glossy reflection."""
    c = art_bg(t, drift=drift)
    c = rays(c, 880, -120, t, .32, (1, .93, .72))
    p = ease(t / dur)
    c, _ = card3d(c, img, 540, 860, lerp(h[0], h[1], p), lerp(yaw[0], yaw[1], p), lerp(.06, .02, p), .02 * math.sin(t * .8), thick=10, shadow=.75,
                  glow=(.3, .27, .1), sweep=lerp(-.3, 1.3, prog(t, sweep[0], sweep[1])))
    c = dust(c, t, 11, 80, (1, .95, .7), .55, (-14, -22), big=True)
    if chip_at is not None:
        c = chip(c, chip_txt, 540, 1445, prog(t, chip_at, chip_at + .3), size=42); c = flare(c, 540, 1445, .7 * (1 - prog(t, chip_at, chip_at + .4)) * (t >= chip_at)); c = mhit(c, t, chip_at, .35)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

def S_promo(t, dur=2.9, chip_at=.5, foot=('PIKACHU 242/SV-P (JP)', 'ILLUSTRATION CONTEST 2024 PROMO')):
    c = bokeh_bg(t)
    sun = np.exp(-(((gx - 540) / 600) ** 2 + ((gy - 760) / 700) ** 2))[..., None]; c = screen(c, sun * np.array([1, .95, .75]) * .18)
    p = ease(t / dur)
    c, _ = card3d(c, 'pika_jp242.png', 540, 860, lerp(1020, 1120, p), lerp(-.25, .08, p), lerp(.06, .02, p), 0, thick=10, shadow=.7, reflect=860 + 560,
                  sweep=lerp(-.3, 1.3, prog(t, .3, 1.5)))
    c = chip(c, 'PRE-ORDER', 540, 1445, prog(t, chip_at, chip_at + .3), size=42)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# ------------------------------------------------ cinematic helpers
def dust(c, t, seed=1, n=90, col=(1, 1, 1), a=.55, drift=(-12, -28), big=False):
    """Floating motes in a light beam: near ones big + soft (bokeh), far ones small + sharp."""
    P = cache(f'dust{seed}{n}', lambda: np.random.default_rng(seed).uniform([0, 0, .2, 0], [W, H, 1, 6.3], (n, 4)).astype(np.float32))
    m = np.zeros((H, W), np.float32); mb = np.zeros((H // 4, W // 4), np.float32)
    for x, y, z, ph in P:
        xx = (x + drift[0] * t * z + 14 * math.sin(t * .8 + ph)) % W; yy = (y + drift[1] * t * z) % H
        fl = .6 + .4 * math.sin(t * 2 + ph * 3)
        if z > .75 or big: cv2.circle(mb, (int(xx / 4 * 16), int(yy / 4 * 16)), int(max(1, z * (7 if big else 5)) * 16), float(fl * z), -1, cv2.LINE_AA, 4)
        else: cv2.circle(m, (int(xx * 16), int(yy * 16)), int((1 + z * 2) * 16), float(fl), -1, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), 1.0) + cv2.resize(cv2.GaussianBlur(mb, (0, 0), 1.6), (W, H)) * .6
    return screen(c, m[..., None] * np.array(col, np.float32) * a)

def rays(c, x, y, t, k=.35, col=(1, .95, .85), n=11, spin=.05):
    """Volumetric god rays from a light source (soft, slowly turning)."""
    ang = np.arctan2(gy - y, gx - x) + t * spin
    r = cache(f'rayn{n}', lambda: noise(1, 720, 30, 3, 2)[0])
    idx = ((ang + math.pi) / (2 * math.pi) * 719).astype(np.int32) % 720
    v = r[idx] ** 2.5 * np.exp(-np.hypot(gx - x, gy - y) / 1300)
    return screen(c, v[..., None] * np.array(col, np.float32) * k)

def flare(c, x, y, f, col=(1, .9, .7)):
    """Anamorphic horizontal streak + glow on a hit (no full white-out)."""
    if f <= 0: return c
    st = np.exp(-((gy - y) / 6) ** 2) * np.exp(-np.abs(gx - x) / 520) + np.exp(-(((gx - x) / 160) ** 2 + ((gy - y) / 160) ** 2)) * .8
    return screen(c, st[..., None] * np.array(col, np.float32) * f)

def dof(c, k=6):
    """Cheap depth of field: blur top + bottom of frame, keep the focus band sharp."""
    b = cv2.resize(cv2.GaussianBlur(cv2.resize(c, (W // 4, H // 4)), (0, 0), k / 4 + .5), (W, H))
    m = np.clip((np.abs(gy - CY) - 380) / 420, 0, 1)[..., None]
    return c * (1 - m) + b * m

# ------------------------------------------------ 6b. super close parallax on the winning artwork
def S_par(t, dur=4.3, path=((0, 1040, 660, 1420), (4.6, 1330, 640, 1360)), tag_at=.9,
          foot=('THE WINNING ARTWORK · PARALLAX', 'PIKACHU · KAZUKI MINAMI · 2024')):
    """Three planes: far forest (blurred, moves least), Pikachu cut-out (focus), near pollen bokeh (moves most)."""
    def at(tt):
        for a, b in zip(path, path[1:]):
            if tt <= b[0]: u = eio(prog(tt, a[0], b[0])); return [lerp(a[i], b[i], u) for i in (1, 2, 3)]
        return list(path[-1][1:])
    cx, cy, sh = at(t); cx0, cy0, _ = path[0][1:]
    s = H / sh
    def lay(img, depth, scale=1.):
        ss = s * scale; ox = cx + (cx - cx0) * depth; oy = cy + (cy - cy0) * depth
        M = np.float32([[ss, 0, CX - ox * ss], [0, ss, CY - oy * ss]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    bg = cache('par_bg', lambda: cv2.imread(A + 'par_bg.png')[..., ::-1].astype(np.float32) / 255)
    pk = cache('par_pk', lambda: (lambda x: np.dstack([x[..., 2::-1][..., :3], x[..., 3:]]).astype(np.float32) / 255)(cv2.imread(A + 'par_pika.png', cv2.IMREAD_UNCHANGED)))
    far = lay(bg, -.7, .9)
    far = cv2.resize(cv2.GaussianBlur(cv2.resize(far, (W // 3, H // 3)), (0, 0), 3.5), (W, H)) * .92
    p = lay(pk, 0.)
    sh_ = cv2.GaussianBlur(p[..., 3], (0, 0), 25)[..., None]
    c = far * (1 - .45 * np.roll(np.roll(sh_, 30, 0), 20, 1))
    c = over(c, p, p[..., 3:4])
    c = rays(c, 980, -80, t, .28, (1, .93, .7))
    c = dust(c, t, 7, 70, (1, .95, .7), .6, (-20, -10), big=True)
    c = label(c, 'INSPIRED BY THEIR DOG', 540, 1380, prog(t, tag_at, tag_at + .3), size=34, track=6)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

def _post(name, fn):
    def g(t, **kw):
        if name in ('feed', 'reply'):   # the feed lives on a tilted screen plane floating in bokeh
            ft = kw.pop('foot', ('RECREATION OF FAN REACTIONS', 'BASED ON COMMENTS REPORTED BY DEXERTO · 2024') if name == 'feed' else ('NO REPLY', 'THE ANSWER CAME AS A CARD'))
            ui = fn(t, foot=('', ''), **kw)
            q = corners3d(W * .92, H * .92, 540, 900, .16 * math.sin(t * .5 + 1), .14 + .04 * math.sin(t * .7), -.03 + .02 * math.sin(t * .4))
            wp = quad_warp(np.dstack([ui, np.ones((H, W), np.float32)]), q)
            c = bokeh_bg(t) * .9
            sh = cv2.GaussianBlur(wp[..., 3], (0, 0), 40)[..., None]; c = c * (1 - .7 * np.roll(sh, 40, 0))
            c = over(c, wp, wp[..., 3:4])
            c = screen(c, np.dstack([np.exp(-(((gx - 540) / 600) ** 2 + ((gy - 900) / 800) ** 2)) * .08] * 3))
            c = dust(c, t, 9, 60, (.85, .9, 1), .35, big=True)
            return footer(grain(c, t), *ft)
        c = fn(t, **kw); d = kw.get('dur', 3)
        if name in ('sketch', 'binder', 'blank'):
            c = rays(c, 820, -60, t, .22, (1, .96, .88)); c = dust(c, t, 3, 80, (1, .97, .9), .45)
        elif name == 'entry':
            c = rays(c, 300, -100, t, .25); c = dust(c, t, 4, 70, (1, 1, 1), .4); c = flare(c, 760, 1100, .8 * (1 - prog(t, kw.get('first_at', 1), kw.get('first_at', 1) + .5)) * (t >= kw.get('first_at', 1)))
        elif name == 'minami':
            c = dust(c, t, 5, 60, (1, .97, .9), .35)
        elif name in ('frames',):
            c = dust(c, t, 6, 60, (1, 1, 1), .35)
        elif name == 'fdive':
            w = kw.get('win_at', 2); c = flare(c, 540, 820, 1.1 * (1 - prog(t, w, w + .6)) * (t >= w)); c = dust(c, t, 8, 70, (1, .92, .6), .5 * prog(t, w, w + .3))
        elif name in ('feed', 'reply'):
            pass
        elif name == 'reveal':
            r = kw.get('rev_at', .75); c = flare(c, 540, 860, 1.2 * (1 - prog(t, r + .1, r + .8)) * (t >= r + .1)); c = dust(c, t, 12, 90, (1, .85, .45), .6 * prog(t, r, r + .4), big=True)
        elif name == 'chase':
            c = flare(c, 540, 700, .9 * (1 - prog(t, .5, 1.1)) * (t >= .5)); c = dust(c, t, 13, 70, (1, .85, .45), .45)
        elif name == 'dsplit':
            c = dust(c, t, 14, 80, (1, .92, .7), .45)
        elif name == 'macro':
            c = dust(c, t, 15, 80, (1, .88, .55), .5, big=True)
        elif name == 'vault':
            c = dust(c, t, 16, 90, (1, .95, .85), .5); c = flare(c, 540, 700, .7 * (1 - prog(t, .2, .9)) * (t >= .2))
        # punchy impact frames on the key beats
        hits = {'blank': [kw.get('q_at', 1.2)], 'reply': [kw.get('card_at', 3) + .05], 'chase': [.55], 'vault': [kw.get('box_at', 3.3)], 'binder': [kw.get('want_at', 3)]}.get(name, [])
        for h_ in hits: c = mhit(c, t, h_, .45)
        return c
    return g

# ------------------------------------------------ 7. card -> super close parallax on the ILLUSTRATION CONTEST stamp
def _proj(P, cx, cy, yaw, pitch, roll, F=2400.):
    cr, sr = math.cos(roll), math.sin(roll); P = P @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]], np.float32).T
    cy_, sy = math.cos(yaw), math.sin(yaw); P = P @ np.array([[cy_, 0, sy], [0, 1, 0], [-sy, 0, cy_]], np.float32).T
    cp, sp = math.cos(pitch), math.sin(pitch); P = P @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], np.float32).T
    f = F / (F + P[:, 2]); return np.stack([cx + P[:, 0] * f, cy + P[:, 1] * f], 1).astype(np.float32)

def _warp_tex(tex, dst):
    h, w = tex.shape[:2]; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    return cv2.warpPerspective(tex, cv2.getPerspectiveTransform(src, np.asarray(dst, np.float32)), (W, H), flags=cv2.INTER_LINEAR)

def S_stamp(t, dur=4.4, push=(1.3, 2.7), lift=.016, foot=('PIKACHU · SVP 214', 'ILLUSTRATION CONTEST 2024 PROMO')):
    base = cache('p3ns', lambda: (lambda x: np.dstack([x[..., 2::-1], x[..., 3:]]).astype(np.float32) / 255)(cv2.imread(A + 'pika_promo3_nostamp.png', cv2.IMREAD_UNCHANGED)))
    stl = cache('stl', lambda: (lambda x: np.dstack([x[..., 2::-1], x[..., 3:]]).astype(np.float32) / 255)(cv2.imread(A + 'stamp_layer.png', cv2.IMREAD_UNCHANGED)))
    x0, y0, x1, y1 = [int(v) for v in open('stamp_box.txt').read().split()]
    TH, TW = base.shape[:2]
    c = art_bg(t, dim=.4); c = rays(c, 880, -120, t, .3, (1, .93, .72))
    u = eio(prog(t, *push))
    h = lerp(lerp(1000, 1100, prog(t, 0, push[0])), 5000 + 400 * prog(t, push[1], dur), u)
    k = h / TH                                              # texture px -> local units
    scx, scy = ((x0 + x1) / 2 - TW / 2) * k, ((y0 + y1) / 2 - TH / 2) * k
    yaw = lerp(lerp(.30, .05, ease(prog(t, 0, push[0] + .4))), lerp(-.20, .22, ease(prog(t, push[0] + .6, dur))), u)
    pitch = lerp(.06, lerp(.16, -.06, ease(prog(t, push[0] + .6, dur))), u); roll = .02 * math.sin(t * .8)
    # put the stamp centre on the focus point once pushed in
    pc = _proj(np.float32([[scx, scy, -lift * h * u]]), 0, 0, yaw, pitch, roll)[0]
    ccx = lerp(540, 460 - pc[0], u); ccy = lerp(860, 960 - pc[1], u)
    hw = TW * k / 2; hh = TH * k / 2
    card = _proj(np.float32([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]]), ccx, ccy, yaw, pitch, roll)
    sh = _warp_tex(np.dstack([np.zeros((TH // 8, TW // 8, 3), np.float32), np.ones((TH // 8, TW // 8, 1), np.float32)]), card + [30, 44])[..., 3]
    c = c * (1 - .7 * cv2.GaussianBlur(sh, (0, 0), 30)[..., None])
    fc = _warp_tex(base, card); c = over(c, fc, fc[..., 3:4])
    # the stamp, lifted off the card surface (parallax against the card as the camera turns)
    z = -lift * h * u
    sx0, sy0, sx1, sy1 = (x0 - TW / 2) * k, (y0 - TH / 2) * k, (x1 - TW / 2) * k, (y1 - TH / 2) * k
    sq = _proj(np.float32([[sx0, sy0, z], [sx1, sy0, z], [sx1, sy1, z], [sx0, sy1, z]]), ccx, ccy, yaw, pitch, roll)
    sq0 = _proj(np.float32([[sx0, sy0, 0], [sx1, sy0, 0], [sx1, sy1, 0], [sx0, sy1, 0]]), ccx, ccy, yaw, pitch, roll)
    ssh = _warp_tex(np.dstack([np.zeros(stl.shape[:2] + (3,), np.float32), stl[..., 3:]]), sq0 + [14 * u, 22 * u])[..., 3]
    c = c * (1 - .45 * u * cv2.GaussianBlur(ssh, (0, 0), 3 + 8 * u)[..., None])
    st = _warp_tex(stl, sq); c = over(c, st, st[..., 3:4])
    c = screen(c, np.dstack([cv2.GaussianBlur(st[..., 3], (0, 0), 30) * .25 * u] * 3))   # soft glow around the lifted stamp
    if u > .05:   # gentle depth of field: card far from the stamp goes soft
        b = cv2.resize(cv2.GaussianBlur(cv2.resize(c, (W // 2, H // 2)), (0, 0), 1.6), (W, H))
        m = np.clip((np.hypot((gx - 540) / 1.2, gy - 860) - 480) / 500, 0, 1)[..., None] * u
        c = c * (1 - m) + b * m
    c = dust(c, t, 17, 80, (1, .95, .7), .5, (-14, -22), big=True)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

# ================================================= v4: map, cartoon win, dragon storm, scenery split
import json as _json
def _land_polys():
    def mk():
        g = _json.load(open(A + 'ne_110m_land.geojson')); P = []
        for f in g['features']:
            geo = f['geometry']; polys = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
            for poly in polys: P.append(np.array(poly[0], np.float32))
        return P
    return cache('land', mk)

MW_, MH_ = 2400, 1200
def _ll(lon, lat): return (lon + 180) / 360 * MW_, (90 - lat) / 180 * MH_

def map_base(variant):
    """Cartoon map: chunky land with a thick wobbly outline + drop shadow; outline 'boils' between 3 variants."""
    def mk():
        rng = np.random.default_rng(variant + 5)
        img = np.zeros((MH_, MW_, 3), np.float32) + np.array([.07, .075, .085])
        yy, xx = np.mgrid[0:MH_, 0:MW_]
        img += ((np.sin(xx / 9 + np.sin(yy / 40) * 2) > .96) * .03)[..., None]          # cartoon ocean ripples
        land = np.zeros((MH_, MW_), np.uint8); ol = np.zeros((MH_, MW_), np.uint8)
        for p in _land_polys():
            if p[:, 1].min() < -60: continue
            q = np.stack(_ll(p[:, 0], p[:, 1]), 1) + rng.normal(0, 1.6, (len(p), 2))
            q = (q * 4).astype(np.int32)
            cv2.fillPoly(land, [q], 255, cv2.LINE_AA, 2); cv2.polylines(ol, [q], True, 255, 8, cv2.LINE_AA, 2)
        la = land.astype(np.float32)[..., None] / 255; oa = ol.astype(np.float32)[..., None] / 255
        sh = np.roll(np.roll(la, 10, 0), 8, 1)
        img = img * (1 - .6 * sh)
        img = img * (1 - la) + np.array([.86, .85, .82]) * la
        img = img * (1 - oa) + .04 * oa
        return img
    return cache(f'mapb{variant}', mk)

def _land_points(n, seed):
    def mk():
        rng = np.random.default_rng(seed); pts = []
        b = map_base(0); 
        while len(pts) < n:
            x, y = rng.uniform(0, MW_), rng.uniform(MH_ * .12, MH_ * .78)
            if b[int(y), int(x)].mean() > .7: pts.append((x, y))
        return np.array(pts, np.float32)
    return cache(f'lp{n}{seed}', mk)

def pin_sprite(s):
    def mk():
        im = np.zeros((s * 2, s, 4), np.float32); c = s // 2
        cv2.circle(im, (c, c), int(s * .42), (.98, .98, .98, 1), -1, cv2.LINE_AA)
        tri = np.array([[c - s * .3, c + s * .2], [c + s * .3, c + s * .2], [c, s * 1.5]], np.int32); cv2.fillPoly(im, [tri], (.98, .98, .98, 1), cv2.LINE_AA)
        cv2.circle(im, (c, c), int(s * .42), (.05, .05, .05, 1), max(2, s // 10), cv2.LINE_AA)
        cv2.circle(im, (c, c), int(s * .16), (.05, .05, .05, 1), -1, cv2.LINE_AA)
        return im
    return cache(f'pin{s}', mk)

def S_map(t, dur=4.1, counter=(.5, 2.3), n=10000, foot=('10.830 ENTRIES', 'FROM AROUND THE WORLD · 2024')):
    c = np.zeros((H, W, 3), np.float32) + .05
    var = int(t * 8) % 3; base = map_base(var)
    zoom = lerp(1.0, 1.16, eio(t / dur)); sh = MH_ * .78 / zoom            # visible map height
    cxm = lerp(MW_ * .30, MW_ * .78, eio(t / dur)); cym = MH_ * .45      # pan west -> east, ending on Japan
    s = 900 / sh; M = np.float32([[s, 0, 540 - cxm * s], [0, s, 760 - cym * s]])
    mp_ = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(.07, .075, .085))
    band = ((gy > 330) & (gy < 1180)).astype(np.float32); band = cv2.GaussianBlur(band, (0, 0), 30)[..., None]
    c = c * (1 - band) + mp_ * band
    # pins pop everywhere, papers fly to Japan along dashed arcs
    P = _land_points(48, 3); tk = np.array(_ll(139.7, 35.7))
    tx, ty = tk[0] * s + M[0, 2], tk[1] * s + M[1, 2]
    for i, (x, y) in enumerate(P):
        t0 = counter[0] + i * (counter[1] - counter[0]) / len(P)
        if t < t0: continue
        sx, sy = x * s + M[0, 2], y * s + M[1, 2]
        e = prog(t, t0, t0 + .25); bounce = 1 + .35 * math.sin(math.pi * e) * (1 - e)
        c = put_rgba(c, pin_sprite(34), sx, sy - 30 * bounce, min(1, e * 3), bounce)
        f = prog(t, t0 + .15, t0 + .95)
        if 0 < f < 1:
            mx, my = (sx + tx) / 2, min(sy, ty) - 160
            for k in range(0, 10):
                u = k / 10 * f
                px = (1 - u) ** 2 * sx + 2 * (1 - u) * u * mx + u * u * tx; py = (1 - u) ** 2 * sy + 2 * (1 - u) * u * my + u * u * ty
                if k % 2 == 0: cv2.circle(c, (int(px), int(py)), 3, (.9, .9, .9), -1, cv2.LINE_AA)
            px = (1 - f) ** 2 * sx + 2 * (1 - f) * f * mx + f * f * tx; py = (1 - f) ** 2 * sy + 2 * (1 - f) * f * my + f * f * ty
            pp = np.zeros((30, 24, 4), np.float32); pp[..., :3] = .98; pp[..., 3] = 1; pp[3:6, 4:20, :3] = .5; pp[10:13, 4:16, :3] = .6
            c = put_rgba(c, _rot_sprite(pp, f * 360), px, py)
    # Japan glows as entries land
    g = np.exp(-(((gx - tx) / 60) ** 2 + ((gy - ty) / 60) ** 2)) * prog(t, counter[0] + .5, counter[1])
    c = screen(c, g[..., None] * np.array([1, .9, .6]) * .9)
    c = label(c, 'JAPAN', tx, ty + 70, prog(t, counter[1] - .3, counter[1]), size=26, track=6)
    e = eo3(prog(t, counter[0], counter[1])); vis = prog(t, counter[0] - .1, counter[0] + .05)
    c = bigtext(c, fmt(round(n * e)) + ('+' if e >= 1 else ''), W / 2, 1270, vis, size=150, track=2)
    c = label(c, 'ENTRIES', W / 2, 1385, eo3(prog(t, counter[0] + .2, counter[0] + .5)), size=38, track=10)
    if e >= 1: c = mhit(c, t, counter[1], .35)
    c = dust(c, t, 6, 50, (1, 1, 1), .3)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

# --- cartoon 2D bits for the win
def starburst(c, x, y, r0, r1, n, rot, col, a):
    ang = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False) + rot
    rr = np.where(np.arange(2 * n) % 2 == 0, r1, r0)
    pts = np.stack([x + rr * np.cos(ang), y + rr * np.sin(ang)], 1).astype(np.int32)
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1., cv2.LINE_AA)
    o = np.zeros((H, W), np.float32); cv2.polylines(o, [pts], True, 1., 10, cv2.LINE_AA)
    c = c * (1 - m[..., None] * a) + np.array(col) * m[..., None] * a
    return c * (1 - o[..., None] * a) + .04 * o[..., None] * a

def sparkle(c, x, y, s, a):
    if a <= 0 or s < 2: return c
    pts = np.array([[x, y - s], [x + s * .22, y - s * .22], [x + s, y], [x + s * .22, y + s * .22], [x, y + s], [x - s * .22, y + s * .22], [x - s, y], [x - s * .22, y - s * .22]], np.int32)
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1., cv2.LINE_AA); cv2.polylines(m, [pts], True, 1., 4, cv2.LINE_AA)
    return c * (1 - m[..., None] * a) + np.array([1, .95, .7]) * m[..., None] * a

def cartoon_win(c, t, at, layer='back'):
    if t < at: return c
    d = t - at
    if layer == 'back':
        e = eo3(prog(d, 0, .25))
        c = starburst(c, 540, 820, 360 * e, 640 * e, 16, d * .6, (.95, .78, .22), .95)
        c = starburst(c, 540, 820, 300 * e, 520 * e, 16, -d * .9 + .2, (.99, .92, .55), .9)
        hd = cache('halftone', lambda: (np.sin(gx / 7) * np.sin(gy / 7) > .45).astype(np.float32))
        c = c * (1 - hd[..., None] * .12 * e)
        return c
    rng = np.random.default_rng(4)
    for k in range(12):   # cartoon sparkles pop around the frame
        t0 = rng.uniform(0, .9); x = rng.choice([rng.uniform(80, 300), rng.uniform(780, 1000)]); y = rng.uniform(250, 1350)
        p = prog(d, t0, t0 + .5); c = sparkle(c, x, y, 46 * math.sin(math.pi * p) * rng.uniform(.6, 1.2), 1. if 0 < p < 1 else 0)
    for k in range(40):   # cartoon confetti
        x0 = rng.uniform(0, W); v = rng.uniform(500, 900); r = rng.uniform(0, 6.3); w_ = rng.uniform(14, 26)
        y = -60 + v * d + 40 * math.sin(d * 4 + r); x = x0 + 50 * math.sin(d * 3 + r)
        if y > H: continue
        col = [(.95, .78, .22), (.98, .98, .98), (.12, .12, .12)][k % 3]
        rect = cv2.boxPoints(((x, y), (w_, w_ * .45 * abs(math.cos(d * 6 + r)) + 3), math.degrees(d * 5 + r))).astype(np.int32)
        cv2.fillPoly(c, [rect], col, cv2.LINE_AA); cv2.polylines(c, [rect], True, (.03, .03, .03), 2, cv2.LINE_AA)
    return c

# --- dragon storm (shots 13-15): storm clouds, lightning, the card art as a looming b/w texture
def clouds(t, speed=1.0, tint=(.55, .62, .55), dark=.12):
    L1 = cache('cl1', lambda: noise(H * 2, W, 260, 41, 4)); L2 = cache('cl2', lambda: noise(H * 2, W, 120, 42, 4))
    o1 = int(t * 260 * speed) % H; o2 = int(t * 520 * speed) % H
    a = L1[H - o1:2 * H - o1] if o1 else L1[H:]; b = L2[H - o2:2 * H - o2] if o2 else L2[H:]
    v = np.clip((a * .65 + b * .5) - .35, 0, 1) ** 1.3
    return np.dstack([v * tint[0], v * tint[1], v * tint[2]]).astype(np.float32) * .7 + dark * .3

def bolt(c, x0, y0, x1, y1, f, seed, width=5):
    if f <= 0: return c
    rng = np.random.default_rng(seed); n = 14; pts = [(x0, y0)]
    for i in range(1, n):
        u = i / n; pts.append((lerp(x0, x1, u) + rng.normal(0, 40), lerp(y0, y1, u) + rng.normal(0, 12)))
    pts.append((x1, y1)); pts = np.array(pts, np.int32)
    m = np.zeros((H, W), np.float32); cv2.polylines(m, [pts], False, 1., width, cv2.LINE_AA)
    g = cv2.GaussianBlur(m, (0, 0), 18) * 3
    return screen(c, (m + g)[..., None] * np.array([.85, 1, .9]) * f)

def dragon_tex():
    def mk():
        im = cv2.imread(A + 'rayq.png')[..., ::-1].astype(np.float32) / 255
        h, w = im.shape[:2]; art = im[int(h * .1):int(h * .52), int(w * .05):int(w * .95)]
        g = art @ np.array([.3, .59, .11], np.float32); g = np.clip((g - .35) * 2.2 + .4, 0, 1)
        return cv2.GaussianBlur(cv2.resize(g, (int(W * 1.6), int(W * 1.6 * g.shape[0] / g.shape[1]))), (0, 0), 2)
    return cache('dtex', mk)

def S_dragon(t, dur=3.4, rev_at=.8, foot=('MEGA RAYQUAZA EX · 138/103', 'SPECIAL ILLUSTRATION RARE · DELTA REIGN')):
    gold = np.array([1.0, .8, .35], np.float32); green = np.array([.45, 1, .6], np.float32)
    c = clouds(t, 1.0 - .7 * prog(t, rev_at, rev_at + .6))
    # looming dragon (b/w texture of the card art) lit by lightning
    lt = max(math.exp(-((t - .35) / .05) ** 2), .7 * math.exp(-((t - .6) / .04) ** 2), math.exp(-((t - rev_at) / .06) ** 2))
    dt = dragon_tex(); dh, dw = dt.shape; y0 = int(lerp(-200, 120, eio(t / dur)))
    lay = np.zeros((H, W), np.float32); xs = (dw - W) // 2
    ys0, ye0 = max(0, y0), min(H, y0 + dh); lay[ys0:ye0] = dt[ys0 - y0:ye0 - y0, xs:xs + W]
    c = screen(c, lay[..., None] * (.10 + .75 * lt) * np.array([.8, .95, .85]))
    c = bolt(c, 260, -50, 470, 900, math.exp(-((t - .35) / .05) ** 2) * 1.2, 3)
    c = bolt(c, 900, -50, 700, 1000, math.exp(-((t - .6) / .04) ** 2) * 1.2, 7)
    c = c + lt * .18
    # year odometer before the reveal
    if t < rev_at:
        u = eo3(prog(t, 0, .45)); c = bigtext(c, str(int(round(2024 + 2 * u))), 540, 860, 1 - prog(t, rev_at - .15, rev_at), size=300, track=8)
        c = label(c, 'TWO YEARS LATER', 540, 1060, prog(t, .05, .3) * (1 - prog(t, rev_at - .15, rev_at)), size=34, track=10)
    if t >= rev_at - .05:
        e = eo3(prog(t, rev_at, rev_at + .45)); hh = lerp(2400, 1120, e)
        sw = (np.sin(np.arctan2(gy - 860, gx - 540) * 3 - t * 5 + np.hypot(gx - 540, gy - 860) / 90) * .5 + .5) ** 6 * np.exp(-np.hypot(gx - 540, gy - 860) / 650)
        c = screen(c, sw[..., None] * green * .55 * e)                      # energy vortex
        rr = cache('rays2', lambda: np.clip(np.cos(np.arctan2(gy - 860, gx - 540) * 14), 0, 1) ** 4) * np.exp(-np.hypot(gx - 540, gy - 860) / 1100)
        c = screen(c, np.roll(rr, int(t * 40), 1)[..., None] * gold * .55 * e)
        c, _ = card3d(c, 'rayq.png', 540, 860, hh * (1 + .015 * math.sin(t * 2)), .08 * math.sin(t * 1.3) * e, .03 + .3 * (1 - e), 0, thick=12, shadow=.7,
                      glow=tuple(gold * .55), sweep=lerp(-.3, 1.3, prog(t, rev_at + .4, rev_at + 1.4)), alpha=min(1, e * 3))
        c = mhit(c, t, rev_at + .12)
        c = flare(c, 540, 860, 1.2 * (1 - prog(t, rev_at + .1, rev_at + .8)) * (t >= rev_at + .1))
    c = dust(c, t, 12, 90, (1, .85, .45), .5, (-8, 60), big=True)                 # embers falling past
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

def ribbon(c, t, k=1.):
    """Green-gold energy serpent spiralling around the frame (generic energy trail)."""
    N = 90; u = np.linspace(0, 1, N); ph = t * 2.4
    xs = 540 + 420 * np.sin(u * 7.5 + ph) * (0.6 + .4 * u); ys = 1500 - u * 1350 + 60 * np.sin(u * 13 + ph * 1.3)
    m = np.zeros((H // 2, W // 2), np.float32)
    for i in range(N - 1):
        w_ = int((6 + 34 * math.sin(math.pi * u[i])) / 2)
        cv2.line(m, (int(xs[i] / 2), int(ys[i] / 2)), (int(xs[i + 1] / 2), int(ys[i + 1] / 2)), float(.4 + .6 * u[i]), max(1, w_), cv2.LINE_AA)
    m = cv2.resize(m, (W, H)); g = cv2.GaussianBlur(m, (0, 0), 22)
    sc = (np.sin(gy / 9 + gx / 13 - t * 20) > .3).astype(np.float32) * .35 + .65         # scale texture
    return screen(c, (m * sc)[..., None] * np.array([.55, 1, .6]) * .8 * k + g[..., None] * np.array([1, .85, .4]) * .6 * k)

def S_chase2(t, dur=2.0, foot=('DELTA REIGN · NOVEMBER 2026', 'TOP CHASE CARD')):
    c = clouds(t, .5, (.45, .55, .48))
    lt = math.exp(-((t - .55) / .05) ** 2) + .5 * math.exp(-((t - .7) / .04) ** 2); c = c + lt * .3
    c = bolt(c, 180, -40, 380, 700, math.exp(-((t - .55) / .05) ** 2), 11)
    c = ribbon(c, t, .35 + .65 * prog(t, .2, .8))
    lg = rgba('dr_logo.png', 170); c = put_rgba(c, lg, 540, 345, eo3(prog(t, 0, .3)))
    others = ['golis.png', 'raikou.png', 'golurk.png', 'aarune.png', 'zinnia.png']; ang = [-28, -14, 0, 14, 28]
    for k, nm in enumerate(others):
        e = eo3(prog(t, .05 * k, .4 + .05 * k)); a = math.radians(ang[k]) * e
        im = rgba(nm, 560).copy(); im[..., :3] *= .42
        c, _ = card3d(c, None, 540 + math.sin(a) * 520, 980 - math.cos(a) * 140 + 140, 560, -a * .6, .1, a, img=im, thick=6, shadow=.5)
    e = eo3(prog(t, .35, .95)); hh = lerp(560, 900, e)
    c, _ = card3d(c, 'rayq.png', 540, lerp(1120, 920, e), hh, .05 * math.sin(t * 2), .04, 0, thick=10, shadow=.75, glow=(.5, .45, .15), sweep=lerp(-.3, 1.3, prog(t, .6, 1.6)))
    c = ribbon(c, t + .7, .5 * prog(t, .5, 1.0))                                    # second pass wraps in front
    c = chip(c, '#1 CHASE', 540, 1420, prog(t, .9, 1.2), size=40)
    c = mhit(c, t, .55, .5); c = flare(c, 540, 700, .9 * (1 - prog(t, .5, 1.1)) * (t >= .5))
    c = dust(c, t, 13, 70, (1, .85, .45), .45)
    c = grain(vignette(c, .55), t)
    return footer(c, *foot)

def S_scenery(t, dur=3.7, b_at=1.4, foot=('2024 → 2026', 'SAME ILLUSTRATOR · KAZUKI MINAMI')):
    """Diagonal split as two worlds: a sunny garden afternoon (the Pikachu art) | a storm sky with the dragon."""
    d = (gx - 540) * .55 + (gy - 900); mlow = np.clip(d / 3 + .5, 0, 1)[..., None]
    A_ = art_bg(t, dim=.75, blur=10, drift=(-20, -10)); A_ = rays(A_, 250, 150, t, .4, (1, .93, .7)); A_ = dust(A_, t, 21, 60, (1, .95, .7), .55, (-10, -15), big=True)
    e2 = eo3(prog(t, b_at - .2, b_at + .4))
    B_ = clouds(t, .35, (.45, .55, .5))
    dt = dragon_tex(); lay = np.zeros((H, W), np.float32); y0 = 700; dh = dt.shape[0]; xs = (dt.shape[1] - W) // 2
    lay[y0:min(H, y0 + dh)] = dt[:min(H, y0 + dh) - y0, xs:xs + W]
    lt = math.exp(-((t - b_at) / .06) ** 2)
    B_ = screen(B_, lay[..., None] * (.12 + .6 * lt) * e2 * np.array([.8, .95, .85]))
    B_ = bolt(B_, 900, 900, 760, 1700, lt * 1.2, 5)
    for k in range(60):   # rain
        rx = (k * 97 + t * 900) % W; ry = (k * 211 + t * 2200) % H
        cv2.line(B_, (int(rx), int(ry)), (int(rx - 8), int(ry + 40)), (.55, .6, .58), 1, cv2.LINE_AA)
    c = A_ * (1 - mlow) + B_ * mlow
    ln = np.exp(-(d / 3) ** 2) * .9; c = screen(c, np.dstack([ln] * 3))
    e1 = eo3(prog(t, 0, .5))
    c, _ = card3d(c, 'pika_promo.png', lerp(200, 400, e1), 680, 700, .22, .04, -.05, thick=8, shadow=.6, alpha=min(1, e1 * 2))
    if e2 > 0:
        c, _ = card3d(c, 'rayq.png', lerp(940, 690, e2), 1170, 740, -.22, .04, .05, thick=10, shadow=.7, glow=(.45, .35, .12), alpha=min(1, e2 * 2),
                      sweep=lerp(-.3, 1.3, prog(t, b_at + .3, b_at + 1.3)))
    c = label(c, '2024', 790, 420, e1, size=64, track=8); c = label(c, '2026', 230, 1310, e2, size=64, track=8)
    c = grain(vignette(c, .5), t)
    return footer(c, *foot)

# ================================================= v5: desk-POV hook (speed sketch -> SUBMIT -> doodle yawns + colours -> phone ping -> binder)
DPW, DPH = 1700, 2500                       # desk plane (px)
SX0, SY0, SW_, SH_ = 400, 560, 900, 1180     # sheet on the desk

def desk_plane():
    def mk():
        n = noise(DPH, DPW, 240, 61, 3); wood = cv2.resize(cv2.resize(noise(DPH, DPW, 30, 62, 2), (DPW, 60)), (DPW, DPH))
        im = np.dstack([.10 + .05 * n + .04 * wood, .095 + .045 * n + .035 * wood, .09 + .04 * n + .03 * wood]).astype(np.float32)
        def shadowed(poly_fn, col, blur=14, off=(14, 20)):
            m = np.zeros((DPH, DPW), np.float32); poly_fn(m, 1.); sh = cv2.GaussianBlur(np.roll(np.roll(m, off[1], 0), off[0], 1), (0, 0), blur)
            nonlocal_im[0] = nonlocal_im[0] * (1 - .55 * sh[..., None]); nonlocal_im[0] = nonlocal_im[0] * (1 - m[..., None]) + np.array(col) * m[..., None]
        nonlocal_im = [im]
        # pencils (generic), eraser, phone face-up (dark), binder corner
        for k, (x, y, a) in enumerate([(200, 900, 1.25), (250, 1250, 1.38)]):
            def pen(m, v, x=x, y=y, a=a):
                d = np.array([math.cos(a), math.sin(a)]) * 330; p0 = np.array([x, y]) - d; p1 = np.array([x, y]) + d
                cv2.line(m, tuple(p0.astype(int)), tuple(p1.astype(int)), v, 30, cv2.LINE_AA)
            shadowed(pen, (.78, .76, .72) if k == 0 else (.32, .32, .33))
            tip = np.array([x, y]) + np.array([math.cos(a), math.sin(a)]) * 360
            cv2.circle(nonlocal_im[0], tuple(tip.astype(int)), 12, (.12, .12, .12), -1, cv2.LINE_AA)
        shadowed(lambda m, v: cv2.rectangle(m, (150, 1700), (330, 1790), v, -1), (.86, .86, .84))
        shadowed(lambda m, v: cv2.rectangle(m, (1330, 1500), (1640, 2120), v, -1), (.05, .05, .055))        # phone
        shadowed(lambda m, v: cv2.rectangle(m, (1330, 120), (1760, 560), v, -1), (.13, .13, .14))           # binder corner
        for y in (200, 330, 460): cv2.circle(nonlocal_im[0], (1370, y), 16, (.55, .55, .55), -1, cv2.LINE_AA)
        return nonlocal_im[0]
    return cache('deskplane', mk)

def coloured_art():
    def mk():
        im = cv2.imread(A + 'art.png')[..., ::-1].astype(np.float32) / 255; m = cv2.imread(A + 'pika_mask.png', 0).astype(np.float32) / 255
        return np.dstack([im[20:580, 370:1010], m[20:580, 370:1010]])
    return cache('colart', mk)

def live_sheet(p, yawn=0., colour=0., circles=1., hatch=0., t=0.):
    """Sheet with construction circles -> line art (p) -> hatching; optional yawn wiggle and colour wipe from the real art."""
    w, h = SW_, SH_; pap = paper_tex(w, h); e, order = lineart()
    s_ = min((w - 120) / e.shape[1], (h - 260) / e.shape[0]); eh, ew = int(e.shape[0] * s_), int(e.shape[1] * s_)
    E = cv2.resize(e, (ew, eh)); OR = cv2.resize(order, (ew, eh)); y0, x0 = (h - eh) // 2 - 40, (w - ew) // 2
    vis = E * np.clip((p * 1.08 - OR) / .04, 0, 1)
    if yawn:   # line art stretches its mouth/head up and back, like the yawn in the artwork
        yy, xx = np.mgrid[0:eh, 0:ew].astype(np.float32); cxh, cyh = ew * .28, eh * .32
        wgt = np.exp(-(((xx - cxh) / (ew * .22)) ** 2 + ((yy - cyh) / (eh * .2)) ** 2)) * yawn
        vis = cv2.remap(vis, xx + 0 * wgt, yy + 22 * wgt * math.sin(t * 9), cv2.INTER_LINEAR)
    im = np.dstack([pap, np.ones((h, w), np.float32)]); reg = im[y0:y0 + eh, x0:x0 + ew, :3]
    if circles > 0:
        g = np.zeros((eh, ew), np.float32)
        for (cx_, cy_, r_) in [(.28, .32, .2), (.4, .7, .3), (.78, .45, .16)]:
            cv2.circle(g, (int(cx_ * ew), int(cy_ * eh)), int(r_ * ew), 1., 2, cv2.LINE_AA)
        cv2.line(g, (int(.28 * ew), int(.05 * eh)), (int(.4 * ew), int(.98 * eh)), 1., 2, cv2.LINE_AA)
        reg[:] = reg * (1 - g[..., None] * .35 * circles)
    if hatch > 0:
        yy, xx = np.mgrid[0:eh, 0:ew]; hm = ((xx + yy) % 14 < 2).astype(np.float32) * cv2.resize(coloured_art()[..., 3], (ew, eh))
        hm *= (xx < ew * hatch * 1.2)
        reg[:] = reg * (1 - hm[..., None] * .18)
    if colour > 0:
        ca = cv2.resize(coloured_art(), (ew, eh)); yy, xx = np.mgrid[0:eh, 0:ew].astype(np.float32)
        wipe = np.clip(((xx / ew + yy / eh) / 2 - (colour * 1.3 - .15)) / -.08, 0, 1)
        a = ca[..., 3:4] * wipe[..., None]; reg[:] = reg * (1 - a) + ca[..., :3] * a
        edge = np.exp(-(((xx / ew + yy / eh) / 2 - (colour * 1.3 - .15)) / .015) ** 2) * ca[..., 3] * (colour < 1)
        reg[:] = 1 - (1 - reg) * (1 - edge[..., None] * .8)
    reg[:] = reg * (1 - vis[..., None] * .82) + np.array([.16, .16, .17]) * vis[..., None] * .82
    return im

def phone_screen(plane, lit, txt_a):
    if lit <= 0: return plane
    x0, y0, x1, y1 = 1350, 1520, 1620, 2100
    plane[y0:y1, x0:x1] = plane[y0:y1, x0:x1] * (1 - lit) + np.array([.16, .17, .19]) * lit
    if txt_a > 0:
        cv2.rectangle(plane, (x0 + 16, y0 + 160), (x1 - 16, y0 + 330), (.92, .92, .92), -1)
        for k, ww in enumerate([200, 160, 120]): cv2.rectangle(plane, (x0 + 34, y0 + 190 + k * 40), (x0 + 34 + ww, y0 + 206 + k * 40), (.35, .35, .35), -1)
    return plane

def desk_frame(t, sheet, cam, phone=(0, 0)):
    plane = desk_plane().copy()
    plane[SY0:SY0 + SH_, SX0:SX0 + SW_] = plane[SY0:SY0 + SH_, SX0:SX0 + SW_] * (1 - sheet[..., 3:4]) + sheet[..., :3] * sheet[..., 3:4]
    plane = phone_screen(plane, *phone)
    # lamp light pool on the plane
    yy, xx = cache('dpg', lambda: np.mgrid[0:DPH, 0:DPW].astype(np.float32))
    lamp = cache('dlamp', lambda: np.exp(-(((xx - 820) / 900) ** 2 + ((yy - 1100) / 1100) ** 2))[..., None])
    plane = plane * (.45 + .75 * lamp)
    k, cx, cy, yaw, pitch, roll, fx, fy = cam   # fx,fy = plane point that sits on the focus point
    q = corners3d(DPW * k, DPH * k, 0, 0, yaw, pitch, roll)
    # move so the plane point (fx, fy) lands at (cx, cy)
    u, v = fx / DPW, fy / DPH
    top = q[0] + (q[1] - q[0]) * u; bot = q[3] + (q[2] - q[3]) * u; pt = top + (bot - top) * v
    q = q + (np.array([cx, cy]) - pt)
    c = np.zeros((H, W, 3), np.float32) + .02
    wp = quad_warp(np.dstack([plane, np.ones((DPH, DPW), np.float32)]), q.astype(np.float32))
    return over(c, wp, wp[..., 3:4])

def S_hookA(t, dur=1.25, foot=('ILLUSTRATOR STORY', 'KAZUKI MINAMI · POKÉMON TCG')):
    """Desk POV at night + speed-sketch timelapse (circles -> lines -> hatching), x16 tag."""
    u = ease(t / dur); p = eo3(prog(t, .1, dur * .8))
    sh = live_sheet(p, circles=1 - prog(t, dur * .5, dur * .8), hatch=prog(t, dur * .6, dur))
    cam = (lerp(.66, .78, u), 540, 900, lerp(-.18, -.05, u), lerp(.58, .45, u), lerp(.08, .02, u), 850, lerp(1300, 1150, u))
    c = desk_frame(t, sh, cam)
    c = rays(c, 900, -100, t, .18, (1, .95, .85))
    # timelapse UI
    c = label(c, 'SPEED SKETCH', 265, 330, 1., size=34, track=4)
    if (t * 3) % 1 < .6: cv2.circle(c, (78, 330), 12, (.9, .25, .2), -1, cv2.LINE_AA)
    c = dust(c, t, 3, 60, (1, .97, .9), .35)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

def S_hookB(t, dur=4.94, submit=.12, yawn=(.5, 1.05), wipe=(1.0, 1.6), ping=(1.6, 2.4), flip_at=2.45, want_at=3.3,
            foot=('ONE CARD EVERYONE WANTS', 'BUT WHICH ONE?')):
    if t >= flip_at:   # sheet lifts off the desk, flips into the hidden card and drops into the binder (no cut: desk fades out underneath)
        tb = t - flip_at
        bg = None
        if tb < .46:   # the desk stays underneath (empty spot where the sheet was), slowly dimming into the binder's backdrop
            u_ = ease(flip_at / flip_at); cam = (.74, 540, 860, .04, .3, .02 * math.sin(flip_at), 980, 1300)
            empty = np.zeros((SH_, SW_, 4), np.float32)
            bg = desk_frame(flip_at, empty, cam, (1, 1)) * (1 - .5 * prog(tb, 0, .46)) + desk_bg(t) * .5 * prog(tb, 0, .46)
        return S_binder(tb, dur=dur - flip_at, flip=(.12, .42), drop=(.46, .98), want_at=want_at - flip_at, foot=foot, coloured=True, start_h=845, start_y=822, start_x=442, bgimg=bg)
    u = ease(t / flip_at)
    yw = prog(t, *yawn) * (1 - prog(t, yawn[1] - .1, yawn[1]))
    sh = live_sheet(1., yawn=yw, colour=eio(prog(t, *wipe)), circles=0, hatch=1, t=t)
    lit = prog(t, ping[0], ping[0] + .15)
    cam = (lerp(.78, .74, u), 540, lerp(900, 860, u), lerp(-.05, .04, u), lerp(.45, .3, u), .02 * math.sin(t), lerp(850, 980, prog(t, ping[0] - .2, ping[1])), lerp(1150, 1300, prog(t, ping[0] - .2, ping[1])))
    c = desk_frame(t, sh, cam, (lit, lit))
    c = rays(c, 900, -100, t, .18, (1, .95, .85))
    c = put_stamp(c, 'SUBMIT ✓'.replace('✓', ''), 760, 1240, t, submit, rot=-10, size=60, col=INK, seed=9) if t < ping[1] else c
    if t >= submit: c = mhit(c, t, submit, .35)
    # notification banner (illustrative)
    e = eo3(prog(t, ping[0], ping[0] + .3)) * (1 - prog(t, flip_at - .15, flip_at))
    if e > 0:
        bw_, bh_ = 900, 170; ban = np.zeros((bh_, bw_, 4), np.float32); m = np.zeros((bh_, bw_), np.float32)
        cv2.rectangle(m, (30, 0), (bw_ - 31, bh_ - 1), 1., -1); cv2.rectangle(m, (0, 30), (bw_ - 1, bh_ - 31), 1., -1)
        for x_, y_ in [(30, 30), (bw_ - 31, 30), (30, bh_ - 31), (bw_ - 31, bh_ - 31)]: cv2.circle(m, (x_, y_), 30, 1., -1, cv2.LINE_AA)
        ban[..., :3] = .96; ban[..., 3] = m
        cv2.rectangle(ban, (34, 40), (124, 130), (.08, .08, .08, 1), -1)
        for txt, sz, y_, col in [('NEW NOTIFICATION · NOW', 22, 48, (120, 120, 120)), ('Your drawing is now', 38, 92, (15, 15, 15)), ('a Pokémon card!', 38, 132, (15, 15, 15))]:
            tx = _tight(text_rgba(txt, sz, fill=col)); hh_, ww_ = tx.shape[:2]
            ban[y_ - hh_ // 2:y_ - hh_ // 2 + hh_, 150:150 + ww_, :3] = over(ban[y_ - hh_ // 2:y_ - hh_ // 2 + hh_, 150:150 + ww_, :3], tx, tx[..., 3:4])
        sh_ = ban.copy(); sh_[..., :3] = 0; sh_[..., 3] = cv2.GaussianBlur(sh_[..., 3], (0, 0), 16) * .7
        y = lerp(160, 400, e); c = put_rgba(c, sh_, 540, y + 14, e); c = put_rgba(c, ban, 540, y, e)
        c = label(c, 'ILLUSTRATION', 540, y + 115, e * .8, size=18, track=6)
    c = dust(c, t, 3, 60, (1, .97, .9), .35)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

# ================================================= v5: shot 5 - idea sticky notes slap on the beat (boom, boom, cha, chaa, ???)
def note_img(text, size=420, seed=0, shade=.94):
    def mk():
        im = np.zeros((size, size, 4), np.float32); im[..., 3] = 1
        n = noise(size, size, 40, seed + 70, 2); im[..., :3] = (shade - .05 + .05 * n)[..., None]
        im[:int(size * .16), :, :3] *= .93                                  # sticky strip
        im[-12:, :, :3] *= .85
        tx = _tight(text_rgba(text, int(size * (.15 if len(text) > 4 else .42)), fill=(18, 18, 18)))
        th, tw = tx.shape[:2]; tw = min(tw, size - 40); y0 = (size - th) // 2 + 15; x0 = (size - tw) // 2
        im[y0:y0 + th, x0:x0 + tw, :3] = over(im[y0:y0 + th, x0:x0 + tw, :3], tx[:, :tw], tx[:, :tw, 3:4])
        return im
    return cache(f'note{text}{size}{seed}', mk)

def wall_bg(t):
    def mk():
        n = noise(H, W, 30, 77, 3); c = np.dstack([.08 + .05 * n] * 3).astype(np.float32)
        return c + np.exp(-(((gx - 540) / 650) ** 2 + ((gy - 760) / 800) ** 2))[..., None] * .12
    return cache('wall', mk)

NOTES = [(.18, 'boom', 'DRAGON?', 300, 560, -9), (.46, 'boom', 'BATTLE?', 780, 640, 8), (.72, 'cha', 'SHINY?', 330, 1080, 6), (.87, 'chaa', 'LEGEND?', 760, 1120, -7)]
def S_notes(t, dur=2.5, q_at=1.07, foot=('BLANK PAGE', 'WHAT DO I DRAW?')):
    c = wall_bg(t).copy(); pz = 0.; sk = 0.
    for t0, kind, *_ in NOTES + [(q_at, 'boom')]:
        d = t - t0
        if 0 <= d < .35: k = (1 - d / .35) ** 2 * (1. if kind == 'boom' else .5); pz += .05 * k; sk += (24 if kind == 'boom' else 10) * k * math.sin(d * 90)
    for k, (t0, kind, txt, x, y, rot) in enumerate(NOTES):
        if t < t0 - .1: continue
        e = eo3(prog(t, t0 - .1, t0)); sc = lerp(2.4, 1., e) * (1 + pz)
        size = 420 if kind == 'boom' else 360
        nt = _rot_sprite(note_img(txt, size, k), rot + 20 * (1 - e))
        sh = nt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * .6
        c = put_rgba(c, sh, x + 16, y + 24, e, sc); c = put_rgba(c, nt, x, y, e, sc)
        xp = prog(t, t0 + .12, t0 + .3)                      # marker cross-out
        if xp > 0:
            r = size * .36 * sc
            for a0, a1 in [((x - r, y - r * .6), (x + r, y + r * .7)), ((x + r, y - r * .6), (x - r, y + r * .7))]:
                p1 = (a0[0] + (a1[0] - a0[0]) * xp, a0[1] + (a1[1] - a0[1]) * xp)
                cv2.line(c, (int(a0[0]), int(a0[1])), (int(p1[0]), int(p1[1])), (.08, .08, .08), 16, cv2.LINE_AA)
    if t >= q_at - .08:   # the big ??? note slams over everything
        e = eo3(prog(t, q_at - .08, q_at)); sc = lerp(2.8, 1., e)
        nt = _rot_sprite(note_img('???', 560, 9, .99), -4); sh = nt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 20) * .7
        c = put_rgba(c, sh, 560, 900, e, sc); c = put_rgba(c, nt, 540, 870, e, sc)
        c = mhit(c, t, q_at, .5)
    if sk: c = np.roll(np.roll(c, int(sk), 1), int(sk * .5), 0)
    c = dust(c, t, 4, 50, (1, 1, 1), .3)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

def S_hookC(t, dur=4.6, ci=1.0, ck=2.1, cp=3.3, foot=('ILLUSTRATOR STORY', 'KAZUKI MINAMI · POKÉMON TCG')):
    """One continuous hook on 'Coba bayangin… gambar iseng kamu jadi kartu Pokémon paling dicari tahun ini':
    speed sketch on the desk -> (gambar iseng) doodle yawns + colours -> (jadi kartu) phone ping -> sheet flips into the hidden card -> binder (paling dicari)."""
    if t < ci: return S_hookA(t, dur=ci, foot=foot)
    return S_hookB(t - ci, dur=dur - ci, submit=99, yawn=(0, .5), wipe=(.35, .9), ping=(ck - ci - .15, ck - ci + .6), flip_at=ck - ci + .55,
                   want_at=cp - ci, foot=foot)

SC = dict(C.SC) if hasattr(C, 'SC') else {}
SC.update(dict(sketch=S_sketch, binder=S_binder, minami=S_minami, entry=S_entry, blank=S_blank, art=S_art, frames=S_frames, fdive=S_fdive,
               feed=S_feed, hookC=S_hookC, hookA=S_hookA, hookB=S_hookB, notes=S_notes, par=S_par, stamp=S_stamp, map=S_map, dragon=S_dragon, chase2=S_chase2, scenery=S_scenery, reply=S_reply, reveal=S_reveal, chase=S_chase, dsplit=S_dsplit, macro=S_macro, vault=S_vault, promo=S_promo,
               cardw=O.S_cardw, hero=S_hero))
for _k in ('sketch', 'binder', 'blank', 'entry', 'minami', 'frames', 'fdive', 'feed', 'reply', 'reveal', 'chase', 'dsplit', 'macro', 'vault'): SC[_k] = _post(_k, SC[_k])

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
