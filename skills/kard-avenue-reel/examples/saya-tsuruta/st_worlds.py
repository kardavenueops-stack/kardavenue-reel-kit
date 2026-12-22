"""st_worlds.py - Video 30 Saya Tsuruta (hidden Poké Balls). Chain: worlds <- op16_worlds <- cf_worlds <- st_worlds.
python3 st_worlds.py NAME OUTDIR [--part k/n] [t ...]"""
import sys, os, math, json, inspect
import numpy as np, cv2
import worlds as Wd
from worlds import (W, H, FPS, gx, gy, ease, eo3, lerp, prog, rgba, screen, card3d, text_rgba, put_rgba,
                    bg_noir, bg_ink, bg_studio, bg_arena, shuchusen, vignette, grain, cache, footer)
import op16_worlds as O
from op16_worlds import label, flash, put_stamp, mhit
import cf_worlds as CF
from cf_worlds import CX, CY, eio, bigtext, chip, _print_img

WHITE = (.98, .98, .98)
SC = dict(CF.SC)
SC.update({'cardhit': O.S_cardhit, 'cardw': O.S_cardw, 'deal': O.S_deal, 'inkcard': O.S_inkcard})


def _mono_chips(fn):
    """run a cf world with every chip drawn in the neutral (white) style - red is only for FAKE"""
    def g(t, **kw):
        old = CF.chip
        CF.chip = lambda c, text, x, y, a, kind='real', size=34: old(c, text, x, y, a, 'real', size)
        try: return fn(t, **kw)
        finally: CF.chip = old
    return g


def S_name(t, dur=4.0, img='saya.png', name='SAYA TSURUTA', roles=(('ILLUSTRATOR', 2.2), ('GAME FREAK DESIGNER', 2.7)), foot=('SAYA TSURUTA', 'POKÉMON TCG ILLUSTRATOR · GAME FREAK')):
    c = cache('nm_bg', lambda: bg_ink(2.0, (.26, .26, .26), seed=31) * .75); c = np.roll(c, int(-26 * t), 0)
    fl = cache('nm_sl', lambda: shuchusen(0, cy=700, n=150, seed=5)); c = c * (1 - fl[..., None] * .4 * eo3(prog(t, 0, .3)))
    p = eio(t / dur); e = eo3(prog(t, 0, .4))
    pr, _ = _print_img(img, 560)
    c, _ = card3d(c, None, CX + lerp(40, -20, p), lerp(720, 690, p) + (1 - e) * 260, 560 * lerp(1.0, 1.08, p), lerp(.32, -.12, p), .06, lerp(-.06, .03, p),
                  img=pr, thick=3, shadow=.8, sweep=lerp(-.3, 1.3, prog(t, .3, 2.0)))
    a = eo3(prog(t, .35, .6)); s = lerp(1.6, 1, a)
    tt = text_rgba(name, 104, track=4); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14)
    c = put_rgba(c, sh, CX, 1110, a, s); c = put_rgba(c, tt, CX, 1100, a, s)
    c = mhit(c, t, .35, .5)
    for i, (r, at) in enumerate(roles):
        c = label(c, r, CX, 1200 + i * 62, eo3(prog(t, at, at + .3)), size=40, track=8)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


def S_year(t, dur=3.2, img='lotad.png', year='2007', year_at=.6, sub='FIRST POKÉMON TCG CARD', foot=('', '')):
    c = O.S_cardhit(t, dur=dur, img=img, bg='arena', h=(900, 1000), y=820, impact=[year_at], lines_at=year_at, drop=True, foot=foot)
    a = eo3(prog(t, year_at, year_at + .18)); s = lerp(2.2, 1, a)
    if a > 0:
        tt = text_rgba(year, 200, track=4); sh = tt.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 16)
        c = put_rgba(c, sh, CX, 1370, a, s); c = put_rgba(c, tt, CX, 1360, a, s)
        c = label(c, sub, CX, 1490, eo3(prog(t, year_at + .3, year_at + .6)), size=34, track=8)
    return c


def S_count(t, dur=3.2, cards=(), n=130, a=.2, b=1.6, suffix='+', sub='CARD ILLUSTRATIONS', foot=('', '')):
    c = O.S_deal(t, dur=dur, cards=cards, at0=.05, gap=.14, foot=foot)
    c = c * (1 - .45 * np.exp(-((gy - 1340) / 160) ** 2)[..., None])
    v = int(round(n * eio(prog(t, a, b)))); txt = f'{v}{suffix if t >= b else ""}'
    k = eo3(prog(t, a - .1, a + .1))
    c = bigtext(c, txt, CX, 1330, k, size=170, track=4)
    c = label(c, sub, CX, 1450, eo3(prog(t, a + .2, a + .5)), size=34, track=8)
    if t >= b: c = flash(c, CX, 1330, 1 - prog(t, b, b + .3), 500, 200, .5)
    return c


def S_ringL(t, dur=4.3, cards=(), text='A HIDDEN POKÉ BALL', text2='IN ALMOST EVERY ARTWORK', at=1.2, foot=('', '')):
    c = bg_studio(t) * .85
    n = len(cards); spin = lerp(.0, 1.25, ease(t / dur)) * 2 * math.pi / n * 2
    items = sorted((math.cos(k * 2 * math.pi / n + spin), k * 2 * math.pi / n + spin, nm) for k, nm in enumerate(cards))
    for z, a, nm in items:
        h = int(lerp(430, 700, (z + 1) / 2)); x = CX + math.sin(a) * 380; y = CY - 40 - z * 30
        im = rgba(nm, h).copy(); im[..., :3] *= lerp(.35, 1.0, (z + 1) / 2)
        c, _ = card3d(c, None, x, y, h, -math.sin(a) * .7, .04, 0, img=im, thick=10, shadow=.55, reflect=y + h / 2, sweep=lerp(-.3, 1.3, (t * .7 + z) % 1.6))
    k = eo3(prog(t, at, at + .25))
    c = c * (1 - .35 * k * np.exp(-((gy - 1290) / 150) ** 2)[..., None])
    c = bigtext(c, text, CX, 1270, k, size=74, track=4)
    c = label(c, text2, CX, 1360, eo3(prog(t, at + .3, at + .6)), size=36, track=8)
    if t >= at: c = flash(c, CX, 1290, 1 - prog(t, at, at + .3), 600, 220, .45)
    c = grain(vignette(c, .5), t)
    return footer(c, foot[0], foot[1])


def S_quest(t, dur=2.0, title='THE ONE THAT GOT AWAY', foot=('', '')):
    c = cache('q_bg', lambda: bg_ink(2.0, (.24, .24, .24), seed=41) * .7); c = np.roll(c, int(-40 * t), 0)
    fl = cache('q_sl', lambda: shuchusen(0, cy=CY, n=180, seed=9)); c = c * (1 - fl[..., None] * .55)
    e = eo3(prog(t, .02, .2)); s = lerp(2.0, 1, e) * lerp(1, 1.06, t / dur)
    q = text_rgba('?', 620, track=0); m = q[..., 3]
    ol = cv2.dilate(m, np.ones((11, 11), np.uint8)) - m; o = np.zeros_like(q); o[..., :3] = 1; o[..., 3] = np.clip(ol, 0, 1)
    fill = q.copy(); fill[..., 3] *= .2
    c = put_rgba(c, fill, CX, 800, e, s); c = put_rgba(c, o, CX, 800, e, s)
    c = label(c, title, CX + (1 - eo3(prog(t, .3, .6))) * 200, 1200, eo3(prog(t, .3, .6)), size=54, track=8)
    c = mhit(c, t, .02, .7)
    c = grain(vignette(c, .55), t)
    return footer(c, foot[0], foot[1])


# binder3 variant: no FAKE reveal - the chosen card gets a white outline + custom stamp, backs show real pages
_src_b = inspect.getsource(CF.S_binder3).replace('def S_binder3(', 'def S_binderST(').replace("['back_official_c.png'] * 9", "_BACK")
_src_b = _src_b.replace("put_stamp(c, 'FAKE'", "put_stamp(c, _STAMP").replace('np.array(RED, np.float32) * .35', 'np.array(_COL, np.float32) * .18')
_src_b = _src_b.replace('np.array(RED, np.float32) * a * dk', 'np.array(_COL, np.float32) * a * dk').replace('col=RED', 'col=_SCOL').replace("cache('pg_back3'", "cache('pg_back3_' + '_'.join(_BACK)")
_src_b = _src_b.replace("right.mean(2, keepdims=True) * .22", "right.mean(2, keepdims=True) * .35")
_g = dict(vars(CF)); _g.update(_BACK=['brionne.png'] * 9, _STAMP='FOUND IT', _COL=WHITE, _SCOL=O.RED)
exec(_src_b, _g)
def S_binderST(t, back=None, stamp='FOUND IT', **kw):
    if back: _g['_BACK'] = list(back)
    _g['_STAMP'] = stamp
    return _g['S_binderST'](t, **kw)


SC.update({'name': S_name, 'year': S_year, 'count': S_count, 'ringL': S_ringL, 'quest': S_quest, 'binderST': S_binderST,
           'splitM': _mono_chips(CF.S_split), 'pairM': _mono_chips(CF.S_pair), 'evid': CF.S_evid})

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
