# Worlds index: libraries, scenes, tools and example builds

Read this **when building** (choosing worlds, copying a chain into `work/`), not at the start of a chat. For the beat-by-beat recipes of the approved reels (which world makes which beat), see `format-recipes.md`. House rules are in the playbook (§0 Current rules first). Every world is rendered to a frame folder and played by `kard_reel.py` as a `prerender` scene:
`{"type": "prerender", "frames": "../w_NAME", "world_fn": "<fn>", "world": {...}}`.
Run a world: `python3 <module>.py NAME w_NAME [--part k/2] [t …]` (two halves in parallel, each pass under 10 min; config from env `REEL` or `reel.json`). Stills: `WORLDS=<module>.py python3 tools/keys.py 0 2` (+ `1 2`); full frames: `tools/render_parts.py 0 2 500` (+ `1 2 500`).

## 1. Import chains (copy the whole chain into `work/`)

```
engine/worlds.py
 └─ examples/op16_reel2/op16_worlds.py   (the only op16_worlds; the older Reel 1 subset is archived)
     ├─ examples/video25/cf_worlds.py     explainer / animated-vector worlds
     │   ├─ video26/ns_worlds.py → ns2_worlds.py      (ns_worlds also imports dvn_worlds + glow_worlds)
     │   ├─ video27/pk_worlds.py
     │   ├─ video28/rianti_worlds.py → rianti_v3.py → rianti_trial.py
     │   ├─ video29/mn_worlds.py → trial_worlds.py
     │   └─ video31/salju_worlds.py → toon_worlds.py → xmas_worlds.py → fun_worlds.py   (needs cairocffi)
     └─ examples/video20/glow_worlds.py → examples/dvn1/dvn_worlds.py   (multi-artist / Debut vs Now)
engine/worlds.py
engine/living.py   (layered 2.5D living cards, imports worlds.py)
examples/video20/pl.py   (clean 2.5D parallax)
```

Start from the newest library whose genre fits, and put new motion in a new `*_worlds.py` on top. Each `examples/videoNN/README.md` lists its files and run commands.

## 2. Newest libraries (Videos 26–31)

| Library | Genre / use | Worlds |
|---|---|---|
| `video26/ns2_worlds.py` (+ `ns_worlds.py`) | Pokémon news reel | `notify` (notification storm + crack + burst hook), `cal2`, `calr`, `dmap` (dot-matrix map from real land data + footsteps), `game` (handheld + original 2D platformer, `hh`/`fs`), `rewind` (VHS), `shutter`, `logo2`; from ns_worlds: `shop`, `cal`, `official`, `slam`, `price`, `ticket`, `route`, `fan`, `ring2`, `logo`, `tm2` |
| `video27/pk_worlds.py` | Retro 2D console game, Top-N | `hook2` (CRT power-on + YOUR BINDER inventory, card-locked cursor, falling ? slots), `map` (Tokyo→Jakarta route), stage titles, boss stage, slab towers, platformer twist, SELECT grid; helpers `pix`/`ptext` (pixel lettering = Telegraf tiny + nearest upscale), `crt_on`, `reticle`, `slab`, `hazard` |
| `video28/rianti_*.py` | Artist story (school/RPG) | `desk` (doodles, DITEGUR! stamp, ink flood), `name`, `world`, `flight`, `status`, `flyimp`, `volt`; v3: `crt2`, `itemget2`, `tablet2`, `pika2`, `master2`, `tvcredits`, `shop`; trial `coll` (toploaders, card lifts, 3D Indonesia map + pin) |
| `video29/mn_worlds.py` (+ `trial_worlds.py`) | Illustrator story | `hookA/B/C` (desk-POV speed sketch → doodle → phone ping → binder), `binder`, `minami`, `entry`, `notes`, `par` (stamp parallax), `stamp`, `map` (needs `assets/ne_110m_land.geojson`), `fdive`, `feed`/`reply` (original comment UI), `dragon`/`chase2`/`scenery` (storm, lightning, rain), `macro`, `vault`, `promo`, `hero`; trial `S_trialhook` (storm, gold ray vortex, reticles, flip to the pencil doodle) |
| `video31/fun_worlds.py` chain | Christmas / documentary, 2D cartoon | salju: `advent` (3D advent board), `cardsnow`, `stampmac`, `years`, `vanish`, `binderS`, `search`, `vstamp`, `coin`, `storm`, `pikarow`, `novcal`, `chart`, `wall`, `payoffD`, `chapS`, pinhole `Cam` (mipmapped textures), centred `chip`, `trim`; toon: `toon` (`morning`/`gone`/`google`); xmas: `worldmap`, `gifts`, `pikafly`, `novcal2`; fun: `cardout`, `worldmap2`, `giftpop`, `globe`, `chart3d` |
| `saya-tsuruta/st2_worlds.py`, `tr_worlds.py`, `hud.py` | Artist spotlight, flashlight trial hook | see the folder README |
| `debut-vs-now/v31_worlds.py`, `v31_toon.py` | Museum, cartoon clips (`toon()`, `person()`) | see the folder README |
| `christmas-gifts/v32_worlds.py`, `v32_chara.py` | Story reel with character rig | see the folder README |
| `aura-seeker/v33_worlds.py` | Card auras, pack tear, chat beats, showroom | see the folder README |

**Separate renderer (not a `worlds.py` library):** `tetsu-kayama/` (Video 35) draws real 3D scenes with `r3.c` + `kit.py`: microscope hook, paint dots that form shapes, artist hero shot, painter's table, mini city, comic page, moving boxes, card-art relief, room, reef, page-turning binder, shop. Its `foley.py`, `cover_editor/` and `cover_export.py` work with any reel. See the folder README.

## 3. Video 25 explainer worlds (`examples/video25/cf_worlds.py`)
`swarm` (card storm), `dive`, `port` (3D port), `tower`, `shell` (shell game), `deck`/`deck2` (check deck), `chap`, `layers2` (layer diagram), `binder3` (3D page-turning binder), `ring`, plus `photo`, `evid` (evidence desk + loupe), `split` (full-canvas split), `pair`. Read `examples/video25/README.md`.

## 4. OP-16 libraries (`examples/op16_reel2/op16_worlds.py`)

**Reel 2 worlds (anime-clip format; SKILL.md, history §24):**
- `clipfs`: full-screen anime insert. Crop around the subject with `fx`/`fy`, slow push ≤1.08, light black gradient top/bottom, no letterbox. Two subjects → top/bottom split `split=[{cx, cy, h}, {cx, cy, h}]`; too wide → `band=.62` over a blurred fill; two framings → `fxs=[fx_first, fx_second, switch_frame]`; character line → `animesub=[[text, t0, t1, y]]`; stamps over clips blend as overlay (5th stamp value, e.g. `.9`). Clean frames with `clean_clips.py` / `subclean.py`, extract at `scale=-2:1080`. Per-clip gain = 5th value of a `timeline.json` clip (e.g. `.085`); ambience rms ≈ .03 (`build_audio.py`).
- `vacant2`: lightning reveal, boss card rises from smoke and shatters, VACANT stamp, ice + fire storms carry two cards in, lightning clash.
- `stampcard`: card "file" with rubber stamps (CANDIDATE #1, HIRED, RESIGNED…), labels, drop-in, drain to b/w with frost.
- `days`: DAY 1→10 counter slamming while two cards trade hits (start `t0` after the incoming transition).
- `fireice`: world split diagonally into ice and fire with a card in each half.
- `bigbattle`: one side charges down, the other up, lightning + shockwave, VS, hold the line.
- `vault`: Manga Rare in a glass case, beams + dust, "AMONG THE RAREST" → reticle lock + camera flashes "MOST WANTED".
- `comicpage`: manga panels fly in b/w, lock into the card, colour floods in.
- `mangaglide`, `tenth` (card in front of a boss card + stamp), `rule2` (card-text spotlight, non-collectible content only).
- Helpers: `put_stamp` (worn rubber stamp, `overlay=`), `mhit`, `_ring` (shockwave), `_crop`.
- Engine transition `trans: "burst"` (`xfade_in` ≈ .3): old shot punches in, white-hot ring + streaks + flash, new shot inside the ring. Into big clashes, with ~0.5 s extra hold before it.

**Reel 1 worlds (also in the op16_reel2 copy):**
- `cardw`: generic 3D card shot in noir/arena/studio/ink, continuous camera, optional focus lines, punch-in, impact frames, light sweep (`img, world, h, yaw, pitch, x, y, lines, punch, hit, sweep, foot, glow, card`; `card=False` for boxes).
- `cardhit`: drop/slam with impact flashes and focus lines (`img, bg, drop, impact[], lines_at, h, yaw, glow, foot`).
- `inkcard`: from white, b/w card, ink burst floods it into colour (`img, at`).
- `rule`: card-text close-up, everything dims except the effect box, then narrows (`split`).
- `deal`: cards spin into a 3×2 grid one by one, push-in + sweep: the "more cards in stock" payoff (`cards[6], order, at0, gap, foot`).
- `duel` (VS, `a, b, names, vs_at`), `split`/`splitv` (`hit` / `imgs, names, mid, mid_at, foot`), `payoff` (ring then fan of 3), `battle` (arcade card battle), `clipfull` (older near-full-screen clip insert; rules in SKILL hard rules), story worlds `hook`, `war`, `escape`, `stand`, `legacy`.
- Helper `mhit(c, t, at)`: manga impact frames (2 inverted b/w, 2 white, decaying shake).

## 5. Video 20 + Debut vs Now libraries
**`glow_worlds.py` backgrounds** via `world(name, t)`: `bokeh`, `stars`, `paper`, `forest`, `water`, `ring`, `sun`, `halftone` (older names `noir`, `arena`, `studio`, `gallery`, `manga` still work). Blocks: `chip()` (avatar sticker), `tag()` (white pill), `stamp()`. Scenes: `hook1` (debut grid → VS), `hook2` (ink flood into the NOW fan), `intro` (+ `bwc` b/w→colour on a cue word, `plaque`, `stamp_txt`), `macro`, `pair`, `join` (connecting art, `slide`/`drop`, seams glow, pan along the panorama), `hara` (full-body cut-out in screentone), `hit`.

**`dvn_worlds.py` backgrounds:** `tunnel`, `crt`, `blue` (blueprint), `pmanga` (manga panels filled with Pokémon art cropped from this video's own cards, b/w; "more relatable"). Scenes: `trio` (3 artist panels hook), `tease` (redacted area + pulsing "?"), `chapter`, `year`, `tm` (time machine odometer, cards rush past), `split` (diagonal THEN/NOW; `bot=None` → "?" outline), `design` (blueprint + measurements), `pixel` (photo de-pixelates on CRT), `dex` (original green-CRT scanner: `lock`, `push`, `glitch`, `snap`, `photo_at`; doodle mask from `tools/trace_doodle.py`; never draw the Pokédex device), `eye` (eye aperture opens on the card).

**`pl.py` clean parallax:** traced character layer over an inpainted, blurred, darkened plate; text-lock bands, contact shadow, one continuous homography camera; small shift only (v1 smeared outlines). `SPECS` per card, `lift` for stamps. Config `{"type": "prerender", "frames": "../w_x", "world_fn": "parallax", "world": {"card": "<spec>"}}`. At most 1–2 cards per video, precise trace only.

**Debut vs Now notes:** hook → per-artist chapter (name card → debut → journey → now) → CTA grid of listed stock → FOLLOW US; each artist its own world; covers: one-line headline, full-screen card blurred ~30 % under a black gradient, artists as big as the cards, one solid full-body cut-out with a bottom gradient, 3 cards with the hero big and centred, glow only on cards behind, block centred slightly high. Check that a "now" card isn't a reprint of debut art; flag mislabelled listings to the user.

## 6. Base engine: `worlds.py`, `living.py`, scene types
- `worlds.py`: monochrome worlds (manga panels, noir desk with rain, charcoal bokeh, ink action, arena, gallery, studio), `card3d` (thickness, shadow, reflection, sweep, glow), `focus_blur`, recipes `S_versus`, `S_flip`, `S_payoff`, `S_trialhook` (covers slam in on each name into a fan, `shuchusen()` focus lines), `popout()` (scissor-cut photo frame, person breaks out over the top), `FOOTERS`/`footer()` (two-line credit footer, `frame=True` dashed outline), `quad_warp`. Run `python3 worlds.py NAME OUTDIR [t1 t2 …]`.
- `living.py`: character layer traced along its outline + inpainted plate + locked text; camera-only motion (`use_rig` must be set explicitly); `reveal=(t0, t1, n)` lights the art wedge by wedge. Run `python3 living.py NAME OUTDIR [--stills | t…]`.
- Engine feature history: v3.3 `rank`, `bar_race`, `leaderboard`, `coverflow`, `deal`, `conveyor`; v3.4–v3.6 `versus`, `versus_rows`, `diptych`, `shadow_clones`, `seal`, falling-cards `rain`, `"caption_shadow": "strong"`; v3.7–v3.8 `stage_table`, `player_freeze`, `spotlight` (trace mode + logo drive-through), `flip`, `spot_groups` (`mask_fmt`/`rim_fmt`), `card_lineup` `rows: 2`/`bg_img`, highlight `style: 'band'`, `caption_groups`, `chunk_list`; v3.9 `prerender`, `ink`/`focus`/`page`/`iris` transitions, `lift` highlights on `macro3d` (traced `mask`), `hl_boost`/`hl_glow`, `caption_groups` on any scene; v3.9.2 per-scene `"footer": ["LINE 1", "LINE 2"]` and `caption_groups` checks; v3.9.3 `burst` transition. The Video 11 editorial scenes (`macro3d` + `highlight`/`lift`, `follow` camera, `noir` + `spot`, fly-over `plane`, `cutout`, `card_wall`, `mono_ui`) come from `engine/example_editorial_arita.json`.

## 7. Tools (`tools/`)
- **Voice:** `vo_kws.py VO.wav KW.json` (offline keyword landmarks, pocketsphinx; give phones for names); `vo_pad.py IN.wav GAPS.json OUT.wav --lead .31` (lengthen by stretching chosen pauses with their own room tone, writes `OUT.tmap.json`; where to put length: chapter changes ~1.0 s, debut→now turn 1.3 s, reveal pause 0.8 s, a question 0.6 s, names 0.5 s, others 0.6–0.8 s; example `examples/dvn1/vo_gaps.json`); `vo_tighten.py` (caps pauses; needs `align1.json`).
- **Cut-outs / traces:** `cutout_person.py` (rembg isnet-general-use + matting, `--keep-largest`, `--kill`); `trace_sam.py` → `merge_mask.py` → `grab.py` (SAM → merge + fill → GrabCut; BiRefNet gets OOM-killed); `trace_hero.py`; `trace_doodle.py`; `trace_mask.py` (glyph mask for `lift`); `trace_outline.py` (living cards); `make_masks.py` + `hs_boxes.json` (outline masks + rim lights for `spotlight`/`spot_groups`, needs `rembg[cpu]` `isnet-anime`).
- **Upscale:** `upscale_edsr.py` (4× EDSR; pin `opencv-contrib-python-headless==4.10.0.84`, OpenCV 5 breaks it).
- **Render:** `keys.py` (key frames for `stills`), `render_parts.py` (resumable, budgeted; `WORLDS=<module>.py`, parallax scenes route to `pl.py`).
- **Covers:** `cover_v18.py` (card-focused layout, B/W manga-cover wall, person cut-out hero); per-video cover scripts in each example folder.

## 8. Example builds and configs

| Folder / file | What it is |
|---|---|
| `examples/video26/` … `video31/` | newest builds (see §2 and each README) |
| `examples/video25/` | Counterfeit Check main + trial; trial derived from the main builder |
| `examples/op16_reel2/` | anime-clip reference build (history §24): `build_cfg.py`, `reel.json`, `tighten2.py` (splices a re-recorded VO, writes `timeline.json`), `build_audio.py`, `clean_clips.py`, `subclean.py`, `cover_reel2.py` (split-screen anime still behind the card layout) |
| `examples/op16/` | Reel 1 build: `build_cfg6.py`, `reel.json`, `tighten5.py`, `build_audio.py`, `cover_v19.py`, `cover_reel1.py` |
| `examples/video20/`, `examples/dvn1/` | Glow Up / Debut vs Now builds (`build_cfg2.py`, `build_cfg.py` + `tl.mp()` keyword cues, `cover_glow6.py`) |
| `examples/video18/` | v3.9 reference (`gen.py`, `reel.json`, `reel_trial.json`, `prep.py`, traced Sunday masks) |
| `examples/video17/` | group-art reel (`player_freeze`, `spotlight`, `flip`, `spot_groups`) + VO retime/trial workflow (`retime*.py`, `gen_trial.py`) |
| `engine/example_editorial_arita.json` | Video 11 editorial scenes to copy into a worlds config |
| `engine/example_countdown_most_graded.json` | Ranked Countdown pattern (placeholder card names) |
| `engine/example_rivalry_lore_vendetta.json` | Rivalry Lore pattern (`versus`, `versus_rows`, `diptych`, `shadow_clones`, `seal`, rain slam) |
| `archive/kard-avenue-reel/engine/` | older reference configs (Video 05 `example_3d_illustration_contest.json`, Video 06 `example_brand_mono_delta_reign.json`), archived |

Scripts in example folders use their video's working layout: adjust paths before reuse.

## 9. Render recipe
```
python3 build_cfg.py                      # writes reel.json from the timeline
python3 kard_reel.py reel.json check      # must print OK
for w in <worlds>; do python3 <lib>.py $w w_$w --part 0/2 & python3 <lib>.py $w w_$w --part 1/2; wait; done
python3 kard_reel.py reel.json stills stills.jpg
python3 kard_reel.py reel.json clip p1.mp4 0:28  &  python3 kard_reel.py reel.json clip p2.mp4 28:END
ffmpeg concat p1+p2 (+ amix clip audio), 12 Mbps H.264;  python3 kard_reel.py reel.json page <dir>
```
To fix one shot, re-render only that range with `clip` and splice it in.
