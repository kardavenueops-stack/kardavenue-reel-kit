"""effects layer over the ink renderer: static cache, wind, cloth, camera splines, fog, rays, rim, hit stop"""
from dn import *
from scipy.interpolate import PchipInterpolator
import kit
kit.INK.update(w=3.6,far=46.,a=.92)
_ST={}
def stat(n,fn):
    if n not in _ST:s=Scene();fn(s);_ST[n]=s.it
    s=Scene();s.it=list(_ST[n]);return s
class Raw:
    def __init__(s,P,N,U,C,I):s.a=(f32(P),f32(N),f32(U),np.ascontiguousarray(np.clip(C,0,255),np.uint8),np.ascontiguousarray(I,np.int32))
    def f(s):return s.a
_MS={}
def inst(s,n,fn,M,mt=None):
    if n not in _MS:_MS[n]=fn()
    s.add(_MS[n],{**FL,**(mt or {})},M)
def sm(t,a,b):u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def angin(t,x=0.,z=0.):# gusts from unrelated frequencies, travels across the ground
    return .50*np.sin(t*1.31+x*.35+z*.21)+.30*np.sin(t*2.17+x*.62-z*.33+1.7)+.20*np.sin(t*3.71+x*1.1+z*.8+.4)+.25*np.sin(t*.47+x*.11)
def pegas(t,t0,A,w=11,k=3.2):return 0. if t<t0 else A*math.exp(-k*(t-t0))*math.sin(w*(t-t0))
def pencet(t,t0,A=.2,w=15,k=6):# squash and stretch, volume kept
    if t<t0:return S(1)
    y=1-A*math.exp(-k*(t-t0))*math.cos(w*(t-t0));return S(1/math.sqrt(y),y,1/math.sqrt(y))
def beku(t,hits,d=.10):# hit stop
    o=t
    for h in hits:
        if t>h:o-=min(d,t-h)
    return o
def shear(kx,kz=0):m=np.eye(4);m[0,1]=kx;m[2,1]=kz;return m
def jalur(K,sig=.10):# camera: (t,eye,tgt,fov,roll)
    K=[(*k,0) if len(k)==4 else k for k in K];tt=np.array([k[0] for k in K],float);V=np.array([[*k[1],*k[2],k[3],k[4]] for k in K],float);p=PchipInterpolator(tt,V,axis=0);g=np.linspace(-1.8,1.8,13);w=np.exp(-g*g/2);w/=w.sum()
    def f(t):v=(p(np.clip(t+g*sig,tt[0],tt[-1]))*w[:,None]).sum(0);return v[:3],v[3:6],v[6],v[7]
    return f
def lin(h):return tuple((v/255)**2.2 for v in rgb(h))
def langitan(n,top,mid,hor,sun=None,sunc='#fff3c4',awan='#ffffff',teduh='#b9cfe0',k=16,seed=1,ray=None,yb=(.10,.50),disc=1.):
    """painted panorama: gradient, sun halo in steps, cel clouds in two tones"""
    def f():
        W,H=2048,1024;y=np.linspace(0,1,H)[:,None,None];a,b,c=[np.array(rgb(q),float) for q in(top,mid,hor)];g=np.where(y<.34,a+(b-a)*(y/.34),b+(c-b)*np.clip((y-.34)/.17,0,1));I=np.repeat(g,W,1)
        if sun:
            yy,xx=np.mgrid[0:H,0:W];d=np.hypot(xx-sun[0]*W,yy-sun[1]*H);s=np.array(rgb(sunc),float)
            if ray:th=np.arctan2(yy-sun[1]*H,xx-sun[0]*W);m=((np.sin(th*ray)>0)*np.clip(1-d/900,0,1)*.22)[...,None];I=I*(1-m)+s*m
            for r,q in((190,.12),(125,.18),(78,.30)):m=(np.clip((r-d)/6,0,1)*q)[...,None];I=I*(1-m)+s*m
            m=np.clip((40-d)/3,0,1)[...,None]*disc;I=I*(1-m)+np.array([255,252,236])*m
        im=Image.fromarray(I.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);r=RS(seed)
        for i in range(k):
            x,y0=r.uniform(0,W),H*r.uniform(*yb);q=r.uniform(.5,1.5)*(.5+(y0/H-.2)*1.3);n_=r.randint(5,9);C=[(x+(j-n_/2)*46*q+r.uniform(-9,9),y0-r.uniform(0,34)*q*(1-abs(j-n_/2)/n_*1.4),r.uniform(26,58)*q*(1.05-abs(j-n_/2)/n_*1.2)) for j in range(n_+1)]
            for dy,col in((7*q,teduh),(-3*q,awan)):
                for a_,b_,c_ in C:
                    c_=c_ if col==teduh else c_*.90;d.ellipse((a_-c_*1.15,b_+dy-c_*.8,a_+c_*1.15,b_+dy+c_*.8),fill=rgb(col))
            d.rounded_rectangle((C[0][0]-20*q,y0+10*q,C[-1][0]+20*q,y0+34*q),16*q,fill=rgb(teduh))
        return np.array(im)
    return tex('sky_'+n,f)
# ---------- living things
_RB={}
def rumput(s,key,pts,h,cols,t,amp=.30,wd=.055,seed=0,dorong=None):
    """tufts of chunky blades; pts (n,3). Only the tips move, a gust passes over them"""
    if key not in _RB:
        r=RS(seed);n=len(pts);k=5;b=np.repeat(np.asarray(pts,float),k,0);N=n*k;a=r.uniform(0,2*np.pi,N);L_=h*r.uniform(.55,1.15,N);b[:,0]+=r.normal(0,.09,N);b[:,2]+=r.normal(0,.09,N);le=r.uniform(.12,.45,N)*L_;C=np.array([rgb(c) for c in cols],float)[r.randint(0,len(cols),n)];C=np.repeat(C,k,0)*r.uniform(.88,1.12,(N,1))
        c0=np.stack([np.cos(a),0*a,np.sin(a)],1);d=np.stack([-np.sin(a),0*a,np.cos(a)],1);C5=np.stack([C*.62,C*.62,C*.9,C*.9,C*1.18],1).reshape(-1,3);I=(np.arange(N)[:,None,None]*5+np.array([[0,1,3],[0,3,2],[2,3,4]])).reshape(-1,3);_RB[key]=(b,L_,le,c0,d,C5,I,N)
    b,L_,le,c0,d,C5,I,N=_RB[key];w=angin(t,b[:,0],b[:,2])*amp+amp*.5;wx=np.stack([w*L_,-.25*np.abs(w)*L_,w*L_*.25],1)
    if dorong is not None:# blast from an impact pushes the blades away
        c,q=dorong;v=b-np.array(c);v[:,1]=0;dd=np.linalg.norm(v,axis=1,keepdims=True)+.3;wx=wx+v/dd*(q*np.exp(-dd/3.2))*L_[:,None]
    W=wd*(L_/h)[:,None]**.5;m=b+np.array([0,1,0])*(L_*.55)[:,None]+d*(le*.4)[:,None]+wx*.38;tp=b+np.array([0,1,0])*L_[:,None]+d*le[:,None]+wx
    P=np.stack([b-c0*W,b+c0*W,m-c0*W*.75,m+c0*W*.75,tp],1).reshape(-1,3);nn=np.tile([.0,1.,.0],(len(P),1));s.add(Raw(P,nn,np.zeros((len(P),2)),C5,I),dict(rough=1,spec=0,two=0,nosh=1))
def kain(s,M,w,h,t,col,ph=0.,fix='top',amp=.16,nx=7,ny=8,tx=None,col2=None,tail=0.):
    """cloth: amplitude grows away from the fixed edge, so the free end follows late"""
    x,y=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny));q=y if fix=='top' else x;p=q*3.4-t*4.3+ph;am=amp*q**1.2*(1+.35*np.sin(t*1.13+ph*2));Z=am*np.sin(p)+am*.4*np.sin(p*1.9+.6)+.12*q*angin(t,ph);X=(x-(.5 if fix=='top' else 0))*w+(am*.35*np.sin(p*.8+1) if fix=='top' else 0);Y=-y*h+(am*.5*np.sin(p*.7) if fix!='top' else 0)
    if tail:Y=Y-np.where(y>.99,tail*h*(1-abs(2*x-1)),0)*(1 if fix=='top' else 0)
    P=np.stack([X,Y,Z],-1);gx=np.gradient(P,axis=1);gy=np.gradient(P,axis=0);N=np.cross(gy,gx);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;C=np.tile(np.array(rgb(col),float),(ny*nx,1))
    if col2:C[(y.reshape(-1)>.74)]=rgb(col2)
    if tx is not None:C[:]=255
    s.add(Raw(P.reshape(-1,3),N.reshape(-1,3),np.stack([x,y],-1).reshape(-1,2),C,grid_idx(nx,ny)),dict(rough=1,spec=0,two=1,**({'tex':tx} if tx is not None else {})),M)
def umbul(s,a,b,n,cols,t,sag=.8,sz=.42,kick=0.):
    """string of pennants; line sways, pennants lag behind it"""
    a,b=np.array(a,float),np.array(b,float);u=np.linspace(0,1,n+1);sw=.12*angin(t,a[0],a[2])+kick;L_=lambda q:a+(b-a)*q[:,None]+np.array([0,-1,0])*(sag*4*q*(1-q))[:,None]+np.array([.3,0,1])*(sw*4*q*(1-q))[:,None]
    s.add(one(tube(L_(np.linspace(0,1,18)),.022,5),'#5a4038'),{**FL,'nosh':1});m=Mesh();d=(b-a)/np.linalg.norm(b-a)
    for i in range(n):
        p=L_(np.array([u[i]+.5/n]))[0];w=.42*angin(t-.18,p[0]*1.7+i*.6,p[2])+kick*2.2;tip=p+np.array([w*.25,-sz*1.25,w*sz])+d*.0;P=np.array([p-d*sz*.46,p+d*sz*.46,tip]);N=np.cross(P[1]-P[0],P[2]-P[0]);N/=np.linalg.norm(N)+1e-9;m.add((P,np.tile(N,(3,1)),np.zeros((3,2)),np.array([[0,1,2]])),None,cols[i%len(cols)])
    s.add(m,dict(rough=1,spec=0,two=1,nosh=1))
def _lamp(c):
    m=Mesh();a=np.linspace(-1.25,1.25,13);m.add(lathe([(math.cos(q)*.36+(.012 if i%2 else 0),math.sin(q)*.34) for i,q in enumerate(a)],18,sharp=60),None,c);return m
def _lampk():
    m=Mesh()
    for y in(-.35,.32):m.add(cyl(.17,.07,.02,14),T(0,y,0),'#3a2a30')
    m.add(tube([(0,.38,0),(0,.62,0)],.02,5),None,'#3a2a30');return m
def lampion(s,M,k,c,a,a2,glow=.9):
    Q=M@R('z',a)@T(0,-.62*k,0)@S(k);inst(s,'lp'+c,lambda:_lamp(c),Q,{'emis':glow});inst(s,'lpk',_lampk,Q);inst(s,'lpt',lambda:one(lathe([(.02,-.52),(.075,-.50),(.05,-.12),(.02,0)],8),'#ffd34a'),Q@T(0,-.35,0)@R('z',a2))
def lampiontali(s,a,b,n,t,cols,sag=.9,k=.9,kick=0.,t0=9e9):
    a,b=np.array(a,float),np.array(b,float);q=np.linspace(0,1,20);p=a+(b-a)*q[:,None];p[:,1]-=sag*4*q*(1-q);s.add(one(tube(p,.03,5),'#4a3438'),{**FL,'nosh':1})
    for i in range(n):
        u=(i+.5)/n;c=a+(b-a)*u;c[1]-=sag*4*u*(1-u);w=9*angin(t,c[0],c[2])+pegas(t,t0+.05*i,22*kick,8,2.2);lampion(s,T(*c),k,cols[i%len(cols)],w,1.8*(9*angin(t-.22,c[0],c[2])+pegas(t-.16,t0+.05*i,22*kick,8,2.2))-w)
def _pohon(seed,c1,c2,tr='#7a4c38'):
    r=RS(seed);m=Mesh();m.add(tube([(0,-.2,0),(.10,.9,.04),(-.06,1.8,0),(.12,2.7,.05)],[.30,.22,.17,.10],9),None,tr)
    for a,l in((40,1.0),(-55,1.1),(150,.9)):q=math.radians(a);m.add(tube([(0,1.6,0),(math.cos(q)*l*.5,2.1,math.sin(q)*l*.5),(math.cos(q)*l,2.7,math.sin(q)*l)],[.11,.08,.05],7),None,tr)
    C1,C2=np.array(rgb(c1),float),np.array(rgb(c2),float)
    for i in range(24):
        a=r.rand()*6.28;q=r.uniform(.15,1.35);y=2.5+r.uniform(-.25,1.35)*(1.3-q*.45);g=sph(r.uniform(.38,.68),12,.82);h=np.clip((g[0][:,1:2]+.4)/1.0+(y-2.4)*.35,0,1);m.add(g,T(math.cos(a)*q,y,math.sin(a)*q),C1+(C2-C1)*h)
    return m
def pohon(s,M,k,t,seed,c1,c2,am=.05,kick=0.):p=M[:3,3];w=am*angin(t,p[0],p[2])+kick;inst(s,f'ph{seed}{c1}',lambda:_pohon(seed,c1,c2),M@S(k)@shear(w,w*.4))
def _bongkah(seed,c1,c2,moss=None,sq=.8):# faceted boulder
    r=RS(seed);P,N,U,I=sph(1,11,sq);d=1+.20*np.sin(P[:,0:1]*3.1+seed)+.14*np.cos(P[:,1:2]*4.3+seed*2+P[:,2:]*2.7);P=P*d;C=np.array(rgb(c1),float)+(np.array(rgb(c2),float)-np.array(rgb(c1),float))*np.clip(P[:,1:2]*.7+.5,0,1)
    if moss:C=np.where((P[:,1:2]>.42*sq),np.array(rgb(moss),float),C)
    m=Mesh();m.add((P,N,U,I),None,C);return m
def bongkah(s,M,k,seed,c1,c2,moss=None):inst(s,f'bk{seed}{c1}{moss}',lambda:_bongkah(seed,c1,c2,moss),M@S(k) if np.isscalar(k) else M@S(*k),{'flat':1})
def _tebing(seed,w,h,d,c1,c2,moss,vine=None):# basalt columns in steps, ledges, moss and vines
    r=RS(seed);m=Mesh();A,B=np.array(rgb(c1),float),np.array(rgb(c2),float);nx=max(3,int(w/1.05))
    for j in range(3):
        for i in range(nx):
            x=(i+.5*(j%2)+.5)/nx*w-w/2;z=(j-1)*d*.34;hh=h*(1-.26*j)*(.72+.28*math.sin(i*1.9+seed)**2+.12*r.rand());R_=w/nx*r.uniform(.60,.78);g=lathe([(R_*1.08,-1),(R_,hh*.42),(R_*.93,hh*.44),(R_*.90,hh-.10),(R_*.72,hh),(0,hh+.02)],6,sharp=10);C=A+(B-A)*np.clip(g[0][:,1:2]/h,0,1)*r.uniform(.8,1.1);m.add(g,T(x,0,-z)@R('y',r.uniform(0,60)),C*r.uniform(.90,1.08))
            if moss and r.rand()<.8:m.add(sph(R_*1.02,12,.30),T(x,hh,-z),shade(moss,r.uniform(.82,1.12)))
            if vine and r.rand()<.55:
                for q in range(3):
                    vx=x+r.uniform(-.4,.4)*R_;l=r.uniform(.8,2.6)
                    m.add(tube([(vx,hh+.05,-z+R_*.86),(vx+.06,hh-l*.5,-z+R_*1.05),(vx-.04,hh-l,-z+R_*1.02)],[.07,.055,.02],5),None,shade(vine,r.uniform(.8,1.15)))
    return m
def tebing2(s,M,seed,w,h,d,c1,c2,moss=None,vine=None):inst(s,f'tb{seed}{c1}{w}{h}',lambda:_tebing(seed,w,h,d,c1,c2,moss,vine),M)
def gunung(s,M,seed,w,h,c1,c2,snow=None,d=16):# ridged far range, fog does the rest
    def f():
        r=RS(seed);ph=r.uniform(0,6,6)
        def hf(x,z):
            q=0
            for i,(fx,a) in enumerate(((.13,1.),(.29,.5),(.61,.24),(1.3,.10))):q=q+a*(1-np.abs(np.sin(x*fx+ph[i]+.35*np.sin(z*.4+i))))
            return q/1.84*h*np.exp(-(z/(d*.30))**2)-.3
        P,N,U,I=plane(w,d,90,16,hf);C=np.array(rgb(c1),float)+(np.array(rgb(c2),float)-np.array(rgb(c1),float))*np.clip(P[:,1:2]/h*1.3,0,1)
        if snow:C=np.where(P[:,1:2]>h*(.60+.05*np.sin(P[:,0:1]*2.3)),np.array(rgb(snow),float),C)
        m=Mesh();m.add((P,N,U,I),None,C);return m
    inst(s,f'gn{seed}{w}{h}{c1}',f,M,{'flat':1})
def _awan(seed,c1,c2):
    r=RS(seed);m=Mesh();A,B=np.array(rgb(c1),float),np.array(rgb(c2),float)
    for i in range(15):
        x=r.uniform(-2.3,2.3);g=sph(r.uniform(.55,1.05)*(1.15-abs(x)*.25),14,.78);y=r.uniform(-.1,.75)*(1.1-abs(x)*.35);h=np.clip((g[0][:,1:2]+y+.5)/1.7,0,1);m.add(g,T(x,y,r.uniform(-.8,.8)),A+(B-A)*h)
    return m
def awan3(s,M,k,seed,c1,c2,e=.30):inst(s,f'aw{seed%5}{c1}{c2}',lambda:_awan(seed%5,c1,c2),M@S(k),{'emis':e,'nosh':1})
def kartu(s,label,h,M,c,c2,polos=0.,emis=.5):# placeholder card, real corner radius and true proportions
    def f(d,im):
        W,H=im.size
        for i in range(-6,16):d.line([(i*90,H),(i*90+H*.7,0)],fill=(*shade(c,1.10),255),width=34)
        d.rounded_rectangle((20,20,W-20,H-20),30,outline=(*rgb(c2),255),width=13);d.rounded_rectangle((48,140,W-48,H-190),20,fill=(*shade(c,.80),255),outline=(*rgb(c2),255),width=6);n=30
        for i in range(n):a=2*math.pi*i/n;b=a+math.pi/n;cx,cy=W/2,H*.47;q=300;d.polygon([(cx,cy),(cx+q*math.cos(a),cy+q*math.sin(a)),(cx+q*math.cos(b),cy+q*math.sin(b))],fill=(*shade(c,1.06),255))
        d.text((W/2,86),'KARD AVENUE',font=font(46),fill=(*rgb(c2),255),anchor='mm');L_=label.split('|')
        for i,l in enumerate(L_):
            k=112
            while font(k).getlength(l)>W-150:k-=2
            d.text((W/2,H*.47+(i-(len(L_)-1)/2)*124),l,font=font(k),fill=(255,255,255,255),anchor='mm',stroke_width=9,stroke_fill=(*shade(c,.35),255))
        d.text((W/2,H-108),'SLOT FOTO KARTU',font=font(42),fill=(*rgb(c2),255),anchor='mm')
    w=h*.716;rr=rrect(w,h,.036*h);t=TX('kt_'+label+c,716,1000,c,f) if not polos else TX('kt_polos',716,1000,'#fbf7ee',lambda d,im:d.rounded_rectangle((20,20,696,980),30,outline=(216,206,190,255),width=10));s.add(one(prism(rr,.03)),{**FL,'tex':t,'emis':emis},M@T(0,0,.012));s.add(one(prism(rr,.05),'#f4efe4'),FL,M@T(0,0,-.045))
def bolt(seed,L_,sp=.9,n=9,r=.09):
    q=RS(seed);x=np.r_[0,np.cumsum(q.uniform(-sp,sp,n-1))*.75];y=-np.linspace(0,L_,n);p=np.c_[x,y,0*x];m=Mesh();m.add(tube(p,np.linspace(r*1.5,r*.4,n),5),None,'#fffbe0')
    for i in(2,4,6):d=q.choice([-1,1]);m.add(tube([p[i],p[i]+[d*.8,-.6,.1],p[i]+[d*1.1,-1.5,.1],p[i]+[d*1.9,-2.1,.1]],[r*.8,r*.6,r*.45,r*.15],5),None,'#fff3a8')
    return m
# ---------- frame: raw light, then rim, beams, haze, bloom
def gambar(s,cam,light,t,foc=None,aper=5,dust=None,rim=None,ray=None,beams=None,bloom=.16,W=720,H=1280,ss=2):
    eye,tgt,fov,roll=cam;K_=.94/(light.get('expo',.62)*.26)
    for i_,(a_,b_,c_) in enumerate(s.it):
        if b_[7]==777.:b_=b_.copy();b_[7]=K_;s.it[i_]=(a_,b_,c_)
    if dust is not None:_d=np.linalg.norm(dust[:,:3]-eye,axis=1);dust=dust[_d>np.maximum(4.2,dust[:,3]*2.2)]
    foc=foc or float(np.linalg.norm(eye-tgt));x,dep=render(s,eye,tgt,fov,W,H,ss,light,foc,aper,maxr=30,roll=roll,dust=dust,raw=True)
    B=basis(eye,tgt,(0,1,0),roll);f=H*.5/math.tan(math.radians(fov/2));pr=lambda p:(lambda v:(W/2+f*v[0]/v[2],H/2-f*v[1]/v[2],v[2]))(B@(np.asarray(p,float)-eye));k=H/1920
    if rim:# bright edge on near forms, on the light side only
        c,dx,dy,lim=rim;d=np.minimum(dep,200.);A=np.zeros_like(d)
        for q in(3.4,):ox,oy=dx*q*k,dy*q*k;D=cv2.warpAffine(d,np.float32([[1,0,-ox],[0,1,-oy]]),(W,H),borderMode=cv2.BORDER_REPLICATE);A+=.62*np.clip((D-d-1.6)/2.,0,1)
        A*=np.clip((lim-d)/4,0,1)*np.clip((d-4.5)/2.5,0,1);A=cv2.GaussianBlur(A,(0,0),.8);x+=A[...,None]*np.array(c,np.float32)
    if ray:# beams: sky light smeared away from the sun, blocked by whatever stands before it
        c,sp,g,R0=ray;sx,sy,sz=pr(sp)
        if sz>0:
            w,h=W//4,H//4;m=cv2.resize((dep>90).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);cx,cy=sx/4,sy/4;q=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*(R0*h)**2));m*=q
            for i in range(5):z=1+.42*.5**i;m=.5*(m+cv2.warpAffine(m,np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]),(w,h),borderMode=cv2.BORDER_REPLICATE))
            x+=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(W,H))[...,None]*np.array(c,np.float32)*g
    if beams:# light shafts as real slabs in the room
        w,h=W//2,H//2
        for q,c in beams:
            P=[pr(p) for p in q]
            if min(p[2] for p in P)<.2:continue
            m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[np.int32([[p[0]/2,p[1]/2] for p in P])],1.);m=cv2.GaussianBlur(m,(0,0),7*H/960);z=np.mean([p[2] for p in P]);dd=cv2.resize(dep,(w,h),interpolation=0);m*=np.clip((dd-z)/2.5+.5,0,1);x+=cv2.resize(m,(W,H))[...,None]*np.array(c,np.float32)
    return finish(x,light.get('sat',1.),bloom),dep
def gerakblur(im,dep,c0,c1,H,sh=.42):# camera motion blur from depth
    h,w=dep.shape;q=4;d=np.minimum(cv2.resize(dep,(w//q,h//q),interpolation=0),300.);yy,xx=np.mgrid[0:h//q,0:w//q].astype(np.float32);f=h*.5/math.tan(math.radians(c0[2]/2));B=basis(c0[0],c0[1],(0,1,0),c0[3]);X=(xx*q+q/2-w/2)/f*d;Y=(h/2-yy*q-q/2)/f*d;P=np.stack([X,Y,d],-1)@B+c0[0];B1=basis(c1[0],c1[1],(0,1,0),c1[3]);v=(P-c1[0])@B1.T;f1=h*.5/math.tan(math.radians(c1[2]/2));z=np.maximum(v[...,2],.3);u=(w/2+f1*v[...,0]/z)-(xx*q+q/2);e=(h/2-f1*v[...,1]/z)-(yy*q+q/2);V=np.stack([u,e],-1)*sh;L_=np.linalg.norm(V,axis=-1,keepdims=True);V*=np.minimum(1,46/(L_+1e-6))
    if L_.max()*1<1.2:return im
    V=cv2.resize(cv2.GaussianBlur(V.astype(np.float32),(0,0),2),(w,h));yy,xx=np.mgrid[0:h,0:w].astype(np.float32);o=np.zeros((h,w,3),np.uint16)
    for i in range(8):a=(i+.5)/8-.5;o+=cv2.remap(im,xx+V[...,0]*a,yy+V[...,1]*a,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return (o//8).astype(np.uint8)
def debu(n,seed,box_,t,col,r=.02,v=(.2,.12,.1),flick=1.):# slow floating motes
    q=RS(seed);p=q.uniform(0,1,(n,3));lo,hi=np.array(box_[0],float),np.array(box_[1],float);w=q.uniform(.5,1.5,(n,1));p=(p+np.array(v)*t*w/(hi-lo))%1;p=lo+p*(hi-lo);p[:,0]+=.25*np.sin(t*1.3+np.arange(n));f=.6+.4*np.sin(t*3+np.arange(n)*1.7)*flick;return np.c_[p,r*q.uniform(.6,1.6,n),np.array(col)*f[:,None]]
def kabut(n,seed,box_,t,col,r=2.2,v=.35):# drifting mist banks
    q=RS(seed);lo,hi=np.array(box_[0],float),np.array(box_[1],float);p=lo+q.uniform(0,1,(n,3))*(hi-lo);p[:,0]=lo[0]+(p[:,0]-lo[0]+v*t*q.uniform(.4,1.3,n))%(hi[0]-lo[0]);return np.c_[p,r*q.uniform(.6,1.5,n),np.tile(col,(n,1))]
def ledak(t,t0,n,seed,c,cols,v=5.,g=9.,r=.10,up=1.,life=1.3):# burst thrown out on impact
    if not t0<t<t0+life:return None
    q=RS(seed);u=t-t0;a=q.uniform(0,6.28,n);sp=v*q.uniform(.35,1,n);vy=v*up*q.uniform(.4,1.15,n);m=Mesh()
    for i in range(n):
        y=c[1]+vy[i]*u-g*u*u/2
        if y<c[1]-.3:continue
        m.add(sph(r*q.uniform(.5,1.4)*(1-u/life*.6),8),T(c[0]+math.cos(a[i])*sp[i]*u,y,c[2]-.35-abs(math.sin(a[i]))*sp[i]*u*.7),cols[i%len(cols)])
    return m if m.k else None
