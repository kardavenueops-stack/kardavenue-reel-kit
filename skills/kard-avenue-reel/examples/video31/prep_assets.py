"""prep_assets.py - Video 31 asset prep (these steps were run inline during the build; collected here).
Run from work/ with the user's zip unpacked to RAW (default ../raw/Asset) and the forum screenshot at assets/forum_raw.png.
  1. every image -> assets/aNN.png (RGBA)
  2. cards -> assets/cNN.png: square scan corners rounded (r = 4.5% of width), white margins trimmed on the
     2022-2025 promo images, scans under 1000 px upscaled to 1400 px tall + light unsharp (close-ups)
  3. Delibird coin -> assets/c14.png (circular crop, 900 px)
  4. forum post -> assets/forum_c.png (crop of the Elite Fourum reply, username + avatar blurred, 2x + sharpen)
  5. country shapes -> assets/world110.json (needs geopandas<1, which bundles naturalearth_lowres; one-off)
"""
import cv2, glob, os, sys, json, numpy as np
from PIL import Image
RAW = sys.argv[1] if len(sys.argv) > 1 else '../raw/Asset/'
os.makedirs('assets', exist_ok=True)

for f in sorted(glob.glob(RAW + '*')):
    b = os.path.basename(f)
    if '(1)' in b: continue
    Image.open(f).convert('RGBA').save('assets/a' + b.split('_')[0] + '.png')


def round_card(k, r=.045, white_cut=False):
    im = np.asarray(Image.open(f'assets/a{k}.png').convert('RGBA')).copy(); h, w = im.shape[:2]
    if white_cut:
        ys, xs = np.where(im[..., :3].mean(2) < 235); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = im.shape[:2]
    R = int(r * w); a = np.zeros((h, w), np.uint8)
    cv2.rectangle(a, (R, 0), (w - R - 1, h - 1), 255, -1); cv2.rectangle(a, (0, R), (w - 1, h - R - 1), 255, -1)
    for cx, cy in [(R, R), (w - R - 1, R), (R, h - R - 1), (w - R - 1, h - R - 1)]: cv2.circle(a, (cx, cy), R, 255, -1, cv2.LINE_AA)
    im[..., 3] = np.minimum(im[..., 3], a)
    if h < 1000:
        s = 1400 / h; im = cv2.resize(im, (int(w * s), 1400), interpolation=cv2.INTER_CUBIC)
        b = cv2.GaussianBlur(im[..., :3], (0, 0), 1.2); im[..., :3] = np.clip(im[..., :3].astype(np.float32) * 1.5 - b * .5, 0, 255).astype(np.uint8)
    Image.fromarray(im).save(f'assets/c{k}.png')


for k in ['01', '01b', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11']: round_card(k)
for k in ['15', '16', '17', '18', '19', '21', '22', '23']: round_card(k, white_cut=True)

im = np.asarray(Image.open('assets/a14.png').convert('RGBA')).copy(); h, w = im.shape[:2]
a = np.zeros((h, w), np.uint8); cv2.circle(a, (w // 2, h // 2), min(w, h) // 2 - 4, 255, -1, cv2.LINE_AA); im[..., 3] = a
Image.fromarray(cv2.resize(im, (900, 900), interpolation=cv2.INTER_CUBIC)).save('assets/c14.png')

if os.path.exists('assets/forum_raw.png'):
    im = cv2.imread('assets/forum_raw.png'); s = im.shape[1] / 2420
    c = im[int(700 * s):int(930 * s), int(640 * s):int(1790 * s)].copy()
    for (x0, y0, x1, y1) in [(0, 0, 330, 112), (0, 0, 132, 150)]: c[y0:y1, x0:x1] = cv2.GaussianBlur(c[y0:y1, x0:x1], (0, 0), 14)
    c = cv2.resize(c, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(c, (0, 0), 1.2)
    cv2.imwrite('assets/forum_c.png', cv2.addWeighted(c, 1.5, b, -.5, 0))   # marker box for "my old childhood binder": [262, 312, 812, 358]

if not os.path.exists('assets/world110.json'):
    import geopandas as gpd, warnings; warnings.filterwarnings('ignore')
    wd = gpd.read_file(gpd.datasets.get_path('naturalearth_lowres')); out = {}
    for _, r in wd.iterrows():
        g = r.geometry; polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
        out[r['name']] = [[[[round(p[0], 2), round(p[1], 2)] for p in pl.exterior.coords]] for pl in polys]
    json.dump(out, open('assets/world110.json', 'w'))
