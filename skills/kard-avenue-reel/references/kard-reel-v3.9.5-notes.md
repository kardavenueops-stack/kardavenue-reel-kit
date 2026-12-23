# Kit v3.9.5 notes (23 Dec 2026): Video 35, Tetsu Kayama

> ATURAN UTAMA dan urutan prioritas ada di bagian atas `SKILL.md` dan playbook §0.

Adds to `kard-reel-v3.9.4-notes.md` (still in force). Playbook §0 wins if anything differs. The engine core `kard_reel.py` is unchanged (v3.9.3).

**Wajib di setiap video:** baca `references/style-motion-guide.md` setelah script dikunci dan sebelum merancang scene, bukan di awal chat. The code is only for when a technique is needed.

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
The mistakes not to repeat are in the playbook §0 checklist. Also:
- Micro scenes need the most detail: texture, tiny props, real light.
- Smooth whoosh for travel, soft rising "bloop" for each shape that lands. A lens change gets a lens-mount click: short twist, then a two-stage lock (`foley.mount`).
- Send sound examples on the review page, with a switch that keeps the playback position. Swap audio with `-c:v copy` so an approved picture is never touched.
- The payoff names cards found in Kard Avenue listings, with the illustrator checked on the card photo.
- Google AI Studio style notes are in English.
- Cover titles longer than about 13 characters a line get small: offer a shorter version with bigger type. Export at 2160x3840 when asked, rendering text and logo natively instead of enlarging a 1080 file.

## Reel log
- **V35 Tetsu Kayama** (22 Dec): microscope hook into a card, dots become a moon, sun and Pikachu, artist hero shot, painter's table, mini Berlin that turns into a comic page, moving-day Machoke, Dottler, Salvatore, jungle, reef, binder, shop. Picture approved on the first full render; later fixes were sound (3 rounds), the last binder page and the overlapping "2023". Final: v4 + 2x cover.
