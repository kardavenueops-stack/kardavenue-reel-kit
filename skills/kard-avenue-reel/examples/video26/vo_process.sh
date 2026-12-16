#!/bin/bash
# vo_process.sh - Video 26 voiceover post-process (final chain).  Usage: ./vo_process.sh VO_1.wav KIT_TOOLS_DIR
#   VO_1.wav = user's own recording (54.4 s, final script). Output: assets/vo60.wav (58.8 s) used by reel2.json.
# History: v1 slowed with rubberband (tempo .93, formants preserved) + vo_pad pauses -> 63.4 s, "too slow" and the
# voice "trembled / had echoes". Final: same 7 % slowdown with atempo (WSOLA), natural pauses only, light clean-up.
# The atempo file has the same length as the rubberband one (58.448 vs 58.452 s; pauses within 0.03 s), so the
# timeline in build_cfg2.py (phrase times measured on the slowed file) did not need retiming.
set -e
IN="$1"; TOOLS="$2"
ffmpeg -v error -y -i "$IN" -af "highpass=f=70,atempo=0.93" -ar 24000 vo_slow_a.wav
ffmpeg -v error -y -i vo_slow_a.wav -af "afftdn=nf=-30:nr=6,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=1.5,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2:attack=8:release=120:makeup=1.5,alimiter=limit=0.95" -ar 24000 vo_slow_b.wav
python3 "$TOOLS/vo_pad.py" vo_slow_b.wav gaps0.json assets/vo60.wav --lead 0.2 --tail 0.35   # gaps0.json = [] (no extra pauses)
cp assets/vo60.tmap.json . 2>/dev/null || true
# Phrase map (done once, on the slowed file): silencedetect -32dB d=.15 + envelope peak counts per segment +
# pocketsphinx keyword landmarks (tools/vo_kws.py: pikachu, nintendo, journey, avenue). Times are in build_cfg2.py P{}.
# Delivery encode:
#   ffmpeg -i out.mp4 -c:v libx264 -preset slow -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart final.mp4
