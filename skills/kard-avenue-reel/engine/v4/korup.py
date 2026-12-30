"""time corrupts: the picture tears, drops blocks and shows other years through the holes. steps at 15 fps so it reads as a broken signal, no white flashes"""
import cv2,numpy as np,math
def korup(im,a,t,lain,seed=0,W=None,H=None):
    """a 0..1 strength, t seconds, lain = pictures of other moments that leak through the blocks"""
    if a<=.01: return im
    H,W=im.shape[:2]; k=W/540.; st=int(t*15+1e-3); q=np.random.default_rng(seed*991+st); slow=np.random.default_rng(seed*77+st//3); o=im.copy()
    # 1. blocks from other years, on a macroblock grid, clustered
    B=int(30*k); gx,gy=math.ceil(W/B),math.ceil(H/B); f=cv2.resize(slow.random((max(2,gy//5),max(2,gx//4))).astype(np.float32),(gx,gy),interpolation=cv2.INTER_LINEAR)*.72+q.random((gy,gx)).astype(np.float32)*.28; f+=.16*(cv2.resize(slow.random((gy,2)).astype(np.float32),(gx,gy),interpolation=cv2.INTER_NEAREST)-.5)
    th=np.quantile(f,1-min(.62,.60*a**1.25)); m=f>th; who=cv2.resize(slow.integers(0,len(lain),(max(1,gy//6),2)).astype(np.float32),(gx,gy),interpolation=cv2.INTER_NEAREST).astype(int)
    M=cv2.resize(m.astype(np.uint8),(gx*B,gy*B),interpolation=cv2.INTER_NEAREST)[:H,:W].astype(bool); Wh=cv2.resize(who.astype(np.uint8),(gx*B,gy*B),interpolation=cv2.INTER_NEAREST)[:H,:W]
    for i,l in enumerate(lain):
        s=np.roll(l,(int(q.integers(-2,3))*B//2,int(q.integers(-3,4))*B),(0,1)); z=M&(Wh==i); o[z]=s[z]
    # 2. datamosh smear: some block rows hold one line and drag it down
    for _ in range(int(2+7*a)):
        x0=int(q.integers(0,gx))*B; w=int(q.integers(1,5))*B; y0=int(q.integers(0,gy))*B; h=int(q.integers(2,8)*B*(.4+a)); y1=min(H,y0+h)
        if y1-y0>4: o[y0:y1,x0:x0+w]=(o[y0:y0+1,x0:x0+w].astype(np.float32)*np.linspace(1,.55,y1-y0)[:,None,None]).astype(np.uint8)
    # 3. torn bands
    y=0
    while y<H:
        h=int(q.integers(5,70)*k); 
        if q.random()<.18+.5*a: o[y:y+h]=np.roll(o[y:y+h],int(q.normal(0,1)*70*k*a),1)
        y+=h
    # 4. split channels, purple/teal block tint, missing-signal tiles, scan lines
    d=int((3+15*a*q.random())*k); r=np.roll(o[...,0],d,1); b=np.roll(o[...,2],-d,1); o=np.stack([r,o[...,1],b],2).astype(np.float32)
    T=(f>np.quantile(f,1-.10*a))|(q.random((gy,gx))<.018*a); T=cv2.resize(T.astype(np.uint8),(gx*B,gy*B),interpolation=cv2.INTER_NEAREST)[:H,:W].astype(bool); c=np.array((150,70,230) if st%2 else (40,190,180),np.float32); o[T]=o[T].mean(1,keepdims=True)*.55*(c/140)+c*.16
    yy=np.arange(H)[:,None,None]; o*=1-.16*a*((yy//max(1,int(2*k)))%2); by=(t*.9%1.3-.15)*H; o*=1-.30*a*np.exp(-((yy-by)/(40*k))**2)
    return np.clip(o,0,255).astype(np.uint8)
