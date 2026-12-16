"""build_cfg.py - Video 26: shots timed to vo_pad.wav (phrase map: silencedetect -32dB d=.15 + peak counts + pocketsphinx
landmarks Pikachu/Nintendo/Journey/Avenue, mapped through vo_pad.tmap.json)."""
import json
M = json.load(open('vo_pad2.tmap.json'))
def T(s):
    for a, b, t in M['tmap']:
        if a - 1e-6 <= s <= b + 1e-6: return t + s - a
    raise ValueError(s)
END = round(M['total'] + 1.6, 2)   # FOLLOW US! poster holds ~1.6 s after the last word
# (VO text, caption, start, end) in vo_slow.wav seconds (VO_1 slowed 7%, rubberband, formants kept)
P = {
 'L1': ("Sudah ngidam Switch edisi Pikachu dan Eevee dari lama?", "Been craving the Pikachu & Eevee Switch for ages?", 0.0, 2.65),
 'L2a': ("Sepuluh Desember,", "On December 10,", 2.98, 3.92),
 'L2b': ("Nintendo resmi masuk ke Indonesia", "Nintendo officially arrives in Indonesia", 4.12, 6.06),
 'L2c': ("bersama konsol ini!", "with this console!", 6.06, 6.87),
 'L3': ("Ini pertama kalinya konsol Nintendo dijual resmi di sini.", "It's the first time Nintendo consoles are sold officially here.", 7.58, 10.54),
 'L4a': ("Dock-nya bergambar Pikachu dan Eevee,", "Pikachu and Eevee on the dock,", 11.22, 13.07),
 'L4b': ("Joy-Con kuning-cokelat,", "yellow-brown Joy-Con,", 13.33, 14.38),
 'L5': ("dan di belakang konsol, ada siluet mereka berdua.", "and their silhouettes on the back of the console.", 14.81, 17.32),
 'L6a1': ("Uniknya, desain ini bukan baru.", "The twist: this design isn't new.", 17.87, 19.84),
 'L6a2': ("Pertama rilis tahun dua ribu delapan belas,", "It first launched in 2018,", 20.03, 21.75),
 'L6b': ("bareng game Pokémon Let's Go.", "alongside Pokémon: Let's Go.", 21.91, 23.29),
 'L7': ("Delapan tahun kemudian, baru sekarang masuk Indonesia secara resmi.", "Eight years later, it's finally here officially.", 23.75, 27.03),
 'L8': ("Paketnya sudah termasuk game Let's Go, Pikachu!", "The bundle includes Let's Go, Pikachu!", 27.48, 29.81),
 'L9': ("Tapi stoknya terbatas, dan cuma dijual di toko resmi tertentu.", "But stock is limited, and only at selected official stores.", 30.15, 33.71),
 'L10a': ("Peluncurannya dirayakan di Central Park Mall Jakarta,", "The launch party is at Central Park Mall, Jakarta,", 34.22, 36.95),
 'L10b': ("sepuluh Desember sampai tiga Januari.", "December 10 to January 3.", 37.19, 39.26),
 'L11a': ("Ada pop-up store Nintendo pertama di Indonesia,", "Indonesia's first Nintendo pop-up store,", 39.61, 41.82),
 'L11b': ("plus Pikachu's Indonesia Journey.", "plus Pikachu's Indonesia Journey.", 42.08, 43.63),
 'L12a': ("Pikachu memang hobi jalan-jalan.", "Pikachu loves to travel:", 44.34, 45.91),
 'L12b': ("Di Taipei, dia punya kartu promo sendiri.", "a promo card of his own in Taipei,", 46.10, 48.13),
 'L12c': ("Di Indonesia, dia pakai kemeja batik!", "and a batik shirt in Indonesia!", 48.30, 50.50),
 'L13a': ("Kamu bakal datang?", "Are you going?", 51.13, 51.85),
 'L13b': ("Tag teman yang mau kamu ajak!", "Tag a friend you'd bring!", 52.38, 53.60),
 'L14': ("Follow Kard Avenue buat kabar Pokémon terbaru, dan download aplikasinya sekarang!", "Follow Kard Avenue for the latest Pokémon news, and download the app now!", 54.24, 58.08),
}
VO = {k: (v[0], v[1], round(T(v[2]), 2), round(T(v[3]), 2)) for k, v in P.items()}
S = lambda k: max(0, VO[k][2] - .15)
rel = lambda k, k0: round(VO[k][2] - S(k0), 2)
def pre(name, fn, keys, world, **k): return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world, **k)
F_SW = ('SWITCH · PIKACHU & EEVEE EDITION', 'FIRST RELEASED 16.11.2018')
SC = [
 (0.0, pre('shop', 'shop', [[.3, 'drawn shop page'], [1.1, 'heart: wishlist'], [2.5, 'box flies out']], dict(tap_at=.95, heart_at=1.0, btn='ADD TO WISHLIST', fly=(2.05, S('L2a') + .05), foot=('NINTENDO SWITCH · PIKACHU & EEVEE EDITION', 'ON YOUR WISHLIST?')),
      sfx=[[.05, 'whoosh2', .35], [.95, 'tap', .55], [1.0, 'pop', .4], [2.05, 'swoosh', .45]]), ['L1']),
 (S('L2a'), pre('cal', 'cal', [[.1, 'calendar 09'], [.35, 'page tears'], [.8, '10 DESEMBER']], dict(tear=(.05, .45)), trans='zoom', xfade_in=.18,
      sfx=[[.05, 'swoosh', .45], [.45, 'pop', .35]]), ['L2a']),
 (S('L2b'), pre('official', 'official', [[.3, 'Switch logo slams'], [1.1, 'OFFICIAL stamp']], dict(logo_at=.05, stamp_at=1.0), trans='whip', xfade_in=.15,
      sfx=[[.05, 'impact', .45], [1.0, 'flash', .55], [1.02, 'impact', .4]]), ['L2b']),
 (S('L2c'), pre('box', 'cardw', [[.2, 'box close, pulls back'], [1.6, 'box tips away']],
      dict(img='sw_box_x4.png', world='studio', h=(1000, 640), yaw=(-.05, .26), pitch=(.18, .03), y=(960, 860), card=False, sweep=(.3, 1.6), foot=F_SW),
      trans='zoom', xfade_in=.2, sfx=[[.05, 'whoosh2', .4], [.3, 'reveal', .3]]), ['L2c']),
 (S('L3'), pre('first', 'slam', [[.15, '1ST slams'], [.6, 'OFFICIAL LAUNCH'], [2.3, 'Switch 2 behind']],
      dict(big='1ST', title='OFFICIAL LAUNCH', sub='NINTENDO IN INDONESIA', img='sw2.png', imgh=560, world='halftone',
           foot=('OFFICIAL DISTRIBUTION · SALIM GROUP', 'NINTENDO SWITCH · NINTENDO SWITCH 2')),
      trans='glitch', xfade_in=.15, sfx=[[.03, 'impact', .45], [.2, 'whoosh2', .3]]), ['L3']),
 (S('L4a'), pre('dock', 'photo', [[.3, 'close-up: Pikachu on the dock'], [.85, 'super close-up: Pikachu face'], [1.5, 'glide: Eevee'], [2.0, 'super close-up: Eevee face']],
      dict(img='sw_dock_ph.jpg', path=[[0, 2880, 1150, 1050, 0], [.8, 2880, 1120, 640, 0], [1.25, 1030, 1130, 820, 0], [2.11, 1030, 1110, 600, 0]],
           foot=('THE DOCK', 'PIKACHU & EEVEE ARTWORK')),
      trans='whip', xfade_in=.18, sfx=[[.1, 'swoosh', .35], [1.05, 'whoosh2', .3]]), ['L4a']),
 (S('L4b'), pre('joycon', 'evid', [[.2, 'Joy-Con print on desk'], [.8, 'close-up: buttons'], [1.4, 'super close-up: XYAB']],
      dict(img='sw_joycon_ph.jpg', h=900, cam=[[0, 1750, 1032, 1], [.25, 1750, 1032, 1.0], [.7, 2390, 420, 2.4], [1.55, 2390, 400, 4.2]],
           foot=('JOY-CON (L) · JOY-CON (R)', 'EEVEE BROWN · PIKACHU YELLOW')),
      trans='zoom', xfade_in=.15, sfx=[[.25, 'whoosh2', .3]]), ['L4b']),
 (S('L5'), pre('back', 'photo', [[.3, 'super close-up: Eevee silhouette'], [1.4, 'glide over silhouettes'], [2.3, 'Pikachu silhouette'], [3.3, 'pull back: console back']],
      dict(img='sw_back_ph.jpg', path=[[0, 796, 640, 820, 0], [1.1, 796, 620, 520, 0], [2.2, 2684, 620, 600, 0], [3.51, 1756, 900, 1700, 0]],
           foot=('CONSOLE BACK', 'PIKACHU & EEVEE SILHOUETTES')),
      trans='leak', xfade_in=.25, sfx=[[.1, 'whoosh2', .3], [1.2, 'swoosh', .3]]), ['L5']),
 (S('L6a1'), pre('notnew', 'hit', [[.2, 'dock art, focus lines'], [1.1, 'impact on bukan baru']],
      dict(img='sw_dock_x4.png', worldn='halftone', h=(470, 520), yaw=(-.25, .06), y=860, impact=[rel('L6a1', 'L6a1') + 1.2], lines_at=.0, glow=(.2, .2, .18),
           foot=('SAME DESIGN', 'NINTENDO SWITCH · PIKACHU & EEVEE EDITION')),
      trans='glitch', xfade_in=.15, sfx=[[0, 'glitch', .35], [rel('L6a1', 'L6a1') + 1.2, 'impact', .45]]), ['L6a1']),
 (S('L6a2'), pre('tm18', 'tm2', [[.3, 'time tunnel, 2026'], [1.2, 'rolls back'], [1.9, '2018']],
      dict(y0=2026, y1=2018, roll=(.1, 1.5), cards=[('lgp_box.png', 1.1, '2018')], stamp_txt='16 NOV 2018', stamp_at=1.55, foot=('FIRST RELEASED 16 NOVEMBER 2018', 'LIMITED EDITION · WITH POKÉMON: LET\'S GO')),
      trans='zoom', xfade_in=.18, sfx=[[.12 + k * .17, 'switch', .3] for k in range(8)] + [[1.5, 'impact', .45], [1.55, 'flash', .5]]), ['L6a2']),
 (S('L6b'), pre('lgkey', 'cardw', [[.2, 'Let\'s Go key art']],
      dict(img='lg_key.png', world='studio', h=(680, 730), yaw=(.18, -.04), pitch=(.04, .02), card=False, sweep=(.1, .9), foot=('POKÉMON: LET\'S GO', 'NINTENDO SWITCH · 2018')),
      trans='zoom', xfade_in=.15, sfx=[[.05, 'swoosh', .35]]), ['L6b']),
 (S('L7'), pre('tm26', 'tm2', [[.3, '2018'], [1.6, 'rolls forward'], [2.8, '2026 + INDONESIA']],
      dict(y0=2018, y1=2026, roll=(.15, 1.9), cards=[('sw_box_x4.png', 2.1, '2026')], stamp_txt='INDONESIA · 2026', stamp_at=2.25, foot=('8 YEARS LATER', 'OFFICIALLY IN INDONESIA · 10.12.2026')),
      trans='whip', xfade_in=.18, sfx=[[.2 + k * .22, 'switch', .3] for k in range(8)] + [[1.9, 'impact', .45], [2.25, 'flash', .5]]), ['L7']),
 (S('L8'), pre('lgbox', 'cardhit', [[.3, 'Let\'s Go, Pikachu! drops in'], [1.2, 'push']],
      dict(img='lgp_box.png', bg='noir', h=(980, 1080), yaw=(.28, -.05), y=880, impact=[.25], drop=True, foot=('INCLUDED IN THE BUNDLE', 'POKÉMON: LET\'S GO, PIKACHU!')),
      trans='zoom', xfade_in=.18, sfx=[[.22, 'impact', .45], [.25, 'bonecrack', .2]]), ['L8']),
 (S('L9'), pre('limited', 'photo', [[.3, 'whole box'], [1.1, 'LIMITED stamp'], [2.4, 'close-up: edition logo'], [3.9, 'super close-up: Pikachu & Eevee Edition']],
      dict(img='sw_box_ph.jpg', path=[[0, 1674, 1206, 2500, 0], [1.0, 1700, 1300, 1700, 0], [2.4, 1727, 1992, 900, 0], [4.36, 1727, 1985, 700, 0]],
           stamps=[['LIMITED', .95, 560, 520, -10, 96]], labels=[['SELECTED OFFICIAL RETAILERS ONLY', 2.0, 1430]],
           foot=('WHILE STOCK LASTS', 'NINTENDO INDONESIA · OFFICIAL RETAILERS')),
      trans='glitch', xfade_in=.15, sfx=[[.95, 'flash', .55], [.97, 'impact', .4], [2.0, 'uiclick', .35], [2.1, 'whoosh2', .3]]), ['L9']),
 (S('L10a'), pre('jkt', 'route', [[.4, 'map, JAKARTA pin'], [2.2, 'CENTRAL PARK MALL']],
      dict(pins=[('JAKARTA', 0, 3)], arc=(9, 9), cards=[('sw_box_x4.png', 0, .6, 460)], cam0=(2, -2, .95), cam1=(0, 0, 1.12), foot=('CENTRAL PARK MALL · JAKARTA', 'LAUNCH EVENT')),
      trans='zoom', xfade_in=.2, sfx=[[.15, 'reveal', .3], [.4, 'pop', .35]]), ['L10a']),
 (S('L10b'), pre('pass', 'ticket', [[.4, 'event pass flies in'], [1.3, 'dates']], dict(at=.02, date_at=1.0), trans='whip', xfade_in=.15,
      sfx=[[.05, 'swoosh', .4], [1.0, 'tap', .4]]), ['L10b']),
 (S('L11a'), pre('popup', 'slam', [[.15, 'POP-UP slams'], [.6, 'FIRST IN INDONESIA']],
      dict(big='POP-UP', title='NINTENDO STORE', sub='FIRST IN INDONESIA', img='logo_switch_w.png', imgh=380, world='stars',
           foot=('NINTENDO POP-UP STORE · LAGUNA ATRIUM', 'CENTRAL PARK MALL · 10.12.2026 – 03.01.2027')),
      trans='glitch', xfade_in=.15, sfx=[[.03, 'impact', .45]]), ['L11a']),
 (S('L11b'), pre('journey', 'logo', [[.3, 'Pokémon logo'], [1.0, 'PIKACHU\'S INDONESIA JOURNEY']],
      dict(img='logo_pokemon.png', world='bokeh', lab='PIKACHU\'S INDONESIA JOURNEY', lab_at=rel('L11b', 'L11b') + .45,
           foot=('PIKACHU\'S INDONESIA JOURNEY', 'THE POKÉMON COMPANY · CENTRAL PARK MALL 2')),
      trans='zoom', xfade_in=.18, sfx=[[.05, 'reveal', .35]]), ['L11b']),
 (S('L12a'), pre('trip', 'route', [[.4, 'map, TAIPEI pin'], [1.9, 'Taipei\'s Pikachu pops'], [3.4, 'flight arc to JAKARTA']],
      dict(pins=[('TAIPEI', -5, 6), ('JAKARTA', 5, 1)], arc=(rel('L12c', 'L12a') - .9, rel('L12c', 'L12a') + .2),
           cards=[('c_pika_taipei.png', 0, rel('L12b', 'L12a') + .1, 640)], cam0=(-5, 3, 1.25), cam1=(1, -1, 1.05),
           foot=('TAIPEI\'S PIKACHU · 057/SV-P', 'POKÉMON CENTER TAIPEI OPENING PROMO · 2023')),
      trans='whip', xfade_in=.18, sfx=[[.3, 'pop', .3], [rel('L12b', 'L12a') + .1, 'pop', .4], [rel('L12c', 'L12a') - .9, 'whoosh2', .35]]), ['L12a', 'L12b']),
 (S('L12c'), pre('batik', 'fan', [[.6, 'batik prints deal in'], [1.7, 'fan of 4']],
      dict(cards=['c_batik_101.png', 'c_batik_154.png', 'c_batik_155.png', 'c_batik_190.png'], at=.05, gap=.16, open_at=.85, h=600, world='halftone',
           labels=['101/SV-P', '154/SV-P', '155/SV-P', '190/SV-P'], foot=('PIKACHU BERKEMEJA BATIK', 'INDONESIA-EXCLUSIVE PROMOS · PIKACHU\'S INDONESIA JOURNEY 2024')),
      trans='zoom', xfade_in=.18, sfx=[[.05 + k * .16, 'pop', .3] for k in range(4)] + [[.9, 'swoosh', .3]]), ['L12c']),
 (S('L13a'), pre('ring', 'ring2', [[.4, 'ring of cards'], [1.8, 'turning']],
      dict(cards=['c_eevee_class.png', 'c_batik_155.png', 'c_eevee_poncho.png', 'c_pika_taipei.png', 'c_batik_190.png'],
           foot=('CENTRAL PARK MALL · JAKARTA', '10.12.2026 – 03.01.2027')),
      trans='leak', xfade_in=.25, sfx=[[.1, 'whoosh2', .35]]), ['L13a', 'L13b']),
 (S('L14'), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['L14']),
]
# default transition for shots without one
for _, sc, _k in SC: sc.setdefault('trans', 'whip'); sc.setdefault('xfade_in', .18)
SC[0][1].pop('trans'); SC[0][1].pop('xfade_in')
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=False, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.06, 'contrast': 1.06}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=75, caption_shadow='strong', voiceover='vo_pad2.wav',
            title='Video 26 — Nintendo resmi di Indonesia: Switch Pikachu & Eevee Edition')
out = []
for k, (st, sc, keys) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else END; sc['dur'] = round(en - st, 3)
    lines = [VO[x] for x in keys]
    sc['vo'] = ' '.join(l[0] for l in lines); sc['caption'] = ' '.join(l[1] for l in lines if l[1])
    g = [[l[1], round(max(0, l[2] - st), 2), round(min(sc['dur'], l[3] - st + .15), 2)] for l in lines if l[1]]
    sc['vo_window'] = [round(max(0, lines[0][2] - st), 2), round(min(sc['dur'], lines[-1][3] - st), 2)]
    if len(g) > 1: sc['caption_groups'] = g
    sc['beat'] = f'Shot {k + 1}'
    out.append(sc)
out[-1]['caption'] = ''
cfg = dict(base); cfg['scenes'] = out
cfg['post_caption'] = ("Nintendo resmi masuk Indonesia 10 Desember 2026! 🎮⚡\n\nNintendo Switch Pikachu & Eevee Edition (pertama rilis 2018) akhirnya dijual resmi di sini, "
    "bundle dengan Pokémon: Let's Go, Pikachu! (harga retail yang disarankan Rp4.450.000), stok terbatas di toko resmi tertentu.\n\n"
    "Peluncurannya di Central Park Mall Jakarta, 10 Desember 2026 – 3 Januari 2027: Nintendo Pop-Up Store pertama di Indonesia + Pikachu's Indonesia Journey.\n\n"
    "Kamu bakal datang? Tag teman yang mau kamu ajak! 👇\n\nSumber: Nintendo Indonesia, The Pokémon Company\n\n"
    "#kardavenue #reels #pokemon #pokemonindonesia #nintendoswitch #nintendoindonesia #pikachu #eevee")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:60])
print('total', END)
