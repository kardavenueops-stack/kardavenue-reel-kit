"""photo -> cut-out (light and colour only; the face and body are never changed)"""
from paths import *
from rembg import remove,new_session
from PIL import Image
import numpy as np
im=Image.open(PERSON).convert('RGB'); print(im.size)
for m in ('isnet-general-use','u2net_human_seg'):
    try: o=remove(im,session=new_session(m),alpha_matting=True,alpha_matting_foreground_threshold=240,alpha_matting_background_threshold=15,alpha_matting_erode_size=8); o.save(PERSON_CUT); print(m,o.getbbox()); break
    except Exception as e: print(m,'fail',str(e)[:200])
g=Image.new('RGBA',o.size,(0,200,80,255)); g.alpha_composite(o); g.convert('RGB').save('person_check.jpg')   # check the whole head and hair are kept
