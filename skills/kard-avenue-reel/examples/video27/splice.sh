#!/bin/bash
# splice.sh - Video 27 post-process (ffmpeg). Run from v27/.
# Full render was done as two parallel engine clips, then concatenated:
#   python3 kard_reel.py reel.json clip ../partA.mp4 0:33.9 &  python3 kard_reel.py reel.json clip ../partB.mp4 33.9:66.96
printf "file 'partA.mp4'\nfile 'partB.mp4'\n" > cat.txt
ffmpeg -y -f concat -safe 0 -i cat.txt -c copy full_v1.mp4
# v3 = new hook (clip 0:4.0 -> fixA.mp4) + v1 4..57 + new select shot (clip 57.0:59.8 -> fixB.mp4) + v1 from 59.8
ffmpeg -y -i fixA.mp4 -i full_v1.mp4 -i fixB.mp4 -filter_complex "[0:v]trim=0:4,setpts=PTS-STARTPTS[v0];[0:a]atrim=0:4,asetpts=PTS-STARTPTS[a0];[1:v]trim=4:57,setpts=PTS-STARTPTS[v1];[1:a]atrim=4:57,asetpts=PTS-STARTPTS[a1];[2:v]trim=0:2.8,setpts=PTS-STARTPTS[v2];[2:a]atrim=0:2.8,asetpts=PTS-STARTPTS[a2];[1:v]trim=59.8,setpts=PTS-STARTPTS[v3];[1:a]atrim=59.8,asetpts=PTS-STARTPTS[a3];[v0][a0][v1][a1][v2][a2][v3][a3]concat=n=4:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart full_v3.mp4
# deliverable (main)
ffmpeg -y -i full_v3.mp4 -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "out/Video27 Top5 Pikachu.mp4"
# TRIAL: trial hook clip (REEL=reel_trial.json; kard_reel.py reel_trial.json clip ../trial_head.mp4 0:8.5) + main from 8.5-4.08 (uniform VO shift 4.08 s)
ffmpeg -y -i trial_head.mp4 -i full_v3.mp4 -filter_complex "[0:v]trim=0:8.5,setpts=PTS-STARTPTS[v0];[0:a]atrim=0:8.5,asetpts=PTS-STARTPTS[a0];[1:v]trim=4.42,setpts=PTS-STARTPTS[v1];[1:a]atrim=4.42,asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "out/Video27 Top5 Pikachu TRIAL.mp4"
