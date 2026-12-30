"""planar reflections: the scene is rendered again from a camera mirrored under the floor plane,
then laid onto the floor pixels with fresnel, contact-hardening blur, puddles and ripples."""
import numpy as np,cv2,math
import kit
from kit import basis,Scene
_NZ=None
def _noise():
    global _NZ
    if _NZ is None:
        r=np.random.default_rng(5); a=np.zeros((512,512),np.float32)
        for k,s in((8,.5),(16,.25),(32,.15),(64,.1)):
            q=np.tile(r.random((k,k)).astype(np.float32),(3,3)); a+=cv2.resize(q,(1536,1536),interpolation=cv2.INTER_CUBIC)[512:1024,512:1024]*s
        _NZ=(a-a.min())/(a.max()-a.min())
    return _NZ
def _ymax(m,M):
    P=m.f()[0]
    if len(P)==0: return -1e9
    return float((P@M[1,:3]).max()+M[1,3])
def cermin(s,eye,tgt,fov,W,H,up,roll,l,rgbf,dep):
    cf=l['mirror']; y0=cf.get('y',0.); k=cf.get('k',.5); r0=cf.get('r0',.2); rough=cf.get('rough',.6); cut=cf.get('cut',.03)
    eye=np.asarray(eye,float); tgt=np.asarray(tgt,float)
    B=basis(eye,tgt,up,roll); fwd,upv=B[2],B[1]
    ref=lambda p:np.array((p[0],2*y0-p[1],p[2]))
    e2=ref(eye); t2=e2+np.array((fwd[0],-fwd[1],fwd[2]))*10; u2=np.array((upv[0],-upv[1],upv[2]))
    sm=Scene(); sm.gl=s.gl; sm.db=s.db
    sm.it=[(m,mt,M) for (m,mt,M) in s.it if _ymax(m,M)>y0+cut]
    w2,h2=W//2,H//2
    l2={kk:v for kk,v in l.items() if kk not in('mirror','vol','rt')}
    R,D=kit.render(sm,e2,t2,fov,w2,h2,1,l2,raw=True,up=u2,roll=0)
    R=R[:,::-1].copy(); D=D[:,::-1].copy()
    # world position of every main pixel
    f=H*.5/math.tan(math.radians(fov/2)); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    dvx=(xx+.5-W/2)/f; dvy=(H/2-yy-.5)/f
    dw=dvx[...,None]*B[0]+dvy[...,None]*B[1]+B[2]
    wp=eye+dw*dep[...,None]
    nrm=np.linalg.norm(dw,axis=-1); cs=np.abs(dw[...,1])/nrm
    tol=.025+dep*.0025
    fl=((np.abs(wp[...,1]-y0)<tol)&(dep<1e8)).astype(np.float32)
    if cf.get('xz'):# limit to a rectangle (pond, desk top)
        x0,x1,z0,z1=cf['xz']; fl*=((wp[...,0]>x0)&(wp[...,0]<x1)&(wp[...,2]>z0)&(wp[...,2]<z1))
    if cf.get('puddle'):
        nz=_noise(); sc=cf.get('ps',.06); u=(wp[...,0]*sc*512)%512; v=(wp[...,2]*sc*512)%512
        pm=cv2.remap(nz,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        th=cf['puddle']; fl*=np.clip((pm-th)/.05,0,1)
    if fl.max()==0: return rgbf
    Ru=cv2.resize(R,(W,H),interpolation=cv2.INTER_LINEAR); Du=cv2.resize(D,(W,H),interpolation=cv2.INTER_NEAREST)
    if cf.get('ripple'):
        nz=_noise(); t=cf.get('t',0.); a=cf['ripple']
        u=((wp[...,0]*.9+t*.3)*80)%512; v=((wp[...,2]*.9-t*.2)*80)%512
        n1=cv2.remap(nz,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)-.5
        n2=cv2.remap(nz,((u+137)%512).astype(np.float32),((v+71)%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)-.5
        sc=a*H/960/np.maximum(dep,1)*8
        mx=(xx+n1*sc).astype(np.float32); my=(yy+n2*sc*2.5).astype(np.float32)
        Ru=cv2.remap(Ru,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); Du=cv2.remap(Du,mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REFLECT)
    # contact hardening: sharp where the reflected thing touches the floor, soft further away
    sb=max(.6,rough*5*H/960); Rb=cv2.GaussianBlur(Ru,(0,0),sb); Rbb=cv2.GaussianBlur(Ru,(0,0),sb*3.2)
    gap=np.clip((np.minimum(Du,1e4)-dep)/(dep*.25+1.5),0,1)[...,None]
    Rr=Ru*(1-np.clip(gap*2,0,1))+Rb*np.clip(gap*2,0,1); Rr=Rr*(1-np.clip(gap*2-1,0,1))+Rbb*np.clip(gap*2-1,0,1)
    F=r0+(1-r0)*(1-cs)**5
    wgt=cv2.GaussianBlur(fl,(0,0),.7)*F*k
    wgt=wgt[...,None]
    return np.ascontiguousarray(rgbf*(1-wgt*cf.get('dim',.55))+Rr*wgt,dtype=np.float32)
kit._MIR[0]=cermin
