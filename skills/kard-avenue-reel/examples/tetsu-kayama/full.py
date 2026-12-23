import os,sys; os.environ['OMP_NUM_THREADS']='1'
from comp import *; cv2.setNumThreads(1)
Q.update(W=1080,H=1920,ss=2); part=int(sys.argv[1]); os.makedirs('f',exist_ok=True); N=int(68.85*30)
if len(sys.argv)>2: rng=[int(x) for x in sys.argv[2:]]
else: rng=range(N)
B=24
for i in rng:
    if (i//B)%2!=part: continue
    p=f'f/{i:05d}.jpg'
    if os.path.exists(p): continue
    t=i/30; a=raw(t)
    if 7.42<=t<7.6: a=cv2.addWeighted(a,1-(t-7.42)/.18,morph(7.6+(t-7.42)*.3),(t-7.42)/.18,0)
    cv2.imwrite(f'f/t{part}.jpg',a[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,96]); os.rename(f'f/t{part}.jpg',p)
print('done',part)
