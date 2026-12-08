"""build_cfg.py - Video 25 Counterfeit Check: shots timed to the tightened VO (timeline.json, phrase map checked against
silencedetect gaps + pocketsphinx landmarks). Inner word times measured with silencedetect -30dB d=.1 on vo_tight.wav."""
import json
T = json.load(open('timeline_trial.json')); L = {k: (a, b, txt) for a, b, txt, k in T['lines']}; END = T['total']
s = lambda k: L[k][0]; e = lambda k: L[k][1]

# (VO text, English caption, start, end) — VO pieces as recorded
CAP = {
 'TH1a': "Imagine some of the cards you own right now…", 'TH1b': "are fake!",
 'TH2a': "Last month,", 'TH2b': "Dutch customs found", 'TH2c': "1.7 million fake Pokémon cards,", 'TH2d': "in one container.",
 'L1a': "1.7 million Pokémon cards.", 'L1b': "All of them fake.",
 'L2a': "Dutch customs found them", 'L2b': "in one container in Rotterdam.",
 'L3': "Stacked up, they'd be over 500 metres tall!", 'L4': "At first glance, they look real.",
 'L5a': "So how do you check?", 'L5b': "Here are five ways. Save this!",
 'T1a': "1. The back.", 'T1b1': "Compare it with a real card.", 'T1b2': "The real one has crisp borders.",
 'T1b3': "The fake looks faded,", 'T1c': "with ink bleeding.",
 'T2a': "2. Spelling.", 'T2b': "", 'T2c': "This one says Caterpie,", 'T2d': "but the art is Charizard.",
 'T2e': "This Jolteon \"evolves from Reevee\".", 'T2f': "And Pokémon with no accent on the e?", 'T2g': "Watch out!",
 'T3a': "3. Small details.", 'T3b': "On this fake Jirachi,", 'T3c1': "the art doesn't break the frame,", 'T3c2': "the height is wrong,",
 'T3c3': "and the text is shifted.", 'T3d': "It even says \"PocketMonster\"!",
 'T4a': "4. Foil pattern.", 'T4b': "", 'T4c': "The real gold Ultra Ball has a textured gold shine.", 'T4d': "The fake?", 'T4e': "A totally different pattern.",
 'T5a': "5. The core layer.", 'T5b': "", 'T5c1': "Real cards show a thin dark line on the edge,", 'T5c2': "so they barely let light through.",
 'L11a': "But remember,", 'L11b': "fakes keep getting better.", 'L11c': "One test isn't enough.",
 'L12a': "Safest way?", 'L12b': "Buy from a trusted place.", 'L12c1': "At Kard Avenue,", 'L12c2': "every card is guaranteed authentic.",
 'L12d1': "100% real,", 'L12d2': "guaranteed!",
 'L13': "Follow Kard Avenue, and download the app now."}
# split phrases at measured inner pauses
_OLD0 = {'T1b': 17.66, 'T5c': 46.88, 'L12c': 58.36, 'L12d': 61.23}   # phrase starts the inner pauses were measured against
_REL = {'T1b': [('T1b1', 17.66, 18.87), ('T1b2', 19.41, 20.79), ('T1b3', 21.09, 22.25)], 'T5c': [('T5c1', 46.88, 49.16), ('T5c2', 49.36, 51.71)],
        'L12c': [('L12c1', 58.36, 59.09), ('L12c2', 59.22, 60.98)], 'L12d': [('L12d1', 61.23, 62.20), ('L12d2', 62.45, 63.17)]}
SPLIT = {k: [(kk, round(L[k][0] + a - _OLD0[k], 3), round(L[k][0] + b - _OLD0[k], 3)) for kk, a, b in v] for k, v in _REL.items()}
VO = {}
for a, b, txt, k in T['lines']:
    if k in SPLIT:
        words = txt.split(); n = len(SPLIT[k]); bounds = {'T1b': [4, 8, 11], 'T5c': [8, 15], 'L12c': [3, 7], 'L12d': [3, 4]}[k]; i0 = 0
        for (kk, a2, b2), i1 in zip(SPLIT[k], bounds): VO[kk] = (' '.join(words[i0:i1]), a2, b2); i0 = i1
    else: VO[k] = (txt, a, b)
# merge tip-number + title pieces into one caption line
VO['T2a'] = ('Dua, ejaan.', s('T2a'), e('T2b')); VO.pop('T2b'); CAP['T2a'] = "2. Spelling."
VO['T4a'] = ('Empat, pola foil.', s('T4a'), e('T4b')); VO.pop('T4b')
VO['T5a'] = ('Lima, lapisan tengah.', s('T5a'), e('T5b')); VO.pop('T5b')
ln = lambda k: (VO[k][0], CAP[k], VO[k][1], VO[k][2])
S = lambda k: VO[k][1] - .16

def pre(name, fn, keys, world, **k):
    return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world, **k)
cue = lambda k: round(VO[k][1] - S('T3b') - .15, 2)
FT = ('PHOTO: TCGPLAYER', 'HOW TO SPOT FAKE POKÉMON CARDS')
FD = ('FOTO: DOUANE NEDERLAND', 'PORT OF ROTTERDAM · MAY 2026')

# local cue helper: time of a phrase relative to a shot start
SC = [
 (0.0, pre('binder', 'binder3', [[.6, 'page 1 flips'], [1.7, 'page 2 flips'], [2.6, 'last page'], [round(s('TH1b') + .75, 2), 'fakes revealed: red flash, stamps']],
      dict(pages=[['show1_c.png', 'show2_c.png', 'show3_c.png', 'jirachi_real_c.png', 'show5_c.png', 'charizard_real_c.png', 'show4_c.png', 'show6_c.png', 'ultra_real_c.png'],
                  ['charizard_real_c.png', 'show6_c.png', 'show5_c.png', 'show3_c.png', 'ultra_real_c.png', 'show1_c.png', 'jirachi_real_c.png', 'show2_c.png', 'show4_c.png'],
                  ['show4_c.png', 'jirachi_real_c.png', 'show1_c.png', 'show6_c.png', 'charizard_real_c.png', 'show2_c.png', 'show5_c.png', 'ultra_real_c.png', 'show3_c.png'],
                  ['show2_c.png', 'show3_c.png', 'ultra_real_c.png', 'show5_c.png', 'show4_c.png', 'jirachi_real_c.png', 'show6_c.png', 'charizard_real_c.png', 'show1_c.png'],
                  ['show1_c.png', 'caterpie_card.png', 'show2_c.png', 'jirachi_real_c.png', 'fk_jol.png', 'show3_c.png', 'charizard_real_c.png', 'show5_c.png', 'fk_ult.png']],
           fakes=[1, 4, 8], flips=[[0, .7], [.7, 1.4], [1.4, 2.1], [2.1, 2.85]], fake_at=round(s('TH1b') + .38, 2), gap=.14), sfx=[[x, 'swoosh', .35] for x in (.05, .75, 1.45, 2.15)] + [[round(s('TH1b') + .38 + k * .14 - .2, 2), 'glitch', .3] for k in range(3)] + [[round(s('TH1b') + .38, 2), 'impact', .5]] + [[round(s('TH1b') + .38 + k * .14, 2), 'flash', .5] for k in range(3)]), ['TH1a', 'TH1b']),
 (S('TH2a'), pre('portT', 'port', [[.3, 'night port, customs scan beam'], [1.9, 'doors open: boxes inside']],
      dict(open_at=1.0, scan=(.15, .95), tag_at=1.6), trans='glitch', xfade_in=.15,
      sfx=[[.15, 'reveal', .3], [1.0, 'metal_whoosh', .45], [1.6, 'uiclick', .35]]), ['TH2a', 'TH2b']),
 (S('TH2c'), pre('swarmT', 'swarm', [[.3, 'card storm'], [1.6, 'counter runs'], [3.2, '1.719.000 · IN ONE CONTAINER']],
      dict(counter=dict(a=.15, b=1.7, n=1719000, y=1240, label='FAKE POKÉMON CARDS')), trans='zoom', xfade_in=.18,
      badges=[{'text': 'IN ONE CONTAINER', 'at': round(s('TH2d') - S('TH2c'), 2), 'hl': False}],
      sfx=[[.05, 'whoosh2', .4]] + [[.2 + k * .15, 'switch', .35] for k in range(10)] + [[1.7, 'impact', .45]]), ['TH2c', 'TH2d']),
 (S('L3'), pre('tower', 'tower', [[.3, 'stack rising'], [1.8, '515 M']], dict(), trans='zoom', xfade_in=.2,
      sfx=[[.1, 'whoosh2', .4]] + [[.2 + k * .2, 'switch', .3] for k in range(9)] + [[2.0, 'ding', .3]]), ['L3']),
 (S('L4'), pre('quiz', 'shell', [[.3, 'shell game: real + fake backs'], [1.3, 'REAL OR FAKE?']], dict(swaps=(.1, .6), q_at=.95),
      trans='glitch', xfade_in=.15, sfx=[[.1, 'swoosh', .35], [.35, 'swoosh', .35], [.95, 'uiclick', .4]]), ['L4']),
 (S('L5a'), pre('list', 'deck', [[.6, 'five checks dealt into a fan'], [2.5, 'SAVE THIS']], dict(at=.15, gap=.17, save_at=2.25), trans='page', xfade_in=.25,
      sfx=[[.15 + k * .17, 'pop', .3] for k in range(5)] + [[2.25, 'tap', .5], [2.27, 'ding', .3]]), ['L5a', 'L5b']),
 # ---- 1 THE BACK
 (S('T1a'), pre('ch1', 'chap', [[.1, '01 slams'], [.9, 'THE BACK']], dict(n='01', title='THE BACK', img='back_official_c.png', imgh=1000, seed=5), trans='zoom', xfade_in=.18,
      sfx=[[.03, 'impact', .45], [.2, 'whoosh2', .3]]), ['T1a']),
 (S('T1b1'), pre('back', 'evid', [[.4, 'print: two backs, FAKE | REAL'], [2.3, 'close-up: real border'], [3.0, 'super close-up: crisp edge'], [4.7, 'super close-up: fake faded edge']],
      dict(img='ven_c.png', h=980, cam=[[0, 755, 510, 1], [1.7, 790, 480, 1], [2.15, 820, 430, 2.4], [2.9, 805, 470, 4.0], [3.55, 805, 600, 4.1], [3.9, 705, 470, 3.0], [4.6, 712, 480, 4.0], [5.9, 712, 610, 4.2]],
           chips=[['FAKE', 'fake', 385, 25, .3, 1.8], ['REAL', 'real', 1123, 25, .45, 1.8]], labels=[['REAL · CRISP BORDER', 2.3, 1440, 36, 3.6], ['FAKE · FADED, INK BLEEDING', 4.1, 1440]], foot=FT),
      trans='whip', xfade_in=.18, sfx=[[.3, 'uiclick', .35], [2.1, 'whoosh2', .35], [3.75, 'swoosh', .45]]), ['T1b1', 'T1b2', 'T1b3', 'T1c']),
 # ---- 2 SPELLING
 (S('T2a'), pre('ch2', 'chap', [[.1, '02 slams'], [.6, 'SPELLING']], dict(n='02', title='SPELLING', seed=8), trans='glitch', xfade_in=.15,
      sfx=[[.03, 'impact', .45]]), ['T2a']),
 (S('T2c'), pre('cater', 'pair', [[.3, 'fake | official'], [1.0, 'lift: Caterpie'], [1.9, 'lift: Charizard art']],
      dict(a='caterpie_card.png', b='charizard_real_c.png', h=640, lifts=[[0, .07, .06, .55, .15, round(s('T2c') - S('T2c') + .55, 2), round(s('T2d') - S('T2c'), 2)],
           [0, .06, .14, .96, .6, round(s('T2d') - S('T2c') + .55, 2), 0], [1, .06, .10, .95, .53, round(s('T2d') - S('T2c') + .55, 2), 0]],
           names=('FAKE PHOTO', 'OFFICIAL CARD'), foot=('FAKE: PHOTO TCGPLAYER', 'REAL: CHARIZARD-EX · XY EVOLUTIONS 12/108')),
      trans='whip', xfade_in=.15, sfx=[[1.0, 'tap', .4], [1.9, 'tap', .4]]), ['T2c', 'T2d']),
 (S('T2e'), pre('jolt', 'evid', [[.4, 'print: fake Jolteon'], [2.4, 'close-up: Reevee'], [3.1, 'super close-up: Reevee'], [4.5, 'super close-up: Pokemon (no é)'], [5.3, 'WATCH OUT']],
      dict(img='jol_c.png', h=980, cam=[[0, 490, 533, 1], [1.7, 474, 300, 1], [2.05, 474, 150, 2.6], [2.8, 474, 150, 4.2], [3.25, 480, 160, 4.3], [3.6, 532, 840, 2.8], [4.3, 532, 840, 4.2], [5.65, 532, 840, 4.5]],
           labels=[['EVOLVES FROM "REEVEE"?', 2.15, 1440, 36, 3.25], ['"POKEMON" · NO É', 3.8, 1440]],
           stamps=[['WATCH OUT', round(s('T2g') - S('T2e'), 2), 540, 1260, -9, 92]], impact=[round(s('T2g') - S('T2e'), 2)], foot=FT),
      trans='zoom', xfade_in=.18, sfx=[[2.0, 'whoosh2', .4], [3.45, 'swoosh', .4], [round(s('T2g') - S('T2e'), 2), 'flash', .6]]), ['T2e', 'T2f', 'T2g']),
 # ---- 3 SMALL DETAILS
 (S('T3a'), pre('ch3', 'chap', [[.1, '03 slams'], [.7, 'SMALL DETAILS']], dict(n='03', title='SMALL DETAILS', img='jirachi_real_c.png', imgh=980, yaw=(-.8, .2), seed=11),
      trans='whip', xfade_in=.18, sfx=[[.03, 'impact', .45]]), ['T3a']),
 (S('T3b'), pre('jfake', 'split', [[.6, 'split fake/real, both cards'], [2.0, 'art beyond the frame'], [3.3, 'height'], [4.3, '"Active" line break'], [6.6, 'PocketMonster vs Pokémon']],
      dict(img='jir_c.png', spots=[[0, 358, 330, 1110, 320, '', 2.3, 0], [cue('T3c1'), 394, 140, 1144, 116, 'ART BEYOND THE FRAME'], [cue('T3c2'), 420, 478, 1162, 470, 'HEIGHT · HT 1\'0" VS HT 1\''],
                                     [cue('T3c3'), 118, 600, 872, 594, '"ACTIVE" LINE BREAK', 1.6, 175], [cue('T3d'), 474, 572, 1219, 568, '"POCKETMONSTER" VS "POKÉMON"', 1.45, 190]],
           foot=FT),
      trans='zoom', xfade_in=.18, sfx=[[cue('T3c1'), 'swoosh', .3], [cue('T3c2'), 'swoosh', .3], [cue('T3c3'), 'swoosh', .3], [cue('T3d'), 'swoosh', .3]]), ['T3b', 'T3c1', 'T3c2', 'T3c3', 'T3d']),
 # ---- 4 FOIL
 (S('T4a'), pre('ch4', 'chap', [[.1, '04 slams'], [.6, 'FOIL PATTERN']], dict(n='04', title='FOIL PATTERN', seed=14), trans='glitch', xfade_in=.15,
      sfx=[[.03, 'impact', .45]]), ['T4a']),
 (S('T4c'), pre('ultra', 'evid', [[.3, 'print: fake | real gold Ultra Ball'], [1.2, 'close-up: real card'], [2.2, 'super close-up: gold texture'], [3.2, 'whip: fake foil'], [4.4, 'super close-up: fake pattern']],
      dict(img='ult_c.png', h=980, cam=[[0, 780, 495, 1], [.45, 1175, 470, 1], [.9, 1175, 470, 2.2], [1.6, 1150, 400, 3.8], [2.6, 1215, 540, 4.2], [2.9, 400, 450, 3.0], [3.5, 380, 450, 3.8], [4.94, 420, 570, 4.2]],
           chips=[['FAKE', 'fake', 380, 20, .2, .8], ['REAL', 'real', 1175, 20, .25, .8]], labels=[['REAL · TEXTURED GOLD', 1.0, 1440, 36, 2.75], ['FAKE · DIFFERENT PATTERN', 3.05, 1440]], foot=FT),
      trans='whip', xfade_in=.18, sfx=[[.2, 'uiclick', .35], [.9, 'whoosh2', .35], [2.75, 'swoosh', .45]]), ['T4c', 'T4d', 'T4e']),
 # ---- 5 CORE LAYER
 (S('T5a'), pre('ch5', 'chap', [[.1, '05 slams'], [.6, 'CORE LAYER']], dict(n='05', title='CORE LAYER', seed=19), trans='zoom', xfade_in=.18,
      sfx=[[.03, 'impact', .45]]), ['T5a']),
 (S('T5c1'), pre('edge', 'evid', [[.3, 'print: real vs fake edge'], [1.5, 'loupe: thin dark line']],
      dict(img='edge.png', h=620, loupe=[[0, 410, 690, 0, 2.8], [.45, 410, 690, 0, 2.8], [.7, 410, 690, 210, 2.8], [2.5, 400, 700, 210, 2.8]],
           labels=[['THIN DARK LINE', 1.4, 1440]], foot=('PHOTO: SAYS', 'REAL CARD (LEFT) · FAKE (RIGHT) · SIDE EDGE')),
      trans='whip', xfade_in=.18, sfx=[[.7, 'swoosh', .4]]), ['T5c1']),
 (S('T5c2'), pre('layers', 'layers2', [[.2, 'layers split'], [.9, 'light from below'], [2.0, 'real blocks / fake glows']], dict(beam_at=.4), trans='focus', xfade_in=.25,
      sfx=[[.1, 'whoosh2', .3], [.4, 'reveal', .35]]), ['T5c2']),
 # ---- not enough
 (S('L11a'), pre('latios', 'evid', [[.3, 'print: original vs counterfeit, hard to tell'], [1.6, 'light sweep']],
      dict(img='latios.png', h=760, yaw=(-.12, .06), foot=('PHOTO: CARDMARKET', 'GOOD FAKES LOOK ALMOST THE SAME')),
      trans='glitch', xfade_in=.15, sfx=[[0, 'glitch', .35]]), ['L11a', 'L11b']),
 (S('L11c'), pre('checkall', 'deck2', [[.4, 'ticks'], [1.4, 'all five']], dict(ticks=[.15, .3, .45, .6, .75]), trans='whip', xfade_in=.15,
      sfx=[[.15 + k * .15, 'gdclick', .4] for k in range(5)]), ['L11c']),
 # ---- payoff
 (S('L12a'), pre('micro', 'photo', [[.2, 'pan left'], [1.3, 'pan middle'], [2.3, 'pan right']],
      dict(img='ka_micro.jpg', wobble=False, path=[[0, 420, 800, 1380, 0], [2.6, 1180, 800, 1380, 0]], foot=('KARD AVENUE', 'EVERY CARD CHECKED BEFORE IT SHIPS')),
      trans='leak', xfade_in=.25, sfx=[[.2, 'whoosh2', .3]]), ['L12a', 'L12b']),
 (S('L12c1'), pre('ring', 'ring', [[.4, 'showcase ring'], [2.45, 'AUTHENTIC']], dict(stamp_at=round(VO['L12c2'][2] - .62 - S('L12c1'), 2)), trans='zoom', xfade_in=.2,
      sfx=[[.1, 'whoosh2', .35], [round(VO['L12c2'][2] - .62 - S('L12c1'), 2), 'flash', .6], [round(VO['L12c2'][2] - .6 - S('L12c1'), 2), 'impact', .45]]), ['L12c1', 'L12c2']),
 (S('L12d1'), pre('guar', 'photo', [[.2, 'close on KARD AVENUE lettering'], [1.0, 'pull back + tilt down'], [1.7, 'GUARANTEED']],
      dict(img='ka_box.jpg', path=[[0, 1080, 330, 620, 0], [2.3, 900, 900, 1500, 0]], stamps=[['GUARANTEED', round(VO['L12d2'][1] - S('L12d1'), 2), 540, 1180, -8, 100]],
           impact=[round(VO['L12d2'][1] - S('L12d1'), 2)], foot=('KARD AVENUE', 'AUTHENTIC. GUARANTEED.')),
      trans='glitch', xfade_in=.15, sfx=[[round(VO['L12d2'][1] - S('L12d1'), 2), 'flash', .6], [round(VO['L12d2'][1] - S('L12d1'), 2) + .02, 'impact', .5]]), ['L12d1', 'L12d2']),
 (S('L13'), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['L13']),
]
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=False, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.06, 'contrast': 1.06}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=75, caption_shadow='strong', voiceover='vo_trial_tight.wav',
            title='Video 25 — Counterfeit Check (Pokémon) — TRIAL')
out = []
for k, (st, sc, keys) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else END; sc['dur'] = round(en - st, 3)
    lines = [ln(x) for x in keys]
    sc['vo'] = ' '.join(l[0] for l in lines); sc['caption'] = ' '.join(l[1] for l in lines if l[1])
    g = [[l[1], round(max(0, l[2] - st), 2), round(min(sc['dur'], l[3] - st + .15), 2)] for l in lines if l[1]]
    sc['vo_window'] = [round(max(0, lines[0][2] - st), 2), round(min(sc['dur'], lines[-1][3] - st), 2)]
    if len(g) > 1: sc['caption_groups'] = g
    sc['beat'] = f'Shot {k + 1}'
    out.append(sc)
cfg = dict(base); cfg['scenes'] = out
cfg['post_caption'] = ("1,7 juta kartu Pokémon palsu ketahuan di satu kontainer 😳\n\nIni 5 cara cek kartu palsu: bagian belakang, ejaan, detail kecil, pola foil, "
    "dan lapisan tengah. Save biar nggak ketipu!\n\nDi Kard Avenue, setiap kartu authentic & guaranteed. Download Kard Avenue di Google Play & App Store\n\n"
    "Sumber: Douane Nederland (Nov 2026) · Foto: TCGplayer, SAYS, Cardmarket\n\n#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia")
json.dump(cfg, open('reel_trial.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:70])
print('total', END)
