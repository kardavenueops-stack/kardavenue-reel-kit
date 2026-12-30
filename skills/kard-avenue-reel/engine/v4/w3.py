from mesin import *
# ================= 5. TOP CARD — print hall in cream and brass; the only strong colours are the three inks
HT=[2.55,3.45,4.36];MEW=4.86;INKS=('#f0413e','#22b45f','#2f6df0');XS=(-3.75,0,3.75)
def _gir(n,r0,c):
    p=[]
    for i in range(n):
        a=2*math.pi*i/n;w=math.pi/n
        for q,rr in((-.62,1.),(-.40,1.16),(.40,1.16),(.62,1.)):p.append((r0*rr*math.cos(a+w*q*1.0),r0*rr*math.sin(a+w*q)))
    hol=[[(r0*.60*math.cos(k*math.pi/3+q)+0,r0*.60*math.sin(k*math.pi/3+q)) for q in(0,)] for k in range(6)];hs=[]
    for k in range(6):cx,cy=r0*.62*math.cos(k*math.pi/3),r0*.62*math.sin(k*math.pi/3);hs.append([(cx+r0*.19*math.cos(u),cy+r0*.19*math.sin(u)) for u in np.linspace(0,2*np.pi,13)[:-1]])
    m=Mesh();m.add(prism(np.array(p),.24,holes=hs),None,c);m.add(cyl(r0*.24,.42,.04,18),T(0,0,-.08)@R('x',90),'#6b4a34');m.add(torus(r0*.88,.045,36,6),T(0,0,.25)@R('x',90),shade(c,1.2));return m
def _pres(c):
    m=Mesh()
    for sg in(-1,1):
        m.add(box(.42,8.6,.75,.05,1),T(sg*1.62,4.3,-.35),'#3e5a68');m.add(box(.62,.6,1.1,.05,1),T(sg*1.62,.3,-.35),'#2f4550')
        for j in range(7):m.add(cyl(.07,.06,.01,8),T(sg*1.62,1.2+j*1.1,.05)@R('x',90),'#e7b554')
        m.add(cyl(.10,7.4,.02,10),T(sg*1.26,1.2,-.1),'#d7dfe0')
    m.add(box(3.9,1.15,1.35,.08,2),T(0,8.7,-.35),c);m.add(box(4.1,.18,1.5,.04,1),T(0,8.08,-.35),'#e7b554');m.add(box(4.1,.18,1.5,.04,1),T(0,9.32,-.35),'#e7b554')
    m.add(cyl(.62,1.1,.05,20),T(0,9.4,-.35),'#6d8792');m.add(torus(.62,.07,24,6),T(0,9.9,-.35),'#e7b554');m.add(sph(.36,14),T(1.2,8.72,.38),'#fff3cf');return m
def _kepala(c):# stamping head
    m=Mesh();m.add(box(2.9,.55,1.2,.08,2),T(0,4.95,0),'#6d8792');m.add(box(3.3,4.75,.5,.10,2),T(0,2.36,.42),c);m.add(box(2.7,3.95,.12,.05,1),T(0,2.36,.70),shade(c,1.18))
    for x in(-1.4,1.4):
        for y in(.25,4.45):m.add(cyl(.11,.10,.02,10),T(x,y,.66)@R('x',90),'#e7b554')
    for i in range(5):m.add(box(2.1-.25*abs(i-2),.12,.06,.02,1),T(0,1.4+i*.48,.80),'#ffffff')
    m.add(cyl(.34,4.2,.03,16),T(0,5.2,0),'#dfe6e6')
    for i in range(3):m.add(torus(.36,.06,18,6),T(0,5.7+i*.9,0),'#e7b554')
    return m
def _tangki(c):
    m=Mesh();m.add(lathe([(0,0),(1.05,0),(1.12,.12),(1.12,.34),(.98,.40)],22),None,'#6d8792');m.add(lathe([(.94,.4),(.94,3.1)],22),None,c);m.add(lathe([(1.0,3.1),(1.12,3.16),(1.12,3.45),(.8,3.9),(.28,4.1),(0,4.1)],22),None,'#6d8792')
    for y in(.44,1.75,3.06):m.add(torus(1.0,.07,26,6),T(0,y,0),'#e7b554')
    for i in range(6):a=i*math.pi/3;m.add(cyl(.05,2.7,.01,6),T(math.cos(a)*1.02,.4,math.sin(a)*1.02),'#e7b554')
    return m
def _tpapan(n,c,k=8):
    def f(d,im):
        r=RS(3);h=1024//k
        for i in range(k):
            x=-r.randint(0,500)
            while x<1024:
                w=r.randint(260,620);b=shade(c,r.uniform(.84,1.12));d.rectangle((x,i*h,x+w,i*h+h),fill=(*b,255),outline=(*shade(c,.55),255),width=5)
                for q in range(5):y=i*h+r.randint(12,h-12);d.line((x+r.randint(10,60),y,x+w-r.randint(20,120),y+r.randint(-4,4)),fill=(*shade(b,.90),255),width=4)
                x+=w
    return TX('pp_'+n,1024,1024,c,f)
def _cetak(s):
    r=RS(3);bt=t_brick('#e9cfa4','btc','#f6e7c8');s.add(one(flatq(34,30,4.2)),{**FL,'tex':_tpapan('lt','#c98d55')},T(0,0,0))
    panel(s,34,20,T(0,10,-9),bt,4.2)
    for sg in(-1,1):panel(s,30,20,T(sg*10.5,10,0)@R('y',-90*sg),bt,4.2)
    for i,x in enumerate((-7.0,0,7.0)):# arched windows with haze and roofs outside
        a=np.linspace(0,math.pi,18);o=np.r_[[(2.1,-2.9),(2.1,1.5)],np.c_[2.1*np.cos(a),1.5+2.1*np.sin(a)],[(-2.1,1.5),(-2.1,-2.9)]];s.add(one(prism(o*1.14,.18),'#a9683e'),FL,T(x,8.6,-9));s.add(one(prism(o,.05),'#bfeaf2'),{**FL,'emis':1.0},T(x,8.6,-8.80));m=Mesh()
        for q in(-1.05,0,1.05):m.add(box(.11,6.2,.12,.02,1),T(x+q,8.9,-8.7),'#a9683e')
        for q in(-1.2,.2,1.6):m.add(box(4.2,.11,.12,.02,1),T(x,8.6+q,-8.7),'#a9683e')
        for q,h,c in((-1.4,1.2,'#8fc4cc'),(-.4,1.9,'#9fd0d4'),(.7,1.0,'#8fc4cc'),(1.5,1.6,'#a8d6d8')):m.add(box(.95,h,.03,.01,1),T(x+q,5.75+h/2,-8.74),c)
        s.add(m,FL)
    m=Mesh()# steel trusses, catwalk
    for z in(-6,-1.5,3.5,8):
        m.add(box(21,.32,.32,.03,1),T(0,14.2,z),'#3e5a68');m.add(box(21,.32,.32,.03,1),T(0,16.0,z),'#3e5a68')
        for i in range(12):m.add(tube([(-10.5+i*1.75,14.2,z),(-9.6+i*1.75,16.0,z),(-8.75+i*1.75,14.2,z)],.08,5),None,'#54717f')
    m.add(box(20,.16,1.6,.03,1),T(0,5.0,-7.9),'#54717f')
    for i in range(21):m.add(cyl(.05,1.15,.01,6),T(-10+i,5.08,-7.15),'#e7b554')
    for y in(5.65,6.2):m.add(tube([(-10,y,-7.15),(10,y,-7.15)],.05,6),None,'#e7b554')
    s.add(m,FL)
    for i,x in enumerate(XS):
        inst(s,'pres'+str(i),lambda:_pres(INKS[i]),T(x,0,-1.4));inst(s,'tangki'+str(i),lambda:_tangki(INKS[i]),T(x,0,-6.0)@S(1.05))
        m=Mesh();m.add(tube([(x,4.3,-6.0),(x,6.2,-6.0),(x+.1,7.6,-5.2),(x,9.9,-3.6),(x,10.6,-2.2),(x,10.4,-1.75)],.17,9),None,INKS[i])
        for p,q in(((x,4.5,-6.0),90),((x,6.1,-6.0),90)):m.add(torus(.22,.07,16,6),T(*p),'#e7b554')
        s.add(m,FL)
    m=Mesh();m.add(box(19,.55,2.5,.06,1),T(0,1.0,.15),'#54717f');m.add(box(19,.16,2.7,.04,1),T(0,1.32,.15),'#e7b554')# conveyor
    for i in range(10):m.add(box(.34,1.0,2.1,.03,1),T(-8.6+i*1.9,.45,.15),'#3e5a68')
    s.add(m,FL)
    for x,z,k,c in((-7.6,4.0,.62,0),(-6.4,5.6,.5,1),(7.4,3.8,.62,2),(6.2,5.8,.5,0),(-8.4,-3,.8,2),(8.4,-3.4,.8,1)):inst(s,'ember'+str(c),lambda:(lambda m:(m.add(lathe([(0,0),(.95,0),(1.05,.9),(1.05,1.75),(1.1,1.8),(1.1,1.92),(.95,1.92),(.95,1.7),(0,1.7)],20),None,'#e9e4da'),m.add(lathe([(1.03,.6),(1.06,1.25)],20),None,INKS[c]),m.add(cyl(.94,.05,.01,20),T(0,1.72,0),INKS[c]),[m.add(sph(.16,8,1.6),T(1.0*math.cos(a),1.4,1.0*math.sin(a)),INKS[c]) for a in(1.2,1.6,2.3)],m)[-1])(Mesh()),T(x,0,z)@S(k))
    for x,z,n in((-7.8,1.6,9),(7.9,1.4,7),(-5.6,8.2,5),(5.4,8.4,6)):# paper stacks
        for i in range(n):bx(s,1.25,.10,.9,T(x+r.uniform(-.05,.05),.06+i*.105,z)@R('y',r.uniform(-7,7)),['#fffaf0','#f0e6d2'][i%2],r=.01)
def cetak(t):
    s=stat('cetak',_cetak);r=RS(6);last=max([0]+[t-h for h in HT if t>h]) if any(t>h for h in HT) else 9
    for x,y,z,q,n,c,v,o in((-9.2,8.2,-8.4,1.5,14,'#e0a23c',40,0),(-7.1,10.4,-8.5,1.0,9,'#c9764a',-62,10),(9.3,7.8,-8.4,1.6,15,'#c9764a',-37,0),(7.3,10.3,-8.5,1.05,10,'#e0a23c',56,8),(3.5,12.3,-8.5,1.25,12,'#6d8792',-46,0),(-3.4,12.4,-8.5,1.2,12,'#6d8792',47,0)):inst(s,f'gir{q}{c}',lambda:_gir(n,q,c),T(x,y,z)@R('z',v*t+o))
    m=Mesh()
    for i in range(27):m.add(cyl(.24,2.3,.03,10),T(-9.1+i*.70,1.42,-1.0)@R('x',90)@R('y',-(t*170+i*15)),'#d3dcdd' if i%2 else '#b4c1c4')
    s.add(m,FL);m=Mesh()
    for i in range(18):# bubbles in the tanks
        x=XS[i%3]+.6*math.sin(i*2.4);u=(t*r.uniform(.3,.7)+r.rand())%1;m.add(sph(r.uniform(.07,.16),8),T(x,.7+2.3*u,-5.02+.02*i%.1),shade(INKS[i%3],1.5))
    s.add(m,{**FL,'emis':.35,'nosh':1})
    A,B=(-9.8,14.0,-2.2),(9.8,14.2,-2.8);lampiontali(s,A,B,0,t,('#fff',),1.6);n=14;F=Mesh()
    for i in range(n):u=(i+.5)/n;c=np.array(A)+(np.array(B)-np.array(A))*u;c[1]-=6.4*u*(1-u)+.16;w=.12*angin(t,c[0]);F.add(sph(.17,10,1.2),T(c[0]+w,c[1]-.1,c[2]),'#ffe9a8')
    s.add(F,{**FL,'emis':1.6,'nosh':1})
    # neon sign on chains
    a=2.2*angin(t*.7,1,2)+sum(pegas(t,h,2.2,8,2.4) for h in HT);M=T(0,14.2,1.1)@R('x',a)@T(0,-3.0,0)
    for x in(-2.9,2.9):tiang(s,(M@np.array([x,3.0,0,1]))[:3],(M@np.array([x,1.0,0,1]))[:3],.05,'#3e5a68')
    s.add(one(box(7.0,1.9,.32,.2,2),'#24404c'),FL,M);s.add(one(tube((lambda q:[(x,y,.2) for x,y in np.vstack([q,q[:1]])])(rrect(6.7,1.62,.3)),.06,6),'#ffd34a'),{**FL,'emis':1.3,'nosh':1},M);fk=.25 if .28<t<.34 or .42<t<.46 or t<.16 else 1.;s.add(one(text3d('TOP CARD',.86,.18),'#fff6d8'),{**FL,'emis':.10+1.05*fk},M@T(0,0,.17))
    if t>MEW-.1:# confetti for the reveal
        q=RS(8);m=Mesh()
        for i in range(90):u=t-MEW+.1;x=q.uniform(-5.4,5.4);y=1.5+9*u*q.uniform(.6,1.1)-5.2*u*u+q.uniform(0,3);m.add(box(.20,.12,.02,.005,1),T(x+.4*math.sin(u*5+i),y,q.uniform(.6,4))@R('y',u*400*q.uniform(.5,1.5)+i*30)@R('x',u*300+i*50),(*INKS,'#ffd34a','#ffffff')[i%5])
        s.add(m,{**FL,'emis':.3,'nosh':1})
    for i,(x,h) in enumerate(zip(XS,HT)):# press falls, holds, lifts; the sheet comes out inked
        u=t-h;top=6.5;y=top if u<-.34 else top*(1-((u+.34)/.34)**2.4) if u<0 else 0 if u<.09 else top*sm(u,.09,.36);wd=-.35*sm(u,-.62,-.36)*(u<-.0) ;y+=(-wd)*(u<-.30)
        q=pencet(t,h,.10,18,7) if u>0 else S(1/math.sqrt(1.05),1.05,1) if -.24<u<0 else S(1);inst(s,'kepala'+str(i),lambda:_kepala(INKS[i]),T(x,1.42+y,-.42)@q)
        j=max([0.]+[pegas(t,g,.10*math.exp(-abs(XS[k]-x)*.12),22,6) for k,g in enumerate(HT)]) if u<0 else 0;jm=POP((t-MEW+.02)/.5,1.8) if t>MEW-.02 else 0
        kartu(s,'MEW|'+('MERAH','HIJAU','BIRU')[i],4.15,T(x*(1-.10*jm),1.44+2.08+j+1.75*jm,.05+(0 if u<0 else 1.0*sm(u,.10,.34))+1.0*jm)@R('z',(5,0,-5)[i]*jm)@R('y',(7,0,-7)[i]*jm+(pegas(t,h+.16,7,12,4))),INKS[i],'#ffffff',polos=1 if u<=0 else 0,emis=.60)
        m=ledak(t,h,40,20+i,(x,2.2,.55),(INKS[i],shade(INKS[i],1.3),'#ffffff'),6.0,11,.13,.8)
        if m:s.add(m,{**FL,'emis':.3,'nosh':1})
    m=Mesh()
    for i in range(20):# loose sheets drift through the light
        u=(t*r.uniform(.05,.11)+r.rand())%1;m.add(box(.62,.86,.015,.004,1),T(r.uniform(-9,9)+1.2*math.sin(t*1.1+i),13-12*u,r.uniform(-6,-2.6))@R('x',70+30*math.sin(t*2.1+i))@R('y',t*60+i*50)@R('z',30*math.sin(t*1.7+i*2)),'#fffaf0' if i%4 else INKS[i%3])
    s.add(m,{**FL,'emis':.2})
    pal=dict(SIANG,key=(-.50,.70,.52),kc=(1.72,1.48,1.10),sky=(.78,.74,.72),gnd=(.52,.42,.32),bg0=(1,.9,.7),bg1=(1,.9,.7),fog=lin('#ffe6bd'),fogd=.012,fog0=15,center=(0,5,-1),rad=15,expo=.66,sat=1.08,ao=.6,soft=4,bias=.04,pts=[(0,6.2,5.0,.55,.48,.36,5)])
    dust=np.r_[debu(130,6,((-9,1,-7),(9,13,6)),t,(.85,.70,.42),.020,(.12,-.10,.08)),kabut(8,3,((-10,0,-8),(10,1.5,-3)),t,(.030,.026,.018),2.2,.3)]
    f=.17+.02*math.sin(t*.9);bm=[]
    for x in(-6.4,.2,6.6):bm.append((((x-1.9,11.6,-8.6),(x+1.9,11.6,-8.6),(x+6.4,.1,3.2),(x+1.4,.1,3.2)),(1.0*f,.80*f,.46*f)))
    return s,pal,dict(dust=dust,beams=bm,rim=((.50,.42,.28),1,-.55,22),aper=5)
CT=jalur([(0,(6.4,12.6,13.2),(-.6,10.6,0),62,6),(.8,(2.6,11.2,15.6),(0,10.2,0),58,2),(1.5,(.3,9.6,16.2),(0,9.7,0),56,0),(2.05,(-3.0,6.2,10.4),(-3.7,4.4,-.4),55,-3),(2.5,(-3.3,3.2,9.0),(-3.75,3.8,-.4),53,-1),(3.12,(-3.5,3.0,8.6),(-3.72,3.8,-.4),53,-.5),(3.40,(-.2,2.8,9.0),(0,3.8,-.4),53,.6),(3.98,(.1,2.9,8.6),(.03,3.8,-.4),53,.2),(4.26,(3.4,2.9,9.0),(3.72,3.8,-.4),53,-.5),(4.93,(3.6,3.0,8.6),(3.75,3.8,-.4),53,0),(5.4,(.9,2.3,17.2),(0,4.6,0),58,1),(6.4,(-.5,2.7,18.0),(0,4.8,0),56,-.4)])
