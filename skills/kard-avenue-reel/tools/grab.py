import sys,numpy as np,cv2
from PIL import Image
name=sys.argv[1]; r=[float(v) for v in sys.argv[2:6]]; out=sys.argv[6]
im=np.asarray(Image.open(f'assets/{name}.png').convert('RGB')); H,W=im.shape[:2]
fg=np.asarray(Image.open(f'lc/{name}_mask.png'))[...,3]>128
m=np.full((H,W),cv2.GC_BGD,np.uint8)
x0,y0,x1,y1=int(r[0]*W),int(r[1]*H),int(r[2]*W),int(r[3]*H)
m[y0:y1,x0:x1]=cv2.GC_PR_BGD
m[fg]=cv2.GC_FGD
for p in sys.argv[7:]:      # extra sure-fg seed points u,v
    u,v=[float(z) for z in p.split(',')]; cv2.circle(m,(int(u*W),int(v*H)),10,cv2.GC_FGD,-1)
bg=np.zeros((1,65),np.float64); fgm=np.zeros((1,65),np.float64)
cv2.grabCut(cv2.cvtColor(im,cv2.COLOR_RGB2BGR),m,None,bg,fgm,6,cv2.GC_INIT_WITH_MASK)
res=((m==cv2.GC_FGD)|(m==cv2.GC_PR_FGD)).astype(np.float32)
np.save(f'lc/{name}_{out}.npy',res); print('grab',res.mean())
