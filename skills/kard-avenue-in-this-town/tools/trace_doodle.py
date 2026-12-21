"""trace_doodle.py - mask a drawn figure on a flat card background (e.g. Ooyama's self-portrait in the info box).

python3 trace_doodle.py CARD.png x0,y0,x1,y1 OUT.npy [--thr 60] [--bg x0,y0,x1,y1]
Pixels in the box whose colour differs from the flat background (median of --bg, default a strip above the box)
by > thr; closed, then only the largest shape is kept (drops nearby handwriting). Saves a float mask the size of
the card (pixel coords of the source scan). Used by dvn_worlds.S_dex (portrait lift). Writes OUT_preview.png.
"""
import sys, numpy as np, cv2
from PIL import Image
a = sys.argv; im = np.asarray(Image.open(a[1]).convert('RGB')).astype(np.float32); H, W = im.shape[:2]
x0, y0, x1, y1 = [int(v) for v in a[2].split(',')]; out = a[3]
thr = float(a[a.index('--thr') + 1]) if '--thr' in a else 60
bx = [int(v) for v in a[a.index('--bg') + 1].split(',')] if '--bg' in a else [x0, max(0, y0 - 22), x1, max(1, y0 - 4)]
bg = np.median(im[bx[1]:bx[3], bx[0]:bx[2]].reshape(-1, 3), 0)
mk = (np.linalg.norm(im[y0:y1, x0:x1] - bg, axis=-1) > thr).astype(np.uint8)
mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
cs, _ = cv2.findContours(mk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); f = np.zeros_like(mk); cv2.drawContours(f, cs, -1, 1, -1)
f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(f, 8); f = (lab == 1 + np.argmax(st[1:, 4])).astype(np.float32)
full = np.zeros((H, W), np.float32); full[y0:y1, x0:x1] = cv2.GaussianBlur(f, (0, 0), .8); np.save(out, full)
v = im * .3; v[full > .5] = im[full > .5]; Image.fromarray(v[max(0, y0 - 40):y1 + 40, max(0, x0 - 40):x1 + 40].astype(np.uint8)).save(out.rsplit('.', 1)[0] + '_preview.png')
print('ok', int((full > .5).sum()))
