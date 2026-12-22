# Kit v3.9.4 notes (22 Dec 2026): Videos 30–33 + current house rules

Engine core `kard_reel.py` is unchanged (v3.9.3). Kit v3.9.4 adds the Video 30–32 world libraries, two shared helpers and every rule learned since the 16 Dec memory import. The playbook §0 carries the current rules and wins if the two ever differ. The "V30–V33" numbers below are the other account's numbering; their folders are named by topic. Past feedback is still a reference, not a fixed template: every video needs a fresh perspective and new animation made for its own scenes.

## Rule #1: every video has its own approach
Each video MUST get its own approach, vibe and genre that come from what it talks about (e.g. hidden Poké Balls → search/flashlight game; debut vs now → museum; Christmas gifts → warm story with characters; game designer → pixel-game look). Pick the genre spice (horror, thriller, fun, editorial, documentary, fantasy, romance...) from the content, then design the hook, UI, worlds, palette/grade, camera and sound around it. Examples in the kit are techniques to learn from, never templates to copy.

## What's new in the kit
- `engine/worlds.py`: `card3d` thickness edge is now a darkened copy of the card face (was light grey `.78`), so no white rim around tilted cards.
- `engine/worlds_ctr.py`: `put_c` / `put_l` place text by its visible glyph box (use for every centred title, kicker, pill).
- `tools/strip.py`: stills strip (one key frame per shot) → `python3 strip.py reel.json stills_v1.jpg`.
- `tools/render_all.sh`: parallel prerender of every world in a config, threads pinned to 1.
- `examples/saya-tsuruta/` (Saya Tsuruta, artist spotlight + trial hook), `examples/debut-vs-now/` (Debut vs Now, museum + cartoon clips), `examples/christmas-gifts/` (Christmas story reel + character rig), `examples/aura-seeker/` (Aura Seeker most-searched: card auras, pack tear, chat/phone story beats, luxury showroom, `S_warp` re-sync). Each has a README.
- `references/kard-avenue-reels-history.md`: standing directions + history V03–V25 (V30–32 below).
- `references/PROMPT-work-claude.md`: the working-style rules block + new-chat prompt.
- `references/reference-reels/README.md`: study notes on the reference reels and the two study videos (Illusion of Novelty, 10 Gaya Sutradara). The videos and frame sheets are not in the repo; ask the user if you need to see one.

## Workflow rules
- Before any full render: post a stills strip (one key frame per shot, in order) for approval. Then every preview/render goes on a published review/editor page, not as downloads. Re-render only changed shots, never the whole reel for a fix.
- One trial reel per video only (if two hook options are picked, combine them into one hook). Only the main reel gets a cover.
- Post a one-line status at each step change; keep a checklist with start times.
- Usage: reuse the newest series module, ask for all assets + VO at once, one stills round.
- Each video gets its own chat/thread; skill/engine maintenance is separate from video making.

## Script rules
- 180–195 words of casual Bahasa VO (~158 lands too short), within 75 s: tighten pauses, then speed up only slightly (atempo ≤1.05). No cringe/formal phrasing. Numbers as words.
- Kallaway "Illusion of Novelty" every time: (1) a new reveal the viewer hasn't heard, (2) contrast with what they believe, (3) urgency/a clock, (4) bullseye proof from a real source shown on screen. Plant a number early ("ingat harga ini") and pay it off.
- A real story, clear POV and viewer relevance (their binder, their packs). Never a market price list ("jualan di pasar"). Indonesian-printed cards are a strong local angle.
- Prices: loose Rupiah ranges ("sekitar tujuh sampai delapan juta"), never exact listing figures. Kard Avenue prices from kardavenue.com listings (they move).
- Fact-check everything with source links, including the user's own script (V30 had a wrong order and an unsourced claim). Physical TCG only, never TCG Pocket.
- VO block: blank line between lines, plus a Google AI Studio style note with phonetic spellings for English terms (S.A.R. → "es-ei-ar").
- Headlines/cover titles: give 4 with different angles and recommend one; "cari yg lain" means completely new angles, not variations.
- Don't repeat: Holiday Calendars, snowflake stamps and Delibird IR (ID) were covered by the earlier Christmas video. Debut vs Now done: Egawa/Arita/Ooyama, REND/Tetsuo Hara/GOSSAN/Nurikabe/mashu, Kouki Saitou/Komayama/Naoki Saito. Sugimori/Komiya/Nishida feel overused: prefer fresher names.

## VO sync (V32 v1 failed: cuts 1–2.5 s early)
Claude can't listen to audio: always get the script text with the VO. Detect segments with `silencedetect` (n=-38dB d=0.12), count syllable peaks (≈0.7–0.76 × syllables), map words to segments with a DP, check each sentence fits, and verify cue words (prices, names) land inside their shot before rendering. Keep pauses between hook lines short (gap after the hook ≈1.3 s; 1.9 s felt still). Tighten pauses, never speed the voice past atempo 1.05.

## Look and motion
- Every line gets its own immersive drawn world (diorama, museum, game UI, snow globe, map, room) with moving particles, big type and depth (shadows, rim light, layering). Cards on plain black or flat plain backgrounds read "biasa"/"too empty and kaku".
- Pace: a new scene every 1.25–2.5 s, varied POV, drama on key beats. Hooks must never be "biasa" (e.g. a "Can you spot it?" challenge, a flashlight search).
- Camera: natural gaze motion: fixations ~0.3–0.5 s with tiny drift, minimum-jerk shifts ~0.35–0.6 s. No hard punch/shake on the whole frame, no zoom pulses on page turns. UI text stays fixed (never shaken).
- No big impact/burst effects on card entries ("huru hara"). Balance effects across all chapters/artists, not front-loaded.
- Cards sit physically inside the scene (perspective, contact shadow, matching light, interaction like dust being blown off), never a flat sticker. Hero card near frame centre, no badge over it, props off the footer.
- Card scans: trim white scan margins, keep the card's real corner shape (cut away only the white scan corners; pointy stays pointy), never stretch; upscale anything under 700 px wide (`tools/upscale_edsr.py`) before close-ups.
- Few small text badges: viewers can't read them fast; showcase the card. Badges/chips well below the logo (logo y 150–176; nothing above ~y 280; chapter chip centre ~y 305).
- Never reuse a past video's hook style or text-box/HUD look; each video's UI comes from its own content (V30 game quest box, V31 museum placard, V32 kraft gift tags).
- Cartoon clips across several shots (drawn people, hands, scenery, action like pack ripping): detailed, clearly drawn people (faces, hair, clothes, shading), a distinct main character with a fixed look, POV shots facing the other person. Avoid close-up drawn POV hands holding cards ("serem"): use plinths/display stands. Per-chapter mood/grade, framing by meaning (learn the light/palette/aspect/camera system, not a 3D look).
- Layouts must read clearly (messy piles = "berantakan"). Choice shots focus on the items, no "CARD?/BOX?" text.
- Artist reels: model them on the Rianti Hidayat and Kazuki Minami references. One unique visual approach per video that comes from the subject (Rianti designs games → pixel-game animation). The person is the hero (cut-out, rim light, halftone poster wall, pop-out over a frame), graded to the scene (key light, halo, shadow); never a small photo in a panel. Labels never cover a face.
- Backdrops for trainer cards etc. from the card's own art (blurred + matching fx), not a generic stage.

## Covers
- Logo top centre ~y163; hero visual y≈220–1290 (best shot of the reel, e.g. artist cut-out + cards); yellow tracked kicker; big white 2-line title (~130 px); dark bottom; no HUD/UI boxes.
- Must survive the IG profile grid 3:4 centre crop (y 240–1680): kicker ~y1305, title lines ~y1425 / ~y1560.
- Centre text and pills on visible glyphs (`worlds_ctr.put_c`, `chipT`), never on `text_rgba`'s padded box. Keep kicker letter-spacing tight (track=10 was too wide).
- Side items mirror (opposite tilts), never share one tilt. Bigger people/items read better. Smooth smoothstep fades (no visible gradient line), detailed backgrounds (halftone wall, panel seams, spot beams with dust, grain).
- Spelling: "Poké Ball" (two words).

## Rendering
- ~4 s/frame per process on 4 CPUs. Render worlds in parallel parts in the background (`tools/render_all.sh`), with `OMP/OPENBLAS/MKL_NUM_THREADS=1` and `cv2.setNumThreads(1)`; use 2 parts on machines with little RAM (4 got OOM-killed).
- `pip install opencv-python-headless` in a fresh container. `rembg` (`isnet-general-use`) cut-outs work well for people.

## Assets
- Fetch assets yourself first: images.pokemontcg.io `*_hires` (733×1024) beats Limitless LG (460×640); pkmncards, Bulbapedia (archives.bulbagarden.net), TCGplayer image CDN (`tcgplayer-cdn.tcgplayer.com/product/<id>_in_1000x1000.jpg`, also Kard Avenue listing images), static.tcgcollector.com. Report pixel sizes, verify each is the right card.
- If a host is blocked, say exactly which hosts and what each one serves, ask the user to allow them, then retry.
- Sound: only the user's pack in `assets/sfx/` (48 kHz; incl. notify, hiihuu, mclick, bell). Soft, a light sound per card motion, nothing sharp.


## Lessons from Video 33 (21–22 Dec)
- "Most searched" = what the community wants + the art, not price or rarity. Rarity-vs-rarity twists are weak. No prices or stock plug when the brief says "real entertainment"; still name the set and show the box big, then the pack big, then the line-up.
- Script: tie every line to the viewer ("kamu") and art beats to the actual artwork; a pack-opening "bayangin" hook + a friend's reply works; rank on screen, don't count "nomor lima, empat" in the VO; no blunt put-downs of a card; close with the usual CTA ("Kamu suka cerita kaya gini? Follow Kard Avenue biar nggak ketinggalan cerita kartu lainnya!"), no comment-bait. 190–200 words.
- Motion: no wobbly/rotating cards (`card3d` roll is in RADIANS: roll=-3 flipped a card); "too still" card shots get a chase cam / sonic boom / camera swing instead; vary repeated card shots with a new effect each; calm "huru hara" stretches; the whole video must not feel "lesu": motion that fits each scene, timing like V30/V31.
- Headline badges never move with the camera (draw them after the camera pass); no big text like "1 DETIK", let visuals carry it; no headline bands on shots where the visual speaks.
- Rooms: Arsya prefers daytime, detailed rooms (window + curtains, binder shelf, posters, desk + lamp, plant, rug); props need shading, never flat shapes; change backgrounds instead of repeating one wall; same-size items in a line-up; orbit rings: small cards low, only the front-centre card big.
- Story beats as real cartoon clips (person, hands, phone, photo-then-send). Lock-screen notification before opening a chat. Camera shutter flash stays under the hands.
- VO sync: lines with spaced-out English terms ("Special Art Rare") split into extra short segments; trust Arsya's ear over peak counts, and re-time with `S_warp` rather than rebuilding worlds.
- Cover (V33): shorter headline = bigger type (112 → 140 px); tight letter and line spacing; the yellow kicker is its own group: gap card→kicker = gap kicker→title (~32 px), title lines closer together than that; hero card big (~990 px tall); Arsya tunes kicker position to the pixel.
- Assets: Limitless `tpc/M7/M7_{n}_R_JP_LG.png` for JP sets (no secret rares early on); official pack/key art from pokemon-card.com; ask for hi-res scans before macro shots (EDSR model download may be blocked).

## Reel log V30–V33
- **V30 Saya Tsuruta "hidden Poké Balls"** (17–18 Dec): v1 "too empty and kaku"; v2 approved (FPV binder hook, game HUD, quest box, smooth top-down page turn). Trial v3 approved: flashlight-in-the-dark + stepped crash-zoom with viewfinder. Arsya supplied an AI-upscaled photo, better than EDSR. `examples/saya-tsuruta/`.
- **V31 Debut vs Now: Kouki Saitou / Akira Komayama / Naoki Saito** (18 Dec): museum theme, dusty-debut scenes, cartoon clips; final v4 + cover v9. Komayama is female and has no public photo (profile icon in a tile). `examples/debut-vs-now/`.
- **V32 Christmas gifts "card or box?"** (18 Dec): v1/v2 price ladder rejected; locked script = three people, one card-or-box choice per budget (Chaos Rising pack / Lugia 30th Celebration ID / Umbreon ex SAR JP). Final v3 + cover "NATAL SUDAH DEKAT / KADO TERBAIK BUAT TAHUN INI!". `examples/christmas-gifts/`.
- **V33 Most searched cards · Aura Seeker (JP M7)** (21–22 Dec): night dojo + card auras, pack-tear hook, chat story beats; v5 final (re-synced with `S_warp`) + cover v15 "PALING DICARI / DI AURA SEEKER!". `examples/aura-seeker/`.
