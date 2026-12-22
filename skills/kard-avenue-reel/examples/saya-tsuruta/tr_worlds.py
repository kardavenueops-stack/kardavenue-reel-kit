# Video 30 trial hooks: A flashlight in the dark, B camera zoom-in
import sys, os, math, json
import numpy as np, cv2
import st2_worlds as S
from st2_worlds import *   # noqa
from worlds import W, H, FPS, gx, gy, eo3, lerp, prog, card3d, text_rgba, screen, vignette, grain, footer, cache
from cf_worlds import CX, CY, _src, _loupe
import op16_worlds as O
from op16_worlds import put_stamp, flash

BALL = (640, 393)
YL = np.array([1, 216 / 255, 77 / 255], np.float32)


def _mjpath(t, keys):
    """keys: [(t0, x, y, r, dur)] minimum-jerk moves between points"""
    x, y, r = keys[0][1:4]
    for (t0, fx, fy, fr, sd) in keys[1:]:
        u = S._mj((t - t0) / sd); x, y, r = x + (fx - x) * u, y + (fy - y) * u, r + (fr - r) * u
    return x, y, r


def _desk_dark():
    rng = np.random.default_rng(3)
    yy = np.arange(H, dtype=np.float32)[:, None]; xx = np.arange(W, dtype=np.float32)[None, :]
    n = cv2.resize(rng.uniform(0, 1, (H // 40, W // 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    g = .5 + .5 * np.sin(yy / 8 + n * 7 + np.sin(xx / 300) * 2)
    d = (.10 + .06 * g + .03 * n)[..., None] * np.array([1.0, .78, .58], np.float32) * 1.3
    # a few props on the desk: sleeves stack + a pencil, dark shapes
    return d.astype(np.float32)


# ---------------------------------------------------------------- A: lights off, flashlight finds the ball
def S_flash(t, dur=4.3, beam=None, on_at=3.05, found_at=3.3, bare=False,
            foot=('LIGHTS OFF · FIND THE POKÉ BALL', 'ROWLET · COSMIC ECLIPSE 18/236 · ILLUS. SAYA TSURUTA')):
    p = t / dur
    c = cache('fl_desk', _desk_dark).copy()
    cy = 1030
    c, q = card3d(c, 'rowlet.png', CX - 70 + lerp(-12, 12, p), cy, lerp(880, 940, S._mj(p)), lerp(.10, -.04, p), .18, lerp(-.05, .01, p),
                  thick=12, shadow=.9)
    src, _ = _src('rowlet_flat.png'); h_, w_ = src.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q.astype(np.float32))
    P = lambda sx, sy: tuple(cv2.perspectiveTransform(np.float32([[[sx, sy]]]), Hm)[0, 0])
    bx, by = P(*BALL)
    lit = c
    # beam path in card space (misses top-left Rowlet face, then bottom text, then lands on the ball)
    beam = beam or [(0, *P(-250, 1250), 230, 0),
                    (.15, *P(150, 250), 260, .55),
                    (.95, *P(380, 560), 250, .5),
                    (1.65, *P(200, 850), 240, .5),
                    (2.35, *P(560, 300), 230, .45),
                    (2.75, bx, by, 190, .35)]
    x, y, r = _mjpath(t, beam)
    x += 6 * math.sin(t * 7.1) + 4 * math.sin(t * 11.3); y += 5 * math.sin(t * 8.3 + 1)   # hand tremor
    # darkness: cold moonlight + the warm torch pool
    dark = lit * .035 + lit * np.array([.015, .03, .055], np.float32)
    d2 = ((gx - x) ** 2 + ((gy - y) * 1.12) ** 2)
    pool = np.clip(1.25 * np.exp(-d2 / (2 * r ** 2)) ** 2.2, 0, 1)
    hot = np.exp(-d2 / (2 * (r * .45) ** 2)) * .35
    spill = np.exp(-d2 / (2 * (r * 2.6) ** 2)) * .18
    m = np.clip(pool + spill, 0, 1)
    # lights snap on (fluorescent flicker)
    on = 0.
    if t >= on_at:
        dt = t - on_at
        on = 1. if dt > .22 else (1. if (int(dt * 30) in (0, 2, 3, 6)) else .15)
    m = np.clip(m + on, 0, 1)
    c = dark * (1 - m[..., None]) + lit * (1 + .25 * (1 - on)) * WARM * m[..., None]
    c = screen(c, (hot * (1 - on))[..., None] * WARM * .5)
    # dust drifting through the beam
    rng = np.random.default_rng(4)
    for k in range(70):
        u0, v0, sp = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 30)
        px = (u0 + sp * t * 2 + 30 * math.sin(t + k)) % W; py = (v0 - sp * t) % H
        vis = math.exp(-((px - x) ** 2 + (py - y) ** 2) / (2 * (r * 1.1) ** 2)) * (1 - on)
        if vis > .05: cv2.circle(c, (int(px), int(py)), int(rng.uniform(1, 3)), tuple(float(v) * vis * .7 for v in WARM), -1, cv2.LINE_AA)
    a = eo3(prog(t, found_at, found_at + .2))
    if a > 0:
        c = c * (1 - .45 * a * (1 - np.exp(-((gx - bx) ** 2 + (gy - by) ** 2) / (2 * 300 ** 2))))[..., None]
        k = np.linalg.norm(np.subtract(P(BALL[0] + 50, BALL[1]), (bx, by))) / 50
        c = _loupe(c, src, k, bx, by - 10, BALL[0], BALL[1], int(lerp(60, 175, a)), lerp(2.4, 3.0, prog(t, found_at, dur)), a)
        df = t - found_at
        if 0 <= df < .6:
            rg = np.zeros((H, W), np.float32); cv2.circle(rg, (int(bx), int(by)), int(190 + 320 * eo3(df / .6)), float(1 - df / .6), 6, cv2.LINE_AA)
            c = screen(c, cv2.GaussianBlur(rg, (0, 0), 2)[..., None] * WARM); c = flash(c, bx, by, 1 - prog(df, 0, .3), 360, 360, .5)
    c = grain(vignette(c, .5), t, .025)
    if bare: return c
    if t < found_at:
        c = S._textbox(c, t, 'LIGHTS OFF...', sub='ONE POKÉ BALL IS HIDING HERE', at=0.)
    else:
        c = S._textbox(c, t, 'FOUND IT!', sub='A HIDDEN POKÉ BALL · +1', col=(255, 216, 77), at=found_at)
        c = put_stamp(c, 'FOUND IT!', CX, 1400, t, found_at + .05, rot=-8, size=90, col=O.RED, seed=9)
    return footer(c, *(foot if t < found_at else ('ROWLET · COSMIC ECLIPSE 18/236', 'ILLUS. SAYA TSURUTA')))


# ---------------------------------------------------------------- B: camera zoom-in (stepped optical zoom, focus hunts, lock)
def _zoom_tex():
    # big desk plate with the card lying slightly rotated; drawn at 3x so deep zooms stay sharp
    K = 3; c = np.zeros((H * K // 2, W * K // 2, 3), np.float32)
    big = cv2.resize(_desk_dark(), (W * K // 2, H * K // 2), interpolation=cv2.INTER_CUBIC)
    return big


def S_zoom(t, dur=4.4, steps=None, found_at=3.45, bare=False, foot=('ZOOM IN · LOOK CLOSER', 'ROWLET · COSMIC ECLIPSE 18/236 · ILLUS. SAYA TSURUTA')):
    # steps: (t0, zoom, dur_of_move)
    steps = steps or [(0, 1.0, 0), (.95, 1.9, .28), (1.85, 3.4, .28), (2.85, 6.2, .32)]
    z = steps[0][1]; zprev = z; moving = 0.
    for (t0, zz, sd) in steps[1:]:
        u = S._mj((t - t0) / sd) if sd else 1
        if 0 < (t - t0) < sd: moving = math.sin(math.pi * (t - t0) / sd)
        z = z * (zz / z) ** u if u > 0 else z
    z *= 1 + .02 * (t / dur)   # slow creep, never still
    # world: the card on the desk (rendered at zoom-dependent resolution via card3d at scaled size)
    base = cache('zm_desk', _desk_dark)
    # target: ball position in world (screen at z=1)
    c0 = base.copy()
    _, q = card3d(c0.copy(), 'rowlet.png', CX, 960, 1060, .0, 0, -.06, thick=10, shadow=.9)
    src, _ = _src('rowlet_flat.png'); h_, w_ = src.shape[:2]
    Hc = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q.astype(np.float32))
    bx, by = cv2.perspectiveTransform(np.float32([[[*BALL]]]), Hc)[0, 0]
    # camera centre drifts from card centre toward the ball as we zoom
    f = prog(math.log(z), 0, math.log(6.2))
    cxw, cyw = lerp(CX, bx, f ** .8), lerp(960, by, f ** .8)
    cxw += 4 * math.sin(t * 1.9) / z * 3; cyw += 3 * math.sin(t * 1.4 + 1) / z * 3
    # build frame: draw desk + card with the full camera transform folded into card3d placement (sharp at any zoom)
    M = np.float32([[z, 0, CX - z * cxw], [0, z, CY + 95 - z * cyw]])
    c = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ccx, ccy = M @ np.float32([CX, 960, 1])
    c, q2 = card3d(c, 'rowlet.png', float(ccx), float(ccy), 1060 * z, .0, 0, -.06, thick=10 * z ** .5, shadow=.9)
    H2 = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q2.astype(np.float32))
    sbx, sby = cv2.perspectiveTransform(np.float32([[[*BALL]]]), H2)[0, 0]
    c = S.lamp(c, 300, 300, 800, 900, .12)
    # zoom blur while the lens travels + focus hunt after each step
    if moving > .05:
        acc = c.copy(); n = 6
        for i in range(1, n):
            s_ = 1 + .05 * moving * i / n
            Mz = np.float32([[s_, 0, (1 - s_) * sbx], [0, s_, (1 - s_) * sby]])
            acc += cv2.warpAffine(c, Mz, (W, H), borderMode=cv2.BORDER_REFLECT)
        c = acc / n
    foc = 0.
    for (t0, zz, sd) in steps[1:]:
        dt = t - t0 - sd
        if 0 <= dt < .45: foc = max(foc, 5 * abs(math.sin(dt / .45 * math.pi * 1.5)) * (1 - dt / .45))
    if foc > .3: c = cv2.GaussianBlur(c, (0, 0), foc)
    c = grain(vignette(c, .5), t, .022)
    # found: loupe ring + flash on the ball
    df = t - found_at
    if df >= 0:
        a = eo3(prog(t, found_at, found_at + .2))
        rg = np.zeros((H, W), np.float32); cv2.circle(rg, (int(sbx), int(sby)), int(lerp(260, 150, a)), 1., 6, cv2.LINE_AA)
        c = c * (1 - rg[..., None] * a) + rg[..., None] * a * YL
        if df < .6:
            r2 = np.zeros((H, W), np.float32); cv2.circle(r2, (int(sbx), int(sby)), int(190 + 320 * eo3(df / .6)), float(1 - df / .6), 6, cv2.LINE_AA)
            c = screen(c, cv2.GaussianBlur(r2, (0, 0), 2)[..., None] * WARM); c = flash(c, sbx, sby, 1 - prog(df, 0, .3), 360, 360, .5)
    if bare: return c
    c = _viewfinder(c, t, z, sbx, sby, found_at)
    if t >= found_at:
        c = put_stamp(c, 'FOUND IT!', CX, 1400, t, found_at + .05, rot=-8, size=90, col=O.RED, seed=9)
    return footer(c, *(foot if t < found_at else ('ROWLET · COSMIC ECLIPSE 18/236', 'ILLUS. SAYA TSURUTA')))


def _viewfinder(c, t, z, bx, by, found_at, y0=360, zmax=7):
    from worlds_ctr import put_c, put_l
    ov = np.zeros((H, W), np.float32)
    x0, x1, y1, L = 70, 1010, 1500, 70
    for (px, py, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        cv2.line(ov, (px, py), (px + dx * L, py), 1., 5); cv2.line(ov, (px, py), (px, py + dy * L), 1., 5)
    cv2.line(ov, (CX - 22, CY + 95), (CX + 22, CY + 95), 1., 2); cv2.line(ov, (CX, CY + 73), (CX, CY + 117), 1., 2)
    c = c * (1 - ov[..., None] * .9) + ov[..., None] * .9
    # REC + zoom readout + zoom bar
    if int(t * 2) % 2 == 0: cv2.circle(c, (x0 + 40, y0 + 45), 13, (0.95, .15, .12), -1, cv2.LINE_AA)
    c = put_l(c, text_rgba('REC', 30, fill=(245, 245, 245), track=6), x0 + 64, y0 + 45, 1)
    c = put_c(c, text_rgba(f'x{z:.1f}', 46, fill=(255, 216, 77), track=4), x1 - 95, y0 + 45, 1)
    bar_y = y1 - 50; bx0, bx1 = 250, 830
    cv2.line(c, (bx0, bar_y), (bx1, bar_y), (.8, .8, .8), 2, cv2.LINE_AA)
    for i in range(9): cv2.line(c, (int(lerp(bx0, bx1, i / 8)), bar_y - 9), (int(lerp(bx0, bx1, i / 8)), bar_y + 9), (.8, .8, .8), 2)
    kx = int(lerp(bx0, bx1, prog(math.log(z), 0, math.log(zmax))))
    cv2.fillPoly(c, [np.int32([[kx - 12, bar_y - 26], [kx + 12, bar_y - 26], [kx, bar_y - 10]])], (1, 216 / 255, 77 / 255))
    c = put_c(c, text_rgba('W', 24, fill=(210, 210, 210)), bx0 - 34, bar_y, 1); c = put_c(c, text_rgba('T', 24, fill=(210, 210, 210)), bx1 + 34, bar_y, 1)
    # focus box: hunts, then locks yellow on the ball
    lock = eo3(prog(t, found_at - .35, found_at))
    fx, fy = lerp(CX, bx, lock), lerp(CY + 95, by, lock); s = int(lerp(170, 120, lock))
    col = tuple(lerp(a_, b_, lock) for a_, b_ in zip((.95, .95, .95), (1, 216 / 255, 77 / 255)))
    for (px, py, dx, dy) in ((fx - s, fy - s, 1, 1), (fx + s, fy - s, -1, 1), (fx - s, fy + s, 1, -1), (fx + s, fy + s, -1, -1)):
        px, py = int(px), int(py); cv2.line(c, (px, py), (px + dx * 34, py), col, 4, cv2.LINE_AA); cv2.line(c, (px, py), (px, py + dy * 34), col, 4, cv2.LINE_AA)
    if t >= found_at: c = put_c(c, text_rgba('FOCUS LOCKED', 28, fill=(255, 216, 77), track=6), CX, y0 + 45, 1)
    return c


SC = dict(S.SC); SC.update({'flash': S_flash, 'zoom': S_zoom})



# ---------------------------------------------------------------- A+B combined: torch search in the dark, then camera crash-zooms onto the ball
def S_fz(t, dur=4.4, steps=None, beam_src=None, on_at=3.2, found_at=3.3, bare=False,
         foot=('LIGHTS OFF · FIND THE POKÉ BALL', 'ROWLET · COSMIC ECLIPSE 18/236 · ILLUS. SAYA TSURUTA')):
    steps = steps or [(0, 1.0, 0), (2.25, 1.8, .26), (2.7, 3.2, .26), (3.1, 5.6, .3)]
    z = 1.; moving = 0.
    for (t0, zz, sd) in steps[1:]:
        u = S._mj((t - t0) / sd) if sd else 1
        if 0 < (t - t0) < sd: moving = math.sin(math.pi * (t - t0) / sd)
        if u > 0: z = z * (zz / z) ** u
    z *= 1 + .03 * min(t, 4.4) / 4.4
    base = cache('zm_desk', _desk_dark)
    src, _ = _src('rowlet_flat.png'); h_, w_ = src.shape[:2]
    CH0, CY0, ROLL = 900, 1040, -.05
    _, q = card3d(base.copy(), 'rowlet.png', CX, CY0, CH0, .0, 0, ROLL, thick=10, shadow=.9)
    Hc = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q.astype(np.float32))
    bx, by = cv2.perspectiveTransform(np.float32([[[*BALL]]]), Hc)[0, 0]
    f = min(1., prog(math.log(z), 0, math.log(5.6)))
    cxw, cyw = lerp(CX, bx, f ** .7), lerp(CY0 - 95, by, f ** .7)
    cxw += 4 * math.sin(t * 1.9) / z * 2; cyw += 3 * math.sin(t * 1.4 + 1) / z * 2
    M = np.float32([[z, 0, CX - z * cxw], [0, z, CY + 95 - z * cyw]])
    c = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ccx, ccy = M @ np.float32([CX, CY0, 1])
    c, q2 = card3d(c, 'rowlet.png', float(ccx), float(ccy), CH0 * z, .0, 0, ROLL, thick=10 * z ** .5, shadow=.9)
    H2 = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q2.astype(np.float32))
    P = lambda sx, sy: tuple(cv2.perspectiveTransform(np.float32([[[sx, sy]]]), H2)[0, 0])
    sbx, sby = P(*BALL)
    lit = c
    # torch: path in card space so it stays glued to the card while zooming
    beam_src = beam_src or [(0, -300, 1300, 1, 0), (.12, 150, 260, 1, .55), (.85, 380, 600, 1, .5), (1.5, 190, 860, 1, .5), (2.05, BALL[0], BALL[1], .8, .4)]
    sx_, sy_, rk = _mjpath(t, beam_src)
    x, y = P(sx_, sy_); r = 240 * rk * z ** .55
    x += 6 * math.sin(t * 7.1) + 4 * math.sin(t * 11.3); y += 5 * math.sin(t * 8.3 + 1)
    dark = lit * .035 + lit * np.array([.015, .03, .055], np.float32)
    d2 = ((gx - x) ** 2 + ((gy - y) * 1.12) ** 2)
    pool = np.clip(1.25 * np.exp(-d2 / (2 * r ** 2)) ** 2.2, 0, 1)
    hot = np.exp(-d2 / (2 * (r * .45) ** 2)) * .35
    m = np.clip(pool + np.exp(-d2 / (2 * (r * 2.6) ** 2)) * .18, 0, 1)
    on = 0.
    if t >= on_at:
        dt = t - on_at; on = 1. if dt > .2 else (1. if int(dt * 30) in (0, 2, 3) else .15)
    m = np.clip(m + on, 0, 1)
    c = dark * (1 - m[..., None]) + lit * (1 + .25 * (1 - on)) * WARM * m[..., None]
    c = screen(c, (hot * (1 - on))[..., None] * WARM * .5)
    rng = np.random.default_rng(4)
    for k in range(70):
        u0, v0, sp = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 30)
        px = (u0 + sp * t * 2 + 30 * math.sin(t + k)) % W; py = (v0 - sp * t) % H
        vis = math.exp(-((px - x) ** 2 + (py - y) ** 2) / (2 * (r * 1.1) ** 2)) * (1 - on)
        if vis > .05: cv2.circle(c, (int(px), int(py)), int(rng.uniform(1, 3)), tuple(float(v) * vis * .7 for v in WARM), -1, cv2.LINE_AA)
    c = S.lamp(c, 300, 300, 800, 900, .10 * on)
    if moving > .05:   # zoom blur toward the ball while the lens travels
        acc = c.copy(); n = 6
        for i in range(1, n):
            s_ = 1 + .06 * moving * i / n
            acc += cv2.warpAffine(c, np.float32([[s_, 0, (1 - s_) * sbx], [0, s_, (1 - s_) * sby]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        c = acc / n
    foc = 0.
    for (t0, zz, sd) in steps[1:]:
        dt = t - t0 - sd
        if 0 <= dt < .3: foc = max(foc, 4 * abs(math.sin(dt / .3 * math.pi * 1.5)) * (1 - dt / .3))
    if foc > .3: c = cv2.GaussianBlur(c, (0, 0), foc)
    c = grain(vignette(c, .5), t, .024)
    df = t - found_at
    if df >= 0:
        a = eo3(prog(t, found_at, found_at + .2))
        rg = np.zeros((H, W), np.float32); cv2.circle(rg, (int(sbx), int(sby)), int(lerp(300, 170, a)), 1., 7, cv2.LINE_AA)
        c = c * (1 - rg[..., None] * a) + rg[..., None] * a * YL
        if df < .6:
            r2 = np.zeros((H, W), np.float32); cv2.circle(r2, (int(sbx), int(sby)), int(200 + 340 * eo3(df / .6)), float(1 - df / .6), 6, cv2.LINE_AA)
            c = screen(c, cv2.GaussianBlur(r2, (0, 0), 2)[..., None] * WARM); c = flash(c, sbx, sby, 1 - prog(df, 0, .3), 360, 360, .5)
    if bare: return c
    c = _viewfinder(c, t, z, sbx, sby, found_at, y0=600, zmax=8)
    if t < found_at:
        c = S._textbox(c, t, 'LIGHTS OFF...', sub='ONE POKÉ BALL IS HIDING HERE', at=0.)
    else:
        c = S._textbox(c, t, 'FOUND IT!', sub='A HIDDEN POKÉ BALL · +1', col=(255, 216, 77), at=found_at)
        c = put_stamp(c, 'FOUND IT!', CX, 1400, t, found_at + .05, rot=-8, size=90, col=O.RED, seed=9)
    return footer(c, *(foot if t < found_at else ('ROWLET · COSMIC ECLIPSE 18/236', 'ILLUS. SAYA TSURUTA')))


SC['fz'] = S_fz


if __name__ == '__main__':
    name = sys.argv[1]; od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    ts = [float(x) for x in sys.argv[3:]]
    import hud as HUD
    for t in ts:
        fr = SC[name](t); fr = HUD.hud(fr, t)
        cv2.imwrite(f'{od}/{name}_{t:.2f}.jpg', cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))

