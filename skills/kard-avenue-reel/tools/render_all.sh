#!/bin/bash
# Render every prerender scene of a config in N parallel parts (resumable).
# usage (from work/):  WORLDS=v33_worlds.py CFG=reel.json bash render_all.sh N
# Launch with nohup/background; each part logs to scr/render_K.log.
# Set threads to 1 or the parts thrash (V32: 0.5 vs 1.2 frames/s). On small boxes use N=2 (N=4 got OOM-killed on V30 trial).
N=${1:-2}; WORLDS=${WORLDS:?set WORLDS=<module>.py}; CFG=${CFG:-reel.json}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p scr
NAMES=$(python3 -c "import json;print(' '.join(s['frames'].split('w_')[1] for s in json.load(open('$CFG'))['scenes'] if s['type']=='prerender'))")
for k in $(seq 0 $((N-1))); do
 ( for n in $NAMES; do python3 $WORLDS $n w_$n --part $k/$N >> scr/render_$k.log 2>&1; done; echo done >> scr/render_$k.log ) &
done
wait; echo ALLDONE > scr/render.done
