from sF import *
# ---------- painter's table: a scene grows out of dabs under the brush
@memo
def tableS():
    sc=Scene(); q=Mesh(); q.add(plane(70,60,2,2),T(0,-.06,0),(255,255,255)); sc.add(q,dict(tex=WOOD('wood3',c1='#5b3a2a',c2='#a06a48',c3='#2c1a12',seed=12),rough=.38,spec=.5,uvs=1.6,bump=.05,bs=3)); room(sc,-26,'#3b5f6a',seed=13,floor=0)
    p=Mesh(); p.add(paper_sheet(13.6,10.2,.03,2),T(0,.02,1.2),(255,255,255)); sc.add(p,dict(tex=tex('wc',lambda:paper_img('#f4ecd8',seed=8,amt=.14)),rough=.85,spec=.1,two=1)); tp=Mesh()
    for x,z,a in((-6.6,-3.7,45),(6.6,-3.7,-45),(-6.6,6.1,-45),(6.6,6.1,45)): tp.add(box(2.2,.03,.8,.005,1),T(x,.10,z)@R('y',a),(232,206,150))
    m=Mesh(); r=np.random.default_rng(3); pal=[(214,82,60),(240,188,70),(66,140,150),(90,72,140),(236,232,214),(100,160,82),(226,130,140),(60,70,96)]
    # porcelain palette with wells
    M=T(-3.2,.0,10.6)@R('y',12); m.add(box(8.4,.6,4.4,.3,4),M@T(0,.3,0),(246,246,242))
    for i in range(8): X=T(-3+2*(i%4),.6,-.95+1.9*(i//4)); m.add(torus(.74,.10,34,10),M@X,(250,250,246)); m.add(cyl(.70,.05,.02,34),M@X@T(0,.0,0),pal[i]); [m.add(sph(r.uniform(.1,.26),12,.25),M@X@T(r.uniform(-.35,.35),.06,r.uniform(-.35,.35)),np.array(pal[i])*r.uniform(.8,1.25)) for _ in range(4)]
    # paint tubes
    for i,(x,z,a) in enumerate(((5.2,9.2,30),(7.6,10.8,58),(6.2,12.8,10),(9.2,8.2,-20))): 
        M=T(x,.42,z)@R('y',a); c=pal[[0,2,1,3][i]]; u=np.linspace(0,1,14); P=[]; g=tube(np.c_[-1.6+3.2*u,0*u,0*u],.44*np.ones(14),20); V=g[0].copy(); k=np.clip((V[:,0]+1.6)/3.2,0,1); V[:,1]*=.25+.75*k; V[:,2]*=1.35-.35*k; m.add((V,g[1],g[2],g[3]),M,(224,226,230)); m.add(tube([(-.9,0,0),(.9,.02,0)],[.42,.47],20),M@S(1,.82,1.12),c); m.add(cyl(.24,.5,.05,18),M@T(1.6,0,0)@R('z',-90),(40,40,46)); m.add(box(.14,.10,1.3,.03,1),M@T(-1.66,0,0),(200,202,206))
    for i in range(16): a=r.uniform(0,6.28); m.add(sph(r.uniform(.08,.3),12,.16),T(r.uniform(-9,9),.02,r.uniform(8,15)),pal[r.integers(8)])
    # hints of everything else: gamepad, comic pages, mini microscope
    g=Mesh(); M=T(-9.2,.6,-5.4)@R('y',30); g.add(box(5.6,1,2.8,.45,4),M,(88,84,140)); g.add(box(1.3,.35,.45,.1,2),M@T(-1.6,.6,0),(36,34,44)); g.add(box(.45,.35,1.3,.1,2),M@T(-1.6,.6,0),(36,34,44)); g.add(cyl(.34,.4,.1,24),M@T(1.2,.4,.35),(236,190,70)); g.add(cyl(.34,.4,.1,24),M@T(2.0,.4,-.25),(220,84,70)); m.merge(g); 
    for k,(mm,mt) in microscope().items(): sc.add(mm,mt,T(5.2,4.0,-11.5)@R('y',-28)@S(.47))
    for mm,mt in turret(): sc.add(mm,mt,T(5.2,4.0,-11.5)@R('y',-28)@S(.47)@T(0,3.95,-1.75))
    sc.add(headm(),BLK,T(5.2,4.0,-11.5)@R('y',-28)@S(.47)); sc.add(headr(),BR,T(5.2,4.0,-11.5)@R('y',-28)@S(.47)); sc.add(tp,dict(rough=.7)); sc.add(m,ST(.12,8,rough=.22,spec=.7))
    for i,(x,z,a,s_) in enumerate(((-1.8,-8.4,-8,2),(-6.0,-10.5,14,5))): p=Mesh(); p.add(paper_sheet(5.6,7.6,.10,i+40),T(x,.05+.04*i,z)@R('y',a),(255,255,255)); sc.add(p,dict(tex=comicpage(s_),rough=.8,spec=.12,two=1))
    g=Mesh(); g.add(lathe([(0,0),(1.4,0),(1.5,.1),(1.6,3.4),(1.5,3.4),(1.4,.25),(0,.2)],44,40),T(9.6,0,-2.2),(220,236,238)); g.add(cyl(1.42,2.2,.05,40),T(9.6,.2,-2.2),(150,190,206)); sc.glass(g,dict(ior=.05)); b=Mesh()
    for i,(a,c) in enumerate(((14,(214,92,70)),(-12,(60,120,130)),(4,(226,176,72)))): M=T(9.6,.4,-2.2)@R('y',i*110)@R('x',a); b.merge(brush(c),M)
    sc.add(b,dict(rough=.25,spec=.7)); return sc
def brush(c,tip=(60,130,146)):
    """round brush, tip at origin pointing down, handle +y"""
    m=Mesh(); m.add(lathe([(0,0),(.05,.08),(.20,.55),(.26,1.0),(.24,1.25)],24,50),None,(120,82,50)); m.add(lathe([(0,-.01),(.055,.07),(.17,.42),(.19,.5)],24,50),None,tip); m.add(lathe([(.25,1.2),(.25,2.5),(.20,2.6)],26,30),None,(214,180,96)); [m.add(torus(.255,.02,24,6),T(0,y,0),(180,146,70)) for y in(1.5,1.65,2.2,2.35)]; m.add(lathe([(.20,2.55),(.30,3.6),(.24,6.5),(.12,9.6),(0,9.9)],26,50),None,c); return m
@memo
def paintdabs():
    E,C=art_dabs('drampa',(52,92,684,486),step=3.4,seed=4,minC=11); E=flat_dabs(E,.14,1.25); px=CW/733; E[:,1]-=(512-289)*CH/1024; E=E*2.02; E=xf(E,T(0,.10,1.2)@R('x',-90)); r=np.random.default_rng(1); x=E[:,0];z=E[:,2]; row=np.floor((z+3.0)/1.7); s=np.where(row%2==0,x,-x); o=row*13+s+r.normal(0,1.6,len(x)); return E,C,(np.argsort(np.argsort(o))/len(o))
def deskf(t):
    b=tableS(); sc=Scene(); sc.it=list(b.it); sc.gl=list(b.gl); u=(t-15.15)/1.9; E,C,o=paintdabs(); p=.38+.70*soft(u*1.05); v=o<p; new=np.clip((p-o[v])/.03,0,1); e=E[v].copy(); e[:,1]+=(1-new)*.5; sc.dabs(e,C[v],dict(rough=.42,spec=.4))
    k=np.argmin(np.abs(o-min(p,.985))); near=np.abs(o-min(p,.985))<.012; c=E[near,:3].mean(0) if near.any() else E[k,:3]; lift=.18+.34*abs(math.sin(t*19)); sc.add(brush((186,62,52),tuple(C[k])),dict(rough=.25,spec=.7),T(c[0]+.4*math.sin(t*9),.1+lift+3*ez((u-.86)/.14),c[2]+.2*math.cos(t*7))@R('z',-24)@R('x',16)@S(1.05))
    e_=keys(u,[(0,(-3.0,4.6,9.0)),(.45,(-1.2,9.5,14.5)),(1,(1.4,14.5,25.5))]); g=keys(u,[(0,(c[0]*.35,.1,1.4)),(.45,(0,.2,1.6)),(1,(.2,1.0,.2))])
    return R_(sc,e_,g,42,{**DAY,**dict(center=(0,1,2),rad=17,bias=.02,gobo=.4,gobos=.2,time=t,expo=.70)},aper=26,maxr=26,foc=float(np.linalg.norm(np.subtract(e_,g))),dust=dustcloud(24,(0,3,5),(7,4,6),5,r=.014,t=t))
shot('04desk',15.15,17.05)(deskf)
