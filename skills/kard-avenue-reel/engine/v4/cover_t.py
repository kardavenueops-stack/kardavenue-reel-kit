import sys,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
import os
KIT=os.environ['KARD_KIT']; a=np.load('cover_bg.npy'); H,W=a.shape[:2]; u=W/1080.
F=lambda s:ImageFont.truetype(KIT+'/engine/fonts/Telegraf-UltraBold.otf',int(round(s*u)))
KI,T1,T2,out=sys.argv[1:5]
im=Image.fromarray(a).convert('RGBA'); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
def ink(t,f,tr): # width with tracking
    return sum(f.getlength(c)+tr for c in t)-tr
def put(t,f,top,col,tr):
    b=f.getbbox(t); x=(W-ink(t,f,tr))/2
    for c in t: d.text((x,top-b[1]),c,font=f,fill=col); x+=f.getlength(c)+tr
    return b[3]-b[1]
def fit(t,mx,cap):
    s=cap
    while ink(t,F(s),-.018*s*u)>mx*u: s-=1
    return s
s1=fit(T1,972,140); s2=fit(T2,972,176)
if len(sys.argv)>5: s2=int(sys.argv[5])
y=float(os.environ.get('Y0',1300))*u; fk=F(46); y+=put(KI,fk,y,(255,214,40,255),-.6*u)+float(os.environ.get('GAP',26))*u
y+=put(T1,F(s1),y,(255,255,255,255),-.018*s1*u)+20*u; y+=put(T2,F(s2),y,(255,255,255,255),-.018*s2*u)
lg=Image.open(KIT+'/assets/07_kard_logo.png').convert('RGBA'); lg=lg.crop(lg.getbbox()); lw=int(370*u); lg=lg.resize((lw,lg.height*lw//lg.width),Image.LANCZOS); L.alpha_composite(lg,((W-lw)//2,int(150*u-lg.height/2)))
A=np.array(L)[...,3].astype(np.float32)/255; sh=np.clip(cv2.GaussianBlur(np.roll(A,int(4*u),0),(0,0),9*u)*1.2,0,.75)[...,None]
o=Image.fromarray((np.array(im.convert('RGB'))*(1-sh)).astype(np.uint8)).convert('RGBA'); o.alpha_composite(L); o.convert('RGB').save(out); print(s1,s2,'text bottom',round(y/u),im.size)
