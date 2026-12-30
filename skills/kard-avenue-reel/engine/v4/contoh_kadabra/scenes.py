"""all scenes after the approved opening"""
import sys,math,os,numpy as np,cv2
from anim import *
from timeline import M,END,kad
import impact as IM
import foil,mesin
for n in('ksky','kdark','abra','alakazam','dpabra','dpala','k151jp','k151','kbase','xya','xym','xyf'): foil.ASLI[n]=n
MIX=lambda a,b,w: tuple(np.array(a,float)*(1-w)+np.array(b,float)*w)
def lantai_(s,n,c1,c2,y=0,rough=.45,uv=40.):
    P,N,U,I=plane(500,420,60,60,uv=uv); s.add(one((P,N,U,I)),{**FL,'tex':tnoise(n,c1,c2,60,(20,70),len(n)),'rough':rough,'spec':.5},T(0,y,-180))
def cahaya(name,top,mid,hor,fog,kc=(2.0,1.6,1.1),sk=(.3,.34,.5),fogd=.0085,fog0=26,pts=(),**k):
    return pal(sky(name+'n',top,mid,hor,None,'#fff0d0',mid,hor,disc=0.,k=k.pop('awan',0)),fog,kc=kc,sky=sk,fogd=fogd,fog0=fog0,ao=.85,soft=6,hatch=.35,pts=list(pts),**k)
def fx(t,col,seed=3,rim=(.7,.6,.9),bloom=.2,extra=None,aper=3.4):
    d=np.r_[debu(180,seed,((-8,0,-12),(8,15,8)),t,col,.028),debu(220,seed+5,((-60,3,-150),(60,60,-40)),t,col,.14)]
    if extra is not None: d=np.r_[d,extra]
    return dict(dust=d,aper=aper,rim=(rim,1,-.5,24),bloom=bloom)
def kam(a,b,u):
    u=sm(u,0,1); (e0,t0,f0,r0),(e1,t1,f1,r1)=a,b
    return (np.array(e0,float)*(1-u)+np.array(e1,float)*u,np.array(t0,float)*(1-u)+np.array(t1,float)*u,f0*(1-u)+f1*u,r0*(1-u)+r1*u)
def kartu_(s,n,h,x,y,z,ry=0,rz=0): kartu(s,n,h,T(x,y,z)@R('y',ry)@R('z',rz))
def cin(s,c,r,col,a=1.,th=.1): cincin(s,c,r,col,th*max(0,a),90)
def gunung2(s,c1,c2,h=40,z=-180):
    for sg in(-1,1): gunung(s,T(sg*110,-2,z),3+sg,170,h*1.3,c1,c2,d=40)
    gunung(s,T(0,-3,z-50),9,460,h,c1,c2,d=50)
# ---------------- Japan: lanterns, pipe torii, old TVs
def jepang(t,u,card=True):
    s=Scene(); lantai_(s,'jpf','#06181c','#10343a',0,.25)
    for j in range(16):
        z=2-j*7
        for sg in(-1,1):
            x=sg*(6.2+.3*math.sin(j)); sw=.25*math.sin(t*1.6+j)
            tiang(s,(x,0,z),(x,7,z),.16,'#8a1c22')
            s.add(one(sph(.85,16,1.25),'#ff5a38'),{**FL,'emis':.75},T(x+sw,6.1,z)); s.add(one(cyl(.5,.2,.05,12),'#3a1014'),FL,T(x+sw,7.05,z))
    for j,z in enumerate((-16,-40,-70,-110)):
        k=1+j*.55
        for sg in(-1,1): s.add(one(cyl(.55*k,13*k,.08,16),'#c8262c'),FL,T(sg*7.5*k,0,z))
        bx(s,20*k,1.1*k,1.2*k,T(0,13*k,z),'#c8262c'); bx(s,22*k,.6*k,1.4*k,T(0,14*k,z),'#2a0a10'); bx(s,16*k,.6*k,.8*k,T(0,11*k,z),'#c8262c')
    q=RS(5)
    for i in range(26):
        sg=(-1)**i; tv(s,T(sg*q.uniform(9,40),q.uniform(1,22),q.uniform(-100,-8))@R('y',-sg*25)@R('z',q.uniform(-20,20))@S(q.uniform(.8,3)),i,t)
    cakram(s,(0,30,-200),20,'#bfe8e0',.8)
    gunung2(s,'#08242a','#15484c',46)
    for i in range(3): cin(s,(0,5.4,-4),((t*.5+i/3)%1)*14,'#8ff0d0',1-((t*.5+i/3)%1),.07)
    if card: kartu_(s,'k151jp',6.4,0,5.0+.15*math.sin(t*1.4),.4,12*math.sin(t*.8+.6),-2)
    l=cahaya('jp','#020a10','#06222a','#1a5a5a','#0a2c34',(2.0,1.45,1.0),(.16,.36,.44),pts=[(-4,6,3,1.6,.5,.3,9),(4,6,3,1.6,.5,.3,9),(0,3,4,.3,.8,.8,6)])
    return s,l,fx(t,(.9,.55,.3),11,(.4,.9,.85))
# ---------------- the field of spoons (the illusionist)
def ladang(t,u,card=True):
    s=Scene(); lantai_(s,'sp_f','#100818','#241234',0,.2)
    wave=-12+u*75
    for j in range(1,16):
        z=3-j*j*.55-j*2.6
        for i in range(-6,7):
            if j<4 and abs(i)<2: continue
            x=i*4.2+(j%2)*2.1; d=(-z)+abs(x)*.4
            b=.6*sm(wave-d,0,7)
            sendok(s,T(x,3.6,z)@R('z',3*math.sin(t+i+j))@S(.85),b*(1 if x>=0 else -1),'#d8dce8')
    sendok(s,T(0,3.4+.2*math.sin(t*1.5),3.5)@R('y',18*math.sin(t*.7))@S(1.25),.7*sm(u,.45,1.0),'#eef0fa')
    for i in range(5): cin(s,(0,6,-30-i*14),9+i*3+((t*6)%6),'#b070ff',.8,.2)
    gunung2(s,'#1a0c2c','#402060',42)
    l=cahaya('spn','#04020a','#10061e','#3a1a60','#180a2c',(2.0,1.7,1.5),(.2,.16,.42),pts=[(0,8,6,.9,.8,1.4,10)])
    e=fx(t,(.7,.6,1.0),21,(.8,.5,1.0))
    e['beams']=[([(-3,18,-2),(-1.5,18,-2),(1.8,.5,3),(-.6,.5,3)],(.16,.13,.2)),([(1.5,18,-2),(3,18,-2),(.6,.5,3),(-1.8,.5,3)],(.12,.10,.18))]
    return s,l,e
# ---------------- Dark Kadabra art: yellow-green burst
def ledakan_latar(s,t,dim=0.):
    for i in range(30):
        a=i*12+t*4
        s.add(one(lathe([(0,0),(17,190),(0,190)],4),'#e8e83a' if i%2 else '#9ac82a'),{**FL,'emis':.42*(1-dim*.7),'nosh':1},T(0,9,-170-(i%2))@R('z',a))
    cakram(s,(0,9,-168),13,'#fff8a0',.8*(1-dim*.6))
    q=RS(77)
    for i in range(34):
        x=q.uniform(-70,70); y=q.uniform(-4,80); z=q.uniform(-150,-90)
        s.add(one(sph(q.uniform(2,6),14,.7),'#2c3c10'),FL,T(x,y+math.sin(t*.7+i),z))
def lampu_ledakan(fog='#3a4a0a'):
    return cahaya('burst','#1c2406','#5a6a10','#c8c830',fog,(2.1,1.7,.8),(.42,.46,.2),fogd=.006,pts=[(0,6,3,1.4,1.2,.4,8)])
def pilar_hukum(s,t):
    for j in range(9):
        z=-6-j*11
        for sg in(-1,1):
            x=sg*(9+j*.9); h=24+j*3
            s.add(one(cyl(1.3,h,.15,20),'#d8d0b8'),{**FL,'tex':t_plaster('#d8d0b8','mrm',True),'rough':.35},T(x,0,z))
            bx(s,4,1,4,T(x,h+.5,z),'#e8e0c8'); bx(s,4,1,4,T(x,.5,z),'#a89c80')
CAP_Y=9.4
def gugat(t,u,card=True):
    """the lawsuit: a tower of paper, and a seal slammed onto it"""
    s=Scene(); lantai_(s,'gg_f','#242a0c','#4a5214',0,.25)
    ledakan_latar(s,t); pilar_hukum(s,t)
    q=RS(8); y=0
    for i in range(16):
        bx(s,6.2,.22,4.6,T(q.uniform(-.25,.25),y+.12,.6)@R('y',q.uniform(-7,7)),'#f4ecd8' if i%3 else '#e0d4b4'); y+=.24
    for k in range(7): bx(s,4.4 if k else 3.0,.04,.16,T(0,y+.03,-.7+k*.45),'#6a6458')
    for i in range(70):
        a=q.uniform(0,6.28); rr=q.uniform(4,12); yy=(q.uniform(0,16)-t*q.uniform(1,2.4))%16
        bx(s,.9,.03,1.2,T(math.cos(a)*rr,yy,math.sin(a)*rr-4)@R('x',t*90+i*40)@R('z',i*57),'#efe6cc')
    f=min(1,max(0,(u-.34)/.14))**2.4; lift=sm(u,.05,.34)
    yy=y+.05+(3.6+lift*1.4)*(1-f)
    cap(s,T(0,yy,.6)@R('z',(1-f)*14))
    if u>.48:
        w=(u-.48)*2.2
        for i in range(3): cincin(s,(0,y+.1,.6),(w-i*.12)*16,'#ffffff',.14*max(0,1-w),0)
        s.add(one(cyl(1.9,.05,.01,48),'#c81824'),{**FL,'emis':.6},T(0,y+.02,.6))
    return s,lampu_ledakan(),fx(t,(1.0,.95,.4),31,(1.0,.9,.3))
def cap(s,M_):
    s.add(one(cyl(1.75,.9,.12,40),'#b01824'),{**FL,'rough':.3,'spec':.8},M_)
    s.add(one(cyl(1.85,.28,.06,40),'#ffc53d'),{'metal':.8,'rough':.25,'spec':1.},M_@T(0,.75,0))
    s.add(one(lathe([(0,0),(.95,0),(.5,.7),(.45,1.9),(1.0,2.5),(1.05,3.0),(.6,3.5),(0,3.6)],28),'#7a3c20'),{**FL,'tex':t_wood('#8a4a28','cap',3),'spec':.6},M_@T(0,1.0,0))
def meniru(t,u,card=True):
    s=Scene(); lantai_(s,'gg_f','#242a0c','#4a5214',0,.25)
    ledakan_latar(s,t)
    for sg in(-1,1):
        for j,z in enumerate((-1,-10,-22,-38,-58)):
            sendok(s,T(sg*(5.0+j*1.6),4+j*1.5,z)@R('z',-sg*(10+6*math.sin(t+j)))@S(.8+j*.35),sg*(.15+.45*sm(u,.45,.7)),'#e8e0c0')
    q=RS(9)
    for i in range(26):
        x=q.uniform(-12,12); z=q.uniform(-30,4); y=q.uniform(.3,1.0)
        bongkah(s,T(x if abs(x)>3 else x+6,y*.4,z),q.uniform(.3,1.0),i%5,'#3a4a10','#8a9a20')
    if card: kartu_(s,'kdark',6.3,0,4.9+.12*math.sin(t*1.5),.4,14*math.sin(t*.9),2)
    for i in range(3): cin(s,(0,5,-2),((t*.6+i/3)%1)*11,'#f8ff80',1-((t*.6+i/3)%1),.1)
    return s,lampu_ledakan(),fx(t,(1.0,.95,.4),33,(1.0,.9,.3))
# ---------------- Skyridge art: blue sky, standing stones, grass
def batu(s,x,z,h,w,tilt,seed):
    s.add(one(lathe([(0,0),(w,0),(w*.95,h*.55),(w*.55,h*.86),(0,h)],5),'#aab0c2'),{**FL,'rough':.7,'flat':1},T(x,0,z)@R('z',tilt)@R('y',seed*37)@S(1,1,.6))
def langit(t,u,card=True):
    s=Scene(); lantai_(s,'sk_f','#4a8a30','#7ab84a',0,.9,70.)
    for i,(x,z,h,w,a) in enumerate(((-9,-8,13,2.0,6),(9.5,-11,17,2.4,-5),(-14,-28,24,3.4,-3),(13,-34,21,3.0,8),(-6,-52,19,2.8,4),(8,-70,30,4.4,-6),(-24,-80,38,6,5),(30,-100,44,7,-4),(0,-130,40,7,2),(-48,-140,56,9,-5),(52,-160,60,10,6))): batu(s,x,z,h,w,a,i)
    q=RS(12)
    pts=np.c_[q.uniform(-16,16,500),np.zeros(500),q.uniform(-34,8,500)]; rumput(s,'sk_r',pts,.9,('#3f8a2a','#6ab83a','#98d050'),t)
    for i in range(10): awan3(s,T((q.uniform(-70,70)+t*1.2),q.uniform(20,55),q.uniform(-170,-80)),q.uniform(3,7),i,'#d8e8ff','#ffffff')
    sendok(s,T(3.3,3.8+.25*math.sin(t*1.4),2.2)@R('z',-12+4*math.sin(t))@R('y',20*math.sin(t*.8))@S(.72),0,'#eef2fa')
    if card: kartu_(s,'ksky',6.2,-.5,4.9+.1*math.sin(t*1.3),.2,10*math.sin(t*.7),-2)
    l=cahaya('skr','#2a6ac8','#6aa8e8','#d8ecff','#a8c8e8',(1.9,1.65,1.3),(.55,.66,.85),fogd=.005,fog0=40,awan=10)
    return s,l,fx(t,(.9,.95,.6),41,(.9,.95,1.0),.14)
# ---------------- the printing hall slows to a stop
def pabrik(t,u,card=True):
    s=Scene(); lantai_(s,'pb_f','#10141c','#1e2632',0,.3)
    pos=6*(u-u*u/2)*2.2
    for lane,(x,y) in enumerate(((0,1.6),(-9.5,3.4),(9.5,3.4),(-20,6),(20,6))):
        bx(s,4.6,.4,150,T(x,y,-66),'#232a36')
        for sg in(-1,1): bx(s,.3,.5,150,T(x+sg*2.45,y+.25,-66),'#c89a30')
        for j in range(int(y/1)+16):
            z=4-((j*8.5-pos*3*(1 if lane%2==0 else -1))%140)
            for sg in(-1,1): tiang(s,(x+sg*2.2,0,z),(x+sg*2.2,y,z),.14,'#4a5262')
        for j in range(9 if lane==0 else 7):
            z=3.5-((j*7.5-pos*5)%60)
            dead=(-z)>62*(1-sm(u,.15,.95))
            if lane==0 and card: kartu(s,'ksky',3.2,T(0,y+.3,z)@R('x',-78))
            elif lane: bx(s,2.4,.08,3.3,T(x,y+.28,z),'#6a6a78' if dead else '#ffd23a')
    for j in range(10):
        z=-4-j*13; off=u*11>(10-j)
        for x in(-14,0,14):
            bx(s,7,.4,.9,T(x,19+j*.3,z),'#1a1e28')
            s.add(one(box(6.4,.14,.6,.05),'#2a3040' if off else '#cfe8ff'),{**FL,'emis':0 if off else 1.1,'nosh':1},T(x,18.75+j*.3,z))
    for i,x in enumerate((-6.8,6.8)):
        for j,z in enumerate((-10,-30,-55)):
            s.add(one(cyl(2.6,2.2,.3,32),'#3a4456'),{**FL,'rough':.4},T(x,9,z-i*4)@R('x',90))
            for k in range(8): bx(s,.5,4.8,.5,T(x,9,z-i*4+1.3)@R('z',k*22.5+pos*40),'#8a94a8')
    d=sm(u,.5,1.0)
    l=cahaya('pbk','#04060c','#0c1220','#243048','#0e1422',MIX((1.8,1.6,1.4),(.7,.8,1.1),d),MIX((.3,.36,.52),(.12,.15,.28),d),pts=[(0,5,4,1.3*(1-d),1.1*(1-d),.6,8)])
    return s,l,fx(t,(.6,.7,.95),51,(.6,.75,1.0))
# ---------------- Abra and Alakazam remain
def gelombang(s,t,cols,z0=-30):
    u=np.linspace(0,1,60)
    for i in range(12):
        x=-34+68*u; y=3+i*3.4+3*np.sin(u*7+t*1.3+i*.7); z=z0-i*5+2*np.cos(u*5+i)
        s.add(one(tube(np.c_[x,y,z+0*u],.14+.02*i,6),cols[i%len(cols)]),{**FL,'emis':1.0,'nosh':1})
def masihada(t,u,card=True,hilang=0.,pergi=1.):
    s=Scene(); lantai_(s,'mh_f','#10082a','#241650',0,.2)
    gelombang(s,t,('#3ad8c8','#b060ff','#6a8aff'))
    q=RS(19)
    for i in range(150):
        x=q.uniform(-40,40); y=q.uniform(0,45); z=q.uniform(-90,-8); k=.12+.3*max(0,math.sin(t*5+i))
        bintang(s,T(x,y,z),k,['#8affc8','#ffd8ff','#ffe066'][i%3],.9)
    for sg in(-1,1):
        for j in range(5): kristal(s,T(sg*(8+j*4),0,-4-j*11)@R('z',-sg*(8+j*2))@S(1.6+j*.5,1,1.6+j*.5),5+j*3,['#b060ff','#3ad8c8'][j%2],j)
    gunung2(s,'#1c0e40','#4a2a8a',44)
    return s,cahaya('mh','#05031a','#10083a','#3a2480','#140a38',(2.0,1.7,1.4),(.22,.22,.55),pts=[(-4,5,3,.3,1.2,1.1,8),(4,5,3,1.0,.4,1.3,8)]),fx(t,(.6,.8,1.0),61,(.6,.6,1.0))
def berdua(t,u,card=True):
    s,l,e=masihada(t,u)
    a=back(min(1,u/.18)); b=back(min(1,max(0,u-.45)/.18))
    if card:
        if a>0: kartu_(s,'dpabra',4.6*max(.01,a),-2.35,5.2+.12*math.sin(t*1.5),.5,16,3)
        if b>0: kartu_(s,'dpala',4.6*max(.01,b),2.35,5.2+.12*math.sin(t*1.5+2),.5,-16,-3)
    return s,l,e
def hilang(t,u,card=True):
    s,l,e=masihada(t,u)
    kartu_(s,'dpabra',3.9,-3.3,5.0,-.6,24,3); kartu_(s,'dpala',3.9,3.3,5.0,-.6,-24,-3)
    g=sm(u,.35,.6)
    w,h=3.0,4.2
    for k in range(18):
        for x,y,a_,c_ in((-w/2+k*w/18,h/2,.11,.07),(-w/2+k*w/18,-h/2,.11,.07),(-w/2,-h/2+k*h/18,.07,.14),(w/2,-h/2+k*h/18,.07,.14)):
            if g>0: s.add(one(box(a_,c_,.05,.02),'#ffffff'),{**FL,'emis':1.2*g,'nosh':1},T(x,5+y,.5))
    if card and u<.55:
        v=sm(u,.2,.55); kartu_(s,'k151',max(.05,4.2*(1-v)),0,5+v*3,.9,v*300,v*40)
    q=RS(3)
    if u>.3:
        for i in range(90):
            a=q.uniform(0,6.28); r=q.uniform(.2,1)*(u-.3)*14
            s.add(one(box(.12,.12,.12,.02,1),'#bff0ff'),{**FL,'emis':1.0*max(0,1-(u-.3)*1.6),'nosh':1},T(math.cos(a)*r,5+math.sin(a)*r,.9))
    return s,l,e
# ---------------- time: colossal hourglasses in a desert
def gelas(s,x,z,k,prog,t):
    M_=T(x,0,z)@S(k)
    for y in(0,6.4): s.add(one(cyl(2.3,.45,.1,28),'#8a5a24'),FL,M_@T(0,y,0))
    for a in range(4):
        a_=a*math.pi/2+.6; tiang(s,(x+2.0*k*math.cos(a_),0,z+2.0*k*math.sin(a_)),(x+2.0*k*math.cos(a_),6.6*k,z+2.0*k*math.sin(a_)),.14*k,'#c89040')
    for y in(.45,):
        s.add(one(lathe([(0,0),(1.5*math.sqrt(prog)+.1,0),(0,2.4*prog+.1)],28),'#ffd060'),{**FL,'emis':.3},M_@T(0,y,0))
    top=max(.05,1-prog)
    s.add(one(lathe([(0,0),(.1,0),(1.6*top,2.1*top),(0,2.2*top)],28),'#ffd060'),{**FL,'emis':.3},M_@T(0,3.55,0))
    tiang(s,(x,3.6*k,z),(x,(.45+2.4*prog)*k,z),.04*k,'#fff0a0')
    for sg,y in((1,.6),(-1,6.2)):
        s.add(one(torus(1.55,.07,40,6),'#dff4ff'),{**FL,'emis':.5},M_@T(0,y+sg*.9,0)); s.add(one(torus(.95,.06,36,6),'#dff4ff'),{**FL,'emis':.5},M_@T(0,y+sg*1.9,0))
def waktu(t,u,card=True,tahap=0):
    s=Scene(); lantai_(s,'wk_f','#a85a20','#e0923a',0,.9,70.)
    pr=(.12,.45,.96)[tahap]+.04*u
    gelas(s,0,-3,1.35+.0*tahap,pr,t)
    n=(2,6,16)[tahap]; q=RS(30)
    for i in range(16):
        sg=(-1)**i; x=sg*q.uniform(8,45); z=q.uniform(-130,-14); k=q.uniform(.8,3.2)
        if i<n: gelas(s,x,z,k,min(1,pr+q.uniform(-.1,.2)),t)
    sunx=math.cos(t*(1+tahap*2.2))*60; suny=26+math.sin(t*(1+tahap*2.2))*26
    cakram(s,(sunx,suny,-200),10,'#fff0b0',1.1)
    for i in range(20): bongkah(s,T(q.uniform(-30,30),.2,q.uniform(-60,3))if i>0 else T(9,0,0),q.uniform(.3,1.4),i%5,'#8a4418','#d88a40')
    gunung2(s,'#7a3418','#e08040',30)
    top,mid,hor=[('#3a7ac8','#f0b060','#ffe0a0'),('#5a3a8a','#e86a40','#ffc070'),('#06081e','#2a1a50','#8a4a70')][tahap]
    l=cahaya(f'wk{tahap}',top,mid,hor,hor if tahap<2 else '#3a2448',[(2.3,1.8,1.1),(2.2,1.2,.8),(1.1,1.0,1.5)][tahap],[(.5,.55,.75),(.45,.3,.4),(.18,.18,.4)][tahap],fogd=.006,fog0=34,pts=[(0,5,3,.9,.6,.2,7)])
    return s,l,fx(t,(1.0,.8,.4),71+tahap,(1.0,.8,.5),.18)
# ---------------- the kids grew up
def kamar(t,u,card=True):
    s=Scene()
    P,N,U,I=plane(90,70,30,30,uv=9.); s.add(one((P,N,U,I)),{**FL,'tex':t_wood('#b87840','kmr',9),'rough':.5},T(0,0,-20))
    bx(s,90,60,1,T(0,30,-40),'#4a5a9a')
    for i in range(-14,15): bx(s,.6,60,.2,T(i*3.2,30,-39.4),'#54669e')
    bx(s,15,13,.3,T(-9,19,-39),'#e8e4d8'); bx(s,13.4,11.4,.3,T(-9,19,-38.8),'#ffb060'); bx(s,.5,11.4,.4,T(-9,19,-38.6),'#e8e4d8'); bx(s,13.4,.5,.4,T(-9,19,-38.6),'#e8e4d8')
    cakram(s,(-12,17,-38.5),2.4,'#fff0c0',1.1)
    bx(s,11,3,18,T(12,2.6,-28),'#c84050'); bx(s,11,1.6,6,T(12,4.6,-33),'#f0ece0'); bx(s,11.6,8,1,T(12,5,-37.5),'#7a4a28')
    for j in range(14):# height marks
        y=1.5+j*1.1; on=u*15>j
        bx(s,1.8 if j%2==0 else 1.0,.16,.1,T(3.5,y,-39.2),'#ffe066' if on else '#2a3460')
    q=RS(4)
    for i in range(18):
        x=q.uniform(-11,11); z=q.uniform(-20,2); k=q.uniform(.5,1.3)
        if abs(x)<4.5 and z>-5: x+=7
        bx(s,k,k,k,T(x,k/2,z)@R('y',q.uniform(0,90)),['#e8303c','#ffc53d','#3a9ae8','#4ab860'][i%4])
    for i,n in enumerate(('dpabra','dpala','kdark','kbase','ksky')):
        if card: kartu(s,n,2.6,T((-4.4,-1.8,1.2,4.0,-.3)[i],.08+i*.01,(1.5,-.5,1.8,.2,3.6)[i])@R('y',(14,-20,8,-9,26)[i])@R('x',-90))
    d=sm(u,.2,1.0)
    l=cahaya('kmr2','#20243a','#3a3a60','#8a6a70','#2a2a48',MIX((2.3,1.7,1.0),(1.2,1.1,1.4),d),MIX((.45,.4,.4),(.22,.24,.45),d),fogd=.004,fog0=40,pts=[(-9,12,-20,1.6,.9,.4,20)])
    e=fx(t,(1.0,.8,.5),81,(1.0,.8,.5),.16)
    e['beams']=[([(-15,24,-38),(-4,24,-38),(7,.2,-6),(-3,.2,-6)],(.14,.10,.05))]
    return s,l,e
# ---------------- binder page with a hole in it
def binder(t,u,card=True,isi=0.):
    s=Scene(); lantai_(s,'bd_f','#140c20','#281640',-6,.3)
    bx(s,13.4,17.4,.5,T(0,5,-.9),'#2a1c4a'); bx(s,12.6,16.6,.2,T(0,5,-.55),'#171026')
    for y in(-1,5,11): s.add(one(torus(.75,.18,30,10),'#c8ccd8'),{'metal':.8,'rough':.25,'spec':1.},T(-6.9,y,-.5)@R('y',90))
    names=[['kbase','kdark','ksky'],['dpabra',None,'dpala'],['xya','xym','xyf']]
    for j,row in enumerate(names):
        for i,n in enumerate(row):
            x=(i-1)*3.75; y=5+(1-j)*5.0
            bx(s,3.5,4.8,.08,T(x,y,-.42),'#3a2c62' if n else '#07040c')
            if n and card: kartu_(s,n,4.5,x,y,-.2,3*math.sin(t+i+j))
    for k in range(12):
        a=(k/12+t*.25)%1
        px,py=((-1.6+3.2*a*4,2.25) if a<.25 else (1.6,2.25-4.5*(a-.25)*4) if a<.5 else (1.6-3.2*(a-.5)*4,-2.25) if a<.75 else (-1.6,-2.25+4.5*(a-.75)*4))
        s.add(one(sph(.11,8),'#8ff4ff' if isi<.5 else '#ffd34a'),{**FL,'emis':1.4,'nosh':1},T(px,5+py,-.1))
    q=RS(6)
    for i in range(40):
        a=q.uniform(0,6.28); r=q.uniform(10,40); bongkah(s,T(math.cos(a)*r,5+math.sin(a)*r+math.sin(t+i),q.uniform(-60,-14)),q.uniform(.6,3),i%5,'#2a1850','#5a3a90')
    for i in range(4): cin(s,(0,5,-22),((t*.3+i/4)%1)*40,'#8a5aff',1-((t*.3+i/4)%1),.3)
    l=cahaya('bdr','#05030c','#10082a','#30206a','#0e0822',(2.0,1.7,1.4),(.26,.22,.5),pts=[(0,5,2,.3,.8,1.2,4)])
    return s,l,fx(t,(.7,.7,1.0),91,(.6,.6,1.0),.18)
# ---------------- 2020: the door of light
def pintu(t,u,card=True):
    s=Scene(); lantai_(s,'pt_f','#0c0a14','#1c1830',0,.15)
    o=sm(u,.1,.75); w=.15+o*5.2
    s.add(one(box(w*2,26,.3,.05),'#fff2c0'),{**FL,'emis':1.2,'nosh':1},T(0,13,-38))
    for sg in(-1,1):
        bx(s,9,30,2,T(sg*(w+4.6),15,-37),'#18122a'); bx(s,.5,27,2.4,T(sg*(w+.2),13.5,-36.6),'#ffc53d')
        for j in range(8):
            z=-30+j*5.2
            s.add(one(cyl(.5,6+j*0,.08,14),'#2a2244'),FL,T(sg*(7+j*.1),0,z))
            lit=o*9>j; s.add(one(sph(.7,14),'#ffd870' if lit else '#3a3058'),{**FL,'emis':1.2 if lit else .05,'nosh':1},T(sg*(7+j*.1),6.6,z))
    for i in range(24):
        a=-90+i*7.8; s.add(one(lathe([(0,0),(2.2*o+.01,60),(0,60)],4),'#ffd060'),{**FL,'emis':.45*o,'nosh':1},T(0,8,-40)@R('z',a+t*3))
    for i in range(14):
        y=(i*2.3+t*1.5)%22
        sendok(s,T((-1)**i*(3+i*1.3),y+2,-10-i*4)@R('z',i*47+t*20)@S(.55),.4*(1-o),'#e8d8a8')
    gunung2(s,'#14102a','#3a2a5a',40)
    l=cahaya('pt','#04030a','#0c0a1c','#2a2048','#140f26',MIX((.9,.9,1.3),(2.6,2.0,1.1),o),MIX((.14,.14,.3),(.45,.34,.24),o),pts=[(0,8,-30,2.4*o,1.8*o,.8*o,30)])
    return s,l,fx(t,(1.0,.85,.5),95,(1.0,.8,.4),.22+.1*o)
# ---------------- sorry: the gavel falls apart, the rain stops
def maaf(t,u,card=True):
    s=Scene(); lantai_(s,'mf_f','#141420','#2a2434',0,.2)
    d=sm(u,.05,1.0); q_=round(d*24)/24; hx=lambda a,b:'#%02x%02x%02x'%tuple(int(v) for v in MIX(a,b,q_))
    br=sm(u,.25,.55); fall=br*br
    s.add(one(cyl(1.85,.9,.14,40),'#3a1c14'),{**FL,'tex':t_wood('#5a2c1c','blk2',3)},T(0,0,1.5))
    for sg in(-1,1):
        Mm=T(sg*(.75+fall*2.6),2.6-fall*1.55+(.2*math.sin(u*9) if br<.05 else 0),1.5)@R('z',90+sg*fall*55)
        s.add(one(cyl(1.15,1.5,.18,32),'#7a3c20'),{**FL,'tex':t_wood('#9a5230','gvl',3)},Mm@T(0,-.75,0))
        s.add(one(cyl(1.23,.3,.06,32),'#ffc53d'),{'metal':.7,'rough':.3,'spec':1.},Mm@T(0,-.15,0))
    s.add(one(cyl(.3,4.4,.08,16),'#5a2a16'),FL,T(4.9+fall,2.6-fall*2.1,1.5)@R('z',90+fall*8))
    if br>0:
        q=RS(14)
        for i in range(50):
            a=q.uniform(0,6.28); r=br*q.uniform(.5,4)
            s.add(one(box(.14,.14,.14,.02,1),'#ffd060'),{**FL,'emis':.8*(1-br*.6),'nosh':1},T(math.cos(a)*r,2.6+math.sin(a)*r-fall*2*q.uniform(.3,1),1.5))
    q=RS(71); m=Mesh()
    for i in range(int(200*(1-.85*d))):
        x=q.uniform(-11,11); z=q.uniform(-26,5); y=16-((t*q.uniform(13,19)+q.uniform(0,16))%16)
        m.add(box(.025,.8,.025,.008,1),T(x,y,z)@R('z',12),'#8a90b8')
    if m.k: s.add(m,{**FL,'emis':.5,'nosh':1})
    for i in range(16):
        x=q.uniform(-30,30); awan3(s,T(x+(-1)**i*d*4.5,q.uniform(16,25)+d*2.2,q.uniform(-55,-10)),q.uniform(2.2,4.2),i,'#2a1a2e','#4a3448',.05)
    for i in range(60):
        x=q.uniform(-10,10); z=q.uniform(-24,4)
        if abs(x)<2.4 and z>-2: continue
        g=back(min(1,max(0,u*1.5-.45-abs(z)*.012))/.4)
        if g>0:
            tiang(s,(x,0,z),(x,1.0*g,z),.05,'#4a9a40')
            for k in range(5): s.add(one(sph(.2,8),['#ffffff','#ffd34a','#ff9ac8'][i%3]),{**FL,'emis':.5},T(x+.22*math.cos(k*1.26),1.05*g,z+.22*math.sin(k*1.26))@S(g))
    cakram(s,(0,9+d*3.5,-190),14,'#ffcf60',.35+d*.45)
    gunung2(s,'#1c1430','#4a2a58',40)
    l=cahaya(f'mfs{int(q_*24)}',hx((10,11,20),(38,26,58)),hx((24,24,38),(128,66,84)),hx((66,48,62),(240,168,120)),hx((24,24,38),(98,58,76)),MIX((1.0,1.05,1.35),(2.0,1.55,1.05),d),MIX((.15,.17,.28),(.36,.29,.34),d),pts=[(0,3,4,.6*d,.45*d,.25*d,8)])
    return s,l,fx(t,(.9,.8,.6),101,(1.0,.7,.6),.2)
# ---------------- everything heals
def pulih(t,u,card=True):
    s=Scene(); lantai_(s,'pl_f','#180a20','#34143a',0,.2)
    q=RS(71)
    for i in range(13):
        a=q.uniform(-math.pi,0); L=q.uniform(7,32); n=10
        rr=np.linspace(.6,L+.6,n); aa=a+np.r_[0,q.normal(0,.13,n-1)]
        path=np.c_[np.cos(aa)*rr,np.full(n,.1),1+np.sin(aa)*rr]
        gold=np.clip(int(n*(u*1.6-.1)),1,n-1)
        s.add(one(tube(path[:gold+1],np.linspace(.18,.08,gold+1),6),'#ffc53d'),{**FL,'emis':1.3,'nosh':1})
        if gold<n-1: s.add(one(tube(path[gold:],.1,5),'#ff3a30'),{**FL,'emis':.9,'nosh':1})
    for i in range(12):
        sg=(-1)**i; j=i//2; st=sm(u,.1+j*.08,.45+j*.08)
        sendok(s,T(sg*(5.5+j*2.4),4+j*1.3,-2-j*9)@R('z',-sg*8*math.sin(t+j))@S(.8+j*.3),sg*.6*(1-st),'#e8e0c8' if st>.7 else '#7a7488')
        h=(8+j*3)*back(min(1,max(0,u*1.8-j*.12))/.6)
        if h>.1: kristal(s,T(sg*(9+j*3),0,-6-j*12)@S(1.5+j*.4,1,1.5+j*.4),h,['#ffc21e','#b85cff'][j%2],j)
    for j,z in enumerate((-20,-48,-90)):
        k=1.2+j
        bingkai(s,T(0,7*k,z)@R('z',(1-sm(u,.2,.8))*14*(-1)**j),14*k,14*k,.7*k,'#f2b622')
    cakram(s,(0,20,-200),20,'#ffb030',.9)
    if card: kartu_(s,'kbase',6.0,0,4.8+.12*math.sin(t*1.5),.4,12*math.sin(t*.8),-2)
    gunung2(s,'#2a0e3c','#8a3a70',44)
    l=cahaya('plh','#0a0414','#2a0c30','#a04048','#300c2a',(2.4,1.8,.9),(.36,.24,.34),pts=[(0,3,4,1.5,1.0,.3,8)])
    return s,l,fx(t,(1.0,.75,.3),111,(1.0,.7,.4),.24)
# ---------------- twenty years, one sorry
def diam(t,u,card=True):
    s=Scene(); lantai_(s,'dm_f','#06080e','#121624',0,.08)
    q=RS(44)
    for i in range(90):
        x=q.uniform(-22,22); y=q.uniform(.5,30); z=q.uniform(-90,-3)
        if abs(x)<4 and z>-10: x+=8
        if i%3: s.add(one(sph(q.uniform(.05,.14),8),'#bfd0ff'),{**FL,'emis':1.0,'nosh':1},T(x,y+.1*math.sin(t*.4+i),z))
        else: bx(s,.9,.03,1.25,T(x,y+.15*math.sin(t*.5+i),z)@R('x',i*40+t*6)@R('z',i*23),'#5a6488')
    for i in range(4): s.add(one(torus(4+i*5+t*.5%5,.06,90,6),'#4a6ae0'),{**FL,'emis':.7,'nosh':1},T(0,.05,0))
    gelas(s,0,-34,2.6,.97,t)
    if card: kartu_(s,'k151',5.8,0,5.0+.08*math.sin(t*.9),.3,6*math.sin(t*.4),-1)
    l=cahaya('dm','#010206','#04060e','#182040','#080a16',(.9,1.0,1.5),(.1,.13,.3),pts=[(-4,7,4,.7,.8,1.3,8)])
    e=fx(t*.3,(.5,.65,1.0),121,(.5,.6,1.0),.2)
    e['beams']=[([(-2,20,0),(2,20,0),(3.4,.2,2),(-3.4,.2,2)],(.09,.11,.19))]
    return s,l,e
# ---------------- "fine, I forgive you"
def ampun(t,u,card=True):
    s=Scene(); lantai_(s,'am_f','#a86a20','#e8a83a',0,.8,70.)
    d=sm(u,0,.7)
    cakram(s,(0,8+d*9,-190),24,'#fff0b0',1.2)
    for i in range(18):
        a=i*20+t*5; s.add(one(lathe([(0,0),(5*d+.1,130),(0,130)],4),'#ffd060'),{**FL,'emis':.45,'nosh':1},T(0,8+d*9,-192)@R('z',a))
    q=RS(12)
    pts=np.c_[q.uniform(-16,16,520),np.zeros(520),q.uniform(-34,8,520)]; rumput(s,'am_r',pts,1.0,('#c88a20','#f0b830','#ffd860'),t)
    for i in range(140):
        x=q.uniform(-18,18); z=q.uniform(-50,4); y=(q.uniform(0,18)+t*q.uniform(.4,1.2))%18
        if abs(x)<3.4 and z>-2: continue
        s.add(one(sph(q.uniform(.06,.16),8),'#fff0a0'),{**FL,'emis':1.3,'nosh':1},T(x+.4*math.sin(t+i),y,z))
    for i,(x,z,h,w,a) in enumerate(((-12,-20,15,2.4,6),(13,-30,20,3,-5),(-24,-60,30,5,3),(28,-90,40,7,-4))): batu(s,x,z,h,w,a,i)
    if card: kartu_(s,'k151',6.2,0,4.9+.12*math.sin(t*1.2),.3,9*math.sin(t*.7),-2)
    gunung2(s,'#8a4420','#f0a050',34)
    l=cahaya('amp','#c86a50','#ffb868','#fff0b8','#f0b060',(2.3,1.85,1.15),(.6,.45,.4),fogd=.006,fog0=34,pts=[(0,6,4,.9,.6,.2,8)])
    return s,l,fx(t,(1.0,.85,.4),131,(1.0,.85,.5),.26)
# ---------------- 2023: back through set 151
def kembali(t,u,card=True):
    s,l,e=lembah(12.5+u*.4,False)
    q=RS(61)
    for i,(t0,c) in enumerate(((.25,(-6,12,-12)),(.38,(6.5,13,-18)),(.5,(-9,17,-30)),(.6,(9,10,-10)),(.72,(1,18,-40)))):
        m=ledak(u*3.2,t0*3.2,60,40+i,c,('#8ff4ff','#ffd34a','#ff8fd0'),9,5,.22,1.0,1.1)
        if m: s.add(m,{**FL,'emis':1.0,'nosh':1})
    for i in range(3): cincin(s,(0,5,-6),((t*.8+i/3)%1)*22,['#ffffff','#ffd34a','#bff0ff'][i],.14*(1-(t*.8+i/3)%1),90)
    if card: kartu_(s,'k151',6.6,0,4.8+.15*math.sin(t*1.5),.6,13*math.sin(t*.8+1),-2)
    return s,l,e
def nomor(t,u,card=True):
    in_=back(min(1,max(0,u-.12)/.3),1.0)
    s,l,e=binder(t,u,True,isi=1. if u>.42 else 0.)
    if card and u>.12: kartu_(s,'k151',4.5*(1+.8*(1-min(1,in_))),0,5,-.2+6*(1-min(1,in_)),(1-min(1,in_))*180,(1-min(1,in_))*-25)
    if u>.42:
        w=(u-.42)*2.4
        for i in range(3): cincin(s,(0,5,.1),(w-i*.12)*10,'#ffd34a',.14*max(0,1-w),90)
        m=ledak(w*.9+1,1,50,9,(0,5,.3),('#ffd34a','#8ff4ff'),7,4,.13,.8,1.2)
        if m: s.add(m,{**FL,'emis':1.0,'nosh':1})
    return s,l,e
# ---------------- your turn
def giliran(t,u,card=True):
    s=Scene(); lantai_(s,'gl_f','#140812','#2a1020',0,.2)
    for sg in(-1,1):
        warm=sg<0
        for j,z in enumerate((-4,-13,-24,-38,-56,-80)):
            h=8+j*2.2
            if warm:
                s.add(one(cyl(.6,h,.1,18),'#ffc53d'),{'metal':.6,'rough':.3,'spec':1.},T(-(7+j*.8),0,z)); s.add(one(sph(.9,16),'#fff3b0'),{**FL,'emis':1.1,'nosh':1},T(-(7+j*.8),h+.6,z))
            else:
                s.add(one(cyl(.6,h,.1,18),'#4a4a60'),FL,T(7+j*.8,0,z)@R('z',-6-j*3))
                awan3(s,T(9+j*3,h+6,z-4),3+j*.4,j,'#22182e','#4a3448',.05)
    q=RS(61); m=Mesh(); m2=Mesh()
    for i in range(110):
        x=-q.uniform(.5,12); z=q.uniform(-20,3); y=13-((t*q.uniform(2,4)+q.uniform(0,13))%13)
        m.add(box(.16,.26,.03,.01,1),T(x,y,z)@R('x',t*300+i*40)@R('z',i*55),['#ffd34a','#fff0b0','#f2a81e'][i%3])
    for i in range(150):
        x=q.uniform(.5,12); z=q.uniform(-24,-.6); y=16-((t*q.uniform(15,21)+q.uniform(0,16))%16)
        m2.add(box(.025,.8,.025,.008,1),T(x,y,z)@R('z',12),'#8a90b8')
    s.add(m,{**FL,'emis':.55,'nosh':1}); s.add(m2,{**FL,'emis':.5,'nosh':1})
    for i in range(5):
        path=np.c_[np.linspace(.3,3+i*2.5,8),np.full(8,.1),np.linspace(2,-6-i*6,8)+RS(i).normal(0,.6,8)]
        s.add(one(tube(path,.08,5),'#ff3a30'),{**FL,'emis':1.2,'nosh':1})
        s.add(one(tube(path*np.array((-1,1,1)),.08,5),'#ffc53d'),{**FL,'emis':1.2,'nosh':1})
    sway=math.sin(t*1.7)
    if card: kartu_(s,'k151',6.0,sway*.3,4.8,.4,sway*14,sway*3)
    sendok(s,T(-4.2,3.0,2)@R('z',14)@S(.55),0,'#ffe0a0')
    Mm=T(4.0,7.6+.3*sway,1.2)@R('z',-28+10*sway)@S(.55)
    s.add(one(cyl(1.15,3.0,.22,32),'#7a3c20'),FL,Mm@T(0,-1.5,0)); s.add(one(cyl(.3,4.4,.08,16),'#5a2a16'),FL,Mm@T(4.4,0,0)@R('z',90))
    for y_ in(-.95,.95): s.add(one(cyl(1.23,.3,.06,32),'#ffc53d'),FL,Mm@T(0,y_-.15,0))
    gunung2(s,'#1c0a24','#5a2a50',44)
    l=cahaya('glr','#05030a','#1a0818','#6a2030','#1c0a18',(2.0,1.6,1.1),(.24,.18,.32),pts=[(-5,6,3,2.0,1.3,.3,11),(5,6,3,.3,.4,1.4,11)])
    return s,l,fx(t,(.9,.6,.4),141,(.8,.6,.9),.22)
# ================= timeline
def c_(e0,t0,f0,r0,e1,t1,f1,r1): return (((e0),(t0),f0,r0),((e1),(t1),f1,r1))
W0=lambda x: M(x)-.12
# name, start(orig seconds), world, camera move, label
SHOTS=[
 ('jepang',13.36,jepang,c_((0,12,24),(0,8,-20),72,-3,(-2,4,16),(0,5.4,-2),60,1),'Kadabra 064/165 (151, JP)'),
 ('cermin',15.82,jepang,c_((3.6,4.2,13),(.2,5.6,0),52,2,(-.6,5.6,9.6),(0,6.2,0),48,-1),'Kadabra 064/165 (151, JP)'),
 ('ladang',19.10,ladang,c_((0,9,20),(0,5,-14),68,0,(3.2,4.0,14),(0,4.6,-6),60,4),None),
 ('gugat',21.76,gugat,c_((-6,13,19),(0,5,-2),62,-5,(2.5,7.5,16),(0,6,0),58,2),'Tahun 2000'),
 ('meniru',24.34,meniru,c_((-4,2.6,15),(0,5.6,0),62,-4,(2.5,5.6,16),(0,5,0),58,2),'Dark Kadabra 39/82 (Team Rocket)'),
 ('langit',27.08,langit,c_((0,1.6,13),(0,7,-12),72,0,(.8,4.6,16),(0,5,0),60,0),'Kadabra 69/144 (Skyridge)'),
 ('pabrik',29.10,pabrik,c_((0,10,15),(0,2,-20),66,0,(4,4.8,12),(0,2.6,-14),62,-4),None),
 ('berdua',33.44,berdua,c_((-3,3.4,17),(0,6,-2),62,-2,(2,5,16),(0,5.4,0),58,2),'Abra 69/123 · Alakazam 2/123 (2007)'),
 ('hilang',36.38,hilang,c_((0,4.6,17),(0,5.2,0),58,0,(0,5,13),(0,5,0),54,0),None),
 ('waktu1',38.38,lambda t,u,card=True: waktu(t,u,card,0),c_((-6,4,18),(0,4,-4),64,-3,(-2,5,17),(0,4.4,-4),62,0),'1 tahun'),
 ('waktu5',39.70,lambda t,u,card=True: waktu(t,u,card,1),c_((5,7,19),(0,5,-8),68,3,(1,5,18),(0,5,-8),66,0),'5 tahun'),
 ('waktu20',41.00,lambda t,u,card=True: waktu(t,u,card,2),c_((0,2.2,17),(0,8,-20),74,0,(0,11,27),(0,6,-20),74,0),'20 tahun'),
 ('kamar',42.70,kamar,c_((0,3.0,13),(0,2,-4),64,0,(0,14,19),(0,4,-12),62,0),None),
 ('binder',45.48,binder,c_((-2,7,33),(0,6,0),50,-3,(0,5.6,26),(0,6,0),50,0),None),
 ('pintu',48.04,pintu,c_((0,3,22),(0,6,-10),66,0,(0,6,10),(0,9,-38),66,0),'Tahun 2020'),
 ('maaf',51.40,maaf,c_((-5,5,17),(0,3.4,0),58,-6,(1.5,4.2,15),(0,3.8,0),56,0),None),
 ('pulih',54.20,pulih,c_((0,12,22),(0,4,-12),70,4,(-2,4.0,16),(0,5.6,-3),62,-2),'Kadabra 32/102 (Base Set)'),
 ('diam',59.30,diam,c_((0,4.0,19),(0,5.4,0),54,0,(0,5.6,13),(0,5.2,0),54,0),None),
 ('ampun',63.14,ampun,c_((3,2.2,14),(0,6,0),62,4,(0,4.6,16),(0,5.4,0),58,0),None),
 ('kembali',66.34,kembali,c_((0,1.8,15),(0,7.6,-6),74,-4,(-2.6,6,17),(0,5.6,-2),62,2),'Kadabra 064/165 (151)'),
 ('nomor',70.92,nomor,c_((2,7,30),(0,6,0),52,3,(0,5.6,23),(0,6,0),50,0),'Kadabra 064/165 (151)'),
 ('giliran',73.96,giliran,c_((-4,3.4,17),(0,5.6,0),62,-4,(4,5,16),(0,5,0),60,4),None),
]
def _pg(t,u,card=True):
    import papan; return papan.gugat_papan(t,u,card)
def _pk(t,u,card=True):
    import papan; return papan.kembali_papan(t,u,card)
SHOTS_OLD=[((x[0],x[1],_pg,c_((-1.5,17,11),(0,0,-1.2),60,-3,(.5,18,10),(0,0,-.5),56,1),x[4]) if x[0]=='gugat' else (x[0],x[1],_pk,c_((2,17.5,11),(0,0,-1.4),60,3,(-.5,17,9.5),(0,0,-.7),56,-1),x[4]) if x[0]=='pintu' else x) for x in SHOTS]
_st={'meniru':26.62,'langit':28.08,'pabrik':29.66,'berdua':33.40,'hilang':36.05,'waktu1':38.32,'maaf':54.10,'pulih':56.62}
_new=[]
for x in SHOTS:
    if x[0]=='gugat': _new+=[('berita1',21.40+.12,'gf',None,'GamesFirst · 3 Nov 2000'),('berita2',24.02+.12,'reg',None,'The Register')]
    elif x[0]=='pintu': _new+=[('berita3',47.70+.12,'gr',None,'GamesRadar+ · 29 Nov 2020')]
    else: _new.append((x[0],_st.get(x[0],x[1]))+tuple(x[2:]))
SHOTS=_new
CTA=M(77.94)-.15
CAPS=[(13.36,'In Japan, they call me Yungerer.'),(15.82,'That name looks a lot like'),(17.14,'how Japan spells Uri Geller.'),(19.10,'An illusionist famous'),(20.44,'for bending spoons.'),(21.76,'In 2000,'),(22.76,'Geller sued Nintendo.'),(24.34,'He felt Kadabra'),(25.24,'was copying him.'),(27.08,'But all I did'),(28.16,'was hold a spoon.'),(29.10,'Ever since then,'),(30.86,'my new cards slowly'),(32.04,'stopped being printed.'),(33.44,'Abra was still there.'),(34.90,'Alakazam was still there.'),(36.38,'I vanished.'),(38.38,'1 year.'),(39.70,'5 years.'),(41.00,'20 years.'),(42.70,'The kids who collected'),(44.22,'had already grown up.'),(45.48,"Some didn't even notice"),(46.62,'the gap in the middle.'),(48.04,'Until 2020,'),(49.78,'when Geller came back.'),(51.40,'Not to sue this time,'),(52.76,'but to apologise.'),(54.20,'He called the lawsuit'),(55.28,'a big mistake.'),(56.70,'And asked Nintendo'),(57.78,'to bring Kadabra back.'),(59.30,'20 years punished,'),(61.08,'and then just "sorry".'),(63.14,'Fine.'),(65.16,'I forgive you.'),(66.34,'In 2023,'),(67.82,'Kadabra finally returned'),(68.88,'in set 151.'),(70.92,'Number 64.'),(72.50,'My spot all along.'),(73.96,"Now it's your turn."),(75.24,'If you were Geller,'),(76.22,'would you sue too?')]
import json as _j
_WD=_j.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/words.json'))
def _ujung(a):
    nx=min([b for b,_ in CAPS if b>a]+[77.5]); return max([e for _,p,e in _WD if a-.05<=p<nx-.05]+[a+.4])
STARTS=[W0(s[1]) for s in SHOTS]+[CTA]
STARTS=[x-.50 if SHOTS[k][0]=='kamar' else x for k,x in enumerate(STARTS[:len(SHOTS)])]+list(STARTS[len(SHOTS):])   # half a second of quiet in the bedroom before the narrator
poster=None
def rona2(im,n,u):
    a=im.astype(np.float32)
    k=dict(hilang=(.62,.92),waktu1=(.34,.86),waktu5=(.46,.78),waktu20=(.58,.72)).get(n)
    if k:
        g=(a@np.array((.3,.59,.11),np.float32))[...,None]; w=k[0]*(sm(u,0,.25) if n=='hilang' else 1); a=(a*(1-w)+g*w*np.array((.90,.97,1.12),np.float32))*k[1]
    if n=='berdua': a*=1-.62*sm(u,.80,1.0)
    return np.clip(a,0,255).astype(np.uint8)
def shot_at(t):
    i=max(j for j in range(len(SHOTS)) if t>=STARTS[j]-1e-6); return i
def raw(i,t,card=True,lt=None):
    n,_,fn,(a,b),lab=SHOTS[i]; t0,t1=STARTS[i],STARTS[i+1]; u=((t if lt is None else lt)-t0)/(t1-t0)
    s,l,e=fn(t,u,card); foil.NOW[0]=t
    cam=kam(a,b,u); eye,tgt,fov,roll=cam
    eye=eye+np.array((.12*math.sin(t*1.1),.08*math.sin(t*1.7),0))
    im,dep=gambar(s,(eye,tgt,fov,roll),l,t,W=W,H=H,ss=SSA,**e)
    return rona2(im,n,u),(eye,tgt,fov,roll),u
def lapis2(im,t,cap,lab):
    f_=im.astype(np.float32); im=np.clip(f_*(1+.034*IM_g+.018*IM_g2)[...,None],0,255).astype(np.uint8)
    g_=np.exp(-(((np.arange(H)-H*.85)/(H*.055))**2))[:,None,None]*(.42 if cap else 0); im=(im*(1-g_)).astype(np.uint8)
    o=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(o)
    if lab:
        q=font(20*K);x=q.getlength(lab)/2+12*K;d.rounded_rectangle((W/2-x,H*.132-16*K,W/2+x,H*.132+16*K),9*K,fill=(16,14,22,165));d.text((W/2,H*.132),lab,font=q,fill=(255,232,150,255),anchor='mm')
    if cap: d.multiline_text((W/2,H*.85),cap[0],font=font(29*K),fill=((255,214,74,255) if kad(cap[1]) else (255,255,255,255)),anchor='mm',align='center',spacing=7)
    o.alpha_composite(lg,((W-185*K)//2,int(H*.0781)-lg.height//2));a=np.array(o);sh=np.minimum(255,cv2.GaussianBlur(np.roll(a[...,3],2*K,0),(0,0),4*K).astype(int)*2)/255*.8;x=im*(1-sh[...,None]);al=a[...,3:]/255
    return (x*(1-al)+a[...,:3]*al).astype(np.uint8)
import anim as _A
IM_g,IM_g2=_A._g,_A._g2
def reflect(t,i,im,cam,u):
    """the Japanese card seen again, warped inside a giant spoon bowl"""
    k=back(min(1,u/.2))
    if k<=0: return im
    cx,cy=W*.73,H*.56; rx,ry=W*.2*k,H*.17*k
    yy,xx=IM.yy,IM.xx; uu=(xx-cx)/rx; vv=(yy-cy)/ry; q=np.sqrt(uu*uu+vv*vv)
    if poster_card[0] is None:
        c=cv2.cvtColor(cv2.imread('tex/k151jp.png'),cv2.COLOR_BGR2RGB); poster_card[0]=cv2.resize(c,(400,558),interpolation=cv2.INTER_AREA)
    c=poster_card[0]; fish=.72+.42*q*q
    mx=(200-uu*fish*235+18*np.sin(vv*4+t*3)).astype(np.float32); my=(279+vv*fish*300).astype(np.float32)
    ref=cv2.remap(c,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(20,60,62)).astype(np.float32)
    ref=ref*(1-.45*np.clip(q,0,1)[...,None]**3)+np.exp(-(((uu+.4)/.16)**2+((vv+.5)/.28)**2))[...,None]*170
    a=im.astype(np.float32)
    for wd,cl_,ox in((36,(30,20,30),0),(30,(120,126,150),0),(20,(196,204,222),-2),(8,(250,252,255),-6),(5,(255,170,120),9)):
        stick=np.zeros((H,W),np.uint8); cv2.line(stick,(int(cx+ox*K),int(cy+ry*.9)),(int(cx+(34+ox*1.6)*K),H),255,max(1,int(wd*k*K)),cv2.LINE_AA); s_=(stick/255.)[...,None]; a=a*(1-s_)+np.array(cl_,np.float32)*s_
    m=np.clip((1-q)*min(rx,ry),0,1)[...,None]; a=a*(1-m)+ref*m
    px=(q-1)*min(rx,ry); rim=np.clip(8*K-np.abs(px-7*K),0,1)[...,None]; ink=np.clip(3*K-np.abs(px),0,1)[...,None]+np.clip(3*K-np.abs(px-15*K),0,1)[...,None]
    a=a*(1-rim)+np.array((214,220,234),np.float32)*rim; a=a*(1-np.clip(ink,0,1))+np.array((30,20,30),np.float32)*np.clip(ink,0,1)
    return np.clip(a,0,255).astype(np.uint8)
poster_card=[None]
# hits in the later scenes: (time, panels, punch, accent, hidden, object)
def _cap_obj(s): cap(s,T(2.2,.42,2.9)@S(.72))
def _k151(s): sendok(s,T(0,4.9,.9)@R('z',-22)@S(1.15),0,'#dfe6f4')
def _bk(s): sendok(s,T(0,5.0,1.0)@R('z',20)@S(.9),0,'#dfe6f4')
def hit_time(name,frac):
    i=[s[0] for s in SHOTS].index(name); return STARTS[i]+(STARTS[i+1]-STARTS[i])*frac
HITS2=[(hit_time('kembali',.06),['slash','slash','sil','sil','red','red','inv','inv'],.9,(30,190,170),'bintang',_k151,(0,4.8,.6),'kembali'),
 (hit_time('nomor',.42),['slash','red','inv'],.45,(255,190,40),'bintang',_bk,(0,5,0),'nomor')]
_HC2={}
HC_=None
def hit2(t,im):
    for n,(h,seq,power,acc,hid,build,pt,name) in enumerate(HITS2):
        k=int(math.floor((t-h)*30+1e-4)); du=t-h-len(seq)/30
        if 0<=k<len(seq) or -1e-3<=du<.5:
            if n not in _HC2:
                i=[s[0] for s in SHOTS].index(name); (a,b)=SHOTS[i][3]; u=(h-STARTS[i])/(STARTS[i+1]-STARTS[i]); cam=HC_(name,u) if HC_ else kam(a,b,u)
                s_=Scene(); build(s_); _,l,e=SHOTS[i][2](h,u,False)
                obj,dep=gambar(s_,cam,l,h,W=W,H=H,ss=SSA); dep=dep if dep.shape==(H,W) else cv2.resize(dep,(W,H),interpolation=cv2.INTER_NEAREST)
                _HC2[n]=(obj,(dep<200).astype(np.uint8)*255,_A.proj(cam,pt))
            obj,mask,c=_HC2[n]
            if 0<=k<len(seq): return IM.panel(seq[k],c,obj,mask,acc,hid),True
            return IM.snap(im,c,max(0,du),None,acc,power*(1-sm(du,.3,.5))),False
    return im,False
def base(t):
    i=shot_at(t); n=SHOTS[i][0]
    im,cam,u=raw(i,t)
    # card arrives by teleport at the start of its shot
    if n in('jepang','meniru','langit','diam','ampun') and u*(STARTS[i+1]-STARTS[i])<.45:
        bg=raw(i,t,False)[0].astype(np.float32); a=im.astype(np.float32); q_=u*(STARTS[i+1]-STARTS[i])/.45
        d=cv2.GaussianBlur((np.abs(a-bg).max(2)>14).astype(np.float32),(0,0),1.2*K); q=np.random.default_rng(i); nn=H//(12*K)
        off=K*(q.uniform(30,190,nn)*np.where(np.arange(nn)%2,1,-1))*(1-q_)**2; mx=(IM.xx-np.repeat(off,12*K).astype(np.float32)[:H,None]).astype(np.float32)
        lay=cv2.remap(a,mx,IM.yy,cv2.INTER_LINEAR); al=cv2.remap(d,mx,IM.yy,cv2.INTER_LINEAR)[...,None]*min(1,q_*1.8)
        glow=cv2.GaussianBlur(al[...,0],(0,0),9*K)[...,None]*(1-q_)*1.3
        im=np.clip(bg*(1-al)+lay*al+glow*np.array((150,235,255),np.float32),0,255).astype(np.uint8)
    if n=='cermin': im=reflect(t,i,im,cam,u)
    return im,i,cam,u
# how each scene is entered
SPOON_IN=('jepang','ladang','langit','berdua','kamar','pintu','kembali','giliran')
BATU={'hilang':('runtuh',.62,.95),'pulih':('susun',1.05,.50),'kembali':('ledak',.95,.30)}
_CBD={}
def _korup(im,d,t):
    # d = seconds to (-) or after (+) the cut: a hiccup, a second one, then it does not recover
    import korup; ix=[s[0] for s in SHOTS]
    a=np.interp(d,[-1.00,-.97,-.80,-.77,-.68,-.45,-.1,0,.02,.24],[0,.55,.48,.10,.14,.62,1,1,.42,0])
    if a<=.01: return im
    L=[_CB(z,ix.index(z),STARTS[ix.index(z)]+e) for z,e in(('waktu1',.9),('waktu5',.8),('hilang',2.0),('berdua',1.6))]
    return korup.korup(im,float(a),t,L if d<0 else L[:2],3)
def _CB(a,k,t):
    if (a,k) not in _CBD: _CBD[(a,k)]=base(t)[0]
    return _CBD[(a,k)]
def bowl(im_old,im_new,p,cx,cy):
    """dive into the reflection in a spoon bowl"""
    yy,xx=IM.yy,IM.xx; z=sm(p,.35,1.0)**1.6; a_=back(min(1,p/.4))
    rx=max(2,W*.2*a_*(1-z)+W*1.35*z); ry=max(2,H*.16*a_*(1-z)+H*1.0*z); cx=cx*(1-z)+W/2*z; cy=cy*(1-z)+H/2*z
    u=(xx-cx)/rx; v=(yy-cy)/ry; q=np.sqrt(u*u+v*v); k=sm(p,.6,1.0); fish=1+.55*(q*q-.6)*(1-k)
    mx=((W/2+u*W*.55*fish)*(1-k)+xx*k).astype(np.float32); my=((H/2+v*H*.55*fish)*(1-k)+yy*k).astype(np.float32)
    ref=cv2.remap(im_new,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    ref=ref*(1-(1-k)*.35*np.clip(q,0,1)[...,None]**3)+(1-k)*np.exp(-(((u+.35)/.18)**2+((v+.45)/.3)**2))[...,None]*150
    a=im_old.astype(np.float32)
    st=np.zeros((H,W),np.uint8)
    if z<.9: cv2.line(st,(int(cx),int(cy+ry)),(int(cx+40*K),H),255,max(1,int(rx*.22)),cv2.LINE_AA)
    s_=(st/255.)[...,None]; a=a*(1-s_)+np.array((196,204,220),np.float32)*s_
    m=np.clip((1-q)*min(rx,ry),0,1)[...,None]; out=a*(1-m)+ref*m
    px=(q-1)*min(rx,ry); th=max(4*K,min(rx,ry)*.11)*(1-z*.6)
    rim=np.clip(th/2-np.abs(px-th/2)+.5,0,1)[...,None]; ink=np.clip(3.2*K-np.abs(px)+.5,0,1)[...,None]+np.clip(3.2*K-np.abs(px-th)+.5,0,1)[...,None]
    out=out*(1-rim)+np.array((208,214,230),np.float32)*rim; out=out*(1-np.clip(ink,0,1)*(1-z))+np.array((40,24,34),np.float32)*np.clip(ink,0,1)*(1-z)
    return np.clip(out,0,255).astype(np.uint8)
def lipat(im_old,im_new,p):
    """the old world curls up and away like a bent spoon, the next one is underneath"""
    yy,xx=IM.yy,IM.xx; e=sm(p,0,1)
    edge=H*(1.15-1.45*e)+90*K*np.sin(xx/W*math.pi+.3)*math.sin(math.pi*e)
    d=yy-edge
    r=150.*K; fy=(edge+r*np.arcsin(np.clip(d/r,-1,1))).astype(np.float32)
    old=cv2.remap(im_old,(xx+30*K*np.sin(np.clip(d/r,0,1)*3)*e).astype(np.float32),np.where(d<0,yy+e*e*H*.0,fy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    new=im_new.astype(np.float32)*(1-.5*np.clip(1-(d-r*.9)/(80*K),0,1)*(d>r*.5))[...,None]
    shade_=np.where((d>0)&(d<r),1+.55*np.sin(np.clip(d/r,0,1)*math.pi)-.6*np.clip(d/r,0,1),1.)[...,None]
    old=old*shade_
    out=np.where((d<r*.92)[...,None],old,new)
    line=np.clip(3*K-np.abs(d-r*.92),0,1)[...,None]; out=out*(1-line)+np.array((235,240,255),np.float32)*line
    return np.clip(out,0,255).astype(np.uint8)
def cta(t):
    global poster
    if poster is None:
        p=Image.open(os.environ['KARD_KIT']+'/assets/23_follow_us_cta.jpg').convert('RGB'); k=min(W/p.width,H/p.height); p=p.resize((int(p.width*k+.5),int(p.height*k+.5)),Image.LANCZOS); bg=Image.new('RGB',(W,H),p.getpixel((2,2))); bg.paste(p,((W-p.width)//2,(H-p.height)//2)); p=bg
        poster=np.array(p.crop(((p.width-W)//2,(p.height-H)//2,(p.width-W)//2+W,(p.height-H)//2+H)))
    return poster
def frame2(t):
    if t>=CTA:
        u=(t-CTA)/.45
        if u<1: return lipat(frame2(CTA-1/30),cta(t),u)
        return cta(t)
    h,full=hit2(t,None) if any(0<=int(math.floor((t-x[0])*30+1e-4))<len(x[1]) for x in HITS2) else (None,False)
    cap=([(c,a) for a,c in CAPS if t>=M(a)-.08] or [None])[-1]; cap=cap if cap and t<M(_ujung(cap[1]))+.45 else None
    i=shot_at(t); lab=SHOTS[i][4]
    if full: return lapis2(h,t,cap,lab)
    im,i,cam,u=base(t)
    n=SHOTS[i][0]; el=t-STARTS[i]
    import batu
    # stone transitions: name -> (kind, seconds before the cut, seconds after it)
    def _old(k_): return _CB('o',k_,STARTS[k_]-1/30)
    def _new(k_): return _CB('n',k_,STARTS[k_]+1e-4)
    if n in BATU and el<BATU[n][2]:
        kd,pr,po=BATU[n]
        if kd=='runtuh': im=batu.runtuh(_old(i),im,1,el/po)
        elif kd=='susun': im=batu.susun(im,im,1,el/po)
        else: im=batu.ledak(_old(i),im,1,(el+.10)/(po+.10))
        im,_=hit2(t,im); return lapis2(im,t,cap,lab)
    if i+1<len(SHOTS) and SHOTS[i+1][0] in BATU and t>STARTS[i+1]-BATU[SHOTS[i+1][0]][1]:
        kd,pr,po=BATU[SHOTS[i+1][0]]; x=1-(STARTS[i+1]-t)/pr
        if kd=='runtuh': im=batu.runtuh(im,None,x,0)
        elif kd=='susun': im=batu.susun(im,_new(i+1),x,0)
        else: im=batu.ledak(im,_new(i+1),min(1,x*pr/(pr-.10)),max(0,(t-(STARTS[i+1]-.10))/(po+.10)))
        return lapis2(im,t,cap,lab)
    # 20 years: time corrupts around the spoon, the memory inside it stays clean
    if n=='waktu20': im=_korup(im,t-STARTS[i+1],t)
    # spoon-reflection dive: begins before the cut
    j=i+1
    if j<len(SHOTS) and SHOTS[j][0] in SPOON_IN and SHOTS[j][0] not in BATU and t>STARTS[j]-.55:
        nxt=base(STARTS[j])[0]; im=bowl(im,nxt,(t-(STARTS[j]-.55))/.55,W*(.62 if j%2 else .38),H*.46)
    elif i>0 and n not in SPOON_IN and n not in('waktu5','waktu20','nomor') and el<.42:
        old=base(STARTS[i]-1/30)[0]; im=lipat(old,im,el/.42)
    im,_=hit2(t,im)
    return lapis2(im,t,cap,lab)
if __name__=='__main__':
    os.makedirs('st2',exist_ok=True)
    for i in map(int,sys.argv[1:]):
        t=STARTS[i]+(STARTS[i+1]-STARTS[i])*{11:.3,9:.6,10:.6,3:.42,14:.6,8:.75}.get(i,.6)
        Image.fromarray(frame2(t)).save(f'st2/{i:02d}.jpg',quality=92)
