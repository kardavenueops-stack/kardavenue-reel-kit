"""build_cfg2.py - Video 26 v2 (60 s): vo60.wav = VO_1 slowed 7 % (rubberband), natural pauses. Phrase map from
silencedetect -32dB d=.15 on vo_slow.wav + pocketsphinx landmarks (Pikachu/Nintendo/Journey/Avenue)."""
import json, sys
sys.path.insert(0, '.')
import ns2_worlds as NW
END = 60.0
P = {
 'L1': ("Sudah ngidam Switch edisi Pikachu dan Eevee dari lama?", "Been craving the Pikachu & Eevee Switch for ages?", 0.0, 2.65),
 'L2a': ("Sepuluh Desember,", "On December 10,", 2.98, 3.92),
 'L2b': ("Nintendo resmi masuk ke Indonesia", "Nintendo officially arrives in Indonesia", 4.12, 6.06),
 'L2c': ("bersama konsol ini!", "with this console!", 6.06, 6.87),
 'L3a': ("Ini pertama kalinya konsol Nintendo", "It's the first time Nintendo consoles", 7.58, 9.50),
 'L3b': ("dijual resmi di sini.", "are sold officially here.", 9.50, 10.54),
 'L4a': ("Dock-nya bergambar Pikachu dan Eevee,", "Pikachu and Eevee on the dock,", 11.22, 13.07),
 'L4b': ("Joy-Con kuning-cokelat,", "yellow-brown Joy-Con,", 13.33, 14.38),
 'L5a': ("dan di belakang konsol,", "and on the back of the console,", 14.81, 15.98),
 'L5b': ("ada siluet mereka berdua.", "their silhouettes.", 15.98, 17.32),
 'L6a1': ("Uniknya, desain ini bukan baru.", "The twist: this design isn't new.", 17.87, 19.84),
 'L6a2': ("Pertama rilis tahun dua ribu delapan belas,", "It first launched in 2018,", 20.03, 21.75),
 'L6b': ("bareng game Pokémon Let's Go.", "alongside Pokémon: Let's Go.", 21.91, 23.29),
 'L7': ("Delapan tahun kemudian, baru sekarang masuk Indonesia secara resmi.", "Eight years later, it's finally here officially.", 23.75, 27.03),
 'L8': ("Paketnya sudah termasuk game Let's Go, Pikachu!", "The bundle includes Let's Go, Pikachu!", 27.48, 29.81),
 'L9a': ("Tapi stoknya terbatas,", "But stock is limited,", 30.15, 31.52),
 'L9b': ("dan cuma dijual di toko resmi tertentu.", "and only at selected official stores.", 31.69, 33.71),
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
VO = {k: (v[0], v[1], v[2], v[3]) for k, v in P.items()}
S = lambda k: max(0, round(VO[k][2] - .15, 2))
def pre(name, fn, keys, world, **k): return dict(type='prerender', frames='../w2_' + name, world_fn=fn, keys=keys, world=world, **k)
r = lambda k, k0: round(VO[k][2] - S(k0), 2)

# full-screen game: flags + their pass times (for coin sounds)
FLAGS = [[40 + i * 75, str(2019 + i)] for i in range(8)]; GOAL = [640, 2.45]
def pass_t(wx):
    for i in range(400):
        if NW._xpos(i / 100, 'fs') > wx: return i / 100
    return 9
# map walk
WALK = (2.95, 4.55); NST = 24
steps = NW.step_times(WALK, NST)

SC = [
 (0.0, pre('notify', 'notify', [[.4, 'wishlist page, first notification'], [1.5, 'notification storm'], [2.25, 'screen cracks'], [2.65, 'box bursts out']],
      dict(crack_at=2.15, burst_at=2.38),
      sfx=[[at, 'pop', .35] for at, _, _ in NW.NOTES] + [[2.15, 'bonecrack', .45], [2.16, 'impact', .5], [2.38, 'whoosh2', .45]]), ['L1']),
 (S('L2a'), pre('cal', 'cal2', [[.2, 'days flip 01..'], [.7, '10 DESEMBER slam']], dict(flips=(.0, .62)), trans='zoom', xfade_in=.15,
      sfx=[[k * .062, 'switch', .25] for k in range(10)] + [[.63, 'impact', .45]]), ['L2a']),
 (S('L2b'), pre('official', 'official', [[.3, 'Switch logo slams'], [1.3, 'OFFICIAL stamp']], dict(logo_at=.05, stamp_at=1.15), trans='whip', xfade_in=.15,
      sfx=[[.05, 'impact', .45], [1.15, 'flash', .55], [1.17, 'impact', .4]]), ['L2b']),
 (S('L2c'), pre('boxname', 'photo', [[.2, 'super close-up: box name'], [1.3, 'pull back: whole box']],
      dict(img='sw_box_ph.jpg', path=[[0, 1727, 1990, 640, -2], [.45, 1727, 1985, 700, -1], [1.52, 1674, 1300, 2500, 1]], foot=('NINTENDO SWITCH', 'PIKACHU & EEVEE EDITION')),
      trans='zoom', xfade_in=.18, sfx=[[.05, 'whoosh2', .4], [.5, 'reveal', .3]]), ['L2c']),
 (S('L3a'), pre('first', 'slam', [[.15, '1ST slams'], [.8, 'OFFICIAL LAUNCH']],
      dict(big='1ST', title='OFFICIAL LAUNCH', sub='NINTENDO IN INDONESIA', img='sw2.png', imgh=560, world='halftone',
           foot=('OFFICIAL DISTRIBUTION · SALIM GROUP', 'NINTENDO SWITCH · NINTENDO SWITCH 2')),
      trans='glitch', xfade_in=.15, sfx=[[.03, 'impact', .45], [.2, 'whoosh2', .3]]), ['L3a']),
 (S('L3b'), pre('idmap', 'dmap', [[.3, 'dot map, Asia'], [1.2, 'zoom: Indonesia']],
      dict(cam=[[0, 118, 12, 18], [1.6, 112, -2, 30]], pins=[['INDONESIA', 106.83, -6.2, .45]], foot=('OFFICIAL LAUNCH', 'NINTENDO SWITCH · INDONESIA · 10.12.2026')),
      trans='zoom', xfade_in=.18, sfx=[[.1, 'reveal', .3], [.45, 'pop', .4]]), ['L3b']),
 (S('L4a'), pre('dock', 'cardw', [[.3, 'dock, low 3D angle'], [1.6, 'swing + light sweep']],
      dict(img='sw_dock_x4.png', world='studio', h=(560, 620), yaw=(.45, -.30), pitch=(.22, .05), x=(600, 520), y=(900, 860), card=False, sweep=(.2, 1.9), punch=1.4,
           foot=('THE DOCK', 'PIKACHU & EEVEE ARTWORK'), glow=(.2, .2, .18)),
      trans='whip', xfade_in=.18, sfx=[[.1, 'swoosh', .35], [1.4, 'tap', .3]]), ['L4a']),
 (S('L4b'), pre('buttons', 'photo', [[.2, 'close-up: right Joy-Con, brown rail + yellow'], [1.3, 'sweep to the brown left Joy-Con']],
      dict(img='sw_joycon_ph.jpg', path=[[0, 2310, 520, 1000, -3], [.62, 2300, 540, 940, -1], [1.48, 1170, 620, 1050, 2]], foot=('JOY-CON (L) · JOY-CON (R)', 'PIKACHU YELLOW · EEVEE BROWN')),
      trans='zoom', xfade_in=.15, sfx=[[.05, 'gdclick', .4], [.75, 'gdclick', .35]]), ['L4b']),
 (S('L5a'), pre('back', 'cardw', [[.3, 'console flips to its back, low angle']],
      dict(img='sw_back_x4.png', world='noir', h=(620, 680), yaw=(-.7, -.15), pitch=(.35, .12), x=(600, 540), y=(900, 870), card=False, sweep=(.2, 1.2),
           foot=('CONSOLE BACK', 'PIKACHU & EEVEE SILHOUETTES'), glow=(.2, .2, .18)),
      trans='whip', xfade_in=.15, sfx=[[.05, 'whoosh2', .35]]), ['L5a']),
 (S('L5b'), pre('backd', 'photo', [[.4, 'Eevee + Pikachu silhouettes ringed'], [1.7, 'second Pikachu + Eevee pair']],
      dict(img='sw_back_ph.jpg', path=[[0, 1000, 740, 1800, 0], [.85, 1000, 720, 1700, 0], [1.89, 2690, 860, 1400, -1]], rings=[[765, 640, 175, .12, .95], [1235, 590, 175, .28, .95], [2670, 600, 215, 1.35, 0], [2720, 1110, 215, 1.5, 0]], foot=('CONSOLE BACK', 'PIKACHU & EEVEE SILHOUETTES')),
      trans='zoom', xfade_in=.15, sfx=[[.1, 'swoosh', .3]]), ['L5b']),
 (S('L6a1'), pre('rewind', 'rewind', [[.3, 'VHS rewind on the box'], [1.6, 'year rolls back to 2018']],
      dict(roll=(.3, 1.9)), trans='glitch', xfade_in=.15, sfx=[[0, 'glitch', .45]] + [[.35 + k * .2, 'switch', .25] for k in range(8)]), ['L6a1']),
 (S('L6a2'), pre('gamehh', 'game', [[.4, 'handheld: 2D game, YEAR 2018'], [2.4, 'screen: Let\'s Go key art']],
      dict(mode='hh', title_at=r('L6b', 'L6a2'), foot=('FIRST RELEASED 16 NOVEMBER 2018', 'WITH POKÉMON: LET\'S GO, PIKACHU! & LET\'S GO, EEVEE!')),
      trans='zoom', xfade_in=.18, sfx=[[.1, 'bit8', .3], [.55, 'bit8', .25], [1.0, 'bit8', .25], [1.45, 'bit8', .25], [r('L6b', 'L6a2'), 'ding', .35]]), ['L6a2', 'L6b']),
 (S('L7'), pre('gamefs', 'game', [[.3, 'dive into the game'], [1.4, 'years fly by'], [2.6, 'goal: INDONESIA, STAGE CLEAR']],
      dict(mode='fs', flags=FLAGS, goal=GOAL, dive=.35, foot=('8 YEARS LATER', 'OFFICIALLY IN INDONESIA · 10.12.2026')),
      trans='zoom', xfade_in=.18, sfx=[[pass_t(wx), 'coin', .3] for wx, _ in FLAGS] + [[GOAL[1], 'ding', .4], [GOAL[1] + .15, 'flash', .5]]), ['L7']),
 (S('L8'), pre('lgbox', 'cardhit', [[.3, 'Let\'s Go, Pikachu! drops in'], [1.2, 'push']],
      dict(img='lgp_box.png', bg='noir', h=(980, 1080), yaw=(.28, -.05), y=880, impact=[.25], drop=True, foot=('INCLUDED IN THE BUNDLE', 'POKÉMON: LET\'S GO, PIKACHU!')),
      trans='zoom', xfade_in=.18, sfx=[[.22, 'impact', .45], [.25, 'bonecrack', .2]]), ['L8']),
 (S('L9a'), pre('limited', 'photo', [[.3, 'close-up: Nintendo logo on the box top'], [1.1, 'LIMITED stamp'], [2.6, 'pull back: box'], [3.6, 'OFFICIAL STORES ONLY']],
      dict(img='sw_box_ph.jpg', path=[[0, 1727, 200, 700, -2], [1.2, 1727, 260, 900, 0], [2.4, 1674, 1206, 2500, 1], [4.07, 1674, 1206, 2650, 0]],
           stamps=[['LIMITED', 1.0, 560, 1100, -10, 96]], labels=[['SELECTED OFFICIAL RETAILERS ONLY', r('L9b', 'L9a') + .3, 400]],
           foot=('WHILE STOCK LASTS', 'NINTENDO INDONESIA · OFFICIAL RETAILERS')),
      trans='glitch', xfade_in=.15, sfx=[[1.0, 'flash', .55], [1.02, 'impact', .4], [r('L9b', 'L9a') + .3, 'uiclick', .35]]), ['L9a', 'L9b']),
 (S('L10a'), pre('jkt', 'dmap', [[.4, 'map'], [1.6, 'zoom: Jakarta pin'], [2.6, 'box lands']],
      dict(cam=[[0, 116, 8, 20], [1.8, 106.83, -5.2, 70], [2.97, 106.83, -5.0, 78]], pins=[['CENTRAL PARK MALL · JAKARTA', 106.83, -6.2, 1.2]],
           cards=[['sw_box_x4.png', 106.83, -6.2, 1.8, 420, 140]], foot=('CENTRAL PARK MALL · JAKARTA', 'LAUNCH EVENT')),
      trans='zoom', xfade_in=.18, sfx=[[.1, 'whoosh2', .3], [1.2, 'pop', .4], [1.8, 'drop', .4]]), ['L10a']),
 (S('L10b'), pre('range', 'calr', [[.4, 'Dec/Jan calendars'], [1.2, 'range fills'], [2.0, '25 HARI']], dict(sweep=(.1, 1.55)), trans='whip', xfade_in=.15,
      sfx=[[.1 + k * .12, 'switch', .2] for k in range(12)] + [[1.55, 'flash', .5]]), ['L10b']),
 (S('L11a'), pre('shutter', 'shutter', [[.3, 'closed shutter, POP-UP STORE sign'], [1.0, 'shutter rolls up'], [1.9, 'logo inside']], dict(open_=(.25, 1.35)),
      trans='glitch', xfade_in=.15, sfx=[[.25, 'metal_whoosh', .45], [1.35, 'reveal', .35]]), ['L11a']),
 (S('L11b'), pre('journey', 'logo2', [[.3, 'Pokémon logo, batik card rises'], [1.2, 'PIKACHU\'S INDONESIA JOURNEY']],
      dict(lab_at=.45, foot=('PIKACHU\'S INDONESIA JOURNEY', 'THE POKÉMON COMPANY · CENTRAL PARK MALL 2')),
      trans='zoom', xfade_in=.18, sfx=[[.15, 'reveal', .35]]), ['L11b']),
 (S('L12a'), pre('trip', 'dmap', [[.4, 'TAIPEI pin'], [2.2, 'Taipei\'s Pikachu'], [3.6, 'footsteps walk south'], [4.9, 'JAKARTA']],
      dict(cam=[[0, 121.0, 22.5, 46], [2.3, 120.6, 21.0, 40], [2.95, 114.0, 9.5, 22], [4.5, 113.0, 8.5, 22.5], [5.16, 109.5, -1.5, 30]],
           pins=[['TAIPEI', 121.56, 25.03, .15], ['JAKARTA', 106.83, -6.2, 4.3]], walk=WALK, n_steps=NST,
           cards=[['c_pika_taipei.png', 121.56, 25.03, r('L12b', 'L12a') + .1, 560, 130]], foot=('TAIPEI\'S PIKACHU · 057/SV-P', 'POKÉMON CENTER TAIPEI OPENING PROMO · 2023')),
      trans='whip', xfade_in=.18, sfx=[[.15, 'pop', .35], [r('L12b', 'L12a') + .1, 'pop', .4]] + [[round(st, 2), 'tap', .22] for st in steps[::2]] + [[4.3, 'ding', .3]]), ['L12a', 'L12b', 'L12c']),
 (49.35, pre('batik', 'fan', [[.5, 'batik prints deal in'], [1.3, 'fan of 4']],
      dict(cards=['c_batik_101.png', 'c_batik_154.png', 'c_batik_155.png', 'c_batik_190.png'], at=.02, gap=.12, open_at=.6, h=600, world='halftone',
           labels=['101/SV-P', '154/SV-P', '155/SV-P', '190/SV-P'], foot=('PIKACHU BERKEMEJA BATIK', 'INDONESIA-EXCLUSIVE PROMOS · 2024')),
      trans='zoom', xfade_in=.15, sfx=[[.02 + k * .12, 'pop', .3] for k in range(4)]), ['L12c']),
 (S('L13a'), pre('ring', 'ring2', [[.4, 'ring of cards'], [1.8, 'TAG A FRIEND']],
      dict(cards=['c_eevee_class.png', 'c_batik_155.png', 'c_eevee_poncho.png', 'c_pika_taipei.png', 'c_batik_190.png'],
           q=['TAG TEMANMU!', r('L13b', 'L13a')], foot=('CENTRAL PARK MALL · JAKARTA', '10.12.2026 – 03.01.2027')),
      trans='leak', xfade_in=.25, sfx=[[.1, 'whoosh2', .35], [r('L13b', 'L13a'), 'uiclick', .4]]), ['L13a', 'L13b']),
 (S('L14'), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['L14']),
]
for _, sc, _k in SC: sc.setdefault('trans', 'whip'); sc.setdefault('xfade_in', .18)
SC[0][1].pop('trans'); SC[0][1].pop('xfade_in')
base = json.load(open('reel.json')); [base.pop(k) for k in ('scenes',)]
base['voiceover'] = 'vo60.wav'; base['title'] = 'Video 26 v2 — Nintendo resmi di Indonesia: Switch Pikachu & Eevee Edition'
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
json.dump(cfg, open('reel2.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:55])
print('total', END)
