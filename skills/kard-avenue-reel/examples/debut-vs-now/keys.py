"""keys.py - render only the key frames of every prerender scene (for `stills`), split across processes.

WORLDS=dvn_worlds.py python3 keys.py PART N [scene_name ...]     e.g. run "0 2" and "1 2" in parallel
Times = each scene's `keys` + 10 % / 50 % / 90 % of its length. Parallax scenes (world_fn 'parallax') go to pl.py.
"""
import json, os, subprocess, sys
cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); WF = os.environ.get('WORLDS', 'dvn_worlds.py')
part, n, only = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]; jobs = []
for s in cfg['scenes']:
    if s['type'] != 'prerender': continue
    name = s['frames'].split('w_')[1]
    if only and name not in only: continue
    d = s['dur']; ts = sorted(set([round(k[0], 2) for k in s.get('keys', [])] + [.1, round(d * .5, 2), round(d * .9, 2)]))
    cmd = ['python3', 'pl.py', s['world']['card']] if s.get('world_fn') == 'parallax' else ['python3', WF, name]
    jobs.append(cmd + ['w_' + name] + [str(t) for t in ts])
for c in jobs[part::n]:
    r = subprocess.run(c, capture_output=True, text=True)
    print(c[2], 'ok' if r.returncode == 0 else 'FAIL ' + r.stderr[-900:], flush=True)
