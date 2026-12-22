cd /tmp/v30
python3 - <<'P' > scr/keys.txt
import json
c=json.load(open('reel.json'))
for s in c['scenes']:
    if s['type']=='prerender':
        n=s['frames'].split('w_')[1]; print(n, ' '.join(str(k[0]) for k in s['keys']))
P
cat scr/keys.txt | xargs -P 4 -L 1 sh -c 'python3 st_worlds.py "$0" k_"$0" "$@" 2>&1 | tail -3'
