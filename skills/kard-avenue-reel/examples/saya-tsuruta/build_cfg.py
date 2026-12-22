"""Video 30 - Saya Tsuruta hidden Poké Balls. Shot times from the VO phrase map (silencedetect -32dB d=.18 / -30dB d=.07 + syllable-peak counts)."""
import json
END = 60.29
# key: (VO text, English caption, start, end)
V = {
 'A1a': ("Pernah nggak sih kamu lihat kartu Pokémon berjam-jam,", "Ever stared at a Pokémon card for hours,", 0.0, 2.92),
 'A1b': ("tapi baru sadar ada detail kecil yang ngumpet di belakangnya?", "then spotted a tiny detail hiding in the back?", 3.07, 5.65),
 'A2': ("Itu ciri khas Saya Tsuruta,", "That's Saya Tsuruta's signature,", 6.41, 7.94),
 'A3a': ("ilustrator dan desainer game Pokémon", "an illustrator and Pokémon game designer", 8.30, 10.05),
 'A3b': ("yang debut di TCG tahun 2007 lewat kartu Lotad.", "who debuted in the TCG in 2007 with Lotad.", 10.10, 12.57),
 'B1': ("Selain bikin kartu, dia juga ikut mendesain Pokémon kayak Audino dan Galvantula,", "Besides cards, she also co-designed Pokémon like Audino and Galvantula,", 13.16, 17.10),
 'B2': ("lalu dipercaya bikin lebih dari 130 ilustrasi kartu,", "and went on to draw over 130 card illustrations,", 17.33, 20.46),
 'B3': ("termasuk kartu Gengar versi Jepang ini!", "including this Japanese Gengar!", 20.72, 22.41),
 'C1': ("Hampir di tiap kartu buatannya, Tsuruta nyelipin satu Poké Ball tersembunyi di latar belakang,", "In almost every card she draws, Tsuruta hides a Poké Ball in the background,", 23.69, 27.81),
 'C2a': ("kadang nyaru di salju,", "sometimes blended into snow,", 28.17, 29.37),
 'C2b': ("kadang di balik daun.", "sometimes behind leaves.", 29.64, 30.53),
 'D1': ("Bahkan, beberapa Pokémon yang dia desain sendiri juga dia gambar langsung di kartunya,", "She even drew some of the Pokémon she designed herself,", 30.79, 34.60),
 'D2': ("kayak Indeedee dan Goodra ini!", "like Indeedee and this Goodra!", 34.88, 36.40),
 'E1': ("Menariknya lagi, di kartu Goodra Ancient Origins ini,", "Even better, on this Goodra from Ancient Origins,", 37.21, 39.90),
 'E2': ("dia juga suka nyelipin Pokémon kecil lain yang ngintip di latar belakang.", "she slips in other little Pokémon peeking from the background.", 39.95, 42.90),
 'F1': ("Nah, yang paling bikin penasaran:", "Now, the most curious one:", 43.40, 44.51),
 'F2': ("di kartu Paldean Wooper dari Paldea Evolved,", "on Paldean Wooper from Paldea Evolved,", 44.73, 46.97),
 'F3': ("Poké Ball-nya malah ikut terpotong keluar frame pas dicetak.", "the Poké Ball got cut out of the frame in print.", 47.19, 49.39),
 'F4': ("Sayang banget, ya?", "Such a shame, right?", 49.72, 50.79),
 'G1': ("Coba cek binder kamu sekarang,", "Check your binder now.", 51.46, 52.86),
 'G2': ("siapa tahu kartu Saya Tsuruta yang kamu punya nyimpan Poké Ball tersembunyi.", "Your Saya Tsuruta cards might be hiding a Poké Ball too.", 53.03, 56.26),
 'H': ("Follow Kard Avenue buat cerita kartu lainnya, dan download aplikasinya sekarang!", "Follow Kard Avenue for more card stories, and download the app now!", 56.63, 60.29),
}
S = lambda k: max(0., round(V[k][2] - .16, 2))
rel = lambda k, k0: round(V[k][2] - S(k0), 2)
def pre(name, fn, keys, world, **k): return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world, **k)
FT = ('SAYA TSURUTA', 'HIDDEN POKÉ BALLS · POKÉMON TCG')
PAGE1 = ['rowlet.png', 'goodra.png', 'avalugg.png', 'slowpoke.png', 'gengar.png', 'ribombee.png', 'horsea.png', 'mudbray.png', 'skiddo.png']
PAGE2 = ['volbeat.png', 'koffing.png', 'smoochum.png', 'morelull.png', 'cloyster.png', 'mareanie.png', 'indeedee.png', 'brionne.png', 'lotad.png']
PAGE3 = ['mareanie.png', 'audino.png', 'horsea.png', 'koffing.png', 'rowlet.png', 'volbeat.png', 'cloyster.png', 'skiddo.png', 'smoochum.png']
SC = [
 (0.0, pre('hook', 'fpv', [[.1, 'binder wide'], [1.1, 'scan 2'], [2.3, 'Rowlet'], [3.7, 'FOUND IT']], dict(),
      sfx=[[.05, 'whoosh2', .25], [.15, 'switch', .4], [1.05, 'switch', .4], [1.95, 'switch', .4], [2.7, 'swoosh', .25], [3.19, 'mclick', .45], [3.52, 'notify', .5], [3.57, 'flash', .5]]), ['A1a', 'A1b']),
 (4.45, pre('macro', 'photo', [[.4, 'macro on ball'], [1.4, 'ring']],
      dict(img='rowlet_flat.png', path=[[0, 600, 380, 420, -6], [1.8, 642, 395, 260, 3]], rings=[[640, 393, 26, .25, 0]], labels=[['HIDING IN THE BACKGROUND', .4, 1440]], foot=('ROWLET · COSMIC ECLIPSE 18/236', 'ILLUS. SAYA TSURUTA')),
       trans='zoom', xfade_in=.15, sfx=[[.05, 'whoosh2', .35], [.25, 'pop', .35]]), []),
 (S('A2'), pre('name', 'name2', [[.3, 'polaroid drops'], [1.5, 'name']], dict(roles=[]), fx=dict(punch=[0, .45], shake=[.45]),
      trans='glitch', xfade_in=.15, sfx=[[.1, 'shutter', .45], [.45, 'impact', .45]]), ['A2']),
 (8.2, pre('roles', 'word', [[.4, 'ILLUSTRATOR'], [1.3, 'GAME FREAK']], dict(word='ILLUSTRATOR', sub='+ POKÉMON GAME DESIGNER · GAME FREAK', stamp_at=99, foot=('SAYA TSURUTA', 'POKÉMON TCG ILLUSTRATOR · GAME FREAK')),
      fx=dict(punch=[0, .35]), trans='whip', xfade_in=.15, sfx=[[.05, 'impact', .35], [.35, 'uiclick', .4]]), ['A3a']),
 (10.0, pre('y2007', 'lotad2', [[.5, 'years roll'], [1.1, '2007']], dict(img='lotad.png', year_at=.95, foot=('POKÉMON TCG DEBUT', '2007')), fx=dict(punch=[0, .95], burst=[[.95, 540, 1380]], shake=[.95]),
      trans='zoom', xfade_in=.15, sfx=[[.05, 'whoosh2', .3]] + [[.5 + k * .04, 'switch', .25] for k in range(10)] + [[.95, 'impact', .5], [.97, 'flash', .4]]), []),
 (11.3, pre('lotad', 'scene', [[.4, 'Lotad pond'], [1.4, 'push']], dict(world='swamp', img='lotad.png', flat='lotad_flat.png', loupe_at=99, tag='FIRST CARD · LOTAD', yaw=(.3, .02), pitch=.38, roll=-.05,
           foot=('LOTAD · SECRET WONDERS 92/132', 'HER FIRST POKÉMON TCG CARD · 2007')), fx=dict(punch=[0]), trans='whip', xfade_in=.15, sfx=[[.1, 'drop', .4]]), ['A3b']),
 (S('B1'), pre('audino', 'design', [[.5, 'design sheet'], [1.2, 'pencil']], dict(stamp_at=99, names=[]), fx=dict(punch=[0]), trans='zoom', xfade_in=.18, sfx=[[.1, 'whoosh2', .35]]), ['B1']),
 (14.6, pre('audino2', 'cardhit', [[.2, 'Audino slam'], [1.0, 'hold']], dict(img='audino.png', bg='studio', h=(1000, 1080), impact=[.1], lines_at=.08, foot=('AUDINO', 'DESIGNED BY SAYA TSURUTA')),
      fx=dict(punch=[0], shake=[.1]), trans='whip', xfade_in=.15, sfx=[[.08, 'impact', .45], [.9, 'uiclick', .35]]), []),
 (15.9, pre('galv', 'word', [[.5, 'GALVANTULA'], [1.0, 'DESIGNER']], dict(stamp_at=.55, sticker_at=.12, foot=('GALVANTULA · OFFICIAL ART', 'POKÉMON DESIGN BY SAYA TSURUTA')), fx=dict(punch=[0], shake=[.6]),
      trans='glitch', xfade_in=.15, sfx=[[.05, 'impact', .4], [.12, 'pop', .4], [.55, 'flash', .5]]), []),
 (S('B2'), pre('count', 'storm', [[.4, 'storm'], [1.2, 'count']],
      dict(cards=['goodra.png', 'ribombee.png', 'avalugg.png', 'slowpoke.png', 'volbeat.png', 'mareanie.png', 'rowlet.png', 'skiddo.png', 'horsea.png', 'koffing.png', 'smoochum.png', 'mudbray.png'], a=99, b=99, n=80),
      fx=dict(punch=[0], lines=[[0, .7]]), trans='zoom', xfade_in=.18, sfx=[[.05, 'whoosh2', .4]] + [[.3 + k * .2, 'switch', .25] for k in range(6)]), ['B2']),
 (18.75, pre('count2', 'count', [[.5, 'grid dealt'], [1.4, '130+']],
      dict(cards=['goodra.png', 'ribombee.png', 'avalugg.png', 'slowpoke.png', 'volbeat.png', 'mareanie.png'], n=130, a=.05, b=1.4, foot=('SAYA TSURUTA', '130+ POKÉMON TCG ILLUSTRATIONS')),
      fx=dict(punch=[0, 1.4], burst=[[1.4, 540, 1330]]), trans='whip', xfade_in=.15, sfx=[[.05 + k * .14, 'pop', .3] for k in range(6)] + [[1.4, 'ding', .4]]), []),
 (S('B3'), pre('gengar', 'fog', [[.1, 'impact'], [1.0, 'low angle hero']], dict(bolts=[.12, 1.1]), fx=dict(punch=[0], shake=[.12, 1.1], lines=[[0, .5]]),
      trans='burst', xfade_in=.3, sfx=[[.1, 'impact', .5], [.12, 'flash', .45], [.5, 'rizz', .3], [1.1, 'bonecrack', .2]]), ['B3']),
 (22.0, pre('gengar2', 'photo', [[.3, 'eyes macro'], [1.2, 'pull']], dict(img='gengar_flat.png', path=[[0, 330, 230, 260, -4], [1.53, 360, 260, 420, 2]], foot=('GENGAR · XY8 024/059', 'JAPANESE PRINT · ILLUS. SAYA TSURUTA')),
      fx=dict(punch=[0], shake=[0]), trans='glitch', xfade_in=.15, sfx=[[.02, 'glitch', .35]]), []),
 (S('C1'), pre('ringseek', 'ringL', [[.4, 'ring'], [1.2, 'HIDE & SEEK']], dict(cards=['skiddo.png', 'horsea.png', 'koffing.png', 'mudbray.png', 'morelull.png', 'smoochum.png'], text='HIDE & SEEK', text2='A HIDDEN POKÉ BALL IN ALMOST EVERY ART', at=.3, foot=('SAYA TSURUTA', 'HIDDEN POKÉ BALLS · POKÉMON TCG')),
      fx=dict(punch=[0, .3]), trans='zoom', xfade_in=.18, sfx=[[.1, 'whoosh2', .35], [.3, 'reveal', .4]]), []),
 (25.8, pre('ring', 'seek', [[.4, 'spotlight'], [2.0, 'FOUND 9/9']], dict(cards=['skiddo.png', 'horsea.png', 'koffing.png', 'mudbray.png', 'slowpoke.png', 'smoochum.png', 'ribombee.png', 'volbeat.png', 'morelull.png'], t0=.15, gap=.2),
      fx=dict(punch=[0, .75, 1.35]), trans='glitch', xfade_in=.15, sfx=[[.2 + k * .2, 'pop', .3] for k in range(9)]), ['C1']),
 (S('C2a'), pre('snow', 'scene', [[.9, 'snow + loupe']], dict(world='snow', yaw=(.42, .12), pitch=-.12, roll=.05, foot=('AVALUGG · STEAM SIEGE 37/114', 'ILLUS. SAYA TSURUTA')),
      fx=dict(punch=[0, .35], burst=[[.4, 300, 700]]), trans='whip', xfade_in=.18, sfx=[[.35, 'mclick', .4], [.4, 'ding', .3]]), ['C2a']),
 (29.35, pre('forest', 'scene', [[.8, 'forest + loupe']], dict(world='forest', img='rowlet.png', flat='rowlet_flat.png', ball=(640, 393), loupe_at=.25, tag='BEHIND THE LEAVES', yaw=(-.4, -.1), pitch=.2, roll=-.05,
           foot=('ROWLET · COSMIC ECLIPSE 18/236', 'ILLUS. SAYA TSURUTA')),
      fx=dict(punch=[0, .25], burst=[[.3, 780, 650]]), trans='whip', xfade_in=.15, sfx=[[.25, 'mclick', .4], [.3, 'ding', .3]]), ['C2b']),
 (S('D1'), pre('indeedee', 'profile', [[1.6, 'designed list']], dict(drew_at=99), fx=dict(punch=[0, .4, .65, .9, 1.15]),
      trans='glitch', xfade_in=.15, sfx=[[.05, 'glitch', .3]] + [[.4 + k * .25, 'gdclick', .35] for k in range(4)]), []),
 (33.05, pre('indslam', 'slamstamp', [[.2, 'drop'], [1.2, 'AND DREW IT']], dict(stamp_at=.5, foot=('INDEEDEE · SHINING FATES SV059/SV122', 'DESIGNED AND DRAWN BY SAYA TSURUTA')),
      fx=dict(punch=[0], shake=[.08, .55], lines=[[0, .5]]), trans='zoom', xfade_in=.15, sfx=[[.06, 'impact', .5], [.5, 'flash', .55]]), ['D1']),
 (S('D2'), pre('pair', 'pairMo', [[1.2, 'Indeedee + Goodra']],
      dict(a='indeedee.png', b='goodra.png', h=700, names=('INDEEDEE', 'GOODRA'), foot=('SV059/SV122 · ANCIENT ORIGINS 60/98', 'POKÉMON SHE DESIGNED · CARDS SHE DREW')),
      fx=dict(punch=[0, .9]), trans='whip', xfade_in=.18, sfx=[[.1, 'swoosh', .35], [.9, 'tap', .4]]), ['D2']),
 (S('E1'), pre('gcave', 'scene', [[.4, 'Goodra in cave'], [1.0, 'push']], dict(world='cave', img='goodra.png', flat='goodra_flat.png', loupe_at=99, tag='ANCIENT ORIGINS', yaw=(-.35, -.05), pitch=-.18, roll=.04,
           foot=('GOODRA · ANCIENT ORIGINS 60/98', 'ILLUS. SAYA TSURUTA')), fx=dict(punch=[0]), trans='zoom', xfade_in=.18, sfx=[[.1, 'whoosh2', .35]]), []),
 (38.3, pre('goodra', 'evidE', [[.4, 'print'], [1.2, 'push to door']],
      dict(env='cave', img='goodra_flat.png', h=1000, yaw=(.30, -.10), pitch=(.30, .12), roll=(-.06, .03), cam=[[0, 358, 400, 1], [.3, 358, 400, 1], [.9, 345, 230, 2.6], [1.55, 345, 218, 3.0]], foot=('GOODRA · ANCIENT ORIGINS 60/98', 'ILLUS. SAYA TSURUTA')),
      fx=dict(punch=[0, .9]), trans='whip', xfade_in=.15, sfx=[[.6, 'whoosh2', .4]]), ['E1']),
 (39.85, pre('goodra2', 'evidE', [[.4, 'left peeker'], [1.4, 'hold']],
      dict(env='cave', img='goodra_flat.png', h=1000, cam=[[0, 125, 295, 4.4], [1.65, 130, 292, 4.9]], labels=[['LOOK WHO\'S PEEKING', .2, 1440]], foot=('GOODRA · ANCIENT ORIGINS 60/98', 'ILLUS. SAYA TSURUTA')),
      fx=dict(punch=[0], burst=[[.15, 540, 860]]), trans='zoom', xfade_in=.15, sfx=[[.05, 'whoosh2', .35], [.15, 'pop', .4]]), ['E2']),
 (41.5, pre('goodra3', 'evidE', [[.4, 'right peeker'], [1.4, 'hold']],
      dict(env='cave', img='goodra_flat.png', h=1000, cam=[[0, 505, 205, 4.2], [1.74, 510, 200, 4.9]], labels=[['AND ANOTHER ONE', .2, 1440]], foot=('GOODRA · ANCIENT ORIGINS 60/98', 'ILLUS. SAYA TSURUTA')),
      fx=dict(punch=[0], burst=[[.15, 540, 860]]), trans='whip', xfade_in=.15, sfx=[[.05, 'swoosh', .35], [.15, 'pop', .4]]), []),
 (S('F1'), pre('quest', 'quest2', [[.8, 'searchlights ?']], dict(), fx=dict(punch=[0], shake=[.02]), trans='glitch', xfade_in=.15, sfx=[[.02, 'impact', .45], [.05, 'bell', .25]]), ['F1']),
 (S('F2'), pre('wswamp', 'scene', [[.8, 'Wooper in swamp']], dict(world='swamp', img='wooper.png', flat='wooper_flat.png', loupe_at=99, tag='PALDEA EVOLVED', yaw=(-.35, .1), pitch=-.15, roll=.06,
           foot=('PALDEAN WOOPER · PALDEA EVOLVED 129/193', 'ILLUS. SAYA TSURUTA')), fx=dict(punch=[0], lines=[[0, .4]]),
      trans='whip', xfade_in=.18, sfx=[[.05, 'whoosh2', .4], [.3, 'drop', .3]]), ['F2']),
 (47.1, pre('wooper', 'evidE', [[.6, 'edge close-up'], [1.5, 'ball rolls out']],
      dict(env='swamp', img='wooper_flat.png', h=1000, cam=[[0, 600, 380, 2.2], [1.0, 650, 420, 2.6], [2.6, 640, 430, 2.9]],
           labels=[['THE POKÉ BALL ROLLED OUT OF FRAME', .5, 1440]], roll_out=[.45, 760, 820, 1250, 860, 46], foot=('PALDEAN WOOPER · PALDEA EVOLVED 129/193', 'ILLUS. SAYA TSURUTA')),
      fx=dict(punch=[0]), trans='zoom', xfade_in=.15, sfx=[[.45, 'swoosh', .4]]), ['F3']),
 (49.6, pre('soclose', 'slamstamp', [[.2, 'dark slam'], [1.0, 'SO CLOSE']], dict(img='wooper.png', bg='noir', stamp='SO CLOSE', stamp_at=.2, foot=('PALDEAN WOOPER · PALDEA EVOLVED 129/193', 'THE ONE THAT GOT AWAY')),
      fx=dict(punch=[0], shake=[.2]), trans='glitch', xfade_in=.15, sfx=[[.2, 'flash', .55], [.22, 'impact', .45], [.6, 'hiihuu', .35]]), ['F4']),
 (S('G1'), pre('binder', 'topflip', [[.4, 'top-down'], [.8, 'page turns']],
      dict(foot=('YOUR BINDER', 'CHECK IT NOW')),
      trans='page', xfade_in=.25, sfx=[[.45, 'swoosh', .35]]), ['G1']),
 (52.95, pre('fan', 'deal', [[.5, 'cards slam'], [1.4, 'grid']],
      dict(cards=['rowlet.png', 'goodra.png', 'avalugg.png', 'gengar.png', 'lotad.png', 'indeedee.png'], order=[1, 0, 2, 4, 3, 5], at0=.05, gap=.13, foot=('SAYA TSURUTA', 'IS ONE OF THESE IN YOUR BINDER?')),
      fx=dict(punch=[0], shake=[.05 + k * .13 + .2 for k in range(6)]), trans='zoom', xfade_in=.18, sfx=[[.25 + k * .13, 'drop', .3] for k in range(6)]), []),
 (54.6, pre('checkit', 'binderL', [[.6, 'glide'], [1.6, 'CHECK IT']],
      dict(pages=[PAGE3], fakes=[4], flips=[[90, 91], [92, 93]], fake_at=.7, back=PAGE1, stamp='CHECK IT', foot=('YOUR BINDER', 'FIND THE HIDDEN POKÉ BALL')),
      fx=dict(punch=[0, .7], shake=[.7]), trans='whip', xfade_in=.15, sfx=[[.7, 'flash', .5], [.72, 'impact', .4]]), ['G2']),
 (S('H'), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['H']),
]
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=False, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.06, 'contrast': 1.06}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=75, caption_shadow='strong', voiceover='vo2.wav',
            title='Video 30 — Saya Tsuruta: Hidden Poké Balls')
out = []
for k, (st, sc, keys) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else END; sc['dur'] = round(en - st, 3)
    if sc.get('type') == 'prerender': sc['hud_t0'] = round(st, 3)
    if any(abs(st - x) < .01 for x in (23.53, 28.01, 37.05, 43.24, 51.3)): sc['sfx'] = sc.get('sfx', []) + [[.04, 'gdclick', .4], [.12, 'ding', .25]]
    L = [V[x] for x in keys]
    if not L:
        sc['vo'] = ''; sc['caption'] = ''; sc['beat'] = f'Shot {k + 1}'; out.append(sc); continue
    sc['vo'] = ' '.join(l[0] for l in L); sc['caption'] = ' '.join(l[1] for l in L)
    g = [[l[1], round(max(0, l[2] - st), 2), round(min(sc['dur'], l[3] - st + .15), 2)] for l in L]
    sc['vo_window'] = [round(max(0, L[0][2] - st), 2), round(min(sc['dur'], L[-1][3] - st), 2)]
    if len(g) > 1: sc['caption_groups'] = g
    sc['beat'] = f'Shot {k + 1}'
    out.append(sc)
cfg = dict(base); cfg['scenes'] = out
cfg['post_caption'] = ("Pernah sadar ada Poké Ball yang ngumpet di kartu Pokémon kamu? 👀\n\nItu ciri khas Saya Tsuruta: hampir di tiap ilustrasinya ada Poké Ball tersembunyi, "
    "kadang di salju, kadang di balik daun. Coba cek binder kamu!\n\nFollow Kard Avenue buat cerita kartu lainnya. Download Kard Avenue di Google Play & App Store\n\n"
    "#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia #sayatsuruta #pokemoncards")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:60])
