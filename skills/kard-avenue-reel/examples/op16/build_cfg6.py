import json
T=json.load(open('timeline6.json')); LN=T['lines']; END=T['total']
base=json.load(open('reel5.json')); keep={k:v for k,v in base.items() if k not in ('scenes','title')}
keep['xfade']=.22
CAP=["This card holds the most painful moment of Marineford.","OP-16, The Time of Battle, brings back the Marineford war.","Ace was already free...","All he had to do was run.",
"The Whitebeard Pirates risked their lives to free him.","But Akainu insulted Whitebeard, the man Ace called his father.","Ace turned back...","Fire against magma.",
"The problem: magma can burn fire.","Then Akainu went for Luffy, Ace's little brother.","Ace took the blow...","With his own body.","And Ace left us...","with a smile.",
"That fight is now a card: Ace and Akainu, in OP-16, The Time of Battle.","On this card, Ace can give Rush to a Luffy or Whitebeard Pirates Character with 8000+ power.",
"And Akainu is one of the first three Manga Rares in a single set.","The cards, and more OP-16, are at Kard Avenue.","Follow Kard Avenue, and download the app now."]
SPLIT={1:(.48,"OP-16, The Time of Battle,","brings back the Marineford war.","OP-16, The Time of Battle,","mengangkat perang Marineford."),
 5:(.52,"But Akainu insulted Whitebeard,","the man Ace called his father.","Tapi Akainu menghina Whitebeard,","orang yang Ace sebut ayahnya."),
 8:(.36,"The problem:","magma can burn fire.","Masalahnya,","magma bisa membakar api."),
 9:(.62,"Then Akainu went for Luffy,","Ace's little brother.","Lalu Akainu mengincar Luffy,","adik Ace."),
 14:(.373,"That fight is now a card:","Ace and Akainu, in OP-16, The Time of Battle.","Pertarungan itu sekarang jadi kartu:","Ace dan Akainu, di OP-16, The Time of Battle."),
 15:(.45,"On this card, Ace can give Rush","to a Luffy or Whitebeard Pirates Character with 8000+ power.","Di kartu ini, Ace bisa memberi Rush","ke Luffy atau kru Whitebeard, yang power-nya delapan ribu ke atas.")}
def ln(i,part=None):
    a,b,t=LN[i]
    if part is None: return (t,CAP[i],a,b)
    f,c1,c2,v1,v2=SPLIT[i]; m=a+(b-a)*f
    return (v1,c1,a,m) if part==0 else (v2,c2,m,b)
def mid(i): f=SPLIT[i][0]; a,b,_=LN[i]; return a+(b-a)*f
def pre(name,fn,keys,world=None,**k):
    d=dict(type='prerender',frames='../w_'+name,world_fn=fn,keys=keys,**k)
    if world: d['world']=world
    return d
def mac(img,fr,to,**k): d=dict(type='macro3d',img=img,**k); d['from']=fr; d['to']=to; return d
S=lambda i:LN[i][0]-.18
SC=[
 (0.0, pre('h6','hook',[[.3,'edge-on'],[1.0,'orbit'],[3.2,'face + hit']],world={'img':'ace_l.png','foot':['PORTGAS.D.ACE · OP16-001','THE TIME OF BATTLE'],'speed':1.6,'hit':2.15}), [ln(0)]),
 (S(1), pre('box6','cardw',[[.2,'box slams in'],[1.6,'sweep']],world={'img':'op16_box_jp.png','world':'ink','card':False,'lines':True,'h':(1080,1220),'yaw':(-.38,.08),'pitch':(.08,.02),'hit':.08,'sweep':(.2,1.5),'foot':['ONE PIECE CARD GAME','BOOSTER PACK OP-16']},trans='glitch',xfade_in=.15,sfx=[[.08,'impact',.35]],badges=[{'text':'OP-16 · THE TIME OF BATTLE','at':.2,'hl':True}]), [ln(1,0)]),
 (mid(1)-.1, pre('war6','war',[[.3,'manga space'],[1.2,'ink to colour']],world={'at':.35},trans='ink',xfade_in=.3,sfx=[[.35,'impact',.35]]), [ln(1,1)]),
 (S(2), pre('ace6','cardhit',[[.3,'push'],[2.9,'hit: run']],world={'img':'ace_l.png','bg':'ink','impact':[2.85],'foot':['PORTGAS.D.ACE · OP16-001','WHITEBEARD PIRATES']},trans='zoom',xfade_in=.25,badges=[{"text":"ACE IS FREE","at":.3,"hl":True}]), [ln(2),ln(3)]),
 (S(4), pre('wb6','cardhit',[[.3,'drop in'],[2.2,'sweep']],world={'img':'newgate.png','bg':'arena','drop':True,'impact':[.28,3.3],'yaw':(-.30,.06),'foot':['EDWARD.NEWGATE · OP16-003','WHITEBEARD PIRATES']},trans='whip',xfade_in=.22,sfx=[[.28,'impact',.4],[3.3,'impact',.3]],badges=[{"text":"THE WHITEBEARD PIRATES","at":.4,"hl":True}]), [ln(4)]),
 (S(5), pre('sak6','cardhit',[[.3,'Akainu card drops, lines']],world={'img':'sakazuki_manga.png','bg':'noir','drop':True,'impact':[.28],'lines_at':.25,'h':(1060,1200),'yaw':(-.25,.05),'glow':(.3,.12,.1),'foot':['SAKAZUKI · AKAINU','ADMIRAL · NAVY']},trans='glitch',xfade_in=.15,sfx=[[.28,'impact',.4]],badges=[{'text':'ADMIRAL AKAINU','at':.3,'hl':True}]), [ln(5,0)]),
 (mid(5)-.1, pre('c6k2','clipfull',[[.8,'clip: Akainu taunting']],world={'src':'k2','fx':0.55,'off':.4,'pan':.5,'push':(1.0,1.06)},trans='zoom',xfade_in=.15), [ln(5,1)]),
 (S(6), pre('c6k1','clipfull',[[.4,'clip: Ace in flames + hit']],world={'src':'k1','subs':False,'fx':0.5,'off':.2,'push':(1.0,1.08),'rate':1.2,'impact':[.05],'lines':True},trans='glitch',xfade_in=.12,sfx=[[0,'fire',.45]]), [ln(6)]),
 (S(7), pre('split6','split',[[.5,'split opens'],[1.5,'faces']],trans='whip',xfade_in=.15,sfx=[[.35,'impact',.35]]), [ln(7)]),
 (S(8), pre('c6k3','clipfull',[[.8,'clip: I am magma + hit']],world={'src':'k3','fx':0.45,'off':0,'pan':-.4,'push':(1.0,1.07),'impact':[1.6],'lines':True},trans='glitch',xfade_in=.12,sfx=[[1.6,'impact',.4]]), [ln(8,0),ln(8,1)]),
 (S(9), pre('luf6','cardhit',[[.4,'Luffy card']],world={'img':'luffy_l.png','bg':'ink','yaw':(.32,-.04),'foot':['MONKEY.D.LUFFY · OP16-022',"ACE'S LITTLE BROTHER"]},trans='whip',xfade_in=.18,badges=[{"text":"TARGET: LUFFY","at":.2,"hl":True}]), [ln(9,0)]),
 (mid(9)-.1, pre('c6k4','clipfull',[[.6,'clip: Luffy at his limit']],world={'src':'k4','fx':0.45,'off':.3,'push':(1.0,1.06)},trans='zoom',xfade_in=.12), [ln(9,1)]),
 (S(10), pre('c6k5','clipfull',[[.3,'clip: the fist + big hit']],world={'src':'k5','subs':False,'fx':0.5,'off':.55,'push':(1.0,1.08),'rate':.85,'impact':[.15,.7],'lines':True},trans='glitch',xfade_in=.1,sfx=[[.15,'impact',.5],[.7,'impact',.4]]), [ln(10)]),
 (S(11), pre('shield6','splitv',[[.5,'panels'],[1.4,'Luffy / Ace']],world={'imgs':['luffy_l.png','ace_l.png'],'names':['LUFFY','ACE'],'mid':'BROTHERS','mid_at':.6,'foot':['ACE SHIELDS LUFFY','MARINEFORD']},trans='focus',xfade_in=.25), [ln(11)]),
 (S(12), pre('c6k6','clipfull',[[.8,'clip: Ace smiles'],[2.4,'white']],world={'src':'k6','fx':0.45,'off':0,'push':(1.0,1.06),'rate':.95},trans='leak',xfade_in=.35), [ln(12),ln(13)]),
 (S(14), pre('ink6','inkcard',[[.2,'white'],[.6,'ink floods the JP card']],world={'at':.3},trans='leak',xfade_in=.2,sfx=[[.3,'metal_whoosh',.35]]), [ln(14,0)]),
 (mid(14)-.1, pre('duel6','duel',[[.4,'cards slam in, VS'],[2.4,'hit on names']],world={'vs_at':.3},trans='whip',xfade_in=.15,sfx=[[.3,'impact',.45]]), [ln(14,1)]),
 (S(15), pre('rule6','rule',[[.6,'effect text lit'],[4.2,'8000+ / Rush lines']],world={'split':round(mid(15)-S(15),2)},trans='zoom',xfade_in=.2,sfx=[[0,'metal_whoosh',.3]],badges=[{'text':'LEADER EFFECT · RUSH','at':.2,'hl':True},{'text':'POWER 8000+ · GAINS RUSH','at':round(mid(15)-S(15)+.1,2),'hl':True}]), [ln(15,0),ln(15,1)]),
 (S(16), pre('ring6','payoff',[[.4,'ring'],[2.6,'fan']],world={'at':[.1,.6,1.1],'fan':1.8,'cards':['jp_kuzan_manga.png','jp_borsalino_manga.png','jp_sakazuki_manga.png'],'sub':'3 MANGA RARES · ONE SET · A FIRST'},trans='iris',xfade_in=.3,badges=[{"text":"MANGA RARE · COMIC PARALLEL","at":.2,"hl":True}]), [ln(16)]),
 (S(17), pre('deal6','deal',[[.3,'cards dealt in'],[2.2,'sweep across the spread']],world={},trans='whip',xfade_in=.2,sfx=[[.08,'metal_whoosh',.35],[.48,'impact',.3],[1.08,'impact',.3]],badges=[{"text":"IN STOCK · KARD AVENUE","at":.2,"hl":True}]), [ln(17)]),
 (S(18), dict(type='end_card',img='23_follow_us_cta.jpg',punch=.4), [ln(18)]),
]
SRC={'k1':2.0,'k2':20.4,'k3':92.2,'k4':103.6,'k5':177.4,'k6':206.3}
out=[]; clips=[]
for k,(st,s,lines) in enumerate(SC):
    en=SC[k+1][0] if k+1<len(SC) else END; s['dur']=round(en-st,3)
    s['vo']=' '.join(l[0] for l in lines); s['caption']=' '.join(l[1] for l in lines)
    g=[[l[1],round(l[2]-st,2),round(l[3]-st,2)] for l in lines]; s['vo_window']=[g[0][1],g[-1][2]]
    if len(g)>1: s['caption_groups']=g
    s['beat']=f"Shot {k+1}"
    if s.get('world_fn')=='clipfull':
        w=s['world']; a=SRC[w['src']]+w.get('off',0); clips.append([round(a,3),round(a+s['dur']*w.get('rate',1),3),round(st,3)])
    out.append(s)
cfg=dict(keep); cfg.update(title="Reel 1 — Api Lawan Magma (OP-16) v3",voiceover='vo_reel1b.wav',voiceover_offset=0,scenes=out)
json.dump(cfg,open('reel.json','w'),indent=1,ensure_ascii=False)
T['clips']=clips; json.dump(T,open('timeline6.json','w'),indent=1,ensure_ascii=False)
for k,s in enumerate(out): print(k+1,round(SC[k][0],2),s['dur'],s.get('world_fn',s['type']))
