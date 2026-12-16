"""shots2.py - v2 "In This Town" shots for Video 30: several camera setups per shot (cuts every ~1-1.5 s like the reference),
Roblox-like R6 cast with expressive faces, the best-dressed main kid (hero_fit), foot-planted walking, denser sets,
storybook night lighting with AgX. Output: r_NAME/b_XXXX.jpg at 24 fps + r_NAME/events.json (footsteps for the mix).
python3.11 shots2.py NAME DUR [budget] [kwjson]      STILL=t1,t2 for test stills"""
import sys, os, math, time, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from bt2 import *
from shots import letter_png, token_png, sign_mat, campath, kf, eio, eo3, eback, prog, lerp, A, FPS

EV = {'steps': []}


def cut(t, starts):
    i = max(k for k, s in enumerate(starts) if t >= s - 1e-6) if t >= starts[0] else 0
    return i, t - starts[i]


def no_emit_sampling():
    for m in bpy.data.materials:
        try:
            if m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value > 0 and m.name != 'moon': m.cycles.emission_sampling = 'NONE'
        except Exception: pass


def headpos(P):
    bpy.context.view_layer.update(); return P['head'].matrix_world @ Vector((0, 0, .82 * P['s']))


def frame_on(P, u, T, off0, off1, lens=(32, 34), dof=True, look=(0, 0, 0)):
    """camera keyed relative to a character's head (world offsets), so close-ups never miss"""
    h = headpos(P); tg = h + Vector(look)
    c0 = h + Vector(off0); c1 = h + Vector(off1)
    campath(u, [(0, tuple(c0), tuple(tg), lens[0]), (T, tuple(c1), tuple(tg), lens[1])], dof=((c0 - tg).length, 2.8) if dof else None)


def steps_in(W, windows):
    EV['steps'] += [s for s in W.steps if any(a <= s < b for a, b in windows)]


# ------------------------------------------------------------------ sets
def street_set(seed=0, n=4, x=6.2, y0=-2, step=6.0, lights=True, cars=True):
    rnd = random.Random(seed)
    for i in range(n):
        y = y0 + i * step
        house(-x - 1, y, math.pi / 2, wall=i + seed, roof=i + seed, seed=i + seed, floors=2, h=4.2 + (i % 2) * .5)
        house(x + 1, y + 2.5, -math.pi / 2, wall=i + 2 + seed, roof=i + 1 + seed, seed=i + 10 + seed, floors=2, h=4.0 + (i % 2) * .6)
        fence_y(-x + .6, y - 2.4, y + 2.4); fence_y(x - .6, y + .1, y + 4.9)
        if lights and i < n - 1:
            lamp(-x + 1.2, y + 3); lamp(x - 1.2, y + 3)
            string_lights((-x + 1.2, y + 3, 3.1), (x - 1.2, y + 3, 3.1), 18, sag=.6)
        if rnd.random() < .6: snowman(-x + 2.0, y + rnd.uniform(-1, 1), .7)
        else: bush(-x + 1.8, y + 1)
        bush(x - 1.8, y - .6, .8); mailbox(x - 1.9, y + 1.6)
        if cars and i % 2 == 0: toy_car(x - 2.9, y + 1, 0, [(220, 60, 60), (60, 120, 220), (250, 200, 70), (90, 170, 120)][(i + seed) % 4])
    box((0, 20, .01), (4.2, 80, .02), mat('road', (84, 90, 112), .6), 0)
    for sx in (-2.6, 2.6): box((sx, 20, .07), (1.0, 80, .14), mat('curb', (220, 226, 238), .7), .02)


def fence_y(x, y0, y1, h=.8):
    m = mat('fence', (244, 244, 240), .6); n = max(2, int(abs(y1 - y0) / .4))
    for i in range(n + 1): box((x, y0 + (y1 - y0) * i / n, h / 2), (.08, .1, h), m, .03)
    for z in (h * .35, h * .8): box((x, (y0 + y1) / 2, z), (.06, abs(y1 - y0), .09), m, .02)


def shop_front(x, y, rot, title, sub=None, col=(46, 60, 110), win_card=None, door_open=0.):
    r = empty((x, y, 0)); r.rotation_euler = (0, 0, rot)
    box((0, 0, 2.3), (6, 3, 4.6), mat(f'shopw{col}', col, .5), .06, parent=r)
    box((0, 0, 4.7), (6.4, 3.4, .3), mat('snowroof', (240, 244, 252), .7), .06, parent=r)
    box((0, -1.6, 3.2), (6.2, .5, .14), mat('awnr', (210, 40, 50), .5), .03, parent=r)
    for i in range(8): box((-2.7 + i * .78, -1.62, 3.0), (.38, .52, .3), mat('awnw', (245, 245, 240), .5), .02, parent=r)
    sm, ar = sign_mat(title, 100, emit=2.6); plane((0, -1.56, 3.95), .8 * ar, .8, sm, parent=r)
    gl = mat('shopglass', (255, 214, 150), .3, emit=1.4, ecol=(255, 200, 130))
    box((-1.4, -1.52, 1.4), (2.6, .1, 2.0), TRIMM(), .04, parent=r); box((-1.4, -1.56, 1.4), (2.4, .06, 1.8), gl, .01, parent=r)
    if win_card: card(win_card, (-1.4, -1.62, 1.45), 1.3, emit=.8, parent=r)
    box((1.6, -1.52, 1.1), (1.3, .1, 2.2), TRIMM(), .04, parent=r)
    dr = box((1.6, -1.56, 1.1), (1.1, .06, 2.0), mat('shopdoor', (255, 210, 150), .4, emit=2.2, ecol=(255, 196, 120)), .01, parent=r)
    if sub:
        sm2, ar2 = sign_mat(sub, 60, fg=(30, 26, 40), bg=(250, 246, 236), border=(200, 34, 44), emit=.6); plane((1.6, -1.6, 2.55), .32 * ar2, .32, sm2, parent=r)
    point((x - 1.0 * math.cos(rot), y - 2.2, 1.8), (255, 200, 140), e=160, r=.8)
    return r


# ================================================================== shots
def S_hook(dur):
    """aerial town -> main kid walks toward us -> stops at the card shop window, eyes wide"""
    night2(); ground(); street_set(0, 5)
    shop_front(5.3, 1.4, -math.pi / 2, 'KARTU · CARDS', win_card=A + 'c_back.png')
    tree(0, 30, s=2.0)
    folks = []
    for i, (x, y, d) in enumerate([(-3.4, 12, -1), (3.6, 6, 1), (-3.2, 3, 1), (3.4, 16, -1), (-3.5, 20, -1)]):
        P = crowd_member(i, (x, y, 0), 0 if d < 0 else math.pi); gr, _ = gift(0, 0, 0, s=.45, col=[(200, 34, 44), (230, 180, 70), (90, 140, 210)][i % 3], name=f'g{i}')
        gr.parent = P['root']; gr.location = (0, -.62, .7); folks.append((P, x, y, d))
    K = hero_fit((0, 0, 0), 0, face='smile', name='kid')
    W = Walk(K, [(2.0, 9.0, 0), (2.1, 1.6, 0)], .35, 2.45)
    L = cam_light((0, -6, 2), (3, 2, 1.5), e=60)
    starts = [0, 1.05, 2.3]
    steps_in(W, [(1.05, 2.3)])

    def up(t):
        c, u = cut(t, starts)
        for P, x, y, d in folks:
            P['root'].location = (x, y + d * 1.15 * t, 0); pose2(P, phase=t * 1.15 / stride(P) * math.pi + x, walk=1, arms=(-1.0, -1.0, .05, .05))
        if t < 2.45: W.apply(t)
        else:
            W.apply(2.45, face_dir=False); a = eio(prog(t, 2.45, 2.85)); K['root'].rotation_euler.z = lerp(0, math.pi / 2, a)
            pose2(K, 0, 0, arms=(lerp(0, -.5, a), lerp(0, -.3, a), .1, .1), head_pitch=-.05)
        set_face(K, 'smile' if t < 2.55 else 'wow')
        if c == 0:
            campath(u, [(0, (-1, -10, 11), (2, 14, 1), 28), (1.05, (-.4, -6.5, 8.0), (2.6, 10, 1.4), 28)])
        elif c == 1:
            p = K['root'].location; campath(u, [(0, (p.x - .5, p.y - 3.6, .9), (p.x, p.y, 1.7), 26), (1.25, (p.x - .7, p.y - 3.0, .8), (p.x, p.y, 1.8), 26)], dof=(3.4, 4))
        else:
            frame_on(K, u, dur - 2.3, (1.5, -1.15, -.35), (1.35, -1.0, -.3), (26, 28), look=(0, 0, -.3))
        cam = bpy.context.scene.camera; aim(L, cam.location, (K['root'].location.x, K['root'].location.y, 1.8))
    return up


def S_letter(dur):
    """close-up thinking with the pencil at the chin -> writing the letter (top view)"""
    room2(.5)
    box((0, 0, -.05), (10, 10, .1), mat('floorw', (160, 110, 76), .5), .02)
    box((0, 2.2, 2.5), (10, .2, 5), mat('wallb', (90, 120, 190), .7), .02)
    box((0, 2.08, 2.4), (2.4, .1, 1.8), TRIMM(), .03); box((0, 2.04, 2.4), (2.2, .06, 1.6), mat('nightwin', (50, 70, 150), .3, emit=1.8, ecol=(80, 110, 210)), .01)
    string_lights((-1.3, 2.0, 3.35), (1.3, 2.0, 3.35), 14, sag=.25)
    for i, x in enumerate((-2.6, 2.6)):
        box((x, 2.08, 2.5), (.9, .06, 1.2), mat('frame', (240, 200, 90), .4), .02)
        card([A + 'c_mew_ka.png', A + 'c_moon_jp.png'][i], (x, 2.03, 2.5), 1.0, emit=.2)
    box((0, 1.1, .78), (2.6, 1.3, .1), mat('desk', (150, 98, 60), .45), .03)
    for x in (-1.15, 1.15): box((x, 1.1, .38), (.12, 1.1, .76), mat('desk2', (120, 78, 48), .5), .02)
    cyl((.95, 1.3, .95), .07, .26, mat('candle', (246, 240, 226), .5)); sphere((.95, 1.3, 1.12), .05, mat('flame', (255, 200, 90), .3, emit=25, ecol=(255, 170, 70)))
    fl = point((.95, 1.2, 1.3), (255, 180, 100), e=50, r=.05)
    box((-.9, 1.3, .98), (.5, .4, .3), mat('lampb', (240, 200, 90), .4), .05); point((-.9, 1.0, 1.4), (255, 220, 170), e=60, r=.3)
    lp = plane((0, 1.0, .84), .62, .83, img_mat(letter_png(0), 'letter', .2, alpha=False), rot=(0, 0, math.pi / 2), name='letter')
    img = lp.data.materials[0].node_tree.nodes['Image Texture'].image
    K = hero_fit((0, .1, -.25), math.pi, face='think', name='kid', s=.42)
    pen = cyl((0, 0, 0), .018, .26, mat('pen', (240, 196, 60), .3))
    point((-1.5, -1.5, 2.5), (255, 214, 170), e=90, r=1.)
    starts = [0, 1.3]; last = [-1]

    def up(t):
        c, u = cut(t, starts)
        n = int(30 * prog(t, 1.35, dur - .35)) + (8 if t > dur - .35 else 0)
        if n != last[0]: img.filepath = letter_png(n); img.reload(); last[0] = n
        fl.data.energy = 50 * (.8 + .2 * math.sin(t * 13) * math.sin(t * 7))
        if c == 0:
            set_face(K, 'think'); K['root'].rotation_euler.z = math.pi
            tap = .12 * math.sin(t * 9) * (t > .5)
            pose2(K, arms=(-.4, -2.35 + tap, 0, .5), head_pitch=-.12, head_yaw=.15 * math.sin(t * 1.5))
            hp = K['arm1'].matrix_world @ Vector((0, 0, -1.9 * K['s'])); pen.location = hp; pen.rotation_euler = (0, .5, 0)
            frame_on(K, u, 1.3, (.55, 1.45, .1), (.45, 1.3, .1), (28, 30), look=(0, 0, -.25))
        else:
            set_face(K, 'grin'); pose2(K, arms=(-.6, -1.15 + .1 * math.sin(t * 11), 0, 0), lean=.25, head_pitch=.35)
            pen.location = (.12 + .1 * math.sin(t * 9), .95 + .05 * math.cos(t * 7), .9); pen.rotation_euler = (0, .7, 0)
            campath(u, [(0, (2.3, .4, 1.9), (-.1, 1.0, .85), 30), (dur - 1.3, (1.8, .7, 1.7), (-.1, 1.0, .85), 32)], dof=(2.0, 3.5))
    return up


def S_cinema(dur):
    """crane down the 1999 cinema -> excited queue close-up -> main kid walks out holding the movie booklet"""
    night2(moon_dir=(.5, 1, .5)); ground(); street_set(3, 3, y0=-6, cars=False)
    box((0, 6, 3), (10, 3, 6), mat('cinwall', (130, 46, 60), .5), .06); box((0, 6, 6.1), (10.4, 3.4, .25), mat('snowroof', (240, 244, 252), .7), .06)
    box((0, 4.3, 4.4), (7.6, .5, 1.4), mat('marq', (30, 26, 34), .5), .05)
    sm, ar = sign_mat('BIOSKOP · 1999', 110, emit=3.); plane((0, 4.03, 4.4), 1.1 * ar, 1.1, sm)
    bulbs = [mat(f'bulb{k}', (255, 214, 130), .3 + k * .01, emit=8, ecol=(255, 200, 110)) for k in range(3)]
    for i in range(24):
        for z in (5.05, 3.75): sphere((-3.6 + i * 7.2 / 23, 4.02, z), .07, bulbs[i % 3], seg=8)
    box((0, 4.48, 1.3), (2.4, .1, 2.6), mat('cindoor', (255, 200, 120), .4, emit=2.5, ecol=(255, 190, 110)), .03)
    for x in (-3.4, 3.4):
        box((x, 4.46, 1.9), (1.5, .1, 2.2), mat('postf', (230, 190, 90), .3), .04)
        sm2, _ = sign_mat('★', 140, fg=(255, 210, 110), bg=(40, 30, 60), border=None, emit=1.5); plane((x, 4.4, 1.9), 1.25, 1.9, sm2)
    for x in (-2.2, 2.2): cyl((x, 3.2, .5), .05, 1.0, mat('gold', (230, 180, 70), .25));
    box((0, 3.2, .95), (4.4, .06, .08), mat('rope', (180, 30, 40), .6), .03)
    Q = []
    for i, x in enumerate([-3.6, -2.8, -2.0, -1.2, 2.2, 3.0, 3.8]):
        P = crowd_member(i + 10, (x, 2.5 + (i % 2) * .3, 0), math.pi * 0 + (.3 if x < 0 else -.3), faces=('grin', 'happy2', 'wow'), face=['grin', 'happy2', 'wow'][i % 3]); Q.append(P)
        bk = box((0, 0, 0), (.5, .06, .66), mat('bkc', (70, 44, 130), .4), .02); bk.parent = P['arm1']; bk.location = (0, -.4, -.95)
    K = hero_fit((0, 0, 0), 0, face='grin', name='kid')
    bk = empty((0, 0, 0), parent=K['hips']); bk.location = (0, -.75, .35)
    box((0, 0, 0), (.6, .07, .8), mat('bkc', (70, 44, 130), .4), .02, parent=bk)
    sm3, ar3 = sign_mat('MOVIE · 1999', 70, fg=(255, 214, 100), bg=(70, 44, 130), border=None, emit=.5); plane((0, -.04, .12), .52, .52 / ar3, sm3, parent=bk)
    W = Walk(K, [(0, 4.3, 0), (.3, .4, 0)], 2.95, dur - .1)
    L = cam_light((0, -8, 3), (0, 4, 2), e=60)
    starts = [0, 1.45, 2.9]; steps_in(W, [(2.9, dur)])

    def up(t):
        c, u = cut(t, starts)
        k = int(t * 8) % 3
        for j, m in enumerate(bulbs): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 12 if j == k else 2
        for i, P in enumerate(Q): pose2(P, arms=(-.2, -1.4 - .3 * abs(math.sin(t * 4 + i)), .05, .05), bob=.03 * abs(math.sin(t * 6 + i)), head_yaw=.25 * math.sin(t * 1.7 + i))
        if t < 2.95: K['root'].location = (0, 6, 0)
        else: W.apply(t, arms=(-1.3, -1.3, .12, .12))
        if c == 0: campath(u, [(0, (-1.5, -10, 7.5), (0, 4, 3.6), 26), (1.45, (-.8, -8.5, 4.2), (0, 4, 3.4), 26)])
        elif c == 1: campath(u, [(0, (-3.6, -1.8, 1.5), (-2.3, 2.6, 2.0), 32), (1.45, (-2.6, -1.9, 1.5), (-1.8, 2.6, 2.0), 32)], dof=(4.4, 3))
        else:
            p = K['root'].location; campath(u, [(0, (p.x + .5, p.y - 3.4, 1.1), (p.x, p.y, 1.6), 28), (dur - 2.9, (p.x + .7, p.y - 2.8, 1.0), (p.x, p.y, 1.7), 28)], dof=(3.0, 3.5))
        cam = bpy.context.scene.camera; aim(L, cam.location, (cam.location.x, cam.location.y + 4, 1.6))
    return up


def feast_room2():
    room2(.5)
    box((0, 0, -.05), (14, 14, .1), mat('floorw', (160, 110, 76), .5), .02)
    box((0, 4, 2.5), (14, .2, 5), mat('wallp', (200, 74, 66), .7), .02)
    for x in (-2.5, 2.5):
        box((x, 3.88, 2.6), (1.8, .1, 1.8), TRIMM(), .03); box((x, 3.84, 2.6), (1.6, .06, 1.6), mat('nightwin', (50, 70, 150), .3, emit=1.8, ecol=(70, 100, 200)), .01)
    string_lights((-4, 3.8, 3.8), (4, 3.8, 3.8), 22, sag=.4); bunting((-4, 3.7, 4.3), (4, 3.7, 4.3), 14, .3)
    tree(4.6, 2.6, s=.85)
    box((0, 0, .8), (4.6, 1.8, .14), mat('cloth', (245, 244, 238), .6), .04); box((0, 0, .82), (4.7, .6, .12), mat('runner', (200, 34, 44), .6), .03)
    for x in (-2, 2):
        for y in (-.7, .7): box((x, y, .38), (.16, .16, .76), mat('wood', (120, 80, 52), .5), .03)
    box((-1.1, .1, 1.05), (.9, .6, .36), mat('roast', (190, 110, 50), .45), .18); box((1.0, .2, 1.0), (.7, .5, .28), mat('pie', (220, 170, 80), .5), .12)
    for x, c in ((-.2, (250, 220, 120)), (.3, (120, 200, 120))): sphere((x, .45, .98), .14, mat(f'food{c}', c, .5))
    for x in (-1.6, -.5, .6, 1.6): cyl((x, -.55, .9), .22, .04, mat('plate', (250, 250, 250), .3))
    people = []
    for i, x in enumerate([-1.6, -.5, .6, 1.6]):
        P = crowd_member(i + 20, (x, 1.25, -.35), 0, s=.42, faces=('yum', 'grin', 'wow', 'happy2'), face='yum')
        dr = box((0, 0, 0), (.1, .1, .32), mat('drum', (180, 110, 60), .5), .04); dr.parent = P['arm-1']; dr.location = (0, -.1, -.85)
        people.append(P)
    point((0, 0, 3.6), (255, 214, 160), e=420, r=.6); point((-1, -3, 2.6), (255, 200, 150), e=180, r=1)
    return people


def S_feast(dur, pop_at=2.3):
    """close-up: someone stuffing their face -> the whole table eating -> the gift pops, Snorlax rises"""
    people = feast_room2()
    g, lid = gift(.05, -.1, .88, s=.5)
    cd = card(A + 'c_snor_ka.png', (.05, -.25, 1.2), .95, emit=.3, name='snor'); cd.scale = (.01, .01, .01)
    starts = [0, 1.25, pop_at - .12]

    def up(t):
        c, u = cut(t, starts)
        for i, P in enumerate(people):
            e = max(0, math.sin(t * 9 + i * 1.3))
            if t < pop_at: set_face(P, 'yum'); pose2(P, arms=(-1.7 - .6 * e, -.4, 0, 0), head_pitch=-.1 * e, bob=.02 * e)
            else: set_face(P, ['wow', 'grin', 'wow', 'happy2'][i]); pose2(P, arms=(-2.6, -2.6, .3, .3), bob=.06 * abs(math.sin(t * 9 + i)))
        lo = eo3(prog(t, pop_at, pop_at + .35)); lid.location = (.75 * lo, 0, .42 + 1.3 * lo - .9 * lo * lo); lid.rotation_euler = (.6 * lo, .8 * lo, .5 * lo)
        sp = prog(t, pop_at, pop_at + .55); k = max(.01, eback(min(1, sp * 1.15)))
        cd.scale = (k, k, k); cd.location = (.05, -.25, .95 + .9 * eback(sp) + .03 * math.sin(t * 5)); cd.rotation_euler = (math.pi / 2, 0, .12 * math.sin(t * 2))
        if c == 0:
            frame_on(people[1], u, 1.25, (.5, -2.5, -.1), (.4, -2.2, -.1), (32, 34), look=(0, 0, -.3))
        elif c == 1: campath(u, [(0, (-2.8, -6.6, 2.6), (0, .4, 1.2), 30), (1.0, (-2.0, -6.2, 2.4), (0, .4, 1.25), 30)])
        else: campath(u, [(0, (.3, -3.4, 1.6), (.05, 0, 1.5), 34), (dur - starts[2], (.2, -2.8, 1.6), (.05, 0, 1.75), 36)], dof=(3.0, 4))
    return up


def S_tokens(dur):
    """tokens rain onto the table -> two cousins cheering"""
    people = feast_room2()
    tm = img_mat(token_png(), 'token', .3); coins = []; rnd = random.Random(4)
    for j in range(16):
        c = cyl((0, 0, 0), .16, .04, mat('coin', (214, 158, 60), .3), verts=20); plane((0, 0, .021), .3, .3, tm, rot=(0, 0, 0), parent=c)
        coins.append((c, rnd.uniform(-2.1, 2.1), rnd.uniform(-.7, .6), rnd.uniform(-.6, 1.0), rnd.uniform(2.6, 3.6), rnd.uniform(3, 7)))
    starts = [0, .95]

    def up(t):
        c, u = cut(t, starts)
        for i, P in enumerate(people):
            set_face(P, ['wow', 'happy2', 'grin', 'wow'][i]); pose2(P, arms=(-2.7, -2.6 + .2 * math.sin(t * 9 + i), .3, .3), head_pitch=-.3 * (c == 0), bob=.05 * abs(math.sin(t * 8 + i)))
        for cc, x, y, t0, sp, w in coins:
            z = max(.93, 4.6 - (t - t0) * sp); cc.location = (x, y, z); cc.rotation_euler = ((t - t0) * w, (t - t0) * w * .6, 0) if z > .93 else (0, 0, 0)
        if c == 0: campath(u, [(0, (0, -2.6, 2.9), (0, .1, .9), 30), (.95, (0, -2.3, 2.6), (0, .1, .95), 30)])
        else: campath(u, [(0, (0, -4.6, 1.7), (0, 1.0, 1.35), 30), (dur - .95, (0, -4.1, 1.65), (0, 1.0, 1.4), 30)], dof=(5.0, 4))
    return up


def S_shop(dur):
    """the toy shop in Dec 1997 -> main kid walks out hugging the new console box"""
    night2(moon_dir=(-.6, 1, .5)); ground(); street_set(5, 3, y0=-8, cars=True)
    shop_front(0, 4.2, 0, 'TOKO MAINAN', sub='DESEMBER 1997', col=(220, 214, 196))
    km, kar = sign_mat('KONSOL BARU', 40, fg=(250, 250, 250), bg=(200, 34, 44), border=None, emit=.3)
    for i in range(4):
        x = -2.3 + (i % 2) * .95; z = .75 + (i // 2) * .7; box((x, 3.0, z), (.8, .5, .6), mat('cbox', (236, 236, 240), .4), .03); plane((x, 2.74, z + .05), .7, .7 / kar, km)
    walkers = [crowd_member(30 + i, (-6 + 12 * i, -1.6 + i * .7, 0), -math.pi / 2 if i == 0 else math.pi / 2) for i in range(2)]
    K = hero_fit((0, 0, 0), 0, face='grin', name='kid')
    bx = box((0, 0, 0), (.9, .6, .6), mat('cbox', (236, 236, 240), .4), .03); bx.parent = K['hips']; bx.location = (0, -.85, -.05)
    plane((0, -.31, .05), .7, .7 / kar, km, parent=bx)
    W = Walk(K, [(1.6, 2.6, 0), (.6, -1.6, 0)], 1.3, dur - .15)
    L = cam_light((0, -8, 3), (0, 3, 2), e=60)
    starts = [0, 1.35]; steps_in(W, [(1.35, dur)])

    def up(t):
        c, u = cut(t, starts)
        for i, P in enumerate(walkers):
            d = 1 if i == 0 else -1; P['root'].location.x = (-6 + 12 * i) + d * 1.1 * t; pose2(P, phase=t * 1.1 / stride(P) * math.pi + i, walk=1)
        if t < 1.3: K['root'].location = (1.6, 6, 0)
        else: W.apply(t, arms=(-1.3, -1.3, .15, .15))
        if c == 0: campath(u, [(0, (3.8, -9.5, 3.2), (0, 3, 2.6), 28), (1.35, (2.6, -8.0, 2.4), (0, 3, 2.3), 28)])
        else:
            frame_on(K, u, dur - 1.35, (-.5, -3.3, -.6), (-.6, -2.8, -.7), (30, 30), look=(0, 0, -.55))
        cam = bpy.context.scene.camera; aim(L, cam.location, (cam.location.x, cam.location.y + 4, 1.6))
    return up


def S_roof(dur, name_at=2.87):
    """rooftop fans under a huge moon -> closer, pointing at it, puzzled -> they turn to us and shout the name"""
    night2(moon_dir=(0, 1, .32)); ground()
    for i, (x, y, h) in enumerate([(-6, 4, 4.6), (0, 6, 5.2), (6, 4, 4.4), (-11, 12, 6), (10, 13, 6.4), (3, 18, 7), (-4, 16, 6.6)]):
        house(x, y, 0, wall=i, roof=i, seed=i, floors=2, h=h, w=5, d=4.4)
    string_lights((-8.5, 1.5, 4.2), (8.5, 1.5, 4.2), 30, sag=.8)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=9, location=(4, 60, 22)); mo = bpy.context.object; mo.data.materials.append(mat('bigmoon', (255, 246, 222), .5, emit=3.5, ecol=(255, 240, 200)))
    fans = []
    for i, (x, y, z) in enumerate([(-1.9, 5.9, 6.85), (-1.15, 6.1, 6.9), (-.4, 5.8, 6.9), (.4, 6.1, 6.9), (1.15, 5.8, 6.9), (1.9, 6.0, 6.85)]):
        P = crowd_member(i + 40, (x, y, z), math.pi + (.25 if x < 0 else -.25), s=.42, faces=('think', 'shout', 'wow'), face='think'); P['base'] = P['root'].rotation_euler.z; fans.append(P)
    starts = [0, 1.2, name_at - .12]

    def up(t):
        c, u = cut(t, starts)
        e = prog(t, name_at, name_at + .3)
        for i, P in enumerate(fans):
            P['root'].rotation_euler.z = P['base'] - math.pi * eio(prog(t, name_at - .1, name_at + .3))
            point_up = -2.6 if (i == 2 and t > 1.35) else -.3
            set_face(P, 'shout' if t > name_at else ('think' if t > 1.25 else 'wow'))
            pose2(P, arms=(lerp(-.3, -2.8, e), lerp(point_up, -2.7, e), .3 * e, .3 * e), head_pitch=-.3 * (1 - e), bob=.12 * e * abs(math.sin(t * 9 + i)))
        if c == 0: campath(u, [(0, (-.6, -10.5, 2.4), (0, 5, 6.4), 22), (1.2, (-.2, -9.4, 2.9), (0, 5, 6.6), 22)])
        elif c == 1: campath(u, [(0, (-5.0, .8, 7.6), (0, 8, 8.8), 24), (name_at - 1.32, (-4.4, 1.3, 7.7), (.4, 8, 8.8), 24)])
        else: frame_on(fans[2], u, dur - starts[2], (.6, -4.2, .1), (.5, -3.7, .1), (26, 28), look=(.4, 0, -.5))
    return up


def S_fans(dur, swap_at=1.78):
    """crowd at the billboard -> MOONBREON! banner drops -> front close-up of fans cheering"""
    night2(moon_dir=(.5, 1, .55)); ground(); street_set(7, 3, y0=-6, cars=False, lights=False)
    for x in (-1.8, 1.8): cyl((x, 3, 1.6), .1, 3.2, mat('iron', (40, 42, 50), .4))
    box((0, 3.05, 3.9), (5, .2, 2.3), mat('bboard', (32, 30, 40), .5), .05)
    um, uar = sign_mat('UMBREON VMAX', 110, fg=(235, 235, 240), bg=(50, 50, 64), border=None, emit=1.2); plane((0, 2.93, 3.9), 4.6, 4.6 / uar, um)
    card(A + 'c_moon_jp.png', (2.9, 2.9, 3.9), 2.0, emit=.6)
    mm, mar = sign_mat('MOONBREON!', 110, fg=(255, 222, 140), bg=(26, 22, 40), border=(214, 150, 52), emit=2.5)
    ban = plane((0, 2.85, 6.6), 4.8, 4.8 / mar, mm, name='banner')
    string_lights((-4, 2.8, 5.3), (4, 2.8, 5.3), 22, sag=.3)
    crowd = []
    for i, (x, y) in enumerate([(-1.8, .6), (-.6, 1.1), (.7, 1.0), (1.9, .5), (-2.8, -.4), (2.7, -.3), (-1.2, -.6), (1.3, -.7), (2.2, -1.3)]):
        P = crowd_member(i + 50, (x, y, 0), math.pi, faces=('wow', 'happy2', 'grin'), face='wow'); crowd.append(P)
    starts = [0, swap_at - .15, swap_at + .75]

    def up(t):
        c, u = cut(t, starts)
        sw = eo3(prog(t, swap_at, swap_at + .35)); ban.location = (0, 2.85, lerp(6.8, 3.9, sw))
        ch = prog(t, swap_at + .3, swap_at + .6)
        for i, P in enumerate(crowd):
            if c == 2: P['root'].rotation_euler.z = 0
            else: P['root'].rotation_euler.z = math.pi
            set_face(P, ['happy2', 'grin'][i % 2] if t > swap_at + .3 else 'wow')
            if c == 2: pose2(P, arms=((-2.7, -.3)[i % 2] + .25 * math.sin(t * 10 + i), (-.3, -2.7)[i % 2], .5, .5), bob=.14 * abs(math.sin(t * 9 + i)))
            else: pose2(P, arms=(lerp(-.2, -2.8, ch), lerp(-.2, -2.7, ch), .3 * ch, .3 * ch), bob=.14 * ch * abs(math.sin(t * 9 + i)))
        if c == 0: campath(u, [(0, (-1.5, -11.5, 2.4), (0, 3, 3.3), 30), (starts[1], (-.8, -10.5, 2.4), (0, 3, 3.4), 30)])
        elif c == 1: campath(u, [(0, (.8, -7.6, 2.2), (0, 3, 4.6), 30), (.9, (.6, -7.0, 2.2), (0, 3, 4.4), 30)])
        else: campath(u, [(0, (.3, -4.4, 3.0), (0, .4, 1.9), 26), (dur - starts[2], (.2, -3.9, 2.9), (0, .4, 1.95), 28)], dof=(5.0, 3.5))
    return up


def S_home(dur, pop_at=1.73):
    """living room: family on the sofa, kid with the batik gift -> close: the gift unfolds, the batik card rises"""
    room2(.5)
    box((0, 0, -.05), (12, 12, .1), mat('floorh', (170, 120, 80), .5), .02)
    box((0, 3.5, 2.5), (12, .2, 5), mat('wallh', (236, 216, 180), .7), .02)
    box((-2.6, 3.38, 2.5), (1.8, .1, 1.8), TRIMM(), .03); box((-2.6, 3.34, 2.5), (1.6, .06, 1.6), mat('nightwin', (50, 70, 150), .3, emit=1.8, ecol=(70, 100, 200)), .01)
    string_lights((-4, 3.35, 3.9), (4, 3.35, 3.9), 22, sag=.35)
    box((2.9, 3.3, 1.0), (1.6, .3, 2.0), mat('fire', (150, 80, 60), .6), .05); box((2.9, 3.1, .7), (.9, .1, .7), mat('flames', (255, 150, 60), .3, emit=8, ecol=(255, 130, 40)), .02)
    point((2.9, 2.6, 1.0), (255, 150, 70), e=120, r=.3)
    tree(1.3, 2.6, s=.9); box((-2.6, 2.6, .5), (2.4, .9, 1.0), mat('sofa', (160, 50, 56), .6), .15)
    fam = []
    for i, (x, y) in enumerate([(-3.1, 2.3), (-2.1, 2.3)]):
        P = crowd_member(60 + i, (x, y, .15), .1, s=.42, faces=('smile', 'happy2'), face='smile'); fam.append(P)
    K = hero_fit((-.6, .2, 0), .5, face='hope', name='kid', s=.42)
    bm = img_mat(batik_png(), 'batikgift', 0, .6, alpha=False)
    gr = empty((.15, -.3, 0)); gb = box((0, 0, .3), (.6, .6, .6), bm, .02, parent=gr); rib = box((0, 0, .31), (.62, .12, .62), mat('giftrib', (240, 190, 80), .25), .01, parent=gr)
    flaps = []
    for k in range(4):
        f = empty((0, 0, 0), parent=gr); f.rotation_euler = (0, 0, k * math.pi / 2)
        pv = empty((0, -.3, 0), parent=f); box((0, -.0, .3), (.6, .02, .6), bm, .005, parent=pv); flaps.append(pv)
    cd = card(A + 'c_b154.png', (.15, -.3, .5), .85, emit=.3, name='batikcard'); cd.scale = (.01, .01, .01)
    point((0, 0, 3.5), (255, 214, 160), e=320, r=.6); point((1, -3, 2), (255, 200, 160), e=140, r=1)
    starts = [0, 1.5]

    def up(t):
        c, u = cut(t, starts)
        op = eo3(prog(t, pop_at, pop_at + .45))
        gb.scale = (1, 1, max(.02, 1 - op)); gb.location.z = .3 * max(.02, 1 - op); rib.scale = gb.scale; rib.location.z = gb.location.z
        for pv in flaps: pv.rotation_euler = (-1.5 * op, 0, 0)
        sp = prog(t, pop_at + .1, pop_at + .6); k = max(.01, eback(min(1, sp * 1.2)))
        cd.scale = (k, k, k); cd.location = (.15, -.3, .35 + .55 * eback(sp) + .02 * math.sin(t * 5)); cd.rotation_euler = (math.pi / 2, 0, .1 * math.sin(t * 2))
        set_face(K, 'hope' if t < pop_at + .1 else 'wow')
        pose2(K, arms=(-1.3, -1.3, .1, .1), lean=.12, head_pitch=.15)
        for i, P in enumerate(fam): set_face(P, 'smile' if t < pop_at else 'happy2'); pose2(P, arms=(-.3, -.3 - .4 * (t > pop_at) * abs(math.sin(t * 6 + i)), 0, 0), head_yaw=.2)
        if c == 0: campath(u, [(0, (1.4, -4.4, 1.9), (-1.0, 1.2, 1.0), 26), (1.5, (1.0, -4.0, 1.8), (-.9, 1.0, 1.0), 26)], dof=(4.6, 4))
        else: campath(u, [(0, (.9, -2.4, 1.2), (.1, -.2, .85), 38), (dur - 1.5, (.7, -2.0, 1.2), (.15, -.3, 1.0), 40)], dof=(2.2, 2.8))
    return up


def S_cheer(dur):
    """low-angle group in batik shirts jumping -> main kid close, jumping too"""
    night2(moon_dir=(-.4, 1, .5)); ground(); street_set(9, 2, y0=4, cars=False)
    tree(0, 5, s=2.0); bunting((-5, 3, 4.5), (5, 3, 4.5), 20, .6); string_lights((-5, 3.2, 4.0), (5, 3.2, 4.0), 26, .6)
    sh = batik_png(); C = []
    for i, (x, y) in enumerate([(-2.6, 2.2), (-1.4, 1.6), (0, 1.4), (1.4, 1.6), (2.6, 2.2), (-3.4, 3.6), (3.4, 3.6), (-.7, .2), (.8, .3)]):
        P = r6((x, y, 0), (.3 if x < 0 else -.3) * (1 if abs(x) > .5 else 0), shirt=(120, 70, 40), shirt_img=sh, hat=['hair', 'spiky', 'santa', 'bun', 'cap'][i % 5], hat_col=(200, 40, 50),
               hair_col=HAIRS[i % 5], skin=SKINS[i % 4], face='happy2', name=f'b{i}'); C.append(P)
    K = hero_fit((0, -1.2, 0), 0, face='happy2', name='kid')
    starts = [0, .95]

    def up(t):
        c, u = cut(t, starts)
        for i, P in enumerate(C + [K]):
            j = abs(math.sin(t * 8 + i * 1.1)); pose2(P, arms=(-2.8, -2.6 + .3 * j, .35, .35), hop=.25 * j)
        set_face(K, 'happy2')
        if c == 0: campath(u, [(0, (0, -9.5, .9), (0, 3, 2.8), 24), (.95, (.4, -8.8, .9), (0, 3, 2.9), 24)])
        else: campath(u, [(0, (.6, -3.6, 1.0), (0, -1.2, 2.0), 30), (dur - .95, (.5, -3.3, 1.0), (0, -1.2, 2.1), 32)], dof=(2.5, 3))
    return up


def S_tree4(dur):
    """four gifts pop under the town tree -> the main kid turns to us: which one would you pick?"""
    night2(moon_dir=(.5, 1, .5)); ground(); street_set(11, 2, y0=5, cars=False)
    tree(0, 2.6, s=1.6); string_lights((-5, 4.5, 3.6), (5, 4.5, 3.6), 24, .5); snowman(-3.6, 1.6, .8); snowman(3.7, 1.9, .7)
    cards = ['c_mew_ka.png', 'c_snor_ka.png', 'c_moon_jp.png', 'c_b154.png']; G = []
    for i, x in enumerate([-1.65, -.55, .55, 1.65]):
        y = .6 + (.3 if i in (0, 3) else 0)
        g, lid = gift(x, y, 0, s=.7, col=[(200, 34, 44), (230, 180, 70), (90, 140, 210), (200, 34, 44)][i], name=f'g{i}')
        cd = card(A + cards[i], (x, .6, .9), .78, emit=.35, name=f'cd{i}'); cd.scale = (.01, .01, .01); G.append((lid, cd, x, y))
    K = hero_fit((2.5, -.8, 0), math.pi, name='kid', face='wow')
    L = cam_light((0, -8, 3), (0, 1, 1.5), e=60)
    starts = [0, 1.1]

    def up(t):
        c, u = cut(t, starts)
        for i, (lid, cd, x, y) in enumerate(G):
            a = prog(t, .15 + i * .2, .55 + i * .2); lo = eo3(a)
            lid.location = (.4 * lo * (1 if x > 0 else -1), 0, .59 + .9 * lo); lid.rotation_euler = (.5 * lo, .7 * lo * (1 if x > 0 else -1), 0)
            k = max(.01, eback(a)); cd.scale = (k, k, k); cd.location = (x, y - .05, .7 + .55 * eback(a) + .02 * math.sin(t * 3 + i)); cd.rotation_euler = (math.pi / 2, 0, .1 * math.sin(t * 2 + i))
        turn = eio(prog(t, 1.3, 1.8)); K['root'].rotation_euler.z = lerp(math.pi, -.35, turn)
        set_face(K, 'wow' if t < 1.6 else ('hope' if t < 2.6 else 'cheeky'))
        pose2(K, arms=(-.2, lerp(-.2, -1.5, eio(prog(t, 1.9, 2.3))), 0, .5 * turn), head_yaw=.1 * math.sin(t * 2))
        if c == 0: campath(u, [(0, (0, -7.5, 1.6), (0, 1, 1.4), 28), (1.1, (.2, -6.3, 1.5), (0, 1, 1.4), 28)])
        else:
            p = K['root'].location; campath(u, [(0, (p.x - .9, p.y - 2.6, 1.6), (p.x - .2, p.y, 1.85), 32), (dur - 1.1, (p.x - .8, p.y - 2.2, 1.6), (p.x - .2, p.y, 1.9), 34)], dof=(2.5, 2.8))
        cam = bpy.context.scene.camera; aim(L, cam.location, (K['root'].location.x, K['root'].location.y, 1.8))
    return up


SHOTS = dict(hook=S_hook, letter=S_letter, cinema=S_cinema, feast=S_feast, shop=S_shop, tokens=S_tokens, roof=S_roof, fans=S_fans, home=S_home, cheer=S_cheer, tree4=S_tree4)

if __name__ == '__main__':
    name, dur = sys.argv[1], float(sys.argv[2]); budget = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
    kw = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    still = os.environ.get('STILL'); T0 = time.time()
    reset((432, 768), spp=int(os.environ.get('SPP', '3')))
    up = SHOTS[name](dur, **kw); no_emit_sampling()
    od = os.environ.get('ITT_OUT', '.') + f'/r2_{name}'; os.makedirs(od, exist_ok=True)
    json.dump(EV, open(f'{od}/events.json', 'w'))
    frames = [float(x) for x in still.split(',')] if still else [i / FPS for i in range(int(math.ceil((dur + .4) * FPS)) + 1)]
    for k, t in enumerate(frames):
        p = f'{od}/b_{int(round(t * FPS)):04d}.jpg' if not still else f'{od}/still_{k}.jpg'
        if os.path.exists(p) and not still: continue
        if time.time() - T0 > budget: print('BUDGET STOP'); break
        up(t); render(p)
    print('DONE', name, round(time.time() - T0, 1))
