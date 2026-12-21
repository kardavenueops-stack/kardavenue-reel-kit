import sys,numpy as np,cv2
from PIL import Image
name=sys.argv[1]; parts=sys.argv[2].split(','); minfrac=float(sys.argv[3]) if len(sys.argv)>3 else .02
m=np.max([np.load(f'lc/{name}_{p}.npy') for p in parts],0)
b=(m>.5).astype(np.uint8)
b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
n,lab,st,_=cv2.connectedComponentsWithStats(b); big=st[1:,4].max(); keep=np.zeros_like(b)
for i in range(1,n):
    if st[i,4]>=minfrac*big: keep[lab==i]=1
inv=(1-keep).astype(np.uint8); n2,l2,s2,_=cv2.connectedComponentsWithStats(inv)
for i in range(1,n2):
    if s2[i,4]<int(sys.argv[4]) if len(sys.argv)>4 else 400: keep[l2==i]=1          # fill small interior holes
soft=cv2.GaussianBlur(keep.astype(np.float32),(0,0),.9)
H,W=soft.shape; rgba=np.zeros((H,W,4),np.uint8); rgba[...,3]=(soft*255).astype(np.uint8)
Image.fromarray(rgba,'RGBA').save(f'lc/{name}_mask.png')
im=np.asarray(Image.open(f'assets/{name}.png').convert('RGB')).astype(np.float32)/255
ov=im*(.22+.78*soft[...,None]); e=cv2.dilate(cv2.Canny((soft*255).astype(np.uint8),60,120),np.ones((2,2),np.uint8))>0; ov[e]=[1,0,0]
Image.fromarray((ov*255).astype(np.uint8)).save(f'lc/{name}_mask_ov.png'); print('mask',name,soft.mean())
