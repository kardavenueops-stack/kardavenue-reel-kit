#!/bin/bash
# resumable: renders every world's frames in two parallel halves; skips frames that exist
cd "${WORK:-.}"   # run from the video work folder (or set WORK)
for n in "$@"; do
  python3 rianti_v3.py $n w_$n --part 0/2 & python3 rianti_v3.py $n w_$n --part 1/2; wait
  echo "$n $(ls w_$n | wc -l)"
done
