#!/bin/bash
# render.sh - Video 31 build + post-process, as run (2-CPU workspace: every pass in two halves, each under 10 min).
set -e
cd "$(dirname "$0")"     # = work/ (engine v3.9.3 + worlds.py, op16_worlds.py (op16_reel2), cf_worlds.py (video25), the four *_worlds.py here)

# VO: phrase map (silencedetect -32dB d=.12 + pocketsphinx landmarks) -> tightened VO + timeline
python3 align.py                     # writes align2.json (phrases + pauses)
python3 tighten2.py                  # kit examples/video25/tighten2.py -> vo/vo_tight2.wav + timeline2.json
cp vo/vo_tight2.wav assets/
python3 build_cfg.py                 # -> reel.json
python3 kard_reel.py reel.json check

# prerender frames (WORLDS = the top of the chain; it registers every world below it)
export WORLDS=fun_worlds.py
python3 keys.py 0 2 & python3 keys.py 1 2; wait                         # key frames for stills
python3 kard_reel.py reel.json stills stills.jpg
# full frames: each pass renders for ~9 min then stops; repeat until both print "frames left 0"
for pass in 1 2 3 4; do
  python3 render_parts.py 0 2 540 & python3 render_parts.py 1 2 540; wait
done

# video in two halves, audio built once for the whole reel, joined (never concat the clips' own audio: it clicks mid-word)
mkdir -p out
python3 kard_reel.py reel.json clip out/s1.mp4 0:33.2 & python3 kard_reel.py reel.json clip out/s2.mp4 33.2:66.38; wait
python3 -c "import kard_reel as k; k.load('reel.json'); k.build_audio('out/eng.wav')"
printf "file s1.mp4\nfile s2.mp4\n" > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i out/eng.wav -map 0:v -map 1:a -c:v libx264 -preset veryfast -b:v 12M \
       -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out/Video31_Kepingan_Salju.mp4

# web preview for the editor page (publish limit ~32 MiB)
python3 kard_reel.py reel.json page editor out/Video31_Kepingan_Salju.mp4
ffmpeg -v error -y -i out/Video31_Kepingan_Salju.mp4 -c:v libx264 -preset veryfast -crf 25 -maxrate 3.4M -bufsize 7M \
       -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart editor/video.mp4

# single-shot fix: render only that range and splice it in (video only; audio from the full track)
#   python3 kard_reel.py reel.json clip out/fix.mp4 A:B
#   ffmpeg -t A -i full.mp4 -i out/fix.mp4 -ss B -i full.mp4 -i out/eng.wav \
#     -filter_complex "[0:v]setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[2:v]setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]" \
#     -map "[v]" -map 3:a ... out.mp4

python3 cover31.py                   # -> out/Video31_Kepingan_Salju_cover.png
