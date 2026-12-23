from run import *
CAP=[(0.05,1.72,"Try zooming in on\nthis Pokémon card."),(1.95,3.2,"Closer."),(3.45,4.6,"Closer."),(4.72,7.5,"Wait… it's all\njust dots?"),
(7.95,9.48,"From those tiny dots,"),(9.5,10.62,"you get a moon,"),(10.64,11.5,"a sun,"),(11.52,12.95,"even a Pikachu."),
(13.1,13.95,"The artist's name is"),(15.36,17.0,"And Kayama does more\nthan draw cards."),(17.35,18.7,"Kayama studied biology,"),(18.76,20.5,"then went on to make\ngames and comics."),(20.8,22.1,"Kayama even lived in Berlin,"),(22.15,24.2,"and turned that life\ninto a comic."),
(24.65,25.98,"In 2023,"),(26.0,28.2,"Kayama joined Pokémon\nwith this Machoke."),(28.55,29.5,"Look closely."),(29.6,31.45,"The Machoke are helping\nsomeone move house."),(31.65,33.12,"One carries the load,"),(33.15,34.38,"one's on the ladder,"),(34.45,35.6,"one's in the truck."),(35.8,37.2,"One card,"),(37.2,39.4,"and you can explore\nthe house floor by floor."),
(39.7,42.05,"On Dottler, the evening sky\nis built from dots:"),(42.35,43.95,"orange, red,\nall the way to blue."),(44.2,46.5,"Salvatore's room is packed\nwith tiny things."),(46.75,47.85,"The longer you look,"),(47.87,49.2,"the more you find."),(49.55,51.7,"And that grumpy Pikachu\nfrom Pokémon's 30th?"),(51.85,53.2,"That's Kayama's too."),(53.5,55.85,"In Delta Reign,\nthere's a Pincurchin,"),(55.95,57.35,"hiding among the coral."),
(57.6,60.05,"So if you've only ever\nglanced at these cards,"),(60.15,62.05,"you may have missed a lot."),(62.35,63.4,"Want a closer look?"),(63.45,65.35,"This moving-day Machoke\nis at Kard Avenue,"),(65.5,67.35,"Ninjask and Wugtrio too!"),(67.5,68.8,"Like stories like this?")]
_lg={}
def logo(W):
    if W not in _lg: im=Image.open(K+'/assets/07_kard_logo.png').convert('RGBA'); im=im.crop(im.getbbox()); w=int(370*W/1080); _lg[W]=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
    return _lg[W]
def overlay(a,t,cap=True):
    from PIL import ImageFilter
    H,W=a.shape[:2]; k=W/1080; im=Image.fromarray(a).convert('RGBA'); lay=Image.new('RGBA',im.size,(0,0,0,0)); lg=logo(W); x,y=(W-lg.width)//2,int(150*k-lg.height/2)+0; lay.alpha_composite(lg,(x,y)); 
    c=[c for c in CAP if c[0]<=t<c[1]]
    if cap and c:
        f=font(int(64*k)); d=ImageDraw.Draw(lay); L_=c[0][2].split('\n'); y0=1560*k-(len(L_)-1)*37*k; 
        for i,s in enumerate(L_): d.text((W/2,y0+i*74*k),s,font=f,fill=(255,255,255,255),anchor='mm')
    A_=np.array(lay)[...,3]; sh=cv2.GaussianBlur(A_.astype(np.float32),(0,0),9*k)*1.25+cv2.GaussianBlur(A_.astype(np.float32),(0,0),2.5*k)*.6; sh=np.clip(sh/255*.8,0,.80)[...,None]; o=a.astype(np.float32)*(1-sh)+np.array([8,8,10])*sh; o=Image.fromarray(o.astype(np.uint8)).convert('RGBA'); o.alpha_composite(lay); return np.array(o.convert('RGB'))
_po={}
def poster(t):
    W,H=Q['W'],Q['H']
    if 'p' not in _po: _po['p']=np.array(Image.open(K+'/assets/23_follow_us_cta.jpg').convert('RGB'))
    p=_po['p']; h,w=p.shape[:2]; z=1+.035*np.clip((t-68.85)/3.1,0,1); s=max(W/w,H/h)*z; M=np.float32([[s,0,W/2-w/2*s],[0,s,H/2-h/2*s]]); return cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
CUTS=sorted([(v[0],v[1],k) for k,v in SH.items()])
def raw(t):
    if t>=68.85: return poster(t)
    for a,b,k in CUTS:
        if a<=t<b: return SH[k][2](t)
    raise ValueError(t)
