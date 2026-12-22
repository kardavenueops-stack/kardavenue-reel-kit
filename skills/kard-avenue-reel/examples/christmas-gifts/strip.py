import sys, json
sys.argv=['kard_reel.py','reel.json','x']
import kard_reel as K
K.load('reel.json')
from PIL import Image, ImageDraw, ImageFont
c=K.CFG; t0=0; tiles=[]
for i,s in enumerate(c['scenes']):
    k = s['keys'][-1][0] if s.get('keys') else s['dur']*.5
    if s['type']=='end_card': k=1.2
    t=t0+min(k, s['dur']-.05); im=K.frame(t).convert('RGB').resize((300,533)); tiles.append((i+1,t,im)); t0+=s['dur']
cols=9; rows=(len(tiles)+cols-1)//cols
sh=Image.new('RGB',(cols*306,rows*568),(10,10,10)); d=ImageDraw.Draw(sh); f=ImageFont.truetype('fonts/Telegraf-UltraBold.otf',22)
for j,(i,t,im) in enumerate(tiles):
    x,y=(j%cols)*306+3,(j//cols)*568; sh.paste(im,(x,y+32)); d.text((x+4,y+4),f'{i}  {t:.1f}s',fill=(250,250,250),font=f)
sh.save(sys.argv[-1] if False else '/mnt/project-files/kard-reel-kit/video32-xmas/stills_v4.jpg',quality=86); print(sh.size)
