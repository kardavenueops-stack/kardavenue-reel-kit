from kit import *
def fbm(h,w,oct=5,seed=0,ax=1.,ay=1.,base=4):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1.;t=0
    for i in range(oct):
        n=r.random((max(2,int(base*ay*2**i)),max(2,int(base*ax*2**i)))).astype(np.float32); o+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5
    return o/t
def lerp(a,b,t): return np.asarray(a,float)*(1-t[...,None])+np.asarray(b,float)*t[...,None]
def wood_img(c1='#6b3f22',c2='#b67a45',c3='#3b2112',seed=0,planks=5,s=2048):
    out=np.zeros((s,s,3)); r=np.random.default_rng(seed); ph=s//planks
    for i in range(planks+1):
        y0=i*ph; h=min(ph,s-y0)
        if h<=0: break
        w=fbm(h,s,4,seed+i*7,.5,1.,3); g=fbm(h,s,6,seed+i*7+1,.6,12,6); y=np.linspace(0,1,h)[:,None]
        ring=.5+.5*np.sin((y*9+w*7+r.random()*9)*2*np.pi); t=np.clip(.55*ring+.75*(g-.5)+.25,0,1); c=lerp(rgb(c1),rgb(c2),t); f=fbm(h,s,3,seed+i*7+2,2,120,8); c=lerp(c*0+rgb(c3),c,np.clip((f-.36)*8,.35,1)) if False else c*np.clip((f-.30)*5,.55,1)[...,None]
        for k in range(r.integers(0,2)):
            kx,ky=r.integers(200,s-200),r.integers(int(h*.3),int(h*.7)); yy,xx=np.mgrid[0:h,0:s]; d=np.hypot((xx-kx)/1.8,yy-ky)/(ph*.10); m=np.exp(-d**2); c=c*(1-.6*m[...,None])
        c*=r.uniform(.86,1.1); c[:3]*=.35; c[3:6]*=1.15; out[y0:y0+h]=c
    return np.clip(out,0,255).astype(np.uint8)
def paper_img(c='#efe6d2',seed=3,s=1024,amt=.10):
    n=fbm(s,s,6,seed,1,1,8); f=np.random.default_rng(seed).normal(0,.018,(s,s)); return np.clip(np.array(rgb(c))*(1+((n-.5)*amt*2+f)[...,None]),0,255).astype(np.uint8)
def draw_tex(w,h,bg,fn): 
    im=Image.new('RGB',(w,h),bg); fn(ImageDraw.Draw(im),im); return np.array(im)
WOOD=lambda n='wood',**k: tex(n,lambda:wood_img(**k))
BR=dict(metal=1,rough=.26,spec=1); STEEL=dict(metal=1,rough=.22,spec=1); BLK=dict(rough=.28,spec=.9,bump=.02,bs=60); PLA=dict(rough=.35,spec=.6)
brass=(214,164,72); steel=(196,200,206)
def bolt(m,M,r=.12,col=steel):
    m.add(cyl(r,r*.6,r*.15,18),M,col); m.add(box(r*1.5,r*.12,r*.22,.005,1),M@T(0,r*.6,0),(60,60,64))
def microscope():
    """stage top at y=0, optical axis x=z=0, arm toward -z. returns list of (mesh,mat)"""
    b=Mesh();s=Mesh();g=Mesh();k=Mesh()
    b.add(box(9,1.5,13,.55,4),T(0,-7.2,-2.2),(38,42,50)); b.add(box(8.2,.5,12,.2,3),T(0,-6.3,-2.2),(52,57,68))
    for x in(-3.6,3.6):
        for z in(-7.5,3): k.add(cyl(.55,.35,.08,20),T(x,-8.25,z),(20,20,22)); bolt(s,T(x*.95,-6.06,z),.16)
    # arm curve
    pa=[(0,-6.2,-6.4),(0,-2,-7.2),(0,3,-7.3),(0,7.5,-6.6),(0,10.4,-4.4),(0,11.2,-2.2)]; t=np.linspace(0,1,40); pa=np.array(pa); pp=np.stack([np.interp(t,np.linspace(0,1,6),pa[:,i]) for i in range(3)],1); pp=cv2.GaussianBlur(pp.astype(np.float32),(1,9),2.2,borderType=cv2.BORDER_REPLICATE)
    b.add(tube(pp,np.linspace(1.35,1.05,40),24),S(1.15,1,1),(44,49,60))
    # stage
    b.add(box(9.6,.5,10.4,.18,3),T(0,-.32,-.3),(26,28,32)); s.add(box(9.7,.10,10.5,.04,2),T(0,-.52,-.3),steel)
    s.add(cyl(.9,.5,.08,36),T(0,-1.3,0),steel); k.add(cyl(1.5,1.1,.12,40),T(0,-2.4,0),(30,32,36)); 
    # lamp
    k.add(cyl(1.7,.7,.2,40),T(0,-6.05,0),(28,30,34)); g.add(sph(1.15,36,.35),T(0,-5.4,0),(255,240,205))
    # clips
    for sx in(-1,1):
        s.add(tube([(sx*4.2,.02,-3.8),(sx*4.1,.30,-2.6),(sx*3.6,.22,-1.),(sx*3.05,.09,.4),(sx*2.95,.16,.8)],[.13,.13,.12,.10,.08],12),S(1,.6,1) if 0 else None,steel); bolt(s,T(sx*4.2,-.05,-3.8),.26)
    # focus knobs with knurling
    for sx in(-1,1):
        for r,h,y,c in((1.35,.9,-3.2,(34,36,42)),(.75,.9,-3.2,steel)):
            M=T(sx*(1.2+(.0 if r>1 else .85)),y,-7.1)@R('z',-90*sx); (k if r>1 else s).add(cyl(r,h,.08,48),M,c)
            for a in np.arange(0,360,9): (k if r>1 else s).add(box(.07,h*.8,.09,.02,1),M@R('y',a)@T(r,h/2,0),c)
        s.add(tube([(sx*.9,1.4,-6.9),(sx*1.9,1.4,-6.9)],.35,18),None,steel)
    # tube + eyepieces
    k.add(cyl(1.55,1.4,.2,44),T(0,9.4,0),(36,39,46)); s.add(torus(1.56,.06,48,10),T(0,9.55,0),brass); b.add(cyl(1.9,1.5,.35,44),T(0,10.7,0),(44,49,60))
    for sx in(-1,1):
        M=T(sx*.95,11.8,.4)@R('x',32); k.add(cyl(.78,3.2,.1,36),M,(30,32,36)); s.add(cyl(.86,.35,.05,36),M@T(0,1.3,0),steel); k.add(cyl(.95,.8,.2,36),M@T(0,3.1,0),(22,23,26)); g.add(sph(.55,28,.2),M@T(0,3.85,0),(120,140,190))
    return dict(body=(b,BLK),steel=(s,STEEL),black=(k,dict(rough=.42,spec=.6)),lamp=(g,dict(emis=1.6,rough=.2)))
OBJ=[(4,'#d8473a',2.4),(10,'#f2c230',3.3),(40,'#3f8fe0',4.3),(100,'#f4f4f0',5.0)]
def turret():
    """nosepiece local: axis y, objectives tilted; objective 0 down"""
    b=Mesh();s=Mesh();c=Mesh();l=Mesh()
    b.add(sph(1.75,44,.55),T(0,.35,0),(34,37,44)); s.add(torus(1.72,.09,56,12),T(0,.3,0),steel)
    for a in np.arange(0,360,10): s.add(box(.10,.26,.12,.03,1),R('y',a)@T(1.78,.3,0),steel)
    for i,(mg,col,ln) in enumerate(OBJ):
        M=R('y',90*i)@T(0,0,0)@R('x',24)@T(0,-.35,1.15) if 0 else R('y',90*i)@T(0,.0,1.02)@R('x',-20); ln=ln*.62
        s.add(cyl(.62,.5,.05,40),M@T(0,-.75,0),brass); s.add(lathe([(0,-.75-ln),(.24,-.75-ln),(.30,-.70-ln),(.42,-.35-ln),(.56,-.25-ln),(.56,-.75),(0,-.75)],44,30),M,(206,208,212)); c.add(cyl(.572,.13,.02,44),M@T(0,-.75-ln*.72,0),col); 
        for yy in(.18,.24,.3): s.add(torus(.565,.016,44,8),M@T(0,-.75-ln*yy,0),(120,122,128))
        l.add(sph(.2,24,.25),M@T(0,-.75-ln,0),(60,90,170)); tx=text3d(f'{mg}x',.24,.012); c.add(tx,M@T(0,-.75-ln*.5,.560),(25,25,28))
    return [(b,BLK),(s,dict(metal=1,rough=.18,spec=1)),(c,PLA),(l,dict(rough=.05,spec=1,metal=.4))]
def pencil(col,L_=11,r=.36):
    m=Mesh(); a=np.radians(np.arange(0,360,60)); h=np.stack([np.cos(a)*r,np.sin(a)*r],1); m.add(prism(h,L_),None,col); m.add(lathe([(r*.98,0),(r*.33,1.3),(r*.30,1.33)],24),T(0,0,L_)@R('x',90),(226,186,130)); m.add(lathe([(r*.33,1.28),(.03,1.72),(0,1.74)],20),T(0,0,L_)@R('x',90),(40,38,40) if sum(rgb(col) if isinstance(col,str) else col)>0 else 0)
    m.add(lathe([(r*1.03,-.9),(r*1.03,0)],24),R('x',90),(210,190,120)); m.add(cyl(r*.95,.8,.15,24),T(0,0,-1.6)@R('x',90),(226,120,120))
    for z in(-.7,-.45,-.2): m.add(torus(r*1.03,.03,24,6),T(0,0,z)@R('x',90),(170,150,90))
    return m
def book(w,h,d,col,title=None,M=None,rng=None):
    m=Mesh(); c=np.array(rgb(col) if isinstance(col,str) else col,float); m.add(box(w,h-.12,d-.2,.02,1),T(.06,0,0),(236,228,208))
    for z in(-1,1): m.add(box(w+.15,h,.10,.03,2),T(0,0,z*d/2),c)
    m.add(box(.12,h,d+.1,.05,2),T(-w/2,0,0),c)
    for y in(-.36,.36,.30): m.add(box(.03,.06,d+.03,.01,1),T(-w/2-.065,y*h,0),np.clip(c*1.5+40,0,255))
    m.add(box(.03,h*.3,d*.5,.01,1),T(-w/2-.065,.03*h,0),(240,226,190)); return m
def leaf(L_,w,bend=.6,nu=5,nv=14,ser=0,seed=0):
    r=np.random.default_rng(seed); v=np.linspace(0,1,nv); u=np.linspace(-1,1,nu*2+1); prof=np.sin(np.pi*np.clip(v,0,1)**.75)**.8*w*(1+ser*np.where(np.arange(nv)%2,1,-1)*.5)
    P=np.zeros((nv,len(u),3)); an=bend*v; y=np.cumsum(np.cos(an))/nv*L_; z=np.cumsum(np.sin(an))/nv*L_
    for j in range(nv): P[j,:,0]=u*prof[j]; P[j,:,1]=y[j]+0*u; P[j,:,2]=z[j]-np.abs(u)*prof[j]*.35+ .04*L_*np.sin(u*3+v[j]*9)*np.abs(u)
    du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
    U=np.stack(np.meshgrid(u*.5+.5,v),-1); return P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),grid_idx(len(u),nv)
def plant(m,M,n=14,L_=4,w=.7,cols=('#3f8b3a','#5aa648','#2f7040','#7fbf55'),seed=0,bend=1.2,pot='#c4623a',ser=0):
    r=np.random.default_rng(seed)
    if pot: m.add(lathe([(0,0),(1.0,0),(1.05,.1),(1.35,1.9),(1.5,1.9),(1.5,2.3),(1.3,2.3),(1.2,1.9),(0,1.9)],36,30),M,pot); m.add(sph(1.22,20,.2),M@T(0,1.95,0),(60,42,30))
    for i in range(n):
        a=i*137.5; e=r.uniform(5,48); l=L_*r.uniform(.6,1.1); q=M@T(0,2 if pot else 0,0)@R('y',a)@R('x',e); m.add(tube([(0,0,0),(0,l*.3,0)],.05,6),q,'#4c7a34'); m.add(leaf(l,w*r.uniform(.7,1.2),bend*r.uniform(.5,1.2),ser=ser,seed=i),q@T(0,l*.25,0),cols[i%len(cols)],.12,r)
def mug(m,M,col='#e8e2d4',liq=(60,32,18)):
    m.add(lathe([(0,0),(1.2,0),(1.35,.12),(1.4,2.9),(1.36,3.0),(1.26,2.95),(1.22,.3),(0,.25)],44,40),M,col); m.add(torus(.85,.17,30,12),M@T(1.55,1.5,0)@R('x',90),col); m.add(cyl(1.23,.02,.005,40),M@T(0,2.5,0),liq)
def petri(sc,M,rng,cols,n=26):
    g=Mesh(); g.add(lathe([(0,0),(2.1,0),(2.15,.05),(2.15,.6),(2.08,.6),(2.05,.08),(0,.06)],56,30),M,(238,246,248)); sc.glass(g,dict(ior=.05)); m=Mesh()
    m.add(cyl(2.0,.1,.02,48),M@T(0,.05,0),(236,214,170))
    for i in range(n):
        a,r_=rng.uniform(0,6.28),1.8*math.sqrt(rng.random()); m.add(sph(rng.uniform(.06,.24),14,.4),M@T(math.cos(a)*r_,.15,math.sin(a)*r_),cols[i%len(cols)])
    sc.add(m,dict(rough=.12,spec=1))
def jar(sc,M,h=2.4,r=1.,fill=None,seed=0):
    g=Mesh(); g.add(lathe([(0,0),(r*.92,0),(r,.1),(r,h*.8),(r*.75,h*.92),(r*.75,h),(r*.68,h),(r*.68,h*.92),(r*.92,h*.78),(r*.92,.12),(0,.1)],44,40),M,(232,242,240)); sc.glass(g,dict(ior=.07)); m=Mesh(); m.add(cyl(r*.8,.35,.06,36),M@T(0,h,0),(186,140,74))
    rng=np.random.default_rng(seed)
    if fill:
        for i in range(70):
            a,q=rng.uniform(0,6.28),r*.8*math.sqrt(rng.random()); m.add(sph(.13,10),M@T(math.cos(a)*q,.2+h*.6*(i/70),math.sin(a)*q),fill[i%len(fill)])
    sc.add(m,dict(rough=.3))
def desk_lamp(sc,M,col='#1f7a6d',on=1):
    m=Mesh();s=Mesh(); m.add(cyl(2.,.45,.15,44),M,col); s.add(tube([(0,.4,0),(0,6,-2.4)],.16,14),M,steel); s.add(tube([(0,6,-2.4),(0,10.5,1.6)],.16,14),M,steel); s.add(sph(.42,20),M@T(0,6,-2.4),brass); s.add(sph(.36,20),M@T(0,10.5,1.6),brass)
    q=M@T(0,10.6,2.2)@R('x',28); m.add(lathe([(.45,.9),(.6,.7),(1.9,-1.1),(1.95,-1.15),(1.8,-1.1),(.5,.6)],44,60),q,col); sc.add(m,dict(rough=.25,spec=.8,two=1)); sc.add(s,STEEL); b=Mesh(); b.add(sph(.6,24),q@T(0,-.45,0),(255,236,190)); sc.add(b,dict(emis=2.2*on+.2,nosh=1))
def fituv(g):
    P,N,U,I=g; U=U.copy(); U[:,1]/=U[:,1].max(); return P,N,U,I
def paper_sheet(w,h,curl=.12,seed=0):
    r=np.random.default_rng(seed); a,b=r.uniform(0,6,2); return fituv(plane(w,h,22,28,lambda x,z:.03+curl*(np.maximum(0,np.abs(x/w*2)-.55)**2+np.maximum(0,z/h*2-.5)**2)*2+.012*np.sin(x*1.3+a)*np.sin(z*1.1+b)))
def loupe(sc,M,r=2.2,mag=2.2,handle=True):
    """hand magnifier, lens in local xy plane, handle -y"""
    m=Mesh();h=Mesh();g=Mesh(); m.add(torus(r*1.05,r*.075,72,16),M@R('x',90),brass); m.add(torus(r*1.05,r*.03,72,10),M@T(0,0,r*.08)@R('x',90),(240,200,110))
    if handle: m.add(cyl(r*.10,r*.5,.02,24),M@T(0,-r*1.55,0),brass); h.add(lathe([(0,-r*3.7),(r*.13,-r*3.66),(r*.19,-r*3.3),(r*.12,-r*2.5),(r*.17,-r*1.8),(r*.11,-r*1.55),(0,-r*1.55)],36,60),M,(92,44,24)); m.add(torus(r*.13,r*.03,30,10),M@T(0,-r*1.6,0),brass)
    g.add(sph(1,56,.16),M@S(r)@R('x',90),(250,253,255)); sc.add(m,BR); 
    if handle: sc.add(h,dict(rough=.2,spec=.9,bump=.05,bs=6)); 
    sc.glass(g,dict(lens=mag,spec=.55),None)
    # lens needs object space centre: re-add with proper matrix
    sc.gl.pop(); g2=Mesh(); g2.add(sph(1,56,.16),R('x',90),(250,253,255)); sc.glass(g2,dict(lens=mag,spec=.5),M@S(r))
def dustcloud(n,c,sp,seed=0,col=(1,.95,.8),r=.012,t=0,k=1.):
    q=np.random.default_rng(seed); p=q.uniform(-1,1,(n,3))*np.array(sp)+np.array(c); ph=q.uniform(0,6.28,(n,3)); p+=np.sin(ph+t*q.uniform(.3,1.1,(n,3)))*np.array(sp)*.06; b=q.uniform(.15,1,(n,1))*k
    return np.c_[p,r*q.uniform(.5,1.8,n),np.array(col)*b]
def ez(x): x=np.clip(x,0,1); return x*x*x*(x*(6*x-15)+10)
def eo(x): x=np.clip(x,0,1); return 1-(1-x)**3
def keys(t,ks):
    """ks [(t,vec)..] smooth catmull-ish interpolation, returns np vec"""
    ts=[k[0] for k in ks]; v=np.array([k[1] for k in ks],float)
    if t<=ts[0]: return v[0]
    if t>=ts[-1]: return v[-1]
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(ts,v)(t)
