"""post.py - Blender 24 fps renders -> 30 fps engine frames (1080x1920): upscale, grade, 2D snow, bubbles/hearts, credit footer.
python3 post.py NAME   (run in the video's work folder; reads reel.json (or env REEL) for dur + world kwargs;
Blender frames from $ITT_OUT/r2_NAME or r_NAME (default: current folder); writes w_NAME/)"""
import sys, os, json, math, glob, shutil
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # toy3d.py sits next to this file; worlds.py comes from work/ (cwd)
sys.path.insert(1, os.getcwd())
from worlds import W, H, footer, put_rgba, screen
from toy3d import snowfall, bubble_tex, label_tex

FOOT = {'hook': ('WISHLIST NATAL 2026', 'KARD AVENUE · CHRISTMAS EDITION', 1), 'letter': ('DEAR SANTA,', 'WISHLIST NATAL 2026', 0),
        'cinema': ('JEPANG · 1999', 'FILM POKÉMON KEDUA DI BIOSKOP', 1), 'bmew': ('ANCIENT MEW (JP)', 'DI DALAM BUKU FILM · 1999', 0),
        'feast': ('HUNGRY SNORLAX (JP)', 'SNORLAX GEMBUL · PROMO 1997', 0), 'shop': ('JEPANG · DESEMBER 1997', 'BONUS UNTUK PEMBELI NINTENDO 64', 1),
        'bsnor': ('HUNGRY SNORLAX (JP)', '10 DES 1997 – 31 JAN 1998', 0), 'tokens': ('TOKEN MAKANAN', 'IKUT DI DALAM BUKLET · 1997', 0),
        'roof': ('MOONBREON', 'JULUKAN DARI PARA FANS', 1), 'fans': ('BUKAN NAMA RESMI', 'NAMA DARI KOLEKTOR YANG JATUH CINTA', 1),
        'home': ('PIKACHU BERKEMEJA BATIK', 'EKSKLUSIF INDONESIA', 0), 'cheer': ('KADO NATAL YANG "KITA" BANGET', 'SELAMAT NATAL DARI KARD AVENUE', 1),
        'tree4': ('PILIH SATU', 'TULIS DI KOMEN', 1)}


def eback(x, s=1.70158): x = min(max(x, 0), 1) - 1; return x * x * ((s + 1) * x + s) + 1


def bubble(c, text, cx, cy, t, t0, size=60, out=None):
    if t < t0: return c
    k = eback(min(1, (t - t0) / .35))
    if out is not None and t > out: k *= max(0., 1 - (t - out) / .2)
    if k <= .02: return c
    return put_rgba(c, bubble_tex(text, size), cx, cy - 20 * (1 - k), min(1, k), max(.05, k))


def heart(sz=90):
    im = np.zeros((sz, sz, 4), np.float32); r = sz * .26
    col = (.86, .16, .2, 1.)
    cv2.circle(im, (int(sz * .32), int(sz * .36)), int(r), col, -1, cv2.LINE_AA); cv2.circle(im, (int(sz * .68), int(sz * .36)), int(r), col, -1, cv2.LINE_AA)
    cv2.fillConvexPoly(im, np.int32([[int(sz * .08), int(sz * .44)], [int(sz * .92), int(sz * .44)], [sz // 2, int(sz * .9)]]), col, cv2.LINE_AA)
    return im


def main(name):
    cfg = json.load(open(os.environ.get('REEL', 'reel.json')))
    s = [x for x in cfg['scenes'] if x.get('frames', '') == '../w_' + name][0]; dur = s['dur']; kw = s.get('world', {})
    RB = os.environ.get('ITT_OUT', '.'); RD = f'{RB}/r2_{name}' if os.path.isdir(f'{RB}/r2_{name}') else f'{RB}/r_{name}'
    src = sorted(glob.glob(f'{RD}/b_*.jpg')); last = int(src[-1][-8:-4])
    od = f'w_{name}'
    if os.path.isdir(od): shutil.rmtree(od)
    os.makedirs(od)
    l1, l2, snow = FOOT[name]
    vig = (1 - .35 * np.clip(((np.mgrid[0:H, 0:W][1] - W / 2) / (W * .8)) ** 2 + ((np.mgrid[0:H, 0:W][0] - H * .45) / (H * .8)) ** 2, 0, 1))[..., None].astype(np.float32)
    band = (np.clip((np.arange(H) - 1580) / 260, 0, 1) ** 1.4)[:, None, None].astype(np.float32)
    ht = heart()
    for i in range(int(round(dur * 30)) + 15):
        t = i / 30.; j = min(last, int(round(t * 24)))
        im = cv2.imread(f'{RD}/b_{j:04d}.jpg')
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        bl = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.45, bl, -.45, 0)
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        if snow: im = snowfall(im, t, .8)
        c = im.astype(np.float32) / 255
        # gentle bloom on highlights
        hi = np.clip(c - .72, 0, 1); hb = cv2.resize(cv2.GaussianBlur(cv2.resize(hi, (W // 4, H // 4)), (0, 0), 6), (W, H))
        c = screen(c, hb * np.array([1., .85, .6], np.float32), .9)
        c = c * vig; c = c * (1 - .5 * band)
        if name == 'roof':
            na = kw.get('name_at', 2.87)
            for k_, (x, y) in enumerate([(380, 520), (600, 460), (800, 540)]):
                if t < na: c = bubble(c, '?', x, y, t, 1.3 + k_ * .2, 70, out=na - .15)
            for k_, (x, y) in enumerate([(230, 600), (540, 470), (850, 600)]):
                if t >= na: c = bubble(c, 'MOONBREON!', x, y, t, na + k_ * .08, 40)
        if name == 'fans':
            sa = kw.get('swap_at', 1.78); rng = np.random.default_rng(9)
            for k_ in range(12):
                t0 = sa + .3 + k_ * .2; xx = rng.uniform(120, 960); sc = .7 + .5 * rng.random()
                if t < t0: continue
                u = t - t0; y = 1350 - u * 420
                if y > 260: c = put_rgba(c, ht, xx + 25 * math.sin(u * 4 + k_), y, max(0., 1 - u / 2.2), sc)
        if name == 'tree4': c = bubble(c, '?', 820, 470, t, 1.9, 80)
        c = footer(c, l1, l2)
        cv2.imwrite(f'{od}/f_{i:04d}.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('post', name, i + 1)


if __name__ == '__main__':
    for n in sys.argv[1:]: main(n)
