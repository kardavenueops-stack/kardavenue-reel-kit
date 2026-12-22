import numpy as np, cv2
from worlds import put_rgba
c = cv2.imread('cover_v6.jpg')[..., ::-1].astype(np.float32) / 255
st = np.load('/tmp/up/galv_sticker.npy')
sh = st.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 12) * .7
x, y = 200, 1080
c = put_rgba(c, sh, x + 14, y + 18); c = put_rgba(c, st, x, y)
cv2.imwrite('cover_v7_galv.jpg', cv2.cvtColor((np.clip(c, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
