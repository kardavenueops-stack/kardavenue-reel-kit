from sB import *
def relief(n,box_,step,zpx,seed=1,hz=1.):
    """dabs displaced by height map zpx (card px units, full card array)"""
    E,C=art_dabs(n,box_,step=step,seed=seed,hz=hz); H0,W0=art(n).shape[:2]; px=CW/W0; ix=np.clip((E[:,0]/px+W0/2).astype(int),0,W0-1);iy=np.clip((H0/2-E[:,1]/(CH/H0)).astype(int),0,H0-1); E[:,2]+=.018+zpx[iy,ix]*px; return E,C
def blobs(m,cap,h):
    d=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5); return h*np.sqrt(1-(1-np.clip(d/cap,0,1))**2)
def poly(pts,sh=(1024,733)):
    m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],1); return m
@memo
def zmach():
    a=art('machoke'); hsv=cv2.cvtColor(cv2.medianBlur(a,5),cv2.COLOR_RGB2HSV); bl=((hsv[...,0]>98)&(hsv[...,0]<116)&(hsv[...,1]>58)&(hsv[...,2]>70)).astype(np.uint8); m=np.zeros_like(bl)
    for (x0,y0,x1,y1) in((335,255,530,530),(385,80,640,325),(265,780,420,945),(150,555,385,705),(495,775,625,925)): m[y0:y1,x0:x1]=bl[y0:y1,x0:x1]
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(17,17))); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    room=poly([(118,208),(640,208),(640,535),(118,535)])|poly([(150,545),(520,545),(500,720),(150,720)])|poly([(330,95),(560,95),(640,205),(140,205)])
    z=np.zeros((1024,733),np.float32); z+=np.where(room,-26,0)+0; z=cv2.GaussianBlur(z,(0,0),2)
    per=poly([(205,290),(235,278),(270,284),(284,310),(280,335),(300,345),(308,400),(296,430),(285,520),(240,524),(232,440),(205,410),(180,385),(195,360),(225,365),(210,330)]); pot=poly([(310,325),(345,312),(385,325),(392,370),(370,435),(330,440),(318,380)]); bx=poly([(150,405),(255,400),(258,460),(235,520),(135,528),(138,450)])
    lad=poly([(470,230),(498,225),(560,520),(525,525)]); tr=poly([(98,790),(280,730),(425,775),(425,960),(98,960)])
    z=np.maximum(z,np.where(m,-22+0*z,-99)+blobs(m,26,34)*m); z=np.maximum(z,np.where(per,-24,-99)+blobs(per,24,26)); z=np.maximum(z,np.where(pot,-8,-99)+blobs(pot,26,26)); z=np.maximum(z,np.where(bx,-20,-99)+blobs(bx,6,10)); z=np.maximum(z,np.where(lad,-22,-99)+blobs(lad,6,8)); z=np.where((tr>0)&(m==0),z+7,z)
    me=poly([(30,292),(60,285),(84,300),(84,345),(92,385),(80,418),(50,410),(30,385)]); z=np.where(me,blobs(me,20,24),z); return cv2.GaussianBlur(z*.55,(0,0),2.4)
def macro(n,zf,box_,step,cards=None):
    @memo
    def b():
        sc=Scene(); add_card(sc,n); sc.add(reliefmesh(n,zf(),box_,q=2.),dict(tex=painttex(n),**PAINT)); return sc
    return b
P2=lambda x,y,n='machoke':np.array([(x-art(n).shape[1]/2)*CW/art(n).shape[1],(art(n).shape[0]/2-y)*CH/art(n).shape[0]])
def maclight(tgt,d,**k):
    return {**dict(key=(-.62,.55,.56),kc=(1.95,1.82,1.6),sky=(.50,.56,.68),gnd=(.34,.27,.22),rim=(.8,.3,.2),rc=(.5,.55,.7),center=tuple(tgt),rad=max(.9,d*.75),bias=.006,aor=max(.05,d*.035),ao=1.25,expo=.68,soft=20,bg0=(.16,.05,.07),bg1=(.50,.24,.18)),**k}
machS=macro('machoke',zmach,(28,75,705,962),2.7)
def macshot(S,t,t0,t1,A_,B_,n='machoke',ap=34,lk=None,e=lambda x:x):
    """A_/B_ = (px,py,dist,yaw,pitch)"""
    k=e(np.clip((t-t0)/(t1-t0),0,1)); v=np.array(A_)*(1-k)+np.array(B_)*k; g=np.r_[P2(v[0],v[1],n),-.02]; d=v[2]; ya,pi=np.radians(v[3]),np.radians(v[4]); eye=g+d*np.array([math.sin(ya)*math.cos(pi),math.sin(pi),math.cos(ya)*math.cos(pi)])
    return R_(S,eye,g,32,maclight(g,d,**(lk or {})),aper=ap,maxr=30,dust=dustcloud(22,g+[0,0,d*.2],(d*.5,d*.7,d*.3),2,r=.0010*d,t=t,k=.6))
soft=lambda x:.55*x+.45*ez(x)
shot('19living',29.5,31.5)(lambda t:macshot(machS(),t,29.5,31.5,(285,420,5.6,-22,8),(330,385,4.2,14,-4),e=soft))
shot('20plant',31.5,33.15)(lambda t:macshot(machS(),t,31.5,33.15,(395,385,3.4,26,-12),(430,335,2.7,-8,10),e=soft))
shot('21ladder',33.15,34.4)(lambda t:macshot(machS(),t,33.15,34.4,(505,330,5.0,-26,-20),(498,215,4.7,10,-10),e=soft))
shot('22truck',34.4,35.62)(lambda t:macshot(machS(),t,34.4,35.62,(270,800,5.0,32,14),(335,800,4.2,-8,4),e=soft))
def elev(t):
    k=(t-35.62)/(39.45-35.62); k=.35*k+.65*ez(k); y=800-565*k; w=1-ez((t-35.62)/1.1); v=np.array([368,y,8.8-.8*math.sin(k*3.1),18*math.sin(k*4.4),5-10*k]); return macshot(machS(),t,0,1,v*(1-w)+np.array([335,800,4.2,-8,4])*w,(0,)*5,e=lambda x:0,ap=24)
shot('23elevator',35.62,39.45)(elev)
shot('32meowth',60.08,61.0)(lambda t:macshot(machS(),t,60.08,61.0,(110,360,3.6,-30,8),(78,345,2.0,-16,2),e=soft))
shot('33pidgey',61.0,62.1)(lambda t:macshot(machS(),t,61.0,62.1,(655,410,2.2,30,10),(655,560,2.5,16,-6),e=soft))
# ---------- credit line, embossed
@memo
def credit():
    a=art('slow'); H0,W0=a.shape[:2]; sc=Scene(); add_card(sc,'slow',mt=dict(rough=.3)); return sc
def find_credit(n='slow'):
    a=art(n); h,w=a.shape[:2]; return a[int(h*.914):int(h*.9395),int(w*.050):int(w*.245)],(int(w*.050),int(h*.914))
@memo
def ink(n='slow'):
    c,(x0,y0)=find_credit(n); g=cv2.cvtColor(c,cv2.COLOR_RGB2GRAY); g=cv2.resize(g,None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(g,(0,0),2.6).astype(np.float32); g=g/cv2.dilate(cv2.GaussianBlur(g,(0,0),30),np.ones((61,61),np.uint8)); m=(g<.60).astype(np.uint8); nl,l,st,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros_like(m); H_=m.shape[0]
    for i in range(1,nl):
        x,y,w,h,ar=st[i]
        if 150<ar<90000 and y+h>H_*.45 : keep[l==i]=1
    H0,W0=art(n).shape[:2];  cs,hi=cv2.findContours(keep,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); M=Mesh()
    f=lambda c_: np.c_[(cv2.approxPolyDP(c_,.6,True)[:,0,0]/8+x0-W0/2)*CW/W0,(H0/2-(cv2.approxPolyDP(c_,.6,True)[:,0,1]/8+y0))*CH/H0]
    for i,c_ in enumerate(cs):
        if hi[0][i][3]>=0 or len(c_)<8: continue
        hs=[];j=hi[0][i][2]
        while j>=0:
            if len(cs[j])>8: hs.append(f(cs[j]))
            j=hi[0][j][0]
        q=f(c_)
        if len(q)>2: M.add(prism(q,.030,holes=hs),T(0,0,.016),(24,20,30))
    save(keep*255,'ink.png') if 0 else Image.fromarray(keep*255).save('ink.png'); return M
@memo
def creditS():
    sc=Scene(); M=T(0,0,0); add_card(sc,'slow',M); sc.add(ink(),dict(rough=.12,spec=1.),M)
    # cutting mat + ruler + dabs of paint + shavings
    def mt(d,im):
        for i in range(0,2048,64): d.line((i,0,i,2048),fill=(70,132,118) if i%320 else (190,214,196),width=2 if i%320 else 4); d.line((0,i,2048,i),fill=(70,132,118) if i%320 else (190,214,196),width=2 if i%320 else 4)
    tx=tex('mat',lambda:draw_tex(2048,2048,(34,92,84),mt)); m=Mesh(); m.add(plane(26,26,2,2),R('x',90)@T(0,-.03,0),(255,255,255)); sc.add(m,dict(tex=tx,rough=.6,spec=.3,bump=.04,bs=30))
    r=np.random.default_rng(1); n=900; e=np.zeros((n,12)); e[:,0]=r.uniform(-9,9,n);e[:,1]=r.uniform(-9,-4.55,n);e[:,2]=.02; s=r.uniform(.03,.10,n); a=r.uniform(0,6.28,n); e[:,3]=np.cos(a)*s*1.6;e[:,4]=np.sin(a)*s*1.6;e[:,6]=-np.sin(a)*s;e[:,7]=np.cos(a)*s;e[:,11]=s*.13; c=np.array([(214,82,60),(240,188,70),(66,140,150),(90,72,140),(236,232,214),(226,130,140)])[r.integers(0,6,n)]; sc.dabs(e,c,dict(rough=.5,spec=.4))
    p=pencil('#d14b3c'); sc.add(p,dict(rough=.3),T(-1.0,-5.6,.34)@R('z',12)@R('y',90)); return sc
CY=-3.775
def creditf(t):
    b=creditS(); sc=Scene(); sc.it=list(b.it); sc.db=list(b.db); u=(t-13.0)/2.15; k=soft(u); g=np.array([-2.42+.24*k,CY+.02,0.])
    q=ez((t-12.9)/1.05); lp=np.array([-3.05+1.15*q+2.6*ez((t-13.85)/.5),CY+.02-.5*ez((t-13.85)/.5),.42+.5*ez((t-13.85)/.5)]); loupe(sc,T(*lp)@R('x',-6)@R('y',10-14*q)@R('z',14),.50,1.42)
    d=5.0-.95*k; ya=math.radians(-20+24*k);pi=math.radians(-30+16*k); eye=g+d*np.array([math.sin(ya)*math.cos(pi),math.sin(pi),math.cos(ya)*math.cos(pi)]); return R_(sc,eye,g,30,maclight(g,4.4,sky=(.62,.66,.74),rad=3.2,bias=.005),aper=30,maxr=26,dust=dustcloud(16,g+[0,0,.8],(1,1.6,.6),3,r=.003,t=t,k=.6))
shot('03credit',13.0,15.15)(creditf)
if __name__=='__main__':
    import sys,time
    o=[]
    for a in sys.argv[1:]:
        n,x=a.split('@'); t=time.time(); f=SH[n][2]; o.append(f(float(x))); print(a,round(time.time()-t,2))
    save(np.hstack(o),'s.jpg',88)
