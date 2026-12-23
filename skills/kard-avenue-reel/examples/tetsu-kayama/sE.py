from sD import *
# ---------- Berlin becomes a comic page
@memo
def panels():
    f=HERE+'/panels.npy'
    if os.path.exists(f): return np.load(f)
    o=Q['ss']; Q['ss']=2; W,H=1400,1980; pg=np.full((H,W,3),(247,240,222),np.uint8); pg=(pg*(paper_img('#ffffff',s=1980,seed=5)[:,:1400]/255.)).astype(np.uint8)
    L1=[((60,60,1340,900),((-16.5,2.0,4.9),(4,6.2,4),58,6,11.)),((60,930,640,1450),((-3.6,1.1,7.8),(-4.6,1.35,1.2),40,40,6.8)),((670,930,1340,1450),((-7,4.9,14.5),(-1.5,4.9,9.9),44,-1,7.)),((60,1480,840,1920),((-.6,2.9,4.6),(.6,3.0,-1),48,40,5.6)),((870,1480,1340,1920),((-2.6,.8,8.0),(-1.4,.55,6.0),34,40,2.5))]
    for (x0,y0,x1,y1),(e,g,fv,tr,fo) in L1:
        w,h=x1-x0,y1-y0; a=berl(21.,e,g,fv,ap=14,W=w//2*2,H=h//2*2,tr=tr,foc=fo); a=cv2.resize(a,(w,h)); pg[y0:y1,x0:x1]=a; cv2.rectangle(pg,(x0,y0),(x1,y1),(30,26,34),9)
    Q['ss']=o; im=Image.fromarray(pg); d=ImageDraw.Draw(im)
    for b in((820,110,1270,300),(110,980,420,1090),(1000,960,1290,1060)): d.ellipse(b,fill=(255,253,246),outline=(30,26,34),width=7); [d.line((b[0]+60+(j%2)*20,b[1]+(b[3]-b[1])*(.33+.17*j),b[2]-70-(j%2)*40,b[1]+(b[3]-b[1])*(.33+.17*j)),fill=(120,112,122),width=7) for j in range(3)]
    d.polygon([(880,285),(930,290),(850,360)],fill=(255,253,246)); d.line([(882,288),(850,360),(932,292)],fill=(30,26,34),width=7)
    a=np.array(im); np.save(f,a); return a
@memo
def pageS():
    sc=Scene(); q=Mesh(); q.add(plane(70,70,2,2),T(0,-.05,0),(255,255,255)); sc.add(q,dict(tex=WOOD('wood2'),rough=.42,spec=.45,uvs=1.7,bump=.05,bs=3)); tx=tex('panels',panels)
    p=Mesh(); p.add(fituv(plane(14,19.8,40,50,lambda x,z:.10+.35*np.maximum(0,x/7-.35)**2+.25*np.maximum(0,-z/9.9-.45)**2)),None,(255,255,255)); sc.add(p,dict(tex=tx,rough=.8,spec=.12,two=1,uvs=1.))
    for i,(x,z,a,s_) in enumerate(((-13,3,9,6),(13.4,-4,-8,7),(12.6,15,14,8),(-12,-16,-12,9),(3,-22,5,1))): p=Mesh(); p.add(paper_sheet(12,16.8,.12,i+20),T(x,-.02+.02*i,z)@R('y',a),(255,255,255)); sc.add(p,dict(tex=comicpage(s_),rough=.8,spec=.12,two=1))
    pc=Mesh(); pc.merge(pencil('#2f7f86'),T(5.2,.62,12.4)@R('y',-62)); pc.merge(pencil('#e8b53a'),T(-9.2,.5,-2.5)@R('y',196)); sc.add(pc,dict(rough=.3)); m=Mesh(); r=np.random.default_rng(4)
    m.add(lathe([(0,0),(1.3,0),(1.4,.1),(1.4,1.7),(.8,2.1),(.8,2.5),(.6,2.5),(.6,2.1),(0,2.0)],36,40),T(10.4,0,7.2),(30,30,46)); m.add(cyl(.55,.02,.005,24),T(10.4,2.12,7.2),(18,18,28)); m.add(cyl(.9,.6,.1,30),T(11.6,.0,10.6)@R('z',0),(214,92,70)); sc.add(m,dict(rough=.10,spec=1.))
    e=[];c=[]
    for i in range(130): e_=np.zeros(12); a=r.uniform(0,6.28); s=r.uniform(.05,.24); e_[:3]=(r.uniform(-9,12),.02 if abs(e_[0])>7 else .02,r.uniform(-14,15)); e_[3:6]=np.array([math.cos(a),0,math.sin(a)])*s*1.4;e_[6:9]=np.array([-math.sin(a),0,math.cos(a)])*s;e_[10]=.02; e.append(e_); c.append([(30,28,44),(214,92,70),(236,186,80),(60,130,140)][r.integers(4)])
    e=np.array(e); e=e[(abs(e[:,0])>7.4)]; sc.dabs(e,np.array(c)[:len(e)],dict(rough=.4)); return sc
def pagef(t):
    u=(t-22.1)/2.25; k=ez(u*.94+.03); sc=pageS(); g=keys(u,[(0,(.1,0,-5.6)),(.35,(0,0,-4.6)),(1,(.2,0,3.0))]); d=float(keys(u,[(0,[11.5]),(.35,[16.]),(1,[38.])])[0]); el=math.radians(82-26*k); az=math.radians(-6+20*k); e=np.array(g)+d*np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)])
    return R_(sc,e,g,36,{**DAY,**dict(center=(0,0,0),rad=17,bias=.03,gobo=.35,gobos=.16,time=t,expo=.70,sky=(.62,.64,.70))},aper=26,maxr=24,dust=dustcloud(20,(0,6,4),(7,4,7),2,r=.02,t=t,k=.6))
shot('08page',22.1,24.35)(pagef)
# ---------- 2023: moving day
def cbox(m,M,w,h,d,c=(196,146,92),op=0.,tape=(226,196,140)):
    """cardboard box, op 0..1 flaps opening"""
    c=np.array(c,float)
    for sx,sz,ww,dd in((0,1,w,.12),(0,-1,w,.12),(1,0,.12,d),(-1,0,.12,d)): m.add(box(ww,h,dd,.03,1),M@T(sx*(w/2-.06),h/2,sz*(d/2-.06)),c*(1 if sz else .93))
    m.add(box(w-.1,.1,d-.1,.02,1),M@T(0,.06,0),c*.6); a=op*128
    for s in(-1,1): m.add(box(w-.06,.08,d/2,.03,1),M@T(0,h,s*d/2)@R('x',-s*-a)@T(0,0,-s*d/4),c*1.06)
    for s in(-1,1): m.add(box(w/2,.07,d-.1,.03,1),M@T(s*w/2,h-.05,0)@R('z',-s*a*.96)@T(-s*w/4,0,0),c*.9) if op>.02 else None
    if op<.05: m.add(box(w+.02,.03,.55,.005,1),M@T(0,h+.06,0),tape); m.add(box(.03,h*.3,.55,.005,1),M@T(w/2+.01,h*.86,0),tape)
    # corrugation line, stamps, handle hole
    m.add(box(w*.30,.03,.02,.005,1),M@T(-w*.26,h*.18,d/2+.01),c*.62); m.add(box(w*.2,.03,.02,.005,1),M@T(-w*.31,h*.24,d/2+.01),c*.62); m.add(box(w*.2,h*.11,.02,.02,1),M@T(0,h*.72,d/2+.005),c*.38)
    for i in range(2): m.add(prism([(0,0),(.12,0),(.12,.32),(.24,.32),(.06,.56),(-.12,.32),(0,.32)],.02),M@T(w*.28+i*.42,h*.14,d/2+.005),c*.5)
@memo
def moveS():
    sc=Scene(); f=Mesh(); f.add(plane(70,60,2,2),None,(255,255,255)); sc.add(f,dict(tex=WOOD('floor',c1='#a86f3f',c2='#e2b27a',c3='#5a351c',seed=9,planks=8),rough=.30,spec=.6,uvs=2.2,bump=.03,bs=3)); m=Mesh(); wl=(232,176,150); m.add(box(70,44,1,.05,1),T(0,22,-16),wl); m.add(box(1,44,60,.05,1),T(-17,22,0),np.array(wl)*.96); m.add(box(70,1.6,.5,.1,2),T(0,.8,-15.3),(246,236,220)); m.add(box(.5,1.6,60,.1,2),T(-16.3,.8,0),(246,236,220))
    for x in np.arange(-34,35,2.4): m.add(box(.9,44,.06,.02,1),T(x,22,-15.48),(240,190,164))
    # window
    m.add(box(10,14,.7,.1,2),T(6.5,17,-15.3),(248,240,226)); w=Mesh(); w.add(box(8.8,12.8,.2,.02,1),T(6.5,17,-14.98),(176,216,236)); sc.add(w,dict(emis=.9,rough=.1)); m.add(box(.35,13,.4,.05,1),T(6.5,17,-14.8),(248,240,226)); m.add(box(9,.35,.4,.05,1),T(6.5,18.5,-14.8),(248,240,226)); m.add(box(11,.5,1.6,.1,2),T(6.5,9.8,-14.6),(248,240,226))
    r=np.random.default_rng(1)
    for sx in(-1,1):
        for i in range(9): m.add(tube([(6.5+sx*(6.0-i*.28),25,-14.3+.35*(i%2)),(6.5+sx*(6.1-i*.26),17,-14.2+.4*(i%2)),(6.5+sx*(6.5-i*.36),8.4,-14.1+.35*(i%2))],.28,10),None,np.array((86,142,142))*(1 if i%2 else .86))
    m.add(tube([(-.5,25.2,-14.2),(13.5,25.2,-14.2)],.18,12),None,(150,104,60)); plant(m,T(9.4,10.05,-14.3)@S(.8),10,3,.6,seed=2)
    for M,w_,h,d,c in((T(-9.6,0,-7.5)@R('y',12),7.4,5.6,6,(196,146,92)),(T(-9.2,5.65,-7.8)@R('y',-6),6,4.4,5,(206,158,104)),(T(9.8,0,-8)@R('y',-14),7,6.4,6,(190,138,86)),(T(9.2,6.45,-8)@R('y',8),5.2,3.6,4.6,(210,164,110)),(T(10.6,0,3)@R('y',-22),4.4,3.4,4.2,(200,150,96)),(T(-10.8,0,2.6)@R('y',26),4.6,3.8,4.4,(204,156,102)),(T(-8.8,10.1,-7.9)@R('y',22),4,3,3.6,(196,146,92))): cbox(m,M,w_,h,d,c)
    # tape roll, scissors-ish knife, rolled rug, lamp, books on floor
    m.add(torus(.95,.36,40,14),T(4.6,.4,8.6),(222,190,130)); m.add(torus(.62,.12,36,10),T(4.6,.4,8.6),(150,110,70)); m.add(tube([(-13.5,1.1,9),(-6.5,1.1,11.5)],1.05,30),None,(196,84,88)); 
    for i in range(6): m.add(torus(1.06,.05,32,6),T(-13+i*1.25,1.1,9.2+i*.44)@R('y',-20)@R('z',90),(240,206,150))
    for i,(c,a) in enumerate((((70,130,140),8),((226,176,72),-6),((214,92,70),14))): m.add(box(3.4,.55,2.4,.06,1),T(7.4,.3+.57*i,7.0)@R('y',a),c); m.add(box(3.3,.40,2.36,.02,1),T(7.45,.3+.57*i,7.03)@R('y',a),(240,230,208))
    plant(m,T(-5.6,0,5.6)@S(.95),12,3.4,.6,seed=5); sc.add(m,ST(.45,2.6)); return sc
@memo
def dig2023():
    m=Mesh(); 
    for i,c in enumerate('2023'): m.add(text3d(c,4.6,1.0,font(300)),T(-4.35+i*2.92,0,0),[(236,96,72),(246,192,74),(64,146,150),(104,84,156)][i])
    return m
def movef(t):
    b=moveS(); sc=Scene(); sc.it=list(b.it); u=t-24.35; op=ez((t-25.55)/.5); m=Mesh(); cbox(m,T(0,0,-1),8.6,6.6,6.4,(206,154,98),op); sc.add(m,ST(.45,2.6))
    # digits drop onto the box then hop off to the floor in front
    for i,c in enumerate('2023'):
        t0=24.45+.13*i; q=np.clip((t-t0)/.34,0,1); y=6.75+2.17+9*(1-q)**2 if q<1 else 6.75+2.17+.5*abs(math.sin((t-t0-.34)*11))*math.exp(-(t-t0-.34)*7); fr=i%2==0; j=ez((t-25.40-(0 if fr else .08))/.42); x=-3.74+i*2.49; zo=.68 if fr else -.68  # two depth planes: overlap on screen, never intersect; front pair hops first
        y=y*(1-j)+2.17*j+3.4*math.sin(math.pi*j); z=-.4+j*6.2; g=Mesh(); g.add(text3d(c,4.15,.95,font(300)),None,[(236,96,72),(246,192,74),(64,146,150),(104,84,156)][i]); sc.add(g,ST(.75,4,rough=.4,spec=.45),T(x*(1+.02*j),y,z-.4+zo)@R('y',(1-q)**2*26*(-1)**i)@R('x',-8*j))
    r_=ez((t-25.75)/.75); add_card(sc,'machoke',T(0,.4+15.0*r_-.25*math.sin((t-26)*2)*r_,-1+.6*r_)@R('y',200*(1-r_)*0+ (1-r_)*42)@S(1.28),mt=dict(tex=cardtex('machoke')))
    if r_>.02:
        rr=np.random.default_rng(3); n=170; a=rr.uniform(0,6.28,n); sp=rr.uniform(2,8,n); q=np.clip(t-25.8,0,3); e=np.zeros((n,12)); e[:,0]=np.cos(a)*sp*eo(q/.9); e[:,2]=-1+np.sin(a)*sp*.7*eo(q/.9); e[:,1]=6.6+rr.uniform(3,13,n)*eo(q/.8)-2.0*q*q; Q_=np.linalg.qr(rr.normal(size=(n,3,3)))[0]; s=rr.uniform(.08,.30,n)[:,None]; e[:,3:6]=Q_[:,0]*s*1.4;e[:,6:9]=Q_[:,1]*s;e[:,9:12]=Q_[:,2]*s*.12; sc.dabs(e,np.array([(236,96,72),(246,192,74),(64,146,150),(104,84,156),(140,176,210)])[rr.integers(0,5,n)],dict(rough=.5))
    e=keys(u,[(0,(7,7.5,27)),(1.3,(3.2,8.8,30)),(2.0,(-.6,12.8,32)),(3.95,(1.6,14.8,21.5))]); g=keys(u,[(0,(0,8.4,0)),(1.3,(0,8.4,0)),(2.0,(0,13.4,0)),(3.95,(0,15.1,-.4))])
    return R_(sc,e,g,40,{**DAY,**dict(key=(.42,.66,.62),kc=(2.1,1.9,1.55),center=(0,8,0),rad=20,bias=.03,sky=(.66,.62,.66),gnd=(.42,.28,.20),gobo=.5,gobos=.13,time=t*.4,expo=.64)},aper=22,maxr=22,foc=float(np.linalg.norm(np.subtract(e,g)))-1,dust=dustcloud(50,(0,11,6),(8,9,8),2,r=.025,t=t,k=.8))
shot('09move',24.35,28.3)(movef)
# ---------- "look closely": loupe over the card on an easel
@memo
def lookS():
    sc=Scene(); m=Mesh(); q=Mesh(); q.add(plane(60,60,2,2),T(0,-5.0,0),(255,255,255)); sc.add(q,dict(tex=WOOD(),rough=.3,spec=.6,uvs=2.,bump=.04,bs=3)); 
    for x in(-1.9,1.9): m.add(tube([(x,-5,-.55),(x*.55,6.6,-3.4)],.17,12),None,(178,120,70))
    m.add(tube([(0,-5,-4.6),(0,6,-1.7)],.17,12),None,(160,104,60)); m.add(box(6.6,.42,1.1,.1,2),T(0,-4.66,.30)@R('x',-10),(196,136,82)); sc.add(m,dict(rough=.4,spec=.5)); room(sc,-20,'#274a55',seed=9); j=np.random.default_rng(2); pt=[(214,82,60),(240,188,70),(66,140,150),(90,72,140),(236,232,214)]
    jar(sc,T(-5.6,-5,-1)@S(1.3),2.8,1.,pt,1); m=Mesh(); mug(m,T(5.8,-5,-2)@S(1.0),'#d9674a'); m.add(box(2.4,.8,1.3,.2,3),T(4.2,-4.6,4.6)@R('y',22),(244,240,232)); pc=Mesh(); pc.merge(pencil('#e8b53a'),T(-6,-4.64,4.6)@R('y',74)); sc.add(pc,dict(rough=.3)); sc.add(m,dict(rough=.35)); 
    add_card(sc,'machoke',T(0,0,0)@R('x',-12)@S(1.0)); return sc
def lookf(t):
    b=lookS(); sc=Scene(); sc.it=list(b.it); sc.gl=list(b.gl); u=(t-28.3)/1.2; k=ez(u); loupe(sc,T(3.6-3.7*k,-3.2+3.9*k,3.4-.7*k)@R('x',-10)@R('z',28-20*k)@R('y',-16+12*k),2.35,1.75)
    g=np.array([.1,.4+.4*k,0]); e=np.array([3.6-3.2*k,1.2+.4*k,17-5.0*k]); return R_(sc,e,g,34,{**DAY,**dict(center=(0,0,0),rad=10,bias=.02,gobo=.35,gobos=.3,time=t)},aper=30,maxr=26,foc=float(np.linalg.norm(e-g)),dust=dustcloud(30,(0,0,4),(5,6,3),3,r=.012,t=t))
shot('10look',28.3,29.5)(lookf)
