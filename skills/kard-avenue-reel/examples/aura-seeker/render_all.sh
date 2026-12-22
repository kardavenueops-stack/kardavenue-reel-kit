#!/bin/bash
cd /tmp/v33/work
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
NAMES=$(python3 -c "
import json;c=json.load(open('reel.json'))
print(' '.join(s['frames'].split('w_')[-1] for s in c['scenes'] if s['type']=='prerender'))")
for k in 0 1 2 3; do
 ( for n in $NAMES; do python3 v33_worlds.py $n w_$n --part $k/4 || echo "FAIL $n $k"; done; echo "DONE $k" ) > render_$k.log 2>&1 &
done
wait; echo ALLDONE > render_done.txt
