from mesin import *
# ================= 3. STORM EMERALDA — sky temples above a cloud sea: amber storm + emerald
SH=[3.52]
def _pagoda(n,seed,rf='#157a58',wl='#ffeccb'):
    r=RS(seed);m=Mesh();y=0;m.add(box(4.4,.45,4.4,.06,1),T(0,.2,0),'#c9a877');m.add(box(3.9,.3,3.9,.05,1),T(0,.55,0),'#e6cfa4');y=.7
    for j in range(n):
        w=2.9*(1-.15*j);h=1.75*(1-.08*j);m.add(box(w,h,w,.04,1),T(0,y+h/2,0),wl)
        for a in range(4):
            Q=T(0,y,0)@R('y',a*90)@T(0,0,w/2)
            for x in(-.5,-.17,.17,.5):m.add(box(.15,h,.14,.02,1),Q@T(x*w,h/2,.03),'#b8432f')
            m.add(box(w+.12,.16,.16,.02,1),Q@T(0,h*.16,.05),'#8e3226');m.add(box(w+.12,.18,.18,.02,1),Q@T(0,h-.12,.05),'#8e3226')
        y+=h;W=w*.5+.95;pr=[(W*1.0,.16),(W*.93,.02),(W*.72,.16),(W*.50,.44),(W*.36,.80),(0,.84)];g=lathe(pr[::1],4,sharp=24);m.add(g,T(0,y-.08,0)@R('y',45)@S(1.38,1,1.38),rf);m.add(lathe([(W*.98,-.06),(W*1.02,.10),(W*.98,.18)],4,sharp=10),T(0,y-.06,0)@R('y',45)@S(1.38,1,1.38),'#ffc53d')
        for a in range(4):q=math.radians(a*90+45);c=W*1.36;m.add(sph(.13,8),T(math.cos(q)*c,y+.06,math.sin(q)*c),'#ffd34a');m.add(lathe([(.02,0),(.16,.06),(.10,.34),(.03,.40)],8),T(math.cos(q)*c,y-.48,math.sin(q)*c),'#ffd34a')
        y+=.62
    m.add(tube([(0,y,0),(0,y+2.0,0)],[.13,.04],8),None,'#ffc53d')
    for i in range(4):m.add(torus(.36-.06*i,.06,16,6),T(0,y+.45+.32*i,0),'#ffd34a')
    return m
def _jendela(n):
    m=Mesh();y=.7
    for j in range(n):
        w=2.9*(1-.15*j);h=1.75*(1-.08*j)
        for a in range(4):
            Q=T(0,y,0)@R('y',a*90)@T(0,0,w/2+.06)
            for x in(-.335,0,.335):m.add(box(w*.17,h*.42,.04,.02,1),Q@T(x*w,h*.52,0),'#ffd98a')
        y+=h+.62
    return m
def _pulau(seed,q):
    r=RS(seed);m=Mesh();P,N,U,I=sph(1,22,.30);a=np.arctan2(P[:,2:],P[:,0:1]);P=P*np.array([1,1,1])*(1+.09*np.sin(a*3+seed)+.06*np.sin(a*5+seed*2));C=np.where(P[:,1:2]>.02,np.array(rgb('#46b873'),float),np.array(rgb('#8a6a4e'),float));m.add((P,N,U,I),S(q),C)
    for i in range(24):
        a=r.rand()*6.28;d=math.sqrt(r.rand())*.86*q;l=(1.9-1.45*d/q)*q*r.uniform(.6,1.1);m.add(lathe([(0,-l),(.13*q,-l*.55),(.27*q,-l*.12),(.24*q,.02)],6,sharp=10),T(math.cos(a)*d,-.10*q,math.sin(a)*d)@R('y',r.uniform(0,60)),shade(['#7a5c46','#94705a','#5f7f70'][i%3],r.uniform(.85,1.12)))
    for i in range(16):
        a=r.rand()*6.28;x,z=math.cos(a)*q*.98,math.sin(a)*q*.98;l=r.uniform(.6,2.2);m.add(tube([(x,.0,z),(x*1.04,-l*.5,z*1.04),(x*1.0,-l,z*1.0)],[.08,.06,.02],5),None,shade('#2f8f60',r.uniform(.8,1.2)))
    return m
ISL=((0,0,-9,6.6),(-10.4,-1.4,-2.5,3.4),(10.6,.8,-7.5,3.6),(-9.6,4.6,-21,4.0),(10.0,7.2,-25,4.4),(-3.2,11.5,-42,4.6),(-19,2,-34,5),(20,5,-40,5.5),(-12,-3,7,2.6),(9.4,-5.2,3.5,2.0),(0,.18,4.0,3.9))
def _storm(s):
    r=RS(6)
    for i,(x,y,z,q) in enumerate(ISL):inst(s,f'pl{i}',lambda:_pulau(i,q),T(x,y,z))
    for i,(n,k,j,dx,dz) in enumerate(((5,1.18,0,0,-3.2),(3,.72,1,-.5,-.3),(3,.76,2,.6,-.4),(4,.85,3,0,-.2),(4,.95,4,0,0),(5,1.0,5,0,0),(4,1.05,6,0,0),(5,1.1,7,0,0))):
        x,y,z,q=ISL[j];M=T(x+dx,y+q*.27,z+dz)@R('y',(0,24,-28,16,-14,0,30,-30)[i])@S(k);inst(s,f'pg{n}{i%2}',lambda:_pagoda(n,i,'#157a58' if i%2==0 else '#1d8f86'),M);inst(s,f'jd{n}',lambda:_jendela(n),M,{'emis':1.3,'nosh':1})
    m=Mesh()# stair from the gate to the terrace
    for i in range(9):m.add(box(4.6-.12*i,.24,.62,.04,1),T(0,1.62+.17*i,-3.7-.5*i),'#efdcb4' if i%2 else '#dcc394')
    m.add(cyl(2.5,.5,.06,28),T(0,3.0,-9.4) if 0 else T(0,1.9,-6.9)@S(0.001),'#efdcb4')
    for sg in(-1,1):
        for i in range(5):m.add(box(.34,1.0,.34,.04,1),T(sg*2.5,2.0+.34*i,-3.7-1.0*i),'#b8432f');m.add(sph(.2,10),T(sg*2.5,2.6+.34*i,-3.7-1.0*i),'#ffd34a')
        m.add(tube([(sg*2.5,2.4,-3.7),(sg*2.5,3.75,-7.7)],.07,6),None,'#b8432f')
    s.add(m,FL)
    for i in range(22):a=r.rand()*6.28;d=r.uniform(4.2,6.0);bongkah(s,T(math.cos(a)*d,1.0,-9+math.sin(a)*d),r.uniform(.25,.6),i%4,'#9a8a78','#d9c8a4','#46b873')
def _awanlaut():
    return None
def tangga_tali(s,a,b,t,n=16,sag=1.4):# rope bridge that rides the wind
    a,b=np.array(a,float),np.array(b,float);sw=.5*angin(t,a[0],a[2]);C=lambda u:a+(b-a)*u+np.array([.0,-sag*4*u*(1-u),sw*4*u*(1-u)]);d=b-a;yaw=math.degrees(math.atan2(-d[2],d[0]));m=Mesh();sd=np.cross(d/np.linalg.norm(d),[0,1,0])*.62
    for i in range(n):
        u=(i+.5)/n;p=C(u);q=C(u+.02);m.add(box(np.linalg.norm(d)/n*.78,.09,1.3,.02,1),T(*p)@R('y',yaw)@R('z',math.degrees(math.atan2(q[1]-p[1],np.hypot(q[0]-p[0],q[2]-p[2])))),['#d9a05f','#c48a4c','#e6b678'][i%3])
    for sg in(-1,1):
        L_=[C(u)+sd*sg+np.array([0,.85+.10*math.sin(u*9+t*2),0]) for u in np.linspace(0,1,18)];m.add(tube(L_,.045,5),None,'#6e4a30')
        for i in range(0,18,2):m.add(tube([L_[i],C(i/17)+sd*sg],.025,4),None,'#6e4a30')
    s.add(m,FL)
def _layar():
    m=Mesh()
    for i in range(4):p=np.array([(.1,.05),(1.9,.55),(2.05,-.05),(.25,-.12)]);m.add(prism(p,.05),R('z',i*90),'#fff1d6' if i%2 else '#ff8a4c');m.add(tube([(0,0,.0),(2.05,-.05,.0)],.05,5),R('z',i*90),'#7a4a34')
    m.add(sph(.22,12),None,'#ffd34a');return m
def storm(t):
    s=stat('storm',_storm);h=SH[0];hit=t-h;kick=pegas(t,h,1,9,2.4);r=RS(5)
    C1,C2,D1,D2='#e8894a','#ffe2b0','#a8557a','#ffb27a'
    for i in range(46):# cloud sea in three moving planes: near fast, far slow
        L_=i%3;z=(9-(i//3)*2.2,-14-(i//3)*2.6,-44-(i//3)*3.4)[L_];x=(r.uniform(-15,15)*(1+.5*L_)+t*(1.1,.6,.3)[L_]*r.uniform(.8,1.2));y=(-6.4,-5.6,-5.0)[L_]+r.uniform(-.8,.9);awan3(s,T(x,y,z)@R('y',i*40),r.uniform(1.5,2.3)*(1+.55*L_),i,C1 if i%2 else D1,C2 if i%2 else D2,.22)
    for i,(x,z,k) in enumerate(((-24,-52,2.6),(26,-58,3.0),(-13,-74,3.4),(14,-80,3.2))):# thunderheads
        for j in range(5):awan3(s,T(x+2*math.sin(j*2+i)+t*.25,-2+j*5.2,z)@R('y',j*70),k*(1.25-.10*j+(.5 if j==4 else 0)),i+j,'#8c4a78','#ffb884',.25)
    tangga_tali(s,(-7.4,.3,-3.4),(-5.0,1.5,-6.4),t,9,.3);tangga_tali(s,(0,1.42,.75),(0,1.55,-3.3),t,9,.18);tangga_tali(s,(5.6,1.5,-7.6),(7.4,1.6,-7.4),t,6,.2);tangga_tali(s,(-7.4,5.4,-19),(-3.6,3.2,-12.5),t,14,1.2);tangga_tali(s,(3.8,3.2,-13),(7.6,8.2,-22),t,16,1.6)
    for x,y,z,k,v in((-12.4,3.8,-2.4,1.0,160),(12.9,5.8,-7.4,1.1,-140),(-6.0,5.0,-11.4,.8,190),(-12,9.8,-20.6,1.2,120),(12.6,13.4,-25,1.3,-110)):tiang(s,(x,y-4.2,z-.2),(x,y,z-.2),.10,'#7a4a34');inst(s,'layar',_layar,T(x,y,z)@R('y',14*angin(t,x,z))@S(k)@R('z',v*t+60*angin(t*.7,x)))
    F_=('#ffffff','#ff8a4c','#1f9d6c','#ffd34a','#c8452f');umbul(s,(-4.9,3.6,-5.0),(-1.7,12.0,-12.0),14,F_,t*1.5,.7,.5,.12*kick);umbul(s,(5.8,3.4,-8.6),(1.7,12.0,-12.0),14,F_,t*1.5,.7,.5,.12*kick);umbul(s,(-11,6.4,-3),(-4,8.4,-12),14,F_,t*1.5,1.2,.55);umbul(s,(11,7.4,-8),(3.4,8.6,-12),14,F_,t*1.5,1.2,.55)
    for i,(x,y,z) in enumerate(((-5.4,5.2,-7.4),(5.4,5.2,-7.8),(-5.0,6.0,-11.4),(5.2,6.2,-11.8))):tiang(s,(x,.8,z),(x,y+.2,z),.09,'#8e3226');kain(s,T(x,y,z)@R('y',180 if x<0 else 0),2.3,1.15,t*1.7,'#157a58' if i%2 else '#ffb52e',i*1.4,'left',.26,9,6)
    for i,(x,y,z,k) in enumerate(((-4.3,1.0,-9.0,.8),(4.5,1.0,-10.2,.85),(-11.6,-.6,-1.4,.7),(11.4,1.7,-9,.7))):pohon(s,T(x,y,z),k,t*1.5,i%3+3,'#167a52','#6fd38a',.11,.02*kick)
    q=RS(2);n=220;a=q.uniform(0,6.28,n);d=np.sqrt(q.uniform(.30,1,n))*5.9;rumput(s,'st',np.c_[np.cos(a)*d,1.95*np.sqrt(np.maximum(0,1-(d/6.6)**2)),-9+np.sin(a)*d],.6,('#2f9a5e','#5fcf86','#1f7f5a','#a4e08a'),t*1.6,.42,.06,3,((0,0,-7),2.6*math.exp(-5*max(0,hit)) if hit>0 else 0))
    m=Mesh()
    for i in range(15):# wind ribbons
        u=(t*r.uniform(.55,.9)+r.rand())%1;x0=-16+32*u;y=r.uniform(1.5,15);z=r.uniform(-26,1);l=r.uniform(2.5,5);k=np.linspace(0,1,12);m.add(tube(np.c_[x0-l*k,y+.35*np.sin(k*5+i+t*3),z+.2*np.cos(k*4)],.05*np.sin(np.pi*np.clip(k,.02,.98))+.004,5),None,'#fff6dc')
    for i in range(58):x,z,v=r.uniform(-10,10),r.uniform(-26,2),r.uniform(13,20);y=18-(t*v+r.uniform(0,20))%20;m.add(box(.035,r.uniform(.6,1.2),.035,.008,1),T(x-y*.18,y,z)@R('z',-10),'#ffe9a0')
    s.add(m,{**FL,'emis':.7,'nosh':1})
    fl=0
    for i,(t0,x,y,z,L_) in enumerate(((.62,-9,19,-36,17),(1.45,12,21,-48,20),(2.55,-7,20,-40,18),(h-.05,-.6,18,-9.3,9.6))):# lightning
        u=t-t0
        if 0<=u<.34:e=1 if u<.09 or .15<u<.24 else .25;fl=max(fl,e*(1 if i==3 else .45));s.add(bolt(i+3,L_,1.1 if i<3 else .55,11,.16 if i<3 else .10),dict(emis=2.6*e,rough=1,spec=0,nosh=1),T(x,y,z)@S(1,1,1))
    gerbang(s,T(0,1.35,4.0),6.9,4.3,['STORM','EMERALDA'],'#c8452f','#126a4c',('#fff6e4','#ffd34a'),'#ffc53d',board=2.6)
    d=.5;yb=3.15;zb=-8.6
    m=Mesh();m.add(cyl(2.3,1.1,.06,8),T(0,2.05,zb)@R('y',22.5),'#dcc394');m.add(cyl(1.9,.16,.05,8),T(0,3.06,zb)@R('y',22.5),'#157a58');s.add(m,FL,T(0,0,0));inst(s,'dudukst',lambda:one(torus(1.62,.09,30,6),'#ffd34a'),T(0,yb+.05,zb)@pencet(t,h,.4))
    if t>h-d:
        u=min(1,(t-h+d)/d);y=yb+(12*(1-u*u) if u<1 else .22*abs(math.sin(9*hit))*math.exp(-6*hit));kartu(s,'MEGA|RAYQUAZA',4.4,T(-2.2*(1-u),y+2.25,zb)@R('y',160*(1-u)+pegas(t,h,8,12,4.5))@R('z',-14*(1-u)+pegas(t,h,4,15,5)),'#126a4c','#ffd34a')
    m=ledak(t,h,50,8,(0,yb,zb),('#ffe27a','#ffffff','#46b873','#ffb52e'),6.2,10,.11,.95)
    if m:s.add(m,{**FL,'emis':.6,'nosh':1})
    pal=dict(SIANG,key=(-.66,.50,.46),kc=(1.75+1.2*fl,1.22+1.1*fl,.72+.9*fl),sky=(.58+.35*fl,.46+.35*fl,.50+.3*fl),gnd=(.60,.38,.34),bgtex=langitan('st','#5a2a5c','#d9643c','#ffd27a',(.40,.30),'#ffe79a',awan='#ffc07a',teduh='#b8505a',k=30,seed=12,ray=11),bias=.05,bgsc=.24,bgu=.5,bgv=0.,bggain=1+.5*fl,fog=lin('#ffb978'),fogd=.0165,fog0=14,center=(0,4,-8),rad=22,expo=.70,sat=1.04,ao=.5,soft=4,pts=[(0,6,zb+3.6,.9+2*fl,.8+2*fl,.5+1.4*fl,4)])
    dust=np.r_[debu(70,6,((-9,0,-20),(9,13,4)),t,(1.0,.66,.22),.024,(1.6,.1,.1)),kabut(16,3,((-14,-5,-20),(14,-1,8)),t,(.050,.030,.018),2.6,1.2)]
    return s,pal,dict(dust=dust,rim=((.70,.46,.18),-1,-.5,20),ray=((1.0,.70,.28),(-13,24,-60),.15,.20),aper=5)
CS=jalur([(0,(4.6,-6.0,24.0),(0,8.4,-2),64,7),(.45,(3.4,-2.2,22.4),(0,6.4,1),62,4),(1.05,(1.3,2.2,20.4),(0,5.8,4),57,1),(1.75,(.1,3.2,18.2),(0,5.6,4),55,0),(2.4,(0,3.7,14.4),(0,5.2,0),56,0)])
CS2=jalur([(1.9,(.9,2.9,13.2),(0,5.2,-4),58,2),(2.35,(.25,3.6,8.6),(0,5.0,-8.6),60,.6),(2.75,(0,3.9,4.2),(0,5.2,-8.6),62,0),(3.1,(-.5,3.8,2.0),(0,5.7,-8.6),60,-.6),(3.52,(-1.0,3.3,1.5),(0,5.95,-8.6),57,-.8),(4.6,(1.1,3.1,1.1),(0,5.9,-8.6),54,.8)])
# ================= 4. AURA SEEKER — crystal meadow at clear morning: cobalt + mint, coral crystal accents
UH=[3.60]
def bukit(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);return .55*np.sin(x*.21+1)*np.cos(z*.16)+.016*np.clip(np.abs(x)-2.6,0,30)**2*(1+.35*np.sin(z*.22+x*.1))+.10*np.sin(x*.9+z*.6)*np.clip(np.abs(x)/4,0,1)
CR=(('#5fe0f0','#1f8fd6'),('#9fb0ff','#5a4fe0'),('#7ff0cf','#1fae9f'),('#ffb199','#ff5f7a'))
def _gugus(seed,ci):# crystal cluster with facet gradient
    r=RS(seed);m=Mesh();A,B=[np.array(rgb(c),float) for c in CR[ci]]
    for i in range(8):
        q=0 if i==0 else r.uniform(.35,.95);a=i*2.4+seed;h=(2.9 if i==0 else r.uniform(.9,2.1));w=.42 if i==0 else r.uniform(.17,.34);g=lathe([(w*.72,-.3),(w,h*.62),(w*.86,h*.70),(0,h)],6,sharp=8);C=B+(A-B)*np.clip(g[0][:,1:2]/h,0,1);g2=np.sin(np.arctan2(g[1][:,2:],g[1][:,0:1])*3+seed+i)*.10+1;m.add(g,T(math.cos(a)*q,0,math.sin(a)*q)@R('y',math.degrees(-a))@R('z',-q*24)@R('y',r.uniform(0,60)),C*g2)
    return m
def _trilit():
    m=Mesh();r=RS(4)
    for x in(-2.5,2.5):m.add((lambda g:(g[0]*(1+.05*np.sin(g[0][:,1:2]*3+x)),*g[1:]))(box(1.35,6.2,1.25,.16,2)),T(x,2.9,0)@R('z',-2.5*np.sign(x)),'#8d9bb8');m.add(sph(.72,12,.3),T(x,6.0,0),'#6cc98a')
    m.add(box(7.2,1.15,1.45,.18,2),T(0,6.55,0)@R('z',1.5),'#a7b4cc');m.add(sph(1.2,14,.18),T(-1.6,7.15,0),'#6cc98a');m.add(sph(.9,14,.18),T(1.9,7.2,0),'#7fdc98')
    return m
def _glif():
    m=Mesh()
    for x in(-2.5,2.5):
        for j in range(4):y=1.3+j*1.25;p=spiral(22,.34,1.6);m.add(tube(p,.045,5),T(x,y,.70)@S(np.sign(x),1,1),'#8ffcff')
    return m
def _aura(s):
    P,N,U,I=plane(76,96,96,96,lambda x,z:bukit(x,z-24));C=np.array(rgb('#4fb06a'),float)+(np.array(rgb('#8fdc7c'),float)-np.array(rgb('#4fb06a'),float))*np.clip(P[:,1:2]/5+.35+.2*np.sin(P[:,0:1]*.7+P[:,2:]*.5),0,1);w=np.clip(1-np.abs(P[:,0:1]+.7*np.sin((P[:,2:]-24)*.18))/1.7,0,1);C=np.where(w>.32,np.array(rgb('#e3cf9f'),float),C);m=Mesh();m.add((P,N,U,I),T(0,0,-24),C);s.add(m,FL);r=RS(8)
    for i in range(34):# stepping stones
        z=14-i*.95;x=-.7*math.sin(z*.18)+r.uniform(-.35,.35);s.add(one(cyl(r.uniform(.34,.6),.14,.05,9),shade('#c9c2b4',r.uniform(.9,1.1))),FL,T(x,float(bukit(x,z))-.02,z)@R('y',i*40)@S(1.25,1,.85))
    for i,(z,k,a) in enumerate(((0,1.0,0),(-22,1.3,-4),(-33,1.7,5))):M=T(0,float(bukit(0,z)),z)@R('y',a)@S(k);inst(s,'trilit',_trilit,M);inst(s,'glif',_glif,M,{'emis':1.3,'nosh':1})
    for i in range(40):x=r.uniform(3,15)*(1 if i%2 else -1);z=r.uniform(-34,13);bongkah(s,T(x,float(bukit(x,z)),z)@R('y',i*30),r.uniform(.25,.85),i%4,'#7484a4','#c3cde0','#6cc98a')
    gunung(s,T(0,0,-66),5,150,24,'#4f8fc0','#8fc8dc','#ffffff');gunung(s,T(20,2,-100),6,210,42,'#6faad6','#b0d8ea','#ffffff')
CP_=[(sg*x,z,k,c) for x,z,k,c in((4.3,8.4,1.0,0),(5.6,5.0,1.35,1),(4.6,1.8,.9,2),(6.6,-1.4,1.7,0),(4.9,-4.8,1.05,3),(7.8,-7,2.0,1),(4.4,-12.4,1.1,2),(6.4,-15,1.8,0),(3.0,-17.6,1.0,3),(9.8,-19,2.6,1),(5.4,-26,2.4,2),(12.5,2,2.4,2),(13,-10,3.0,0),(8.4,-33,3.4,1)) for sg in(-1,1)]
def aura(t):
    s=stat('aura',_aura);h=UH[0];hit=t-h;kick=pegas(t,h,1,9,2.6);zb=-13.2;y0=float(bukit(0,zb));t_=t
    for i,(x,z,k,c) in enumerate(CP_):# crystals ring outward after the landing
        x=x+(.6 if x>0 else -.2);d=math.hypot(x,z-zb);g=.86+.14*(POP((t-h-d*.045)/.45,2.2) if t>h else 0);inst(s,f'gg{i%3}{(c+(i%2))%4 if c!=3 else 3}',lambda:_gugus(i%3+1,(c+(i%2))%4 if c!=3 else 3),T(x,float(bukit(x,z))-.05,z)@R('y',i*47)@S(k*(2-g),k*g,k*(2-g)),dict(rough=.35,spec=.25,emis=.20+.55*math.exp(-3*max(0,t-h-d*.045))*(t>h+d*.045)))
    for i,(x,y,z,k) in enumerate(((-5.2,5.6,-3,.9),(5.6,7.2,-6,1.1),(-7,9.4,-14,1.5),(7.2,11.2,-18,1.7),(-3.4,11.8,-24,1.6),(3.0,8.8,4,.55),(-3.6,7.6,6.5,.5))):# levitating stones with crystal roots
        b=y+.32*math.sin(t*.9+i*1.9);M=T(x,b,z)@R('y',t*7+i*50);bongkah(s,M,(1.05*k,.55*k,1.0*k),i%4,'#7484a4','#c3cde0','#6cc98a');inst(s,f'gg{i%3}{i%3}',lambda:_gugus(i%3+1,i%3),M@T(0,-.25*k,0)@S(.55*k,-.62*k,.55*k),dict(rough=.35,spec=.2,emis=.3))
    r=RS(13);n=1050;x=r.uniform(1.9,13.5,n)*np.where(r.rand(n)>.5,1,-1);z=r.uniform(-30,14.5,n);rumput(s,'au',np.c_[x,bukit(x,z)-.03,z],.66,('#3f9f63','#6fd07c','#2f8a72','#b4ea8a'),t,.40,.06,4,((0,0,zb),3.0*math.exp(-3.5*max(0,hit)) if hit>0 else 0));fx=r.uniform(1.9,6.5,150)*np.where(r.rand(150)>.5,1,-1);fz=r.uniform(10.5,16.4,150);rumput(s,'auf',np.c_[fx,bukit(fx,fz)-.05,fz],1.25,('#2f8f5e','#57c072','#8fe08a'),t,.34,.08,5)
    f0=Mesh();f0.add(tube([(0,0,0),(.02,.5,0),(0,1,0)],.028,5),None,'#3f9f63')
    for a in range(6):q=a*math.pi/3;f0.add(sph(.15,8,.45),T(.17*math.cos(q),1.02,.17*math.sin(q)),'#ffffff')
    f0.add(sph(.10,8),T(0,1.06,0),'#ffc53d');q=RS(17)
    for i in range(110):x=q.uniform(1.8,9)*(1 if i%2 else -1);z=q.uniform(-22,15.5);w=.30*angin(t-.1,x,z);inst(s,'bunga'+str(i%2),lambda:f0 if i%2 else (lambda m:(m.add(tube([(0,0,0),(0,1,0)],.028,5),None,'#3f9f63'),[m.add(sph(.15,8,.45),T(.17*math.cos(a),1.02,.17*math.sin(a)),'#ff9aa8') for a in np.arange(6)*1.047],m.add(sph(.10,8),T(0,1.06,0),'#ffe27a'),m)[-1])(Mesh()),T(x,float(bukit(x,z)),z)@S(q.uniform(.7,1.25))@shear(w,w*.4))
    for i,(x,z,k) in enumerate(((-9.6,7,1.5),(10.2,3.5,1.6),(-11.6,-6,1.8),(11.8,-13,1.9),(-10,-24,2.0))):pohon(s,T(x,float(bukit(x,z)),z),k,t,i%3+6,'#2f8f86','#8fe8b4',.07,.03*kick)
    if t<3.0:# title hangs from the first stone arch
        y=float(bukit(0,0));s.add(one(box(6.3,2.75,.4,.08,1),'#1f3f94'),FL,T(0,y+4.45,.95));m=Mesh();[m.add(box(6.6,.24,.62,.05,1),T(0,y+4.45+q*1.45,.95),'#ff7f7a') for q in(-1,1)];s.add(m,FL)
        for l,yy,c in(('AURA',5.08,'#ffffff'),('SEEKER',3.80,'#8ff4ff')):s.add(one(text3d(l,1.0,.22),c),{**FL,'emis':.3},T(0,y+yy,1.17))
    m=Mesh();cg=sm(t,2.0,h-.12);amp=(cg if t<h else math.exp(-1.2*hit)*.9)# aura ribbons wind inward, then burst round the card
    if amp>.02:
        for j in range(4):
            u=np.linspace(0,1,46);a=u*7.2+j*1.571-t*4.2;R_=(1+(1-cg)*5)*(1.4+2.0*u) if t<h else 2.1+1.0*u+2.2*min(1,hit*1.6)*u;X=R_*np.cos(a);Z=R_*np.sin(a);Y=y0+.3+u*6.4;dp=(sm(t,h-.3,h)*(Z>-.4)*np.clip((3.0-abs(X))/.6,0,1)*np.clip((Y-y0-.9)/.4,0,1)*np.clip((y0+6-Y)/.6,0,1));m.add(tube(np.c_[X,Y,zb+.2+Z],(.10*np.sin(np.pi*np.clip(u,.02,.98))*(1-dp)+.002)*amp**.5,6),None,('#8ffcff','#ffffff','#6fa8ff','#ff9aa8')[j])
        s.add(m,{**FL,'emis':1.5,'nosh':1})
    m=Mesh()
    for i,(q0,hh,yy) in enumerate(((3.0,.4,-.05),(2.3,.38,.32))):m.add(cyl(q0,hh,.07,9),T(0,y0+yy,zb),['#8d9bb8','#b8c4d8'][i])
    s.add(m,FL);yb=y0+.72;d=.40;s.add(one(torus(1.72,.07,34,6),'#8ffcff'),{**FL,'emis':1.4,'nosh':1},T(0,yb+.02,zb))
    if t>h-d:
        u=min(1,(t-h+d)/d);y=yb+(10*(1-u*u) if u<1 else .22*abs(math.sin(9*hit))*math.exp(-6*hit));kartu(s,'MEGA|LUCARIO Z',4.4,T(0,y+2.25,zb+.1)@R('y',-220*(1-u)+pegas(t,h,-8,12,4.5))@R('z',pegas(t,h,-4,15,5)),'#1f3f94','#8ff4ff')
    m=ledak(t,h,46,5,(0,yb,zb),('#8ffcff','#ffffff','#ffb199','#9fb0ff'),6.4,10,.11,.9)
    if m:s.add(m,{**FL,'emis':.7,'nosh':1})
    m=Mesh()
    for i in range(44):# petals on the wind
        u=(t*r.uniform(.10,.2)+r.rand())%1;x=-12+24*u;y=r.uniform(.6,7)+.5*math.sin(t*2+i);z=r.uniform(-18,12);m.add(sph(.10,6,.3),T(x,y,z)@R('x',t*190+i*40)@R('z',i*30),'#ffd3d8' if i%2 else '#ffffff')
    s.add(m,{**FL,'emis':.3,'nosh':1})
    pal=dict(SIANG,key=(.58,.62,.44),kc=(1.80,1.62,1.28),sky=(.50,.66,.92),gnd=(.40,.50,.42),bgtex=langitan('au','#1457c8','#4f9cf0','#cdeeff',(.62,.27),'#fff4cf',awan='#ffffff',teduh='#a9cdf0',k=26,seed=21),bias=.05,bgsc=.24,bgu=.5,bgv=0.,fog=lin('#b5dcf5'),fogd=.0150,fog0=13,center=(0,3,-8),rad=24,expo=.69,sat=1.05,ao=.5,soft=4,pts=[(0,3.4,zb+3,.5,1.0,1.3,3.4)])
    dust=np.r_[debu(90,6,((-8,.4,-24),(8,9,13)),t,(.55,1.0,1.1),.024,(.2,.45,.05)),kabut(12,3,((-12,0,-40),(12,3,-22)),t,(.030,.044,.056),2.6)]
    return s,pal,dict(dust=dust,rim=((.44,.52,.56),1,-.55,20),ray=((1.0,.92,.66),(15,24,-60),.15,.20),aper=5)
CU=jalur([(0,(-5.0,1.5,15.8),(-.6,4.0,0),58,4),(.8,(-2.4,1.25,14.2),(0,4.7,0),56,2),(1.6,(-.2,1.7,12.4),(0,4.8,0),54,0),(2.2,(.6,2.1,5.2),(0,4.4,-12),66,-2),(2.75,(1.9,2.9,-1.2),(0,4.0,-13.2),62,-3),(3.3,(2.4,1.7,-3.6),(0,3.9,-13.2),58,-1),(3.65,(1.5,1.35,-3.4),(0,3.9,-13.2),55,0),(4.6,(-1.3,1.6,-3.6),(0,3.85,-13.2),53,.8)])
