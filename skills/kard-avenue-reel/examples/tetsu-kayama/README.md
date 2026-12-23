# Video 35 · Tetsu Kayama, "gambar dari titik" (22 Dec 2026)

Final: v4 video (72 s) + cover at 2160x3840. Every scene is real 3D, drawn by a small C renderer, so this build does **not** use `kard_reel.py` or `worlds.py`. Copy the folder into `work/` to start.

**Not in the repo (public):** the artist's photos, card scans and the voiceover. `prep_assets.py` downloads the scans and lists what the user must supply.

## Run
```
sh build.sh                    # compile r3.c -> r3.so (once per machine; needs gcc)
python3 prep_assets.py         # card scans into assets/
python3 cut_person.py          # photo -> cut-out (needs rembg)
python3 masks.py               # subject masks for the paint-dot shapes
python3 run.py 03hero@14.6     # test one moment -> s.jpg
python3 strip.py               # stills strip, one frame per shot -> strip.jpg
python3 full.py 0 & python3 full.py 1 & wait      # 1080p frames into f/ (skips frames that exist)
python3 post.py 0 72 vid.mp4   # transitions, captions, logo, end card
python3 mix35.py               # sound + VO -> mix.wav
ffmpeg -i vid.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -b:v 10M -c:a aac -b:a 224k final.mp4
python3 cover_layers.py && python3 cover_export.py 2   # cover.png + cover_3x4.png
```
In another folder, set `KARD_KIT` to the skill folder; `KARD_ASSETS` and `KARD_VO` override the asset paths. Needs numpy, scipy, opencv, Pillow, ffmpeg, and playwright for the cover export.

Fix one shot: delete its frames in `f/` up to the **end of the shot**, run `full.py` again, then `post.py`.

## Files
| File | What it holds |
|---|---|
| `r3.c`, `kit.py` | renderer; meshes (`box`, `lathe`, `prism`, `tube`, `text3d`), cards, `paint()`, relief, camera |
| `props.py` | microscope, desk items and other props |
| `sA.py` | microscope hook, dive into the card |
| `sB.py` | paint dots that become Lunatone, Solrock and Pikachu |
| `sC.py` | credit line, Machoke house relief |
| `sD.py` | studies, handheld game, comic, mini Berlin |
| `sE.py` | comic page, moving boxes and "2023", loupe on Machoke |
| `sF.py` | Dottler sky, Salvatore room, jungle, reef, binder, shop, finale |
| `sG.py` | painter's table |
| `sH.py` | **artist hero shot (`herof`)**, his photo as a print on the desk |
| `comp.py`, `cuts.py`, `post.py` | captions, cut list, transitions |
| `foley.py`, `mix35.py` | reusable sound kit, and this video's sound timeline |
| `cover_*.py`, `cover_editor/` | cover background, draggable editor, magnifier and export |

## Worth reusing
- `herof`: the artist hero shot the user loves. Recipe in `references/kard-reel-v3.9.5-notes.md`.
- `paint(name)`: flat gouache version of a scan for extreme close-ups.
- `binderf` in `sF.py`: pages listed in the order they are seen, spaced so they never cut through each other.
- `movef` in `sE.py`: overlapping numbers on two depth planes.
- `foley.py`: `mount`, `bloop`, `whoosh`, `swell`, `wood`, `thud`, `bub`, `zap`.
- `cover_export.loupe()`: magnifier with real paint detail inside.

Scene-by-scene layout and movement: `references/style-motion-guide.md`.

The look (microscope, paint dots) belongs to this artist. Take the techniques, not the look.
