# Video 29 — Kazuki Minami (illustrator story) + TRIAL hook

Engine: kard_reel.py v3.9.3 / worlds.py / living.py, unchanged from the kit (repo commit edecfa0, identical files).
World chain: worlds.py <- op16_worlds.py (examples/op16_reel2) <- cf_worlds.py (examples/video25) <- mn_worlds.py (new) <- trial_worlds.py (new).
All upstream files are byte-identical to the repo, so they are not included.

## World files (new)
- mn_worlds.py — every Video 29 world: hookA/hookB/hookC (desk POV speed sketch -> doodle yawns + colour wipe -> phone ping -> sheet flips into binder),
  binder, minami, entry, notes (sticky-note beat), par (stamp parallax), stamp (3D stamp close-up), map (cartoon world map, needs assets/ne_110m_land.geojson),
  fdive + cartoon_win, feed/reply (original comment UI), dragon/chase2/scenery (storm, lightning bolts, rain), macro, vault, promo, hero.
  Helpers: chip/label (tight-bbox centred badges), dust (sub-pixel), rays, flare, dof, clouds, bolt, starburst, sparkle, desk_plane/desk_frame (corners3d + quad_warp desk POV).
  Run: python3 mn_worlds.py <name> w_<name> [--part i/n]  (reads reel.json, or REEL=...)
- trial_worlds.py — TRIAL hook S_trialhook: storm + lightning, Rayquaza SIR rises, full-frame twisting gold ray vortex, flash pops + reticles,
  card flips to a self-drawing pencil doodle, "?" pop. Run: REEL=reel_trial.json python3 trial_worlds.py w_trialhook [--part i/n]

## Post-process / pipeline scripts
- tighten.py — shortens VO gaps from the raw recording (crossfaded) -> assets/vo.wav; writes the gap list used by timeline.py
- timeline.py — maps raw VO times to tightened times, writes timeline.json (line windows + word cues) and tmap.json
- build_cfg.py — builds reel.json from timeline.json (scenes, per-shot SFX, transitions table, caption groups, post caption)
- render_all.sh / render_some.sh — prerender world frames in two halves on 2 cores
- reel_trial.json — trial config: scene 0 swapped to trialhook (5.35 s), VO = trial hook + main VO from 4.913 s (built inline with ffmpeg:
  adelay 80 ms, pad to 5.35 s, concat), all later scenes reuse the main frames (+0.44 s shift)
- cover8.py — final cover (top-view desk, white sketch on wood, phone + eraser, Pikachu promo + Rayquaza at equal 880 px, rembg cut-out of Minami + painting)
- board2.py — visual board contact sheet

## Delivery encodes (ffmpeg, not in a script)
- Editor-page preview: scale=720:1280, libx264 -b:v 3600k -maxrate 4200k -bufsize 8000k -preset slow, aac 128k (keeps under the 32 MiB artifact file limit)
- Small 1080p share file: 2-pass libx264 -b:v 3200k -maxrate 5000k -bufsize 10000k -preset slow, aac 160k (~27 MB for 63.8 s)

## Not included
Assets (card scans, Minami photo supplied by the user, SFX pack, rembg model) and rendered frames.
