"""the real news page in a dark room: a spotlight follows the words as they are spoken"""
import numpy as np,cv2,math,os
from scipy.interpolate import PchipInterpolator
from timeline import M
W=int(os.environ.get('KARD_W',540)); H=W*16//9; K=W//540; SSA=int(os.environ.get('KARD_SS',2))
RES=2.45
def _pg(files,wcss,hcss,bg,fade0,fade1):
    P=np.full((int(hcss*RES),int(wcss*RES),3),bg,np.float32)
    for f,y,h in files:
        im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); im=cv2.resize(im,(int(wcss*RES),int(h*RES)),interpolation=cv2.INTER_CUBIC).astype(np.float32); a=int(y*RES); P[a:a+im.shape[0]]=im[:P.shape[0]-a]
    # everything under the part we cite melts away: not needed, not readable
    b=cv2.GaussianBlur(P,(0,0),11); yy=np.arange(P.shape[0])/RES; m=np.clip((yy-fade0)/6,0,1)[:,None,None]; P=P*(1-m)+b*m
    P*=(1-np.clip((yy-fade0)/(fade1-fade0),0,1))[:,None,None]
    return P
PG={}
WC={'gf':485,'reg':605,'gr':485}
def page(n):
    if n not in PG:
        PG[n]={'gf':lambda:_pg([('web/gf_n.jpg',0,600)],485,640,(8,10,22),534,600),
               'reg':lambda:_pg([('web/reg.jpg',0,480)],605,560,(255,255,255),300,470),
               'gr':lambda:_pg([('web/gr_n.jpg',0,400)],485,560,(255,255,255),330,470)}[n]()
    return PG[n]
S=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
SS=lambda x:(lambda q:q*q*q*(q*(6*q-15)+10))(max(0,min(1,x)))
# one camera glide per page, one pool of light that flows with it. States are blended with long eases, never stepped.
# cam: (cx,cy,zoom,yaw)  spot: (cx,cy,half w,half h)  via: (start,end) original seconds of each blend
B={
 'gf':dict(t0=21.40,t1=24.02,cam=[(242,232,.985,-3.5),(232,448,1.06,0)],spot=[(170,185,190,86),(236,476,240,54)],via=[(21.95,23.02)],
   mark=[(21.98,22.40,(90,146,236,167),'garis'),(22.76,23.48,(21,450,254,476),'blok'),(23.50,23.92,(69,480,214,506),'blok')]),
 'reg':dict(t0=24.02,t1=26.70,cam=[(302,150,.985,3.5),(286,190,1.04,0)],spot=[(285,186,310,74),(374,208,128,42)],via=[(24.55,25.75)],
   mark=[(24.50,25.10,(331,140,538,184),'blok'),(25.30,26.05,(274,182,474,238),'lingkar')]),
 'gr':dict(t0=47.70,t1=54.00,cam=[(242,176,.985,-3.5),(241,226,1.015,-1.),(214,208,1.46,0)],spot=[(240,250,250,96),(240,238,250,70),(214,204,98,34)],via=[(48.2,50.6),(51.5,53.6)],
   mark=[(48.72,49.25,(177,294,343,317),'garis'),(49.78,50.35,(18,190,121,219),'blok'),(53.00,53.75,(142,183,287,226),'lingkar')]),
}
def alir(rows,via,t):
    v=np.array(rows[0],float)
    for (a,b),r in zip(via,rows[1:]): v=v+(np.array(r,float)-v)*SS((t-M(a))/(M(b)-M(a)))
    return v
_IP={}
def ip(k,rows,t):
    if k not in _IP: R=np.array(rows,float); tt=np.array([M(x) for x in R[:,0]]); _IP[k]=(tt,PchipInterpolator(tt,R[:,1:]))
    tt,f=_IP[k]; return f(np.clip(t,tt[0],tt[-1]))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
_rng=np.random.default_rng(4); DU=_rng.uniform(0,1,(130,5))
def pena(P,box,u,style,dark):
    """marker drawn straight onto the page, in step with the voice"""
    if u<=0: return P
    x0,y0,x1,y1=[v*RES for v in box]
    if style=='blok':
        xe=x0+(x1-x0)*S(u); a,b,c,d=int(y0),int(y1),int(x0),int(xe)
        if d>c:
            r=P[a:b,c:d]; P[a:b,c:d]=(r*np.array((1.,.86,.20)) if not dark else r*np.array((1.15,1.05,.55))+np.array((92,70,0)))
        return P
    ov=np.zeros(P.shape[:2],np.uint8); n=90; k=max(2,int(n*S(u)))
    if style=='garis': q=np.linspace(0,1,n)[:k]; pts=np.c_[x0+(x1-x0)*q,y1+4+3*np.sin(q*7)]
    else:
        q=np.linspace(0,1,n)[:k]; a=-2.5+q*2*math.pi*1.12; cx,cy=(x0+x1)/2,(y0+y1)/2; pts=np.c_[cx+np.cos(a)*(x1-x0)/2*(1.02+.05*q),cy+np.sin(a)*(y1-y0)/2*(1.0+.12*q)]
    cv2.polylines(ov,[np.int32(pts*8)],False,255,int(3.2*RES),cv2.LINE_AA,3); m=(ov/255.)[...,None]; return P*(1-m)+np.array((236,36,44),np.float32)*m
def gambar(n,t):
    c=B[n]; P=page(n).copy(); ph,pw=P.shape[:2]; dark=n=='gf'
    for a,b,box,st in c['mark']: P=pena(P,box,(t-M(a))/max(.05,M(b)-M(a)),st,dark)
    cx,cy,z,yaw=alir(c['cam'],c['via'],t); sx,sy,sw,sh=alir(c['spot'],c['via'],t); z*=1+.012*(t-M(c['t0']))
    # light on the page: a soft pool around the words, almost nothing elsewhere
    gy,gx=np.mgrid[0:ph:4,0:pw:4].astype(np.float32)/RES; dx=(gx-sx)/(sw*1.0+16); dy=(gy-sy)/(sh*.62+16); d=np.sqrt(np.abs(dx)**2.6+np.abs(dy)**2.6)**(2/2.6)
    fl=1.; on=S((t-M(c['t0'])-(.62 if n=='reg' else .82))/.34); g=(np.clip(1.28-d,0,1)**1.2); amb=(.36 if dark else .13)*on+(1.5 if dark else .92)*(1-on)
    L=amb+(1.35 if dark else 1.02)*fl*np.minimum(1,g*1.7)*on; L=cv2.resize(L,(pw,ph),interpolation=cv2.INTER_LINEAR)[...,None]
    P=P*L*np.array((1.,.985,.94),np.float32)
    # page as a sheet in space
    WCS=WC[n]; s=z*W/WCS; an=math.radians(yaw); pit=math.radians(5); f=1500.*K
    C=np.float32([[0,0],[WCS,0],[WCS,ph/RES],[0,ph/RES]]); Q=[]
    for x,y in C:
        X=(x-cx)*s; Y=(y-cy)*s; Zz=X*math.sin(an)+Y*math.sin(pit); X=X*math.cos(an); Y=Y*math.cos(pit); k=f/(f+Zz); Q.append((W/2+X*k,H*.45+Y*k))
    ss=3-K; HM=cv2.getPerspectiveTransform(np.float32(C*RES),np.float32(Q)*ss); out=cv2.warpPerspective(P,HM,(W*ss,H*ss),flags=cv2.INTER_AREA if s<RES/ss else cv2.INTER_LINEAR); m=cv2.warpPerspective(np.ones((ph,pw),np.float32),HM,(W*ss,H*ss)); out=cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)[...,None]
    top=np.clip((yy-150*K)/(80*K),0,1)[...,None]; top=top*top*(3-2*top); out=out*top; m=m*top   # nothing of the page runs under the logo
    # room: near-black, the lamp cone coming down onto the words
    pt=(cv2.perspectiveTransform(np.float32([[[sx*RES,sy*RES]]]),HM)[0,0]/ss); wpx=max(60*K,sw*s*.9)
    v=np.clip((yy+60*K)/(pt[1]+60*K),0,1.4); cxl=W*.5+(pt[0]-W*.5)*v+0; half=14*K+wpx*v; cone=np.clip(1-np.abs(xx-cxl)/half,0,1)**1.3*np.clip(1.12-v,0,1)*(.35+.65*v)
    bg=np.array((9,9,13),np.float32)+cv2.GaussianBlur(cone.astype(np.float32),(0,0),6*K)[...,None]*np.array((92,84,66),np.float32)*on
    im=out*m+bg*(1-m); im+=cone[...,None]*np.array((26,23,17),np.float32)*on*m
    for a,b,cq,dd,e in DU:# dust caught by the lamp
        x=(a*W+K*t*(6+14*cq)+6*K*math.sin(t*1.3+e*9))%W; y=(b*H-K*t*(5+16*dd))%H; xi,yi=int(x),int(y); br=cone[yi,xi]*1.6+.10; r=K if cq<.8 else 2*K
        if r<9: im[max(0,yi-r+1):yi+r,max(0,xi-r+1):xi+r]+=np.array((255,240,205))*br*.5
    b=cv2.GaussianBlur(np.maximum(im-150,0),(0,0),9*K); im=im+b*.22
    vg=1-.55*np.clip((np.hypot((xx-W/2)/(W*.62),(yy-H*.45)/(H*.60))-.62),0,1); return np.clip(im*vg[...,None],0,255).astype(np.uint8)
if __name__=='__main__':
    import sys
    from PIL import Image
    T=[('gf',21.7),('gf',22.2),('gf',22.7),('gf',23.2),('gf',23.95),('reg',24.4),('reg',25.2),('reg',26.3),('gr',48.4),('gr',50.4),('gr',52.4),('gr',53.9)]
    Sh=Image.new('RGB',(400*6,711*2))
    for i,(n,t) in enumerate(T): Sh.paste(Image.fromarray(gambar(n,M(t))).resize((400,711)),((i%6)*400,(i//6)*711))
    Sh.save('brt.jpg',quality=88)
