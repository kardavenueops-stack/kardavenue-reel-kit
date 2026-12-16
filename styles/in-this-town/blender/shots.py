"""shots.py - the 13 animated "In This Town" shots for Video 30, rendered with Cycles at 24 fps (540x960, upscaled + overlays in post).
python3.11 shots.py NAME DUR [budget_seconds]  -> $ITT_OUT/r_NAME/b_XXXX.jpg (default: current folder; resumable)"""
import sys, os, math, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from bt import *
from PIL import Image, ImageDraw, ImageFont

A = ASSET  # from bt.py: env ITT_ASSETS, default assets/ in the current folder
FONT = FONT_DIR + 'Telegraf-UltraBold.otf'  # from bt.py: env ITT_FONTS, default the repo's Telegraf fonts
FPS = 24


def eio(x): x = min(max(x, 0.), 1.); return .5 - .5 * math.cos(math.pi * x)
def eo3(x): x = min(max(x, 0.), 1.); return 1 - (1 - x) ** 3
def eback(x, s=1.70158): x = min(max(x, 0), 1) - 1; return x * x * ((s + 1) * x + s) + 1
def prog(t, a, b): return min(max((t - a) / (b - a), 0.), 1.) if b > a else float(t >= a)
def lerp(a, b, x): return a + (b - a) * x
def lv(a, b, x): return tuple(lerp(p, q, x) for p, q in zip(a, b))


def kf(t, keys):
    ts = [k[0] for k in keys]; V = [Vector(k[1:]) if not isinstance(k[1], (tuple, list)) else Vector([c for part in k[1:] for c in (part if isinstance(part, (tuple, list)) else [part])]) for k in keys]
    if t <= ts[0]: return V[0]
    if t >= ts[-1]: return V[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t); u = (t - ts[i]) / (ts[i + 1] - ts[i])
    p0 = V[max(i - 1, 0)]; p1 = V[i]; p2 = V[i + 1]; p3 = V[min(i + 2, len(V) - 1)]
    return .5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def campath(t, keys, dof=None):
    """keys: (t, (cx,cy,cz), (tx,ty,tz), lens)"""
    v = kf(t, keys); return camera(tuple(v[0:3]), tuple(v[3:6]), lens=v[6], dof=dof)


def street(n=5, y0=4, step=6.5, seed=0, h=(4.4, 4.0)):
    box((0, 30, .01), (5, 120, .02), mat('road', (70, 74, 92), .6), 0)
    for x in (-3.1, 3.1): box((x, 30, .08), (1.2, 120, .16), mat('curb', (210, 216, 230), .7), .02)
    for i in range(n):
        y = y0 + i * step
        house(-7.2, y, math.pi / 2, wall=i + seed, roof=i + seed, seed=i + seed, floors=2, h=h[0] + (i % 2) * .4)
        house(7.2, y + 3, -math.pi / 2, wall=i + 2 + seed, roof=i + 1 + seed, seed=i + 10 + seed, floors=2, h=h[1] + (i % 2) * .5)


def night(moon_dir=(-.3, 1, .42), strength=.35):
    night_world(strength); sky_dome(moon_dir=moon_dir); lights()


def sign_mat(text, size=90, fg=(255, 226, 160), bg=(30, 26, 40), border=(214, 150, 52), emit=2.):
    p, ar = sign_png(text, fg, bg, size, border)
    return img_mat(p, 'sg_' + text, emit, alpha=False), ar


def letter_png(n):
    p = TEX + f'letter_{n}.png'
    if os.path.exists(p): return p
    im = Image.new('RGB', (820, 1100), (246, 240, 226)); d = ImageDraw.Draw(im)
    for y in range(170, 1000, 64): d.line([(60, y), (760, y)], fill=(200, 210, 230), width=3)
    d.line([(110, 0), (110, 1100)], fill=(220, 140, 140), width=3)
    f = ImageFont.truetype(FONT, 62); lines = ['Dear Santa,', 'tahun ini aku', 'mau...']
    y = 110; k = n
    for ln in lines:
        s = ln[:max(0, k)]; k -= len(ln)
        if s: d.text((130, y), s, font=f, fill=(50, 44, 90))
        y += 128
    for i in range(4):
        if n > 26 + i * 2:
            x0 = 140 + i * 160; d.rounded_rectangle([x0, 600, x0 + 120, 770], 12, outline=(70, 62, 110), width=6)
            d.text((x0 + 42, 640), '?', font=ImageFont.truetype(FONT, 70), fill=(70, 62, 110))
    im.save(p); return p


def token_png():
    p = TEX + 'token.png'
    if os.path.exists(p): return p
    im = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([10, 10, 290, 290], fill=(214, 158, 60)); d.ellipse([38, 38, 262, 262], fill=(250, 220, 132))
    c = (115, 70, 25); d.rectangle([111, 90, 125, 210], fill=c)
    for dx in (-18, 0, 18): d.rectangle([118 + dx - 4, 86, 118 + dx + 4, 128], fill=c)
    d.ellipse([168, 86, 200, 170], fill=c); d.rectangle([177, 150, 191, 212], fill=c)
    im.save(p); return p


# ======================================================================= shots
def S_hook(dur):
    night(); ground(); street()
    shop = empty((5.2, 1, 0)); shop.rotation_euler = (0, 0, -math.pi / 2)
    box((0, 0, 2.2), (5, 3, 4.4), mat('shopwall', (46, 60, 110), .5), .06, parent=shop)
    box((0, -1.52, 1.6), (3.4, .1, 2.2), TRIMM(), .04, parent=shop)
    gl = mat('shopglass', (255, 214, 150), .3, emit=1.2, ecol=(255, 200, 130))
    box((0, -1.56, 1.6), (3.1, .06, 1.95), gl, .01, parent=shop)
    sm, ar = sign_mat('KARTU · CARDS'); plane((0, -1.6, 3.55), 1.0 * ar, 1.0, sm, parent=shop)
    card(A + 'c_back.png', (0, -1.62, 1.6), 1.5, emit=.6, parent=shop)
    box((0, -1.75, .55), (3.4, .4, .16), mat('snowroof', (240, 244, 252), .7), .05, parent=shop)
    point((3.1, 1, 2.0), e=120)
    tree(0, 36, s=1.8); lamp(-2.6, 0); lamp(2.6, 8); lamp(-2.6, 16)
    folks = []
    for i, (x, y, r, sp) in enumerate([(-1.4, 10, math.pi, -1.1), (1.0, 13, 0, -1.2), (-.4, 22, math.pi, -1.0), (1.6, 4, 0, -1.0)]):
        P = person((x, y, 0), r, shirt=[(70, 120, 210), (200, 60, 70), (240, 200, 90), (150, 112, 170)][i], hat=['hair', 'beanie', 'hair', 'santa'][i], hat_col=(200, 60, 70), scarf=None, name=f'f{i}', face='smile')
        gr, _ = gift(0, 0, 0, s=.4, col=[(200, 34, 44), (230, 180, 70), (90, 140, 210), (200, 34, 44)][i], name=f'gf{i}'); gr.parent = P['root']; gr.location = (0, -.62, .62)
        folks.append((P, y, sp, r))
    K = person((0, 0, 0), 0, shirt=(52, 70, 120), hat='beanie', hat_col=(46, 120, 86), scarf=(200, 34, 44), name='kid', face='o')

    def up(t):
        for P, y0, sp, r in folks:
            P['root'].location.y = y0 + sp * t * (1 if r == 0 else -1) * (-1)
            pose(P, t=t + y0, walk=1, arms=(-1.0, -1.0, .05, .05))
        u = eio(prog(t, 0, 2.6)); K['root'].location = (lerp(-.6, 2.3, u), lerp(-3.2, 1.0, u), 0)
        K['root'].rotation_euler = (0, 0, lerp(math.pi, -math.pi / 2 + .25, eio(prog(t, 1.4, 2.6))))
        pose(K, t=t, walk=1 - prog(t, 2.2, 2.7), arms=None if t < 2.4 else (-.2, -.2, .05, .05))
        campath(t, [(0, (0, -14, 3.6), (1.5, 6, 2.2), 30), (1.8, (-.6, -9, 2.5), (2.6, 1.5, 1.8), 30), (dur, (-1.2, -5.5, 1.7), (3.2, 1.2, 1.9), 30)], dof=None)
    return up


def S_letter(dur):
    night_world(.2)
    box((0, 0, -.05), (10, 10, .1), mat('floorw', (150, 100, 70), .5), .02)
    box((0, 2.2, 2.5), (10, .2, 5), mat('wallb', (70, 90, 150), .7), .02)
    box((0, 2.08, 2.3), (2.2, .1, 1.8), TRIMM(), .03); box((0, 2.04, 2.3), (2.0, .06, 1.6), mat('nightwin', (40, 60, 130), .3, emit=1.6, ecol=(70, 100, 200)), .01)
    box((0, 2.0, 2.3), (.08, .04, 1.6), TRIMM(), 0); box((0, 2.0, 2.3), (2.0, .04, .08), TRIMM(), 0)
    box((0, 1.1, .78), (2.6, 1.3, .1), mat('desk', (150, 98, 60), .45), .03)
    for x in (-1.15, 1.15): box((x, 1.1, .38), (.12, 1.1, .76), mat('desk2', (120, 78, 48), .5), .02)
    cyl((.95, 1.2, .95), .07, .26, mat('candle', (246, 240, 226), .5)); flame = sphere((.95, 1.2, 1.12), .05, mat('flame', (255, 200, 90), .3, emit=25, ecol=(255, 170, 70)))
    fl = point((.95, 1.15, 1.3), (255, 180, 100), e=40, r=.05)
    lp = plane((0, 1.0, .84), .62, .83, img_mat(letter_png(0), 'letter', .25, alpha=False), rot=(0, 0, math.pi / 2), name='letter')
    pen = cyl((.2, .95, .9), .02, .26, mat('pen', (214, 150, 52), .3), rot=(0, .7, 0))
    K = person((0, .05, -.25), math.pi, name='kid', face='smile', s=.42)
    point((-1.5, -1.5, 2.5), (255, 214, 170), e=120, r=1.)
    img = bpy.data.images['letter_0.png'] if 'letter_0.png' in bpy.data.images else lp.data.materials[0].node_tree.nodes['Image Texture'].image
    last = [-1]

    def up(t):
        n = int(30 * prog(t, .15, dur - .5)) + (8 if t > dur - .5 else 0)
        if n != last[0]:
            img.filepath = letter_png(n); img.reload(); last[0] = n
        pose(K, arms=(-.6, -1.15 + .1 * math.sin(t * 11), 0, 0), lean=.25, head_pitch=.35)
        pen.location = (.12 + .1 * math.sin(t * 9), .95 + .05 * math.cos(t * 7), .9)
        fl.data.energy = 40 * (.8 + .2 * math.sin(t * 13) * math.sin(t * 7))
        campath(t, [(0, (2.3, .4, 1.9), (-.1, 1.0, .85), 30), (dur, (1.8, .7, 1.7), (-.1, 1.0, .85), 32)], dof=(2.0, 3.5))
    return up


def S_cinema(dur):
    night(moon_dir=(.5, 1, .5)); ground()
    box((0, 6, 3), (10, 3, 6), mat('cinwall', (110, 40, 52), .5), .06); box((0, 6, 6.1), (10.4, 3.4, .25), mat('snowroof', (240, 244, 252), .7), .06)
    box((0, 4.3, 4.4), (7.6, .5, 1.4), mat('marq', (30, 26, 34), .5), .05)
    sm, ar = sign_mat('BIOSKOP · 1999', 110, emit=3.); plane((0, 4.03, 4.4), 1.1 * ar, 1.1, sm)
    bulbs = [mat('bulbA', (255, 214, 130), .3, emit=8, ecol=(255, 200, 110)), mat('bulbB', (255, 214, 130), .31, emit=8, ecol=(255, 200, 110)), mat('bulbC', (255, 214, 130), .32, emit=8, ecol=(255, 200, 110))]
    for i in range(24):
        for z in (5.05, 3.75): sphere((-3.6 + i * 7.2 / 23, 4.02, z), .07, bulbs[i % 3], seg=8)
    box((0, 4.48, 1.3), (2.4, .1, 2.6), mat('cindoor', (255, 200, 120), .4, emit=2.5, ecol=(255, 190, 110)), .03)
    for x in (-3.4, 3.4):
        box((x, 4.46, 1.9), (1.5, .1, 2.2), mat('postf', (230, 190, 90), .3), .04)
        sm2, ar2 = sign_mat('★', 140, fg=(255, 210, 110), bg=(40, 30, 60), border=None, emit=1.5); plane((x, 4.4, 1.9), 1.25, 1.9, sm2)
    lamp(-5.5, 1.5); lamp(5.5, 1.5); tree(-8, 9, s=1.4); tree(8, 9, s=1.2)
    Q = []
    for i, x in enumerate([-2.2, -1.4, -.6, .2, 1.0]):
        P = person((x, 2.6 + (i % 2) * .3, 0), math.pi, shirt=[(70, 120, 210), (200, 60, 70), (240, 200, 90), (110, 170, 120), (150, 112, 170)][i], hat=['hair', 'beanie', 'hair', 'santa', 'beanie'][i], hat_col=(200, 60, 70), scarf=None, name=f'q{i}'); Q.append(P)
    K = person((0, 0, 0), 0, shirt=(52, 70, 120), name='kid', face='smile')
    bk = empty((0, 0, 0), parent=K['hips'], name='bk'); bk.location = (0, -.62, .55)
    box((0, 0, 0), (.5, .06, .66), mat('bkc', (60, 40, 120), .4), .02, parent=bk)
    sm3, ar3 = sign_mat('1999', 70, fg=(255, 214, 100), bg=(60, 40, 120), border=None, emit=.4); plane((0, -.035, .1), .42, .42 / ar3, sm3, parent=bk)

    def up(t):
        k = int(t * 8) % 3
        for j, m in enumerate(bulbs): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 12 if j == k else 2
        for i, P in enumerate(Q): pose(P, bob=.03 * math.sin(t * 3 + i), head_yaw=.2 * math.sin(t * 1.3 + i))
        u = eio(prog(t, 0, 3.0)); K['root'].location = (lerp(1.6, .5, u), lerp(2.0, .2, u), 0)
        K['root'].rotation_euler = (0, 0, lerp(math.pi, .3, eio(prog(t, .2, 1.6))))
        pose(K, t=t, walk=1 - prog(t, 2.6, 3.2), arms=(-1.15, -1.15, .1, .1))
        campath(t, [(0, (-2.5, -12, 5.2), (0, 4, 3.4), 30), (2.2, (-1, -8, 3.2), (0, 3, 2.2), 30), (dur, (1.3, -5.6, 2.2), (.4, .5, 1.5), 32)])
    return up


def booklet_shot(cardp, tokens=False, cover_text='MOVIE · 1999', cover_col=(70, 44, 130)):
    """A real booklet held in two hands, tilted toward the viewer: the cover swings open on the spine,
    two pages turn after it, and the card sits on the revealed right page."""
    def S(dur):
        night_world(.15)
        box((0, 2.5, -1.2), (8, .2, 6), mat('roomw', (120, 70, 60), .8), .02)                     # blurred warm room behind
        box((0, 0, -1.35), (8, 8, .1), mat('tablew', (110, 74, 52), .6), .02)
        point((1.2, -1.5, 1.6), (255, 220, 170), e=90, r=.6); point((-1.2, -.6, 1.0), (150, 170, 255), e=30, r=.6)
        point((0, 1.6, .2), (255, 190, 120), e=40, r=1.)
        root = empty((0, 0, 0), name='book'); root.rotation_euler = (math.radians(52), 0, math.radians(-4))
        W_, H_, T_ = .74, 1.0, .05
        pg = mat('page', (246, 240, 226), .7); cm = mat(f'cov{cover_col}', cover_col, .45)
        box((W_ / 2, 0, -T_ / 2 - .008), (W_ + .02, H_ + .02, .014), cm, .006, parent=root)            # back cover (right)
        box((W_ / 2, 0, -T_ / 2 + .02), (W_ - .01, H_ - .02, T_ - .01), pg, .004, parent=root)         # right page block
        card(cardp, (W_ / 2, .02, .0165), .80, rot=(0, 0, 0), emit=.25, parent=root)
        box((0, 0, -.01), (.03, H_ + .02, T_ + .02), cm, .01, parent=root)                              # spine
        # turning leaves: hinge empties at the spine
        leaves = []
        lt = mat('pline', (190, 196, 212), .7)
        def leaf(kind, z):
            h = empty((0, 0, z), parent=root)
            if kind == 'cover':
                box((W_ / 2, 0, 0), (W_ + .02, H_ + .02, .014), cm, .006, parent=h)
                p, ar = sign_png(cover_text, fg=(255, 220, 120), bg=cover_col, size=80, border=(214, 150, 52))
                plane((W_ / 2, 0, .0075), W_ * .8, W_ * .8 / ar, img_mat(p, 'covtxt' + cover_text, .3, alpha=False), rot=(0, 0, 0), parent=h)
                box((W_ / 2, -.22, .009), (W_ * .5, W_ * .5, .004), mat('covgold', (214, 160, 60), .3), .02, parent=h)
            else:
                box((W_ / 2, 0, 0), (W_ - .02, H_ - .03, .006), pg, .002, parent=h)
                for i in range(9): box((W_ / 2, .36 - i * .09, .0035), (W_ * .7, .022, .001), lt, 0, parent=h)
            leaves.append(h); return h
        leaf('page', .016); leaf('page', .022); leaf('cover', .03)
        if tokens:
            tm = img_mat(token_png(), 'token', .25)
            # tokens land on the left page as it opens (they sit on the last turned leaf's back)
            tk = [plane((W_ * .5 + dx, dy, -.009), .26, .26, tm, rot=(math.pi, 0, 0), parent=leaves[2]) for dx, dy in ((-.12, .2), (.12, -.15))]
        for sx in (-1, 1):                                                                              # hands holding the edges
            hd = empty((sx * (W_ + .06) if sx > 0 else -.06, -.3, -.02), parent=root)
            box((0, 0, 0), (.16, .3, .12), mat(f'skin{SKIN}', SKIN, .45), .05, parent=hd)
            box((sx * -.03, .02, .07), (.1, .24, .05), mat(f'skin{SKIN}', SKIN, .45), .025, parent=hd)  # thumb on top
        hand_l = root.children[-2]

        def up(t):
            sched = [(.62, 1.15), (.42, .95), (.12, .70)]       # page, page, cover (cover first)
            for h, (a, b) in zip(leaves, sched):
                u = eio(prog(t, a, b)); h.rotation_euler = (0, -math.pi * u * .985, 0)
                h.location.z = (.016 if h is not leaves[2] else .03) + .07 * math.sin(math.pi * u)
            # the left hand follows the opening cover to the left side
            hand_l.location.x = lerp(-.06, -W_ - .06, eio(prog(t, .12, .7)))
            root.location.z = .01 * math.sin(t * 2.2); root.rotation_euler.z = math.radians(-4 + 1.5 * math.sin(t * 1.4))
            campath(t, [(0, (.37, -2.6, 2.15), (.37, 0, -.05), 34), (.75, (.05, -3.0, 2.5), (.02, 0, -.05), 30), (dur, (.37, -2.2, 1.8), (.37, 0, -.02), 36)], dof=(2.8, 5))
        return up
    return S


def feast_room(cardp=None):
    night_world(.25)
    box((0, 0, -.05), (14, 14, .1), mat('floorw', (150, 100, 70), .5), .02)
    box((0, 4, 2.5), (14, .2, 5), mat('wallp', (196, 70, 64), .7), .02)
    for x in (-2.5, 2.5):
        box((x, 3.88, 2.6), (1.8, .1, 1.8), TRIMM(), .03); box((x, 3.84, 2.6), (1.6, .06, 1.6), mat('nightwin', (40, 60, 130), .3, emit=1.5, ecol=(60, 90, 190)), .01)
    tree(4.2, 2.6, s=.85)
    box((0, 0, .8), (4.6, 1.8, .14), mat('cloth', (245, 244, 238), .6), .04); box((0, 0, .82), (4.7, .6, .12), mat('runner', (200, 34, 44), .6), .03)
    for x in (-2, 2):
        for y in (-.7, .7): box((x, y, .38), (.16, .16, .76), mat('wood', (120, 80, 52), .5), .03)
    box((-1.1, .1, 1.05), (.9, .6, .36), mat('roast', (190, 110, 50), .45), .18); box((1.0, .2, 1.0), (.7, .5, .28), mat('pie', (220, 170, 80), .5), .12)
    for x in (-1.6, -.5, .6, 1.6): cyl((x, -.55, .9), .22, .04, mat('plate', (250, 250, 250), .3))
    people = []
    for i, (x, c, h) in enumerate([(-1.6, (70, 120, 210), 'hair'), (-.5, (240, 200, 90), 'beanie'), (.6, (110, 170, 120), 'hair'), (1.6, (200, 60, 70), 'santa')]):
        P = person((x, 1.25, -.35), 0, shirt=c, hat=h, hat_col=(200, 60, 70), scarf=None, name=f'f{i}', face='o', hair_col=[(90, 56, 36), (40, 30, 26)][i % 2], s=.42)
        dr = box((0, 0, 0), (.1, .1, .32), mat('drum', (180, 110, 60), .5), .04); dr.parent = P['arm-1']; dr.location = (0, -.1, -.85)
        people.append(P)
    point((0, 0, 3.6), (255, 214, 160), e=380, r=.6); point((-1, -3, 2.6), (255, 200, 150), e=150, r=1)
    return people


def S_feast(dur, pop_at=2.3):
    people = feast_room()
    g, lid = gift(.05, -.1, .88, s=.5)
    cd = card(A + 'c_snor_ka.png', (.05, -.25, 1.2), .95, emit=.3, name='snor'); cd.scale = (.01, .01, .01)

    def up(t):
        for i, P in enumerate(people):
            e = max(0, math.sin(t * 9 + i * 1.3)); pose(P, arms=(-1.7 - .6 * e, -.4, 0, 0), head_pitch=-.1 * e)
        lo = eo3(prog(t, pop_at, pop_at + .35)); lid.location = (.75 * lo, 0, .42 + 1.3 * lo - .9 * lo * lo); lid.rotation_euler = (.6 * lo, .8 * lo, .5 * lo)
        sp = prog(t, pop_at, pop_at + .55); k = max(.01, eback(min(1, sp * 1.15)))
        cd.scale = (k, k, k); cd.location = (.05, -.25, .95 + .9 * eback(sp) + .03 * math.sin(t * 5))
        cd.rotation_euler = (math.pi / 2, 0, .12 * math.sin(t * 2))
        campath(t, [(0, (-1.6, -7.4, 2.8), (0, .3, 1.2), 32), (pop_at, (-.4, -6.6, 2.3), (0, .2, 1.4), 34), (dur, (.3, -5.2, 2.0), (.05, 0, 1.7), 36)], dof=(5.6, 4))
    return up


def S_tokens(dur):
    people = feast_room()
    tm = img_mat(token_png(), 'token', .3)
    coins = []
    import random as R; rnd = R.Random(4)
    for j in range(16):
        c = cyl((0, 0, 0), .16, .04, mat('coin', (214, 158, 60), .3), verts=20)
        top = plane((0, 0, .021), .3, .3, tm, rot=(0, 0, 0), parent=c)
        coins.append((c, rnd.uniform(-2.1, 2.1), rnd.uniform(-.7, .6), rnd.uniform(-.6, 1.0), rnd.uniform(2.6, 3.6), rnd.uniform(3, 7)))

    def up(t):
        for i, P in enumerate(people): pose(P, arms=(-2.7, -2.6 + .2 * math.sin(t * 9 + i), .3, .3), head_pitch=-.3, bob=.05 * abs(math.sin(t * 8 + i)))
        for c, x, y, t0, sp, w in coins:
            z = max(.93, 4.6 - (t - t0) * sp); c.location = (x, y, z); c.rotation_euler = ((t - t0) * w, (t - t0) * w * .6, 0) if z > .93 else (0, 0, 0)
        campath(t, [(0, (0, -6.0, 2.2), (0, .3, 1.6), 30), (dur, (.4, -5.2, 2.0), (0, .3, 1.8), 30)])
    return up


def S_shop(dur):
    night(moon_dir=(-.6, 1, .5)); ground()
    box((0, 3, 2.4), (8, 2.4, 4.8), mat('shopw2', (220, 214, 196), .55), .06); box((0, 3, 4.95), (8.4, 2.8, .3), mat('snowroof', (240, 244, 252), .7), .06)
    sm, ar = sign_mat('TOKO MAINAN', 100); plane((0, 1.74, 4.3), .9 * ar, .9, sm)
    box((-1.8, 1.8, 1.7), (3.4, .1, 2.4), TRIMM(), .04); box((-1.8, 1.76, 1.7), (3.2, .06, 2.2), mat('shopglass2', (255, 214, 150), .3, emit=1.0, ecol=(255, 200, 130)), .01)
    km, kar = sign_mat('KONSOL BARU', 40, fg=(250, 250, 250), bg=(200, 34, 44), border=None, emit=.3)
    for i in range(6):
        x = -3.0 + (i % 3) * .95; z = .95 + (i // 3) * .7
        box((x + .35, 2.1, z), (.8, .5, .6), mat('cbox', (236, 236, 240), .4), .03); plane((x + .35, 1.84, z + .05), .7, .7 / kar, km)
    dm, dar = sign_mat('DESEMBER 1997', 70, fg=(30, 26, 40), bg=(250, 246, 236), border=(200, 34, 44), emit=.4); plane((1.9, 1.74, 2.7), 1.0 * dar * .45, 1.0 * .45, dm)
    box((1.9, 1.76, 1.0), (1.2, .1, 2.0), mat('door2', (170, 40, 46), .45), .04)
    lamp(-5, .2); tree(5.4, 2.4, s=1.1); house(-10, 6, 0, wall=3, seed=40, floors=2, h=4.4); house(10, 6, 0, wall=1, seed=41, floors=2, h=4.0)
    walkers = []
    for i, (x, d_) in enumerate([(-6, 1), (6, -1)]):
        P = person((x, -1.2 + i * .6, 0), -d_ * math.pi / 2, shirt=[(110, 170, 120), (150, 112, 170)][i], hat=['beanie', 'hair'][i], hat_col=(200, 60, 70), scarf=None, name=f'w{i}'); walkers.append((P, x, d_))
    K = person((0, 0, 0), 0, shirt=(52, 70, 120), name='kid', face='happy')
    bx = box((0, 0, 0), (.9, .6, .6), mat('cbox', (236, 236, 240), .4), .03); bx.parent = K['hips']; bx.location = (0, -.75, .55)
    pl = plane((0, -.31, .05), .7, .7 / kar, km, parent=bx)

    def up(t):
        for P, x, d_ in walkers: P['root'].location.x = x + d_ * 1.2 * t; pose(P, t=t + x, walk=1)
        u = eio(prog(t, .2, 2.8)); K['root'].location = (lerp(1.9, .6, u), lerp(1.6, -1.0, u), 0)
        K['root'].rotation_euler = (0, 0, lerp(math.pi, .25, eio(prog(t, .1, 1.2))))
        pose(K, t=t, walk=1 - prog(t, 2.5, 3.0), arms=(-1.25, -1.25, .15, .15))
        campath(t, [(0, (3.8, -10, 2.8), (.3, 2, 2.0), 30), (dur, (2.2, -7.4, 2.4), (.4, .8, 1.9), 26)])
    return up


def S_roof(dur, name_at=2.87):
    night(moon_dir=(0, 1, .32)); ground()
    for i, (x, y, h) in enumerate([(-6, 4, 4.6), (0, 6, 5.2), (6, 4, 4.4), (-11, 12, 6), (10, 13, 6.4), (3, 18, 7)]):
        house(x, y, 0, wall=i, roof=i, seed=i, floors=2, h=h, w=5, d=4.4)
    fans = []
    for i, (x, y, z) in enumerate([(-1.9, 5.9, 6.85), (-1.15, 6.1, 6.9), (-.4, 5.8, 6.9), (.4, 6.1, 6.9), (1.15, 5.8, 6.9), (1.9, 6.0, 6.85)]):
        P = person((x, y, z), math.pi + (.25 if x < 0 else -.25), shirt=[(70, 120, 210), (200, 60, 70), (240, 200, 90), (110, 170, 120), (150, 112, 170), (230, 130, 60)][i], hat=['hair', 'beanie', 'hair', 'santa', 'beanie', 'hair'][i], hat_col=(200, 60, 70), scarf=None, name=f'f{i}', face='happy', s=.42)
        P['base'] = P['root'].rotation_euler.z; fans.append(P)
    K = person((-2.2, -1.5, 0), math.pi, name='kid', face='o'); lamp(-3, -1); lamp(3, -1)

    def up(t):
        e = prog(t, name_at, name_at + .3)
        for i, P in enumerate(fans):
            P['root'].rotation_euler.z = P['base'] - math.pi * eio(prog(t, name_at - .1, name_at + .35))
            pose(P, arms=(lerp(-.3, -2.8, e), lerp(-.3, -2.7, e), .3 * e, .3 * e), head_pitch=-.3 * (1 - e), bob=.12 * e * abs(math.sin(t * 9 + i)))
        pose(K, head_pitch=-.3, arms=(-.2, lerp(-.2, -2.6, e), 0, .2 * e))
        campath(t, [(0, (-.6, -9.5, 2.4), (0, 5, 5.8), 22), (dur, (.4, -8.0, 3.0), (0, 5, 6.4), 22)])
    return up


def S_fans(dur, swap_at=1.78):
    night(moon_dir=(.5, 1, .55)); ground()
    house(-6, 6, 0, wall=4, seed=50, floors=2, h=4.4); house(6, 6.5, 0, wall=1, seed=51, floors=2, h=4.8)
    for x in (-1.8, 1.8): cyl((x, 3, 1.6), .1, 3.2, mat('iron', (40, 42, 50), .4))
    box((0, 3.05, 3.9), (5, .2, 2.3), mat('bboard', (32, 30, 40), .5), .05)
    um, uar = sign_mat('UMBREON VMAX', 110, fg=(235, 235, 240), bg=(50, 50, 64), border=None, emit=1.2); plane((0, 2.93, 3.9), 4.6, 4.6 / uar, um)
    mm, mar = sign_mat('MOONBREON!', 110, fg=(255, 222, 140), bg=(26, 22, 40), border=(214, 150, 52), emit=2.5)
    ban = plane((0, 2.85, 6.6), 4.8, 4.8 / mar, mm, name='banner')
    lamp(-3.2, 1.2); lamp(3.2, 1.2); tree(-9, 10, s=1.4)
    crowd = []
    for i, (x, y) in enumerate([(-1.8, .6), (-.6, 1.1), (.7, 1.0), (1.9, .5), (-2.8, -.4), (2.7, -.3), (-1.2, -.6), (1.3, -.7)]):
        P = person((x, y, 0), math.pi, shirt=[(70, 120, 210), (200, 60, 70), (240, 200, 90), (110, 170, 120), (150, 112, 170), (230, 130, 60)][i % 6], hat=['hair', 'beanie', 'santa', 'hair'][i % 4], hat_col=(200, 60, 70), scarf=None, name=f'c{i}')
        crowd.append(P)
    K = person((0, -2.0, 0), math.pi, name='kid', face='happy')

    def up(t):
        sw = eo3(prog(t, swap_at, swap_at + .35)); ban.location = (0, 2.85, lerp(6.8, 3.9, sw))
        ch = prog(t, swap_at + .3, swap_at + .6)
        for i, P in enumerate(crowd): pose(P, arms=(lerp(-.2, -2.8, ch), lerp(-.2, -2.7, ch), .3 * ch, .3 * ch), bob=.14 * ch * abs(math.sin(t * 9 + i)))
        pose(K, arms=(lerp(-.2, -2.8, ch), -.3, .3 * ch, 0), bob=.1 * ch * abs(math.sin(t * 9)))
        campath(t, [(0, (-1.5, -12.5, 2.8), (0, 3, 3.2), 30), (swap_at, (-.6, -11.5, 2.7), (0, 3, 3.3), 30), (dur, (.8, -10.2, 2.6), (0, 3, 3.4), 30)])
    return up


def S_home(dur, pop_at=1.73):
    night_world(.2)
    box((0, 0, -.05), (12, 12, .1), mat('floorh', (170, 120, 80), .5), .02)
    box((0, 3.5, 2.5), (12, .2, 5), mat('wallh', (226, 206, 170), .7), .02)
    box((-2.6, 3.38, 2.5), (1.8, .1, 1.8), TRIMM(), .03); box((-2.6, 3.34, 2.5), (1.6, .06, 1.6), mat('nightwin', (40, 60, 130), .3, emit=1.5, ecol=(60, 90, 190)), .01)
    tree(1.9, 2.2, s=.9); box((-2.6, 2.6, .5), (2.4, .9, 1.0), mat('sofa', (160, 50, 56), .6), .15)
    for i, (x, y) in enumerate([(-3.1, 1.9), (-2.1, 1.9)]):
        P = person((x, y, 0), .2, shirt=[(110, 170, 120), (240, 200, 90)][i], hat=['hair', 'hair'][i], scarf=None, name=f'h{i}', face='happy', s=.42); pose(P)
    K = person((-1.4, .7, 0), .9, name='kid', face='happy', s=.42)
    bm = img_mat(batik_png(), 'batikgift', 0, .6, alpha=False)
    gr = empty((.2, .3, 0)); gb = box((0, 0, .3), (.6, .6, .6), bm, .02, parent=gr); rib = box((0, 0, .31), (.62, .12, .62), mat('gift(240, 190, 80)', (240, 190, 80), .25), .01, parent=gr)
    flaps = []
    for k in range(4):
        f = empty((0, 0, 0), parent=gr); f.rotation_euler = (0, 0, k * math.pi / 2)
        pv = empty((0, -.3, 0), parent=f); box((0, -.0, .3), (.6, .02, .6), bm, .005, parent=pv); flaps.append(pv)
    cd = card(A + 'c_b154.png', (.2, .3, .5), .85, emit=.3, name='batikcard'); cd.scale = (.01, .01, .01)
    point((0, 0, 3.5), (255, 214, 160), e=300, r=.6); point((1, -3, 2), (255, 200, 160), e=120, r=1)

    def up(t):
        op = eo3(prog(t, pop_at, pop_at + .45))
        gb.scale = (1, 1, max(.02, 1 - op)); gb.location.z = .3 * max(.02, 1 - op); rib.scale = gb.scale; rib.location.z = gb.location.z
        for pv in flaps: pv.rotation_euler = (-1.5 * op, 0, 0)
        sp = prog(t, pop_at + .1, pop_at + .6); k = max(.01, eback(min(1, sp * 1.2)))
        cd.scale = (k, k, k); cd.location = (.2, .3, .35 + .55 * eback(sp) + .02 * math.sin(t * 5)); cd.rotation_euler = (math.pi / 2, 0, .1 * math.sin(t * 2))
        pose(K, arms=(-1.3, -1.3, .1, .1), lean=.12, head_pitch=.15)
        campath(t, [(0, (1.8, -3.2, 1.9), (0, .6, .8), 30), (pop_at, (1.0, -2.6, 1.6), (.1, .4, .8), 32), (dur, (.6, -2.0, 1.4), (.2, .3, .95), 36)], dof=(2.4, 3.5))
    return up


def S_cheer(dur):
    night(moon_dir=(-.4, 1, .5)); ground()
    tree(0, 5, s=2.0); house(-8, 8, math.pi / 2 * 0, wall=2, seed=60, floors=2, h=4.6); house(8, 8, 0, wall=5, seed=61, floors=2, h=4.2); house(0, 14, 0, wall=0, seed=62, floors=2, h=5)
    lamp(-4, 2); lamp(4, 2)
    sh = batik_png(); C = []
    for i, (x, y) in enumerate([(-2.6, 2.2), (-1.4, 1.6), (0, 1.4), (1.4, 1.6), (2.6, 2.2), (-3.4, 3.6), (3.4, 3.6), (-.7, .2), (.8, .3)]):
        P = person((x, y, 0), math.pi * 0 + (.3 if x < 0 else -.3) * (1 if abs(x) > .5 else 0), shirt_img=sh, shirt=(120, 70, 40), hat=['hair', 'beanie', 'santa'][i % 3], hat_col=(200, 60, 70), scarf=None, name=f'b{i}', face='happy')
        C.append(P)
    K = person((0, -1.2, 0), 0, name='kid', face='happy', shirt_img=sh)

    def up(t):
        for i, P in enumerate(C + [K]):
            j = abs(math.sin(t * 8 + i * 1.1)); pose(P, arms=(-2.8, -2.6 + .3 * j, .35, .35), bob=.22 * j)
        campath(t, [(0, (0, -11.5, 2.6), (0, 3, 3.0), 28), (dur, (.4, -10.2, 2.4), (0, 3, 3.2), 28)])
    return up


def S_tree4(dur):
    night(moon_dir=(.5, 1, .5)); ground()
    tree(0, 2.6, s=1.6); house(-7, 7, 0, wall=3, seed=70, floors=2, h=4.4); house(7, 7, 0, wall=2, seed=71, floors=2, h=4.8); lamp(-3.5, 0); lamp(3.5, 0)
    cards = ['c_mew_ka.png', 'c_snor_ka.png', 'c_moon_jp.png', 'c_b154.png']
    G = []
    for i, x in enumerate([-1.65, -.55, .55, 1.65]):
        g, lid = gift(x, .6 + (.3 if i in (0, 3) else 0), 0, s=.7, col=[(200, 34, 44), (230, 180, 70), (90, 140, 210), (200, 34, 44)][i], name=f'g{i}')
        cd = card(A + cards[i], (x, .6, .9), .78, emit=.3, name=f'cd{i}'); cd.scale = (.01, .01, .01); G.append((lid, cd, x, .6 + (.3 if i in (0, 3) else 0)))
    K = person((2.6, -.6, 0), math.pi, name='kid', face='happy')

    def up(t):
        for i, (lid, cd, x, y) in enumerate(G):
            a = prog(t, .25 + i * .25, .7 + i * .25); lo = eo3(a)
            lid.location = (.4 * lo * (1 if x > 0 else -1), 0, .59 + .9 * lo); lid.rotation_euler = (.5 * lo, .7 * lo * (1 if x > 0 else -1), 0)
            k = max(.01, eback(a)); cd.scale = (k, k, k); cd.location = (x, y - .05, .7 + .55 * eback(a) + .02 * math.sin(t * 3 + i)); cd.rotation_euler = (math.pi / 2, 0, .1 * math.sin(t * 2 + i))
        turn = eio(prog(t, 1.6, 2.2)); K['root'].rotation_euler = (0, 0, lerp(math.pi, -.25, turn)); pose(K, arms=(-.2, lerp(-.2, -1.2, turn), 0, .3 * turn))
        campath(t, [(0, (0, -11, 2.8), (0, 1, 1.8), 30), (dur, (.3, -7.6, 2.0), (.2, .8, 1.4), 30)])
    return up


SHOTS = dict(hook=S_hook, letter=S_letter, cinema=S_cinema, bmew=booklet_shot(A + 'c_mew_ka.png', cover_text='MOVIE · 1999', cover_col=(70, 44, 130)), feast=S_feast, shop=S_shop,
             bsnor=booklet_shot(A + 'c_snor_ka.png', tokens=True, cover_text='BONUS · 1997', cover_col=(180, 36, 46)), tokens=S_tokens, roof=S_roof, fans=S_fans, home=S_home, cheer=S_cheer, tree4=S_tree4)

if __name__ == '__main__':
    name, dur = sys.argv[1], float(sys.argv[2]); budget = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
    kw = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    still = os.environ.get('STILL')
    T0 = time.time()
    reset((540, 960), spp=int(os.environ.get('SPP', '3')))
    up = SHOTS[name](dur, **kw)
    for m in bpy.data.materials:
        try:
            if m.node_tree and 'Principled BSDF' in m.node_tree.nodes and m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value > 0 and m.name not in ('moon',):
                m.cycles.emission_sampling = 'NONE'
        except Exception: pass
    if name not in ('bmew', 'bsnor', 'home', 'letter'): bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = 432, 768
    od = os.environ.get('ITT_OUT', '.') + f'/r_{name}'; os.makedirs(od, exist_ok=True)
    frames = [float(x) for x in still.split(',')] if still else [i / FPS for i in range(int(math.ceil((dur + .4) * FPS)) + 1)]
    for k, t in enumerate(frames):
        p = f'{od}/b_{int(round(t * FPS)):04d}.jpg' if not still else f'{od}/still_{k}.jpg'
        if os.path.exists(p) and not still: continue
        if time.time() - T0 > budget: print('BUDGET STOP'); break
        up(t); render(p)
    print('DONE', name, round(time.time() - T0, 1))
