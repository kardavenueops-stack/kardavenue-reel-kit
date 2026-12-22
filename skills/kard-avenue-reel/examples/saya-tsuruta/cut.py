import cv2, numpy as np
im = cv2.imread('/tmp/v30/assets/saya.png'); h, w = im.shape[:2]
m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
# definite bg: left tree strip, right wall, top corners
m[:, :120] = cv2.GC_BGD; m[:, 690:] = cv2.GC_BGD; m[:60, :200] = cv2.GC_BGD; m[:60, 520:] = cv2.GC_BGD
m[:330, 520:] = cv2.GC_BGD; m[:300, :200] = cv2.GC_BGD
# probable fg: body region
cv2.ellipse(m, (345, 230), (120, 190), 0, 0, 360, cv2.GC_PR_FGD, -1)
cv2.rectangle(m, (190, 360), (640, 720), cv2.GC_PR_FGD, -1)
# definite fg: face + torso centre
cv2.ellipse(m, (345, 215), (70, 100), 0, 0, 360, cv2.GC_FGD, -1)
cv2.rectangle(m, (260, 380), (520, 700), cv2.GC_FGD, -1)
cv2.rectangle(m, (280, 60), (420, 140), cv2.GC_FGD, -1)
b = np.zeros((1, 65), np.float64); f = np.zeros((1, 65), np.float64)
cv2.grabCut(im, m, None, b, f, 8, cv2.GC_INIT_WITH_MASK)
a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(a); k = 1 + np.argmax(st[1:, 4]); a = np.where(lab == k, 255, 0).astype(np.uint8)
a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 1.6)
cv2.imwrite('/tmp/v30/assets/saya_cut.png', np.dstack([im, a]))
prev = im.copy(); prev[a < 128] = (prev[a < 128] * .2 + np.array([0, 255, 0]) * .8).astype(np.uint8)
cv2.imwrite('/tmp/v30/scr/cut_prev.jpg', prev)
