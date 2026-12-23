from sG import *
@memo
def person():
    a=np.array(Image.open(PERSON_CUT)).copy(); al=cv2.GaussianBlur(a[...,3],(0,0),.8); al=np.clip((al.astype(float)-110)*2.4+110,0,255); nl,l,st,_=cv2.connectedComponentsWithStats((al>127).astype(np.uint8)); k=1+np.argmax(st[1:,4]); al[(l!=k)&(l>0)]=0; m=(al>127).astype(np.uint8)
    # soft warm rim just inside the outline (light only, features untouched)
    d=cv2.distanceTransform(m,cv2.DIST_L2,5); rim=np.exp(-(d/5.)**2)*m*.38; rgb_=a[...,:3].astype(float); blur=cv2.erode(a[...,:3],np.ones((3,3),np.uint8)); e=(d<3)&(m>0); rgb_[e]=blur[e]; rgb_=rgb_*(1-rim[...,None])+np.array([255,226,170])*rim[...,None]
    # bleed colour outwards so edges never sample background
    inv=(m==0).astype(np.uint8); r8=np.clip(rgb_,0,255).astype(np.uint8); q=cv2.dilate(r8*m[...,None],np.ones((5,5),np.uint8)); r8[m==0]=q[m==0]
    o=np.dstack([r8,al.astype(np.uint8)])[:,280:1030]; return tex('tetsu',lambda:o),o.shape[1]/o.shape[0]
def quad(w,h):
    m=Mesh(); X,Y=np.meshgrid(np.linspace(-.5,.5,9),np.linspace(1,0,13)); m.add((np.stack([X*w,Y*h,0*X],-1).reshape(-1,3),np.tile([0,0,1.],(117,1)),np.stack([X+.5,1-Y],-1).reshape(-1,2),grid_idx(9,13)[:,::-1]),None,(255,255,255)); return m
def herof(t):
    u=t-13.98; De,Dy,Du=dunes(); sc=Scene(); PM=dict(rough=.6,spec=.25)
    k0=np.sin(De[:,0]*.18+De[:,2]*.22)*.5+.5+Du*.6; pal=np.array([(40,96,120),(64,146,150),(104,84,156),(214,92,96),(240,180,84)]); sc.dabs(De,pal[np.clip((k0*3.2).astype(int),0,4)]*(.8+.35*Du[:,None]),PM); g,_=dunemesh((44,84,108),t); sc.add(g,dict(rough=.8,spec=.15))
    # sunburst of flat strokes radiating from behind the head
    r=np.random.default_rng(5); n=7000; a=r.uniform(0,6.283,n); R0=2+34*np.sqrt(r.random(n)); ray=(np.floor((a+.05*t)/(2*np.pi)*26)%2); s=r.uniform(.22,.55,n)*(.6+R0/26); e=np.zeros((n,12)); aa=a+.10*u; e[:,0]=np.cos(aa)*R0;e[:,1]=3.2+np.sin(aa)*R0;e[:,2]=-24+r.uniform(0,.6,n); e[:,3]=np.cos(aa)*s*2.0;e[:,4]=np.sin(aa)*s*2.0;e[:,6]=-np.sin(aa)*s*.6;e[:,7]=np.cos(aa)*s*.6;e[:,11]=.05
    f=np.clip(R0/30,0,1)[:,None]; c=np.where(ray[:,None]>0,np.array([[250,196,84]])*(1-f)+np.array([[214,96,84]])*f,np.array([[70,160,160]])*(1-f)+np.array([[44,70,122]])*f)*r.uniform(.86,1.12,(n,1)); sc.dabs(e,c,dict(rough=.9,spec=.05,nosh=1,emis=.5))
    # his cards fan out behind him
    F_=[('luna',-7.3,1.6,15,-6.4),('dottler',-5.0,4.6,9,-5.2),('salv',5.0,4.6,-9,-5.2),('ninjask',7.3,1.6,-15,-6.4),('sol',-6.4,-3.2,8,-4.2),('machoke',6.4,-3.2,-8,-4.2)]
    for i,(nm,x,y,z_,dz) in enumerate(F_): q=eo(np.clip((u+.05-.045*i)/.5,0,1)); add_card(sc,nm,T(x*q*.80,-3+(y+3)*q+.12*math.sin(t*2.6+i),dz)@R('z',z_*q)@R('y',-3*np.sign(x))@S(.62),mt=dict(emis=.16))
    tx,asp=person(); h=17.2; q=eo(np.clip((u+.10)/.42,0,1)); sc.add(quad(h*asp,h),dict(tex=tx,emis=.62,tint=.90,rough=1.,spec=0.,two=2),T(.25,-12.3-7*(1-q),0))
    # painted name, stands in front of him at the waist
    for j,(w_,sz,y,cc,x0) in enumerate((('TETSU',1.18,-3.35,(250,204,88),0),('KAYAMA',1.18,-4.85,(250,246,234),0))):
        q=eo(np.clip((u-.12-.16*j)/.38,0,1)); g=Mesh(); g.add(text3d(w_,sz,.42,font(300)),None,cc); sc.add(g,ST(.45,5.5,rough=.5,spec=.35),T(x0+(1-q)*(12 if j else -12),y,2.4)@R('x',-6)@R('y',(1-q)*40*(1 if j else -1)))
    # loose flat dabs in the air
    n=70; p=np.c_[r.uniform(-7,7,n),(r.uniform(0,20,n)+t*.8)%20-9,r.uniform(-3,6,n)]; ok=(abs(p[:,0])>3.4)|(p[:,2]<-.5); p=p[ok]; n=len(p); Q_=np.linalg.qr(r.normal(size=(n,3,3)))[0]; s=r.uniform(.07,.22,n)[:,None]; e=np.zeros((n,12)); e[:,:3]=p; e[:,3:6]=Q_[:,0]*s*1.4;e[:,6:9]=Q_[:,1]*s;e[:,9:12]=Q_[:,2]*s*.12; sc.dabs(e,pal[r.integers(0,5,n)],PM)
    k=soft(np.clip(u/1.35,0,1)); eye=(-2.6+4.2*k,.2+.7*k,27.5-3.2*k); return R_(sc,eye,(.1,-1.2+.2*k,0),39,dict(DAY,key=(-.42,.55,.75),kc=(1.25,1.18,1.05),sky=(.52,.54,.62),gnd=(.34,.30,.30),center=(0,-1,-2),rad=13,bias=.03,soft=20,aor=.6,ao=.9,expo=.74,bg0=(.05,.12,.2),bg1=(.1,.3,.35)),aper=20,maxr=20,foc=float(np.linalg.norm(eye)),dust=None)
shot('03credit',13.0,13.98)(creditf); shot('03hero',13.98,15.32)(herof); shot('04desk',15.32,17.05)(deskf)
# second supplied photo: an untouched print on the comic desk
_pagef0=pageS
@memo
def photoprint():
    im=Image.open(PHOTO2).convert('RGB'); a=np.array(im); b=np.full((a.shape[0]+90,a.shape[1]+90,3),(248,246,240),np.uint8); b[45:45+a.shape[0],45:45+a.shape[1]]=a; return tex('tkprint',b),b.shape[1]/b.shape[0]
def pagef2(t):
    b=pageS(); tx,asp=photoprint(); 
    if not getattr(b,'_pp',0): p=Mesh(); p.add(fituv(plane(8.6,8.6/asp,14,10,lambda x,z:.42+.05*np.cos(x*.5))),None,(255,255,255)); b.add(p,dict(tex=tx,rough=.35,spec=.35,two=1),T(.5,.0,10.9)@R('y',7)); c=Mesh(); c.add(tube([(-.2,.60,-.9),(-.2,.60,.7),(.2,.60,.7),(.2,.60,-.6),(-.05,.60,-.6),(-.05,.60,.4)],.045,8),T(-1.8,0,9.0)@R('y',7),steel); b.add(c,STEEL); b._pp=1
    return pagef(t)
shot('08page',22.1,24.35)(pagef2)
