"""3D cover background and layout"""
from comp import *
from sH import person,quad
def coverf(t=15.2):
    u=t-13.98; De,Dy,Du=dunes(); sc=Scene(); PM=dict(rough=.6,spec=.25)
    k0=np.sin(De[:,0]*.18+De[:,2]*.22)*.5+.5+Du*.6; pal=np.array([(40,96,120),(64,146,150),(104,84,156),(214,92,96),(240,180,84)]); sc.dabs(De,pal[np.clip((k0*3.2).astype(int),0,4)]*(.8+.35*Du[:,None]),PM); g,_=dunemesh((44,84,108),t); sc.add(g,dict(rough=.8,spec=.15))
    # sunburst of flat strokes radiating from behind the head
    r=np.random.default_rng(5); n=7000; a=r.uniform(0,6.283,n); R0=2+34*np.sqrt(r.random(n)); ray=(np.floor((a+.05*t)/(2*np.pi)*26)%2); s=r.uniform(.22,.55,n)*(.6+R0/26); e=np.zeros((n,12)); aa=a+.10*u; e[:,0]=np.cos(aa)*R0;e[:,1]=3.2+np.sin(aa)*R0;e[:,2]=-24+r.uniform(0,.6,n); e[:,3]=np.cos(aa)*s*2.0;e[:,4]=np.sin(aa)*s*2.0;e[:,6]=-np.sin(aa)*s*.6;e[:,7]=np.cos(aa)*s*.6;e[:,11]=.05
    f=np.clip(R0/30,0,1)[:,None]; c=np.where(ray[:,None]>0,np.array([[250,196,84]])*(1-f)+np.array([[214,96,84]])*f,np.array([[70,160,160]])*(1-f)+np.array([[44,70,122]])*f)*r.uniform(.86,1.12,(n,1)); sc.dabs(e,c,dict(rough=.9,spec=.05,nosh=1,emis=.5))
    # his cards fan out behind him
    for nm,x,z_ in (('pika',-4.35,9),('machoke',4.35,-9)):
        add_card(sc,nm,T(x,1.0,-3.2)@R('z',z_)@S(.86),mt=dict(emis=.30)); 
        gm=Mesh(); gm.add(prism(rrect(CW+.5,CH+.5,.5),.02),T(0,0,-.10),(255,236,170)); sc.add(gm,dict(emis=1.5,nosh=1),T(x,1.0,-3.2)@R('z',z_)@S(.86))
    tx,asp=person(); h=15.0; q=eo(np.clip((u+.10)/.42,0,1)); sc.add(quad(h*asp,h),dict(tex=tx,emis=.62,tint=.90,rough=1.,spec=0.,two=2),T(.12,-9.75,0))
    # loose flat dabs in the air
    n=90; p=np.c_[r.uniform(-7,7,n),(r.uniform(0,20,n)+t*.8)%20-9,r.uniform(-3,6,n)]; p[:,2]=-abs(p[:,2])-4.4; ok=p[:,1]>-9; p=p[ok]; n=len(p); Q_=np.linalg.qr(r.normal(size=(n,3,3)))[0]; s=r.uniform(.07,.22,n)[:,None]; e=np.zeros((n,12)); e[:,:3]=p; e[:,3:6]=Q_[:,0]*s*1.4;e[:,6:9]=Q_[:,1]*s;e[:,9:12]=Q_[:,2]*s*.12; sc.dabs(e,pal[r.integers(0,5,n)],PM)
    k=soft(np.clip(u/1.35,0,1)); eye=(0,1.0,26); return R_(sc,eye,(0,-.9,0),39,dict(DAY,key=(-.42,.55,.75),kc=(1.25,1.18,1.05),sky=(.52,.54,.62),gnd=(.34,.30,.30),center=(0,-1,-2),rad=13,bias=.03,soft=20,aor=.6,ao=.9,expo=.74,bg0=(.05,.12,.2),bg1=(.1,.3,.35)),aper=20,maxr=20,foc=float(np.linalg.norm(eye)),dust=None)
