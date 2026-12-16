"""Storyboard key frames for the Rianti Hidayat reel (one panel per shot)."""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import numpy as np

W, H = 1080, 1920
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..') + '/'   # skill folder (examples/video28 -> skill root)
FD = K + 'engine/fonts/'
A = os.environ.get('RIANTI_ASSETS', 'A') + '/'
OUT = os.environ.get('SB_OUT', 'sb') + '/'
os.makedirs(OUT, exist_ok=True)
INK, PAPER = (10, 10, 10), (250, 250, 250)
def F(sz, w='UltraBold'): return ImageFont.truetype(FD + f'Telegraf-{w}.otf', sz)
LOGO = Image.open(K + 'assets/07_kard_logo.png').convert('RGBA')
LOGO = LOGO.resize((370, int(LOGO.height * 370 / LOGO.width)), Image.LANCZOS)
def img(n): return Image.open(A + n).convert('RGBA')

def bg(c0=(34, 34, 34), c1=(8, 8, 8)):
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * .45) / H) ** 2) * 1.6
    d = np.clip(d, 0, 1)[..., None]; a = np.array(c0) * (1 - d) + np.array(c1) * d
    return Image.fromarray(a.astype('uint8')).convert('RGBA')

def vignette(im, s=.75):
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * .7)) ** 2 + ((y - H / 2) / (H * .62)) ** 2)
    m = (np.clip(d - .55, 0, 1) * s * 255).astype('uint8')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.putalpha(Image.fromarray(m)); im.alpha_composite(sh); return im

def card(im, h, rot=0, glow=None, shadow=True):
    c = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    pad = 80; L = Image.new('RGBA', (c.width + pad * 2, c.height + pad * 2), (0, 0, 0, 0))
    if shadow:
        s = Image.new('RGBA', L.size, (0, 0, 0, 0)); a = c.getchannel('A').point(lambda v: v * .75)
        s.paste((0, 0, 0, 255), (pad + 18, pad + 30), a); s = s.filter(ImageFilter.GaussianBlur(26)); L.alpha_composite(s)
    if glow:
        g = Image.new('RGBA', L.size, (0, 0, 0, 0)); g.paste(glow + (255,), (pad, pad), c.getchannel('A'))
        g = g.filter(ImageFilter.GaussianBlur(40)); L.alpha_composite(g)
    L.alpha_composite(c, (pad, pad))
    return L.rotate(rot, Image.BICUBIC, expand=True) if rot else L

def put(base, L, cx, cy): base.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def text(d, xy, s, sz, fill=PAPER, w='UltraBold', anchor='mm', sp=0):
    f = F(sz, w)
    if sp:
        tw = sum(d.textlength(ch, font=f) + sp for ch in s) - sp; x = xy[0] - tw / 2 if anchor[0] == 'm' else xy[0]
        for ch in s: d.text((x, xy[1]), ch, font=f, fill=fill, anchor='l' + anchor[1]); x += d.textlength(ch, font=f) + sp
    else: d.text(xy, s, font=f, fill=fill, anchor=anchor)

def caption(im, s):
    f = F(50); d = ImageDraw.Draw(im); words = s.split(); lines = []; cur = ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) > 880 and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur); y0 = 1560 - (len(lines) - 1) * 31
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i, l in enumerate(lines): ds.text((W / 2, y0 + i * 62), l, font=f, fill=(0, 0, 0, 230), anchor='mm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    for i, l in enumerate(lines): d.text((W / 2, y0 + i * 62), l, font=f, fill=PAPER, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))

def footer(im, a, b):
    d = ImageDraw.Draw(im); text(d, (W / 2, 1760), a, 26, (225, 225, 225), sp=5); text(d, (W / 2, 1800), b, 22, (150, 150, 150), 'Regular', sp=5)

def frame(im, cap, foot=None, label=''):
    put(im, LOGO, W / 2, 150 + LOGO.height / 2 - LOGO.height / 2)
    if foot: footer(im, *foot)
    caption(im, cap)
    return im.convert('RGB')

def chip(d, cx, cy, s, sz=34, fill=PAPER, ink=INK, pad=22):
    f = F(sz); tw = d.textlength(s, font=f)
    d.rounded_rectangle((cx - tw / 2 - pad, cy - sz * .8, cx + tw / 2 + pad, cy + sz * .8), radius=12, fill=fill)
    d.text((cx, cy), s, font=f, fill=ink, anchor='mm')

def stamp(im, s, cx, cy, rot=-8, sz=130, col=(235, 235, 235)):
    f = F(sz); L = Image.new('RGBA', (1000, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    tw = d.textlength(s, font=f); x0 = 500 - tw / 2 - 34
    d.rectangle((x0, 180 - sz * .75, 500 + tw / 2 + 34, 180 + sz * .75), outline=col + (255,), width=12)
    d.text((500, 180), s, font=f, fill=col + (255,), anchor='mm')
    a = np.array(L); n = np.random.RandomState(3).rand(*a.shape[:2]) > .18; a[..., 3] = a[..., 3] * n
    put(im, Image.fromarray(a).rotate(rot, Image.BICUBIC, expand=True), cx, cy)

def desk(dusk=False):
    """Low-angle school desk: wood grain (mono), notebook with ruled lines and margin doodles."""
    im = bg((40, 36, 32) if not dusk else (28, 26, 30), (6, 6, 6)); d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    for i in range(60):  # wood grain
        y = 700 + i * 22 + rnd.randint(-6, 6); g = 30 + rnd.randint(0, 18)
        d.line([(0, y), (W, y + rnd.randint(-30, 30))], fill=(g, g - 2, g - 4), width=rnd.randint(2, 6))
    # notebook in perspective (trapezoid)
    nb = Image.new('RGBA', (900, 1100), (236, 234, 228, 255)); dn = ImageDraw.Draw(nb)
    for y in range(120, 1100, 52): dn.line([(0, y), (900, y)], fill=(170, 190, 215), width=3)
    dn.line([(130, 0), (130, 1100)], fill=(215, 120, 120), width=4)
    for k in range(7):  # margin doodles: stars, spirals, lightning
        x, y = 40 + rnd.randint(0, 60), 160 + k * 140
        if k % 3 == 0:
            pts = [(x + 30 * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else .45), y + 30 * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else .45)) for a in range(11)]
            dn.line(pts, fill=(60, 60, 60), width=4)
        elif k % 3 == 1:
            dn.line([(x, y - 30), (x + 22, y), (x + 4, y + 2), (x + 28, y + 34)], fill=(60, 60, 60), width=5)
        else:
            dn.arc((x - 25, y - 25, x + 25, y + 25), 0, 300, fill=(60, 60, 60), width=4)
    for k in range(9): dn.line([(170, 160 + k * 104), (170 + rnd.randint(300, 650), 160 + k * 104)], fill=(150, 150, 150), width=3)
    q = np.array(nb.convert('RGB')).astype(float)
    nbw = nb.transform((W, 1300), Image.QUAD, (0, 0, -260, 1100, 1160, 1100, 900, 0), Image.BICUBIC)
    nbw = nbw.transform(nbw.size, Image.PERSPECTIVE, (1, 0, 0, 0, 1, 0, 0, 0), Image.BICUBIC)
    # simple perspective: shrink top
    src = nb; coeffs = find_coeffs([(160, 0), (920, 0), (1080, 1300), (0, 1300)], [(0, 0), (900, 0), (900, 1100), (0, 1100)])
    nbw = src.transform((W, 1300), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
    sh = Image.new('RGBA', (W, 1300), (0, 0, 0, 0)); sh.paste((0, 0, 0, 200), (20, 30), nbw.getchannel('A')); sh = sh.filter(ImageFilter.GaussianBlur(30))
    im.alpha_composite(sh, (0, 560)); im.alpha_composite(nbw, (0, 560))
    if dusk:
        o = Image.new('RGBA', (W, H), (255, 170, 90, 38)); im.alpha_composite(o)
    return im

def find_coeffs(pa, pb):
    m = []
    for p1, p2 in zip(pa, pb):
        m.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        m.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    A_ = np.array(m, float); B = np.array(pb).reshape(8)
    return np.linalg.solve(A_, B).tolist()

def pencil(im, x, y, ang=-35, L=520):
    P = Image.new('RGBA', (L + 40, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rectangle((60, 14, L - 40, 46), fill=(245, 245, 245)); d.polygon([(60, 14), (60, 46), (10, 30)], fill=(220, 200, 170))
    d.polygon([(26, 24), (26, 36), (10, 30)], fill=(30, 30, 30)); d.rectangle((L - 40, 14, L, 46), fill=(160, 160, 160))
    P = P.rotate(ang, Image.BICUBIC, expand=True)
    s = Image.new('RGBA', P.size, (0, 0, 0, 0)); s.paste((0, 0, 0, 160), (14, 24), P.getchannel('A')); s = s.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(s, (x, y)); im.alpha_composite(P, (x, y))

def portrait(h):
    p = img('rianti.png'); p = p.crop(p.getbbox()); return p.resize((int(p.width * h / p.height), h), Image.LANCZOS)

def rim(p, col=(255, 255, 255), r=10):
    a = p.getchannel('A'); g = Image.new('RGBA', (p.width + 80, p.height + 80), (0, 0, 0, 0))
    g.paste(col + (255,), (40, 40), a); g = g.filter(ImageFilter.GaussianBlur(r)); g.alpha_composite(p, (40, 40)); return g

shots = []
def S(t0, t1, vo, cap, vis, fn): shots.append(dict(t=t0, e=t1, vo=vo, cap=cap, vis=vis, fn=fn))

# ---------------- panels ----------------
def p01():
    im = desk(); pencil(im, 560, 820); d = ImageDraw.Draw(im)
    return frame(vignette(im), 'Ever got told off for drawing in class?', ('SCHOOL DESK · LOW ANGLE', 'DOODLES DRAW THEMSELVES'))
def p02():
    im = desk(); d = ImageDraw.Draw(im)
    R = Image.new('RGBA', (1100, 90), (205, 205, 200, 255)); dr = ImageDraw.Draw(R)
    for i in range(0, 1100, 22): dr.line([(i, 0), (i, 26 if i % 110 else 46)], fill=(40, 40, 40), width=3)
    R = R.rotate(9, Image.BICUBIC, expand=True); put(im, R, 540, 1030)
    for i in range(14):  # impact lines
        a = i / 14 * math.tau; d.line([(540 + 170 * math.cos(a), 1030 + 170 * math.sin(a)), (540 + 520 * math.cos(a), 1030 + 520 * math.sin(a))], fill=(255, 255, 255, 120), width=4)
    stamp(im, 'DITEGUR!', 540, 640, -9)
    return frame(vignette(im), 'Ever got told off for drawing in class?', ('RULER SLAM · SHAKE', 'STAMP ON "PELAJARAN"'))
def p03():
    im = desk(); p = portrait(560)
    pol = Image.new('RGBA', (p.width + 60, p.height + 150), (245, 245, 242, 255)); pol.alpha_composite(Image.new('RGBA', (p.width, p.height), (40, 40, 40, 255)), (30, 30)); pol.alpha_composite(p, (30, 30))
    dp = ImageDraw.Draw(pol); text(dp, (pol.width / 2, pol.height - 62), 'RIANTI', 44, INK)
    put(im, card(pol, 760, rot=6, shadow=True), 560, 980)
    return frame(vignette(im), 'So did she.', ('POLAROID DROPS ON THE NOTEBOOK', ''))
def p04():
    im = desk(); d = ImageDraw.Draw(im)
    tg = card(img('togedemaru.png'), 900, rot=0, glow=(255, 230, 120)); put(im, tg, 540, 900)
    for i in range(10):
        x = 120 + i * 90; d.line([(x, 1420), (x + 30, 1380 - (i % 3) * 30)], fill=(20, 20, 20), width=10)
    return frame(vignette(im), 'But now… her drawings are Pokémon cards', ('TOGEDEMARU · STELLAR CROWN 054/142', 'ILLUS. RIANTI HIDAYAT'))
def p04b():
    im = bg((50, 50, 50)); tg = img('togedemaru.png'); put(im, card(tg, 980, glow=(255, 230, 120)), 540, 880)
    sl = Image.new('RGBA', (790, 1090), (255, 255, 255, 40)); ds = ImageDraw.Draw(sl); ds.rectangle((0, 0, 789, 1089), outline=(255, 255, 255, 170), width=5)
    ds.polygon([(0, 0), (260, 0), (0, 400)], fill=(255, 255, 255, 60)); put(im, sl, 540, 760)
    return frame(vignette(im), 'maybe even in your binder!', ('A SLEEVE SLIDES OVER THE CARD', 'GLINT ON "BINDER KAMU"'))
def p05():
    im = bg((44, 44, 44)); p = rim(portrait(1160)); put(im, p, 540, 960)
    d = ImageDraw.Draw(im); d.rounded_rectangle((110, 1240, 970, 1440), radius=18, fill=(10, 10, 10, 235), outline=PAPER, width=5)
    text(d, (540, 1300), 'RIANTI HIDAYAT', 74); text(d, (540, 1385), 'BANDUNG · INDONESIA', 34, (200, 200, 200), 'Regular', sp=6)
    return frame(vignette(im, .6), 'Meet Rianti Hidayat, an illustrator from Bandung, Indonesia!', ('ILLUSTRATOR · CONCEPT ARTIST', 'RPG NAME CARD · CAMERA ARC'))
def p06():
    im = bg((20, 24, 30), (2, 2, 3)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((170, 460, 910, 1010), radius=60, fill=(18, 20, 24), outline=(90, 90, 90), width=10)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.rounded_rectangle((210, 500, 870, 970), radius=40, fill=(150, 190, 230, 200)); g = g.filter(ImageFilter.GaussianBlur(60)); im.alpha_composite(g)
    for y in range(500, 970, 8): d.line([(210, y), (870, y)], fill=(0, 0, 0, 60), width=2)
    text(d, (540, 690), 'SUIKODEN', 96, (245, 245, 245)); text(d, (540, 790), 'PLAYSTATION · 1990s', 32, (220, 220, 220), 'Regular', sp=6)
    d.rounded_rectangle((120, 1120, 960, 1360), radius=14, fill=(8, 8, 8), outline=PAPER, width=5)
    text(d, (180, 1190), '♥  "Aku mau bikin game', 0 or 40, anchor='lm') if False else None
    text(d, (540, 1240), 'IN JUNIOR HIGH', 52)
    return frame(vignette(im), 'In junior high, she fell for Suikoden and wanted to make games like it.', ('THE DREAM STARTS HERE', 'OLD-TV GLOW · DIALOG BOX'))
def p07():
    im = bg((36, 36, 36)); d = ImageDraw.Draw(im); text(d, (540, 430), 'LOWONGAN · GAME ARTIST', 42, (220, 220, 220), sp=6)
    for i in range(6):
        x, y = 180 + (i % 2) * 360, 560 + (i // 2) * 300
        d.rounded_rectangle((x, y, x + 330, y + 260), radius=18, fill=(22, 22, 22), outline=(120, 120, 120), width=4)
        text(d, (x + 165, y + 130), '?', 140, (90, 90, 90))
    return frame(vignette(im), 'Back then, she says, Indonesia had no game industry.', ('INDONESIA · 2000s', 'EMPTY JOB BOARD FLICKERS'))
def p08():
    im = bg((70, 74, 80), (20, 22, 26)); d = ImageDraw.Draw(im); rnd = random.Random(5)
    cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(cl)
    for i in range(26): x, y, r = rnd.randint(-100, W + 100), rnd.randint(300, 1500), rnd.randint(80, 220); dc.ellipse((x - r, y - r * .5, x + r, y + r * .5), fill=(235, 235, 235, 90))
    im.alpha_composite(cl.filter(ImageFilter.GaussianBlur(30)))
    d.polygon([(380, 980), (760, 820), (600, 1010)], fill=(244, 244, 240)); d.polygon([(600, 1010), (760, 820), (560, 1080)], fill=(205, 205, 200))
    for k in range(5): d.line([(380 - k * 60, 990 + k * 8), (300 - k * 60, 1000 + k * 8)], fill=(255, 255, 255, 140), width=3)
    chip(d, 540, 560, 'BANDUNG  →  TOKYO', 44)
    return frame(vignette(im), 'So she went to study in Japan.', ('NOTEBOOK PAGE FOLDS INTO A PAPER PLANE', 'CAMERA CHASES IT THROUGH CLOUDS'))
def p09():
    im = bg((40, 40, 40)); d = ImageDraw.Draw(im)
    d.line([(540, 200), (430, 600)], fill=(60, 60, 60), width=14); d.line([(540, 200), (650, 600)], fill=(60, 60, 60), width=14)
    b = Image.new('RGBA', (560, 800), (244, 244, 240, 255)); db = ImageDraw.Draw(b)
    db.rectangle((0, 0, 560, 140), fill=INK); text(db, (280, 72), 'STAFF', 60)
    pp = portrait(340); b.alpha_composite(Image.new('RGBA', (300, 340), (60, 60, 60, 255)), (130, 180)); b.alpha_composite(pp.crop(((pp.width - 300) // 2, 0, (pp.width - 300) // 2 + 300, 340)), (130, 180))
    text(db, (280, 590), 'CONCEPT ARTIST', 48, INK); text(db, (280, 660), 'JAPAN · GAME INDUSTRY', 26, (80, 80, 80), 'Regular', sp=4)
    put(im, card(b, 820, rot=-4), 540, 1000)
    return frame(vignette(im), "After graduating, she became a concept artist in Japan's game industry.", ('STUDENT ID FLIPS INTO A STAFF BADGE', ''))
def p10():
    im = bg((44, 44, 44)); d = ImageDraw.Draw(im)
    for i in range(9):  # shelf spines
        x = 60 + i * 110; d.rectangle((x, 300, x + 90, 560), fill=(30 + i * 3, 30, 30), outline=(80, 80, 80), width=3)
    put(im, card(img('zelda.jpg'), 1000, rot=-4), 560, 1040)
    chip(d, 540, 1450, 'PRODUCTION ART', 36)
    return frame(vignette(im), 'Her projects? Zelda: Breath of the Wild…', ('THE LEGEND OF ZELDA: BREATH OF THE WILD · 2017', 'NINTENDO · PRODUCTION ART'))
def p10b():
    im = bg((44, 44, 44)); d = ImageDraw.Draw(im); put(im, card(img('ninjala.jpg'), 1000, rot=4), 520, 1000); chip(d, 540, 1450, 'CHARACTER DESIGN', 36)
    return frame(vignette(im), '…even character design for Ninjala.', ('NINJALA · 2020', 'GUNGHO · CHARACTER DESIGN'))
def p11():
    im = bg((30, 30, 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 360, 990, 1200), radius=40, fill=(14, 14, 14), outline=(110, 110, 110), width=8)
    d.rectangle((130, 400, 950, 1160), fill=(228, 228, 224))
    for i in range(16): d.arc((300 + i * 6, 520 + i * 4, 780 - i * 5, 1020 - i * 3), 200 + i * 5, 340, fill=(40, 40, 40), width=3)
    d.rounded_rectangle((660, 1060, 920, 1130), radius=12, fill=INK); text(d, (790, 1095), 'SUBMIT', 34)
    d.polygon([(800, 1100), (800, 1150), (815, 1137), (828, 1162), (836, 1158), (823, 1133), (842, 1133)], fill=PAPER, outline=INK)
    stamp(im, '2020', 540, 330, -6, 150)
    return frame(vignette(im), 'In 2020, she entered a Pokémon card illustration contest.', ('2ND POKÉMON CARD GAME ILLUSTRATION GRAND PRIX', 'THEME: "POKÉMON\'S COOL MOMENTS"'))
def p12():
    im = bg((30, 30, 30)); d = ImageDraw.Draw(im); rnd = random.Random(8)
    for i in range(46):
        x, y = rnd.randint(-60, W), rnd.randint(250, 1500); r = rnd.randint(-25, 25)
        sh = Image.new('RGBA', (180, 240), (200, 200, 196, 140)); put(im, sh.rotate(r, expand=True), x, y)
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 170)); im.alpha_composite(dark)
    z = img('zacian.png'); put(im, card(z, 605, glow=(120, 170, 255)), 540, 820)
    text(d, (540, 380), '4.050', 170); text(d, (540, 480), 'ENTRIES', 40, (200, 200, 200), sp=10)
    stamp(im, "JUDGE'S AWARD", 540, 1260, -5, 92)
    return frame(vignette(im), 'Out of 4,050 entries, her Zacian won a Judge\'s Award!', ('2ND ILLUSTRATION GRAND PRIX · 2020', 'ZACIAN · RIANTI HIDAYAT'))
def p13():
    im = bg((46, 34, 54)); put(im, card(img('impidimp.png'), 1000, glow=(190, 120, 220)), 540, 900)
    d = ImageDraw.Draw(im); d.rectangle((160, 1265, 520, 1300), outline=(255, 220, 80), width=5)
    return frame(vignette(im), 'Her first card: Impidimp, in Brilliant Stars.', ('IMPIDIMP · BRILLIANT STARS 092/172', 'FEB 2022 · HER FIRST CARD'))
def p14():
    im = bg((36, 36, 36)); d = ImageDraw.Draw(im)
    for i in range(30):
        a = i / 30 * math.tau + .4; r = 380; x = 540 + r * math.cos(a); y = 900 + r * .45 * math.sin(a); s = .6 + .4 * (math.sin(a) + 1) / 2
        w, h = int(150 * s), int(210 * s); c = Image.new('RGBA', (w, h), (230, 200, 60, 255) if i != 18 else (255, 230, 90, 255)); dc = ImageDraw.Draw(c)
        dc.rectangle((0, 0, w - 1, h - 1), outline=(20, 20, 20), width=4); text(dc, (w / 2, h / 2), f'{i + 1:02d}', int(60 * s), INK)
        put(im, c, x, y)
    text(d, (540, 430), '30 PIKACHU · 30 ILLUSTRATORS', 44, sp=4)
    return frame(vignette(im), '30th Celebration has 30 Pikachu by 30 illustrators.', ('30TH CELEBRATION · 2026', 'ONE PIKACHU IN EVERY PACK'))
def p15():
    im = bg((40, 36, 20)); d = ImageDraw.Draw(im)
    text(d, (540, 820), '19/30', 300, (255, 226, 90))
    return frame(vignette(im), 'No. 19?', ('SPIRAL BRAKES · SPOTLIGHT', ''))
def p16():
    im = bg((50, 46, 20)); put(im, card(img('pikachu35.png'), 1000, glow=(255, 220, 80)), 540, 900)
    d = ImageDraw.Draw(im); d.ellipse((620, 1290, 770, 1350), outline=(255, 255, 255), width=5)
    return frame(vignette(im), "Rianti's!", ('PIKACHU · 30TH CELEBRATION 035/103 (JP)', 'ILLUS. RIANTI HIDAYAT · 19/30'))
def p17():
    im = bg((40, 40, 40)); m = img('masterset.jpg'); put(im, card(m, 1050, shadow=True), 540, 860); d = ImageDraw.Draw(im)
    chip(d, 290, 380, 'KEN SUGIMORI · 01/30', 30); chip(d, 790, 380, 'ATSUKO NISHIDA · 25/30', 30)
    return frame(vignette(im), 'in the same set as Ken Sugimori and Atsuko Nishida.', ('MASTER SET PIKACHU 30TH CELEBRATION (ID)', 'ALL 30 · AT KARD AVENUE'))
def p18():
    im = bg((50, 40, 20)); put(im, card(img('electivire.png'), 1120, glow=(255, 200, 80)), 540, 900)
    return frame(vignette(im), 'Last month, her Electivire became an Illustration Rare in Delta Reign.', ('ELECTIVIRE · DELTA REIGN 108/103', 'ILLUSTRATION RARE · PARALLAX'))
def p19():
    im = desk(dusk=True)
    return frame(vignette(im, .9), 'And that junior-high dream?', ('BACK TO THE SCHOOL DESK · DUSK', 'SLOW PUSH INTO THE OLD DOODLES'))
def p20():
    im = bg((20, 20, 20), (2, 2, 2)); d = ImageDraw.Draw(im)
    rows = ['ART DIRECTOR', '· · ·', 'BACKGROUND CONCEPT ARTISTS', 'RIANTI HIDAYAT', '· · ·', 'EIYUDEN CHRONICLE', 'HUNDRED HEROES · 2024']
    for i, r in enumerate(rows):
        y = 420 + i * 110
        if r == 'RIANTI HIDAYAT': d.rectangle((250, y - 42, 830, y + 42), fill=(255, 216, 77)); text(d, (540, y), r, 64, INK)
        else: text(d, (540, y), r, 40 if i != 5 else 60, (200, 200, 200) if i != 5 else PAPER, 'Regular' if i in (0, 2) else 'UltraBold', sp=4)
    chip(d, 540, 1270, 'BY SUIKODEN CREATOR YOSHITAKA MURAYAMA', 28)
    return frame(vignette(im), "She helped design backgrounds for Eiyuden Chronicle, Suikoden's successor by its own creator.", ('QUEST COMPLETE', 'END-CREDITS ROLL'))
def p21():
    im = bg((44, 44, 44)); d = ImageDraw.Draw(im)
    d.rectangle((60, 360, 1020, 1400), outline=(140, 140, 140), width=6)
    for y in (880,): d.line([(60, y), (1020, y)], fill=(140, 140, 140), width=6)
    put(im, card(img('electivire_jp.png'), 470, glow=(255, 210, 90)), 300, 630); put(im, card(img('masterset.jpg'), 470), 780, 630)
    put(im, card(img('zapdos_jp.png'), 470, glow=(255, 150, 80)), 300, 1140); put(im, card(img('bouffalant_jp.png'), 470, glow=(140, 220, 150)), 780, 1140)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.polygon([(400, 360), (680, 360), (1020, 1400), (60, 1400)], fill=(255, 255, 255, 18)); im.alpha_composite(g)
    return frame(vignette(im), "Rianti's cards are at Kard Avenue. Which one do you have?", ('KARD AVENUE', 'AUTHENTIC · GUARANTEED'))
def p22():
    im = Image.open(K + 'assets/23_follow_us_cta.jpg').convert('RGB').resize((W, H)); return im

TL = json.load(open('timeline.json'))['lines']; T = {n: (a, b) for n, a, b in TL}
S(0.0, 2.7, 'Kamu pernah ditegur guru gara-gara gambar', 'Ever got told off for drawing in class?', 'Low-angle school desk; pencil doodles draw themselves in the margin; camera slides', p01)
S(2.7, 3.9, 'pas pelajaran?', '', 'Ruler slams, shake, DITEGUR! stamp', p02)
S(3.9, 4.69, 'Dia juga.', 'So did she.', 'Her photo drops onto the notebook like a polaroid', p03)
S(4.69, 6.9, 'Tapi sekarang… gambarnya jadi kartu Pokémon,', 'But now… her drawings are Pokémon cards,', 'Doodle inks into Togedemaru, which rises out of the page in 3D', p04)
S(6.9, 7.82, 'yang mungkin ada di binder kamu!', 'maybe even in your binder!', 'Sleeve slides over the card with a glint', p04b)
S(7.82, 11.53, T['2'] and 'Namanya Rianti Hidayat, ilustrator asal Bandung, Indonesia!', 'Meet Rianti Hidayat, an illustrator from Bandung, Indonesia!', 'RPG-style name card: portrait cut-out with rim light, camera arcs, nameplate types', p05)
S(11.53, 15.83, 'Waktu SMP, dia jatuh cinta sama game Suikoden, dan pengen bikin game kayak gitu.', 'In junior high, she fell for Suikoden and wanted to make games like it.', 'Dark room, old-TV glow, SUIKODEN dialog box, heart pops', p06)
S(15.83, 18.55, 'Katanya, waktu itu Indonesia belum punya industri game.', 'Back then, she says, Indonesia had no game industry.', 'Empty job board: GAME ARTIST slots flicker to "?"', p07)
S(18.55, 20.1, 'Jadi dia lanjut kuliah ke Jepang.', 'So she went to study in Japan.', 'Notebook page folds into a paper plane, chased through clouds to TOKYO', p08)
S(20.1, 23.4, 'Lulus kuliah, dia kerja jadi concept artist di industri game Jepang.', "After graduating, she became a concept artist in Japan's game industry.", 'Student ID flips (3D) into a swinging CONCEPT ARTIST staff badge', p09)
S(23.4, 25.3, 'Proyeknya? Zelda: Breath of the Wild,', 'Her projects? Zelda: Breath of the Wild,', 'Game shelf spine-first; Zelda case slides out on its name, push to title + PRODUCTION ART tag', p10)
S(25.3, 26.93, 'sampai desain karakter Ninjala.', 'even character design for Ninjala.', 'Whip; Ninjala case slides out + CHARACTER DESIGN tag', p10b)
S(26.93, 30.31, 'Tahun dua ribu dua puluh, dia ikut lomba ilustrasi kartu Pokémon.', 'In 2020, she entered a Pokémon card illustration contest.', 'Drawing tablet POV: stylus finishes, cursor clicks SUBMIT, 2020 slams', p11)
S(30.31, 34.28, "Dari empat ribu lima puluh karya, Zacian buatannya menang Judge's Award!", "Out of 4,050 entries, her Zacian won a Judge's Award!", 'Entry sheets stack into towers, counter to 4,050; one sheet glows and turns to Zacian; JUDGE\'S AWARD ribbon', p12)
S(34.28, 37.08, 'Kartu pertamanya, Impidimp di Brilliant Stars.', 'Her first card: Impidimp, in Brilliant Stars.', 'Reversed fly-over; highlight lifts the "Illus. Rianti Hidayat" line', p13)
S(37.08, 40.92, 'Di Thirtieth Celebration, ada tiga puluh Pikachu dari tiga puluh ilustrator.', '30th Celebration has 30 Pikachu by 30 illustrators.', 'Spiral of 30 numbered slots turning in 3D, ticks', p14)
S(40.92, 42.2, 'Nomor sembilan belas?', 'No. 19?', 'Spiral brakes, spotlight on 19/30', p15)
S(42.2, 43.43, 'Karya Rianti,', "Rianti's!", 'Slot 19 flips into her Pikachu; push onto the real 19/30 mark', p16)
S(43.43, 46.28, 'satu set bareng Ken Sugimori dan Atsuko Nishida.', 'in the same set as Ken Sugimori and Atsuko Nishida.', 'Name chips slide in; pull back to Kard Avenue\'s 30-Pikachu master set grid', p17)
S(46.28, 49.9, 'Bulan lalu, Electivire-nya jadi Illustration Rare di Delta Reign.', 'Last month, her Electivire became an Illustration Rare in Delta Reign.', 'Heavy effect: traced parallax Electivire, glide along the lightning to DLR 108/103', p18)
S(49.9, 51.47, 'Dan mimpi waktu SMP itu?', 'And that junior-high dream?', 'School desk again at dusk, slow push into the old doodles', p19)
S(51.47, 56.46, 'Dia ikut bikin konsep latar Eiyuden Chronicle, game penerus Suikoden dari pencipta aslinya.', "She helped design backgrounds for Eiyuden Chronicle, Suikoden's successor by its own creator.", 'End-credits roll, her name highlighted; QUEST COMPLETE box; Murayama chip', p20)
S(56.46, 60.35, 'Kartu-kartu Rianti ada di Kard Avenue. Kamu udah punya yang mana?', "Rianti's cards are at Kard Avenue. Which one do you have?", 'Lit glass cabinet: Electivire AR (JP), master set, Zapdos AR (JP), Bouffalant SAR (JP) slide forward; "?" bubbles', p21)
S(60.35, 64.22, 'Follow Kard Avenue untuk cerita kartu lainnya, dan download aplikasinya sekarang.', '', 'FOLLOW US! poster', p22)

if __name__ == '__main__':
    rows = []
    for i, s in enumerate(shots):
        f = f'{OUT}s{i + 1:02d}.jpg'; s['fn']().save(f, quality=88); print(f)
        rows.append({'t': s['t'], 'e': s['e'], 'title': f'Shot {i + 1}', 'vo': s['vo'], 'cap': s['cap'], 'vis': s['vis'], 'sfx': '', 'img': f's{i + 1:02d}.jpg'})
    json.dump(rows, open(OUT + 'rows.json', 'w'), ensure_ascii=False, indent=1)
