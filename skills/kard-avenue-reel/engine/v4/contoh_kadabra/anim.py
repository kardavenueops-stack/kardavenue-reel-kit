import sys,math,os,numpy as np,cv2
import foil,kd
from kd import *
W=int(os.environ.get('KARD_W',540)); H=W*16//9; K=W//540; SSA=int(os.environ.get('KARD_SS',2)); FPS=30; DUR=12.9
EU=lambda t,a,b:sm(t,a,b)
def back(u,k=1.7): u=min(1,max(0,u))-1; return 1+u*u*((k+1)*u+k)
def bengkok(s,k=0.,z0=-4.,rip=None):
    out=[]
    for m,mt,M in s.it:
        P,N,U,C,I=m.f(); P=P@M[:,:3].T+M[:,3]; N=N@M[:,:3].T; N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9)
        if rip:
            r=np.hypot(P[:,0],P[:,2]-rip[1]); q=rip[0]; low=P[:,1]<1.6
            P=P.copy(); P[low,1]+=(.9*np.exp(-((r-q*16)/1.8)**2)*math.exp(-q*2.4))[low]
        if k>1e-4:
            d=np.maximum(0,z0-P[:,2]); a=k*d; R_=1/k-P[:,1]; b=d>0; P=P.copy(); N=N.copy()
            P[b,2]=z0-R_[b]*np.sin(a[b]); P[b,1]=1/k-R_[b]*np.cos(a[b])
            ny,nz=N[b,1].copy(),N[b,2].copy(); c,sn=np.cos(a[b]),np.sin(a[b]); N[b,1]=ny*c+nz*sn; N[b,2]=nz*c-ny*sn
        out.append((Raw(P,N,U,C,I),mt,f32(np.eye(4)[:3])))
    s.it=out
def lantai2(s,n,c1,c2,seed):
    P,N,U,I=plane(64,84,96,120,uv=8.); s.add(one((P,N,U,I)),{**FL,'tex':tnoise(n,c1,c2,60,(20,70),seed)},T(0,0,-24))
def huruf(s,word,size,cx,y,z,t,t0,col,out=9e9,arc=.0,maxw=7.4,stag=.05):
    f=font(220); full=text3d(word,size,.45,f); wf=np.ptp(full[0][:,0]); k=min(1,maxw/wf); unit=wf/f.getlength(word)
    for i,ch in enumerate(word):
        if ch==' ': continue
        x=(f.getlength(word[:i])+f.getlength(ch)/2-f.getlength(word)/2)*unit*k
        u=(t-t0-i*stag)/.55
        if u<=0: continue
        v=EU(t,out+i*.03,out+i*.03+.45)
        if v>=1: continue
        e=back(u,1.4); q=x/(maxw/2)
        M=T(cx+x+v*(x*1.6),y-(1-e)*5+arc*q*q+.12*math.sin(t*2.1+i*.8)+v*v*8,z+(1-e)*3+v*4)@R('z',(1-e)*(70 if i%2 else -70)-arc*q*28+v*120*(1 if i%2 else -1))@R('x',(1-e)*90)@S(k)
        s.add(one(text3d(ch,size,.45,f),col),{**FL,'emis':.45},M)
def cincin(s,c,r,col,th=.09,rx=90,e=1.2):
    if r>.05: s.add(one(torus(r,th,70,6),col),{**FL,'emis':e,'nosh':1},T(*c)@R('x',rx))
def serpih(s,t,n,seed,cols,c=(0,4.5,0),rad=5.5,sp=1.0):
    q=RS(seed); m=Mesh()
    for i in range(n):
        a=q.uniform(0,6.28)+t*sp*q.uniform(.3,1); r=rad*q.uniform(.6,1.5); y=c[1]+q.uniform(-4.5,5.5)+.4*math.sin(t*2+i)
        m.add(box(.16,.16,.16,.03,1),T(c[0]+math.cos(a)*r,y,c[2]+math.sin(a)*r*.6-2)@R('x',i*37+t*90)@R('y',i*53+t*60),cols[i%len(cols)])
    s.add(m,{**FL,'emis':.3,'nosh':1})
def damask(n,c1,c2):
    def f(d,im):
        a,b=im.size
        for x in range(0,a,128):
            d.rectangle((x,0,x+44,b),fill=(*shade(c1,.78),255)); d.rectangle((x+44,0,x+62,b),fill=(*shade(c1,1.16),255))
        for j,y in enumerate(range(0,b+128,128)):
            for x in range(0,a+128,128):
                X=x+(64 if j%2 else 0)+24; d.polygon([(X,y-30),(X+18,y),(X,y+30),(X-18,y)],outline=(*rgb(c2),255),width=5); d.ellipse((X-6,y-6,X+6,y+6),fill=(*rgb(c2),255))
        for y in (b-90,b-55): d.rectangle((0,y,a,y+16),fill=(*rgb(c2),255))
    return TX('dm_'+n,512,1024,c1,f)
def tekstur(s,bump=.55,bs=5.,stip=.0):
    for i,(m,mt,M) in enumerate(s.it):
        if mt[7]<.25 and mt[10]==0 and mt[3]!=777:
            q=mt.copy(); q[10]=bump if mt[3]<0 else bump*.5; q[11]=bs; q[8]=stip; q[9]=9.; s.it[i]=(m,q,M)
# ---- worlds painted after the card art
def bingkai(s,M,w,h,th,col):
    for x,y,a_,c_ in((0,h/2,w+th,th),(0,-h/2,w+th,th),(-w/2,0,th,h),(w/2,0,th,h)): bx(s,a_,c_,th,M@T(x,y,0),col)
def bintang(s,M,r,col,e=.5):
    for i in range(5): s.add(one(lathe([(0,0),(r*.36,0),(0,r)],4),col),{**FL,'emis':e},M@R('z',i*72)@S(1,1,.4))
    s.add(one(sph(r*.34,12),col),{**FL,'emis':e},M@S(1,1,.5))
def bokeh(im,dep,cam,items):
    """soft light discs placed in 3D: only visible where nothing nearer is drawn"""
    eye,tgt,fov,roll=cam; B_=basis(eye,tgt,(0,1,0),roll); f=H*.5/math.tan(math.radians(fov/2))
    out=im.astype(np.float32); d=dep if dep.shape==(H,W) else cv2.resize(dep,(W,H),interpolation=cv2.INTER_NEAREST)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for p,r,col,al,soft in items:
        v=B_@(np.asarray(p,float)-eye)
        if v[2]<1: continue
        x,y,R_=W/2+f*v[0]/v[2],H/2-f*v[1]/v[2],f*r/v[2]
        x0,x1,y0,y1=int(max(0,x-R_*1.6)),int(min(W,x+R_*1.6)),int(max(0,y-R_*1.6)),int(min(H,y+R_*1.6))
        if x1<=x0 or y1<=y0: continue
        q=np.hypot(xx[y0:y1,x0:x1]-x,yy[y0:y1,x0:x1]-y)/R_
        m=(np.clip((1+soft-q)/(2*soft),0,1)*al*np.clip((d[y0:y1,x0:x1]-v[2])/2,0,1))[...,None]
        o=out[y0:y1,x0:x1]; out[y0:y1,x0:x1]=o+(np.array(col,np.float32)-o*.45)*m
    return np.clip(out,0,255).astype(np.uint8)
HIT=7.70
PR=lambda t: sm(t,4.0,4.45)*(1-sm(t,5.05,5.35))
SU=lambda t: sm(t,5.15,5.75)
def cakram(s,p,r,col,e=1.0):
    s.add(one(cyl(r,.2,.05,64),col),{**FL,'emis':e,'nosh':1},T(*p)@R('x',90))
def jauh_a(s,t):
    """far world of the Base art: it runs to the horizon"""
    p,u=PR(t),SU(t); q=RS(44)
    P,N,U,I=plane(500,420,60,60,uv=40.); s.add(one((P,N,U,I)),{**FL,'tex':tnoise('base_far','#140710','#2a0d26',60,(20,70),6),'rough':.35,'spec':.5},T(0,-.12,-200))
    for i in range(1,14):# road of light to the horizon
        z=-34-i*i*1.1
        for sg in(-1,1): bx(s,.5,.1,i*2.2,T(sg*(3.6+i*.12),.0,z),'#f2b622' if u<.5 else '#8a1420')
    for j,z in enumerate((-75,-125)):# the frame tunnel keeps growing
        k=2.2+j*1.4; tilt=u*(6+j*3)*(-1)**j
        M=T(.8*math.sin(t*.5+j),5.4*k*.8,z)@R('z',(2+j)*math.sin(t*.4+j*1.7)+tilt)
        bingkai(s,M,11.4*k,13*k,.6*k,'#f2b622' if u<.5 else '#7a4a2a')
    for sg in(-1,1):# colossal spoons standing like monuments
        for j,(x,z,k) in enumerate(((13,-44,3.6),(24,-78,6.0),(40,-125,9.0))):
            sendok(s,T(sg*x,4.2*k-1,z)@R('y',-sg*22)@R('z',-sg*(4+3*math.sin(t*.6+j)))@S(k),sg*(.12+.1*math.sin(t*.9+j)+.55*u),'#d8b060' if u<.5 else '#6a6478')
        for j,(x,z,h) in enumerate(((11,-30,9),(17,-50,17),(29,-66,26),(20,-100,34),(48,-110,40),(34,-150,52),(66,-160,60))):# spires rise when proud
            hh=h*(.75+.45*sm(t,4.0+j*.05,4.6+j*.05)*(1-u))
            for k in range(3):
                kristal(s,T(sg*(x+k*h*.14),-.5,z-k*3)@R('z',-sg*(3+k*9+u*(5+j*2)))@S(h*.15,1,h*.15),hh*(1-k*.24),['#ffc21e','#b85cff','#6a2a9a'][(j+k)%3],j*3+k)
    for i in range(22):# drifting islands far out
        x=(-1)**i*q.uniform(9,60); y=q.uniform(5,48); z=q.uniform(-160,-45); k=q.uniform(1.2,4.5)
        yy=y+1.2*math.sin(t*.5+i)-u*3
        bongkah(s,T(x,yy,z)@R('y',i*30+t*5),(k,k*.6,k),i%5+1,'#2a1240','#5a2a78'); kristal(s,T(x,yy+k*.4,z),k*1.3,['#ffc21e','#e8303c'][i%2],i)
    # the sun on the horizon: gold when proud, blood red when it turns ugly
    col='#e8243a' if u>.5 else '#ffcf3d' if p>.3 else '#c01830'
    cy=20+p*9-u*7
    cakram(s,(0,cy,-190),17+p*9-u*5,col,.75+p*.5)
    for i,(rr,c2) in enumerate(((24,'#b85cff'),(33,'#f2b622'),(45,'#6a2a9a'))):
        s.add(one(torus(rr*(1+p*.12),.35,90,6),c2 if u<.5 else '#3a1420'),{**FL,'emis':.8,'nosh':1},T(0,cy,-188)@R('z',t*(4+i*3))@R('y',20*math.sin(t*.4+i))@R('x',90))
    if p>.02:
        for i in range(16):
            a=i*22.5+t*9; L=95*p
            s.add(one(lathe([(0,0),(3.6*p,L),(0,L)],4),'#ffb824'),{**FL,'emis':.55,'nosh':1},T(0,cy,-191)@R('z',a))
    for sg in(-1,1): gunung(s,T(sg*112,-2,-165),3+sg,170,62,'#3a1450','#a04890',d=40)
    gunung(s,T(0,-3,-225),9,460,46,'#2a0e3c','#6a2a78',d=50)
    for i in range(7):# psychic ripples travelling across the whole land
        rr=8+((t*9+i*17)%120)
        s.add(one(torus(rr,.16+rr*.002,110,5),('#c77bff' if i%2 else '#ffb824') if u<.5 else '#c02830'),{**FL,'emis':.7,'nosh':1},T(0,.05,-55))
    for i in range(10):# giant spoons adrift high in the sky
        x=(-1)**i*q.uniform(8,48); y=q.uniform(18,52); z=q.uniform(-150,-55)
        sendok(s,T(x,y+2*math.sin(t*.6+i),z)@R('z',i*47+t*(6+i%3*3))@R('y',i*31+t*9)@S(q.uniform(1.0,2.6)),.3*math.sin(t+i)+u*.4,'#c8a870' if u<.5 else '#5a5668')
def suasana(s,t):
    p,u=PR(t),SU(t)
    if p>.02:# proud: golden pillars erupt, fireworks, gold confetti
        for sg in(-1,1):
            for j,z in enumerate((-1,-7,-14,-23,-34)):
                h=(7+j*1.2)*back((t-4.02-j*.07)/.45)*(1-u)
                if h>.1:
                    s.add(one(cyl(.5,h,.08,20),'#ffc53d'),{'metal':.6,'rough':.3,'spec':1.},T(sg*(6.4+j*.3),0,z))
                    s.add(one(sph(.75,18),'#fff3b0'),{**FL,'emis':1.1,'nosh':1},T(sg*(6.4+j*.3),h+.5,z))
        for i,(t0,c) in enumerate(((4.3,(-5,11,-9)),(4.45,(5.5,13,-16)),(4.62,(-7,16,-30)),(4.7,(8,9.5,-12)),(4.85,(2,17,-40)))):
            m=ledak(t,t0,60,20+i,c,('#ffd34a','#fff3d6','#ff6a5a'),9,5,.2,1.0,1.1)
            if m: s.add(m,{**FL,'emis':1.0,'nosh':1})
        q=RS(61); m=Mesh()
        for i in range(150):
            x=q.uniform(-7,7); z=q.uniform(-12,3); y=13-((t-4.0)*q.uniform(2.5,5)+q.uniform(0,9))%13
            m.add(box(.16,.26,.03,.01,1),T(x,y,z)@R('x',t*300+i*40)@R('z',i*55),['#ffd34a','#fff0b0','#f2a81e'][i%3])
        s.add(m,{**FL,'emis':.55,'nosh':1})
    if u>.02:# ugly: storm, rain, lightning, the ground splits
        q=RS(71)
        for i in range(16):
            x=q.uniform(-30,30); z=q.uniform(-55,-10); y=q.uniform(13,21)+(1-u)*16
            awan3(s,T(x+(t-5)*1.4*(-1)**i,y,z),q.uniform(2.2,4.2),i,'#2a1a2e','#4a3448',.05)
        m=Mesh()
        for i in range(int(230*u)):
            x=q.uniform(-11,11); z=q.uniform(-26,5); y=16-((t*q.uniform(17,24)+q.uniform(0,16))%16)
            m.add(box(.025,.8,.025,.008,1),T(x,y,z)@R('z',12),'#8a90b8')
        s.add(m,{**FL,'emis':.5,'nosh':1})
        for i in range(11):
            a=q.uniform(-math.pi,0); L=q.uniform(6,30)*u; n=9
            rr=np.linspace(.6,L+.6,n); aa=a+np.r_[0,q.normal(0,.13,n-1)]
            path=np.c_[np.cos(aa)*rr,np.full(n,.1),2.6+np.sin(aa)*rr]
            s.add(one(tube(path,np.linspace(.13,.03,n),5),'#ff3a30'),{**FL,'emis':1.2,'nosh':1})
        k=int(t*14)
        for i,t0 in enumerate((5.45,6.0,6.75,7.3,HIT)):
            if t0<=t<t0+.2:
                x=(-1)**i*(14+i*5); z=-90
                kilat(s,(x*1.3,70,z),(x*.7,2,z),k+i,.45,'#ffffff'); kilat(s,(x,40,z),(x*1.6,14,z),k+i+9,.22,'#c8b8ff')
def add_gavel(s,t):
    if t>5.45:# the gavel: rises, hangs, strikes face down on its block
        e=back((t-5.45)/.5)
        lift=sm(t,6.2,7.4); fall=min(1,max(0,(t-(HIT-.16))/.16))**2.4
        ang=(30+lift*40)*(1-fall)+(6*abs(math.sin((t-HIT)*17))*math.exp(-(t-HIT)*7) if t>=HIT else 0)
        L=3.9; rise=(1-min(1,e))*-6
        s.add(one(cyl(1.85,.9,.14,40),'#3a1c14'),{**FL,'tex':t_wood('#5a2c1c','blk2',3),'rough':.35,'spec':.6},T(0,rise,2.6))
        s.add(one(torus(1.6,.09,48,8),'#ffc53d'),FL,T(0,.92+rise,2.6))
        M=T(L,2.4+rise,2.6)@R('z',-ang)
        H=M@T(-L,0,0)
        s.add(one(cyl(1.15,3.0,.22,32),'#7a3c20'),{**FL,'tex':t_wood('#9a5230','gvl',3),'rough':.3,'spec':.7},H@T(0,-1.5,0))
        for y_ in(-.95,.95): s.add(one(cyl(1.23,.3,.06,32),'#ffc53d'),{'metal':.7,'rough':.3,'spec':1.},H@T(0,y_-.15,0))
        s.add(one(cyl(.3,5.1,.08,16),'#5a2a16'),FL,H@T(5.1,0,0)@R('z',90))
        s.add(one(sph(.48,16),'#ffc53d'),FL,H@T(5.3,0,0))
def add_spoons(s,t):
    bn=.34*sm(t,1.38,1.9)+.3*pegas(t,HIT,1,10,3)
    for sg,ph in((-1,0),(1,2.1)):
        v=sm(t,3.5,4.4)
        sendok(s,T(sg*(3.8+v*.5),2.9+.45*math.sin(t*1.7+ph)+v*7,1.6)@R('z',-sg*(16+8*math.sin(t*1.1+ph)+v*90))@R('y',t*28*sg)@S(.64),-sg*bn)
def teater(t,card=True):
    """Base Set art: black-violet void, big red light discs, purple aura, gold"""
    s=Scene(); p,u=PR(t),SU(t)
    P,N,U,I=plane(64,44,96,70,uv=9.); s.add(one((P,N,U,I)),{**FL,'tex':tnoise('base_fl2','#12060f','#240b22',60,(20,70),4),'rough':.3,'spec':.6},T(0,0,-4))
    def pita(x,w,y,col):
        P,N,U,I=plane(w,48,2,80); s.add(one((P,N,U,I),col),{**FL,'emis':.15},T(x,y,-18))
    gold='#f2b622' if u<.5 else '#7a2430'
    pita(-3.6,.35,.08,gold); pita(3.6,.35,.08,gold); pita(-4.3,.1,.08,'#b05cff'); pita(4.3,.1,.08,'#b05cff')
    q=RS(31)
    for sg in(-1,1):
        for j,z in enumerate((6,1,-4)):
            for k in range(3):
                kristal(s,T(sg*(6.0+k*.6+j*1.1),.1,z-k*.7)@R('z',-sg*(8+k*14+u*9)),(2.8-k*.6)*q.uniform(.7,1.15),['#ffc21e','#ffe066','#b85cff'][(j+k)%3] if u<.5 else ['#4a3a5a','#5a2030','#2a1a3a'][(j+k)%3],j+k)
    for i in range(14):
        x=q.uniform(-13,13); y=q.uniform(3,20); z=q.uniform(-50,-8)
        bintang(s,T(x,y+.3*math.sin(t*1.4+i)-u*u*9,z)@R('z',t*30+i*25),q.uniform(.3,.7),['#e8303c','#ffd23a'][i%2],.7)
    tekstur(s,.6,4.)
    kv=.052*sm(t,3.45,4.5)*(1-p)+.026*sm(t,5.2,7.5)
    rip=(t-HIT,2.6) if HIT<t<9.2 else (t-1.38,.2) if 1.38<t<2.9 else None
    lantai_=s.it.pop(0)
    bengkok(s,kv*.55,-9,rip)
    g_=Scene(); g_.it=[lantai_]; bengkok(g_,0.,-5,rip); s.it+=g_.it
    jauh_a(s,t); suasana(s,t)
    add_spoons(s,t)
    for t0,col in((.78,'#ff4a55'),(1.38,'#c77bff')):# name, then move: two psychic pulses
        if t0<t<t0+1.0:
            w=t-t0
            for i in range(3): cincin(s,(0,5.4,-6),(w-i*.1)*24,col,.22*max(0,1-w),90)
    if 3.95<t<6.4:# the trophy: shines, then tarnishes and topples
        e=back((t-4.0)/.55); fall=sm(t,5.3,5.95)
        M=T(-2.35-fall*1.2,.1+e*(1.7)+.18*math.sin(t*2.3)*(1-fall)-fall*1.8,1.0)@R('y',t*55*(1-fall))@R('z',fall*100)@S(.8*max(.01,e))
        s.add(one(lathe([(0,0),(1.5,0),(1.5,.4),(.4,.8),(.35,2.2),(1.6,3.2),(2.0,4.8),(1.75,4.8),(0,3.3)],36),'#ffc53d' if fall<.4 else '#6a5a50'),{'metal':.8,'rough':.22+fall*.5,'spec':1.-fall*.7},M)
    add_gavel(s,t)
    if t>HIT:
        w=t-HIT
        for i in range(4): cincin(s,(0,.95+i*.05,2.6),(w-i*.09)*19,['#ffffff','#ff5a48','#c77bff','#ff5a48'][i],.16*max(0,1-w),0)
        m=ledak(t,HIT,90,7,(0,.95,2.6),('#ffd34a','#ffffff','#ff5a48','#6a3a2a'),9,13,.19,1.1)
        if m: s.add(m,{**FL,'emis':.6,'nosh':1})
    serpih(s,t,40,3,('#ffd34a','#b85cff','#ff4a55') if u<.5 else ('#6a5a7a','#8a2a30','#3a3050'))
    if card and 2.25<=t<6.55:
        v=sm(t,3.5,4.3); away=sm(t,6.2,7.0)
        kartu(s,'kbase',6.1-v*.7,T(0,4.35+v*.3+.12*math.sin(t*1.6)+away*2.5,.2-v*.9-away*2)@R('y',-9+14*math.sin(t*.9))@R('z',2*math.sin(t*1.3)))
    if 2.25<=t<3.3:
        for i in range(3): cincin(s,(0,4.4,.2),(t-2.25-i*.12)*9,'#c77bff',.1*max(0,1-(t-2.25)),90)
    mix=lambda a,b,w: tuple(np.array(a,float)*(1-w)+np.array(b,float)*w)
    l=pal(sky('kdA4' if u<.5 else 'kdA4s','#030104' if u<.5 else '#05060a','#120418' if u<.5 else '#161a24','#4a0e30' if u<.5 else '#3a1418',(.5,.3),'#b85cff','#2a0c34','#12061a',disc=0.,k=0 if u<.5 else 14),
          '#2a0a30' if u<.5 else '#141420',kc=mix(mix((2.25,1.7,.9),(2.9,2.1,.8),p),(1.0,1.05,1.3),u),sky=mix(mix((.22,.12,.30),(.45,.30,.18),p),(.12,.14,.22),u),fogd=.0085,fog0=26,ao=.85,soft=6,hatch=.35,
          pts=[(0,7,-3,1.3*(1-u),.5*(1-u),2.2*(1-u),10),(0,1.4,4,1.4*(1-u)+1.6*u,.7*(1-u)+.1*u,.3*(1-u)+.1*u,6),(-5,6,2,1.6,.3,.3,8)])
    e=dict(dust=np.r_[debu(200,3,((-7,0,-10),(7,14,8)),t,(1.0,.72,.25) if u<.5 else (.4,.45,.6),.03),debu(260,8,((-60,4,-150),(60,60,-50)),t,(.9,.7,.8),.14),kabut(10,4,((-30,.0,-90),(30,3,-20)),t,(.06,.012,.07) if u<.5 else (.05,.05,.07),5.5)],aper=3.4,rim=((.75,.3,.95),1,-.5,24),bloom=.24+.14*p)
    return s,l,e
def rona(im,t):
    """colour of the moment: warm gold when proud, drained and dirty when it turns to suing"""
    p,u=PR(t),SU(t)*(.35+.65*sm(t,5.7,6.3))
    a=im.astype(np.float32)
    if p>.01: a=a*(1-p)+np.clip(a*np.array((1.14,1.05,.82),np.float32)+np.array((14,8,0),np.float32),0,255)*p
    if u>.01:
        g=(a@np.array((.3,.59,.11),np.float32))[...,None]
        b=np.clip((g+(a-g)*.55-128)*1.14+120,0,255)*np.array((.95,.97,.98),np.float32)
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=np.clip(1.15-.55*(((xx/W-.5)*1.7)**2+((yy/H-.5)*1.45)**2),.45,1)[...,None]
        a=a*(1-u)+b*v*u
    return np.clip(a,0,255).astype(np.uint8)
def bokeh_a(t):
    q=RS(9); p,u=PR(t),SU(t); g=sm(t,2.1,2.5)*(1-sm(t,6.0,6.5))
    ac=np.array((150,40,235))*(1-p)+np.array((255,190,40))*p
    it=[((0,4.4,-2.5),3.4+p,tuple(ac*(1-u)+np.array((130,10,20))*u),.65*g,.5)]
    for i in range(16):
        x=(-1)**i*q.uniform(3.5,13); y=q.uniform(-1,17); z=q.uniform(-34,-12)
        it.append(((x+.5*math.sin(t*.5+i),y+.4*math.sin(t*.7+i*2),z),q.uniform(.8,1.9),[(225,18,34),(255,40,44),(150,8,30)][i%3],(.55+.15*math.sin(t*2+i))*(1-u*.8),.1))
    return it
def tv(s,M,i,t):
    body=['#2f6b5e','#245250','#3b6d4a'][i%3]
    s.add(one(box(3.0,2.5,1.6,.3),body),{**FL,'rough':.6},M)
    s.add(one(box(2.0,1.7,.2,.35),'#0c2a2c'),{**FL,'rough':.15,'spec':1.},M@T(-.3,0,.8))
    s.add(one(box(1.75,1.45,.12,.32),'#3fc9a8' if i%4 else '#2a8a90'),{**FL,'tex':TX('crt',128,128,'#3fc9a8',lambda d,im:[d.line((0,y,128,y),fill=(20,90,80,255),width=4) for y in range(0,128,11)]),'emis':.1+.28*max(0,math.sin(t*9+i*4))},M@T(-.3,0,.9))
    for y in(.6,.1): s.add(one(cyl(.2,.25,.05,12),'#9ab8a0'),FL,M@T(1.1,y,.82)@R('x',90))
    for y in(-.4,-.6,-.8): bx(s,.5,.08,.1,M@T(1.1,y,.82),'#10302c')
    pt=lambda x,y: tuple(M[:3,:3]@np.array((x,y,0.))+M[:3,3])
    for sg in(-1,1): tiang(s,pt(0,1.2),pt(sg*1.1,2.5),.05,'#8aa89a')
def jauh_b(s,t):
    q=RS(55); er=sm(t,11.62,12.1)
    P,N,U,I=plane(500,420,60,60,uv=40.); s.add(one((P,N,U,I)),{**FL,'tex':tnoise('jk_far','#08282c','#10464a',60,(20,70),9),'rough':.3,'spec':.6},T(0,-1.8,-200))
    for j,(z,rr) in enumerate(((-50,13),(-66,17),(-86,23),(-110,30),(-140,40),(-175,52))):# the tunnel widens into a cathedral
        s.add(one(torus(rr,.9+j*.3,90,10),['#1f5a58','#2a6e5c','#184a50'][j%3]),{**FL,'rough':.45,'spec':.5},T(0,6+j*2.2,z)@R('z',t*(3-j*.7))@R('x',90))
        for k in range(14):
            a=k*math.tau/14+j*.3+t*.05*(-1)**j
            s.add(one(sph(.5+j*.2,8),'#9ff0d0'),{**FL,'emis':.4+er*.9,'nosh':1},T(math.cos(a)*rr,6+j*2.2+math.sin(a)*rr,z+1))
    for i in range(30):# towers of old sets, stacked sky high
        sg=(-1)**i; x=sg*q.uniform(12,55); z=q.uniform(-150,-40); k=q.uniform(2.2,4.6); y=0
        for n in range(q.randint(2,6)):
            tv(s,T(x+q.uniform(-1,1)*k*.4,y+k*1.1-1.8,z)@R('y',-sg*q.uniform(5,35))@R('z',q.uniform(-13,13))@S(k),i+n,t); y+=k*2.2
    for i in range(20):
        x=q.uniform(-50,50); y=q.uniform(14,60); z=q.uniform(-160,-50)
        tv(s,T(x,y+1.5*math.sin(t*.6+i),z)@R('y',t*8+i*40)@R('z',i*33+t*5)@S(q.uniform(1.2,3)),i,t)
    for sg in(-1,1):
        gunung(s,T(sg*95,-3,-170),5+sg,150,38,'#0a2c30','#1f6a62',d=34)
        for x,z,k in((30,-95,7.0),(52,-150,11.0)):
            sendok(s,T(sg*x,4.2*k-3,z)@R('y',-sg*24)@R('z',-sg*7)@S(k),sg*(.1+.08*math.sin(t*.8)+.5*er),'#9fd8d0')
    cakram(s,(0,16,-205),22+er*10,'#2fa890',.55+er*.4)
    for i,rr in enumerate((30,42,58)):
        s.add(one(torus(rr*(1+er*.2),.45,90,6),'#bff0ff'),{**FL,'emis':.7,'nosh':1},T(0,16,-200)@R('z',t*(5+i*3))@R('y',22*math.sin(t*.4+i))@R('x',90))
def kilat(s,a,b,seed,r=.035,col='#e6fbff'):
    q=np.random.default_rng(seed); u=np.linspace(0,1,9)[:,None]; p=np.array(a,float)*(1-u)+np.array(b,float)*u
    p[1:-1]+=q.normal(0,.28,(7,3))*np.array((1,1,.3))
    s.add(one(tube(p,r,5),col),{**FL,'emis':1.3,'nosh':1})
BOWL=np.array((-3.55,7.3,-1.2))
def lembah(t,card=True):
    """151 art: teal tunnel of junk, old TVs, pipes, lattice, a glowing spoon"""
    s=Scene()
    P,N,U,I=plane(70,80,100,120,uv=9.); s.add(one((P,N,U,I)),{**FL,'tex':tnoise('jk_fl','#0f4a4a','#1d7268',60,(20,70),8),'rough':.3,'spec':.7},T(0,-1.6,-22))
    for i,r in enumerate((3.4,4.6,6.0,7.6,9.4)):# curved lip of the floor
        s.add(one(torus(r,.16+.03*i,80,8),['#3fa592','#1d6a62'][i%2]),{**FL,'rough':.4,'spec':.6},T(0,-1.45+.14*i,-.5)@S(1,1,.75))
    for j,(z,rr) in enumerate(((-24,13.5),)):# pipe ribs
        s.add(one(torus(rr,.55,90,12),['#1f5a58','#2a6e5c','#184a50'][j%3]),{**FL,'rough':.45,'spec':.5},T(0,4.6,z)@R('x',90))
        s.add(one(torus(rr-.75,.16,90,8),'#56a890'),FL,T(0,4.6,z+.3)@R('x',90))
        for k in range(20):
            a=k*math.tau/20+j*.3; s.add(one(sph(.2,8),'#9fd8c0'),FL,T(math.cos(a)*rr,4.6+math.sin(a)*rr,z+.55))
    q=RS(12)
    for i,(x,y,z,k,rz) in enumerate(((7.2,11,-8,1.15,-14),(8.0,4.6,-11,1.35,10),(5.0,.2,-4,1.0,-6),(-6.4,2.0,-8,1.3,16),(-5.2,-.4,-3.5,.9,-9),(-7.6,13,-13,1.2,22),(-8.5,6.4,-19,1.4,-7),(8.4,9,-24,1.7,19),(-9,0,-25,1.8,-15))):
        tv(s,T(x,y+.18*math.sin(t*1.1+i),z)@R('y',-x*4)@R('z',rz+3*math.sin(t*.8+i))@S(k),i,t)
    for sg in(-1,1):# lattice towers and vent dishes
        for z in(-13,):
            for x0 in(7.2,9.4):
                tiang(s,(sg*x0,-2,z),(sg*x0,16,z),.16,'#2f7a68')
            for k in range(8):
                y=-1+k*2.1; tiang(s,(sg*7.2,y,z),(sg*9.4,y+2.1,z),.09,'#4a9a80'); tiang(s,(sg*9.4,y,z),(sg*7.2,y+2.1,z),.09,'#4a9a80')
        for j,(x,y,z) in enumerate(((6.6,12.6,-8),(7.4,1.6,-15),(5.8,6.8,-27))):
            M=T(sg*x,y+(sg>0)*1.3,z)@R('y',-sg*25)@R('x',90)
            for k,r in enumerate((1.5,1.05,.6)): s.add(one(torus(r,.14,50,8),['#2a6258','#4f9c84','#1c4a46'][k]),FL,M)
            s.add(one(cyl(.45,.5,.1,20),'#8fc8ac'),FL,M)
    for i in range(9):# sagging cables
        x0=q.uniform(-9,0); x1=x0+q.uniform(5,11); z=q.uniform(-24,-6); y=q.uniform(10,15); u=np.linspace(0,1,24)
        p=np.c_[x0+(x1-x0)*u,y-q.uniform(2,4.5)*np.sin(np.pi*u)+.15*math.sin(t*1.5+i),z+0*u]
        s.add(one(tube(p,q.uniform(.07,.14),8),['#0e3436','#35786a','#123f45'][i%3]),FL)
    for i in range(34):# loose scrap and rocks drifting
        a=q.uniform(0,6.28); rr=q.uniform(3.6,7.5); x,z=math.cos(a)*rr,math.sin(a)*rr*.6-3; y=q.uniform(-1.2,.6)+.25*math.sin(t*1.3+i)
        bongkah(s,T(x,y,z)@R('y',i*40+t*20)@R('x',i*20),q.uniform(.16,.5),i%5,'#17504e','#3a8a76','#8fd8b8')
    for sg in(-1,1):# near framing: pipes crossing the lens edge
        p=np.array([(sg*6.6,-3,6),(sg*5.3,-.6,6.5),(sg*5.6,1.8,6),(sg*7,3.4,5)])
        s.add(one(tube(p,.42,12),'#1c5c54'),{**FL,'rough':.4,'spec':.6})
        for k in(1,2): s.add(one(torus(.5,.1,24,8),'#6fc0a0'),FL,T(*p[k])@R('z',sg*(20 if k==1 else -14)))
    tekstur(s,.75,3.6)
    kv=.085*(1-back((t-8.6)/1.9,1.1))
    lantai_=s.it.pop(0); bengkok(s,max(0,kv),-6); s.it.insert(0,lantai_)
    jauh_b(s,t)
    B0=BOWL+np.array((0,.14*math.sin(t*1.7),0))
    g=back((t-9.3)/.7)
    if g>0:
        sc=.82*max(.01,g)
        sendok(s,T(*(B0-np.array((0,3.0*sc,0))))@R('y',14*math.sin(t*1.2))@S(sc),0,'#cfe6f0')
    for i in range(4):
        u=(t*.75+i/4)%1
        if t>9.6: cincin(s,tuple(B0+np.array((0,0,-.5))),1.1+u*2.6,'#bff0ff',.05*(1-u),90,1.0)
    if t>9.6:
        k=int(t*12)
        for i in range(6):
            a=i*math.tau/6+k*1.9; kilat(s,B0+np.array((math.cos(a)*.9,math.sin(a)*1.15,0)),B0+np.array((math.cos(a)*(2.2+(k+i)%3*.5),math.sin(a)*(2.4+(k+i)%2*.6),-.6)),k*13+i,.028)
    if t>11.55:# "Kadabra": his star lights up and the whole cathedral answers
        w=t-11.62; e_=back(w/.45)
        if e_>0: bintang(s,T(0,10.0,-1.2)@R('z',w*26)@S(max(.01,e_)),1.15,'#ff4a5a',1.0)
        for i in range(5):
            a_=(w-i*.13)
            if a_>0: cincin(s,(0,9.6,-9),a_*34,['#ffffff','#bff0ff','#ffd34a'][i%3],.26*max(0,1-a_),90)
    serpih(s,t,55,5,('#7fe0b0','#bff0ff','#3f9a70'),sp=.8)
    if card and t>=10.25:
        kartu(s,'k151',6.6,T(0,4.8+.15*math.sin(t*1.5),.4)@R('y',13*math.sin(t*.8+1))@R('z',-2))
    if 10.25<=t<11.3:
        for i in range(3): cincin(s,(0,4.9,.4),(t-10.25-i*.12)*10,'#ffffff',.11*max(0,1-(t-10.25)),90)
    l=pal(sky('kdB2','#061c22','#0f4a4c','#2a8a78',(.3,.34),'#bff0ff','#1a6a62','#0a3034',disc=0.,k=5),'#0a383e',kc=(2.0,1.55,.95),sky=(.17,.38,.38),fogd=.0095,fog0=24,ao=.9,soft=6,hatch=.35,pts=[(float(B0[0]),float(B0[1]),.8,.8,1.6,2.0,8),(0,0,3,.2,.9,.7,7),(0,8,-16,.3,1.0,.8,14)])
    e=dict(dust=np.r_[debu(240,5,((-7,0,-12),(7,13,9)),t,(.45,.95,.75),.03),kabut(14,8,((-30,-3,-100),(30,8,-30)),t,(.03,.10,.09),6.0),debu(260,9,((-60,4,-160),(60,60,-50)),t,(.5,.95,.8),.16)],aper=3.4,rim=((.5,.95,.85),1,-.55,24),ray=((.55,.95,.9),(-12,24,-60),.16,.28),bloom=.24)
    return s,l,e
def bokeh_b(t):
    B0=BOWL+np.array((0,.14*math.sin(t*1.7),0)); k=EU(t,9.4,10.0)
    q=RS(15); it=[(tuple(B0+np.array((0,0,-.8))),2.7,(190,240,255),.7*k,.7),((2,8,-26),7,(60,200,160),.3,.6)]
    for i in range(16):
        it.append(((q.uniform(-9,9),q.uniform(-1,15)+.3*math.sin(t+i),q.uniform(-30,-10)),q.uniform(.25,.8),(150,255,200),.4,.25))
    return it
CA=jalur([(0,(2.4,3.9,9.2),(4.0,4.7,1.6),48,7),(.6,(1.8,4.0,11.5),(2.2,5.4,.9),58,4),(1.5,(-2.0,8.5,19.0),(0,6.6,-8),70,-2),(2.3,(-1.4,5.6,17.0),(0,5.9,-2),66,-1.5),(3.4,(-.8,5.0,16.0),(0,5.6,0),64,0),(4.5,(.5,1.9,16.4),(0,7.4,-4),74,0),(5.1,(.2,2.3,16.6),(0,7.2,-4),72,0),(6.0,(1.4,6.4,18.0),(0,5.0,0),66,6),(7.1,(-2.6,4.8,16.2),(.2,4.0,1.5),62,-5),(7.65,(-1.6,3.4,14.0),(.4,3.2,2.2),58,-6),(8.1,(0,3.0,15.6),(0,4.8,0),62,0),(9.3,(0,5.0,14.6),(0,5.4,0),54,0)])
CB=jalur([(8.0,(0,10,20),(0,6,-20),72,-6),(9.15,(-3.6,8.6,19),(0,6.0,-10),68,-4),(10.4,(-2.2,3.2,16.4),(0,6.0,-3),62,-1),(11.6,(1.8,2.4,16.6),(0,6.4,-3),62,2),(12.9,(2.6,3.4,18.4),(0,6.6,-4),66,1.5)])
def gbr(fn,cam,t,card=True):
    s,l,e=fn(t,card); foil.NOW[0]=t; im,dep=gambar(s,cam(t),l,t,W=W,H=H,ss=SSA,**e)
    im=bokeh(im,dep,cam(t),(bokeh_b if fn is lembah else bokeh_a)(t))
    return rona(im,t) if fn is not lembah and t<8.6 else im
def teleport(t,t0,fn,cam):
    im=gbr(fn,cam,t)
    u=(t-t0)/.5
    if not 0<=u<1: return im
    bg=gbr(fn,cam,t,False).astype(np.float32); a=im.astype(np.float32)
    d=cv2.GaussianBlur((np.abs(a-bg).max(2)>14).astype(np.float32),(0,0),1.2*K)
    q=np.random.default_rng(int(t0*100)); n=H//(12*K); off=K*(q.uniform(30,190,n)*np.where(np.arange(n)%2,1,-1))*(1-u)**2
    dx=np.repeat(off,12*K).astype(np.float32); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    mx=xx-dx[:H,None]; lay=cv2.remap(a,mx,yy,cv2.INTER_LINEAR); al=cv2.remap(d,mx,yy,cv2.INTER_LINEAR)[...,None]*min(1,u*1.8)
    glow=cv2.GaussianBlur(al[...,0],(0,0),9*K)[...,None]*(1-u)*1.3
    return np.clip(bg*(1-al)+lay*al+glow*np.array((150,235,255),np.float32),0,255).astype(np.uint8)
def teleport_out(t,t0,fn,cam):
    im=gbr(fn,cam,t)
    u=(t-t0)/.5
    if not 0<=u<1: return im
    bg=gbr(fn,cam,t,False).astype(np.float32); a=im.astype(np.float32)
    d=cv2.GaussianBlur((np.abs(a-bg).max(2)>14).astype(np.float32),(0,0),1.2*K); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    q=np.random.default_rng(7); n=H//(12*K); off=K*(q.uniform(30,190,n)*np.where(np.arange(n)%2,1,-1))*u**2; mx=(xx-np.repeat(off,12*K).astype(np.float32)[:H,None]).astype(np.float32)
    lay=cv2.remap(a,mx,yy,cv2.INTER_LINEAR); al=cv2.remap(d,mx,yy,cv2.INTER_LINEAR)[...,None]*(1-u**2)
    return np.clip(bg*(1-al)+lay*al+al*np.array((90,150,160),np.float32)*u,0,255).astype(np.uint8)
def portal(t,a):
    p=EU(t,8.6,9.3)
    b=gbr(lembah,CB,t)
    c=CA(t); B_=basis(c[0],c[1],(0,1,0),c[3]); f=H*.5/math.tan(math.radians(c[2]/2)); v=B_@(spot(t)[1]-c[0]); cx,cy=W/2+f*v[0]/v[2],H/2-f*v[1]/v[2]; r0=f*spot(t)[2]/v[2]
    z=p**2.2; rx=r0*(1-z)+W*1.35*z; ry=r0*1.45*(1-z)+H*1.0*z; cx=cx*(1-z)+W/2*z; cy=cy*(1-z)+H/2*z
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u=(xx-cx)/rx; vv=(yy-cy)/ry; q=np.sqrt(u*u+vv*vv)
    fish=1+.55*(q*q-.6)*(1-p); k=EU(t,8.85,9.3)
    mx=((W/2+u*W*.55*fish)*(1-k)+xx*k).astype(np.float32); my=((H/2+vv*H*.55*fish)*(1-k)+yy*k).astype(np.float32)
    ref=cv2.remap(b,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    ref=ref*(1-(1-k)*.35*np.clip(q,0,1)[...,None]**3)+(1-k)*np.exp(-(((u+.35)/.18)**2+((vv+.45)/.3)**2))[...,None]*150
    m=np.clip((1-q)*min(rx,ry),0,1)[...,None]*EU(t,8.55,8.66); out=a*(1-m)+ref*m
    px=(q-1)*min(rx,ry); th=max(4*K,min(rx,ry)*.11)*(1-z*.6)
    rim=np.clip(th/2-np.abs(px-th/2)+.5,0,1)[...,None]*EU(t,8.55,8.66); ink=np.clip(3.2*K-np.abs(px)+.5,0,1)[...,None]+np.clip(3.2*K-np.abs(px-th)+.5,0,1)[...,None]
    ang=np.arctan2(vv,u)[...,None]; silver=np.array((205,212,228),np.float32)*(.82+.3*np.sin(ang*2+1))
    out=out*(1-rim)+silver*rim; out=out*(1-np.clip(ink,0,1)*(1-z))+np.array((40,24,34),np.float32)*np.clip(ink,0,1)*(1-z)
    return np.clip(out,0,255).astype(np.uint8)
def spot(t):# the travelling spoon: position, bowl centre, bowl radius
    u=EU(t,8.16,8.6); c=CA(t); fw=c[1]-c[0]; fw=fw/np.linalg.norm(fw); tgt=c[0]+fw*9
    start=np.array((6.5,7.0,2.0)); bowl=start*(1-u)+tgt*u; sc=.8
    return bowl-np.array((0,3.0*sc,0)),bowl,sc
_t0=teater
def teater(t,card=True):
    s,l,e=_t0(t,card)
    if t>8.15:
        pos,_,sc=spot(t); sendok(s,T(*pos)@S(sc),0)
    return s,l,e
CP=[(0,'Imagine your name'),(1.38,'and signature move'),(2.28,'becoming a Pokémon.'),(3.8,'Would you be proud?'),(5.1,'Or would you sue?'),(6.22,'One man chose to sue.'),(8.5,'And the one punished'),(10.46,'was me.'),(11.68,'My name is Kadabra.')]
lg=Image.open(__import__('paths').KIT+'/assets/07_kard_logo.png').convert('RGBA');lg=lg.crop(lg.getbbox());lg=lg.resize((185*K,lg.height*185*K//lg.width),Image.LANCZOS)
_g=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(H,W)).astype(np.float32),(0,0),.7*K**.5); _g*=.40/_g.std()
_g2=cv2.resize(np.random.default_rng(6).normal(0,1,(160,90)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def lapis(im,t):
    f_=im.astype(np.float32); im=np.clip(f_*(1+.034*_g+.018*_g2)[...,None],0,255).astype(np.uint8)
    o=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(o)
    lab='Kadabra 32/102 (Base Set)' if 2.8<t<6.2 else 'Kadabra 064/165 (151)' if t>10.7 else None
    if lab:
        q=font(20*K);x=q.getlength(lab)/2+12*K;d.rounded_rectangle((W/2-x,H*.132-16*K,W/2+x,H*.132+16*K),9*K,fill=(16,14,22,150));d.text((W/2,H*.132),lab,font=q,fill=(255,232,150,255),anchor='mm')
    d.multiline_text((W/2,H*.85),[c for a,c in CP if t+1e-6>=a][-1],font=font(29*K),fill=((255,214,74,255) if t>=8.5 else (255,255,255,255)),anchor='mm',align='center',spacing=7)
    o.alpha_composite(lg,((W-185*K)//2,int(H*.0781)-lg.height//2));a=np.array(o);sh=np.minimum(255,cv2.GaussianBlur(np.roll(a[...,3],2*K,0),(0,0),4*K).astype(int)*2)/255*.8;x=im*(1-sh[...,None]);al=a[...,3:]/255
    return (x*(1-al)+a[...,:3]*al).astype(np.uint8)
import impact as IM
HITS=[# time, frozen for, panels, punch, accent, hidden
 (1.38,.24,['slash','sil','inv'],.55,(176,70,255),None),
 (HIT,.46,['slash','slash','sil','sil','sil','red','red','red','inv','inv'],1.0,(228,30,40),'sendok'),
 (12.06,.30,['slash','red','red','inv','inv'],.35,(30,190,170),'bintang')]
def warp(t):
    for h,f,*_ in HITS:
        if h<=t<h+f: return h
        if h+f<=t<h+f+.25: return t-f*(1-sm(t,h+f,h+f+.25))
    return t
def proj(cam,p):
    eye,tgt,fov,roll=cam; B_=basis(eye,tgt,(0,1,0),roll); f=H*.5/math.tan(math.radians(fov/2)); v=B_@(np.asarray(p,float)-eye)
    return (W/2+f*v[0]/v[2],H/2-f*v[1]/v[2])
_HC={}
def hit_data(n):
    if n not in _HC:
        h=HITS[n][0]; s_=Scene()
        if n==0: add_spoons(s_,h); cam=CA(h); fn=teater; pt=(0,5.2,1.6)
        elif n==1: add_gavel(s_,h); cam=CA(h); fn=teater; pt=(0,.95,2.6)
        else:
            sc=.82; B0=BOWL+np.array((0,.14*math.sin(h*1.7),0)); sendok(s_,T(*(B0-np.array((0,3.0*sc,0))))@R('y',14*math.sin(h*1.2))@S(sc),0,'#cfe6f0'); cam=CB(h); fn=lembah; pt=tuple(B0)
        _,l,e=fn(h,False); e.pop('dust',None); e.pop('beams',None); e.pop('ray',None)
        obj,dep=gambar(s_,cam,l,h,W=W,H=H,ss=SSA,**e)
        dep=dep if dep.shape==(H,W) else cv2.resize(dep,(W,H),interpolation=cv2.INTER_NEAREST)
        _HC[n]=(obj,(dep<200).astype(np.uint8)*255,proj(cam,pt))
    return _HC[n]
def pukul(im,t):
    for n,(h,f,seq,power,acc,hid) in enumerate(HITS):
        k=int(math.floor((t-h)*30+1e-4))
        if 0<=k<len(seq):
            obj,mask,c=hit_data(n); return IM.panel(seq[k],c,obj,mask,acc,hid)
        u=max(0,t-h-len(seq)/30) if t-h-len(seq)/30>-1e-3 else -1
        if 0<=u<.6:
            obj,mask,c=hit_data(n); return IM.snap(im,c,u,mask,acc,power*(1-sm(u,.4,.6)))
    return im
def windup(im,t):
    """before the strike: the room darkens and lines pull in toward the block"""
    w=sm(t,7.0,7.55)
    if w<=0 or t>=HIT: return im
    c=np.array(proj(CA(t),(0,1.6,2.6))); a=im.astype(np.float32)
    d=np.clip(np.hypot(IM.xx-c[0],IM.yy-c[1])/(520*K),0,1)[...,None]; a*=1-.62*w*d
    ln=np.zeros((H,W),np.uint8); IM._burst(ln,c,54,300-60*w,1100,3.5*w,255,int(t*30))
    al=(ln/255.)[...,None]*.55*w; a=a*(1-al)+np.array((255,90,70),np.float32)*al
    return np.clip(a,0,255).astype(np.uint8)
def smear(im,t):
    """gold crescent behind the falling head"""
    if not HIT-.11<=t<HIT+.62: return im
    st=HIT-.05 if t<HIT else HIT
    cam=CA(HIT); amax=70.; a0=0. if t>=HIT else 70*(1-min(1,max(0,(t-(HIT-.16))/.16))**2.4)
    fade=1. if t<HIT+.36 else max(0,1-(t-HIT-.36)/.17)
    lay=np.zeros((H,W,3),np.uint8)
    for wid,col in((1.45,(255,120,40)),(.9,(255,205,60)),(.35,(255,250,225))):
        us=np.linspace(0,1,20); ang=np.radians(a0+(amax-a0)*us)
        pos=lambda rr,a:proj(cam,(3.9-rr*math.cos(a),2.4+rr*math.sin(a),2.6))
        outer=[pos(5.3,a) for a in ang]; inner=[pos(5.3-wid*(1-u)-.05,a) for a,u in zip(ang,us)]
        cv2.fillPoly(lay,[np.array(outer+inner[::-1],np.int32)],col,cv2.LINE_AA)
    a=im.astype(np.float32); l=lay.astype(np.float32)*fade
    return np.clip(a+l*.85+cv2.GaussianBlur(l,(0,0),9*K)*.8,0,255).astype(np.uint8)
def frame(t):
    real=t; im=None; k_=[h for h,f,seq,*_ in HITS if 0<=int(math.floor((t-h)*30+1e-4))<len(seq)]
    if k_: return lapis(pukul(None,t),t)
    t=warp(t)
    if t<9.3:
        im=teleport(t,2.25,teater,CA) if t<6.0 else teleport_out(t,6.05,teater,CA) if t<6.55 else gbr(teater,CA,t)
        if t>=8.55: im=portal(t,im.astype(np.float32))
    else: im=teleport(t,10.25,lembah,CB)
    t=real
    im=windup(im,t); im=pukul(im,t); im=smear(im,t)
    return lapis(im,t)
if __name__=='__main__':
    os.makedirs('fr',exist_ok=True)
    if sys.argv[1]=='t':
        for q in map(float,sys.argv[2:]): Image.fromarray(frame(q)).save(f'fr/t{int(q*10):03d}.jpg',quality=90)
    else:
        a,n=int(sys.argv[1]),int(sys.argv[2])
        for i in range(a,int(DUR*FPS),n): Image.fromarray(frame(i/FPS)).save(f'fr/{i:04d}.jpg',quality=93)
