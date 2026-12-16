"""build_cfg.py - Video 27 Top 5 Pikachu: shots timed to the tightened VO (timeline.json; phrase map from silencedetect
-32dB d=.12 / -30dB d=.07 segments matched to each line's syllable count)."""
import json
import os
TRIAL = os.environ.get('TRIAL') == '1'
T = json.load(open('timeline_trial.json' if TRIAL else 'timeline.json')); L = {k: (a, b, txt) for a, b, txt, k in T['lines']}; END = round(T['total'] + .45, 2)
s = lambda k: L[k][0]; e = lambda k: L[k][1]
CAP = {'TR1': [("Open your binder now.", 1)], 'TR2': [("If you have one of these 5 Pikachu…", 1)], 'TR3': [("you've got a card collectors are hunting for!", 1)],
 'H1a': [("Is a Pikachu in your binder…", 1)], 'H1b': [("…on this Top 5?", 1)],
 'H2a': [("From Tokyo to Jakarta,", 1)], 'H2b': [("the 5 Pikachu cards that got", .5), ("the most attention this year!", .5)],
 'N5a': [("#5", 1)], 'N5b': [("Pikachu ex SAR from MEGA Dream ex.", 1)], 'N5c': [("Released late last year,", 1)],
 'N5d': [("it became Japan's most-traded Pikachu", .62), ("in the first half of 2026.", .38)],
 'N4a': [("#4", 1)], 'N4b': [("Detective Pikachu.", 1)], 'N4c': [("A pre-order bonus for", .35), ("Detective Pikachu Returns on Nintendo Switch.", .65)],
 'N3a': [("#3", 1)], 'N3b': [("Pikachu Art Rare from the 151 set.", 1)], 'N3c': [("Look closely…", 1)],
 'N3d': [("Gengar and Psyduck are hiding back there!", 1)], 'N3e': [("On Kard Avenue,", .3), ("it's the Pikachu you open the most.", .7)],
 'N2a': [("#2", 1)], 'N2b': [("The first promo Pikachu", .5), ("of the Scarlet & Violet era.", .5)],
 'N2c': [("A pre-order bonus for", .4), ("Pokémon Scarlet & Violet,", .6)], 'N2d': [("also on Switch.", 1)],
 'N1a': [("And #1…", 1)], 'N1b': [("McDonald's Japan Pikachu!", 1)], 'N1c': [("Over 300,000 graded at PSA.", 1)],
 'N1d': [("No other Pikachu has been graded this much.", 1)],
 'T1': [("Fun fact: 3 of these 5", .45), ("never came from a booster pack.", .55)], 'T2': [("Two were Switch game bonuses in Japan,", 1)],
 'T3': [("and one more…", 1)], 'T4': [("came from a McDonald's Happy Meal!", 1)],
 'P1': [("Which one is in your binder?", 1)], 'P2': [("Find the Pikachu you want at Kard Avenue!", 1)],
 'E1': [("Follow Kard Avenue for more card stories,", .55), ("and download the app now!", .45)]}
S = lambda k, d=.16: round(s(k) - d, 2)
rel = lambda k, st, f=0.: round(s(k) + (e(k) - s(k)) * f - st, 2)
pre = lambda name, fn, keys, world, **k: dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world, **k)
PAGES = [['32_crownzenith_160.png', '34_chr_073_071.png', '36_pikachuex_238_191.png', '38_nagaba_208SP.png', '30_batik_154SVP.png', '40_pikazekrom_100_095.png', '42_promo_133MP.png', 'batik_1.png', '33_gg30.png'],
         ['37_cherryblossom_211SMP.png', '41_wcs23_001_030.png', '31_greyfelthat_085.png', '35_vmax_046_184.png', '43_30th_167_130.png', '39_pikachuv_TG16.png', 'batik_3.png', '32_crownzenith_160.png', 'batik_4.png'],
         ['33_gg30.png', '38_nagaba_208SP.png', '36_pikachuex_238_191.png', '42_promo_133MP.png', '34_chr_073_071.png', '31_greyfelthat_085.png', '40_pikazekrom_100_095.png', '35_vmax_046_184.png', '30_batik_154SVP.png']]
F_SAR = ('PIKACHU EX SAR · M2a 234/193 (JP)', 'MEGA DREAM EX · ILLUS. JAMES TURNER')
F_DET = ('DETECTIVE PIKACHU · 098/SV-P (JP)', 'DETECTIVE PIKACHU RETURNS · EARLY-PURCHASE BONUS · 2023')
F_151 = ('PIKACHU AR · 173/165 (JP)', 'POKÉMON CARD 151 · ILLUS. HIROYUKI YAMAMOTO')
F_SV = ('PIKACHU · 001/SV-P (JP)', 'SCARLET & VIOLET EARLY-PURCHASE BONUS · 18 NOV 2022')
F_MCD = ('PIKACHU · 020/M-P (JP)', "MCDONALD'S HAPPY SET · JAPAN · 2025")
sc = []
def add(st, scene, keys): sc.append((st, scene, keys))

if TRIAL:
    t0 = 0.0
    add(t0, pre('tprompt', 'tprompt', [[.4, 'OPEN YOUR BINDER? dialog'], [1.2, 'YES clicked'], [1.55, 'zoom through']], dict(click=rel('TR1', t0, .72)),
        sfx=[[.05, 'pop', .4], [.1, 'bit8', .3], [rel('TR1', t0, .72), 'gdclick', .55], [rel('TR1', t0, .72) + .25, 'whoosh2', .35]]), ['TR1'])
    t0 = S('TR2')
    add(t0, pre('tsil', 'tsil', [[.5, 'silhouettes flip in'], [1.6, 'five ? cards'], [2.2, 'glint sweep']], dict(flip_at=.18, glint=rel('TR2', t0, .62)),
        trans='zoom', xfade_in=.18, sfx=[[.18 + i * .26, 'swoosh', .25] for i in range(5)] + [[rel('TR2', t0, .62), 'reveal', .35]]), ['TR2'])
    t0 = S('TR3')
    add(t0, pre('twanted', 'twanted', [[.9, 'reticles lock'], [1.9, 'WANTED! + camera flashes'], [2.6, 'hold']], dict(lock=[.2, .17], stamp=rel('TR3', t0, .52)),
        trans='glitch', xfade_in=.15, sfx=[[.2 + i * .17, 'uiclick', .35] for i in range(5)] + [[rel('TR3', t0, .52), 'impact', .5], [rel('TR3', t0, .52) + .02, 'flash', .45]] + [[rel('TR3', t0, .52) + .1 + j * .12, 'shutter', .25] for j in range(6)]), ['TR3'])
else:
    t0 = 0.0
    add(t0, pre('hook2', 'hook2', [[.15, 'CRT power-on'], [.9, 'YOUR BINDER inventory scrolling'], [2.0, 'glitch: TOP 5 ?'], [3.0, 'five slots dropped in']],
        dict(q_at=rel('H1b', t0) - .08),
        sfx=[[.0, 'tap', .5], [.0, 'bonecrack', .18], [.03, 'glitch', .45], [.07, 'reveal', .4], [.15, 'flash', .45], [.19, 'glitch', .35], [.45, 'glitch', .15]] + [[.6 + k * .14, 'tap', .12] for k in range(6)] + [[rel('H1b', t0) - .08, 'glitch', .35]] + [[rel('H1b', t0) + .3 + k * .1, 'drop', .25] for k in range(5)]), ['H1a', 'H1b'])
t0 = S('H2a')
add(t0, pre('map', 'map', [[.1, 'pin on Tokyo'], [1.0, 'route ticks south'], [1.8, 'Jakarta'], [2.8, 'whole route + checkpoints'], [4.6, 'TOP 5 LOADING']],
    dict(walk=[.32, rel('H2a', t0, 1) + .02], pull=[rel('H2a', t0, 1) + .05, rel('H2a', t0, 1) + .9], load=[3.2, round(e('H2b') - t0 - .05, 2)]),
    trans='glitch', xfade_in=.15,
    sfx=[[.1, 'drop', .35]] + [[.35 + k * .09, 'tap', .18] for k in range(15)] + [[rel('H2a', t0, 1), 'coin', .4], [3.2, 'bit8', .3]] + [[3.3 + k * .14, 'switch', .22] for k in range(10)]), ['H2a', 'H2b'])
t0 = S('N5a')
add(t0, pre('stage5', 'stage', [[.35, 'STAGE 5']], dict(n='5', title='SPECIAL ART RARE', img='05_pikachuex_sar_M2a234.png'), trans='zoom', xfade_in=.18,
    sfx=[[.02, 'bit8', .45], [.06, 'impact', .35]] + [[.2 + k * .04, 'gdclick', .15] for k in range(8)]), ['N5a'])
t0 = S('N5b', .15)
add(t0, pre('sar', 'hero', [[.4, 'card rises in the arena'], [1.6, 'sparkle + sweep'], [2.6, 'hold']],
    dict(img='05_pikachuex_sar_M2a234.png', world='arena', h=[900, 1060], y=[1500, 880], rise=[0, .6], yaw=[.45, -.08], sparkle=True, glow=[.3, .2, .3], sweep=[.5, 1.8], foot=F_SAR),
    trans='whip', xfade_in=.2, sfx=[[.05, 'whoosh2', .4], [.55, 'reveal', .3]]), ['N5b'])
t0 = S('N5c')
add(t0, pre('cal', 'cal', [[.2, 'macro: crystal crown'], [.9, 'calendar flips to 28'], [1.4, 'RELEASED, Pikachu face']],
    dict(img='05_pikachuex_sar_M2a234_hd_k.jpg', path=[[0, 700, 380, 1000, 0], [1.6, 720, 820, 1250, 0]], at=.18, cal=['NOV', '2025', 28], stamp_at=1.0,
         foot=('RELEASED 28 NOV 2025', 'HIGH CLASS PACK · MEGA DREAM EX')),
    trans='zoom', xfade_in=.18, sfx=[[.18 + k * .06, 'switch', .18] for k in range(13)] + [[1.0, 'ding', .3]]), ['N5c'])
t0 = S('N5d', .14)
add(t0, pre('score', 'score', [[.6, 'HI-SCORE table'], [1.8, 'NEW RECORD: #1'], [3.4, 'JAN – JUN 2026']],
    dict(rows=['PIKACHU EX SAR · M2a', "TOHOKU'S PIKACHU · SV-P", "FUKUOKA'S PIKACHU · SV-P", 'PIKACHU · 001/SV-P', "HIROSHIMA'S PIKACHU"],
         rec_at=1.45, per_at=2.75, foot=('SOURCE: SNKRDUNK · MOST-TRADED JAPANESE CARDS', 'PIKACHU RANKS · 1 JAN – 30 JUN 2026'))),
    ['N5d'])
sc[-1][1].update(trans='page', xfade_in=.25, sfx=[[.25 + k * .09, 'gdclick', .25] for k in range(4)] + [[1.45, 'coin', .45], [1.5, 'swoosh', .3], [2.75, 'uiclick', .35]])
t0 = S('N4a')
add(t0, pre('stage4', 'stage', [[.35, 'STAGE 4']], dict(n='4', title='PROMO CARD', img='04_detective_098SVP_hires.png'), trans='glitch', xfade_in=.15,
    sfx=[[.02, 'bit8', .45], [.06, 'impact', .35]] + [[.2 + k * .04, 'gdclick', .15] for k in range(6)]), ['N4a'])
t0 = S('N4b', .15)
add(t0, pre('detflip', 'hero', [[.3, 'noir: card flips in'], [1.0, 'spotlight']],
    dict(img='04_detective_098SVP_hires.png', world='noir', h=[1000, 1080], y=[880, 870], yaw=[0., -.1], flip=[0, .55, 1.55], sweep=[.4, 1.3], foot=F_DET),
    trans='whip', xfade_in=.2, sfx=[[.05, 'swoosh', .4], [.5, 'tap', .3]]), ['N4b'])
t0 = S('N4c', .15)
add(t0, pre('detbox', 'box', [[.3, 'game box slides in'], [1.3, 'card slides out: +1 BONUS!'], [3.3, 'NINTENDO SWITCH · JAPAN · 2023']],
    dict(pop_at=.85, tag_at=3.0, foot=('DETECTIVE PIKACHU RETURNS (JP) · NINTENDO SWITCH', 'EARLY-PURCHASE BONUS: DETECTIVE PIKACHU 098/SV-P'),
         tags=['PRE-ORDER BONUS', 'NINTENDO SWITCH · JAPAN · 2023']),
    trans='zoom', xfade_in=.2, sfx=[[.05, 'whoosh2', .4], [.85, 'swoosh', .35], [1.0, 'coin', .45], [3.0, 'uiclick', .3]]), ['N4c'])
t0 = S('N3a')
add(t0, pre('stage3', 'stage', [[.35, 'STAGE 3']], dict(n='3', title='ART RARE', img='03_151ar_173.png'), trans='glitch', xfade_in=.15,
    sfx=[[.02, 'bit8', .45], [.06, 'impact', .35]] + [[.2 + k * .04, 'gdclick', .15] for k in range(5)]), ['N3a'])
t0 = S('N3b', .15)
add(t0, pre('standup', 'hero', [[.3, 'card lies flat'], [1.3, 'stands up to camera'], [2.6, 'light sweep']],
    dict(img='03_151ar_173.png', world='ink', h=[960, 1040], y=[900, 880], yaw=[.12, -.08], pitch=[1.25, .04], sweep=[1.0, 2.4], foot=F_151),
    trans='whip', xfade_in=.2, sfx=[[.05, 'whoosh2', .35], [.9, 'reveal', .3]]), ['N3b'])
t0 = S('N3c')
fG = rel('N3d', t0, .12); fP = rel('N3d', t0, .36)
add(t0, pre('ispy', 'ispy', [[.4, 'loupe searching'], [fG + .3, 'FOUND: Gengar'], [fP + .3, 'FOUND: Psyduck'], [3.2, 'both circled']],
    dict(finds=[[fG, 160, 2025, 'GENGAR', 600, 1330], [fP, 140, 1010, 'PSYDUCK', 600, 560]],
         wander=[[0.05, 868, 1150], [.55, 1150, 900], [1.0, 600, 1350]], pull=round(e('N3d') - t0 - .35, 2), foot=F_151),
    trans='zoom', xfade_in=.18, sfx=[[.1, 'swoosh', .3], [fG, 'coin', .45], [fP, 'coin', .45]]), ['N3c', 'N3d'])
t0 = S('N3e', .15)
add(t0, pre('views', 'views', [[.5, 'eyes float up'], [2.0, '#1 MOST-VIEWED']], dict(top_at=1.55, foot=('KARD AVENUE LISTING VIEWS · PAST 12 MONTHS', 'AS OF 8 DEC 2026'))),
    ['N3e'])
sc[-1][1].update(trans='whip', xfade_in=.2, sfx=[[.1, 'whoosh2', .3], [1.55, 'ding', .35]])
t0 = S('N2a')
add(t0, pre('stage2', 'stage', [[.35, 'STAGE 2']], dict(n='2', title='PROMO CARD', img='02_sv_001SVP.png'), trans='glitch', xfade_in=.15,
    sfx=[[.02, 'bit8', .45], [.06, 'impact', .35]] + [[.2 + k * .04, 'gdclick', .15] for k in range(6)]), ['N2a'])
t0 = S('N2b', .15)
add(t0, pre('svmacro', 'photo2', [[.3, 'macro: Pikachu'], [1.2, 'glide down'], [2.2, 'Scarlet / Violet logos lit']],
    dict(img='02_sv_001SVP_hd_k.jpg', path=[[0, 690, 760, 1250, 0], [1.1, 700, 900, 1500, 0], [1.75, 716, 1450, 2550, 0], [2.7, 716, 1420, 2700, 0]],
         lifts=[[[0, 1470, 440, 1760], 1.8, 0], [[990, 1470, 1432, 1760], 1.95, 0]], liftdim=.55, foot=F_SV),
    trans='zoom', xfade_in=.18, sfx=[[.1, 'whoosh2', .3], [1.8, 'tap', .35], [1.95, 'tap', .35]]), ['N2b'])
t0 = S('N2c')
add(t0, pre('svboxes', 'boxes', [[.4, 'Scarlet + Violet slide in behind'], [1.6, 'PRE-ORDER BONUS · 2022']],
    dict(at=[.1, .25], tag_at=.4, tag='PRE-ORDER BONUS · 2022', foot=('POKÉMON SCARLET & VIOLET · NINTENDO SWITCH', 'EARLY-PURCHASE BONUS · JAPAN · 18 NOV 2022')),
    trans='whip', xfade_in=.2, sfx=[[.1, 'swoosh', .35], [.25, 'swoosh', .35], [.4, 'coin', .4]]), ['N2c'])
t0 = S('N2d', .15)
add(t0, pre('oled', 'photo2', [[.3, 'Switch OLED, S/V edition dock'], [.9, 'push in']],
    dict(img='54_switch_oled_scarlet_violet_k.jpg', path=[[0, 600, 360, 760, 0], [1.1, 520, 380, 560, 0]], foot=('NINTENDO SWITCH OLED', 'POKÉMON SCARLET & VIOLET EDITION')),
    trans='glitch', xfade_in=.15, sfx=[[.05, 'glitch', .3]]), ['N2d'])
t0 = S('N1a')
add(t0, pre('boss', 'boss', [[.3, 'WARNING'], [1.2, 'BOSS STAGE, card shaking']], dict(), trans='glitch', xfade_in=.15,
    sfx=[[.0, 'glitch', .4], [.05, 'bit8', .45], [.55, 'bit8', .45], [1.05, 'bit8', .45], [1.55, 'bit8', .45], [.2, 'bonecrack', .25]]), ['N1a'])
t0 = S('N1b', .15)
add(t0, pre('mcdslam', 'cardhit', [[.1, 'slam'], [.6, 'impact'], [1.3, 'hold']],
    dict(img='01_mcd_020MP.png', bg='arena', drop=True, impact=[.26], lines_at=.0, glow=[.35, .25, .05], foot=F_MCD),
    trans='burst', xfade_in=.3, sfx=[[.0, 'whoosh2', .4], [.26, 'impact', .55], [.28, 'flash', .5]]), ['N1b'])
t0 = S('N1c', .15)
add(t0, pre('slabs', 'slabs', [[.6, 'slabs rain down'], [1.8, 'counter rolling'], [2.8, '300.000+']],
    dict(count=[.15, 2.2], num=300295, foot=('PSA POPULATION · GEMRATE DATA VIA LUDEX', 'MOST-GRADED PIKACHU CARD · MAY 2026')),
    trans='zoom', xfade_in=.18, sfx=[[.1 + k * .12, 'drop', .14] for k in range(16)] + [[2.2, 'ding', .35]]), ['N1c'])
t0 = S('N1d', .15)
add(t0, pre('towers', 'towers', [[.4, 'tallest tower'], [1.5, 'all four towers'], [2.3, 'NO OTHER PIKACHU IS GRADED MORE']],
    dict(cols=[['01_mcd_020MP.png', 300295, ''], ['02_sv_001SVP.png', 83138, ''], ['04_detective_098SVP_hires.png', 51133, ''], ['03_151ar_173.png', 49013, '']],
         top_at=1.1, foot=('PSA GRADED COPIES · MAY 2026', '1 SLAB = 10.000 CARDS · SOURCE: GEMRATE VIA LUDEX')),
    trans='whip', xfade_in=.2, sfx=[[.1, 'whoosh2', .35], [1.1, 'uiclick', .35]]), ['N1d'])
t0 = S('T1', .15)
add(t0, pre('nopack', 'nopack', [[.8, '3 / 5 + three cards'], [1.6, 'booster pack'], [2.5, 'crossed out']],
    dict(n_at=.55, x_at=rel('T1', t0, .85)), trans='glitch', xfade_in=.15,
    sfx=[[.55, 'impact', .35], [.2, 'swoosh', .3], [.34, 'swoosh', .3], [.48, 'swoosh', .3], [rel('T1', t0, .85), 'bonecrack', .35], [rel('T1', t0, .85) + .02, 'flash', .4]]), ['T1'])
t0 = S('T2', .14)
h1 = rel('T2', t0, .2); h2 = rel('T2', t0, .72); h3 = rel('T4', t0, .3)
add(t0, pre('platform', 'platform', [[.3, 'collector runs'], [h1 + .4, 'block 1: Scarlet + 001/SV-P'], [h2 + .4, 'block 2: Detective box + 098'], [h3 - .4, 'block 3 wobbles'], [h3 + .6, 'burger box + McDonald\'s card']],
    dict(hits=[h1, h2, h3], wob=[rel('T3', t0), h3 - .05], hx=[[0, 90], [h1, 210], [h2, 540], [h2 + .8, 790], [h3, 870], [4.6, 1000]],
         items=[['50_box_scarlet.png', '02_sv_001SVP.png'], ['52b_box_detective_returns_JP.png', '04_detective_098SVP_hires.png'], ['burger', '01_mcd_020MP.png']],
         foot=('3 OF THE TOP 5 NEVER CAME FROM A PACK', 'TWO SWITCH GAME BONUSES (JP) · ONE HAPPY SET (JP)')),
    trans='page', xfade_in=.25, sfx=[[h1, 'coin', .45], [h2, 'coin', .45], [h3, 'coin', .5], [h3 + .05, 'pop', .4]] + [[rel('T3', t0) + k * .2, 'tap', .2] for k in range(4)]), ['T2', 'T3', 'T4'])
t0 = S('P1', .15)
CARDS = ['31_greyfelthat_085.png', '32_crownzenith_160.png', '33_gg30.png', '34_chr_073_071.png', '35_vmax_046_184.png', '30_batik_154SVP.png',
         '36_pikachuex_238_191.png', '37_cherryblossom_211SMP.png', '38_nagaba_208SP.png', '39_pikachuv_TG16.png', '40_pikazekrom_100_095.png', '41_wcs23_001_030.png']
add(t0, pre('select', 'select', [[.4, 'SELECT YOUR PIKACHU'], [1.0, 'cursor hops'], [1.9, 'cursor on Batik Pikachu']],
    dict(cards=CARDS, hops=[[.2, 0], [.55, 2], [.9, 7], [1.25, 10], [1.6, 5]]), trans='zoom', xfade_in=.18,
    sfx=[[x, 'gdclick', .4] for x in (.2, .55, .9, 1.25, 1.6)]), ['P1'])
t0 = S('P2', .13)
add(t0, pre('batik', 'zoomsel', [[.1, 'SELECT!'], [1.0, 'push into batik shirt'], [1.9, '500+ PIKACHU CARDS ON KARD AVENUE']],
    dict(path=[[0, 868, 1212, 2700, 0], [.8, 980, 760, 1300, 0], [1.9, 1060, 620, 820, 0], [2.6, 1000, 650, 760, 0]], sel_at=.02, lab_at=1.2,
         foot=('PIKACHU BERKEMEJA BATIK · 154/SV-P (ID)', 'AVAILABLE ON KARD AVENUE')),
    trans='zoom', xfade_in=.2, sfx=[[.02, 'coin', .45], [.3, 'whoosh2', .3], [1.2, 'uiclick', .35]]), ['P2'])
t0 = S('E1')
add(t0, dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['E1'])

base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=True, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.06, 'contrast': 1.06}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=75, caption_shadow='strong', voiceover=('vo_tight_trial.wav' if TRIAL else 'vo_tight.wav'),
            title='Video 27 — Top 5 Pikachu')
out = []
for k, (st, scn, keys) in enumerate(sc):
    en = sc[k + 1][0] if k + 1 < len(sc) else END; scn['dur'] = round(en - st, 3)
    vo = ' '.join(L[x][2] for x in keys); g = []
    for x in keys:
        a, b = L[x][0], L[x][1]; acc = a
        for txt, fr in CAP[x]:
            b2 = acc + (b - a) * fr; g.append([txt, round(max(0, acc - st), 2), round(min(scn['dur'], b2 - st + .12), 2)]); acc = b2
    scn['vo'] = vo; scn['caption'] = ' '.join(x[0] for x in g)
    scn['vo_window'] = [round(max(0, L[keys[0]][0] - st), 2), round(min(scn['dur'], L[keys[-1]][1] - st), 2)]
    if len(g) > 1: scn['caption_groups'] = g
    scn['beat'] = f'Shot {k + 1}'
    out.append(scn)
cfg = dict(base); cfg['scenes'] = out
cfg['post_caption'] = ("5 kartu Pikachu yang paling banyak dapet perhatian tahun ini ⚡\n\n#5 Pikachu ex SAR (MEGA Dream ex) · #4 Detective Pikachu 098/SV-P · "
    "#3 Pikachu AR 151 · #2 Pikachu 001/SV-P · #1 Pikachu McDonald's Jepang 020/M-P\n\nKartu Pikachu mana yang ada di binder kamu? Cari kartu Pikachu incaranmu di Kard Avenue. "
    "Download Kard Avenue di Google Play & App Store\n\nData: SNKRDUNK (penjualan Jepang, Nov 2025–Jun 2026), PSA via GemRate/Ludex (Mei 2026), views listing Kard Avenue (Des 2026)\n\n"
    "#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia #pikachu")
json.dump(cfg, open('reel_trial.json' if TRIAL else 'reel.json', 'w'), indent=1, ensure_ascii=False)
for k, scn in enumerate(out): print(k + 1, sc[k][0], scn['dur'], scn.get('world_fn', scn['type']), '|', scn['caption'][:60])
print('total', END)
