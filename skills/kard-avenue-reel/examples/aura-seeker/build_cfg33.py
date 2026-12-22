"""Video 33 - Aura Seeker most-wanted. Times from vo_final.wav (silencedetect + syllable-peak map)."""
import json
END = 75.0
V = {
 '1a': ("Bayangin.", "Picture this.", .14, .73),
 '1b': ("Kamu sobek pack Aura Seeker,", "You tear open an Aura Seeker pack,", .93, 2.48),
 '1c': ("geser kartu satu-satu...", "slide through the cards one by one...", 2.68, 3.67),
 '1d': ("dan yang keluar, kartu yang digambar sama pencipta Hokuto no Ken.", "and out comes a card drawn by the creator of Fist of the North Star.", 3.88, 7.19),
 '1e': ("Tangan gemeteran, langsung pamer ke grup.", "Hands shaking, you post it in the group chat.", 7.38, 9.34),
 '2a': ("Terus satu temen bales:", "Then one friend replies:", 9.72, 10.71),
 '2b': ('"Kalau aku sih, lebih pengen yang satunya."', '"Honestly, I\'d rather have the other one."', 10.92, 12.96),
 '3a': ('Jujur, kamu juga pasti punya satu kartu "yang satunya" itu.', 'Be honest, you have an "other one" too.', 13.37, 16.87),
 '3b': ("Kartu yang terus kamu cari.", "The card you keep hunting for.", 17.09, 18.28),
 '4a': ("Set ini namanya Aura Seeker, si pemburu aura.", "This set is called Aura Seeker, the aura hunter.", 18.66, 20.93),
 '4b': ("Lima kartu paling dicarinya punya aura masing-masing.", "Its five most-wanted cards each have their own aura.", 21.11, 23.29),
 '5a': ("Mega Absol Z ex.", "Mega Absol Z ex.", 23.59, 25.18),
 '5b': ("Auranya dingin dan misterius.", "Its aura: cold and mysterious.", 25.36, 27.27),
 '5c': ("Surai merah, tatapan tajam.", "Red mane, sharp stare.", 27.45, 29.19),
 '6a': ("Mega Garchomp Z ex.", "Mega Garchomp Z ex.", 29.49, 30.86),
 '6b': ("Auranya kecepatan, persis Garchomp-nya Cynthia yang bikin trauma.", "Its aura is speed, just like Cynthia's Garchomp that traumatized us all.", 30.99, 33.92),
 '7a': ("Mega Lucario Z ex Mega Ultra Rare.", "Mega Lucario Z ex Mega Ultra Rare.", 34.21, 36.75),
 '7b': ("Auranya mewah. Full emas, satu-satunya.", "Its aura: luxury. Full gold, the only one.", 36.95, 39.48),
 '8a': ("Kartu Hokuto no Ken tadi? Posisi dua.", "The Fist of the North Star card? Number two.", 39.76, 41.54),
 '8b': ("Crasher Wake's Fervor, karya Tetsuo Hara.", "Crasher Wake's Fervor, by Tetsuo Hara.", 41.83, 43.93),
 '8c': ("Auranya semangat membara, tinjunya kayak mau nembus kartu.", "Its aura: burning spirit, the fist looks ready to punch through the card.", 44.26, 47.53),
 '9a': ('Dan juaranya, kartu "yang satunya" itu.', 'And the winner is that "other one".', 47.82, 50.30),
 '9b': ("Mega Lucario Z ex Special Art Rare karya REND.", "Mega Lucario Z ex Special Art Rare by REND.", 50.51, 53.68),
 '9c': ("Lucario lagi muter, batu beterbangan, udaranya sampai bergetar.", "Lucario mid-spin, rocks flying, the air itself shaking.", 53.89, 56.82),
 '9c1': ("Lucario lagi muter,", "Lucario mid-spin,", 53.89, 54.87),
 '9c2': ("batu beterbangan,", "rocks flying,", 55.08, 55.84),
 '9c3': ("udaranya sampai bergetar.", "the air itself shaking.", 56.06, 56.82),
 '9d': ("Ini bukan pose, ini satu detik sebelum pukulan.", "Not a pose: one second before the punch.", 56.96, 59.66),
 '10a': ("Kenapa bukan yang emas?", "Why not the gold one?", 59.86, 60.85),
 '10b': ("Karena kolektor nggak cuma nyari yang langka.", "Because collectors don't just hunt for rare.", 61.05, 62.67),
 '10c': ("Mereka nyari kartu yang auranya bikin mereka bilang: aku harus punya ini!", "They hunt for the card whose aura makes them say: I have to have this!", 62.90, 66.35),
 '11a': ("Kamu pasti tahu rasanya.", "You know the feeling.", 66.64, 67.63),
 '11b': ("Satu kartu, kepikiran berhari-hari.", "One card, stuck in your head for days.", 67.84, 69.66),
 '12a': ("Kamu suka cerita kaya gini?", "Like stories like this?", 69.94, 70.90),
 '12b': ("Follow Kard Avenue biar nggak ketinggalan cerita kartu lainnya!", "Follow Kard Avenue for more card stories!", 71.12, 73.88),
}
def pre(name, fn, keys, world=None, **k): return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world or {}, **k)
C_ABS = [.95, .18, .32]; C_CHO = [1., .45, .12]
SC = [
 (0.0, pre('hook', 'hook', [[1.6, 'pack tears']], sfx=[[.1, 'metal_whoosh', .3], [.95, 'swoosh', .45], [1.5, 'whoosh2', .3], [1.95, 'drop', .25]]), ['1a', '1b']),
 (2.58, pre('fan', 'fan', [[.7, 'slide cards']], trans='whip', xfade_in=0, sfx=[[.05 + .17 * k, 'tap', .3] for k in range(6)]), ['1c']),
 (3.78, pre('reveal', 'reveal', [[.4, 'flip'], [2.6, 'Crasher Wake aura']], trans='zoom', xfade_in=.12, sfx=[[.2, 'swoosh', .4], [.72, 'impact', .5], [.75, 'reveal', .4], [1.75, 'uiclick', .3]]), ['1d']),
 (7.25, pre('chat', 'chat', [[1.4, 'posted in group']], trans='whip', xfade_in=.15, sfx=[[1.12, 'shutter', .45], [1.62, 'sent', .4], [1.95, 'pop', .3]]), ['1e']),
 (9.55, pre('reply', 'reply', [[.7, 'notification'], [2.4, '"yang satunya"']], trans='zoom', xfade_in=.12, sfx=[[1.3, 'notify', .45], [1.8, 'tap', .35], [2.05, 'pop', .3], [2.2, 'pop', .25]]), ['2a', '2b']),
 (13.2, pre('mystery', 'mystery', [[2.0, 'shoji silhouette']], trans='ink', xfade_in=.25, sfx=[[.1, 'metal_whoosh', .3], [.5, 'uiclick', .3]]), ['3a']),
 (17.0, pre('hall', 'hall', [[1.0, 'lantern hall']], trans='whip', xfade_in=.12, sfx=[[.05, 'whoosh2', .35]]), ['3b']),
 (18.5, pre('title', 'title', [[1.2, 'AURA SEEKER']], trans='zoom', xfade_in=.15, sfx=[[.15, 'swoosh', .4], [.3, 'uiclick', .35], [.4, 'ding', .3]]), ['4a']),
 (21.0, pre('five', 'five', [[2.0, 'five auras']], trans='glitch', xfade_in=.12, sfx=[[.25 + .3 * k, 'switch', .35] for k in range(5)]), ['4b']),
 (23.45, pre('absol_r', 'rank', [[1.0, '#5 Absol']], dict(card='absol', n=5, col=C_ABS, entry='rise'), trans='burst', xfade_in=.3, sfx=[[.1, 'whoosh2', .4], [.25, 'impact', .45], [.45, 'flash', .35]]), ['5a']),
 (25.25, pre('absol_a', 'absol_aura', [[1.2, 'crimson mist']], trans='whip', xfade_in=.15, sfx=[[.1, 'metal_whoosh', .3], [.2, 'swoosh', .3]]), ['5b']),
 (27.35, pre('absol_m', 'absol_stare', [[.5, 'red mane'], [1.6, 'sharp stare']], trans='zoom', xfade_in=.15, sfx=[[.05, 'swoosh', .35], [1.0, 'whoosh2', .3], [1.23, 'whoosh2', .3], [1.47, 'impact', .35], [1.6, 'ding', .3]]), ['5c']),
 (29.35, pre('chomp_r', 'rank', [[.9, '#4 Garchomp']], dict(card='chomp', n=4, col=C_CHO, entry='zip'), trans='whip', xfade_in=.12, sfx=[[.02, 'whoosh2', .45], [.25, 'impact', .45], [.45, 'flash', .35]]), ['6a']),
 (30.95, pre('chomp_f', 'chomp_fly', [[1.5, 'speed']], trans='whip', xfade_in=.12, sfx=[[.05, 'metal_whoosh', .4], [.35, 'swoosh', .35], [.95, 'whoosh2', .4], [1.6, 'swoosh', .35], [2.25, 'impact', .5]]), ['6b']),
 (34.05, pre('gold', 'gold', [[1.4, '#3 gold']], trans='iris', xfade_in=.2, sfx=[[.1, 'reveal', .35], [.55, 'impact', .4], [.75, 'flash', .35], [1.2, 'coin', .3]]), ['7a']),
 (36.85, pre('gold_o', 'gold_only', [[2.0, 'only gold']], trans='zoom', xfade_in=.15, sfx=[[.12, 'switch', .35], [.38, 'switch', .35], [.9, 'ding', .3]]), ['7b']),
 (39.6, pre('wake_r', 'wake_rank', [[1.5, '#2 Crasher Wake']], trans='glitch', xfade_in=.12, sfx=[[.02, 'glitch', .3], [.1, 'whoosh2', .35], [1.05, 'impact', .5], [1.25, 'flash', .35]]), ['8a']),
 (41.7, pre('wake_n', 'wake_name', [[1.4, 'Tetsuo Hara']], trans='whip', xfade_in=.12, sfx=[[.0, 'swoosh', .35], [.12, 'swoosh', .3], [.3, 'impact', .35], [.9, 'reveal', .35]]), ['8b']),
 (44.1, pre('wake_p', 'wake_punch', [[2.0, 'fist breaks out']], trans='zoom', xfade_in=.15, sfx=[[.4, 'fire_long', .25], [2.18, 'bonecrack', .45], [2.2, 'impact', .55]]), ['8c']),
 (47.65, pre('open', 'open', [[2.1, 'shoji opens']], trans='ink', xfade_in=.25, sfx=[[.9, 'metal_whoosh', .4], [1.6, 'reveal', .45]]), ['9a']),
 (50.4, pre('sar', 'warp', [[0.72, '#1 aura'], [3.02, 'REND']], dict(fn='sar', od=2.35), trans='burst', xfade_in=.3, sfx=[[0.07, 'impact', .55], [0.22, 'flash', .35], [0.5, 'flash', .3], [2.8, 'uiclick', .35]]), ['9b']),
 (53.78, pre('sar_spin', 'warp', [[0.65, 'muter']], dict(fn='sar_spin', od=1.1), trans='zoom', xfade_in=.15, sfx=[[0.05, 'swoosh', .4], [0.49, 'whoosh2', .3]]), ['9c1']),
 (54.98, pre('sar_rocks', 'warp', [[0.52, 'batu']], dict(fn='sar_rocks', od=1.15), trans='whip', xfade_in=.12, sfx=[[0.04, 'metal_whoosh', .35], [0.26, 'bonecrack', .25]]), ['9c2']),
 (55.98, pre('sar_air', 'warp', [[0.46, 'bergetar']], dict(fn='sar_air', od=1.0), trans='zoom', xfade_in=.12, sfx=[[0.05, 'reveal', .3]]), ['9c3']),
 (56.9, pre('freeze', 'warp', [[0.65, 'not a pose'], [1.68, '1 DETIK']], dict(fn='freeze', od=2.2), trans='whip', xfade_in=.12, sfx=[[0.19, 'switch', .35], [1.23, 'tap', .35], [2.24, 'bonecrack', .4], [2.27, 'impact', .6]]), ['9d']),
 (59.75, pre('why', 'warp', [[0.77, 'gold vs SAR']], dict(fn='why', od=1.55), trans='glitch', xfade_in=.12, sfx=[[0.12, 'pop', .35], [0.48, 'reveal', .3]]), ['10a']),
 (60.95, pre('collect', 'warp', [[0.61, 'gold in vault'], [1.64, 'focus to SAR']], dict(fn='collect', od=3.05), trans='whip', xfade_in=.15, sfx=[[0.12, 'swoosh', .3], [0.82, 'flash', .35], [1.3, 'metal_whoosh', .3]]), ['10b']),
 (62.8, pre('must', 'must', [[2.9, 'AKU HARUS PUNYA INI']], trans='zoom', xfade_in=.15, sfx=[[.1, 'reveal', .3], [2.39, 'uiclick', .35]]), ['10c']),
 (66.5, pre('night', 'night', [[.8, 'phone at night']], trans='zoom', xfade_in=.2, sfx=[]), ['11a']),
 (67.75, pre('days', 'days', [[1.4, 'days crossed off']], trans='zoom', xfade_in=.2, sfx=[[.25, 'whoosh2', .2], [1.25, 'whoosh2', .2]]), ['11b']),
 (69.8, pre('cta', 'cta', [[.8, 'five cards']], trans='zoom', xfade_in=.12, sfx=[[.05, 'whoosh2', .3], [.6, 'swoosh', .25]]), ['12a']),
 (71.0, dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['12b']),
]
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=False, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.04, 'contrast': 1.04}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=76, caption_shadow='strong', voiceover='vo_final.wav',
            title='Video 33 — Aura Seeker: the 5 most-wanted cards')
out = []
for k, (st, sc, keys) in enumerate(SC):
    en = SC[k + 1][0] if k + 1 < len(SC) else END; sc['dur'] = round(en - st, 3)
    L = [V[x] for x in keys]; sc['beat'] = f'Shot {k + 1}'
    sc['vo'] = ' '.join(l[0] for l in L); sc['caption'] = ' '.join(l[1] for l in L)
    g = [[l[1], round(max(0, l[2] - st), 2), round(min(sc['dur'], l[3] - st + .15), 2)] for l in L]
    sc['vo_window'] = [round(max(0, L[0][2] - st), 2), round(min(sc['dur'], L[-1][3] - st), 2)]
    if len(g) > 1: sc['caption_groups'] = g
    if 'keys' in sc: sc['keys'] = [[min(kk[0], round(sc['dur'] - .25, 2)), kk[1]] for kk in sc['keys']]
    out.append(sc)
cfg = dict(base); cfg['scenes'] = out
cfg['post_caption'] = ("Lima kartu Aura Seeker yang paling dicari, dan aura masing-masing 🔥\n\n"
    "Mega Absol Z ex SAR, Mega Garchomp Z ex SAR, Mega Lucario Z ex MUR, Crasher Wake's Fervor SAR karya Tetsuo Hara, "
    "dan juaranya Mega Lucario Z ex SAR karya REND.\n\nKartu \"yang satunya\" kamu yang mana?\n\n"
    "Download Kard Avenue di Google Play & App Store\n\n"
    "#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia #pokemoncards #auraseeker #megalucario")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:60])
