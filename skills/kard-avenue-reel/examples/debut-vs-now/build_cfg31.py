"""Video 31 - Debut vs Now: Kouki Saitou / Akira Komayama / Naoki Saito. Times from vo_tight.wav (pauses tightened; silencedetect + syllable map)."""
import json
END = 71.45
V = {
 'A1a': ("Kamu mungkin punya kartu terbaru mereka…", "You might own their newest cards…", .12, 1.91),
 'A1b': ("tapi pernah lihat kartu PERTAMA mereka?", "but have you seen their FIRST cards?", 2.11, 4.10),
 'A2a': ("Kalau kamu pernah buka pack White Flare atau Ascended Heroes…", "If you've opened White Flare or Ascended Heroes packs…", 4.42, 7.30),
 'A2b': ("bisa jadi kamu udah pegang karya tiga orang ini.", "you may already hold work by these three.", 7.35, 9.62),
 'A2c': ("Ini debut versus sekarang mereka!", "This is their debut vs now!", 9.82, 11.65),
 'B0': ("Pertama, Kouki Saitou.", "First, Kouki Saitou.", 12.07, 13.36),
 'B1': ("Debut tahun dua ribu tiga di set Aquapolis,", "He debuted in 2003 in Aquapolis,", 13.56, 16.05),
 'B2': ("dengan Octillery, Rapidash… dan Miltank.", "with Octillery, Rapidash… and Miltank.", 16.10, 18.23),
 'B3': ("Dia juga yang gambar Charizard secret rare di Skyridge,", "He also drew the Skyridge Charizard secret rare,", 18.55, 21.00),
 'B4': ("dan Mario Pikachu yang masih diburu kolektor sampai sekarang.", "and Mario Pikachu, still hunted by collectors today.", 21.05, 23.97),
 'B5': ("Dua puluh dua tahun kemudian?", "Twenty-two years later?", 24.29, 25.95),
 'B6': ("Dia gambar Miltank lagi, di set Mega Evolution!", "He drew Miltank again, in Mega Evolution!", 26.10, 28.06),
 'B7': ("Dan karya terbesarnya belakangan ini:", "And his biggest card lately:", 28.38, 30.07),
 'B8': ("Tornadus Art Rare dari era White Flare.", "the Tornadus Art Rare from the White Flare era.", 30.15, 32.31),
 'C0': ("Kedua, Akira Komayama.", "Second, Akira Komayama.", 32.71, 34.12),
 'C1': ("Kartu pertamanya Pansage promo Jepang tahun dua ribu sepuluh,", "Her first card was a Japanese Pansage promo in 2010,", 34.17, 37.27),
 'C2': ("lalu Magby dan Eevee di Call of Legends.", "then Magby and Eevee in Call of Legends.", 37.32, 39.48),
 'C3': ("Sekarang?", "Now?", 39.80, 40.37),
 'C4': ("Dia yang gambar Iono's Bellibolt ex Special Art Rare di Ascended Heroes!", "She drew the Iono's Bellibolt ex Special Art Rare in Ascended Heroes!", 40.42, 44.40),
 'C5': ("Belum lagi Gholdengo ex SAR,", "Plus the Gholdengo ex SAR,", 44.72, 46.37),
 'C6': ("Galvantula Art Rare,", "the Galvantula Art Rare,", 46.42, 47.77),
 'C7': ("dan Helioptile Art Rare di Mega Evolution.", "and the Helioptile Art Rare in Mega Evolution.", 47.82, 50.15),
 'D0': ("Terakhir, Naoki Saito.", "Last, Naoki Saito.", 50.55, 51.81),
 'D1': ("Debutnya Arcanine… kartu nomor satu di set HeartGold SoulSilver, dua ribu sepuluh.", "His debut: Arcanine… card number one in HeartGold SoulSilver, 2010.", 52.01, 55.81),
 'D2': ("Sekarang dia langganan kartu trainer paling dicari:", "Now he's the go-to artist for the most wanted trainer cards:", 56.13, 59.27),
 'D3': ("Hilda,", "Hilda,", 59.32, 59.92),
 'D4': ("Gwynn,", "Gwynn,", 59.97, 60.57),
 'D5': ("sampai Lillie's Clefairy ex Special Art Rare!", "even the Lillie's Clefairy ex Special Art Rare!", 60.62, 62.19),
 'E1': ("Nah, kartu dari tiga orang ini, mana yang udah ada di binder kamu?", "So, which of these three artists' cards are already in your binder?", 62.64, 65.62),
 'E2': ("Spill di komen dong!", "Spill in the comments!", 65.82, 66.51),
 'E3': ("Kamu suka cerita kaya gini?", "Like stories like this?", 66.84, 67.97),
 'E4': ("Follow Kard Avenue biar nggak ketinggalan cerita kartu lainnya!", "Follow Kard Avenue so you never miss a card story!", 68.17, 70.76),
}
def pre(name, fn, keys, world, **k): return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world, **k)
FK = ('KOUKI SAITOU', 'POKÉMON TCG ILLUSTRATOR · SINCE 2003')
FA = ('AKIRA KOMAYAMA', 'POKÉMON TCG ILLUSTRATOR · SINCE 2010')
FN = ('NAOKI SAITO', 'POKÉMON TCG ILLUSTRATOR · SINCE 2010')
CK, CA, CN = '01 · KOUKI SAITOU', '02 · AKIRA KOMAYAMA', '03 · NAOKI SAITO'
SC = [
 (0.0, pre('hook', 'museum', [[.4, 'gallery'], [1.7, 'NOW SHOWING']], dict(), sfx=[[.05, 'whoosh2', .25], [.1, 'uiclick', .35]]), ['A1a']),
 (2.0, pre('flip', 'attic', [[.5, 'dusty box'], [1.1, 'blow'], [2.0, 'first cards']], dict(), trans='whip', xfade_in=.2, sfx=[[.15, 'swoosh', .35], [.65, 'uiclick', .35]]), ['A1b']),
 (4.3, pre('rip', 'rip2', [[.6, 'hands hold White Flare'], [1.4, 'rip WHITE FLARE'], [2.4, 'rip ASCENDED HEROES']], dict(),
      trans='zoom', xfade_in=.18, sfx=[[.05, 'swoosh', .3], [1.0, 'whoosh2', .4], [1.05, 'flash', .3], [1.45, 'pop', .35], [1.55, 'swoosh', .3], [1.9, 'whoosh2', .4], [1.95, 'flash', .3], [2.25, 'pop', .35]]), ['A2a']),
 (7.2, pre('trio', 'trio3', [[.6, 'panels'], [1.6, 'three artists']], dict(), trans='glitch', xfade_in=.15, sfx=[[.1, 'impact', .3], [.38, 'impact', .3], [.66, 'impact', .3]]), ['A2b']),
 (9.75, pre('vs', 'xsec', [[.3, 'archive close'], [1.0, 'pull back'], [1.9, 'DEBUT VS NOW']], dict(), trans='burst', xfade_in=.3,
      sfx=[[.05, 'whoosh2', .3], [.4, 'impact', .4], [.9, 'flash', .5], [.92, 'bonecrack', .25]]), ['A2c']),
 # ---- Kouki Saitou: pasture -> storm
 (11.95, pre('chapK', 'chap4', [[.6, 'chapter 01']], dict(num='01', n1='KOUKI', n2='SAITOU', sub='POKÉMON TCG · SINCE 2003', env='pasture', img='mil03.png', photo='kouki_cut.png', ph=[470, 330, 1100], rimc=[1., .9, .65], foot=FK),
      trans='whip', xfade_in=.15, sfx=[[.05, 'impact', .4], [.3, 'uiclick', .35]]), ['B0']),
 (13.45, pre('yearK', 'cal', [[.8, 'year rolls'], [1.9, 'AQUAPOLIS 2003']], dict(env='aqua', y0=1996, y1=2003, roll=[.05, 1.5], cards=[], tagtxt='AQUAPOLIS · 2003', foot=FK, ch=CK),
      trans='zoom', xfade_in=.15, sfx=[[.1 + k * .2, 'switch', .25] for k in range(7)] + [[1.5, 'ding', .4]]), ['B1']),
 (16.05, pre('debutK', 'dusty', [[.5, 'Octillery wiped'], [1.1, 'Rapidash wiped'], [2.2, 'Miltank DEBUT']],
      dict(env='desk', method='wipe', cards=[['oct.png', 290, 760, 540, 0, 0, -7], ['rap.png', 790, 740, 540, 0, 0, 6], ['mil03.png', 540, 1180, 600, 0, 0, -2]],
           clears=[[.15, .6], [.65, 1.1], [1.35, 1.95]], light=[820, 260, [1., .9, .7]], stamp=['DEBUT · 2003', 760, 1430, 2.0],
           foot=('OCTILLERY · RAPIDASH · MILTANK', 'AQUAPOLIS · 2003 · ILLUS. KOUKI SAITOU'), ch=CK),
      trans='whip', xfade_in=.15, sfx=[[.15, 'swoosh', .3], [.65, 'swoosh', .3], [1.35, 'swoosh', .35], [2.0, 'flash', .45]]), ['B2']),
 (18.4, pre('char', 'hero2', [[.6, 'embers'], [1.4, 'Charizard']],
      dict(env='ember', img='char.png', h=(960, 1040), y=(1800, 900), enter=(.4, .95), sweep=(1.0, 2.2), rimc=(1., .55, .2), chips=[], tags=[['SECRET RARE · SKYRIDGE 146', 540, 1460, 1.2]],
           foot=('CHARIZARD · SKYRIDGE 146', 'SECRET RARE · ILLUS. KOUKI SAITOU'), ch=CK),
      trans='glitch', xfade_in=.15, sfx=[[.1, 'whoosh2', .3], [.95, 'impact', .45]]), ['B3']),
 (21.0, pre('mario', 'mario2', [[.5, 'vault'], [2.0, 'STILL HUNTED']],
      dict(env='vault', img='mario.png', h=(880, 940), y=(1750, 860), yaw=(.3, -.06), enter=(0, .5), sweep=(.4, 1.8), rimc=WARM if False else (1., .9, .7), tags=[['MARIO PIKACHU · XY-P PROMO 293', 540, 1395, .4]],
           stamps=[['STILL HUNTED', 780, 1250, 1.6, -9]], foot=('MARIO PIKACHU · XY-P 293', 'JAPANESE PROMO · 2016 · ILLUS. KOUKI SAITOU'), ch=CK),
      trans='whip', xfade_in=.15, sfx=[[.05, 'whoosh2', .3], [.4, 'uiclick', .35], [1.6, 'flash', .5]]), ['B4']),
 (24.15, pre('tmK', 'tm2', [[.8, 'time machine'], [1.85, '+22 YEARS']], dict(foot=FK), trans='zoom', xfade_in=.18,
      sfx=[[.05, 'whoosh2', .35]] + [[.2 + k * .15, 'switch', .2] for k in range(10)] + [[1.75, 'ding', .4]]), ['B5']),
 (26.15, pre('pairK', 'pair3', [[.3, '2003 Miltank'], [1.2, '2025 Miltank']], dict(b_at=.45, foot=('MILTANK · 2003 → 2025', 'AQUAPOLIS → MEGA EVOLUTION 106 · ILLUS. KOUKI SAITOU'), ch=CK),
      trans='whip', xfade_in=.15, sfx=[[.45, 'swoosh', .35], [.95, 'flash', .5]]), ['B6']),
 (28.25, pre('build', 'storm2', [[.6, 'storm builds'], [1.4, 'tornado forms']], dict(foot=FK, ch=CK), trans='glitch', xfade_in=.15,
      sfx=[[.25, 'impact', .35], [1.2, 'bonecrack', .2]]), ['B7']),
 (30.1, pre('torn', 'hero2', [[.4, 'Tornadus rises'], [1.5, 'ART RARE']],
      dict(env='storm', img='torn.png', h=(1000, 1080), y=(1800, 890), enter=(0, .45), sweep=(.5, 1.9), rimc=(.85, 1., .85), bolts=[[51, .05], [63, 1.2]],
           tags=[['TORNADUS · ART RARE', 540, 1370, .35], ['WHITE FLARE ERA · 2025', 540, 1440, .9]], foot=('TORNADUS · SV BLACK STAR PROMO 210', 'ART RARE · JP WHITE FLARE 158/086 · ILLUS. KOUKI SAITOU'), ch=CK),
      trans='burst', xfade_in=.3, sfx=[[.05, 'impact', .5], [.05, 'flash', .4], [.35, 'uiclick', .35], [1.2, 'bonecrack', .2]]), ['B8']),
 # ---- Akira Komayama: retro CRT -> neon livestream
 (32.57, pre('chapA', 'chap4', [[.6, 'chapter 02']], dict(num='02', n1='AKIRA', n2='KOMAYAMA', sub='POKÉMON TCG · SINCE 2010', env='retro', img='magby.png', photo=None, icon='koma_icon.png', foot=FA),
      trans='glitch', xfade_in=.15, sfx=[[.02, 'glitch', .35], [.3, 'uiclick', .35]]), ['C0']),
 (34.17, pre('yearA', 'dusty', [[1.2, 'year rolls'], [2.55, 'PANSAGE 2010']],
      dict(env='cork', method='fall', pins=True, year=[2003, 2010, .2, 1.6], cards=[['pansage.png', 540, 1100, 680, 0, 0, -3]], clears=[[1.7, 2.4]], enter=.4,
           light=[300, 300, [1., .92, .75]], chip=['PANSAGE · BW PROMO · 2010', 690, 1.6], foot=FA, ch=CA),
      trans='zoom', xfade_in=.15, sfx=[[.2 + k * .2, 'switch', .22] for k in range(7)] + [[1.6, 'ding', .4], [1.75, 'swoosh', .3]]), ['C1']),
 (36.87, pre('clA', 'dusty', [[.9, 'Magby clean'], [2.2, 'Eevee clean']],
      dict(env='cork', method='fall', pins=True, cards=[['magby.png', 300, 1000, 640, 0, 0, -5], ['eevee.png', 790, 1020, 640, 0, 0, 4]], clears=[[.35, 1.0], [1.05, 1.7]],
           light=[300, 300, [1., .92, .75]], chip=['CALL OF LEGENDS · 2011', 520, .1],
           foot=('MAGBY · EEVEE · CALL OF LEGENDS', 'FIRST ENGLISH CARDS · ILLUS. AKIRA KOMAYAMA'), ch=CA),
      trans='whip', xfade_in=.15, sfx=[[.35, 'swoosh', .3], [1.05, 'swoosh', .3]]), ['C2']),
 (39.67, pre('nowA', 'now', [[.3, 'NOW?']], dict(foot=FA, ch=CA), trans='glitch', xfade_in=.12, sfx=[[.02, 'glitch', .4], [.05, 'impact', .4]]), ['C3']),
 (40.52, pre('belli', 'hero2', [[.3, 'Bellibolt slam'], [1.8, 'SAR']],
      dict(env='neon', img='belli.png', h=(1000, 1060), y=(-700, 900), pitch=(-.3, .04), enter=(0, .3), sweep=(.4, 1.8), glow=(.5, .45, .15), arcs_=.8,
           live=dict(at=.1, viewers=8400, chats=[['SAR!!', .6], ['IONO W', 1.0], ['PULL RATE??', 1.5]]),
           tags=[['SPECIAL ART RARE', 540, 1440, 1.6]], foot=("IONO'S BELLIBOLT EX · ASCENDED HEROES 279", 'SPECIAL ART RARE · ILLUS. AKIRA KOMAYAMA'), ch=CA),
      trans='zoom', xfade_in=.15, sfx=[[.28, 'impact', .5], [.6, 'notify', .3], [1.0, 'notify', .3], [1.5, 'notify', .3], [1.6, 'uiclick', .35]]), ['C4']),
 (42.72, pre('belli2', 'hero2', [[.4, 'macro push'], [1.3, 'ASCENDED HEROES']],
      dict(env='neon', img='belli.png', h=(1900, 2100), y=(1300, 1250), x=(560, 520), yaw=(-.12, .06), pitch=(.05, .02), roll=(0, 0), enter=(0, .01), sweep=(.1, 1.6), arcs_=.6,
           tags=[['ASCENDED HEROES · 2026', 540, 1440, .3]], foot=("IONO'S BELLIBOLT EX · ASCENDED HEROES 279", 'SPECIAL ART RARE · ILLUS. AKIRA KOMAYAMA'), ch=CA),
      trans='zoom', xfade_in=.15, sfx=[[.1, 'whoosh2', .3], [.3, 'uiclick', .35]]), []),
 (44.62, pre('gold', 'hero2', [[.4, 'coin rain'], [1.2, 'Gholdengo']],
      dict(env='coins', front='chest', img='gold.png', h=(780, 800), y=(1700, 800), yaw=(-.35, .06), enter=(0, .4), sweep=(.4, 1.6), rimc=(1., .8, .3),
           tags=[['GHOLDENGO EX · SAR', 540, 1440, .3]], foot=('GHOLDENGO EX · PARADOX RIFT 252', 'SPECIAL ART RARE · ILLUS. AKIRA KOMAYAMA'), ch=CA),
      trans='whip', xfade_in=.15, sfx=[[.1, 'coin', .4], [.35, 'coin', .3], [.3, 'uiclick', .3]]), ['C5']),
 (46.42, pre('galv', 'hero2', [[.4, 'web'], [1.0, 'Galvantula']],
      dict(env='art_galv', img='galv.png', h=(980, 1040), y=(-700, 900), pitch=(-.3, .03), enter=(0, .35), sweep=(.3, 1.4), arcs_=.5,
           tags=[['GALVANTULA · ART RARE', 540, 1440, .3]], foot=('GALVANTULA · WHITE FLARE 117', 'ART RARE · ILLUS. AKIRA KOMAYAMA'), ch=CA),
      trans='glitch', xfade_in=.15, sfx=[[.3, 'impact', .35], [.32, 'uiclick', .3]]), ['C6']),
 (47.92, pre('helio', 'hero2', [[.5, 'sunrise'], [1.6, 'Helioptile']],
      dict(env='desert', img='helio.png', h=(960, 1040), x=(1300, 540), y=(900, 900), yaw=(-.6, .05), enter=(0, .5), sweep=(.5, 2.0), rimc=(1., .9, .6),
           tags=[['HELIOPTILE · ART RARE', 540, 1370, .4], ['MEGA EVOLUTION · 2025', 540, 1440, 1.0]], foot=('HELIOPTILE · MEGA EVOLUTION 143', 'ART RARE · ILLUS. AKIRA KOMAYAMA'), ch=CA),
      trans='whip', xfade_in=.15, sfx=[[.05, 'whoosh2', .3], [.4, 'uiclick', .3]]), ['C7']),
 # ---- Naoki Saito: embers -> trainer stage
 (50.42, pre('chapN', 'chap4', [[.6, 'chapter 03']], dict(num='03', n1='NAOKI', n2='SAITO', sub='POKÉMON TCG · SINCE 2010', env='ember', img='arc.png', photo='naoki_cut.png', ph=[520, 380, 840], rimc=[1., .6, .3], foot=FN),
      trans='whip', xfade_in=.15, sfx=[[.05, 'impact', .4], [.3, 'uiclick', .35]]), ['D0']),
 (51.92, pre('arc', 'dusty', [[1.0, 'brushing'], [2.6, '#1']],
      dict(env='shop', method='brush', cards=[['arc.png', 540, 1160, 900, 0, .62, -3]], clears=[[.5, 2.2]], enter=.4,
           light=[540, 1080, [1., .85, .6]], hold=True, stamp=['CARD #1', 790, 1400, 2.5],
           foot=('ARCANINE · HEARTGOLD & SOULSILVER 1', 'HIS DEBUT · ILLUS. NAOKI SAITO'), ch=CN),
      trans='zoom', xfade_in=.15, sfx=[[.5, 'swoosh', .3], [1.1, 'swoosh', .3], [1.7, 'swoosh', .3], [2.5, 'flash', .45]]), ['D1']),
 (55.97, pre('stage', 'crowd', [[.7, 'spotlights'], [2.0, 'MOST WANTED']], dict(foot=FN, ch=CN), trans='glitch', xfade_in=.15,
      sfx=[[.1, 'switch', .3], [.3, 'impact', .35], [.6, 'drop', .25], [.75, 'drop', .25], [.9, 'drop', .25]]), ['D2']),
 (59.27, pre('hilda', 'hero2', [[.55, 'Hilda']], dict(env='art_hilda', img='hilda.png', h=(1020, 1060), y=(-700, 900), pitch=(-.3, .03), enter=(0, .22), sweep=(.1, .8), rimc=(1., .95, .85),
           tags=[['HILDA · SAR', 540, 1440, .15]], foot=('HILDA · WHITE FLARE 171', 'SPECIAL ART RARE · ILLUS. NAOKI SAITO'), ch=CN),
      trans='whip', xfade_in=.12, sfx=[[.2, 'impact', .45]]), ['D3']),
 (59.92, pre('gwynn', 'hero2', [[.55, 'Gwynn']], dict(env='art_gwynn', img='gwynn.png', h=(1020, 1060), y=(2600, 900), pitch=(.3, .03), enter=(0, .22), sweep=(.1, .8), rimc=(1., .95, .85),
           tags=[['GWYNN · SAR', 540, 1440, .15]], foot=('GWYNN · PITCH BLACK 119', 'SPECIAL ART RARE · ILLUS. NAOKI SAITO'), ch=CN),
      trans='whip', xfade_in=.12, sfx=[[.2, 'impact', .45]]), ['D4']),
 (60.57, pre('clef', 'hero2', [[.4, 'Clefairy'], [1.4, 'confetti']],
      dict(env='art_clef', img='clef.png', h=(1000, 1080), y=(1800, 890), enter=(0, .4), sweep=(.4, 1.8), glow=(.5, .4, .4), rimc=(1., .9, .9), conf=.42,
           tags=[["LILLIE'S CLEFAIRY EX", 540, 1440, .35]], stamps=[['SPECIAL ART RARE', 590, 1330, 1.1, -8]],
           foot=("LILLIE'S CLEFAIRY EX · ASCENDED HEROES 280", 'SPECIAL ART RARE · ILLUS. NAOKI SAITO'), ch=CN),
      trans='burst', xfade_in=.3, sfx=[[.4, 'impact', .5], [.42, 'reveal', .4], [1.1, 'flash', .5]]), ['D5']),
 # ---- outro
 (62.52, pre('binder2', 'wall', [[.8, 'collection wall'], [2.4, 'IN YOUR BINDER?']], dict(),
      trans='zoom', xfade_in=.18, sfx=[[.05, 'whoosh2', .3], [.1, 'uiclick', .35]]), ['E1']),
 (65.72, pre('comment', 'phone', [[.6, 'comments']], dict(), trans='glitch', xfade_in=.12, sfx=[[.2, 'notify', .35], [.45, 'notify', .3], [.7, 'notify', .3]]), ['E2']),
 (66.72, pre('grid', 'grid', [[.8, 'debut vs now grid']], dict(), trans='whip', xfade_in=.15, sfx=[[.05 + k * .08, 'pop', .25] for k in range(6)]), ['E3']),
 (68.07, dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['E4']),
]
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=False, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.06, 'contrast': 1.06}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=75, caption_shadow='strong', voiceover='vo_tight.wav',
            title='Video 31 — Debut vs Now: Kouki Saitou, Akira Komayama, Naoki Saito')
out = []
for k, (st, sc, keys) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else END; sc['dur'] = round(en - st, 3)
    L = [V[x] for x in keys]
    sc['beat'] = f'Shot {k + 1}'
    if not L:
        sc['vo'] = ''; sc['caption'] = ''; out.append(sc); continue
    sc['vo'] = ' '.join(l[0] for l in L); sc['caption'] = ' '.join(l[1] for l in L)
    g = [[l[1], round(max(0, l[2] - st), 2), round(min(sc['dur'], l[3] - st + .15), 2)] for l in L]
    sc['vo_window'] = [round(max(0, L[0][2] - st), 2), round(min(sc['dur'], L[-1][3] - st), 2)]
    if len(g) > 1: sc['caption_groups'] = g
    out.append(sc)
cfg = dict(base); cfg['scenes'] = out
cfg['post_caption'] = ("Kartu terbaru mereka mungkin udah ada di binder kamu… tapi udah pernah lihat kartu PERTAMA mereka? 👀\n\n"
    "Debut vs Now: Kouki Saitou (Aquapolis 2003 → Tornadus AR), Akira Komayama (Pansage promo 2010 → Iono's Bellibolt ex SAR) dan Naoki Saito (Arcanine HGSS 2010 → Lillie's Clefairy ex SAR).\n\n"
    "Kartu mereka yang mana yang udah kamu punya? Spill di komen!\n\nFollow Kard Avenue buat cerita kartu lainnya. Download Kard Avenue di Google Play & App Store\n\n"
    "#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia #pokemoncards #debutvsnow")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:60])
