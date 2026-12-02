import json
T = json.load(open('timeline2.json')); LN = {l[2]: (l[0], l[1]) for l in T['lines']}; END = T['total']
base = json.load(open('/home/claude/kardavenueops-stack/kardavenue-reel-kit/skills/kard-avenue-reel/examples/op16/reel.json'))
keep = {k: v for k, v in base.items() if k not in ('scenes', 'title', 'post_caption', 'voiceover')}
keep.update(xfade=.22, max_len=90, stock_confirmed=True)

# VO lines (Bahasa) and EN captions, split at inner pauses where a line spans two shots
V = {
 'hook': ("Kartu pertama… versus karya baru mereka! Ini glow up-nya ilustrator kartu Pokémon!!", "Their first card… vs their newest work! Pokémon card artists, glowed up!"),
 'r1': ("Pertama ada REND! Juara kontes ilustrasi Pokémon dua ribu dua puluh dua, lewat Arcanine yang lagi menguap.", "REND won the 2022 Pokémon Illustration Contest with a yawning Arcanine."),
 'r2': ("Sekarang, dia gambar bintang utama Aura Seeker: Mega Lucario Z ex!!", "Now: Aura Seeker's headliner, Mega Lucario Z ex."),
 'h1': ("Tetsuo Hara, komikus Fist of the North Star.", "Tetsuo Hara, the Fist of the North Star manga artist."),
 'h2': ("Debutnya Palafin ex yang menghajar pakai pukulan beruntun ala Kenshiro.", "His debut: Palafin ex, throwing Kenshiro-style rapid punches."),
 'h3': ("Sekarang, giliran Crasher Wake yang membara.", "Now it's Crasher Wake's turn to burn."),
 'g1': ("GOSSAN debut tahun dua ribu dua puluh satu, dan salah satu kartu pertamanya langsung Character Super Rare: Crobat V.", "GOSSAN debuted in 2021, and one of their first cards was a Character Super Rare: Crobat V."),
 'g2': ("Sekarang, Hawlucha si pegulat siap terbang.", "Now, Hawlucha the wrestler takes flight."),
 'n1': ("Nurikabe mulai dari Escavalier, si ksatria berbaju besi.", "Nurikabe started with Escavalier, the armored knight."),
 'n2': ("Sekarang? Blastoise yang lagi santai berjemur di pantai.", "Now? Blastoise, sunbathing on the beach."),
 'n3': ("Dari medan perang, ke liburan.", "From battlefield to vacation."),
 'm1': ("Lalu ada mashu, yang juga mengajar di kampus seni di Kyoto, debut lewat Galvantula.", "mashu, who also teaches at an art university in Kyoto, debuted with Galvantula."),
 'm2': ("Sekarang, Hatterene tersenyum misterius di hutan fantasi.", "Now, Hatterene smiles mysteriously in a fantasy forest."),
 's1': ("Dan terakhir, Susumu Maeya debut lewat Deerling di hutan penuh warna.", "And finally, Susumu Maeya debuted with Deerling in a colorful forest."),
 's2': ("Sekarang, Mega Greninja ex-nya nyambung sama Froakie dan Frogadier, jadi satu lukisan laut.", "Now, Mega Greninja ex links with Froakie and Frogadier into one ocean scene."),
 'c1': ("Kenalan sama artis di balik pull favoritmu. Cek koleksinya di Kard Avenue.", "Meet the artists behind your favorite pulls. Find them at Kard Avenue."),
 'e1': ("Follow Kard Avenue, dan download aplikasinya sekarang.", "Follow Kard Avenue and download the app now."),
}
# inner split points (tightened VO seconds) -> (caption A, caption B)
SPLIT = {
 'hook': (2.43, "Their first card… vs their newest work!", "Pokémon card artists, glowed up!"),
 'c1': (60.80, "Meet the artists behind your favorite pulls.", "Find them at Kard Avenue."),
 'r1': (9.01, "First up, REND! Winner of the 2022 Pokémon Illustration Contest,", "with a yawning Arcanine."),
 'g1': (27.17, "GOSSAN debuted in 2021,", "and one of their first cards was a Character Super Rare: Crobat V."),
 'm1': (44.18, "Then there's mashu, who also teaches at an art university in Kyoto,", "debuted with Galvantula."),
}
def L(k, part=None):
    a, b = LN[k]; vo, cap = V[k]
    if part is None: return (vo, cap, a, b)
    m = SPLIT[k][0]
    return (vo, SPLIT[k][1], a, m - .1) if part == 0 else ('', SPLIT[k][2], m + .05, b)
def pre(name, fn, keys, world, **k):
    d = dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world); d.update(k); return d
S = lambda k: LN[k][0] - .18
M = lambda k: SPLIT[k][0]

SC = [
 (0.0, pre('hook1', 'hook1', [[.5, 'debut cards slam in (b/w)'], [1.15, 'VS hit']], {'vs': 1.05}, badges=[{'text': 'THEIR FIRST CARD', 'at': .15}], sfx=[[1.05, 'impact', .45]]), [L('hook', 0)]),
 (M('hook'), pre('hook2', 'hook2', [[.25, 'ink floods to NOW'], [1.9, 'fan of 8']], {'at': .12, 'fan': 1.0}, trans='glitch', xfade_in=.18, badges=[{'text': 'THEIR LATEST WORK', 'at': .2}], sfx=[[.12, 'metal_whoosh', .35]]), [L('hook', 1)]),
 # 01 REND
 (S('r1'), pre('rend1', 'intro', [[.5, 'gallery card + chip']],
   {'img': 'd1_arcanine.png', 'key': 'a1', 'who': 'REND', 'yr': 'DEBUT · 2022', 'worldn': 'gallery', 'move': 'push', 'h': [960, 1010], 'chip_at': .15,
    'chip_xy': [215, 1225], 'foot': ['ARCANINE · SWSH304 PROMO', 'ILLUSTRATION CONTEST 2022 · GRAND PRIZE']},
   trans='whip', xfade_in=.22, badges=[{'text': '01 / 06 · REND', 'at': .1, 'hl': True}], sfx=[[.15, 'tap', .35]]), [("Pertama ada REND! Juara kontes ilustrasi Pokémon dua ribu dua puluh dua, lewat Arcanine yang lagi menguap.", "First up, REND!", LN['r1'][0], 6.21)]),
 (6.30, dict(type='prerender', frames='../w_stamp', world_fn='parallax', world={'card': 'stamp'}, keys=[[.5, 'super close-up: contest stamp'], [2.4, 'stamp lifts off the card']], trans='zoom', xfade_in=.2,
   sfx=[[.1, 'metal_whoosh', .3], [1.2, 'reveal', .3]]), [('', "Winner of the 2022 Pokémon Illustration Contest,", 6.41, 8.91)]),
 (M('r1'), pre('rend2', 'macro', [[.8, 'close-up: the yawn']], {'img': 'arc_art_up.png', 'worldn': 'noir', 'fx': [.62, .67], 'fy': [.485, .475], 'h': [2000, 2200], 'yaw': [.06, -.04], 'focus': 1.4,
    'foot': ['ARCANINE · ILLUS. REND', 'A YAWN ON A SUNNY DAY']}, trans='glitch', xfade_in=.15), [L('r1', 1)]),
 (S('r2'), dict(type='prerender', frames='../w_lucario', world_fn='parallax', world={'card': 'n1_lucario'}, keys=[[.4, 'parallax: face'], [3.0, 'pull back'], [4.5, 'full card']], trans='glitch', xfade_in=.18, sfx=[[0, 'metal_whoosh', .35]]), [L('r2')]),
 # 02 TETSUO HARA
 (S('h1'), pre('hara1', 'hara', [[.5, 'cut-out rises'], [2.0, 'push']], {'foot': ['TETSUO HARA', 'FIST OF THE NORTH STAR · SINCE 1983']}, trans='ink', xfade_in=.3,
   badges=[{'text': '02 / 06 · TETSUO HARA', 'at': .2, 'hl': True}], sfx=[[.05, 'impact', .35]]), [L('h1')]),
 (S('h2'), pre('hara2', 'hit', [[.3, 'colour slam'], [2.0, 'rapid-punch hits']], {'img': 'd2_palafin.png', 'worldn': 'manga', 'impact': [1.55, 1.8, 2.05, 2.3], 'lines_at': 1.5, 'h': [1000, 1160], 'yaw': [.30, -.08], 'glow': [.2, .2, .2],
    'foot': ['PALAFIN ex · 151/131 SIR', 'PRISMATIC EVOLUTIONS · ILLUS. TETSUO HARA']}, trans='zoom', xfade_in=.15, sfx=[[1.55, 'impact', .35], [2.05, 'impact', .3]]), [L('h2')]),
 (S('h3'), dict(type='prerender', frames='../w_crasher', world_fn='parallax', world={'card': 'n2_crasher'}, keys=[[.4, 'parallax: Crasher Wake'], [2.2, 'full card']], trans='ink', xfade_in=.25, sfx=[[.05, 'fire', .35]]), [L('h3')]),
 # 03 GOSSAN
 (S('g1'), pre('gossan1', 'intro', [[.7, 'noir rain + chip']], {'img': 'd3_crobat.png', 'key': 'a3', 'who': 'GOSSAN', 'yr': 'DEBUT · 2021', 'worldn': 'noir', 'move': 'rise', 'bwc': True, 'bwc_to': 9,
    'chip_xy': [230, 1225], 'foot': ['GOSSAN', 'FIRST CARDS · VMAX CLIMAX · 2021']}, trans='glitch', xfade_in=.15,
   badges=[{'text': '03 / 06 · GOSSAN', 'at': .2, 'hl': True}], sfx=[[.35, 'tap', .35]]), [L('g1', 0)]),
 (M('g1'), pre('gossan2', 'intro', [[.4, 'colour'], [2.4, 'drift']], {'img': 'd3_crobat.png', 'key': 'a3', 'who': None, 'yr': 'CSR · 243/184', 'worldn': 'arena', 'move': 'drift', 'chip_at': 99,
    'foot': ['CROBAT V · CHARACTER SUPER RARE', 'VMAX CLIMAX (JP) · EN: TRAINER GALLERY TG20']}, trans='zoom', xfade_in=.18), [L('g1', 1)]),
 (S('g2'), pre('gossan3', 'hit', [[.35, 'Hawlucha dives in'], [1.4, 'sweep']], {'img': 'n3_hawlucha.png', 'worldn': 'ring', 'drop': True, 'impact': [.28], 'lines_at': .25, 'h': [1040, 1120], 'yaw': [-.22, .05], 'glow': [.2, .2, .2],
    'foot': ['HAWLUCHA · 086/078 AR', 'AURA SEEKER (JP) · ILLUS. GOSSAN']}, trans='whip', xfade_in=.2, badges=[{'text': 'NOW · AURA SEEKER (JP)', 'at': .2, 'hl': True}], sfx=[[.28, 'impact', .45]]), [L('g2')]),
 # 04 NURIKABE
 (S('n1'), pre('nuri1', 'intro', [[.7, 'studio + chip']], {'img': 'd4_escavalier.png', 'key': 'a4', 'who': 'NURIKABE', 'yr': 'DEBUT · 2022', 'worldn': 'studio', 'move': 'swing',
    'chip_xy': [860, 1225], 'chip_tilt': 5, 'foot': ['ESCAVALIER · 101/172', 'BRILLIANT STARS · 2022']}, trans='glitch', xfade_in=.15,
   badges=[{'text': '04 / 06 · NURIKABE', 'at': .2, 'hl': True}], sfx=[[.35, 'tap', .35]]), [L('n1')]),
 (S('n2'), pre('nuri_now', 'hit', [[.4, 'Blastoise on the beach'], [2.0, 'sweep']], {'img': 'n4_blastoise.png', 'worldn': 'sun', 'h': [1000, 1080], 'yaw': [.24, -.06], 'glow': [.2, .2, .2],
    'foot': ['NOW · BLASTOISE · 081/078 AR', 'AURA SEEKER (JP) · ILLUS. NURIKABE']}, trans='page', xfade_in=.3, badges=[{'text': 'NOW · AURA SEEKER (JP)', 'at': .2, 'hl': True}], sfx=[[0, 'swoosh', .3]]), [L('n2')]),
 (S('n3'), pre('nuri2', 'pair', [[.3, 'battlefield'], [1.2, 'vacation']], {'b_at': .55, 'foot': ['ESCAVALIER → BLASTOISE', 'NURIKABE · 2022 → 2026']}, trans='whip', xfade_in=.18, sfx=[[.55, 'tap', .35]]), [L('n3')]),
 # 05 MASHU
 (S('m1'), pre('mashu1', 'intro', [[.8, 'paper + chip']], {'img': 'd5_galvantula.png', 'key': 'a5', 'who': 'mashu', 'yr': 'DEBUT · 2024', 'worldn': 'paper', 'move': 'drift', 'bwc': True, 'bwc_to': 2.9,
    'chip_xy': [230, 1225], 'foot': ['MASHU', 'ART LECTURER · KYOTO UNIVERSITY OF THE ARTS']}, trans='glitch', xfade_in=.15,
   badges=[{'text': '05 / 06 · mashu', 'at': .2, 'hl': True}], sfx=[[.35, 'tap', .35]]), [L('m1', 0)]),
 (M('m1'), pre('mashu2', 'hit', [[.4, 'Galvantula pops']], {'img': 'd5_galvantula.png', 'worldn': 'bokeh', 'impact': [.1], 'h': [1000, 1100], 'yaw': [.26, -.04], 'glow': [.18, .18, .18],
    'foot': ['GALVANTULA · 002/064', 'SHROUDED FABLE · 2024']}, trans='zoom', xfade_in=.15, sfx=[[.1, 'tap', .35]]), [L('m1', 1)]),
 (S('m2'), pre('mashu_now', 'hit', [[.4, 'Hatterene in the forest'], [2.2, 'sweep']], {'img': 'n5_hatterene.png', 'worldn': 'forest', 'h': [1020, 1090], 'yaw': [-.26, .05], 'glow': [.2, .2, .2],
    'foot': ['NOW · HATTERENE · 084/078 AR', 'AURA SEEKER (JP) · ILLUS. MASHU']}, trans='focus', xfade_in=.3, badges=[{'text': 'NOW · AURA SEEKER (JP)', 'at': .2, 'hl': True}], sfx=[[0, 'reveal', .3]]), [L('m2')]),
 # 06 SUSUMU MAEYA
 (S('s1'), pre('maeya1', 'intro', [[.7, 'stars + chip']], {'img': 'd6_deerling.png', 'key': 'a6', 'who': 'SUSUMU MAEYA', 'yr': 'DEBUT · 2024', 'worldn': 'stars', 'move': 'rise',
    'chip_xy': [860, 1225], 'chip_tilt': 5, 'foot': ['DEERLING · 165/162 IR', 'TEMPORAL FORCES · 2024']}, trans='ink', xfade_in=.3,
   badges=[{'text': '06 / 06 · SUSUMU MAEYA', 'at': .2, 'hl': True}], sfx=[[.35, 'tap', .35]]), [L('s1')]),
 (S('s2'), pre('maeya2', 'join', [[.4, 'Greninja slams'], [2.3, 'three cards join'], [4.6, 'panorama pan']], {'hero_at': .25, 'join_at': 1.3, 'pan_at': 3.3, 'mode': 'slide', 'worldn': 'water',
    'names': ['FROAKIE', 'FROGADIER', 'MEGA GRENINJA ex'], 'foot': ['FROAKIE · FROGADIER · MEGA GRENINJA ex', 'CHAOS RISING · ONE CONNECTED SCENE']}, trans='whip', xfade_in=.2,
   badges=[{'text': 'NOW · CHAOS RISING', 'at': .2, 'hl': True}], sfx=[[.25, 'impact', .4], [1.3, 'swoosh', .35], [2.0, 'tap', .3]]), [L('s2')]),
 (S('c1'), pre('cta', 'deal', [[.3, 'cards dealt in'], [2.6, 'sweep across']], {'cards': ['g1.png', 'g2.png', 'g3.png', 'g4.png', 'g5.png', 'g6.png'], 'order': [0, 1, 2, 4, 3, 5],
    'at0': .1, 'gap': .22, 'foot': ['JP PRINTS · PRE-ORDER AT KARD AVENUE', 'ARCANINE · PALAFIN · CROBAT · FROAKIE · GRENINJA · FROGADIER']}, trans='whip', xfade_in=.2,
   badges=[{'text': 'AT KARD AVENUE', 'at': .2, 'hl': True}], sfx=[[.1, 'metal_whoosh', .35], [.32, 'impact', .3], [.76, 'impact', .3]]), [L('c1', 0), L('c1', 1)]),
 (S('e1'), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), [L('e1')]),
]
out = []
ENDT = END
for k, (st, s, lines) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else ENDT; s['dur'] = round(en - st, 3)
    s['vo'] = ' '.join(l[0] for l in lines if l[0]); s['caption'] = ' '.join(l[1] for l in lines)
    g = [[l[1], round(max(0, l[2] - st), 2), round(min(s['dur'], l[3] - st), 2)] for l in lines]
    s['vo_window'] = [g[0][1], g[-1][2]]
    s['caption_groups'] = g
    s['beat'] = f"Shot {k + 1}"
    out.append(s)
cfg = dict(keep); cfg.update(title='Video 20 — Debut vs Sekarang: Glow Up Ilustrator v2', voiceover='vo_v2.wav', voiceover_offset=0, scenes=out)
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, s in enumerate(out): print(k + 1, round(SC[k][0], 2), s['dur'], s.get('world_fn', s['type']))
print('total', round(ENDT, 2))
