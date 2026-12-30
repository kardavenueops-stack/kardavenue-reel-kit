import sys,os,time,traceback
import numpy as np
import dunia, scenes as SC, anim as AN
from PIL import Image
FPS=30; OUT=os.environ.get('KARD_OUT','fr4'); END=SC.END; N=int(END*FPS)
def atas(im,cap,lab):
    import cv2; from PIL import ImageDraw; W,H=SC.W,SC.H; K=W//540; o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); q=SC.font(20*K); x=q.getlength(lab)/2+12*K
    d.rounded_rectangle((W/2-x,H*.132-16*K,W/2+x,H*.132+16*K),9*K,fill=(16,14,22,165)); d.text((W/2,H*.132),lab,font=q,fill=(255,232,150,255),anchor='mm'); d.text((W/2,H*.85),cap,font=SC.font(29*K),fill=(255,214,74,255),anchor='mm')
    o.alpha_composite(SC.lg,((W-185*K)//2,int(H*.0781)-SC.lg.height//2)); a=np.array(o); sh=np.minimum(255,cv2.GaussianBlur(np.roll(a[...,3],2*K,0),(0,0),4*K).astype(int)*2)/255*.8; y=im*(1-sh[...,None]); al=a[...,3:]/255
    return (y*(1-al)+a[...,:3]*al).astype(np.uint8)
def frame_all(t):
    s0=SC.STARTS[0]
    if t<s0:
        im=AN.frame(t)
        if t>s0-.45:
            nxt=SC.base(s0+1e-4)[0]; im=SC.bowl(im,nxt,(t-(s0-.45))/.45,SC.W*.36,SC.H*.40); im=atas(im,'My name is Kadabra.','Kadabra 064/165 (151)')
        return im
    return SC.frame2(t)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); k,m=int(sys.argv[1]),int(sys.argv[2]); lo=int(sys.argv[3]) if len(sys.argv)>3 else 0; hi=int(sys.argv[4]) if len(sys.argv)>4 else N
    for f in range(lo+k,hi,m):
        p=f'{OUT}/{f:05d}.jpg'
        if os.path.exists(p): continue
        try: Image.fromarray(frame_all(f/FPS+1e-5)).save(p+'.tmp','JPEG',quality=96); os.rename(p+'.tmp',p)
        except Exception: print(f,traceback.format_exc()[-600:],flush=True)
    print('done',k,flush=True)
