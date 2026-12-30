import sys,math,numpy as np
import foil
from mesin import *
from PIL import Image,ImageDraw,ImageFont
from foil import kartu
foil.ASLI.update({k:k for k in('k151','k151jp','kbase','kdark','abra','alakazam')})
JPF=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',220,index=0)
MT={'metal':.85,'rough':.2,'spec':1.}
def teks(s,t,size,M,col,edge='#2a1a20',maxw=7.2,fnt=None,h=.45,emis=.45):
    g=text3d(t,size,h,fnt);w=np.ptp(g[0][:,0]);k=min(1,maxw/w)
    s.add(one(g,col),{**FL,'emis':emis},M@S(k,k,1))
def sendok(s,M,bend=0.,col='#dfe4ee'):
    u=np.linspace(0,1,30);Y=-4.2+6*u;q=np.clip(u-.4,0,1)**2;p=np.c_[bend*q*7,Y-abs(bend)*q*4,0*u]
    s.add(one(tube(p,.2+.1*np.cos(u*np.pi)**2,14),col),MT,M)
    d=p[-1]-p[-4];d=d/np.linalg.norm(d);a=-math.degrees(math.atan2(d[0],d[1]))
    s.add(one(sph(1,24),col),MT,M@T(*(p[-1]+d*1.2))@R('z',a)@S(1,1.45,.34));s.add(one(sph(.4,14),col),MT,M@T(0,-4.2,0)@S(1,1.5,.8))
def sky(n,a,b,c,sun=(.6,.3),sc='#ffe6a8',aw='#ffffff',td='#b9cfe0',ray=None,k=16,disc=1.):
    return dict(bgtex=langitan(n,a,b,c,sun,sc,awan=aw,teduh=td,k=k,seed=3,ray=ray,disc=disc),bgsc=.24,bgu=.5,bgv=0.,bggain=1.)
def pal(bg,fog,**k):
    d=dict(SIANG,key=(.55,.6,.58),kc=(1.7,1.4,1.05),sky=(.52,.60,.76),gnd=(.34,.32,.36),rim=(-.4,.35,-.85),rc=(.3,.32,.34),bias=.05,fog=lin(fog),fogd=.014,fog0=16,center=(0,3,-4),rad=24,expo=.72,sat=1.08,ao=.55,soft=4);d.update(bg);d.update(k);return d
def lantai(s,n,c1,c2,y=0,seed=2,w=70,d=80):
    s.add(one(flatq(w,d,8.)),{**FL,'tex':tnoise(n,c1,c2,60,(20,70),seed)},T(0,y,-20))
def podium(s,z,c1,c2,trim):
    for i,(q,h,y) in enumerate(((3.5,.6,.3),(2.9,.5,.85),(2.3,.45,1.32))):s.add(one(cyl(q,h,.08,40),c1 if i%2==0 else c2),FL,T(0,y,z))
    s.add(one(torus(2.32,.09,44,8),trim),{**FL,'emis':.5},T(0,1.55,z))
CAM=lambda ex=0,ey=4.5,ez=16,ty=4.8,fov=52,roll=0,tx=0:(np.array((ex,ey,ez),float),np.array((tx,ty,0),float),fov,roll)
# ---- A. magic theatre: your name and move
def A(t):
    s=Scene();lantai(s,'kayu','#7a3f2a','#a8623a')
    for sg in(-1,1):
        for i in range(5):kain(s,T(sg*(4.6+i*1.25),13.5,-3-i*.5),1.5,13.6,t+i,'#b0232f' if i%2 else '#8c1a2c',i*1.3,'top',.22,7,14,col2='#ffc53d')
        for j,z in enumerate((-7,-12,-17)):
            s.add(one(cyl(.6,12,.1,20),'#e8d3a8'),FL,T(sg*(6.2-j*.3),6,z));s.add(one(sph(.9,20),'#ffc53d'),{**FL,'emis':.3},T(sg*(6.2-j*.3),12.4,z))
    for i in range(11):
        a=math.pi*i/10;p=(math.cos(a)*5.6,6.4+math.sin(a)*5.6,-7.5);s.add(one(sph(.3,14),'#fff3b0'),{**FL,'emis':1.3},T(*p))
    s.add(one(tube([(math.cos(a)*5.6,6.4+math.sin(a)*5.6,-7.8) for a in np.linspace(0,math.pi,30)],.45,10),'#c8323c'),FL)
    podium(s,0,'#5a2350','#7a3470','#ffc53d')
    kartu(s,'kbase',5.6,T(0,4.55,.2)@R('y',-9)@R('z',2))
    sendok(s,T(-3.7,2.7,2.4)@R('z',14)@S(.62),.28);sendok(s,T(3.8,2.9,1.6)@R('z',-18)@S(.66),-.3)
    teks(s,'NAMA KAMU',1.25,T(0,10.2,-1),'#fff3d6');teks(s,'JADI POKÉMON?',1.0,T(0,8.6,-1),'#ffcf3d')
    for i in range(14):
        x=-7+i*1.05;s.add(one(sph(.55,14),'#2a1020'),FL,T(x,.2+.15*math.sin(i*2),7.2))
    konfeti(s,t,30,((-5,5),(2,11),(-6,-2)),4,('#ffd34a','#fff1d6','#ff6f6f'))
    e=dict(dust=debu(120,3,((-6,1,-10),(6,12,6)),t,(.9,.7,.35),.03),aper=5,rim=((.7,.45,.25),1,-.5,24),beams=[([(-5,14,-2),(-3.4,14,-2),(2.6,1.4,1),(-2.6,1.4,1)],(.16,.12,.07)),([(3.4,14,-2),(5,14,-2),(2.6,1.4,1),(-2.6,1.4,1)],(.14,.10,.10))])
    l=pal(sky('kdA','#1a0620','#4a0f3a','#a8324a',(.5,.3),'#ffd9a0','#6a1a48','#3a0c30',disc=0.),'#4a1030',kc=(2.0,1.55,1.15),sky=(.46,.30,.46),pts=[(0,9,3,1.4,1.0,.6,9),(0,2.4,3,.9,.4,.7,6)])
    return s,l,e,CAM(-1.6,3.6,15.6,5.3,54,-1.5),'Imagine your name and signature\nmove becoming a Pokémon.',None
# ---- B. psychic sky valley
def B(t):
    s=Scene()
    for x,y,z,k,sd in((0,-.6,0,(4.4,1.8,3.4),1),(-7.5,3.2,-10,(2.6,1.5,2.2),2),(8,5.4,-13,(3,1.7,2.4),3),(-6,9.8,-22,(2.2,1.3,2),4),(6,-1.5,6,(2,1,1.8),5),(-6.2,-1.2,7,(1.8,1,1.6),2)):
        bongkah(s,T(x,y,z),k,sd,'#4b2f8c','#8a6ad0','#5fd8b0')
        if z<-5:sendok(s,T(x,y+k[1]+3,z)@R('z',10*math.sin(sd))@S(.8),.35*(-1)**sd);airterjun(s,T(x+k[0]*.4,y-7,z+k[2]*.8),.8,7,t+sd,'#8ff4ff','#ffffff','#5ac8f0')
    for x,z,h,c in((-3.4,1,2.2,'#8ff4ff'),(3.5,.6,2.8,'#ff8fd0'),(-2.8,2.6,1.2,'#ff8fd0'),(2.9,2.7,1.0,'#8ff4ff')):kristal(s,T(x,.7,z),h,c,int(h*7))
    podium(s,0,'#6a4ab8','#8f6ee0','#8ff4ff')
    for i,(r,c) in enumerate(((4.1,'#ff8fd0'),(5.3,'#8ff4ff'),(6.6,'#c9a0ff'))):s.add(one(torus(r,.08,70,8),c),{**FL,'emis':1.0,'nosh':1},T(0,4.9,-2-i)@R('x',90))
    kartu(s,'k151',6.2,T(0,4.9,.4)@R('y',11)@R('z',-2))
    for i in range(6):
        a=i*math.pi/3+.4;sendok(s,T(math.cos(a)*5.4,5+math.sin(a)*5.6,-3.5)@R('z',math.degrees(a)*.7)@S(.42),.3)
    teks(s,'KADABRA',1.7,T(0,10.3,-.5),'#ffe05a','#3a1a60')
    gunung(s,T(0,-9,-46),3,100,20,'#6a4ab0','#b08ae0','#fff0fa')
    for i,(x,y,z) in enumerate(((-9,0,-18),(10,1.5,-24),(-3,-3,-30),(5,11,-34))):awan3(s,T(x,y,z),1.8,i,'#c89ae8','#ffe0f4')
    e=dict(dust=debu(160,5,((-7,0,-12),(7,13,7)),t,(.55,.45,.95),.035),aper=5,rim=((.55,.75,.9),-1,-.55,24),ray=((1.0,.6,.8),(12,22,-60),.14,.25))
    l=pal(sky('kdB','#2a1470','#8a4ac0','#ffb0c8',(.64,.27),'#fff0d0','#ffd8ee','#c884d0',ray=11),'#c8a0e0',kc=(1.55,1.25,1.4),pts=[(0,2,3.5,.6,.9,1.3,7)])
    return s,l,e,CAM(2.4,2.4,15.2,5.4,55,2.5),'My name is Kadabra.','Kadabra 064/165 (151)'
# ---- C. Japanese shrine night
def C(t):
    s=Scene();lantai(s,'batu','#1f3350','#35557a')
    for i in range(9):bx(s,9-i*.25,.45,1.3,T(0,.22+i*.45,-6-i*1.3),'#4a5f86' if i%2 else '#3c4f74')
    def torii(z,y,k):
        for sg in(-1,1):s.add(one(cyl(.42,11,.08,18),'#e0432f'),FL,T(sg*4.2*k,y+5.5*k,z)@S(k));s.add(one(cyl(.6,.8,.1,18),'#2a2030'),FL,T(sg*4.2*k,y+.4,z)@S(k))
        bx(s,11.4*k,.9*k,1.1,T(0,y+11.1*k,z),'#2a2030');bx(s,10.6*k,.6*k,1,T(0,y+10.4*k,z),'#e0432f');bx(s,9.4*k,.55*k,.8,T(0,y+8.6*k,z),'#e0432f')
    torii(-1.2,0,.98);torii(-9,2.6,.8);torii(-15,4.6,.66)
    bx(s,6.6,1.9,.5,T(0,9.55,-.6),'#141024',r=.15);teks(s,'ユンゲラー',1.3,T(0,9.55,-.2),'#7ff8ea',maxw=5.9,fnt=JPF,h=.2,emis=1.2)
    for sg in(-1,1):
        for i,z in enumerate((3.5,-1,-6,-11)):
            x=sg*(5.3+.5*(i%2));s.add(one(box(.5,2.2,.5,.1),'#6a7a96'),FL,T(x,1.1+i*.8,z));s.add(one(box(1.0,.9,1.0,.15),'#ffcf7a'),{**FL,'emis':1.1},T(x,2.6+i*.8,z));s.add(one(lathe([(1.0,0),(.2,.6),(0,.7)],4),'#4a5570'),FL,T(x,3.05+i*.8,z)@R('y',45))
        for i,z in enumerate((-5,-12,-19)):pohon(s,T(sg*(8+i*.4),i*1.5,z),1.7,t,i,'#d0567f','#ffa8c8')
        lampiontali(s,(sg*6.5,9,2),(sg*4.6,7.6,-7),4,t,('#ff5a4a','#ffb23c'),.7,.85)
    podium(s,1.2,'#3c4f74','#4a5f86','#e0432f')
    kartu(s,'k151jp',5.0,T(0,4.25,1.4)@R('y',-8))
    q=RS(9);m=Mesh()
    for i in range(170):
        x,y,z=q.uniform(-7,7),q.uniform(0,14),q.uniform(-9,6);m.add(tube([(x,y,z),(x-.1,y-q.uniform(.3,.8),z)],.012,4),None,'#bfe0ff')
    s.add(m,{**FL,'emis':.6,'nosh':1})
    gunung(s,T(-4,0,-50),7,120,34,'#1c3560','#40649a','#cfe6ff')
    e=dict(dust=np.r_[kabut(14,2,((-8,0,-20),(8,2,-3)),t,(.04,.07,.11),1.8),debu(90,6,((-7,1,-8),(7,11,6)),t,(.9,.55,.6),.04)],aper=5,rim=((.25,.6,.75),-1,-.55,24))
    l=pal(sky('kdC','#050c2c','#123a6c','#3f86a8',(.74,.22),'#e8f6ff','#2a5080','#183660',disc=1.),'#1d4a70',key=(.4,.75,.5),kc=(.85,1.0,1.45),sky=(.34,.45,.70),gnd=(.16,.18,.30),expo=.80,pts=[(-4,3,3,2.2,1.2,.5,8),(4,4,-2,2.0,1.0,.5,8),(0,9,2,.3,1.0,1.0,5)])
    return s,l,e,CAM(0,2.2,16.4,5.6,54),'In Japan,\nthey call me Yungerer.','Yungerer (JP 151)'
# ---- D. mountaintop court
def D(t):
    s=Scene();lantai(s,'marmer','#d9cbb0','#f4ead4',0,3,30,40)
    for i in range(4):bx(s,13-i*1.4,.55,4-i*.5,T(0,.27+i*.55,-9),'#efe2c4' if i%2 else '#d9c8a4')
    for sg in(-1,1):
        for j,z in enumerate((-2,-8,-14)):
            x=sg*(5.2+.2*j);s.add(one(lathe([(.85,0),(.72,.5),(.58,.8),(.5,9),(.75,9.4),(.9,10)],14,sharp=20),'#f6ecd8'),FL,T(x,0,z));bx(s,2,.5,2,T(x,10.3,z),'#d9b86a')
        kain(s,T(sg*4.6,9.6,-1.4),1.3,5.4,t,'#1f6f5a',sg,'top',.18,6,11,col2='#ffc53d',tail=.12)
    bx(s,13.4,1.2,2.4,T(0,11.2,-14),'#e6d5b0');s.add(one(prism(np.array([(-7,0),(7,0),(0,3.4)],float),1.4),'#f6ecd8'),FL,T(0,11.8,-14.7))
    # gavel + block
    s.add(one(cyl(1.25,.6,.1,30),'#6a3420'),FL,T(3.1,.3,3.4));M=T(3.1,1.75,3.4)@R('z',24)
    s.add(one(cyl(.72,2.2,.15,24),'#8a4a28'),FL,M@T(1.1,0,0)@R('z',90));s.add(one(cyl(.17,3.2,.05,12),'#a8643a'),FL,M@T(0,.6,0)@R('z',8))
    teks(s,'2000',2.6,T(0,11.5,-3),'#ffd34a',h=.9);bx(s,6.6,1.25,.4,T(0,9.15,-1.3),'#3a1a30',r=.15);teks(s,'GELLER vs NINTENDO',.72,T(0,9.15,-.9),'#fff3d6',maxw=6,h=.15)
    podium(s,0,'#8c2432','#a83240','#ffc53d')
    kartu(s,'kdark',5.4,T(0,4.45,.3)@R('y',10)@R('z',-3))
    q=RS(4)
    for i in range(16):
        x,y,z=q.uniform(-5.5,5.5),q.uniform(1.5,11),q.uniform(-7,-2);bx(s,.9,1.2,.04,T(x,y,z)@R('x',q.uniform(-60,60))@R('z',q.uniform(-60,60)),'#fff8e8',r=.01)
    for i,(x,y,z) in enumerate(((-10,-1,-20),(9,0,-18),(-6,3,-34),(11,6,-36),(0,-2,-28))):awan3(s,T(x,y,z),2.2,i,'#e89a5a','#ffe6c0')
    gunung(s,T(0,-6,-55),5,120,26,'#7a3a58','#c8704a','#fff0d8')
    e=dict(dust=debu(130,8,((-6,0,-10),(6,12,6)),t,(.95,.7,.3),.03),aper=5,rim=((.8,.55,.2),1,-.5,26),ray=((1.0,.7,.3),(-14,20,-60),.16,.25))
    l=pal(sky('kdD','#4a1c52','#c8503c','#ffcf6a',(.32,.28),'#fff0b0','#ffd9a0','#c86a48',ray=13),'#f0b878',key=(-.6,.6,.55),kc=(2.0,1.45,.85))
    return s,l,e,CAM(-2.2,1.6,15.4,6.1,58,-2.5),'In 2000,\nGeller sued Nintendo.','Dark Kadabra (Team Rocket 39/82)'
# ---- E. desert of lost years
def Ee(t):
    s=Scene();s.add(one(plane(90,90,70,70,lambda x,z:.55*np.sin(x*.25+z*.13)*np.sin(z*.21)*np.clip(np.hypot(x,z+15)/9-.4,0,1.6)),'#e9a860'),FL,T(0,0,-15))
    def jam(M,k):
        for y in(0,5.2):s.add(one(cyl(1.7,.35,.08,30),'#7a4a34'),FL,M@T(0,y*1,0))
        for a in range(3):
            q=a*2.094+.5;s.add(one(cyl(.12,5.2,.03,10),'#a8713f'),FL,M@T(math.cos(q)*1.45,2.6,math.sin(q)*1.45))
        s.glass(one(lathe([(1.25,.2),(1.2,1.2),(.18,2.6),(1.2,4),(1.25,5)],28),'#bfeaf0'),dict(spec=1.),M) if False else None
        s.add(one(lathe([(1.15,.18),(.55,1.3),(0,1.9)],24),'#ffd98a'),FL,M);s.add(one(lathe([(.04,1.8),(.12,2.6),(1.05,3.9),(0,3.9)],24),'#ffd98a'),FL,M);s.add(one(tube([(0,1.9,0),(0,2.7,0)],.05,6),'#ffd98a'),FL,M)
        for y in(1.0,4.3):s.add(one(torus(1.2,.06,30,6),'#8fe0e8'),{**FL,'emis':.4},M@T(0,y,0))
    jam(T(-5.6,0,-5)@S(1.45),1);jam(T(6.2,-.3,-12)@R('z',-9)@S(1.6),1);jam(T(-8,0,-22)@R('z',12)@S(1.9),1)
    bx(s,4.9,6.5,.4,T(0,4.6,-.5),'#2f4f7a',r=.2);bx(s,4.1,5.7,.15,T(0,4.6,-.27),'#16243c',r=.1)
    for i in range(9):
        bx(s,.28,.09,.06,T(-1.6+i*.4,7.15,-.15),'#fff3d6');bx(s,.28,.09,.06,T(-1.6+i*.4,2.05,-.15),'#fff3d6')
    for i in range(12):
        for x in(-1.8,1.8):bx(s,.09,.28,.06,T(x,2.45+i*.39,-.15),'#fff3d6')
    teks(s,'?',2.6,T(0,4.6,0),'#fff3d6',emis=.6)
    q=RS(12);m=Mesh()
    for i in range(240):
        u=q.rand()**1.6;m.add(box(.17,.17,.03,.01,1),T(1.8+u*6+q.uniform(-.6,.6),4+u*5+q.uniform(-2,2)*(1-u*.4),q.uniform(-.3,2))@R('x',q.uniform(0,180))@R('z',q.uniform(0,180)),['#c9a0e8','#8a6ab8','#ffd34a','#e0c0f0'][i%4])
    s.add(m,{**FL,'emis':.3,'nosh':1})
    kartu(s,'abra',2.9,T(-2.35,2.1,2.4)@R('y',20)@R('z',5));kartu(s,'alakazam',2.9,T(2.6,2.1,2.4)@R('y',-20)@R('z',-5))
    teks(s,'HILANG.',1.7,T(0,10.0,-1),'#fff3d6')
    for x,z in((-9,-30),(2,-36),(11,-28)):tebing2(s,T(x,-1,z),int(x+20),7,9,3,'#a8503c','#e08a50')
    gunung(s,T(0,0,-60),9,130,20,'#6a4a78','#c87a70')
    e=dict(dust=np.r_[debu(150,11,((-8,0,-8),(8,9,8)),t*1.6,(.95,.65,.35),.03,(.9,.1,.1))],aper=5,rim=((.9,.6,.35),1,-.45,28))
    l=pal(sky('kdE','#0f4a6a','#4aa0a8','#ffc888',(.78,.36),'#fff0c0','#fff0dc','#e8a880'),'#f0b890',key=(.75,.42,.5),kc=(2.0,1.45,.9))
    return s,l,e,CAM(1.2,6.4,15.8,4.9,53,2),'Me? Gone.',None
# ---- F. comeback festival
def F(t):
    s=Scene();lantai(s,'rumput','#3f9f62','#7cd070')
    for i in range(20):bx(s,3.4,.12,1.2,T(0,.08,9-i*1.35),['#ffd98a','#fff1d6','#ffc23c'][i%3])
    gerbang(s,T(0,0,-3.2),9.6,9.6,['2023','SET 151'],'#7a3fc4','#ff6f8a',('#ffffff','#ffe05a'),'#ffc23c',board=3.2)
    podium(s,0,'#ffc23c','#ff8a5a','#ffffff')
    kartu(s,'k151',6.0,T(0,4.8,.5)@R('y',-7))
    for sg in(-1,1):
        for i,z in enumerate((2,-6,-13)):
            x=sg*(6+i*.5);tiang(s,(x,0,z),(x,9,z),.1,'#7a4a34');kain(s,T(x-sg*.7,8.8,z),1.3,3.4,t+i,['#ff6f55','#2aa3b3','#ffd34a'][i],i,'top',.3,7,10,col2='#fff1d6',tail=.14)
            pohon(s,T(sg*(8.5+i),0,z-2),1.6,t,i,'#2f8f78','#7ccf8a')
            sendok(s,T(sg*(4.9+.2*i),2.6,z+1)@R('z',-sg*12)@S(.6),-sg*.06)
        umbul(s,(sg*9,11,-2),(sg*1,12.6,-7),9,('#ff7a5c','#ffd34a','#fff1d6','#2aa3b3'),t,1.0,.55)
    for k,(x,y,z,c) in enumerate(((-6,11,-16,'#ffd34a'),(6.5,13,-18,'#ff6f8a'),(-1,15.5,-22,'#8ff4ff'),(8,7,-20,'#c9ff57'))):
        m=Mesh()
        for i in range(22):
            a=i*math.tau/22;m.add(tube([(math.cos(a)*.7,math.sin(a)*.7,0),(math.cos(a)*(2+.5*(i%2)),math.sin(a)*(2+.5*(i%2))-.2,0)],[.11,.02],5),None,c)
        s.add(m,{**FL,'emis':1.1,'nosh':1},T(x,y,z))
    konfeti(s,t,110,((-6,6),(1,13),(-6,3)),6,('#ff7a4d','#ffd34a','#3fb6c8','#ffffff','#ff8fb0'))
    for i,(x,y,z) in enumerate(((-12,6,-30),(10,9,-34),(2,3,-40))):awan3(s,T(x,y,z),2,i,'#cfe6f4','#ffffff')
    gunung(s,T(0,0,-55),11,120,24,'#3f88b0','#8fd0cc','#ffffff')
    e=dict(dust=debu(90,13,((-6,0,-8),(6,11,7)),t,(.95,.85,.5),.035),aper=4.5,rim=((.7,.6,.35),1,-.5,24),ray=((1.0,.8,.4),(10,24,-60),.13,.22))
    l=pal(sky('kdF','#1457c8','#4f9cf0','#ffe2b0',(.62,.26),'#fff6d0'),'#bfe4f0',kc=(1.8,1.55,1.2),expo=.70)
    return s,l,e,CAM(0,1.5,17,6.0,56),'In 2023, Kadabra returned\nin set 151.','Kadabra 064/165 (151)'
if __name__=='__main__':
    W,H=540,960
    lg=Image.open(__import__('paths').KIT+'/assets/07_kard_logo.png').convert('RGBA');lg=lg.crop(lg.getbbox());w=185;lg=lg.resize((w,lg.height*w//lg.width),Image.LANCZOS)
    for n in sys.argv[1:]:
        fn=Ee if n=='E' else globals()[n];t=1.7;foil.NOW[0]=t;s,l,e,cam,cap,lab=fn(t);im,_=gambar(s,cam,l,t,W=W,H=H,ss=2,**e)
        o=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(o)
        if lab:
            q=font(20);x=q.getlength(lab)/2+12;d.rounded_rectangle((W/2-x,H*.132-16,W/2+x,H*.132+16),9,fill=(16,14,22,150));d.text((W/2,H*.132),lab,font=q,fill=(255,232,150,255),anchor='mm')
        d.multiline_text((W/2,H*.85),cap,font=font(28),fill=(255,255,255,255),anchor='mm',align='center',spacing=7)
        o.alpha_composite(lg,((W-w)//2,int(H*.0781)-lg.height//2));a=np.array(o);sh=np.minimum(255,cv2.GaussianBlur(np.roll(a[...,3],2,0),(0,0),4).astype(int)*2)/255*.8;x=im*(1-sh[...,None]);al=a[...,3:]/255;x=x*(1-al)+a[...,:3]*al
        Image.fromarray(x.astype(np.uint8)).save(f'st/{n}.jpg',quality=93);print(n,flush=True)
