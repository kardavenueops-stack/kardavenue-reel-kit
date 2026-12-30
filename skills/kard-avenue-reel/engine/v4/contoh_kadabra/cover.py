import os,sys; WW=int(sys.argv[1]) if len(sys.argv)>1 else 1080; os.environ['KARD_W']=str(WW); SS=int(sys.argv[2]) if len(sys.argv)>2 else 1; os.environ['KARD_SS']=str(SS)
import dunia as DN,scenes as SC,batu,kit,foil,math,cv2,numpy as np
from dunia import *
import math,cv2,numpy as np,foil
from PIL import Image,ImageDraw,ImageFont
import batu
W,H=SC.W,SC.H; k=W/540.; ix={s[0]:i for i,s in enumerate(SC.SHOTS)}
def shot(name,u,cam,card=False,extra=None,**ov):
    t=SC.STARTS[ix[name]]+u*2; s,l,e=SC.SHOTS[ix[name]][2](t,u,card); DN.X[name][0](s,t,u); l={**l,**DN.X[name][1],**ov}
    if l.get('mirror'): l['mirror']={**l['mirror'],'t':t}
    if l.get('vol'): l['vol']={**l['vol'],'t':t}
    if extra: s=extra(s) or s
    foil.NOW[0]=t; e['aper']=1.5; cam=(np.array(cam[0],float),np.array(cam[1],float),*cam[2:]); e.pop('beams',None); im,dep=gambar(s,cam,l,t,W=W,H=H,ss=SS,**e); return im,dep
# 1. the green world he comes back from  2. the cell wall, turned to stone  3. props with their own mask
def nocard(s): return None
back,_=shot('kembali',.34,((0,4.2,15),(0,5.6,0),66,0))
cell,_=shot('diam',.98,((0,6.5,13.5),(0,8.8,-6),70,0)); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); f_=cv2.GaussianBlur(cell.astype(np.float32),(0,0),5*k).mean(2,keepdims=True)
gl=np.exp(-((np.hypot((xx/W-.5)/.75,(yy/H-.385)/.55))**2))[...,None]
cell=np.clip(np.array((86,58,150),np.float32)*(.42+.75*gl)+f_*np.array((.20,.14,.34)),0,255)
# twenty years scratched into the wall
q_=np.random.default_rng(4); ty=np.zeros((H,W),np.uint8)
for g_ in range(4):
    for i_ in range(5):
        x0=(270+g_*150+i_*26)*W/1080; j_=q_.uniform(-5,5,4)*W/1080
        p_=((x0+j_[0],1716*W/1080+j_[1]),(x0+j_[2],1812*W/1080+j_[3]))
        if i_==4: p_=(((270+g_*150-16)*W/1080,1796*W/1080),((270+g_*150+94)*W/1080,1732*W/1080))
        cv2.line(ty,tuple(int(v) for v in p_[0]),tuple(int(v) for v in p_[1]),255,int(8*W/1080),cv2.LINE_AA)
TY=(ty/255.).astype(np.float32); cell=cell.astype(np.uint8)
C0=(.5,.385)
def props(depan):
    s=Scene()
    cam=(np.array((0,5,17.)),np.array((0,5,0.)),60,0)
    if depan:
        sendok(s,T(-3.86,2.7,2.2)@R('z',7)@R('y',-14)@S(.66),.30,'#f4f2ff'); sendok(s,T(4.2,2.0,2.2)@R('z',-5)@R('y',12)@S(.66),-.30,'#f4f2ff')
    else:
        for x,y,n,sw,z in((-4.25,14.6,7,.35,2.2),(4.45,14.9,5,-.45,2.0)): rantai(s,x,y,z,n,1.75,'#a9b2d0',sw)
        for x,y,rz in((-3.55,8.1,25),(3.8,10.0,-40)): To(s,.42,.12,T(x,y,2.2)@R('z',rz)@R('x',70),'#a9b2d0',CH)
    _,l,e=SC.SHOTS[ix['maaf']][2](SC.STARTS[ix['maaf']]+1,.5,False); l={**l,'rt':dict(gi=.5,ao=.3),'pts':[(-5,9,7,1.2,1.3,1.6,9),(6,8,6,.5,1.5,1.3,9)]}
    im,dep=gambar(s,cam,l,1.,W=W,H=H,ss=SS,aper=0); m=(dep<150).astype(np.float32); g_=im.astype(np.float32).mean(2); a_,b_=np.percentile(g_[m>0],(4,99)); print('metal',a_,b_); z=np.clip((g_-a_)/(b_-a_),0,1)
    im=np.stack([np.interp(z,[0,.30,.52,.70,.86,1],c) for c in([18,58,104,150,206,255],[10,44,104,164,222,255],[40,112,150,196,236,255])],-1); return im,cv2.GaussianBlur(m,(0,0),.55*k)
pim,pm=props(False); sim,sm_=props(True)
DD=batu.dinding(W,H,31,11); cells,lab,dist,shade_,tex_=DD; wall=batu.batukan(cell,W,H,DD,np.ones((H,W),np.float32),(.86,.80,1.25))
wall=np.clip(wall*1.05,0,255)
q=np.random.default_rng(12); C=np.array([c[1] for c in cells])/np.array((W,H)); v=C-np.array(C0); r=np.hypot(v[:,0]/.47,v[:,1]/.305); free=r<1.0+.10*q.uniform(-1,1,len(C))
col=np.array((110,255,222),np.float32); it=[]
for i in np.where(free)[0]:
    d=v[i]/(np.hypot(*v[i])+1e-6); a=r[i]; push=1.0+1.1*(1-a)+q.uniform(-.15,.35)
    if a<.42 and q.random()<.55: continue
    it.append((i,(d[0]*W*.115*push+q.normal(0,14)*k,d[1]*H*.075*push+q.normal(0,14)*k,(40+300*q.random()**1.6)*k),batu._rot(q.uniform(-1.1,1.1),q.uniform(-1.1,1.1),q.uniform(-.8,.8)),q.uniform(.42,.80),1.))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rr=np.hypot((xx/W-C0[0])/.62,(yy/H-C0[1])/.40)
bk=back.astype(np.float32); bk=cv2.GaussianBlur(bk,(0,0),1.6*k); bk=bk*(.55+.35*np.exp(-(rr/.8)**2))[...,None]+col*(.52*np.exp(-(rr/.60)**2))[...,None]
far=[x for x in it if x[1][2]<230*k]; near=[x for x in it if x[1][2]>=230*k]
free2=np.zeros(len(cells),bool); free2[free]=True
out,rim=batu._lay(bk,wall,DD,W,H,far,free2,col*.8,k,.25)
# light on the broken edge and through the joints around the hole
edge=cv2.morphologyEx((~free2)[np.maximum(lab,0)].astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(np.float32); near_=np.exp(-((rr-.82)/.30)**2)
j=np.exp(-(dist/(1.3*k))**2)*np.clip(1.55-rr,0,1)**2*(~free2)[np.maximum(lab,0)]
out+=(cv2.GaussianBlur(edge,(0,0),1.2*k)*.75*k+cv2.GaussianBlur(edge,(0,0),12*k)*2.4*k+j*.30+cv2.GaussianBlur(j,(0,0),7*k)*.35)[...,None]*col*.8
out+=cv2.GaussianBlur(rim,(0,0),1.1*k)[...,None]*col*.45
# light rays out of the hole
an=np.arctan2(yy-C0[1]*H,xx-C0[0]*W); ry=sum(np.clip(np.cos((an-a0)*n_)-.80,0,1)*5*w_ for a0,n_,w_ in((.3,5,.5),(1.1,7,.35),(2.2,3,.4))); out+=(ry*np.clip(1.25-rr,0,1)*np.clip(rr-.3,0,1)*.22)[...,None]*col
# ---- the card: real scan, straight on, tilted out of the hole
def kartu2(out,cx,cy,h,ry_,rx_,rz_):
    a=cv2.cvtColor(cv2.imread('k151_big.png'),cv2.COLOR_BGR2RGB); ch,cw=a.shape[:2]; m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((3,3,cw-4,ch-4),int(cw*.047),fill=255); m=np.array(m)
    w=h*cw/ch; R=batu._rot(math.radians(rx_),math.radians(ry_),math.radians(rz_)); F=W*2.2
    def pr(z): P=np.array([(-w/2,-h/2,z),(w/2,-h/2,z),(w/2,h/2,z),(-w/2,h/2,z)])@R.T; return np.float32([(cx+p[0]*F/(F-p[2]),cy+p[1]*F/(F-p[2])) for p in P])
    src=np.float32([(0,0),(cw,0),(cw,ch),(0,ch)]); wm=lambda z:cv2.warpPerspective(m,cv2.getPerspectiveTransform(src,pr(z)),(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255
    al=wm(0); sh=cv2.GaussianBlur(np.roll(al,(int(16*k),int(9*k)),(0,1)),(0,0),13*k); out=out*(1-.62*sh[...,None])
    hal=np.clip(cv2.GaussianBlur(al,(0,0),16*k)-al,0,1)+.7*np.clip(cv2.GaussianBlur(al,(0,0),46*k)-al,0,1); out=out+hal[...,None]*col*.42
    th=al.copy()
    for z in np.linspace(-1,-7*k,int(6*k)): th=np.maximum(th,wm(z))
    out=out*(1-th[...,None])+th[...,None]*np.array((206,214,226),np.float32)*.8
    ln=np.clip(cv2.dilate(th,np.ones((3,3)),iterations=max(1,int(.8*k)))-th,0,1)[...,None]; out=out*(1-ln*.85)+np.array((16,8,26))*ln*.85
    T_=cv2.warpPerspective(a,cv2.getPerspectiveTransform(src,pr(0)),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    u=((xx-cx)*.6+(yy-cy)*.8)/h; lit=1.03+.10*np.exp(-((u+.18)/.10)**2)+.05*np.exp(-((u-.22)/.04)**2); T_=T_*lit[...,None]
    e=np.clip(al-cv2.erode(al,np.ones((3,3)),iterations=max(1,int(1.2*k))),0,1); T_+=e[...,None]*np.array((190,255,240))*.5
    return out*(1-al[...,None])+T_*al[...,None]
CX,CY,CH_=W*.5,H*.4275,H*.511
# spoons and broken chains in front, never over the art
psh=cv2.GaussianBlur(np.roll(pm,(int(8*k),int(5*k)),(0,1)),(0,0),7*k)[...,None]; out=out*(1-.45*psh); out=out*(1-pm[...,None])+pim.astype(np.float32)*1.06*pm[...,None]
out=kartu2(out,CX,CY,CH_,-11,4,-3)   # chains behind the card, spoons in front
psh=cv2.GaussianBlur(np.roll(sm_,(int(9*k),int(7*k)),(0,1)),(0,0),7*k)[...,None]; out=out*(1-.55*psh); out=out*(1-sm_[...,None])+np.clip(sim.astype(np.float32)*1.18+6,0,255)*sm_[...,None]
rim2=np.zeros((H,W),np.float32)
for i,pos,R_,sc,al in sorted(near,key=lambda e:e[1][2]):
    F=W*1.7; z=F/(F-pos[2]); x=(cells[i][1][0]+pos[0]-W/2)*z+W/2; y=(cells[i][1][1]+pos[1]-H/2)*z+H/2
    if abs(x-CX)<CH_*.36+34*k and abs(y-CY)<CH_*.5+30*k: continue   # keep the card clear
    if y>H*.66: continue
    batu.batu3(out,wall,cells[i],pos,R_,sc,24*k,W,H,col*.8,rim2,1.)
out+=cv2.GaussianBlur(rim2,(0,0),1.1*k)[...,None]*col*.4
# sparks
for i in range(150):
    a=q.uniform(0,6.28); d=q.uniform(.25,1.15); x=int((C0[0]+math.cos(a)*.60*d)*W); y=int((C0[1]+math.sin(a)*.40*d)*H); s_=q.uniform(.6,2.4)*k
    if 0<x<W and 0<y<H*.66 and not(abs(x-CX)<CH_*.36 and abs(y-CY)<CH_*.5): cv2.circle(out,(x,y),max(1,int(s_)),(200,255,240) if i%3 else (255,226,120),-1,cv2.LINE_AA)
# lower part settles into deep violet so the title reads
g=np.clip((yy/H-.635)/.11,0,1); g=g*g*(3-2*g); out=out*(1-.90*g[...,None])+np.array((14,8,30),np.float32)*(.90*g[...,None])
out=out*(1-.75*TY[...,None])+np.array((176,160,226),np.float32)*.75*TY[...,None]
tp=np.clip(1-yy/(H*.13),0,1)[...,None]*.55; out=out*(1-tp)+np.array((14,8,30))*tp
b=cv2.resize(cv2.GaussianBlur(np.maximum(cv2.resize(out.astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_AREA)-190,0),(0,0),4*k),(W,H)); out=out+b*.5
gr=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(H,W)).astype(np.float32),(0,0),.9*W/1080); gr/=gr.std(); out=np.clip(out*(1+.022*gr[...,None]),0,255)
np.save('cover_bg.npy',out.astype(np.uint8))
