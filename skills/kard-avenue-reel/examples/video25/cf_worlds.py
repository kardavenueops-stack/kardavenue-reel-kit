"""cf_worlds.py - prerender worlds for the Counterfeit Check reel (Video 25), on top of worlds.py + op16_worlds.py (v3.9.3).

python3 cf_worlds.py NAME OUTDIR [--part k/n] [t1 t2 ...]   (config from env REEL or reel.json)
Animated/vector "explainer" worlds (all drawn in code, no stock footage) - see examples/video25/README.md:
  swarm (3D card storm + counter) · dive (dive into a card, flip to a photo, red scan, stamp) · port (drawn 3D night port,
  container doors open, scan beam) · tower (rising card stack + metre counter) · shell (shell game) · deck / deck2
  (numbered check cards dealt + ticks) · chap (chapter slams) · layers2 (animated card-layer cross-section diagram)
  · binder3 (3D open binder: curling page turns, rings, frog-eye -> POV camera, fake reveal) · ring (3D showcase ring)
Photo/evidence worlds: photo (evidence camera on a real photo), evid (print on a lit 3D desk + loupe + cam push-in),
  split (full-bleed top/bottom FAKE|REAL split with twin magnifiers), pair (two cards side by side with lifts).
binder / binder2 are superseded by binder3 (kept only for old configs).
"""
import sys, os, math, json
import numpy as np, cv2
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, over, screen, card3d, text_rgba, put_rgba,
                    bg_noir, bg_ink, bg_studio, bg_arena, shuchusen, vignette, grain, cache, footer, noise, A)
import op16_worlds as O
from op16_worlds import label, flash, put_stamp, mhit, RED
from worlds import eback

CX, CY = 540, 860          # focus point (content sits above the caption band)
WHITE = (.98, .98, .98)


def eio(x): x = min(max(x, 0.), 1.); return .5 - .5 * math.cos(math.pi * x)


# ---------------------------------------------------------------- photo camera
def _src(name):
    def mk():
        im = cv2.imread(A + name, cv2.IMREAD_COLOR)[..., ::-1].copy()
        sm = cv2.resize(im, (max(8, im.shape[1] // 8), max(8, im.shape[0] // 8)), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), 6)
        return im, sm
    return cache('src_' + name, mk)


def photo_frame(name, cx, cy, sh, rot=0., fill_dim=.35):
    """Camera onto a photo: source point (cx,cy) lands on the focus point, `sh` source px are visible top to bottom."""
    im, sm = _src(name); ih, iw = im.shape[:2]
    s = H / sh
    M = cv2.getRotationMatrix2D((cx, cy), rot, s); M[0, 2] += CX - cx; M[1, 2] += CY - cy
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
    valid = cv2.warpAffine(np.full((ih, iw), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    if valid.min() < .99:   # blurred, dimmed fill of the same photo behind the print
        k = max(W / iw, H / ih) * 1.15; Mf = np.float32([[k * iw / sm.shape[1], 0, W / 2 - k * iw / 2], [0, k * ih / sm.shape[0], H / 2 - k * ih / 2]])
        fill = cv2.warpAffine(sm, Mf, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255 * fill_dim
        sh_ = cv2.GaussianBlur(valid, (0, 0), 30)[..., None] if valid.ndim == 2 else cv2.GaussianBlur(valid[..., 0], (0, 0), 30)[..., None]
        fill = fill * (1 - .7 * sh_)
        out = fill * (1 - valid) + out * valid
    return out, M


def mp(M, x, y): return M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2]


def path_at(path, t):
    """path = [[t, cx, cy, sh, rot], ...] eased between keys (camera never stops: a slow drift is added)."""
    if t <= path[0][0]: k = path[0]; return k[1:]
    for a, b in zip(path, path[1:]):
        if t <= b[0]:
            e = eio((t - a[0]) / (b[0] - a[0]))
            return [lerp(p, q, e) for p, q in zip(a[1:], b[1:])]
    return path[-1][1:]


def lift(c, M, rect, a, dim=.62, line=True):
    """Traced spotlight: everything outside the rect dims, the rect keeps real colours and gets a thin white rim."""
    if a <= 0: return c
    x0, y0, x1, y1 = rect
    pts = np.int32([mp(M, x0, y0), mp(M, x1, y0), mp(M, x1, y1), mp(M, x0, y1)])
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1.); m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    c = c * (1 - dim * a * (1 - m)) + np.clip(c * 1.10, 0, 1) * m * a + c * m * (1 - a)
    if line:
        r = np.zeros((H, W), np.float32); cv2.polylines(r, [pts], True, 1., 3, cv2.LINE_AA)
        c = screen(c, np.dstack([cv2.GaussianBlur(r, (0, 0), 1.2)] * 3), .9 * a)
    return c


def ring(c, M, x, y, r, a, col=WHITE, w=5):
    if a <= 0: return c
    sx, sy = mp(M, x, y); rr = r * abs(M[0, 0]) * lerp(1.35, 1., eo3(min(1, a * 1.5)))
    m = np.zeros((H, W), np.float32); cv2.circle(m, (int(sx), int(sy)), int(rr), 1., w, cv2.LINE_AA)
    g = cv2.GaussianBlur(m, (0, 0), 8) * .6 + m
    return c * (1 - g[..., None] * a * .2) + np.array(col, np.float32) * np.clip(g, 0, 1)[..., None] * a


def chip(c, text, x, y, a, kind='real', size=34):
    """REAL / FAKE pill (white / red) with a soft shadow."""
    if a <= 0: return c
    fg = (.04, .04, .04) if kind == 'real' else WHITE; bgc = WHITE if kind == 'real' else RED
    tx = text_rgba(text, size, fill=tuple(int(v * 255) for v in fg), track=4)
    th, tw = tx.shape[:2]; ph, pw = th + 10, tw + 24
    pill = np.zeros((ph, pw, 4), np.float32); m = np.zeros((ph, pw), np.float32)
    cv2.rectangle(m, (ph // 2, 0), (pw - ph // 2, ph - 1), 1., -1); cv2.circle(m, (ph // 2, ph // 2), ph // 2, 1., -1); cv2.circle(m, (pw - ph // 2, ph // 2), ph // 2, 1., -1)
    pill[..., :3] = bgc; pill[..., 3] = m
    pill[5:5 + th, 12:12 + tw, :3] = over(pill[5:5 + th, 12:12 + tw, :3], tx, tx[..., 3:4])
    sh = pill.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 8) * .7
    e = eo3(min(1, a)); s = lerp(.6, 1, e)
    c = put_rgba(c, sh, x + 3, y + 7, e, s); return put_rgba(c, pill, x, y, e, s)


def bigtext(c, txt, x, y, a, size=120, track=6, col=WHITE):
    if a <= 0: return c
    tx = text_rgba(txt, size, fill=tuple(int(v * 255) for v in col), track=track); sh = tx.copy(); sh[..., :3] = 0
    sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * .9
    e = eo3(min(1, a)); s = lerp(1.6, 1, e)
    c = put_rgba(c, sh, x, y + 10, e, s); return put_rgba(c, tx, x, y, e, s)


def fmt(n): return f'{int(n):,}'.replace(',', '.')


def S_photo(t, dur=3.0, img='seize_a.jpg', path=((0, 1800, 1000, 1900, 0),), lifts=(), rings=(), chips=(), stamps=(), labels=(),
            counter=None, impact=(), lines=False, shake=(), foot=('', ''), grade=1.0, sweep=None, dimall=None, wobble=True, spot=None, liftdim=.62):
    """Evidence camera on a real photo: eased path (zoom/pan/roll), traced lift highlights, rings, REAL/FAKE chips,
    rubber stamps, count-up numbers, manga impact frames. Coordinates in source pixels unless noted (chips/labels/stamps = screen)."""
    cx, cy, sh, rot = path_at([list(p) for p in path], t)
    if wobble: rot += .6 * math.sin(t * .9)   # living camera
    c, M = photo_frame(img, cx, cy, sh, rot)
    c = np.clip((c - .5) * 1.06 + .5, 0, 1) * grade
    if dimall is not None: c = c * (1 - .55 * eo3(prog(t, dimall, dimall + .3)))
    if lines:
        fl = cache('cf_sl', lambda: shuchusen(0, cy=CY, n=160, seed=41)); c = c * (1 - fl[..., None] * .5)
    if sweep is not None:
        d = (gx / W * .7 + gy / H * .5) - lerp(-.3, 1.4, prog(t, sweep[0], sweep[1]))
        c = screen(c, np.dstack([np.exp(-(d / .05) ** 2) * .35] * 3))
    if spot is not None:   # editorial noir: only a soft band of light around the line being read
        ky = spot[0]; hh_ = spot[1]; inn = eo3(prog(t, 0, .35))
        band = np.exp(-((gy - ky) / hh_) ** 4)[..., None]
        c = c * (1 - .93 * inn * (1 - band))
    for L in lifts:   # [rect, t0, t1]
        a = eo3(prog(t, L[1], L[1] + .25)) * (1 - eo3(prog(t, L[2], L[2] + .25)) if len(L) > 2 and L[2] else 1)
        c = lift(c, M, L[0], a, dim=liftdim)
    for R in rings:   # [x, y, r, t0, (t1), (col)]
        a = prog(t, R[3], R[3] + .22) * (1 - prog(t, R[4], R[4] + .2) if len(R) > 4 and R[4] else 1)
        c = ring(c, M, R[0], R[1], R[2], a, tuple(R[5]) if len(R) > 5 else WHITE)
    vg = .5
    c = vignette(c, vg)
    if counter:   # {'a','b','n','y','label','size'}
        e = eo3(prog(t, counter['a'], counter['b'])); vis = prog(t, counter['a'] - .1, counter['a'] + .05)
        if vis > 0:
            band = np.exp(-((gy - counter['y']) / 230) ** 2)[..., None]; c = c * (1 - .55 * band * vis)
            c = bigtext(c, fmt(round(counter['n'] * e)) + counter.get('unit', ''), W / 2, counter['y'], vis * 1.0, size=counter.get('size', 150), track=2)
            if counter.get('label'): c = label(c, counter['label'], W / 2, counter['y'] + 120, eo3(prog(t, counter['a'] + .2, counter['a'] + .5)), size=38, track=8)
    for C in chips:   # [text, kind, x, y, t0, (t1)]
        c = chip(c, C[0], C[2], C[3], prog(t, C[4], C[4] + .2) * (1 - prog(t, C[5], C[5] + .15) if len(C) > 5 else 1), C[1])
    for Lb in labels:   # [text, t0, y, (size), (t1)]
        a = eo3(prog(t, Lb[1], Lb[1] + .3)) * (1 - prog(t, Lb[4], Lb[4] + .15) if len(Lb) > 4 else 1)
        c = label(c, Lb[0], W / 2, Lb[2], a, size=Lb[3] if len(Lb) > 3 else 36, track=6)
    shk = 0
    for st in stamps:   # [text, t0, x, y, rot, size]
        c = put_stamp(c, st[0], st[2], st[3], t, st[1], rot=st[4], size=st[5], col=RED, seed=len(st[0]))
        f = (1 - prog(t, st[1] + .1, st[1] + .35)) * (t >= st[1] + .1); shk = max(shk, 12 * f)
    for hit in impact: c = mhit(c, t, hit)
    if shk: c = np.roll(c, int(shk * math.sin(t * 95)), 1)
    c = grain(c, t, .014)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- container doors open on the seizure
def S_container(t, dur=4.17, img='seize_a.jpg', open_at=.35, tag_at=3.15, foot=('DOUANE · MAASVLAKTE, PORT OF ROTTERDAM', 'FOUND MAY 2026 · ANNOUNCED NOVEMBER 2026')):
    p = ease(t / dur)
    inside, M = photo_frame(img, lerp(1250, 1150, p), lerp(1000, 960, p), lerp(2100, 1500, p), 0)
    inside = inside * (.35 + .65 * eo3(prog(t, open_at, open_at + 1.0)))
    # light beam from the opening
    beam = np.exp(-((gx - CX) / 420) ** 2)[..., None] * eo3(prog(t, open_at, open_at + .8)); inside = screen(inside, beam * .12)
    o = eo3(prog(t, open_at, open_at + 1.3))
    zoom = lerp(1.0, 1.55, ease(prog(t, .2, dur)))
    dw = W / 2 * zoom
    def door():
        d = np.zeros((H, int(W / 2)), np.float32)
        xs = np.arange(d.shape[1], dtype=np.float32)
        d[:] = .16 + .06 * np.sin(xs / 9.0)[None, :] + .03 * np.sign(np.sin(xs / 18.0))[None, :]
        d = d + noise(H, d.shape[1], 40, 9, 2)[:, :] * .05
        for y in (330, 1590):
            d[y - 10:y + 10] *= .5
        for x in (90, 300): d[:, x - 6:x + 6] = .3
        return np.clip(d, 0, 1)
    dr = cache('cf_door', door)
    c = inside.copy()
    for side in (-1, 1):
        sq = max(.02, 1 - o)                 # door swings: projected width shrinks, edge darkens
        wpx = int(dw * sq)
        if wpx < 4: continue
        im = cv2.resize(dr if side < 0 else dr[:, ::-1], (wpx, int(H * zoom)))
        im = im * lerp(1, .45, o)
        x0 = int(CX - dw) if side < 0 else int(CX + dw - wpx); y0 = int(CY - H * zoom * .45)
        xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + wpx), min(H, y0 + im.shape[0])
        if xe > xs and ye > ys:
            c[ys:ye, xs:xe] = np.dstack([im[ys - y0:ye - y0, xs - x0:xe - x0]] * 3) * np.array([.92, .95, 1.0], np.float32)
    seam = np.exp(-((gx - CX) / 6) ** 2)[..., None] * (1 - prog(t, open_at, open_at + .2)) * prog(t, .05, open_at)
    c = screen(c, seam * .9)
    c = vignette(c, .6)
    typed = 'PORT OF ROTTERDAM'; n = int(len(typed) * prog(t, tag_at, tag_at + .45))
    if n: c = chip(c, typed[:n], W / 2, 1290, 1.0, 'real', 40)
    c = label(c, '1.719.000 CARDS · HALF A CONTAINER', W / 2, 1380, eo3(prog(t, tag_at + .5, tag_at + .8)), size=30, track=5)
    c = grain(c, t, .014)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- the stack: > 500 m tall
def S_tower(t, dur=2.55, top=515, foot=('1.719.000 CARDS STACKED', 'OVER 515 METRES · SOURCE: DOUANE')):
    c = bg_noir(t) * .8
    p = eo3(prog(t, .05, dur - .35))
    # stack grows; camera tilts up following the top
    edge = cache('cf_edge', lambda: (lambda e: e)(np.tile(np.array([.82, .82, .84, .80, .06, .06, .06, .78, .82, .84, .80, .62], np.float32)[:, None], (1, 1))))
    sw = 640; base = 1450
    top_y = lerp(base, 380, p)
    scroll = lerp(0, 4200, p)          # how far the camera has risen
    period = 12
    ys = np.arange(0, H)
    rows = ((ys + scroll) % period).astype(int)
    stripe = edge[rows % len(edge), 0]
    col = np.zeros((H, sw, 3), np.float32) + stripe[:, None, None]
    shade = np.linspace(.55, 1.0, sw)[None, :, None] * np.linspace(1, .85, sw)[None, ::-1, None]
    col = col * shade
    x0 = int(CX - sw / 2)
    m = (ys >= top_y)[:, None, None]
    c[:, x0:x0 + sw] = np.where(m, col, c[:, x0:x0 + sw])
    # top card back lying on the stack (perspective slab)
    bk = rgba('back_official_c.png', 520)
    cc, _ = card3d(np.zeros_like(c), None, CX, top_y - 4, 520, 0, 1.25, 0, img=bk, thick=6, shadow=0)
    mm = (cc.sum(2) > 0)[..., None]; c = np.where(mm, cc, c)
    sp = np.exp(-((gx - CX) / 380) ** 2 - ((gy - top_y) / 500) ** 2)[..., None]; c = screen(c, sp * .25)
    # metre ruler on the right
    meters = top * p
    for k in range(0, 560, 50):
        ky = top_y + (meters - k) * 9 - 0
        if 120 < ky < 1500:
            cv2.line(c, (900, int(ky)), (960 if k % 100 == 0 else 935, int(ky)), (.75, .75, .75), 2)
    c = bigtext(c, f'{int(round(meters))} M', W / 2, 1290, prog(t, .05, .2), size=170, track=2)
    c = label(c, 'ALMOST 3X THE EUROMAST TOWER', W / 2, 1400, eo3(prog(t, dur - .9, dur - .6)), size=30, track=5)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- chapter card: 01 THE BACK ...
def S_chap(t, dur=1.4, n='01', title='THE BACK', img=None, imgh=980, yaw=(.9, -.25), world='ink', seed=5):
    c = cache(f'chap_bg{seed}', lambda: bg_ink(2.0, (.26, .26, .26), seed=seed) * .75); c = np.roll(c, int(-30 * t), 0)
    fl = cache('cf_sl2', lambda: shuchusen(0, cy=CY, n=170, seed=7)); c = c * (1 - fl[..., None] * .55)
    if img:
        im = rgba(img, imgh).copy(); im[..., :3] *= .55
        c, _ = card3d(c, None, CX + lerp(60, -40, t / dur), CY + 40, imgh, lerp(yaw[0], yaw[1], eo3(prog(t, 0, dur))), .06, -.05, img=im, thick=10, shadow=.6,
                      sweep=lerp(-.3, 1.3, prog(t, .2, dur)))
        c = c * .8
    e = eo3(prog(t, .02, .2))
    num = text_rgba(n, 360, track=-6); m = num[..., 3]
    ol = cv2.dilate(m, np.ones((9, 9), np.uint8)) - m; o = np.zeros_like(num); o[..., :3] = 1; o[..., 3] = np.clip(ol, 0, 1)
    fill = num.copy(); fill[..., 3] *= .18
    s = lerp(1.8, 1, e)
    c = put_rgba(c, fill, CX, 640, e, s); c = put_rgba(c, o, CX, 640, e, s)
    tt = text_rgba(title, 92, track=6); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12)
    a2 = eo3(prog(t, .15, .4))
    c = put_rgba(c, sh, CX + (1 - a2) * 300, 950 + 8, a2); c = put_rgba(c, tt, CX + (1 - a2) * 300, 950, a2)
    c = label(c, f'CHECK {n} OF 05', CX, 1060, eo3(prog(t, .3, .55)), size=30, track=8)
    c = mhit(c, t, .02, .6)
    c = grain(vignette(c, .55), t)
    return footer(c, 'HOW TO SPOT A FAKE', 'POKÉMON TCG · 5 CHECKS')


# ---------------------------------------------------------------- the 5-check list
ITEMS = ['THE BACK', 'SPELLING', 'SMALL DETAILS', 'FOIL PATTERN', 'CORE LAYER']
def S_list(t, dur=3.0, at=.15, gap=.12, ticks=None, save_at=None, title='5 CHECKS', seed=12):
    c = cache(f'list_bg{seed}', lambda: bg_studio(1.0) * .7)
    c = c * (1 - .25 * np.exp(-((gy - 900) / 700) ** 2)[..., None]) + .0
    c = label(c, title, CX, 430, eo3(prog(t, at - .1, at + .2)), size=64, track=10)
    for i, it in enumerate(ITEMS):
        y = 560 + i * 150; a = eo3(prog(t, at + i * gap, at + i * gap + .25))
        if a <= 0: continue
        xo = (1 - a) * 260
        al = np.full((96, 900), .55, np.float32); rim = np.zeros((96, 900), np.float32); cv2.rectangle(rim, (0, 0), (899, 95), 1., 2)
        box = np.zeros((96, 900, 4), np.float32); box[..., :3] = (.08 + .72 * rim)[..., None]; box[..., 3] = np.maximum(al, rim * .9)
        c = put_rgba(c, box, CX + xo, y, a)
        n = text_rgba(f'0{i + 1}', 46, track=2); c = put_rgba(c, n, 165 + xo, y, a)
        tx = text_rgba(it, 46, track=5); c = put_rgba(c, tx, 230 + tx.shape[1] / 2 + xo, y, a)
        if ticks is not None and t >= ticks[i]:
            k = eo3(prog(t, ticks[i], ticks[i] + .15)); mk = np.zeros((90, 90, 4), np.float32)
            ca = np.zeros((90, 90), np.float32); cv2.circle(ca, (45, 45), 40, 1., -1, cv2.LINE_AA)
            tk = np.zeros((90, 90), np.float32); cv2.polylines(tk, [np.int32([[24, 47], [39, 62], [67, 30]])], False, 1., 9, cv2.LINE_AA)
            mk[..., :3] = (1 - tk[..., None]) * .98 + tk[..., None] * .04; mk[..., 3] = ca
            c = put_rgba(c, mk, 900, y, k, lerp(1.6, 1, k)); c = flash(c, 900, y, (1 - prog(t, ticks[i], ticks[i] + .25)), 160, 120, .4)
    if save_at is not None and t >= save_at:   # generic bookmark icon + SAVE THIS
        k = eo3(prog(t, save_at, save_at + .2)); bm = np.zeros((150, 120, 4), np.float32)
        ba = np.zeros((150, 120), np.float32); cv2.fillPoly(ba, [np.int32([[10, 5], [110, 5], [110, 145], [60, 100], [10, 145]])], 1., cv2.LINE_AA)
        bm[..., :3] = .98; bm[..., 3] = ba
        c = put_rgba(c, bm, CX - 250, 1355, k, lerp(1.8, 1, k)); c = bigtext(c, 'SAVE THIS', CX + 60, 1355, k, size=76, track=4)
        c = flash(c, CX, 1355, 1 - prog(t, save_at, save_at + .3), 400, 150, .5)
    c = grain(vignette(c, .5), t)
    return footer(c, 'HOW TO SPOT A FAKE POKÉMON CARD', 'COMPARE WITH A VERIFIED ORIGINAL')


# ---------------------------------------------------------------- fake vs real, two prints on a desk
def S_pair(t, dur=2.5, a='caterpie_card.png', b='charizard_real_c.png', h=760, lifts=(), names=('FAKE', 'REAL'), foot=('', '')):
    """Fake photo (left) next to the official card (right) on a dark desk; camera drifts in; lifts in card-local
    fractions [card(0/1), fx0, fy0, fx1, fy1, t0, t1]."""
    c = bg_noir(t) * .8
    p = ease(t / dur); z = lerp(1.0, 1.08, p)
    hh = int(h * z); pos = [(lerp(300, 290, p), CY + 20), (lerp(780, 790, p), CY + 20)]
    ims = [rgba(a, hh), rgba(b, hh)]; rects = []
    for k, (im, (x, y)) in enumerate(zip(ims, pos)):
        c, fr = card3d(c, None, x, y, hh, (.10 if k == 0 else -.10) * (1 - p) + (.04 if k == 0 else -.04), .03, (-.02 if k == 0 else .02), img=im,
                       thick=0 if k == 0 else 10, shadow=.7, sweep=lerp(-.3, 1.3, prog(t, .3 + k * .2, 1.6 + k * .2)))
        rects.append(fr)
    for L in lifts:
        k, fx0, fy0, fx1, fy1, t0, t1 = L
        al = eo3(prog(t, t0, t0 + .22)) * (1 - eo3(prog(t, t1, t1 + .2)) if t1 else 1)
        if al <= 0: continue
        q = rects[k]; P = lambda fx, fy: q[0] + (q[1] - q[0]) * fx + (q[3] - q[0]) * fy
        pts = np.int32([P(fx0, fy0), P(fx1, fy0), P(fx1, fy1), P(fx0, fy1)])
        m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1.); m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
        c = c * (1 - .6 * al * (1 - m)) + np.clip(c * 1.1, 0, 1) * m * al + c * m * (1 - al)
        r = np.zeros((H, W), np.float32); cv2.polylines(r, [pts], True, 1., 3, cv2.LINE_AA); c = screen(c, np.dstack([r] * 3), .9 * al)
    c = chip(c, names[0], pos[0][0], CY - hh / 2 - 50, prog(t, .1, .3), 'fake'); c = chip(c, names[1], pos[1][0], CY - hh / 2 - 50, prog(t, .2, .4), 'real')
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# ---------------------------------------------------------------- core layer: light diagram (illustration)
def S_layers(t, dur=2.6, beam_at=.35):
    c = cache('lay_bg', lambda: bg_ink(2.0, (.22, .22, .22), seed=17) * .7)
    def slab(x, y, col, a, w=430, d=150, th=20):
        if a <= 0: return
        pts = np.int32([[x - w / 2, y], [x + w / 2 - d, y], [x + w / 2, y - d * .55], [x - w / 2 + d, y - d * .55]])
        side = np.int32([pts[0], pts[1], pts[1] + [0, th], pts[0] + [0, th]])
        m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [side], 1.)
        c[:] = c * (1 - m[..., None] * a) + np.array(col, np.float32) * .6 * m[..., None] * a
        m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1.)
        c[:] = c * (1 - m[..., None] * a) + np.array(col, np.float32) * m[..., None] * a
        r = np.zeros((H, W), np.float32); cv2.polylines(r, [pts], True, 1., 2, cv2.LINE_AA); c[:] = screen(c, np.dstack([r] * 3), .5 * a)
    sp = eo3(prog(t, 0, .45)); gapy = lerp(24, 120, sp)
    bm = eo3(prog(t, beam_at, beam_at + .5))
    for k, (x, real) in enumerate(((290, True), (800, False))):
        yb = 1020
        # beam from below
        cone = np.clip(1 - np.abs(gx - x) / (130 + (yb + 200 - gy) * .12), 0, 1) * (gy > (yb - (3 if real else 3.6) * gapy - 60 if not real else yb - gapy * 1.0 - 10)) * (gy < 1450)
        c[:] = screen(c, np.dstack([cone * .55 * bm] * 3))
        slab(x, yb, (.20, .36, .70), 1)                        # back (blue)
        if real: slab(x, yb - gapy, (.03, .03, .03), 1)        # black core
        slab(x, yb - gapy * (2 if real else 1), (.85, .82, .70), 1)   # front
        if not real:   # light passes: glow above the card
            g = np.exp(-((gx - x) / 150) ** 2 - ((gy - (yb - gapy * 1 - 160)) / 120) ** 2)[..., None]; c[:] = screen(c, g * .7 * bm)
        else:
            g = np.exp(-((gx - x) / 160) ** 2 - ((gy - (yb - gapy + 10)) / 40) ** 2)[..., None]; c[:] = screen(c, g * .35 * bm)
        c[:] = chip(c, 'REAL' if real else 'FAKE', x, 560, prog(t, .2 + .15 * k, .45 + .15 * k), 'real' if real else 'fake')
        c[:] = label(c, 'BLACK CORE BLOCKS LIGHT' if real else 'NO CORE · LIGHT GETS THROUGH', x, 1210, eo3(prog(t, beam_at + .4 + .2 * k, beam_at + .7 + .2 * k)), size=24, track=3)
    c[:] = label(c, 'ILLUSTRATION', CX, 1290, .8, size=20, track=8)
    out = grain(vignette(c, .55), t)
    return footer(out, 'CORE LAYER', 'FRONT · BLACK CORE · BACK')


# ---------------------------------------------------------------- showcase ring + AUTHENTIC stamp
def S_ring(t, dur=2.9, cards=('show1_c.png', 'show3_c.png', 'show2_c.png', 'show5_c.png', 'show4_c.png', 'show6_c.png'), stamp='AUTHENTIC', stamp_at=2.0):
    c = bg_studio(t) * .85
    n = len(cards); spin = lerp(.0, 1.25, ease(t / dur)) * 2 * math.pi / n * 2
    items = []
    for k, nm in enumerate(cards):
        a = k * 2 * math.pi / n + spin; z = math.cos(a)
        items.append((z, a, nm))
    for z, a, nm in sorted(items):
        h = int(lerp(430, 700, (z + 1) / 2)); x = CX + math.sin(a) * 380; y = CY + 40 - z * 30
        im = rgba(nm, h).copy(); im[..., :3] *= lerp(.35, 1.0, (z + 1) / 2)
        c, _ = card3d(c, None, x, y, h, -math.sin(a) * .7, .04, 0, img=im, thick=10, shadow=.55, reflect=y + h / 2, sweep=lerp(-.3, 1.3, (t * .7 + z) % 1.6))
    if t >= stamp_at: c = c * (1 - .35 * eo3(prog(t, stamp_at, stamp_at + .15)))
    c = put_stamp(c, stamp, CX, CY + 10, t, stamp_at, rot=-9, size=96, col=RED, seed=3)
    c = flash(c, CX, CY, 1 - prog(t, stamp_at, stamp_at + .3), 600, 500, .5) if t >= stamp_at else c
    sh = 12 * (1 - prog(t, stamp_at + .1, stamp_at + .35)) * (t >= stamp_at + .1)
    if sh: c = np.roll(c, int(sh * math.sin(t * 95)), 1)
    c = grain(vignette(c, .5), t)
    return footer(c, 'KARD AVENUE', 'EVERY CARD 100% AUTHENTIC · GUARANTEED')


SC = {'photo': S_photo, 'container': S_container, 'tower': S_tower, 'chap': S_chap, 'list': S_list, 'pair': S_pair,
      'layers': S_layers, 'ring': S_ring, 'cardw': O.S_cardw, 'mangaglide': O.S_mangaglide}


# ================================================================ hook v2 (user: pictures must show what the line says)
from worlds import quad_warp


def _rot_sprite(im, ang):
    h, w = im.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.)
    c_, s_ = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * s_ + w * c_) + 2, int(h * c_ + w * s_) + 2
    M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(im, M, (nw, nh), flags=cv2.INTER_LINEAR)


def _swarm_bg(t):
    def mk():
        c = np.zeros((H, W, 3), np.float32) + .035
        g = np.exp(-((gx - CX) / 700) ** 2 - ((gy - CY) / 900) ** 2)[..., None]
        return c + g * np.array([.10, .11, .14], np.float32)
    return cache('sw_bg', mk)


def swarm_layer(c, t, speed=1.0, freeze=None, n=230, seed=4, dim=1.0, hole=0.):
    """Thousands of card backs flying at the camera in depth (far ones are dust)."""
    P = cache(f'sw_p{seed}{n}', lambda: (lambda r: dict(x=r.uniform(-2.2, 2.2, n), y=r.uniform(-3.0, 3.0, n), z=r.uniform(.8, 14, n),
                                                   a=r.uniform(-50, 50, n), w=r.uniform(-90, 90, n)))(np.random.default_rng(seed)))
    D = cache('sw_dust', lambda: np.random.default_rng(9).uniform([0, 0, 0], [W, H, 1], (2600, 3)).astype(np.float32))
    tt = t if freeze is None else min(t, freeze) + max(0, t - freeze) * .08
    # dust: distant cards as specks
    m = np.zeros((H, W), np.float32)
    for x, y, k in D[::1]:
        yy = (y + tt * (40 + 160 * k)) % H; m[int(yy), int(x)] = .35 + .6 * k
    m = cv2.GaussianBlur(m, (0, 0), .9) * 3; c = screen(c, np.dstack([m * .55 * dim] * 3))
    z = (P['z'] - tt * 2.6 * speed) % 14 + .6
    order = np.argsort(-z)
    back = rgba('back_official_c.png', 600)
    for i in order:
        zi = z[i]; h = 900 / zi
        if h < 10: continue
        sx = CX + P['x'][i] * 520 / zi * 2.2; sy = CY + P['y'][i] * 520 / zi * 2.2 + tt * 30 / zi
        if hole and abs(sx - CX) < 260 * hole and abs(sy - CY) < 380 * hole: continue
        if sx < -h or sx > W + h or sy < -h or sy > H + h: continue
        hq = max(10, int(h / 6) * 6)
        sp = cache(f'sw_s{hq}', lambda: cv2.resize(back, (max(4, int(hq * back.shape[1] / back.shape[0])), hq), interpolation=cv2.INTER_AREA))
        sp = _rot_sprite(sp, P['a'][i] + P['w'][i] * tt * .4)
        fog = np.clip(1.15 - zi / 12, .12, 1) * dim
        sp = sp.copy(); sp[..., :3] *= fog
        if h > 120:   # soft shadow for near cards
            sh = sp.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 10) * .6
            c = put_rgba(c, sh, sx + 14, sy + 22)
        c = put_rgba(c, sp, sx, sy)
    return c


def S_swarm(t, dur=2.7, counter=None, foot=('1.719.000 FAKE CARDS', 'SEIZED BY DUTCH CUSTOMS · 2026')):
    c = _swarm_bg(t).copy()
    c = swarm_layer(c, t + 1.2)
    c = vignette(c, .6)
    if counter:
        e = eo3(prog(t, counter['a'], counter['b'])); vis = prog(t, counter['a'] - .1, counter['a'] + .05)
        band = np.exp(-((gy - counter['y']) / 220) ** 2)[..., None]; c = c * (1 - .6 * band * vis)
        c = bigtext(c, fmt(round(counter['n'] * e)), W / 2, counter['y'], vis, size=150, track=2)
        c = label(c, counter.get('label', ''), W / 2, counter['y'] + 118, eo3(prog(t, counter['a'] + .2, counter['a'] + .5)), size=38, track=8)
    c = grain(c, t, .016)
    return footer(c, foot[0], foot[1])


def S_dive(t, dur=2.0, flip=(.15, .6), scan=(.62, 1.05), stamp_at=1.0, img='ann_print.png', foot=('FOTO: DOUANE NEDERLAND', 'ONE OF THE SEIZED FAKES')):
    c = _swarm_bg(t).copy()
    c = swarm_layer(c, t + 3.9, speed=.6, hole=eo3(prog(t, 0, .4)), dim=.55)
    c = cv2.GaussianBlur(c, (0, 0), 1 + 4 * eo3(prog(t, 0, .5)))
    c = vignette(c, .65)
    f = eio(prog(t, flip[0], flip[1])); hh = lerp(700, 1080, eo3(prog(t, 0, .7)))
    if f < .5:
        im = rgba('back_official_c.png', int(hh)); yaw = f * math.pi
    else:
        im = rgba(img, int(hh)); yaw = (f - 1) * math.pi
    c, q = card3d(c, None, CX, CY, hh, yaw, .03, lerp(-.08, .02, f), img=im, thick=8, shadow=.7, glow=(.15, .15, .18))
    if t >= scan[0]:   # red scan line runs down the card
        u = prog(t, scan[0], scan[1]); y0, y1 = q[:, 1].min(), q[:, 1].max(); ys = lerp(y0, y1, u)
        ln_ = np.exp(-((gy - ys) / 4) ** 2) + .35 * np.exp(-((gy - ys) / 40) ** 2) * (gy < ys)
        inside = ((gx > q[:, 0].min()) & (gx < q[:, 0].max()))
        a = ln_ * inside * (1 - prog(t, scan[1], scan[1] + .2))
        c = c * (1 - a[..., None] * .3) + np.array(RED, np.float32) * a[..., None] * .9
    c = put_stamp(c, 'FAKE', CX, CY + 60, t, stamp_at, rot=-12, size=150, col=RED, seed=4)
    c = mhit(c, t, stamp_at)
    shk = 14 * (1 - prog(t, stamp_at + .1, stamp_at + .35)) * (t >= stamp_at + .1)
    if shk: c = np.roll(c, int(shk * math.sin(t * 95)), 1)
    c = grain(c, t, .016)
    return footer(c, foot[0], foot[1])


# ---- 3D port + 40 ft container (drawn, not a photo)
def _tex_side():
    w, h = 1200, 260
    x = np.arange(w, dtype=np.float32)
    v = .42 + .09 * np.sign(np.sin(x / 14.0)) + .03 * np.sin(x / 3.0)
    t_ = np.tile(v[None, :], (h, 1)); t_[:10] *= .55; t_[-10:] *= .55
    t_ = t_ + noise(h, w, 30, 3, 2) * .05
    return np.dstack([t_ * .92, t_ * .95, t_ * 1.02, np.ones_like(t_)]).astype(np.float32)


def _tex_door():
    w, h = 125, 260
    x = np.arange(w, dtype=np.float32)
    v = .46 + .07 * np.sign(np.sin(x / 8.0))
    t_ = np.tile(v[None, :], (h, 1))
    for bx in (30, 92): t_[:, bx - 3:bx + 3] = .55
    for by in (60, 200): t_[by - 4:by + 4, 20:40] = .6; t_[by - 4:by + 4, 82:102] = .6
    t_[:6] *= .5; t_[-6:] *= .5; t_[:, :4] *= .5; t_[:, -4:] *= .5
    t_ = t_ + noise(h, w, 20, 5, 2) * .04
    return np.dstack([t_ * .92, t_ * .95, t_ * 1.02, np.ones_like(t_)]).astype(np.float32)


def _tex_inside():
    w, h = 250, 260
    im = np.zeros((h, w, 4), np.float32); im[..., 3] = 1; im[..., :3] = .05
    rng = np.random.default_rng(3)
    for r in range(4):
        for k in range(5):
            x0, y0 = 6 + k * 48, 70 + r * 46
            if r == 0 and k > 2: continue
            g = .30 + rng.uniform(-.05, .06)
            im[y0:y0 + 42, x0:x0 + 44, :3] = np.array([g * 1.05, g, g * .9])
            im[y0 + 18:y0 + 22, x0:x0 + 44, :3] *= .7
    return im


def S_port(t, dur=4.17, open_at=1.35, scan=(.25, 1.25), tag_at=3.2, foot=('DOUANE · MAASVLAKTE, PORT OF ROTTERDAM', 'FOUND MAY 2026 · 9.300 BOXES · 142.800 PACKS')):
    sky = cache('port_sky', lambda: (np.linspace(.10, .02, H)[:, None, None] * np.ones((1, W, 3), np.float32) * np.array([.9, .95, 1.1], np.float32)).astype(np.float32))
    c = sky.copy()
    # cranes + stacked containers on the horizon (silhouettes)
    def horizon():
        m = np.zeros((H, W), np.float32)
        for x0, hh in ((80, 520), (360, 600), (760, 560), (1000, 500)):
            cv2.rectangle(m, (x0, 1080 - hh), (x0 + 22, 1080), 1., -1); cv2.rectangle(m, (x0 - 160, 1080 - hh), (x0 + 260, 1080 - hh + 26), 1., -1)
            cv2.line(m, (x0 + 11, 1080 - hh - 90), (x0 - 150, 1080 - hh), 1., 4); cv2.line(m, (x0 + 11, 1080 - hh - 90), (x0 + 250, 1080 - hh), 1., 4)
        for x0 in range(-40, W, 140):
            hh = 60 + (x0 * 37 % 5) * 28; cv2.rectangle(m, (x0, 1080 - hh), (x0 + 130, 1080), 1., -1)
        return m
    hz = cache('port_hz', horizon); c = c * (1 - hz[..., None] * .7) + hz[..., None] * .025
    for lx, ly in ((180, 620), (520, 520), (900, 580), (700, 760)):   # yard lights
        g = np.exp(-((gx - lx) / 30) ** 2 - ((gy - ly) / 30) ** 2) * .9 + np.exp(-((gx - lx) / 200) ** 2 - ((gy - ly) / 200) ** 2) * .12
        c = screen(c, np.dstack([g] * 3) * (.85 + .15 * math.sin(t * 7 + lx)))
    ground = (gy > 1080)[..., None]; c = np.where(ground, c * .5 + .02, c)
    # camera dolly toward the doors
    p = eio(t / dur); camz = lerp(-12.5, -8.6, p); camx = lerp(-3.6, -2.4, p); camy = 1.6
    F = 2500.
    def P(X, Y, Z):
        zz = Z - camz; return np.array([CX + 170 + (X - camx) * F / zz - (-camx) * F / (-camz), 1080 - (Y - camy) * F / zz - 230 + 0 * zz], np.float32)
    L, Wd, Hh = 12.2, 2.44, 2.59
    # container occupies X in [-Wd/2, Wd/2], Z in [0, L] (doors at Z=0), Y in [0, Hh]; we see the doors + left side
    side = np.stack([P(-Wd / 2, Hh, L), P(-Wd / 2, Hh, 0), P(-Wd / 2, 0, 0), P(-Wd / 2, 0, L)])
    roof = np.stack([P(-Wd / 2, Hh, L), P(Wd / 2, Hh, L), P(Wd / 2, Hh, 0), P(-Wd / 2, Hh, 0)])
    front = np.stack([P(-Wd / 2, Hh, 0), P(Wd / 2, Hh, 0), P(Wd / 2, 0, 0), P(-Wd / 2, 0, 0)])
    # shadow on the ground
    shm = np.zeros((H, W), np.float32); cv2.fillPoly(shm, [np.int32(np.stack([P(-Wd / 2 - .3, 0, L), P(Wd / 2 + .4, 0, L), P(Wd / 2 + .6, 0, -.3), P(-Wd / 2 - .5, 0, -.3)]))], 1.)
    c = c * (1 - cv2.GaussianBlur(shm, (0, 0), 18)[..., None] * .6)
    ts = cache('tx_side', _tex_side)
    def paint(img, quad, k=1.):
        nonlocal c
        wq = quad_warp(img, quad); c = c * (1 - wq[..., 3:4]) + wq[..., :3] * k * wq[..., 3:4]
    paint(ts, side, .9); paint(np.dstack([np.full((40, 40, 3), .24, np.float32), np.ones((40, 40, 1), np.float32)]), roof, 1.)
    o = eo3(prog(t, open_at, open_at + 1.1))
    paint(cache('tx_in', _tex_inside), front, .35 + .9 * o)   # interior (behind the doors)
    if o > 0:   # light spilling from inside
        cen = front.mean(0); g = np.exp(-((gx - cen[0]) / 260) ** 2 - ((gy - cen[1]) / 300) ** 2)[..., None] * o
        c = screen(c, g * np.array([.25, .24, .22], np.float32))
    td = cache('tx_door', _tex_door)
    for sgn in (-1, 1):   # two door leaves swinging outward on their hinges
        ang = o * 1.9 * (1 if sgn > 0 else 1)
        hx = sgn * Wd / 2; dw = Wd / 2
        ex = hx - sgn * dw * math.cos(ang); ez = -dw * math.sin(ang)
        q = np.stack([P(min(hx, ex), Hh, 0 if sgn < 0 else ez), P(max(hx, ex), Hh, ez if sgn < 0 else 0), P(max(hx, ex), 0, ez if sgn < 0 else 0), P(min(hx, ex), 0, 0 if sgn < 0 else ez)])
        if abs(q[1][0] - q[0][0]) > 3: paint(td if sgn < 0 else td[:, ::-1], q, lerp(1., .7, o))
    # customs scanner beam sweeping along the side
    if scan[0] <= t <= scan[1] + .2:
        u = prog(t, scan[0], scan[1]); z_ = lerp(L, 0, u); a_ = P(-Wd / 2, Hh + .4, z_); b_ = P(-Wd / 2, -.1, z_)
        m = np.zeros((H, W), np.float32); cv2.line(m, tuple(np.int32(a_)), tuple(np.int32(b_)), 1., 5, cv2.LINE_AA)
        m = m + cv2.GaussianBlur(m, (0, 0), 16) * 2.5; k = 1 - prog(t, scan[1], scan[1] + .2)
        c = screen(c, np.dstack([m * .8 * k] * 3))
    c = vignette(c, .6)
    typed = 'PORT OF ROTTERDAM'; n = int(len(typed) * prog(t, tag_at, tag_at + .45))
    if n: c = chip(c, typed[:n], W / 2, 1290, 1.0, 'real', 40)
    c = label(c, '9.300 BOXES · 1.719.000 CARDS', W / 2, 1380, eo3(prog(t, tag_at + .5, tag_at + .8)), size=30, track=5)
    c = grain(c, t, .016)
    return footer(c, foot[0], foot[1])


def S_shell(t, dur=1.63, a='qfake.png', b='qreal.png', swaps=(.12, .62), q_at=.95, foot=('FOTO: DOUANE NEDERLAND', 'ONE REAL, ONE FAKE')):
    c = cache('shell_bg', lambda: bg_studio(1.0) * .7).copy()
    h = 450; A_, B_ = (CX, 600), (CX, 1130)
    sw = 0.
    for k in range(2):   # shell-game swaps
        sw += eio(prog(t, swaps[0] + k * .25, swaps[0] + k * .25 + .25))
    ph = sw * math.pi
    def pos(base):
        cy = 865 + (base[1] - 865) * math.cos(ph); dx = (base[1] - 865) / 265 * 230 * math.sin(ph); return CX + dx, cy
    for im_, base, sgn in sorted([(a, A_, 1), (b, B_, -1)], key=lambda r: -math.sin(ph) * (r[1][1] - 865)):
        x, y = pos(base); im = rgba(im_, h)
        c, _ = card3d(c, None, x, y, h, sgn * .12 * (1 - prog(t, .9, 1.2)), .04, sgn * -.03, img=im, thick=0, shadow=.75,
                      sweep=lerp(-.3, 1.3, prog(t, .8, 1.6)))
    qa = eo3(prog(t, q_at, q_at + .2))
    c = bigtext(c, '?', CX + 330, 865, qa, size=260, track=0)
    c = label(c, 'REAL OR FAKE?', W / 2, 1440, qa, size=46, track=8)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


TITLES = ['THE BACK', 'SPELLING', 'SMALL DETAILS', 'FOIL PATTERN', 'CORE LAYER']
def _deal_card(i):
    def mk():
        im = rgba('back_official_c.png', 400).copy(); im[..., :3] *= .40
        h, w = im.shape[:2]
        n = text_rgba(f'0{i + 1}', 120, track=-4); im = over_rgba(im, n, w / 2, h * .38)
        words = TITLES[i].split(' ')
        for k, wd in enumerate(words): tx = text_rgba(wd, 34, track=3); im = over_rgba(im, tx, w / 2, h * .64 + k * 42)
        return im
    return cache(f'deal{i}', mk)


def over_rgba(base, top, cx, cy):
    out = base.copy(); h, w = top.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(base.shape[1], x0 + w), min(base.shape[0], y0 + h)
    sub = top[ys - y0:ye - y0, xs - x0:xe - x0]; a = sub[..., 3:4]
    out[ys:ye, xs:xe, :3] = out[ys:ye, xs:xe, :3] * (1 - a) + sub[..., :3] * a
    return out


def S_deck(t, dur=3.06, at=.15, gap=.17, save_at=2.25, foot=('HOW TO SPOT A FAKE POKÉMON CARD', 'COMPARE WITH A VERIFIED ORIGINAL')):
    c = cache('deck_bg', lambda: bg_ink(2.0, (.24, .24, .24), seed=29) * .7).copy(); c = np.roll(c, int(-20 * t), 0)
    fl = cache('cf_sl3', lambda: shuchusen(0, cy=CY, n=150, seed=17)); c = c * (1 - fl[..., None] * .35)
    c = label(c, '5 CHECKS', W / 2, 370, eo3(prog(t, at - .1, at + .2)), size=60, track=10)
    for i in range(5):
        e = eo3(prog(t, at + i * gap, at + i * gap + .3))
        if e <= 0: continue
        ang = (i - 2) * 3; tx = [195, 540, 885, 368, 712][i]; ty = [630, 630, 630, 1050, 1050][i]
        x = lerp(CX, tx, e); y = lerp(1900, ty, e); a_ = lerp(-40, -ang, e)
        sp = _rot_sprite(_deal_card(i), a_ + 3 * math.sin(t * 1.3 + i))
        sh = sp.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * .7
        c = put_rgba(c, sh, x + 16, y + 26, e); c = put_rgba(c, sp, x, y, e)
        if e < 1: c = flash(c, x, y, 1 - e, 200, 260, .2)
    if t >= save_at:
        k = eo3(prog(t, save_at, save_at + .2)); bm = np.zeros((150, 120, 4), np.float32)
        ba = np.zeros((150, 120), np.float32); cv2.fillPoly(ba, [np.int32([[10, 5], [110, 5], [110, 145], [60, 100], [10, 145]])], 1., cv2.LINE_AA)
        bm[..., :3] = .98; bm[..., 3] = ba
        band = np.exp(-((gy - 1350) / 120) ** 2)[..., None]; c = c * (1 - .6 * band * k)
        c = put_rgba(c, bm, CX - 250, 1350, k, lerp(1.8, 1, k)); c = bigtext(c, 'SAVE THIS', CX + 60, 1350, k, size=76, track=4)
        c = flash(c, CX, 1350, 1 - prog(t, save_at, save_at + .3), 400, 150, .5)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC.update({'swarm': S_swarm, 'dive': S_dive, 'port': S_port, 'shell': S_shell, 'deck': S_deck})


# ================================================================ evidence print + loupe (v2 style for the checks)
def _print_img(name, h, border=.022):
    def mk():
        im = rgba(name, h); bh = int(h * border); out = np.ones((h + 2 * bh, im.shape[1] + 2 * bh, 4), np.float32)
        out[..., :3] = np.array([.95, .94, .92], np.float32); out[bh:bh + h, bh:bh + im.shape[1]] = im; out[..., 3] = 1
        return out, bh
    return cache(f'print_{name}_{h}', mk)


def _keys(path, t):
    if t <= path[0][0]: return path[0][1:]
    for a, b in zip(path, path[1:]):
        if t <= b[0]:
            e = eio((t - a[0]) / (b[0] - a[0])); return [lerp(p, q, e) for p, q in zip(a[1:], b[1:])]
    return path[-1][1:]


def S_evid(t, dur=3.0, img='venusaur.png', h=1150, cy=CY, yaw=(.10, -.05), pitch=(.10, .04), roll=(-.02, .015), loupe=None,
           chips=(), stamps=(), labels=(), impact=(), rings=(), foot=('', ''), world='desk', cam=None, marks=(), noir=None):
    """A photo print lying in a lit 3D desk scene (real depth, shadow, light sweep); a magnifier loupe glides over
    the detail being spoken. loupe = [[t, sx, sy, r, zoom], ...] in source px (r = lens radius on screen, 0 = hidden)."""
    c = cache('evid_bg', lambda: bg_noir(0) * .85).copy()
    c = c * (1 - .0) ; c = np.roll(c, int(10 * math.sin(t * .5)), 1)
    sp = np.exp(-((gx - CX) / 620) ** 2 - ((gy - cy) / 820) ** 2)[..., None]; c = screen(c, sp * .10)
    p = eio(t / dur)
    pr, bh = _print_img(img, h); ph, pw = pr.shape[:2]
    if pw > 1010:   # keep the print inside the frame
        k = 1010 / pw; pr = cv2.resize(pr, (int(pw * k), int(ph * k)), interpolation=cv2.INTER_AREA); ph, pw = pr.shape[:2]; bh = int(bh * k)
    c, q = card3d(c, None, CX + lerp(-12, 12, p), cy, ph, lerp(yaw[0], yaw[1], p), lerp(pitch[0], pitch[1], p), lerp(roll[0], roll[1], p),
                  img=pr, thick=3, shadow=.8, sweep=lerp(-.4, 1.4, prog(t, .2, min(dur, 2.4))))
    src_im, _ = _src(img); sh_, sw_ = src_im.shape[:2]
    inner = np.float32([[bh, bh], [pw - bh, bh], [pw - bh, ph - bh], [bh, ph - bh]]) * np.float32([1, 1])
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw_, 0], [sw_, sh_], [0, sh_]]),
                                     cv2.perspectiveTransform(inner[None], cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), q.astype(np.float32)))[0])
    def S2(x, y):
        v = cv2.perspectiveTransform(np.float32([[[x, y]]]), Hm)[0, 0]; return float(v[0]), float(v[1])
    sc = abs(S2(sw_, 0)[0] - S2(0, 0)[0]) / sw_
    for R in rings:   # [sx, sy, r, t0, t1, col]
        a = prog(t, R[3], R[3] + .22) * (1 - prog(t, R[4], R[4] + .2) if len(R) > 4 and R[4] else 1)
        if a > 0:
            x, y = S2(R[0], R[1]); m = np.zeros((H, W), np.float32); cv2.circle(m, (int(x), int(y)), int(R[2] * sc * lerp(1.3, 1, a)), 1., 5, cv2.LINE_AA)
            col = np.array(R[5] if len(R) > 5 else WHITE, np.float32); c = c * (1 - m[..., None] * a) + col * m[..., None] * a
    if loupe:
        lx_, ly_, r, zm = _keys(loupe, t)
        if r > 8:
            x, y = S2(lx_, ly_); k = sc * zm
            M = np.float32([[k, 0, x - k * lx_], [0, k, y - k * ly_]])
            mag = cv2.warpAffine(src_im, M, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32) / 255
            mag = np.clip((mag - .5) * 1.08 + .5, 0, 1)
            d = np.sqrt((gx - x) ** 2 + (gy - y) ** 2)
            disk = np.clip(r - d, 0, 1.5)[..., None] / 1.5
            sh = np.clip((r + 26) - np.sqrt((gx - x - 18) ** 2 + (gy - y - 30) ** 2), 0, 40)[..., None] / 40
            c = c * (1 - sh * .55)
            c = c * (1 - disk) + mag * disk
            glass = np.exp(-((gx - (x - r * .35)) ** 2 + (gy - (y - r * .45)) ** 2) / (2 * (r * .35) ** 2))[..., None] * disk
            c = screen(c, glass * .22)
            rim = (np.abs(d - r - 7) < 8).astype(np.float32); rim = cv2.GaussianBlur(rim, (0, 0), 1.2)[..., None]
            shade = (.55 + .45 * np.clip(((gx - x) * -.6 + (gy - y) * -.8) / r, -1, 1))[..., None]
            c = c * (1 - rim) + rim * shade * np.array([.86, .86, .88], np.float32)
            ang = math.radians(48); hx0, hy0 = x + (r + 14) * math.cos(ang), y + (r + 14) * math.sin(ang)
            hm = np.zeros((H, W), np.float32); cv2.line(hm, (int(hx0), int(hy0)), (int(hx0 + 300 * math.cos(ang)), int(hy0 + 300 * math.sin(ang))), 1., 34, cv2.LINE_AA)
            hs = cv2.GaussianBlur(hm, (0, 0), 14)[..., None]; c = c * (1 - hs * .5)
            c = c * (1 - hm[..., None]) + hm[..., None] * .09
    if cam:   # camera push-in: print scene zooms around the point, then dissolves into a full-res view of the photo
        csx, csy, z = _keys(cam, t)
        if z > 1.01:
            X0, Y0 = S2(csx, csy); a = eio(min(1., (z - 1) / .7))
            tx, ty = lerp(X0, CX, a), lerp(Y0, CY, a)
            Mz = np.float32([[z, 0, tx - z * X0], [0, z, ty - z * Y0]])
            zc = cv2.warpAffine(c, Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            k = sc * z; Mp = np.float32([[k, 0, tx - k * csx], [0, k, ty - k * csy]])
            ph_ = cv2.warpAffine(src_im, Mp, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 12, 13)).astype(np.float32) / 255
            ph_ = np.clip((ph_ - .5) * 1.08 + .5, 0, 1)
            c = zc * (1 - a) + ph_ * a
            if not marks:
                d = (gx / W * .7 + gy / H * .5) - ((t * .45) % 1.8 - .3)   # moving light on the close-up
                c = screen(c, np.dstack([np.exp(-(d / .07) ** 2) * .16 * a] * 3))
            if noir is not None:   # editorial noir: everything dims except a soft spot on the text line
                nk = eo3(prog(t, noir[0], noir[0] + .4)) * a
                spot = np.exp(-((gx - CX) / 560) ** 2 - ((gy - CY) / 105) ** 4)[..., None]
                c = c * (1 - noir[1] * nk * (1 - spot))
            for mk_ in marks:   # yellow marker sweeping across the spoken words (source rect), one smooth stroke
                (x0, y0, x1, y1), m0, m1 = mk_
                u = eio(prog(t, m0, m1))
                if u <= 0: continue
                X0_, Y0_ = Mp[0, 0] * x0 + Mp[0, 2], Mp[1, 1] * y0 + Mp[1, 2]; X1_, Y1_ = Mp[0, 0] * x1 + Mp[0, 2], Mp[1, 1] * y1 + Mp[1, 2]
                mm = np.zeros((H, W), np.float32); pad = (Y1_ - Y0_) * .18
                cv2.rectangle(mm, (int(X0_ - pad), int(Y0_ - pad)), (int(lerp(X0_, X1_, u) + pad), int(Y1_ + pad)), 1., -1)
                mm = cv2.GaussianBlur(mm, (0, 0), 2.5)[..., None] * a
                hl = c * np.array([1.0, .86, .32], np.float32) * 1.18
                c = c * (1 - mm) + np.clip(hl, 0, 1) * mm
    c = vignette(c, .55)
    for C in chips:   # [text, kind, sx, sy, t0, (t1)]  source coords
        x, y = S2(C[2], C[3]); c = chip(c, C[0], x, y, prog(t, C[4], C[4] + .2) * (1 - prog(t, C[5], C[5] + .15) if len(C) > 5 else 1), C[1])
    for Lb in labels:   # [text, t0, y, (size), (t1)]  screen y
        a = eo3(prog(t, Lb[1], Lb[1] + .3)) * (1 - prog(t, Lb[4], Lb[4] + .15) if len(Lb) > 4 else 1)
        c = label(c, Lb[0], W / 2, Lb[2], a, size=Lb[3] if len(Lb) > 3 else 36, track=6)
    shk = 0
    for st in stamps:   # [text, t0, x, y, rot, size] screen
        c = put_stamp(c, st[0], st[2], st[3], t, st[1], rot=st[4], size=st[5], col=RED, seed=len(st[0]))
        f = (1 - prog(t, st[1] + .1, st[1] + .35)) * (t >= st[1] + .1); shk = max(shk, 12 * f)
    for hit in impact: c = mhit(c, t, hit)
    if shk: c = np.roll(c, int(shk * math.sin(t * 95)), 1)
    c = grain(c, t, .014)
    return footer(c, foot[0], foot[1])


def S_deck2(t, dur=1.7, ticks=(.15, .3, .45, .6, .75), title='CHECK ALL 5', foot=('ONE TEST IS NOT ENOUGH', 'RUN ALL FIVE CHECKS')):
    """Same 3+2 check cards as the hook, already laid out; each gets a white tick in turn."""
    c = cache('deck_bg', lambda: bg_ink(2.0, (.24, .24, .24), seed=29) * .7).copy(); c = np.roll(c, int(-20 * t), 0)
    fl = cache('cf_sl3', lambda: shuchusen(0, cy=CY, n=150, seed=17)); c = c * (1 - fl[..., None] * .35)
    c = label(c, title, W / 2, 370, 1., size=60, track=10)
    for i in range(5):
        x, y = [195, 540, 885, 368, 712][i], [630, 630, 630, 1050, 1050][i]
        k = eo3(prog(t, ticks[i], ticks[i] + .15))
        sp = _rot_sprite(_deal_card(i), (i - 2) * -3 + 3 * math.sin(t * 1.3 + i))
        if k > 0: sp = sp.copy(); sp[..., :3] = sp[..., :3] * (1 + .5 * k)
        sh = sp.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * .7
        c = put_rgba(c, sh, x + 16, y + 26); c = put_rgba(c, sp, x, y, 1., 1 + .06 * k * (1 - prog(t, ticks[i] + .15, ticks[i] + .35)))
        if k > 0:
            mk = np.zeros((110, 110, 4), np.float32); ca = np.zeros((110, 110), np.float32); cv2.circle(ca, (55, 55), 50, 1., -1, cv2.LINE_AA)
            tk = np.zeros((110, 110), np.float32); cv2.polylines(tk, [np.int32([[30, 57], [48, 76], [82, 36]])], False, 1., 11, cv2.LINE_AA)
            mk[..., :3] = (1 - tk[..., None]) * .98 + tk[..., None] * .04; mk[..., 3] = ca
            c = put_rgba(c, mk, x + 95, y - 150, k, lerp(1.7, 1, k)); c = flash(c, x, y, 1 - prog(t, ticks[i], ticks[i] + .25), 220, 300, .35)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


SC.update({'evid': S_evid, 'deck2': S_deck2})


# ================================================================ split-screen fake/real comparison with twin magnifiers
def _loupe(c, src_im, k, x, y, sx, sy, r, zm, a=1.):
    """Magnifier lens at screen (x,y) showing source point (sx,sy) at k*zm screen px per source px."""
    if r < 8 or a <= 0: return c
    kk = k * zm; M = np.float32([[kk, 0, x - kk * sx], [0, kk, y - kk * sy]])
    mag = cv2.warpAffine(src_im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 12, 13)).astype(np.float32) / 255
    mag = np.clip((mag - .5) * 1.1 + .5, 0, 1)
    d = np.sqrt((gx - x) ** 2 + (gy - y) ** 2); disk = (np.clip(r - d, 0, 1.5) / 1.5)[..., None] * a
    sh = (np.clip((r + 22) - np.sqrt((gx - x - 14) ** 2 + (gy - y - 22) ** 2), 0, 34) / 34)[..., None] * a
    c = c * (1 - sh * .5); c = c * (1 - disk) + mag * disk
    glass = np.exp(-((gx - (x - r * .35)) ** 2 + (gy - (y - r * .45)) ** 2) / (2 * (r * .35) ** 2))[..., None] * disk
    c = screen(c, glass * .2)
    rim = (np.abs(d - r - 6) < 7).astype(np.float32); rim = cv2.GaussianBlur(rim, (0, 0), 1.1)[..., None] * a
    shade = (.55 + .45 * np.clip(((gx - x) * -.6 + (gy - y) * -.8) / r, -1, 1))[..., None]
    return c * (1 - rim) + rim * shade * np.array([.86, .86, .88], np.float32)


def S_split(t, dur=4.2, img='jir_c.png', spots=(), half_w=560, r=150, zm=2.3, labels=('FAKE', 'REAL'), foot=('', '')):
    """Fake (top) and real (bottom) halves look at the same circled spot at the same time; the camera glides
    gently between spots (no whips) and a magnifier sits on the spot in each half.
    spots = [[t0, fx, fy, rx, ry, caption], ...] in source px (fake point, real point)."""
    src_im, _ = _src(img)
    c = cache('split_bg', lambda: bg_noir(0) * .55).copy()
    k = W / half_w; HALVES = ((0, 958, 560), (962, H, 1290))   # (top, bottom, focus y): full-bleed halves, focus kept clear of logo and captions
    # camera targets: ease between consecutive spots over 0.55 s, slow drift while resting
    j = 0
    while j + 1 < len(spots) and t >= spots[j + 1][0]: j += 1
    cur = spots[j]; prev = spots[j - 1] if j > 0 else cur
    e = eio(prog(t, cur[0], cur[0] + .55)) if j > 0 else 1.
    drift = (t - cur[0]) * 6
    pts = [(lerp(prev[1], cur[1], e) + drift, lerp(prev[2], cur[2], e)), (lerp(prev[3], cur[3], e) + drift, lerp(prev[4], cur[4], e))]
    lens_a = prog(t, cur[0] + (.45 if j > 0 else .25), cur[0] + (.7 if j > 0 else .5))
    for h_, ((top, bot, fy), (sx, sy), lab) in enumerate(zip(HALVES, pts, labels)):
        M = np.float32([[k, 0, W / 2 - k * sx], [0, k, fy - k * sy]])
        view = cv2.warpAffine(src_im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 12, 13)).astype(np.float32) / 255
        band = ((gy >= top) & (gy < bot)).astype(np.float32)[..., None]
        c = c * (1 - band) + view * band
        zm_ = cur[6] if len(cur) > 6 else zm; r_ = cur[7] if len(cur) > 7 else r
        c = _loupe(c, src_im, k, W / 2, fy, sx, sy, r_, zm_, lens_a)
        c = chip(c, lab, 110, (top + 270) if h_ == 0 else (top + 60), prog(t, .05 + .1 * h_, .3 + .1 * h_), 'fake' if h_ == 0 else 'real', 34)
    ln = np.zeros((H, W), np.float32); cv2.line(ln, (0, 960), (W, 960), 1., 4); c = c * (1 - ln[..., None]) + ln[..., None] * .9
    c = c * (1 - .55 * np.clip((gy - 1480) / 440, 0, 1)[..., None]) * (1 - .45 * np.clip((330 - gy) / 330, 0, 1)[..., None])   # depth: dark top/bottom for logo + captions
    c = vignette(c, .45)
    if cur[5]:
        la = eo3(prog(t, cur[0] + .3, cur[0] + .6))
        bar = np.exp(-((gy - 960) / 34) ** 6)[..., None]; c = c * (1 - .85 * bar * la)
        c = label(c, cur[5], W / 2, 960, la, size=34, track=6)
    c = grain(c, t, .014)
    return footer(c, foot[0], foot[1])


SC.update({'split': S_split})


def S_layers2(t, dur=2.67, beam_at=.35):
    """Core layer, full frame and animated: REAL (top half) / FAKE (bottom half). The stack bursts open into
    front / black core / back, layers float; a flickering beam rises from below with light particles: on the real
    card they hit the black core and scatter as sparks, on the fake they shoot through. Labelled ILLUSTRATION."""
    c = cache('lay2_bg', lambda: bg_ink(2.0, (.20, .20, .20), seed=17) * .7).copy(); c = np.roll(c, int(-25 * t), 0)
    push = lerp(1.0, 1.08, eio(t / dur))
    ex = eback(prog(t, .05, .55)) if t > .05 else 0.          # burst open with a little overshoot
    on = prog(t, beam_at, beam_at + .25); flick = on * (.75 + .25 * math.sin(t * 47) * math.sin(t * 13)) if on < 1 else (.92 + .08 * math.sin(t * 31))
    for top, bot, real in ((0, 958, True), (962, H, False)):
        cy = 560 if real else 1300
        half = ((gy >= top) & (gy < bot)).astype(np.float32)[..., None]
        sub = c.copy()
        w, d, th = 820 * push, 300 * push, 30; gap = lerp(0, 120, ex) * push
        layers = [(0, (.20, .36, .70))] + ([(1, (.03, .03, .03))] if real else []) + [(2 if real else 1, (.86, .83, .72))]
        base_y = cy + (gap if real else gap * .5) + 60
        core_y = base_y - gap - 10 if real else top + 30
        cone = np.clip(1 - np.abs(gx - CX) / (180 + (bot - gy) * .18), 0, 1) * (gy > core_y) * (gy < bot)
        sub = screen(sub, np.dstack([cone * .45 * flick] * 3))
        # light particles rising through the beam
        rng = np.random.default_rng(7 if real else 8); n = 70
        px0 = rng.uniform(-1, 1, n); ph = rng.uniform(0, 1, n); spd = rng.uniform(.8, 1.3, n)
        pm = np.zeros((H, W), np.float32); spark = np.zeros((H, W), np.float32)
        if t > beam_at:
            for k_ in range(n):
                u = ((t - beam_at) * .9 * spd[k_] + ph[k_]) % 1.0
                y = lerp(bot, (core_y if real else top - 40), u)
                x = CX + px0[k_] * (120 + (bot - y) * .12)
                if real and u > .93:   # hits the core: spark
                    cv2.circle(spark, (int(x + px0[k_] * 40), int(core_y + 6)), 5, 1., -1)
                else:
                    cv2.circle(pm, (int(x), int(y)), 3, 1., -1)
            pm = cv2.GaussianBlur(pm, (0, 0), 3) * 2.2; spark = cv2.GaussianBlur(spark, (0, 0), 6) * 3
            sub = screen(sub, np.dstack([np.clip(pm, 0, 1) * .9 * on] * 3)); sub = screen(sub, np.dstack([np.clip(spark, 0, 1) * .8 * on] * 3))
        for k, col in layers:
            fl = math.sin(t * 2.2 + k * 1.3) * 9 * ex; dx = math.sin(t * 1.4 + k) * 10 * ex
            y = base_y - gap * k + fl
            pts = np.int32([[CX - w / 2 + dx, y], [CX + w / 2 - d + dx, y], [CX + w / 2 + dx, y - d * .45], [CX - w / 2 + d + dx, y - d * .45]])
            side = np.int32([pts[0], pts[1], pts[1] + [0, th], pts[0] + [0, th]])
            m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [side], 1., cv2.LINE_AA); sub = sub * (1 - m[..., None]) + np.array(col, np.float32) * .6 * m[..., None]
            m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [pts], 1., cv2.LINE_AA); sub = sub * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
            r = np.zeros((H, W), np.float32); cv2.polylines(r, [pts], True, 1., 2, cv2.LINE_AA); sub = screen(sub, np.dstack([r] * 3), .5)
        if real:
            g = np.exp(-((gx - CX) / 320) ** 2 - ((gy - (core_y + 30)) / 50) ** 2)[..., None]; sub = screen(sub, g * .4 * flick)
        else:
            g = np.exp(-((gx - CX) / 300) ** 2 - ((gy - (base_y - gap - 170)) / 170) ** 2)[..., None]; sub = screen(sub, g * .75 * flick)
        c = c * (1 - half) + sub * half
        c = chip(c, 'REAL' if real else 'FAKE', 110, (top + 270) if real else (top + 60), prog(t, .05 + (0 if real else .1), .3 + (0 if real else .1)), 'real' if real else 'fake', 34)
        c = label(c, 'BLACK CORE BLOCKS THE LIGHT' if real else 'NO CORE · LIGHT GETS THROUGH', W / 2, (cy + 260) if real else (top + 150),
                  eo3(prog(t, beam_at + .35 + (0 if real else .2), beam_at + .65 + (0 if real else .2))), size=34, track=5)
    ln = np.zeros((H, W), np.float32); cv2.line(ln, (0, 960), (W, 960), 1., 4); c = c * (1 - ln[..., None]) + ln[..., None] * .9
    bar = np.exp(-((gy - 960) / 30) ** 6)[..., None]; c = c * (1 - .85 * bar)
    c = label(c, 'ILLUSTRATION', W / 2, 960, 1., size=24, track=8)
    c = c * (1 - .55 * np.clip((gy - 1480) / 440, 0, 1)[..., None])
    c = grain(vignette(c, .45), t)
    return footer(c, 'CORE LAYER', 'FRONT · BLACK CORE · BACK')


SC.update({'layers2': S_layers2})


# ================================================================ trial hook: "your binder" with fakes hiding in it
def _binder_page(cards, ch=400):
    def mk():
        PW, PH = 1040, 1400
        pg = np.zeros((PH, PW, 3), np.float32) + .055
        pg += noise(PH, PW, 60, 21, 2)[..., None] * .025            # leather-ish grain
        pos = []
        cw = int(ch * .716); gxp, gyp = (PW - 3 * cw) // 4, (PH - 3 * ch) // 4
        for i, nm in enumerate(cards):
            r, cl = divmod(i, 3); x0 = gxp + cl * (cw + gxp); y0 = gyp + r * (ch + gyp)
            # sleeve pocket: slightly lighter rounded rect + inner shadow
            cv2.rectangle(pg, (x0 - 14, y0 - 14), (x0 + cw + 14, y0 + ch + 14), (.10, .10, .11), -1)
            im = rgba(nm, ch); im = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA) if abs(im.shape[1] - cw) > 2 else im[:, :cw]
            a = im[..., 3:4]; sub = pg[y0:y0 + im.shape[0], x0:x0 + im.shape[1]]
            pg[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] = sub * (1 - a) + im[..., :3] * a
            pos.append((x0 + cw / 2, y0 + ch / 2, cw, ch))
        return pg, pos
    return cache('binder_' + '_'.join(cards), mk)


def S_binder(t, dur=4.15, cards=(), fakes=(), fake_at=3.2, gap=.12, foot=('YOUR COLLECTION', 'HOW MANY ARE REAL?')):
    """A binder page of nine sleeved cards, slow 3D drift with a sleeve sheen; on the cue the fakes glitch
    and get FAKE stamps one by one (genuine cards stay clean and dim slightly)."""
    pg, pos = _binder_page(list(cards))
    pg = pg.copy(); PH, PW = pg.shape[:2]
    for j, i in enumerate(fakes):   # glitch on the fake cards just before the stamp
        g0 = fake_at + j * gap - .22
        if g0 <= t <= g0 + .26:
            x, y, cw, ch = pos[i]; x0, y0 = int(x - cw / 2), int(y - ch / 2); sl = pg[y0:y0 + ch, x0:x0 + cw].copy()
            k = int(10 + 14 * math.sin(t * 90)); sl[..., 0] = np.roll(sl[..., 0], k, 1); sl[..., 2] = np.roll(sl[..., 2], -k, 1)
            band = (np.sin(np.arange(ch) * .7 + t * 80) > .6)[:, None]; sl = np.where(band[..., None], np.roll(sl, k * 2, 1), sl)
            pg[y0:y0 + ch, x0:x0 + cw] = sl
    dimf = eo3(prog(t, fake_at + len(fakes) * gap, fake_at + len(fakes) * gap + .3))
    if dimf > 0:
        for i, (x, y, cw, ch) in enumerate(pos):
            if i not in fakes:
                pg[int(y - ch / 2):int(y + ch / 2), int(x - cw / 2):int(x + cw / 2)] *= 1 - .35 * dimf
    # sleeve sheen sweeping across the page
    d = (np.linspace(0, 1, PW)[None, :] * .8 + np.linspace(0, 1, PH)[:, None] * .4) - lerp(-.3, 1.4, (t / dur))
    pg = 1 - (1 - pg) * (1 - (np.exp(-(d / .06) ** 2) * .22)[..., None])
    # camera: page tilted in 3D, slow push and drift
    p = eio(t / dur); z = lerp(1.0, 1.12, p)
    w2, h2 = PW / 2 * z, PH / 2 * z; cx, cy = CX + lerp(-18, 18, p), CY + 20
    tilt = lerp(.10, .04, p)
    dst = np.float32([[cx - w2 * (1 - tilt), cy - h2], [cx + w2 * (1 - tilt), cy - h2], [cx + w2, cy + h2], [cx - w2, cy + h2]])
    Mw = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), dst)
    c = cache('binder_bg', lambda: bg_noir(0) * .5).copy()
    sh = np.zeros((H, W), np.float32); cv2.fillPoly(sh, [np.int32(dst + [16, 30])], 1.); sh = cv2.GaussianBlur(sh, (0, 0), 30)
    c = c * (1 - .7 * sh[..., None])
    wp = cv2.warpPerspective(pg, Mw, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.warpPerspective(np.ones((PH, PW), np.float32), Mw, (W, H))[..., None]
    c = c * (1 - m) + wp * m
    shk = 0
    for j, i in enumerate(fakes):
        x, y, cw, ch = pos[i]; sx, sy = cv2.perspectiveTransform(np.float32([[[x, y]]]), Mw)[0, 0]
        st = fake_at + j * gap
        c = put_stamp(c, 'FAKE', sx, sy, t, st, rot=-14 + 9 * j, size=66, col=RED, seed=3 + j)
        shk = max(shk, 10 * (1 - prog(t, st + .05, st + .3)) * (t >= st + .05))
    if shk: c = np.roll(c, int(shk * math.sin(t * 95)), 1)
    c = mhit(c, t, fake_at + .02, .45) if t >= fake_at else c
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


SC.update({'binder': S_binder})


# ================================================================ trial hook v2: flipping binder pages + strong fake reveal
def _rings(pg):
    out = pg.copy(); PH = out.shape[0]
    out[:, :46] *= .45
    for ry in (PH * .2, PH * .5, PH * .8):
        m = np.zeros(out.shape[:2], np.float32); cv2.ellipse(m, (24, int(ry)), (30, 62), 0, 0, 360, 1., 9, cv2.LINE_AA)
        hl = np.zeros_like(m); cv2.ellipse(hl, (18, int(ry) - 10), (22, 50), 0, 200, 320, 1., 3, cv2.LINE_AA)
        out = out * (1 - m[..., None]) + m[..., None] * .55; out = out * (1 - hl[..., None]) + hl[..., None] * .95
    return out


def S_binder2(t, dur=4.15, pages=(), fakes=(), flips=((.25, 1.05), (1.2, 2.25)), fake_at=3.27, gap=.14, foot=('YOUR COLLECTION', 'HOW MANY ARE REAL?')):
    """Open binder up close; pages flip over in 3D (card backs through the sleeves on the turning side), landing on
    the page where fakes hide; on the cue: red flash + colour split, camera punches toward the fakes, fakes glitch
    with a pulsing red rim and big FAKE stamps, genuine cards fall into shadow."""
    pgs = [cache('pgR_' + '_'.join(p_), (lambda p_=p_: _rings(_binder_page(list(p_))[0]))) for p_ in pages]
    _, pos = _binder_page(list(pages[-1]))
    back = cache('pg_back', lambda: _rings(_binder_page(['back_official_c.png'] * 9)[0])[:, ::-1].copy() * .8)
    PH, PW = pgs[0].shape[:2]
    # which page is lying flat, which is turning
    k = 0; theta = 0.
    for i, (a, b) in enumerate(flips):
        if t >= b: k = i + 1
        elif t >= a: k = i; theta = math.pi * eio((t - a) / (b - a)); break
    turning = theta > 0
    under = pgs[min(k + 1, len(pgs) - 1)] if turning else pgs[min(k, len(pgs) - 1)]
    under = under.copy()
    # fake reveal on the final page
    rv = t >= fake_at - .25
    if rv and not turning and k >= len(pgs) - 1:
        for j, i in enumerate(fakes):
            g0 = fake_at + j * gap - .22
            x, y, cw, ch = pos[i]; x0, y0 = int(x - cw / 2), int(y - ch / 2)
            if g0 <= t <= g0 + .26:
                sl = under[y0:y0 + ch, x0:x0 + cw].copy(); kk = int(12 + 16 * math.sin(t * 90))
                sl[..., 0] = np.roll(sl[..., 0], kk, 1); sl[..., 2] = np.roll(sl[..., 2], -kk, 1)
                band = (np.sin(np.arange(ch) * .6 + t * 85) > .55)[:, None]; sl = np.where(band[..., None], np.roll(sl, kk * 2, 1), sl)
                under[y0:y0 + ch, x0:x0 + cw] = sl
        dk = eo3(prog(t, fake_at, fake_at + .35))
        if dk > 0:
            mask = np.ones(under.shape[:2], np.float32)
            for i in fakes:
                x, y, cw, ch = pos[i]; mask[int(y - ch / 2) - 16:int(y + ch / 2) + 16, int(x - cw / 2) - 16:int(x + cw / 2) + 16] = 0
            mask = cv2.GaussianBlur(mask, (0, 0), 12)[..., None]
            gray = under.mean(2, keepdims=True)
            under = under * (1 - mask * dk) + (gray * .25) * mask * dk
            for j, i in enumerate(fakes):   # pulsing red rim
                x, y, cw, ch = pos[i]; r = np.zeros(under.shape[:2], np.float32)
                cv2.rectangle(r, (int(x - cw / 2) - 10, int(y - ch / 2) - 10), (int(x + cw / 2) + 10, int(y + ch / 2) + 10), 1., 6)
                r = cv2.GaussianBlur(r, (0, 0), 5) * 1.6 + cv2.GaussianBlur(r, (0, 0), 22) * 1.2
                a = prog(t, fake_at + j * gap, fake_at + j * gap + .12) * (.75 + .25 * math.sin(t * 14 + j))
                under = under + np.clip(r, 0, 1)[..., None] * np.array(RED, np.float32) * a * dk
    # camera: binder close, tilted in 3D, drifting; punch toward the fakes on the reveal
    p = eio(t / dur); z = lerp(.86, .93, p)
    fx = np.mean([pos[i][0] for i in fakes]) if fakes else PW / 2; fy = np.mean([pos[i][1] for i in fakes]) if fakes else PH / 2
    pu = eback(prog(t, fake_at, fake_at + .35)) if t >= fake_at else 0.
    z *= 1 + .32 * pu
    ax = lerp(PW / 2, fx, .6 * pu); ay = lerp(PH / 2, fy, .6 * pu)
    cx, cy = CX + 40 + lerp(-15, 15, p), CY + 20
    tilt = lerp(.09, .05, p) + .02 * math.sin(t * .9)
    def P(x, y):   # page px -> screen (homography with keystone tilt)
        u = (x - ax) * z; v = (y - ay) * z; ky = 1 - tilt * (1 - (y / PH))
        return cx + u * ky, cy + v
    dst = np.float32([P(0, 0), P(PW, 0), P(PW, PH), P(0, PH)])
    Mw = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), dst)
    c = cache('binder_bg', lambda: bg_noir(0) * .5).copy()
    wp = cv2.warpPerspective(under, Mw, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.warpPerspective(np.ones((PH, PW), np.float32), Mw, (W, H))[..., None]
    c = c * (1 - m) + wp * m
    if turning:   # the turning page: rotate about the spine (x=0) toward the camera
        F = 2600.
        def Q(x, y):
            X = x * math.cos(theta); Z = -x * math.sin(theta); s_ = F / (F + Z)
            return (X * s_), ((y - PH / 2) * s_ + PH / 2)
        quad = np.float32([Q(0, 0), Q(PW, 0), Q(PW, PH), Q(0, PH)])
        img = pgs[k] if theta < math.pi / 2 else back
        shade = lerp(1.0, .55, abs(math.sin(theta)))
        qs = cv2.perspectiveTransform(quad[None], Mw)[0]
        if theta >= math.pi / 2: qs = qs[[1, 0, 3, 2]]
        # shadow of the lifted page on the page below
        shm = np.zeros((H, W), np.float32); cv2.fillPoly(shm, [np.int32(qs + [40 * math.sin(theta), 40])], 1.)
        c = c * (1 - cv2.GaussianBlur(shm, (0, 0), 40)[..., None] * .55 * math.sin(theta))
        Mt = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), qs.astype(np.float32))
        wt = cv2.warpPerspective(img * shade, Mt, (W, H), flags=cv2.INTER_LINEAR)
        mt = cv2.warpPerspective(np.ones((PH, PW), np.float32), Mt, (W, H))[..., None]
        sheen = np.exp(-((gx - (qs[:, 0].mean())) / 120) ** 2)[..., None] * .18 * math.sin(theta)
        c = c * (1 - mt) + screen(wt, sheen) * mt
    # reveal: red flash + colour split + stamps + shake
    shk = 0
    if t >= fake_at and not turning:
        fl = 1 - prog(t, fake_at, fake_at + .3)
        c = c + np.array(RED, np.float32) * .35 * fl
        if fl > .3:
            sh_ = int(10 * fl); c[..., 0] = np.roll(c[..., 0], sh_, 1); c[..., 2] = np.roll(c[..., 2], -sh_, 1)
        for j, i in enumerate(fakes):
            x, y, cw, ch = pos[i]; sx, sy = cv2.perspectiveTransform(np.float32([[[x, y]]]), Mw)[0, 0]
            st = fake_at + j * gap
            c = put_stamp(c, 'FAKE', sx, sy, t, st, rot=-14 + 10 * j, size=82, col=RED, seed=3 + j)
            shk = max(shk, 14 * (1 - prog(t, st + .04, st + .3)) * (t >= st + .04))
    if shk: c = np.roll(c, int(shk * math.sin(t * 95)), 1)
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


SC.update({'binder2': S_binder2})


# ================================================================ trial hook v3: open binder spread, curling page turns, handheld camera
def _kf(t, keys):
    if t <= keys[0][0]: return np.array(keys[0][1], np.float64)
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b: return np.array(va, np.float64) + (np.array(vb, np.float64) - np.array(va, np.float64)) * eio((t - a) / (b - a))
    return np.array(keys[-1][1], np.float64)


def S_binder3(t, dur=4.15, pages=(), fakes=(), flips=((.15, .95), (1.05, 2.0)), fake_at=3.27, gap=.14, foot=('YOUR COLLECTION', 'HOW MANY ARE REAL?')):
    pgs = [cache('pgR_' + '_'.join(p_), (lambda p_=p_: _rings(_binder_page(list(p_))[0]))) for p_ in pages]
    _, pos = _binder_page(list(pages[-1]))
    back = cache('pg_back3', lambda: _rings(np.ascontiguousarray(_binder_page(['back_official_c.png'] * 9)[0][:, ::-1])) * .9)
    PH, PW = pgs[0].shape[:2]
    k = 0; theta = 0.
    for i, (a, b) in enumerate(flips):
        if t >= b: k = i + 1
        elif t >= a: k = i; x_ = (t - a) / (b - a); theta = math.pi * (.45 * x_ + .55 * eio(x_)); break
    turning = theta > 0
    right = (pgs[min(k + 1, len(pgs) - 1)] if turning else pgs[min(k, len(pgs) - 1)]).copy()
    last = (not turning) and k >= len(pgs) - 1
    fx = float(np.mean([pos[i][0] for i in fakes])); fy = float(np.mean([pos[i][1] for i in fakes]))
    # ---- reveal edits on the right page texture
    if last and t >= fake_at - .25:
        for j, i in enumerate(fakes):
            g0 = fake_at + j * gap - .22; x, y, cw, ch = pos[i]; x0, y0 = int(x - cw / 2), int(y - ch / 2)
            if g0 <= t <= g0 + .26:
                sl = right[y0:y0 + ch, x0:x0 + cw].copy(); kk = int(12 + 16 * math.sin(t * 90))
                sl[..., 0] = np.roll(sl[..., 0], kk, 1); sl[..., 2] = np.roll(sl[..., 2], -kk, 1)
                band = (np.sin(np.arange(ch) * .6 + t * 85) > .55)[:, None]; sl = np.where(band[..., None], np.roll(sl, kk * 2, 1), sl)
                right[y0:y0 + ch, x0:x0 + cw] = sl
        dk = eo3(prog(t, fake_at, fake_at + .35))
        if dk > 0:
            mask = np.ones(right.shape[:2], np.float32)
            for i in fakes:
                x, y, cw, ch = pos[i]; mask[int(y - ch / 2) - 16:int(y + ch / 2) + 16, int(x - cw / 2) - 16:int(x + cw / 2) + 16] = 0
            mask = cv2.GaussianBlur(mask, (0, 0), 12)[..., None]
            right = right * (1 - mask * dk) + right.mean(2, keepdims=True) * .22 * mask * dk
            for j, i in enumerate(fakes):
                x, y, cw, ch = pos[i]; r = np.zeros(right.shape[:2], np.float32)
                cv2.rectangle(r, (int(x - cw / 2) - 10, int(y - ch / 2) - 10), (int(x + cw / 2) + 10, int(y + ch / 2) + 10), 1., 6)
                r = cv2.GaussianBlur(r, (0, 0), 5) * 1.6 + cv2.GaussianBlur(r, (0, 0), 22) * 1.2
                a = prog(t, fake_at + j * gap, fake_at + j * gap + .12) * (.75 + .25 * math.sin(t * 14 + j))
                right = right + np.clip(r, 0, 1)[..., None] * np.array(RED, np.float32) * a * dk
    # ---- camera (target x,y | distance | pitch | yaw | roll), handheld on top
    f1a, f1b = flips[0]; f2a, f2b = flips[1]
    # one continuous move: frog's-eye at table level -> first-person look down at "your" binder, never stopping
    m1 = min(t / (fake_at + .15), 1.); e1 = 1 - (1 - m1) ** 2.2
    tx = lerp(PW * .05, PW * .48, e1); ty = lerp(PH * .30, PH * .52, e1)
    D = lerp(2500, 1300, e1); pit = lerp(1.20, .10, e1); yaw = lerp(.28, .02, e1); roll = lerp(.03, 0, e1)
    m2 = eio(prog(t, fake_at - .1, dur + .4))
    tx = lerp(tx, fx, m2); ty = lerp(ty, fy, m2); D -= 260 * m2 + 60 * t / dur
    hh = lambda w_, ph: math.sin(t * w_ + ph) + .5 * math.sin(t * w_ * 2.3 + ph * 1.7)
    tx += 6 * hh(1.2, .3); ty += 5 * hh(1., 1.1); yaw += .007 * hh(.8, 2.); roll += .004 * hh(.7, .7)
    T = np.array([tx, ty, 0.]); C = T + D * np.array([math.sin(pit) * math.sin(yaw), math.sin(pit) * math.cos(yaw), math.cos(pit)])
    F = T - C; F /= np.linalg.norm(F); Uw = np.array([math.sin(roll), -math.cos(roll), 0.])
    R = np.cross(Uw, F); R /= np.linalg.norm(R); U = np.cross(F, R); fl = 1500.
    def proj(P):
        P = np.atleast_2d(np.asarray(P, np.float64)) - C
        zc = P @ F; zs = np.maximum(zc, 5.); return np.clip(np.stack([CX + fl * (P @ R) / zs, CY - fl * (P @ U) / zs], 1), -20000, 20000).astype(np.float32), zc
    def quad(c, tex, src, P3, shade=1., add=0.):
        dst, zc = proj(P3)
        if (zc < 20).any(): return c
        x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: return c
        M = cv2.getPerspectiveTransform(np.float32(src), dst - np.float32([x0, y0]))
        w_ = cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.int32(np.round((dst - [x0, y0]) * 4))], 255, cv2.LINE_AA, shift=2)
        m = (m / 255.)[..., None]
        c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - m) + (w_ * shade + add) * m
        return c
    # ---- table + lamp light, binder board
    c = cache('binder_bg3', lambda: bg_noir(0) * .45).copy()
    lp, _ = proj([[PW * .3, PH * .35, 0]]); d2 = ((gx - lp[0, 0]) ** 2 + (gy - lp[0, 1]) ** 2) / (900. ** 2)
    c = c * (1 + .5 * np.exp(-d2))[..., None]
    bd, _ = proj([[-PW - 46, -46, -10], [PW + 46, -46, -10], [PW + 46, PH + 46, -10], [-PW - 46, PH + 46, -10]])
    sh = np.zeros((H, W), np.float32); cv2.fillPoly(sh, [np.int32(bd + [30, 40])], 1.); c *= (1 - .6 * cv2.GaussianBlur(sh, (0, 0), 35))[..., None]
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(bd)], 255, cv2.LINE_AA); m = (m / 255.)[..., None]
    board = np.array((.10, .085, .085), np.float32) * (1 + .35 * np.exp(-d2))[..., None]
    c = c * (1 - m) + board * m
    cv2.polylines(c, [np.int32(bd)], True, (.22, .2, .2), 2, cv2.LINE_AA)
    # ---- flat pages: left stack (backs of turned pages) and right page
    src = [[0, 0], [PW, 0], [PW, PH], [0, PH]]
    c = quad(c, back, src, [[0, 0, 0], [-PW, 0, 0], [-PW, PH, 0], [0, PH, 0]], .85)
    c = quad(c, right, src, [[0, 0, 0], [PW, 0, 0], [PW, PH, 0], [0, PH, 0]], 1.)
    # sleeve glare: a soft diagonal band that slides with the camera
    gpos = (tx - PW * .4) * .9 + 300 * math.sin(t * .8)
    glare = np.exp(-(((gx * .8 + gy * .45) - (900 - gpos)) / 140.) ** 2)[..., None] * .10
    c = c + glare * m
    # ---- the turning page: N curled strips, shadow first
    if turning:
        N = 22; s = np.linspace(0, PW, N + 1); ds = PW / N
        a = np.clip(theta - .75 * math.sin(theta) * (s / PW) ** 1.4, 0, math.pi)
        X = np.concatenate([[0], np.cumsum(np.cos((a[:-1] + a[1:]) / 2) * ds)])
        Z = np.concatenate([[0], np.cumsum(np.sin((a[:-1] + a[1:]) / 2) * ds)]) + 2
        shm = np.zeros((H, W), np.float32)
        for i in range(N):
            pts = [[X[i] + Z[i] * .45, 0 + Z[i] * .3, 0], [X[i + 1] + Z[i + 1] * .45, Z[i + 1] * .3, 0],
                   [X[i + 1] + Z[i + 1] * .45, PH + Z[i + 1] * .3, 0], [X[i] + Z[i] * .45, PH + Z[i] * .3, 0]]
            dp, _ = proj(pts); cv2.fillPoly(shm, [np.int32(dp)], 1.)
        c *= (1 - .55 * math.sin(theta) * cv2.GaussianBlur(shm, (0, 0), 28))[..., None]
        Ld = np.array([-.35, -.45, 1.]); Ld /= np.linalg.norm(Ld)
        strips = []
        for i in range(N):
            am = (a[i] + a[i + 1]) / 2; n = np.array([-math.sin(am), 0, math.cos(am)])
            mid = np.array([(X[i] + X[i + 1]) / 2, PH / 2, (Z[i] + Z[i + 1]) / 2])
            front = n @ (C - mid) > 0
            lam = abs(n @ Ld); sh_ = .42 + .58 * lam
            spec = .22 * math.exp(-((am - 1.15) / .28) ** 2)
            P3 = [[X[i], 0, Z[i]], [X[i + 1], 0, Z[i + 1]], [X[i + 1], PH, Z[i + 1]], [X[i], PH, Z[i]]]
            s0, s1 = s[i] - .6, s[i + 1] + .6
            strips.append((-(mid - C) @ F, P3, [[s0, 0], [s1, 0], [s1, PH], [s0, PH]], pgs[k] if front else back, sh_, spec))
        for _, P3, sr, tex, sh_, spec in sorted(strips, key=lambda q: q[0]):
            c = quad(c, tex, sr, P3, sh_, spec)
    # ---- metal rings at the spine
    for ry in (PH * .2, PH * .5, PH * .8):
        ph = np.linspace(0, math.pi, 28); pts, _ = proj(np.stack([46 * np.cos(ph) - 4, np.full_like(ph, ry), 58 * np.sin(ph)], 1))
        cv2.polylines(c, [np.int32(pts + [6, 8])], False, (.03, .03, .03), 14, cv2.LINE_AA)
        cv2.polylines(c, [np.int32(pts)], False, (.55, .56, .6), 11, cv2.LINE_AA)
        cv2.polylines(c, [np.int32(pts - [2, 3])], False, (.9, .9, .93), 3, cv2.LINE_AA)
    # ---- depth of field around the focus point
    fp, _ = proj([[tx, ty, 0]]); dd = np.sqrt((gx - fp[0, 0]) ** 2 + (gy - fp[0, 1]) ** 2)
    rr = 520 + max(D - 1250, 0) * .35; dm = np.clip((dd - rr) / rr, 0, 1)[..., None]
    c = c * (1 - dm) + cv2.GaussianBlur(c, (0, 0), 7) * dm
    # ---- reveal: red flash, colour split, stamps, shake
    shk = 0
    if last and t >= fake_at:
        fl_ = 1 - prog(t, fake_at, fake_at + .3)
        c = c + np.array(RED, np.float32) * .35 * fl_
        if fl_ > .3:
            sh_ = int(10 * fl_); c[..., 0] = np.roll(c[..., 0], sh_, 1); c[..., 2] = np.roll(c[..., 2], -sh_, 1)
        for j, i in enumerate(fakes):
            x, y, cw, ch = pos[i]; (sx, sy), = proj([[x, y, 0]])[0]
            st = fake_at + j * gap
            c = put_stamp(c, 'FAKE', float(sx), float(sy), t, st, rot=-14 + 10 * j, size=84, col=RED, seed=3 + j)
            shk = max(shk, 4 * (1 - prog(t, st + .04, st + .3)) * (t >= st + .04))
    if shk: c = np.roll(c, int(shk * math.sin(t * 60)), 1)
    c = grain(vignette(c, .6), t)
    return footer(c, foot[0], foot[1])


SC.update({'binder3': S_binder3})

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
