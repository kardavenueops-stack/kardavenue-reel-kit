for n in "$@"; do
  python3 pk_worlds.py $n w_$n --part 0/2 & python3 pk_worlds.py $n w_$n --part 1/2; wait
  echo "$n $(ls w_$n | wc -l)"
done
