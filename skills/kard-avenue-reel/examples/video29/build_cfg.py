"""build_cfg.py - Video 29 Kazuki Minami: shots timed to the tightened VO (timeline.json)."""
import json
T = json.load(open('timeline.json')); L = {l[4]: l for l in T['lines']}; Q = T['cue']; END = round(T['total'], 3)
s = lambda k: L[k][0]; e = lambda k: L[k][1]
S = lambda k: round(L[k][0] - .14, 3)
def pre(name, fn, keys, world, **k): return dict(type='prerender', frames='../w_' + name, world_fn=fn, keys=keys, world=world, **k)
r = lambda x: round(x, 2)
SH = [
 (0.0, pre('binder', 'hookC', [[.4, 'desk POV: speed sketch'], [1.2, 'doodle yawns'], [1.6, 'colour wipe'], [2.3, 'phone ping'], [2.9, 'flip to hidden card'], [3.6, 'binder + MOST WANTED?']],
     dict(ci=r(Q['gambar_iseng']), ck=r(Q['jadi_kartu']), cp=r(Q['paling'])), trans='zoom', xfade_in=.18,
     sfx=[[.3, 'whoosh2', .35], [.85, 'drop', .35], [1.5, 'tap', .35], [r(Q['paling'] - S('h2')), 'uiclick', .4]]), ['h2']),
 (S('l2'), pre('minami', 'minami', [[.3, 'winners photo, noir spot'], [1.6, 'KAZUKI MINAMI']], dict(), trans='glitch', xfade_in=.15,
     sfx=[[0, 'glitch', .3], [.5, 'shutter', .35]]), ['l2']),
 (S('l3a'), pre('entry', 'entry', [[.4, '2024 + entry card'], [1.6, 'FIRST TIME stamp']], dict(first_at=r(Q['pertama'] - S('l3a') + .35)), trans='whip', xfade_in=.2,
     sfx=[[.05, 'whoosh2', .35], [r(Q['pertama'] - S('l3a') + .35), 'flash', .5], [r(Q['pertama'] - S('l3a') + .37), 'impact', .35]]), ['l3a']),
 (S('l3b'), pre('blank', 'notes', [[.25, 'BOOM: DRAGON?'], [.55, 'BOOM: BATTLE?'], [.95, 'cha-chaa'], [1.6, '??? note']], dict(q_at=r(Q['nggaktahu'] - S('l3b'))), trans='page', xfade_in=.25,
     sfx=[[.2, 'drop', .3], [.5, 'drop', .3], [.85, 'drop', .3], [r(Q['nggaktahu'] - S('l3b')), 'pop', .35]]), ['l3b']),
 (S('l4'), pre('art', 'par', [[.3, 'medium close, pan left'], [2.2, 'pan, parallax forest'], [4.0, 'pan right: ear scratch']], dict(tag_at=.9), trans='leak', xfade_in=.3,
     sfx=[[.1, 'whoosh2', .3], [r(Q['garuk'] - S('l4')), 'swoosh', .3]]), ['l4']),
 (S('l5'), pre('pcard', 'hero', [[.5, 'card in front of its own artwork'], [2.6, 'light sweep, pollen']],
     dict(img='pika_promo.png', foot=['PIKACHU · SVP 214', 'ILLUSTRATION CONTEST 2024 PROMO']), trans='focus', xfade_in=.25, sfx=[[.1, 'reveal', .3]]), ['l5']),
 (S('l6'), pre('frames', 'map', [[.6, 'cartoon world map, pins pop'], [1.8, 'entries fly to Japan'], [3.2, '10.000+ ENTRIES']], dict(counter=[r(Q['lebih'] - S('l6')), r(Q['lebih'] - S('l6') + 1.8)]),
     trans='zoom', xfade_in=.2, sfx=[[.05, 'whoosh2', .4]] + [[r(Q['lebih'] - S('l6') + k * .18), 'switch', .3] for k in range(10)]), ['l6']),
 (S('l7'), pre('fdive', 'fdive', [[.6, 'dive to one frame'], [2.2, 'starburst + GRAND PRIZE'], [2.9, 'contest stamp, confetti, sparkles']], dict(win_at=r(Q['menang'] - S('l7'))), trans='burst', xfade_in=.3,
     sfx=[[.1, 'swoosh', .35], [r(Q['menang'] - S('l7')), 'flash', .6], [r(Q['menang'] - S('l7') + .02), 'impact', .5]]), ['l7']),
 (S('l8'), pre('quote', 'minami', [[.5, 'winners photo'], [2.0, 'spot: Minami + trophy']],
     dict(path=[[0, 520, 600, 1083, 0], [2.7, 600, 520, 900, 0]], name='', spot=[640, 420, 300, 460], foot=['KAZUKI MINAMI · GRAND PRIZE', 'SOURCE: OFFICIAL CONTEST RESULTS']),
     trans='whip', xfade_in=.2, sfx=[[.1, 'shutter', .3]]), ['l8']),
 (S('l9'), pre('feed', 'feed', [[.6, 'comment 1'], [2.4, 'spam flood starts'], [3.9, 'feed buried in comments']], dict(at=[.3, r(Q['masa'] - S('l9') - .2), 9]), trans='glitch', xfade_in=.15,
     sfx=[[.3, 'uiclick', .4], [r(Q['masa'] - S('l9') - .2), 'uiclick', .4]]), ['l9']),
 (S('l10a'), pre('reply', 'reply', [[1.0, 'reply typing'], [2.3, 'erased'], [3.6, 'hidden card spins in']],
     dict(card_at=r(Q['dia_balas'] - S('l10a'))), trans='zoom', xfade_in=.18,
     sfx=[[.3 + k * .09, 'tap', .15] for k in range(10)] + [[r(Q['dia_balas'] - S('l10a') - .1), 'glitch', .4], [r(Q['dia_balas'] - S('l10a') + .1), 'whoosh2', .4]]), ['l10a', 'l10b']),
 (S('l11a'), pre('reveal', 'dragon', [[.35, 'storm: lightning shows the dragon'], [1.1, 'card bursts out of the storm'], [2.6, 'energy vortex, embers']],
     dict(), trans='burst', xfade_in=.3,
     sfx=[[0, 'switch', .35], [.25, 'switch', .35], [.75, 'flash', .6], [.77, 'impact', .55], [r(Q['special'] - S('l11a')), 'uiclick', .4]]), ['l11a']),
 (S('l11b'), pre('chase', 'chase2', [[.56, 'lightning, energy serpent'], [1.4, '#1 CHASE']], dict(), trans='zoom', xfade_in=.18,
     sfx=[[.05 + k * .05, 'pop', .2] for k in range(5)] + [[.9, 'ding', .3]]), ['l11b']),
 (S('l12'), pre('dsplit', 'scenery', [[.6, 'sunny garden: 2024 Pikachu'], [2.6, 'storm sky: 2026 Rayquaza']], dict(b_at=r(Q['ke_naga'] - S('l12'))), trans='whip', xfade_in=.2,
     sfx=[[.05, 'swoosh', .3], [r(Q['ke_naga'] - S('l12')), 'whoosh2', .4]]), ['l12']),
 (S('l13'), pre('macro', 'macro', [[.6, 'macro glide over Rayquaza'], [2.4, 'Pikachu art']], dict(swap=r(Q['pokemon_hidup'] - S('l13'))), trans='leak', xfade_in=.3,
     sfx=[[.1, 'whoosh2', .25]]), ['l13']),
 (S('l14a'), pre('vault', 'vault', [[.9, 'card rises out of the box'], [3.6, 'card leaves, close-up on box'], [4.6, 'READY AT KARD AVENUE']], dict(box_at=r(s('l14b') - S('l14a'))), trans='zoom', xfade_in=.2,
     sfx=[[.1, 'reveal', .35], [r(s('l14b') - S('l14a')), 'ding', .35]]), ['l14a', 'l14b']),
 (S('l15'), pre('promo', 'hero', [[.5, 'Pikachu 242/SV-P (JP)'], [2.0, 'PRE-ORDER']], dict(img='pika_jp242.png', h=[1050, 1130], yaw=[-.25, .08], sweep=[.3, 1.5], drift=[-40, 10], chip_at=r(Q['bisa'] - S('l15')), chip_txt='PRE-ORDER', foot=['PIKACHU 242/SV-P (JP)', 'ILLUSTRATION CONTEST 2024 PROMO']), trans='whip', xfade_in=.2,
     sfx=[[.1, 'swoosh', .3], [r(Q['bisa'] - S('l15')), 'uiclick', .4]]), ['l15']),
 (S('l16'), dict(type='end_card', img='23_follow_us_cta.jpg', punch=.4), ['l16']),
]
base = dict(assets_dir='assets', sfx_dir='sfx', logo='07_kard_logo.png', caption_mode='chunks', chunk_words=4, highlight_words=[], forbidden_words=['TGA'],
            sfx_gain=.8, sfx_style='soft', xfade=.2, stock_confirmed=True, ig_handle='@kardavenue', open_decisions=[], bokeh=[[250, 250, 250], [150, 150, 150], [210, 210, 210]],
            highlight_sfx_once=True, camera={'punch': .02, 'punch_t': .5, 'breathe': .008, 'drift': 3, 'base': 1.01, 'grade': {'sat': 1.06, 'contrast': 1.06}},
            badge_sfx='shutter', cut_sfx='swoosh', caption_style='plain', caption_size=50, bg_color=[[26, 26, 26], [10, 10, 10]], mono_ui=True, slam_tint=[20, 20, 20],
            slam_color=[250, 250, 250], leak_color=[250, 250, 250], voiceover_offset=0, max_len=75, caption_shadow='strong', voiceover='vo.wav',
            title='Video 29 — Kazuki Minami: from a doodle to the #1 chase card')
out = []
for k, (st, sc, keys) in enumerate(SH):
    en = SH[k + 1][0] if k + 1 < len(SH) else END; sc['dur'] = round(en - st, 3)
    lines = [L[x] for x in keys]
    sc['vo'] = ' '.join(l[2] for l in lines); sc['caption'] = ' '.join(l[3] for l in lines)
    g = [[l[3], round(max(0, l[0] - st), 2), round(min(sc['dur'], l[1] - st + .15), 2)] for l in lines]
    sc['vo_window'] = [round(max(0, lines[0][0] - st), 2), round(min(sc['dur'], lines[-1][1] - st), 2)]
    if len(g) > 1: sc['caption_groups'] = g
    sc['beat'] = f'Shot {k + 1}'; out.append(sc)
sc = out[0]; st = SH[0][0]
sc['caption_groups'] = [['Imagine…', round(s('h2') - st, 2), round(Q['gambar_iseng'] - st, 2)],
                        ['your doodle becoming a Pokémon card', round(Q['gambar_iseng'] - st, 2), round(Q['paling'] - st, 2)],
                        ['one of the most wanted this year.', round(Q['paling'] - st, 2), round(min(sc['dur'], e('h2') - st + .15), 2)]]
sc['caption'] = 'Imagine… your doodle becoming a Pokémon card, one of the most wanted this year.'
# ---- sound map: a sound for every movement (user's pack only)
def rel(k, sh): return round(Q[k] - SH[sh][0], 2)
def ser(name, t0, step, n, v): return [[round(t0 + i * step, 2), name, v] for i in range(n)]
W_ = {x['frames'].split('w_')[1]: x for x in out if x['type'] == 'prerender'}
def wv(n, k, d=0): return W_[n]['world'].get(k, d)
CI, CK, CP = wv('binder', 'ci'), wv('binder', 'ck'), wv('binder', 'cp')
SFX = {
 'binder': [[0, 'pop', .4], [.05, 'whoosh2', .2], [.3, 'gdclick', .3], [.55, 'bit8', .3], [.8, 'gdclick', .3], [CI, 'pop', .4], [CI + .2, 'pop', .3], [CI + .4, 'reveal', .35], [CK - .15, 'sent', .45], [CK - .13, 'ding', .35], [CK + .55, 'whoosh2', .4], [CK + .7, 'swoosh', .3], [CK + 1.05, 'drop', .35], [CK + 1.1, 'tap', .35], [CP, 'uiclick', .45], [CP + .02, 'rizz', .18]],
 'minami': [[0, 'glitch', .3], [.3, 'flash', .3], [.34, 'shutter', .3], [.5, 'pop', .3]],
 'entry': [[0, 'impact', .3], [.08, 'whoosh2', .3], [wv('entry', 'first_at'), 'flash', .5], [wv('entry', 'first_at') + .02, 'impact', .45], [wv('entry', 'first_at') + .03, 'bonecrack', .2]],
 'blank': [[.0, 'whoosh2', .2], [.18, 'impact', .6], [.3, 'swoosh', .3], [.46, 'impact', .6], [.58, 'swoosh', .3], [.72, 'tap', .5], [.73, 'pop', .4], [.87, 'tap', .55], [.88, 'pop', .45], [wv('blank', 'q_at'), 'impact', .45], [wv('blank', 'q_at') + .02, 'ding', .35]],
 'art': [[.05, 'whoosh2', .28], [2.0, 'swoosh', .2], [3.4, 'swoosh', .18]],
 'pcard': [[.05, 'reveal', .35], [.4, 'swoosh', .25], [.85, 'ding', .15], [2.5, 'whoosh2', .2]],
 'frames': [[.02, 'whoosh2', .4]] + [[round(wv('frames', 'counter')[0] + i * (wv('frames', 'counter')[1] - wv('frames', 'counter')[0]) / 16, 2), ['pop', 'gdclick'][i % 2], .25] for i in range(16)] + [[wv('frames', 'counter')[1], 'ding', .35]],
 'fdive': [[.05, 'swoosh', .35], [.5, 'whoosh2', .35], [wv('fdive', 'win_at') + .1, 'pop', .35], [wv('fdive', 'win_at') + .3, 'pop', .3], [wv('fdive', 'win_at') + .55, 'pop', .3], [wv('fdive', 'win_at'), 'flash', .6], [wv('fdive', 'win_at') + .02, 'impact', .55], [wv('fdive', 'win_at') + .15, 'reveal', .3]],
 'quote': [[.1, 'shutter', .3], [.14, 'flash', .25], [1.1, 'shutter', .22]],
 'feed': [[wv('feed', 'at')[0], 'uiclick', .4], [wv('feed', 'at')[1], 'uiclick', .4], [1.2, 'pop', .3]] + [[round(1.2 + sum(.32 * 2.718 ** (-j * .13) for j in range(i)), 2), ['gdclick', 'uiclick', 'pop'][i % 3], .2] for i in range(1, 16)] + [[3.6, 'glitch', .2]],
 'reply': ser('tap', .3, .09, 12, .13) + ser('gdclick', 1.8, .07, 8, .1) + [[wv('reply', 'card_at') - .1, 'glitch', .4], [wv('reply', 'card_at') + .05, 'whoosh2', .4], [wv('reply', 'card_at') + .35, 'reveal', .3]],
 'reveal': ser('switch', 0, .15, 3, .32) + [[.33, 'impact', .4], [.35, 'flash', .4], [.58, 'impact', .35], [.6, 'glitch', .2], [.8, 'flash', .6], [.82, 'impact', .6], [.84, 'bonecrack', .3], [.9, 'metal_whoosh', .35], [1.0, 'reveal', .35]],
 'chase': [[.05, 'pop', .2], [.15, 'pop', .2], [.25, 'pop', .2], [.2, 'fire', .25], [.35, 'whoosh2', .35], [.55, 'impact', .5], [.56, 'flash', .35], [.9, 'ding', .3]],
 'dsplit': [[.05, 'swoosh', .3], [wv('dsplit', 'b_at') - .05, 'impact', .35], [wv('dsplit', 'b_at'), 'flash', .3], [wv('dsplit', 'b_at') + .05, 'whoosh2', .4]],
 'macro': [[.05, 'whoosh2', .25], [wv('macro', 'swap') - .2, 'reveal', .3]],
 'vault': [[.05, 'reveal', .35], [.3, 'whoosh2', .35], [wv('vault', 'box_at') - .6, 'swoosh', .35], [wv('vault', 'box_at') - .5, 'metal_whoosh', .25], [wv('vault', 'box_at'), 'ding', .35], [wv('vault', 'box_at') + .08, 'shutter', .25]],
 'promo': [[.05, 'swoosh', .3], [wv('promo', 'chip_at'), 'uiclick', .45], [wv('promo', 'chip_at') + .05, 'ding', .25]],
}
for n, v in SFX.items(): W_[n]['sfx'] = sorted([[round(a, 2), b_, c_] for a, b_, c_ in v if 0 <= a < W_[n]['dur']])
# ---- bolder transitions: every cut different from its neighbour, burst on the big hits
TR = {'minami': ('glitch', .18), 'entry': ('ink', .3), 'blank': ('page', .3), 'art': ('leak', .3), 'pcard': ('burst', .3),
      'frames': ('whip', .2), 'fdive': ('zoom', .22), 'quote': ('glitch', .18), 'feed': ('whip', .2), 'reply': ('glitch', .18), 'reveal': ('burst', .32),
      'chase': ('zoom', .2), 'dsplit': ('ink', .3), 'macro': ('focus', .3), 'vault': ('whip', .2), 'promo': ('burst', .3)}
for n, (tr, x) in TR.items(): W_[n]['trans'] = tr; W_[n]['xfade_in'] = x
out[0].pop('trans', None); out[0].pop('xfade_in', None)
# ---- bolder, funnier sound layer on top of the movement sounds
FUN = {
 'binder': [[CP + .25, 'bit8', .25]],
 'minami': [[.55, 'rizz', .35]],
 'entry': [[wv('entry', 'first_at') + .08, 'ding', .3]],
 'blank': [[wv('blank', 'q_at') + .05, 'error', .0]],
 'pcard': [[.1, 'pop', .35]],
 'frames': [[wv('frames', 'counter')[1] + .05, 'coin', .45]],
 'fdive': [[wv('fdive', 'win_at') + .04, 'bonecrack', .35], [wv('fdive', 'win_at') + .45, 'flash', .5], [wv('fdive', 'win_at') + .47, 'impact', .45], [wv('fdive', 'win_at') + .6, 'coin', .4]],
 'feed': [[3.2, 'bonecrack', .25], [3.5, 'glitch', .35]],
 'reply': [[wv('reply', 'card_at') + .4, 'rizz', .45]],
 'reveal': [[1.05, 'fire_long', .22]],
 'chase': [[.92, 'coin', .45]],
 'dsplit': [[.1, 'pop', .3]],
 'vault': [[wv('vault', 'box_at') + .05, 'coin', .45]],
 'promo': [[wv('promo', 'chip_at') + .1, 'bit8', .3]],
}
for n, v in FUN.items(): W_[n]['sfx'] = sorted(W_[n]['sfx'] + [[round(a, 2), b_, c_] for a, b_, c_ in v if c_ > 0 and 0 <= a < W_[n]['dur']])
for x in out:
    if x['type'] == 'prerender': x['sfx'] = [[a, b_, min(.9, round(c_ * 1.35, 2))] for a, b_, c_ in x['sfx']]
cfg = dict(base); cfg['scenes'] = out
cfg['post_caption'] = ("Gambar iseng → kartu paling dicari di Delta Reign 🐉\n\nKazuki Minami pertama kali ikut Pokémon TCG Illustration Contest 2024, terinspirasi anjingnya sendiri, "
    "dan menang Grand Prize dari 10.830 karya. Dua tahun kemudian: Mega Rayquaza ex Special Illustration Rare.\n\nStorm Emeralda (JP) box ready, Pikachu 242/SV-P bisa pre-order di Kard Avenue. "
    "Download Kard Avenue di Google Play & App Store\n\nSumber: Pokémon TCG Illustration Contest 2024 (official results), Pokémon.com, Dexerto\n\n"
    "#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia #deltareign #pokemonart")
json.dump(cfg, open('reel.json', 'w'), indent=1, ensure_ascii=False)
for k, sc in enumerate(out): print(k + 1, round(SH[k][0], 2), sc['dur'], sc.get('world_fn', sc['type']))
print('total', END)
