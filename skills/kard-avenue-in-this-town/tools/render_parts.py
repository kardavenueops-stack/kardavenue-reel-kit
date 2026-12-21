"""render_parts.py - render all missing prerender frames under a time budget (2-CPU workspace, playbook §22).

WORLDS=dvn_worlds.py python3 render_parts.py PART N BUDGET_S     e.g. "0 2 500" and "1 2 500" in parallel, foreground
Resumable: frames already on disk are skipped, so re-run until both parts print "frames left 0".
Each pass must finish under ~10 min (background jobs die when the reply ends). 150-frame chunks.
"""
import json, os, subprocess, sys, time
cfg = json.load(open(os.environ.get('REEL', 'reel.json'))); WF = os.environ.get('WORLDS', 'dvn_worlds.py')
part, n, budget = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); t0 = time.time(); jobs = []
for s in cfg['scenes']:
    if s['type'] != 'prerender': continue
    name = s['frames'].split('w_')[1]; d = 'w_' + name; os.makedirs(d, exist_ok=True)
    N = int(round(s['dur'] * 30)) + 15; have = set(os.listdir(d))
    miss = [i for i in range(N) if f'f_{i:04d}.jpg' not in have][part::n]
    for k in range(0, len(miss), 150): jobs.append((s, name, miss[k:k + 150]))
left = 0
for s, name, ch in jobs:
    if time.time() - t0 > budget: left += len(ch); continue
    cmd = (['python3', 'pl.py', s['world']['card']] if s.get('world_fn') == 'parallax' else ['python3', WF, name]) + ['w_' + name] + [str(i / 30) for i in ch]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print('FAIL', name, r.stderr[-300:]); break
print('part', part, 'frames left', left, 'elapsed', int(time.time() - t0))
