"""Cover v5: illustrator's work desk, straight top view. Sketch sheets, pencils, eraser, ruler; the three cards lie flat on it."""
import math, numpy as np, cv2
from PIL import Image
import mn_worlds as M
from worlds import W, H, gx, gy, rgba, over, screen, text_rgba, put_rgba, vignette, noise
rng = np.random.default_rng(3)
# dark wood desk (top view): long grain + knots, kept near-monochrome
grain_ = cv2.resize(cv2.resize(noise(H, W, 18, 61, 2), (W, 90)), (W, H)); n = noise(H, W, 300, 62, 3)
c = np.dstack([.12 + .06 * grain_ + .04 * n, .105 + .05 * grain_ + .035 * n, .09 + .04 * grain_ + .03 * n]).astype(np.float32)
for x in range(0, W, 180): c[:, x:x + 3] *= .7                                      # plank seams
def place(c, im, cx, cy, ang, sh=.6, off=(14, 22), blur=14):
    hh, ww = im.shape[:2]; R = cv2.getRotationMatrix2D((ww / 2, hh / 2), ang, 1.)
    cs, sn = abs(R[0, 0]), abs(R[0, 1]); nw, nh = int(hh * sn + ww * cs) + 4, int(hh * cs + ww * sn) + 4
    R[0, 2] += nw / 2 - ww / 2; R[1, 2] += nh / 2 - hh / 2; r = cv2.warpAffine(im, R, (nw, nh))
    s = r.copy(); s[..., :3] = 0; s[..., 3] = cv2.GaussianBlur(r[..., 3], (0, 0), blur) * sh
    s = cv2.copyMakeBorder(s, 40, 40, 40, 40, cv2.BORDER_CONSTANT); s[..., 3] = cv2.GaussianBlur(s[..., 3], (0, 0), blur * .6)
    c = put_rgba(c, s, cx + off[0], cy + off[1]); return put_rgba(c, r, cx, cy)
def rect(w, h, col, a=1.):
    im = np.zeros((h, w, 4), np.float32); im[..., :3] = col; im[..., 3] = a; return im
def pencil(L, col, tipcol=(.12, .12, .12)):
    w = 34; im = np.zeros((w, L, 4), np.float32)
    im[:, :L - 90, :3] = col; im[:, :L - 90, 3] = 1
    im[:, 22:34 + 22, :3] = (.75, .74, .72)                                     # ferrule-ish band
    for x in range(L - 90, L):                                                   # sharpened wood cone + lead
        f = (x - (L - 90)) / 90; half = int(w / 2 * (1 - f)); y0, y1 = w // 2 - half, w // 2 + half + 1
        im[y0:y1, x, :3] = (.82, .7, .52) if f < .72 else tipcol; im[y0:y1, x, 3] = 1
    im[3:7, :L - 90, :3] *= 1.25; im[-7:-3, :L - 90, :3] *= .75                      # round shading
    return np.clip(im, 0, 1)
# white sketch lines drawn straight on the dark desk (no paper): the doodle Pikachu + construction circles + notes
e, _ = M.lineart()
def chalk(c, scale, cx, cy, ang, a=.75):
    E = cv2.resize(e, None, fx=scale, fy=scale); E = cv2.dilate(E, np.ones((2, 2), np.uint8))
    h_, w_ = E.shape; R = cv2.getRotationMatrix2D((w_ / 2, h_ / 2), ang, 1.); E = cv2.warpAffine(E, R, (w_, h_))
    m = np.zeros((H, W), np.float32); x0, y0 = int(cx - w_ / 2), int(cy - h_ / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + w_), min(H, y0 + h_)
    m[ys:ye, xs:xe] = E[ys - y0:ye - y0, xs - x0:xe - x0]
    m *= .75 + .25 * noise(H, W, 6, 90, 2)                       # pencil grain
    return c * (1 - m[..., None] * a) + np.array([.93, .93, .9]) * m[..., None] * a
c = chalk(c, 1.75, 540, 330, -6, .7)                                   # big doodle across the top of the desk
g_ = np.zeros((H, W), np.float32)
for (x, y, r) in [(330, 300, 190), (420, 560, 260), (820, 420, 150)]: cv2.circle(g_, (x, y), r, 1., 2, cv2.LINE_AA)
cv2.line(g_, (300, 80), (470, 760), 1., 2, cv2.LINE_AA)
c = c * (1 - g_[..., None] * .35) + .9 * g_[..., None] * .35
c = chalk(c, .55, 900, 1600, 12, .6)                                   # small thumbnail sketch bottom right
ruler = rect(70, 900, (.86, .86, .84));
for y in range(20, 900, 30): ruler[y, 0:(28 if y % 150 == 20 else 16), :3] = .3
c = place(c, ruler, 1035, 1000, 4, .5)
c = place(c, pencil(560, (.85, .84, .8)), 830, 250, -28, .55)
c = place(c, pencil(500, (.18, .18, .19)), 95, 1080, 84, .55)
c = place(c, pencil(440, (.5, .5, .5)), 900, 1290, -6, .55)
er = rect(150, 70, (.92, .92, .9)); er[:, 100:, :3] = (.25, .25, .27); c = place(c, er, 900, 660, 32, .5, blur=8)
for _ in range(14):                                                                  # eraser crumbs
    x, y = rng.uniform(800, 1010), rng.uniform(600, 740); cv2.circle(c, (int(x), int(y)), int(rng.uniform(2, 5)), (.8, .8, .78), -1, cv2.LINE_AA)
# phone (face up, screen off) + eraser, both clear of the cards and the title
ph = np.zeros((560, 280, 4), np.float32); m_ = np.zeros((560, 280), np.float32)       # phone lying face down: light back + camera island
cv2.rectangle(m_, (40, 0), (239, 559), 1., -1); cv2.rectangle(m_, (0, 40), (279, 519), 1., -1)
for x_, y_ in [(40, 40), (239, 40), (40, 519), (239, 519)]: cv2.circle(m_, (x_, y_), 40, 1., -1, cv2.LINE_AA)
ph[..., 3] = m_; yy_, xx_ = np.mgrid[0:560, 0:280]
ph[..., :3] = (.78 + .08 * np.exp(-((xx_ * .7 + yy_ * .5 - 260) / 90) ** 2))[..., None]
rim_ = m_ - cv2.erode(m_, np.ones((7, 7), np.uint8)); ph[..., :3] = ph[..., :3] * (1 - rim_[..., None] * .4)
cv2.rectangle(ph, (24, 24), (136, 136), (.62, .62, .62, 1), -1)
for (x_, y_) in [(56, 56), (104, 56), (56, 104)]: cv2.circle(ph, (x_, y_), 20, (.08, .08, .09, 1), -1, cv2.LINE_AA); cv2.circle(ph, (x_, y_), 20, (.45, .45, .45, 1), 3, cv2.LINE_AA)
c = place(c, ph, 150, 1700, 18, .65)
er2 = rect(190, 86, (.93, .93, .91)); er2[:, 128:, :3] = (.24, .24, .26); er2[4:10, :, :3] *= 1.05
c = place(c, er2, 960, 1630, -22, .55, blur=8)
for _ in range(16):
    x, y = rng.uniform(830, 1050), rng.uniform(1560, 1610); cv2.circle(c, (int(x), int(y)), int(rng.uniform(2, 5)), (.8, .8, .78), -1, cv2.LINE_AA)
# the three cards lying flat (same arrangement as the approved cover)
c = place(c, rgba('rayq.png', 880), 870, 700, -9, .8, off=(20, 32), blur=20)
c = place(c, rgba('pika_promo.png', 880), 210, 700, 9, .8, off=(20, 32), blur=20)
# Kazuki Minami + his framed winning painting on the easel: AI cut-out (isnet) of the official winners photo
p = cv2.imread('assets/minami_paint_rb.png', cv2.IMREAD_UNCHANGED); p = cv2.cvtColor(p, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
p[..., 3] = np.clip((p[..., 3] - .4) / .35, 0, 1)
p[1300:, :200, 3] = 0                                                   # stray camera in the corner
p = p[80:1450]
sc = 1150 / p.shape[1]; p = cv2.resize(p, None, fx=sc, fy=sc, interpolation=cv2.INTER_LANCZOS4)
p[..., :3] = np.clip((p[..., :3] - .5) * 1.1 + .55, 0, 1)
a_ = p[..., 3]; rim = np.clip(a_ - cv2.GaussianBlur(a_, (0, 0), 5), 0, 1); p[..., :3] = screen(p[..., :3], cv2.GaussianBlur(rim, (0, 0), 1.5)[..., None] * np.array([1, .82, .5]) * 1.1)
fade = np.clip((np.arange(p.shape[0])[:, None] - p.shape[0] * .72) / (p.shape[0] * .22), 0, 1)
p[..., :3] *= (1 - .9 * fade)[..., None]
sh = p.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(p[..., 3], (0, 0), 30) * .5
y0 = 300
c = put_rgba(c, sh, 520 + 18, y0 + p.shape[0] / 2 + 30); c = put_rgba(c, p, 500, y0 + p.shape[0] / 2)
# desk lamp light from the top right, warm, plus soft gloss on the hero
lamp = np.exp(-(((gx - 760) / 760) ** 2 + ((gy - 760) / 900) ** 2))[..., None]
c = c * (.45 + .75 * lamp); c = screen(c, lamp * np.array([.18, .14, .07]))
c = M.flare(c, 700, 640, .28, (1, .9, .7))
c = M.dust(c, 1.0, 3, 50, (1, .97, .9), .35, big=True)
c = vignette(c, .55)
c = c * (1 - .85 * np.clip((gy - 1230) / 180, 0, 1) * np.clip(1 - (gy - 1700) / 200, 0, 1))[..., None]      # soft shade only where the text sits
kick = M._tight(text_rgba('KAZUKI MINAMI', 60, fill=(255, 216, 74), track=6)); ks = cv2.copyMakeBorder(kick, 20, 20, 20, 20, cv2.BORDER_CONSTANT); ks[..., :3] = 0
c = put_rgba(c, cv2.GaussianBlur(ks, (0, 0), 10), W / 2, 1386, .95); c = put_rgba(c, kick, W / 2, 1380, 1)
for line, y in [('DARI GAMBAR ISENG', 1478), ('KE KARTU #1!', 1568)]:
    t = M._tight(text_rgba(line, 84)); s = cv2.copyMakeBorder(t, 30, 30, 30, 30, cv2.BORDER_CONSTANT); s[..., :3] = 0
    c = put_rgba(c, cv2.GaussianBlur(s, (0, 0), 12), W / 2, y + 6, 1.); c = put_rgba(c, cv2.GaussianBlur(s, (0, 0), 4), W / 2, y + 4, .7); c = put_rgba(c, t, W / 2, y, 1)
logo = rgba('07_kard_logo.png'); sc = 300 / logo.shape[1]; c = put_rgba(c, logo, W / 2, 110, 1, scale=sc)
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save('cover.png')
