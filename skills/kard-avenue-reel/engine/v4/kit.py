import cv2
import ctypes as ct, numpy as np, cv2, os, math
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(2)
from paths import *; A=ASSETS; K=KIT
L=ct.CDLL(HERE+'/r3.so'); L.ctx_new.restype=ct.c_void_p; L.style.argtypes=[ct.c_float,ct.c_float]
fp=ct.POINTER(ct.c_float); ip=ct.POINTER(ct.c_int); bp=ct.POINTER(ct.c_uint8)
def F(a): return a.ctypes.data_as(fp)
def f32(a): return np.ascontiguousarray(a,np.float32)
class Pm(ct.Structure):
    _fields_=[(k,ct.c_float*3) for k in 'kd kc sky gnd rd rc fog'.split()]+[(k,ct.c_float) for k in 'fogd fog0 ao aor expo shsoft shbias envk'.split()]+[('box',ct.c_float*32),('nb',ct.c_int),('np',ct.c_int),('pl',ct.c_float*96),('bg0',ct.c_float*3),('bg1',ct.c_float*3),('bgtex',ct.c_int),('bgsc',ct.c_float),('bgu',ct.c_float),('bgv',ct.c_float),('bggain',ct.c_float),('stipk',ct.c_float),('gobo',ct.c_float),('gobos',ct.c_float),('time',ct.c_float),('caust',ct.c_float)]
_tx={}; 
def tex(name,img=None):
    """register RGBA uint8; returns slot"""
    if name in _tx: return _tx[name]
    if callable(img): img=img()
    if img.ndim==2: img=np.dstack([img]*3)
    if img.shape[2]==3: img=np.dstack([img,np.full(img.shape[:2],255,np.uint8)])
    img=np.ascontiguousarray(img,np.uint8); i=len(_tx); L.tex_set(i,img.shape[1],img.shape[0],img.ctypes.data_as(bp)); _tx[name]=i; return i
def cr2(a,b): return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def norm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def T(x=0,y=0,z=0): m=np.eye(4); m[:3,3]=(x,y,z); return m
def S(x,y=None,z=None): return np.diag([x,x if y is None else y,x if z is None else z,1.])
def R(ax,deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a); m=np.eye(4); i,j={'x':(1,2),'y':(2,0),'z':(0,1)}[ax]; m[i,i]=c;m[j,j]=c;m[i,j]=-s;m[j,i]=s; return m
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
class Mesh:
    def __init__(s): s.p=[];s.n=[];s.u=[];s.c=[];s.i=[];s.k=0;s._f=None
    def add(s,g,M=None,col=(200,200,200),jit=0,rng=None):
        P,N,U,I=g; P=np.asarray(P,float);N=np.asarray(N,float)
        if M is not None:
            P=P@M[:3,:3].T+M[:3,3]; N=N@np.linalg.inv(M[:3,:3]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
            if np.linalg.det(M[:3,:3])<0: I=np.asarray(I)[:,::-1]
        if isinstance(col,str): col=rgb(col)
        C=np.broadcast_to(np.asarray(col,float),(len(P),3)).copy()
        if jit: C=np.clip(C*(1+(rng or np.random).uniform(-jit,jit)),0,255)
        s.p.append(P);s.n.append(N);s.u.append(U);s.c.append(C);s.i.append(np.asarray(I)+s.k);s.k+=len(P);s._f=None;return s
    def merge(s,o,M=None):
        P,N,U,C,I=o.f(); 
        if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@np.linalg.inv(M[:3,:3])
        s.p.append(P);s.n.append(N);s.u.append(U);s.c.append(C.astype(float));s.i.append(I+s.k);s.k+=len(P);s._f=None;return s
    def f(s):
        if s._f is None: s._f=(f32(np.concatenate(s.p)),f32(np.concatenate(s.n)),f32(np.concatenate(s.u)),np.ascontiguousarray(np.clip(np.concatenate(s.c),0,255),np.uint8),np.ascontiguousarray(np.concatenate(s.i),np.int32))
        return s._f
def grid_idx(nu,nv,wrap=False):
    I=[];
    a=np.arange((nu-1)*(nv-1)).reshape(nv-1,nu-1); y,x=np.mgrid[0:nv-1,0:nu-1]; q=y*nu+x
    return np.concatenate([np.stack([q,q+1,q+nu+1],-1).reshape(-1,3),np.stack([q,q+nu+1,q+nu],-1).reshape(-1,3)])
def box(w,h,d,r=.05,k=2):
    H=np.array([w,h,d])/2; r=min(r,H.min()*.99); P=[];N=[];U=[];I=[];b=0
    fr=np.linspace(0,1,k+1); fr=1-np.cos(fr*np.pi/2)
    for ax in range(3):
        a1,a2=(ax+1)%3,(ax+2)%3
        l=lambda a: np.concatenate([-H[a]+r*fr,(H[a]-r*fr)[::-1]])
        for sg in (-1,1):
            g1,g2=np.meshgrid(l(a1),l(a2)); p=np.zeros(g1.shape+(3,)); p[...,ax]=sg*H[ax];p[...,a1]=g1;p[...,a2]=g2; p=p.reshape(-1,3)
            inn=np.clip(p,-(H-r),H-r); n=p-inn; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; P.append(inn+n*r);N.append(n);U.append(np.stack([(p[:,a1]/(2*H[a1])+.5),(.5-p[:,a2]/(2*H[a2]))],1) if ax==2 else np.stack([p[:,a1],p[:,a2]],1)*.1+.5)
            i=grid_idx(g1.shape[1],g1.shape[0]); I.append((i if sg>0 else i[:,::-1])+b); b+=len(p)
    return np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(I)
def lathe(prof,seg=40,sharp=35,sweep=360):
    """profile [(r,y)..] bottom->top outside"""
    pr=np.asarray(prof,float); d=np.diff(pr,axis=0); nn=np.stack([d[:,1],-d[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
    pts=[];ns=[];brk=[]
    for i in range(len(pr)):
        a=nn[i-1] if i>0 else None; b=nn[i] if i<len(nn) else None
        if a is None: pts.append(pr[i]);ns.append(b)
        elif b is None: pts.append(pr[i]);ns.append(a)
        elif a@b>math.cos(math.radians(sharp)): pts.append(pr[i]);ns.append((a+b)/np.linalg.norm(a+b))
        else: pts.append(pr[i]);ns.append(a);brk.append(len(pts)-1);pts.append(pr[i]);ns.append(b)
    pts=np.array(pts);ns=np.array(ns); th=np.radians(np.linspace(0,sweep,seg+1)); c,s=np.cos(th),np.sin(th); m=len(pts)
    P=np.stack([pts[:,0:1]*c,np.repeat(pts[:,1:2],seg+1,1),pts[:,0:1]*s],-1).reshape(-1,3); N=np.stack([ns[:,0:1]*c,np.repeat(ns[:,1:2],seg+1,1),ns[:,0:1]*s],-1).reshape(-1,3)
    v=np.cumsum(np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1)]); v/=v[-1]+1e-9
    U=np.stack([np.tile(np.linspace(0,1,seg+1),m),1-np.repeat(v,seg+1)],1); I=grid_idx(seg+1,m)
    keep=~np.isin(I.min(1)//(seg+1),brk); return P,N,U,I[keep]
def cyl(r,h,b=.03,seg=32,r2=None):
    r2=r if r2 is None else r2; b=min(b,h*.45,r*.45,r2*.45 if r2>0 else 9)
    return lathe([(0,0),(r-b,0),(r-b*.3,b*.3),(r,b),(r2,h-b),(r2-b*.3,h-b*.3),(r2-b,h),(0,h)],seg,sharp=50)
def sph(r=1,seg=24,sy=1): 
    a=np.linspace(-np.pi/2,np.pi/2,seg//2+1); return lathe(np.stack([np.cos(a)*r,np.sin(a)*r*sy],1),seg,sharp=80)
def torus(Rr,r,seg=48,s2=12,sweep=360):
    a=np.linspace(0,2*np.pi,s2+1); g=lathe(np.stack([Rr+np.cos(a)*r,np.sin(a)*r],1),seg,sharp=80,sweep=sweep); return g
def tube(path,r,seg=10,cap=True):
    p=np.asarray(path,float); n=len(p); r=np.broadcast_to(np.asarray(r,float),(n,)); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9
    u=np.cross(t[0],[0,1,0] if abs(t[0][1])<.9 else [1,0,0]); u/=np.linalg.norm(u); P=[];N=[]; a=np.linspace(0,2*np.pi,seg+1)
    for i in range(n):
        u=u-t[i]*(u@t[i]); u/=np.linalg.norm(u)+1e-9; w=np.cross(t[i],u); nn=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w; P.append(p[i]+nn*r[i]);N.append(nn)
    if cap:
        P=[np.repeat(p[:1],seg+1,0)]+P+[np.repeat(p[-1:],seg+1,0)];N=[np.repeat(-t[:1],seg+1,0)]+N+[np.repeat(t[-1:],seg+1,0)]
    m=len(P); U=np.stack([np.tile(np.linspace(0,1,seg+1),m),np.repeat(np.linspace(0,1,m),seg+1)],1); return np.concatenate(P),np.concatenate(N),U,grid_idx(seg+1,m)
def plane(w,d,nx=2,ny=2,hf=None,uv=1.):
    """xz plane, y up"""
    x,z=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-d/2,d/2,ny)); y=np.zeros_like(x) if hf is None else hf(x,z)
    P=np.stack([x,y,z],-1); 
    if hf is None: N=np.broadcast_to([0,1.,0],P.shape)
    else:
        gx=np.gradient(y,axis=1)/(w/(nx-1)); gz=np.gradient(y,axis=0)/(d/(ny-1)); N=np.stack([-gx,np.ones_like(gx),-gz],-1); N=N/np.linalg.norm(N,axis=-1,keepdims=True)
    U=np.stack([(x/w+.5)*uv,(z/d+.5)*uv*(d/w)],-1); return P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),grid_idx(nx,ny)[:,::-1]
def prism(poly,h,b=0.0,holes=()):
    """extrude xy polygon along +z by h, optional bevel"""
    import mapbox_earcut as E
    rings=[np.asarray(poly,float)]+[np.asarray(q,float) for q in holes]; V2=np.concatenate(rings); ends=np.cumsum([len(q) for q in rings]).astype(np.uint32)
    tri=E.triangulate_float64(V2,ends).reshape(-1,3); a=V2[tri]; ar=cr2(a[:,1]-a[:,0],a[:,2]-a[:,0]); tri[ar<0]=tri[ar<0][:,::-1]
    lo,hi=V2.min(0),V2.max(0); uv=(V2-lo)/(hi-lo+1e-9); uv[:,1]=1-uv[:,1]; n=len(V2)
    P=[np.c_[V2,np.full(n,h)],np.c_[V2,np.zeros(n)]];N=[np.tile([0,0,1.],(n,1)),np.tile([0,0,-1.],(n,1))];U=[uv,uv];I=[tri,tri[:,::-1]+n];k=2*n
    for q in rings:
        s=np.sum(cr2(q,np.roll(q,-1,0))); 
        if (q is rings[0])==(s<0): q=q[::-1]
        for a_,b_ in zip(q,np.roll(q,-1,0)):
            d=b_-a_; nn=np.array([d[1],-d[0],0])/(np.linalg.norm(d)+1e-12)
            P.append(np.array([[*a_,0],[*b_,0],[*b_,h],[*a_,h]]));N.append(np.tile(nn,(4,1)));U.append(np.full((4,2),.5));I.append(np.array([[0,1,2],[0,2,3]])+k);k+=4
    return np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(I)
def rrect(w,h,r,k=7):
    o=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for a in np.radians(np.linspace(a0,a0+90,k)): o.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return np.array(o)
def font(sz,w='UltraBold'): return ImageFont.truetype(f'{K}/engine/fonts/Telegraf-{w}.otf',sz)
def text3d(s,size,h,fnt=None):
    """extruded text centred at origin; size = cap height-ish units"""
    f=fnt or font(220); bb=f.getbbox(s); im=Image.new('L',(bb[2]-bb[0]+40,bb[3]-bb[1]+40)); ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),s,font=f,fill=255); a=np.array(im)
    cs,hi=cv2.findContours((a>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); M=Mesh(); k=size/(bb[3]-bb[1]); H_,W_=a.shape
    def q(c): c=cv2.approxPolyDP(c,.9,True)[:,0].astype(float); return np.c_[(c[:,0]-W_/2)*k,(H_/2-c[:,1])*k]
    for i,c in enumerate(cs):
        if hi[0][i][3]>=0 or len(c)<6: continue
        hs=[];j=hi[0][i][2]
        while j>=0:
            if len(cs[j])>6: hs.append(q(cs[j]))
            j=hi[0][j][0]
        M.add(prism(q(c),h,holes=hs))
    P,N,U,C,I=M.f(); return P,N,U,I
MAT=dict(tint=1.,tex=-1,metal=0,rough=.5,spec=.5,emis=0,stip=0,sts=2.,bump=0,bs=8.,sss=0,two=0,uvs=1.,ior=0,lens=0,flat=0,nosh=0,hb=0)
def mat(**k):
    m={**MAT,**k}; t=m['tint']; t=(t,)*3 if np.isscalar(t) else t
    return f32([*t,m['tex'],m['metal'],m['rough'],m['spec'],m['emis'],m['stip'],m['sts'],m['bump'],m['bs'],m['sss'],m['two'],m['uvs'],m['ior'],m['lens'],m['flat'],m['nosh'],m['hb']])
_ctx={}
def ctx(tag,w,h):
    if (tag,w,h) not in _ctx: _ctx[(tag,w,h)]=ct.c_void_p(L.ctx_new(w,h))
    return _ctx[(tag,w,h)]
def basis(eye,tgt,up=(0,1,0),roll=0):
    f=norm(np.subtract(tgt,eye)); r=np.cross(f,up); r=norm(r); u=np.cross(r,f)
    if roll: a=math.radians(roll); r,u=r*math.cos(a)+u*math.sin(a),u*math.cos(a)-r*math.sin(a)
    return np.stack([r,u,f])
LIGHT=dict(key=(-.5,.8,.5),kc=(1.9,1.8,1.65),sky=(.55,.62,.75),gnd=(.30,.27,.24),rim=(.4,.3,-.8),rc=(.5,.55,.7),fog=(.5,.55,.6),fogd=0,fog0=10,ao=1.1,aor=.5,expo=.62,soft=26,bias=.03,envk=2.,boxes=[(-.5,.75,.3,.8,2.2,1.,.05),(.8,.35,.3,.9,1.2,.98,.04)],pts=[],bg0=(.2,.2,.22),bg1=(.4,.45,.5),bgtex=-1,bgsc=.3,bgu=.5,bgv=0,bggain=1.,sat=1.06,gobo=0,gobos=.3,time=0,caust=0,center=(0,0,0),rad=12,shres=2048)
class Scene:
    def __init__(s): s.it=[];s.gl=[];s.db=[]
    def add(s,m,mt=None,M=None): s.it.append((m,mat(**(mt or {})),f32((np.eye(4) if M is None else M)[:3]))); return s
    def glass(s,m,mt=None,M=None): s.gl.append((m,mat(**{**dict(spec=1.),**(mt or {})}),f32((np.eye(4) if M is None else M)[:3]))); return s
    def dabs(s,E,C,mt=None): s.db.append((f32(E),np.ascontiguousarray(np.clip(C,0,255),np.uint8),mat(**(mt or dict(rough=.35,spec=.5))))); return s
def _draw(c,s,dep):
    for m,mt,M in (s.it if dep else s.it[::-1]):
        if dep and mt[18]>.5: continue
        P,N,U,C,I=m.f(); L.mesh(c,len(P),F(P),F(N),F(U),C.ctypes.data_as(bp),len(I),I.ctypes.data_as(ip),F(M),F(mt),dep)
    for E,C,mt in s.db:
        if len(E): L.dabs_(c,len(E),F(E),C.ctypes.data_as(bp),F(mt),dep)
INK=dict(w=3.0,far=60.,col=(.030,.022,.026),a=.92)
_MIR=[None]
def render(s,eye,tgt,fov=30,W=1080,H=1920,ss=1,light=None,foc=None,aper=0,maxr=26,up=(0,1,0),roll=0,dust=None,raw=False):
    """aper: coc px (at 1920h) = aper*|z-foc|/z"""
    l={**LIGHT,**(light or {})}; L.style(l.get('toon',1.),l.get('hatch',0.)); c=ctx('m',W*ss,H*ss); B=f32(basis(eye,tgt,up,roll)); f=H*ss*.5/math.tan(math.radians(fov/2)); e=f32(eye)
    L.begin(c,F(B),F(e),ct.c_float(f),0); _draw(c,s,0)
    q=l['shres']; sh=ctx('s',q,q); kd=norm(l['key']); cen=np.array(l['center'],float); rad=l['rad']; se=cen+kd*rad*3; SB=f32(basis(se,cen,(0,1,0) if abs(kd[1])<.97 else (0,0,1)))
    L.begin(sh,F(SB),F(f32(se)),ct.c_float(q/2/rad),1); _draw(sh,s,1)
    g=None
    if s.gl:
        g=ctx('g',W*ss,H*ss); L.begin(g,F(B),F(e),ct.c_float(f),0)
        for m,mt,M in s.gl: P,N,U,C,I=m.f(); L.mesh(g,len(P),F(P),F(N),F(U),C.ctypes.data_as(bp),len(I),I.ctypes.data_as(ip),F(M),F(mt),0)
    p=Pm(); st=lambda n,v:setattr(p,n,(ct.c_float*3)(*v))
    st('kd',kd);st('kc',l['kc']);st('sky',l['sky']);st('gnd',l['gnd']);st('rd',norm(l['rim']));st('rc',l['rc']);st('fog',l['fog']);st('bg0',l['bg0']);st('bg1',l['bg1'])
    for a,b in dict(fogd='fogd',fog0='fog0',ao='ao',aor='aor',expo='expo',shsoft='soft',shbias='bias',bgsc='bgsc',bgu='bgu',bgv='bgv',bggain='bggain',gobo='gobo',gobos='gobos',time='time',caust='caust').items(): setattr(p,a,l[b])
    p.shsoft=l['soft']*q/2048; p.envk=l['envk']*q/2/rad*.12/ max(p.shsoft,1)*10
    p.bgtex=l['bgtex']
    for i,b in enumerate(l['boxes'][:4]):
        d=norm(b[:3]); p.box[i*8:i*8+8]=[*d,b[3],b[4],b[5],b[6],1.]
    p.nb=min(4,len(l['boxes']))
    for i,b in enumerate(l['pts'][:12]): p.pl[i*8:i*8+8]=[*b[:7],0]
    p.np=min(12,len(l['pts']))
    rgbf=np.zeros((H,W,3),np.float32); dep=np.zeros((H,W),np.float32); L.resolve(c,sh,g,ct.byref(p),ss,F(rgbf),F(dep))
    rt_=l.get('rt')
    if rt_ is not None:
        L.rt_begin(); i_=0
        for m,mt,M in s.it[::-1]:
            i_+=1
            if i_>4090: break
            P_,N_,U_,C_,I_=m.f()
            if len(I_): L.rt_mesh(c,i_,len(P_),F(P_),F(N_),F(U_),C_.ctypes.data_as(bp),len(I_),I_.ctypes.data_as(ip),F(M))
        L.rt_build()
        if rt_.get('gi',.9)>0: L.rt_gi(c,sh,ct.byref(p),ss,4,rt_.get('n',12),ct.c_float(rt_.get('d',9.)),ct.c_float(rt_.get('gi',.9)),ct.c_float(rt_.get('ao',.45)),F(rgbf))
        L.rt_refl(c,sh,ct.byref(p),ss,ct.c_float(rt_.get('k',1.)),ct.c_float(l['mirror'].get('y',0.) if l.get('mirror') else -1e9),F(rgbf))
    vl=l.get('vol')
    if vl:
        fv=4; vw,vh=W//fv,H//fv; vb=np.zeros((vh,vw),np.float32); L.vol(c,sh,ss,fv,vl.get('n',28),ct.c_float(vl.get('maxd',80.)),ct.c_float(l['bias']),ct.c_float(vl.get('gs',.22)),ct.c_float(vl.get('t',0.)),ct.c_float(vl.get('g0',.46)),F(vb))
        vb=cv2.GaussianBlur(vb,(0,0),1.1); vb=cv2.resize(vb,(W,H),interpolation=cv2.INTER_LINEAR)
        # phase: forward scattering toward the key light, plus a flat floor of haze
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dvx=(xx+.5-W/2)/(f/ss); dvy=(H/2-yy-.5)/(f/ss); Bm=np.array(B,float).reshape(3,3)
        dwx=Bm[0,0]*dvx+Bm[1,0]*dvy+Bm[2,0]; dwy=Bm[0,1]*dvx+Bm[1,1]*dvy+Bm[2,1]; dwz=Bm[0,2]*dvx+Bm[1,2]*dvy+Bm[2,2]; nn=np.sqrt(dwx**2+dwy**2+dwz**2)
        cs=-(dwx*kd[0]+dwy*kd[1]+dwz*kd[2])/nn; g_=vl.get('g',.55); ph=(1-g_*g_)/(1+g_*g_-2*g_*cs)**1.5*.18+.12
        rgbf+=(vb*ph*vl.get('k',.012))[...,None]*np.array(vl.get('col',l['kc']),np.float32)*l['expo']
    ik=l.get('ink',INK)
    if ik:
        im=np.zeros((H,W),np.float32); L.ink(c,ss,ct.c_float(ik['w']*H/1920),ct.c_float(ik['far']),F(im)); im=(im*ik['a'])[...,None]; rgbf*=1-im; rgbf+=im*np.array(ik['col'],np.float32)
    if l.get('mirror') and _MIR[0]: rgbf=_MIR[0](s,eye,tgt,fov,W,H,up,roll,l,rgbf,dep)
    foc=foc if foc is not None else float(np.linalg.norm(np.subtract(tgt,eye)))
    kf=H/1920
    if dust is not None and len(dust):
        # dust: n x 7 world pos, radius world, rgb
        d=np.asarray(dust,float); v=(d[:,:3]-np.array(eye))@B.T; ok=v[:,2]>.02; d=d[ok];v=v[ok]; ff=H*.5/math.tan(math.radians(fov/2)); z=v[:,2]
        coc=np.minimum(abs(aper*(z-foc)/z)*kf,maxr*2.2*kf); r=d[:,3]*ff/z+coc+.6; r0=np.maximum(d[:,3]*ff/z,.6); g_=np.minimum(1,(r0/r)**1.35)
        D=f32(np.c_[W/2+ff*v[:,0]/z,H/2-ff*v[:,1]/z,z,r,d[:,4:7]*g_[:,None],np.where(d[:,3]>.8,1.1,np.where(coc>2.5*kf,0,.6))])
    if aper: L.dof(W,H,F(rgbf),F(dep),ct.c_float(foc),ct.c_float(aper*kf),ct.c_float(maxr*kf))
    if dust is not None and len(dust): L.discs(W,H,F(rgbf),F(dep),len(D),F(D))
    if raw: return rgbf,dep
    return finish(rgbf,l['sat'])
def finish(x,sat=1.06,bloom=.10):
    H,W=x.shape[:2]; q=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); q=np.maximum(q-.75,0); q=np.minimum(q,2.5); b=cv2.GaussianBlur(q,(0,0),W/160)+.6*cv2.GaussianBlur(q,(0,0),W/45); x+=cv2.resize(b,(W,H))*bloom*2
    x=np.ascontiguousarray(x,np.float32); o=np.zeros((H,W,3),np.uint8); L.tonemap(W*H,F(x),o.ctypes.data_as(bp),ct.c_float(sat)); return o
# ---------- art
_art={}
FILES=dict(pika='pikachu-30th-celebration-30c-038.jpg',luna='sv3_92.png',sol='sv3_93.png',machoke='sv3pt5_177.png',dottler='sv4_184.png',salv='sv5_212.png',pin='pincurchin-delta-reign-dlr-109.jpg',ninjask='me1_137.png',wug='sv4pt5_224.png',shed='me1_144.png',slow='sv7_58.png',feebas='sv4_35.png',xatu='sv4_72.png',drampa='sv9_130.png',applin='sv10_16.png',sandy='sv8pt5_159.png',bram='sv5_20.png',varoom='sv4pt5_64.png',stun='stunfisk-ascended-heroes-asc-062.jpg',bgh='pk_brambleghast.jpg',crus='pk_crustle.jpg',dart='pk_dartrix.png',dweb='pk_dwebble.jpg',exeg='pk_exeggcute.jpg',noct='pk_noctowl.jpg',para='pk_parasect.jpg',sshr='pk_sandshrew.png',scra='pk_scrafty.jpg',toed='sv7_17.png')
def art(n):
    if n not in _art: _art[n]=np.array(Image.open(A+FILES[n]).convert('RGB'))
    return _art[n]
CW,CH=6.3,8.8
def cardtex(n): return tex('card_'+n,lambda:art(n))
def cardmesh(th=.035,r=.30):
    m=Mesh(); g=prism(rrect(CW,CH,r),th); m.add(g,T(0,0,-th/2),(255,255,255)); return m
_cm={}
def add_card(sc,n,M=None,back=False,mt=None):
    """front textured prism; edges sample card border colour (uv .5 for sides -> dark), so draw side strip separately"""
    if 'f' not in _cm:
        rr=rrect(CW,CH,.30); P,N,U,I=prism(rr,.0001); k=len(rr); sel=I[(I<k).all(1)]; m=Mesh(); m.add((P[:k],N[:k],U[:k],sel),T(0,0,.018),(255,255,255)); _cm['f']=m
        s=Mesh(); P,N,U,I=prism(rr,.036); s.add((P,N,U,I[(I>=k).all(1)]),T(0,0,-.0181),(205,203,198)); _cm['s']=s
    M=np.eye(4) if M is None else M
    sc.add(_cm['f'],{**dict(tex=cardtex(n),rough=.32,spec=.35),**(mt or {})},M); sc.add(_cm['s'],dict(rough=.7),M)
def art_dabs(n,box_,step=3.0,ground=True,hz=1.0,seed=1,dots=True,minC=14):
    """box_ in card px (x0,y0,x1,y1) -> E (n,12) local card units centred on the card, z=0 on the card face; colours"""
    im=art(n); H0,W0=im.shape[:2]; px=CW/W0; x0,y0,x1,y1=box_; rng=np.random.default_rng(seed)
    a=im[y0:y1,x0:x1]; h,w=a.shape[:2]; base=cv2.medianBlur(a,5); lab=cv2.cvtColor(a,cv2.COLOR_RGB2LAB).astype(np.float32); lb=cv2.cvtColor(cv2.medianBlur(a,7),cv2.COLOR_RGB2LAB).astype(np.float32)
    g=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32),(0,0),2.2); gx=cv2.Sobel(g,cv2.CV_32F,1,0);gy=cv2.Sobel(g,cv2.CV_32F,0,1)
    J=[cv2.GaussianBlur(q,(0,0),3) for q in (gx*gx,gx*gy,gy*gy)]; ori=.5*np.arctan2(2*J[1],J[0]-J[2])+np.pi/2
    X=[];
    if ground:
        gy_,gx_=np.mgrid[0:h/step,0:w/step]; cx=(gx_+.5*(gy_.astype(int)%2)).ravel()*step+rng.uniform(-.28,.28,gx_.size)*step; cy=gy_.ravel()*step+rng.uniform(-.28,.28,gx_.size)*step
        ok=(cx>=0)&(cx<w-1)&(cy>=0)&(cy<h-1); cx,cy=cx[ok],cy[ok]; ix,iy=cx.astype(int),cy.astype(int); th=ori[iy,ix]+rng.normal(0,.35,len(cx)); s=step*rng.uniform(.58,.74,len(cx))
        X.append((cx,cy,th,s*1.22,s*.86,np.full(len(cx),.62*step*.42),rng.uniform(-.12,.12,len(cx)),base[iy,ix]*rng.uniform(.94,1.06,(len(cx),1))))
    if dots:
        d=lab-lb; m=np.abs(d[...,0])*.9+np.abs(d[...,1])+np.abs(d[...,2]); sg=d[...,0]+.3*d[...,2]
        for side in (sg>=0,sg<0):
            mk=((m>minC)&side).astype(np.uint8); nl,lbl,st,cen=cv2.connectedComponentsWithStats(mk,connectivity=4)
            ys,xs=np.nonzero(lbl); l=lbl[ys,xs]; area=np.bincount(l,minlength=nl).astype(float); 
            mx=np.bincount(l,xs,nl)/np.maximum(area,1);my=np.bincount(l,ys,nl)/np.maximum(area,1); dx=xs-mx[l];dy=ys-my[l]
            xx=np.bincount(l,dx*dx,nl)/np.maximum(area,1)+.08;yy=np.bincount(l,dy*dy,nl)/np.maximum(area,1)+.08;xy=np.bincount(l,dx*dy,nl)/np.maximum(area,1)
            t=.5*np.arctan2(2*xy,xx-yy); q=np.sqrt((xx-yy)**2/4+xy**2); l1=np.sqrt((xx+yy)/2+q);l2=np.sqrt(np.maximum((xx+yy)/2-q,.05))
            wt=m[ys,xs]**2; cw=np.bincount(l,wt,nl)+1e-9; col=np.stack([np.bincount(l,wt*a[ys,xs,k],nl)/cw for k in range(3)],1)
            ok=(area>=3)&(area<=70)&(np.arange(nl)>0); 
            X.append((mx[ok],my[ok],t[ok],np.minimum(l1[ok]*1.9,5),np.minimum(l2[ok]*1.9,2.6),.55+.35*np.minimum(l2[ok],2),np.full(ok.sum(),.55*step*.42),col[ok]))
            big=(area>70); mk2=big[lbl]&(lbl>0); yy_,xx_=np.nonzero(mk2)
            if len(xx_):
                pick=rng.random(len(xx_))<.22; bx,by=xx_[pick].astype(float),yy_[pick].astype(float); X.append((bx,by,ori[yy_[pick],xx_[pick]],np.full(len(bx),2.0),np.full(len(bx),1.25),np.full(len(bx),.8),np.full(len(bx),.5*step*.42),a[yy_[pick],xx_[pick]].astype(float)))
    cx,cy,th,ra,rb,rc,z,col=[np.concatenate(q) for q in zip(*X)]
    E=np.zeros((len(cx),12)); E[:,0]=(cx+.5+x0-W0/2)*px; E[:,1]=(H0/2-(cy+.5+y0))*px*(CH/H0)/(px) if False else (H0/2-(cy+.5+y0))*(CH/H0); E[:,2]=z*px*hz
    c,s_=np.cos(th),-np.sin(th); E[:,3]=c*ra*px;E[:,4]=s_*ra*px;E[:,6]=-s_*rb*px;E[:,7]=c*rb*px;E[:,11]=rc*px*hz
    return E,col
def xf(E,M):
    o=np.empty_like(E); o[:,:3]=E[:,:3]@M[:3,:3].T+M[:3,3]
    for k in (3,6,9): o[:,k:k+3]=E[:,k:k+3]@M[:3,:3].T
    return o
def save(a,f,q=92): Image.fromarray(a).save(f,quality=q)

# ---------- flat gouache paint version of the art
_pt={}
def paint(n,f=6,minC=13):
    """RGBA (h*f,w*f): colour = art repainted as crisp flat dabs, alpha = paint thickness"""
    if (n,f) in _pt: return _pt[(n,f)]
    c_=HERE+f'/paint_{n}_{f}.npy'
    if os.path.exists(c_): _pt[(n,f)]=np.load(c_,mmap_mode='r'); return _pt[(n,f)]
    a=art(n); h,w=a.shape[:2]; rng=np.random.default_rng(1); lab=cv2.cvtColor(a,cv2.COLOR_RGB2LAB).astype(np.float32); med=cv2.medianBlur(a,7); lb=cv2.cvtColor(med,cv2.COLOR_RGB2LAB).astype(np.float32); d=lab-lb; m=np.abs(d[...,0])*.9+np.abs(d[...,1])+np.abs(d[...,2]); sg=d[...,0]+.3*d[...,2]
    small=np.zeros((h,w),np.uint8); D=[]
    for side in (sg>=0,sg<0):
        mk=((m>minC)&side).astype(np.uint8); nl,lbl,st,_=cv2.connectedComponentsWithStats(mk,connectivity=4); ys,xs=np.nonzero(lbl); l=lbl[ys,xs]; ar=np.bincount(l,minlength=nl).astype(float); q=np.maximum(ar,1); wt=m[ys,xs]; cw=np.bincount(l,wt,nl)+1e-9; mx=np.bincount(l,xs*wt,nl)/cw; my=np.bincount(l,ys*wt,nl)/cw; dx=xs-mx[l];dy=ys-my[l]; xx=np.bincount(l,dx*dx,nl)/q+.08;yy=np.bincount(l,dy*dy,nl)/q+.08;xy=np.bincount(l,dx*dy,nl)/q
        t=.5*np.arctan2(2*xy,xx-yy); e=np.sqrt((xx-yy)**2/4+xy**2); l1=np.sqrt((xx+yy)/2+e);l2=np.sqrt(np.maximum((xx+yy)/2-e,.05)); w2=wt**2; c2=np.bincount(l,w2,nl)+1e-9; col=np.stack([np.bincount(l,w2*a[ys,xs,k],nl)/c2 for k in range(3)],1)
        ok=(ar>=2)&(ar<=60)&(l1/l2<4.2); ok[0]=False; small|=ok[lbl].astype(np.uint8); i=np.nonzero(ok)[0]; D.append(np.c_[mx[i],my[i],t[i],np.clip(l1[i]*1.75,1.,4.6),np.clip(l2[i]*1.75,.8,2.4),col[i]])
    TB=dict(machoke=[(30,640,705,728),(30,885,705,1000),(30,40,705,100)],salv=[(24,618,710,800)],pin=[(28,625,705,745),(28,885,705,1000)],dottler=[(28,590,705,720),(28,760,705,800),(28,885,705,1000)]).get(n,[])
    D=np.concatenate(D)
    for x0,y0,x1,y1 in TB: small[y0:y1,x0:x1]=0; D=D[~((D[:,0]>x0)&(D[:,0]<x1)&(D[:,1]>y0)&(D[:,1]<y1))]
    base=np.where(small[...,None]>0,med,a); base=cv2.bilateralFilter(base,5,22,2)
    B=cv2.resize(base,(w*f,h*f),interpolation=cv2.INTER_CUBIC); 
    for _ in range(2): B=cv2.medianBlur(B,2*(f//2)+3)
    for kk in (2*(f//2)+1,2*(f//2)+1,f//2*2-1):   # shock filter: snap soft transitions to the nearer flat colour
        el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kk,kk)); G=cv2.GaussianBlur(B,(0,0),1.2); lo=cv2.erode(G,el); hi=cv2.dilate(G,el); up=cv2.absdiff(hi,G)<cv2.absdiff(G,lo); X_=np.where(up,hi,lo); B=cv2.addWeighted(X_,.85,B,.15,0)
    B=cv2.GaussianBlur(cv2.medianBlur(B,5),(0,0),.9)
    r=np.random.default_rng(2); H_,W_=h*f,w*f
    def ns(ax,ay,b,sd,oc=4):
        o=np.zeros((H_,W_),np.float32);am=1.;tt=0;rr=np.random.default_rng(sd)
        for i in range(oc): o+=am*cv2.resize(rr.random((max(2,int(b*ay*2**i)),max(2,int(b*ax*2**i)))).astype(np.float32),(W_,H_),interpolation=cv2.INTER_CUBIC);tt+=am;am*=.55
        return o/tt
    brush=ns(1.,3.2,60,5); grain=ns(1,1,420,6,2); Ht=(.30+.16*(brush-.5)+.07*(grain-.5)).astype(np.float32); B=np.clip(B*(1+.10*(brush-.5)+.05*(grain-.5))[...,None],0,255).astype(np.uint8)
    # soft paint edge where flat colour areas meet
    HD=np.zeros((H_,W_),np.float32); an=np.linspace(0,2*np.pi,15)[:-1]; order=np.argsort(-D[:,3]*D[:,4])
    for x,y,t,ra,rb,cr,cg,cb in D[order]:
        wb=1+r.normal(0,.075,14)+.06*np.sin(an*2+r.uniform(0,6)); ex=np.sign(np.cos(an))*np.abs(np.cos(an))**.85*ra*wb; ey=np.sign(np.sin(an))*np.abs(np.sin(an))**.85*rb*wb; c,s_=math.cos(t),math.sin(t); p=np.stack([(x+.5+c*ex-s_*ey)*f,(y+.5+s_*ex+c*ey)*f],1); q=np.round(p*16).astype(np.int32)[None]
        cv2.fillPoly(B,q,(float(cr),float(cg),float(cb)),cv2.LINE_AA,4); cv2.fillPoly(HD,q,float(.26+.10*r.random()),cv2.LINE_8,4)
    HD=cv2.GaussianBlur(HD,(0,0),f*.16); rim=np.clip(HD-cv2.GaussianBlur(HD,(0,0),f*.5),0,1); Ht+=HD+.35*rim+HD*.35*(brush-.5); B=np.clip(B*(1+(.10*(brush-.5)*(HD>.1))[...,None]),0,255).astype(np.uint8)
    o=np.dstack([B,np.clip(Ht*255,0,255).astype(np.uint8)]); np.save(c_,o); _pt[(n,f)]=o; return o
def painttex(n,f=6): return tex(f'pt_{n}_{f}',lambda:np.asarray(paint(n,f)))
PAINT=dict(rough=.62,spec=.28,hb=2.2)
def reliefmesh(n,z=None,box_=None,q=2.0,cut=None):
    """art as a displaced painted sheet; z (card px) height map, box_ px region, cut mask to trim"""
    H0,W0=art(n).shape[:2]; x0,y0,x1,y1=box_ or (0,0,W0,H0); nx,ny=int((x1-x0)/q)+1,int((y1-y0)/q)+1; X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); px=CW/W0
    h=np.zeros_like(X) if z is None else cv2.remap(z.astype(np.float32),X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*px
    P=np.stack([(X-W0/2)*px,(H0/2-Y)*CH/H0,h+.0185],-1); gx=np.gradient(h,axis=1)/(q*px);gy=-np.gradient(h,axis=0)/(q*px); N=np.stack([-gx,-gy,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); U=np.stack([X/W0,Y/H0],-1); I=grid_idx(nx,ny)[:,::-1]
    if cut is not None:
        c=cv2.remap(cut.astype(np.float32),X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR).ravel()>.5; I=I[c[I].all(1)]
    m=Mesh(); m.add((P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),I),None,(255,255,255)); return m
def flat_dabs(E,k=.16,s=1.12):
    E=E.copy(); E[:,3:9]*=s; r=np.minimum(np.linalg.norm(E[:,3:6],axis=1),np.linalg.norm(E[:,6:9],axis=1)); n=np.linalg.norm(E[:,9:12],axis=1)+1e-12; E[:,9:12]*=(r*k/n)[:,None]; return E
