#!/bin/bash
cd "$(dirname "$0")"
export REEL=reel2.json
for n in $(python3 -c "import json;[print(s['frames'].split('w2_')[1]) for s in json.load(open('reel2.json'))['scenes'] if s['type']=='prerender']"); do
  python3 ns2_worlds.py $n w2_$n --part 0/2 & python3 ns2_worlds.py $n w2_$n --part 1/2 & wait
done
