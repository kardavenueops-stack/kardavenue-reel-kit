from kit import *
def gc(n,rect,fg=[],bg=[],it=8):
    a=art(n)[:,:,::-1].copy(); b=cv2.bilateralFilter(cv2.medianBlur(a,7),9,40,9); m=np.full(a.shape[:2],cv2.GC_BGD,np.uint8); x0,y0,x1,y1=rect; m[y0:y1,x0:x1]=cv2.GC_PR_BGD
    for (cx,cy,rx,ry) in fg: cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,cv2.GC_FGD,-1)
    for (cx,cy,rx,ry) in fg: 
        t=np.zeros_like(m); cv2.ellipse(t,(cx,cy),(int(rx*1.6),int(ry*1.6)),0,0,360,1,-1); m[(t>0)&(m==cv2.GC_PR_BGD)]=cv2.GC_PR_FGD
    for (cx,cy,rx,ry) in bg: cv2.ellipse(m,(cx,cy),(rx,ry),0,0,360,cv2.GC_BGD,-1)
    bm=np.zeros((1,65));fm=np.zeros((1,65)); cv2.grabCut(b,m,None,bm,fm,it,cv2.GC_INIT_WITH_MASK); o=((m==1)|(m==3)).astype(np.uint8)
    o=cv2.morphologyEx(o,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); nl,l,st,_=cv2.connectedComponentsWithStats(o); k=1+np.argmax(st[1:,4]); o=(l==k).astype(np.uint8); return cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
MK=dict(luna=((180,120,560,480),[(400,350,110,60),(480,250,40,60)],[]),
 sol=((60,98,670,486),[(362,270,95,95)],[]),
 pika=((150,120,650,440),[(350,270,90,60),(300,190,1,1),(560,230,50,60)],[]))
if __name__=='__main__':
    o=[]
    for n,(r,f,b) in MK.items():
        m=gc(n,r,f,b); np.save(HERE+f'/m_{n}.npy',m); a=art(n)[90:495].copy(); q=a.copy(); q[m[90:495]==0]=(255,0,255); o+= [np.vstack([a,q])]
    save(np.hstack(o),'m.jpg')
