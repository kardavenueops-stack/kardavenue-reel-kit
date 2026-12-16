"""prep_assets.py - Video 27 asset prep (run inside work/assets, originals in ../in_cards/v27_pikachu/).
1) Rounded-corner alpha (r = 4.3% of width, 4x supersampled) on square-cornered scans; scans that already have alpha are kept.
   (A white flood-fill from the corners was tried first and rejected: it bit into silver card borders.)
2) _hd copies: 2x Lanczos + light unsharp mask, for macro shots.
3) _k.jpg copies: hd composited on #0a0a0a, for S_photo / photo_frame (cv2.imread drops alpha, corners would turn white)."""
import cv2, numpy as np, os
from PIL import Image, ImageFilter
SRC = '../../in_cards/v27_pikachu/'
def rounded(dst, srcf):
    im = np.asarray(Image.open(srcf).convert('RGBA')).copy(); h, w = im.shape[:2]
    if im[..., 3].min() < 250: Image.fromarray(im).save(dst); return
    S = 4; R = int(round(.043 * w)) * S; m = np.zeros((h * S, w * S), np.uint8)
    cv2.rectangle(m, (R, 0), (w * S - R, h * S), 255, -1); cv2.rectangle(m, (0, R), (w * S, h * S - R), 255, -1)
    for cx, cy in [(R, R), (w * S - R, R), (R, h * S - R), (w * S - R, h * S - R)]: cv2.circle(m, (cx, cy), R, 255, -1)
    im[..., 3] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA); Image.fromarray(im).save(dst)
for f in sorted(os.listdir(SRC)): rounded(f, SRC + f)
rounded('04_detective_098SVP_hires.png', '../../in_aset/Aset/detective-pikachu-returns-05.webp')
HD = ['01_mcd_020MP', '02_sv_001SVP', '03_151ar_173', '04_detective_098SVP_hires', '05_pikachuex_sar_M2a234', '30_batik_154SVP']
for f in HD:
    im = Image.open(f + '.png'); up = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    rgb = up.convert('RGB').filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    Image.merge('RGBA', (*rgb.split(), up.split()[3])).save(f + '_hd.png')
for f in [x + '_hd' for x in HD if x != '04_detective_098SVP_hires'] + ['54_switch_oled_scarlet_violet']:
    im = Image.open(f + '.png').convert('RGBA'); bg = Image.new('RGBA', im.size, (10, 10, 10, 255)); bg.alpha_composite(im)
    bg.convert('RGB').save(f + '_k.jpg', quality=95)
# box arts from the user's Aset.zip were white-trimmed and saved as 50_box_scarlet, 51_box_violet, 52_box_detective_returns_EN,
# 52b_box_detective_returns_JP, 53_detective_returns_JP_bundle, 54_switch_oled_scarlet_violet (white bg -> transparent via corner flood-fill).
