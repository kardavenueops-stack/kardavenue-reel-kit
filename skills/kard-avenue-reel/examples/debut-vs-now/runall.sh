#!/bin/bash
# usage: runall.sh K N  -> render part K/N of every prerender scene (resumable)
cd /tmp/v31/work
for n in $(python3 -c "import json;print(' '.join(s['frames'].split('w_')[1] for s in json.load(open('reel.json'))['scenes'] if s['type']=='prerender'))"); do
  python3 v31_toon.py $n w_$n --part $1/$2
done
