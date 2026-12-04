import cv2, numpy as np
def sub_mask(fr):
    """Burned-in subtitle + corner watermark mask: small white, low-saturation glyph blobs in the lower band (and the
    top-right corner), grouped on text rows, dilated to swallow the black outline."""
    h, w = fr.shape[:2]
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    wht = ((fr.min(2) > 175) & (hsv[..., 1] < 70)).astype(np.uint8)
    band = np.zeros_like(wht); band[int(.68 * h):int(.98 * h), int(.08 * w):int(.92 * w)] = 1; band[:int(.075 * h), int(.68 * w):] = 1
    wht *= band
    n, lab, st, _ = cv2.connectedComponentsWithStats(wht, 8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, ww, hh, a = st[i]
        if hh < .075 * h and ww < .08 * h and a > 3: keep[i] = True
    m = keep[lab].astype(np.uint8)
    # keep only rows that look like text lines (many glyphs side by side)
    rows = cv2.dilate(m, np.ones((1, 41), np.uint8))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(rows, 8)
    ok = np.zeros(n2, bool)
    for i in range(1, n2):
        if st2[i][2] > .08 * w: ok[i] = True
    m = m * ok[lab2].astype(np.uint8)
    wm = np.zeros_like(m); wm[int(.01 * h):int(.07 * h), int(.7 * w):int(.995 * w)] = ((fr.min(2) > 170) & (hsv[..., 1] < 80))[int(.01 * h):int(.07 * h), int(.7 * w):int(.995 * w)]
    m = np.maximum(m, wm)
    k = max(5, int(h / 90)) | 1
    return cv2.dilate(m, np.ones((k, k), np.uint8))
def clean(fr):
    m = sub_mask(fr)
    if m.sum() == 0: return fr
    return cv2.inpaint(fr, m * 255, 7, cv2.INPAINT_TELEA)
