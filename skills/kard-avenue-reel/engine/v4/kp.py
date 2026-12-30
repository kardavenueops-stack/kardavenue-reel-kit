"""kampung kit: inked, flat-coloured everyday Indonesian places"""
from kit import *
import json
FL=dict(rough=1.,spec=0.); GL=dict(rough=.35,spec=.35)
def TX(n,w,h,bg,fn): return tex(n,lambda:_dr(w,h,bg,fn))
def _dr(w,h,bg,fn):
    im=Image.new('RGBA',(w,h),bg if isinstance(bg,tuple) else (*rgb(bg),255)); fn(ImageDraw.Draw(im),im); return np.array(im)
INKC=(52,38,40,255)
import kit; kit.INK.update(w=3.2,far=95.)
def shade(c,k): c=rgb(c) if isinstance(c,str) else c; return tuple(int(min(255,max(0,v*k))) for v in c[:3])
def quad(w,h,uv=(0,0,1,1)):
    P=np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]],float);N=np.tile([0,0,1.],(4,1));u0,v0,u1,v1=uv;U=np.array([[u0,v1],[u1,v1],[u1,v0],[u0,v0]],float);return P,N,U,np.array([[0,1,2],[0,2,3]])
def one(g,col=(255,255,255),M=None): m=Mesh();m.add(g,M,col);return m
def flatq(w,d,uv=1.): # ground quad y up, repeated texture
    P=np.array([[-w/2,0,d/2],[w/2,0,d/2],[w/2,0,-d/2],[-w/2,0,-d/2]],float);N=np.tile([0,1.,0],(4,1));U=np.array([[0,0],[w/uv,0],[w/uv,d/uv],[0,d/uv]],float);return P,N,U,np.array([[0,1,2],[0,2,3]])
# ---- characters and cards
_AS={}
def chtex(n):
    def f(): i=cv2.imread(f'{HERE}/ch/x_{n}.png',-1); return cv2.cvtColor(i,cv2.COLOR_BGRA2RGBA)
    t=tex('ch_'+n,f)
    if n not in _AS: i=cv2.imread(f'{HERE}/ch/x_{n}.png',-1); _AS[n]=i.shape[1]/i.shape[0]
    return t
def poke(s,n,h,M,flip=False,emis=.42,tint=1.,nosh=0):
    """official art as a standing cut-out, feet at the origin of M"""
    t=chtex(n);w=h*_AS[n];m=one(quad(w,h,(1,0,0,1) if flip else (0,0,1,1)),M=T(0,h/2,0));s.add(m,dict(tex=t,two=2,rough=1,spec=0,emis=emis,tint=tint,nosh=nosh),M);return w
ASPC=json.load(open(HERE+'/aspect.json'))
def ctex(n):
    return tex('cd_'+n,lambda:cv2.cvtColor(cv2.imread(f'{HERE}/tex/{n}.png'),cv2.COLOR_BGR2RGB))
def card(s,n,h,M,emis=.35,img=None,**k):
    w=h*ASPC.get(n,.716);r=.052*h*.7;rr=rrect(w,h,r);P,N,U,I=prism(rr,.0001);q=len(rr);f=Mesh();f.add((P[:q],N[:q],U[:q],I[(I<q).all(1)]),T(0,0,.006*h),(255,255,255));s.add(f,dict(tex=ctex(n) if img is None else img,rough=.4,spec=.25,emis=emis,**k),M)
    b=Mesh();b.add(prism(rr,.011*h),T(0,0,-.006*h),(226,224,220));s.add(b,FL,M)
# ---- textures
def t_roof(col='#c8623f',n='roof'):
    def f(d,im):
        W,H=im.size;c=rgb(col);r=np.random.RandomState(3);rh=H/8;tw=W/8
        for y in range(9):
            for x in range(-1,9):
                X=x*tw+(tw/2 if y%2 else 0);Y=y*rh;k=r.uniform(.88,1.10);d.rounded_rectangle((X,Y-rh*.6,X+tw,Y+rh),tw*.45,fill=(*shade(c,k),255),outline=(*shade(c,.55),255),width=6);d.line((X+tw*.28,Y+rh*.1,X+tw*.28,Y+rh*.6),fill=(*shade(c,1.18),255),width=6)
    return TX('t_'+n+col,1024,1024,col,f)
def t_pave(c1='#d9b38c',c2='#c99a72',n='pave'):
    def f(d,im):
        W,H=im.size;r=np.random.RandomState(5);bw,bh=W/4,H/8
        for y in range(8):
            for x in range(-1,5):
                X=x*bw+(bw/2 if y%2 else 0);k=r.uniform(.93,1.06);c=shade(c1 if r.rand()<.65 else c2,k);d.rounded_rectangle((X+3,y*bh+3,X+bw-3,(y+1)*bh-3),9,fill=(*c,255),outline=(*shade(c1,.62),255),width=4)
                for _ in range(3):a,b=X+r.rand()*bw,y*bh+r.rand()*bh;d.line((a,b,a+r.randint(4,22),b+2),fill=(*shade(c1,.78),255),width=3)
    return TX('t_'+n+c1,1024,1024,c1,f)
def t_brick(c1='#c9704f',n='brick',m='#e6cbb0'):
    def f(d,im):
        W,H=im.size;r=np.random.RandomState(8);bw,bh=W/6,H/12
        for y in range(12):
            for x in range(-1,7):X=x*bw+(bw/2 if y%2 else 0);d.rounded_rectangle((X+5,y*bh+5,X+bw-5,(y+1)*bh-5),6,fill=(*shade(c1,r.uniform(.86,1.12)),255),outline=(*shade(c1,.6),255),width=3)
    return TX('t_'+n+c1,1024,1024,m,f)
def t_plaster(col,n='pl',crack=True):
    def f(d,im):
        W,H=im.size;r=np.random.RandomState(hash(col)%999)
        for _ in range(26):
            x,y,w=r.randint(0,W),r.randint(0,H),r.randint(30,170);d.rounded_rectangle((x,y,x+w,y+r.randint(8,26)),8,fill=(*shade(col,r.uniform(.94,1.05)),255))
        if crack:
            for _ in range(5):
                x,y=r.randint(0,W),r.randint(0,H);p=[(x,y)]
                for _ in range(5):x+=r.randint(-26,26);y+=r.randint(12,46);p.append((x,y))
                d.line(p,fill=(*shade(col,.68),255),width=4)
    return TX('t_'+n+col,1024,1024,col,f)
def t_wood(col='#a8713f',n='wd',pl=6):
    def f(d,im):
        W,H=im.size;r=np.random.RandomState(11);ph=H/pl
        for i in range(pl):
            c=shade(col,r.uniform(.9,1.1));d.rectangle((0,i*ph,W,(i+1)*ph),fill=(*c,255),outline=(*shade(col,.55),255),width=6)
            for _ in range(7):
                y=i*ph+r.rand()*ph;x=r.randint(0,W);L_=r.randint(120,420);d.line([(x+q,y+7*math.sin(q/60+i)) for q in range(0,L_,20)],fill=(*shade(col,.75),255),width=4)
            if r.rand()<.6:x,y=r.randint(80,W-80),(i+.5)*ph;d.ellipse((x-22,y-11,x+22,y+11),outline=(*shade(col,.6),255),width=5)
    return TX('t_'+n+col,1024,1024,col,f)
def t_floor(c1='#e9e0cc',c2='#8fb3a8',n='tile'): # tegel kunci
    def f(d,im):
        W=im.size[0];q=W//4
        for y in range(4):
            for x in range(4):
                X,Y=x*q,y*q;d.rectangle((X,Y,X+q,Y+q),fill=(*rgb(c1),255),outline=(*shade(c1,.7),255),width=5);d.polygon([(X+q/2,Y+q*.14),(X+q*.86,Y+q/2),(X+q/2,Y+q*.86),(X+q*.14,Y+q/2)],fill=(*rgb(c2),255),outline=(*shade(c2,.6),255));d.ellipse((X+q*.38,Y+q*.38,X+q*.62,Y+q*.62),fill=(*rgb('#d98a5b'),255))
                for a,b in((0,0),(1,0),(0,1),(1,1)):cx,cy=X+a*q,Y+b*q;d.pieslice((cx-q*.2,cy-q*.2,cx+q*.2,cy+q*.2),0,360,fill=(*rgb('#d98a5b'),255),outline=(*shade('#d98a5b',.6),255))
    return TX('t_'+n+c1+c2,1024,1024,c1,f)
def sign(n,w,h,bg,lines,edge=None,pad=.08):
    """lines: (text, colour, relative y, relative size)"""
    def f(d,im):
        W,H=im.size
        if edge:d.rounded_rectangle((8,8,W-8,H-8),int(H*.07),outline=(*rgb(edge),255),width=int(H*.035))
        for t,c,y,sz in lines:
            fs=int(H*sz);F_=font(fs)
            while F_.getlength(t)>W*(1-2*pad):fs-=2;F_=font(fs)
            d.text((W/2,H*y),t,font=F_,fill=(*rgb(c),255),anchor='mm')
    return TX('sg_'+n,1024,int(1024*h/w),bg,f)
# ---- parts
def bx(s,w,h,d,M,col,mt=None,r=.03,tx=None,uvs=None):
    m=Mesh();m.add(box(w,h,d,r,1),None,col if tx is None else (255,255,255));mm={**FL,**(mt or {})};s.add(m,mm,M)
def panel(s,w,h,M,tx,rep=1.,mt=None): s.add(one(quad(w,h,(0,0,w/rep,h/rep))),{**FL,**dict(tex=tx),**(mt or {})},M)
def wallbox(s,w,h,d,M,col,rep=2.4,tx=None):
    """painted wall block, textured on all four sides"""
    t=t_plaster(col) if tx is None else tx
    for a,ww,off in((0,w,d/2),(180,w,d/2),(90,d,w/2),(270,d,w/2)):panel(s,ww,h,M@R('y',a)@T(0,h/2,off),t,rep)
    bx(s,w+.06,.10,d+.06,M@T(0,h,0),shade(col,.9))
def roof(s,w,d,h,M,col='#c8623f',ov=.35):
    """gable roof, ridge along x"""
    L_=math.hypot(d/2+ov,h);a=math.degrees(math.atan2(h,d/2+ov));t=t_roof(col)
    for sg in(1,-1):
        q=M@R('y',0 if sg>0 else 180)@T(0,h/2,(d/2+ov)/2)@R('x',-(90-a));s.add(one(quad(w+2*ov,L_,(0,0,(w+2*ov)/2.2,L_/2.2))),{**FL,'tex':t},q);m=Mesh();m.add(box(w+2*ov,L_,.10,.03,1),T(0,0,-.06),shade(col,.72));s.add(m,FL,q)
    for sg in(-1,1):s.add(one(prism(np.array([[-d/2,0],[d/2,0],[0,h*.92]]),.12),(238,226,200)),FL,M@T(sg*w/2-(.0 if sg<0 else .12),0,0)@R('y',90))
    n=int((w+2*ov)/.42);rm=Mesh()
    for i in range(n):rm.add(cyl(.12,.44,.04,10),T(-w/2-ov+i*(w+2*ov)/n+.44,h+.02,0)@R('z',90),shade(col,.95 if i%2 else 1.05))
    s.add(rm,FL,M)
def window(s,w,h,M,frame='#6b4a35',glass='#7fc4c9',lit=0,bars=True):
    m=Mesh();m.add(box(w+.16,h+.16,.10,.02,1),T(0,0,.03),frame);s.add(m,FL,M);s.add(one(quad(w,h),glass if not lit else '#ffd98a'),{**FL,'emis':.55 if lit else .12},M@T(0,0,.085))
    m=Mesh()
    for x in(-w/4,w/4,0):m.add(box(.05 if x==0 else .035,h,.05,.01,1),T(x,0,.10),frame)
    for y in(-h/6,h/5):m.add(box(w,.035,.05,.01,1),T(0,y,.10),frame)
    if bars:
        for i in range(5):m.add(box(.025,h+.1,.025,.008,1),T(-w/2+w*(i+.5)/5,0,.17),'#e8e4da')
    m.add(box(w+.34,.08,.22,.02,1),T(0,-h/2-.11,.08),'#e6d8bd');s.add(m,FL,M)
def door(s,M,col='#4f8076',w=.95,h=2.05):
    m=Mesh();m.add(box(w+.2,h+.12,.12,.02,1),T(0,h/2,0),'#5c4030');m.add(box(w,h,.12,.02,1),T(0,h/2,.03),col)
    for y in(.55,1.42):m.add(box(w*.66,.68,.05,.02,1),T(0,y,.10),shade(col,.84))
    m.add(sph(.05,10),T(w*.36,1.0,.16),'#e2b64b');s.add(m,FL,M)
def pot(s,M,k=1.,col='#c96f4a',leaf='#4f8f5a',kind=0,seed=0):
    m=Mesh();m.add(lathe([(0,0),(.16,0),(.24,.34),(.27,.36),(.27,.43),(.0,.43)],16),S(k),col);r=np.random.RandomState(seed)
    if kind==0:
        for i in range(11):
            a=i*2.4;l=r.uniform(.45,.85);p=[(0,.40,0),(math.cos(a)*.14,.40+l*.6,math.sin(a)*.14),(math.cos(a)*.42*l,.40+l,math.sin(a)*.42*l)];t=np.linspace(0,1,7)[:,None];q=(1-t)**2*np.array(p[0])+2*t*(1-t)*np.array(p[1])+t**2*np.array(p[2]);m.add(tube(q,[.02,.05,.07,.075,.06,.035,.008],6),S(k),shade(leaf,r.uniform(.8,1.2)))
    else:
        for i in range(9):m.add(sph(r.uniform(.13,.22),10),S(k)@T(r.uniform(-.22,.22),.5+r.uniform(0,.42),r.uniform(-.2,.2)),shade(leaf,r.uniform(.8,1.2)))
        for i in range(8):m.add(sph(.06,8),S(k)@T(r.uniform(-.28,.28),.6+r.uniform(0,.4),.2+r.uniform(-.04,.08)),['#e8697a','#f4c14d','#fff3e0'][i%3])
    s.add(m,FL,M)
def tree(s,M,k=1.,leaf='#5a9a5e',seed=0,trunk=1.6):
    r=np.random.RandomState(seed);m=Mesh();m.add(tube([(0,0,0),(.05,trunk*.5,0),(-.05,trunk,.02),(.1,trunk+.6,0)],[.17,.13,.12,.08],8),S(k),'#7c5a3e')
    for i in range(13):
        a=r.rand()*6.28;q=r.uniform(.2,1.05);m.add(sph(r.uniform(.45,.75),14,.85),S(k)@T(math.cos(a)*q,trunk+.55+r.uniform(-.1,1.1),math.sin(a)*q),shade(leaf,r.uniform(.82,1.16)))
    s.add(m,FL,M)
def banana(s,M,k=1.,seed=0,leaf='#6fae52'):
    r=np.random.RandomState(seed);m=Mesh();m.add(tube([(0,0,0),(.03,.9,0),(0,1.7,0)],[.16,.13,.09],9),S(k),'#a9b56a')
    for i in range(8):
        a=i*.785+r.uniform(-.2,.2);L_=r.uniform(1.2,1.7);n=9;t=np.linspace(0,1,n);out=t*L_*.85;up=1.65+.95*np.sin(t*2.35)*L_*.62-.35*t;wd=.23*np.sin(np.pi*np.clip(t*.93+.07,0,1))**.7+.01;ca,sa=math.cos(a),math.sin(a);P=[];N=[]
        for j in range(n):
            for sg in(-1,0,1):P.append((ca*out[j]-sa*sg*wd[j],up[j]-(.09 if sg else 0),sa*out[j]+ca*sg*wd[j]));N.append((0,1,0))
        I=[];
        for j in range(n-1):
            for q in(0,1):b=j*3+q;I+=[[b,b+1,b+4],[b,b+4,b+3]]
        m.add((np.array(P),np.array(N,float),np.zeros((len(P),2)),np.array(I)),S(k),shade(leaf,r.uniform(.85,1.18)))
    s.add(m,dict(rough=1,spec=0,two=1),M)
def pole(s,M,h=6.2,lamp=True,lit=0):
    m=Mesh();m.add(tube([(0,0,0),(0,h,0)],[.13,.09],10),None,'#8f8b84');m.add(box(1.7,.10,.10,.02,1),T(0,h-.5,0),'#6d5442');m.add(box(1.2,.10,.10,.02,1),T(0,h-1.0,0),'#6d5442')
    for x in(-.75,-.35,.35,.75):m.add(cyl(.06,.16,.02,8),T(x,h-.45,0),'#e6ddd0')
    if lamp:m.add(tube([(0,h-1.7,0),(.5,h-1.35,.25),(1.0,h-1.45,.5)],.035,8),None,'#5d6b70');m.add(lathe([(.30,0),(.10,.17),(.05,.24)],14),T(1.0,h-1.68,.5),'#4c6b6d')
    s.add(m,FL,M)
    if lamp:s.add(one(sph(.13,12),'#fff0b8'),dict(emis=3.2 if lit else .5,rough=1,spec=0,nosh=1),M@T(1.0,h-1.66,.5))
def cable(s,a,b,sag=.5,r=.022,col='#2e2a2c'):
    t=np.linspace(0,1,16)[:,None];p=np.array(a)*(1-t)+np.array(b)*t;p[:,1]-=sag*4*(t*(1-t))[:,0];s.add(one(tube(p,r,5),col),{**FL,'nosh':1})
def cloudm(s,M,k=1.,seed=0,col='#fbf6ea',e=.25):
    r=np.random.RandomState(seed);m=Mesh();n=7
    for i in range(n):x=(i-(n-1)/2)*.62;m.add(sph(r.uniform(.55,.95)*(1-.10*abs(i-3)),16,.8),S(k)@T(x,r.uniform(-.05,.25),r.uniform(-.2,.2)),col)
    m.add(box(4.4,.5,1.2,.24,2),S(k)@T(0,-.35,0),col);s.add(m,dict(rough=1,spec=0,emis=e,nosh=1),M)
def shirt(w,h,kind=0):
    a=np.array([[-.30,-.5],[.30,-.5],[.30,.18],[.42,.02],[.56,.16],[.34,.48],[.13,.5],[0,.42],[-.13,.5],[-.34,.48],[-.56,.16],[-.42,.02],[-.30,.18]]) if kind==0 else np.array([[-.34,.5],[.34,.5],[.38,-.5],[.07,-.5],[0,.12],[-.07,-.5],[-.38,-.5]]) if kind==1 else np.array([[-.5,.5],[.5,.5],[.5,-.5],[-.5,-.5]]);return prism(a*np.array([w,h]),.03)
def laundry(s,a,b,items,t=0,sag=.18):
    """items: (u, kind, colour, w, h)"""
    a,b=np.array(a,float),np.array(b,float);cable(s,a,b,sag,.018,'#e9e2d0');d=b-a;yaw=math.degrees(math.atan2(-d[2],d[0]))
    for i,(u,k,c,w,h) in enumerate(items):
        p=a+d*u;p[1]-=sag*4*u*(1-u);M=T(*p)@R('y',yaw)@R('x',7*math.sin(t*2.3+i*1.3));m=Mesh();m.add(shirt(w,h,k),T(0,-h/2,0),c)
        if k==2:
            for q in range(3):m.add(box(w,.05,.045,.01,1),T(0,-h*(.25+.25*q),.015),shade(c,.75))
        for sx in(-w*.24,w*.24):m.add(box(.05,.13,.07,.01,1),T(sx,.0,0),['#e2574c','#3f8fb0','#f0b93a'][i%3])
        s.add(m,FL,M)
def toren(s,M,k=1.,col='#e9893b'):
    m=Mesh();m.add(cyl(.72,1.5,.16,24),S(k)@T(0,.0,0),col);m.add(lathe([(.62,0),(.5,.2),(.2,.32),(.2,.40),(0,.40)],20),S(k)@T(0,1.48,0),shade(col,1.05))
    for y in(.3,.62,.94,1.26):m.add(torus(.72,.045,24,6),S(k)@T(0,y,0),shade(col,.84))
    s.add(m,FL,M)
    leg=Mesh()
    for x in(-.6,.6):
        for z in(-.6,.6):leg.add(box(.09,1.3,.09,.01,1),S(k)@T(x,-.65,z),'#5f7a82')
    for y in(-.05,-.95):
        for z in(-.6,.6):leg.add(box(1.3,.08,.08,.01,1),S(k)@T(0,y,z),'#5f7a82')
    s.add(leg,FL,M)
def lpg(s,M):  # tabung melon
    m=Mesh();m.add(lathe([(0,0),(.15,0),(.19,.08),(.19,.26),(.10,.36),(.0,.38)],16),None,'#7ab648');m.add(torus(.12,.018,16,6),T(0,.43,0),'#7ab648');m.add(cyl(.035,.12,.01,8),T(0,.36,0),'#d8b04a')
    for a in(0,120,240):m.add(box(.02,.12,.02,.005,1),R('y',a)@T(.12,.39,0),'#7ab648')
    s.add(m,FL,M)
def house(s,M,w=4.2,d=3.4,h=2.9,col='#efe0b9',rf='#c8623f',door_col='#4f8076',lit=0,win=1,rh=1.4,seed=0):
    wallbox(s,w,h,d,M,col);roof(s,w,d,rh,M@T(0,h,0),rf);bx(s,w+.05,.5,d+.05,M@T(0,.25,0),shade(col,.72))
    door(s,M@T(-w*.22,0,d/2),door_col);window(s,1.15,1.05,M@T(w*.24,1.55,d/2),lit=lit)
    if win:window(s,1.0,.9,M@R('y',90)@T(0,1.6,w/2),lit=lit);window(s,1.0,.9,M@R('y',-90)@T(0,1.6,w/2),lit=lit)
DAY=dict(key=(-.55,.75,.55),kc=(1.55,1.42,1.18),sky=(.62,.70,.78),gnd=(.42,.36,.30),rim=(.4,.3,-.8),rc=(.12,.13,.16),expo=.66,soft=5,ao=.55,aor=.7,bg0=(.60,.86,.86),bg1=(.13,.50,.62),boxes=[],toon=1.,hatch=0.,rad=16,sat=1.04,bias=.02)
SORE=dict(DAY,key=(-.75,.42,.35),kc=(1.95,1.25,.72),sky=(.62,.52,.60),gnd=(.46,.32,.26),bg0=(1.0,.70,.36),bg1=(.86,.40,.30),expo=.62)
MALAM=dict(DAY,key=(.35,.8,.45),kc=(.34,.42,.72),sky=(.17,.20,.36),gnd=(.08,.08,.14),bg0=(.05,.07,.17),bg1=(.02,.03,.09),expo=.85,rc=(.05,.07,.14))
HUJAN=dict(DAY,key=(-.3,.85,.4),kc=(.62,.72,.80),sky=(.42,.50,.56),gnd=(.20,.22,.24),bg0=(.36,.46,.50),bg1=(.10,.16,.21),expo=.72)

def cutphoto(s,n,h,M,emis=.5,tint=1.):
    def f(): i=cv2.cvtColor(cv2.imread(f'{HERE}/tex/{n}.png',-1),cv2.COLOR_BGRA2RGBA); a=i[...,3]; D=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(2,(19,19))),(0,0),1.6); m=(a/255.)[...,None]; i[...,:3]=(i[...,:3]*m+np.array([30,24,30])*(1-m)); i[...,3]=D; return i
    t=tex('ph_'+n,f);i=cv2.imread(f'{HERE}/tex/{n}.png',-1);w=h*i.shape[1]/i.shape[0];s.add(one(quad(w,h),M=T(0,h/2,0)),dict(tex=t,two=2,rough=1,spec=0,emis=emis,tint=tint,nosh=1),M);return w
def txt3(s,t,size,h,M,col,side=None,emis=0): s.add(one(text3d(t,size,h),col),{**FL,'emis':emis},M)
def binder(s,M,cards,empty=(),k=1.,col='#2f4f7a',spread=9):
    """open ring binder, 2 pages of 9 pockets, lying in the xy plane (z up out of the page)"""
    for sg in(-1,1):
        P=M@S(k)@R('y',-sg*spread);bx(s,2.5,3.35,.07,P@T(sg*1.28,0,-.05),col,r=.05);bx(s,2.3,3.15,.05,P@T(sg*1.24,0,.02),'#f4efe4',r=.03)
        for i in range(9):
            x=sg*1.24+(i%3-1)*.74;y=(1-i//3)*1.02;n=cards[(0 if sg<0 else 9)+i];Q=P@T(x,y,.055)
            if n is None:continue
            if n.startswith('!'):
                bx(s,.68,.94,.012,Q,'#d8cfbd',r=.02);q=n[1:];chtex(q);h=min(.80,.62/_AS[q]);poke(s,q,h,Q@T(0,-h/2,.014),tint=.10,emis=0,nosh=1)
            else:card(s,n,.92,Q,emis=.25)
    m=Mesh()
    for y in(-.9,0,.9):m.add(torus(.13,.022,16,6,200),S(k)@T(0,y,.06)@R('z',90)@R('y',0),'#c9ccd0')
    s.add(m,FL,M)
