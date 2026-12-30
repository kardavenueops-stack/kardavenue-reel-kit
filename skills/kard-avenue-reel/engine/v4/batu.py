"""stone transitions: the picture turns into a wall of real 3D stones.
runtuh: cracks from the middle, stones drop out · susun: stones rise and build the next world · ledak: light leaks through the joints, then telekinesis blows the wall at the camera"""
import cv2,numpy as np,math,functools
sm=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
@functools.lru_cache(8)
def dinding(W,H,seed,rows):
    """irregular masonry: jittered running bond, voronoi cells (no gaps), bevel shading, joint map"""
    q=np.random.default_rng(seed); P=[]; h=H/rows
    for r in range(-3,rows+3):
        n=max(3,int(round(W/(h*1.45)))+int(q.integers(-1,2))); w=W/n; sh=q.uniform(0,1)
        for c in range(-3,n+4): P.append(((c+sh+q.uniform(-.30,.30))*w,(r+.5+q.uniform(-.24,.24))*h))
    s=cv2.Subdiv2D((-2*W,-2*H,W*5,H*5)); [s.insert((float(x),float(y))) for x,y in P]
    F,C=s.getVoronoiFacetList([]); lab=np.full((H,W),-1,np.int32); cells=[]
    for f,c in zip(F,C):
        f=np.asarray(f,np.float32)
        m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,np.int32(np.round(f*16)),1,shift=4)
        if m.sum()<12: continue
        lab[(m>0)]=len(cells); cells.append((f,np.asarray(c,np.float32)))
    e=np.zeros((H,W),np.uint8); e[:,1:]|=(lab[:,1:]!=lab[:,:-1]).astype(np.uint8); e[1:]|=(lab[1:]!=lab[:-1]).astype(np.uint8)
    d=cv2.distanceTransform(1-e,cv2.DIST_L2,5); k=W/540.; g=cv2.GaussianBlur(np.minimum(d,9*k),(0,0),1.6*k); gx=cv2.Sobel(g,cv2.CV_32F,1,0)/8; gy=cv2.Sobel(g,cv2.CV_32F,0,1)/8
    n1=cv2.resize(q.normal(0,1,(H//3,W//3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); n2=cv2.GaussianBlur(cv2.resize(q.normal(0,1,(H//14,W//14)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),3); n3=q.normal(0,1,(H,W)).astype(np.float32)
    tex=1+.07*n1+.09*n2+.035*n3; tone=q.uniform(.86,1.14,len(cells)).astype(np.float32)
    shade=np.clip(1-(gx*.5+gy*.85)*-.62,.45,1.6)*tex*tone[np.maximum(lab,0)]
    return cells,lab,d,shade.astype(np.float32),tex
def batukan(im,W,H,D,a,tint):
    """a: 0..1 map, how far each pixel has turned to stone; the picture stays readable in the stone"""
    cells,lab,d,shade,tex=D; k=W/540.; f=im.astype(np.float32); y=f.mean(2,keepdims=True)
    st=(f*.60+y*np.array(tint,np.float32)*.40+15)*shade[...,None]; j=np.clip(1-(d-.6*k)/(1.9*k),0,1)[...,None]
    st=st*(1-.86*j); a=a[...,None]; crack=np.clip(a*3.2,0,1)*j
    return f*(1-a)*(1-.86*crack)+st*a
def _rot(ax,ay,az):
    cx,sx,cy,sy,cz,sz=math.cos(ax),math.sin(ax),math.cos(ay),math.sin(ay),math.cos(az),math.sin(az)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
L_=np.array((-.42,-.72,.56))
def batu3(out,wall,cell,pos,R,sc,dep,W,H,glow,rim,al=1.):
    """one extruded stone. pos = offset (x,y,z toward camera)"""
    f,c=cell; F=W*1.7; ctr=np.array((W/2,H/2)); n=len(f)
    fr=np.c_[f-c,np.zeros(n)]*sc; bk=fr*np.array((.90,.90,1))-np.array((0,0,dep*sc)); A=np.r_[fr,bk]@R.T
    X=A+np.array((c[0]+pos[0]-ctr[0],c[1]+pos[1]-ctr[1],pos[2])); z=F-X[:,2]
    if z.min()<F*.12: return
    p=X[:,:2]*(F/z)[:,None]+ctr; lo=np.floor(p.min(0)-3).astype(int); hi=np.ceil(p.max(0)+3).astype(int); lo=np.maximum(lo,0); hi=np.minimum(hi,(W,H))
    if (hi-lo).min()<=1: return
    w,h=hi-lo; q=((p-lo)*16).round().astype(np.int32); col=np.zeros((h,w,3),np.float32); al_=np.zeros((h,w),np.uint8)
    base=wall[int(np.clip(c[1],0,H-1)),int(np.clip(c[0],0,W-1))]*.35+np.array((66,60,72),np.float32)*.8
    E=[]
    for i in range(n):# sides facing the camera
        j=(i+1)%n; a_,b_,cc=X[i],X[j],X[n+i]; N=np.cross(b_-a_,cc-a_); N/=np.linalg.norm(N)+1e-9; mid=(a_+b_+cc)/3; o=X.mean(0)
        if N@(mid-o)<0: N=-N
        if N@(np.array((0,0,F))-mid)>0: E.append((mid[2],i,j,N))
    for _,i,j,N in sorted(E,key=lambda e:e[0]):
        Q=q[[i,j,n+j,n+i]]; s_=.34+.95*max(0,float(N@L_)); cv2.fillConvexPoly(al_,Q,255,cv2.LINE_AA,4); cv2.fillConvexPoly(col,Q,(base*s_+glow*.55*max(0,-float(N[2])+.55)).tolist(),cv2.LINE_AA,4); cv2.polylines(col,[Q],True,(base*.22).tolist(),max(1,int(W/400)),cv2.LINE_AA,4)
    Nf=R@np.array((0,0,1.))
    if Nf@(np.array((0,0,F))-X[:n].mean(0))>0:
        bb=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],np.float32)*np.abs(f-c).max(); G=np.c_[bb,np.zeros(4)]*sc@R.T+np.array((c[0]+pos[0]-ctr[0],c[1]+pos[1]-ctr[1],pos[2])); g2=G[:,:2]*(F/(F-G[:,2]))[:,None]+ctr-lo
        Hm=cv2.getPerspectiveTransform((bb+c).astype(np.float32),g2.astype(np.float32)); t=cv2.warpPerspective(wall,Hm,(int(w),int(h)),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        m=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(m,q[:n],255,cv2.LINE_AA,4); t=t*(.50+.58*max(0,float(Nf@L_))/.56*1.0)
        mf=(m/255.).astype(np.float32)[...,None]; col=col*(1-mf)+t*mf; al_=np.maximum(al_,m)
    ln=np.zeros((h,w),np.uint8); cv2.polylines(ln,[cv2.convexHull(q)],True,255,max(1,int(round(W/270))),cv2.LINE_AA,4); lf=(ln/255.).astype(np.float32)[...,None]; col=col*(1-.8*lf)
    al_=np.maximum(al_,ln)
    a=(al_/255.*al).astype(np.float32)[...,None]; S=np.s_[lo[1]:hi[1],lo[0]:hi[0]]; out[S]=out[S]*(1-a)+col*a
    if rim is not None: cv2.polylines(rim,[np.int32(((p[:n])*4).round())],True,1.,max(1,int(W/300)),cv2.LINE_AA,2)
def _urut(D,W,H,seed,c,kind):
    q=np.random.default_rng(seed+9); C=np.array([x[1] for x in D[0]])/np.array((W,H)); r=np.hypot((C[:,0]-c[0])*.72,C[:,1]-c[1]); r=r/r.max(); u=q.random(len(C))
    if kind=='susun': o=.80*(1-np.clip(C[:,1],0,1))+.20*u
    else: o=.72*r+.28*u
    o=(o-o.min())/(np.ptp(o)+1e-9); return o,q.normal(0,1,(len(C),6)),C
def _lay(new,wall,D,W,H,item,free,gl,k,shadow=.5):
    """static stones + flying stones over the new picture"""
    cells,lab=D[0],D[1]; st=(~free)[np.maximum(lab,0)]; out=new.astype(np.float32); m=cv2.GaussianBlur(st.astype(np.float32),(0,0),.7*k)
    sh=cv2.GaussianBlur(np.roll(m,(int(14*k),int(6*k)),(0,1)),(0,0),11*k); sm_=np.zeros((H//4,W//4),np.uint8)
    F=W*1.7
    for i,pos,R,sc,al in item:
        c=cells[i][1]; s=F/(F-pos[2]); x=((c[0]+pos[0]-W/2)*s+W/2+10*k)/4; y=((c[1]+pos[1]-H/2)*s+H/2+22*k)/4
        if abs(x)<W and abs(y)<H: cv2.circle(sm_,(int(x),int(y)),int(max(2,H/len(cells)**.5/8*s)),int(255*al),-1)
    sh=np.maximum(sh,cv2.resize(cv2.GaussianBlur(sm_,(0,0),4*k),(W,H)).astype(np.float32)/255*.8); out=out*(1-shadow*sh[...,None])
    # thickness at the broken edge of what is still standing
    low=wall*.20+np.array((26,22,30),np.float32)
    for j in range(int(9*k),0,-max(1,int(k))):
        mm=np.roll(m,(j,j//2),(0,1))[...,None]; out=out*(1-mm)+low*(1.25-.05*j/k)*mm
    out=out*(1-m[...,None])+wall*m[...,None]; rim=np.zeros((H,W),np.float32)
    for i,pos,R,sc,al in sorted(item,key=lambda e:e[1][2]): batu3(out,wall,cells[i],pos,R,sc,24*k,W,H,gl,rim,al)
    return out,rim
def _debu(out,W,H,t,seed,a,col,k,up=0):
    if a<=0: return out
    q=np.random.default_rng(seed); s=np.zeros((H//3,W//3),np.float32); n=26
    for i in range(n):
        x=q.uniform(0,1)*W/3; y=(q.uniform(.45,1.1)-up*t*q.uniform(.1,.4))*H/3; cv2.circle(s,(int(x+t*q.normal(0,20)*k),int(y)),int(q.uniform(14,40)*k*(.6+t)),float(q.uniform(.3,1)),-1)
    s=cv2.resize(cv2.GaussianBlur(s,(0,0),11*k),(W,H)); return out*(1-.42*a*np.clip(s,0,1)[...,None])+np.array(col,np.float32)*(.42*a*np.clip(s,0,1))[...,None]
def runtuh(old,new,x,y,seed=5,c=(.5,.42),tint=(.80,.86,1.12)):
    """x 0..1 before the cut (turning to stone), y 0..1 after it (falling)"""
    H,W=old.shape[:2]; k=W/540.; D=dinding(W,H,seed,11); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((xx/W-c[0])*.72,yy/H-c[1])/.62
    a=sm(x*1.45-r*1.0,0,.42).astype(np.float32); wall=batukan(old,W,H,D,a,tint)
    if y<=0:
        return np.clip(wall,0,255).astype(np.uint8)
    o,n,C=_urut(D,W,H,seed,c,'r'); T=y*1.0; it=[]; free=np.zeros(len(o),bool)
    for i,oi in enumerate(o):
        s=(T-oi*.50)/.50
        if s<=0: continue
        free[i]=True
        if s>=1.25: continue
        z=(26*min(1,s*4)+130*s*s)*k*(1+.4*n[i,0]); fall=(-16*math.sin(min(1,s*3)*math.pi)*.6+1180*s*s*(1+.12*n[i,1]))*k
        it.append((i,((C[i,0]-c[0])*90*s*k+22*n[i,2]*s*k,fall,z),_rot((1.5*n[i,3]-.9)*s,1.3*n[i,4]*s,.7*n[i,5]*s),1.,1.))
    out,rim=_lay(new,wall,D,W,H,it,free,np.array((60,80,130),np.float32),k)
    out=_debu(out,W,H,T,seed,math.sin(math.pi*min(1,T))**1.2*.8,(70,74,92),k)
    out+=cv2.GaussianBlur(rim,(0,0),1.2*k)[...,None]*np.array((90,120,190),np.float32)*.55
    return np.clip(out,0,255).astype(np.uint8)
def susun(old,new,x,y,seed=8,tint=(1.10,1.0,.86)):
    """x 0..1 stones rise and lock; y 0..1 stone turns back into the living picture"""
    H,W=old.shape[:2]; k=W/540.; D=dinding(W,H,seed,11); o,n,C=_urut(D,W,H,seed,(.5,.5),'susun')
    if x>=1:
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((xx/W-.5)*.72,yy/H-.52)/.62; a=1-sm(y*1.45-r,0,.42).astype(np.float32)
        return np.clip(batukan(new,W,H,D,a,tint),0,255).astype(np.uint8)
    wall=batukan(new,W,H,D,np.ones((H,W),np.float32),tint); it=[]; free=np.ones(len(o),bool)
    for i,oi in enumerate(o):
        s=(x-oi*.52)/.48
        if s<=0: continue
        if s>=1: free[i]=False; continue
        e=1-(1-s)**3; b=1-e; it.append((i,((n[i,0]*70+(C[i,0]-.5)*120)*b*k,(760+90*n[i,1])*b*k,(150+60*n[i,2])*math.sin(math.pi*min(1,e*.98))*k),_rot(1.6*n[i,3]*b,1.4*n[i,4]*b,.9*n[i,5]*b),1.,min(1,s*6)))
    out,rim=_lay(old,wall,D,W,H,it,free,np.array((150,100,40),np.float32),k)
    out+=cv2.GaussianBlur(rim,(0,0),1.2*k)[...,None]*np.array((210,150,70),np.float32)*.45
    return np.clip(out,0,255).astype(np.uint8)
def ledak(old,new,x,y,seed=14,c=(.5,.45),tint=(.92,.98,1.02),col=(120,255,226)):
    """x 0..1: stone, light through the joints, stones lift; y 0..1: burst"""
    H,W=old.shape[:2]; k=W/540.; D=dinding(W,H,seed,10); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((xx/W-c[0])*.72,yy/H-c[1])/.62
    a=sm(min(1,x/.52)*1.45-r,0,.42).astype(np.float32); wall=batukan(old,W,H,D,a,tint); g=sm(x,.38,1.0); col=np.array(col,np.float32); L=sm(x,.55,1.0)
    if x<.55 and y<=0: out=wall
    else:
        o,n,C=_urut(D,W,H,seed,c,'l'); it=[]
        for i in range(len(o)):
            l=sm(L-o[i]*.35,0,.65); v=C[i]-np.array(c); rr=math.hypot(v[0]*.56,v[1])+.05; s=max(0,(y-o[i]*.16)/.84); b=s**1.5*(1+.35*abs(n[i,0]))
            it.append((i,((v[0]*(46*l)+v[0]/rr*430*b)*k,(v[1]*(60*l)+v[1]/rr*640*b-7*l*n[i,5])*k,(52*l*(1+.45*n[i,1])+560*b)*k),_rot(.16*n[i,3]*l+2.4*n[i,3]*s,.16*n[i,4]*l+2.2*n[i,4]*s,.05*n[i,5]*l+1.2*n[i,5]*s),1-.035*l,1.))
        back=new.astype(np.float32); back=back*(.55+.45*sm(y,0,.5))+col*(.60*(1-sm(y,.0,.6)))
        out,rim=_lay(back,wall,D,W,H,it,np.ones(len(o),bool),col*.8,k,.30)
        out+=(cv2.GaussianBlur(rim,(0,0),1.3*k)*.75+cv2.GaussianBlur(rim,(0,0),7*k)*.9)[...,None]*col*.55*(1-sm(y,.3,1))
    if g>0 and y<=0:
        j=np.exp(-(D[2]/(1.7*k))**2)*g*np.clip(1.5-r*(1.6-1.2*g),0,1); out=out+(j*.8+cv2.GaussianBlur(j,(0,0),8*k)*1.0)[...,None]*col*(.9 if x<.55 else .35)
    return np.clip(out,0,255).astype(np.uint8)
