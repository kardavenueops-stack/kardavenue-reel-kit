#!/bin/bash
# Video 28 (Rianti Hidayat) post-process steps, in the order they were run. Run from the work folder.
# Needs the shared modules unchanged from the repo (commit edecfa0): engine/kard_reel.py, engine/worlds.py,
# engine/living.py, examples/op16_reel2/op16_worlds.py, examples/video25/cf_worlds.py, and tools/vo_kws.py.
set -e

# 1) VO timing: silencedetect + pocketsphinx keyword spotting (tools/vo_kws.py), then the pauses tightened -> vo_t.wav (64.22s),
#    tmap.json / timeline.json (included). build_cfg.py reads them and writes reel.json.
python3 build_cfg.py

# 2) Main reel: prerender worlds (2 halves each), engine clips in two parts, engine audio mix, concat.
bash render_all.sh
python3 kard_reel.py reel.json clip p1.mp4 0:32
python3 kard_reel.py reel.json clip p2.mp4 32:64.22
python3 -c "import kard_reel as K; K.load('reel.json'); K.build_audio('eng.wav')"
printf "file 'p1.mp4'\nfile 'p2.mp4'\n" > cat.txt
ffmpeg -y -f concat -safe 0 -i cat.txt -i eng.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest rianti_v5.mp4

# 3) Single-scene fix (Electivire 46.28-49.9): re-render only that range and splice it in, audio copied.
python3 kard_reel.py reel.json clip fix.mp4 46.28:49.9
ffmpeg -y -i rianti_v5.mp4 -t 46.28 -c copy a.mp4
ffmpeg -y -ss 49.9 -i rianti_v5.mp4 -c copy b.mp4
#   (concat a.mp4 + fix.mp4 + b.mp4 video, original audio copied)

# 4) Cover: cover.py -> Rianti_Hidayat_Cover.png (crown cut follows a head ellipse fitted to the hair edge;
#    portrait padded so the rim light isn't clipped).
python3 cover.py

# 5) TRIAL reel (hook D): new world 'coll' (rianti_trial.py, 4.1s) replaces main 0-7.82s.
#    VO = trial hook padded to 4.1s + main VO from 7.82s.
ffmpeg -y -i VO_trial.wav -ar 24000 -ac 1 -af apad=whole_dur=4.1 h.wav
ffmpeg -y -i assets/vo.wav -ss 7.82 r.wav
ffmpeg -y -i h.wav -i r.wav -filter_complex concat=n=2:v=0:a=1 assets/vo_trial.wav
for k in 0 1 2; do REEL=trial.json python3 rianti_trial.py coll w_coll --part $k/3 & done; wait
python3 kard_reel.py trial.json clip t_head.mp4 0:6                 # hook + name-card transition
python3 -c "import kard_reel as K; K.load('trial.json'); K.build_audio('eng_trial.wav')"
#   main reel frames are identical after the hook, so splice: trial 6.0s == main 9.72s (7.82 - 4.1 = 3.72 offset)
ffmpeg -y -ss 9.72 -i rianti_v5.mp4 -an -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 tail.mp4
ffmpeg -y -i t_head.mp4 -an -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 head.mp4
printf "file 'head.mp4'\nfile 'tail.mp4'\n" > c.txt
ffmpeg -y -f concat -safe 0 -i c.txt -i eng_trial.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest rianti_trial.mp4
ffmpeg -y -i rianti_trial.mp4 -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -c:a copy -movflags +faststart Rianti_Hidayat_TRIAL.mp4

# 6) Editor pages: engine 'page' command, then add the claude:search meta tag after <title>.
python3 kard_reel.py reel.json page ../editor rianti_v5.mp4
python3 kard_reel.py trial.json page ../editor_trial rianti_trial.mp4
