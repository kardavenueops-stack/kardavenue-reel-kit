"""Sound for Video 35 (the picture is never touched).  python3 mix35.py -> mix.wav"""
from foley import *
from paths import VO
from cuts import TR
PAN={'R':(.5,-.5),'L':(-.5,.5)}
def timeline():
    # cuts: only air, each type its own weight
    for i,(c,k) in enumerate(TR):
        if c in(53.3,57.4,18.72,24.35): continue      # own sound below
        if k.startswith('whip'): p=PAN.get(k[-1],(0,0)); put(whoosh(.40,260,[1300,1050,1550][i%3],.55),c-.23,.085,p[0],p[1])
        elif k=='zoom': put(whoosh(.55,140,760,.62,200),c-.34,.10)
        elif k=='focus': put(whoosh(.5,500,230,.4,130),c-.22,.055)
        elif k=='leak': put(whoosh(.9,180,620,.5,160),c-.42,.06)
        elif k=='glitch': put(zap(.22),c-.07,.045)
    # hook: camera glides down, nosepiece turns (soft wood-ish detent, no click), dive
    put(whoosh(1.5,120,520,.6,160),.15,.085); 
    for a in(2.05,3.45): put(whoosh(.40,240,560,.5),a-.04,.035,-.25,.25); put(mount(),a+.095,.21); put(lp(pack('switch',.82),5200),a+.32,.06)
    put(whoosh(1.25,160,900,.62,150),3.75,.11)
    put(whoosh(1.9,130,340,.5,150),4.9,.05,-.3,.3)
    # dots lift (one smooth breath), then each shape gathers and lands round
    put(whoosh(1.7,110,360,.45,170),7.45,.085,-.35,.35); put(swell(98,147,1.75,.75),7.6,.055)
    for c,f,d,p in((9.55,147,.36,-.1),(10.92,196,.34,.1),(11.85,262,.30,0)): put(whoosh(d+.12,170,620,.8,300),c-d,.085,.3*(-1 if p>=0 else 1),p); put(bloop(f,.46),c,.10,p); put(thud(f*.45,.24,.05),c,.045,p)
    put(bloop(392,.22,-.5),12.2,.045,.1)
    # loupe over the credit, name lands
    put(whoosh(.8,220,520,.5),13.05,.045,-.4,.4); put(whoosh(.4,200,900,.7),13.75,.07); put(wood(210,.22),14.36,.09,-.15); put(wood(262,.22),14.53,.09,.15)
    # brush on paper
    put(whoosh(.95,130,360,.45,150),15.42,.036,-.4,.35); put(whoosh(.6,170,300,.6,140),16.42,.022,.3,-.1); put(bloop(233,.34),16.78,.045,.1)
    # water
    for i,a in enumerate((17.05,17.22,17.55,17.70,18.05,18.28,18.50)): put(bub(320+90*(i*3%5),.10),a,.050,(-.4,.3,.1,-.2,.4)[i%5])
    # little game, then comic pages
    put(blip(520,780,.09),18.74,.028); put(blip(560,840,.09),19.33,.030); put(blip(880,880,.05),19.02,.020); put(blip(1170,1170,.09),19.08,.020); put(whoosh(.5,240,800,.5),19.5,.05); put(whoosh(.45,260,900,.45),19.82,.05,.25,-.2)
    put(train(1.65),20.62,.075,.65,.25); put(whoosh(1.9,150,420,.45,160),22.1,.055,-.2,.2)
    # moving day: digits land soft on cardboard, flaps open, card slides out
    put(whoosh(.4,240,900,.5),24.12,.07)
    for i in range(4): put(box_(.2),24.79+.13*i,.105,-.35+.23*i); put(wood(165+22*i,.16),24.79+.13*i,.05,-.35+.23*i)
    put(box_(.26),25.55,.09); put(whoosh(.7,160,900,.55),25.78,.08); put(bloop(175,.4),26.32,.09)
    for i in range(4): put(puff(.18),25.86+.05*i,.05,-.35+.23*i)
    put(whoosh(.75,220,560,.55),28.5,.05,.4,-.05); put(thud(120,.18,.3),29.25,.06)
    # house: weight, wooden ladder, truck, floors
    put(puff(.24),29.95,.06,-.2); put(thud(78,.26,.25),32.0,.12); put(thud(72,.26,.25),32.7,.09); 
    for a,f in((33.32,250),(33.68,275),(34.04,300)): put(wood(f,.16),a,.065,.2)
    put(box_(.3),34.62,.10); put(thud(66,.3,.3),34.64,.10); put(whoosh(2.6,110,330,.5,140),36.3,.05)
    for a,f in((36.95,196),(37.85,247),(38.75,294)): put(wood(f,.2),a,.055)
    # Dottler: breeze + grass, sky painted in three passes (soft wet dabs, low, never ticking)
    put(whoosh(1.6,150,360,.5),39.7,.045)
    for t0,f,n in((42.36,150,5),(42.96,185,4),(43.36,225,5)): put(whoosh(.46,150,430,.6,220),t0-.16,.07,-.35,.35); put(bloop(f,.38),t0+.16,.085,(-.2,0,.2)[n%3])
    # Salvatore: wooden shelf, then each thing has its own material
    put(wood(230,.2),44.35,.05,-.3); put(glass(1050,.6),44.85,.018,.25); put(wood(196,.2),45.6,.05); 
    put(glass(1320,.5),46.95,.016,-.3); put(puff(.24),47.4,.10); put(thud(135,.16,.5),48.3,.09); put(glass(1180,.6),48.98,.018,.2); put(whoosh(.4,200,600,.5),49.0,.04)
    # jungle: leaves, small electric crackles on the sparks
    put(whoosh(1.2,170,520,.4,200),49.3,.05,-.4,.4)
    for a,p in((49.95,-.4),(50.65,.4),(51.35,-.2)): put(zap(.26),a,.036,p)
    put(zap(.34),51.72,.05); put(thud(95,.2,.2),51.95,.07)
    put(splash(),53.12,.105,-.2,.2); [put(bub(300+70*(i*2%5),.12),a,.045,(-.4,.3,0,.45)[i%4]) for i,a in enumerate((54.4,54.55,55.15,55.32,56.35,56.95))]
    # binder: real page flips, exactly on each page
    for i in range(4): put(flip(),57.44+.52*i,.115,.45,-.45)
    put(wood(330,.13),60.35,.05,-.3); put(bloop(220,.3),61.5,.055,.25)
    # shop: loupe glides, stands take the cards
    put(whoosh(.7,220,520,.5),62.15,.045,.4,0); put(whoosh(.5,420,220,.4),63.3,.04,0,.4); put(whoosh(.45,240,950,.5),65.15,.075,.4,-.4); put(wood(185,.2),65.62,.08,-.15); put(whoosh(.5,240,1100,.5),65.95,.08,-.5,.5); put(wood(208,.2),66.36,.08,.15)
    put(whoosh(.7,170,620,.5,240),67.3,.07,-.3,.3); put(bloop(165,.4),67.85,.08); put(whoosh(.8,140,480,.35,110),68.75,.06)
if __name__=='__main__':
    timeline(); m=(out*1.25+room(out)*.16)*1.55
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',VO,'-af','highpass=f=70,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140:makeup=1.5','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float); v=v[:N]/np.abs(v).max()*.8
    fxr=np.sqrt((m**2).mean()); vr=np.sqrt((v**2).mean()); print('events',len(LOG),'fx rms',round(20*np.log10(fxr),1),'vo rms',round(20*np.log10(vr),1),'fx peak',round(np.abs(m).max(),2)); hi=[np.abs(m[int(t*SR):int((t+.5)*SR)]).max() for t in np.arange(0,71.5,.5)]; print('loudest',[ (t/2,round(h,2)) for t,h in sorted(enumerate(hi),key=lambda q:-q[1])[:6]])
    m.astype(np.float32).tofile('fx.f32'); m=m.copy(); m[:len(v)]+=v; np.clip(m,-1.5,1.5).astype(np.float32).tofile('t.f32'); subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i t.f32 -af loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000 mix.wav',shell=True)
