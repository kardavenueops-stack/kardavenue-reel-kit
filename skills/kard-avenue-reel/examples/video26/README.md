# Video 26 — "Nintendo resmi di Indonesia" (Switch Pikachu & Eevee Edition)

Pokémon news reel, main v2.5 (60.0 s, 23 shots), delivered 8 Dec 2026. Engine v3.9.3. Suggested repo path: `examples/video26/`.

## Files
| File | What it is |
|---|---|
| `ns_worlds.py` | v1 world library (on `cf_worlds.py` + `dvn_worlds.py` + `glow_worlds.py` + `op16_worlds.py`): `shop`, `cal`, `official`, `slam`, `price`, `ticket`, `route`, `fan`, `ring2`, `logo`, `tm2`, helpers `rrect` / `paste` / `tcenter` / `_phone_tex` / `_heart`. **Still required**: `ns2_worlds.py` imports it, and the final reel uses `official`, `slam`, `fan`, `ring2` from it. |
| `ns2_worlds.py` | v2 world library (final): `notify` (notification storm + crack + burst hook), `cal2`, `calr`, `dmap` (dot-matrix map from real land data + footsteps), `game` (handheld from real Joy-Con renders + original monochrome 2D platformer, `hh` / `fs`), `rewind` (VHS), `shutter`, `logo2`. Runner: `REEL=reel2.json python3 ns2_worlds.py NAME w2_NAME [--part k/n] [t …]`. |
| `build_cfg2.py` → `reel2.json` | final config builder: phrase map of the slowed VO, 23 shots, SFX, captions. `reel2.json` is the generated config as rendered. |
| `build_cfg.py` | v1 builder (65 s, padded VO), kept for history; it writes `reel.json`, which v1-only worlds read. Not needed to rebuild the final reel. |
| `render2.sh` | renders every world in two parallel halves (resumable; run repeatedly, each pass under ~10 min on 2 CPUs). |
| `keys2.sh`, `sheet2.py` | key-frame stills for review, contact sheet. |
| `cover_v26.py` | approved cover (box at the back, one Switch in front, Batik Pikachu + Eevee between them, dot-map background, "RESMI MASUK / INDONESIA!"). Writes `Video26_cover.png` to the current folder. |
| `asset_prep.py` | all asset post-processing (renames, card corner masks, white logo, box cut-out, EDSR ×4, x4 box mask retrace, flattened `_ph.jpg` renders). Verified: reproduces the shipped assets exactly. |
| `vo_process.sh`, `gaps0.json`, `vo60.tmap.json` | final VO chain (atempo 0.93 + clean-up, no extra pauses). Verified: reproduces the shipped `vo60.wav` bit for bit. |
| `kit_files.md5` | checksums of the kit files used, all **unmodified** at kit commit `edecfa0`: `engine/kard_reel.py`, `engine/worlds.py`, `examples/video25/cf_worlds.py`, `examples/op16_reel2/op16_worlds.py`, `examples/dvn1/dvn_worlds.py`, `examples/video20/glow_worlds.py`. |

## Rebuild
1. Work folder: kit `engine/*` + the four kit world files above + this folder's files; `assets/` with the user's upload zips; `sfx/` from `assets/sfx`; `07_kard_logo.png` and `23_follow_us_cta.jpg` from the kit `assets/`.
2. `pip install --break-system-packages global-land-mask` (needed by `dmap`).
3. `python3 asset_prep.py SRC_DIR BATIK_DIR VENV_PY tools/upscale_edsr.py EDSR_x4.pb` (EDSR venv: `opencv-contrib-python-headless==4.10.0.84`; model from `raw.githubusercontent.com/Saafke/EDSR_Tensorflow/master/models/EDSR_x4.pb`).
4. `./vo_process.sh VO_1.wav <kit>/tools` → `assets/vo60.wav`.
5. `python3 build_cfg2.py`, then `./render2.sh` (repeat until all `w2_*` folders are full), then `python3 kard_reel.py reel2.json check`, then `python3 kard_reel.py reel2.json render out.mp4`.
6. `python3 cover_v26.py`.

## Not included
Source images and VO (user uploads), rendered frames and MP4s, and the unmodified kit files (see `kit_files.md5`). Build notes and feedback are in the Project as `claude/video-26-switch-pikachu-eevee-notes.md`.
