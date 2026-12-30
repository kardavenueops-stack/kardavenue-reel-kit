from mesin import *
# ================= 1. NINJA SPINNER — river village at dawn: turquoise + coral, yellow light
NH=[3.62]
def _kincir():
    m=Mesh()
    for z in(-.42,.42):
        m.add(torus(1.75,.10,30,7),T(0,0,z)@R('x',90),'#a9683e');m.add(torus(1.15,.06,26,6),T(0,0,z)@R('x',90),'#8a5232')
        for i in range(8):m.add(box(.13,3.4,.09,.02,1),R('z',i*22.5)@T(0,0,z),'#b8774a')
    for i in range(16):a=i*22.5;m.add(box(.10,.52,.98,.02,1),R('z',a)@T(0,1.72,0),'#d9995a' if i%2 else '#c08048')
    m.add(cyl(.22,1.5,.03,12),T(0,0,-.75)@R('x',90),'#4a2f2a');return m
def _pintuair():
    m=Mesh()
    for x in(-1,1):m.add(box(.3,5.2,.3,.03,1),T(x*2.1,2.4,0),'#7a4a34')
    return m
def _ninja(s):
    r=RS(11);A,B='#2b7184','#57a8a6'
    for sg in(-1,1):# banks, terraces and cliffs step back in five planes
        for i in range(9):
            z=13-i*4.4;w=3.2+.5*math.sin(i*2.1);bongkah(s,T(sg*(5.3+.25*math.sin(i*1.7)),-.55,z)@R('y',i*50),(w*.62,1.0,2.5),i%4,'#3f7f86','#78b09a','#7cc66a')
            bongkah(s,T(sg*(4.1+.3*math.sin(i*2.9)),-.45,z+1.8),(.55,.5,.7),4+i%3,'#4c8a92','#8fc0b4')
        bx(s,9,1.1,48,T(sg*10.2,.0,-8),'#74bd62');bx(s,.35,.5,48,T(sg*5.75,.35,-8),'#c9b08a',r=.08)
        for i in range(24):bx(s,.75,.16,1.5,T(sg*6.35,.60,14-i*2.05)@R('y',r.uniform(-4,4)),['#d9c7a2','#cbb58c','#e6d8b8'][i%3])
        for i,z in enumerate((-9,-17,-25)):tebing2(s,T(sg*(12.5-.6*i),.3,z)@R('y',-sg*58),20+i+(sg>0)*5,11,7.5+2.6*i,3.6,A,B,'#6fbf66','#4f9f62')
    tebing2(s,T(0,-.5,-31),40,30,15,4.5,'#33788c','#64b0b0','#86cc7c','#58a86c');tebing2(s,T(-11,-.5,-27),41,12,12,4,'#2f7488','#5ba8a8','#7cc874','#58a86c')
    for x,z,rot,w,h,rf,nr,st,wl in((-7.7,7.2,62,3.3,2.3,'#d9584e','#3fb0c8',.35,'#ffe9c9'),(7.9,5.4,-60,3.5,2.4,'#1d7f8a','#ff7a6b',.35,'#fff1d6'),(-7.9,.6,66,3.6,2.5,'#1d7f8a','#ff7a6b',.35,'#fff1d6'),(8.2,-1.6,-64,3.3,2.3,'#e08a3a','#1d7f8a',.35,'#ffe9c9'),(-7.6,-6.4,58,3.4,2.5,'#e08a3a','#1d7f8a',.35,'#ffe9c9'),(7.9,-8.6,-56,3.6,2.5,'#d9584e','#3fb0c8',.35,'#fff1d6'),(-6.4,-14,34,3.2,2.3,'#1d7f8a','#ff7a6b',.35,'#ffe9c9'),(6.6,-15,-34,3.2,2.3,'#d9584e','#1d7f8a',.35,'#fff1d6')):
        M=T(x,.25,z)@R('y',rot);pondok(s,M,w,2.7,h,wall=wl,rf=rf,noren=nr,stilt=st);pondok(s,M@T(-.25,h+st+.85,-.25),w*.66,1.9,1.55,wall=wl,rf=rf,rh=1.05,stilt=.12)
        for q in range(3):inst(s,'kotakkayu',lambda:one(box(.62,.55,.62,.04,1),'#c98d55'),M@T(w*.62+.1*q,.55+.27+.56*(q==2),1.7-.62*(q%2))@R('y',12*q))
    for i,(x,y,z,k) in enumerate(((-9.6,7.6,-10.6,.95),(10.6,9.8,-17.6,1.0),(-6.6,13.0,-29,1.25),(6.8,14.2,-31,1.3),(.4,14.8,-31.6,1.5))):pondok(s,T(x,y,z)@R('y',(24,-28,14,-12,0)[i])@S(k),3.2,2.5,2.2,rf=['#d9584e','#1d7f8a','#e08a3a'][i%3],noren='#3fb0c8')
    # arched bridge and the stone landing the card stands on
    for z0,x0,sp in((-1.4,0,5.4),):
        m=Mesh()
        for i in range(27):u=i/26*2-1;y=1.0+1.25*(1-u*u);m.add(box(.44,.13,2.2,.02,1),T(x0+u*sp,y,z0)@R('z',-math.degrees(math.atan(2*1.25*u/sp))),shade('#d9774f',.88+.12*(i%3)))
        for z in(-1.02,1.02):
            for i in range(9):u=i/8*2-1;y=1.0+1.25*(1-u*u);m.add(box(.15,1.0,.15,.02,1),T(x0+u*sp,y+.5,z0+z),'#c2473f');m.add(sph(.13,10,.9),T(x0+u*sp,y+1.08,z0+z),'#ffd34a')
            for q in(.55,.92):m.add(tube([(x0+u*sp,1.0+1.25*(1-u*u)+q,z0+z) for u in np.linspace(-1,1,20)],.055,6),None,'#d9584e')
        s.add(m,FL)
    m=Mesh()
    for i,(q,h,y) in enumerate(((3.3,.5,-.45),(2.7,.42,.02),(2.05,.36,.42))):m.add(cyl(q,h,.06,28),T(0,y,-13.6),['#8fb0ac','#b6cdc2','#dfe6d2'][i])
    m.add(torus(1.55,.07,36,7),T(0,.80,-13.6),'#ff7a5c')
    for i in range(12):a=i*math.pi/6;m.add(box(.62,.12,.30,.03,1),T(math.cos(a)*2.38,.48,-13.6+math.sin(a)*2.38)@R('y',-math.degrees(a)),'#ff9a6b' if i%2 else '#ffd98a')
    s.add(m,FL)
    for x,z in((-5.1,5.4),(5.1,4.2),(-5.0,-8.4),(5.0,-9.6)):# lantern posts
        m=Mesh();m.add(box(.20,3.6,.20,.03,1),T(0,1.8,0),'#6e4233');m.add(box(1.3,.15,.18,.03,1),T(0,3.4,0),'#6e4233');m.add(box(.5,.3,.5,.04,1),T(0,.15,0),'#cfc4ae');s.add(m,FL,T(x,.1,z))
    for x,z,q in((-2.9,9.0,.75),(2.5,6.2,.6),(-3.2,-1.6,.85),(3.0,-3.8,.75),(-2.6,-9.4,.6)):bongkah(s,T(x,-.30,z),(q,.38*q,q*.8),int(q*20)%5,'#5f98a4','#a3cbc0','#8fd06c')
    m=Mesh();rr=RS(8)
    for i in range(26):# lily pads
        x,z=rr.uniform(-3.9,3.9),rr.uniform(-10,13)
        if abs(x)<1.1:x+=2.2*np.sign(x or 1)
        q=rr.uniform(.22,.46);m.add(cyl(q,.05,.01,16),T(x,-.33,z),shade('#4fae74',rr.uniform(.85,1.2)))
        if i%4==0:
            for a in range(7):m.add(sph(.12,8,.6),T(x+.12*math.cos(a*.9),-.20,z+.12*math.sin(a*.9)),'#ff9fb0' if a%2 else '#ffd3da')
    s.add(m,FL);gunung(s,T(0,2,-62),1,120,30,'#4f9fb0','#86c6c4');gunung(s,T(14,2,-92),2,170,48,'#6fb4c0','#a6d6d0','#f4fbf4')
def _baling():
    def f(k=1):
        m=Mesh()
        for i in range(5):
            a=2*math.pi*i/5;p=[(.16,-.07),(.55,-.34),(1.25,-.30),(1.05,.02),(.5,.16),(.16,.09)];m.add(prism(np.array(p),.07),R('z',math.degrees(a)),'#ff8a66' if i%2 else '#fff1d6');m.add(prism(np.array(p)*.62+np.array([.10,-.015]),.10),R('z',math.degrees(a)),'#ffd34a' if i%2 else '#2aa3b3')
        m.add(cyl(.24,.26,.04,18),T(0,0,-.04)@R('x',90),'#2b3a52');m.add(sph(.15,12),T(0,0,.24),'#ffd34a');return m
    return f()
def ninja(t):
    s=stat('ninja',_ninja);h=NH[0];hit=t-h
    tx=tnoise('airj','#1f9fb2','#5fd0d2',70,(26,86),2,'line');P,N,U,I=flatq(60,70,5.);U=U+np.array([.02*math.sin(t*.9),t*.16]);s.add(one((P,N,U,I)),{**FL,'tex':tx,'emis':.05},T(0,-.36,-14))
    airterjun(s,T(-3.7,-.4,-26.6),4.2,13.4,t);airterjun(s,T(5.4,-.4,-26.9),2.6,12.6,t+3);airterjun(s,T(-9.7,.4,-14.6)@R('y',40),1.7,8.2,t+1);airterjun(s,T(10.8,.4,-21)@R('y',-36),1.9,9.8,t+5)
    for x,z,a,k in((-4.9,-3.0,82,1.0),(5.0,-6.2,-82,1.12),(-5.4,10.8,80,.9)):inst(s,'kincir',_kincir,T(x,1.15,z)@R('y',a)@S(k)@R('z',-t*52*(1 if x<0 else -1)))
    for x,y,z,k,v in((-6.9,7.5,-9.6,1.5,150),(7.7,8.8,-12.4,1.7,-120),(-3.8,17.4,-28,2.6,90),(9.5,18.6,-30,2.8,-75),(4.6,6.2,1.5,.9,210)):
        w=angin(t,x,z);tiang(s,(x,.2,z-.25),(x,y,z-.25),.11,'#7a4a34');inst(s,'baling',_baling,T(x,y,z)@R('y',12*w)@S(k)@R('z',v*t+30*w))
    kick=pegas(t,h,.16,9,2.6)
    lampiontali(s,(-6.6,9.0,-4.6),(6.6,8.8,-5.2),7,t,('#ff6f55','#ffb23c','#ff8f6b'),.8,.8);lampiontali(s,(-7.4,8.6,-16.6),(7.4,8.9,-16.9),8,t,('#ffb23c','#ff6f55'),1.2,1.0,1,h)
    umbul(s,(-8.2,9.8,-3),(8.4,9.4,-4),15,('#ff7a5c','#ffd34a','#fff1d6','#2aa3b3'),t,1.4,.55);umbul(s,(-8,7.6,-9.5),(8.2,8.0,-10.5),15,('#ffd34a','#ff7a5c','#2aa3b3','#fff1d6'),t,1.2,.6,kick)
    for i,(x,y,z,l,c,c2) in enumerate(((-4.3,6.8,-2.2,3.0,'#ff7a5c','#ffe9c9'),(4.5,7.2,-4.4,3.2,'#2aa3b3','#ffd34a'),(-4.6,8.2,-12.2,2.8,'#ffd34a','#ff7a5c'))):# long banners
        tiang(s,(x,.1,z),(x,y+.3,z),.08,'#6e4233');bx(s,1.5,.10,.10,T(x+.62*(1 if x<0 else -1),y,z),'#6e4233');kain(s,T(x+.62*(1 if x<0 else -1),y-.05,z+.04),1.25,l,t,c,i*1.9,'top',.22,7,10,col2=c2,tail=.10)
    for i,(x,z,k) in enumerate(((-10.2,9.6,1.25),(10.4,8.2,1.3),(-10.6,-3.4,1.3),(11,-5.2,1.3),(-9.6,-12,1.1),(9.9,-12.6,1.15))):pohon(s,T(x,.5,z),k,t,i%3,('#e8697f','#2f8f78','#e8697f')[i%3],('#ffb3ba','#7ccf8a','#ffc4c0')[i%3],kick=kick*.5)
    r=RS(3);n=330;x=np.r_[r.uniform(4.6,6.1,n)*np.where(r.rand(n)>.5,1,-1),r.uniform(7,12,240)*np.where(r.rand(240)>.5,1,-1)];z=np.r_[r.uniform(-16,14.5,n),r.uniform(-14,13,240)];y=np.where(np.abs(x)<6.2,.22,.55);rumput(s,'nj',np.c_[x,y,z],.62,('#3f9f62','#6cc46a','#2f8a70','#9fd86a'),t,.34,.06,1)
    fx=np.r_[r.uniform(-4.6,-2.6,46),r.uniform(2.6,4.6,46)];rumput(s,'njf',np.c_[fx,np.full(92,-.35),r.uniform(12.2,15.4,92)],1.7,('#1f7f6e','#2f9a72','#4fb36a'),t,.22,.085,2)
    # card leaps out of the pool, turns once, lands on the stone
    d=.62;z0=-13.6
    if t>h-d:
        u=min(1,(t-h+d)/d);y=.80+(4*2.7*u*(1-u) if u<1 else .16*abs(math.sin(9.5*hit))*math.exp(-6*hit))-1.9*(1-u)**2*(1-u);a=-300*(1-sm(u,0,1))+pegas(t,h,7,13,5);tl=pegas(t,h,4,15,5);inst(s,'dudukan',lambda:one(cyl(1.5,.16,.05,30),'#ff7a5c'),T(0,.78,z0)@pencet(t,h,.45)@S(1,1,.55));kartu(s,'MEGA|GRENINJA',4.5,T(0,y+.10+2.25,z0+1.9*(1-u))@R('y',a)@R('z',tl),'#157f93','#ffd34a')
    m=ledak(t,h-d+.05,54,4,(0,-.2,z0+2.6),('#eafffb','#8fe4ea','#ffffff'),5.2,11,.12,1.5)
    if m:s.add(m,{**FL,'emis':.35,'nosh':1})
    m=ledak(t,h,46,7,(0,.75,z0+.3),('#eafffb','#8fe4ea','#ffffff'),5.4,10,.11,.95)
    if m:s.add(m,{**FL,'emis':.35,'nosh':1})
    m=Mesh()
    for q0 in(h-d+.05,h):
        for i in range(3):
            q=(t-q0-.08*i)
            if 0<q<1.1:m.add(torus(1.2+q*4.2,.09*(1-q/1.1)+.005,44,5),T(0,-.33,z0+2.4),'#eafffb')
    if m.k:s.add(m,{**FL,'emis':.4,'nosh':1})
    e=1.0;pal=dict(SIANG,key=(.62,.52,.42),kc=(1.70,1.32,.92),sky=(.44,.66,.74),gnd=(.34,.42,.42),rim=(-.4,.35,-.85),rc=(.30,.36,.30),bgtex=langitan('nj','#0f7fa6','#3db4c4','#ffcf9a',(.60,.30),'#ffe6a8',awan='#fff4e2',teduh='#f2b9a2',k=18,seed=3),bias=.05,bgsc=.24,bgu=.5,bgv=0.,bggain=1.,fog=lin('#bfe4d6'),fogd=.0165,fog0=13,center=(0,3,-6),rad=24,expo=.72,sat=1.03,ao=.5,soft=4,pts=[(0,3.2,-11.2,1.1,.72,.30,3.2),(0,2.9,2.2,1.0,.6,.26,2.8)])
    dust=np.r_[kabut(16,2,((-9,-.2,-27),(9,2.6,-22)),t,(.050,.066,.064),1.9),kabut(10,5,((-6,-.2,-14),(6,.8,6)),t,(.016,.024,.024),1.6),debu(70,6,((-6,.3,-14),(6,7,12)),t,(.75,.62,.32),.022)]
    return s,pal,dict(dust=dust,rim=((.62,.50,.28),1,-.5,20),ray=((1.0,.74,.38),(13,22,-60),.13,.22),aper=5)
CN=jalur([(0,(-2.9,.55,17.6),(-.3,4.3,1.0),60,-3),(.55,(-1.9,.75,15.6),(0,4.6,0),58,-2),(1.6,(-.2,1.35,12.6),(0,4.7,0),56,0),(2.2,(.5,2.6,6.0),(0,3.4,-10),64,2),(2.7,(1.1,4.5,-.6),(0,3.0,-13.6),62,2.5),(3.2,(1.5,3.0,-3.9),(0,3.1,-13.6),57,1),(3.62,(1.2,1.7,-4.0),(0,3.6,-13.6),55,0),(4.9,(-.8,1.45,-4.6),(0,3.75,-13.6),53,-.6)])
def ninjagate(s,t):gerbang(s,T(0,0,0),7.4,5.4,['NINJA','SPINNER'],'#e25c4c','#17667a',('#fff6e4','#ffd34a'),'#ffc23c',board=2.7)
_n0=ninja
def ninja(t):
    s,p,e=_n0(t);g=Scene();g.it=s.it
    if t<3.2:ninjagate(s,t)
    for sg in(-1,1):kain(s,T(sg*3.02,5.1,.52),.62,2.6,t,'#ffd34a',sg,'top',.16,5,9,col2='#e25c4c',tail=.12)
    return s,p,e
# ================= 2. ABYSS EYE — ruined causeway over a glowing chasm: midnight violet + acid lime, candle amber
AH=[3.80];AE=4.62
def _lengkung():
    m=Mesh();r=RS(5)
    for sg in(-1,1):
        for j in range(6):m.add(box(1.25-.03*j,1.0,1.5,.06,1),T(sg*3.5+r.uniform(-.05,.05),.5+j*1.0,r.uniform(-.05,.05))@R('y',r.uniform(-3,3)),shade('#594a86',r.uniform(.82,1.12)))
        m.add(box(1.7,.32,1.9,.05,1),T(sg*3.5,6.1,0),'#7d6bb0');m.add(box(1.75,.4,1.95,.05,1),T(sg*3.5,.1,0),'#7d6bb0')
    n=13
    for i in range(n):a=math.pi*(i+.5)/n;m.add(box(.98,1.25,1.5,.06,1),T(math.cos(a)*3.55,6.2+math.sin(a)*3.0,0)@R('z',math.degrees(a)-90),shade('#8f5fd0' if i==n//2 else '#594a86',r.uniform(.85,1.15)))
    for sg in(-1,1):# thorns growing off the arch
        for a in(35,60):q=math.radians(a);m.add(lathe([(.34,0),(.20,.9),(.0,2.0)],6),T(sg*math.cos(q)*4.2,6.2+math.sin(q)*3.6,0)@R('z',-sg*(90-a)),'#40316a')
    return m
def _rantai():
    m=Mesh()
    for i in range(22):m.add(torus(.17,.055,12,6),T(0,-i*.38,0)@R('y',90*(i%2))@S(.8,1,1.25)@R('x',90) if 0 else T(0,-i*.38,0)@R('y',90*(i%2))@R('x',90)@S(.8,1,1.35),'#8a7bb8')
    return m
def _kurung():
    m=Mesh();m.add(cyl(.55,.12,.03,14),T(0,-.62,0),'#3a2c5c');m.add(lathe([(.60,0),(.34,.36),(.06,.52)],14),T(0,.52,0),'#3a2c5c')
    for i in range(7):a=i*.898;m.add(tube([(math.cos(a)*.52,-.55,math.sin(a)*.52),(math.cos(a)*.62,0,math.sin(a)*.62),(math.cos(a)*.52,.55,math.sin(a)*.52)],.045,5),None,'#6d5a9c')
    return m
def _obelisk(seed):
    m=Mesh();m.add(lathe([(1.0,-6),(.92,0),(.72,6.6),(.0,7.8)],4,sharp=10),R('y',45),'#46386e');m.add(lathe([(1.25,-.1),(1.2,.4),(.95,.55)],4,sharp=10),R('y',45),'#6b5a9a');return m
def _rune(seed):
    r=RS(seed);m=Mesh()
    for j in range(6):
        y=1.0+j*.9
        for q in range(3):
            if r.rand()<.8:m.add(box(.12 if q else .46,.46 if q else .12,.06,.02,1),T(r.uniform(-.22,.22),y+r.uniform(-.2,.2),.655-.021*y),'#c9ff57')
    return m
def _abyss(s):
    r=RS(4);S1,S2='#1c1640','#453a78'
    for sg in(-1,1):
        for i in range(7):tebing2(s,T(sg*(11.0+1.2*math.sin(i*1.8)),-15,10-i*8.5)@R('y',-sg*78),60+i%4,9.5,23+4*math.sin(i*2.3)+(i>3)*5,4,S1,S2,None,None)
    m=Mesh()# causeway: broken slabs, kerbs, candles
    for i in range(24):
        z=10-i*1.75
        for q in(-1,0,1):
            if (i*3+q)%11==4:continue
            m.add(box(1.62,.55,1.62,.06,1),T(q*1.68+r.uniform(-.04,.04),-.28+r.uniform(-.05,.05),z)@R('y',r.uniform(-2.5,2.5))@R('z',r.uniform(-1.5,1.5)),shade('#6a5a9c' if (i+q)%2 else '#57488a',r.uniform(.86,1.12)))
        for sg in(-1,1):
            m.add(box(.42,.62,1.55,.05,1),T(sg*2.72,.05,z),shade('#7d6bb0',r.uniform(.85,1.1)))
            if i%3==0:m.add(box(.62,1.5,.62,.05,1),T(sg*2.75,.5,z),'#7d6bb0');m.add(box(.80,.2,.80,.04,1),T(sg*2.75,1.32,z),'#9a88cc')
    for i in range(8):# piers fall away into the haze
        z=6-i*5.6;m.add(box(3.6,15,1.7,.1,1),T(0,-8,z),'#3c2f66');m.add(box(4.6,1.1,2.2,.1,1),T(0,-1.1,z),'#54468a')
    s.add(m,FL)
    for z in(0,-9.4):inst(s,'lengkung',_lengkung,T(0,-.2,z))
    for i,(x,z,h) in enumerate(((-6.0,-4,1),(6.3,-7,1.1),(-6.4,-17.5,1.25),(6.6,-20,1.3),(-6.9,-31,1.5),(7.0,-33,1.5))):inst(s,f'obl{i%3}',lambda:_obelisk(i),T(x,-1.4,z)@R('y',(9 if x<0 else -9))@S(h));inst(s,f'rune{i%3}',lambda:_rune(i),T(x,-1.4,z)@R('y',(9 if x<0 else -9))@S(h),{'emis':1.5,'nosh':1})
    m=Mesh()# altar
    for i,(q,h,y) in enumerate(((3.6,.42,-.02),(2.9,.42,.36),(2.2,.42,.74))):m.add(cyl(q,h,.06,8),T(0,y,-18)@R('y',22.5),['#4b3d7c','#6a5a9c','#8c7ac0'][i])
    s.add(m,FL);s.add(one(torus(1.78,.075,32,6),'#c9ff57'),{**FL,'emis':1.4,'nosh':1},T(0,1.18,-18))
    for i in range(18):# debris hanging in the air
        x=r.uniform(4.2,8.5)*r.choice([-1,1]);bongkah(s,T(x,r.uniform(1,13),r.uniform(-34,4))@R('x',r.uniform(0,90)),r.uniform(.22,.75),i%4,'#3a2d64','#7565a8')
def mata2(s,M,k,t,buka,lirik=(0,0)):# carved stone eye with a slit gem, own design
    def ring():
        m=Mesh()
        for i in range(22):a=2*math.pi*i/22;m.add(box(1.32,1.05,1.2,.08,1),T(math.cos(a)*5.2,math.sin(a)*3.75,0)@R('z',math.degrees(math.atan2(math.sin(a)*5.2,math.cos(a)*3.75))),shade('#6a5a9c' if i%2 else '#51437f',.9+.2*((i*7)%5)/5))
        for i in range(11):a=math.pi*2*i/11+.28;m.add(lathe([(.42,0),(.24,1.0),(0,2.6+.5*(i%2))],6),T(math.cos(a)*5.6,math.sin(a)*4.2,-.1)@R('z',math.degrees(a)-90),'#3c2f66')
        return m
    inst(s,'mataring',ring,M@S(k));a=np.linspace(0,2*np.pi,44)[:-1];s.add(one(prism(np.c_[4.75*np.cos(a),3.3*np.sin(a)],.2),'#e9ffb0'),{**FL,'emis':.55,'nosh':1},M@S(k)@T(0,0,-.35))
    Q=M@S(k)@T(lirik[0],lirik[1],0)
    for r_,c,z,e in((2.35,'#2a1650',-.10,.2),(2.12,'#8fd62e',-.04,.8),(1.55,'#c9ff57',.02,1.0)):s.add(one(cyl(r_,.08,.01,44),c),{**FL,'emis':e,'nosh':1},Q@T(0,0,z)@R('x',90))
    m=Mesh()
    for i in range(24):m.add(box(.07,.62,.05,.01,1),R('z',i*15+t*9)@T(0,1.74,.08),'#2a1650' if i%2 else '#f4ffcf')
    s.add(m,{**FL,'emis':.6,'nosh':1},Q);w=.42+.10*math.sin(t*2.3);s.add(one(prism(np.array([(0,1.55),(w,.0),(0,-1.55),(-w,0)]),.12),'#170a2c'),FL,Q@T(0,0,.12));s.add(one(sph(.26,12),'#ffffff'),{**FL,'emis':1.,'nosh':1},Q@T(-.75,.85,.12))
    o=max(0.,min(1.,buka));q=np.linspace(0,math.pi,24)# lids slide apart
    for sg in(-1,1):
        P=[(4.8*math.cos(b),sg*3.4*math.sin(b)) for b in q];h=3.4*(1-1.9*o)*1.0;ed=[(4.8*math.cos(b),sg*(3.4-h)*math.sin(b)-.0) for b in q[::-1]]
        ed=[(x,sg*max(0.02,abs(y)*1. if o>0 else .02)) for x,y in ed] if o>0 else [(4.8*math.cos(b),0) for b in q[::-1]];ed=[(4.8*math.cos(b),sg*3.4*math.sin(b)*min(.985,o*.86)) for b in q[::-1]];s.add(one(prism(np.array(P+ed),.34),'#443570'),FL,M@S(k)@T(0,0,.18));s.add(one(tube([(x,y,.52) for x,y in ed],.11,6),'#9a88cc'),FL,M@S(k))
def abyss(t):
    s=stat('abyss',_abyss);h=AH[0];hit=t-h;r=RS(9);op=sm(t,1.9,2.9);mata2(s,T(0,15.6,-44)@R('x',6),2.05,t,op*(1-.55*math.exp(-((t-3.35)/.07)**2)),(1.3*math.sin(t*1.1)*(1-sm(t,3.0,3.6)),-.5*sm(t,3.0,3.6)))
    kick=pegas(t,h,1,8,2.0)
    for i,(x,y,z,l) in enumerate(((-4.4,12,4,9),(4.8,13,-3,8),(-4.9,13,-13.5,8),(4.7,12.6,-14.5,7.6),(-3.6,15,-24,9),(4.0,15,-25,8.4))):
        a=6*angin(t*.8,x,z)+5*kick;a2=1.6*(6*angin(t*.8-.3,x,z)+5*pegas(t-.2,h,1,8,2.))-a;Q=T(x,y,z)@R('z',a);inst(s,'rantai',_rantai,Q);W=Q@T(0,-8.6,0)@R('z',a2);inst(s,'kurung',_kurung,W);inst(s,'kurungapi',lambda:one(sph(.34,12,1.25),'#ffb23c'),W@S(1+.06*math.sin(t*13+i*2)),{'emis':2.2,'nosh':1})
    for i in range(8):
        z=10-3*i*1.75
        for sg in(-1,1):lilin(s,T(sg*2.75,1.42,z),.72+.2*((i*5)%3)/3,t,i*2+(sg>0),'#f1e6ff');
    for i,(x,z,k) in enumerate(((-2.3,-16.4,1.1),(2.35,-16.5,1.2),(-3.0,-17.6,1.5),(3.05,-17.8,1.4),(-2.7,-15.4,.7),(2.8,-15.5,.8))):lilin(s,T(x,.18,z),k,t,i+30,'#ffe6f1')
    for i,(x,z) in enumerate(((-3.52,.86),(3.52,.86),(-3.52,-8.5),(3.52,-8.5))):kain(s,T(x,5.7,z),1.15,3.9,t*.8,'#7a2fb0',i*1.7,'top',.20,7,10,col2='#c9ff57',tail=.16)
    if t<2.9:
        m=Mesh();s.add(one(box(6.0,2.95,.34,.06,1),'#1c1036'),FL,T(0,4.35,.65));m.add(box(6.3,.24,.6,.04,1),T(0,5.9,.65),'#c9ff57');m.add(box(6.3,.24,.6,.04,1),T(0,2.82,.65),'#c9ff57');s.add(m,{**FL,'emis':.25})
        for sg in(-1,1):inst(s,'rantai',_rantai,T(sg*2.4,6.1+2.4,.65)@S(.8,.33,.8))
        s.add(one(text3d('ABYSS',1.05,.22),'#ffffff'),{**FL,'emis':.45},T(0,5.0,.84));s.add(one(text3d('EYE',1.05,.22),'#c9ff57'),{**FL,'emis':.7},T(0,3.62,.84))
    mv=sm(t,AE-.35,AE+.25);d=.42;z0=-18
    if t>h-d:
        u=min(1,(t-h+d)/d);y=1.18+(11*(1-u*u) if u<1 else .22*abs(math.sin(9*hit))*math.exp(-6*hit));a=70*(1-u)+pegas(t,h,8,12,4.5);kartu(s,'MEGA|DARKRAI',4.4,T(-2.2*mv,y+2.2-.0*mv,z0+1.4*mv)@R('y',a+16*mv)@R('z',pegas(t,h,3.5,15,5)),'#43217a','#c9ff57',emis=.75)
    if mv>.01:# the artist rises behind the altar, larger than the card
        y=-8+8*POP((t-AE+.40)/.75,.9);foto(s,'egawa',6.9,T(1.05,y+2.0,z0-.55)@R('y',-3))
        for i,(l,x,yy,c) in enumerate((('AKIRA',1.45,2.36,'#ffffff'),('EGAWA',1.45,1.62,'#c9ff57'))):e=POP((t-AE-.02-.10*i)/.5,1.6);s.add(one(text3d(l,.60,.24),c),{**FL,'emis':.45},T(x+.0,yy-7*(1-e),z0+2.3))
    m=ledak(t,h,40,3,(0,1.3,z0+.4),('#8c7ac0','#c9ff57','#5a4a8c'),5.6,11,.13,.9)
    if m:s.add(m,{**FL,'emis':.25,'nosh':1})
    m=Mesh();q=t-h
    if 0<q<.8:m.add(torus(1.9+q*5.5,.10*(1-q/.8)+.005,40,5),T(0,1.22,z0),'#e9ffb0');s.add(m,{**FL,'emis':1.6,'nosh':1})
    pal=dict(JUR,key=(-.35,.70,.62),kc=(.92,.74,1.30),sky=(.27,.21,.48),gnd=(.26,.36,.20),rim=(.1,.2,-.95),rc=(.40,.62,.16),bgtex=langitan('ab','#0b0522','#2a1050','#7a2f86',(.5,.24),'#8a3fc0',awan='#4a2478',teduh='#2c1450',k=30,seed=6,ray=9,disc=0.),bias=.05,bgsc=.24,bgu=.5,bgv=0.,fog=lin('#5a3590'),fogd=.021,fog0=12,center=(0,3,-10),rad=25,expo=.92,sat=1.05,ao=.6,soft=4,pts=[(0,4.4,z0+4.2,1.7,1.4,2.1,4.2),(-2.6,2.9,z0+2.2,2.6,1.4,.5,2.4),(2.7,2.9,z0+2.2,2.6,1.4,.5,2.4),(0,-5,-14,.9,1.8,.3,7.),(0,-5,2,.9,1.8,.3,6.),(-2.7,2.4,4.2,2.6,1.4,.5,2.),(2.7,2.4,4.2,2.6,1.4,.5,2.),(0,9,-40,.9*op,1.6*op,.3*op,9)])
    dust=np.r_[kabut(26,2,((-11,-13,-44),(11,-3.5,6)),t,(.030,.056,.012),3.2,.5),kabut(12,4,((-9,-1,-46),(9,3,-26)),t,(.034,.018,.052),2.6,.4),debu(110,6,((-7,-3,-34),(7,10,9)),t,(.55,.95,.18),.026,(.1,.55,.05)),debu(50,8,((-4,1,-19),(4,7,8)),t,(1.3,.62,.18),.018,(.1,.8,.05))]
    return s,pal,dict(dust=dust,rim=((.42,.62,.16),-1,-.55,20),ray=((.66,1.0,.24),(0,15.6,-60),.20*op,.16),aper=5)
CA=jalur([(0,(-3.6,10.6,13.5),(0,3.2,-2),62,-7),(.75,(-1.9,5.4,12.0),(0,4.2,0),57,-2),(1.6,(-.5,2.7,10.9),(0,4.3,0),55,0),(2.35,(.4,1.9,2.0),(0,8.2,-40),66,2),(3.05,(.9,1.5,-6.4),(0,8.2,-30),64,1.5),(3.7,(1.3,1.6,-9.0),(0,4.3,-18),58,.6),(4.3,(.9,1.75,-8.7),(0,4.2,-18),56,0),(4.95,(-.3,2.6,-3.6),(.12,4.5,-18),57,-.5),(6.2,(-.6,2.7,-4.6),(.12,4.5,-18),55,-.8)])
