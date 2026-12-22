import sys, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
name=sys.argv[1]; box=[float(v) for v in sys.argv[2:6]]  # u0 v0 u1 v1 region where the character may live
model=sys.argv[6] if len(sys.argv)>6 else 'isnet-anime'
im=Image.open(f'assets/{name}.png').convert('RGBA'); W,H=im.size
rgb=Image.new('RGB',im.size,(0,0,0)); rgb.paste(im,(0,0),im)
x0,y0,x1,y1=int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)
crop=rgb.crop((x0,y0,x1,y1))
up=crop.resize((crop.width*2,crop.height*2),Image.LANCZOS)
s=new_session(model)
m=remove(up,session=s,only_mask=True,post_process_mask=True,alpha_matting=False)
m=np.asarray(m.resize(crop.size,Image.LANCZOS)).astype(np.float32)/255
full=np.zeros((H,W),np.float32); full[y0:y1,x0:x1]=m
# keep the biggest component (+ any piece > 3% of it), fill holes
b=(full>.5).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(b)
if n>1:
    big=st[1:,cv2.CC_STAT_AREA].max(); keep=np.zeros_like(b)
    for i in range(1,n):
        if st[i,cv2.CC_STAT_AREA]>.03*big: keep|=(lab==i).astype(np.uint8)
    full=full*keep
np.save(f'lc/{name}_{model}.npy',full)
c=np.asarray(rgb).astype(np.float32)/255
ov=c*(.25+.75*full[...,None]); ov[...,0]+= .5*(1-full)*0; edge=cv2.Canny((full*255).astype(np.uint8),60,120)>0
ov[edge]=[1,0,0]
Image.fromarray((np.clip(ov,0,1)*255).astype(np.uint8)).save(f'lc/{name}_{model}_ov.png'); print('ok',name,model,full.mean())
