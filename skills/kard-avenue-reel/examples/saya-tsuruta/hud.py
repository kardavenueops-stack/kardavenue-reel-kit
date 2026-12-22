"""Hidden-object game HUD for Video 30: level bar, Poké Ball slots, timer, level-start pop, found/missed events.
Drawn on prerender frames from the global reel time T. Sits at y 236-300 (logo is y 150-176)."""
import math, numpy as np, cv2
from worlds import W, H, eo3, prog, lerp, text_rgba, put_rgba, screen
from worlds_ctr import put_c, put_l
Y0, Y1, X0, X1 = 238, 306, 90, 990
YEL = (255, 216, 77)
LEVELS = [  # start, badge, title
    (0.0, 'LV 1', 'ROWLET'), (6.25, 'P1', 'SAYA TSURUTA'), (23.53, 'LV 2', 'HIDE & SEEK'), (28.01, 'LV 3', 'SNOW & LEAVES'),
    (30.63, 'P1', 'THE DESIGNER'), (37.05, 'LV 4', 'GOODRA'), (43.24, 'LV 5', 'WOOPER'), (51.3, 'BONUS', 'YOUR BINDER')]
EVENTS = [(3.54, 'found'), (27.8, 'found'), (28.9, 'found'), (29.6, 'found'), (40.3, 'found'), (49.8, 'missed')]
_C = {}


def _txt(s, size, fill=(250, 250, 250), track=3):
    k = (s, size, fill, track)
    if k not in _C: _C[k] = text_rgba(s, size, fill=fill, track=track)
    return _C[k]


def _ball(m, x, y, r, state, k=1.):
    """state: 0 empty, 1 found, 2 missed. draws into a 4-ch float layer"""
    a = np.zeros(m.shape[:2], np.float32); top = np.zeros_like(a)
    cv2.circle(a, (x, y), r, 1., 3, cv2.LINE_AA)
    if state == 1:
        cv2.ellipse(top, (x, y), (r, r), 0, 180, 360, 1., -1, cv2.LINE_AA)
    cv2.line(a, (x - r, y), (x + r, y), 1., 3, cv2.LINE_AA); cv2.circle(a, (x, y), int(r * .36), 1., 3, cv2.LINE_AA)
    col = np.array([1, 1, 1], np.float32) if state < 2 else np.array([1, .25, .22], np.float32)
    al = np.clip(a + top, 0, 1) * k
    m[..., :3] = m[..., :3] * (1 - al[..., None]) + col * al[..., None]; m[..., 3] = np.maximum(m[..., 3], al)
    if state == 2:
        x_ = np.zeros_like(a); d = int(r * 1.1)
        cv2.line(x_, (x - d, y - d), (x + d, y + d), 1., 6, cv2.LINE_AA); cv2.line(x_, (x - d, y + d), (x + d, y - d), 1., 6, cv2.LINE_AA)
        m[..., :3] = m[..., :3] * (1 - x_[..., None]) + np.array([1, .2, .18], np.float32) * x_[..., None]; m[..., 3] = np.maximum(m[..., 3], x_ * k)


def hud(c, T, show=1.):
    lv = [l for l in LEVELS if l[0] <= T + 1e-6][-1]; ls = T - lv[0]
    missed = any(e == 'missed' and T >= t for t, e in EVENTS)
    pop = 1 - eo3(prog(ls, 0, .35)) if lv[0] > 0 else 0          # bar punch on a level change
    a = show * eo3(prog(T, 0, .25))
    if a <= 0: return c
    # bar
    lay = np.zeros((H, W, 4), np.float32)
    m = np.zeros((H, W), np.float32); cv2.rectangle(m, (X0, Y0), (X1, Y1), 1., -1)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    c = c * (1 - .72 * a * m[..., None])
    red = missed and T < 51.3
    rc = np.array([1, .3, .26], np.float32) if red else np.array([1, 1, 1], np.float32)
    ol = np.zeros((H, W), np.float32); cv2.rectangle(ol, (X0, Y0), (X1, Y1), 1., 3, cv2.LINE_AA)
    c = c * (1 - ol[..., None] * a) + ol[..., None] * a * rc * (.85 + .15 * pop)
    # glint sweep on level change
    if 0 < pop:
        gx_ = int(lerp(X0, X1, eo3(prog(ls, 0, .45)))); g = np.zeros((H, W), np.float32)
        cv2.fillPoly(g, [np.int32([[gx_ - 40, Y0], [gx_ + 10, Y0], [gx_ - 20, Y1], [gx_ - 70, Y1]])], 1.)
        c = screen(c, np.dstack([g * m] * 3) * .6 * pop)
    # badge pill
    bt = _txt(lv[1], 26, fill=(12, 12, 12), track=2); cols = np.where(bt[..., 3].max(0) > .1)[0]; vw = cols[-1] - cols[0]; vc = (cols[-1] + cols[0]) / 2
    bw = max(70, vw + 30); bx0 = X0 + 16; pill = np.zeros((H, W), np.float32)
    cv2.rectangle(pill, (bx0, Y0 + 14), (bx0 + bw, Y1 - 14), 1., -1)
    pc = np.array(YEL, np.float32) / 255 if lv[1] not in ('P1',) else np.array([.95, .95, .95], np.float32)
    c = c * (1 - pill[..., None] * a) + pill[..., None] * a * pc
    c = put_c(c, bt, bx0 + bw / 2, (Y0 + Y1) / 2, a)
    # level title with a typewriter reveal
    n = len(lv[2]); k = int(math.ceil(n * prog(ls, 0, .3))) if lv[0] > 0 else n
    tt = _txt(lv[2][:max(1, k)], 30)
    c = put_l(c, tt, bx0 + bw + 18, (Y0 + Y1) / 2, a)
    # slots
    sl = np.zeros((H, W, 4), np.float32); sx0 = 620
    for i, (et, ev) in enumerate(EVENTS):
        st = 0 if T < et else (1 if ev == 'found' else 2)
        x = sx0 + i * 46; y = (Y0 + Y1) // 2
        _ball(sl, x, y, 16, st, 1.)
        d = T - et
        if 0 <= d < .5:      # slot burst
            r = np.zeros((H, W), np.float32); cv2.circle(r, (x, y), int(18 + 60 * eo3(d / .5)), float(1 - d / .5), 3, cv2.LINE_AA)
            col = np.array([1, .95, .8], np.float32) if ev == 'found' else np.array([1, .3, .25], np.float32)
            c = screen(c, r[..., None] * col * a)
            c = screen(c, np.exp(-((np.arange(W)[None, :] - x) ** 2 + (np.arange(H)[:, None] - y) ** 2) / 900.)[..., None] * (1 - d / .5) * .9 * a)
            lb = _txt('+1' if ev == 'found' else 'MISSED!', 30, fill=YEL if ev == 'found' else (255, 80, 70))
            c = put_rgba(c, lb, x, y + 50 + 20 * d, a * (1 - prog(d, .3, .5)))
    c = c * (1 - sl[..., 3:] * a) + sl[..., :3] * sl[..., 3:] * a
    # timer
    tm = _txt(f'{int(T // 60)}:{int(T % 60):02d}', 30) if lv[1] != 'BONUS' else _txt('P2', 30, fill=YEL)
    c = put_c(c, tm, X1 - 62, (Y0 + Y1) / 2, a)
    # level-start pop: big LEVEL N / BONUS STAGE under the bar
    if lv[1] not in ('P1',) and lv[0] > 0 and ls < .75:
        e = eo3(prog(ls, 0, .18)); f = 1 - prog(ls, .5, .75)
        word = 'BONUS STAGE' if lv[1] == 'BONUS' else 'LEVEL ' + lv[1].split()[1]
        band = np.exp(-((np.arange(H)[:, None] - 470) / 95.) ** 4).astype(np.float32)
        c = c * (1 - band[..., None] * .6 * f)
        big = _txt(word, 120, fill=YEL, track=8); sh = big.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12)
        c = put_c(c, sh, W / 2, 480, f * e, lerp(1.5, 1, e)); c = put_c(c, big, W / 2, 470, f * e, lerp(1.5, 1, e))
        c = put_c(c, _txt('START!', 40, track=12), W / 2, 560, f * eo3(prog(ls, .12, .3)))
    # missed: red edge flash over the whole frame
    for t, e in EVENTS:
        d = T - t
        if e == 'missed' and 0 <= d < .6:
            v = np.clip(np.maximum(np.abs(np.arange(W)[None, :] - W / 2) / (W / 2), np.abs(np.arange(H)[:, None] - H / 2) / (H / 2)) - .6, 0, 1) / .4
            c = c * (1 - v[..., None] * .5 * (1 - d / .6)) + v[..., None] * np.array([.8, .05, .05], np.float32) * .5 * (1 - d / .6)
    return c
