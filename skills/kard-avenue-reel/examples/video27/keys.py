import json,subprocess,sys,os
cfg=json.load(open('reel.json')); names=sys.argv[1:]
for s in cfg['scenes']:
    if s['type']!='prerender': continue
    n=s['frames'].split('w_')[1]
    if names and n not in names: continue
    ts=[str(round(k[0],2)) for k in s['keys']]
    r=subprocess.run(['python3','pk_worlds.py',n,'w_'+n]+ts,capture_output=True,text=True)
    print(n, 'OK' if r.returncode==0 else 'ERR\n'+r.stderr[-1500:], flush=True)
