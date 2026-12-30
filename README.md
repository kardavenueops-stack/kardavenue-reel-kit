# Kard Avenue Reel Kit

Everything needed to make Kard Avenue card-story Instagram Reels with Claude: engines, fonts, brand files and instructions for both styles.

| Skill | Style | Folder |
|---|---|---|
| `kard-avenue-reel` | **Standard for every new reel: engine v4** (`engine/v4/`), the ink-outlined 3D diorama style of Video 40 (Kadabra), with ray tracing, reflections, stone and glitch transitions; guide in `references/standar-video-v4.md`. Older graphic style (engine v3.9.3, kit v3.9.5): 3D card moves, article highlighter shots, countdown/leaderboard scenes, glitch/zoom/whip/light-leak transitions, Telegraf captions | `skills/kard-avenue-reel/` |
| `kard-finecard-reel` | Cinematic "Fine Card": full-bleed slow camera moves, blur dissolves, one-line captions | `skills/kard-finecard-reel/` |

Both end on the Kard Avenue FOLLOW US! call-to-action poster and follow the same script rules (Bahasa "kamu" VO, English captions, 45–60s, 9:16).

## Separate skills

| Skill | What it is | Folder |
|---|---|---|
| `kard-avenue-in-this-town` | "In This Town" toy-town storybook-night style (Video 30): blocky R6-style figures, path-traced Blender look, own engine copy, Blender and sound kits, house rules. Fully self-contained; never mixed with `kard-avenue-reel`. | `skills/kard-avenue-in-this-town/` |

**Engine changes** (`kard_reel.py`, `worlds.py`, `tools/`) must be copied into both skill folders in the same PR. Engine v4 is only in `kard-avenue-reel`.

**Packing engine v4 into a saved skill:** a saved skill holds at most 200 files, so inside `engine/` run `tar -cJf v4.tar.xz v4` and leave the `v4/` folder out of the skill package.

## Using it in a new chat

Say: *"Use the kard-avenue-reel skill (or kard-finecard-reel). The files are in github.com/kardavenueops-stack/kardavenue-reel-kit."*
Claude clones the repo and uses `skills/<skill>/` as the skill folder. Then send the card, facts and one zip of images.

Requirements: Python 3, Pillow, numpy, ffmpeg. Engine v4 also needs gcc, OpenCV and SciPy.
