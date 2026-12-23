"""Downloads the card scans into assets/ and lists what the user still has to supply.  python3 prep_assets.py"""
import re,urllib.request
from paths import *
os.makedirs(ASSETS,exist_ok=True)
TCG='sv3_92 sv3_93 sv3pt5_177 sv4_184 sv5_212 me1_137 sv4pt5_224 me1_144 sv7_58 sv4_35 sv4_72 sv9_130 sv10_16 sv8pt5_159 sv5_20 sv4pt5_64 sv7_17'.split()
PKMN={'pikachu-30th-celebration-30c-038':None,'pincurchin-delta-reign-dlr-109':None,'stunfisk-ascended-heroes-asc-062':None,
 'brambleghast-phantasmal-flames-pfl-047':'pk_brambleghast.jpg','crustle-black-bolt-blk-052':'pk_crustle.jpg','dwebble-black-bolt-blk-051':'pk_dwebble.jpg','scrafty-white-flare-wht-139':'pk_scrafty.jpg','noctowl-scarlet-violet-promos-svp-141':'pk_noctowl.jpg','sandshrew-twilight-masquerade-twm-097':'pk_sandshrew.png','dartrix-shrouded-fable-sfa-004':'pk_dartrix.png','exeggcute-surging-sparks-ssp-001':'pk_exeggcute.jpg','parasect-journey-together-jtg-005':'pk_parasect.jpg'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
def save(n,f):
    if os.path.exists(ASSETS+n): return
    try: b=f(); open(ASSETS+n,'wb').write(b); print('ok  ',n,len(b)//1024,'KB')
    except Exception as e: print('FAIL',n,e)
for n in TCG: a,b=n.split('_'); save(n+'.png',lambda:get(f'https://images.pokemontcg.io/{a}/{b}_hires.png'))
for p,n in PKMN.items(): save(n or p+'.jpg',lambda:get(re.search(r'https://pkmncards.com/wp-content/uploads/[^"]+\.(?:jpg|png)',get(f'https://pkmncards.com/card/{p}/').decode('utf8','ignore'))[0]))
need=[PERSON,PHOTO2,VO]+[ASSETS+k+'.jpg' for k in ('PK566522JP','PK647228JP','PK534731EN')]   # last three: listing photos of the cards in the payoff
print('user supplies:',[os.path.basename(f) for f in need if not os.path.exists(f)] or 'all there')
