import json
T = json.load(open('timeline.json')); LN = T['lines']; END = T['total']
base = json.load(open('reel5.json')); keep = {k: v for k, v in base.items() if k not in ('scenes', 'title', 'post_caption')}
keep['xfade'] = .22

# (VO, caption) per line, split into pieces at given times when a line spans two shots
CAPS = [
 [("Bayangin: bos kamu pensiun, dan kamu harus rebutan jabatannya sama rekan kerja.", "Imagine: your boss retires, and you have to fight a coworker for his job.")],
 [("Itu yang terjadi di Marine setelah perang Marineford,", "That's what happened in the Marines after the Marineford war,"),
  ("perang yang diangkat dalam OP-16, The Time of Battle.", "the war behind OP-16, The Time of Battle.")],
 [("Kandidat pertama: Aokiji.", "Candidate one: Aokiji."), ("Pilihan Sengoku, bos lama.", "The old boss Sengoku's pick.")],
 [("Kandidat kedua: Akainu.", "Candidate two: Akainu."), ("Didukung para petinggi.", "Backed by the higher-ups.")],
 [("Wawancaranya? Duel sepuluh hari di Punk Hazard.", "The interview? A ten-day duel on Punk Hazard.")],
 [("Tanpa jeda. Tanpa cuti.", "No breaks. No days off.")],
 [("Es lawan magma... sampai pulaunya terbelah dua:", "Ice against magma... until the island split in two:"),
  ("setengah terbakar, setengah membeku.", "half burning, half frozen.")],
 [("Yang dapat kursi: Akainu.", "Who got the seat: Akainu."), ("Jadi Fleet Admiral.", "He became Fleet Admiral.")],
 [("Yang kalah? Kehilangan sebagian kakinya... lalu resign,", "The loser? Lost part of his leg... then quit,"),
  ("ogah jadi bawahan Akainu.", "rather than work under Akainu.")],
 [("Lalu dia direkrut kompetitor:", "Then a rival hired him:"), ("Blackbeard.", "Blackbeard."),
  ("Sekarang, Aokiji kapten kapal kesepuluhnya.", "Now Aokiji captains his tenth ship.")],
 [("Ini kartu dua kandidatnya:", "Here are both candidates:"), ("Akainu dan Aokiji, versi Manga Rare.", "Akainu and Aokiji, Manga Rare versions.")],
 [("Kenapa Manga Rare spesial?", "Why are Manga Rares special?"),
  ("Ini salah satu kartu yang paling langka di One Piece Card Game,", "They're among the rarest cards in the One Piece Card Game,"),
  ("dan paling diburu kolektor.", "and the most hunted by collectors."),
  ("Latarnya penuh panel manga, kayak halaman komik yang jadi kartu!", "The background is full of manga panels, like a comic page turned into a card!")],
 [("Dan OP-16 jadi set pertama dengan tiga Manga Rare sekaligus:", "And OP-16 is the first set with three Manga Rares at once:"),
  ("tiga admiral Marineford!", "the three admirals of Marineford!")],
 [("Kartunya, dan kartu OP-16 lainnya, ada di Kard Avenue!", "These cards, and more OP-16, are at Kard Avenue!")],
 [("Follow Kard Avenue, dan download aplikasinya sekarang.", "Follow Kard Avenue, and download the app now.")],
]
P = lambda i, k: LN[i]['parts'][k]
# piece boundaries: (line, piece) -> (start, end) in reel time
def piece(i, j):
    L = LN[i]; n = len(CAPS[i])
    if n == 1: return L['s'], L['e']
    cuts = CUTS[i]; bounds = [L['s']] + cuts + [L['e']]
    return bounds[j], bounds[j + 1]
CUTS = {1: [P(1, 1)[0] - .12], 2: [P(2, 1)[0] - .12], 3: [P(3, 1)[0] - .12], 6: [P(6, 1)[0] - .12], 7: [P(7, 2)[0] - .12],
        8: [P(8, 3)[0] - .12], 9: [39.80, P(9, 1)[0] - .12], 10: [P(10, 1)[0] - .12], 11: [P(11, 1)[0] - .12, P(11, 2)[0] - .12, P(11, 3)[0] - .12], 12: [P(12, 1)[0] - .12]}
def ln(i, j=0):
    a, b = piece(i, j); v, c = CAPS[i][j]; return (v, c, a, b)
def cut(i, j): return CUTS[i][j] - .02  # shot boundary just before the piece starts
S = lambda i: LN[i]['s'] - .18
def pre(name, fn, keys, world=None, **k):
    d = dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, **k)
    if world: d['world'] = world
    return d
WHITE = [.95, .95, .95]
SC = [
 (0.0, pre('vac2', 'vacant2', [[.15, 'lightning reveals the hall'], [.6, "boss's card rises from smoke"], [2.0, 'card shatters, shockwave'], [2.25, 'VACANT'], [2.7, 'ice + fire storms'], [3.35, 'cards collide, lightning']],
          world={}, sfx=[[.15, 'impact', .35], [.2, 'glitch', .25], [2.0, 'bonecrack', .4], [2.02, 'impact', .45], [2.25, 'flash', .55], [2.7, 'whoosh2', .45], [2.75, 'fire', .3], [3.35, 'impact', .6], [3.37, 'glitch', .3]]), [ln(0)]),
 (S(1), pre('war', 'war', [[.3, 'manga space'], [1.2, 'ink to colour']], world={'at': .35, 'foot': ['THE PARAMOUNT WAR · MARINEFORD', 'AFTER THE WAR, ONE SEAT OPENS']},
          trans='whip', xfade_in=.18, sfx=[[.35, 'impact', .3]]), [ln(1, 0)]),
 (cut(1, 0), pre('box', 'cardw', [[.2, 'box slams in'], [1.6, 'sweep']], world={'img': 'op16_box_jp.png', 'world': 'ink', 'card': False, 'lines': True, 'h': (1080, 1220),
          'yaw': (-.38, .08), 'pitch': (.08, .02), 'hit': .08, 'sweep': (.2, 1.5), 'foot': ['ONE PIECE CARD GAME', 'BOOSTER PACK OP-16']},
          trans='glitch', xfade_in=.15, sfx=[[.08, 'impact', .35]], badges=[{'text': 'OP-16 · THE TIME OF BATTLE', 'at': .2, 'hl': True}]), [ln(1, 1)]),
 (S(2), pre('cand1', 'stampcard', [[.3, 'Kuzan file'], [1.25, 'CANDIDATE #1 stamp'], [1.9, "Sengoku's pick"]],
          world={'img': 'kuzan_manga.png', 'world': 'noir', 'stamps': [['CANDIDATE #1', 1.2, 560, 1230, -11, [.86, .13, .12], 84]], 'labels': [["SENGOKU'S PICK", 1.85, 330]],
                 'glow': [.2, .26, .34], 'foot': ['KUZAN · AOKIJI', 'ADMIRAL · NAVY']},
          trans='zoom', xfade_in=.2, sfx=[[1.2, 'flash', .55], [1.85, 'uiclick', .5]]), [ln(2, 0), ln(2, 1)]),
 (S(3), pre('cand2', 'stampcard', [[.3, 'Sakazuki file'], [1.25, 'CANDIDATE #2 stamp'], [1.9, 'backed by the higher-ups']],
          world={'img': 'sakazuki_manga.png', 'world': 'noir', 'yaw': [-.28, .06], 'stamps': [['CANDIDATE #2', 1.2, 520, 1230, 11, [.86, .13, .12], 84]],
                 'labels': [['BACKED BY THE HIGHER-UPS', 1.95, 330]], 'glow': [.32, .16, .12], 'foot': ['SAKAZUKI · AKAINU', 'ADMIRAL · NAVY']},
          trans='whip', xfade_in=.18, sfx=[[1.2, 'flash', .55], [1.95, 'uiclick', .5]]), [ln(3, 0), ln(3, 1)]),
 (S(4), pre('cfog', 'clipfs', [[.05, 'clip: Akainu, magma outline (ep 1114)'], [1.9, 'cut on impact: Aokiji, ice outline']],
          world={'src': 'c_neon_cl', 'off': 0, 'rate': 1.0, 'fxs': [.31, .63, 57], 'fy': .5, 'push': (1.0, 1.08), 'impact': [.05, 1.9], 'lines': True,
                 'stamps': [['INTERVIEW', .35, 540, 1150, .9]], 'tag': ['PUNK HAZARD · 10 DAYS', 1.0], 'foot': ['ONE PIECE · EPISODE 1114', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='glitch', xfade_in=.15, sfx=[[0, 'glitch', .4], [.35, 'flash', .55]]), [ln(4)]),
 (S(5) + .5, pre('days', 'days', [[.1, 'DAY 1'], [1.7, 'DAY 10']], world={'t0': .28}, trans='burst', xfade_in=.3,
          sfx=[[0, 'impact', .45], [.05, 'whoosh2', .35]] + [[.28 + k * .1, 'switch', .5] for k in range(10)] + [[1.75, 'ding', .35]]), [ln(5)]),
 (S(6), pre('cice', 'clipfs', [[.3, 'split: ice side top / fire side bottom'], [1.4, 'hit']],
          world={'src': 'c_icefire_cl', 'off': .5, 'rate': .92, 'push': (1.0, 1.07), 'split': [{'cx': .14, 'cy': .64, 'h': .5}, {'cx': .84, 'cy': .66, 'h': .58}], 'impact': [.9], 'foot': ['ONE PIECE · EPISODE 1114', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='glitch', xfade_in=.12, sfx=[[0, 'glitch', .35], [0.05, 'fire', .35], [.9, 'impact', .35]]), [ln(6, 0)]),
 (cut(6, 0), pre('split', 'fireice', [[.15, 'seam opens'], [1.0, 'half frozen / half burning']], world={'at': .15},
          trans='whip', xfade_in=.12, sfx=[[.15, 'impact', .4]]), [ln(6, 1)]),
 (S(7), pre('cakai', 'clipfs', [[.4, 'clip: Akainu in flames, full screen']],
          world={'src': 'c_akainu_cl', 'off': .1, 'rate': .9, 'fx': .5, 'fy': .45, 'push': (1.0, 1.06), 'foot': ['ONE PIECE · EPISODE 1114', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='glitch', xfade_in=.12, sfx=[[0, 'glitch', .35], [0.05, 'fire', .35]]), [ln(7, 0)]),
 (cut(7, 0), pre('hired', 'stampcard', [[.15, 'HIRED stamp'], [.6, 'FLEET ADMIRAL']],
          world={'img': 'sakazuki_manga.png', 'world': 'arena', 'drop': True, 'yaw': [-.2, .04], 'stamps': [['HIRED', .18, 540, 1240, -10, [.86, .13, .12], 130]],
                 'labels': [['FLEET ADMIRAL', .5, 330]], 'lines': True, 'glow': [.34, .16, .1], 'foot': ['SAKAZUKI · AKAINU', 'NEW FLEET ADMIRAL']},
          trans='whip', xfade_in=.1, sfx=[[.18, 'flash', .5], [.2, 'ding', .55]]), [ln(7, 1)]),
 (S(8), pre('kintro', 'clipfs', [[.3, 'clip: Kuzan at the bar (ep 1115)'], [1.2, 'cut: his prosthetic leg drops on the table'], [2.68, 'RESIGNED stamp']],
          world={'src': 'c_leg_cl', 'off': 0, 'rate': 1.0, 'fx': .6, 'fy': .55, 'band': .62, 'push': (1.0, 1.04), 'impact': [1.85], 'stamps': [['RESIGNED', 2.9, 540, 1180]], 'animesub': [['Sekarang kakiku cuma satu.', .15, 1.38, 1370]],
                 'foot': ['ONE PIECE · EPISODE 1115', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='zoom', xfade_in=.2, sfx=[[1.85, 'bonecrack', .5], [2.9, 'flash', .55]]), [ln(8, 0)]),
 (cut(8, 0), pre('cwalk', 'clipfs', [[.4, 'clip: Aokiji walks away, full screen']],
          world={'src': 'c_walk_cl', 'off': .4, 'rate': .95, 'fx': .42, 'push': (1.0, 1.05), 'foot': ['ONE PIECE · EPISODE 1114', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='leak', xfade_in=.2), [ln(8, 1)]),
 (S(9), pre('cbar', 'clipfs', [[.4, 'clip: Kuzan drinking at the bar']],
          world={'src': 'c_kuzanbar_cl', 'off': .45, 'rate': 1.0, 'fx': .45, 'fy': .5, 'push': (1.0, 1.05), 'foot': ['ONE PIECE · EPISODE 1115', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='whip', xfade_in=.15), [ln(9, 0)]),
 (cut(9, 0), pre('cteach', 'clipfs', [[.3, 'clip: Blackbeard grins']],
          world={'src': 'c_teach_cl', 'off': .9, 'rate': .9, 'fx': .62, 'fy': .45, 'push': (1.0, 1.06), 'impact': [.05], 'foot': ['ONE PIECE · EPISODE 1115', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='glitch', xfade_in=.1, sfx=[[.05, 'rizz', .55]]), [ln(9, 1)]),
 (cut(9, 1), pre('kcapt', 'clipfs', [[.3, 'clip: Kuzan, Blackbeard captain (ep 1115)'], [1.3, '10TH SHIP stamp']],
          world={'src': 'c_kcapt_cl', 'off': 0, 'rate': 1.0, 'fx': .42, 'fy': .45, 'push': (1.0, 1.07), 'impact': [.05], 'stamps': [['10TH SHIP', 1.3, 540, 1250]],
                 'foot': ['ONE PIECE · EPISODE 1115', '© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION']},
          trans='glitch', xfade_in=.15, sfx=[[0, 'glitch', .3], [1.3, 'flash', .55]]), [ln(9, 2)]),
 (S(10), pre('ink', 'inkcard', [[.2, 'white'], [.6, 'ink floods the JP Kuzan']],
          world={'img': 'jp_kuzan_manga.png', 'at': .3, 'foot': ['KUZAN · OP16-063', 'JAPANESE PRINT · MANGA RARE']},
          trans='leak', xfade_in=.2, sfx=[[.3, 'metal_whoosh', .35]]), [ln(10, 0)]),
 (cut(10, 0), pre('duel', 'duel', [[.4, 'cards slam in, VS'], [2.0, 'names']],
          world={'a': 'jp_sakazuki_manga.png', 'b': 'jp_kuzan_manga.png', 'names': ['AKAINU', 'AOKIJI'], 'vs_at': .3,
                 'foot': ['OP16-065 · OP16-063', 'MANGA RARE VERSIONS · JAPANESE PRINTS']},
          trans='whip', xfade_in=.15, sfx=[[.3, 'impact', .45]]), [ln(10, 1)]),
 (S(11), pre('vault', 'vault', [[.15, 'crack of light'], [.9, 'Manga Rare in a glass case, beams + dust'], [2.0, 'AMONG THE RAREST'], [5.85, 'reticle locks, camera flashes: MOST WANTED']],
          world={'want': round(P(11, 2)[0] - S(11) - .05, 2)}, trans='glitch', xfade_in=.15,
          sfx=[[.15, 'impact', .35], [.2, 'whoosh2', .3], [round(P(11, 2)[0] - S(11) - .05, 2), 'switch', .5], [round(P(11, 2)[0] - S(11) + .3, 2), 'flash', .45], [round(P(11, 2)[0] - S(11) + .62, 2), 'flash', .4], [round(P(11, 2)[0] - S(11) + .9, 2), 'flash', .4]]),
  [ln(11, 0), ln(11, 1), ln(11, 2)]),
 (cut(11, 2), pre('comic', 'comicpage', [[.1, 'manga panels fly in, b/w'], [1.2, 'gutters close, colour floods']],
          world={}, trans='whip', xfade_in=.12, sfx=[[.05, 'whoosh2', .35], [1.3, 'ding', .3]]), [ln(11, 3)]),
 (S(12), pre('ring', 'payoff', [[.4, 'ring'], [2.4, 'fan']],
          world={'at': [.1, .6, 1.1], 'fan': 1.8, 'cards': ['jp_kuzan_manga.png', 'jp_borsalino_manga.png', 'jp_sakazuki_manga.png'],
                 'sub': '3 MANGA RARES · ONE SET · A FIRST'},
          trans='iris', xfade_in=.3, sfx=[[.1, 'whoosh2', .3], [1.8, 'ding', .3]], badges=[{'text': 'MANGA RARE · COMIC PARALLEL', 'at': .2, 'hl': True}]), [ln(12, 0), ln(12, 1)]),
 (S(13), pre('battle', 'bigbattle', [[.3, 'two armies charge'], [.62, 'clash: lightning + shockwave'], [1.5, 'hold the line, sweep']],
          world={'clash': .62}, trans='whip', xfade_in=.2, sfx=[[.05, 'whoosh2', .45], [.62, 'impact', .6], [.64, 'glitch', .3], [1.5, 'ding', .3]],
          badges=[{'text': 'IN STOCK · KARD AVENUE', 'at': .9, 'hl': True}]), [ln(13)]),
 (S(14), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), [ln(14)]),
]
SRC = {'c_fog': ('src/ep582.mp4', 1371.2), 'c_icefire': ('src/ep1114.mp4', 1062.0), 'c_akainu': ('src/ep1114.mp4', 1066.0),
       'c_walk': ('src/ep1114.mp4', 1085.6), 'c_kuzanbar': ('src/ep1115.mp4', 234.0), 'c_teach': ('src/ep1115.mp4', 231.0), 'c_kintro': ('src/ep1115.mp4', 638.6), 'c_leg': ('src/ep1115.mp4', 267.3), 'c_neon': ('src/ep1114.mp4', 1054.8), 'c_kcapt': ('src/ep1115.mp4', 595.4)}
name_of = lambda s: s['frames'][5:]
out = []; clips = []
for k, (st, s, lines) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else END; s['dur'] = round(en - st, 3)
    s['vo'] = ' '.join(l[0] for l in lines); s['caption'] = ' '.join(l[1] for l in lines)
    g = [[l[1], round(max(0, l[2] - st), 2), round(min(s['dur'], l[3] - st), 2)] for l in lines]; s['vo_window'] = [g[0][1], g[-1][2]]
    if len(g) > 1: s['caption_groups'] = g
    s['beat'] = f"Shot {k + 1}"
    if s.get('world_fn') in ('clipfull', 'clipfs'):
        w = s['world']; f, a0 = SRC[w['src'].replace('_cl', '')]; a = a0 + w.get('off', 0)
        if name_of(s) == 'cfog': clips.append([f, round(a, 3), round(a + s['dur'], 3), round(st, 3), .085])   # real clip sound kept audible
        else: clips.append([f, round(a, 3), round(a + s['dur'] * w.get('rate', 1), 3), round(st, 3)])
    out.append(s)
cfg = dict(keep); cfg.update(title="Reel 2 — Es Lawan Magma (OP-16)", voiceover='vo_reel2.wav', voiceover_offset=0, scenes=out,
    post_caption="Bayangin rebutan jabatan... tapi wawancaranya duel sepuluh hari. 🧊🌋\n\nKuzan (OP16-063) dan Sakazuki (OP16-065) Manga Rare dari One Piece Card Game OP-16 The Time of Battle, versi Jepang, ada di Kard Avenue.\n\nKamu tim Aokiji atau tim Akainu? Tulis di komentar 👇\n\nDownload Kard Avenue di Google Play & App Store\n\n#kardavenue #reels #onepiececardgame #onepiecetcg #optcg #op16 #thetimeofbattle #aokiji #akainu #kuzan #punkhazard #tcgindonesia")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
T['clips'] = clips; T['clip_rms'] = .032; json.dump(T, open('timeline.json', 'w'), indent=1, ensure_ascii=False)
for k, s in enumerate(out): print(k + 1, round(SC[k][0], 2), s['dur'], s.get('world_fn', s['type']), '|', s['caption'][:60])
