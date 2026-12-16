# Video 27 — Top 5 Pikachu (main + trial) — build files

Engine: kard_reel.py v3.9.3 (unchanged). World chain: worlds.py <- op16_worlds.py (examples/op16_reel2) <- cf_worlds.py (examples/video25) <- **pk_worlds.py** (new).
Genre: retro 2D console game. All game graphics are original; pixel lettering is Telegraf rendered tiny + nearest-neighbour upscale (`pix`/`ptext`, auto-fits to frame width). Cover title stays plain Telegraf (user rule).

## Files
- `pk_worlds.py` — world library + runner (`python3 pk_worlds.py NAME OUTDIR [--part k/n] [t ...]`, config from env REEL or reel.json).
  Worlds: hook2 (CRT power-on + YOUR BINDER inventory scroll with card-locked cursor + falling ? slots; replaced the original binder3 hook because the Counterfeit reel used it), map (dot-matrix Tokyo->Jakarta route, checkpoints, TOP 5 LOADING), stage (STAGE n title), hero (rise/flip/stand-up card in arena/noir/ink/studio/grid), score (HI-SCORE table + NEW RECORD), cal (macro + flipping calendar), box (3D game box + bonus card slides out), ispy (loupe finds + FOUND!, held keys), views (eye icons + #1 MOST-VIEWED), boxes (card + two covers behind), boss (WARNING/BOSS STAGE hazard stripes), cardhit (from op16), slabs (generic graded slabs rain + counter), towers (slab towers per PSA count), nopack (3/5 + blank booster pack crossed out), platform (2D platformer: original pixel collector, ? blocks pop boxes + cards), select (SELECT YOUR PIKACHU grid, cursor from the card's real corners), zoomsel, photo2; trial: tprompt (OPEN YOUR BINDER? dialog), tsil (darkened/blurred mystery-card fan + glint), twanted (red reticles + WANTED!).
  Helpers: pix/ptext, scan, rgb_split, grid_floor, pixel_stars, blur_bg, pin, hazard, put4 (RGBA-on-RGBA paste for sprite canvases — put_rgba clamps to frame size), crt_on, reticle, slab, pack_sprite, burger_box, hero_sprite, qblock, eye_icon. The old `hook` (binder3 wrapper) is still in the file but unused.
- `build_cfg.py` — shots timed to timeline.json; `TRIAL=1 python3 build_cfg.py` writes reel_trial.json from timeline_trial.json (trial hook = tprompt/tsil/twanted, everything else identical so all later frame folders are reused).
- `align.py` / `align2.json` — phrase map of the user's VO (silencedetect -32dB d=.12 and -30dB d=.07, matched to syllable counts), pause targets incl. 0.85 s beat before #1.
- `align_trial.json` + `tighten_trial.py` — trial VO phrases + main phrases; `tighten.py` = video25 tighten2.py with output names changed.
- `keys.py` — render only each scene's key frames (for stills); `rall.sh` — render a world in two parallel halves.
- `prep_assets.py` — rounded-corner alpha, _hd (2x Lanczos + unsharp) and _k.jpg (on #0a0a0a) copies.
- `splice.sh` — ffmpeg post-process: part concat, hook/select splice, deliverable encode, trial splice.
- `cover_v27.py` — cover (Video 13 card layout + blurred card wall lit yellow + pixel game strip in the bottom band).
- `reel.json`, `reel_trial.json`, `timeline*.json` — final configs/timelines (assets_dir 'assets', voiceover vo_tight.wav / vo_tight_trial.wav).

Assets used (not included): user zips v27_pikachu.zip (19 scans), Pikachu_Batik.zip, Nintendo_Pokemon_Indonesia_Assets.zip, Aset.zip (box arts, hi-res Detective 098), VO_1.wav, VO_Trial.wav; kit sfx pack + 07_kard_logo.png + 23_follow_us_cta.jpg.
