"""bt2.py - v2 look for the Video 30 toy town: brighter 'storybook night' lighting, Roblox-like R6 figures with
expressive faces + printed shirts, foot-planted walking (speed derived from the stride), denser set dressing.
Builds on bt.py (imports everything from it)."""
from bt import *
from bt import _M
import bpy, math, os, random
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = FONT_DIR  # from bt.py (env ITT_FONTS; default: the repo's Telegraf fonts)


def _font(sz):
    for f in sorted(os.listdir(FONT)):
        if f.lower().endswith(('.ttf', '.otf')) and ('black' in f.lower() or 'bold' in f.lower() or 'ultra' in f.lower()):
            return ImageFont.truetype(FONT + f, sz)
    return ImageFont.load_default()


# ------------------------------------------------------------------ look
def look(exposure=-.1):
    sc = bpy.context.scene
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    except Exception: sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = exposure


def night2(moon_dir=(-.3, 1, .42), world=.9, moon_e=3.2, fill=1.6):
    """storybook night: bright blue ambient, strong cool moon key, soft warm bounce from below/front"""
    night_world(world, top=(30, 52, 120), hor=(96, 120, 190)); sky_dome(moon_dir=moon_dir)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(52), 0, math.radians(28))); s = bpy.context.object.data
    s.energy = moon_e; s.angle = math.radians(6); s.color = srgb((185, 205, 255))
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(-58), 0, math.radians(195))); f = bpy.context.object.data
    f.energy = fill * .5; f.color = srgb((150, 165, 235)); f.angle = math.radians(60)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(100), 0, math.radians(10))); b = bpy.context.object.data   # warm bounce (street lights)
    b.energy = fill * .35; b.color = srgb((255, 190, 140)); b.angle = math.radians(80)
    look()


def room2(world=.5):
    night_world(world, top=(40, 50, 90), hor=(70, 80, 120)); look(.35)


def cam_light(cam_loc, target, e=70, col=(255, 236, 214), size=2.5):
    """soft key that rides with the camera (keeps faces readable, like the reference)"""
    d = Vector(target) - Vector(cam_loc); p = Vector(cam_loc) + d * .25 + Vector((-.8, 0, 1.2))
    bpy.ops.object.light_add(type='AREA', location=p); L = bpy.context.object; L.data.energy = e; L.data.size = size; L.data.color = srgb(col)
    L.rotation_euler = (Vector(target) - p).to_track_quat('-Z', 'Y').to_euler(); return L


def aim(L, cam_loc, target):
    d = Vector(target) - Vector(cam_loc); p = Vector(cam_loc) + d * .25 + Vector((-.8, 0, 1.2)); L.location = p
    L.rotation_euler = (Vector(target) - p).to_track_quat('-Z', 'Y').to_euler()


# ------------------------------------------------------------------ faces
FACES = ('smile', 'grin', 'wow', 'think', 'yum', 'shout', 'hope', 'happy2', 'cheeky')


def face2(kind='smile'):
    p = f'{TEX}f2_{kind}.png'
    if os.path.exists(p): return p
    S = 512; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink = (28, 24, 26, 255); wh = (255, 255, 255, 255)
    ey = 214
    def eye(x, h=84, w=56, look=(0, 0), shine=True):
        d.ellipse([x - w / 2, ey - h / 2, x + w / 2, ey + h / 2], fill=ink)
        if shine: d.ellipse([x - w / 2 + 10 + look[0], ey - h / 2 + 12 + look[1], x - w / 2 + 30 + look[0], ey - h / 2 + 34 + look[1]], fill=wh)
    def brow(x, ang=0, y=ey - 70, L=70):
        dx, dy = L / 2 * math.cos(ang), L / 2 * math.sin(ang); d.line([x - dx, y - dy, x + dx, y + dy], fill=ink, width=16)
    def blush():
        for x in (128, 384): d.ellipse([x - 40, 300, x + 40, 336], fill=(255, 120, 130, 110))
    L, R_ = 182, 330
    if kind == 'smile':
        eye(L); eye(R_); d.arc([186, 250, 326, 370], 15, 165, fill=ink, width=18)
    elif kind == 'grin':
        eye(L, 70); eye(R_, 70); d.chord([170, 262, 342, 400], 0, 180, fill=ink); d.chord([196, 270, 316, 316], 0, 180, fill=wh); blush()
    elif kind == 'wow':
        eye(L, 100, 66); eye(R_, 100, 66); brow(L, -.2, ey - 82); brow(R_, .2, ey - 82); d.ellipse([224, 300, 288, 384], fill=ink)
    elif kind == 'think':
        eye(L, 76, look=(14, 0)); eye(R_, 76, look=(14, 0)); brow(L, .1, ey - 66); brow(R_, -.35, ey - 80); d.line([226, 332, 300, 322], fill=ink, width=16)
    elif kind == 'yum':
        for x in (L, R_): d.arc([x - 34, ey - 24, x + 34, ey + 30], 200, 340, fill=ink, width=16)
        d.chord([196, 280, 316, 370], 0, 180, fill=ink); d.ellipse([240, 316, 290, 366], fill=(230, 90, 110, 255)); blush()
    elif kind == 'shout':
        eye(L, 80); eye(R_, 80); brow(L, -.25, ey - 78); brow(R_, .25, ey - 78); d.chord([180, 266, 332, 420], 0, 180, fill=ink); d.ellipse([220, 360, 292, 410], fill=(230, 90, 110, 255))
    elif kind == 'hope':
        eye(L, 92, 62, look=(4, -6)); eye(R_, 92, 62, look=(4, -6)); brow(L, .3, ey - 78); brow(R_, -.3, ey - 78); d.arc([214, 300, 298, 352], 20, 160, fill=ink, width=14); blush()
    elif kind == 'happy2':
        for x in (L, R_): d.arc([x - 36, ey - 26, x + 36, ey + 30], 200, 340, fill=ink, width=18)
        d.chord([176, 260, 336, 396], 0, 180, fill=ink); d.ellipse([226, 336, 286, 392], fill=(230, 90, 110, 255)); blush()
    elif kind == 'cheeky':
        eye(L, 70); d.arc([R_ - 34, ey - 20, R_ + 34, ey + 30], 200, 340, fill=ink, width=16); d.arc([200, 260, 330, 360], 10, 150, fill=ink, width=18)
    im = im.crop((56, 36, 456, 436)).resize((512, 512), Image.LANCZOS)
    im = im.filter(ImageFilter.GaussianBlur(1.0)); im.save(p); return p


def shirt_png(text, col, fg=(255, 255, 255)):
    p = f'{TEX}shirt_{text}_{col}.png'
    if os.path.exists(p): return p
    im = Image.new('RGB', (512, 512), col); d = ImageDraw.Draw(im); f = _font(150 if len(text) <= 3 else 92)
    w = d.textlength(text, font=f); d.text(((512 - w) / 2, 150), text, font=f, fill=fg, stroke_width=6, stroke_fill=tuple(max(0, c - 70) for c in col))
    im.save(p); return p


# ------------------------------------------------------------------ R6 figure
HAIRS = [(70, 44, 30), (40, 30, 26), (150, 96, 50), (230, 190, 110), (120, 60, 40)]
SKINS = [(255, 214, 160), (236, 186, 140), (198, 140, 96), (150, 100, 70)]


def r6(loc=(0, 0, 0), rot=0., shirt=(60, 110, 200), pants=(40, 50, 80), skin=(255, 214, 160), hat='beanie', hat_col=(200, 40, 50),
       face='smile', hair_col=(70, 44, 30), logo=None, scarf=None, name='p', s=.5, shirt_img=None, faces=()):
    """Roblox-like R6: 2x2x1 torso, 1x2x1 limbs, round-cornered cylinder-ish head with a big face decal.
    faces: extra expressions on hidden planes; switch with set_face(P, kind)."""
    root = empty(loc, name=name); root.rotation_euler = (0, 0, rot)
    sm = mat(f'shirt{shirt}', shirt, .55); pm = mat(f'pants{pants}', pants, .6); km = mat(f'skin{skin}', skin, .42)
    P = {'s': s, 'root': root}
    hips = empty((0, 0, 2 * s), parent=root, name=name + '_hips'); P['hips'] = hips
    box((0, 0, 1 * s), (2 * s, 1 * s, 2 * s), sm, .1 * s, parent=hips)
    if (logo or shirt_img) and hat is not None:
        plane((0, -.505 * s, 1.05 * s), 1.9 * s, 1.9 * s, img_mat(shirt_img or shirt_png(logo, shirt), 'logo' + str(logo) + str(shirt), 0, .6, alpha=False), parent=hips)
    box((0, 0, .06 * s), (2.02 * s, 1.02 * s, .14 * s), mat('belt', tuple(max(0, c - 40) for c in pants), .6), .04 * s, parent=hips)
    for side in (-1, 1):
        leg = empty((side * .5 * s, 0, 0), parent=hips, name=f'{name}_leg{side}')
        box((0, 0, -1 * s), (.98 * s, .98 * s, 2 * s), pm, .1 * s, parent=leg)
        box((0, -.06 * s, -1.9 * s), (1.0 * s, 1.12 * s, .22 * s), mat('shoe', (40, 40, 46), .5), .08 * s, parent=leg)
        P[f'leg{side}'] = leg
        arm = empty((side * 1.5 * s, 0, 1.8 * s), parent=hips, name=f'{name}_arm{side}')
        box((0, 0, -.8 * s), (.98 * s, .98 * s, 2 * s), sm, .1 * s, parent=arm)
        box((0, 0, -1.72 * s), (.96 * s, .96 * s, .36 * s), km, .12 * s, parent=arm)
        P[f'arm{side}'] = arm
    head = empty((0, 0, 2 * s), parent=hips, name=name + '_head'); P['head'] = head
    box((0, 0, .12 * s), (.66 * s, .66 * s, .26 * s), km, .05 * s, parent=head)
    box((0, 0, .82 * s), (1.36 * s, 1.3 * s, 1.3 * s), km, .55 * s, 5, parent=head)
    P['faces'] = {}
    for k in (face,) + tuple(f for f in faces if f != face):
        fp = plane((0, -.655 * s, .82 * s), 1.15 * s, 1.15 * s, img_mat(face2(k), 'f2_' + k, 0, .5), parent=head, name=f'{name}_face_{k}')
        fp.hide_render = k != face; P['faces'][k] = fp
    if hat is None: return P
    hm = mat(f'hat{hat_col}', hat_col, .8); knit = mat('knit', (245, 245, 240), .85); hc = mat(f'hair{hair_col}', hair_col, .55)
    if hat == 'beanie':
        box((0, 0, 1.46 * s), (1.46 * s, 1.4 * s, .56 * s), hm, .26 * s, parent=head)
        box((0, 0, 1.2 * s), (1.52 * s, 1.46 * s, .22 * s), knit, .08 * s, parent=head)
        sphere((0, 0, 1.74 * s), .22 * s, knit, parent=head, seg=16)
    elif hat == 'santa':
        box((0, 0, 1.48 * s), (1.44 * s, 1.38 * s, .5 * s), hm, .22 * s, parent=head)
        tip = box((.2 * s, .1 * s, 1.82 * s), (.7 * s, .7 * s, .5 * s), hm, .2 * s, parent=head); tip.rotation_euler = (0, .5, 0)
        box((0, 0, 1.22 * s), (1.56 * s, 1.5 * s, .26 * s), knit, .1 * s, parent=head)
        sphere((.6 * s, .1 * s, 2.02 * s), .2 * s, knit, parent=head, seg=16)
    elif hat == 'spiky':
        box((0, .06 * s, 1.4 * s), (1.46 * s, 1.4 * s, .34 * s), hc, .14 * s, parent=head)
        for i, (x, y) in enumerate([(-.4, -.3), (0, -.35), (.4, -.3), (-.3, .1), (.3, .15), (0, .35)]):
            sp = box((x * s, y * s, 1.65 * s), (.44 * s, .44 * s, .5 * s), hc, .12 * s, parent=head); sp.rotation_euler = (-.4 * (y < 0), .3 * x, i)
    elif hat == 'hair':
        box((0, .06 * s, 1.42 * s), (1.46 * s, 1.4 * s, .34 * s), hc, .14 * s, parent=head)
        box((0, .64 * s, 1.0 * s), (1.44 * s, .2 * s, .9 * s), hc, .08 * s, parent=head)
        box((-.4 * s, -.55 * s, 1.34 * s), (.6 * s, .3 * s, .3 * s), hc, .1 * s, parent=head)
    elif hat == 'cap':
        box((0, 0, 1.46 * s), (1.46 * s, 1.4 * s, .44 * s), hm, .2 * s, parent=head)
        box((0, -.8 * s, 1.28 * s), (1.2 * s, .6 * s, .08 * s), hm, .03 * s, parent=head)
    elif hat == 'bun':
        box((0, .06 * s, 1.42 * s), (1.46 * s, 1.4 * s, .34 * s), hc, .14 * s, parent=head)
        sphere((0, .2 * s, 1.82 * s), .34 * s, hc, parent=head, seg=16)
    if scarf:
        box((0, 0, 2.04 * s), (1.7 * s, 1.2 * s, .32 * s), mat(f'scarf{scarf}', scarf, .8), .12 * s, parent=hips)
        box((.5 * s, -.64 * s, 1.55 * s), (.38 * s, .14 * s, .9 * s), mat(f'scarf{scarf}', scarf, .8), .06 * s, parent=hips)
    return P


def set_face(P, kind):
    for k, o in P['faces'].items(): o.hide_render = k != kind


def crowd_member(i, loc, rot=0., s=.5, name=None, faces=(), face=None):
    r = random.Random(i * 7 + 3)
    shirts = [(220, 60, 60), (60, 120, 220), (250, 200, 70), (90, 180, 110), (170, 110, 210), (240, 140, 60), (60, 190, 200), (240, 240, 240)]
    hats = ['hair', 'spiky', 'beanie', 'cap', 'bun', 'santa', 'hair', 'spiky']
    return r6(loc, rot, shirt=shirts[i % 8], pants=r.choice([(40, 50, 80), (60, 60, 70), (90, 70, 50), (30, 70, 120)]), skin=r.choice(SKINS),
              hat=hats[(i * 3) % 8], hat_col=r.choice([(200, 40, 50), (50, 120, 200), (60, 150, 90), (240, 200, 70)]), hair_col=r.choice(HAIRS),
              face=face or ['smile', 'grin', 'happy2', 'cheeky', 'smile'][i % 5], name=name or f'c{i}', s=s, faces=faces)


def hero(loc=(0, 0, 0), rot=0., face='smile', faces=FACES, s=.5, name='kid'):
    """the main character: red santa beanie, blue KA hoodie, red scarf"""
    return r6(loc, rot, shirt=(46, 98, 200), pants=(34, 42, 70), hat='santa', hat_col=(212, 36, 46), face=face, logo='KA', scarf=(230, 200, 80), name=name, s=s, faces=faces)


# ------------------------------------------------------------------ motion
AMP = .5                                   # leg swing (rad)
def stride(P): return 2 * (2 * P['s']) * math.sin(AMP)          # metres per step


def pose2(P, phase=0., walk=0., arms=None, head_yaw=0., head_pitch=0., bob=0., lean=0., hop=0.):
    """phase in radians of the gait (a footfall every pi). walk=0..1 blends the gait in."""
    s = P['s']; sw = math.sin(phase) * walk
    P['hips'].location.z = 2 * s * math.cos(AMP * sw) + .03 * walk * abs(math.cos(phase)) + bob + hop
    P['hips'].rotation_euler = (lean + .04 * walk, 0, .05 * sw)
    P['leg-1'].rotation_euler = (sw * AMP, 0, 0); P['leg1'].rotation_euler = (-sw * AMP, 0, 0)
    if arms is None: arms = (-sw * .6, sw * .6, .05, .05)
    P['arm-1'].rotation_euler = (arms[0], -arms[2], 0); P['arm1'].rotation_euler = (arms[1], arms[3], 0)
    P['head'].rotation_euler = (head_pitch, 0, head_yaw - .05 * sw)


class Walk:
    """Foot-planted walk along a polyline: distance follows an ease-in/out speed profile, gait phase = distance/stride*pi,
    so the feet never slide. Footfall times (for the sound mix) are in .steps."""
    def __init__(self, P, pts, t0, t1, accel=.35):
        self.P, self.pts, self.t0, self.t1, self.acc = P, [Vector(p) for p in pts], t0, t1, accel
        self.seg = [(self.pts[i + 1] - self.pts[i]).length for i in range(len(self.pts) - 1)]; self.L = sum(self.seg)
        T = t1 - t0; a = min(accel, T / 2); self.vmax = self.L / (T - a)          # trapezoid speed profile
        self.a = a; st = stride(P); self.steps = []
        n = int(self.L / st * 1) ; prev = 0
        for i in range(2000):
            t = t0 + i * (T / 2000); k = math.floor(self.dist(t) / st)
            if k > prev: self.steps.append(round(t, 3)); prev = k

    def dist(self, t):
        T = self.t1 - self.t0; u = min(max(t - self.t0, 0), T); a, v = self.a, self.vmax
        if u < a: return .5 * v * u * u / a
        if u > T - a: w = T - u; return self.L - .5 * v * w * w / a
        return .5 * v * a + v * (u - a)

    def walking(self, t): return 1. if self.t0 < t < self.t1 else 0.

    def apply(self, t, arms=None, head_yaw=0., head_pitch=0., face_dir=True):
        d = self.dist(t); acc = 0
        for i, L in enumerate(self.seg):
            if d <= acc + L or i == len(self.seg) - 1:
                u = (d - acc) / L if L else 0; p = self.pts[i].lerp(self.pts[i + 1], min(1, u)); dirv = self.pts[i + 1] - self.pts[i]; break
            acc += L
        self.P['root'].location = p
        if face_dir: self.P['root'].rotation_euler.z = math.atan2(dirv.x, -dirv.y)
        sp = 1. if self.t0 < t < self.t1 else 0.
        ramp = min(1, max(0, min(t - self.t0, self.t1 - t) / .18)) if sp else 0
        pose2(self.P, phase=d / stride(self.P) * math.pi, walk=ramp, arms=arms, head_yaw=head_yaw, head_pitch=head_pitch)


# ------------------------------------------------------------------ set dressing
def string_lights(a, b, n=14, sag=.5, cols=((255, 80, 80), (255, 210, 90), (90, 200, 120), (90, 150, 255))):
    a, b = Vector(a), Vector(b)
    for i in range(n):
        u = (i + .5) / n; p = a.lerp(b, u); p.z -= sag * 4 * u * (1 - u)
        sphere(tuple(p), .07, mat(f'bulb{cols[i % len(cols)]}', cols[i % len(cols)], .3, emit=6, ecol=cols[i % len(cols)]), seg=8)
    cyl(tuple(a.lerp(b, .5) - Vector((0, 0, sag * .9))), .006, (b - a).length, mat('wire', (30, 30, 30), .5), rot=(0, math.pi / 2, math.atan2(b.y - a.y, b.x - a.x)))


def bunting(a, b, n=12, sag=.4, cols=((230, 60, 60), (250, 200, 70), (60, 160, 230), (90, 190, 110))):
    a, b = Vector(a), Vector(b)
    for i in range(n):
        u = (i + .5) / n; p = a.lerp(b, u); p.z -= sag * 4 * u * (1 - u)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=.16, depth=.02, location=tuple(p - Vector((0, 0, .14)))); o = bpy.context.object
        o.rotation_euler = (math.pi / 2, math.pi, math.atan2(b.y - a.y, b.x - a.x)); o.data.materials.append(mat(f'flag{cols[i % 4]}', cols[i % 4], .6))


def fence(x0, x1, y, h=.9, col=(240, 240, 236)):
    m = mat('fence', col, .6); n = int(abs(x1 - x0) / .35)
    for i in range(n + 1): box((x0 + (x1 - x0) * i / n, y, h / 2), (.12, .08, h), m, .03)
    for z in (h * .35, h * .8): box(((x0 + x1) / 2, y, z), (abs(x1 - x0), .06, .1), m, .02)


def snowman(x, y, s=1.):
    w = mat('snowb', (246, 248, 255), .7)
    sphere((x, y, .45 * s), .48 * s, w); sphere((x, y, 1.12 * s), .34 * s, w); sphere((x, y, 1.6 * s), .24 * s, w)
    cyl((x, y - .24 * s, 1.6 * s), .04 * s, .25 * s, mat('carrot', (240, 120, 40), .5), rot=(math.pi / 2, 0, 0))
    cyl((x, y, 1.86 * s), .2 * s, .28 * s, mat('tophat', (30, 30, 36), .5)); cyl((x, y, 1.74 * s), .3 * s, .04 * s, mat('tophat', (30, 30, 36), .5))
    box((x, y, 1.36 * s), (.7 * s, .7 * s, .1 * s), mat('scarfs', (200, 40, 50), .8), .04)


def toy_car(x, y, rot=0., col=(220, 60, 60)):
    r = empty((x, y, 0)); r.rotation_euler = (0, 0, rot); m = mat(f'car{col}', col, .3)
    box((0, 0, .45), (1.0, 2.1, .5), m, .12, parent=r); box((0, .15, .85), (.9, 1.1, .45), m, .12, parent=r)
    box((0, .15, .86), (.92, 1.0, .36), mat('carglass', (120, 160, 220), .1), .08, parent=r)
    for sx in (-.5, .5):
        for sy in (-.65, .65): cyl((sx, sy, .25), .22, .16, mat('tire', (30, 30, 34), .6), rot=(0, math.pi / 2, 0), parent=r)
    box((0, 0, 1.1), (.92, 1.0, .1), mat('snow', (232, 238, 250), .8), .05, parent=r)
    return r


def bush(x, y, s=1.):
    sphere((x, y, .35 * s), .5 * s, mat('bush', (60, 130, 80), .7)); sphere((x, y, .62 * s), .32 * s, mat('snowb', (246, 248, 255), .7))


def mailbox(x, y):
    box((x, y, .5), (.08, .08, 1.0), mat('post', (110, 80, 60), .6)); box((x, y, 1.05), (.32, .5, .3), mat('mailb', (60, 90, 180), .4), .1)


# ------------------------------------------------------------------ the main character: best-dressed kid in town
def puffer_png(col=(214, 40, 48)):
    p = f'{TEX}puffer_{col}.png'
    if os.path.exists(p): return p
    im = Image.new('RGB', (512, 512), col); d = ImageDraw.Draw(im); dk = tuple(max(0, c - 55) for c in col); hi = tuple(min(255, c + 30) for c in col)
    for y in range(0, 512, 86):
        d.rectangle([0, y, 512, y + 40], fill=hi); d.line([0, y + 84, 512, y + 84], fill=dk, width=6)
    im = im.filter(ImageFilter.GaussianBlur(5)); im.save(p); return p


def jacket_front_png(col=(214, 40, 48)):
    p = f'{TEX}jacketF_{col}.png'
    if os.path.exists(p): return p
    im = Image.open(puffer_png(col)).copy(); d = ImageDraw.Draw(im)
    d.rectangle([248, 0, 264, 512], fill=(30, 30, 34)); d.rectangle([252, 0, 260, 512], fill=(230, 180, 70))        # zipper
    d.rounded_rectangle([300, 120, 440, 230], 18, fill=(250, 250, 250)); f = _font(84)                                 # KA patch
    w = d.textlength('KA', font=f); d.text((370 - w / 2, 126), 'KA', font=f, fill=(20, 20, 24))
    d.line([40, 0, 480, 512], fill=(24, 24, 28), width=26)                                                            # crossbody strap
    im.save(p); return p


def cargo_png(col=(196, 176, 140)):
    p = f'{TEX}cargo_{col}.png'
    if os.path.exists(p): return p
    im = Image.new('RGB', (512, 512), col); d = ImageDraw.Draw(im); dk = tuple(max(0, c - 45) for c in col)
    d.rounded_rectangle([60, 250, 452, 400], 20, outline=dk, width=10); d.line([60, 290, 452, 290], fill=dk, width=8)
    im.save(p); return p


def hero_fit(loc=(0, 0, 0), rot=0., face='smile', faces=FACES, s=.5, name='kid'):
    """Best-dressed kid in town: red quilted puffer (gold zip, KA patch) over a white hoodie, black crossbody bag,
    beige cargos, chunky white-and-red sneakers, mint headphones round the neck, cream beanie with round shades on top."""
    P = r6(loc, rot, shirt=(214, 40, 48), pants=(196, 176, 140), hat=None, face=face, name=name, s=s, faces=faces,
           shirt_img=jacket_front_png(), skin=(246, 204, 160))
    hips, head = P['hips'], P['head']
    pf = img_mat(puffer_png(), 'puffer', 0, .45, alpha=False); white = mat('hoodie', (245, 245, 242), .7); blk = mat('bagblk', (26, 26, 30), .5)
    # puffy jacket shell + collar + hood
    box((0, 0, 1.05 * s), (2.16 * s, 1.16 * s, 2.0 * s), pf, .26 * s, parent=hips)
    plane((0, -.585 * s, 1.08 * s), 2.0 * s, 1.84 * s, img_mat(jacket_front_png(), 'jacketF', 0, .45, alpha=False), parent=hips)
    box((0, 0, 2.02 * s), (1.6 * s, 1.24 * s, .34 * s), pf, .14 * s, parent=hips)
    box((0, .62 * s, 2.1 * s), (1.3 * s, .44 * s, .7 * s), white, .2 * s, parent=hips)
    # headphones round the neck
    mint = mat('mint', (110, 220, 200), .3)
    box((0, 0, 2.2 * s), (1.5 * s, 1.1 * s, .12 * s), mint, .05 * s, parent=hips)
    for sx in (-1, 1): box((sx * .62 * s, -.42 * s, 2.12 * s), (.3 * s, .3 * s, .32 * s), mint, .12 * s, parent=hips)
    # crossbody bag on the hip
    box((.86 * s, -.62 * s, .35 * s), (.62 * s, .28 * s, .48 * s), blk, .1 * s, parent=hips)
    box((.86 * s, -.77 * s, .42 * s), (.3 * s, .02 * s, .08 * s), mat('gold', (230, 180, 70), .25), .01, parent=hips)
    # sleeves: puffy + white cuffs, cargo legs, sneakers
    for side in (-1, 1):
        arm, leg = P[f'arm{side}'], P[f'leg{side}']
        box((0, 0, -.72 * s), (1.12 * s, 1.12 * s, 1.84 * s), pf, .26 * s, parent=arm)
        box((0, 0, -1.5 * s), (1.04 * s, 1.04 * s, .2 * s), white, .08 * s, parent=arm)
        plane((side * .5 * s, 0, -.9 * s), .9 * s, 1.0 * s, img_mat(cargo_png(), 'cargo', 0, .6, alpha=False), rot=(math.pi / 2, 0, side * math.pi / 2), parent=leg)
        box((0, -.12 * s, -1.86 * s), (1.12 * s, 1.36 * s, .36 * s), mat('sneak', (248, 248, 248), .4), .14 * s, parent=leg)
        box((0, -.12 * s, -1.98 * s), (1.16 * s, 1.4 * s, .14 * s), mat('sole', (214, 40, 48), .4), .05 * s, parent=leg)
        box((side * .57 * s, -.2 * s, -1.84 * s), (.04 * s, .7 * s, .14 * s), mat('stripe', (214, 40, 48), .4), .02, parent=leg)
    # beanie + round shades on top
    cream = mat('creambn', (240, 232, 210), .85)
    box((0, 0, 1.46 * s), (1.46 * s, 1.4 * s, .58 * s), cream, .26 * s, parent=head)
    box((0, 0, 1.2 * s), (1.54 * s, 1.48 * s, .24 * s), mat('beanrib', (214, 40, 48), .85), .08 * s, parent=head)
    box((0, -.75 * s, 1.22 * s), (.36 * s, .04 * s, .16 * s), mat('patchw', (250, 250, 250), .5), .02, parent=head)
    lens = mat('shades', (20, 20, 24), .1, spec=.8); gold = mat('gold', (230, 180, 70), .25)
    for sx in (-.32, .32):
        cyl((sx * s, -.68 * s, 1.5 * s), .2 * s, .06 * s, lens, rot=(math.pi / 2, 0, 0), parent=head)
        cyl((sx * s, -.66 * s, 1.5 * s), .23 * s, .04 * s, gold, rot=(math.pi / 2, 0, 0), parent=head)
    box((0, -.68 * s, 1.52 * s), (.24 * s, .03 * s, .04 * s), gold, .01, parent=head)
    return P


# ------------------------------------------------------------------ the main character: best-dressed kid in town
def hero2(loc=(0, 0, 0), rot=0., face='smile', faces=FACES, s=.5, name='kid'):
    """Streetwear winter fit: quilted cream/orange puffer over a red hoodie (hood + drawstrings), KA chest patch,
    crossbody bag, gold headphones round the neck, red knit beanie with pom, cargo pants with rolled cuffs,
    chunky white sneakers with red/blue panels."""
    skin = (255, 214, 160)
    root = empty(loc, name=name); root.rotation_euler = (0, 0, rot); P = {'s': s, 'root': root}
    puff = mat('puffer', (238, 226, 200), .55); puff2 = mat('puffer2', (240, 132, 46), .5); hood = mat('hoodie', (210, 40, 50), .7)
    cargo = mat('cargo', (70, 82, 66), .65); km = mat(f'skin{skin}', skin, .42); white = mat('snk', (248, 248, 250), .35)
    hips = empty((0, 0, 2 * s), parent=root, name=name + '_hips'); P['hips'] = hips
    # torso: puffer with quilt bands, open zip showing hoodie
    for i in range(4):
        box((0, 0, (.28 + i * .5) * s), (2.12 * s, 1.14 * s, .5 * s), puff if i % 2 == 0 else mat('puffer_b', (228, 214, 186), .55), .2 * s, parent=hips)
    box((0, -.5 * s, 1.0 * s), (.5 * s, .2 * s, 2.0 * s), hood, .05 * s, parent=hips)                     # hoodie front in the open zip
    for sx in (-.08, .08): box((sx * s, -.62 * s, 1.55 * s), (.05 * s, .05 * s, .5 * s), mat('cord', (250, 250, 250), .5), .02 * s, parent=hips)
    box((0, .2 * s, 2.05 * s), (1.9 * s, .9 * s, .45 * s), hood, .2 * s, parent=hips)                    # hood bunched behind the neck
    box((0, 0, 2.0 * s), (2.2 * s, 1.2 * s, .3 * s), puff2, .14 * s, parent=hips)                        # orange collar
    pp, _ = sign_png('KA', fg=(255, 255, 255), bg=(240, 132, 46), size=80, border=None)
    plane((-.62 * s, -.6 * s, 1.45 * s), .5 * s, .5 * s, img_mat(pp, 'kapatch', .1, alpha=False), parent=hips)
    # crossbody bag
    st = box((0, -.6 * s, 1.0 * s), (.14 * s, .06 * s, 2.5 * s), mat('strap', (30, 30, 34), .5), .02 * s, parent=hips); st.rotation_euler = (0, .72, 0)
    box((.7 * s, -.68 * s, .35 * s), (.8 * s, .3 * s, .55 * s), mat('bag', (30, 30, 34), .45), .1 * s, parent=hips)
    box((.7 * s, -.84 * s, .4 * s), (.5 * s, .04 * s, .08 * s), mat('gold', (230, 180, 70), .25), .01 * s, parent=hips)
    # headphones round the neck
    for sx in (-1, 1): cyl((sx * .62 * s, -.1 * s, 2.12 * s), .24 * s, .16 * s, mat('gold', (230, 180, 70), .25), rot=(0, math.pi / 2, 0), parent=hips)
    box((0, .35 * s, 2.15 * s), (1.3 * s, .12 * s, .12 * s), mat('gold', (230, 180, 70), .25), .04 * s, parent=hips)
    for side in (-1, 1):
        leg = empty((side * .5 * s, 0, 0), parent=hips, name=f'{name}_leg{side}')
        box((0, 0, -.85 * s), (1.0 * s, 1.0 * s, 1.7 * s), cargo, .12 * s, parent=leg)
        box((side * .52 * s, 0, -.8 * s), (.12 * s, .6 * s, .5 * s), cargo, .06 * s, parent=leg)                  # cargo pocket
        box((0, 0, -1.62 * s), (1.06 * s, 1.06 * s, .22 * s), mat('cuff', (90, 100, 84), .65), .08 * s, parent=leg)  # rolled cuff
        box((0, -.12 * s, -1.84 * s), (1.12 * s, 1.36 * s, .36 * s), white, .14 * s, parent=leg)                  # chunky sneaker
        box((0, -.12 * s, -1.98 * s), (1.16 * s, 1.4 * s, .12 * s), mat('sole', (230, 230, 226), .6), .04 * s, parent=leg)
        box((side * .57 * s, -.1 * s, -1.82 * s), (.04 * s, .8 * s, .2 * s), mat('swoosh_r', (220, 40, 50) if side < 0 else (40, 90, 210), .4), .02 * s, parent=leg)
        P[f'leg{side}'] = leg
        arm = empty((side * 1.55 * s, 0, 1.8 * s), parent=hips, name=f'{name}_arm{side}')
        for i in range(3):
            box((0, 0, (-.15 - i * .5) * s), (1.08 * s, 1.08 * s, .5 * s), puff if i % 2 == 0 else mat('puffer_b', (228, 214, 186), .55), .2 * s, parent=arm)
        box((0, 0, -1.4 * s), (.9 * s, .9 * s, .3 * s), hood, .1 * s, parent=arm)                            # hoodie cuff
        box((0, 0, -1.72 * s), (.92 * s, .92 * s, .36 * s), km, .12 * s, parent=arm)
        P[f'arm{side}'] = arm
    head = empty((0, 0, 2 * s), parent=hips, name=name + '_head'); P['head'] = head
    box((0, 0, .12 * s), (.66 * s, .66 * s, .26 * s), km, .05 * s, parent=head)
    box((0, 0, .82 * s), (1.36 * s, 1.3 * s, 1.3 * s), km, .55 * s, 5, parent=head)
    P['faces'] = {}
    for k in (face,) + tuple(f for f in faces if f != face):
        fp = plane((0, -.655 * s, .82 * s), 1.15 * s, 1.15 * s, img_mat(face2(k), 'f2_' + k, 0, .5), parent=head, name=f'{name}_face_{k}')
        fp.hide_render = k != face; P['faces'][k] = fp
    hc = mat('herohair', (60, 38, 26), .5)
    for sx in (-.62, .62): box((sx * s, .05 * s, 1.0 * s), (.16 * s, 1.0 * s, .55 * s), hc, .06 * s, parent=head)   # sideburn hair
    bm = mat('beanie_r', (200, 30, 44), .85)
    box((0, .04 * s, 1.5 * s), (1.5 * s, 1.44 * s, .62 * s), bm, .28 * s, parent=head)
    for i in range(5): box(((-.56 + i * .28) * s, -.73 * s, 1.27 * s), (.14 * s, .04 * s, .24 * s), mat('beanie_rib', (170, 22, 36), .85), .03 * s, parent=head)
    box((0, 0, 1.22 * s), (1.58 * s, 1.52 * s, .26 * s), mat('beanie_rib', (170, 22, 36), .85), .1 * s, parent=head)
    sphere((0, .05 * s, 1.9 * s), .26 * s, mat('knit', (245, 245, 240), .85), parent=head, seg=16)
    tg, _ = sign_png('KA', fg=(30, 30, 34), bg=(250, 250, 250), size=60, border=None)
    plane((.42 * s, -.77 * s, 1.24 * s), .3 * s, .2 * s, img_mat(tg, 'katag', 0, alpha=False), parent=head)
    return P
