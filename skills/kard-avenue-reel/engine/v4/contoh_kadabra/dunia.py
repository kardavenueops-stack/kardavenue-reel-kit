"""dense worlds + ray traced look + cinematic cameras, laid over scenes.py
frustum note: 9:16 at fov 60 sees only +-.32*d sideways, so density goes into depth and height."""
import rt, math, numpy as np
import scenes as SC, papan as PP, anim as AN
from scenes import *
from kp import TX
from mesin import inst, ledak, kain, rumput, pohon, awan3, bongkah, langitan
from kit import norm
from scipy.interpolate import PchipInterpolator
CH={'metal':.95,'rough':.06,'spec':1.}; GD={'metal':.9,'rough':.16,'spec':1.}; VR={**FL,'rough':.25,'spec':.8}
def cc(s,name,fn,M,mt=None): inst(s,name,fn,M,mt)
def kotak(w,h,d,col,r=.03): return lambda: one(box(w,h,d,r,1),col)
def B(s,w,h,d,M,col,mt=None): cc(s,f'bx{w:.2f}{h:.2f}{d:.2f}{col}',kotak(w,h,d,col),M,mt)
def C_(s,r,h,M,col,mt=None,seg=20): cc(s,f'cy{r:.2f}{h:.2f}{col}{seg}',lambda: one(cyl(r,h,min(.08,r*.3),seg),col),M,mt)
def O_(s,r,M,col,mt=None): cc(s,f'sp{r:.2f}{col}',lambda: one(sph(r,18),col),M,mt)
def To(s,R_,r,M,col,mt=None): cc(s,f'to{R_:.2f}{r:.2f}{col}',lambda: one(torus(R_,r,60,8),col),M,mt)
GLOW=lambda e: {**FL,'emis':e,'nosh':1}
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
def tengah(s,M): return M
# ------------------------------------------------------------ extras, one per world
def x_jepang(s,t,u):
    def pagoda():
        m=Mesh()
        for i in range(6):
            w=6.4-i*.8; y=i*3.1; m.add(box(w*.7,2.2,w*.7,.05,1),T(0,y+1.1,0),'#7a1c20')
            for a in range(4):
                for j in(-1,0,1): m.add(box(w*.12,1.0,.08,.02,1),R('y',a*90)@T(j*w*.2,y+1.2,w*.355),'#ffb054')
            m.add(lathe([(w*.98,0),(w*.86,.25),(w*.45,1.0),(0,1.2)],4),T(0,y+2.2,0)@R('y',45),'#1c2c34'); m.add(lathe([(w*1.0,-.12),(w*1.0,.02),(0,.05)],4),T(0,y+2.2,0)@R('y',45),'#c8a040')
        m.add(cyl(.14,4.,.02,8),T(0,18.8,0),'#c8a040'); return m
    for x,z,k in((-7.5,-34,1.0),(11,-58,1.5),(-20,-92,2.3),(3,-120,2.6)): cc(s,'pagoda',pagoda,T(x,0,z)@S(k),{**FL,'emis':.25})
    for j,(z,y) in enumerate(((3,10.6),(-6,12.5),(-15,15),(-28,19))):
        w=4.6-z*.3; P=tali(s,(-w,y,z),(w,y+.6,z),1.6,.05,'#2a1a14')
        for i in range(2,19,3):
            p=P[i]; g=.14*math.sin(t*1.7+i+j); O_(s,.42,T(p[0]+g,p[1]-.62,p[2])@S(1,1.2,1),['#f08a20','#e23a24','#f0a838'][(i+j)%3],GLOW(.62))
            C_(s,.2,.1,T(p[0]+g,p[1]-.16,p[2]),'#2a1010',FL,10)
    for i in range(5): kain(s,T(-3.6+i*1.8,10.4,-15.6),1.5,2.6,t+i*.4,'#f0e4d0' if i%2 else '#b81c2a',i*.8,'top',.14,6,8)
    P=tali(s,(-7.2,10.2,-15.2),(7.2,10.2,-15.2),1.1,.32,'#d8b878',24)
    for i in(5,9,14,18):
        for k in range(3): B(s,.42,.4,.04,T(P[i][0]+(.16 if k%2 else -.16),P[i][1]-.6-k*.42,-14.8)@R('z',18*(-1)**k),'#fffaf0',{**FL,'emis':.4})
    for z in(3.2,-5,-13):
        for sg in(-1,1):
            x=sg*(4.1-.0*z+(-z)*.06); B(s,1.0,.3,1.0,T(x,.15,z),'#6a7a80'); C_(s,.24,1.5,T(x,.3,z),'#7a8a90',FL,8); B(s,.9,.2,.9,T(x,1.85,z),'#6a7a80'); B(s,.6,.6,.6,T(x,2.25,z),'#ffcf70',GLOW(.9)); cc(s,'ishi',lambda: one(lathe([(.85,0),(.7,.15),(.1,.62),(0,.7)],6),'#5a6a70'),T(x,2.55,z))
    serpihan(s,t,90,7,('#ff5a2a','#ffb03a','#d8242c'),(-9,0,-34),(9,17,7),1.1,.24,.24,.45)
    for sg in(-1,1): O_(s,1.15,T(sg*2.95+.1*math.sin(t*1.3),9.4 if sg<0 else 10.4,8.2)@S(1,1.25,1),'#ff5a38',{**FL,'emis':.6}); 
    tali(s,(-6,11.7,8.2),(6,12.7,8.2),.5,.07,'#1a0c0c')
def lantai_catur(s,n,c1,c2,y=.015,w=70,d=120,uv=14.):
    def f(d_,im):
        for i in range(8):
            for j in range(8): d_.rectangle((i*64,j*64,i*64+63,j*64+63),fill=(*rgb(c1 if (i+j)%2 else c2),255))
    P,N,U,I=plane(w,d,20,40,uv=uv); s.add(one((P,N,U,I)),{**FL,'tex':TX(n,512,512,c1,f),'rough':.2,'spec':.5},T(0,y,-d/2+22))
def x_ladang(s,t,u):
    lantai_catur(s,'ct_ld','#140a24','#3a1f5c')
    for sg in(-1,1):
        for i in range(5): kain(s,T(sg*(5.4+i*1.9),24,-13-i*2.2),2.6,24.5,t*.7+i,['#6a1030','#8c1a3c'][i%2],i*1.3,'top',.3,8,14,col2='#ffc53d')
    for i in range(7): kain(s,T(-10.5+i*3.5,26,-12.5),3.8,5.6+1.2*(i%2),t*.6+i,'#7a1434',i,'top',.2,8,7,col2='#ffc53d')
    x,z=2.9,1.6# top hat on a pedestal, cards pour out of it
    C_(s,1.25,.5,T(x,0,z),'#c89a40',GD,32); C_(s,1.0,1.5,T(x,.5,z),'#2a1440',VR,32); C_(s,1.25,.22,T(x,2.0,z),'#c89a40',GD,32)
    C_(s,1.15,.12,T(x,2.22,z),'#0c0812',VR,32); C_(s,.76,1.3,T(x,2.3,z),'#0c0812',VR,32); C_(s,.79,.3,T(x,2.45,z),'#c01c38',VR,32)
    for i in range(16):
        k=(i/16+t*.22)%1; a=k*5.2+.6; r=.5+k*4.6; px,py,pz=x-2.6*k+math.cos(a)*r*.75,3.4+k*8.5,z-2-abs(math.sin(a))*r*.8-k*11
        kartu(s,'x',1.1+.5*k,T(px,py,pz)@R('y',a*57+t*90)@R('z',k*200),polos=1.)
    for i in range(9): O_(s,.3,T(-4+i,.16,6.4)@S(1,.7,.7),'#ffe2a0',GLOW(1.2)); 
    for i in range(6):
        a=i*1.05+t*.5; O_(s,.55+.12*(i%3),T(math.cos(a)*(4.2+i*.2),8.6+1.5*math.sin(a*1.3+i),-4+math.sin(a)*4),'#e8ecf8',CH)
    for i in range(3): s.add(one(torus(2.2+i*.7,.1,80,10),'#ffd880'),GD,T(0,9.6,-7)@R('x',60+t*25+i*30)@R('z',t*31+i*50))
    # behind the lens: what the chrome bowl sees
    kartu(s,'kbase',9,T(-2.6,7.5,24)@R('y',180)); 
    for i in range(5): B(s,1.2,9,.2,T(-14+i*7,12,30),'#ffe6c0' if i%2 else '#c080ff',GLOW(1.6))
    for sg in(-1,1): B(s,.4,34,34,T(sg*24,16,14),'#5a1238',FL)
def x_meniru(s,t,u):
    # hall of mirrors: two facing walls copy the card on and on
    for sg in(-1,1):
        for j in range(5):
            z=6.2-j*5.0
            B(s,.12,13.0,4.6,T(sg*3.55,6.7,z),'#eef0e0',{'metal':.97,'rough':.03,'spec':1.})
            for y in(.15,13.25): B(s,.34,.34,4.95,T(sg*3.5,y,z),'#d89a20',GD)
            B(s,.36,13.4,.3,T(sg*3.48,6.7,z+2.45),'#d89a20',GD)
            O_(s,.32,T(sg*3.35,13.7,z+2.45),'#fff3b0',GLOW(1.1))
    for i in range(12):
        g=back(min(1,max(0,u*1.5-i*.05)/.3)); a=math.radians(-20+i*20+10*math.sin(t*.8)); r=6.2
        if g>.02 and math.sin(a)>-.4: kartu(s,'kdark',3.1*max(.05,g),T(math.cos(a)*r*.52,5.6+math.sin(a)*r,-3.5-i%3*2.6)@R('z',math.degrees(a)-90))
    for i in range(20):
        q=RS(100+i); y=(q.uniform(0,16)+t*q.uniform(.2,.6))%16; cc(s,f'shr{i%4}',lambda i=i: one(prism([(0,0),(.7,.2),(.35,.9+.1*(i%4))],.05),'#f0f4d8'),T(q.uniform(-3,3),y,q.uniform(-16,-3))@R('y',t*40+i*50)@R('z',i*33),{'metal':.95,'rough':.05,'spec':1.})
    for i in range(14):
        q=RS(200+i); bongkah(s,T(q.uniform(-2.9,2.9),.2,q.uniform(-10,6.5) if i>5 else 6+i*.3),q.uniform(.2,.55),i%5,'#3a4a10','#9aaa24')
def x_langit(s,t,u):
    def henge():
        m=Mesh()
        for x in(-2.3,2.3): m.add(box(1.5,8,1.3,.2,1),T(x,4,0)@R('z',2 if x<0 else -2),'#aab0c2')
        m.add(box(7.4,1.4,1.6,.2,1),T(0,8.6,0)@R('z',1.5),'#b8bece'); return m
    for x,z,k,r in((-5.2,-13,1.0,24),(6.4,-20,1.25,-20),(0,-40,1.9,4),(-17,-58,2.4,20),(19,-74,3.,-24)): cc(s,'henge',henge,T(x,0,z)@R('y',r)@S(k),{'flat':1})
    for i,(x,y,z,k) in enumerate(((-5,14,-22,2.2),(7,18,-34,3.2),(-13,24,-60,5.),(4,27,-80,6.),(18,30,-100,8.))): pulau(s,x,y,z,k,i,'#8a90a8','#c4c8d8','#6ab83a',t)
    q=RS(5)
    for i in range(110):
        z=q.uniform(-26,8); w=.33*(17-z)+1; x=q.uniform(-w,w)
        if abs(x)<1.9 and z>2: continue
        h=q.uniform(.5,1.1); tiang(s,(x,0,z),(x+.1*math.sin(t*2+i),h,z),.04,'#3f8a2a')
        O_(s,.17,T(x+.1*math.sin(t*2+i),h,z)@S(1,.7,1),['#ffffff','#ffd84a','#ff8ab8','#c89aff'][i%4],{**FL,'emis':.35})
    for i in range(9):
        f=math.sin(t*9+i)*32; x,y,z=-9+((t*2.6+i*2.7)%20),12+i%4*1.8+math.sin(t+i),-14-i*3
        for sg in(-1,1): B(s,1.1,.06,.34,T(x,y,z)@R('z',sg*f)@T(sg*.5,0,0),'#ffffff')
    rumput(s,'fg_l',np.c_[RS(3).uniform(-4,4,130),np.zeros(130),RS(4).uniform(6.5,10,130)],1.0,('#3a7a24','#6ab83a','#a8d850'),t,.34)
def x_pabrik(s,t,u):
    v=1-sm(u,.45,1.0); pos=6*(u-u*u/2)*2.2
    for j,z in enumerate((-5.5,-17,-30,-46)):# presses over the belt
        k=1+j*.25; d=abs(math.sin(pos*2.2+j))*2.2*max(.0,v)+(1-v)*.4
        for sg in(-1,1): B(s,.8,11*k,1.0,T(sg*3.3*k,5.5*k,z),'#394458',VR); B(s,.2,11*k,.2,T(sg*2.8*k,5.5*k,z+.55),'#ffc53d')
        B(s,7.6*k,1.5,1.8,T(0,11*k,z),'#46536c',VR); C_(s,.55,5,T(0,6.4*k-d*.6,z),'#c8d0e0',CH,20); B(s,3.6,1.0,2.0,T(0,6.2*k-d,z),'#c03038',VR); B(s,3.7,.24,2.1,T(0,5.6*k-d,z),'#ffc53d')
        O_(s,.3,T(-2.6*k,12*k,z+.8),'#ff3a30' if (math.sin(t*9+j)>0)==(v>.2) else '#40100c',GLOW(1.6*max(.15,v)))
    def lembar(d_,im):
        import cv2 as cv
        for a_ in range(3):
            for b_ in range(3):
                c=Image.open('tex/'+['ksky','kbase','kdark'][(a_+b_)%3]+'.png').convert('RGB').resize((222,310),Image.LANCZOS); im.paste(c,(8+a_*230,8+b_*318))
    for i in range(12):# uncut sheets riding the overhead line
        x=(-1)**i*(4.9+(i//2)*1.5); z=-3-(i//2)*9; M=T(x,9.8+(i//2)*1.1+.1*math.sin(t+i),z)@R('y',(-1)**i*-32)
        B(s,4.4,.2,.2,M@T(0,3.1,0),'#c8d0e0',CH); s.add(one(prism(rrect(4.1,5.65,.05),.04)),{**FL,'tex':TX('lbr',706,962,'#f4f0e4',lembar),'emis':.22},M)
    for x in(-2.6,2.6):
        for j in range(22): C_(s,.18,5.0,T(-2.5,1.45,3.6-j*1.1)@R('z',-90),'#8a94a8',CH,10) if x<0 else None
    for sg in(-1,1):# robot arms
        for j,z in enumerate((1.5,-11,-24)):
            a=math.sin(pos*1.6+j+sg)*24*v; M=T(sg*(6.4+j*1.6),0,z-3); C_(s,.8,1.2,M,'#ff8a1e',VR); M=M@T(0,1.2,0)@R('z',sg*(18+a*.5)); B(s,.6,4.2,.6,M@T(0,2.1,0),'#ff9a2e',VR); M=M@T(0,4.2,0); O_(s,.5,M,'#2a3040',VR); M=M@R('z',sg*(48-a)); B(s,.44,3.0,.44,M@T(0,1.5,0),'#ff9a2e',VR); M=M@T(0,3,0)
            for g in(-1,1): B(s,.12,.7,.3,M@T(g*.24,.3,0),'#c8d0e0',CH)
    for i in range(9): tali(s,(-9+i*.7,20+i*.3,-4-i*8),(9-i*.5,21+i*.4,-7-i*8),2.2,.09,['#c03038','#2a3040','#ffc53d'][i%3])
def x_masih(s,t,u):
    for i,(x,y,z,k) in enumerate(((-5.4,12.5,-14,1.7),(6,15,-22,2.4),(-10,20,-44,4.),(12,23,-60,5.),(0,27,-84,6.))): pulau(s,x,y,z,k,i+1,'#2a1a60','#6a4ab0','#3ad8c8',t)
    for i in range(16):
        q=RS(50+i); x=q.uniform(-7,7); z=q.uniform(-24,-5); kristal(s,T(x,19+q.uniform(0,3),z)@R('z',180)@S(1.6,1,1.6),q.uniform(2.5,7),['#b060ff','#3ad8c8','#6a8aff'][i%3],i)
    for i in range(12):
        q=RS(80+i); sg=(-1)**i; z=6.5-i*2.2; kristal(s,T(sg*(2.9+max(0,-z)*.32+q.uniform(0,1)),-.2,z)@R('z',-sg*q.uniform(5,24))@S(1.9,1,1.9),q.uniform(1.2,3.8)+max(0,-z)*.16,['#d080ff','#3ad8c8','#ffd34a'][i%3],i)
    M=T(0,5.6,-7.5)@R('z',t*14)# psychic seal
    for r,w in((6.4,.12),(5.7,.05),(4.2,.09)): s.add(one(torus(r,w,96,6),'#c8a0ff'),GLOW(1.2),M@R('x',90))
    for i in range(24): a=i*math.pi/12; B(s,.13,.5 if i%3 else .95,.06,M@T(math.sin(a)*6.05,math.cos(a)*6.05,0)@R('z',-i*15),'#ffe2a0',GLOW(1.2))
    M2=T(0,5.6,-7.3)@R('z',-t*20)
    for k in range(2):
        for i in range(3):
            a=math.radians(i*120+k*60); b=math.radians(i*120+120+k*60); p,q_=[(M2@np.array((math.sin(x)*4.2,math.cos(x)*4.2,0,1)))[:3] for x in(a,b)]; s.add(one(tube([p,q_],.05,5),'#8af0ff'),GLOW(1.2))
    for i in range(5): sendok(s,T((-1)**i*(3.4+i*.9),10.5+i*1.1+.4*math.sin(t+i),-3-i*3)@R('z',i*50+t*24)@S(.5),0,'#e8ecf8')
def x_waktu(s,t,u,k):
    def hf(x,z): return 1.5*np.sin(x*.11+z*.05)*np.cos(z*.09-x*.03)*np.clip((-z-4)/18,0,1)+.8*np.sin(x*.31+z*.17)*np.clip((-z-10)/20,0,1)
    P,N,U,I=plane(260,230,110,110,hf,uv=30.); 
    s.add(one((P,N,U,I)),{**FL,'tex':tnoise('dune' if k<2 else 'dune_malam','#b8662a' if k<2 else '#5a3040','#eaa04a' if k<2 else '#8a4a50',60,(20,70),5)},T(0,.02,-98))
    for i,(x,y,z,r,sp) in enumerate(((-4.6,.6,-6,2.2,30),(5.0,1.0,-11,3.0,-22),(-9,2,-24,5.0,16),(12,3,-38,7.0,-12),(-20,4,-60,11.,8))): gigi(s,T(x,y,z)@R('x',72)@R('z',(-1)**i*14)@R('y',t*sp*(1+k*2)),r,['#c8882e','#a86a28','#8a4a24'][i%3],14)
    for i,(x,y,z,r) in enumerate(((-4.4,13.6,-6,1.25),(4.9,18.0,-13,2.0),(-7.6,24.5,-25,3.0),(9.0,31,-38,4.2),(-2.5,40,-58,5.6))): jam(s,T(x*(1.12 if k==1 else 1),y*(.84 if k==1 else 1)+.4*math.sin(t+i),z)@R('y',12*math.sin(t*.6+i))@R('z',8*math.sin(t*.5+i)),r,t*(60+k*200)+i*40,t*(360+k*900))
    for i,(x,z,h,a) in enumerate(((-6.4,-15,9,0),(7.4,-20,12,4),(-11,-34,6,-12),(4.8,-29,1.0,0),(14,-50,16,-5))): pilar(s,x,z,h,.9,'#d8a468' if k<2 else '#8a6078',i!=3,a)
    pilar(s,-3.5,3.4,3.2,.45,'#d8a468' if k<2 else '#8a6078',False,-84,.4)
    serpihan(s,t*2,120,9+k,('#ffe0a0','#ffc060'),(-10,0,-30),(10,16,6),.7,.07,.07,.6)
    gl=lambda x,z,kk: s.glass(one(lathe([(.1,3.25),(.35,3.05),(1.45,2.1),(1.62,1.2),(1.3,.5)],36),'#eaf6ff'),dict(spec=1.,ior=.05),T(x,0,z)@S(kk)) and s.glass(one(lathe([(.1,3.25),(.35,3.45),(1.45,4.4),(1.62,5.3),(1.3,6.0)],36),'#eaf6ff'),dict(spec=1.,ior=.05),T(x,0,z)@S(kk))
    gl(0,-3,1.35)
def x_kamar(s,t,u):
    d=sm(u,.25,.8)
    C_(s,4.4,.06,T(-.4,.0,-2),'#2a5a8c',FL,48); To(s,3.8,.1,T(-.4,.07,-2),'#ffd34a'); To(s,2.6,.08,T(-.4,.07,-2),'#ffffff')
    for j in range(4):# shelves
        y=8+j*4.2; B(s,9.5,.4,2.2,T(10.2,y,-38),'#8a5a30'); q=RS(60+j); x=6.0
        while x<14.4:
            w,h=q.uniform(.4,.8),q.uniform(1.8,3.2); B(s,round(w,1),round(h,1),1.4,T(x+w/2,y+.2+round(h,1)/2,-37.8)@R('z',q.choice([0,0,0,-9])),['#e8505a','#ffc53d','#3a9ae8','#4ab860','#b070ff','#f0ece0'][q.randint(0,6)]); x+=w+.06
    for i,(n,x,y,h) in enumerate((('kbase',-15.4,30,6.6),('alakazam',-9.4,31,7.2),('abra',-3.2,30.4,6.6),('ksky',1.6,16,5.4))): kartu(s,n,h,T(x,y,-39.0)@R('z',(-1)**i*3)); B(s,1.2,.4,.06,T(x,y+h/2,-38.8),'#ffe9a0')
    for sg in(-1,1): kain(s,T(-9+sg*7.6,27.5,-37.6),3.4,16,t*.7+sg,'#e86a4a',sg,'top',.26,8,10)
    P=tali(s,(-17,37,-37),(17,38,-37),3.0,.08,'#2a2040')
    for i in range(1,19): O_(s,.42,T(*P[i])@T(0,-.5,0),['#ffd34a','#ff6a5a','#6ad8ff','#a8ff8a'][i%4],GLOW(.6+.8*max(0,math.sin(t*3+i))))
    C_(s,.09,9,T(3,31,-14),'#2a2040',FL,8); cc(s,'lmp',lambda: one(lathe([(3.0,0),(2.6,.5),(.6,2.4),(.3,2.6)],32),'#ffc53d'),T(3,28.6,-14)); O_(s,1.1,T(3,28.8,-14),'#fff3d0',GLOW(1.5))
    kt=1-d# toys go down, cartons come up
    if kt>.02:
        for i in range(16): a=i*.39; B(s,1.0,.12,.24,T(-.4+math.cos(a)*3.2,.12,-2+math.sin(a)*3.2)@R('y',-math.degrees(a)),'#5a3a24')
        for i in range(4):
            a=t*1.1-i*.42; M=T(-.4+math.cos(a)*3.2,.55*kt,-2+math.sin(a)*3.2)@R('y',-math.degrees(a)+90)@S(kt); B(s,1.2,.8,.8,M,['#d8242c','#3a9ae8','#ffc53d','#4ab860'][i],VR)
            for w in(-.35,.35): C_(s,.2,.86,M@T(w,-.36,-.43)@R('x',90),'#20202a',FL,14)
    for i,(x,z,w,h) in enumerate(((-6.6,-9,4.2,3.2),(-3.8,-13,3.4,2.6),(6.6,-10,4.6,3.6),(6.2,-9.6,3.2,2.4),(-7.2,-15,5.,4.))):
        g=back(min(1,max(0,d*1.6-i*.15))/.5)
        if g>.02:
            y=(3.6*g if i==3 else 0); M=T(x,y,z)@R('y',i*23-30)@S(1,g,1); B(s,w,h,w*.8,M@T(0,h/2,0),'#c89458'); B(s,w*.16,h+.04,w*.81,M@T(0,h/2,0),'#ead8a8'); B(s,w*.5,h*.3,.05,M@T(0,h*.45,w*.41),'#f0e4c8')
def x_binder(s,t,u):
    q=RS(9)
    for i in range(18):# an endless archive of binders
        sg=(-1)**i; j=i//2; z=-5-j*9.5; x=sg*(6.6+j*2.0); h=17+q.uniform(0,9)+j*1.4
        c=['#7a2440','#24507a','#2a6a4a','#8a5a20','#5a2a8a'][i%5]; M=T(x,-6+h/2,z)@R('y',-sg*(26-j*1.4))
        B(s,6.0,round(h,1),1.6,M,c,VR); B(s,5.5,round(h-.7,1),1.3,M@T(.35,0,0),'#e8e0cc'); B(s,.3,round(h-3,1),1.7,M@T(-2.6,0,0),'#ffc53d',GD); B(s,2.6,1.2,.05,M@T(0,h*.28,.83),'#f4ecd8')
        for y in(-.3,0,.3): To(s,.7,.14,M@T(-3.0,y*h,0)@R('y',90)@R('x',90),'#c8ccd8',CH)
    for y in(-1,5,11): s.add(one(torus(.95,.2,40,12),'#dfe4ee'),CH,T(-6.6,y,-.25)@R('y',0)@R('x',90))
    for i in range(18): 
        a=i*.35+t*.35; kartu(s,'x',1.9,T(math.cos(a)*11,15+3*math.sin(a*2+i),-16+math.sin(a)*8)@R('y',a*80)@R('z',a*50),polos=1.)
    for i in range(3): s.add(one(torus(11+i*1.5,.12,90,8),['#8a5aff','#3ad8c8','#ffc53d'][i]),GLOW(1.0),T(0,6,-9)@R('x',90+18*math.sin(t*.5+i))@R('z',12*i))
def desk(s,t,u,warm):
    for i in range(9): B(s,.18,1.05,17,T(12.5,8+i*1.7,11)@R('y',-43)@R('z',28),'#1a1414')# blinds between lamp and desk
    x,z=5.0,-5.6# mug
    C_(s,1.05,2.0,T(x,.02,z),'#d8d0c0' if warm else '#3a6a8a',VR,32); C_(s,.92,.05,T(x,1.92,z),'#2a1408',{**FL,'rough':.1,'spec':1.},32); To(s,.62,.16,T(x+1.2,1.0,z)@R('x',90),'#d8d0c0' if warm else '#3a6a8a',VR)
    To(s,1.15,.05,T(-5.2,.09,5.6),'#2a1408'); To(s,1.1,.03,T(-4.6,.1,6.3),'#3a1c0c')
    M=T(-5.6,0,-6.4); C_(s,1.3,.35,M,'#b08a3a',GD,32); tiang(s,(-5.6,.3,-6.4),(-6.4,5.2,-7.2),.16,'#c89a40'); tiang(s,(-6.4,5.2,-7.2),(-3.7,7.0,-5.2),.16,'#c89a40')
    cc(s,'lamp',lambda: one(lathe([(1.7,0),(1.5,.3),(.55,1.5),(.3,1.7)],32),'#1e6a4a'),T(-3.5,6.0,-5.0)@R('z',-18)@R('x',-16),VR); O_(s,.5,T(-3.4,6.0,-4.9),'#fff0c0',GLOW(2.))
    for i in range(6): B(s,4.2,.16,5.4,T(-8.0+.1*i,.1+i*.17,2.6)@R('y',8-i*3),['#c8a468','#b08a50','#d8b880'][i%3])
    for i in range(4): B(s,3.6,.05,4.8,T(6.1-.1*i,.08+i*.06,-.8)@R('y',-12+i*7),'#efe6cc')
    M=T(.6,.42,4.9)@R('y',-24)# fountain pen
    s.add(one(cyl(.17,3.6,.05,16),'#141018'),VR,M@R('z',90)); s.add(one(cyl(.19,.5,.04,16),'#ffc53d'),GD,M@T(-1.5,0,0)@R('z',90)); cc(s,'nib',lambda: one(lathe([(.14,0),(.1,.35),(0,.7)],10),'#ffd880'),M@T(0,0,0)@R('z',-90),GD)
    for i,(x,z,r) in enumerate(((-1.8,-6.9,30),(1.2,-6.4,-50),(-5.6,3.9,80),(5.7,1.4,14))):
        for k in(.32,.2): s.add(one(torus(k,.035,24,6),'#dfe4ee'),CH,T(x,.42,z)@R('y',r)@S(1.9,1,1))
    for i,(x,z,n) in enumerate(((-5.6,-6.6+.4,'1'),(2.7,-7.2,'2'),(5.4,.7,'3'))):# evidence markers
        M=T(x,.3,z)@R('y',-12+i*14)
        def tag(d,im,n=n): d.text((128,128),n,font=PP.F('UltraBold',190),fill=(20,14,10),anchor='mm')
        s.add(one(prism(rrect(1.25,1.25,.05),.04)),{**FL,'tex':TX('ev'+n,256,256,'#ffd23a',tag),'emis':.18},M@T(0,.58,.2)@R('x',-24)); B(s,1.25,1.25,.05,M@T(0,.58,-.3)@R('x',24),'#e0b020')
    for i,(n,x,z,r) in enumerate((('ksky',-6.4,-3.2,-22),('kbase',.4,-8.0,9))): kartu(s,n,2.3,PP.datar(x,.62+.03*i,z,r)); B(s,2.1,.05,2.8,T(x,.56+.03*i,z)@R('y',r),'#f8f4e8')
def lensa(s,x,y,z): s.glass(one(cyl(1.02,.03,.01,40),'#f4faff'),dict(lens=1.55,spec=.5),T(x,y+.02,z))
def x_gugat(s,t,u):
    desk(s,t,u,True); m=sm(u,0,.45)
    if u<.46: lensa(s,-3.6+m*4.2,1.3,-1.6+m*.9)
    for a,b in(((3.7,.7,-6.0),(-3.9,.8,-1.9)),((-3.3,.7,-6.4),(4.5,.9,1.8)),((.4,1.0,-7.2),(-3.3,.7,-6.4)),((.4,1.0,-7.2),(3.7,.7,-6.0))): PP.benang(s,[a,b])
    if u>.68:
        for i in range(16):# papers kicked up by the stamp
            q=RS(300+i); w=(u-.68)*2.6; a=q.uniform(0,6.28); r=w*q.uniform(2,7); y=.6+w*q.uniform(3,8)-w*w*6
            if y>.2: B(s,1.0,.03,1.35,T(2.2+math.cos(a)*r,y,2.9+math.sin(a)*r)@R('x',w*400+i*40)@R('z',w*300+i*60),'#efe6cc')
def x_pintu(s,t,u):
    desk(s,t,u,False); m=sm(u,.05,.8); lensa(s,-2.8+m*4.6,1.35,-.9+m*.5)
    for a,b in(((3.6,.7,-6.2),(-4.4,.9,1.9)),((.4,1.0,-7.2),(-3.6,.7,-6.2)),((.4,1.0,-7.2),(3.6,.7,-6.2))): PP.benang(s,[a,b])
def x_maaf(s,t,u):
    d=sm(u,.3,.85)
    for i,(x,z,h,a) in enumerate(((-6.2,-9,11,3),(6.6,-12,6,-6),(-8.6,-22,16,-2),(10,-28,18,4),(-13,-42,9,8),(16,-54,24,-3))): pilar(s,x,z,h,1.05,'#a89aa8',i%3!=1,a)
    pilar(s,-6.4,-3.2,6.0,.75,'#988a98',False,-86,.7); pilar(s,2.4,-15,7.0,.95,'#988a98',False,-82,.8)
    B(s,24,2.4,3,T(-1,18.2,-24)@R('z',5),'#a89aa8'); 
    rumput(s,'mf_g',np.c_[RS(6).uniform(-9,9,420),np.zeros(420),RS(7).uniform(-26,8,420)]*np.array((1,1,1)),.75,('#2f6a3a','#4a9a4a','#8ac85a'),t,.3)
    serpihan(s,t,60,12,('#ffc0d8','#ffffff','#ffe08a'),(-8,0,-24),(8,14,6),.7*max(.1,d),.2,.2,.4)
    M=T(-3.6,0,4.4); C_(s,.5,.12,M,'#c89a40',GD); tiang(s,(-3.6,0,4.4),(-3.5,2.4,4.4),.07,'#d8a840'); 
def x_pulih(s,t,u):
    for i,(x,y,z,k) in enumerate(((-5.6,13,-15,1.8),(6.4,16,-24,2.6),(-12,21,-46,4.4),(13,25,-64,5.6),(0,30,-92,7.))): pulau(s,x,y,z,k,i,'#4a1c50','#9a4a80','#ffc53d',t)
    for i in range(14):# columns put themselves back together, block by block
        sg=(-1)**i; j=i//2; x=sg*(4.6+j*1.7); z=-3-j*7.5; n=6+j
        for k in range(n):
            g=sm(u*1.5-k*.06-j*.05,0,.35); y=k*1.3+(1-g)*(6+k); a=(1-g)*(50+k*30)*sg
            C_(s,.8,1.2,T(x+(1-g)*sg*2.5,y,z)@R('z',a)@R('y',a),'#f2d8b0' if k%2 else '#e8c088',VR,14)
            if g>.9 and k: To(s,.84,.06,T(x,y,z),'#ffc53d',GLOW(1.2))
    for i in range(12): 
        a=i*math.pi/6+t*.7; sendok(s,T(math.cos(a)*5.4,9.8+.5*math.sin(t*2+i),-5+math.sin(a)*4)@R('z',-math.degrees(a))@S(.42),.5*(1-sm(u,.2,.7)),'#ffe2a0')
    s.add(one(torus(5.4,.1,90,8),'#ffd34a'),GD,T(0,9.8,-5))
    serpihan(s,-t,110,14,('#ffd34a','#fff0b0','#ff9ad0'),(-8,0,-26),(8,18,6),1.2,.13,.13,1.0)
def x_diam(s,t,u):
    for i in range(12):# a colossal cell
        a=math.pi*(.02+i/11*.96); x,z=math.cos(a)*6.4,-math.sin(a)*6.4-.5; C_(s,.17,26,T(x,0,z),'#8a94b4',{'metal':.85,'rough':.2,'spec':1.},12)
    for y in(1.2,11.5,18): 
        a=np.linspace(.03,math.pi-.03,50); s.add(one(tube(np.c_[np.cos(a)*6.4,np.full(50,y),-np.sin(a)*6.4-.5],.16,8),'#8a94b4'),{'metal':.85,'rough':.2,'spec':1.})
    for i in range(20):# twenty tally marks, one a year
        g_=i//5; k=i%5; on=u*1.5>i/20; x=-3.6+g_*2.05+k*.34; M=T(x,11.6,-5.2) if k<4 else T(-3.6+g_*2.05+.5,11.6,-5.2)@R('z',62)
        B(s,.11,1.9 if k<4 else 2.1,.08,M,'#bcd0ff' if on else '#1c2540',GLOW(1.4 if on else .1))
    for i,(x,z,n) in enumerate(((-3.4,2.5,17),(3.6,1.5,14),(-5.2,-9,22),(5.4,-11,20),(2.4,-14,16),(-1.9,-17,18))): rantai(s,x,21,z,n,1.5,sw=.5*math.sin(t*.7+i))
    for i in range(10): sg=(-1)**i; j=i//2; pilar(s,sg*(9+j*3.2),-14-j*13,34+j*8,1.6+j*.3,'#28304c')
    To(s,.62,.16,T(-2.6,.2,4.2)@R('z',8),'#8a94b4',CH); To(s,.62,.16,T(-1.5,.2,4.6),'#8a94b4',CH); rantai(s,-2.0,.62,4.4,1,1.)
def x_ampun(s,t,u):
    for i,(x,z,k) in enumerate(((-5.4,-9,1.3),(6.4,-13,1.7),(-9.5,-24,2.4),(10.5,-32,3.0),(-3.6,-40,2.6),(17,-54,4.4),(-19,-60,4.6))): pohon(s,T(x,0,z),k,t,i%3,'#f0a030','#ffd860')
    for i,(x,y,z,k) in enumerate(((-6,17,-30,2.6),(8.6,22,-48,4.2),(-3,28,-78,6.))): pulau(s,x,y,z,k,i+2,'#a86a4a','#f0b888','#ffd050',t)
    for i in range(10):
        f=math.sin(t*8+i)*34; x,y,z=-8+((t*2.2+i*2.3)%18),12.5+i%4*1.6+math.sin(t+i),-10-i*3.4
        for sg in(-1,1): B(s,1.1,.06,.34,T(x,y,z)@R('z',sg*f)@T(sg*.5,0,0),'#fffaf0')
    rumput(s,'am_f',np.c_[RS(3).uniform(-4,4,150),np.zeros(150),RS(4).uniform(6,9.5,150)],1.15,('#c88a20','#f0b830','#ffe08a'),t,.36)
    q=RS(31)
    for i in range(60):
        z=q.uniform(-22,7); w=.33*(17-z)+.6; x=q.uniform(-w,w)
        if abs(x)<2.2 and z>1: continue
        h=q.uniform(.7,1.5); tiang(s,(x,0,z),(x+.14*math.sin(t*2+i),h,z),.05,'#8a7a20'); O_(s,.22,T(x+.14*math.sin(t*2+i),h,z)@S(1,.8,1),['#ff7a4a','#ffffff','#ffd84a'][i%3],{**FL,'emis':.4})
def x_kembali(s,t,u):
    q=RS(71)
    for i in range(26):# every other card in the world gets blown aside
        a=q.uniform(0,6.28); v=q.uniform(3,10); g=u*2.4; r=2.5+v*g; kartu(s,'x',1.3,T(math.cos(a)*r,5+math.sin(a)*r*1.4,-2-i*.7)@R('y',i*40+t*200)@R('z',i*70+t*120),polos=1.)
    for i in range(10): a=i*math.pi/5+t*.6; s.add(one(lathe([(0,0),(.9,26),(0,26)],4),'#bff4ff'),{**FL,'emis':.7,'nosh':1},T(0,5,-14)@R('z',math.degrees(a)))
    for sg in(-1,1): sendok(s,T(sg*3.4,4.4,2.6)@R('z',-sg*14)@S(.62),0,'#eef4ff')
def x_giliran(s,t,u):
    sw=9*math.sin(t*1.7); s.add(one(cyl(1.7,.5,.1,36),'#c89a40'),GD,T(0,0,-6)); C_(s,.34,13,T(0,.4,-6),'#d8a840',GD); O_(s,.75,T(0,13.7,-6),'#ffd880',GD)
    M=T(0,12.8,-6)@R('z',sw); B(s,10.6,.42,.42,M,'#d8a840',GD)
    for sg in(-1,1):
        p=(M@np.array((sg*5.1,0,0,1)))[:3]; y=p[1]-5.2
        for a in(-1.5,1.5): tiang(s,tuple(p),(p[0]+a,y,p[2]),.05,'#ffd880')
        cc(s,'pan',lambda: one(lathe([(0,-.5),(1.2,-.3),(1.9,.15),(2.0,.2),(1.8,.2),(0,-.3)],36),'#d8a840'),T(p[0],y,p[2]),GD)
        if sg<0: cc(s,'cup',lambda: one(lathe([(.55,0),(.5,.15),(.14,.4),(.14,.8),(.75,1.3),(.95,2.1),(.85,2.1),(.6,1.4),(0,1.2)],28),'#ffd34a'),T(p[0],y-.1,p[2]),GD); bintang(s,T(p[0],y+2.9,p[2]),.5,'#fff3b0',1.2)
        else:
            for k in range(3): bongkah(s,T(p[0]-.7+k*.7,y+.4,p[2]),.6,k,'#2a2a40','#5a5a78')
    for i in range(12): sg=(-1)**i; j=i//2; pilar(s,sg*(7.2+j*2.6),-14-j*11,16+j*5,1.1+j*.2,'#e8b860' if sg<0 else '#3a3a52',True,0 if sg<0 else -4)
    for i in range(8): kristal(s,T(3.0+i*.5,-.2,5.5-i*2.0)@R('z',-20)@S(1.6,1,1.6),1.2+.3*i,'#ff3a40',i)
    for i in range(3): awan3(s,T(5+i*4,15+i*3,-12-i*9),3.2+i,i,'#22182e','#4a3448',.05)
    if math.sin(t*7)>.72:
        pts=np.array([(6.5,19,-20),(5.2,14.5,-20),(6.6,12,-20),(5.0,7,-20),(6.0,3,-20),(5.2,0,-20)],float); s.add(one(tube(pts,.16,5),'#ffffff'),GLOW(2.4))
def x_none(s,t,u): pass
def hilang2(t,u,card=True):
    """the lonely one: lights die, the card turns to ash, only the spoon is left"""
    s=Scene(); lantai_(s,'hl_f','#04060a','#0b0f18',0,.15)
    q=RS(5)
    for i in range(26):# a dead field
        z=q.uniform(-46,6); w=.34*(20-z)+1; x=q.uniform(-w,w)
        if abs(x)<3.0 and z>-9: x=3.4*np.sign(x)+x
        if i%2: kristal(s,T(x,-.3,z)@R('z',q.uniform(-34,34))@S(1.6,1,1.6),q.uniform(1.4,4.2)+max(0,-z)*.09,['#2a3040','#363c4e','#1e2432'][i%3],i)
        else: sendok(s,T(x,2.6+max(0,-z)*.03,z)@R('z',q.uniform(-26,26))@S(.62+max(0,-z)*.012),(.55+.2*(i%3))*(-1)**(i//2),'#5a6274')
    for i in range(6):# bare trees
        sg=(-1)**i; z=-10-i*9; x=sg*(4.4+i*1.9); h=11+i*2.6; r=RS(40+i); tiang(s,(x,0,z),(x+sg*.5,h*.62,z),.34+.05*i,'#0c0f16')
        for k in range(9): y=h*(.34+.07*k); a=r.uniform(-1.1,1.1)+(1.2 if k%2 else -1.2); L_=h*.32*(1-.05*k); p=(x+math.sin(a)*L_,y+abs(math.cos(a))*L_*.8,z+r.uniform(-1,1)); tiang(s,(x+sg*.3,y,z),p,.12,'#0c0f16'); tiang(s,p,(p[0]+r.uniform(-1.4,1.4),p[1]+r.uniform(.4,1.6),z),.06,'#0c0f16')
    gunung2(s,'#05070c','#10151f',30)
    awan_mist(s,t*.5,'#0c111b','#1a2230',13,33,(-.4,1.0),(-46,-7),3.2,.10)
    awan_mist(s,t*.4,'#0a0d15','#161c29',14,35,(17,25),(-60,-8),5.0,.10)
    m=Mesh(); q=RS(71)
    for i in range(170):
        x=q.uniform(-11,11); z=q.uniform(-30,5); y=18-((t*q.uniform(8,11)+q.uniform(0,18))%18)
        if abs(x)<2.2 and z>.2: continue
        m.add(box(.018,.62,.018,.006,1),T(x,y,z)@R('z',5),'#7f8dac')
    s.add(m,{**FL,'emis':.42,'nosh':1})
    for i in range(16):# drops on the water
        ph=(t*.9+i*.37)%1; k=RS(int(t*.9+i*.37)*31+i); x,z=k.uniform(-6,6),k.uniform(-14,5); s.add(one(torus(.15+ph*.9,.02,30,5),'#8a9ac0'),{**FL,'emis':.6*(1-ph),'nosh':1},T(x,.03,z))
    g=sm(u,.0,.55)# the other two drift off into the dark
    for sg,n in((-1,'dpabra'),(1,'dpala')): kartu(s,n,4.4,T(sg*(2.9+g*1.6),5.2-g*.8,-3.5-g*17)@R('y',-sg*g*46)@R('z',sg*(3+g*9)))
    if card and u<.70: kartu(s,'ksky',5.0,T(0,5.1-.9*sm(u,.1,.6),.5)@R('z',-1-7*sm(u,.12,.6))@R('x',5*sm(u,.1,.6)))
    # ash, taken by the wind
    v=u-.20
    if v>0:
        q=RS(17); m=Mesh()
        for i in range(420):
            y0=q.uniform(0,1); t0=(1-y0)*.42+q.uniform(0,.06); k=v-t0
            if k<=0: continue
            life=k/q.uniform(.32,.75)
            if life>1: continue
            x=q.uniform(-1.8,1.8)+k*q.uniform(3,9)+.4*math.sin(k*14+i); y=2.2+y0*5.0+k*q.uniform(1.0,5.5)-k*k*2; z=.7+k*q.uniform(-7,1.5); r=q.uniform(.018,.06)*(1-life*.6)
            m.add(box(r*2,r*2.6,r*.5,.004,1),T(x,y,z)@R('x',k*500+i*30)@R('z',k*400+i*50),['#9aa2b4','#5d6476','#8f8a70','#6c6480'][i%4])
        if m.k: s.add(m,{**FL,'emis':.62,'nosh':1})
    # the spoon he was holding falls and stays
    if u>.56:
        k=min(1,(u-.56)/.12); y=4.4*(1-k*k)+.34; r=90*sm(u,.56,.68); b=abs(math.sin((u-.68)*60))*.35*math.exp(-(u-.68)*30) if u>.68 else 0
        sendok(s,T(.1,y+b,1.4)@R('y',24)@R('z',-r)@R('y',90*sm(u,.56,.68))@S(.55),.45,'#e6ecf8')
        if u>.68:
            for i in range(3):
                w=(u-.68)*3.4-i*.16
                if 0<w<1: s.add(one(torus(w*6.5,.05*(1-w)+.012,80,6),'#b8c8f0'),GLOW(1.0*(1-w)),T(.1,.04,1.4))
    fl=1-.5*(math.sin(t*31)>.93)*(u<.4)
    l=cahaya('hl2','#020308','#05070d','#121824','#070a11',(1.15*fl,1.25*fl,1.6*fl),(.07,.09,.16),fogd=.060,fog0=16,pts=[(0,9,3,.55*fl,.62*fl,.95*fl,6),(-3,7,-1,.5*(1-g),.45*(1-g),.8*(1-g),5),(3,7,-1,.5*(1-g),.45*(1-g),.8*(1-g),5)])
    e=fx(t*.5,(.45,.55,.8),61,(.35,.42,.65),.12)
    e['beams']=[([(-1.2,21,1),(1.2,21,1),(2.9,.1,1.4),(-2.9,.1,1.4)],(.036*fl,.044*fl,.066*fl))]
    return s,l,e
WM=dict(y=0,k=.85,r0=.32,rough=.3)
def V_(col,k=.004,**q): return dict(k=k,n=26,maxd=70.,col=col,**q)
# extras, light overrides, camera keys (u, eye, target, fov, roll)
X={
 'jepang':(x_jepang,dict(mirror=dict(y=0,k=.95,r0=.35,rough=.4,puddle=.40,ps=.05,ripple=.5),vol=V_((1.,.6,.4),.0016),rt={}),
   [(0,(-2.6,1.3,17),(0,7.5,-10),74,-5),(.45,(-.6,3.0,15.5),(0,5.6,-2),62,0),(1,(1.4,3.6,13.4),(0,5.1,0),56,2)]),
 'cermin':(x_jepang,dict(mirror=dict(y=0,k=.95,r0=.35,rough=.4,puddle=.40,ps=.05,ripple=.5),rt={}),
   [(0,(3.4,4.4,13.4),(.4,5.2,0),54,3),(.5,(.6,5.4,11.6),(.2,5.4,0),52,0),(1,(-.8,6.0,10.4),(0,5.6,0),52,-2)]),
 'ladang':(x_ladang,dict(mirror=dict(y=.015,k=.9,r0=.3,rough=.18),vol=V_((.8,.5,1.),.0022),rt={}),
   [(0,(0,1.2,17.5),(0,8.5,-8),76,0),(.42,(-3.4,3.6,14.5),(0,5.4,0),60,-5),(1,(1.8,5.2,12.4),(.3,5.0,0),58,4)]),
 'gugat':(x_gugat,dict(rt={},kc=(2.6,2.0,1.3),sky=(.34,.28,.30),vol=V_((1.,.75,.45),.0045,gs=.6)),
   [(0,(-3.6,9.5,8.6),(-1.6,0,-.6),54,-9),(.36,(-.6,12.6,8.0),(-.2,0,-.8),58,-3),(.62,(.3,16.5,10),(0,0,-.8),58,1),(1,(1.6,13,10.5),(.8,0,.2),56,4)]),
 'meniru':(x_meniru,dict(mirror=dict(y=0,k=.9,r0=.35,rough=.2),rt=dict(ao=.3)),
   [(0,(-1.2,2.0,15.5),(0,6.4,-4),66,-6),(.5,(0,5.0,14.6),(0,5.2,0),62,0),(1,(1.5,6.0,13.2),(0,5.0,0),58,4)]),
 'langit':(x_langit,dict(mirror=dict(y=0,k=.95,r0=.45,rough=.12,puddle=.56,ps=.035,ripple=.35),vol=V_((1.,.95,.8),.0012),rt=dict(gi=.8,ao=.35)),
   [(0,(-1.4,.9,13),(1,10,-14),78,3),(.5,(.4,2.8,15.5),(.2,5.8,-2),64,0),(1,(1.5,4.4,14.2),(.4,5.0,0),58,-2)]),
 'pabrik':(x_pabrik,dict(mirror=dict(y=0,k=.8,r0=.3,rough=.4),vol=V_((.7,.8,1.),.003),rt={}),
   [(0,(0,12.5,14),(0,3,-14),64,0),(.4,(2.6,5.4,10.5),(0,2.8,-8),64,-6),(.72,(-1.8,4.2,9.0),(0,2.8,-6),64,5),(1,(0,6.6,12.5),(0,4.2,-16),66,0)]),
 'berdua':(x_masih,dict(mirror=dict(y=0,k=1.,r0=.42,rough=.16,ripple=.3),vol=V_((.6,.6,1.),.002),rt={}),
   [(0,(-3.4,1.6,16),(-1,7.5,-4),70,-5),(.42,(-1.4,4.4,16.2),(-.3,5.8,0),60,-2),(.6,(1.2,4.8,16.4),(.2,5.8,0),60,2),(1,(0,5.0,17.4),(0,5.8,-1),60,0)]),
 'hilang':(x_none,dict(mirror=dict(y=0,k=1.,r0=.40,rough=.16,ripple=.35),rt=dict(gi=.6)),
   [(0,(0,4.9,12.6),(0,5.1,0),56,0),(.18,(0,4.9,11.8),(0,5.0,0),55,0),(.5,(.3,5.0,13.4),(0,4.3,0),56,-1),(.70,(.2,7.2,17.5),(0,2.6,.6),56,-1),(1,(0,11.5,23.5),(0,2.0,-1),56,0)]),
 'waktu1':(lambda s,t,u:x_waktu(s,t,u,0),dict(vol=V_((1.,.8,.5),.0016),rt=dict(ao=.35)),[(0,(-4.6,2.2,14),(0,6,-5),68,-6),(1,(-1.4,4.6,14.8),(0,5.4,-4),64,0)]),
 'waktu5':(lambda s,t,u:x_waktu(s,t,u,1),dict(vol=V_((1.,.6,.4),.0018),rt=dict(ao=.35)),[(0,(5.6,8.5,13),(0,4.6,-5),66,7),(1,(1.6,5.4,15.4),(0,6,-5),66,1)]),
 'waktu20':(lambda s,t,u:x_waktu(s,t,u,2),dict(vol=V_((.6,.5,1.),.002),rt=dict(ao=.35)),[(0,(0,1.4,12),(0,9.5,-10),76,0),(.55,(0,7,19),(0,7.5,-12),74,0),(1,(0,13,27),(0,7,-20),72,0)]),
 'kamar':(x_kamar,dict(mirror=dict(y=0,k=.45,r0=.22,rough=.5,xz=(-45,45,-39,9)),vol=V_((1.,.75,.45),.002),rt=dict(d=16.)),
   [(0,(-2.4,2.0,12.5),(0,1.4,-2),62,-5),(.35,(0,6.5,14),(0,2.5,-8),62,0),(1,(1.4,14.5,20),(0,11,-22),64,2)]),
 'binder':(x_binder,dict(mirror=dict(y=-6,k=.95,r0=.4,rough=.22),vol=V_((.6,.5,1.),.0016),rt=dict(gi=.6)),
   [(0,(-6,1.5,31),(0,7,-4),58,-6),(.5,(-1.6,5.4,26.5),(0,5.8,0),52,-1),(1,(0,5.2,20.5),(0,5.2,0),50,0)]),
 'pintu':(x_pintu,dict(rt={},kc=(2.4,2.1,1.6),sky=(.34,.31,.32),vol=V_((1.,.9,.6),.004,gs=.6)),
   [(0,(3.8,10,8.8),(1.6,0,-.4),54,8),(.4,(.8,13.2,8.4),(0,0,-.8),58,2),(1,(-.6,16.5,10),(0,0,-.9),58,-2)]),
 'maaf':(x_none,dict(mirror=dict(y=0,k=1.,r0=.55,rough=.10,ripple=.22,dim=.85),rt=dict(gi=.7,ao=.3)),
   [(0,(-1.0,3.5,15.6),(0,3.7,-3),57,-1.2),(1,(.5,3.1,12.8),(0,3.0,-1),55,0)]),
 'pulih':(x_pulih,dict(mirror=dict(y=0,k=.9,r0=.35,rough=.2),vol=V_((1.,.7,.4),.0022),rt={}),
   [(0,(-1.6,2.6,16.4),(0,7.6,-6),66,-2.5),(.55,(-.4,4.6,15.2),(0,5.8,-1),61,-1),(1,(.9,5.4,15.6),(0,6.0,-2),61,1)]),
 'diam':(x_diam,dict(mirror=dict(y=0,k=1.,r0=.42,rough=.12,ripple=.4),vol=V_((.5,.62,1.),.003),rt={}),
   [(0,(-2.4,1.2,16),(0,9.5,-3),70,-4),(.45,(-.6,4.6,15.5),(0,7,0),62,-1),(1,(.6,5.2,12.6),(0,5.6,0),58,1)]),
 'ampun':(x_ampun,dict(vol=V_((1.,.85,.5),.003),rt=dict(gi=.9,ao=.35)),
   [(0,(2.6,1.0,12.5),(-.6,8.5,-8),74,5),(.5,(.4,3.6,15.2),(0,5.8,-1),60,0),(1,(-1.4,4.8,13.6),(0,5.1,0),56,-2)]),
 'kembali':(x_kembali,dict(rt={},vol=V_((.6,1.,.95),.0022)),
   [(0,(0,1.6,15),(0,7.8,-6),76,-5),(.3,(1.8,3.0,14.6),(0,6,-1),64,3),(.65,(-2.4,5.4,13.6),(0,5.2,0),58,-3),(1,(0,6.6,16.6),(0,6.2,-2),62,0)]),
 'nomor':(x_binder,dict(mirror=dict(y=-6,k=.95,r0=.4,rough=.22),vol=V_((1.,.8,.5),.0018),rt=dict(gi=.6)),
   [(0,(3.4,6.5,18),(0,5.2,0),54,5),(.42,(.4,5.2,17.5),(0,5,0),54,0),(.62,(-.4,5.6,24.5),(0,6.2,0),54,-1),(1,(-1.4,6,27.5),(0,6.6,0),54,-2)]),
 'giliran':(x_giliran,dict(mirror=dict(y=0,k=.95,r0=.4,rough=.18,ripple=.25),vol=V_((1.,.7,.6),.002),rt={}),
   [(0,(-4.4,1.6,15),(-1,8.5,-5),72,-6),(.35,(-1.6,4.4,15),(-.3,6.6,0),62,-3),(.68,(2.2,4.8,15),(.3,6.4,0),62,3),(1,(0,5.0,17),(0,7.2,-2),64,0)]),
}
_SP={}
def kamera(n,u):
    if n not in _SP:
        K=X[n][2]; us=[k[0] for k in K]; V=np.array([[*k[1],*k[2],k[3],k[4]] for k in K],float); _SP[n]=PchipInterpolator(us,V,extrapolate=False)
    # ease between holds: slow in, quick through, slow out
    v=_SP[n](min(1,max(0,u))); return v[:3],v[3:6],float(v[6]),float(v[7])
def maaf2(t,u,card=True):
    s=Scene(); lantai_(s,'dn_f','#0a1626','#10233a',0,.10)
    gunung2(s,'#141c3a','#38406e',26); gunung(s,T(-52,-2,-120),7,120,30,'#101730','#2a3260',d=30); gunung(s,T(60,-2,-135),8,130,38,'#111833','#2c3464',d=30)
    cakram(s,(5,17,-188),19,'#ffe2b4',.62); cakram(s,(5,17,-189),25,'#f0a878',.20)
    def lentera():
        m=Mesh(); m.add(box(1.5,.16,1.5,.04,1),T(0,.10,0),'#3a2214')
        for a in(-1,1):
            for b in(-1,1): m.add(box(.09,1.25,.09,.02,1),T(a*.58,.75,b*.58),'#3a2214')
        m.add(box(1.34,.10,1.34,.03,1),T(0,1.40,0),'#3a2214'); return m
    q=RS(21)
    for i in range(46):# paper lanterns, barely drifting
        z=5.5-(i**1.32)*.66; w=.33*(17-z)+.4; x=q.uniform(-w,w)+.10*t*(1 if i%2 else .6)-1.2
        if abs(x)<3.3 and z>-6: x=math.copysign(3.5+q.uniform(0,.9),x)
        y=.035*math.sin(t*.8+i*1.7); k=q.uniform(.62,.95); M_=T(x,y,z)@R('y',q.uniform(-40,40)+3*math.sin(t*.35+i))@S(k)
        cc(s,'lentK',lentera,M_); cc(s,'lentP%d'%(i%3),lambda i=i: one(box(1.12,1.15,1.12,.05,1),['#ffb45a','#ffc878','#ff9a4a'][i%3]),M_@T(0,.77,0),GLOW(.92)); 
    # the stone in the middle of the water
    bongkah(s,T(0,.0,0),(3.0,.85,2.3),2,'#39435c','#6a7690'); bongkah(s,T(-1.9,-.05,.9),(1.4,.6,1.1),1,'#39435c','#6a7690'); bongkah(s,T(2.1,-.1,.5),(1.3,.55,1.2),3,'#39435c','#6a7690'); bongkah(s,T(0,.62,0),(2.4,.22,1.8),4,'#3f6a4a','#6aa05a')
    # gavel: at rest, opening along its crack, light inside
    b=sm(u,.12,.88); gv={**FL,'tex':t_wood('#9a5230','gvl',3),'rough':.3,'spec':.7}
    for sg in(-1,1):
        Mm=T(sg*(.78+.36*b),1.86-.05*b,.35)@R('z',90+sg*9*b)
        s.add(one(cyl(1.02,1.42,.18,36),'#7a3c20'),gv,Mm@T(0,-.71,0)); s.add(one(cyl(1.10,.28,.06,36),'#ffc53d'),GD,Mm@T(0,-.14,0))
    s.add(one(cyl(.27,3.6,.08,18),'#5a2a16'),VR,T(4.35+.36*b,1.80-.12*b,.35)@R('z',90+5*b))
    for sg in(-1,1):# light on the two broken faces
        s.add(one(cyl(.88,.05,.01,36),'#ffd27a'),GLOW(.35+1.0*b),T(sg*(.085+.36*b),1.86-.05*b,.35)@R('z',90+sg*9*b)@T(0,-.025,0))
    # the bent spoon slowly comes straight again
    sendok(s,T(-2.45,3.05,.7)@R('z',7)@S(.60),.62*(1-sm(u,.10,.95)),'#eef2fa')
    for i in range(12):# small flowers on the stone
        a=q.uniform(0,6.28); r=q.uniform(1.3,2.5); x,z=math.cos(a)*r,math.sin(a)*r*.72; h=q.uniform(.35,.75); x2=x+.04*math.sin(t*.9+i); tiang(s,(x,.7,z),(x2,.8+h,z),.035,'#4a8a48')
        for k in range(5): O_(s,.13,T(x2+.14*math.cos(k*1.26),.84+h,z+.14*math.sin(k*1.26)),['#ffffff','#ffe2a8','#ffc0d8'][i%3],{**FL,'emis':.35})
    m=Mesh(); q=RS(8)
    for i in range(54):# fireflies
        x=q.uniform(-7,7)+.5*math.sin(t*.5+i); z=q.uniform(-16,5); y=.8+(q.uniform(0,9)+t*q.uniform(.12,.3))%9; m.add(sph(.035+.02*math.sin(t*2+i),6),T(x,y,z),'#ffe9a0')
    s.add(m,GLOW(1.5))
    for sg in(-1,1): rumput(s,'dn%d'%sg,np.c_[RS(3+sg).uniform(sg*2.3-1.0,sg*2.3+1.0,60)+sg*.9,np.zeros(60),RS(9+sg).uniform(6.2,9.0,60)],1.7,('#1c3a34','#2f5a48','#4a7a58'),t*.55,.22)
    k=1.4
    for a in(-1,1): s.add(one(cyl(.5*k,12*k,.08,16),'#7a2430'),FL,T(-15+a*6*k,-.5,-58))
    bx(s,17*k,1.0*k,1.1*k,T(-15,12*k,-58),'#7a2430'); bx(s,19*k,.6*k,1.3*k,T(-15,13*k,-58),'#1a0a14'); bx(s,13*k,.6*k,.8*k,T(-15,10*k,-58),'#7a2430')
    l=cahaya('dn2','#0b1238','#33306a','#f0a884','#4a4274',(1.35,1.10,1.0),(.24,.26,.46),fogd=.0085,fog0=24,pts=[(0,2.0,2.4,.5+1.3*b,.32+.85*b,.10+.3*b,5),(-4.4,1.6,2.0,.75,.45,.16,5),(4.6,1.6,1.4,.75,.45,.16,5)])
    e=fx(t*.35,(.8,.68,.5),101,(.75,.62,.75),.24); e['dust']=e['dust'][::4]; w=.10+.34*b
    e['beams']=[([(-w*2.6,9.5,.35),(w*2.6,9.5,.35),(w,1.5,.35),(-w,1.5,.35)],(.16*b,.115*b,.05*b)),([(-w*1.2,7,.35),(w*1.2,7,.35),(w*.8,1.5,.35),(-w*.8,1.5,.35)],(.15*b,.11*b,.05*b))]
    return s,l,e
import berita as BR
SC.SHOTS=[(x[0],x[1],maaf2)+tuple(x[3:]) if x[0]=='maaf' else x for x in SC.SHOTS]
SC.SHOTS=[(x[0],x[1],hilang2)+tuple(x[3:]) if x[0]=='hilang' else x for x in SC.SHOTS]
_abu=None
def raw(i,t,card=True,lt=None):
    global _abu
    if SC.SHOTS[i][0].startswith('berita'):
        t0,t1=SC.STARTS[i],SC.STARTS[i+1]; return BR.gambar(SC.SHOTS[i][2],t),None,(t-t0)/(t1-t0)
    if SC.SHOTS[i][0]=='hilang' and card:
        u=(t-SC.STARTS[i])/(SC.STARTS[i+1]-SC.STARTS[i])
        if .18<u<.70:# burn the card away from the top edge down, ragged
            A_,cam,_=raw2(i,t,True); B_,_,_=raw2(i,t,False); a,b=A_.astype(np.float32),B_.astype(np.float32); m=(np.abs(a-b).max(2)>10).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7*K,7*K),np.uint8)); ys=np.where(m[:,W//2-60*K:W//2+60*K].any(1))[0]
            if len(ys)<20: return B_,cam,u
            if _abu is None: r=np.random.default_rng(3); _abu=sum(cv2.resize(r.random((k*2,k)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for k,w in((8,.22),(34,.33),(120,.45)))
            y0,y1=ys[0],ys[-1]; v=(np.arange(H)[:,None]-y0)/max(1,y1-y0)+(_abu-.5)*.42; e=(u-.18)/.50*1.75-.38; d_=v-e; al=np.clip(d_/.03,0,1)*cv2.GaussianBlur(m.astype(np.float32),(0,0),1*K); ed=np.exp(-(d_/.012)**2)*m
            ch=np.clip((d_)/.22,0,1)[...,None]; a=a*(.25+.75*ch); im=b*(1-al[...,None])+a*al[...,None]+ed[...,None]*np.array((255,190,120),np.float32)*.42; return np.clip(im,0,255).astype(np.uint8),cam,u
    return raw2(i,t,card,lt)
def raw2(i,t,card=True,lt=None):
    n,_,fn,_c,lab=SC.SHOTS[i]; t0,t1=SC.STARTS[i],SC.STARTS[i+1]; u=((t if lt is None else lt)-t0)/(t1-t0)
    if i>=[z[0] for z in SC.SHOTS].index('kamar'): t-=1.5   # motion phase from before the added pause
    if n=='waktu20':   # days race, then the clocks run down to a standstill
        w=t-t0; t=t0+(w if w<.55 else .55+.50*(1-math.exp(-(w-.55)/.50))+.03*(w-.55))
    s,l,e=fn(t,u,card); X[n][0](s,t,u); l={**l,**{k:v for k,v in X[n][1].items()}}
    if 'mirror' in l: l['mirror']={**l['mirror'],'t':t}
    if 'vol' in l: l['vol']={**l['vol'],'t':t*.35}
    if n not in('diam','hilang','maaf'): e.pop('beams',None)
    foil.NOW[0]=t; eye,tgt,fov,roll=kamera(n,u); eye=eye+np.array((.10*math.sin(t*1.1),.07*math.sin(t*1.7),0))
    e['aper']=e.get('aper',3.4)
    im,dep=gambar(s,(eye,tgt,fov,roll),l,t,foc=foc_(n,eye,tgt),W=W,H=H,ss=SSA,**e)
    return SC.rona2(im,n,u),(eye,tgt,fov,roll),u
FP={'hilang':(0,4,1),'waktu1':(0,4.5,-3),'waktu5':(0,4.5,-3),'waktu20':(0,4.5,-3),'gugat':(0,0,0),'pintu':(0,0,0),'pabrik':(0,2.4,-4),'maaf':(0,2,1.5),'binder':(0,5,0),'nomor':(0,5,0),'kamar':(0,0,-1)}
def foc_(n,eye,tgt):
    p=np.array(FP.get(n,(0,5,.5)),float); f=norm(np.subtract(tgt,eye)); return float(max(3,(p-eye)@f))
SC.raw=raw
SC.HC_=kamera

def _bungkus(fn,ex):
    def g(t,card=True):
        s,l,e=fn(t,card); l={**l,**ex(t)}; return s,l,e
    return g
AN.teater=_bungkus(AN.teater,lambda t:dict(rt=dict(gi=.8,ao=.35),mirror=dict(y=0,k=.9,r0=.34,rough=.22,t=t)))
AN.lembah=_bungkus(AN.lembah,lambda t:dict(rt=dict(gi=.8,ao=.35),vol=dict(k=.0016,n=24,maxd=60,col=(.5,1.,.9),t=t*.35)))
