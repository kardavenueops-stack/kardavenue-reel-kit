"""cutout_person.py - artist photo -> clean RGBA cut-out for chapter cards / popout / trio panels.

python3 cutout_person.py PHOTO OUT.png [--max 1600] [--keep-largest] [--kill x0,y0,x1,y1 ...]
rembg isnet-general-use + alpha matting, then (optional) keep only the largest connected body and zero any
--kill boxes (pixel coords) where background art survived. A PNG that already has transparency is copied as is.
Small photos (< 900 px tall): run upscale_edsr.py first. Busy backgrounds with props (e.g. Egawa holding a
plush in front of a painted wall): trace the prop with tools/trace_sam.py-style point prompts and max() it into the
alpha (see examples/dvn1/fix_eg.py + sam_fig.py). Always check on a green preview before use.
"""
import sys, numpy as np, cv2
from PIL import Image
a = sys.argv; src, out = a[1], a[2]
mx = int(a[a.index('--max') + 1]) if '--max' in a else 1600
im = Image.open(src)
if im.mode == 'RGBA' and np.asarray(im)[..., 3].min() < 10:
    im.save(out); print('already transparent'); sys.exit()
from rembg import remove, new_session
im = im.convert('RGB')
if im.height > mx: im = im.resize((int(im.width * mx / im.height), mx), Image.LANCZOS)
o = np.asarray(remove(im, session=new_session('isnet-general-use'), alpha_matting=True, alpha_matting_foreground_threshold=240,
                      alpha_matting_background_threshold=10, alpha_matting_erode_size=10)).copy()
al = o[..., 3]
if '--keep-largest' in a:
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 60).astype(np.uint8), 8)
    big = 1 + np.argmax(st[1:, 4]); keep = cv2.dilate((lab == big).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    al[~keep] = 0
i = 3
while '--kill' in a[i:]:
    j = a.index('--kill', i); x0, y0, x1, y1 = [int(v) for v in a[j + 1].split(',')]; al[y0:y1, x0:x1] = 0; i = j + 2
o[..., 3] = al; Image.fromarray(o).save(out)
g = Image.new('RGB', (o.shape[1], o.shape[0]), (30, 140, 60)); p = Image.fromarray(o); g.paste(p, (0, 0), p)
g.save(out.rsplit('.', 1)[0] + '_preview.jpg'); print(out, o.shape)
