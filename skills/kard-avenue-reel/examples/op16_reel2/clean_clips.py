import cv2, os, sys
from subclean import clean
for k in sys.argv[1:]:
    src = f'clip2fr/{k}'; dst = f'clip2fr/{k}_cl'; os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        cv2.imwrite(f'{dst}/{f}', clean(cv2.imread(f'{src}/{f}')), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(k, 'done')
