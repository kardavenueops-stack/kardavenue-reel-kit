import numpy as np,wave,os,subprocess,scipy.signal as sg
import scenes as SC
from timeline import M
SR=48000; END=SC.END+.1; N=int(END*SR); K=os.environ['KARD_KIT']+'/assets/sfx/'
def ld(p):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
vo=ld('vo_B.wav'); fx=np.zeros((N+SR*5,2),np.float32); C={}
def put(n,t,g,peak=False,rate=1.,rev=False,lp=None,mx=None):
    if n not in C: x=ld(K+n+'.wav'); C[n]=x/max(1e-6,np.abs(x).max())
    x=C[n]
    if rate!=1: i=np.arange(0,len(x)-1,rate); x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    if rev: x=x[::-1]
    if lp: x=sg.sosfilt(sg.butter(2,lp,fs=SR,output='sos'),x,axis=0)
    if mx: x=x[:int(mx*SR)].copy(); f=min(len(x),int(.12*SR)); x[-f:]*=np.linspace(1,0,f)[:,None]
    if peak: e=np.abs(x).max(1); t-=np.argmax(e>.6*e.max())/SR
    a=max(0,int(t*SR)); x=x[max(0,-int(t*SR)):]; fx[a:a+len(x)]+=x[:len(fx)-a]*g
def syn(x,t,g): x=np.stack([x,x],1).astype(np.float32); a=int(t*SR); fx[a:a+len(x)]+=x*g
def sweep(f0,f1,d,h=2):
    u=np.linspace(0,1,int(d*SR)); f=f0*(f1/f0)**u; p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.3*np.sin(h*p))*np.sin(np.pi*np.clip(u,0,1))**.5*.6
def sub(d=.9): u=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(38*u+16*(1-np.exp(-u*14))/14*2))*np.exp(-u*5)
def tick(): u=np.arange(int(.05*SR))/SR; return np.sin(2*np.pi*1500*u)*np.exp(-u*160)
ix={s[0]:i for i,s in enumerate(SC.SHOTS)}; st=lambda n,u=0: SC.STARTS[ix[n]]+(SC.STARTS[ix[n]+1]-SC.STARTS[ix[n]])*u
put('metal_whoosh',1.1,.28); put('impact',1.38,.45,True); put('whoosh2',7.3,.4); put('impact',7.7,1.,True); put('bonecrack',7.7,.5,True); syn(sub(1.2),7.7,.8); put('swoosh',8.5,.4); put('flash',12.06,.35,True); put('impact',12.06,.45,True)
put('reveal',4.0,.3)
for k,n in enumerate([q for q in SC.SPOON_IN if q in ix and q!='kembali']): put(('swoosh','hl_sweep_170','whoosh2','hl_sweep_139')[k%4],SC.STARTS[ix[n]]-.5,.34)
for k,n in enumerate(('cermin','meniru','pabrik','waktu1','binder','maaf','diam','ampun')): put(('whoosh2','swoosh','hl_sweep_132')[k%3],SC.STARTS[ix[n]]-.05,.26,rate=(1.,.86,1.12)[k%3])
for n in('jepang','meniru','langit','ampun'): put('glitch',SC.STARTS[ix[n]]+.05,.13,mx=.4)
syn(sweep(180,620,.9),st('ladang',.3),.10); put('metal_whoosh',st('ladang',.25),.24)
for n in('berita1','berita2','berita3'):
    a_=SC.STARTS[ix[n]]; put('whoosh2',a_-.12,.26,rate=.9); put('switch',a_+(.62 if n=='berita2' else .82),.34); syn(sub(.7),a_+(.64 if n=='berita2' else .84),.30)
def pad(fs,d,g0=.25,g1=.4):
    u=np.arange(int(d*SR))/SR; e=np.clip(u/(d*g0),0,1)*np.clip((d-u)/(d*g1),0,1); return sum(np.sin(2*np.pi*f*u+3*np.sin(2*np.pi*.13*u+i))*(1+.25*np.sin(2*np.pi*(.21+.05*i)*u)) for i,f in enumerate(fs))/len(fs)*e
def angin_(d,seed=2):
    q=np.random.default_rng(seed).normal(0,1,int(d*SR)); x=sg.sosfilt(sg.butter(2,[120,520],'band',fs=SR,output='sos'),q); u=np.arange(len(x))/SR; return x/np.abs(x).max()*(.55+.45*np.sin(2*np.pi*.27*u-1))*np.sin(np.pi*u/d)**.8
for o in(21.40,24.0): syn(pad([55,82.5],2.9),M(o),.13)

put('drop',M(25.95),.26,rate=.75); syn(sub(.8),M(25.95),.5)
syn(pad([65.4,98,130.8],6.2),M(47.7),.10); put('impact',M(53.04),.24,True,mx=.3,lp=900); syn(sub(1.0),M(53.04),.45); put('ding',M(53.45),.16,rate=.75)
for j in range(5): put('drop',st('meniru',.05+j*.09),.10,rate=1+.12*j)
a=st('pabrik'); d=st('pabrik',1)-a
for j,u in enumerate((.08,.2,.33,.48,.66)): put('impact',a+d*u,.30*(1-j*.14),True,rate=.8-j*.05,lp=1800)
syn(sweep(210,38,1.4),st('pabrik',.55),.30)
put('pop',st('berdua',.08),.4); put('pop',st('berdua',.52),.4,rate=.85)
H0,H1=st('hilang'),st('hilang',1); D=H1-H0
syn(pad([58.3,69.3,87.3,116.5],D+3.2,.18,.55),H0-.3,.30); syn(angin_(D*.75),H0+D*.14,.17); put('impact',H0+.12,.32,True,rate=.6,lp=420); put('impact',H0+D*.10,.22,True,rate=.55,lp=380)
for j in range(5): syn(sub(.45),H0+D*(.16+.105*j),.34*(1-.17*j)); syn(sub(.35),H0+D*(.16+.105*j)+.24,.2*(1-.17*j))
put('ding',H0+D*.68,.30,rate=.62); put('drop',H0+D*.68,.24,rate=.6); put('ding',H0+D*.72,.10,rate=.7)
for k,n in enumerate(('waktu1','waktu5','waktu20')): put('bell',SC.STARTS[ix[n]]+.05,.30,rate=(1.,.84,.62)[k],mx=2.4); syn(sub(.7),SC.STARTS[ix[n]]+.05,.45)
t=st('waktu1'); w2=st('waktu20'); g0=st('waktu20',1)-1.05
while t<w2+.55: syn(tick(),t,.10); t+=.25 if t<st('waktu5') else .16 if t<w2 else .09
dt_=.12
while t<g0: syn(tick(),t,.10*max(.35,1-(t-w2-.55)/1.6)); t+=dt_; dt_*=1.42   # the clocks run down, then quiet
for j in range(5): put('drop',st('kamar',.42+j*.07),.16,rate=.7+.06*j)
put('reveal',st('binder',.45),.22,rate=.8)
syn(pad([98,147,196,246.9],4.4,.3,.45),st('maaf')-.1,.16); put('ding',st('maaf',.35),.12,rate=.6); put('bell',st('maaf',.62),.10,rate=.7,mx=2.6)
for j in range(6): put('pop',st('pulih',.12+j*.07),.14,rate=.8+.08*j)
u=np.arange(int(3.2*SR))/SR; syn((np.sin(2*np.pi*46*u)+.5*np.sin(2*np.pi*69.3*u))*np.sin(np.pi*u/3.2)**.7,st('diam'),.16)
for j in range(20): syn(tick()*.8,st('diam',j/30),.10)
put('ding',st('ampun',.1),.3,rate=.9); put('reveal',st('ampun',.05),.24)
h=st('kembali',.06); put('impact',h,.55,True,mx=.35); put('flash',h,.16,True,mx=.5); syn(sub(.6),h,.5)
for j,u in enumerate((.25,.38,.5,.6,.72)): put('fire',st('kembali',u),.16,True,rate=1+.1*j); put('pop',st('kembali',u),.18,rate=1.2)
put('whoosh2',st('nomor',.1),.3); h=st('nomor',.42); put('impact',h,.22,True,mx=.3); put('ding',h+.25,.24)
put('metal_whoosh',st('giliran',.3),.2); put('metal_whoosh',st('giliran',.65),.2,rate=.85); syn(sub(.8),st('giliran',.7),.4)
put('swoosh',SC.CTA-.05,.36); put('notify',SC.CTA+.7,.3)
# time corrupts: the ticking gets caught, the tone sinks like a dying tape, low digital gates (no harsh hiss)
def rusak(d,seed,f0=150,f1=60):
    q=np.random.default_rng(seed); n=int(d*SR); u=np.arange(n)/SR; g=np.repeat(q.choice([0,.5,1.],int(d*30)+2,p=[.35,.25,.4]),SR//30)[:n]; f=np.repeat(f0*2**(q.integers(-4,8,int(d*30)+2)/6),SR//30)[:n]*(f1/f0)**(u/d); p=2*np.pi*np.cumsum(f)/SR
    x=np.sign(np.sin(p))*.5+np.sin(2.01*p)*.3; x=np.round(x*5)/5*sg.sosfilt(sg.butter(1,60,fs=SR,output='sos'),g); return sg.sosfilt(sg.butter(2,[90,2600],'band',fs=SR,output='sos'),x)*np.clip((d-u)/.06,0,1)
z=st('waktu20',1); syn(rusak(.22,2,190,90),z-1.0,.26); syn(rusak(.62,3,230,45),z-.68,.34); syn(sweep(260,34,1.0),z-.95,.22); put('glitch',z-1.0,.14,rate=.8,mx=.22); put('glitch',z-.62,.20,rate=.7,mx=.5); syn(sub(.6),z-.62,.34)
for j,o in enumerate((.36,.40,.44,.48,.66,.69,.72,.75,.78,.81,.84,.87)): syn(tick(),z-1.35+o,.16)
# stones: low, round knocks (modal), a soft rumble; nothing scratchy
def tok(f,d=.16,seed=0):
    q=np.random.default_rng(seed); u=np.arange(int(d*SR))/SR; x=sum(a*np.sin(2*np.pi*f*r*u+q.uniform(0,6))*np.exp(-u*k) for r,a,k in((1,1,32),(1.71,.55,46),(2.64,.3,70),(3.9,.14,110)))
    n=sg.sosfilt(sg.butter(2,[180,1500],'band',fs=SR,output='sos'),q.normal(0,1,len(u)))*np.exp(-u*95)*.8; return (x+n)*np.clip(u/.0015,0,1)*.5
def rmb(d,seed=1,lo=38,hi=190):
    q=np.random.default_rng(seed).normal(0,1,int(d*SR)); x=sg.sosfilt(sg.butter(2,[lo,hi],'band',fs=SR,output='sos'),q); u=np.linspace(0,1,len(x)); return x/np.abs(x).max()*np.sin(np.pi*u)**1.2
def batuan(t0,t1,n,f0,f1,g,seed,acc=1.):
    q=np.random.default_rng(seed)
    for j in range(n): u=((j+q.uniform(0,.8))/n)**acc; syn(tok((f0+(f1-f0)*u)*q.uniform(.75,1.35),.18,seed*50+j),t0+(t1-t0)*u,g*q.uniform(.55,1.))
z=st('hilang'); batuan(z-.60,z-.04,6,330,240,.16,1,.7); syn(rmb(1.5,2),z-.25,.42); syn(sub(.8),z+.02,.55); batuan(z+.02,z+.95,22,300,130,.40,2,1.2)
z=st('pulih'); syn(rmb(1.3,3),z-1.05,.30); batuan(z-1.0,z-.02,20,150,330,.32,3,.85); syn(tok(120,.4,9),z-.02,.55); syn(sub(.5),z-.02,.4); put('reveal',z+.08,.16,rate=.9)
z=st('kembali'); batuan(z-.93,z-.45,7,260,340,.18,4,.8); syn(sweep(70,340,.62),z-.62,.16); syn(rmb(.8,5,45,240),z-.55,.34); syn(sub(.9),z-.08,.7); batuan(z-.08,z+.24,14,340,170,.42,6,1.1); put('impact',z-.07,.34,True,rate=.7,lp=900,mx=.5)
v=np.zeros((N,2),np.float32); v[:min(N,len(vo))]=vo[:N]; g=np.abs(v).max(1); env=sg.sosfiltfilt(sg.butter(1,6,fs=SR,output='sos'),g); duck=1-.55*np.clip(env/.10,0,1)
y=v+fx[:N]*.62*duck[:,None]; y=y/max(1,np.abs(y).max()/1.25); y=np.tanh(y*.95)/np.tanh(1.2)
f=int(.35*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32700).astype('<i2').tobytes()); w.close(); print('vo',len(vo)/SR,'mix',N/SR,'peak',np.abs(y).max())
