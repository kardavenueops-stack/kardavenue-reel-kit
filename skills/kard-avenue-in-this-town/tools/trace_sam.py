import sys, json, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
name=sys.argv[1]; P=json.loads(sys.argv[2]); tag=sys.argv[3] if len(sys.argv)>3 else 'sam'
im=Image.open(f'assets/{name}.png').convert('RGBA'); W,H=im.size
rgb=Image.new('RGB',im.size,(0,0,0)); rgb.paste(im,(0,0),im)
pr=[]
for x,y,l in P.get('pts',[]): pr.append({'type':'point','data':[int(x*W),int(y*H)],'label':l})
if 'box' in P: b=P['box']; pr.append({'type':'rectangle','data':[int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)],'label':1})
s=new_session('sam')
m=remove(rgb,session=s,sam_prompt=pr,only_mask=True)
m=np.asarray(m.convert('L').resize((W,H))).astype(np.float32)/255
np.save(f'lc/{name}_{tag}.npy',m)
c=np.asarray(rgb).astype(np.float32)/255
ov=c*(.25+.75*m[...,None]); edge=cv2.dilate(cv2.Canny((m*255).astype(np.uint8),60,120),np.ones((2,2),np.uint8))>0; ov[edge]=[1,0,0]
for x,y,l in P.get('pts',[]): cv2.circle(ov,(int(x*W),int(y*H)),6,(0,1,0) if l else (1,0,1),-1)
Image.fromarray((np.clip(ov,0,1)*255).astype(np.uint8)).crop((0,0,W,int(H*.62))).save(f'lc/{name}_{tag}_ov.png'); print('ok',m.mean())
