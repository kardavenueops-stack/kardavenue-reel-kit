import numpy as np, cv2, math, os
W=int(os.environ.get('KARD_W',540)); H=W*16//9; K=W//540; SSA=int(os.environ.get('KARD_SS',2))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def _burst(img,c,n,r0,r1,wid,col,seed):
    q=np.random.default_rng(seed); r0,r1,wid=r0*K,r1*K,wid*K
    for i in range(n):
        a=i*math.tau/n+q.uniform(-.06,.06); a0=r0*q.uniform(.75,1.35); a1=r1*q.uniform(.7,1.3); w=wid*q.uniform(.4,1.6)
        d=np.array((math.cos(a),math.sin(a))); p=np.array((-d[1],d[0]))
        pts=np.array([c+d*a0,c+d*a1+p*w,c+d*a1-p*w],np.int32)
        cv2.fillPoly(img,[pts],col,cv2.LINE_AA)
def _star(c,n,r0,r1,seed):
    q=np.random.default_rng(seed); r0,r1=r0*K,r1*K
    return np.array([c+(r1*q.uniform(.6,1.35) if i%2==0 else r0*q.uniform(.8,1.2))*np.array((math.cos(i*math.pi/n+.2),math.sin(i*math.pi/n+.2))) for i in range(2*n)],np.int32)
def _hidden(img,c,kind,col):
    """a small secret tucked in the burst: a bent spoon, or Kadabra's forehead star"""
    if kind=='sendok':
        o=c+np.array((135,-245))*K
        pts=np.array([o+np.array(v)*K for v in ((0,80),(1,42),(6,16),(20,-2))],np.int32)
        cv2.polylines(img,[pts],False,col,9*K,cv2.LINE_AA); cv2.ellipse(img,(int(o[0]+34*K),int(o[1]-17*K)),(15*K,24*K),42,0,360,col,-1,cv2.LINE_AA)
    else:
        o=c+np.array((-130,-165))*K
        cv2.fillPoly(img,[np.array([o+(34 if i%2==0 else 14)*K*np.array((math.cos(i*math.pi/5-math.pi/2),math.sin(i*math.pi/5-math.pi/2))) for i in range(10)],np.int32)],col,cv2.LINE_AA)
def panel(style,c,obj,mask,accent,hidden):
    """obj: render of the hit object alone (RGB), mask: where it is"""
    c=np.array(c,float); g=cv2.cvtColor(obj,cv2.COLOR_RGB2GRAY)
    edge=cv2.dilate(cv2.Canny(g,40,110),np.ones((4*K-1,4*K-1) if K>1 else (3,3),np.uint8))>0; m=mask>0
    rim=(cv2.dilate(mask,np.ones((15*K,15*K),np.uint8))>0)&~m
    lit=m&(g>np.percentile(g[m],72) if m.any() else m)
    def ink(img,body,line,halo):
        img[rim]=halo; img[m]=body; img[lit&(((xx+yy)%(9*K))<3*K)]=line; img[edge&m]=line
    if style=='slash':
        img=np.zeros((H,W,3),np.uint8); d=np.array((.55,.84)); p=np.array((-.84,.55))
        cv2.fillPoly(img,[np.array([c-d*420*K,c+p*13*K,c+d*420*K,c-p*13*K],np.int32)],(255,255,255),cv2.LINE_AA)
    elif style=='sil':
        img=np.full((H,W,3),250,np.uint8); _burst(img,c,110,210,1200,9,(8,6,12),3); ink(img,(8,6,12),(250,250,250),(250,250,250))
    elif style=='red':
        img=np.zeros((H,W,3),np.uint8)
        cv2.fillPoly(img,[_star(c,13,110,470,5)],accent,cv2.LINE_AA); _burst(img,c,42,90,620,11,(255,255,255),6)
        q=np.random.default_rng(8)
        for i in range(150):
            a=q.uniform(0,6.28); r=q.uniform(150,480)*K; cv2.circle(img,(int(c[0]+math.cos(a)*r),int(c[1]+math.sin(a)*r)),int(q.uniform(1,7)*K),(255,255,255),-1,cv2.LINE_AA)
        if hidden: _hidden(img,c,hidden,(255,255,255))
        ink(img,(255,255,255),(10,6,10),(10,6,10))
    else:# inv
        img=np.full((H,W,3),250,np.uint8); cv2.fillPoly(img,[_star(c,9,170,900,11)],accent,cv2.LINE_AA); cv2.fillPoly(img,[_star(c,17,190,420,12)],(8,6,12),cv2.LINE_AA)
        if hidden:
            k_=np.zeros((H,W),np.uint8); _hidden(k_,c,hidden,255)
            img[cv2.dilate(k_,np.ones((11*K,11*K),np.uint8))>0]=(8,6,12); img[k_>0]=(250,250,250)
        ink(img,(250,250,250),(8,6,12),(8,6,12))
    return img
def snap(im,c,u,mask,accent,power=1.):
    """back to colour: hard punch-in, colour split, white-hot object, sparks, ring. u = seconds since the snap"""
    c=np.array(c,float); a=im.astype(np.float32)
    if mask is not None and u<.16: a+= (255-a)*((mask>0)[...,None]*.85*(1-u/.16))
    z=1+power*(.34*math.exp(-u*9))
    M=np.float32([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)]]); a=cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    s=int(round(14*K*power*math.exp(-u*10)))
    if s: a[...,0]=np.roll(a[...,0],s,1); a[...,2]=np.roll(a[...,2],-s,1)
    fx=np.zeros((H,W,3),np.uint8)
    q=np.random.default_rng(17)
    for i in range(int(70*power)):
        an=q.uniform(0,6.28); v=q.uniform(380,1150)*K; r=40*K+v*(1-math.exp(-u*5))/2.4; y=c[1]+math.sin(an)*r*.8+520*K*u*u; x=c[0]+math.cos(an)*r
        L=max(2*K,v*.05*math.exp(-u*4)); d=np.array((math.cos(an),math.sin(an)*.8)); p=np.array((x,y))
        if u<.55: cv2.fillPoly(fx,[np.array([p+d*L,p+np.array((-d[1],d[0]))*3.5*K,p-d*L*.4,p-np.array((-d[1],d[0]))*3.5*K],np.int32)],[(255,200,60),(255,255,230),accent][i%3],cv2.LINE_AA)
    if u<.35:
        cv2.circle(fx,(int(c[0]),int(c[1])),int((60+1500*u)*K),(255,245,220),max(1,int(16*K*(1-u/.35))),cv2.LINE_AA)
    a+=fx.astype(np.float32)+cv2.GaussianBlur(fx,(0,0),7*K).astype(np.float32)*.9
    if u<.22:
        lines=np.zeros((H,W),np.uint8); _burst(lines,c,70,330,1200,6,255,int(u*30)); al=(lines/255.)[...,None]*(1-u/.22)*.8; a=a*(1-al)+255*al
    return np.clip(a,0,255).astype(np.uint8)
