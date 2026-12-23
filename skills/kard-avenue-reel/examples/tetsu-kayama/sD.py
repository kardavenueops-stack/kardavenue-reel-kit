from sC import *
ST=lambda k=.8,s=3.,**q:{**dict(stip=k,sts=s,rough=.65,spec=.22),**q}
def merge_db(r,n,cen,rad,flat=1.): 
    p=r.normal(size=(n,3)); p/=np.linalg.norm(p,axis=1,keepdims=True); return p*rad*r.uniform(.82,1.05,(n,1))*[1,flat,1]+cen,p
def foliage(r,cen,rad,cols,n=220,s=.16,flat=.85):
    """canopy of flat paint dabs facing outward"""
    p,nn=merge_db(r,n,np.array(cen),rad,flat); e=np.zeros((n,12)); e[:,:3]=p; u=np.cross(nn,r.normal(size=(n,3))); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(nn,u); q=(s*r.uniform(.6,1.3,n))[:,None]; e[:,3:6]=u*q*1.5;e[:,6:9]=v*q*.8;e[:,9:12]=nn*q*.15; c=np.array(cols,float)[np.clip(((nn[:,1]*.5+.5)*len(cols)+r.normal(0,.7,n)).astype(int),0,len(cols)-1)]; return e,c
GREEN=[(28,70,58),(44,104,66),(84,148,72),(150,192,84),(222,226,130)]
# ---------- biology: inside a drop of pond water
@memo
def bio():
    r=np.random.default_rng(7); sc=Scene(); G=dict(ior=.10,spec=.8)
    def diatom(M,R0,col,n=36,rings=4):
        g=Mesh();m=Mesh(); g.add(lathe([(0,-.10*R0),(R0*.9,-.10*R0),(R0,0),(R0*.9,.10*R0),(0,.10*R0)],52,30),M,np.array(col)*.35+165); m.add(torus(R0,.05*R0,56,10),M,col); m.add(torus(R0*.42,.03*R0,40,8),M@T(0,.09*R0,0),col); m.add(cyl(R0*.12,.08*R0,.02,20),M@T(0,.08*R0,0),(240,214,120))
        for i in range(n): m.add(tube([(R0*.46,.10*R0,0),(R0*.95,.09*R0,0)],.012*R0,6),M@R('y',i*360/n),col)
        for k in range(rings):
            q=R0*(.52+.12*k)
            for i in range(18+6*k): m.add(cyl(.022*R0,.05*R0,.005,8),M@R('y',i*360/(18+6*k))@T(q,.09*R0,0),(250,236,170))
        sc.glass(g,G); sc.add(m,ST(.5,6/R0,rough=.4,spec=.5))
    diatom(T(-1.9,2.6,-1.5)@R('x',62)@R('z',18),1.75,(214,150,52)); diatom(T(2.9,-2.9,-3)@R('x',50)@R('z',-30),1.5,(80,160,120),28,3); diatom(T(3.4,4.6,-7)@R('x',80),2.2,(190,110,60)); diatom(T(-4.2,-4.8,-6)@R('x',40)@R('z',30),2.,(220,180,90))
    # boat diatoms
    for x,y,z,a,l in((2.3,2.0,-.5,35,1.9),(-2.6,-1.9,-.4,-50,1.6),(.6,-5.2,-2,15,1.8),(-.8,5.9,-4,-20,2.1)):
        M=T(x,y,z)@R('z',a)@R('y',25); t=np.linspace(-1,1,30); w=.30*(1-t**2)**.6*l*.6+.01; g=Mesh(); g.add(tube(np.c_[t*l,0*t,0*t],w,28),M@S(1,1,.45),(226,240,190)); sc.glass(g,G); m=Mesh()
        for q in np.linspace(-.86,.86,26): h=.30*(1-q**2)**.6*l*.6; m.add(tube([(q*l,-h*.96,.02),(q*l,h*.96,.02)],.012,6),M,(196,148,50))
        m.add(tube([(-l*.95,0,.05),(l*.95,0,.05)],.025,8),M,(150,96,40)); 
        for q in(-.45,.45): m.add(sph(.20*l*.5,18,.7),M@T(q*l,0,0),(120,160,60))
        sc.add(m,ST(.6,7,rough=.4))
    return sc
def paramecium(sc,t,M,L_=2.2,col=(236,196,150)):
    u=np.linspace(-1,1,34); w=.52*np.sqrt(np.maximum(1-u**2,0))*(1+.22*u)+.01; bend=.18*np.sin(u*1.8+t*2.2); path=np.c_[u*L_,bend,0*u]; g=Mesh(); g.add(tube(path,w,30),M,np.array(col)*.5+118); sc.glass(g,dict(ior=.09,spec=.9)); m=Mesh(); r=np.random.default_rng(3)
    m.add(sph(.32,24,.8),M@T(.15,bend[18],0)@R('z',30)@S(1.5,1,1),(196,84,96)); m.add(sph(.12,16),M@T(.52,.2,.1),(120,50,90))
    for i,x in enumerate((-1.2,1.15)): 
        rr=.17+.05*math.sin(t*4+i*2); m.add(sph(rr,18),M@T(x,.02,.1),(150,214,220))
        for a in range(0,360,45): m.add(tube([(x+math.cos(math.radians(a))*rr,.02+math.sin(math.radians(a))*rr,.1),(x+math.cos(math.radians(a))*rr*1.9,.02+math.sin(math.radians(a))*rr*1.9,.1)],[.035,.008],6),M,(150,214,220))
    for i in range(22): m.add(sph(r.uniform(.05,.11),10),M@T(r.uniform(-1.6,1.6),r.uniform(-.25,.25),r.uniform(-.2,.2)),[(224,170,60),(110,160,70),(200,120,70)][i%3])
    for i in range(1,33):
        for a in range(0,360,30):
            c_,s_=math.cos(math.radians(a+i*7)),math.sin(math.radians(a+i*7)); ph=.55*math.sin(t*14-i*.55+a*.02); p=path[i]+np.array([0,c_,s_])*w[i]; q=p+np.array([-.10+.10*ph,c_*.17,s_*.17]); m.add(tube([p,q],[.012,.004],4,False),M,(250,232,196))
    sc.add(m,ST(.5,8,rough=.35,spec=.5))
def volvox(sc,t,M,R0=1.5,seed=0):
    g=Mesh(); g.add(sph(R0,44),M,(206,238,196)); sc.glass(g,dict(ior=.10,spec=.8)); m=Mesh(); n=150; k=np.arange(n)+.5; ph=np.arccos(1-2*k/n);th=np.pi*(1+5**.5)*k+t*.5; P=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
    for p in P: m.add(cyl(.085*R0,.03*R0,.01,12),M@T(*(p*R0*.99))@al_(p),(64,150,72)); m.add(sph(.02*R0,6),M@T(*(p*R0*1.02)),(220,90,60))
    for i,(x,y,z) in enumerate(((.35,-.2,.2),(-.35,.25,.1),(.05,.45,-.3),(-.1,-.5,-.1))): m.add(sph(.24*R0,18),M@R('y',t*24)@T(x*R0,y*R0,z*R0),(98,176,74))
    sc.add(m,ST(.7,7/R0))
def al_(n):
    n=norm(n); a=np.cross([0,1,0],n); s=np.linalg.norm(a); m=np.eye(4)
    if s<1e-6: return m
    a/=s; c=n[1]; K_=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); m[:3,:3]=np.eye(3)+s*K_+(1-c)*K_@K_; return m
def biof(t):
    b=bio(); sc=Scene(); sc.it=list(b.it); sc.gl=list(b.gl); k=(t-15.0); 
    u=t-17.05
    paramecium(sc,t,T(-1.4+1.5*u,.1+.25*math.sin(t*2),.6)@R('z',18-5*u)@R('y',-14)); volvox(sc,t,T(2.6-.3*u,-.6+3.4,-3.4),1.35); volvox(sc,t,T(-2.9+.2*u,-1.0-3.6,-2.6),1.5)
    # algae strands, bubbles
    m=Mesh(); r=np.random.default_rng(1)
    for i in range(7):
        x=r.uniform(-6,6); y0=-9; p=[(x+.5*math.sin(j*.5+i+t*.9)*j*.10,y0+j*.75,-6-r.uniform(0,3) if j==0 else -6-i*.5) for j in range(22)]; m.add(tube(p,.17,10),None,GREEN[1+i%3]); 
        for j in range(2,22,2): m.add(torus(.18,.03,14,6),T(*p[j]),GREEN[3])
    sc.add(m,ST(.8,5)); g=Mesh()
    for i in range(26): x,y,z,q=r.uniform(-4,4),r.uniform(-7,7),r.uniform(-5,2.5),r.uniform(.05,.30); g.add(sph(q,20),T(x,(y+t*.5*(1+i%3)+8)%16-8,z),(236,250,246))
    sc.glass(g,dict(ior=.06,spec=1.))
    p=r.uniform(-1,1,(1500,3))*[7,10,8]-[0,0,4]; e=np.zeros((1500,12)); e[:,:3]=p; q=np.linalg.qr(r.normal(size=(1500,3,3)))[0]; s=r.uniform(.02,.07,1500)[:,None]; e[:,3:6]=q[:,0]*s*1.5;e[:,6:9]=q[:,1]*s;e[:,9:12]=q[:,2]*s*.2; sc.dabs(e,np.array([(224,190,90),(120,180,90),(240,232,190),(70,140,120)])[r.integers(0,4,1500)],dict(rough=.6,nosh=1))
    eye=np.array([-1.6+2.0*soft(u/1.65),.5-.9*u*.6,9.8-2.4*soft(u/1.65)]); tg=np.array([.1+.3*u,.1,0]); l=dict(key=(-.3,.75,.6),kc=(1.9,1.95,1.6),sky=(.34,.62,.55),gnd=(.10,.26,.24),rim=(.2,.5,-.9),rc=(.7,1.3,.9),fog=(.10,.34,.30),fogd=.045,fog0=9,bg0=(.02,.13,.13),bg1=(.30,.62,.44),rad=8,bias=.02,aor=.4,caust=.9,gobos=.55,time=t,expo=.74,boxes=[(-.4,.8,.4,.86,2.4,1.02,.06),(.7,.5,.4,.93,1.6,1.0,.04)])
    return R_(sc,eye,tg,40,l,aper=30,maxr=26,foc=float(np.linalg.norm(eye-tg))-.6,dust=dustcloud(50,(0,0,-1),(5,8,5),5,col=(.7,1,.75),r=.03,t=t,k=.5))
shot('05bio',17.05,18.72)(biof)
# ---------- game + comics desk
def gametex(t):
    W_,H_=160,120; im=Image.new('RGB',(W_,H_),(24,30,66)); d=ImageDraw.Draw(im); r=np.random.default_rng(1); sc_=t*46
    for i in range(46): x=(r.integers(0,320)-sc_*.15)%W_; y=r.integers(0,70); d.point((x,y),fill=(230,220,170))
    for i in range(5):
        x=(i*54-sc_*.35)%270-54; d.polygon([(x,92),(x+27,46+i%2*12),(x+54,92)],fill=(52,62,122)); d.polygon([(x+20,58+i%2*12),(x+27,46+i%2*12),(x+34,58+i%2*12)],fill=(196,206,236))
    for i in range(9): x=(i*30-sc_*.6)%270-30; d.ellipse((x,78,x+22,98),fill=(40,110,92)); d.rectangle((x+9,94,x+12,102),fill=(90,60,50))
    for i in range(24): x=(i*12-sc_)%288-12; d.rectangle((x,101,x+11,119),fill=(170,96,58)); d.rectangle((x,101,x+11,104),fill=(104,190,88)); d.rectangle((x+3,109,x+6,111),fill=(120,62,44))
    for i in range(5): x=(i*46+20-sc_)%230-20; y=72-8*(i%2); w=[5,3,1,3][int(t*8+i)%4]; d.ellipse((x-w,y-5,x+w,y+5),fill=(250,206,70)); 
    y=int(84-26*abs(math.sin(t*5.2))); x=58; d.rectangle((x,y,x+11,y+9),fill=(244,232,210)); d.rectangle((x-1,y-3,x+12,y),fill=(220,70,70)); d.rectangle((x+7,y+3,x+8,y+5),fill=(20,20,30)); d.rectangle((x+1,y+10,x+10,y+14),fill=(60,130,190)); q=int(t*10)%2*3; d.rectangle((x+1+q,y+15,x+3+q,y+17),fill=(40,40,60)); d.rectangle((x+8-q,y+15,x+10-q,y+17),fill=(40,40,60))
    for i in range(3): d.rectangle((6+i*10,6,12+i*10,11),fill=(226,70,80)); 
    a=np.array(im.resize((1280,960),Image.NEAREST)).astype(float); yy=np.arange(960)[:,None,None]; xx=np.arange(1280)[None,:,None]; a*=.80+.20*np.sin(yy*np.pi*2/8+1.5); a*=.94+.06*np.sin(xx*np.pi*2/4); return np.clip(a*1.15,0,255).astype(np.uint8)
def comicpage(seed,w=900,h=1260):
    """original doodle comic page: ink + stipple, no text"""
    def key(): 
        r=np.random.default_rng(seed); im=Image.new('RGB',(w,h),(248,242,226)); d=ImageDraw.Draw(im); rows=[(.27,2),(.30,1),(.36,3)] if seed%2 else [(.36,1),(.27,3),(.30,2)]; y=36
        pal=[(236,190,92),(120,176,176),(222,118,86),(196,208,150),(228,214,190),(104,120,166)]
        def stip(b,c,n,f):
            for _ in range(n):
                x,yy=r.uniform(b[0],b[2]),r.uniform(b[1],b[3])
                if r.random()<f((x-b[0])/(b[2]-b[0]),(yy-b[1])/(b[3]-b[1])): q=r.uniform(1.2,3); d.ellipse((x-q,yy-q*.7,x+q,yy+q*.7),fill=c)
        for frac,n in rows:
            hh=frac*(h-72)-14; x=36
            for i in range(n):
                ww=(w-72-14*(n-1))/n; b=(x,y,x+ww,y+hh); c=pal[r.integers(6)]; d.rectangle(b,fill=c); stip(b,tuple(int(v*.62) for v in c),int(ww*hh/150),lambda u,v:v); stip(b,(255,250,230),int(ww*hh/260),lambda u,v:1-v)
                k=r.integers(5); cx,cy=x+ww*.5,y+hh*.64; s=min(ww,hh)*.27; I=(40,34,44); gy=y+hh*.82; d.rectangle((x,gy,x+ww,y+hh),fill=tuple(int(v*.75) for v in c)); 
                if k in(0,1,4): # person walking, backpack
                    d.ellipse((cx-s*.42,cy-s*1.35,cx+s*.42,cy-s*.5),fill=(244,212,176),outline=I,width=5); d.pieslice((cx-s*.48,cy-s*1.45,cx+s*.48,cy-s*.55),170,370,fill=(74,54,60),outline=I); d.rounded_rectangle((cx-s*.4,cy-s*.5,cx+s*.4,cy+s*.45),12,fill=[(214,92,70),(70,130,150),(240,200,110)][k%3],outline=I,width=5); d.line((cx-s*.2,cy+s*.45,cx-s*.35,cy+s),fill=I,width=9); d.line((cx+s*.2,cy+s*.45,cx+s*.35,cy+s),fill=I,width=9); d.rounded_rectangle((cx-s*.75,cy-s*.4,cx-s*.4,cy+s*.25),8,fill=(80,110,80),outline=I,width=4); d.ellipse((cx+s*.08,cy-s*1.0,cx+s*.17,cy-s*.88),fill=I); d.ellipse((cx-s*.14,cy-s*1.0,cx-s*.05,cy-s*.88),fill=I)
                    if hh>240: d.ellipse((cx+s*.5,y+16,cx+s*2.1,y+s*.95),fill=(255,253,246),outline=I,width=4); [d.line((cx+s*.8,y+s*.35+j*16,cx+s*1.8,y+s*.35+j*16),fill=(120,110,120),width=4) for j in range(3)]
                elif k==2: # houses
                    q=x+8
                    while q<x+ww-30:
                        bw=r.uniform(44,84);bh=r.uniform(.35,.68)*hh; bw=min(bw,x+ww-8-q); d.rectangle((q,gy-bh,q+bw,gy),fill=pal[r.integers(6)],outline=I,width=4); d.polygon([(q-3,gy-bh),(q+bw/2,gy-bh-26),(q+bw+3,gy-bh)],fill=(170,84,64),outline=I); 
                        for a in np.arange(q+9,q+bw-14,20):
                            for b_ in np.arange(gy-bh+12,gy-18,28): d.rectangle((a,b_,a+10,b_+16),fill=(250,238,180),outline=I)
                        q+=bw+3
                else: # cup
                    d.rounded_rectangle((cx-s*.7,cy-s*.5,cx+s*.5,cy+s*.6),16,fill=(250,248,240),outline=I,width=6); d.arc((cx+s*.3,cy-s*.3,cx+s*.95,cy+s*.35),-90,90,fill=I,width=8); d.ellipse((cx-s*.7,cy-s*.65,cx+s*.5,cy-s*.32),fill=(110,66,44),outline=I,width=5)
                    for j in range(3): d.line([(cx-s*.45+j*s*.33+8*math.sin(v),cy-s*.75-v*12) for v in np.linspace(0,5,14)],fill=I,width=4)
                d.rectangle(b,outline=I,width=7); x+=ww+14
            y+=hh+14
        return (np.array(im).astype(float)*(paper_img('#ffffff',s=1300,seed=seed)[:h,:w]/255.)).astype(np.uint8)
    return tex(f'cp{seed}',key)
@memo
def studio():
    sc=Scene(); q=Mesh(); q.add(plane(80,46,2,2),T(0,0,-2),(255,255,255)); sc.add(q,dict(tex=WOOD('wood2',c1='#8a5a34',c2='#d6a266',c3='#4a2c18',seed=4),rough=.4,spec=.5,uvs=1.6,bump=.05,bs=3)); room(sc,-24,'#8a4b3c',seed=6)
    m=Mesh(); bc=(222,208,180); m.add(box(17,14.5,3,.7,4),T(0,9.2,-2.2),bc); m.add(box(14,11.5,9,1.4,4),T(0,9.2,-8),np.array(bc)*.93); m.add(box(9,1.2,8,.4,3),T(0,.7,-5),np.array(bc)*.9); m.add(cyl(2.2,1.6,.2,36),T(0,1.,-5),np.array(bc)*.85)
    for x in np.arange(-6,6.1,.8): m.add(box(.35,.12,6,.03,1),T(x,15.05,-8),(120,108,92))
    m.add(box(5,.5,.35,.1,2),T(-4,2.75,-.55),(190,176,150)); sc.add(m,ST(.35,5,rough=.45,spec=.45)); b=Mesh(); b.add(box(14.4,11,.6,.5,3),T(0,9.9,-.95),(46,42,48)); 
    for i in range(3): b.add(cyl(.36,.4,.06,20),T(3.2+i*1.3,2.75,-.7)@R('x',90),(60,54,60))
    sc.add(b,dict(rough=.3,spec=.6)); s=Mesh(); s.add(sph(.18,14),T(6.9,2.75,-.6),(90,230,120)); sc.add(s,dict(emis=1.6))
    # keyboard
    k=Mesh(); M=T(0,.55,7)@R('x',6); k.add(box(15.5,.9,5.6,.25,3),M,(214,200,172)); r=np.random.default_rng(0)
    for row in range(4):
        for c in range(13): k.add(box(.92,.55,.92,.14,2),M@T(-6.6+c*1.08+row*.18,.62,-1.75+row*1.08),[(240,232,212),(240,232,212),(226,216,192),(214,92,70)][3 if (row,c) in((0,0),(2,12)) else r.integers(3)])
    k.add(box(6,.5,.9,.14,2),M@T(-.4,.6,2.5),(240,232,212)); sc.add(k,ST(.3,6,rough=.45,spec=.4))
    # original gamepad with cable
    g=Mesh(); M=T(-9.5,.7,11.4)@R('y',28); g.add(box(6.4,1.1,3.1,.5,4),M,(88,84,140)); g.add(box(1.5,.35,.5,.1,2),M@T(-1.9,.65,0),(36,34,44)); g.add(box(.5,.35,1.5,.1,2),M@T(-1.9,.65,0),(36,34,44)); g.add(cyl(.38,.4,.1,24),M@T(1.4,.45,.35),(236,190,70)); g.add(cyl(.38,.4,.1,24),M@T(2.3,.45,-.3),(220,84,70)); 
    for x in(-.35,.35): g.add(box(.5,.2,.2,.08,2),M@T(x,.58,.6)@R('y',20),(40,38,50))
    u=np.linspace(0,1,30); g.add(tube(np.c_[-9.5+7*u,.3+0*u,9.6-6*u+1.5*np.sin(u*9)],.13,10),None,(44,42,52)); sc.add(g,ST(.3,6,rough=.35,spec=.5))
    for i,(x,z,a,s_) in enumerate(((7.6,13.2,-14,1),(-1.6,16.6,9,3),(12.8,8,24,2),(-12,17,-22,4),(4.5,20.5,-6,5))): p=Mesh(); p.add(paper_sheet(7.6,10.6,.10,i),T(x,.03+.05*i,z)@R('y',a),(255,255,255)); sc.add(p,dict(tex=comicpage(s_),rough=.8,spec=.15,two=1))
    # ink bottle, brushes, eraser, dip pen, crumpled paper, cup of pens
    n=Mesh(); n.add(lathe([(0,0),(1.2,0),(1.3,.1),(1.3,1.6),(.7,2.),(.7,2.4),(0,2.4)],36,40),T(13.4,0,15.2),(34,32,58)); n.add(cyl(.8,.6,.1,30),T(13.4,2.4,15.2),(214,92,70)); sc.add(n,dict(rough=.12,spec=1)); pc=Mesh()
    for c,x,z,a in(('#e8b53a',2.6,14.0,18),('#2f7f86',10.4,18.6,-62),('#d14b3c',-5.8,13.6,66)): pc.merge(pencil(c),T(x,.55,z)@R('y',a))
    sc.add(pc,dict(rough=.3)); m=Mesh(); mug(m,T(12.5,0,2)@R('y',30)@S(1.3),'#3f7f86'); m.add(box(2.4,.9,1.3,.2,3),T(8.2,.5,20.6)@R('y',30),(244,240,232)); m.add(box(1.3,.96,1.36,.15,2),T(7.9,.5,20.8)@R('y',30)@T(-.35,0,0),(214,92,70)); plant(m,T(-14,0,-3)@S(1.6),16,4.6,.7,seed=9,pot='#3f6f8a'); 
    for i in range(30): m.add(sph(r.uniform(.05,.16),8,.4),T(r.uniform(-3,9),.03,r.uniform(11,20)),(210,140,130))
    sc.add(m,ST(.4,5)); desk_lamp(sc,T(-15,0,4)@R('y',40)@S(1.2),'#d8973a'); return sc
def studiof(t):
    b=studio(); sc=Scene(); sc.it=list(b.it); u=t-18.72; tt=gametex(t); i=tex('game',tt); L.tex_set(i,1280,960,np.ascontiguousarray(np.dstack([tt,np.full(tt.shape[:2],255,np.uint8)])).ctypes.data_as(bp))
    sm=Mesh(); X,Y=np.meshgrid(np.linspace(-1,1,20),np.linspace(1,-1,16)); P=np.stack([X*6.4,9.9+Y*4.8,-.62+.40*(1-X**2)*(1-Y**2)],-1); N=np.stack([X*.12,Y*.12,np.ones_like(X)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); sm.add((P.reshape(-1,3),N.reshape(-1,3),np.stack([X*.5+.5,.5-Y*.5],-1).reshape(-1,2),grid_idx(20,16)[:,::-1]),None,(255,255,255)); sc.add(sm,dict(tex=i,emis=.95,rough=.35,spec=.25),None)
    eye=keys(u,[(0,(3.4,10.6,27)),(.72,(.4,12.2,31)),(1.25,(3.2,14.5,27.5)),(1.85,(4.2,13.2,24.6))]); tg=keys(u,[(0,(.2,9.4,-1)),(.72,(0,8.0,0)),(1.25,(2.4,1.8,11.2)),(1.85,(3.2,.6,13.6))])
    return R_(sc,eye,tg,42,{**DAY,**dict(center=(1,3,8),rad=19,bias=.03,gobo=.45,gobos=.2,time=t,sky=(.60,.56,.58),pts=[(-9,8,9,1.3,.9,.45,5)])},aper=26,maxr=26,dust=dustcloud(40,tg,(9,8,9),2,r=.02,t=t,k=.7))
shot('06studio',18.72,20.55)(studiof)
# ---------- Berlin miniature
@memo
def berlin():
    r=np.random.default_rng(11); sc=Scene(); m=Mesh(); gl=Mesh(); dE=[];dC=[]
    m.add(plane(90,90,2,2),None,(126,132,128)); m.add(box(90,.12,3.4,.02,1),T(0,.02,3.6),(92,98,108)); m.add(box(90,.22,1.5,.04,1),T(0,.06,1.1),(196,186,166)); m.add(box(90,.22,1.6,.04,1),T(0,.06,6.1),(196,186,166))
    for x in np.arange(-44,45,.75): m.add(box(.7,.05,1.42,.02,1),T(x,.17,1.1),np.array((206,196,176))*r.uniform(.85,1.08)); m.add(box(.7,.05,1.5,.02,1),T(x,.17,6.1),np.array((206,196,176))*r.uniform(.85,1.08))
    for x in np.arange(-44,45,2.2): m.add(box(1.1,.02,.13,.005,1),T(x,.09,3.6),(236,232,214))
    pal=[(232,178,104),(222,138,106),(236,214,166),(150,176,168),(210,104,84),(176,190,142),(238,196,176),(126,150,176)]
    def house(x,z,w,fl,c,dz=3.6,face=1):
        h=1.0+fl*1.12; c=np.array(c,float); m.add(box(w,h,dz,.05,1),T(x,h/2,z),c); zf=z+dz/2
        m.add(box(w+.1,.95,.12,.03,1),T(x,.48,zf),c*.72); m.add(box(w+.25,.16,.35,.04,1),T(x,1.02,zf+.02),(240,230,208)); m.add(box(w+.4,.24,.5,.06,2),T(x,h-.05,zf-.05),(244,234,212)); 
        for q in np.arange(-w/2+.2,w/2,.3): m.add(box(.10,.14,.16,.02,1),T(x+q,h-.24,zf+.08),(226,214,190))
        # mansard roof + dormers + chimneys
        m.add(prism([(-dz/2-.1,0),(dz/2+.1,0),(dz/2-.55,1.15),(-dz/2+.55,1.15)],w+.12),T(x-w/2-.06,h+.05,z)@R('y',90)@S(-1,1,1) if 0 else T(x-w/2-.06,h+.05,z)@np.array([[0,0,1,0],[0,1,0,0],[-1,0,0,0],[0,0,0,1.]]),(150,74,58))
        n=max(2,int(w/1.05)); 
        for i in range(n):
            wx=x-w/2+(i+.5)*w/n
            for f_ in range(fl):
                wy=1.62+f_*1.12; lit=r.random()<.35; m.add(box(.58,.82,.10,.03,1),T(wx,wy,zf+.01),(246,238,218)); gl.add(box(.44,.68,.06,.01,1),T(wx,wy,zf+.045),(255,214,130) if lit else (74,104,124)); m.add(box(.035,.68,.05,.005,1),T(wx,wy,zf+.075),(246,238,218)); m.add(box(.44,.035,.05,.005,1),T(wx,wy+.12,zf+.075),(246,238,218)); m.add(box(.72,.08,.2,.02,1),T(wx,wy-.45,zf+.07),(230,220,196)); m.add(prism([(-.38,0),(.38,0),(0,.2)],.12),T(wx,wy+.45,zf),(236,226,204))
                if f_ in(1,2) and (i+f_)%3==0 :
                    m.add(box(.95,.08,.5,.02,1),T(wx,wy-.42,zf+.25),(220,208,184))
                    for q in np.linspace(-.44,.44,8): m.add(cyl(.016,.36,.004,6),T(wx+q,wy-.38,zf+.48),(48,54,60))
                    m.add(box(.95,.03,.03,.01,1),T(wx,wy-.02,zf+.48),(48,54,60)); e,c_=foliage(r,(wx,wy-.12,zf+.5),.2,GREEN[1:]+[(230,90,90),(240,150,170)],26,.05); dE.append(e);dC.append(c_)
            if i%2==0: m.add(box(.62,.7,.6,.04,1),T(wx,h+.55,zf-.35),c*.9); gl.add(box(.36,.42,.05,.01,1),T(wx,h+.55,zf-.03),(90,120,140)); m.add(prism([(-.42,0),(.42,0),(0,.32)],.75),T(wx,h+.9,zf-.72),(140,66,52))
        for q in(-.32,.28): m.add(box(.34,1.0,.34,.03,1),T(x+q*w,h+1.6,z-.4),(176,96,72)); m.add(box(.42,.1,.42,.02,1),T(x+q*w,h+2.12,z-.4),(120,64,50)); m.add(cyl(.08,.26,.02,10),T(x+q*w,h+2.15,z-.4),(90,60,54))
        # shopfront
        m.add(box(.62,.86,.1,.03,1),T(x-w*.30,.5,zf+.05),(70,90,84)); gl.add(box(w*.42,.55,.05,.01,1),T(x+w*.15,.52,zf+.05),(250,216,150)); a=np.array([(214,84,70),(70,130,130),(226,176,72)][r.integers(3)])
        for j,q in enumerate(np.arange(-w*.24,w*.24,.16)): m.add(box(.16,.03,.55,.005,1),T(x+w*.15+q+.08,.98,zf+.3)@R('x',22),a if j%2 else (246,238,220))
    x=-26
    while x<26:
        w=r.uniform(3.4,5.4); house(x+w/2,-1.7,w-.03,r.integers(4,6),pal[r.integers(8)]); x+=w
    x=-30
    while x<30:
        w=r.uniform(3.6,6); house(x+w/2,-11,w-.03,r.integers(4,7),np.array(pal[r.integers(8)])*.9); x+=w
    # TV tower
    M=T(40,0,2.2)@S(1.15); m.add(lathe([(0,0),(2.2,0),(1.5,2),(.95,6),(.66,14),(.52,20)],36,60),M,(206,206,204)); m.add(sph(2.0,44),M@T(0,21.4,0),(190,196,204)); 
    for a in range(0,360,12):
        for ph in(-26,0,26): m.add(box(.26,.26,.08,.02,1),M@T(0,21.4,0)@R('y',a)@R('x',ph)@T(0,0,2.0),(110,130,150) if ph else (236,214,150))
    m.add(torus(2.04,.12,56,10),M@T(0,21.4,0),(150,156,166)); m.add(lathe([(.5,23),(.42,25),(.30,25),(.30,28),(.2,28),(.2,31),(.09,31),(.05,35),(0,35)],24,30),M,(214,72,62)); 
    for k in range(5): m.add(cyl(.32-.04*k,.7,.02,20),M@T(0,25+k*1.7,0),(240,240,236))
    # viaduct with arches + rails
    for x in np.arange(-44,45,4.4):
        m.add(box(.8,3.3,2.6,.06,1),T(x,1.65,9.9),(178,92,68)); a=np.radians(np.linspace(0,180,15)); arch=[(-2.2,1.9),(-2.2,0)]; P=[(-2.2,1.5)]+[(-1.8*math.cos(q),1.3*math.sin(q)) for q in a]+[(2.2,1.5)]; P=[(-2.2,0)]+[(-1.8*math.cos(q),1.35*math.sin(q)) for q in a]+[(2.2,0),(2.2,1.7),(-2.2,1.7)]; m.add(prism(P,2.5),T(x+2.2,2.0,8.65),(196,108,80)); m.add(torus(1.85,.10,28,8,180),T(x+2.2,2.0,11.17)@R('x',-90),(232,206,170))
        for q in range(9): m.add(box(.42,.05,.03,.005,1),T(x+r.uniform(-.3,.3),.4+q*.33,11.21),(150,74,54))
    m.add(box(90,.35,3,.05,1),T(0,3.75,9.9),(214,196,166)); m.add(box(90,.08,.1,.02,1),T(0,4.02,9.4),(110,112,120)); m.add(box(90,.08,.1,.02,1),T(0,4.02,10.4),(110,112,120))
    for x in np.arange(-44,45,.5): m.add(box(.16,.05,1.6,.01,1),T(x,3.95,9.9),(120,84,62)); m.add(cyl(.03,.6,.005,6),T(x,3.9,11.3),(70,96,96))
    m.add(box(90,.05,.06,.01,1),T(0,4.5,11.3),(70,96,96))
    # trees, lamps, bikes, benches, kiosk
    for x in np.arange(-25,26,4.6):
        x+=r.uniform(-.5,.5); m.add(tube([(x,0,1.3),(x+.06,1.1,1.3),(x-.05,2.0,1.35)],[.13,.10,.07],10),None,(104,74,58)); 
        for k in range(3): m.add(tube([(x,1.5,1.3),(x+r.uniform(-.7,.7),2.5,1.3+r.uniform(-.6,.6))],[.06,.03],8),None,(104,74,58))
        for k in range(5): 
            c0=(x+r.uniform(-.6,.6),2.7+r.uniform(-.3,.7),1.3+r.uniform(-.5,.5)); m.add(sph(.55,14),T(*c0),GREEN[1]); e,c_=foliage(r,c0,.72,GREEN,260,.085); dE.append(e);dC.append(c_)
    for x in np.arange(-8,26,6.2):
        m.add(tube([(x,0,5.6),(x,3.0,5.6),(x,3.3,5.35),(x,3.3,5.0)],.06,10),None,(44,66,64)); m.add(cyl(.12,.5,.03,14),T(x,0,5.6),(44,66,64)); gl.add(sph(.18,16,1.2),T(x,3.12,4.95),(255,226,150))
    for x,z,a,c in((-1.6,6.0,8,(214,72,62)),(1.1,5.9,-10,(60,130,150)),(-7,6.1,4,(236,184,70)),(6.6,1.1,-6,(90,150,90))):
        M=T(x,.18,z)@R('y',a)
        for q in(-.42,.42):
            m.add(torus(.27,.022,28,6),M@T(q,.28,0)@R('x',90),(40,40,46))
            for k in range(0,180,30): m.add(tube([(q+.26*math.cos(math.radians(k)),.28+.26*math.sin(math.radians(k)),0),(q-.26*math.cos(math.radians(k)),.28-.26*math.sin(math.radians(k)),0)],.004,4),M,(200,200,200))
        for p in([(-.42,.28,0),(-.12,.62,0),(.3,.62,0),(.0,.28,0),(-.42,.28,0)],[(-.12,.62,0),(0,.28,0)],[(.42,.28,0),(.28,.76,0)]): m.add(tube(p,.022,6),M,c)
        m.add(box(.2,.05,.1,.02,1),M@T(-.15,.70,0),(50,40,40)); m.add(tube([(.28,.76,-.16),(.28,.76,.16)],.018,6),M,(50,40,40)); m.add(tube([(-.12,.62,0),(-.15,.7,0)],.018,6),M,(200,200,200))
    M=T(-4.4,.17,1.2); m.add(cyl(.62,2.3,.06,36),M,(236,220,180)); m.add(cyl(.74,.16,.05,36),M@T(0,2.3,0),(60,96,90)); m.add(sph(.6,30,.5),M@T(0,2.42,0),(60,96,90))
    for i,a in enumerate(range(0,360,45)): m.add(box(.40,.6,.02,.005,1),M@R('y',a)@T(0,.7+.75*(i%2),.62),[(214,84,70),(240,190,80),(70,130,140),(96,72,140)][i%4])
    sc.add(m,ST(.75,5.5)); sc.add(gl,dict(rough=.10,spec=.9,emis=.22)); sc.dabs(np.concatenate(dE),np.concatenate(dC),dict(rough=.6,spec=.25)); return sc
@memo
def train():
    m=Mesh();g=Mesh(); c=(246,196,52)
    for i in range(4):
        M=T(i*7.1,4.35,9.9)@R('y',180); m.add(box(6.8,2.1,2.0,.28,3),M@T(0,1.1,0),c); m.add(box(6.6,.22,1.7,.1,2),M@T(0,2.24,0),(196,200,204)); m.add(box(6.82,.10,2.03,.02,1),M@T(0,.55,0),(60,60,66)); 
        for j,x in enumerate(np.linspace(-2.8,2.8,7)):
            if j in(1,3,5): m.add(box(.80,1.5,2.06,.03,1),M@T(x,1.02,0),(226,170,40)); g.add(box(.56,.75,2.09,.05,1),M@T(x,1.3,0),(70,96,116))
            else: g.add(box(.86,.75,2.05,.08,2),M@T(x,1.35,0),(255,226,160) if j%4==0 else (80,110,128))
        for x in(-2.3,2.3): m.add(box(1.5,.35,1.6,.08,1),M@T(x,-.05,0),(56,56,62))
        for x in(-2.7,-1.9,1.9,2.7): m.add(cyl(.26,.1,.02,20),M@T(x,-.1,1.0)@R('x',90),(90,90,96))
        if i<3: m.add(box(.4,1.7,1.5,.05,1),M@T(-3.55,1.0,0),(70,70,76))
    M=T(-3.42,4.35,9.9)@R('y',180); g.add(box(.06,.85,1.5,.1,2),M@T(0,1.45,0),(60,84,104)); 
    for z in(-.6,.6): g.add(sph(.15,14),M@T(0,.6,z),(255,250,220))
    return m,g
def berl(t,eye,tg,fov=38,ap=26,W=None,H=None,tr=None,foc=13.):
    b=berlin(); sc=Scene(); sc.it=list(b.it); sc.db=list(b.db); m,g=train(); x=tr if tr is not None else 6-8.5*(t-20.55); sc.add(m,ST(.5,5,rough=.4,spec=.5),T(x,0,0)); sc.add(g,dict(rough=.1,spec=.9,emis=.3),T(x,0,0))
    # cloud dabs
    r=np.random.default_rng(3); e=[];c=[]
    for i in range(9):
        cx,cy,cz=58+3*math.sin(i*1.7),16+(i*37%26),-34+i*8.5+.5*t; q,cc=foliage(np.random.default_rng(i),(cx,cy,cz),4.2,[(214,178,170),(240,214,196),(255,240,222),(255,252,244)],900,.55,.42); e.append(q);c.append(cc)
    sc.dabs(np.concatenate(e),np.concatenate(c),dict(rough=.8,nosh=1,emis=.25)); kw=dict(W=W,H=H) if W else dict(W=Q['W'],H=Q['H'])
    return render(sc,eye,tg,fov,ss=Q['ss'],light={**DAY,**dict(key=(-.55,.62,.65),kc=(2.05,1.88,1.55),sky=(.52,.66,.84),center=(0,4,4),rad=22,bias=.02,aor=.7,fog=(.62,.74,.80),fogd=.011,fog0=14,bg0=(.86,.80,.66),bg1=(.20,.50,.74),soft=14,expo=.68)},aper=ap,maxr=22,foc=foc,dust=None,**kw)
def berlinf(t):
    u=soft((t-20.55)/1.55); return berl(t,(-16.5+3.2*u,2.0+1.9*u,4.9-.5*u),(4,6.2+.6*u,4.0),58,ap=20)
shot('07berlin',20.55,22.1)(berlinf)
