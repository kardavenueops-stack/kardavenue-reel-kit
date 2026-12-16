# Scene and timing reference (engine scene types, config fields, VO timing recipe)

Read this **only when building one of these scene types or timing scenes to the voiceover**, not at chat start. It holds the detailed field tables and recipes from playbook history §11–§21 (`archive/playbook-history.md`), copied word for word so they don't have to be dug out of the archive. **The current playbook (§0 Current rules) wins** wherever a value here is older: colours are black #0a0a0a / white #fafafa only (no navy, yellow, pink or red accents), captions are plain white with `caption_shadow: strong` (no `caption_bg`), transitions are 0.15–0.35 s, the opener is a reversed fly-over, there is no highlighter sound, length is 60–75 s and sounds come from the user's pack only. World libraries and prerender scenes are in `references/worlds-index.md`.

Contents: 1 Core scene types and config (v2.1) · 2 Editorial `macro3d` and highlight fields · 3 v3 look config · 4 v3.1 keys · 5 Scene types v3.3–v3.8 · 6 VO timing and trial recipes · 7 Diptych, fast-VO and yellow-text notes · 8 Cover specifics · 9 Ideas · 10 Video 05 structure and performance

---

## 1. Core scene types and config (engine v2.1, history §11)
**Scene types** (fields in brackets):

| Type | Use for | Key fields |
|---|---|---|
| `hook_mystery` | Opening: known versions ✗ then mystery card reveal | `known:[{img,label}]`, `hero` |
| `hero_stamp` | Big card + ✓/✗ stamp | `img`, `stamp:{kind,label}` |
| `product_intro` | Box + pack + typed date | `box`, `pack`, `date_text`, `subtitle` |
| `card_grid` | Up to 9 cards (set overview) | `cards:[img]`, `keep` (index that stays) |
| `card_lineup` | 2–3 cards compared, heading + credit | `cards:[{img,label}]`, `heading`, `credit`, `riser` |
| `reveal_zoom` | Reveal + zoom into a detail (number, stamp, signature) | `img`, `wipe_from`, `zoom:{fx,fy,tag}` |
| `artist` | Artist avatar centred | `avatar`, `name`, `handle` |
| `featured_cards` | Each card full-size, then fan | `cards:[{img,label}]`, `heading` |
| `stat_chart` | PSA pop bars + counter + highlight | `bars`, `total`, `source`, `highlight:{at,lines}` |
| `cta_product` | Product + stamp (READY STOCK) | `img`, `stamp_text` |
| `broll` | Opener: one slow, steady left-to-right pan across the card, soft fade in (≈2s, carries the start of the hook line) | `img`, `pan:{fx0, fx1, fy, h}`, `caption_bg: true` |
| `end_card` | Closing call to action, every video (full-bleed FOLLOW US! poster, no caption burned in) | `img: 23_follow_us_cta.jpg` |

Every scene also has `dur`, `beat`, `vo` (Bahasa, "kamu") and `caption` (EN). Use `continue_caption: true` to hold the previous caption across a scene. Global options:
- `caption_mode`: `lines` or `chunks`. Chunks are 2–4 word captions, used once the voiceover exists.
- `voiceover`: the attached MP3/WAV, mixed in with sound effects ducked under it. `voiceover_offset` shifts it (seconds).
- `highlight_words`: words shown in yellow.
- `forbidden_words`
- `cover:{img,title}`
- `post_caption`
- `open_decisions`
- `stock_confirmed`: `true` once the user confirms the featured product is in stock
- `ig_handle`: Kard Avenue's Instagram handle, e.g. `"@kardavenue"`

**After the voiceover arrives:** Claude finds where each line starts (pauses via `ffmpeg -af silencedetect`, or the ElevenLabs transcription tool if connected), sets each scene's `dur` to the voice timing (staying inside 45–60s), sets `caption_mode: "chunks"`, adds the `voiceover` path, re-runs `check`, then renders.

**New scene type needed?** Claude adds one draw function + its `_sfx` list + its `_keys` list (stills moments) to the engine and documents it here. It doesn't hand-edit timelines.

## 2. Editorial `macro3d` and highlight fields (history §13, §14, §16, §18, §21)

### `macro3d`, `slam`, `wall` (v3, §14)

**Scene types added in v3**
| Type | Use | Key fields |
|---|---|---|
| `macro3d` | Tilted 3D close-up of a card/pack with depth of field; the camera keeps moving | `img`, `from`/`to`: `{fx, fy, h, rot, tx, ty}` (tx/ty = yaw/pitch, ±.2 max), `focus: {axis: x|y, at, at1 (rack focus), width}`, `dof` (px), `cover` (false = whole object, e.g. pack turntable) |
| `slam` | Drama hit: big words slam in with shake over dim cards + red tint | `words: ["BUT THEN…", "DRAMA"]`, `cards`, `at`, `shake: 1`, `shake_at` |
| `wall` | "Many entries" beat: blacked-out cards on a tilted wall, counter, rapid ✗ stamps, glitch bursts | `cards`, `counter`, `count_end`, `x_at`, `x_step`, `x_tiles` (keep in the middle rows), `tilt`, `scroll`, `glitch: [[t0,t1],…]` (short, ≤.15s each) |

**Options added to existing scenes:** `hero_stamp` `reflect: true` + `h` (glossy floor reflection); `card_grid` `soft: .45` (items fade/rise in one by one); `reveal_zoom` `zoom.pan: .07` (slow left→right drift while zoomed); any scene `mono: true` / `mono_at` (desaturate), `tint: [r,g,b,a]`, `shake`, `glitch`, `punch`. Global: `float` (idle bob), `confetti`, `rays`, `bg_image` exist but are OFF in this style.

### Engine v3.2 keys (§16): transitions, `macro3d` highlight, fly-over, cutout, card wall
| Key / type | Where | What it does |
|---|---|---|
| `"trans": "glitch"` | any scene | Digital glitch cut (RGB split + torn bands, hard switch mid-way). Pair with `sfx [0,"bit8",.35]`. `xfade_in` .25–.3 |
| `"trans": "zoom"` | any scene | Punch-zoom cut: old shot rushes at camera, new one settles in. `xfade_in` .3–.35 |
| `macro3d` `"card": false` | scene | Use the image flat (no rounded card corners) — for article screenshots, artworks, sprites |
| `macro3d` `"highlight": [{box:[x0,y0,x1,y1], t0, dur}]` | scene | **Editorial highlighter**: bright yellow marker sweeps across the words (multiply, text stays black). Boxes are fractions of the image — **measure them with OCR (tesseract), never estimate** |
| `"follow": true` | macro3d + highlight | Camera glides along each line in sync with the marker, then to the next line. Set each `t0/dur` to the VO phrase (silencedetect) |
| `"noir": true` | macro3d + highlight | Detective look: page drained + darkened; only the line being marked is bright, lightly bold and yellow |
| `"spot": {w, h, dark, flicker}` | macro3d | Spotlight on the line + heavy shadow closing in from the edges |
| `macro3d` `"plane": 2.2, "cover": false, "focal": 2600` | scene | **Fly-over**: card lying almost flat (`ty` ≈ 1.35) seen from its bottom edge, camera rises and pushes forward to near-frontal (`ty` ≈ .2, bigger `h`) |
| `artist` `"cutout": true` | scene | Artist photo as a scissor-cut paper cut-out (`photo_crop`, `photo_h`, `photo_y`, `name_y`) |
| `card_wall` | scene type | Full-screen wall of cards on black, slow drift, 3D tilt that changes axis, black fades top/bottom (`cards`, `tile_h`, `cols`, `drift`, `tilt:{tx0,tx1,ty0,ty1}`) |
| `mono_ui: true` | global | Now also turns every accent (yellow/pink/red role text, callout circle and tag) white; navy/purple tints removed engine-wide |

### Engine v3.4 (§18)
| Key / type | Where | What it does |
|---|---|---|
| `versus` | scene type | Pair face-off: two cards slide in from opposite edges, turned toward each other in true 3D, meet as equals; divider + joiner ("+"), name chips. `cards: [A, B]`, `labels`, `joiner`, `h`, `gap`, `joiner_at`, `label_at` |
| `deal` `counter: {label}` | scene | Counter ticks up as each card lands (e.g. "9 · NEW TAG TEAM-GX") |
| `slam` `rain: {cards, n, h, alpha, front, seed, slow, slow_len}` | scene | Cards dropping from the top like real cards (air drag + terminal speed, 3D flutter/tumble, sway, spin), 3 depth layers + blurred foreground cards in front of the words, motion blur, slow-motion beat when the words land |
| `hl_bold: false` | macro3d + highlight | Marked text keeps its normal weight (no bold) |

### Engine v3.9 changes (§21): `prerender`, transitions, highlight styles, noir page, `caption_groups`

- **`prerender` scene type.** It plays a folder of JPG frames (`f_0000.jpg…`, 30 fps, nearest-frame fallback) inside the normal flow, so it gets the same captions, badges, logo and transitions. `frames` is a path relative to `assets/`.
- **New transitions:**
  - `ink`: an ink-bleed wipe
  - `focus`: a defocus cross-dissolve
  - `page`: a page turn
  - `iris`: an iris open
- **Highlight styles on `macro3d` article/insert shots:**
  - default: the multiply marker. It now takes `hl_boost` (brightness) and `hl_glow` (a soft bloom), so the highlighted words are the brightest thing on screen.
  - `style: 'band'`: a translucent band for light text on dark art.
  - `style: 'lift'`: no marker. The object is shown in its real colours, brighter, on the dimmed page.
    - `mask: 'file.png'`: a traced glyph mask, the same size as the image, so exactly the letters light up. Use it for coloured print such as magazine lettering.
    - `text_only` plus `colors`: a quick colour-class mask when there is no traced mask.
- **Noir page** is darkened to 0.30. `spot` sizes are in pixels (for example `w 1050, h 340, dark .80`); never use fractions there.
- **`caption_groups`** on any scene: `[[text, t0, t1], …]`, so captions follow the voice inside one long scene.
- Small fixes: `card_lineup` takes `enter_y`, and the description lookup uses `DESC.get`.

### Artist photo crop (§13)
- **Artist photo:** never stretched. Square crop with the face kept whole (`avatar_crop: [cx, top, size]` as fractions; default is a centred square from the top).

## 3. v3 look config (history §14; colours and captions superseded by §0)
**Look**
- Dark navy background (no `bg_image`), warm bokeh: `"bokeh": [[255,170,80],[120,90,220],[255,90,140]]`.
- `"camera": {"punch": .03, "punch_t": .5, "breathe": .01, "drift": 4, "base": 1.02, "grade": {"sat": 1.1, "contrast": 1.08}}` — small zoom-settle on every cut, gentle handheld drift, light colour grade. Never dizzying.
- Captions: `"caption_style": "plain"`, `"caption_size": 50`, `"chunk_words": 4` — small plain white, soft shadow, no panel, no yellow words.
- `"xfade": .35`. Per-scene `"trans": "whip"` (motion-blur slide, `xfade_in` .25–.35) or `"leak"` (warm orange light leak, `xfade_in` .45). Mix them; don't use the same one twice in a row.
- Sound: `sfx_style: soft`, `badge_sfx: "pop"`, `cut_sfx: "swoosh"`, `sfx_gain` ~.55, `highlight_sfx_once: true` (circle/tag highlight sound only the first time).
- **Never stretch anything.** All 3D uses true rotation (proportions kept). Full-bleed close-ups scale evenly to cover; objects shown whole use `"cover": false`.
- Card scans: cut the white scan corners to transparent PNG before use (flood-fill from corners). If the card itself has pointy corners, so be it: keep them pointy, never add a rounded mask (§0).

## 4. Engine v3.1 keys (history §15)

| Key | Where | What it does |
|---|---|---|
| `"bg_color": [[26,26,26],[10,10,10]]` | global | Flat brand background (centre → edge). #0a0a0a black. Replaces the navy gradient. |
| `"bokeh": [[250,250,250],[150,150,150],[210,210,210]]` | global | Neutral soft light spots (no colour). |
| `"mono_ui": true` | global | Highlight badges and the cover title use #fafafa instead of yellow. |
| `PAPER` / `INK` constants | engine | #fafafa / #0a0a0a used for all text, chips and captions (chip = #fafafa bg, #0a0a0a text). |
| `"slam_tint": [20,20,20]`, `"slam_color": [250,250,250]` | global | Slam scene: dark tint + white words (no red). |
| `"leak_color": [255,236,210]` | global | Light-leak transition colour (soft white, not orange). |
| `"cols": 2`, `"col_gap": 375` | `card_grid` | 2×2 (or any column count) grids. Used for the 4 Mega ex. |
| `"crowd": {cards, h, cols, alpha, speed, blur, tilt}` | any scene | **Moving crowd of cards** behind the scene: columns drift up/down in opposite directions on a slight tilt, dimmed. Fixes "empty / boring" scenes. Negative `speed` reverses direction. |
| `"flare": {t0, t1, y, strength, color}` | any scene | Warm anamorphic lens flare sweeping across (glow + streak + ghost orbs). Paired with the fire whoosh at the start. |
| `"sfx": [[t, "name", gain]]` | any scene | Extra per-scene sounds (e.g. `fire_long` on the hook, `reveal` on a card reveal, `coin` on products). |

## 5. Scene types v3.3–v3.8 (history §17, §19, §20)

### v3.3 (§17)

| Type | Use | Key fields |
|---|---|---|
| `rank` | One countdown beat: giant outlined rank numeral behind a card that swings in in true 3D; the counter rolls to the exact count | `n`, `img`, `count`, `unit`, `enter` (left/right/top/bottom), `side` (1/-1: where the numeral peeks out), `swing: [tx0, ty0, tx1, ty1]`, `h`, `count_at`, `count_dur` |
| `bar_race` | Comparing two numbers: bars grow at the same speed, so the bigger one visibly overtakes | `bars: [{label, value, win}]`, `img` (card above), `race_dur`, `start`, `source` |
| `leaderboard` | Ranking board the video keeps returning to; the bar scale can "zoom out" | `rows: [{rank, name, value, lit, hide, at}]`, `title`, `bars`, `max0` → `max1`, `scale_at`, `scale_dur`, `step`, `source` |
| `coverflow` | 3D carousel: centre card faces the camera, neighbours turn away; advances card by card | `cards`, `labels` (big text over the centre card), `step`, `h` |
| `deal` | Cards dealt from the corners slap down onto a centre pile, each at its own angle | `cards`, `step`, `start`, `h` |
| `conveyor` | "One every N seconds": cards ride a belt in perspective; a ring timer restarts and a counter ticks per card | `cards`, `period`, `h`, `ring: {secs, unit}`, `counter: {label}`, `tilt` |

Also new: `"max_len": 75` in the config raises the 60s limit for one video; `check` now accepts `mystery:` / `flip:` image prefixes.

### v3.5 / v3.6 (§19)
| Key / type | Where | What it does |
|---|---|---|
| `versus` | scene | Pair face-off (v3.4, rebuilt): two cards slide in turned toward each other, joiner (`VS`, `+`, `?`, or ''), labels; balanced on the pair's total width; `card: false` for products; `enter: vertical`; `in_dur` (entrance speed, default .7) |
| `versus_rows` | scene | Two face-offs stacked; each row appears at its own `at` (when that pair is spoken). Use when a line names two pairs fast ("Zed lawan Shen. Nasus lawan Renekton!") |
| `diptych` | scene | Two connecting-art cards (Riftbound Rival/Connecting Overnumbers) drift in, slide together and join into one painting, light sweep over the seam. `join_at` (on the spoken words), `approach` (1.5s), `rest_gap`, `label`, `label_at` |
| `shadow_clones` | scene | Card in colour; darkened red-tinted copies fan out to both sides with ghost trails, shadows creep in from the edges. `clone_at`, `spread`, `tint` |
| `seal` | scene | Procedural carved stone doors (Shurima gold inlay) slam shut over a card (`mode: close`, `seal_at`, dust + thread of light) or grind open with light from the seam (`mode: open`, `open_at`) |
| `slam` `rain` | scene | Falling-cards background (v3.4, rebuilt) — at most one rain slam per video |
| `deal` `counter: {label, y}` | scene | Counter ticks up as each card lands |
| `coverflow` `start`, `label_y` | scene | Delay the carousel so each centred card matches its spoken name; labels below the card |
| `card_lineup` cards `at` | scene | Per-card label time (e.g. each mechanic label on its word) |
| `rank` `num_y`, `num_alpha` | scene | Move the outlined numeral above a wide (landscape) card |
| `"caption_shadow": "strong"` | global | **Default from now on:** white captions with a wide soft dark glow + tight drop shadow, **no box** (`caption_bg` removed everywhere) |

### v3.7 / v3.8 (§20)

| Type | Use | Key fields |
|---|---|---|
| `player_freeze` | **Hook: a video player.** A drawn video-player frame plays an artwork with cards sitting in it. The picture freezes, brackets snap onto one card, and the camera dives into that card. With `pop` it works as a teaser instead: the cards pop into the frame one by one. | `img`, `cards` (list of images), `zoom_card` (index), `freeze_at`, `zoom_at`, `card_h`, `card_y` (0–1 inside the player), `title` (player bar text), `y`, `pw`/`ph` (player size). Teaser fields: `pop: [t…]`, `p0`/`p1` (camera push), `spread` |
| `spotlight` | **Roll call on a group artwork.** The camera moves to each member as he is named. In trace mode the member is lit inside his own outline (with a rim glow), the rest of the picture drops into shadow, and a name chip appears. | `img`, `targets: [{x, y, cx, cy, label, at, mask, rim}]` (`cx`/`cy` = camera framing point; aim so head + body fit and nothing sits on the logo), `h0`/`fy0` (opening wide shot), `h1` (close-up height), `dim`, `rim`, `label_y`. **Logo drive-through:** `overlay: {img, at, w, y, out, dur}`. The logo holds still, then blurs and fades while the camera zooms "through" it, and the blackout fades in (it doesn't pop) |
| `flip` | **Makeover / before→after.** Cards turn over in true 3D from one version to another. | `pairs: [{from, to, at}]`, `h`, `gap`, `y` |
| `spot_groups` | **"Who's who" beat.** One continuous shot over a group artwork. At each step a *set* of members stays lit inside their outlines and the rest drops into shadow. Optional name/role chips pop under them, and the camera glides between keyframes. | `img`, `cam: [[t, fx, fy, h(, 'lin')]…]` (`'lin'` = constant-speed drift into that key; otherwise eased; keep the art covering the frame once `h` ≥ 1920 because there are no hard edge clamps), `groups: [{at, lit: [keys], chips: [{label, x, at, stay}]}]`, `dim`, `rim`, `label_y`, `mask_fmt`/`rim_fmt` (default `hsmask_{}.png` / `hsrim_{}.png`). If `h` < 1920 the picture is framed over its own blurred copy |
| `stage_table` (v3.7) | Stage → table reveal (Video 16 K/DA). | see the Video 16 config |

**Masks for `spotlight` / `spot_groups`:** use `tools/make_masks.py ART.png boxes.json --preview`.
- `boxes.json` holds one loose box per member, in 0–1 fractions of the art. Each box must contain the whole figure; anything outside it is cut.
- The tool uses rembg with the `isnet-anime` model for illustrations, or `isnet-general-use` for photos.
- Always check the preview. Then re-run single members with `--only key` if a mask leaks.
- `tools/hs_boxes.json` is the Video 17 example. It reproduces the six HEARTSTEEL masks with IoU 0.74–0.86 against the hand-tuned ones.

### New options on existing scenes
- **`card_lineup`**
  - `rows: 2` + `row_gap`, `spread`, `fan`: two rows of 3 big cards that fill the frame (no empty band above or below).
  - `t0` + `step`: when the cards start landing and the gap between them (the tap sound follows).
  - `bg_img`: blurred art behind the cards instead of black.
  - Fans of 4–5 cards are also supported.
- **`macro3d` highlight**
  - `style: 'band'`: a translucent marker band, for light text on dark card areas (multiply only works on dark text over light).
  - `spot: {w, h, dark, y}`: a spotlight on the text, so a dark card isn't all dark.
  - Measure `box` on the actual scan: draw the boxes over the image and check them before rendering.
- **`deal`**: `y`, and `qmark_at` (a mono white "?" over a mystery card).
- **Badges**: `until` (badge leaves early).
- **Captions**
  - `caption_groups: [[text, t0, t1]…]`: two caption lines inside one merged scene.
  - `chunk_list`: hand-set caption chunks. Use it to keep a name such as "Anderson .Paak" on one line.
  - Captions now split only on spaces, so a non-breaking space also keeps words together.
- **Conveyor**: the ring and counter can be turned off. **`rank`**: depth entry and prefix.

### Fixes
- **Memory:** long zooms over large art grew the `scaled` cache until a render worker died and the render hung. Trace masks are now warped from a half-res copy (`trace_src`), and the cache is cleared when it holds more than 30 entries.
- **Spotlight offset:** the spot is now drawn with the `OY` offset.
- **`spot_groups` camera:** no hard edge clamps (they made the camera jump when the art crossed the frame size).

## 6. VO timing, re-recorded lines, trial and small-fix recipes (history §20, Video 17)
- **VO retiming** (`examples/video17/retime.py`)
  - Find speech segments with silencedetect (`n=-38dB`, `d=0.12`). Get syllable beats from `beats.py`, at about 0.77 beats per syllable.
  - Map every script line to its segments and check each line by its beat count; one line was mis-split in Video 16.
  - Rebuild the VO with a gap table `G` (line-to-line pauses).
  - Scene boundaries sit at the midpoints of the gaps between speech.
  - Cues are mapped through `M()`. Names in a roll call get gaps of at least 0.3s.
- **Re-recorded line:** append it to the raw VO file at a fixed offset and point that line's segment at it. Match loudness with ebur128.
- **Trial Reel:** the user records only the new hook lines (plus an optional bridge line).
  - `retime_trial.py` puts them in front of the main segments.
  - `gen_trial.py` execs `gen.py` with string replacements.
  - Merge any two lines that share one image into one continuous scene.
- **Small fixes without a full re-render**
  - Render only the changed range: `clip OUT.mp4 a:b`, starting before the scene and ending after the next transition.
  - Splice it in with ffmpeg, using `-t a` on the first input and `-ss b` on the third. Do not use two `trim`s on the same input; that buffers every frame and gets the process killed.
  - Copy the audio from the original.
- **User feedback to apply by default**
  - Fill the frame; no big empty bands.
  - Close-ups frame the head and body and never overlap the Kard Avenue logo.
  - Trace or outline the subject instead of using a round spotlight.
  - Never show the same image across two scenes in a row; make it one continuous shot.
  - Use a glitch between hook scenes.
  - Highlights sit exactly on the text.
  - Camera moves never stop and start mid-beat.

## 7. Diptych, fast-VO and yellow-text notes (history §19)
- **Fast VO beats:** if a line is spoken faster than its visuals can enter (e.g. 1.2s for two pairs), start the shot earlier by shortening the previous shot and speed the entrance (`in_dur` ≈ .35–.45) so cards are fully in before the name is said.
- **Diptych/connecting cards:** confirm both halves line up before building; place the join on the words "satu lukisan" / the payoff question.
- **Highlight on yellow text** (e.g. Riftbound title bars): use `noir` so the marker is visible.

## 8. Cover specifics (history §16, §18, §19)
Yuka Morii / Atsuko Nishida layout: two big glowing cards (mirrored ±8°) running off the edges behind a **large** artist photo (starts just under the logo, objects fill ~y 370–1300), soft fade to black, ARTIST SPOTLIGHT pill, NAME in uppercase, light Bahasa tagline. **Background must differ from earlier covers** and never feel empty: Video 11 used TAG TEAM GX cards flying at different depths + soft light rays + particles, kept dim.

- **Cover:** artist photo with background cut out (flood fill from edges), solid until ~83% height then a short fade; two glowing TAG TEAM cards mirrored ±8°; dim multi-depth TAG TEAM background.
- **Cover (card-focused, Video 14/15):** balanced spacing — in the 3:4 grid crop the gap above the cards equals the gap below the title; two-line title lines tight (≈100px apart at 112px). Background: split blurred art of the two sides (left/right) + soft stage rays + mirrored floating cards + sparkles. Product box can be the hero in front of two tilted signed cards. Title in Bahasa question form ("KAMU TIM ZED / ATAU TIM SHEN?").

## 9. Ideas from history §12

- **Make the cover frame intentional:** a 1s title frame or a clean hero shot so the Reels grid looks consistent.
- **Loop-friendly ending:** end on a frame that flows back into the hook (raises replays).
- **Word-chunk captions** (2–4 words, synced to the voice) once the voiceover exists, like the reference.
- **A series format** ("Cuma ada di China #1, #2…") reuses the same engine with new assets.
- **Batch production:** prepare 3–5 scripts at once, then render them in one session.
- **Own footage when possible** (hands tilting the real card) beats scans for trust, since Kard Avenue's brand is authentication.

## 10. Video 05 structure, performance and asset wish list (history §14)
**Approved Video 05 structure (pattern to reuse):** macro3d hook (face) → whip → reflect hero + badge → leak → macro3d detail stamp → whip → macro3d tilt-down art → grid (facts as badges) → slam "BUT THEN… DRAMA" → wall (counter / ✗ / glitch) → leak → reflect hero (winner) → whip → macro3d with badge → whip → macro3d rack-focus pan (card 2) → whip → macro3d swing (card 3) → leak → macro3d pack turntable (`cover: false`) with date badges → soft one-by-one grid payoff → end card.

**Performance:** macro3d renders straight from the source scan in one warp (~0.4s/frame); a 53s reel renders in ~8–10 min. Use `clip` for single-scene reviews.

**Asset wish list (improves this style most):** scans ≥2000px tall (close-ups enlarge 4–6×), phone footage of a hand tilting each card/pack over a dark table, screen recordings of official results pages. Never use others' event photos without rights.
