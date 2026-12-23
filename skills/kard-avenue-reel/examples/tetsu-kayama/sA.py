from props import *
import functools
Q=dict(W=540,H=960,ss=2)
SH={}
def shot(name,t0,t1):
    def d(f): SH[name]=(t0,t1,f); return f
    return d
memo=functools.lru_cache(None)
def R_(sc,eye,tgt,fov,light,**k): return render(sc,eye,tgt,fov,W=Q['W'],H=Q['H'],ss=Q['ss'],light=light,**k)
DAY=dict(key=(-.62,.62,.42),kc=(2.0,1.86,1.6),sky=(.52,.60,.74),gnd=(.30,.24,.19),rim=(.6,.35,-.7),rc=(.55,.65,.9),ao=1.15,aor=1.0,expo=.66)
def room(sc,z=-26,wall='#3d6b70',seed=0,floor=-8.45):
    """blurred collector room behind the desk"""
    r=np.random.default_rng(seed); w=Mesh(); w.add(box(90,60,1,.1,1),T(0,18,z-4),wall)
    for x in range(-40,41,8): w.add(box(.35,60,.4,.05,1),T(x,18,z-3.4),np.array(rgb(wall))*.8)
    sc.add(w,dict(rough=.8)); m=Mesh()
    for y in(4.,14.5,25.):
        m.add(box(46,.8,7,.1,1),T(0,y,z),(122,80,48)); x=-21
        while x<20:
            k=r.random()
            if k<.72:
                n=r.integers(3,8)
                for _ in range(n):
                    bw=r.uniform(.8,1.7);h=r.uniform(5.5,8.2); m.merge(book(5,h,bw,[(196,70,54),(232,176,66),(54,110,122),(238,226,204),(88,62,98),(46,72,54),(222,120,80),(60,80,130)][r.integers(8)]),T(x+bw/2,y+.4+h/2,z+r.uniform(-.3,.6))@R('y',90)@R('x',r.choice([0,0,0,6]))); x+=bw+.08
            elif k<.86: plant(m,T(x+2,y+.4,z)@S(1.1),12,3.6,.6,seed=r.integers(99)); x+=4.5
            else: m.add(sph(1.6,24),T(x+1.8,y+2,z),(224,150,70)); m.add(cyl(.9,.5,.1),T(x+1.8,y+.3,z),(60,50,44)); x+=4
            x+=r.uniform(.2,1.2)
    sc.add(m,dict(rough=.6))
@memo
def deskA():
    sc=Scene(); d=Mesh(); d.add(box(80,1.6,46,.3,2),T(0,-9.25,-4)); sc.add(d,dict(rough=.42,spec=.5,tex=WOOD(),uvs=.22 if 0 else 1.,tint=1.0))
    P=plane(80,46,2,2); q=Mesh(); q.add(P,T(0,-8.43,-4),(255,255,255)); sc.add(q,dict(tex=WOOD(),rough=.36,spec=.55,uvs=1.6,bump=.05,bs=3))
    room(sc)
    for k,(m,mt) in microscope().items(): sc.add(m,mt)
    r=np.random.default_rng(5); y=-8.42
    # notebook with dot studies
    def nb(d,im):
        for x in range(40,1000,40):
            for yy in range(40,1300,40): d.ellipse((x-2,yy-2,x+2,yy+2),fill=(190,180,160))
        rr=np.random.default_rng(2)
        for cx,cy,R0,c in((280,330,150,(210,90,50)),(700,420,190,(40,110,120)),(430,860,230,(60,60,90))):
            for _ in range(2600):
                a,q=rr.uniform(0,6.28),R0*math.sqrt(rr.random()); 
                if rr.random()<.25+.75*(math.cos(a-.8)*q/R0*.5+.5): d.ellipse((cx+q*math.cos(a)-3,cy+q*math.sin(a)-3,cx+q*math.cos(a)+4,cy+q*math.sin(a)+4),fill=c)
        for i in range(9): d.line((620,760+i*44,620+rr.integers(180,330),760+i*44),fill=(90,84,96),width=5)
    pg=tex('nbk',lambda:(draw_tex(1000,1300,(244,236,218),nb).astype(float)*(paper_img('#ffffff',s=1300)[:,:1000]/255.)).astype(np.uint8))
    M=T(-13.5,y+.55,5)@R('y',14); m=Mesh(); m.add(box(10.4,.9,13.4,.1,2),M@T(0,-.1,0),(40,70,86)); m.add(box(9.9,.7,12.9,.02,1),M@T(.1,.03,0),(240,232,212)); sc.add(m,dict(rough=.6)); m=Mesh(); m.add(paper_sheet(9.8,12.8,.10,3),M@T(.1,.40,0),(255,255,255)); sc.add(m,dict(tex=pg,rough=.8,spec=.15,two=1))
    for i in range(16): m=None
    w=Mesh(); 
    for i in range(18): w.add(torus(.42,.06,20,8),M@T(-5.05,.1,-6+i*.7)@R('x',90)@R('y',90)@R('x',90) if 0 else M@T(-5.05,.1,-6+i*.7)@R('x',90),steel)
    sc.add(w,STEEL)
    pc=Mesh()
    for c,x,z,a in(('#e8b53a',-12.5,3,-38),('#d14b3c',10.6,8.2,64),('#2f7f86',12.4,10.0,48),('#5a4a9c',-6.4,10.6,96)): pc.merge(pencil(c),T(x,y+(1.05 if x<-10 else .36),z)@R('y',a))
    sc.add(pc,dict(rough=.3,spec=.6))
    pt=[(214,82,60),(240,188,70),(66,140,150),(90,72,140),(236,232,214),(100,160,82)]
    petri(sc,T(10.2,y,2.6),r,pt); petri(sc,T(14.8,y,4.4)@R('y',30),r,pt[2:]+pt[:2],20)
    jar(sc,T(13.6,y,-4)@S(1.7),2.8,1.,pt,1); jar(sc,T(17.6,y,-6)@S(1.5),3.4,1.,pt[::-1],2)
    m=Mesh(); mug(m,T(-11.6,y,-7)@R('y',160)@S(1.35),'#d9674a'); plant(m,T(-18,y,-9)@S(1.9),18,5,.8,seed=3); 
    # rubber, clips, slides, coins of paint
    m.add(box(2.4,.9,1.3,.18,3),T(6.4,y+.45,10.8)@R('y',-24),(240,240,236)); m.add(box(1.4,.95,1.36,.12,2),T(6.0,y+.45,10.62)@R('y',-24)@T(-.45,0,0),(56,96,170)); sc.add(m,dict(rough=.45,spec=.5))
    g=Mesh(); 
    for i in range(5): g.add(box(5,.1,1.7,.03,1),T(9.6+i*.25,y+.12+.14*i,-1.2+i*.12)@R('y',12+i*7),(214,240,238))
    sc.glass(g,dict(ior=.04)); desk_lamp(sc,T(18,y,-13)@R('y',-34)@S(1.25))
    # stack of cards beside
    for i,(n,x,z,a) in enumerate((('dottler',-8.7,12.8,24),('machoke',12.5,14.6,-22),('wug',17.6,12.2,-40))): add_card(sc,n,T(x,y+.05+.04*i,z)@R('y',a)@R('x',-90))
    sc.add(Mesh().add(cyl(1.9,4.2,.12,40),T(-19,y,3),(48,56,70)),dict(rough=.4)); q=Mesh()
    for i in range(9):
        a=i*40; q.merge(pencil(['#d14b3c','#e8b53a','#2f7f86','#5a4a9c','#efe6d2'][i%5]),T(-19+math.cos(a)*.8,y+7.6,3+math.sin(a)*.8)@R('z',r.uniform(-9,9))@R('x',-90+r.uniform(-9,9)))
    sc.add(q,dict(rough=.3)); return sc
CARDZ=1.75
@memo
def pdabs(): 
    E,C=art_dabs('pika',(44,92,690,486),step=3.0,seed=2); E[:,2]+=.018; return E,C
@memo
def pikaS(): return reliefmesh('pika',None,(48,96,686,482),4.)
def cardM(): return T(0,-.02,CARDZ)@R('x',-90)
def turret_add(sc,ang):
    for m,mt in turret(): sc.add(m,mt,T(0,4.15,-.0)@R('x',0)@R('y',0)@T(0,0,-1.55)@R('y',ang))
@memo
def tmesh(): return turret()
@memo
def headm():
    m=Mesh(); m.add(cyl(1.45,5.4,.2,44),T(0,4.75,-1.75),(44,49,60)); m.add(box(3.2,2.4,4.6,.6,4),T(0,9.4,-2.6),(44,49,60)); return m
@memo
def headr():
    m=Mesh(); m.add(torus(1.47,.07,56,10),T(0,5.5,-1.75),brass); m.add(torus(1.47,.05,56,10),T(0,7.6,-1.75),brass); return m
def hook(t):
    base=deskA(); sc=Scene(); sc.it=list(base.it); sc.gl=list(base.gl); M=cardM(); add_card(sc,'pika',M)
    ang=0
    for a in(2.05,3.45): ang+=90*ez((t-a)/.42)
    for m,mt in tmesh(): sc.add(m,mt,T(0,3.95,-1.75)@R('y',-ang))
    sc.add(headm(),BLK); sc.add(headr(),BR)
    sc.add(pikaS(),dict(tex=painttex('pika',8),**PAINT),M)
    # local face target
    f=lambda x,y,z=0:(x,-.02+z,CARDZ-y)
    eye=keys(t,[(0,(12,17.5,33)),(.9,(5.2,10,19)),(1.75,(2.2,6.4,11.4)),(2.7,(1.0,3.6,6.6)),(3.4,(.75,2.9,5.6)),(4.2,(-.1,1.35,2.2)),(4.75,(-.55,.62,.95)),(5.6,(-.62,.36,.42)),(7.6,(.42,.30,.36))])
    tgt=keys(t,[(0,(-.6,.2,-1)),(.9,(0,1.3,0)),(1.75,(0,.9,.3)),(2.7,(0,.55,.2)),(3.4,(0,.4,.1)),(4.2,(-.15,.0,-.05)),(4.75,(-.42,0,-.02)),(5.6,(-.40,.02,-.12)),(7.6,(.52,.02,-.18))])
    d=np.linalg.norm(np.array(eye)-tgt); rad=float(np.clip(d*1.0,.75,20)); mac=d<3
    l=dict(DAY); l.update(center=tuple(np.array(tgt)+(0,min(d*.1,1.),0)),rad=rad,bias=max(.0035,rad*.0022),aor=float(np.clip(d*.045,.02,1.1)),soft=22,gobo=.35*float(np.clip((d-3)/4,0,1)),gobos=.22,time=t)
    l['pts']=[(0,5.4*0+ .9,2.6,.5,.48,.42,2.2)] if d>2 else []
    ap=float(np.interp(d,[.5,1.2,3,8,30],[46,52,40,30,26]))
    return R_(sc,eye,tgt,float(np.interp(t,[0,3,4.6],[34,38,40])),l,aper=ap,maxr=30,dust=dustcloud(46,tgt,(d*.7,d*.5,d*.5),1,r=.0009*d,t=t,k=.7),foc=d*(1.0 if d>1 else .92))
shot('01hook',0,7.6)(hook)
if __name__=='__main__':
    import sys,time
    ts=[float(x) for x in sys.argv[2:]]; o=[]
    for x in ts: t=time.time(); a=hook(x) if sys.argv[1]=='hook' else SH[sys.argv[1]][2](x); print(x,round(time.time()-t,2)); o.append(a)
    save(np.hstack(o),'s.jpg',88)
