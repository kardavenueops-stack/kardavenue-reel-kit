from sA import *
@memo
def mask(n):
    if n=='pika':
        P=np.array([(1697,75),(1705,50),(1716,44),(1722,58),(1738,72),(1750,52),(1768,34),(1800,24),(1835,18),(1880,16),(1915,24),(1940,36),(1948,55),(1975,44),(2010,38),(2060,50),(2090,90),(2100,150),(2092,220),(2065,252),(2035,245),(2010,205),(1985,215),(1988,265),(1975,285),(1945,278),(1930,250),(1880,268),(1820,262),(1800,275),(1790,305),(1760,310),(1750,292),(1755,265),(1745,235),(1742,200),(1752,165),(1740,130),(1720,105)])-[1466,-90]
        m=np.zeros((1024,733),np.uint8); cv2.fillPoly(m,[P.astype(np.int32)],1); a=art('pika').astype(int); z=np.zeros_like(m); cv2.ellipse(z,(265,305),(70,65),0,0,360,1,-1); cv2.ellipse(z,(500,290),(60,55),0,0,360,1,-1); sp=((a[...,2]>195)&(a[...,2]>=a[...,0]-6)&(z>0)).astype(np.uint8); return m|cv2.dilate(sp,np.ones((3,3),np.uint8))
    return np.load(HERE+f'/m_{n}.npy')
def puff(n,box_,step=3.,amp=1.0,seed=1):
    """dabs of the masked subject, inflated to a relief sculpture, centred"""
    m=mask(n); E,C=art_dabs(n,box_,step=step,seed=seed); H0,W0=art(n).shape[:2]; px=CW/W0
    ix=np.clip((E[:,0]/px+W0/2).astype(int),0,W0-1);iy=np.clip((H0/2-E[:,1]/(CH/H0)).astype(int),0,H0-1); ok=m[iy,ix]>0; E,C,ix,iy=E[ok],C[ok],ix[ok],iy[ok]
    d=cv2.GaussianBlur(cv2.distanceTransform(m,cv2.DIST_L2,5),(0,0),2.5); h=np.sqrt(np.maximum(d,0)*(2*70)-np.minimum(d,70)**2) if 0 else 70*np.sqrt(1-(1-np.clip(d/70,0,1))**2); h=h*px*amp
    gy,gx=np.gradient(h/px); nn=np.stack([-gx[iy,ix],gy[iy,ix],np.ones(len(ix))],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True); nn[:,2]=np.maximum(nn[:,2],.35)
    z=np.array([0,0,1.]); ax=np.cross(np.broadcast_to(z,nn.shape),nn); c=nn[:,2:3]
    def rot(v): return v*c+np.cross(ax,v)+ax*np.sum(ax*v,1,keepdims=True)/(1+c)
    for k in (3,6,9): E[:,k:k+3]=rot(E[:,k:k+3])
    E[:,:3]+=0; E[:,2]+=h[iy,ix]; ys,xs=np.nonzero(m); E[:,0]-=((xs.min()+xs.max())/2-W0/2)*px; E[:,1]-=(H0/2-(ys.min()+ys.max())/2)*(CH/H0); return E,C
def scaleE(E,k): return E*k
def body(n,amp):
    m=mask(n); d=cv2.GaussianBlur(cv2.distanceTransform(m,cv2.DIST_L2,5),(0,0),2.5); h=70*np.sqrt(1-(1-np.clip(d/70,0,1))**2)*amp; h=cv2.GaussianBlur(h.astype(np.float32),(0,0),2.); ys,xs=np.nonzero(m); H0,W0=art(n).shape[:2]
    return reliefmesh(n,h,(max(0,xs.min()-4),max(0,ys.min()-4),min(W0,xs.max()+4),min(H0,ys.max()+4)),1.6,cut=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.0)),T(-((xs.min()+xs.max())/2-W0/2)*CW/W0,-(H0/2-(ys.min()+ys.max())/2)*CH/H0,0)
@memo
def morphsets():
    r=np.random.default_rng(3); L_=puff('luna',(170,110,570,490),5.2,.62); S_=puff('sol',(56,96,680,488),5.6,.55); P_=puff('pika',(200,96,690,420),5.2,.40)
    sets=[(scaleE(flat_dabs(L_[0]),1.88),L_[1]),(scaleE(flat_dabs(S_[0]),1.5),S_[1]),(scaleE(flat_dabs(P_[0]),1.42),P_[1])]; N=max(len(e) for e,_ in sets); o=[]
    for e,c in sets:
        i=np.r_[np.arange(len(e)),r.integers(0,len(e),N-len(e))]; e=e[i].copy(); c=c[i]; e[np.arange(N)>=0]*=1; e[len(np.unique(i)):,3:]*=.6
        a=np.arctan2(e[:,1],e[:,0]); q=np.argsort(np.round(a*6)*100+np.hypot(e[:,0],e[:,1])); o.append((e[q],c[q]))
    # start cloud: swirling galaxy ring, colours of pikachu fur
    a=np.sort(r.uniform(-np.pi,np.pi,N)); R0=r.uniform(1.0,7.5,N); e=np.zeros((N,12)); e[:,0]=np.cos(a)*R0; e[:,1]=np.sin(a)*R0*1.35; e[:,2]=r.normal(0,1.6,N)
    s=r.uniform(.07,.30,N)**1.0*np.where(r.random(N)<.065,1.45,.001); q=np.linalg.qr(r.normal(size=(N,3,3)))[0]; e[:,3:6]=q[:,0]*s[:,None]*1.5; e[:,6:9]=q[:,1]*s[:,None]; e[:,9:12]=q[:,2]*s[:,None]*.13
    return [(e,o[2][1][r.permutation(N)])]+o,r.random(N),r.normal(size=(N,3))
@memo
def dunes():
    r=np.random.default_rng(8); n=26000; x=r.uniform(-34,34,n); z=-r.uniform(-14,58,n); y=1.5*np.sin(x*.22+z*.13)+1.1*np.sin(x*.11-z*.27+2)+.5*np.sin(x*.6+z*.4); e=np.zeros((n,12)); e[:,0]=x;e[:,1]=y-10.2;e[:,2]=z; s=r.uniform(.14,.42,n); a=r.uniform(0,6.28,n); e[:,3]=np.cos(a)*s*1.5;e[:,5]=np.sin(a)*s*1.5;e[:,6]=-np.sin(a)*s;e[:,8]=np.cos(a)*s;e[:,10]=s*.10; return e,y,r.random(n)
@memo
def bodies(n,a): return body(n,a)
def dunemesh(col,t):
    f=lambda x,z:1.5*np.sin(x*.22+z*.13)+1.1*np.sin(x*.11-z*.27+2)+.5*np.sin(x*.6+z*.4)-10.24+.25*np.sin(t*1.6+x*.5+z*.3)
    m=Mesh(); P,N,U,I=plane(74,76,60,60,lambda x,z:f(x,z-22)); P=P.copy();P[:,2]-=22; m.add((P,N,U,I),None,col); return m,col
@memo
def skydabs():
    r=np.random.default_rng(12); n=9000; x=r.uniform(-40,40,n);y=r.uniform(-14,46,n); fl=np.sin(x*.10+2*np.sin(y*.09)+y*.05); th=.35*np.cos(x*.10+2*np.sin(y*.09)); e=np.zeros((n,12)); e[:,0]=x;e[:,1]=y;e[:,2]=-48+r.uniform(0,1,n); s=r.uniform(.25,.75,n); c,q=np.cos(th),np.sin(th); e[:,3]=c*s*2.1;e[:,4]=q*s*2.1;e[:,6]=-q*s*.6;e[:,7]=c*s*.6;e[:,11]=.05; k=np.stack([.72+.38*(fl*.5+.5)+r.uniform(-.13,.13,n),(r.random(n)<.22)*1.,(r.random(n)<.045)*1.],1); st=k[:,2]>0; e[st,3:6]*=.35; return e,k
def morph(t):
    sets,u,nz=morphsets(); T0=t-7.6
    tm=[1.95,3.32,4.25]; d=.55; E,C=[x.copy() for x in sets[0]]; C=C.astype(float); k_all=0
    sw=np.sin(t*1.2+u*6.28)[:,None]
    a=.55*T0*(1-ez((T0-1.2)/.8)); c,s=math.cos(a),math.sin(a); 
    def rz(e): o=e.copy(); 
    for kk in(0,3,6,9): x=E[:,kk].copy(); E[:,kk]=c*x-s*E[:,kk+1]; E[:,kk+1]=s*x+c*E[:,kk+1]
    E[:,:3]+=nz*.12*sw; rise=ez(T0/.7); E[:,1]-=(1-rise)*9*(.4+u); E[:,:3]*=1.0
    for i,t_ in enumerate(tm):
        q=ez(np.clip((T0-t_+d*.62-.30*u*d)/(d*.75),0,1))[:,None]; tE,tC=sets[i+1]; arc=np.sin(np.pi*q)*np.array([1.,1.,2.4])*nz*(1.0 if i else .4); E=E*(1-q)+tE*q; E[:,:3]+=arc; C=C*(1-q)+tC*q
    # palettes: dusk teal -> moon night -> sun warm -> jungle
    w=np.array([1-ez((T0-1.3)/.5),0,0,0]); a1=ez((T0-1.3)/.5);a2=ez((T0-2.95)/.4);a3=ez((T0-3.85)/.4); w=np.array([(1-a1),a1*(1-a2),a2*(1-a3),a3])
    bg1=w@np.array([(.30,.17,.05),(.035,.10,.13),(.80,.34,.10),(.10,.26,.16)]); bg0=w@np.array([(.09,.05,.04),(.02,.035,.075),(.42,.10,.08),(.02,.09,.08)]); du=w@np.array([(230,170,50),(70,150,140),(226,110,70),(60,140,80)]); du2=w@np.array([(120,70,40),(60,60,120),(150,60,90),(40,70,90)])
    De,Dy,Du=dunes(); DC=du*(.65+.5*Du[:,None])*(Du[:,None]<.6)+du2*(.7+.5*Du[:,None])*(Du[:,None]>=.6); De=De.copy(); De[:,1]+=.25*np.sin(t*1.6+De[:,0]*.5+De[:,2]*.3)
    sc=Scene(); PM=dict(rough=.55,spec=.32); sc.dabs(De,DC,PM)
    sk,skc=skydabs(); sk=sk.copy(); sk[:,0]+=.5*np.sin(t*.5+sk[:,1]*.15); sc.dabs(sk,np.clip((bg1*1.15)[None]*255*skc[:,:1]*1.35+du[None]*.22*skc[:,1:2]+skc[:,2:3]*200*(w[1]+.25*w[2]),0,255)**.92*1.35,dict(rough=.8,spec=.1,nosh=1,emis=.35))
    g,gc_=dunemesh(tuple(np.round(du*.55+du2*.2)),t); sc.add(g,dict(rough=.75,spec=.2))
    vis=np.ones(len(E),bool)
    for i,(n_,am,sc_) in enumerate((('luna',.62,1.88),('sol',.55,1.5),('pika',.40,1.42))):
        a0=tm[i]; b0=(tm[i+1]-d*.62) if i<2 else 99
        if a0-.12<=T0<b0+.05:
            m_,M_=bodies(n_,am); k_=ez((T0-a0+.12)/.16)*(1-ez((T0-b0)/.05)); sc.add(m_,dict(tex=painttex(n_),**PAINT),S(sc_)@M_@T(0,0,-.30*(1-k_)-.012)); 
            if T0>a0+.06: vis&=(u>.93) 
    E[:,:3]+=0; sc.dabs(E[vis],C[vis],PM)
    ay=-16+34*ez(T0/5.4)+2*math.sin(t); r_=keys(T0,[(0,17.5),(1.3,21),(2.2,18.6),(3.2,20.4),(4.0,17.6),(5.4,15.8)]); eye=(math.sin(math.radians(ay))*r_,1.4+1.2*math.sin(t*.7),math.cos(math.radians(ay))*r_)
    sunp=w[2]*np.array([6.,3.4,1.6]); l=dict(key=(-.55,.62,.62),kc=tuple(np.array([1.75,1.6,1.4])+sunp*.08),sky=tuple(bg1*.8+.30),gnd=tuple(du/255*.35+.08),rim=(.3,.35,-1),rc=tuple(bg1*3.5+.5),ao=1.1,aor=.35,expo=.72,rad=9,bias=.02,soft=16,bg0=tuple(bg0*1.2),bg1=tuple(bg1*1.2),fog=tuple(bg1*.9+bg0*.2),fogd=.035,fog0=24,pts=[(0,0,5+0*t,*(sunp*.35+w[3]*np.array([.6,.9,1.0])),6)])
    # stars/dabs in the air
    r=np.random.default_rng(4); n=170; p=np.c_[r.uniform(-12,12,n),r.uniform(-9,14,n),r.uniform(-22,9,n)]; p[:,1]=(p[:,1]+t*r.uniform(.3,.9,n)+9)%23-9; col=du/255*r.uniform(.2,1.1,(n,1)); ds=np.c_[p,r.uniform(.02,.06,n),col]
    return R_(sc,eye,(0,-.2,0),34,l,aper=24,maxr=26,dust=ds)
shot('02morph',7.6,13.0)(morph)
if __name__=='__main__':
    import sys,time
    ts=[float(x) for x in sys.argv[2:]]; o=[]
    for x in ts: t=time.time(); a=globals()[sys.argv[1]](x); print(x,round(time.time()-t,2)); o.append(a)
    save(np.hstack(o),'s.jpg',88)
