from PIL import Image
"""original foil cards: abstract etched pattern per card, rainbow that follows the viewing angle, real names and numbers as text"""
import mesin as Z
from mesin import *
NOW=[0.]
# label: (name lines, printed code, dark, light, accent, pattern)
K=dict(
cinccino=('CINCCINO|ex','M4 117/083 SAR','#c9657a','#ffd3c4','#fff3dc','titik'),dragalge=('MEGA|DRAGALGE ex','M4 116/083 SAR','#5a2f9c','#ff7fb4','#ffd34a','arus'),floette=('MEGA|FLOETTE ex','M4 115/083 SAR','#b02c56','#ff9f8a','#ffe27a','kelopak'),
greninja=('MEGA|GRENINJA ex','M4 114/083 SAR','#0d5f7a','#46c8cf','#ffd34a','kincir'),froakie=('FROAKIE','M4 086/083 AR','#0d5f7a','#46c8cf','#fff3dc','sungai0'),greninja2=('MEGA|GRENINJA ex','M4 114/083 SAR','#0d5f7a','#46c8cf','#ffd34a','sungai1'),frogadier=('FROGADIER','M4 087/083 AR','#0d5f7a','#46c8cf','#fff3dc','sungai2'),
gwynn=('GWYNN','M5 117/081 SAR','#8a3a1c','#ffb04a','#ffe9b0','cincin'),morpeko=('MORPEKO|ex','M5 115/081 SAR','#3a1238','#ff4f9a','#ffe14a','coret'),zeraora=('MEGA|ZERAORA ex','M5 112/081 SAR','#12297a','#5fc4ff','#ffe14a','kilat'),darkrai=('MEGA|DARKRAI ex','M5 114/081 SAR','#1c0d3c','#7a3fc4','#c9ff57','mata'),
raikou=('RAIKOU|ex','M6 108/076 SAR','#5a5424','#e6d27a','#ffffff','kilat'),zinnia=('ZINNIA','M6 112/076 SAR','#7a2434','#ff9a5a','#ffe9a0','hujan'),rayquaza=('MEGA|RAYQUAZA ex','M6 110/076 SAR','#0c5a40','#3fcf8c','#ffd34a','naga'),rayquaza2=('MEGA|RAYQUAZA ex','M6 095/076 SR','#8a4a14','#ffc04a','#fff3dc','naga'),
garchomp=('MEGA|GARCHOMP Z ex','M7 111/078 SAR','#2a2f7a','#ff7a5a','#ffe27a','kristal'),absol=('MEGA|ABSOL Z ex','M7 108/078 SAR','#2c1440','#e0568a','#ffd3e0','sabit'),wake=('CRASHER|WAKE','M7 113/078 SAR','#0f3f9c','#4fc0ff','#fff3a0','ombak'),
lucario=('MEGA|LUCARIO Z ex','M7 110/078 SAR','#173a8c','#5fd8ff','#ffb199','spiral'),luc_rr=('MEGA|LUCARIO Z ex','M7 057/078 RR','#4a5a70','#c4d4e4','#ffffff','polosan'),luc_sr=('MEGA|LUCARIO Z ex','M7 096/078 SR','#12707a','#6ff0d8','#ffffff','kristal'),luc_mur=('MEGA|LUCARIO Z ex','M7 114/078 MUR','#9a6a08','#ffd84a','#fffbe0','spiral'),
charizard=('MEGA|CHARIZARD X ex','M2 110/080 SAR','#12204a','#3f9cff','#ff8a3c','api'),gengar=('MEGA|GENGAR ex','M2a 240/193 SAR','#3a1060','#b04fe0','#b8ff4a','asap'),
mew_r=('MEW','R/RGB','#a01418','#ff5a48','#ffffff','tinta'),mew_g=('MEW','G/RGB','#0c6a34','#3fdc7c','#ffffff','tinta'),mew_b=('MEW','B/RGB','#143a9c','#4f9aff','#ffffff','tinta'))
W,H=430,600
def pola(k,x,y):# height field of the etching, 0..1
    r=np.hypot(x,y);a=np.arctan2(y,x);s=lambda q:.5+.5*np.sin(q)
    if k=='titik':return s(x*34)*s(y*34)*.7+.3*s(r*16)
    if k=='arus':return s(x*9+3*np.sin(y*4)+2*np.sin(x*3+y*5))
    if k=='kelopak':return s(r*22*(1+.22*np.cos(6*a)))
    if k=='kincir':return s(a*5+r*13)
    if k[:6]=='sungai':X=x+(int(k[6])-1)*1.433;return s(y*15-3.4*np.sin(X*1.9)-1.6*np.sin(X*4.3+1))
    if k=='cincin':return s(r*30)
    if k=='coret':return s(18*(np.abs(((x*3+y*1.3)%1)-.5)*2+y*2.2))
    if k=='kilat':return s(26*(x+.22*np.abs(((y*2.6)%1)*2-1)*2))
    if k=='mata':return s(28*np.hypot(x*.62,y*1.25))
    if k=='hujan':return s(x*40+y*9)*(.5+.5*s(y*11+x*23))
    if k=='naga':return s(20*(y+.24*np.sin(x*5))+4*np.sin(x*9))
    if k=='sabit':return s(26*np.hypot(x-.35,y+.1))*s(9*np.hypot(x+.3,y))
    if k=='ombak':return s(24*np.hypot(((x*2.4)%1)-.5,((y*3.2+.5*np.floor(x*2.4))%1)-.15))
    if k=='spiral':return s(22*np.log(r+.12)+3*a)
    if k=='api':return s(y*10+5*np.abs(np.sin(x*4.2))+2.2*np.sin(x*9))
    if k=='asap':return s(9*(np.sin(x*3.1+1.4*np.sin(y*3))+np.cos(y*3.7+1.2*np.sin(x*4))))
    if k=='tinta':return s(16*np.sqrt(np.maximum(0.,.03+r+.06*np.sin(a*7)*np.minimum(1,r*4)+.03*np.sin(a*13+1)*np.minimum(1,r*4))))
    if k=='kristal':
        q=RS(5).uniform(-1.4,1.4,(26,2));D=np.stack([np.hypot(x-p[0],y-p[1]) for p in q]);D.sort(0);return np.clip((D[1]-D[0])*5,0,1)*.8+.2*s((x+y)*24)
    return s((x+y)*30)*.4
_B={}
def dasar(l):
    if l in _B:return _B[l]
    nm,code,c0,c1,ac,pt=K[l];y,x=np.mgrid[0:H,0:W].astype(np.float32);u=(x-W/2)/(H/2);v=(y-H*.46)/(H/2);h=pola(pt,u,v).astype(np.float32);A,B,C=[np.array(rgb(q),np.float32) for q in(c0,c1,ac)];r=np.hypot(u,v);g=np.clip(1.15-r*.95,0,1)[...,None];hh=h[...,None];I=A+(B-A)*(g*(.35+.65*hh));I=I*(1-.0*hh)+C*0;ln=np.clip((h-.90)/.08,0,1)[...,None];I=I*(1-ln*.55)+C*ln*.55
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);d.rounded_rectangle((20,20,W-21,H-21),14,fill=255);inn=np.array(im)/255.;im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((20,20,W-21,H-21),14,outline=(*rgb(ac),255),width=5)
    d.rounded_rectangle((20,20,W-21,74),14,fill=(*shade(c0,.72),255),outline=(*rgb(ac),255),width=4);d.text((W/2,48),'KARD AVENUE',font=font(27),fill=(*rgb(ac),255),anchor='mm');d.rounded_rectangle((20,H-76,W-21,H-21),14,fill=(*shade(c0,.72),255),outline=(*rgb(ac),255),width=4);q=32
    while font(q).getlength(code)>W-70:q-=1
    d.text((W/2,H-48),code,font=font(q),fill=(255,255,255,255),anchor='mm');L_=nm.split('|');y0=H*.46
    for i,s in enumerate(L_):
        q=88
        while font(q).getlength(s)>W-74:q-=1
        if len(L_)>1 and i==0 and s=='MEGA':q=52
        d.text((W/2,y0+(i-(len(L_)-1)/2)*76),s,font=font(q),fill=(255,255,255,255),anchor='mm',stroke_width=7,stroke_fill=(*shade(c0,.38),255))
    O=np.array(im).astype(np.float32);o=O[...,3:]/255;silver=np.array([206,212,222],np.float32)*(.86+.14*np.sin((x+y)*.9))[...,None];inn=inn[...,None].astype(np.float32);I=silver*(1-inn)+I*inn;gy,gx=np.gradient(h);em=((gx*-.6+gy*-.8)*150)[...,None]*inn
    _B[l]=(np.clip(I+em,0,255)*(1-o)+O[...,:3]*o,(1-o*.80)[...,0]*(.55+.45*inn[...,0]),h*.9+(u*.9+v*.6),(u*.75+v*.55)*.62);return _B[l]
_ID={}
ASLI=dict(greninja='greninja_sar',greninja2='greninja_sar',darkrai='darkrai_sar',rayquaza='rayquaza_sar',rayquaza2='rayquaza_sr',lucario='lucario_sar',luc_rr='lucario_rr',luc_sr='lucario_sr',luc_mur='lucario_mur',**{k:k for k in('cinccino','dragalge','floette','froakie','frogadier','gwynn','morpeko','zeraora','raikou','zinnia','garchomp','absol','wake','charizard','gengar','mew_r','mew_g','mew_b')})
RW,RH_=1002,1400;_R={};_yx=np.mgrid[0:RH_,0:RW].astype(np.float32);_q=(_yx[1]/RH_*.75+_yx[0]/RH_*.55)*.62
def foil(l,ang):
    """real card scan, whole and untouched; only a thin band of light travels over the surface"""
    if l not in ASLI:return foil_(l,ang)
    if l not in _R:_R[l]=cv2.cvtColor(cv2.resize(cv2.imread(f'tex/{ASLI[l]}.png')[...,:3],(RW,RH_),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
    s=(_q-NOW[0]*.30-ang*1.4+100)%1;b=np.exp(-((s-.5)/.06)**2)*34;im=cv2.merge([cv2.add(_R[l][...,i],(b*g).astype(np.uint8)) for i,g in enumerate((1.,.97,.90))]+[np.full((RH_,RW),255,np.uint8)]);im=np.ascontiguousarray(im)
    if l not in _ID:_ID[l]=tex('foil_'+l,im)
    else:kit.L.tex_set(_ID[l],RW,RH_,im.ctypes.data_as(kit.bp))
    return _ID[l]
def foil_(l,ang):
    I,m,p,q=dasar(l);t=NOW[0];ph=(p+ang*2.2+t*.16)*6.2832;R_=np.stack([np.cos(ph),np.cos(ph-2.094),np.cos(ph+2.094)],-1)*.5+.5;s=(q-t*.30-ang*1.4+100)%1;sk=np.exp(-((s-.5)/.075)**2)+.45*np.exp(-((s-.68)/.03)**2);a=(m*(.17+.60*sk))[...,None];o=I*(1-a*.72)+R_*255*a*.62+(m*sk)[...,None]*62
    im=np.dstack([o.clip(0,255).astype(np.uint8),np.full((H,W),255,np.uint8)]);im=np.ascontiguousarray(im)
    if l not in _ID:_ID[l]=tex('foil_'+l,im)
    else:kit.L.tex_set(_ID[l],W,H,im.ctypes.data_as(kit.bp))
    return _ID[l]
NM={'MEGA|GRENINJA':'greninja','MEGA|DARKRAI':'darkrai','MEGA|RAYQUAZA':'rayquaza','MEGA|LUCARIO Z':'lucario','MEW|MERAH':'mew_r','MEW|HIJAU':'mew_g','MEW|BIRU':'mew_b'}
def _belakang(d,im):
    im.paste(Image.open('tex/back.jpg').convert('RGB').resize((860,1200),Image.LANCZOS),(0,0))
def kartu(s,label,h,M,c=None,c2=None,polos=0.,emis=.42):
    l=NM.get(label,label);w=h*.716;rr=rrect(w,h,.036*h);ang=float(M[0,2])+.6*float(M[1,2])
    t=TX('kt_blk',860,1200,'#101014',_belakang) if polos else foil(l,ang)
    s.add(one(prism(rr,.03)),{**FL,'tex':t,'emis':emis+.06} if (polos or l not in ASLI) else {**FL,'tex':t,'tint':.51,'emis':777.,'nosh':1},M@T(0,0,.012));s.add(one(prism(rr,.05),'#f4efe4'),FL,M@T(0,0,-.045));s.add(one(prism(rr,.02)),{**FL,'tex':TX('kt_blk',860,1200,'#101014',_belakang),'emis':.3},M@T(0,0,-.05)@R('y',180))
Z.kartu=kartu
import w1,w2,w3
for m in(w1,w2,w3):m.kartu=kartu
