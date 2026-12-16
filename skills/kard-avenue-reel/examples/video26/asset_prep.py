"""asset_prep.py - Video 26 asset preparation (the one-off steps run during the build, written out as one script).

Run from the work folder (next to assets/):  python3 asset_prep.py SRC_DIR BATIK_DIR
  SRC_DIR   = unzipped Nintendo_Pokemon_Indonesia_Assets/ (user upload)
  BATIK_DIR = unzipped "Pikachu Batik/" (1.png 2.png 3.png 4.png = 101, 154, 155, 190/SV-P)
Steps 1-5 need only opencv/numpy/Pillow. Step 6 (EDSR x4) runs tools/upscale_edsr.py in a separate venv
(opencv-contrib-python-headless==4.10.0.84, model EDSR_x4.pb from
https://raw.githubusercontent.com/Saafke/EDSR_Tensorflow/master/models/EDSR_x4.pb), see README.
Step 7 must run after step 6.
"""
import sys, os, subprocess
import numpy as np, cv2
from PIL import Image

SRC, BATIK = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
A = 'assets/'
os.makedirs(A, exist_ok=True)

# 1. convert to RGBA PNG with working names
NAMES = {'01_SwitchPikachuEevee_full_bundle.jpg': 'sw_bundle.png', '02_SwitchPikachuEevee_console_back_2018global.png': 'sw_back.png',
         '03_SwitchPikachuEevee_JoyCon_2018global.png': 'sw_joycon.png', '04_SwitchPikachuEevee_dock_2018global.png': 'sw_dock.png',
         '05_SwitchPikachuEevee_box.jpg': 'sw_box_raw.png', '06_LetsGoPikachu_boxart.png': 'lgp_box.png', '06b_LetsGoPikachuEevee_keyart_bonus.jpg': 'lg_key.png',
         '07_Switch2_console_front.webp': 'sw2.png', '12_Lifestyle_Switch2_TV.webp': 'sw2_life.png', '18_Logo_NintendoSwitch.png': 'logo_switch.png',
         '20_Logo_Pokemon.png': 'logo_pokemon.png', '1600.jpg': 'c_eevee_class.png', 'JP_138SM-P.webp': 'c_eevee_poncho.png', 'pikaa.jpg': 'c_pika_taipei.png'}
for a, b in NAMES.items():
    Image.open(SRC + a).convert('RGBA').save(A + b)
for i, n in enumerate(['101', '154', '155', '190'], 1):
    Image.open(f'{BATIK}{i}.png').convert('RGBA').save(f'{A}c_batik_{n}.png')


def round_mask(h, w, frac=.045, ss=4):
    """card-corner mask, radius = frac * width, anti-aliased by supersampling"""
    r = int(w * frac) * ss; m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.rectangle(m, (r, 0), (w * ss - 1 - r, h * ss - 1), 255, -1); cv2.rectangle(m, (0, r), (w * ss - 1, h * ss - 1 - r), 255, -1)
    for x, y in [(r, r), (w * ss - 1 - r, r), (r, h * ss - 1 - r), (w * ss - 1 - r, h * ss - 1 - r)]: cv2.circle(m, (x, y), r, 255, -1)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)


# 2. Eevee cards: crop the white scan border, rounded corners (4.5 % of width). A white flood-fill was tried first
#    and rejected: it ate the cards' white/silver interior.
for a, b in [('1600.jpg', 'c_eevee_class.png'), ('JP_138SM-P.webp', 'c_eevee_poncho.png')]:
    im = np.array(Image.open(SRC + a).convert('RGB')); ys, xs = np.where(im.astype(int).sum(2) < 720)
    im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(np.dstack([im, round_mask(*im.shape[:2])])).save(A + b)

# 3. Taipei's Pikachu: the scan is a square crop -> rounded corners at 4.8 % of width (user: modern cards are rounded)
im = np.array(Image.open(A + 'c_pika_taipei.png').convert('RGBA')); im[..., 3] = round_mask(*im.shape[:2], frac=.048)
Image.fromarray(im).save(A + 'c_pika_taipei.png')

# 4. white Switch logo (icon + wordmark only, red square removed)
im = np.array(Image.open(A + 'logo_switch.png').convert('RGBA')).astype(float)
a = (np.clip((im[..., 1] - 60) / 150, 0, 1) * 255).astype(np.uint8)
out = np.zeros(im.shape, np.uint8); out[..., :3] = 250; out[..., 3] = a
ys, xs = np.where(a > 20); Image.fromarray(out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]).save(A + 'logo_switch_w.png')

# 5. box: cut out of the white studio background (sw_box.png, 836 x 600). Non-white OR saturated pixels -> convex hull
#    (excludes the light-grey floor shadow; a plain floodfill left holes in the box's white panels).
raw = cv2.imread(A + 'sw_box_raw.png', cv2.IMREAD_UNCHANGED)[..., :3]; s = raw.astype(int)
nonw = (((s.sum(2) < 560) | ((s.max(2) - s.min(2)) > 40))).astype(np.uint8)
nonw = cv2.morphologyEx(nonw, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
cs, _ = cv2.findContours(nonw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
hull = cv2.convexHull(np.vstack([c for c in cs if cv2.contourArea(c) > 200]))
m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [hull], 255); m = cv2.erode(m, np.ones((3, 3), np.uint8)); m = cv2.GaussianBlur(m, (3, 3), 0)
x, y, w, h = cv2.boundingRect(hull); cv2.imwrite(A + 'sw_box.png', np.dstack([raw, m])[y:y + h, x:x + w])

# 6. EDSR x4 (separate venv, ~5 min per image on 2 CPUs) -> sw_box_x4, sw_dock_x4, sw_back_x4, sw_joycon_x4
if len(sys.argv) > 4:
    venv_py, tool, model = sys.argv[3], sys.argv[4], sys.argv[5]
    for f in ['sw_box', 'sw_dock', 'sw_back', 'sw_joycon']:
        subprocess.run([venv_py, '-I', tool, A + f + '.png', A + f + '_x4.png', model], check=True)

# 7. after EDSR: retrace the box mask on the full x4 image (anti-aliased polygon, 2x supersampled) - the first mask,
#    traced small and scaled up, looked gritty in shot 15 ("perhalus"); then flatten the x4 renders on #111 for
#    the 'photo'/'evid' worlds (they read RGB only).
if os.path.exists(A + 'sw_box_x4.png'):
    up = cv2.imread(A + 'sw_box_x4.png', cv2.IMREAD_UNCHANGED); rgb = up[..., :3].astype(int)
    nonw = ((rgb.sum(2) < 560) | ((rgb.max(2) - rgb.min(2)) > 40)).astype(np.uint8)
    nonw = cv2.morphologyEx(nonw, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    cs, _ = cv2.findContours(nonw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = cv2.approxPolyDP(cv2.convexHull(np.vstack([c for c in cs if cv2.contourArea(c) > 2000])), 3, True)
    m = np.zeros((up.shape[0] * 2, up.shape[1] * 2), np.uint8); cv2.fillPoly(m, [(hull * 2).astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (up.shape[1], up.shape[0]), interpolation=cv2.INTER_AREA)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 1.2); up[..., 3] = m
    cv2.imwrite(A + 'sw_box_x4.png', up)
    for f in ['sw_dock', 'sw_back', 'sw_joycon', 'sw_box']:
        im = Image.open(A + f + '_x4.png'); bg = Image.new('RGB', im.size, (17, 17, 17)); bg.paste(im, (0, 0), im)
        bg.save(A + f + '_ph.jpg', quality=94)
print('assets ready')
