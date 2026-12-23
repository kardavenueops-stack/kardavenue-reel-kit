"""writes the layers of cover_editor/ (bg, person, cards, logo, font)"""
from cover_bg import *
import inspect
src=inspect.getsource(coverf); Q.update(W=1080,H=1920,ss=2); os.makedirs('cover_editor',exist_ok=True)
i=src.index("    for nm,x,z_ in"); j=src.index("    tx,asp=person()"); k=src.index("    # loose flat dabs")
bgs=(src[:i]+src[k:]).replace("def coverf","def bgf"); exec(bgs); save(bgf(),'cover_editor/bg.jpg',90)
tx,asp=person(); a=np.array(Image.open(PERSON_CUT))
# person layer: same trimmed/rimmed texture as in the 3D cover
al=cv2.GaussianBlur(a[...,3],(0,0),.8); al=np.clip((al.astype(float)-110)*2.4+110,0,255); nl,l,st,_=cv2.connectedComponentsWithStats((al>127).astype(np.uint8)); q=1+np.argmax(st[1:,4]); al[(l!=q)&(l>0)]=0; m=(al>127).astype(np.uint8); d=cv2.distanceTransform(m,cv2.DIST_L2,5); rim=np.exp(-(d/5.)**2)*m*.30; c=a[...,:3].astype(float); er=cv2.erode(a[...,:3],np.ones((3,3),np.uint8)); e=(d<3)&(m>0); c[e]=er[e]; c=c*(1-rim[...,None])+np.array([255,226,170])*rim[...,None]; r8=np.clip(c,0,255).astype(np.uint8); w=cv2.dilate(r8*m[...,None],np.ones((5,5),np.uint8)); r8[m==0]=w[m==0]
Image.fromarray(np.dstack([r8,al.astype(np.uint8)])[:,280:1030]).save('cover_editor/person.webp',quality=92)
for n in ('pika','machoke','luna','sol','dottler','salv','pin','ninjask','wug'):
    im=Image.fromarray(art(n)); M=Image.new('L',(im.width*2,im.height*2),0); ImageDraw.Draw(M).rounded_rectangle((2,2,im.width*2-3,im.height*2-3),radius=int(.30/CW*im.width*2),fill=255); im.putalpha(M.resize(im.size,Image.LANCZOS)); im.save(f'cover_editor/{n}.webp',quality=90)
lg=Image.open(K+'/assets/07_kard_logo.png').convert('RGBA'); lg=lg.crop(lg.getbbox()); lg.thumbnail((740,400),Image.LANCZOS); lg.save('cover_editor/logo.png'); import shutil; shutil.copy(K+'/engine/fonts/Telegraf-UltraBold.otf','cover_editor/telegraf.otf'); print(os.popen('ls -la cover_editor').read())
