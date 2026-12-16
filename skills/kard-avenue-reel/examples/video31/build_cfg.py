"""build_cfg.py - Video 31 "Kepingan Salju": shots timed to the tightened VO (timeline2.json, phrase map from silencedetect
-32dB d=.12 + pocketsphinx landmarks: Pikachu 25.85/49.49, November 52.76, Agustus 60.69, follow 69.19 raw)."""
import json
T = json.load(open('timeline2.json')); L = {k: (a, b, txt) for a, b, txt, k in T['lines']}; END = T['total']
s = lambda k: L[k][0]; e = lambda k: L[k][1]

CAP = {'L1a': "Every morning in December,", 'L1b': "you open one tiny door…", 'L1c': "and behind it, there's a Pokémon card.",
       'L2a': "That really existed.", 'L2b': "But this Christmas, for the first time since 2022…", 'L2c': "there's no door.",
       'L3a': "It all began in October 2008.", 'L3b': "Pokémon released a Christmas calendar:", 'L3c': "24 doors, one card a day.",
       'L4a': "Every card got a gold snowflake stamp.", 'L4b': "Except the last door, on Christmas Eve…", 'L4c': "Pikachu, with a silver stamp.",
       'L5': "Sold in only a few countries, then it disappeared.",
       'L6a1': "Years later, collectors still find them", 'L6a2': "in childhood binders,", 'L6b': "and ask: what's this snowflake?",
       'L7a1': "In 2022, the calendar came back,", 'L7a2': "inspired by the 2008 version.",
       'L7b': "Delibird, the gift-delivery Pokémon, even got its own coin.",
       'L8a': "Every year, 25 days of surprises.", 'L8b': "And Pikachu is always inside.",
       'L9': "But as of late November this year, Pokémon hadn't announced a new calendar.",
       'L10a': "Last year's box, still sealed?", 'L10b': "In the US, its price has more than doubled since August.",
       'L11a': "Got a snowflake card?", 'L11b': "Show it in the comments, we want to see it!",
       'L12': "And Delibird cards, the gift-bringer, are at Kard Avenue!",
       'L13': "Follow Kard Avenue and download the app. Merry Christmas!"}
VO = {k: (L[k][2], L[k][0], L[k][1]) for k in L}
# split two long phrases at their measured inner pause (raw 40.48-40.87 and 57.66-57.95)
def split(k, raw0, p0, p1, cut_word):
    a, b, txt = L[k]; o = a - raw0; w = txt.split(); return (' '.join(w[:cut_word]), a, round(p0 + o, 3)), (' '.join(w[cut_word:]), round(p1 + o, 3), b)
VO['L7a1'], VO['L7a2'] = split('L7a', 38.41, 40.48, 40.87, 8); VO.pop('L7a')
VO['L10a'], VO['L10b'] = split('L10', 56.14, 57.66, 57.95, 6); VO.pop('L10')
VO['L6a1'], VO['L6a2'] = split('L6a', 31.34, 33.58, 33.62, 5); VO.pop('L6a')
ln = lambda k: (VO[k][0], CAP[k], VO[k][1], VO[k][2])
S = lambda k: round(VO[k][1] - .16, 3)
def rel(k, base, off=0.): return round(VO[k][1] - S(base) + off, 2)

def pre(name, fn, keys, world, **k): return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world, **k)

C08 = ['c02.png', 'c03.png', 'c04.png', 'c05.png', 'c06.png', 'c09.png', 'c10.png', 'c11.png', 'c07.png', 'c01.png']
STAMPED = ['c01.png', 'c02.png', 'c03.png', 'c04.png', 'c05.png', 'c06.png', 'c07.png', 'c08.png', 'c09.png', 'c10.png', 'c11.png',
           'c15.png', 'c16.png', 'c17.png', 'c18.png', 'c19.png']
F08 = ('POKÉMON TCG COUNTDOWN CALENDAR', 'OCTOBER 2008 · 24 SNOWFLAKE-STAMPED PROMOS')
FHC = ('POKÉMON TCG HOLIDAY CALENDAR', '2022 · 2023 · 2024 · 2025')

SC = [
 (0.0, pre('morning', 'toon', [[.4, 'snowy town at dawn'], [1.2, 'push into the lit window'], [2.0, 'kid at the calendar'], [3.2, 'door 1 opens: gold light + card']],
      dict(mode='morning', open_at=round(s('L1b') + .5, 2), open_dur=.7, cut=1.35, card='c01.png', foot=('EVERY MORNING IN DECEMBER', 'ONE DOOR · ONE CARD')),
      sfx=[[.1, 'whoosh2', .3], [round(s('L1b') + .5, 2), 'pop', .35], [round(s('L1b') + .7, 2), 'ding', .25]]),
  ['L1a', 'L1b']),
 (S('L1c'), pre('cardout', 'cardout', [[.2, 'zoom into door 1'], [.7, 'card lifts out of the cartoon'], [1.5, 'Bidoof in the snow, glint']],
      dict(img='c01.png', src=dict(t=S('L1c'), open_at=round(s('L1b') + .5, 2)), foot=('BIDOOF · MYSTERIOUS TREASURES 73/123', 'GOLD SNOWFLAKE STAMP · 2008')),
      xfade_in=.12, sfx=[[.05, 'whoosh2', .45], [1.25, 'ding', .25]]), ['L1c']),
 (S('L2a'), pre('box08', 'evid', [[.3, '2008 calendar box photo'], [1.2, 'light sweep']],
      dict(img='a12.png', h=640, foot=F08), trans='glitch', xfade_in=.18, sfx=[[0, 'glitch', .3], [.2, 'uiclick', .3]]), ['L2a']),
 (S('L2b'), pre('years', 'years', [[.3, '2022 box'], [1.6, '2023-2024 ticks'], [2.6, '2025 tick'], [3.6, '2026: empty dashed box']],
      dict(ticks=[.25, 1.0, 1.55, 2.05], empty_at=2.75, foot=FHC), trans='whip', xfade_in=.2,
      sfx=[[x_, 'gdclick', .4] for x_ in (.25, 1.0, 1.55, 2.05)] + [[2.75, 'switch', .35]]), ['L2b']),
 (S('L2c'), pre('gone', 'toon', [[.2, 'reaches for the calendar'], [.6, 'empty dashed outline'], [1.0, 'deadpan dots']],
      dict(mode='gone', foot=('CHRISTMAS 2026', 'NO HOLIDAY CALENDAR ANNOUNCED · AS OF 30 NOV')),
      trans='glitch', xfade_in=.15, sfx=[[.2, 'gdclick', .3], [.6, 'gdclick', .25]]), ['L2c']),
 (S('L3a'), pre('y2008', 'chapS', [[.15, '2008 slams'], [.9, 'OCTOBER']],
      dict(n='2008', title='OCTOBER', img='c02.png', imgh=980, sub='WHERE IT ALL BEGAN', seed=31, foot=F08),
      trans='zoom', xfade_in=.2, sfx=[[.03, 'impact', .45], [.2, 'whoosh2', .3]]), ['L3a']),
 (S('L3b'), pre('tour', 'advent', [[.4, 'orbit: the closed calendar'], [1.9, 'frontal'], [3.0, 'doors opening, DEC counter'], [4.6, 'doors 1-23 open, 24 still shut']],
      dict(mode='tour', seq=(rel('L3c', 'L3b', .05), rel('L3c', 'L3b', 2.4)), cards=C08, counter=['DEC', '', 280], foot=F08),
      trans='ink', xfade_in=.3, sfx=[[.1, 'whoosh2', .3]] + [[rel('L3c', 'L3b', .05) + k * .5, 'pop', .25] for k in range(5)]), ['L3b', 'L3c']),
 (S('L4a'), pre('gold', 'stampmac', [[.1, 'super close-up: gold snowflake'], [1.0, 'pulling back'], [1.8, 'Glaceon with the stamp']],
      dict(img='c07.png', stamp=(.86, .45), keys=[[0, .86, .45, 5.2, 0], [1.9, .70, .40, 1.5, 0]], glints=[[.15, .6]],
           labs=[['GOLD SNOWFLAKE · 23 CARDS', .25]], foot=('GLACEON · MAJESTIC DAWN 20/100', 'COUNTDOWN CALENDAR · GOLD STAMP'), chipq=None),
      trans='zoom', xfade_in=.2, sfx=[[.15, 'ding', .25], [.6, 'whoosh2', .3]]), ['L4a']),
 (S('L4b'), pre('door24', 'advent', [[.3, 'night: door 24'], [1.3, 'the last door opens'], [2.1, 'light pours out']],
      dict(mode='door24', open_at=.95, open_dur=1.2, card='c08.png', cards=C08, lab=['DOOR 24 · CHRISTMAS EVE', .3],
           foot=('THE LAST DOOR', '24 DECEMBER · CHRISTMAS EVE')),
      trans='whip', xfade_in=.2, sfx=[[.95, 'reveal', .35]]), ['L4b']),
 (S('L4c'), pre('silver', 'stampmac', [[.25, 'Pikachu lands'], [1.0, 'push to the stamp'], [1.8, 'silver snowflake']],
      dict(img='c08.png', stamp=(.85, .45), drop=.02, keys=[[0, .5, .5, .98, 0], [.75, .5, .5, 1.0, 0], [1.6, .84, .45, 4.4, 0]], glints=[[1.45, 1.95]],
           labs=[['SILVER SNOWFLAKE · ONLY 1 OF 24', rel('L4c', 'L4c', .9)]], foot=('PIKACHU · DP PROMO 16', 'THE ONLY SILVER SNOWFLAKE STAMP')),
      trans='leak', xfade_in=.25, sfx=[[.24, 'impact', .4], [1.0, 'whoosh2', .3], [1.5, 'ding', .3]]), ['L4c']),
 (S('L5'), pre('map2', 'worldmap2', [[.3, 'Canada pin drops'], [.7, 'gold arc flies the Atlantic'], [1.4, 'Europe: four pins'], [2.4, 'gold blows away as snow']],
      dict(times=[.2, .95, 1.1, 1.22, 1.34], vanish_at=rel('L5', 'L5', 1.85), foot=('SOLD IN A FEW COUNTRIES', 'CANADA · GERMANY · NORWAY · BELGIUM · NETHERLANDS')),
      trans='focus', xfade_in=.25, sfx=[[x_, 'pop', .3] for x_ in (.2, .95, 1.1, 1.22, 1.34)] + [[.3, 'whoosh2', .35]] + [[rel('L5', 'L5', 1.85), 'whoosh2', .4]]), ['L5']),
 (S('L6a1'), pre('binder', 'binderS', [[.4, 'old binder, frog-eye'], [1.2, 'page turns'], [2.1, 'snowflake cards light up']],
      dict(pages=[['c03.png', 'c05.png', 'c04.png', 'c06.png', 'c02.png', 'c01b.png', 'c07.png', 'c01.png', 'c11.png'],
                  ['c05.png', 'c09.png', 'c02.png', 'c10.png', 'c06.png', 'c04.png', 'c03.png', 'c11.png', 'c01b.png']],
           fakes=[1, 3, 7], flips=[[.15, 1.05], [9, 9.5]], fake_at=1.35, gap=.12, backs=['c01b.png'] * 9,
           foot=('FOUND IN CHILDHOOD BINDERS', 'MUNCHLAX · BRONZOR · ABOMASNOW · 2008')),
      trans='page', xfade_in=.25, sfx=[[.15, 'swoosh', .35], [1.35, 'ding', .3]]), ['L6a1']),
 (S('L6a2'), pre('forum', 'evid', [[.2, 'forum post'], [.7, 'marker: my old childhood binder']],
      dict(img='forum_c.png', h=300, cam=[[0, 800, 320, 2.2], [.35, 560, 335, 3.6], [1.3, 545, 335, 4.2]],
           marks=[[[262, 312, 812, 358], .3, .95]], noir=[.25, .55], foot=('ELITE FOURUM · SEP 2023', 'A COLLECTOR\'S POST · NAME HIDDEN')),
      trans='glitch', xfade_in=.15, sfx=[[0, 'glitch', .3], [.3, 'swoosh', .25]]), ['L6a2']),
 (S('L6b'), pre('google', 'toon', [[.5, 'grown-up kid at the laptop'], [1.2, 'typing the question'], [2.2, 'card glint + ?']],
      dict(mode='google', type_=(.2, 1.4), q_at=1.5, card='c01.png', foot=('COLLECTOR FORUMS', '"WHAT IS THIS SNOWFLAKE?"')),
      trans='zoom', xfade_in=.2, sfx=[[.2 + .1 * k, 'uiclick', .12] for k in range(12)] + [[1.5, 'pop', .35]]), ['L6b']),
 (S('L7a1'), pre('y2022', 'chapS', [[.15, '2022 slams'], [.8, 'IT CAME BACK']],
      dict(n='2022', title='IT CAME BACK', img='c16.png', imgh=980, yaw=(-.8, .2), sub='HOLIDAY CALENDAR', seed=33, foot=FHC),
      trans='zoom', xfade_in=.2, sfx=[[.03, 'impact', .45]]), ['L7a1']),
 (S('L7a2'), pre('vs', 'vstamp', [[.3, '2008 stamp top'], [1.0, '2022 stamp bottom'], [1.6, 'INSPIRED BY']],
      dict(foot=('SNOWFLAKE STAMP · 2008 VS 2022', 'BIDOOF MT 73/123 · PIKACHU SWSH153')), trans='whip', xfade_in=.18,
      sfx=[[.35, 'ding', .2], [.85, 'ding', .2]]), ['L7a2']),
 (S('L7b'), pre('giftpop', 'giftpop', [[.25, 'gift drops + bounces'], [.6, 'lid blasts off, Delibird springs out'], [2.0, 'Delibird bobbing'], [2.9, 'coin flips out and lands']],
      dict(pop_at=.22, coin_at=2.35, lab=['THE GIFT-DELIVERY POKÉMON', .5],
           foot=('DELIBIRD · HOLIDAY CALENDAR 2022', 'CHILLING REIGN 32/198 PROMO · ONE OF TWO CALENDAR COINS')),
      trans='whip', xfade_in=.2, sfx=[[.28, 'tap', .5], [.22, 'pop', .5], [.3, 'impact', .35], [2.35, 'pop', .4], [3.0, 'coin', .5]]), ['L7b']),
 (S('L8a'), pre('gifts', 'gifts', [[.3, 'gift corridor'], [1.1, 'lids pop, counter climbs'], [1.9, 'DAY 25']],
      dict(cnt=(.1, 1.75), foot=FHC), trans='whip', xfade_in=.2,
      sfx=[[.1 + k * .13, 'switch', .25] for k in range(12)] + [[1.65, 'ding', .25]]), ['L8a']),
 (S('L8b'), pre('globe', 'globe', [[.25, 'snow globe 2022'], [.8, 'shake: 2023'], [1.35, 'shake: 2024'], [2.0, 'shake: 2025']],
      dict(foot=('PIKACHU IN EVERY HOLIDAY CALENDAR', 'SWSH153 · 049/195 · 063/193 · 025/165')), trans='zoom', xfade_in=.2,
      sfx=[[x_, 'switch', .35] for x_ in (.1, .65, 1.2, 1.75)]), ['L8b']),
 (S('L9'), pre('nov2', 'novcal2', [[.4, 'close on the first rows'], [1.4, 'days crossed off'], [2.6, 'pull back: NO NEW CALENDAR']],
      dict(cross=(.25, 1.7), stamp_at=rel('L9', 'L9', 1.85), lab=['AS OF 30 NOV 2026', .3], foot=('NO 2026 HOLIDAY CALENDAR ANNOUNCED', 'SOURCE: POKEMON.COM · CHECKED 30 NOV 2026')),
      trans='glitch', xfade_in=.15, sfx=[[.25 + k * .2, 'gdclick', .2] for k in range(8)] + [[rel('L9', 'L9', 1.85), 'flash', .55]]), ['L9']),
 (S('L10a'), pre('box25', 'evid', [[.3, 'sealed 2025 calendar'], [1.2, 'light sweep']],
      dict(img='a20b.jpg', h=440, labels=[['HOLIDAY CALENDAR 2025 · SEALED', .3, 330, 32]], foot=('POKÉMON TCG HOLIDAY CALENDAR 2025', 'RELEASED 22 AUG 2025')),
      trans='whip', xfade_in=.2, sfx=[[.2, 'uiclick', .3]]), ['L10a']),
 (S('L10b'), pre('chart3d', 'chart3d', [[.4, 'camera low on the line'], [1.4, 'tracking the climb'], [2.9, 'pull back: +105%']],
      dict(draw=(.2, 2.3), foot=('SEALED 2025 CALENDAR · US PRICE', 'SOURCE: TCGPLAYER VIA BILL\'S ARCHIVE · 8 NOV 2026')),
      trans='focus', xfade_in=.25, sfx=[[.2, 'whoosh2', .3], [2.35, 'flash', .5]]), ['L10b']),
 (S('L11a'), pre('wall', 'wall', [[.6, 'wall fills'], [1.5, 'all stamped cards'], [2.6, 'comment bubble']],
      dict(cards=STAMPED, at=.1, gap=.06, bubble_at=rel('L11b', 'L11a', .1), lab=['GOT ONE? SHOW US', rel('L11b', 'L11a', .1)],
           foot=('SNOWFLAKE-STAMPED PROMOS', '2008 COUNTDOWN CALENDAR · 2022-2025 HOLIDAY CALENDARS')),
      trans='ink', xfade_in=.3, sfx=[[.1 + .06 * k, 'tap', .2] for k in range(16)] + [[rel('L11b', 'L11a', .1), 'pop', .4]]), ['L11a', 'L11b']),
 (S('L12'), pre('deli', 'payoffD', [[.3, 'Delibird (ID) rises'], [1.0, 'JP AR + Falkner\'s join'], [2.6, 'AT KARD AVENUE']],
      dict(at=.1, side_at=.55, lab=['DELIBIRD · AT KARD AVENUE', rel('L12', 'L12', 2.0)],
           chips=[['EVOLUSI MEGA (ID)', .5, 540, 1400]],
           foot=('DELIBIRD CARDS AT KARD AVENUE', '148/126 (ID) · M1S 074/063 (JP) · FALKNER\'S DELIBIRD VS 006/141 (JP)')),
      trans='leak', xfade_in=.25, sfx=[[.1, 'whoosh2', .35], [.46, 'impact', .35], [.55, 'swoosh', .3], [rel('L12', 'L12', 2.0), 'ding', .3]]), ['L12']),
 (S('L13'), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['L13']),
]
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=True, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.06, 'contrast': 1.06}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=75, caption_shadow='strong', voiceover='vo_tight2.wav',
            title='Video 31 — Kepingan Salju (Christmas snowflake stamp)')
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
cfg['post_caption'] = ("Bayangin tiap pagi di bulan Desember buka satu pintu… dan ada kartu Pokémon di baliknya 🎄❄️\n\n"
    "Kamu punya kartu kepingan salju? Pamerin di komen 👇\n\nKartu Delibird ready di @kardavenue · Download Kard Avenue di Google Play & App Store\n\n"
    "Sumber: Bulbapedia, PokéBeach, pokemon.com, TCGplayer (via Bill's Archive, 8 Nov 2026)\n\n#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:70])
print('total', END)
