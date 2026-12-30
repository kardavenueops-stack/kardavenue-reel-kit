"""toolbox: world pieces, light, camera, transitions and overlay. Sizes scale with KARD_W (540 preview, 1080 final, 2160 cover)."""
import os,math,sys,numpy as np,cv2,foil
import kit,kp,dn,mesin,rt,impact as IM
from kd import *
from kp import TX
from mesin import inst,ledak,kain,rumput,pohon,awan3,bongkah,langitan
from kit import norm
from paths import KIT
from scipy.interpolate import PchipInterpolator
W=int(os.environ.get('KARD_W',540)); H=W*16//9; K=W//540; SS=int(os.environ.get('KARD_SS',2))
CH={'metal':.95,'rough':.06,'spec':1.}; GD={'metal':.9,'rough':.16,'spec':1.}; VR={**FL,'rough':.25,'spec':.8}
GLOW=lambda e: {**FL,'emis':e,'nosh':1}
MIX=lambda a,b,w: tuple(np.array(a,float)*(1-w)+np.array(b,float)*w)
def lantai_(s,n,c1,c2,y=0,rough=.45,uv=40.):
    P,N,U,I=plane(500,420,60,60,uv=uv); s.add(one((P,N,U,I)),{**FL,'tex':tnoise(n,c1,c2,60,(20,70),len(n)),'rough':rough,'spec':.5},T(0,y,-180))
def cahaya(name,top,mid,hor,fog,kc=(2.0,1.6,1.1),sk=(.3,.34,.5),fogd=.0085,fog0=26,pts=(),**k):
    return pal(sky(name+'n',top,mid,hor,None,'#fff0d0',mid,hor,disc=0.,k=k.pop('awan',0)),fog,kc=kc,sky=sk,fogd=fogd,fog0=fog0,ao=.85,soft=6,hatch=.35,pts=list(pts),**k)
def fx(t,col,seed=3,rim=(.7,.6,.9),bloom=.2,extra=None,aper=3.4):
    d=np.r_[debu(180,seed,((-8,0,-12),(8,15,8)),t,col,.028),debu(220,seed+5,((-60,3,-150),(60,60,-40)),t,col,.14)]
    if extra is not None: d=np.r_[d,extra]
    return dict(dust=d,aper=aper,rim=(rim,1,-.5,24),bloom=bloom)
def kartu_(s,n,h,x,y,z,ry=0,rz=0): kartu(s,n,h,T(x,y,z)@R('y',ry)@R('z',rz))
def back(u,k=1.7): u=min(1,max(0,u))-1; return 1+u*u*((k+1)*u+k)
def cincin(s,c,r,col,th=.09,rx=90,e=1.2):
    if r>.05: s.add(one(torus(r,th,70,6),col),{**FL,'emis':e,'nosh':1},T(*c)@R('x',rx))
def cakram(s,p,r,col,e=1.0):
    s.add(one(cyl(r,.2,.05,64),col),{**FL,'emis':e,'nosh':1},T(*p)@R('x',90))
def gunung2(s,c1,c2,h=40,z=-180):
    for sg in(-1,1): gunung(s,T(sg*110,-2,z),3+sg,170,h*1.3,c1,c2,d=40)
    gunung(s,T(0,-3,z-50),9,460,h,c1,c2,d=50)
def cc(s,name,fn,M,mt=None): inst(s,name,fn,M,mt)
def kotak(w,h,d,col,r=.03): return lambda: one(box(w,h,d,r,1),col)
def B(s,w,h,d,M,col,mt=None): cc(s,f'bx{w:.2f}{h:.2f}{d:.2f}{col}',kotak(w,h,d,col),M,mt)
def C_(s,r,h,M,col,mt=None,seg=20): cc(s,f'cy{r:.2f}{h:.2f}{col}{seg}',lambda: one(cyl(r,h,min(.08,r*.3),seg),col),M,mt)
def O_(s,r,M,col,mt=None): cc(s,f'sp{r:.2f}{col}',lambda: one(sph(r,18),col),M,mt)
def To(s,R_,r,M,col,mt=None): cc(s,f'to{R_:.2f}{r:.2f}{col}',lambda: one(torus(R_,r,60,8),col),M,mt)
def gigi(s,M,r,col,n=12,mt=None):
    def f():
        m=Mesh(); m.add(cyl(r*.86,.5*r**.5,.05,36),T(0,-.25*r**.5,0),col); m.add(cyl(r*.3,.7*r**.5,.05,24),T(0,-.35*r**.5,0),'#3a2410')
        for i in range(n): m.add(box(r*.24,.46*r**.5,r*.3,.03,1),R('y',i*360/n)@T(0,0,r*.95),col)
        return m
    cc(s,f'gg{r:.1f}{col}{n}',f,M,mt or {'metal':.7,'rough':.3,'spec':.9})
def jam(s,M,r,h_,m_):
    C_(s,r,.25*r,M@R('x',90),'#c89040',GD,40); C_(s,r*.88,.27*r,M@R('x',90),'#fff2d0',{**FL,'emis':.35},40)
    for i in range(12): a=math.radians(i*30); B(s,.07*r,.16*r if i%3 else .26*r,.04*r,M@T(math.sin(a)*r*.7,math.cos(a)*r*.7,.29*r)@R('z',-i*30),'#3a2010')
    for L_,w,a in((.42,.09,h_),(.66,.06,m_)): B(s,w*r,L_*r,.04*r,M@T(0,0,.33*r)@R('z',-a)@T(0,L_*r*.45,0),'#a01c20')
def pilar(s,x,z,h,r,col,cap=True,rebah=0.,y=0):
    M=T(x,y,z)@R('z',rebah); C_(s,r,h,M,col,VR,16)
    for i in range(8): a=i*math.pi/4; C_(s,r*.14,h,M@T(math.cos(a)*r*.98,0,math.sin(a)*r*.98),col,FL,6)
    if cap: B(s,r*2.9,r*.6,r*2.9,M@T(0,h+r*.3,0),col); B(s,r*2.9,r*.6,r*2.9,M@T(0,r*.3,0),col)
def pulau(s,x,y,z,k,sd,c1,c2,c3,t):
    M=T(x,y+.3*math.sin(t*.8+sd),z)
    bongkah(s,M,(k*1.5,k*.55,k*1.2),sd%5,c1,c2)
    for i in range(3): bongkah(s,M@T((i-1)*k*.5,-k*.55-.2*i,0),(k*.5,k*.9,k*.5),(sd+i)%5,c1,c2)
    if c3: bongkah(s,M@T(0,k*.35,0),(k*1.3,k*.22,k*1.05),(sd+2)%5,c3,c3)
def serpihan(s,t,n,sd,cols,lo,hi,v=.8,w=.22,h=.3,e=.5):
    q=RS(sd); m=Mesh(); lo,hi=np.array(lo,float),np.array(hi,float)
    for i in range(n):
        p=lo+q.uniform(0,1,3)*(hi-lo); sp=q.uniform(.5,1.4)*v; p[1]=lo[1]+(p[1]-lo[1]-t*sp)%(hi[1]-lo[1]); p[0]+=.5*math.sin(t*1.1+i)
        m.add(box(w,h,.03,.01,1),T(*p)@R('x',t*110*sp+i*40)@R('z',i*55+t*40),cols[i%len(cols)])
    s.add(m,{**FL,'emis':e,'nosh':1})
def tali(s,a,b,sag,r,col,n=20,mt=None):
    u=np.linspace(0,1,n); a,b=np.array(a,float),np.array(b,float); P=a+(b-a)*u[:,None]; P[:,1]-=sag*4*u*(1-u); s.add(one(tube(P,r,6),col),mt or FL); return P
def rantai(s,x,y0,z,n,k,col='#6a7088',sw=0.):
    for i in range(n): cc(s,f'rn{col}',lambda: one(torus(.34,.09,20,8),col),T(x+sw*(i/n)**2,y0-i*.52*k,z)@R('y',90*(i%2))@R('x',90)@S(k*.72,k,k),{'metal':.8,'rough':.3,'spec':1.})
def awan_mist(s,t,col1,col2,n,sd,ys,zs,kmax=3.,e=.3):
    q=RS(sd)
    for i in range(n):
        z=q.uniform(*zs); w=.34*(18-z); awan3(s,T(q.uniform(-w,w)+math.sin(t*.3+i),q.uniform(*ys),z),q.uniform(.4,1.)*kmax,i,col1,col2,e)
def V_(col,k=.004,**q): return dict(k=k,n=26,maxd=70.,col=col,**q)
def bx(s,w,h,d,M,col,mt=None): s.add(one(box(w,h,d,min(.12,h*.3,d*.3),2),col),{**FL,**(mt or {})},M)
def jalur_kamera(keys,u):
    """keys=[(u,eye,tgt,fov,roll),...]: smooth path. Two or three keys per shot, never a hop"""
    if len(keys)==2:
        w=min(1,max(0,u)); w=w*w*(3-2*w); a,b=[np.array([*k[1],*k[2],k[3],k[4]],float) for k in keys]; v=a*(1-w)+b*w
    else: v=PchipInterpolator([k[0] for k in keys],np.array([[*k[1],*k[2],k[3],k[4]] for k in keys],float))(min(1,max(0,u)))
    return v[:3],v[3:6],float(v[6]),float(v[7])
def sendok_masuk(im_old,im_new,p,cx,cy):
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
lg=Image.open(KIT+'/assets/07_kard_logo.png').convert('RGBA'); lg=lg.crop(lg.getbbox()); lg=lg.resize((185*K,lg.height*185*K//lg.width),Image.LANCZOS)
_g=np.random.default_rng(5).normal(0,1,(H,W)).astype(np.float32); _g=cv2.GaussianBlur(_g,(0,0),.7*K**.5); _g*=.40/_g.std()
def lapis(im,cap=None,lab=None,warna=(255,255,255)):
    """grain, one-line caption, card label, logo. Drawn last: they never shake and nothing covers them"""
    f=im.astype(np.float32)*(1+.034*_g)[...,None]; g=np.exp(-(((np.arange(H)-H*.85)/(H*.055))**2))[:,None,None]*(.42 if cap else 0); f=f*(1-g)
    o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
    if lab:
        q=font(20*K); x=q.getlength(lab)/2+12*K; d.rounded_rectangle((W/2-x,H*.132-16*K,W/2+x,H*.132+16*K),9*K,fill=(16,14,22,165)); d.text((W/2,H*.132),lab,font=q,fill=(255,232,150,255),anchor='mm')
    if cap: d.text((W/2,H*.85),cap,font=font(29*K),fill=(*warna,255),anchor='mm')
    o.alpha_composite(lg,((W-185*K)//2,int(H*.0781)-lg.height//2)); a=np.array(o); sh=np.minimum(255,cv2.GaussianBlur(np.roll(a[...,3],2*K,0),(0,0),4*K).astype(int)*2)/255*.8
    f=f*(1-sh[...,None]); al=a[...,3:]/255; return np.clip(f*(1-al)+a[...,:3]*al,0,255).astype(np.uint8)
def jepret(fn,t,u,keys,card=True):
    """one world -> one picture. fn(t,u,card) returns scene, light, effects"""
    s,l,e=fn(t,u,card); foil.NOW[0]=t
    for k in('mirror','vol'):
        if k in l: l[k]={**l[k],'t':t*(.35 if k=='vol' else 1)}
    cam=jalur_kamera(keys,u); return gambar(s,cam,l,t,foc=e.pop('foc',None),W=W,H=H,ss=SS,**e)[0]
