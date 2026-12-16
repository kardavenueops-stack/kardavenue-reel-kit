import json, sys, os, cv2, numpy as np
import mn_worlds as MW
cfg = json.load(open('reel.json')); part = int(sys.argv[1]); n = int(sys.argv[2])
jobs = [(k, s, t) for k, s in enumerate(cfg['scenes']) if s['type'] == 'prerender' for t, _ in s['keys'] if not os.path.exists(f'board/{k:02d}_{t:.2f}.jpg')]
for j, (k, s, t) in enumerate(jobs):
    if j % n != part: continue
    kw = dict(s.get('world', {})); kw['dur'] = s['dur']
    fr = MW.SC[s['world_fn']](min(t, s['dur'] - .01), **kw)
    cv2.imwrite(f'board/{k:02d}_{t:.2f}.jpg', cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
