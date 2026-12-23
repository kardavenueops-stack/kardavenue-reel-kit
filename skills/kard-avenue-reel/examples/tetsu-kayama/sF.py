from sE import *
# ---------- Dottler: sunset hill
SUN=dict(key=(-.62,.30,-.18),kc=(2.6,1.55,.75),sky=(.70,.52,.46),gnd=(.34,.20,.20),rim=(-.5,.25,-.8),rc=(2.4,1.2,.45),expo=.66)
def rock(m,M,s,c,seed):
    r=np.random.default_rng(seed); P,N,U,I=sph(1,20); d=1+.22*np.sin(P@r.normal(size=(3,))*3+1)+.13*np.sin(P@r.normal(size=(3,))*6); P=P*d[:,None]*[1,.7,1]; m.add((P,norm(1)*0+N,U,I),M@S(s),c)
@memo
def hill():
    r=np.random.default_rng(6); sc=Scene(); m=Mesh(); hf=lambda x,z:4.2*np.exp(-((x-1)**2/70+(z+1)**2/52))+.5*np.sin(x*.5)*np.cos(z*.45)+.16*np.sin(x*1.7+z*1.3)-4.2
    m.add(plane(70,60,120,100,hf),None,(110,132,62)); dE=[];dC=[]
    # grass dabs
    n=26000; x=r.uniform(-26,26,n); z=r.uniform(-26,16,n); y=hf(x,z); e=np.zeros((n,12)); e[:,:3]=np.c_[x,y+.10,z]; a=r.uniform(0,6.28,n); s=r.uniform(.05,.15,n); l=r.normal(0,.35,(n,2)); e[:,3:6]=np.c_[l[:,0],np.ones(n),l[:,1]]*(s*2.2)[:,None]; e[:,6:9]=np.c_[np.cos(a),0*a,np.sin(a)]*(s*.55)[:,None]; e[:,9:12]=np.c_[-np.sin(a),0*a,np.cos(a)]*(s*.12)[:,None]
    c=np.array([(74,104,52),(120,142,58),(170,164,66),(206,122,66),(150,76,70),(230,196,92)])[np.clip((r.random(n)**1.4*6).astype(int),0,5)]; dE.append(e);dC.append(c)
    # dead trunks like driftwood
    def trunk(x,z,h,sd):
        q=np.random.default_rng(sd); y0=float(hf(x,z)); p=[(x+.25*math.sin(i*.8+sd),y0-.3+h*i/10,z+.2*math.cos(i*.7)) for i in range(11)]; m.add(tube(p,np.linspace(.62,.16,11),14),None,(196,178,150))
        for i in range(4,10): 
            a=q.uniform(0,6.28);l_=q.uniform(.8,1.9)*(1-i/14); b=np.array(p[i]); m.add(tube([b,b+[math.cos(a)*l_*.5,.35*l_,math.sin(a)*l_*.4],b+[math.cos(a)*l_,1.0*l_,math.sin(a)*l_*.6]],[.17,.11,.03],8),None,(206,188,158))
        for i in range(5): a=i*1.26; m.add(tube([(x,y0+.5,z),(x+math.cos(a)*.8,y0+.05,z+math.sin(a)*.8),(x+math.cos(a)*1.5,y0-.3,z+math.sin(a)*1.5)],[.35,.2,.06],8),None,(180,160,134))
    trunk(-3.7,-1.6,7.5,1); trunk(4.3,-2.6,9.6,4); trunk(8.6,2.5,4,7)
    for i in range(34): x,z=r.uniform(-11,12),r.uniform(-9,10); rock(m,T(x,float(hf(x,z))+.05,z),r.uniform(.14,.62),[(150,132,140),(120,100,116),(176,160,150)][i%3],i)
    # log + mushrooms + flowers
    m.add(tube([(-6.6,float(hf(-5,3.6))+.45,3.9),(-2.7,float(hf(-3,4.2))+.45,4.5)],.52,18),None,(150,96,62)); m.add(torus(.40,.05,24,6),T(-2.66,float(hf(-3,4.2))+.45,4.51)@R('z',90),(214,166,110)); m.add(torus(.2,.04,20,6),T(-2.64,float(hf(-3,4.2))+.45,4.52)@R('z',90),(214,166,110))
    for i in range(26):
        x,z=r.uniform(-6,7),r.uniform(1.5,8); y=float(hf(x,z)); h=r.uniform(.25,.6); m.add(tube([(x,y,z),(x+.04,y+h,z)],.05,8),None,(240,224,196)); m.add(sph(.19*h/.4,16,.6),T(x+.04,y+h,z),[(214,72,58),(236,160,60),(150,96,160)][i%3]); 
        for k in range(5): a=k*1.257; m.add(sph(.035,8,.5),T(x+.04+math.cos(a)*.10*h/.4,y+h+.075*h/.4,z+math.sin(a)*.10*h/.4),(250,240,220))
    for i in range(60):
        x,z=r.uniform(-9,10),r.uniform(-4,9); y=float(hf(x,z)); h=r.uniform(.35,.8); m.add(tube([(x,y,z),(x+.05,y+h,z)],.02,5),None,(90,120,60)); cc=[(250,206,90),(238,120,96),(246,232,210)][i%3]
        for k in range(6): a=k*1.047; m.add(sph(.07,8,.4),T(x+.05+math.cos(a)*.10,y+h,z+math.sin(a)*.10),cc)
        m.add(sph(.05,8),T(x+.05,y+h+.02,z),(150,86,50))
    # village far below, tiny houses
    for i in range(46):
        x,z=r.uniform(-22,22),r.uniform(-40,-24); m.add(box(1.4,1.3,1.4,.05,1),T(x,-3.8,z),[(222,150,130),(150,130,170),(236,196,150)][i%3]); m.add(lathe([(1.15,0),(0,1.0)],4,10),T(x,-3.15,z)@R('y',45),(150,76,86)); m.add(box(.25,.3,.05,.01,1),T(x,-3.8,z+.72),(255,226,130))
    for i in range(60): c0=(r.uniform(-24,24),-3.4+r.uniform(0,.8),r.uniform(-42,-14)); e,c=foliage(r,c0,r.uniform(.8,1.7),[(96,74,120),(150,96,130),(200,120,110),(240,170,110)],90,.24); dE.append(e);dC.append(c)
    sc.add(m,ST(.8,4)); sc.dabs(np.concatenate(dE),np.concatenate(dC),dict(rough=.65,spec=.2)); return sc,float(hf(.4,.4))
@memo
def sunsky(z=-60,n=16000):
    r=np.random.default_rng(5); x=r.uniform(-50,50,n);y=r.uniform(-16,62,n); fl=np.sin(x*.07+1.6*np.sin(y*.10)+y*.16)+.5*np.sin(x*.19-y*.12); h=np.clip((y+10)/62,0,1); a=np.array([(250,206,96),(240,164,72),(226,122,78),(196,98,92),(96,150,150),(60,120,136)],float); k=np.clip(h*4.2+fl*.9+r.normal(0,.45,n),0,4.99); c=a[k.astype(int)]
    th=.25*np.cos(x*.07+1.6*np.sin(y*.10)); s=r.uniform(.28,.80,n); e=np.zeros((n,12)); e[:,0]=x;e[:,1]=y;e[:,2]=z+r.uniform(0,1,n); cc,q=np.cos(th),np.sin(th); e[:,3]=cc*s*1.9;e[:,4]=q*s*1.9;e[:,6]=-q*s*.62;e[:,7]=cc*s*.62;e[:,11]=.05
    # sun disc
    d=np.hypot(x+13,y-3); m=d<7; c[m]=np.array([(255,240,170),(255,226,130),(255,248,206)])[r.integers(0,3,m.sum())]; g=(d>=7)&(d<12)&(r.random(n)<.6*(1-(d-7)/5)); c[g]=(255,214,110); return e,c
def dottf(t):
    (b,y0)=hill(); sc=Scene(); sc.it=list(b.it); sc.db=list(b.db); u=(t-39.45)/2.65; k=soft(u); e,c=sunsky(); e=e.copy(); e[:,0]+=.25*np.sin(t*.8+e[:,1]*.2); sc.dabs(e,c,dict(rough=.9,spec=.05,nosh=1,emis=.55)); q=np.clip((t-39.4)/.5,0,1); h=y0+3.75
    add_card(sc,'dottler',T(.3,h-.25-6*(1-eo(q)),.3)@R('y',-6+7*k)@R('x',-6)@S(.82),mt=dict(emis=.18))
    ex=keys(u,[(0,(7.5,-1.2,19)),(.45,(2.8,3.4,20.5)),(1,(-.8,6.0,14.5))]); g=keys(u,[(0,(.2,1.8,0)),(.45,(.3,4.0,0)),(1,(.2,6.0,-.6))])
    return R_(sc,ex,g,42,{**SUN,**dict(kc=(1.9,1.35,.85),key=(-.55,.42,.40),center=(0,2,0),rad=13,bias=.03,aor=.6,bg0=(.86,.46,.16),bg1=(.30,.45,.45),fog=(.90,.52,.28),fogd=.010,fog0=20,expo=.70)},aper=22,maxr=20,foc=float(np.linalg.norm(np.subtract(ex,(.3,h,.3)))),dust=dustcloud(50,(0,5,4),(8,8,7),7,col=(1,.8,.45),r=.022,t=t))
shot('24dottler',39.45,42.1)(dottf)
# ---------- sky made of dabs: orange -> red -> blue rain into place
@memo
def skyset():
    P=paint('dottler'); r=np.random.default_rng(2); a=art('dottler'); X0,Y0,X1,Y1=36,150,420,560; E=[];C=[];G=[]
    n=5200; x=r.uniform(X0,X1,n);y=r.uniform(Y0,Y1,n); c=cv2.medianBlur(a,3)[y.astype(int),x.astype(int)].astype(float); hsv=cv2.cvtColor(c[None].astype(np.uint8),cv2.COLOR_RGB2HSV)[0]; g=np.full(n,-1); g[(hsv[:,0]>=12)&(hsv[:,0]<32)]=0; g[(hsv[:,0]<12)|(hsv[:,0]>170)]=1; g[(hsv[:,0]>70)&(hsv[:,0]<130)]=2
    e=np.zeros((n,12)); px=CW/733; e[:,0]=(x-366.5)*px;e[:,1]=(512-y)*CH/1024; e[:,2]=.03; th=r.normal(.15,.35,n); s=r.uniform(1.3,2.9,n)*px; cc,q=np.cos(th),np.sin(th); e[:,3]=cc*s*1.6;e[:,4]=q*s*1.6;e[:,6]=-q*s*.75;e[:,7]=cc*s*.75;e[:,11]=.10*s; return e,c,g,r.random(n)
@memo
def skybase():
    sc=Scene(); add_card(sc,'dottler'); sc.add(reliefmesh('dottler',zdot(),(28,140,705,962),2.),dict(tex=painttex('dottler'),**PAINT)); return sc
@memo
def zdot():
    # hill in front of the sky
    P=[(420,60),(470,130),(520,60),(640,40),(660,140),(640,300),(705,420),(705,962),(28,962),(28,880),(160,800),(200,640),(270,480),(330,420),(350,330),(340,190),(395,180)]; m=poly(P); return cv2.GaussianBlur(blobs(m,60,24),(0,0),3)
def skyf(t):
    sc=Scene(); sc.it=list(skybase().it); e,c,g,u=skyset(); T_=[42.35,42.95,43.35]; E=[];C=[]
    for i in range(3):
        k=g==i; q=np.clip((t-T_[i]+.10-u[k]*.28)/.34,0,1)[:,None]; f=e[k].copy(); w=(1-ez(q)); f[:,2:3]+=w*3.2*(.6+u[k][:,None]); f[:,0:1]+=w*1.1*np.sin(u[k]*40)[:,None]; f[:,1:2]+=w*(.9); ang=(w[:,0]*(u[k]*9-3)); cs,sn=np.cos(ang),np.sin(ang)
        for j in(3,6,9): y=f[:,j+1].copy(); f[:,j+1]=cs*y-sn*f[:,j+2]; f[:,j+2]=sn*y+cs*f[:,j+2]
        s=q[:,0]>0; E.append(f[s]); cc=c[k][s]; cc=np.clip(cc*np.array([(1.08,1.0,.9),(1.12,.9,.9),(.85,1.02,1.15)][i]),0,255); C.append(cc)
    sc.dabs(np.concatenate(E),np.concatenate(C),dict(rough=.6,spec=.3)); 
    return macshot(sc,t,42.1,44.0,(300,350,5.4,-26,-24),(275,300,4.2,12,-8),n='dottler',e=soft,ap=26,lk=dict(key=(-.7,.45,.5),kc=(2.1,1.7,1.3)))
shot('25sky',42.1,44.0)(skyf)
# ---------- Salvatore: cabinet of tiny things
@memo
def cabinet():
    r=np.random.default_rng(21); sc=Scene(); m=Mesh(); g=Mesh(); W1=(128,84,52); q=Mesh(); q.add(box(30,34,.6,.05,1),T(0,2,-4.2),(255,255,255)); sc.add(q,dict(tint=(.30,.50,.62),rough=.85)); 
    for x in np.arange(-15,15,1.2): 
        for y in np.arange(-14,19,1.6): m.add(sph(.07,8,.5),T(x+.6*((y//1.6)%2),y,-3.88),(236,214,170))
    ys=[-11.4,-5.4,5.2,11.4]
    for y in ys: m.add(box(18,.55,6.6,.12,2),T(0,y,-.9),W1); m.add(box(18.2,.2,.25,.06,2),T(0,y+.1,2.5),(168,114,70))
    for x in(-8.9,8.9): m.add(box(.6,36,6.6,.12,2),T(x,2,-.9),W1)
    # scalloped cloth on the shelves
    for y in(-5.1,5.5):
        for x in np.arange(-8.4,8.5,.7): m.add(sph(.42,16,1.),T(x,y-.32,2.42)@S(1,1,.35),(156,64,66) if int(x*10)%2 else (176,82,76)); m.add(sph(.08,8),T(x,y-.82,2.5),(236,190,90))
        m.add(box(17.4,.12,1.2,.03,1),T(0,y+.10,1.9),(166,72,70))
    def globe(x,y,z,s,c): 
        M=T(x,y,z)@S(s); m.add(cyl(.8,.45,.12,30),M,c); m.add(torus(.78,.06,30,8),M@T(0,.42,0),brass); g.add(sph(.86,34),M@T(0,1.15,0),(236,246,250)); m.add(sph(.62,20,.3),M@T(0,.5,0),(246,248,250)); m.add(lathe([(.30,.0),(.0,.85)],14,10),M@T(-.12,.6,0),(64,120,84)); m.add(lathe([(.2,.0),(.0,.5)],14,10),M@T(.3,.55,.2),(84,150,96)); m.add(box(.3,.28,.3,.02,1),M@T(.2,.68,-.25),(214,96,72))
        for i in range(26): a,b_=r.uniform(0,6.28),r.uniform(0,.7); m.add(sph(.022,6),M@T(math.cos(a)*b_,.6+r.uniform(.1,1.2),math.sin(a)*b_*.7),(255,255,255))
    def cam(x,y,z,s,a): 
        M=T(x,y,z)@R('y',a)@S(s); m.add(box(2.6,1.5,.9,.16,3),M@T(0,.8,0),(52,50,56)); m.add(box(2.62,.42,.92,.10,2),M@T(0,1.45,0),(206,208,212)); m.add(box(.9,.42,.7,.10,2),M@T(0,1.78,0),(206,208,212)); m.add(cyl(.62,.55,.06,36),M@T(0,.82,.42)@R('x',90),(190,192,198)); m.add(cyl(.5,.3,.05,36),M@T(0,.82,.95)@R('x',90),(40,40,46)); m.add(torus(.5,.05,36,8),M@T(0,.82,1.25)@R('x',90),(220,220,224)); g.add(sph(.40,26,.35),M@T(0,.82,1.22)@R('x',90),(120,130,190)); m.add(cyl(.18,.16,.03,18),M@T(.85,1.66,0),(206,208,212)); m.add(cyl(.22,.2,.03,18),M@T(-.85,1.66,0),(60,60,66))
        for i in range(24): m.add(box(.045,.3,.05,.005,1),M@T(0,.82,.42)@R('z',i*15)@T(0,.60,.32)@S(1,.3,1),(120,120,128))
    def bear(x,y,z,s,a,c=(196,122,66)):
        M=T(x,y,z)@R('y',a)@S(s); f=lambda P,rr,sy,cc: m.add(sph(rr,12,sy),M@T(*P),cc); f((0,.75,0),.72,1.0,c); f((0,1.85,.05),.62,.92,c); f((0,1.70,.55),.27,.8,(236,196,146)); f((0,1.80,.80),.09,.8,(50,34,34)); f((0,.7,.38),.46,1.0,(236,196,146))
        for sx in(-1,1): f((sx*.45,2.38,0),.23,1,c); f((sx*.45,2.38,.12),.13,1,(236,196,146)); f((sx*.24,1.98,.53),.07,1,(40,28,30)); f((sx*.72,.95,.25),.24,1.5,c); f((sx*.42,.18,.55),.30,.8,c)
        m.add(torus(.42,.08,24,8),M@T(0,1.32,.08),(70,130,150)); f((0,1.28,.52),.12,.7,(240,190,80))
    def plate(x,y,z,s):
        M=T(x,y+1.55*s,z)@R('x',-14)@S(s); m.add(lathe([(0,-.02),(.9,-.02),(1.5,.18),(1.55,.24),(.92,.08),(0,.08)],48,40),M@R('x',90),(244,246,248)); 
        for i in range(16): a=i*22.5; m.add(sph(.13,10,.3),M@R('z',a)@T(0,1.22,.22)@R('x',90),(44,72,150)); m.add(box(.05,.36,.03,.01,1),M@R('z',a+11)@T(0,.72,.10),(60,96,176)); m.add(sph(.08,8,.3),M@R('z',a)@T(0,.52,.11)@R('x',90),(44,72,150))
        m.add(sph(.24,16,.3),M@T(0,0,.1)@R('x',90),(44,72,150))
    plate(-6.6,5.5,-.6,1.); bear(-3.3,5.5,.4,1.15,16); globe(-.6,5.5,.9,.95,(214,90,70)); globe(6.9,5.5,.6,1.15,(70,120,150)); cam(3.4,5.5,.6,1.,-14)
    # row under: books, jars, radio, matryoshka
    x=-8.3
    for i in range(6): h=r.uniform(3.4,4.8);w=r.uniform(.5,.95); m.merge(book(3.6,h,w,[(214,92,70),(236,186,80),(60,120,130),(110,76,136),(96,140,84),(230,214,186)][i]),T(x+w/2,-11.1+h/2,-.6)@R('y',90)); x+=w+.05
    for i,s in enumerate((1.25,1.0,.78,.58)):
        M=T(-2.4+[0,1.9,3.4,4.6][i],-11.1,.6)@S(s); c=[(214,72,62),(236,176,64),(64,140,140),(150,96,160)][i]; m.add(lathe([(0,0),(.62,0),(.80,.5),(.78,1.1),(.52,1.65),(.56,2.1),(.42,2.55),(0,2.72)],30,60),M,c); m.add(sph(.36,18,1),M@T(0,2.06,.26)@S(1,1,.7),(250,220,186)); m.add(sph(.045,8),M@T(-.12,2.1,.52),(40,30,40)); m.add(sph(.045,8),M@T(.12,2.1,.52),(40,30,40)); m.add(sph(.06,8,.5),M@T(0,1.94,.54),(214,72,72)); 
        for k in range(6): a=k*60; m.add(sph(.10,8,.4),M@T(.2*math.cos(math.radians(a)),.95+.2*math.sin(math.radians(a)),.76)@R('x',90),(250,236,200))
    globe(4.9,-11.1,1.0,1.0,(96,72,130)); bear(7.2,-11.1,.2,1.1,-18,(150,110,84)); m2=Mesh()
    mug(m,T(-7.4,-5.1,1.0)@S(.62),'#e8b53a'); cam(7.0,-5.1,1.0,.82,-22); plant(m,T(-7.6,-5.1,-1.6)@S(.8),12,3.6,.55,seed=4); jar(sc,T(7.2,-5.1,-1.4)@S(1.1),2.8,1.,[(214,82,60),(240,188,70),(66,140,150)],4)
    # string of keychains + lights from top
    for i,x in enumerate(np.arange(-7.6,7.7,1.38)):
        l=.9+.35*(i%3); m.add(tube([(x,11.1,2.0),(x+.02,11.1-l,2.0)],.025,6),None,brass); M=T(x,11.1-l-.45,2.0)@R('y',r.uniform(-30,30)); c=[(214,84,70),(240,190,80),(70,140,150),(150,100,170)][i%4]
        k=i%4
        if k==0: m.add(prism([(.45*math.cos(a)*(1 if j%2 else .48),.45*math.sin(a)*(1 if j%2 else .48)) for j,a in enumerate(np.radians(np.arange(18,378,36)))],.14),M,c)
        elif k==1: m.add(torus(.32,.10,26,10),M@R('x',90),c); m.add(sph(.16,12,.6),M,(250,240,214))
        elif k==2: m.add(box(.62,.72,.18,.08,2),M,c); m.add(box(.4,.3,.2,.04,1),M@T(0,.08,0),(250,240,214))
        else: m.add(lathe([(0,-.42),(.34,-.30),(.36,-.22),(.22,.25),(.08,.36),(0,.38)],20,40),M,brass)
    sc.add(m,ST(.65,6,rough=.55,spec=.3)); sc.glass(g,dict(ior=.05,spec=1.))
    fr=Mesh(); 
    for sx,w,h in((0,7.6,.5),(1,.5,10.1)): 
        for s in(-1,1): fr.add(box(w,h,.7,.14,2),T(s*3.55 if sx else 0,.05+(0 if sx else s*4.85),.6),(222,176,90))
    for s in(-1,1):
        for i in range(11): fr.add(sph(.13,10),T(s*3.55,-4.4+i*.9,1.0),(246,214,140))
        for i in range(7): fr.add(sph(.13,10),T(-2.7+i*.9,.05+s*4.85,1.0),(246,214,140))
    sc.add(fr,dict(rough=.3,spec=.8,metal=.4)); add_card(sc,'salv',T(0,.05,.45)); L2=Mesh()
    for x in np.arange(-8,8.1,1.0): L2.add(sph(.13,10),T(x,16.8-.35*math.sin((x+8)/16*math.pi*4)**2,2.6),(255,214,130))
    sc.add(L2,dict(emis=2.)); return sc
def cabf(t):
    u=(t-44.0)/2.6; k=soft(u); e=keys(u,[(0,(-6.2,7.6,10.5)),(.42,(-.6,5.2,19)),(1,(1.4,-1.0,15.5))]); g=keys(u,[(0,(-3.4,7.0,0)),(.42,(0,2.4,0)),(1,(.1,.1,0))])
    return R_(cabinet(),e,g,42,{**DAY,**dict(key=(-.45,.60,.66),center=(0,1,0),rad=17,bias=.03,aor=.7,sky=(.56,.60,.72),gnd=(.36,.26,.20),pts=[(0,12,7,1.6,1.05,.5,7),(-7,-8,5,1.0,.6,.35,5)],bg0=(.05,.10,.13),bg1=(.1,.2,.25))},aper=24,maxr=24,foc=float(np.linalg.norm(np.subtract(e,g)))-1.2,dust=dustcloud(36,(0,4,6),(8,9,5),8,r=.02,t=t))
shot('26salv',44.0,46.6)(cabf)
@memo
def zsal():
    z=np.zeros((1024,733),np.float32); f=lambda n:art('salv')
    q=lambda X,Y:((X/.954/1200*0+ (X)/ .954 -900)/897*693+20,(Y/.954)/997*770+130)
    def el(cx,cy,rx,ry,h): 
        m=np.zeros_like(z); cv2.ellipse(m,(int(cx),int(cy)),(int(rx),int(ry)),0,0,360,1,-1); np.maximum(z,blobs(m>0,min(rx,ry),h),out=z)
    P=lambda X,Y:((X/.954-900)/897*693+20,Y/.954/997*770+130)
    for X,Y,rx,ry,h in((948,285,54,62,14),(1098,320,42,52,26),(1195,350,30,32,22),(1260,350,30,32,22),(1310,310,32,40,20),(1070,495,44,36,22),(1165,490,42,30,16),(1250,475,28,30,20),(1425,165,26,34,16),(1600,290,60,150,18),(1355,870,40,46,20),(1530,860,80,44,14),(1625,890,40,34,18),(1025,290,12,48,14)): x,y=P(X,Y); el(x,y,rx,ry,h)
    m=np.zeros_like(z); x0,y0=P(860,370);x1,y1=P(1370,430); m[int(y0):int(y1),int(x0):int(x1)]=1; z=np.maximum(z,m*8); return cv2.GaussianBlur(z,(0,0),2.2)
salS=macro('salv',zsal,(24,132,710,900),2.2)
def salm(t):
    pts=[(46.6,(115,345,3.6,-24,8)),(47.35,(235,385,3.0,16,-6)),(47.75,(250,395,2.9,12,-4)),(48.35,(210,515,2.7,-14,-10)),(48.65,(220,518,2.6,-10,-8)),(49.3,(572,290,3.4,14,-4))]
    v=keys(t,pts); return macshot(salS(),t,0,1,v,(0,)*5,n='salv',e=lambda x:0,ap=30)
shot('27things',46.6,49.35)(salm)
# ---------- Pikachu in a drawn jungle
@memo
def jungle():
    r=np.random.default_rng(14); sc=Scene(); m=Mesh(); m.add(plane(60,50,80,70,lambda x,z:.35*np.sin(x*.4)*np.cos(z*.5)+.12*np.sin(x*1.6+z)-4.9),None,(186,166,140)); 
    for i in range(70): x,z=r.uniform(-13,13),r.uniform(-9,9); rock(m,T(x,-4.75,z),r.uniform(.12,.75),[(132,112,140),(100,84,112),(160,142,156)][i%3],i+50)
    # vines
    def vine(p,w,c): 
        t=np.linspace(0,1,50); p=np.array(p,float); q=np.stack([np.interp(t,np.linspace(0,1,len(p)),p[:,k]) for k in range(3)],1); q=cv2.GaussianBlur(q.astype(np.float32),(1,11),2.6,borderType=cv2.BORDER_REPLICATE); m.add(tube(q,w,14),None,c)
        for i in range(3,48,4): m.add(sph(w*.42,10,.5),T(*(q[i]+r.normal(0,1,3)*w*.7)),(150,196,96))
    vine([(-6,-5,3),(-4.2,-3,3.4),(-3.5,1,2.4),(-4.9,6,0),(-3.6,11,-2)],.42,(40,112,74)); vine([(6,-5,2),(4.0,-3.6,3.2),(3.6,0,2.6),(5.0,4,1),(3.8,10,-1)],.48,(36,100,70)); vine([(-9,-4.5,5.2),(-3,-4.2,4.8),(1.5,-4.5,5.0),(6,-4.0,5.4),(10,-4.8,5)],.36,(48,126,80)); vine([(-8,9,-3),(-2,6.8,-3),(3,7.6,-3.6),(9,6.4,-3)],.32,(40,104,74))
    BL=[(44,104,126),(60,132,150),(84,160,168),(36,84,110)]; GR=[(70,150,60),(120,186,72),(50,116,64),(168,206,84)]
    for i in range(20):
        sx=-1 if i%2 else 1; M=T(sx*r.uniform(2.9,6.2),r.uniform(4.6,9.6),r.uniform(-4,4.6))@R('y',r.uniform(-50,50))@R('z',sx*r.uniform(105,165)); L_=r.uniform(4,7); c=(BL if i%3 else GR)[r.integers(4)]; m.add(leaf(L_,L_*.26,.9,ser=.35 if i%3 else 0,nv=26,seed=i),M,c); m.add(tube([(0,0,.02),(0,L_*.5,L_*.12),(0,L_*.86,L_*.4)],[.10,.07,.02],7),M,np.array(c)*1.35)
    for i in range(34):
        x=r.uniform(-7,7); z=r.uniform(-7,4.5)
        if abs(x)<2.6 and z>-1.0: x+=2.9*np.sign(x+.01)
        for k in range(6): m.add(leaf(r.uniform(1.6,3.2),.42,1.1,ser=.3,nv=16,seed=k),T(x,-4.9,z)@R('y',k*60+r.uniform(0,40))@R('x',r.uniform(12,50)),(BL if i%4==0 else GR)[r.integers(4)])
    for i in range(16): x=r.uniform(-14,14); m.add(tube([(x,-5,-8-i%5),(x+r.uniform(-1,1),6,-8-i%5),(x+r.uniform(-2,2),15,-8-i%5)],r.uniform(.4,.9),14),None,(66,70,80)); 
    for i in range(18): x,z=r.uniform(-7,7),r.uniform(1.8,6.5); m.add(tube([(x,-4.8,z),(x,-4.3,z)],.07,8),None,(244,226,200)); m.add(sph(.24,16,.6),T(x,-4.3,z),[(214,72,62),(240,176,64)][i%2])
    sc.add(m,ST(.85,3.6,two=1)); add_card(sc,'pika',T(0,-1.2,0)@R('x',-7)@S(.80)); return sc
def star(m,M,s,seed):
    r=np.random.default_rng(seed); n=9; p=[]
    for i in range(2*n): a=i*math.pi/n+r.uniform(-.08,.08); q=s*(r.uniform(.7,1.2) if i%2==0 else .34); p.append((q*math.cos(a),q*math.sin(a)))
    m.add(prism(p,s*.10),M,(214,250,255))
def junglef(t):
    b=jungle(); sc=Scene(); sc.it=list(b.it); u=(t-49.35)/2.35; k=soft(u); m=Mesh()
    fr=int(t*12)
    for i in range(14):
        r=np.random.default_rng(i*31+fr//2); 
        if r.random()<.72: a=r.uniform(0,6.28); q=r.uniform(3.6,5.6); star(m,T(math.cos(a)*q*.72,.4+math.sin(a)*q*.80,.9+r.uniform(-.3,1.2))@R('z',r.uniform(0,90)),r.uniform(.16,.55),i+fr)
    sc.add(m,dict(emis=1.3,rough=.5,nosh=1)); e=keys(u,[(0,(-6.0,3.8,17)),(.45,(-1.6,.8,20.5)),(1,(1.6,1.0,17.2))]); g=keys(u,[(0,(-.6,2.0,0)),(.45,(0,.3,0)),(1,(0,.2,0))])
    return R_(sc,e,g,42,{**DAY,**dict(key=(-.4,.8,.5),kc=(1.9,1.85,1.4),sky=(.42,.60,.58),gnd=(.24,.26,.18),center=(0,1,0),rad=12,bias=.03,aor=.7,gobo=.72,gobos=.42,time=t,bg0=(.02,.07,.07),bg1=(.16,.40,.30),fog=(.12,.30,.26),fogd=.03,fog0=15,rc=(.6,1.1,.9),expo=.74,pts=[(-3,1.8,2.6,.8,1.5,1.7,2.4),(3,1.8,2.6,.8,1.5,1.7,2.4)])},aper=24,maxr=26,foc=float(np.linalg.norm(np.subtract(e,g))),dust=dustcloud(60,(0,2,4),(7,7,6),4,col=(.9,1,.6),r=.025,t=t))
shot('28jungle',49.35,51.75)(junglef)
@memo
def zpik():
    m=mask('pika'); return cv2.GaussianBlur(blobs(m,60,26),(0,0),2.5)
pikM=macro('pika',zpik,(46,94,688,484),2.)
shot('29pikaface',51.75,53.3)(lambda t:macshot(pikM(),t,51.75,53.3,(455,250,3.4,30,14),(345,290,2.9,-10,-2),n='pika',e=soft))
# ---------- Pincurchin reef
def coral(m,M,seed,c,depth=4,l=1.5,w=.26):
    r=np.random.default_rng(seed)
    def g(p,d,l,w,k):
        q=p+d*l; m.add(tube([p,p+d*l*.5+r.normal(0,.06,3),q],[w,w*.86,w*.74],9),M,np.array(c)*(1+.07*(depth-k)))
        if k==0: m.add(sph(w*.95,10),M@T(*q),np.array(c)*1.35+20); return
        for _ in range(r.integers(2,4)): n=norm(d+r.normal(0,.55,3)*[1,.5,1]+[0,.12,0]); g(q,n,l*.76,w*.74,k-1)
    g(np.zeros(3),np.array([0,1.,0]),l,w,depth)
@memo
def reef():
    r=np.random.default_rng(17); sc=Scene(); m=Mesh(); m.add(plane(60,50,90,70,lambda x,z:.4*np.sin(x*.45+1)*np.cos(z*.4)+.10*np.sin(x*2.2+z*.8)-5.1),None,(176,140,104))
    for i,(x,z,s,c) in enumerate(((-3.5,1.7,.92,(224,92,84)),(3.7,.9,1.0,(236,150,72)),(-4.9,-2.5,1.5,(150,96,170)),(5.0,-3.0,1.5,(222,110,140)),(-2.3,4.0,.52,(240,190,90)),(2.4,4.2,.55,(90,170,160)),(-.6,-5,1.7,(200,80,96)),(5.6,3.2,.9,(150,110,180)),(-5.6,3.6,.9,(80,160,160)))): coral(m,T(x,-5.1,z)@S(s)@R('y',i*50),i,c)
    for i in range(12): # brain coral
        x,z=r.uniform(-6,6),r.uniform(-4,5.0); 
        if abs(x)<2.4: x+=2.6*np.sign(x+.01)
        s=r.uniform(.5,1.2); m.add(sph(s,28,.75),T(x,-5.0,z),[(226,130,110),(120,160,150),(220,180,110)][i%3]); 
        for k in range(26): a=r.uniform(0,6.28);b=r.uniform(.1,1.4); p=np.array([math.cos(a)*math.sin(b),math.cos(b)*.75,math.sin(a)*math.sin(b)])*s; m.add(torus(s*.13,s*.035,12,6),T(x+p[0],-5+p[1],z+p[2])@al_(p),(250,220,180))
    for i in range(12): # tube sponges & anemones
        x=r.choice([-1,1])*r.uniform(2.5,5.6); z=r.uniform(-3,5); 
        if i%2:
            for k in range(5): h=r.uniform(.8,2.4); m.add(lathe([(0,0),(.22,0),(.30,h),(.22,h+.06),(.18,h-.1),(0,h-.2)],16,40),T(x+r.uniform(-.6,.6),-5.1,z+r.uniform(-.5,.5)),(236,196,84))
        else:
            for k in range(26): a=k*2.4;q=.09*k**.5; d=np.array([math.cos(a)*q*1.6,1,math.sin(a)*q*1.6]); p=np.array([x+math.cos(a)*q,-5,z+math.sin(a)*q]); m.add(tube([p,p+d*.5,p+d*.9+[math.cos(a)*.15,0,math.sin(a)*.15]],[.07,.06,.05],7),None,(240,150,170)); m.add(sph(.09,8),T(*(p+d*.9+[math.cos(a)*.15,0,math.sin(a)*.15])),(255,226,196))
    for i in range(60): rock(m,T(r.uniform(-10,10),-5.05,r.uniform(-5,7)),r.uniform(.08,.4),[(150,130,150),(200,160,130),(110,120,140)][i%3],i+90)
    # starfish + shells
    for x,z,c in((-2.2,5.0,(236,110,70)),(2.6,5.6,(240,180,80))):
        for k in range(5): a=k*72; m.add(tube([(0,.1,0),(.32,.09,0),(.66,.03,0)],[.17,.13,.04],8),T(x,-5.0,z)@R('y',a),c); [m.add(sph(.03,6),T(x,-5,z)@R('y',a)@T(.12+q*.13,.23-.03*q,0),(255,236,200)) for q in range(4)]
    for i in range(18): # stalactites top
        x=r.uniform(-11,11);h=r.uniform(2,5.5); m.add(lathe([(0,-h),(.10,-h),(.4,-h*.5),(.9,0)],14,60),T(x,11.5,r.uniform(-6,2)),(60,96,78))
    sc.add(m,ST(.85,3.8)); add_card(sc,'pin',T(0,-1.1,-.6)@R('x',-8)@S(.80)); return sc
def reeff(t):
    b=reef(); sc=Scene(); sc.it=list(b.it); u=(t-53.3)/2.6; k=soft(u); m=Mesh();r=np.random.default_rng(2); g=Mesh()
    for i in range(12): # kelp
        x=r.choice([-1,1])*r.uniform(3.0,6.4); z=r.uniform(-5,2.4); n=18; p=[(x+.22*j*.35*math.sin(t*1.5+j*.38+i),-5.2+j*.62,z+.1*j*math.cos(t+i)*.3) for j in range(n)]; m.add(tube(p,np.linspace(.10,.03,n),7),None,(60,120,84)); [m.add(leaf(.95,.17,.5,nv=8,nu=2),T(*p[j])@R('y',(j%2)*180+i*30)@R('z',-62),(84,156,96) if j%2 else (110,176,96)) for j in range(1,n-1)]
    for i in range(11): # little fish
        ph=t*1.1+i*1.7; x=((i*3.1+t*(1.6+.3*(i%3)))%22)-11; y=1.6+3.2*math.sin(i*2.3)+.2*math.sin(ph*2); z=-2.4+4.4*math.sin(i*1.3); c=[(246,196,70),(236,110,80),(90,180,190)][i%3]; M=T(x,y,z)@R('y',12*math.sin(ph*4)); m.add(sph(.30,16,.62),M@S(1.5,1,.45),c); m.add(prism([(-.42,0),(-.85,.28),(-.72,0),(-.85,-.28)],.05),M@R('y',18*math.sin(t*14+i)),np.array(c)*.8); m.add(sph(.045,8),M@T(.28,.05,.12),(24,24,34)); m.add(box(.07,.34,.30,.02,1),M@T(.05,0,0),(250,246,230)); m.add(prism([(-.15,.15),(.12,.16),(-.12,.36)],.03),M,np.array(c)*.8)
    sc.add(m,ST(.6,6,two=1))
    for i in range(46): x=r.uniform(-7,7);z=r.uniform(-3,7);q=r.uniform(.05,.26); y=(r.uniform(0,16)+t*(1.2+2*q*3))%16-5.5; g.add(sph(q,18),T(x+.15*math.sin(t*3+i),y,z),(226,248,250))
    sc.glass(g,dict(ior=.05,spec=1.)); e=keys(u,[(0,(-7.0,-3.0,13.5)),(.45,(-2.6,-.8,20)),(1,(.6,1.0,17.6))]); g_=keys(u,[(0,(-1.0,-1.8,0)),(.45,(0,-.2,0)),(1,(0,-.2,0))])
    return R_(sc,e,g_,42,dict(key=(-.25,.9,.35),kc=(1.2,1.6,1.62),sky=(.36,.66,.74),gnd=(.26,.26,.24),rim=(.3,.5,-.9),rc=(.5,1.2,1.3),fog=(.05,.30,.38),fogd=.045,fog0=21,bg0=(.01,.09,.15),bg1=(.18,.60,.66),center=(0,0,0),rad=12,bias=.03,aor=.6,caust=1.1,gobos=.55,time=t*1.2,expo=.78),aper=24,maxr=26,foc=float(np.linalg.norm(np.subtract(e,g_))),dust=dustcloud(70,(0,1,4),(7,7,6),6,col=(.7,1,1),r=.02,t=t,k=.6))
shot('30reef',53.3,55.9)(reeff)
@memo
def zpin():
    z=np.zeros((1024,733),np.float32); P=lambda X,Y:((X/.954-1800)/897*673+30,Y/.954/1197*900+60)
    for X,Y,q,h in((2075,325,118,34),(1945,545,88,32),(2185,580,88,32),(2350,985,96,30),(1960,890,86,26),(1790,110,96,26)):
        x,y=P(X,Y); m=np.zeros_like(z); cv2.circle(m,(int(x),int(y)),int(q*.80),1,-1); np.maximum(z,blobs(m>0,q*.8,h*.5),out=z)
    return cv2.GaussianBlur(z,(0,0),2.4)
pinM=macro('pin',zpin,(28,62,705,960),2.4)
shot('31urchin',55.9,57.4)(lambda t:macshot(pinM(),t,55.9,57.4,(240,420,6.0,-26,-6),(290,345,4.6,10,6),n='pin',e=soft,lk=dict(kc=(1.7,1.9,1.9),sky=(.42,.62,.70),rc=(.4,1.,1.1),caust=.8,gobos=1.6,time=t*1.2)))
# ---------- binder flick: cards whip past
NINE=['luna','sol','xatu','feebas','varoom','bram','sandy','slow','applin','drampa','stun','shed','ninjask','wug','dottler','salv','pin','pika']
@memo
def pocketpage(k):
    m=Mesh(); m.add(box(21.5,28.8,.06,.02,1),None,(38,40,48)); return m
def binderf(t):
    sc=Scene(); d=Mesh(); d.add(plane(80,80,2,2),T(0,-.6,0),(255,255,255)); sc.add(d,dict(tex=WOOD('wood2'),rough=.4,spec=.5,uvs=1.6,bump=.05,bs=3)); m=Mesh(); m.add(box(23.6,.5,31,.3,3),T(12,-.2,0),(150,58,52)); m.add(box(23.6,.5,31,.3,3),T(-12,-.2,0),(150,58,52)); 
    for z in(-9,0,9): m.add(torus(1.3,.14,36,10),T(0,.6,z)@R('x',90),steel)
    for x,z,a in((-22,6,20),(23,-9,-30)): m.merge(pencil('#e8b53a'),T(x,-.2,z)@R('y',a))
    sc.add(m,dict(rough=.4,spec=.6,bump=.03,bs=9))
    # faces in the order they are seen; the page that stays open at the end is all new cards
    FR=[['luna','xatu','feebas','sandy','applin','drampa','ninjask','dottler','pin'],['sol','varoom','bram','slow','salv','stun','shed','wug','pika'],['feebas','luna','pin','drampa','machoke','xatu','dottler','applin','sandy'],['wug','stun','shed','pika','sol','slow','varoom','bram','salv']]
    LAST=['toed','para','dart','noct','scra','crus','exeg','sshr','dweb']
    BK=[['pika','salv','varoom','stun','machoke','wug','bram','slow','sol'],['xatu','dottler','luna','applin','ninjask','sandy','pin','drampa','feebas'],['shed','sol','stun','wug','pika','varoom','salv','bram','slow'],['luna','applin','xatu','dottler','sandy','drampa','feebas','pin','machoke']]
    LEFT0=['stun','bram','slow','shed','wug','varoom','pika','sol','salv']
    def page(ang,front,back,lift):
        M=T(0,lift,0)@R('z',ang)@T(11.6,0,0); sc.add(pocketpage(0),dict(rough=.3,spec=.6),M@R('x',-90))
        for i in range(9):
            for side,L_ in((1,front),(-1,back)):
                if L_ is None: continue
                j=i if side>0 else (i//3)*3+2-i%3
                add_card(sc,L_[j],M@T((i%3-1)*6.95,.09*side,(i//3-1)*9.35)@R('x',-90*side)@(np.eye(4) if side>0 else R('z',180)))
    u=t-57.4; q=[float(np.clip((u-.12-.52*j)/.62,0,1)) for j in range(4)]; GAP=.24; rl=lambda j:.12+GAP*(4-j); ll=lambda j:.12+GAP*(j+1)
    page(0,LAST,None,.12); page(180,None,LEFT0,.12)
    pend=[j for j in range(4) if q[j]<=0]; land=[j for j in range(4) if q[j]>=1]
    for j in pend[:2]: page(0,FR[j],None,rl(j))
    for j in land[-2:]: page(180,None,BK[j],ll(j))
    for j in range(4):
        if 0<q[j]<1: w=float(ez(q[j])); page(180*w,FR[j],BK[j],rl(j)*(1-w)+ll(j)*w+.35*math.sin(math.pi*w))
    e=keys(u,[(0,(-4,24,30)),(1.3,(3,27,24)),(2.7,(7.5,15,14))]); g=keys(u,[(0,(1,0,2)),(1.3,(2,0,1)),(2.7,(9,0,1))])
    return R_(sc,e,g,42,{**DAY,**dict(center=(0,4,0),rad=26,bias=.05,gobo=.4,gobos=.12,time=t,expo=.68)},aper=20,maxr=20,dust=None)
shot('31bbinder',57.4,60.08)(binderf)
# ---------- shop vitrine
def jp(k): return tex('jp_'+k,lambda:np.array(Image.open(ASSETS+f'{k}.jpg').convert('RGB').resize((733,1024) if 0 else Image.open(ASSETS+f'{k}.jpg').size)))
@memo
def shop():
    r=np.random.default_rng(31); sc=Scene(); m=Mesh(); wd=(96,62,44); q=Mesh(); q.add(box(40,44,.8,.05,1),T(0,6,-9),(38,58,66)); sc.add(q,dict(rough=.8)); 
    for x in np.arange(-19,20,1.6): m.add(box(.16,44,.2,.04,1),T(x,6,-8.5),(52,78,86))
    m.add(box(34,1.6,15,.25,3),T(0,-7.2,0),wd); m.add(box(34.4,.5,15.4,.2,2),T(0,-6.3,0),(150,100,64)); m.add(box(31,.35,12,.1,2),T(0,-5.95,0),(120,36,44))
    for x in np.arange(-15,15.1,1): m.add(sph(.10,8),T(x,-5.7,5.6),brass)
    for x in(-15.6,15.6):
        for z in(-6.4,6.4): m.add(box(.5,26,.5,.1,2),T(x,6.9,z),(196,150,84))
    m.add(box(32,.6,13.6,.15,2),T(0,20,0),(196,150,84)); 
    # back shelves with sealed boxes (plain, own colours), jars, plants, small frames
    for y in(1.5,8.5,15): m.add(box(30,.35,3,.06,1),T(0,y,-6.8),(150,104,68))
    for y in(1.7,8.7,15.2):
        x=-14
        while x<13:
            w=r.uniform(1.6,3.0);h=r.uniform(2,4.4); c=np.array([(214,92,70),(236,186,80),(60,120,130),(110,76,136),(96,140,84),(230,214,186)][r.integers(6)]); m.add(box(w,h,1.8,.06,2),T(x+w/2,y+h/2,-6.8),c); m.add(box(w*.8,h*.28,.05,.02,1),T(x+w/2,y+h*.62,-5.88),np.clip(c*1.4+40,0,255)); m.add(sph(min(w,h)*.16,14,.4),T(x+w/2,y+h*.30,-5.88)@R('x',90),(250,240,214)); x+=w+r.uniform(.1,.9)
    # stands
    for x,z,s in((0,1.6,1.),(-7.4,-1.6,.84),(7.4,-1.6,.84)): m.add(cyl(3.5*s,.7,.15,56),T(x,-5.8,z),(40,44,56)); m.add(torus(3.42*s,.08,64,8),T(x,-5.12,z),brass); m.add(box(5.2*s,.5,1.4*s,.12,2),T(x,-4.9,z),(196,150,84)); m.add(tube([(x,-5,z-1.8),(x,-1,z-1.)],.14,10),None,(196,150,84))
    # price-tag free little details: bell, tiny plants, dish of dabs, loupe stand
    m.add(sph(.8,26,.75),T(4.0,-5.7,4.4),brass); m.add(cyl(1.0,.18,.05,32),T(4.0,-5.8,4.4),(60,44,40)); m.add(sph(.14,10),T(4.0,-5.0,4.4),(240,230,200)); plant(m,T(-4.4,-5.8,4.0)@S(.55),12,3.2,.6,seed=8); 
    for i in range(36): a=r.uniform(0,6.28);q_=r.uniform(3.9,5.4); m.add(sph(r.uniform(.06,.14),8,.35),T(math.cos(a)*q_,-5.72,2+math.sin(a)*q_*.6),[(236,96,72),(246,192,74),(64,146,150),(150,110,180)][i%4])
    sc.add(m,ST(.4,4,rough=.4,spec=.5)); b=Mesh(); 
    for x in np.arange(-14,14.1,2.0): b.add(cyl(.42,.2,.05,20),T(x,19.5,3.6),(255,232,190))
    b.add(box(29,.12,.12,.03,1),T(0,1.2,-5.4),(255,220,160)); b.add(box(29,.12,.12,.03,1),T(0,8.2,-5.4),(255,220,160)); sc.add(b,dict(emis=2.2)); return sc
def shopf(t):
    b=shop(); sc=Scene(); sc.it=list(b.it); u=(t-62.1); 
    add_card(sc,'machoke',T(0,.55,1.7)@R('x',-5)@R('y',-14+13*ez(u/1.6))@S(1.14),mt=dict(tex=jp('PK566522JP'),emis=.04))
    for x,k,t0,sg in((-7.4,'PK647228JP',65.42,1),(7.4,'PK534731EN',66.12,-1)):
        q=ez((t-t0+.20)/.45); add_card(sc,'ninjask',T(x,-.35-(1-q)*1.2,-1.4)@R('y',sg*(8-6*q+75*(1-q)))@R('x',-5)@S(1.0),mt=dict(tex=jp(k),emis=.04))
    if t<63.75: k=ez((t-62.05)/.7)*(1-ez((t-63.25)/.5)); loupe(sc,T(4.6-4.4*k,-3.4+5.0*k,6.2)@R('x',-8)@R('z',24-16*k),2.1,1.8)
    A=[(62.1,(3.4,3.0,24),(0,.5,1)),(63.3,(.5,1.8,20.5),(0,1.0,1.6)),(65.05,(-1.6,1.2,22.),(0,.7,1.6)),(65.55,(-8.6,.9,17.5),(-7.4,.2,-1)),(66.0,(-7.6,1.0,16.6),(-7.4,.2,-1)),(66.4,(6.4,.9,17.4),(7.4,.2,-1)),(67.4,(8.6,1.2,16.2),(7.4,.2,-1))]
    e=keys(t,[(a_,b_) for a_,b_,_ in A]); g=keys(t,[(a_,c_) for a_,_,c_ in A])
    return R_(sc,e,g,38,{**DAY,**dict(key=(-.35,.66,.72),kc=(1.55,1.45,1.28),center=(0,3,0),rad=19,bias=.03,sky=(.44,.46,.54),gnd=(.30,.22,.18),aor=.8,pts=[(0,14,6,1.1,.85,.55,9),(-10,4,5,.4,.3,.2,6),(10,4,5,.4,.3,.2,6)],bg0=(.03,.05,.06),bg1=(.05,.09,.1),expo=.70)},aper=22,maxr=24,foc=float(np.linalg.norm(np.subtract(e,g))),dust=dustcloud(24,(0,4,8),(12,8,5),3,r=.016,t=t,k=.5))
shot('34shop',62.1,67.38)(shopf)
# ---------- all his cards standing on the painted dunes
def finalef(t):
    u=t-67.38; De,Dy,Du=dunes(); De=De.copy(); up=lambda z:.62*np.maximum(0,2-np.asarray(z,float)); De[:,1]+=up(De[:,2]); sc=Scene(); k0=np.sin(De[:,0]*.18+De[:,2]*.22)*.5+.5+Du*.6; pal=np.array([(232,150,72),(206,104,78),(240,196,104),(104,128,150),(76,146,136)]); sc.dabs(De,pal[np.clip((k0*3.2).astype(int),0,4)]*(.85+.3*Du[:,None]),dict(rough=.55,spec=.3))
    f=lambda x,z:1.5*np.sin(x*.22+z*.13)+1.1*np.sin(x*.11-z*.27+2)+.5*np.sin(x*.6+z*.4)-10.2+up(z); g=Mesh(); P,N,U,I=plane(80,76,60,60); P=P.copy();P[:,2]-=22;P[:,1]=f(P[:,0],P[:,2])-.05; g.add((P,N,U,I),None,(196,118,82)); sc.add(g,dict(rough=.75,spec=.2)); e,c=sunsky(); e=e.copy(); e[:,1]+=14; sc.dabs(e,c,dict(rough=.9,spec=.05,nosh=1,emis=.55))
    L_=[('machoke',0,5,0),('ninjask',-6.6,-1.5,8),('wug',6.6,-1.5,-8),('dottler',-3.5,-11,5),('salv',4.0,-11.5,-5),('pika',-10.8,-15,12),('pin',11.2,-15.5,-12),('luna',-7.4,-22,6),('sol',.3,-22,0),('shed',8.2,-22,-6),('slow',-15,-29,9),('drampa',-4.4,-30,3),('feebas',5.6,-30,-3),('xatu',15.4,-29,-9)]
    for i,(n,x,z,a) in enumerate(L_): q=np.clip((u+.22-.04*i)/.42,0,1); h=eo(q)+.08*math.sin(q*math.pi); add_card(sc,n,T(x,float(f(x,z))+4.9*1.05-11*(1-h)+.12*math.sin(t*3+i),z)@R('y',a+4*math.sin(t*2+i))@R('z',2*math.sin(t*1.7+i))@S(1.05),mt=dict(emis=.10))
    k=soft(u/1.5); eye=(3.0-3.5*k,5.0+3.4*k,42-5*k); return R_(sc,eye,(0,1.6+1.4*k,-4),42,{**SUN,**dict(kc=(1.9,1.5,1.05),key=(-.5,.5,.55),center=(0,2,-10),rad=28,bias=.05,aor=.8,expo=.70,fog=(.92,.56,.32),fogd=.007,fog0=40,bg0=(.86,.46,.16),bg1=(.30,.45,.45))},aper=16,maxr=16,foc=40,dust=dustcloud(40,(0,4,20),(8,9,8),7,col=(1,.8,.45),r=.03,t=t))
shot('35finale',67.38,68.85)(finalef)
