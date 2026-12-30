from kp import *
import kit,sys,time
kit.INK.update(w=4.4,far=150.,a=.95,col=(.020,.014,.022))
RS=np.random.RandomState
SIANG=dict(DAY,key=(-.62,.72,.62),kc=(2.05,1.86,1.50),sky=(.66,.74,.84),gnd=(.50,.42,.36),bg0=(.16,.58,.66),bg1=(.008,.24,.42),expo=.68,sat=1.16,soft=3,ao=.45)
TT=lambda t,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
def POP(u,k=1.7):# overshoot pop, settles naturally
    u=min(1,max(0,u));return 1+(k+1)*(u-1)**3+k*(u-1)**2
# ---------- builders
def tnoise(n,c1,c2,k=60,sz=(30,120),seed=1,kind='blob'):
    def f(d,im):
        r=RS(seed)
        for i in range(k):
            x,y=r.randint(-60,1024,2);w=r.randint(*sz)
            if kind=='blob':d.ellipse((x,y,x+w,y+w*.62),fill=(*(rgb(c2) if i%2 else shade(c1,.90)),255))
            elif kind=='line':d.line([(x+q,y+7*math.sin(q/38+y)) for q in range(0,w*3,12)],fill=(*rgb(c2),255),width=8)
            elif kind=='pave':pass
    return TX('n_'+n,1024,1024,c1,f)
def tbatu(n,c1,c2,seam):# irregular paving, like the Saboteri street
    def f(d,im):
        r=RS(4);q=6;P=np.array([[(i+.5+r.uniform(-.30,.30))/q,(j+.5+r.uniform(-.30,.30))/q] for i in range(q) for j in range(q)]);W=512;y,x=np.mgrid[0:W,0:W]/W;D=np.stack([np.minimum(abs(x-a),1-abs(x-a))**2+np.minimum(abs(y-b),1-abs(y-b))**2 for a,b in P]);o=np.argsort(D,0)[:2];d1=np.sqrt(np.take_along_axis(D,o[:1],0))[0];d2=np.sqrt(np.take_along_axis(D,o[1:2],0))[0];c=np.array([np.array(rgb(c1))*(1-k)+np.array(rgb(c2))*k for k in r.rand(len(P))]);I=c[o[0]];hl=(d2-d1<.030)[...,None];I=np.where(hl,I*1.10,I);m=(d2-d1<.016)[...,None];I=np.where(m,np.array(rgb(seam)),I);im.paste(Image.fromarray(I.clip(0,255).astype(np.uint8)).resize(im.size,Image.LANCZOS))
    return TX('pv_'+n,1024,1024,c1,f)
def sinarbg(n,c1,c2,k=18,rot=0,cy=.5):
    def f(d,im):
        W,H=im.size
        for i in range(k):a=2*math.pi*i/k+rot;b=a+math.pi/k;d.polygon([(W/2,H*cy),(W/2+3000*math.cos(a),H*cy+3000*math.sin(a)),(W/2+3000*math.cos(b),H*cy+3000*math.sin(b))],fill=(*rgb(c2),255))
    return TX('sb_'+n,1024,1820,c1,f)
def langit(s,tx,z=-60,w=80,h=140,y=20,emis=.9):s.add(one(quad(w,h)),dict(tex=tx,rough=1,spec=0,emis=emis,tint=.001 if 0 else 1,nosh=1),T(0,y,z))
def gundukan(s,M,w,h,d,col,n=9,seed=0):# rounded bushes
    r=RS(seed);m=Mesh()
    for i in range(n):m.add(sph(r.uniform(.45,.8)*h,16,.85),T((i+.5)/n*w-w/2+r.uniform(-.1,.1)*w/n,h*.30+r.uniform(0,.2)*h,r.uniform(-.5,.5)*d),shade(col,r.uniform(.82,1.15)))
    s.add(m,FL,M)
def poli(pts,h,col,s,M,mt=None):s.add(one(prism(np.array(pts,float),h),col),{**FL,**(mt or {})},M)
def tebing(s,M,w,h,d,c1,c2,seed=0,n=7,moss=None):# stacked, chiselled rock
    r=RS(seed);m=Mesh()
    for i in range(n):
        x=(i+.5)/n*w-w/2;hh=h*r.uniform(.68,1.0);ww=w/n*r.uniform(1.05,1.35);k=4;y=0
        for j in range(k):
            q=hh/k*r.uniform(.8,1.2);m.add(box(ww*(1-.07*j)*r.uniform(.92,1.05),q,d*(1-.10*j)*r.uniform(.9,1.05),.10,2),T(x+r.uniform(-.1,.1),y+q/2,r.uniform(-.15,.15)*d)@R('y',r.uniform(-9,9))@R('z',r.uniform(-3,3)),shade(c1 if (i+j)%2 else c2,r.uniform(.88,1.1)));y+=q*.93
        if moss:m.add(sph(ww*.62,14,.34),T(x,y,0),shade(moss,r.uniform(.85,1.12)))
    s.add(m,FL,M)
def airterjun(s,M,w,h,t=0,c='#59c9d6',c2='#dffaf6',c3='#2f9fbd'):
    def f(d,im):
        r=RS(3)
        for i in range(34):
            x=r.randint(0,1010);l=r.randint(160,620);y=r.randint(0,1024);q=r.randint(8,26);col=(*rgb(c2 if i%3 else c3),255)
            for o in(-1024,0):d.rounded_rectangle((x,y+o,x+q,y+o+l),q//2,fill=col)
    tx=TX('aj'+c,1024,1024,c,f);u=-(t*.9)%1;P,N,U,I=quad(w,h,(0,u,w/2.6,u+h/4.2));s.add(one((P,N,U,I)),{**FL,'tex':tx,'emis':.22},M@T(0,h/2,0));m=Mesh();r=RS(5)
    for i in range(16):m.add(sph(r.uniform(.22,.5)*(1+.12*math.sin(t*7+i)),12,.8),T(r.uniform(-.55,.55)*w,.10+.10*math.sin(t*6+i*2),.25+r.uniform(0,.5)),c2 if i%3 else '#b8eef0')
    s.add(m,{**FL,'emis':.25},M)
def airdatar(s,M,w,d,t=0,c='#2fa5b8',c2='#9be6e4',rep=5.):
    P,N,U,I=flatq(w,d,rep);U=U+np.array([0,t*.10]);s.add(one((P,N,U,I)),{**FL,'tex':tnoise('air'+c,c,c2,54,(30,90),2,'line'),'emis':.10},M)
def bintang4(r1,r2,n=4,curl=.0):
    p=[]
    for i in range(n*2):a=math.pi*i/n+(curl if i%2 else 0);r=r1 if i%2==0 else r2;p.append((r*math.cos(a),r*math.sin(a)))
    return np.array(p)
def baling(s,M,k=1.,ang=0,c='#5ac8f0',c2='#d8f6ff',hub='#2b2f52'):# the ninja spinner itself, turning like a windmill
    Q=M@R('z',ang);b=bintang4(1.0*k,.30*k,4,.34);s.add(one(prism(b,.12*k),c),{**FL,'emis':.10},Q@T(0,0,-.06*k));m=Mesh();m.add(prism(bintang4(.70*k,.17*k,4,.30),.03*k),T(0,0,.07*k),c2);m.add(cyl(.17*k,.12*k,.03*k,20),T(0,0,.04*k)@R('x',90),hub);m.add(torus(.17*k,.035*k,24,8),T(0,0,.15*k),'#f2c14a');s.add(m,FL,Q)
def tiang(s,a,b,r,col):s.add(one(tube([a,b],r,9),col),FL)
def pondok(s,M,w=3.,d=2.6,h=2.2,wall='#f2e3c0',beam='#7a4a34',rf='#1f7f86',lit='#ffd98a',rh=1.5,noren=None,stilt=0):# ninja-village house: timber frame, curved deep roof, round window
    m=Mesh();M=M@T(0,stilt,0);m.add(box(w,h,d,.04,1),T(0,h/2,0),wall)
    for x in(-w/2,-w*.16,w/2):m.add(box(.16,h,.16,.02,1),T(x,h/2,d/2+.02),beam)
    for y in(.12,h*.62,h-.08):m.add(box(w+.1,.14,.14,.02,1),T(0,y,d/2+.03),beam)
    if stilt:
        for x in(-w*.42,w*.42):
            for z in(-d*.38,d*.38):m.add(cyl(.12,stilt,.02,8),T(x,-stilt,z),beam)
        m.add(box(w+.9,.14,d+1.2,.03,1),T(0,-.02,.3),'#b5794a')
    # flared roof
    n=9;pr=[(-1,0),(-.86,.10),(-.55,.42),(-.22,.80),(0,1.0),(.22,.80),(.55,.42),(.86,.10),(1,0)];o=[(x*(d/2+.75),y*rh) for x,y in pr]+[(x*(d/2+.75)*.97,y*rh-.20) for x,y in pr[::-1]];m.add(prism(np.array(o),w+1.1),T(-(w+1.1)/2,h-.05,0)@R('y',90),rf)
    for i in range(int((w+1.1)/.34)+1):
        x=-(w+1.1)/2+i*.34;pts=[(x,h-.05+y*rh+.05,z*(d/2+.75)) for z,y in pr];m.add(tube(pts,.055,6),None,shade(rf,1.18 if i%2 else .84))
    m.add(cyl(.16,w+1.4,.05,10),T((w+1.4)/2,h+rh,0)@R('z',90),shade(rf,.7))
    s.add(m,FL,M);c=Mesh();c.add(cyl(.46,.05,.01,26),T(w*.20,h*.40+.0,d/2+.02)@R('x',90),beam);s.add(c,FL,M);s.add(one(cyl(.38,.07,.01,26),lit),{**FL,'emis':.5},M@T(w*.20,h*.40,d/2+.02)@R('x',90));b=Mesh();b.add(box(.05,.76,.04,.01,1),T(w*.20,h*.40,d/2+.11),beam);b.add(box(.76,.05,.04,.01,1),T(w*.20,h*.40,d/2+.11),beam);b.add(box(.62,h*.56,.05,.01,1),T(-w*.33,h*.30,d/2+.03),'#4a2f2a');s.add(b,FL,M)
    if noren:
        for i in range(3):bx(s,.26,.52,.03,M@T(-w*.33-.28+i*.28,h*.55,d/2+.12),noren if i%2==0 else shade(noren,.85))
def daunbulat(s,M,k=1.,col='#2f9a86',seed=0,n=7):# the round leaf sprays around Froakie
    r=RS(seed);m=Mesh()
    for i in range(n):
        a=math.radians(r.uniform(25,155));L_=r.uniform(.7,1.4)*k;x,y=math.cos(a)*L_,math.sin(a)*L_;m.add(tube([(0,0,0),(x*.4,y*.6,0),(x,y,0)],.025*k,5),None,shade(col,.6))
        for j in range(5):
            u=.35+.65*j/4;sg=1 if j%2 else -1;m.add(sph(.15*k*(1.15-.4*u),12,1),T(x*u+sg*.11*k*math.sin(a),y*u-sg*.11*k*math.cos(a),.02*j)@S(1,1,.35),shade(col,r.uniform(.85,1.3)))
    s.add(m,FL,M)
def gerbang(s,M,w,h,lines,cp='#ff7a4d',cb='#1f7f6a',ct=('#ffffff','#ffe05a'),trim='#ffc83c',th=.8,board=1.9,top='ball',sub=None):
    m=Mesh()
    for sg in(-1,1):m.add(box(th,h,th,.05,1),T(sg*(w/2-th/2),h/2,0),cp);m.add(box(th*1.35,.5,th*1.35,.05,1),T(sg*(w/2-th/2),.25,0),'#efe6d6')
    y=h+board/2+.14;m.add(box(w+.3,board,.55,.04,1),T(0,y,0),cb)
    for q in(-1,1):m.add(box(w+.75,.28,.85,.04,1),T(0,y+q*(board/2+.10),0),trim)
    if top=='ball':
        for sg in(-1,1):m.add(sph(.55,22),T(sg*(w/2-.3),y+board/2+.68,0),trim)
    s.add(m,FL,M);n=len(lines);sz=board/(n+.55)*.74
    for i,l in enumerate(lines):
        g=text3d(l,sz,.18);P=g[0];ww=P[:,0].max()-P[:,0].min();k=min(1,(w-.35)/ww);s.add(one(g,ct[i%len(ct)]),{**FL,'emis':.12},M@T(0,y+((n-1)/2-i)*sz*1.32,.28)@S(k,1,1))
    return y+board/2
def kristal(s,M,h,c,seed=0):
    r=RS(seed);b=[(.32*math.cos(a),.32*math.sin(a)) for a in np.linspace(0,2*math.pi,6)[:-1]];P=[];N=[];I=[];q=.62
    for i in range(5):
        a,b2=np.array([*b[i]]),np.array([*b[(i+1)%5]]);A=(a[0]*.6,0,a[1]*.6);B=(b2[0]*.6,0,b2[1]*.6);C=(b2[0],h*q,b2[1]);D=(a[0],h*q,a[1]);E=(0,h,0)
        for tri in((A,B,C),(A,C,D),(D,C,E)):
            p=np.array(tri,float);n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n)+1e-9;n=n if n@(p.mean(0)*np.array([1,0,1]))>0 else -n;k=len(P)*3;P.append(p);N.append(np.tile(n,(3,1)));I.append([k,k+1,k+2])
    P=np.concatenate(P);s.add(one((P,np.concatenate(N),np.zeros((len(P),2)),np.array(I)),c),dict(rough=.4,spec=.2,emis=.18,two=1),M)
def lilin(s,M,k=1.,t=0,seed=0,c='#f4ecff'):# candle
    m=Mesh();m.add(lathe([(0,0),(.20,0),(.21,.10),(.17,.14),(.16,.72),(.13,.78),(0,.80)],16),S(k),c)
    for i in range(3):m.add(sph(.05,8,1.8),S(k)@T(.15*math.cos(i*2.1+seed),.60-.08*i,.15*math.sin(i*2.1+seed)),c)
    s.add(m,FL,M);f=1+.10*math.sin(t*11+seed*2);s.add(one(lathe([(0,0),(.09,.08),(.10,.17),(.05,.32),(0,.44)],12),'#ffb23c'),dict(emis=2.2,rough=1,spec=0,nosh=1),M@S(k)@T(0,.82,0)@S(1,f,1));s.add(one(lathe([(0,0),(.045,.05),(.05,.10),(0,.24)],10),'#fff3b8'),dict(emis=3.2,rough=1,spec=0,nosh=1),M@S(k)@T(0,.85,.05)@S(1,f,1))
def spiral(n,k,turn=2.2,r0=.08,r1=.0,w=.16):
    a=np.linspace(0,turn*2*math.pi,n);r=k*(r0+(1-r0)*a/a[-1]);return np.c_[r*np.cos(a),r*np.sin(a),np.zeros(n)]
def kotak(s,M,w,h,d,c1,c2,open_=0.,rib='#ffffff',pat=None):# gift box, four flaps fold out as it opens
    t=.08;m=Mesh();m.add(box(w,t,d,.02,1),T(0,t/2,0),shade(c1,.7));s.add(m,FL,M);tx=pat
    for a,ww,off in((0,w,d/2),(180,w,d/2),(90,d,w/2),(270,d,w/2)):
        Q=M@R('y',a)@T(0,t,off)@R('x',open_*104);bx(s,ww,h,t,Q@T(0,h/2,0),c1)
        if tx is not None:panel(s,ww*.985,h*.985,Q@T(0,h/2,t/2+.006),tx,1.6)
        bx(s,.30,h,.04,Q@T(0,h/2,t/2+.03),rib)
def tutup(s,M,w,d,c1,c2,rib='#ffffff',bow=1.):
    m=Mesh();m.add(box(w+.22,.42,d+.22,.05,2),T(0,.21,0),c2);m.add(box(.34,.45,d+.25,.03,1),T(0,.21,0),rib);m.add(box(w+.25,.45,.34,.03,1),T(0,.21,0),rib)
    for sg in(-1,1):
        q=np.linspace(0,2*math.pi,18);m.add(tube(np.c_[sg*(.42+.42*np.cos(q))*bow,.62+.30*np.sin(q)*bow+.12*(1+np.cos(q)),.0*q],.10*bow,8),None,rib);m.add(tube([(0,.55,.1),(sg*.35,.45,.35),(sg*.55,.16,d*.30)],.07*bow,7),None,rib)
    m.add(sph(.20*bow,14),T(0,.62,.05),shade(rib,.92));s.add(m,FL,M)
def konfeti(s,t,n=40,box_=((-5,5),(0,9),(-6,2)),seed=3,cols=('#ff7a4d','#ffd34a','#3fb6c8','#ffffff','#ff8fb0')):
    r=RS(seed);m=Mesh()
    for i in range(n):x,z=r.uniform(*box_[0]),r.uniform(*box_[2]);y=box_[1][0]+(r.uniform(0,1)*(box_[1][1]-box_[1][0])-t*r.uniform(.8,1.7))%(box_[1][1]-box_[1][0]);m.add(box(.16,.09,.015,.004,1),T(x+.3*math.sin(t*2+i),y,z)@R('y',t*200*r.uniform(.5,1.5)+i*40)@R('x',t*160+i*70),cols[i%len(cols)])
    s.add(m,{**FL,'emis':.2,'nosh':1})
def foto(s,n,h,M,**k):return cutphoto(s,n,h,M,emis=.62,**k)
FM=dict(W=540,H=960,ss=2)
# ================= NINJA SPINNER: water village from Froakie, Frogadier and Greninja
def _desaair(s,t=0,near=1):
    airdatar(s,T(0,-.35,-12),46,44,t)
    for x,z,k in((-3.4,1.6,1.0),(-2.2,.2,.8),(3.2,.8,.95),(2.3,-1.0,.7),(-4.4,-1.6,1.1),(4.6,-2.4,1.0)):m=Mesh();m.add(sph(.95*k,18,.30),T(x,-.28,z),'#7f93a8');m.add(sph(.86*k,16,.25),T(x,-.14,z),'#8fce74');s.add(m,FL)
    tebing(s,T(-6.6,-.6,-8.5),7,8.5,3,'#2d7f93','#3a93a0',1,5,'#5fc06a');tebing(s,T(6.8,-.6,-9),7,9.5,3,'#2d7f93','#3a93a0',2,5,'#5fc06a');tebing(s,T(0,-.6,-15),22,10.5,3,'#3d8fa8','#4aa3b4',3,11,'#7fcf72')
    airterjun(s,T(-1.9,-.4,-12.9),3.2,10.6,t);airterjun(s,T(4.0,-.4,-13.0),1.7,10.0,t+3);airterjun(s,T(-6.0,-.4,-6.7),1.3,7.6,t+1)
    pondok(s,T(-5.3,.2,-5.0)@R('y',24),3.4,2.6,2.3,noren='#ff7a6b',stilt=.7);pondok(s,T(5.4,.2,-5.8)@R('y',-22),3.5,2.6,2.4,wall='#ffe9c9',rf='#e0605a',noren='#3fb0c8',stilt=.9);pondok(s,T(5.6,7.9,-10),2.6,2.2,1.9,rf='#1f7f86');pondok(s,T(-6.6,7.3,-9),2.6,2.2,1.9,rf='#e08a3a')
    for (x,y,z,k,v) in((-3.0,5.9,-6.0,1.25,120),(3.2,7.2,-7.4,1.5,-90),(.9,11.3,-13,1.7,70)):tiang(s,(x,-.4,z-.2),(x,y,z-.2),.12,'#7a4a34');baling(s,T(x,y,z+.1),k,t*v+x*20)
    # sky shards from the Greninja art
    r=RS(6)
    for i,(x,y,c) in enumerate(((-7,14.5,'#ff9fb4'),(-3.4,17.8,'#ffc07a'),(5.5,16.4,'#ff8f9d'),(8.6,12.5,'#ffd59a'),(1.2,20.5,'#ff9fb4'),(-9.5,19,'#ffc07a'))):poli([(-1.4,-.5),(.2,-.9),(1.5,.1),(.1,.9)],.1,c,s,T(x,y,-24)@R('z',i*47)@S(1.5),{'emis':.45,'nosh':1})
    for i,(x,y,z,k) in enumerate(((-6,13,-30,1.9),(7,15.5,-32,2.2))):cloudm(s,T(x,y,z),k,i,'#ffffff',.5)
def ninja(t=1.5,**k):
    k={**FM,**k};s=Scene();_desaair(s,t);g=POP((t-.1)/.7);gerbang(s,T(0,-6*(1-g),-3.4),6.7,3.9,['NINJA','SPINNER'],'#ef5f57','#1c6d84',('#ffffff','#ffe05a'),'#ffc83c',board=2.6)
    e=POP((t-.75)/.75,1.1);y=-4.2+4.35*e;poke(s,'greninja',4.0,T(.15,y,-.6)@R('z',-6),emis=.62);m=Mesh();r=RS(2)
    for i,q in enumerate((1.0,1.6,2.3)):m.add(torus(q*(1+.10*math.sin(t*3+i)),.05,44,6),T(.1,-.30,-.6)@S(1,.2,.62),'#e9fffb')
    for i in range(34):a=r.rand()*6.28;v=r.uniform(.5,1);u=(t*1.1*v+r.rand())%1;m.add(sph(r.uniform(.05,.15)*(1-u*.4),10),T(.1+math.cos(a)*(.5+1.7*u),-.2+3.0*v*u-3.0*u*u,-.5+math.sin(a)*(.4+1.*u)),'#eafffb' if i%3 else '#7fdcea')
    s.add(m,{**FL,'emis':.35,'nosh':1})
    for x,z,q,c,sd in((-3.0,3.1,1.5,'#1f8f7f',1),(3.1,3.2,1.6,'#2f9a5e',2),(-1.9,3.6,1.0,'#58b84e',3),(2.0,3.8,.9,'#1f8f7f',5)):daunbulat(s,T(x,-.7,z),q,c,sd)
    u=TT(t,0,3);return render(s,(-.9+1.0*u,1.35,8.6-.5*u),(.0,3.0,-3),fov=52,light=dict(SIANG,center=(0,3,-4),rad=11),foc=8.8,aper=6,**k)
def nyambung(t=1.6,**k):# the three cards stand as a folding screen in the stream
    k={**FM,**k};s=Scene();_desaair(s,t);bx(s,8.6,.34,1.7,T(0,-.06,-.4),'#b5794a');m=Mesh()
    for i in range(12):m.add(box(.70,.08,1.8,.02,1),T(-4.0+i*.73,.14,-.4),shade('#d9a066',.92+.12*(i%3)))
    s.add(m,FL);h=4.0;w=h*.716;j=1-TT(t,.5,1.3)
    for i,(n,x,a) in enumerate((('froakie',-1,9),('greninja_sar',0,0),('frogadier',1,-9))):
        M=T(x*(w*.992+.55*j),.18+h/2,-.4+.16*abs(x))@R('y',a*(1+2.4*j)*1.);card(s,n,h,M,emis=.45);bx(s,w+.14,h+.14,.09,M@T(0,0,-.10),'#ffc83c')
    for x,z,q,c,sd in((-3.4,2.2,1.5,'#1f8f7f',1),(3.4,2.3,1.6,'#2f9a5e',2)):daunbulat(s,T(x,-.7,z),q,c,sd)
    r=RS(4);m=Mesh()
    for i in range(18):m.add(sph(r.uniform(.05,.14),10),T(r.uniform(-4,4),(r.uniform(0,6)+t*.6)%6,r.uniform(.4,1.6)),'#e4fffb')
    s.add(m,{**FL,'emis':.3,'nosh':1});u=TT(t,0,3);return render(s,(-2.4+2.4*u,2.1,8.6+.4*u),(0,2.75,-2),fov=54,light=dict(SIANG,center=(0,3,-4),rad=11),foc=8.8,aper=6,**k)
def cinccino(t=1.2,**k):# lace, heart pillow, gingham: the room in the Cinccino art
    k={**FM,**k};s=Scene()
    def ging(d,im):
        for i in range(8):d.rectangle((i*128,0,i*128+64,1024),fill=(150,196,226,255))
        o=Image.new('RGBA',im.size,(0,0,0,0));q=ImageDraw.Draw(o)
        for i in range(8):q.rectangle((0,i*128,1024,i*128+64),fill=(86,146,196,120))
        im.alpha_composite(o)
    def dots(d,im):
        for i in range(8):
            for j in range(8):x,y=i*128+(64 if j%2 else 0),j*128;d.ellipse((x,y,x+58,y+58),fill=(255,248,236,255))
    gi=TX('ging',1024,1024,'#f7fbff',ging);do=TX('dots',1024,1024,'#f0824a',dots);wp=TX('wp',1024,1024,'#fff1da',lambda d,im:[d.ellipse((x*171+(85 if y%2 else 0),y*128,x*171+(85 if y%2 else 0)+34,y*128+34),fill=(244,196,140,255)) for x in range(7) for y in range(8)])
    panel(s,16,13,T(0,6,-4),wp,3.2);s.add(one(flatq(16,10,3.)),{**FL,'tex':gi},T(0,0,-1));m=Mesh()
    for sg in(-1,1):
        for i in range(7):m.add(tube([(sg*(4.4-i*.30),9.6,-3.5+.12*(i%2)),(sg*(4.2-i*.22),5.2,-3.4),(sg*(4.9-i*.10),1.0,-3.4+.1*(i%2))],.24,8),None,'#ffffff' if i%2 else '#d9ecf6')
    m.add(cyl(.10,11,.03,10),T(5.5,9.7,-3.4)@R('z',90),'#e0a23c')
    for i in range(15):m.add(sph(.36,12,.8),T(-4.9+i*.7,9.25,-3.2),'#ffffff' if i%2 else '#ffdcc4')
    s.add(m,FL)
    for sg in(-1,1):m=Mesh();m.add(lathe([(.10,0),(.34,.1),(.10,.3),(.08,1.2)],16),T(sg*3.7,0,-2.4)@S(1.3),'#e0a23c');m.add(lathe([(.72,0),(.42,.85),(.0,.86)],20),T(sg*3.7,1.45,-2.4)@S(1.3),'#ffcf5a');s.add(m,{**FL,'emis':.25})
    def hati(k_):a=np.linspace(0,2*math.pi,50);return np.c_[16*np.sin(a)**3,13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a)]*k_/16
    for x,y,z,q,c,a in((-2.7,1.3,-.9,1.35,'#ff9fa8',12),(2.75,1.0,-.6,1.0,'#ffd36a',-14)):s.add(one(prism(hati(q),.5),c),FL,T(x,y,z)@R('z',a));s.add(one(prism(hati(q*1.17),.2),'#fff6ea'),FL,T(x,y,z+.05)@R('z',a))
    for x,z,q,a in((-1.6,-2.0,1.5,8),(1.7,-2.1,1.6,-10)):s.add(one(box(q*1.5,q,.7,.3,4)),{**FL,'tex':do},T(x,q*.55,z)@R('z',a))
    e=POP((t-.1)/.6);poke(s,'cinccino',4.1*e+.01,T(-.55,.02,.2)@R('z',2*math.sin(t*3)),emis=.55);f=POP((t-.5)/.6);card(s,'cinccino',2.7,T(2.05,2.6-6*(1-f),.9)@R('z',-7)@R('y',-14),emis=.45)
    u=TT(t,0,2.5);return render(s,(.7-.9*u,2.3,8.7-.6*u),(0,2.75,-1),fov=50,light=dict(SIANG,kc=(1.95,1.72,1.42),bg0=(1,.9,.8),bg1=(1,.9,.8),center=(0,3,-1),rad=8),foc=8.3,aper=7,**k)
# ================= ABYSS EYE: black marble cliffs, acid green, candles, the eye
JUR=dict(SIANG,key=(.45,.70,.60),kc=(1.25,.95,1.55),sky=(.46,.34,.66),gnd=(.30,.16,.30),bg0=(.30,.03,.26),bg1=(.030,.006,.075),expo=.80,rc=(.4,.1,.5),sat=1.2)
def _marmer():
    def f(d,im):
        r=RS(8)
        for i in range(46):
            x,y=r.randint(0,1024,2);p=[(x,y)]
            for j in range(9):p.append((p[-1][0]+r.randint(-30,60),p[-1][1]+r.randint(10,60)))
            d.line(p,fill=(*((226,220,236) if i%4 else (150,214,60)),255),width=int(r.randint(3,11)),joint='curve')
    return TX('marmer',1024,1024,'#2b2338',f)
def _jurang(s,t=0):
    mr=_marmer();s.add(one(flatq(40,60,5.)),{**FL,'tex':mr},T(0,0,-10));r=RS(3)
    for x,z,h,w,a in((-6.4,-6,9,3.4,8),(6.6,-6.5,10,3.6,-8),(-8.8,-11,13,4,5),(9.2,-12,14,4.4,-6),(-4.6,-13,6.5,3,3),(5.0,-14,7.2,3,-4)):
        pts=[(-w/2,0),(w/2,0),(w*.40,h*.45),(w*.22,h*.62),(w*.16,h),(-w*.05,h*.80),(-w*.20,h*.88),(-w*.38,h*.5)];P,N,U,I=prism(np.array(pts),1.6);U=P[:,:2]/5.;s.add(one((P,N,U,I)),{**FL,'tex':mr},T(x,-.1,z)@R('z',a*.4)@R('y',a))
    for i,(x,z,q) in enumerate(((-3.7,.8,1.1),(-4.6,-1.2,1.5),(3.9,.6,1.2),(4.9,-1.6,1.6),(-3.1,-3.2,1.0),(3.3,-3.6,1.1))):lilin(s,T(x,0,z),q,t,i,'#efe6ff' if i%2 else '#ffe3f0')
    for sg in(-1,1):
        p=spiral(40,1.0,2.0);m=Mesh();m.add(tube([(0,0,0),(0,4.4,0)],.12,8),T(sg*4.3,0,-4.4),'#4a2b52');m.add(tube(p*np.array([sg,1,1]),.20,9),T(sg*3.6,5.2,-4.4),'#f08a3c');m.add(tube(p*np.array([sg,1,1])*.98+np.array([0,0,.16]),.07,7),T(sg*3.6,5.2,-4.4),'#ffd36a');s.add(m,FL)
def _mata(s,M,k,t=0,buka=1.):# the eye over the abyss
    a=np.linspace(0,math.pi,26);o=np.r_[np.c_[2.6*np.cos(a),1.35*buka*np.sin(a)**.8],np.c_[-2.6*np.cos(a[1:-1]),-1.35*buka*np.sin(a[1:-1])**.8]]*k
    for q,c,z,e in((1.18,'#120a1c',0,.0),(1.0,'#c6ff4a',.08,.75)):s.add(one(prism(o*q,.10),c),{**FL,'emis':e,'nosh':1},M@T(0,0,z))
    for r_,c,z,e in((1.12,'#7a2fb0',.20,.6),(.86,'#ff4fa8',.24,.7)):s.add(one(cyl(r_*k*min(1,buka*1.05),.06,.01,40),c),{**FL,'emis':e,'nosh':1},M@T(0,0,z)@R('x',90))
    for i in range(12):b=i*math.pi/6+t*.3;s.add(one(prism(np.array([(2.95,-.10),(3.7+.25*math.sin(t*3+i*2),0),(2.95,.10)])*k,.06),'#ff4fa8' if i%2 else '#c6ff4a'),{**FL,'emis':.7,'nosh':1},M@T(0,0,-.05)@R('z',math.degrees(b))@S(1,1.6,1))
def abyss(t=1.8,**k):
    k={**FM,**k};s=Scene();_jurang(s,t);langit(s,sinarbg('ab','#1c0b30','#2c0f47',20,.1,.40),-34,60,104,14,.55);_mata(s,T(0,10.6,-18),1.75,t,.12+.88*TT(t,.3,.9))
    g=POP((t-.05)/.7);gerbang(s,T(0,-6*(1-g),-3.6),6.6,3.7,['ABYSS','EYE'],'#6a3aa0','#1d1230',('#ffffff','#c6ff4a'),'#ff5fb0',board=2.6);e=TT(t,.8,1.6);poke(s,'darkrai',5.0*(.5+.5*e),T(.1,.35+.12*math.sin(t*2)+3*(1-e),-1.0-8*(1-e)),emis=.85)
    u=TT(t,0,3);return render(s,(1.0-1.0*u,1.25,8.6-.4*u),(0,3.4,-3),fov=52,light=dict(JUR,center=(0,3,-3),rad=11,pts=[(-3.7,2.0,1.4,3.2,1.6,.5,2.4),(3.9,2.2,1.2,3.2,1.6,.5,2.6),(0,3.5,1.5,1.2,.5,1.6,3.5)]),foc=9,aper=6,**k)
def gwynn(t=1.2,**k):# candle bokeh street
    k={**FM,**k};s=Scene();langit(s,TX('bokeh',1024,1820,'#f08a2c',lambda d,im:[d.ellipse((x-q,y-q,x+q,y+q),fill=(*rgb(c),255)) for x,y,q,c in zip(RS(1).randint(0,1024,60),RS(2).randint(0,1820,60),RS(3).randint(24,120,60),(['#ffb84a','#ffd66e','#e0603a','#f7a03a','#b04a86']*12))]),-22,46,82,12,.62);s.add(one(flatq(24,24,3.)),{**FL,'tex':tbatu('ung','#7a4a86','#94589a','#3c2148')},T(0,0,-6))
    for i,(x,z,q) in enumerate(((-3.6,1.6,1.7),(-2.6,.2,1.2),(3.4,1.4,1.9),(2.5,.0,1.3),(-4.6,-1.6,2.6),(4.7,-2.0,2.8),(-3.0,-3.6,1.8),(3.2,-3.8,2.0),(-6.2,-5,3.4),(6.2,-5.4,3.6))):lilin(s,T(x,0,z),q,t,i,['#f4ecff','#ffe0ee','#e6f0ff'][i%3])
    for sg in(-1,1):p=spiral(46,1.9,2.2)*np.array([sg,1,1]);m=Mesh();m.add(tube(p,.36,10),T(sg*3.5,8.0,-5),'#7a2b3c');m.add(tube(p+np.array([0,0,.28]),.12,8),T(sg*3.5,8.0,-5),'#ffc83c');m.add(tube([(sg*3.5,0,-5.2),(sg*3.5,6.6,-5.2)],.20,9),None,'#4a2b52');s.add(m,FL)
    e=POP((t-.1)/.6);card(s,'gwynn',4.7,T(0,2.9-7*(1-e),-.8)@R('y',12*math.sin(t*1.1))@R('z',-3),emis=.5);bx(s,2.4,.5,1.3,T(0,.25,-.8),'#5b2d6e');u=TT(t,0,2.5);return render(s,(-1.6+1.4*u,1.5,8.2),(0,3.1,-2),fov=50,light=dict(JUR,kc=(1.9,1.35,1.1),sky=(.7,.48,.55),bg0=(.8,.3,.05),bg1=(.8,.3,.05),expo=.72,center=(0,3,-2),rad=9,pts=[(-3,2.6,2,3.5,1.9,.6,3),(3,2.8,2,3.5,1.9,.6,3)]),foc=8.6,aper=9,**k)
def egawa(t=1.5,**k):
    k={**FM,**k};s=Scene();_jurang(s,t);langit(s,sinarbg('eg','#3a1466','#4f1f86',22,.05,.42),-34,60,104,14,.7);e=POP((t-.05)/.8,1.2);M=T(0,-8*(1-e),-1.6);m=Mesh()
    for x in(-2.5,0,2.5):m.add(cyl(.10,1.9,.02,8),T(x,0,-.3),'#241433')
    m.add(box(6.6,.3,.7,.04,1),T(0,1.95,-.1),'#ff5fb0');s.add(m,FL,M)
    for i,(n,x,y,a) in enumerate((('darkrai_sar',-2.55,5.6,10),('darkrai_mur',2.65,5.9,-9))):card(s,n,3.5,M@T(x,y,-.9)@R('z',a+2*math.sin(t*2+i)),emis=.6)
    foto(s,'egawa2',5.6,M@T(.45,1.75,-.25));s.add(one(text3d('AKIRA',1.0,.22),'#ffffff'),{**FL,'emis':.3},M@T(-.75,1.55,.55));s.add(one(text3d('EGAWA',1.0,.22),'#c6ff4a'),{**FL,'emis':.3},M@T(.45,.38,.75));u=TT(t,0,2.5);return render(s,(.9-.9*u,1.9,8.8-.5*u),(0,3.55,-2),fov=51,light=dict(JUR,center=(0,3,-3),rad=11,pts=[(0,4,3,1.2,.9,1.6,4)]),foc=9.2,aper=5,**k)
if __name__=='__main__':
    os.makedirs('fr',exist_ok=True) if 0 else None;r=[]
    for n in sys.argv[2:]:
        t0=time.time();im=globals()[n](W=int(sys.argv[1]),H=int(sys.argv[1])*16//9,ss=2);save(im,f'fr/{n}.png' if 0 else f'fr/{n}.jpg',93);print(n,round(time.time()-t0,1),flush=True);r.append(cv2.resize(im,(432,768),interpolation=cv2.INTER_AREA))
    Image.fromarray(np.hstack(r)).save('/tmp/d.jpg',quality=92)
