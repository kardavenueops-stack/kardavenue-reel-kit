import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bt2 import *
from shots import A
from shots2 import street_set, no_emit_sampling
reset((1080, 1920), 10)
night2(moon_dir=(-.5, 1, .55)); ground(); street_set(3, 3, y0=2, cars=True)
tree(0, 6.5, s=2.1)
string_lights((-5, 4.5, 4.2), (5, 4.5, 4.2), 26, .7); bunting((-5, 4.2, 4.9), (5, 4.2, 4.9), 18, .5)
# four wishlist cards fanned behind the kid, hero (Ancient Mew) straight and highest
cards = [('c_snor_ka.png', -2.25, 3.3, 2.1, .28), ('c_b154.png', 2.25, 3.3, 2.1, -.28), ('c_mew_ka.png', -.9, 3.85, 2.45, .08), ('c_moon_jp.png', .9, 3.85, 2.45, -.08)]
for i, (p, x, z, h, r) in enumerate(cards):
    c = card(A + p, (x, .6 + abs(x) * .25 - (i >= 2) * .1, z), h, rot=(math.pi / 2, 0, r * .6), emit=.9, name=f'cv{i}'); c.rotation_euler = (math.pi / 2 - .05, r, 0)
    point((x, .9, z), (255, 220, 160), e=50, r=.6)
K = hero_fit((0, 0, 0), 0, face='grin', name='kid')
g, lid = gift(0, 0, 0, s=.62, col=(200, 34, 44)); g.parent = K['hips']; g.location = (0, -.85, -.05)
pose2(K, arms=(-1.25, -1.25, .12, .12), head_yaw=.0)
for i, (x, y) in enumerate([(-4.2, 3.4), (4.3, 3.2)]):
    P = crowd_member(i + 70, (x, y, 0), (.4 if x < 0 else -.4), face=['happy2', 'grin', 'wow', 'smile'][i]); pose2(P, arms=(-2.6, -.4, .3, .1))
snowman(-1.9, -.6, .55); gift(1.6, -.7, 0, s=.5, col=(90, 140, 210)); gift(2.1, -.3, 0, s=.38, col=(230, 180, 70))
cl, tg = (0, -10.2, 1.7), (0, 1.5, 2.15)
camera(cl, tg, lens=31); cam_light(cl, (0, 0, 1.8), e=90)
no_emit_sampling()
render(os.environ.get('ITT_OUT', '.') + '/cover_bg.jpg')
