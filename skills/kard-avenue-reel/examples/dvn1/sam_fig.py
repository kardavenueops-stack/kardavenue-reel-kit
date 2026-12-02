import numpy as np, cv2, json, sys
from PIL import Image
from rembg import remove, new_session
im=Image.open('assets/p_egawa.jpg').convert('RGB')
pts=[(1290,830,1),(1240,1000,1),(1400,760,1),(1330,640,1),(1360,860,1),(1250,560,0),(1480,620,0),(1460,900,0),(1520,750,0)]
pr=[{'type':'point','data':[x,y],'label':l} for x,y,l in pts]
pr.append({'type':'rectangle','data':[1150,620,1470,1300],'label':1})
m=remove(im,session=new_session('sam'),sam_prompt=pr,only_mask=True)
m=np.asarray(m.convert('L').resize(im.size)).astype(np.float32)/255
np.save('lc/fig.npy',m)
c=np.asarray(im).astype(np.float32)/255; ov=c*(.25+.75*m[...,None])
Image.fromarray((ov*255).astype(np.uint8)).crop((1100,450,1650,1300)).save('/tmp/fig.jpg'); print(m.mean())
