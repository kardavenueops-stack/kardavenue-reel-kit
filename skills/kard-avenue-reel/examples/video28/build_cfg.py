import json
NB = ' '
def S(name, fn, t0, t1, caps, vo, trans=None, xf=None, world=None, sfx=(), keys=None, beat=None, vis=''):
    d = round(t1 - t0, 3)
    sc = {'type': 'prerender', 'frames': f'../w_{name}', 'world_fn': fn, 'world': world or {}, 'dur': d, 'vo': vo,
          'caption': ' '.join(c[0] for c in caps) if caps else '', 'beat': beat or name, 'visual': vis,
          'keys': keys or [[d * .5, name]], 'sfx': [list(x) for x in sfx]}
    if caps: sc['caption_groups'] = [[c[0], round(c[1] - t0, 2), round(c[2] - t0, 2)] for c in caps]
    if trans: sc['trans'] = trans; sc['xfade_in'] = xf or .25
    return sc
sc = []
sc.append(S('desk', 'desk', 0, 6.9, [('Ever got told off for drawing in class?', 0, 3.8), ('So did she.', 3.95, 4.7), ('But now… her drawings are Pokémon cards,', 4.75, 6.9)],
            'Kamu pernah ditegur guru gara-gara gambar pas pelajaran? Dia juga. Tapi sekarang… gambarnya jadi kartu Pokémon,',
            sfx=[(0.1, 'swoosh', .25), (0.6, 'gdclick', .15), (1.4, 'gdclick', .15), (2.86, 'whoosh2', .4), (2.9, 'bonecrack', .5), (2.95, 'flash', .45), (3.98, 'tap', .5), (4.75, 'reveal', .35), (5.3, 'whoosh2', .3)],
            keys=[[1.5, 'doodles draw, low angle'], [3.3, 'ruler slam + DITEGUR!'], [4.4, 'polaroid'], [6.2, 'card rises from the page']], beat='Hook',
            vis='Lamp-lit school desk (low angle), doodles draw themselves, ruler slam + DITEGUR!, polaroid drops, ink floods, Togedemaru rises from the page'))
sc.append(S('sleeve', 'sleeve', 6.9, 7.82, [('maybe even in your binder!', 6.9, 7.82)], 'yang mungkin ada di binder kamu!', 'zoom', .22,
            sfx=[(0.05, 'swoosh', .35), (0.4, 'ding', .2)], beat='Binder', vis='Sleeve slides over the card, glint, IN YOUR BINDER?'))
sc.append(S('name', 'name', 7.82, 11.53, [('Meet Rianti' + NB + 'Hidayat,', 8.0, 9.45), ('an illustrator from Bandung, Indonesia!', 9.45, 11.53)],
            'Namanya Rianti Hidayat, ilustrator asal Bandung, Indonesia!', 'glitch', .25, world={'name_at': .22, 'sub_at': 1.9},
            sfx=[(0, 'glitch', .3), (0.3, 'uiclick', .3), (1.9, 'uiclick', .3)], keys=[[1.2, 'name types'], [3.2, 'Bandung · Indonesia']], beat='Name', vis='RPG-style name card, rim-lit cut-out, blurred card backdrop, camera arc'))
sc.append(S('crt', 'crt2', 11.53, 15.83, [('In junior high, she fell for the game Suikoden,', 11.7, 14.2), ('and wanted to make games like it.', 14.2, 15.83)],
            'Waktu SMP, dia jatuh cinta sama game Suikoden, dan pengen bikin game kayak gitu.', 'focus', .3, world={'title_at': 1.95, 'heart_at': 2.4, 'dream_at': 2.75},
            sfx=[(0.05, 'whoosh2', .25), (1.95, 'switch', .35), (2.4, 'pop', .4), (2.8, 'uiclick', .25)], keys=[[1.0, 'TV glow'], [2.5, 'SUIKODEN + heart'], [3.9, 'dream dialog']], beat='Suikoden', vis='Old-TV glow in a dark room, SUIKODEN types on screen, pixel heart, dialog box'))
sc.append(S('world', 'world', 15.83, 18.55, [('Back then, she says, Indonesia had no game industry.', 16.0, 18.55)],
            'Katanya, waktu itu Indonesia belum punya industri game.', 'whip', .25, world={'found_at': 1.5},
            sfx=[(0.05, 'swoosh', .35), (0.3, 'switch', .2), (0.5, 'switch', .2), (0.7, 'switch', .2), (0.9, 'switch', .2), (1.1, 'switch', .2), (1.3, 'switch', .2), (1.5, 'uiclick', .3)],
            keys=[[1.0, 'RPG overworld, ? over studios'], [2.4, 'NOT FOUND dialog']], beat='No industry', vis='Retro-RPG overworld: hero walks Bandung, every GAME STUDIO is ?, dialog: NOT FOUND'))
sc.append(S('flight', 'flight', 18.55, 20.1, [('So she went to study in Japan.', 18.6, 20.1)], 'Jadi dia lanjut kuliah ke Jepang.', 'zoom', .2,
            sfx=[(0.05, 'whoosh2', .4)] + [(0.2 + i * .1, 'gdclick', .12) for i in range(12)] + [(1.4, 'ding', .3)], keys=[[.8, 'pixel flight Bandung to Tokyo']], beat='To Japan', vis='Pixel map: plane ticks along a dotted route Bandung to Tokyo'))
sc.append(S('status', 'status', 20.1, 23.4, [('After graduating, she became a concept artist', 20.2, 21.9), ("in Japan's game industry.", 21.9, 23.4)],
            'Lulus kuliah, dia kerja jadi concept artist di industri game Jepang.', 'whip', .22, world={'change': .75},
            sfx=[(0.05, 'glitch', .25), (0.75, 'ding', .35), (0.95, 'switch', .2), (1.07, 'switch', .2), (1.19, 'switch', .2), (1.31, 'switch', .2)], keys=[[.4, 'status: STUDENT'], [1.8, 'CLASS CHANGE! CONCEPT ARTIST']], beat='Concept artist', vis='RPG status screen: pixel portrait, CLASS CHANGE! STUDENT to CONCEPT ARTIST, stats fill'))
sc.append(S('itemget', 'itemget2', 23.4, 26.93, [('Her projects? Zelda: Breath of the Wild,', 23.5, 25.35), ('even character design for Ninjala.', 25.35, 26.93)],
            'Proyeknya? Zelda: Breath of the Wild, sampai desain karakter Ninjala.', 'zoom', .25, world={'a_at': .87, 'b_at': 2.8, 'swap': 1.95},
            sfx=[(0.1, 'swoosh', .3), (0.5, 'gdclick', .4), (0.85, 'ding', .35), (1.2, 'uiclick', .25), (1.75, 'whoosh2', .35), (2.45, 'gdclick', .4), (2.8, 'ding', .35), (3.1, 'uiclick', .25)],
            keys=[[1.3, 'ITEM GET! Zelda'], [3.2, 'ITEM GET! Ninjala']], beat='Games', vis='Pixel treasure chest opens, real game case rises with rays, ITEM GET! + credit tag'))
sc.append(S('tablet', 'tablet2', 26.93, 30.31, [('In 2020, she entered a Pokémon card illustration contest.', 27.1, 30.31)],
            'Tahun dua ribu dua puluh, dia ikut lomba ilustrasi kartu Pokémon.', 'glitch', .25, world={'year_at': .1, 'click': 2.5},
            sfx=[(0, 'glitch', .3), (0.12, 'flash', .45), (2.5, 'gdclick', .5)], keys=[[1.2, 'stylus sketching + 2020'], [2.9, 'SUBMIT clicked']], beat='Contest', vis='Drawing-tablet POV, stylus sketching, 2020 stamp, cursor clicks SUBMIT'))
sc.append(S('sheets', 'sheets', 30.31, 34.28, [('Out of 4,050 entries,', 30.45, 31.9), ("her Zacian won a Judge's" + NB + 'Award!', 31.9, 34.28)],
            "Dari empat ribu lima puluh karya, Zacian buatannya menang Judge's Award!", 'ink', .3, world={'count': [.2, 1.3], 'dark_at': 1.4, 'turn': 1.55, 'award': 3.3},
            sfx=[(0.05, 'whoosh2', .35)] + [(0.25 + i * .14, 'switch', .22) for i in range(8)] + [(1.4, 'impact', .3), (1.6, 'reveal', .4), (3.3, 'flash', .5)],
            keys=[[.9, 'entries + counter'], [2.4, 'Zacian turns'], [3.6, "JUDGE'S AWARD"]], beat='4,050 entries', vis="Entry sheets storm + counter to 4.050, all goes dark, one sheet turns into her Zacian, JUDGE'S AWARD stamp"))
sc.append(S('flyimp', 'flyimp', 34.28, 37.08, [('Her first card: Impidimp, in Brilliant' + NB + 'Stars.', 34.4, 37.08)], 'Kartu pertamanya, Impidimp di Brilliant Stars.', 'burst', .3,
            world={'lift_at': 1.35}, sfx=[(0.05, 'whoosh2', .4), (0.3, 'impact', .3), (1.35, 'swoosh', .3)], keys=[[.9, 'reversed fly-over + 1ST CARD'], [2.5, 'credit line lit']],
            beat='First card', vis='Reversed fly-over onto Impidimp, 1ST CARD, push to the Illus. Rianti Hidayat line with marker'))
sc.append(S('pika', 'pika2', 37.08, 43.43, [('30th Celebration has 30 Pikachu', 37.2, 39.0), ('by 30 illustrators.', 39.0, 40.9), ('No. 19?', 41.0, 42.25), ("Rianti's,", 42.3, 43.43)],
            'Di Thirtieth Celebration, ada tiga puluh Pikachu dari tiga puluh ilustrator. Nomor sembilan belas? Karya Rianti,', 'whip', .25,
            world={'stop': 3.84, 'flip': 4.85}, sfx=[(0.05, 'swoosh', .3)] + [(0.2 + i * .12 + i * i * .004, 'switch', .18) for i in range(22)] + [(3.84, 'ding', .3), (4.85, 'reveal', .4)],
            keys=[[1.2, 'ring of 30 slots'], [4.4, '19/30'], [5.2, 'flip to card'], [6.2, '19/30 mark']], beat='Pikachu 19/30', vis='3D ring of 30 numbered slots brakes on 19, flips into her Pikachu, push onto the 19/30 mark'))
sc.append(S('master', 'master2', 43.43, 46.28, [('in the same set as Ken' + NB + 'Sugimori and Atsuko' + NB + 'Nishida.', 43.6, 46.28)],
            'satu set bareng Ken Sugimori dan Atsuko Nishida.', 'zoom', .25, world={'a_at': .98, 'b_at': 2.19},
            sfx=[(0.05, 'whoosh2', .3), (0.3, 'uiclick', .25), (0.98, 'uiclick', .3), (2.19, 'uiclick', .3)], keys=[[1.4, 'master set + chips'], [2.6, 'all chips']], beat='Same set', vis='Master set of 30 pulls back into view, name chips'))
sc.append(S('volt', 'volt', 46.28, 49.9, [('Last month, her Electivire became', 46.45, 48.0), ('an Illustration Rare in Delta' + NB + 'Reign.', 48.0, 49.9)],
            'Bulan lalu, Electivire-nya jadi Illustration Rare di Delta Reign.', 'burst', .3,
            sfx=[(0.05, 'impact', .35), (0.1, 'whoosh2', .3), (1.32, 'flash', .4), (2.3, 'swoosh', .25), (2.95, 'whoosh2', .25)], keys=[[.6, 'glide + lightning'], [2.6, 'full card'], [3.4, 'set code']],
            beat='Electivire', vis='Macro glide across Electivire with crackling lightning, pull back, push to DLR 108/103'))
sc.append(S('dusk', 'desk', 49.9, 51.47, [('And that junior-high dream?', 50.1, 51.47)], 'Dan mimpi waktu SMP itu?', 'leak', .35, world={'dusk': True, 'foot': ['THE SAME DESK', 'THE JUNIOR-HIGH DREAM']},
            sfx=[(0.1, 'swoosh', .2)], keys=[[.8, 'desk at dusk']], beat='The dream', vis='Back to the desk at dusk, slow push'))
sc.append(S('credits', 'tvcredits', 51.47, 56.46, [('She helped design backgrounds for Eiyuden' + NB + 'Chronicle,', 51.6, 53.9), ("Suikoden's successor, by its own creator.", 53.95, 56.46)],
            'Dia ikut bikin konsep latar Eiyuden Chronicle, game penerus Suikoden dari pencipta aslinya.', 'focus', .35, world={'hl': [1.0, 1.7], 'chip_at': 3.0, 'quest_at': 4.0},
            sfx=[(1.0, 'swoosh', .2), (3.0, 'uiclick', .3), (4.0, 'ding', .3)], keys=[[1.4, 'credits + highlight'], [3.3, 'Murayama chip'], [4.7, 'QUEST COMPLETE']], beat='Eiyuden', vis='End-credits roll, her credit highlighted, Murayama chip, QUEST COMPLETE'))
sc.append(S('cabinet', 'shop', 56.46, 60.35, [("Rianti's cards are at Kard" + NB + 'Avenue.', 56.6, 58.8), ('Which one do you have?', 58.95, 60.35)],
            'Kartu-kartu Rianti ada di Kard Avenue. Kamu udah punya yang mana?', 'whip', .25, world={'q_at': 2.6},
            sfx=[(0.15, 'tap', .35), (0.45, 'tap', .35), (0.75, 'tap', .35), (1.05, 'tap', .35), (2.6, 'pop', .3), (2.7, 'pop', .3), (2.8, 'pop', .3), (2.9, 'pop', .3)],
            keys=[[1.6, 'cabinet filled'], [3.2, '? bubbles']], beat='At Kard Avenue', vis='Glass cabinet, 4 listings slide forward, ? bubbles'))
sc.append({'type': 'end_card', 'img': '23_follow_us_cta.jpg', 'dur': 3.87, 'vo': 'Follow Kard Avenue untuk cerita kartu lainnya, dan download aplikasinya sekarang.', 'caption': '', 'beat': 'End card', 'trans': 'leak', 'xfade_in': .3})
cfg = {'title': 'Rianti Hidayat — Coretan di Buku Tulis', 'assets_dir': 'assets', 'sfx_dir': 'sfx', 'logo': '07_kard_logo.png', 'caption_mode': 'chunks', 'chunk_words': 4,
       'highlight_words': [], 'forbidden_words': ['TGA'], 'sfx_gain': .6, 'sfx_style': 'soft', 'xfade': .2, 'stock_confirmed': True, 'ig_handle': '@kardavenue', 'open_decisions': [],
       'bokeh': [[250, 250, 250], [150, 150, 150], [210, 210, 210]], 'highlight_sfx_once': True,
       'camera': {'punch': .02, 'punch_t': .5, 'breathe': .006, 'drift': 2, 'base': 1.01, 'grade': {'sat': 1.08, 'contrast': 1.12}},
       'badge_sfx': 'shutter', 'cut_sfx': 'swoosh', 'caption_style': 'plain', 'caption_size': 50, 'bg_color': [[26, 26, 26], [10, 10, 10]], 'mono_ui': True,
       'slam_tint': [20, 20, 20], 'slam_color': [250, 250, 250], 'leak_color': [250, 250, 250], 'voiceover': 'vo.wav', 'voiceover_offset': 0, 'max_len': 75, 'caption_shadow': 'strong',
       'post_caption': 'Dulu ditegur guru karena gambar di kelas, sekarang gambarnya jadi kartu Pokémon 🇮🇩\n\nRianti Hidayat (@kiha_ki), ilustrator asal Bandung: Zelda: Breath of the Wild, Ninjala, Eiyuden Chronicle, dan kartu Pokémon dari Impidimp sampai Pikachu 19/30 di 30th Celebration.\n\nKartu-kartunya ada di @[Kard Avenue IG] · Download Kard Avenue di Google Play & App Store\n\n#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia',
       'scenes': sc}
json.dump(cfg, open('reel.json', 'w'), ensure_ascii=False, indent=1)
print(sum(s['dur'] for s in sc))
