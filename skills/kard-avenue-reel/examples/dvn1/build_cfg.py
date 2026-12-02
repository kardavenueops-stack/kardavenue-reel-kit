import json
from tl import mp, TOTAL
T = {l[0]: (l[1], l[2]) for l in json.load(open('timeline_v1.json'))}
base = json.load(open('/home/claude/kardavenueops-stack/kardavenue-reel-kit/skills/kard-avenue-reel/examples/op16/reel.json'))
keep = {k: v for k, v in base.items() if k not in ('scenes', 'title', 'post_caption', 'voiceover')}
keep.update(xfade=.22, max_len=90, stock_confirmed=True)
VO = {
 'hook': "Tiga ilustrator, tiga generasi kartu Pokémon. Salah satunya… bahkan menggambar dirinya sendiri di kartu Pikachu!",
 'a1': "Pertama, Mitsuhiro Arita. Dia sudah terlibat sejak game kartu Pokémon masih direncanakan, tahun sembilan belas sembilan puluh enam.",
 'a2': "Kartu-kartu pertamanya ada di set pertama, termasuk Charizard yang legendaris.",
 'a3': "Tiga puluh tahun kemudian, dia masih menggambar. Ini Koraidon-nya di set 30th Celebration.",
 'o1': "Lalu Kouichi Ooyama. Dia ikut merancang game kartu Pokémon itu sendiri, dan jadi art director game EarthBound.",
 'o2': "Di kartu Ooyama's Pikachu, kolom Pokédex-nya diganti… gambar dirinya sendiri!",
 'o3': "Sekarang? Pikachu-nya lagi santai di pantai, dengan serangan Tropical Vibes.",
 'e1': "Terakhir, AKIRA EGAWA. Debutnya tahun dua ribu sembilan belas, dengan Riolu.",
 'e2': "Tiga tahun kemudian, dia sudah jadi juri kontes ilustrasi Pokémon.",
 'e3': "Dan sekarang, Mega Darkrai ex-nya jadi salah satu kartu yang paling diomongin.",
 'cta': "Dari perancang game sampai juri kontes, siapa favoritmu? Cek kartu-kartu mereka di Kard Avenue.",
 'end': "Follow Kard Avenue, dan download aplikasinya sekarang.",
}
# caption chunks: [text, t0, t1] in absolute seconds
C = {
 'hookA': ["Three illustrators, three generations of Pokémon cards.", T['hook'][0], 2.74],
 'hookB': ["One of them… even drew himself on a Pikachu card!", 2.93, T['hook'][1]],
 'a1A': ["First, Mitsuhiro Arita.", T['a1'][0], 8.22],
 'a1B': ["He's been involved since the Pokémon card game was still being planned, in 1996.", 8.77, T['a1'][1]],
 'a2': ["His first cards were in the very first set, including the legendary Charizard.", *T['a2']],
 'a3a': ["Thirty years later, he's still drawing.", *T['a3a']],
 'a3b': ["This is his Koraidon from 30th Celebration.", *T['a3b']],
 'o1A': ["Then, Kouichi Ooyama.", T['o1'][0], 27.08],
 'o1B': ["He helped design the Pokémon card game itself,", 27.58, mp(28.41)],
 'o1C': ["and was art director of the game EarthBound.", mp(28.60), T['o1'][1]],
 'o2a': ["On Ooyama's Pikachu, the Pokédex box was replaced…", *T['o2a']],
 'o2b': ["with a drawing of himself!", *T['o2b']],
 'o3a': ["Now?", *T['o3a']],
 'o3b': ["His Pikachu is chilling on the beach, with the attack Tropical Vibes.", *T['o3b']],
 'e1A': ["Finally, AKIRA EGAWA.", T['e1'][0], 45.04],
 'e1B': ["She debuted in 2019, with Riolu.", 45.54, T['e1'][1]],
 'e2': ["Three years later, she was judging the Pokémon Illustration Contest.", *T['e2']],
 'e3': ["And now, her Mega Darkrai ex is one of the most talked-about cards.", *T['e3']],
 'ctaA': ["From game designer to contest judge, who's your favorite?", T['cta'][0], 59.98],
 'ctaB': ["Find their cards at Kard Avenue.", 60.48, T['cta'][1]],
 'end': ["Follow Kard Avenue and download the app now.", *T['end']],
}
def pre(name, fn, keys, world, **k):
    d = dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world); d.update(k); return d
O1B = mp(28.5)
SC = [
 (0.0, pre('trio', 'trio', [[.4, 'Arita panel'], [1.3, 'three panels']], {}, sfx=[[.33, 'impact', .35], [.61, 'impact', .35], [.89, 'impact', .35]]), ['hookA'], 'hook'),
 (2.83, pre('tease', 'tease', [[.6, 'box redacted'], [2.7, '? pulse']], {'q_at': 2.6}, trans='glitch', xfade_in=.15, badges=[{'text': 'WHO IS THIS?', 'at': 2.5, 'hl': True}], sfx=[[.5, 'tap', .4], [2.6, 'impact', .35]]), ['hookB'], None),
 (T['a1'][0] - .18, pre('arita_ch', 'chapter', [[.6, 'chapter 01']], {'num': '01', 'name': ['MITSUHIRO', 'ARITA'], 'sub': 'POKÉMON TCG · SINCE 1996', 'cut': 'cut_arita.png', 'ph': 1400, 'side': 1, 'worldn': 'paper', 'top': 430,
    'foot': ['CHAPTER 01 · MITSUHIRO ARITA', 'POKÉMON TCG ILLUSTRATOR · SINCE 1996']}, trans='whip', xfade_in=.2, sfx=[[.05, 'impact', .4]]), ['a1A'], 'a1'),
 (8.5, pre('arita_96', 'year', [[.5, 'year slam'], [3.0, 'card rises (b/w)']], {'year': '1996', 'img': 'A1_Charizard_EN_BaseSet-004.png', 'at': .25, 'tg': 'THE POKÉMON TCG · 1996',
    'foot': ['THE BEGINNING', 'POKÉMON TCG LAUNCHED IN JAPAN · OCTOBER 1996']}, trans='zoom', xfade_in=.18, sfx=[[.25, 'impact', .4]]), ['a1B'], None),
 (T['a2'][0] - .18, pre('arita_char', 'intro', [[.5, 'b/w Charizard'], [3.4, 'colour on "Charizard"']], {'img': 'A1_Charizard_EN_BaseSet-004.png', 'key': 'x', 'who': None, 'yr': 'BASE SET · 4/102',
    'worldn': 'arena', 'move': 'rise', 'h': [980, 1040], 'chip_at': 99, 'bwc': True, 'bwc_to': round(16.97 - (T['a2'][0] - .18) - .1, 2),
    'foot': ['CHARIZARD · 4/102 · BASE SET', 'ILLUS. MITSUHIRO ARITA']}, trans='glitch', xfade_in=.15, sfx=[[round(16.97 - (T['a2'][0] - .18), 2), 'reveal', .35]]), ['a2'], 'a2'),
 (18.5, pre('arita_tm', 'tm', [[.9, 'time machine rolls'], [2.4, 'cards rush past'], [3.6, 'lands 2026']],
   {'y0': 1996, 'y1': 2026, 'roll': [.15, 3.2], 'cards': [['A2_Pikachu_EN_Celebrations-005.png', 1.0, 2021], ['A3_Squirtle_EN_151-170.png', 1.8, 2023], ['A4_Blastoiseex_EN_151-200.png', 2.5, 2023]],
    'foot': ['30 YEARS OF ARITA', 'CELEBRATIONS · 151 · 30TH CELEBRATION']}, trans='zoom', xfade_in=.2, sfx=[[.1, 'metal_whoosh', .35], [3.2, 'impact', .4]]), ['a3a'], 'a3'),
 (T['a3b'][0] - .18, pre('arita_split', 'split', [[.5, 'THEN'], [2.4, 'NOW']], {'top': 'A1_Charizard_EN_BaseSet-004.png', 'bot': 'A5_Koraidon_EN_30thCelebration-086.png',
    'ttag': 'THEN · 1996', 'btag': 'NOW · 2026', 'bot_at': round(23.52 - (T['a3b'][0] - .18) - .2, 2), 'foot': ['KORAIDON · 086/128 · 30TH CELEBRATION', 'ILLUS. MITSUHIRO ARITA · 2026']},
   trans='whip', xfade_in=.18, sfx=[[round(23.52 - (T['a3b'][0] - .18), 2), 'impact', .4]]), ['a3b'], None),
 (T['o1'][0] - .18, pre('ooyama_ch', 'chapter', [[.6, 'chapter 02']], {'num': '02', 'name': ['KOUICHI', 'OOYAMA'], 'sub': 'CO-DESIGNER · POKÉMON TCG', 'cut': 'cut_ooyama.png', 'ph': 1250, 'side': -1, 'worldn': 'blue', 'top': 380,
    'foot': ['CHAPTER 02 · KOUICHI OOYAMA', 'GAME DESIGNER · ILLUSTRATOR']}, trans='ink', xfade_in=.25, sfx=[[.05, 'impact', .4]]), ['o1A'], 'o1'),
 (27.33, pre('ooyama_design', 'design', [[.6, 'cards laid out'], [1.8, 'measure lines']], {'foot': ['MR. MIME · MAGIKARP & WAILORD-GX', 'ILLUS. KOUICHI OOYAMA (JP)']}, trans='zoom', xfade_in=.15, sfx=[[.1, 'tap', .35], [.35, 'tap', .3]]), ['o1B'], None),
 (O1B, pre('ooyama_px', 'pixel', [[.5, 'pixel mosaic'], [2.2, 'photo + tag']], {'tg': 'ART DIRECTOR · EARTHBOUND', 'tg_at': round(31.43 - O1B - .3, 2), 'foot': ['KOUICHI OOYAMA', 'ART DIRECTOR · EARTHBOUND (1994)']},
   trans='glitch', xfade_in=.15, sfx=[[.1, 'bit8', .3]]), ['o1C'], None),
 (T['o2a'][0] - .18, pre('ooyama_dex', 'dex', [[.6, 'scanning'], [2.2, 'locked on box'], [3.3, 'glitch'], [4.0, 'portrait lifts'], [5.0, 'real photo']],
   {'lock': round(34.45 - (T['o2a'][0] - .18) - .1, 2), 'push': [1.3, 2.7], 'glitch': [round(35.43 - (T['o2a'][0] - .18), 2), round(36.2 - (T['o2a'][0] - .18), 2)],
    'snap': round(36.23 - (T['o2a'][0] - .18), 2), 'photo_at': round(36.23 - (T['o2a'][0] - .18) + .55, 2)},
   trans='glitch', xfade_in=.15, sfx=[[.1, 'tap', .3], [round(34.45 - (T['o2a'][0] - .18), 2), 'tap', .35], [round(35.43 - (T['o2a'][0] - .18), 2), 'bit8', .35], [round(36.23 - (T['o2a'][0] - .18), 2), 'impact', .45]]), ['o2a', 'o2b'], 'o2'),
 (T['o3a'][0] - .18, pre('ooyama_q', 'split', [[.6, 'THEN + ?']], {'top': 'o1_card.png', 'bot': None, 'ttag': 'THEN', 'btag': 'NOW?', 'bot_at': .15, 'worldn': 'noir', 'foot': ["OOYAMA'S PIKACHU → ?", 'KOUICHI OOYAMA']},
   trans='whip', xfade_in=.18, sfx=[[.15, 'tap', .4]]), ['o3a'], 'o3'),
 (T['o3b'][0] - .18, pre('ooyama_now', 'hit', [[.4, 'beach Pikachu'], [2.6, 'sweep']], {'img': 'O5_Pikachu_EN_30thCelebration-043.png', 'worldn': 'sun', 'h': [1000, 1080], 'yaw': [.24, -.06], 'impact': [.2], 'glow': [.2, .2, .2],
    'foot': ['PIKACHU · 043/128 · 30TH CELEBRATION', 'ILLUS. KOUICHI OOYAMA · 2026']}, trans='zoom', xfade_in=.18, badges=[{'text': 'NOW · 2026', 'at': .2, 'hl': True}], sfx=[[.2, 'impact', .4]]), ['o3b'], None),
 (T['e1'][0] - .18, pre('egawa_ch', 'chapter', [[.7, 'chapter 03']], {'num': '03', 'name': ['AKIRA', 'EGAWA'], 'sub': 'POKÉMON TCG · SINCE 2019', 'cut': 'cut_egawa.png', 'ph': 1500, 'side': 1, 'worldn': 'stars', 'top': 400,
    'foot': ['CHAPTER 03 · AKIRA EGAWA', 'POKÉMON TCG ILLUSTRATOR · SINCE 2019']}, trans='ink', xfade_in=.25, sfx=[[.05, 'impact', .4]]), ['e1A'], 'e1'),
 (45.29, pre('egawa_riolu', 'hit', [[.4, 'Riolu'], [2.0, 'sweep']], {'img': 'E1_Riolu_EN_UnifiedMinds-116.png', 'worldn': 'bokeh', 'h': [1000, 1080], 'yaw': [-.24, .05], 'impact': [.15], 'glow': [.2, .2, .2],
    'foot': ['RIOLU · 116/236 · UNIFIED MINDS', 'ILLUS. AKIRA EGAWA · 2019']}, trans='zoom', xfade_in=.15, badges=[{'text': 'DEBUT · 2019', 'at': .2, 'hl': True}], sfx=[[.15, 'impact', .4]]), ['e1B'], None),
 (T['e2'][0] - .18, pre('egawa_tm', 'tm', [[.8, 'counter rolls'], [1.2, 'Mewtwo rushes past'], [3.2, 'judge stamp']],
   {'y0': 2019, 'y1': 2022, 'roll': [.1, 1.9], 'cards': [['E2_MewtwoVUNION_JP_SP5-005-008_assembled.png', 1.1, 2021]], 'stamp_txt': 'JUDGE · ILLUSTRATION CONTEST 2022', 'stamp_at': 2.2,
    'foot': ['AKIRA EGAWA', 'JUDGE · POKÉMON CARD GAME ILLUSTRATION CONTEST 2022']}, trans='zoom', xfade_in=.2, sfx=[[.1, 'metal_whoosh', .35], [1.9, 'impact', .35], [2.2, 'impact', .45]]), ['e2'], 'e2'),
 (T['e3'][0] - .18, pre('egawa_eye', 'eye', [[.6, 'eye opening'], [1.4, 'eye open'], [3.4, 'full card']], {'open_at': [.2, 1.1], 'full_at': [round(53.45 - (T['e3'][0] - .18), 2), round(53.45 - (T['e3'][0] - .18) + .8, 2)],
    'foot': ['MEGA DARKRAI ex · M5 114/081 SAR (JP)', 'ILLUS. AKIRA EGAWA · 2026']}, trans='ink', xfade_in=.3, badges=[{'text': 'NOW · 2026', 'at': 1.8, 'hl': True}], sfx=[[.2, 'reveal', .35], [round(53.45 - (T['e3'][0] - .18), 2), 'impact', .4]]), ['e3'], 'e3'),
 (T['cta'][0] - .18, pre('cta', 'deal', [[.3, 'cards dealt in'], [2.6, 'grid']], {'cards': ['A1_Charizard_EN_BaseSet-004.png', 'A4_Blastoiseex_EN_151-200.png', 'A3_Squirtle_EN_151-170.png', 'o1_card.png', 'O2_MagikarpWailordGX_JP_SM9-099.png', 'E5_MegaDarkraiex_JP_M5-114.png'],
    'order': [0, 1, 2, 4, 3, 5], 'at0': .1, 'gap': .22, 'foot': ['AT KARD AVENUE', 'ARITA · OOYAMA · EGAWA']}, trans='whip', xfade_in=.2, badges=[{'text': 'AT KARD AVENUE', 'at': 2.9, 'hl': True}],
   sfx=[[.1, 'metal_whoosh', .35], [.32, 'impact', .3], [.76, 'impact', .3]]), ['ctaA', 'ctaB'], 'cta'),
 (T['end'][0] - .18, dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['end'], 'end'),
]
out = []
for k, (st, s, caps, vk) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else TOTAL; s['dur'] = round(en - st, 3)
    s['vo'] = VO[vk] if vk else ''
    s['caption'] = ' '.join(C[c][0] for c in caps)
    g = [[C[c][0], round(max(0, C[c][1] - st), 2), round(min(s['dur'], C[c][2] - st), 2)] for c in caps]
    s['caption_groups'] = g; s['vo_window'] = [g[0][1], g[-1][2]]; s['beat'] = f'Shot {k + 1}'
    out.append(s)
cfg = dict(keep); cfg.update(title='Debut vs Now Vol. 1 — Arita · Ooyama · Egawa', voiceover='vo_v1.wav', voiceover_offset=0, scenes=out, assets_dir='assets', sfx_dir='sfx')
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, s in enumerate(out): print(k + 1, round(SC[k][0], 2), s['dur'], s.get('world_fn', s['type']))
print('total', TOTAL)
