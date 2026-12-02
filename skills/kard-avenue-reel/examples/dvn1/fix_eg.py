import numpy as np, cv2
from PIL import Image
from rembg import remove,new_session
src=Image.open('assets/p_egawa.jpg').convert('RGB')
o=np.asarray(remove(src,session=new_session('isnet-general-use'))).copy()
a=o[...,3].astype(np.float32)
f=(np.load('lc/fig.npy')>.5).astype(np.uint8)
f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
cs,_=cv2.findContours(f,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); ff=np.zeros_like(f)
cs=[c for c in cs if cv2.contourArea(c)>3000]; cv2.drawContours(ff,cs,-1,1,-1)
fs=cv2.GaussianBlur(ff.astype(np.float32),(0,0),1.2)
rgb=np.asarray(src).astype(np.int16); br=rgb.max(-1); r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
zone=np.zeros(a.shape,bool); zone[430:1010,1200:1650]=True
dark=(br<95)
a2=a.copy()
a2[zone]=np.where(dark[zone],a[zone],0)
blue=(b>r+35)&(b>g+15); a2[blue&(~zone)&(np.mgrid[0:a.shape[0],0:a.shape[1]][1]>1100)]=0
a2=np.maximum(a2,fs*255)
a2[910:,1750:]=0
a2[690:792,1820:]=0
a2[380:520,1300:1420]=np.where(dark[380:520,1300:1420]&(a2[380:520,1300:1420]>200),a2[380:520,1300:1420],0)
XX=np.mgrid[0:a.shape[0],0:a.shape[1]][1]
a2[blue&(XX<760)]=0
m=(a2>60).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
big=1+np.argmax(st[1:,4]); comp=cv2.dilate((lab==big).astype(np.uint8),np.ones((5,5),np.uint8))>0
a2=np.where(comp,a2,0)
o[...,3]=np.clip(a2,0,255).astype(np.uint8)
Image.fromarray(o).save('assets/cut_egawa.png')
H,W=a.shape;s=Image.new('RGB',(W,H),(30,140,60));im=Image.fromarray(o);s.paste(im,(0,0),im);s.crop((500,0,2000,1308)).resize((750,654)).save('/tmp/eg.jpg')
