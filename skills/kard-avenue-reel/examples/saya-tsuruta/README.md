# Video 30 · Saya Tsuruta "hidden Poké Balls" (artist spotlight, approved 17–18 Dec 2026)

Final: main v2d + cover v8; trial v3 (59.3 s). Working copies from `/tmp/v30`: fix paths before reuse.

World chain: `worlds.py` ← `op16_worlds.py` ← `cf_worlds.py` ← `st_worlds.py` ← `st2_worlds.py` ← `tr_worlds.py` (trial hook). `hud.py` (game HUD overlay), `worlds_ctr.py` (glyph-centred text, also in `engine/`).

What's worth reusing (the method, not the look — never reuse V30's HUD/quest box or FPV binder as-is):
- `S_fpv` FPV binder hook, `S_topflip` smooth top-down page turn (replaced zoom pulses that read as lag).
- `S_seek`, `S_found`, `card_quad_loupe`: search-the-art loupe reveal with ball positions in source px.
- `S_profile`, `S_spot`: artist cut-out as hero with rim light.
- Trial hook `S_fz` (tr_worlds.py): flashlight beam with hand tremor + dust in a dark room, then a stepped camera crash-zoom with a viewfinder (REC, zoom readout, focus lock). Arsya: "gila sih" — the bar for hook motion.
- `chipT`: tight-box pill label centred on visible glyphs.
- Files: `build_cfg.py` → `reel.json`; `reel_trial.json` + `tr_render.py`; `cover3.py` (approved cover layout); `grade_photo.py` (match a photo to scene light); `render_all.sh` (4-part render; use 2 parts on small machines).
