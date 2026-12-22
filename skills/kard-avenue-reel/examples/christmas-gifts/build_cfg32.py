"""Video 32 - Christmas gifts. Times from vo_final_73s.wav (silencedetect + syllable map)."""
import json
END = 75.0
V = {
 '1a': ("Tukar kado Natal, budget seratus ribuan.", "Christmas gift swap, a 100K-ish budget.", 0.0, 2.49),
 '1b': ("Semua orang bawa tumbler.", "Everyone brings a tumbler.", 2.81, 3.92),
 '2a': ("Kamu?", "You?", 4.22, 4.61),
 '2b': ("Kamu bawa pack Chaos Rising versi Inggris, sekitar seratus ribuan.", "You bring an English Chaos Rising pack, around Rp100K-ish.", 5.09, 9.09),
 '3a': ("Begitu dibuka, satu ruangan langsung ngumpul.", "The moment it opens, the whole room gathers round.", 9.67, 11.95),
 '3b': ("Di set ini ada Mega Greninja ex Special Illustration Rare,", "This set has the Mega Greninja ex Special Illustration Rare,", 12.51, 15.09),
 '3c': ("harganya sekitar dua jutaan.", "worth around Rp2M.", 15.39, 16.88),
 '4a': ("Peluangnya kecil,", "The odds are small,", 17.36, 18.21),
 '4b': ("tapi momen bukanya bikin semua orang inget.", "but everyone remembers the moment it opens.", 18.51, 20.21),
 '5a': ("Kado kedua, buat pacar kamu.", "Gift two, for your partner.", 20.41, 22.36),
 '5b': ("Budget satu juta.", "Budget: 1M.", 22.67, 23.43),
 '6a': ("Dia nggak pernah bilang,", "They never say it,", 23.93, 24.83),
 '6b': ("tapi binder Pokémon SD-nya", "but their childhood Pokémon binder", 25.12, 26.5),
 '6c': ("masih di lemari.", "is still in the closet.", 26.55, 27.45),
 '7a': ("Pilihannya: box 30th Celebration Indonesia", "The choice: a 30th Celebration Indonesian box", 27.94, 30.34),
 '7b': ("buat dibuka bareng,", "to open together,", 30.63, 31.4),
 '7c': ("atau langsung Lugia klasik Aquapolis yang dicetak ulang", "or the classic Aquapolis Lugia, reprinted", 31.71, 34.0),
 '7d': ("dalam Bahasa Indonesia.", "in Bahasa Indonesia.", 34.05, 35.02),
 '7e': ("Dua-duanya sekitar satu juta.", "Both around 1M.", 35.51, 36.78),
 '8a': ("Kamu pilih Lugia.", "You pick Lugia.", 37.23, 38.02),
 '8b': ("Kartu dari masa kecilnya, sekarang dalam bahasanya sendiri.", "Their childhood card, now in their own language.", 38.52, 41.17),
 '9a': ("Kado terakhir, yang paling sering kamu lupa:", "The last gift, the one you always forget:", 41.66, 44.06),
 '9b': ("diri kamu sendiri.", "yourself.", 44.56, 45.24),
 '9c': ("Bonus akhir tahun cair,", "Year-end bonus is in.", 45.73, 46.86),
 '9d': ("budget sepuluh juta.", "Budget: 10M.", 47.16, 48.43),
 '10a': ("Beli box sebanyak-banyaknya,", "Buy as many boxes as you can,", 48.93, 50.21),
 '10b': ("atau satu kartu impian?", "or one dream card?", 50.52, 52.25),
 '11a': ("Umbreon ex Special Art Rare Jepang,", "Japanese Umbreon ex Special Art Rare,", 52.76, 54.66),
 '11b': ("ilustrasi Yashiro Nanaco.", "art by Yashiro Nanaco.", 54.97, 56.21),
 '11c': ("Di Kard Avenue sekitar tujuh sampai delapan juta.", "Around Rp7–8M on Kard Avenue.", 56.7, 58.9),
 '12a': ("Kartu yang dulu cuma kamu save di galeri HP,", "The card that used to live in your phone's gallery", 59.41, 61.46),
 '12b': ("sekarang kamu pegang sendiri.", "is finally in your hands.", 61.77, 62.7),
 '13a': ("Natal tinggal hitungan hari.", "Christmas is days away.", 63.2, 64.05),
 '13b': ("Kartu yang pasti, atau box yang penuh kejutan?", "A sure-thing card, or a box full of surprises?", 64.36, 66.90),
 '13c': ("Tulis pilihan kamu di komentar.", "Tell us your pick in the comments.", 67.39, 68.44),
 '14a': ("Semua kado tadi bisa kamu cari di aplikasi Kard Avenue.", "Every gift here is on the Kard Avenue app.", 68.94, 71.45),
 '14b': ("Follow juga, biar nggak ketinggalan.", "Follow us so you don't miss out.", 71.74, 73.29),
}
def pre(name, fn, keys, world=None, **k): return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world or {}, **k)
F1 = ('GIFT 01 · THE GIFT SWAP', 'BUDGET ~RP100K'); F2 = ('GIFT 02 · FOR YOUR PARTNER', 'BUDGET ~RP1 JUTA'); F3 = ('GIFT 03 · FOR YOU', 'BUDGET ~RP10 JUTA')
SC = [
 (0.0, pre('hook', 'hook', [[.5, 'ribbon pulls'], [1.6, 'gift swap']], sfx=[[.3, 'swoosh', .4], [.62, 'whoosh2', .45], [.66, 'flash', .3], [.2, 'uiclick', .3]]), ['1a']),
 (2.65, pre('tumblers', 'tumblers', [[1.2, 'tumbler x5']], trans='whip', xfade_in=.15, sfx=[[.05 + .19 * k, 'pop', .35] for k in range(5)]), ['1b']),
 (4.07, pre('you', 'you', [[.5, 'YOU?']], trans='zoom', xfade_in=.12, sfx=[[.02, 'impact', .4], [.05, 'switch', .3]]), ['2a']),
 (4.85, pre('unwrap', 'unwrap', [[.4, 'unwrap'], [2.6, 'Chaos Rising pack']], trans='whip', xfade_in=.15, sfx=[[.25, 'swoosh', .4], [.5, 'swoosh', .3], [.9, 'uiclick', .35], [2.3, 'pop', .35]]), ['2b']),
 (9.38, pre('rip', 'rip', [[.9, 'rip'], [2.2, 'room crowds in']], trans='zoom', xfade_in=.15, fx=dict(punch=[.75]), sfx=[[.7, 'whoosh2', .4], [.75, 'flash', .35], [1.45, 'pop', .3]]), ['3a']),
 (12.25, pre('gren', 'gren', [[1.4, 'Mega Greninja']], trans='burst', xfade_in=.3, fx=dict(punch=[.4]), sfx=[[.1, 'swoosh', .35], [.4, 'impact', .5], [.42, 'reveal', .35], [.5, 'uiclick', .3]]), ['3b']),
 (15.24, pre('gren2', 'gren2', [[2.2, 'phones + price']], trans='whip', xfade_in=.15, sfx=[[.25, 'uiclick', .3], [.6, 'shutter', .4], [1.2, 'uiclick', .35], [1.25, 'shutter', .4], [2.0, 'shutter', .4]]), ['3c']),
 (17.12, pre('odds', 'odds', [[1.3, 'one pack glows']], trans='glitch', xfade_in=.12, sfx=[[.02, 'glitch', .3], [.45, 'ding', .35]]), ['4a']),
 (18.36, pre('moment', 'moment', [[.9, 'polaroid']], trans='zoom', xfade_in=.12, sfx=[[.0, 'shutter', .5], [.3, 'drop', .3]]), ['4b']),
 (20.28, pre('chap2', 'chap', [[1.5, 'gift 02']], dict(num='02', l1='FOR YOUR PARTNER', l2='GIFT 02 OF 03', paper='green', box=[.80, .12, .12], rib=[.95, .74, .26], foot=F2),
      trans='page', xfade_in=.25, fx=dict(punch=[.3]), sfx=[[.3, 'pop', .45], [.32, 'hiihuu', .3], [.45, 'uiclick', .3]]), ['5a']),
 (22.52, pre('wallet', 'wallet', [[.7, 'budget 1 juta']], dict(txt='BUDGET ~RP1 JUTA', foot=F2), trans='whip', xfade_in=.12, fx=dict(punch=[.08]), sfx=[[.08, 'coin', .45]]), ['5b']),
 (23.68, pre('thought', 'thought', [[.6, 'never said'], [1.9, 'childhood binder']], trans='zoom', xfade_in=.15, sfx=[[.25, 'pop', .25], [.45, 'pop', .25], [.6, 'pop', .3], [1.15, 'uiclick', .3]]), ['6a', '6b']),
 (26.45, pre('closet', 'closet', [[1.0, 'wardrobe opens']], trans='whip', xfade_in=.12, sfx=[[.05, 'metal_whoosh', .35], [.35, 'ding', .3]]), ['6c']),
 (27.69, pre('boxA', 'boxA', [[1.6, 'option A box']], trans='zoom', xfade_in=.15, sfx=[[.05, 'whoosh2', .35], [.25, 'uiclick', .35]]), ['7a']),
 (30.48, pre('together', 'together', [[1.0, 'open together']], trans='whip', xfade_in=.12, sfx=[[.1, 'uiclick', .3], [.3, 'reveal', .25]]), ['7b']),
 (31.55, pre('lugia', 'lugia', [[.8, 'Lugia rises'], [2.2, 'reprinted']], trans='ink', xfade_in=.25, sfx=[[.05, 'whoosh2', .35], [.45, 'uiclick', .35], [1.7, 'uiclick', .3]]), ['7c']),
 (33.95, pre('idtext', 'idtext', [[1.4, 'Bahasa stamp']], trans='zoom', xfade_in=.15, sfx=[[.45, 'flash', .4], [.47, 'impact', .35]]), ['7d']),
 (35.27, pre('scale', 'scale', [[1.3, 'scale balanced']], trans='whip', xfade_in=.12, sfx=[[.05, 'drop', .3], [.35, 'uiclick', .3], [.47, 'uiclick', .3]]), ['7e']),
 (37.0, pre('pick', 'pick', [[1.2, 'your pick']], trans='glitch', xfade_in=.12, fx=dict(punch=[.5]), sfx=[[.45, 'tap', .45], [.5, 'reveal', .3], [.62, 'flash', .4]]), ['8a']),
 (38.27, pre('gift2', 'gift2', [[2.2, 'Lugia + binder']], trans='zoom', xfade_in=.15, sfx=[[.1, 'swoosh', .3], [1.3, 'uiclick', .35]]), ['8b']),
 (41.41, pre('chap3', 'alone', [[2.0, 'alone']], dict(), trans='iris', xfade_in=.3, sfx=[[.35, 'uiclick', .25]]), ['9a']),
 (44.31, pre('tome', 'tome', [[1.1, 'TO: YOU']], trans='whip', xfade_in=.12, sfx=[[.1, 'swoosh', .35], [.3, 'ding', .4], [.5, 'pop', .3]]), ['9b']),
 (45.48, pre('bonus', 'bonus', [[.9, 'bonus notif']], trans='zoom', xfade_in=.12, sfx=[[.1, 'notify', .45], [.45, 'notify', .4]]), ['9c']),
 (47.0, pre('budget10', 'budget10', [[1.2, '10 juta']], trans='whip', xfade_in=.12, fx=dict(punch=[.75]), sfx=[[.05 + k * .07, 'switch', .2] for k in range(10)] + [[.75, 'coin', .45], [.77, 'impact', .35]]), ['9d']),
 (48.68, pre('tower', 'tower', [[1.5, 'box tower']], trans='glitch', xfade_in=.12, sfx=[[.05 + .22 * k, 'drop', .4] for k in range(4)] + [[.9, 'uiclick', .3]]), ['10a']),
 (50.36, pre('one', 'one', [[1.2, 'one dream card']], trans='iris', xfade_in=.2, sfx=[[.05, 'switch', .35], [.2, 'reveal', .3]]), ['10b']),
 (52.5, pre('umb', 'umb', [[1.6, 'Umbreon']], trans='burst', xfade_in=.3, fx=dict(punch=[.45]), sfx=[[.05, 'whoosh2', .35], [.45, 'impact', .5], [.47, 'reveal', .35], [.5, 'uiclick', .3]]), ['11a']),
 (54.82, pre('nanaco', 'nanaco', [[1.5, 'art macro']], trans='zoom', xfade_in=.15, sfx=[[.1, 'swoosh', .3], [.25, 'uiclick', .3]]), ['11b']),
 (56.45, pre('price', 'price', [[1.2, 'price tag']], trans='whip', xfade_in=.12, sfx=[[.15, 'swoosh', .3], [.3, 'tap', .35]]), ['11c']),
 (59.15, pre('gallery', 'gallery', [[1.6, 'saved gallery']], trans='zoom', xfade_in=.15, sfx=[[.2, 'mclick', .35], [1.0, 'mclick', .3], [1.8, 'mclick', .3]]), ['12a']),
 (61.6, pre('hold', 'hold', [[1.6, 'in your hands']], trans='burst', xfade_in=.3, sfx=[[.02, 'reveal', .4], [.9, 'uiclick', .3]]), ['12b']),
 (62.95, pre('days', 'days', [[1.0, 'snow globe']], trans='whip', xfade_in=.15, sfx=[[.05, 'hiihuu', .3], [.15, 'ding', .3]]), ['13a']),
 (64.2, pre('vs', 'vs', [[.8, 'card?'], [2.1, 'box?']], trans='glitch', xfade_in=.12, sfx=[[.05, 'whoosh2', .35], [.3, 'impact', .45], [1.2, 'whoosh2', .35], [1.45, 'impact', .45]]), ['13b']),
 (67.15, pre('comment', 'comment', [[2.4, 'comments']], trans='zoom', xfade_in=.15, sfx=[[.15 + .42 * k, 'notify', .3] for k in range(5)]), ['13c']),
 (68.69, pre('app', 'app', [[1.6, 'app listings']], trans='whip', xfade_in=.15, sfx=[[.25, 'pop', .3], [.55, 'pop', .3], [.85, 'pop', .3]]), ['14a']),
 (71.6, dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['14b']),
]
ROM = ['chap2', 'wallet', 'thought', 'closet', 'boxA', 'together', 'lugia', 'idtext', 'scale', 'pick', 'gift2']
for st, sc, keys in SC:
    nm = sc.get('frames', '').split('w_')[-1]
    if nm in ROM: sc['world']['mood'] = 'romance'
    if nm == 'chap3': sc['world_fn'] = 'alone'; sc['world'] = dict(mood='lonely'); sc['keys'] = [[2.0, 'alone']]
    if nm == 'tome': sc['world']['mood'] = 'lonely'; sc['world']['mood_k'] = [.15, .7]
    if sc.get('world_fn') == 'chap' and 'box' in sc['world']:
        sc['world']['box'] = [float(v) for v in (sc['world']['box'] if not hasattr(sc['world']['box'], 'tolist') else sc['world']['box'].tolist())]
        sc['world']['rib'] = [float(v) for v in (sc['world']['rib'] if not hasattr(sc['world']['rib'], 'tolist') else sc['world']['rib'].tolist())]
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.6, sfx_style='soft', xfade=.2, stock_confirmed=False, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.04, 'contrast': 1.04}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=76, caption_shadow='strong', voiceover='vo_final_73s.wav',
            title='Video 32 — Christmas gifts: three gifts, three people')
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
cfg['post_caption'] = ("Tiga kado Natal, tiga orang, tiga budget 🎁\n\n"
    "Tukar kado ~100rb: pack Chaos Rising (siapa tahu Mega Greninja ex SIR keluar). Buat pacar ~1jt: box 30th Celebration Indonesia atau Lugia klasik Aquapolis versi Bahasa Indonesia. "
    "Buat diri sendiri ~10jt: Umbreon ex SAR Jepang karya Yashiro Nanaco.\n\n"
    "Kamu tim kartu atau tim box? Tulis di komen!\n\nSemua ada di aplikasi Kard Avenue. Download di Google Play & App Store\n\n"
    "#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia #pokemoncards #kadonatal #natal")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SC[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']), '|', sc['caption'][:60])
