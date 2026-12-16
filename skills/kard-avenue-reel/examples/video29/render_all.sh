#!/bin/bash
cd "${WORK:-.}"   # run from the video work folder (or set WORK)
for n in $(python3 -c "import json;print(' '.join(s['frames'].split('w_')[1] for s in json.load(open('reel.json'))['scenes'] if s['type']=='prerender'))"); do
  python3 mn_worlds.py $n w_$n --part 0/2 & python3 mn_worlds.py $n w_$n --part 1/2; wait
  echo "done $n $(ls w_$n | wc -l)"
done
echo ALLDONE
