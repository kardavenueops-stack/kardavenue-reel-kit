import numpy as np, cv2, math
import v31_toon as T
from worlds import W, H, gx, gy, rgba, text_rgba, card3d, vignette
from worlds_ctr import put_c
from cover_lib import logo, txt
# background: dark gallery wall with halftone dots, wall panels, faint frames, spotlights, ghost years
c = np.broadcast_to(np.array([.065, .052, .048], np.float32), (H, W, 3)).copy()
c = c * (1 + .15 * np.sin(gx[..., None] * .004 + 1))  # gentle wall unevenness
for x in range(0, W + 1, 180):  # wall panel seams
    cv2.line(c, (x, 0), (x, H), (.045, .036, .033), 3); cv2.line(c, (x + 3, 0), (x + 3, H), (.09, .075, .065), 1)
d = T.Z()
for y in range(0, 1400, 20):
    for x in range(0, W + 20, 20):
        r = 8 * max(0., 1 - math.hypot(x - 540, y - 620) / 820)
        if r > .8: cv2.circle(d, (x + (10 if (y // 20) % 2 else 0), y), int(r), 1., -1, cv2.LINE_AA)
c = c + d[..., None] * np.array([.085, .07, .058], np.float32)
fr = T.Z()
for (x0, y0, x1, y1) in ((40, 250, 300, 560), (780, 230, 1040, 540), (-60, 620, 160, 900), (930, 600, 1150, 880)):
    cv2.rectangle(fr, (x0, y0), (x1, y1), 1., 14); cv2.rectangle(fr, (x0 + 26, y0 + 26), (x1 - 26, y1 - 26), .5, 3)
c = c + cv2.GaussianBlur(fr, (0, 0), 2)[..., None] * np.array([.10, .08, .05], np.float32)
for s_, x, y in (('2003', 250, 330), ('2025', 840, 420)):
    g = text_rgba(s_, 150, fill=(255, 235, 200), track=4); g[..., 3] *= .12; c = put_c(c, g, x, y)
c = T.spot(c, 200, 0, 1000, 360, .8); c = T.spot(c, 880, 0, 1000, 360, .8); c = T.spot(c, 540, 0, 760, 420, .9)
rg = np.random.default_rng(11); pm = T.Z()
for _ in range(420):
    x, y = rg.uniform(0, W), rg.uniform(120, 1250); cv2.circle(pm, (int(x), int(y)), int(rg.uniform(1, 3.5)), float(rg.uniform(.2, .9)), -1, cv2.LINE_AA)
beam = np.clip(1 - np.minimum.reduce([np.abs(gx - 200 - (gy * .0)), np.abs(gx - 880), np.abs(gx - 540)]) / 380, 0, 1)
c = T.screen(c, (cv2.GaussianBlur(pm, (0, 0), 1.1) * beam)[..., None] * np.array([.9, .82, .65], np.float32))
# side cards tilted behind, big NOW card in the middle
c, _ = card3d(c, 'torn.png', 150, 760, 720, .5, 0, math.radians(-10), thick=8, shadow=.8)
c, _ = card3d(c, 'belli.png', 930, 760, 720, -.5, 0, math.radians(10), thick=8, shadow=.8)
c, _ = card3d(c, 'clef.png', 540, 740, 900, 0, -.04, 0, thick=10, shadow=.9, sweep=.35, glow=(.35, .3, .35))
ss = lambda v: v * v * (3 - 2 * v)
c = c * (1 - .45 * ss(np.clip((gy - 850) / 550, 0, 1))[..., None])
# artists in front, same grade
RIM = (1., .85, .7)
c = T._hero_person(c, 'kouki_cut_m.png', 205, 930, 1000, 1., RIM)
c = T._hero_person(c, 'naoki_cut.png', 885, 985, 600, 1., RIM)
# Komayama: profile icon in a white rounded tile (no public photo)
S = 290; ic = rgba('koma_icon.png', S - 36)
tile = np.zeros((S, S, 4), np.float32)
m = np.zeros((S, S), np.float32); cv2.rectangle(m, (20, 20), (S - 20, S - 20), 1., -1); m = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((1, 1))), (0, 0), 1), 0, 1)
r = np.zeros((S, S), np.float32); cv2.rectangle(r, (28, 28), (S - 28, S - 28), 1., 40)
tile[..., :3] = .98; tile[..., 3] = cv2.GaussianBlur((cv2.boxFilter(m, -1, (1, 1))), (0, 0), 2)
mk = np.zeros((S, S), np.float32); cv2.rectangle(mk, (18, 18), (S - 18, S - 18), 1., -1)
k = cv2.getRotationMatrix2D((S / 2, S / 2), 0, 1)
# rounded corners
rr = 34; rc = np.zeros((S, S), np.float32)
cv2.rectangle(rc, (rr, 0), (S - rr, S), 1., -1); cv2.rectangle(rc, (0, rr), (S, S - rr), 1., -1)
for (x, y) in ((rr, rr), (S - rr, rr), (rr, S - rr), (S - rr, S - rr)): cv2.circle(rc, (x, y), rr, 1., -1, cv2.LINE_AA)
tile[..., 3] = rc
inner = np.zeros((S, S), np.float32); ri = 20; o = 18
cv2.rectangle(inner, (o + ri, o), (S - o - ri, S - o), 1., -1); cv2.rectangle(inner, (o, o + ri), (S - o, S - o - ri), 1., -1)
for (x, y) in ((o + ri, o + ri), (S - o - ri, o + ri), (o + ri, S - o - ri), (S - o - ri, S - o - ri)): cv2.circle(inner, (x, y), ri, 1., -1, cv2.LINE_AA)
icp = np.zeros((S, S, 3), np.float32); icp[18:18 + ic.shape[0], 18:18 + ic.shape[1]] = ic[..., :3]
tile[..., :3] = tile[..., :3] * (1 - inner[..., None]) + icp * inner[..., None]
M = cv2.getRotationMatrix2D((S / 2, S / 2), -4, 1); tile = cv2.warpAffine(tile, M, (S, S), flags=cv2.INTER_LINEAR)
tx, ty = 545, 1170
sh = T.Z(); sh[ty - S // 2 + 20:ty + S // 2 + 20, tx - S // 2 + 14:tx + S // 2 + 14] = tile[..., 3]
c = c * (1 - cv2.GaussianBlur(sh, (0, 0), 22)[..., None] * .7)
c = put_c(c, tile, tx, ty)
# bottom fade + names + title
c = c * (1 - .97 * ss(np.clip((gy - 1180) / 420, 0, 1))[..., None])
c = c * (1 - .4 * np.clip((280 - gy) / 280, 0, 1)[..., None])
c = vignette(c, .45)
def name(c, s, x, y):
    t = text_rgba(s, 25, fill=(250, 250, 250), track=6)
    s_ = t.copy(); s_[..., :3] = 0; s_[..., 3] = cv2.GaussianBlur(s_[..., 3], (0, 0), 8)
    c = put_c(c, s_, x, y + 4, 1.); c = put_c(c, s_, x, y + 4, 1.); return put_c(c, t, x, y)
c = name(c, 'KOUKI SAITOU', 190, 1395)
c = name(c, 'AKIRA KOMAYAMA', 545, 1395)
c = name(c, 'NAOKI SAITO', 895, 1395)
c = txt(c, 'ILUSTRATOR POKÉMON TCG · VOL. 3', 44, 1500, fill=(255, 216, 77), track=10, blur=10)
c = txt(c, 'DEBUT VS NOW!', 150, 1590)
c = c + np.random.default_rng(3).normal(0, .012, (H, W, 1)).astype(np.float32)
c = logo(c)
cv2.imwrite('out/cover_v7.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
