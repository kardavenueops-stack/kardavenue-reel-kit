"""make_trial.py - derive build_trial.py from build_cfg.py: new trial hook (binder -> port -> card storm), rest identical."""
s = open('build_cfg.py').read()
s = s.replace("T = json.load(open('timeline2.json'))", "T = json.load(open('timeline_trial.json'))", 1)
s = s.replace("voiceover='vo_tight2.wav'", "voiceover='vo_trial_tight.wav'", 1)
s = s.replace("title='Video 25 — Counterfeit Check (Pokémon)'", "title='Video 25 — Counterfeit Check (Pokémon) — TRIAL'", 1)
s = s.replace("json.dump(cfg, open('reel.json', 'w')", "json.dump(cfg, open('reel_trial.json', 'w')", 1)
s = s.replace("CAP = {\n", """CAP = {
 'TH1a': "Imagine some of the cards you own right now…", 'TH1b': "are fake!",
 'TH2a': "Last month,", 'TH2b': "Dutch customs found", 'TH2c': "1.7 million fake Pokémon cards,", 'TH2d': "in one container.",
""", 1)
a = s.index(" (0.0, pre('hook',"); b = s.index(" (S('L3'), pre('tower'")
hook = """ (0.0, pre('binder', 'binder3', [[.6, 'page 1 flips'], [1.7, 'page 2 flips'], [2.6, 'last page'], [round(s('TH1b') + .75, 2), 'fakes revealed: red flash, stamps']],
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
"""
s = s[:a] + hook + s[b:]
open('build_trial.py', 'w').write(s)
print('build_trial.py written')
