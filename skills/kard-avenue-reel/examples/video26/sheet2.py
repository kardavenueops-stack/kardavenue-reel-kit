import json,os,sys
from PIL import Image,ImageDraw
c=json.load(open('reel2.json'));tiles=[]
only=sys.argv[2:] 
for i,s in enumerate(c['scenes'],1):
  if s['type']!='prerender': continue
  d=s['frames'].replace('../','')
  if only and d[3:] not in only: continue
  if not os.path.isdir(d): continue
  for f in sorted(os.listdir(d)): tiles.append((f'{i} {d[3:]} {f[2:6]}',d+'/'+f))
cols=8;w,h=270,480;rows=(len(tiles)+cols-1)//cols
S=Image.new('RGB',(cols*w,rows*(h+24)),'white');D=ImageDraw.Draw(S)
for k,(lab,p) in enumerate(tiles):
  im=Image.open(p).resize((w,h));x=(k%cols)*w;y=(k//cols)*(h+24);S.paste(im,(x,y));D.text((x+4,y+h+4),lab,fill='black')
S.save(sys.argv[1],quality=85)
