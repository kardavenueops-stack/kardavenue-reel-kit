# Kard Avenue Reel Kit

Everything needed to make Kard Avenue card-story Instagram Reels with Claude: engines, fonts, brand files and instructions for both styles.

| Skill | Style | Folder |
|---|---|---|
| `kard-avenue-reel` | Graphic, default Video 11 editorial style (engine v3.9.2): 3D card moves, article highlighter shots, countdown/leaderboard scenes, glitch/zoom/whip/light-leak transitions, Telegraf captions | `skills/kard-avenue-reel/` |
| `kard-finecard-reel` | Cinematic "Fine Card": full-bleed slow camera moves, blur dissolves, one-line captions | `skills/kard-finecard-reel/` |

Both end on the Kard Avenue FOLLOW US! call-to-action poster and follow the same script rules (Bahasa "kamu" VO, English captions, 45–60s, 9:16).

## Styles

| Style | Entry point |
|---|---|
| "In This Town" (Video 30: toy-town storybook night, R6-style figures, path-traced Blender look) | [`styles/in-this-town/IN_THIS_TOWN_STYLE.md`](styles/in-this-town/IN_THIS_TOWN_STYLE.md) |

`IN_THIS_TOWN_STYLE.md` describes the look only. The Blender scripts in `styles/in-this-town/blender/` are only needed to render new shots; `styles/in-this-town/sound/` holds its movement-sound pack and mix script.

## Using it in a new chat

Say: *"Use the kard-avenue-reel skill (or kard-finecard-reel). The files are in github.com/kardavenueops-stack/kardavenue-reel-kit."*
Claude clones the repo and uses `skills/<skill>/` as the skill folder. Then send the card, facts and one zip of images.

Requirements: Python 3, Pillow, numpy, ffmpeg.
