"""upscale_edsr.py - 4x super-resolution for small scans/photos (e.g. a 250x350 card, a 435x369 portrait).

python3 upscale_edsr.py IN OUT [MODEL=models/EDSR_x4.pb]
Needs opencv-contrib-python-headless==4.10.0.84 (OpenCV 5.x contrib cannot read the TF .pb and breaks cv2:
pip uninstall all opencv-* packages, delete site-packages/cv2, then install exactly that version) and the
EDSR_x4.pb model (github.com/Saafke/EDSR_Tensorflow/models; fetch through GitHub, other hosts are blocked).
Alpha is upscaled separately (bicubic). Prefer a real bigger scan when the user can send one.
"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; model = sys.argv[3] if len(sys.argv) > 3 else 'models/EDSR_x4.pb'
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(model); sr.setModel('edsr', 4)
im = Image.open(src); rgba = im.mode == 'RGBA'
rgb = np.asarray(im.convert('RGB'))[..., ::-1]; up = sr.upsample(rgb)[..., ::-1]
if rgba:
    a = cv2.resize(np.asarray(im)[..., 3], (up.shape[1], up.shape[0]), interpolation=cv2.INTER_CUBIC)
    up = np.dstack([up, a])
Image.fromarray(up).save(out); print(out, up.shape)
