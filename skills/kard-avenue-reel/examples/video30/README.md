# Video 30 "Christmas Wishlist": toy-town libraries

About 70 % "In This Town" toy-town scenes, 30 % usual Kard Avenue card shots. Engine `kard_reel.py` v3.9.3 (`prerender` scenes). Style guide: `styles/in-this-town/IN_THIS_TOWN_STYLE.md`; Blender kit: `styles/in-this-town/blender/`.

| File | What it is |
|---|---|
| `toy3d.py` | Small flat-shaded 3D renderer (boxes, textured quads, glow, painter's sort) + toy-town props and blocky people (`Scene`, `Cam`, `house`, `tree`, `gift`, `kid`, `folk`, `sky`, `snowfall`, `sign_tex`, `bubble_tex`, `label_tex`). Used for the v1 town and the card-shot backdrop. |
| `town_worlds.py` | World library on `worlds.py` + `toy3d.py`. Town scenes (`hook`, `letter`, `cinema`, `booklet`, `feast`, `shop`, `tokens`, `rooftop`, `fans`, `home`, `cheer`, `tree4`) and Kard Avenue card shots (`ka_reveal`, `runes`, `eat`, `moon`, `batik4`, `batik_macro`, `batik_swap`, `lineup`). Run: `python3 town_worlds.py NAME w_NAME [--part k/n] [t ...]` (config from env `REEL` or `reel.json`). |
| `post.py` | Blender 24 fps renders → 30 fps engine frames (1080×1920): upscale, sharpen, bloom, 2D snow, bubbles/hearts, credit footer. Run in the work folder: `python3 post.py NAME [NAME ...]`. |

Setup: copy `engine/worlds.py` (and `kard_reel.py`, `fonts/`) into the work folder; keep `toy3d.py` next to `town_worlds.py`.

Paths (were `/home/claude/v30/...`): everything is relative to the current work folder. `ITT_OUT` points at the folder holding the Blender `r_NAME` / `r2_NAME` frame folders (default: current folder), the same setting the Blender scripts write to. `REEL` overrides `reel.json`.

The final Video 30 town shots were rendered in Blender (`styles/in-this-town/blender/shots2.py`) and turned into frames with `post.py`. The `toy3d` town scenes are the v1 look ("too raw"); the card shots in `town_worlds.py` were used in the final cut, with a blurred Blender street frame as the backdrop (`town_plate`).
