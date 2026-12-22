import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
cfg = json.load(open('reel.json')); jobs = []
only = sys.argv[1:]
for s in cfg['scenes']:
    if s['type'] != 'prerender': continue
    nm = s['frames'].split('w_')[-1]
    if only and nm not in only: continue
    ts = [str(round(round(k[0] * 30) / 30, 4)) for k in s['keys']]
    jobs.append((nm, ts))
def run(j):
    nm, ts = j
    r = subprocess.run(['python3', 'v33_worlds.py', nm, 'w_' + nm] + ts, capture_output=True, text=True, env={'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'PATH': '/usr/bin:/usr/local/bin', 'HOME': '/root'})
    return nm, r.returncode, r.stderr[-600:]
with ThreadPoolExecutor(4) as ex:
    for nm, rc, err in ex.map(run, jobs):
        print(nm, 'OK' if rc == 0 else 'FAIL\n' + err, flush=True)
