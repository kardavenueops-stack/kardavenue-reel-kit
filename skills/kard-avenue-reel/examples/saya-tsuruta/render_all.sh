cd /tmp/v30
NAMES="macro name roles y2007 lotad audino audino2 galv count count2 gengar gengar2 ringseek ring snow forest indeedee indslam pair gcave goodra goodra2 goodra3 quest wswamp wooper soclose binder fan checkit"
rm -f scr/render.done scr/render_?.log
for n in $NAMES; do rm -rf w_$n; done
for k in 0 1 2 3; do
 ( for n in $NAMES; do python3 st2_worlds.py $n w_$n --part $k/4 >> scr/render_$k.log 2>&1; done; echo done >> scr/render_$k.log ) &
done
wait
echo ALLDONE > scr/render.done
