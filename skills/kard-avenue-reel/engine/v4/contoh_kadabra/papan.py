"""editorial detective board: real headlines in our own type, not copies of the sites"""
import glob,os,textwrap
from PIL import ImageFont,ImageDraw
from scenes import *
from kp import TX
def F(n,s):
    return ImageFont.truetype(sorted(glob.glob(os.environ['KARD_KIT']+f'/**/*{n}*',recursive=True))[0],s)
def klip(s,key,media,date,head,quote,url,w,M_):
    W_,H_=1000,700
    def fn(d,im):
        d.rectangle((0,0,W_,96),fill=(28,24,30)); d.text((40,48),media,font=F('UltraBold',52),fill=(255,226,120),anchor='lm'); d.text((W_-40,48),date,font=F('Regular',38),fill=(236,232,222),anchor='rm')
        y=132
        for ln in textwrap.wrap(head,20): d.text((40,y),ln,font=F('UltraBold',82),fill=(20,16,20)); y+=92
        if quote:
            y+=16; q=textwrap.wrap(quote,34); d.rectangle((40,y,56,y+len(q)*56),fill=(214,40,44))
            for ln in q: d.text((80,y),ln,font=F('Regular',46),fill=(60,44,48)); y+=56
        d.line((40,H_-92,W_-40,H_-92),fill=(150,138,120),width=3); d.text((40,H_-52),url,font=F('Regular',30),fill=(96,84,74),anchor='lm')
    h=w*H_/W_
    s.add(one(prism(rrect(w,h,.04),.05)),{**FL,'tex':TX('nw_'+key,W_,H_,'#e8dcbc',fn),'emis':.12,'spec':.05,'rough':.95},M_)
def pin(s,x,y,z,col='#d8242c'):
    s.add(one(sph(.22,14),col),{**FL,'rough':.3,'spec':.9},T(x,y,z))
def datar(x,y,z,ry): return T(x,y,z)@R('y',ry)@R('x',-90)
def benang(s,pts): s.add(one(tube(np.array(pts,float),.035,5),'#e0262e'),{**FL,'emis':.7,'nosh':1})
def meja(s,t):
    lantai_(s,'mj_f','#0c0604','#1a0e08',-1.2,.35)
    bx(s,17,1,22,T(0,-.55,0),'#2c170a'); bx(s,16,.1,21,T(0,0,0),'#4a2e1a')
    q=RS(23)
    for sg in(-1,1):
        for j in range(7):
            z=-18-j*13; x=sg*(13+j*1.5); h=14+q.uniform(0,10)
            bx(s,7,h,6,T(x,h/2-1,z),'#2e3440')
            for k in range(int(h/3)): bx(s,5.6,.3,.3,T(x,k*3+1,z+3.1),'#c89a40')
    for i in range(40):
        y=(q.uniform(0,20)-t*q.uniform(.3,.9))%20
        bx(s,.9,.03,1.2,T(q.uniform(-22,22),y,q.uniform(-70,-18))@R('x',i*40+t*30)@R('z',i*55),'#d8ceb0')
def kaca(s,x,y,z):
    s.add(one(torus(1.15,.17,48,10),'#c8a040'),{'metal':.8,'rough':.25,'spec':1.},T(x,y,z))
    tiang(s,(x+.85,y,z+.85),(x+2.6,y-.1,z+2.6),.2,'#3a1c10')
def lampu_meja(warm):
    return cahaya('mjw' if warm else 'mjc','#05040a','#100a14','#30202a','#140c14',(1.05,.86,.6) if warm else (.9,.85,.8),(.16,.14,.22),pts=[(-3,6,2,.35,.22,.1,9),(5,7,-4,.1,.14,.4,10)])
def gugat_papan(t,u,card=True):
    s=Scene(); meja(s,t)
    klip(s,'bbc','BBC News','Nov 2000','Geller sues Nintendo over Pokémon','"Nintendo turned me into an evil, occult Pokémon character."','news.bbc.co.uk/2/hi/entertainment/1003454.stm',8.6,datar(-.4,.34,.4,3))
    klip(s,'gdn','The Guardian','Des 1999','Nintendo faces £60m writ from Uri Geller',None,'theguardian.com/uk/1999/dec/29/2',5.4,datar(-3.3,.14,-4.9,14))
    klip(s,'gs','GameSpot','2000','Psychic Sues Nintendo',None,'gamespot.com',5.0,datar(3.7,.2,-4.6,-13))
    if card: kartu(s,'kdark',3.9,datar(4.5,.45,3.6,-16))
    pts=[(-3.3,.7,-6.4),(3.7,.7,-6.0),(4.5,.9,1.8),(-3.9,.8,-1.9),(-3.3,.7,-6.4)]
    benang(s,pts)
    for p in pts[:4]: pin(s,*p)
    m=sm(u,0,.45); kaca(s,-3.6+m*4.2,1.3,-1.6+m*.9) if u<.46 else None
    f=min(1,max(0,(u-.56)/.12))**2.4
    if u>.46: cap(s,T(2.2,.42+5.5*(1-f),2.9)@R('z',(1-f)*14)@S(.72))
    if u>.68:
        w=(u-.68)*3
        for i in range(2): cincin(s,(2.2,.45,2.9),(w-i*.14)*9,'#ffffff',.12*max(0,1-w),0)
    e=fx(t,(.7,.45,.2),31,(.6,.4,.2),.05)
    e['beams']=[([(-5,16,-2),(-2,16,-2),(5,.4,3),(-5,.4,3)],(.045,.035,.02))]
    return s,lampu_meja(True),e
def kembali_papan(t,u,card=True):
    s=Scene(); meja(s,t)
    klip(s,'sn','SoraNews24','30 Nov 2020','Welcome back, Kadabara?','Geller: "I am truly sorry for what I did 20 years ago."','soranews24.com/2020/11/30',8.6,datar(.2,.34,.4,-3))
    klip(s,'bbc2','BBC News','Nov 2000','Geller sues Nintendo over Pokémon',None,'news.bbc.co.uk',5.0,datar(-3.6,.14,-4.8,13))
    klip(s,'pcg','PC Gamer','2023','Nintendo brings back rare Pokémon card…','"I was a fool"','pcgamer.com',5.0,datar(3.6,.2,-4.8,-11))
    if card: kartu(s,'ksky',3.9,datar(-4.4,.45,3.7,15))
    pts=[(-3.6,.7,-6.2),(3.6,.7,-6.2),(4.0,.8,-.8),(-4.4,.9,1.9),(-3.6,.7,-6.2)]
    benang(s,pts)
    for p in pts[:4]: pin(s,*p,'#ffc53d')
    m=sm(u,.05,.8); kaca(s,-2.8+m*4.6,1.35,-.9+m*.5)
    e=fx(t,(.7,.55,.3),95,(.6,.45,.25),.05)
    e['beams']=[([(2,16,-2),(5,16,-2),(4,.4,3),(-5,.4,3)],(.05,.04,.022))]
    return s,lampu_meja(True),e
