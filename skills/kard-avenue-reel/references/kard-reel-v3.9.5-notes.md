# Kit v3.9.5 notes (23 Dec 2026): Video 35, Tetsu Kayama

> **MAIN RULE: everything from Video 35 (Tetsu Kayama) is reference only, never a template.** Every video gets its own approach, vibe, genre, world, palette, layout and movement, based on its own content. Learn how the scenes were thought out. Do not copy the look, scenes or hook.

Adds to `kard-reel-v3.9.4-notes.md` (still in force). Playbook §0 wins if anything differs. The engine core `kard_reel.py` is unchanged (v3.9.3).

**For style, layout, movement and approach, read `style-motion-guide.md`.** That guide is the main reference from this video; the code is there for when a scene is rebuilt.

## New in the kit
`examples/tetsu-kayama/` (README there):
- **Material renderer** (`r3.c` + `kit.py`): real 3D scenes on CPU with soft shadows, depth of field, glass and paint material. About 1.6 s per 1080p frame on 2 CPUs. For micro shots and detailed miniature worlds.
- **Flat paint look** (`paint()`): turns a card scan into flat gouache dabs that survive extreme close-ups.
- **Soft foley kit** (`foley.py`): sounds for actions the user's pack does not cover.
- **Cover editor + magnifier** (`cover_editor/`, `cover_export.py`): draggable cover, exports at 1x or native 2x (2160x3840).

## Reference scene: the artist's photo (the user's favourite reference; layout and motion)
`sH.py` `herof`, 13.98–15.32 s. One option for artist reels, only if it fits the content, and then with a new world, palette, card set, layout and movement.
- **Layers, back to front:** sunburst of paint strokes behind the head → six of the artist's cards fanned in two mirrored columns → the artist's cut-out, large and centred with a warm rim light → the name in thick 3D letters standing at the waist, in front of him → loose paint dabs in the air at several depths.
- **Motion (1.3 s, everything overlaps):** he rises from below in 0.42 s; the cards open out from behind him one by one (0.045 s apart, 0.5 s each); the two name words fly in from opposite sides, turning to face us (0.38 s, 0.16 s apart); the sunburst turns slowly; the camera swings left to right while pushing in on one eased path.
- **Why it works:** he is the hero and never a small photo, the face stays clear, and every layer moves at its own depth.
- The photo itself is never altered: light and rim only.

## Rules learned
**Close-ups and material**
- Tiny details must not look like beads or grains ("geli"). Make them flat dabs with a paint material.
- Micro scenes need the most detail: texture, tiny props, real light.

**Objects**
- Overlapping 3D letters or props need separate depth planes. They may overlap on screen but never cut through each other, including while they fall, land or jump.
- Page-turn scenes: every page has different cards, and the page left open at the end shows cards not seen before. A repeated page reads as a glitch that jumps back.
- When fixing a range, re-render to the end of the shot. Stopping halfway leaves a small jump at the seam.

**Sound**
- Match the sound to what is on screen, not to the cut. Repeated camera clicks were rejected. `tap.wav` is the same file as `shutter.wav`, so using "tap" for landings plays a camera click.
- No rustling or scratchy sounds ("grasak-grusuk") on soft scenes. Use a smooth whoosh for travel and a soft rising "bloop" for each shape that lands.
- Drawing or painting: one gentle sweep that follows the hand, not a brush stroke on repeat.
- A lens change gets a lens-mount click: short twist, then a two-stage lock (`foley.mount`).
- Send sound examples first on the review page, with a switch that keeps the playback position. Swap audio with `-c:v copy` so an approved picture is never touched.

**Script**
- No lines that explain what viewers can judge for themselves.
- The payoff names cards found in Kard Avenue listings, with the illustrator checked on the card photo.
- Google AI Studio style notes are in English.

**Cover**
- Plain words beat clever ones: "pointillism" was hard to read, and "titik" alone was unclear. Say what the thing is ("GAMBARNYA DARI / TITIK-TITIK CAT?!").
- Show the idea as well: a magnifier on the Pokémon's **face**, never on card text.
- Artist large with clear space under the logo; kicker close above the title; dark gradient starts low (about y 1095) so the picture stays bright.
- Titles longer than about 13 characters a line get small. Offer a shorter version with bigger type.
- Export at 2160x3840 when asked. Render text and logo natively instead of enlarging a 1080 file.

## Reel log
- **V35 Tetsu Kayama** (22 Dec): microscope hook into a card, dots become a moon, sun and Pikachu, artist hero shot, painter's table, mini Berlin that turns into a comic page, moving-day Machoke, Dottler, Salvatore, jungle, reef, binder, shop. Picture approved on the first full render; later fixes were sound (3 rounds), the last binder page and the overlapping "2023". Final: v4 + 2x cover.
