import cv2, numpy as np
im = cv2.imread('/tmp/srm/saya_x4.png')
im = cv2.fastNlMeansDenoisingColored(im, None, 2, 2, 7, 21)            # clean JPEG blocks
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB); L, A, B = cv2.split(lab)
L = cv2.createCLAHE(clipLimit=1.05, tileGridSize=(8, 8)).apply(L)        # local contrast, like a clean sensor
A = cv2.addWeighted(A, .9, np.full_like(A, 128), .1, 0)                 # tame the red cast a little
lab = cv2.merge([L, A, B]); im = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32) / 255
# filmic tone curve + soft highlight roll-off
im = np.clip(im, 0, 1); im = im * im * (3 - 2 * im) * .35 + im * .65
# detail: two-scale sharpening (fine texture + mid clarity)
b1 = cv2.GaussianBlur(im, (0, 0), 1.0); b2 = cv2.GaussianBlur(im, (0, 0), 6)
im = im + (im - b1) * .45 + (im - b2) * .12
# skin: slightly warmer, cleaner whites
im = im * np.array([.97, 1.0, 1.03], np.float32)                        # BGR
im = np.clip(im, 0, 1)
rng = np.random.default_rng(3); g = cv2.GaussianBlur(rng.normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), .6)
im = np.clip(im + g[..., None] * .012, 0, 1)   # fine sensor grain
cv2.imwrite('/tmp/srm/saya_hd.png', (im * 255).astype(np.uint8))
o = cv2.imread('/tmp/srm/saya_src.jpg'); o = cv2.resize(o, (900, 900), interpolation=cv2.INTER_CUBIC)
cmp = np.concatenate([o[60:560, 200:600], (im * 255).astype(np.uint8)[60:560, 200:600]], 1)
cv2.imwrite('/tmp/srm/cmp.jpg', cmp)
