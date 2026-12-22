import cv2, numpy as np
from PIL import Image
D='/tmp/v33/dl/'; A='/tmp/v33/work/assets/'
def rr_alpha(im,r=.045):
    w,h=im.size; m=Image.new('L',(w,h),0)
    from PIL import ImageDraw; ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),int(w*r),fill=255)
    im=im.convert('RGBA'); a=np.minimum(np.array(im)[...,3],np.array(m)); im.putalpha(Image.fromarray(a)); return im
# box: flood-fill white bg from corners
b=cv2.imread(D+'box/130fa0a4d4e21aa659ff8ce54e2985d7297658af4548f9b05176dffe8b16d856.jpg')
h,w=b.shape[:2]; mask=np.zeros((h+2,w+2),np.uint8)
for p in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]:
    cv2.floodFill(b.copy(),mask,p,0,(6,6,6),(6,6,6),cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
a=255-mask[1:-1,1:-1]; a=cv2.erode(a,np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(a,(3,3),0)
rgba=np.dstack([b[...,::-1],a]); ys,xs=np.where(a>10)
Image.fromarray(rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(A+'box_as.png')
# open display box too
b=cv2.imread(D+'box/562451451083565da367f0924a9296afad3ad092872dc54eae2db766742ed971.jpg')
mask=np.zeros((h+2,w+2),np.uint8)
for p in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]:
    cv2.floodFill(b.copy(),mask,p,0,(6,6,6),(6,6,6),cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
a=255-mask[1:-1,1:-1]; a=cv2.erode(a,np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(a,(3,3),0)
rgba=np.dstack([b[...,::-1],a]); ys,xs=np.where(a>10)
Image.fromarray(rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(A+'box_open_as.png')
# pack: drop cyan halo (low alpha glow), keep solid pack
p=np.array(Image.open(D+'product_pack_kmqoi.webp').convert('RGBA'))
al=p[...,3]; solid=(al>235).astype(np.uint8)*255
n,lab,st,_=cv2.connectedComponentsWithStats(solid); k=1+np.argmax(st[1:,4]); solid=np.where(lab==k,255,0).astype(np.uint8)
solid=cv2.morphologyEx(solid,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); solid=cv2.erode(solid,np.ones((3,3),np.uint8)); solid=cv2.GaussianBlur(solid,(3,3),0)
p[...,3]=solid; ys,xs=np.where(solid>10); Image.fromarray(p[ys.min():ys.max()+1,xs.min():xs.max()+1]).save(A+'pack_as.png')
# crasher wake: deskew via min-area quad of alpha
c=np.array(Image.open(D+'illust_m7_113_m01h7.webp').convert('RGBA'))
m=(c[...,3]>128).astype(np.uint8)
cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); cnt=max(cnts,key=cv2.contourArea)
hull=cv2.convexHull(cnt).reshape(-1,2).astype(np.float32)
s=hull.sum(1); d=hull[:,0]-hull[:,1]
tl=hull[np.argmin(s)]; br=hull[np.argmax(s)]; tr=hull[np.argmax(d)]; bl=hull[np.argmin(d)]
print('corners',tl,tr,br,bl)
H=1100; W=int(H*63/88)
src=np.float32([tl,tr,br,bl]); dst=np.float32([[0,0],[W-1,0],[W-1,H-1],[0,H-1]])
M=cv2.getPerspectiveTransform(src,dst); o=cv2.warpPerspective(c,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
im=Image.fromarray(o).convert('RGB')
from PIL import ImageFilter; im=im.filter(ImageFilter.UnsharpMask(1.2,60,2))
rr_alpha(im,.05).save(A+'c_wake.png')
for f in ['box_as','box_open_as','pack_as','c_wake']: print(f,Image.open(A+f+'.png').size)
