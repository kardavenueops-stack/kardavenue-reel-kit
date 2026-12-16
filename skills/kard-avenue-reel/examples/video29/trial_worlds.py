"""Video 29 TRIAL hook: 'Siapa sangka… salah satu kartu paling dicari tahun ini, awalnya cuma suka gambar iseng?'
Rayquaza SIR rises out of a storm (lightning) -> flash pops + reticles + MOST WANTED chip -> card flips -> back is Minami's pencil doodle drawing itself -> big ?"""
import math, numpy as np, cv2
from mn_worlds import *
import mn_worlds as M

def reticle(c, x, y, r, a, rot):
    if a <= 0: return c
    l = np.zeros((H, W), np.float32)
    cv2.circle(l, (int(x), int(y)), int(r), 1., 4, cv2.LINE_AA)
    for k in range(4):
        an = rot + k * math.pi / 2; ca, sa = math.cos(an), math.sin(an)
        cv2.line(l, (int(x + ca * r * .75), int(y + sa * r * .75)), (int(x + ca * r * 1.3), int(y + sa * r * 1.3)), 1., 5, cv2.LINE_AA)
    return screen(c, np.dstack([l * a] * 3))

def sheet_img(p, t):
    def base(): return None
    sh = live_sheet(p, circles=1 - prog(p, .5, .85), hatch=prog(p, .7, 1.), t=t)
    return cv2.resize(sh, (int(SW_ * 990 / SH_), 990), interpolation=cv2.INTER_AREA)

def S_trialhook(t, dur=5.35, sat=1.41, kar=2.04, pal=2.27, tah=3.08, awal=3.76, cuma=4.22, gam=4.88, ise=5.08,
                foot=('ILLUSTRATOR STORY', 'KAZUKI MINAMI · POKÉMON TCG')):
    gold = np.array([1.0, .8, .35], np.float32)
    flip0, flip1 = awal - .05, awal + .4
    calm = prog(t, flip0, flip1)                       # storm -> quiet desk light after the flip
    c = clouds(t, 1.0 - .6 * prog(t, 0, 1.2))
    c = c * (1 - calm) + desk_bg(t) * calm
    lt = max(math.exp(-((t - .28) / .05) ** 2), .7 * math.exp(-((t - .55) / .04) ** 2))
    if t < flip1:
        dt = M.dragon_tex(); dh, dw = dt.shape; y0 = int(lerp(-260, 60, eio(t / flip1)))
        lay = np.zeros((H, W), np.float32); xs = (dw - W) // 2
        ys0, ye0 = max(0, y0), min(H, y0 + dh); lay[ys0:ye0] = dt[ys0 - y0:ye0 - y0, xs:xs + W]
        c = screen(c, lay[..., None] * (.08 + .7 * lt) * np.array([.8, .95, .85]) * (1 - calm))
        c = M.bolt(c, 230, -50, 430, 900, math.exp(-((t - .28) / .05) ** 2) * 1.2, 3)
        c = M.bolt(c, 880, -50, 690, 1000, math.exp(-((t - .55) / .04) ** 2) * 1.2, 7)
        c = c + lt * .14
    # gold rays behind the card while it's the chase card
    ra = eo3(prog(t, .5, 1.3)) * (1 - calm)
    if ra > 0:
        # full-frame twisting vortex of gold rays around the card centre (rotates + spirals, no sliding)
        ang = cache('tw_ang', lambda: np.arctan2(gy - 860, gx - 540).astype(np.float32))
        rad = cache('tw_rad', lambda: np.hypot(gx - 540, gy - 860).astype(np.float32))
        fall = cache('tw_fall', lambda: (np.exp(-rad / 2600) * (.35 + .65 * np.clip(rad / 260, 0, 1))).astype(np.float32))
        tw = ang * 12 + rad / 210 - t * 1.6
        rr = (np.clip(np.cos(tw), 0, 1) ** 5) * fall
        core = cache('tw_core', lambda: np.exp(-(rad / 520) ** 2).astype(np.float32))
        c = screen(c, (rr * .6 + core * .25)[..., None] * gold * ra)
    # the card: rises out of the dark, turns, flips at "awalnya"
    e = eo3(prog(t, 0, 1.25))
    hh = lerp(720, 960, e) + 30 * prog(t, 1.25, flip0)
    yaw_f = math.pi * eio(prog(t, flip0, flip1))
    yaw = lerp(-.5, .06 * math.sin(t * 1.4), e) + yaw_f
    pitch = lerp(.35, .03, e) + .1 * math.sin(yaw_f)
    cy = lerp(960, 850, e)
    if yaw_f < math.pi / 2:
        c, _ = card3d(c, 'rayq.png', 540, cy, hh * (1 + .012 * math.sin(t * 2)), yaw, pitch, 0, thick=12, shadow=.7,
                      glow=tuple(gold * .55 * e), sweep=lerp(-.3, 1.3, prog(t, 1.3, 2.6)), alpha=min(1, .35 + e * 1.6))
    else:
        p = lerp(.2, 1., eio(prog(t, flip1 - .15, gam + .1)))
        im = sheet_img(p, t)
        c, _ = card3d(c, None, lerp(540, 500, prog(t, cuma, ise)), cy, hh * lerp(1, .97, prog(t, cuma, ise)), yaw - math.pi, pitch, 0, thick=6, shadow=.6, img=im, alpha=1.)
    # MOST WANTED beat: flash pops + reticles + chip
    for k, (tt, x, y) in enumerate([(sat, 250, 520), (kar, 840, 640), (pal, 300, 1250), (tah, 820, 1180)]):
        f = math.exp(-((t - tt) / .05) ** 2) if t >= tt - .02 else 0
        c = flash(c, x, y, f, 300, 300, .55)
    wa = prog(t, pal - .1, pal + .15) * (1 - prog(t, flip0 - .15, flip0))
    for k, (x, y, d) in enumerate([(540, 860, 0.), (540, 860, .12)]):
        a = prog(t, pal + d - .1, pal + d + .1) * (1 - prog(t, flip0 - .15, flip0))
        r = lerp(700, 470 + 60 * k, eo3(prog(t, pal + d - .1, pal + d + .25)))
        c = reticle(c, x, y, r, a * .8, t * (.6 if k else -.4))
    c = chip(c, "ONE OF 2026'S MOST WANTED", 540, 1415, eo3(prog(t, pal, pal + .25)) * (1 - prog(t, flip0 - .15, flip0)), size=40)
    # after the flip: it started as a doodle
    c = label(c, 'JUST DOODLING', 540, 290, eo3(prog(t, cuma, cuma + .3)), size=46, track=8)
    if t >= ise - .06:
        q = eo3(prog(t, ise - .06, ise + .08)); c = bigtext(c, '?', 900, 1240, q, size=int(lerp(560, 330, q)), track=0)
    if t >= flip0: c = mhit(c, t, awal + .14, .8)
    c = M.dust(c, t, 12, 90, (1, .85, .45), .5 * (1 - calm), (-8, 60), big=True)
    c = M.dust(c, t, 3, 60, (1, .97, .9), .35 * calm)
    c = grain(vignette(c, .6), t)
    return footer(c, *foot)

M.SC['trialhook'] = S_trialhook

if __name__ == '__main__':
    import sys, os, json
    od = sys.argv[1]; os.makedirs(od, exist_ok=True); args = sys.argv[2:]; part = None
    if args and args[0] == '--part': part = tuple(int(x) for x in args[1].split('/')); args = args[2:]
    cfg = json.load(open(os.environ.get('REEL', 'reel_trial.json'))); s = cfg['scenes'][0]
    kw = dict(s.get('world', {})); kw['dur'] = s['dur']
    ts = [float(x) for x in args] or [i / FPS for i in range(int(round(s['dur'] * FPS)) + 15)]
    if part: ts = ts[part[0]::part[1]]
    for t in ts:
        i = int(round(t * FPS)); p = f'{od}/f_{i:04d}.jpg'
        if not args and os.path.exists(p): continue
        fr = S_trialhook(t, **kw)
        cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
