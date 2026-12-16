# Format recipes (Videos 26–29): reuse these worlds, do not rebuild them

Read this when you build a reel, together with `worlds-index.md`. Each recipe lists the approved reel beat by beat: the world (`world_fn`) that made it, its length, the transition into it, and what to change for a new topic. The numbers come from the approved `reel.json` of each video (`examples/videoNN/`).

**How to use a recipe**
1. Copy the library's whole import chain into `work/` (index §1), plus its `build_cfg.py` as the starting point, and copy `assets/` (including `ne_110m_land.geojson`) next to it.
2. Pick the recipe that matches the topic. For each beat, **reuse the same world** and change only its parameters (cards, labels, dates, numbers, cue times). The parameters are in the video's `reel.json` and the world's function signature.
3. Only if a beat has no matching world, write a new `*_worlds.py` on top of the chain and build it from the same helpers (`chip`/`label`, `dust`, `rays`, `flare`, `dof`, `card3d`, `quad_warp`, `mhit`), in the black/white palette (§0 Look). Never start a reel from a blank file or a new look.
4. Before any full render: render a **stills sheet** from the copied worlds with the new assets (`kard_reel.py reel.json stills`) and compare it with the reference reel's frames. If it looks flatter, more colourful or simpler, fix that first.
5. Keep what made these reels work: a new picture every 1.5–2.5 s, a close-up and a variant showing in every card beat, mixed transitions from the existing set, 2–3 self-drawn animation beats.

## A. Illustrator story (Video 29 Kazuki Minami, 63 s, `mn_worlds` + `trial_worlds`)
| # | Beat | world_fn | s | into |
|---|---|---|---|---|
| 0 | hook: speed sketch of the art, doodle, phone ping, binder | `hookC`/`binder` | 4.9 | – |
| 1 | artist photo, name, role (noir spot) | `minami` | 2.1 | glitch |
| 2 | the contest + FIRST TIME stamp | `entry` | 3.6 | ink |
| 3 | the problem: blank page, sticky notes | `notes` | 2.5 | page |
| 4 | the inspiration, medium close-up pan + parallax | `par` | 4.3 | leak |
| 5 | the card born, promo number | `hero` | 4.4 | burst |
| 6 | scale of the contest: world map + counters | `map` | 4.1 | whip |
| 7 | the win: dive into one frame, starburst GRAND PRIZE | `fdive` | 3.3 | zoom |
| 8 | the artist's quote | `minami` | 2.7 | glitch |
| 9 | audience reaction: comment feed | `feed` | 4.2 | whip |
| 10 | no reply | `reply` | 4.4 | glitch |
| 11 | two years later: the new card reveal | `dragon` | 3.4 | burst |
| 12 | #1 chase badge | `chase2` | 1.9 | zoom |
| 13 | old vs new, diagonal split | `scenery` (`dsplit`) | 3.8 | ink |
| 14 | macro glide over the new art | `macro` | 3.0 | focus |
| 15 | the box: card rises out, READY AT KARD AVENUE | `vault` | 5.1 | whip |
| 16 | the promo print (JP), PRE-ORDER | `hero` (`promo`) | 2.9 | burst |
| 17 | FOLLOW US! | `end_card` | 2.8 | – |
Change for a new artist: names, years, entry counts, cards, the quote, the audience beat (or swap it for another 2D UI beat), the box shot. Needs `assets/ne_110m_land.geojson` for `map`.

## B. News / explainer (Video 26 Switch Pikachu & Eevee, 60 s, `ns2_worlds`)
Hook `notify` (notification storm, crack, burst) 2.8 → `cal2` date calendar 1.1 → `official` 1.9 → `photo` close-up of the box name 1.5 → `slam` 1.9 → `dmap` dot-matrix map 1.7 → `cardw` dock 2.1 → `photo` buttons 1.5 → `cardw` back 1.2 → `photo` silhouettes 1.9 → `rewind` VHS 2.2 → `game` handheld + 2D platformer 3.7 ×2 → `cardhit` box 2.7 → `photo` limited stock 4.1 → `dmap` launch party 3.0 → `calr` date range 2.4 → `shutter` 2.5 → `logo2` 2.3 → `dmap` footstep trip 5.2 → `fan` 1.6 → `ring2` CTA 3.1 → end card. Transitions: zoom / whip / glitch alternating, `leak` once.
Change: the product, dates, places (the `dmap` points), the 2–3 self-made animations, close-ups on real details.

## C. Top-N countdown (Video 27 Top 5 Pikachu, 67 s, `pk_worlds`)
Hook `hook2` (CRT power-on, YOUR BINDER inventory, cursor, falling ? slots) 3.3 → `map` route 5.0 → `stage` (#5) 0.8 → `hero` card 3.0 → `cal` 1.5 → `score` 4.4 → `stage` #4 → `hero` → `box` → `stage` #3 → `hero` → `ispy` 3.4 → `views` 3.0 → `stage` #2 → `photo2` → `boxes` → `photo2` → `boss` 1.9 → `cardhit` #1 1.7 → `slabs` 3.0 → `towers` 2.6 → `nopack` 2.9 → `platform` 4.3 → `select` 2.0 → `zoomsel` 2.6 → end card.
Each rank = a `stage` title (0.7–0.8 s, glitch) + a hero shot + a proof shot; every repeated beat gets a different entrance. Change: the ranked items, their data, the hook object (never the previous video's hook).

## D. Artist story with game/school world (Video 28 Rianti Hidayat, 64 s, `rianti_*`)
`desk` doodles + DITEGUR! stamp 6.9 → `sleeve` 0.9 → `name` 3.7 → `crt2` 4.3 → `world` 2.7 → `flight` 1.6 → `status` 3.3 → `itemget2` 3.5 → `tablet2` 3.4 → `sheets` 4.0 → `flyimp` 2.8 → `pika2` 6.3 → `master2` 2.9 → `volt` 3.6 → `desk` (`dusk`) 1.6 → `tvcredits` 5.0 → `shop` cabinet 3.9 → end card. Needs `assets/sea_map.json` (in `examples/video28/assets/`) for the flight map.

## E. Look checklist for every recipe
- Black #0a0a0a / white #fafafa; colour only from card art; no coloured worlds.
- Logo top centre on every scene except the end card; Telegraf; the two-line footer; end on the FOLLOW US! poster.
- At least one macro close-up, one card variant showing (older/newer print, JP print), one 2D drawn beat followed by a 3D shot.
