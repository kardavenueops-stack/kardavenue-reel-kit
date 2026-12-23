"""Soft foley kit: every function returns a mono float array, peak 1.0, 48 kHz.
  air     whoosh(d,f0,f1,peak,f2)   swell(f0,f1,d)
  land    bloop(f)  thud(f)  wood(f)  dab(f)  puff()  box_()
  object  mount() lens seating on a camera body   flip() page   glass(f)  bub(f)  splash()  train()
  screen  zap()  blip(f,g)
  noisy   grains() paper() leaves() brush()  -> rustly; rejected on soft scenes, use only when the material is on screen
put(x,t,vol,pan,pan_end) places a sound at t seconds; pack(name,rate,cut) loads one from the user's pack."""
import numpy as np,subprocess
from paths import KIT
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; N=72*SR; R=np.random.default_rng(7); S=KIT+'/assets/sfx'
def bp(x,lo,hi,o=2):
    s=butter(o,[max(lo,20),min(hi,22000)],'band',fs=SR,output='sos'); return sosfilt(s,x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def ns(d): return R.standard_normal(int(d*SR))
def T(d): return np.arange(int(d*SR))/SR
def nz(x): return x/(np.abs(x).max()+1e-9)
def bell(d,pk,a=2.2,b=2.2): u=np.linspace(0,1,int(d*SR)); return np.where(u<pk,(u/pk)**a,((1-u)/(1-pk))**b)
def fadein(x,ms=3): n=int(ms*SR/1000); x=x.copy(); x[:n]*=np.linspace(0,1,n)**2; return x
def whoosh(d=.45,f0=250,f1=1400,pk=.55,f2=None):
    n=ns(d); u=np.linspace(0,1,len(n)); f2=f2 or f0; fc=np.where(u<pk,f0*(f1/f0)**(u/pk),f1*(f2/f1)**((u-pk)/(1-pk))); C=np.geomspace(120,5000,9); o=np.zeros_like(n)
    for c in C: o+=bp(n,c*.72,c*1.38)*np.exp(-(np.log2(fc/c)/.75)**2)
    return nz(o*bell(d,pk))
def thud(f=90,d=.22,n=.35): t=T(d); p=2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*38)))/SR; return nz(fadein(np.sin(p)*np.exp(-t*17)+n*lp(ns(d),700)*np.exp(-t*45)*4,2))
def wood(f=320,d=.2): t=T(d); return nz(fadein(sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,1,26),(2.42,.4,46),(4.1,.14,75)))+.25*lp(ns(d),1600)*np.exp(-t*90),2))
def glass(f=1250,d=.7): t=T(d); return nz(fadein(sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,1,8),(1.007,.6,9),(2.74,.22,17))),6))
def grains(d,rate,lo,hi,l0=6,l1=26,env=None):
    o=np.zeros(int(d*SR)+3000); 
    for _ in range(int(rate*d)):
        u=R.random(); 
        if env is not None and R.random()>env(u): continue
        n=int(R.uniform(l0,l1)*SR/1000); g=R.standard_normal(n)*np.hanning(n)*R.uniform(.25,1); i=int(u*(len(o)-n-1)); o[i:i+n]+=g
    return nz(bp(o,lo,hi))
def paper(d=.4,pk=.3):
    g=grains(d,520,700,4200,3,16,lambda u:np.exp(-((u-pk)/.33)**2)); n=np.zeros(len(g)); e=bell(d,pk); x=bp(ns(d),600,2600); k=min(len(e),len(x),len(g)); n[:k]=x[:k]*e[:k]; return nz(g+.5*n)
def flip(): 
    a=whoosh(.34,350,1500,.45); b=paper(.34,.4); c=thud(130,.12,.8)*.35; o=np.zeros(int(.5*SR)); o[:len(a)]+=a*.6; m=min(len(b),len(o)); o[:m]+=lp(b,2400)[:m]*.28; i=int(.31*SR); o[i:i+len(c)]+=c; return nz(o)
def brush(d=.34): n=bp(ns(d),900,3600); am=.55+.45*lp(ns(d),45)/(np.abs(lp(ns(d),45)).max()+1e-6); return nz(n*am*bell(d,.35,1.2,1.5))
def dab(f=170,d=.11): t=T(d); return nz(fadein(np.sin(2*np.pi*np.cumsum(f*(1+.8*np.exp(-t*60)))/SR)*np.exp(-t*42)+.9*lp(ns(d),1100)*np.exp(-t*60),3))
def bub(f=500,d=.11): t=T(d); return nz(fadein(np.sin(2*np.pi*np.cumsum(f*(1+1.1*(t/d)**1.4))/SR)*np.exp(-t*30),4))
def leaves(d=.7,pk=.4): return grains(d,900,1100,5200,4,22,lambda u:np.exp(-((u-pk)/.3)**2))
def box_(d=.22): t=T(d); return nz(fadein(bp(ns(d),180,1100)*np.exp(-t*30)*2+thud(120,d,.2)*.6,2))
def puff(d=.22): t=T(d); return nz(fadein(lp(ns(d),420)*np.exp(-t*24)+.4*thud(95,d,.1),5))
def zap(d=.32):
    t=T(d); g=np.repeat(R.random(int(d*160)+2)<.5,int(SR/160))[:len(t)]; g=lp(g.astype(float),900); b=np.sign(np.sin(2*np.pi*100*t))*.35; return nz(bp((ns(d)+b)*g,500,4200)*bell(d,.25,1,1.6))
def blip(f=620,g=930,d=.10): t=T(d); return nz(fadein(lp(np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(f,g,len(t)))/SR)),2600)*np.exp(-t*16),2))
def splash(): 
    a=whoosh(.75,900,320,.22,140); o=np.zeros(int(1.2*SR)); o[:len(a)]+=a*.9
    for i in range(12): b=bub(R.uniform(280,760),R.uniform(.06,.12)); j=int(R.uniform(.18,1.0)*SR); m=min(len(b),len(o)-j); o[j:j+m]+=b[:m]*R.uniform(.12,.4)
    return nz(o)
def train(d=1.7):
    n=bp(ns(d),70,420); e=bell(d,.45,1.2,1.4); k_=min(len(n),len(e)); n=n[:k_]; o=n*e[:k_]; 
    for k in np.arange(.15,d-.2,.27):
        for q in(0,.075): w=thud(150,.09,.9); i=int((k+q)*SR); o[i:i+len(w)]+=w*.5*np.interp((k+q)/d,[0,.45,1],[.3,1,.2])*np.abs(n).max()
    return nz(o)
def swell(f0=120,f1=180,d=1.2,pk=.7):
    # smooth tonal lift, no noise
    t=T(d); f=f0*(f1/f0)**(t/d); p=2*np.pi*np.cumsum(f)/SR; return nz(fadein((np.sin(p)+.35*np.sin(2*p+.4)+.12*np.sin(3*p))*bell(d,pk,1.8,1.6),20))
def bloop(f=196,d=.42,up=1.):
    # soft round landing: small pitch dip/rise and a warm tail
    t=T(d); fr=f*(1+up*.45*np.exp(-t*22)); p=2*np.pi*np.cumsum(fr)/SR; return nz(fadein((np.sin(p)+.28*np.sin(2*p)*np.exp(-t*14))*np.exp(-t*9.5)+.35*np.sin(np.pi*f*t)*np.exp(-t*12),7))
def mount():
    # lens seating on a camera body: short smooth twist, then a solid two-stage lock
    o=np.zeros(int(.75*SR)); tw=bp(ns(.24),350,1500)*bell(.24,.7,1.6,2.5); o[:len(tw)]+=nz(tw)*.16
    def tick(t0,v,det):
        t=T(.16); x=sum(a*np.sin(2*np.pi*f*det*t+p)*np.exp(-t*k) for f,a,k,p in((1180,.8,70,0),(1890,.7,95,.6),(2760,.5,130,1.1),(4100,.28,190,.3)))+.55*bp(ns(.16),900,5200)*np.exp(-t*260); b=np.sin(2*np.pi*np.cumsum(205*(1+.5*np.exp(-t*70)))/SR)*np.exp(-t*34); y=fadein(nz(x)*.62+b*.75,.6)*v; i=int(t0*SR); o[i:i+len(y)]+=y
    tick(.215,.42,1.12); tick(.262,1.,1.); return nz(o)
_r=None
def room(st):
    global _r
    if _r is None: n=int(.32*SR); t=np.arange(n)/SR; _r=np.stack([lp(R.standard_normal(n),3800)*np.exp(-t*17) for _ in(0,1)],1); _r/=np.sqrt((_r**2).sum(0)); _r[:int(.008*SR)]=0
    return np.stack([fftconvolve(st[:,k],_r[:,k])[:len(st)] for k in(0,1)],1)
out=np.zeros((N,2)); LOG=[]
def put(x,t,v,pan=0,pan1=None,tag=''):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    m=min(len(x),N-i); p=np.linspace(pan,pan if pan1 is None else pan1,m); out[i:i+m,0]+=x[:m]*v*np.sqrt((1-p)/2)*1.414; out[i:i+m,1]+=x[:m]*v*np.sqrt((1+p)/2)*1.414; LOG.append((t,tag))
_p={}
def pack(n,rate=1.,cut=None):
    k=(n,rate)
    if k not in _p: _p[k]=nz(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{S}/{n}.wav','-af',f'asetrate={int(48000*rate)},aresample=48000','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float))
    a=_p[k].copy()
    if cut and len(a)>cut*SR: a=a[:int(cut*SR)]; f=int(.12*SR); a[-f:]*=np.linspace(1,0,f)
    return a
