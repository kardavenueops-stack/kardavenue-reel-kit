"""start here. Copy this file for a new video, then replace the worlds, shots and captions.
  python3 mulai.py cek out.jpg 0.5 1.9 2.1 3.0      quick contact sheet at chosen seconds
  python3 mulai.py render 0 2 & python3 mulai.py render 1 2      two processes, skips finished frames
KARD_W=540 preview, KARD_W=1080 final. The worlds below only test the engine: never ship them, every video gets its own."""
from alat import *
import batu,korup
def uji_a(t,u,card=True):# wet floor + chrome: planar reflection and traced metal
    s=Scene(); lantai_(s,'ua','#0b1830','#16305a',0,.2); gunung2(s,'#141c40','#3c4684',34)
    for i in range(12): pilar(s,(-1)**i*(3.6+.35*(i//2)),3-i*3.4,7+i*.7,.55,'#5a6cae')
    O_(s,1.5,T(0,2.6+.15*math.sin(t*1.3),0),'#eef2ff',CH); To(s,2.4,.13,T(0,2.6,0)@R('x',70+20*math.sin(t*.8))@R('z',t*30),'#ffd27a',GD)
    l=cahaya('ua','#070b22','#27306a','#f0a884','#3c4274',pts=[(-4,5,3,1.4,.6,.3,8),(4,5,3,.3,.8,1.4,8)]); l.update(rt=dict(gi=.7,ao=.3),mirror=dict(y=0,k=1.,r0=.5,rough=.12,ripple=.15))
    return s,l,fx(t,(.9,.75,.5),7)
def uji_b(t,u,card=True):# shafts of light through dust
    s=Scene(); lantai_(s,'ub','#1c0f24','#3a1c40',0,.4); gunung2(s,'#24102c','#5a2a58',40)
    for i in range(10): rantai(s,(-1)**i*(2.6+.5*i),13,-i*2.2,6,1.2,'#9aa4c8',.3)
    for i in range(7): kristal(s,T((-1)**i*(2.4+.6*i),0,1-i*2.4)@R('z',(-1)**i*-14),2.2+.4*i,'#4fe0c8',i)
    l=cahaya('ub','#0a0614','#2a1440','#c06a9a','#3a1c48',pts=[(0,6,4,1.2,.9,1.4,9)]); l.update(rt=dict(gi=.7,ao=.3),vol=V_((1.,.8,1.),.003))
    return s,l,fx(t,(1.,.8,.9),9)
# name, start second, world, camera keys (u,eye,target,fov,roll), card label
SHOTS=[('a',0.,uji_a,[(0,(-2.2,2.2,13),(0,3.2,0),58,-2),(1,(1.4,3.4,10),(0,2.9,0),56,0)],None),
       ('b',2.,uji_b,[(0,(2.,2.4,14),(0,4,-4),62,2),(1,(-.6,3.6,11),(0,4,-4),60,0)],None)]
END=4.; FPS=30; CAPS=[(0.,1.8,'Planar reflection',0),(2.1,3.9,'Volumetric light',1)]   # start, end, one line, 1 = second voice (gold)
TRANS={'b':('ledak',.95,.30)}   # into this shot: runtuh | susun | ledak, seconds before the cut, seconds after
GLITCH=[]                        # (start,end) seconds: time corrupts
def dunia(i,t,lt=None):
    a=SHOTS[i][1]; b=SHOTS[i+1][1] if i+1<len(SHOTS) else END; return jepret(SHOTS[i][2],t,((lt or t)-a)/(b-a),SHOTS[i][3])
_C={}
def beku_(i,t):
    if (i,t) not in _C: _C[(i,t)]=dunia(i,t)
    return _C[(i,t)]
def frame(t):
    i=[k for k,s in enumerate(SHOTS) if t>=s[1]][-1]; im=dunia(i,t); st=SHOTS[i][1]
    tr=TRANS.get(SHOTS[i][0])
    if tr and t-st<tr[2]:
        kd_,pr,po=tr; o=beku_(i-1,st-1/FPS); e=t-st
        im=batu.runtuh(o,im,1,e/po) if kd_=='runtuh' else batu.susun(im,im,1,e/po) if kd_=='susun' else batu.ledak(o,im,1,(e+.10)/(po+.10))
    elif i+1<len(SHOTS) and SHOTS[i+1][0] in TRANS:
        kd_,pr,po=TRANS[SHOTS[i+1][0]]; n=SHOTS[i+1][1]; x=1-(n-t)/pr
        if x>0: im=batu.runtuh(im,None,x,0) if kd_=='runtuh' else batu.susun(im,beku_(i+1,n),x,0) if kd_=='susun' else batu.ledak(im,beku_(i+1,n),min(1,x*pr/(pr-.10)),max(0,(t-(n-.10))/(po+.10)))
    for a,b in GLITCH:
        if a<t<b: im=korup.korup(im,min(1,(t-a)/(b-a)*1.2),t,[beku_(k,SHOTS[k][1]+.6) for k in range(len(SHOTS))],3)
    c=[q for q in CAPS if q[0]<=t<q[1]]; return lapis(im,c[-1][2] if c else None,SHOTS[i][4],(255,214,74) if c and c[-1][3] else (255,255,255))
if __name__=='__main__':
    if sys.argv[1]=='cek':
        F=[np.array(Image.fromarray(frame(float(x))).resize((360,640))) for x in sys.argv[3:]]; Image.fromarray(np.hstack(F)).save(sys.argv[2])
    else:
        out=os.environ.get('KARD_OUT','fr'); os.makedirs(out,exist_ok=True); k,m=int(sys.argv[2]),int(sys.argv[3])
        for f in range(k,int(END*FPS),m):
            p=f'{out}/{f:05d}.jpg'
            if not os.path.exists(p): Image.fromarray(frame(f/FPS+1e-5)).save(p+'.tmp','JPEG',quality=96); os.rename(p+'.tmp',p)
        print('done',k)
