"""frames -> video: transitions + logo + captions + end card.  python3 post.py 0 72 vid.mp4"""
import os,sys; os.environ.setdefault('OMP_NUM_THREADS','1')
from comp import *; import subprocess
from concurrent.futures import ProcessPoolExecutor
FPS=30; W,H=1080,1920; END=72.0; N=int(END*FPS); N3=int(68.85*FPS)
from cuts import TR
D1,D2=.12,.15
def fr(i):
    if i>=N3: Q.update(W=W,H=H); return poster(i/FPS).copy()
    return cv2.imread(f'f/{i:05d}.jpg')[:,:,::-1]
def mblur(a,dx,dy):
    n=int(max(abs(dx),abs(dy)))
    if n<3: return a
    s=.5; b=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); k=max(3,int(n*s)|1); kr=np.ones((1,k),np.float32)/k if abs(dx)>abs(dy) else np.ones((k,1),np.float32)/k; return cv2.resize(cv2.filter2D(b,-1,kr,borderType=cv2.BORDER_REFLECT),(W,H),interpolation=cv2.INTER_LINEAR)
def shift(a,dx,dy): return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def zoomb(a,z,bl):
    M=lambda q:np.float32([[q,0,W/2*(1-q)],[0,q,H/2*(1-q)]]); o=np.zeros((H,W,3),np.float32); n=6
    for i in range(n): o+=cv2.warpAffine(a,M(z*(1+bl*i/n)),(W,H),borderMode=cv2.BORDER_REFLECT)
    return (o/n).astype(np.uint8)
def trans(a,t):
    for c,k in TR:
        if c-D1<=t<c+D2:
            q=(t-c+D1)/D1 if t<c else 1-(t-c)/D2; e=q*q; sg=1 if t<c else -1
            if k.startswith('whip'):
                dx,dy={'R':(-1,0),'L':(1,0),'U':(0,-1),'D':(0,1)}[k[-1]]; m=e*.34*(W if dx else H); return mblur(shift(a,dx*m*sg,dy*m*sg),dx*e*210,dy*e*260)
            if k=='zoom': return zoomb(a,1+.20*e if t<c else 1+.14*e,.14*e)
            if k=='focus': r=e*26; return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),max(.3,r/4)),(W,H),interpolation=cv2.INTER_CUBIC) if r>2 else a
            if k=='glitch':
                r=np.random.default_rng(int(t*FPS)); o=a.copy(); s=int(26*q); o[...,0]=np.roll(a[...,0],s,1); o[...,2]=np.roll(a[...,2],-s,1)
                for _ in range(int(9*q)+1): y=r.integers(0,H-120);h=r.integers(14,120); o[y:y+h]=np.roll(o[y:y+h],int(r.integers(-150,150)*q),1)
                return o
            if k=='leak':
                x=np.linspace(0,1,W//8)[None,:];y=np.linspace(0,1,H//8)[:,None]; p=q if t<c else 2-q; g=np.exp(-((x+.25*y-1.35*(p-.35))/.38)**2)*e*.62; g=cv2.resize(g.astype(np.float32),(W,H))[...,None]; return np.clip(a.astype(np.float32)*(1-.25*g)+g*np.array([255,176,92]),0,255).astype(np.uint8)
    return a
def one(i):
    t=i/FPS; a=trans(fr(i),t); 
    return (overlay(a,t) if t<68.85 else a).tobytes()
if __name__=='__main__':
    cv2.setNumThreads(1); a,b=(int(float(x)*FPS) for x in sys.argv[1:3]) if len(sys.argv)>2 else (0,N); out=sys.argv[3] if len(sys.argv)>3 else 'vid.mp4'
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(),stdin=subprocess.PIPE)
    with ProcessPoolExecutor(2) as ex:
        for k in range(a,b,40):
            for x in ex.map(one,range(k,min(b,k+40))): p.stdin.write(x)
    p.stdin.close(); p.wait()
