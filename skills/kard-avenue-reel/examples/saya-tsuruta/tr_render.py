import sys, os, json, numpy as np, cv2
import tr_worlds as T, hud as HUD
from worlds import FPS
HUD.EVENTS[0] = (4.2, 'found')
cfg = json.load(open('reel_trial.json')); s = cfg['scenes'][0]
kw = dict(s['world']); kw['dur'] = s['dur']
k, n = [int(x) for x in sys.argv[1].split('/')]
od = 'w_trhook'; os.makedirs(od, exist_ok=True)
ts = [i / FPS for i in range(int(round(s['dur'] * FPS)) + 15)][k::n]
for t in ts:
    p = f'{od}/f_{int(round(t * FPS)):04d}.jpg'
    if os.path.exists(p): continue
    fr = HUD.hud(T.S_fz(t, **kw), t)
    cv2.imwrite(p, cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
