# Kard Avenue Reel Playbook

Instructions for making Kard Avenue card-story Reels with Claude. Read **§0 Current rules** and the newest numbered section first in every new video chat.

**This playbook always wins.** Older script docs (`claude/video-NN-*.md`) are content records only: their facts, lines and assets can be reused, but voice, register ("kamu"), format, layout and workflow always come from this file, even where an old doc says otherwise (e.g. Video 01's "Zandhira" / "lo").

Engine, world libraries, tools and example configs live in the GitHub repo `kardavenueops-stack/kardavenue-reel-kit` (`skills/kard-avenue-reel/`). World libraries, scenes, tools and the render recipe: `references/worlds-index.md` (read when building). Script structure reference: `references/reference-thefinecard-style.md`. Scene-type fields and the VO timing recipe: `references/scene-reference.md` (read only when building that scene type or timing scenes to the voiceover).

**History:** the old sections §1–§24 (engine v2.1 → v3.9.3, Videos 04–24) are in `archive/playbook-history.md` at the repo root. They are not read at chat start. Every rule still in force was carried into §0 or §1 below; open the archive only for the background of a rule or an old scene type.

---

## 0. CURRENT RULES (read first) — updated 23 Dec 2026 (kit v3.9.5)

This is everything that applies now. **Kit v3.9.5:** also read `references/kard-reel-v3.9.5-notes.md` and `references/kard-reel-v3.9.4-notes.md` (method, VO sync, look and motion, covers, reel log) first; where it differs from this section, this section wins. **Whoever adds a new numbered section must update this section in the same commit.** Also read the project memory files for Kard Avenue reels (per-video feedback) and the newest numbered section (now §28).

### ATURAN UTAMA
Setiap video punya approach, vibe, genre, dunia, warna, layout, dan gerakan sendiri, sesuai kontennya. Video lama, termasuk Video 35 (Tetsu Kayama), hanya reference.

Urutan kalau ada yang bentrok:
1. Instruksi user di chat video itu
2. Project instructions
3. Playbook §0
4. Notes v3.9.5 dan v3.9.4
5. `references/style-motion-guide.md` dan folder `examples/` (hanya reference)

**Wajib di setiap video:** baca `references/style-motion-guide.md` setelah script dikunci dan sebelum merancang scene, bukan di awal chat.

### Checklist kesalahan yang jangan terulang (semua video)
**Saat stills**
- Detail mikro tidak boleh terlihat seperti butiran (bikin geli): buat gepeng, material jelas (dab cat).
- Kartu tidak terbalik, terpotong, tertutup properti, atau mengintip sebelum waktunya.
- Close-up ke wajah atau detail yang disebut VO, bukan jatuh ke teks kartu.
- Objek dan angka tidak mepet pinggir layar.

**Saat bergerak (cek frame demi frame di bagian ramai)**
- Objek 3D tidak saling tembus, termasuk saat jatuh, berputar, atau lompat: beri jarak depan-belakang.
- Kartu tidak menembus kotak; sisi belakang tidak kosong saat berputar.
- Binder: tiap halaman kartunya beda (halaman berulang terlihat glitch); halaman terakhir berisi kartu baru.
- Render ulang sampai akhir shot, jangan berhenti di tengah (jadi lompatan).

**Sound**
- Sound pack diutamakan (`assets/sfx/`, map §1.4); foley `examples/tetsu-kayama/foley.py` hanya kalau tidak ada yang cocok, kirim contoh dulu.
- Klik kamera tidak dipakai berulang (`tap.wav` sama dengan `shutter.wav`).
- Suara cocok dengan benda di layar; tidak ada gemerisik di scene lembut.
- Suara melukis: cukup satu sapuan halus yang mengikuti tangan, tidak keras dan tidak berulang.

**Script dan cover**
- Tidak ada kalimat yang menjelaskan hal yang bisa dinilai penonton sendiri.
- Headline harus langsung jelas: tanpa kata sulit atau menggantung ("pointillism", "titik" saja).
- Kaca pembesar boleh dipakai untuk menunjukkan ide headline, tapi menyorot muka Pokémon, bukan teks kartu.
- Orang di cover besar (ada ruang di bawah logo), kicker dekat judul, gradient mulai rendah (y≈1095).
- Klaim yang belum ada sumbernya ditandai sebelum dipakai.

### Engine and worlds
- `engine/kard_reel.py` **v3.9.3** with prerender worlds (repo `kardavenueops-stack/kardavenue-reel-kit`, `skills/kard-avenue-reel/`). If the version line isn't v3.9, stop and ask for the latest kit. Never use the old Project engine files. Never edit the engine core in a video chat; engine changes go through the skill-update chat.
- **Start from the newest library that fits** (by topic: `saya-tsuruta` artist spotlight, `debut-vs-now` museum, `christmas-gifts` story with characters, `aura-seeker` most-searched; also Videos 26–31: `ns2_worlds`, `pk_worlds`, `rianti_trial`, `trial_worlds`/`mn_worlds`, `fun_worlds` chain), not from Video 25's `cf_worlds.py`. Copy the whole import chain into `work/` (always the `examples/op16_reel2/` copy of `op16_worlds.py`) and put new motion in a new `*_worlds.py` on top. Chains and world lists: `references/worlds-index.md`. `examples/tetsu-kayama/` is reference only: open it only when the video needs one of its techniques.
- The Video 11 editorial scenes stay approved and mix with world shots: article / card-text close-ups with the highlighter, camera following the text, noir + spotlight.
- **Self-made animations beat zooms on weak photos:** 2–3 per video (maps, calendars, game-style visuals, time jumps, diagrams), drawn as 3D worlds whenever a line has no strong photo (numbers, places, processes, the viewer's own collection). Charts, calendars and lineups are 3D with the camera following the action, not flat.

### Pick the format by topic (never the same pattern twice in a row)
| Topic | Format |
|---|---|
| One Piece / Pokémon / Riftbound story or lore | **Anime-clip reel** (SKILL.md format; history §24), 2–3 moments, split big lore into a series |
| News, how-to, education ("your collection") | Explainer worlds (§25, Video 26 news reel) |
| One illustrator / mangaka | Illustrator story: the Video 29 (Kazuki Minami) recipe in §27, with 2D + 3D animation worlds; editorial highlighter scenes |
| Several artists, then vs now | Debut vs Now / Glow Up (`dvn_worlds`, worlds-index §5) |
| Top-N, data | Ranked countdown (Video 27 retro-game genre) |
| Rivals / one lore story | Rivalry Lore: one story per reel, split broad topics into separate reels |
| New set and its products | Set preview: one scene per product |
| Engagement polls | "Pilih Satu" this-or-that (Video 24) |
| Seasonal / Christmas, story-driven | 2D cartoon + 3D worlds (Video 31). The "In This Town" toy-town style (Video 30) is its own skill, `kard-avenue-in-this-town` |
Every video gets at least one new motion and one heavy effect. Never reuse the previous video's hook animation. Mix eras and cards; don't repeat the same card scene after scene.

### Hook
- **Relate to the viewer first** (their collection, their cards, something they do), **then the news or fact as proof**. Boss rule, 8 Dec 2026.
- Don't make it too obvious: hide the answer, lead with the surprise; never tell viewers they already know it. News hooks must be fresh (not months old). A hook needs drama, genre or fun, never an empty UI.
- A card opener is a **reversed fly-over** (starts close, pulls back and tips away), or a new move that fits the video; no lens flare on the opening. The opening must never feel empty: use real images, not only motion graphics. Use a glitch between hook scenes.

### Script
- Bahasa, **"kamu"** register (never "lo"), calm storyteller, story-like natural spoken lines; poll/engagement reels energetic and friendly. No hard selling in the VO (selling goes in the post caption). Numbers written as words for the recording. Captions English, max 3 lines (max width 900 px), no orphan word, names kept on one line (`chunk_list` / non-breaking space); one caption per shot, matching what is on screen.
- **180–195 words for 60–75 s.** Stay within 75 s: tighten pauses first, then speed the voice up only slightly (`atempo` ≤1.05). Anime-clip reels need room for clip sound and character moments, so about 145–165 words. `max_len` raises the limit for one video when the user asks for a longer cut.
- Structure: Hook → story beats → proof → payoff (soft CTA) → FOLLOW US! end card (follow Kard Avenue + download the app). Story simple and linear for non-fans; give every fact enough context (what the exam was, who someone is) and put dates in both VO and caption. No "number 1, 2, 3" lists in story reels.
- **The script doc is the single source of truth:** captions, script doc and editor page match word for word (the engine's `script` command generates the doc from the config).
- Facts: 2+ sources (lore: the official biography + 2 more; prefer official product copy for product claims; keep the simple official version of a story, no later retcons), exact numbers, the month and source on screen ("PSA · JUNE 2026", "as of [date]") and re-checked on posting day, never overclaim ("considered", "standard art", "one of the most wanted"), monthly figures never shown as all-time, averages labelled. Don't reuse facts already used on the same subject. Check that a "new" card isn't a reprint of older art. Flag mislabelled Kard Avenue listings to the user.
- Comparisons with athletes or other real people: names as text only, no photos.
- Product beats = **collectible angle, never gameplay** (no card effects, cost/power, box odds). Talk rarity, art, "first set with…", Japanese prints in stock.
- Stock: "in stock / ada di Kard Avenue" only after the user confirms (`stock_confirmed`); a card found on the kardavenue.com listings counts (search `kardavenue.com/search?keyword=…` in a browser; no listing → no stock claim, pivot the payoff to what is listed). Never claim consignment cards as stock. Prices only in **Rupiah**; **no prices in Riftbound reels** ("segera hadir" until stock arrives). Never mention TGA.

### Voiceover and timing
- The user's own recording (any tool); one file, no music. Map every line to the real recording (silencedetect pauses + syllable counts, confirmed by landmarks); never estimate. Visuals start exactly on the spoken word; nothing reveals early. After rendering, check no speech crosses a cut (except deliberate mid-sentence splits) and frames at cue words show the right card.
- If a line is spoken faster than its visuals can enter, start the shot earlier (shorten the previous one) and speed the entrance so the cards are in before the name is said.
- Tighten pauses (0.32 s between lines, 0.22 s inside, 0.42 s after the hook, 0.62 s only for an emotional beat); speed up only slightly (`atempo` ≤1.05) and only when needed to fit 75 s. Too short → `vo_pad.py`, and tell the user where.
- Voice clean-up: light studio chain only (highpass, light denoise, de-ess, EQ, gentle compression, limiter). To slow or re-pitch, use ffmpeg `atempo`/`asetrate`, not rubberband (it made the voice tremble/echo). A re-recorded line is spliced in level-matched (ebur128).
- Anime-clip reels: plan VO breaks for the character's own sound (laugh, cry, famous line), marked `[SFX: …, ep X mm:ss]` in the recording block.
- Trial Reel: only the new hook lines (+ optional bridge) are recorded and spliced in front of the main VO; the rest stays the same (merge lines that share one image into one scene). Slower opening, re-verify sync, publish a trial editor page. Once the main Reel is approved it is never re-rendered while working on the trial. Trials get no cover.

### Pace and motion
- 1080×1920, 30 fps, H.264. Shots 1–2 s (a new picture or perspective every 1–2.5 s), at most about 4 s; anime inserts 3–5 s. Long lines split at their inner pause.
- The camera never stops (no stop-start, no camera that moves only while something else animates, no mid-shot key that eases to a stop and reads as an fps drop): one eased path per shot, gentle ~1 s pushes onto details, tiny shake only. Don't cram too much camera move into a short shot. Prefer zooming on from the previous shot over a choppy cut; neighbouring shots of the same set keep one look.
- Neighbouring shots never use the same world or style; never the same image in two scenes in a row (make it one continuous shot). Every repeated beat (e.g. each countdown entry) gets a different entrance. Vary 3D moves by axis (yaw, pitch, roll, push, pull).
- Transitions **0.15–0.35 s**, mixed (whip, glitch, zoom, leak, ink, focus, page, burst), never the same twice in a row; `burst` into big clashes with ~0.5 s extra hold before it. Iris read as "eyes closing" in poll reels.
- At most one full-screen white-out per video (`burst` and `mhit` impact frames don't count); no other coloured flashes.
- Card wall / moving crowd at most once per video; falling-cards `rain` on at most one slam. Scenes never feel empty: fill the frame with depth and real images, no big empty bands. Rotating or moving backgrounds always cover the full frame.
- Physics and continuity: objects never vanish (turned pages stay visible), objects fall, land and stand naturally (a pencil on paper stands), perspective stays natural and proportional (no over-long cartoon arms, less frog-eye on flat paper).
- Thin lines and ribbons flicker when a big texture is shown small: use mipmapped textures.

### Look
- **Each video gets its own approach, vibe and palette from its content** (worlds, UI, grade, camera, sound); detailed daytime rooms are fine. Never copy a past video's look. **Brand constants never change:** the Kard Avenue logo, the Telegraf font, plain white captions and the FOLLOW US! end card. Backgrounds differ between videos and are never plain or empty.
- Telegraf for all text (Telegraf has no ♥ glyph: draw hearts as shapes). Kard Avenue logo centred at the top on every scene except the end card (poster size and position: width 370, y 150), never overlapped; the top badge never overlaps the main object; headings sit midway between logo and cards.
- **Centring is checked closely:** trim the text glyph box before centring text in badges, under icons and on doors; the subject sits centred in frame; side margins ≥30 px.
- Captions plain white with `caption_shadow: strong`, never a box; `caption_groups` in long scenes; ≥60 px gap above the caption; nothing important below y≈1680 (Instagram safe zone).
- The bottom band is never blank: the two-line tracked credit footer.
- Depth: cut-outs get shadows and a soft rim light; cards sit straight unless a 3D move tilts them.
- No draft tags or watermarks in deliverables. End on the FOLLOW US! poster (`23_follow_us_cta.jpg`, full-bleed, slow push-in, no caption or logo overlay; the VO still plays).

### Cards, people and assets
- Never stretch, crop or recolour a card shown as a card (3D tilts use true rotation); label Japanese prints "(JP)". B/w art crops only as background texture.
- Card corners follow the real card: cut away any white/square scan background in the corners, but never add a rounded mask the card doesn't have; if a scan's own corners are pointy (often old cards), keep them pointy. Trim white scan margins.
- Every card named in the VO gets its own big frame (hero ≥1000 px tall, featured ~980, row of 3 450–560, grid 360, never below 300). A close-up must show exactly what the line says; detail callouts zoom in on the detail (pick the card where it is most interesting). Close-up art details only on high-rarity / full-art cards; flat areas only at medium distance. Signed cards → zoom on the signature. Landscape cards print text upside down in macro shots: use a portrait card for close-ups. When a card is named again later, show another print (e.g. the JP one).
- Set previews: one scene per product (3D turntable, whole object), each with its own caption and label. "What's inside" montage: one quick turntable shot per item in VO order, ending on the promo card, with short VO pauses between items. Comparing two versions of a card: slow text pans across the printed text, English first.
- Upscale blurry or small scans/photos before zooming (`upscale_edsr.py`); trace product cut-outs on the full-resolution image with anti-aliased edges. Scans ≥700 px tall (hero ≥1000, close-ups want ≥2000); originals, not chat-compressed copies.
- People: trace precisely on a green check (whole head and hair kept; trim a clean arc rather than invent hair; remove tables, furniture and background art, held props stay), never fade them out (black gradient from the bottom), never stretch a photo, full-body cut-outs with equal head sizes in groups; close-ups frame head + body; `popout()` for photo frames. Trace or outline a subject instead of a round spotlight. Parallax on 1–2 cleanly traced cards only; cut a scene that looks weird rather than patch it.
- Never draw Pokémon, characters, IP devices (e.g. the Pokédex) or store badges; use official art, official renders or the user's own photos. Mystery shots use a blacked-out real card. Never another shop's product photos (watermark/flag); check a box photo is the right edition. Never others' event photos without rights. Original cartoon characters (blocky kid) are fine.
- Assets: give the user image links plus one ready-to-paste download prompt (for the Chrome extension); stock-check prompts use English/romaji names and also search the Japanese prints. Attaching a zip in chat is the reliable route (the workspace can't download from TCGplayer, TCG Collector, X or Google Images; the Drive connector sees only the connected account's files). Anime clips: the user supplies episode files; find episode + timestamp for each moment; never download from streaming/piracy sites. Canva AI video refuses Pokémon characters, and its download host is blocked.

### Highlights (editorial)
- The marker sits exactly on the spoken words (OCR or traced boxes, measured on the real scan), in VO order, one smooth stroke per line with the camera following; text keeps normal weight. Coloured print → `lift` with a traced mask; light text on dark card areas → `style: 'band'`; yellow text → `noir` so the marker shows. Paint out cursors in screenshots. Show the source on screen (`SOURCE: …, YEAR`) and get permission before posting article screenshots. No highlighter sound (removed in Video 18).

### Sound and music
- Sound pack, foley and click rules: see the checklist above. One light sound per visual event, under the voice, nothing harsh; card swishes and soft taps for card moves, a soft whoosh on cuts. No world/ambient beds, crowd voices, chewing or hammer-like thumps unless asked. No music baked into main Reels. If a song is used (trials), keep one steady volume (no ducking), start straight into the music, cut on scene changes, end with the video.

### Cover (main Reel only)
- Card topics: hero card straight and bigger, standing higher than two mirrored ±8° cards behind, blurred 3D background lit in the hero's colour (card wall, map or the video's own world), kicker + title.
- Artist topics: large artist cut-out (solid, short fade at the bottom) with two glowing cards behind; Debut vs Now: one-line headline, artists as big as the cards. Check a cut-out body isn't chopped.
- Always: background different from earlier covers and never empty (fill empty space with the video's own visuals), glow only on the cards behind, block centred with balanced spacing (in the 3:4 grid crop the gap above the cards equals the gap below the title), small gap between cards and text, one-line or tight two-line headline in the user's wording (up to 3 tight lines when long), plain Telegraf title (no pixel or novelty fonts).

### Workflow
- New chat per video; the first message brings everything at once (topic, card/product, facts, one zip of images named per §1.1, VO when ready). Script locked → read `references/style-motion-guide.md` → storyboard / key-frame board → stills (one batched round of notes) → render. Every preview goes on the editor page artifact; feedback comes batched through its notes ("Copy notes for Claude"), with timestamps rather than screenshots.
- Check camera framing on test stills for every shot before a full render. Revised shots are shown alone for approval, then spliced into the full video: render only the changed range with `clip OUT.mp4 a:b` and splice with ffmpeg (`-t a` on the first input, `-ss b` on the third; never two `trim`s on one input), audio copied from the original. Previews re-encoded under 32 MiB.
- 2-CPU workspace: render frames in two halves, each pass in the foreground under 10 minutes.
- Deliver: MP4, cover, editor page, script doc to the Project, post caption (§1.2), pre-posting checklist (§1.3); upload to Google Drive when connected.
- Usage: about 20 % of weekly usage per reel; reuse the series module, take all assets + VO at once, one heavy effect per video.

---

## 1. Reference

### 1.1 Asset naming (one zip)
```
01_<main card>.png          hero card (≥1000px tall)
02–05_<comparison cards>    other languages / versions (≥700px tall)
06_<booster box>.png        product shot (own stock photo preferred)
07_kard_logo.png            (bundled with the skill)
08–10_<artist other cards>
11–19_<set / grid cards>
20_<booster pack>.png
21_<psa slab>.png           optional
22_<artist avatar>.png      from the artist's public profile
23_follow_us_cta.jpg        (bundled with the skill — the end-card CTA)
voiceover.mp3               when ready (any tool)
```
Claude converts any format (AVIF/WebP/JPG) and removes backgrounds.

### 1.2 Post caption
```
[Hook line + 1 emoji]

[Full card label, PSA style — e.g. 2026 Pokémon Simplified Chinese CSV9.5C Terastal Gathering 234 Sylveon ex SAR — illus. rika (@artist)]

[Product] ready di @[Kard Avenue IG] · Download Kard Avenue di Google Play & App Store

[hashtags for the game, below]
```
`@[Kard Avenue IG]` is filled from the config's `ig_handle` by the `caption` command. Add data sources on a "Sumber:" / "Data:" line when the reel uses numbers.

| Game | Hashtags (always start with `#kardavenue #reels`) |
|---|---|
| Pokémon | `#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia` |
| Disney Lorcana | `#kardavenue #reels #disneylorcana #lorcana #tcgindonesia` |
| One Piece | `#kardavenue #reels #onepiececardgame #onepiecetcg #tcgindonesia` |
| Other / mixed | `#kardavenue #reels #tcg #tradingcards #tcgindonesia` |

### 1.3 Pre-posting checklist
- [ ] Length 60–75 s (or the `max_len` the user asked for)
- [ ] Script locked; captions = script doc = editor page
- [ ] Facts sourced; PSA/data re-checked today, "as of" date on screen
- [ ] No draft tags; logo on every scene except the end card
- [ ] Every card named in the VO gets a big frame
- [ ] Nothing important below y≈1680; no caption overlaps
- [ ] Watch once on a phone in Instagram's preview (safe zone, readability)
- [ ] Remind the user to tag the artist and add trending audio in Instagram
- [ ] Cover approved (main Reel only)

### 1.4 Sound map (`assets/sfx/`, 48 kHz stereo WAV, the user's packs)
| Engine name | Use |
|---|---|
| `swoosh` | scene cuts (`cut_sfx`), card moves |
| `shutter` (`tap` is the same file: a camera click) | badges (`badge_sfx`), real camera moments; never on repeated landings |
| `coin` (also `drop`) | products / counts |
| `fire` (also `impact`), `fire_long` | slams; fire-art hooks |
| `reveal` | big card reveal |
| `metal_whoosh`, `whoosh2` | turntables, metal whoosh |
| `flash` | camera flash on every stamp (a sound, not a white-out) |
| `glitch` | cuts into clips; glitch transitions (`bit8` also works) |
| `bonecrack`, `ding`, `gdclick`, `pop`, `uiclick`, `switch` | impacts, dings, clicks, card pops, label pops, counter ticks |
| `rizz` | villain grin |
| `sent`, `hl_sweep_*` | extras (the highlighter sweep sound is no longer used) |
Never run an old `make_sfx.py`. Made sounds come only from `examples/tetsu-kayama/foley.py`, and only when the pack has nothing that fits. The extra sounds (`step`, `page`, `sparkle`, `riser`, `boing`, `blip`, `bells`, `cheer`, `bookthud`, `n_*`) and the foley are only in the separate `kard-avenue-in-this-town` skill (`style/sound/`); if a reel here needs one, ask the user to attach it.

### 1.5 Engine commands
| Command | What it does |
|---|---|
| `python3 kard_reel.py reel.json check` | lint (length, images, VO file, captions, safe zone, forbidden words, sound files, `stock_confirmed`); must print **OK** before every render |
| `… stills sheet.png` | contact sheet of each scene's key moments |
| `… clip out.mp4 SPEC` | partial render with audio: `6`, `5-7` or `12.5:20` (seconds) |
| `… render out.mp4` | full video |
| `… cover cover.png` | Reels cover |
| `… script script.md` | script doc generated from the config |
| `… page DIR out.mp4` | editor page files |
| `… frame T out.png` | one frame at T seconds |
| `… caption [out.txt]` | final post caption with the IG handle |
Config basics: every scene has `dur`, `beat`, `vo`, `caption`; globals include `caption_mode` (`chunks` once the VO exists), `voiceover`, `stock_confirmed`, `ig_handle`, `max_len`. Scene types and world libraries: `references/worlds-index.md`.

---

## 25. Video 25 Counterfeit Check (main + trial, `cf_worlds.py`, engine v3.9.3), approved 8 Dec 2026

Full notes: `examples/video25/README.md`.
- **Animated/vector explainer worlds (the user loved them):** `swarm` (3D card storm + counter), `dive`, `port` (drawn 3D container + scan), `tower` (metre counter), `shell`, `deck`/`deck2`, `chap`, `layers2` (full-frame card cross-section), `binder3` (3D page-turning binder), `ring`. Use one whenever a line has no strong photo.
- **Hook rule (boss):** relate to the viewer first (their own collection), then the news as proof.
- **Camera:** nonstop movement (no stop-start, no camera that moves only while something else animates); gentle ~1 s pushes onto details; tiny shake; try new viewpoints (frog's eye → first-person POV).
- **Physics and continuity:** objects never vanish (turned pages stay on the left); check mirrored text/backs on full-resolution crops before rendering.
- **Evidence photos:** close-up → super close-up on the real photographed card; light only what the VO names; split screens and diagrams cover the full canvas; one magnifier spot active at a time.
- **Workflow:** revised shots alone on the Revised Shots page → approval → full render; preview re-encoded under 32 MiB.

## 26. Videos 26–31 (8–15 Dec 2026): news, Top 5, artist stories, Christmas

Libraries: `examples/video26/` … `examples/video31/` (each has a README); chains in `references/worlds-index.md`. Lessons from the Project notes (`claude/video-26-…-notes.md`, `claude/kard-reel-v31-notes.md`, `claude/video-30-*.md`) and the user's feedback. The rules are merged into §0.

### Video 26 — Switch Pikachu & Eevee (news reel, `ns2_worlds`)
- 60 s, a new picture or perspective every 1–2.5 s (v1 at 65 s with padded pauses felt too slow).
- Hook with drama: a wishlist phone buried by a notification storm, screen cracks, box bursts out. Never an empty UI.
- Close-ups on real hardware details (buttons, sticks, corners, logos, the box name); flat areas only at medium distance. A close-up shows exactly what the line says.
- 2–3 self-made animations beat zooms on weak photos: dot-matrix map with a footstep trail (maps must explain), flipping calendars (dates centred in their squares), handheld game with an original 2D platformer, VHS rewind.
- Product cut-outs traced on the full-resolution (upscaled) image; tiny renders upscaled 4× with EDSR.
- Voice slowed with ffmpeg `atempo` (rubberband made it tremble) plus a light clean-up chain.
- Cover: box at the back, the console straight in front, two cards tilted out between them, dot-matrix map background, kicker with the date + headline in the user's wording.

### Video 27 — Top 5 Pikachu (`pk_worlds`, retro console-game genre)
- Ranking combined from several sources (Kard Avenue listing views, SNKRDUNK trades, PSA counts); "most graded" alone doesn't mean "most popular".
- Never reuse the previous video's hook animation (the binder was replaced by a CRT power-on + inventory scroll).
- Cursor / pick boxes fit the cards exactly; a CRT power-on feels real (grain, flash, old-TV sound layered from the pack).
- Cover: plain Telegraf title (no pixel font); fill empty space with the video's game visuals; tight text-to-card gap.

### Video 28 — Rianti Hidayat "coretan" (`rianti_*`)
- Facts reused from Video 02 were allowed; research triple-checked.
- v1 looked messy: layouts must be proportional, perspective natural (a pencil on flat paper stands), less frog-eye view on paper, never plain. Game visuals and the flight map had the most potential.
- Trial hook: a real object, one move at a time, then a map that explains (a close-up push was "too fast"); the hook holds about 0.5 s after the VO.

### Video 29 — Kazuki Minami (`mn_worlds`, `trial_worlds`)
- Story-like, natural spoken lines (~160 words, deeper feel); soft claims ("salah satu kartu paling dicari").
- A visual board of key frames before rendering.
- Board notes: hide the hook card inside a binder; the contest art as a medium close-up pan (not super close); super-close parallax on the ILLUSTRATION CONTEST stamp; no rarity badge on the reveal; plain scenes made more immersive, dramatic and cinematic.

### Video 30 — Christmas Wishlist ("In This Town")
- Moved out: the toy-town style, its libraries, Blender kit, sound kit and Video 30 notes now live in the separate skill `kard-avenue-in-this-town`. Nothing from it applies to this skill's black/white look.

### Video 31 — Kepingan Salju (`fun_worlds` chain)
- Christmas look: black/white snowy night + warm gold lights + deep-red ribbon only.
- 2D cartoon scenes welcome: an original blocky kid, deadpan humour, a mini story arc; natural proportions (no over-long arms), the character walks in and stands close to what he touches; constant motion in cartoon shots. Never draw Pokémon.
- Connect scenes: zoom into the slot the kid opened and lift the real card out of the cartoon (`cardout`).
- Centring is checked closely (badge text, years under icons, door numbers): trim the glyph box before centring.
- 3D over flat: 3D price line tracked by the camera, 3D advent board with thickness, ribbon and gold-foil numbers. "Too empty" fixes that worked: dot-matrix world map with a gold delivery arc, gift that bounces and springs the card out, snow globe that shakes to swap the card, gift corridor + DAY counter.
- Stutter fixes: mipmapped textures for thin lines; one eased camera path per shot (zoom in log space); less camera move in short shots.
- Cover: hero straight + two tilted cards, blurred 3D calendar background lit gold, headline in the user's wording (3 tight lines when long), small gap between cards and text.
- Stock via `kardavenue.com/search?keyword=…` in the browser; no listing → no stock claim (payoff pivoted to Delibird). Never another shop's product photo; check a box photo is the right edition.

## 27. Illustrator story format: the Video 29 recipe + 2D/3D animation (feedback of 16 Dec 2026)

Boss/user note after a new illustrator reel (Himeno) came out colourful: they liked its 3D and animations and its mix of 2D and 3D worlds, but missed what made the Kazuki Minami reel (Video 29, 63 s) work. **Keep both: the Video 29 skeleton plus the 2D + 3D animated worlds.** Never let a new look replace the skeleton.

- **Look:** follows §0 Look (each video its own palette from its content; updated 22 Dec 2026, replaces the black/white-only rule).
- **Close-ups are required:** a medium close-up pan on the winning artwork with parallax, a super close-up on one detail (the contest stamp, a signature), a macro glide over the newest card's art, the box close-up. Never a whole-card-only reel.
- **Card variant showings are required:** the debut/older print next to the new one (diagonal split or side by side, labelled with the years), the Japanese print of any card named, the promo and the chase card in their own frames. Every card named in the VO gets its own big frame.
- **Pace:** a new picture or perspective every 1.5–2.5 s (Video 29 ran 63 s in about 18 scenes with several shots inside each). Nothing sits still; the camera never stops.
- **Transitions:** mixed, never the same twice in a row, 0.15–0.35 s: `glitch`, `burst` on the big hits, `whip`, `zoom`, `ink`, `page`, `leak`, `focus`, with a hard cut now and then (Video 29 used 3 glitch, 3 burst, 3 whip, 2 zoom, 2 ink and 2 cuts). Keep the existing transition set used in Videos 26–31; no new transition types are wanted.
- **Video 29 skeleton to reuse:** hook with a hidden card or sketch, then a glitchy "MOST WANTED?" tease; the artist's photo with name and role (noir spot); the contest stamp ("FIRST TIME"); a 2D animated beat (blank page and sticky notes); the winning artwork in parallax; the card reveal with its promo number; a 3D data map with counters (entries per country); starburst GRAND PRIZE; a UI-style animation for audience reaction (comment feed); a time jump ("2026, two years later"); the new card reveal and its #1 CHASE badge; old vs new side by side; macro glide; the box vault with the card rising out and "READY AT KARD AVENUE"; the JP promo print; the FOLLOW US! end card.
- **2D + 3D:** a 2D drawn beat (notes, sketch, UI) is good when it is followed straight away by a 3D shot or a real card close-up, so the reel never stays flat; keep objects proportional and physically natural (§0 Pace and motion).
- Libraries: `examples/video29/` (`mn_worlds`, `trial_worlds`) for this skeleton; the Himeno build's own library is not in the kit yet (ask the user to attach it to add it).

## 28. Video 35 Tetsu Kayama (`tetsu-kayama`, own 3D renderer), approved 22 Dec 2026

> ATURAN UTAMA dan urutan prioritas ada di bagian atas `SKILL.md` dan playbook §0. Video ini hanya reference.

Notes: `references/kard-reel-v3.9.5-notes.md`. Style, layout and motion: `references/style-motion-guide.md`. Files: `examples/tetsu-kayama/README.md`. The lessons are in the §0 checklist.
