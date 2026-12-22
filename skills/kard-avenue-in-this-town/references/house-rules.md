# Kard Avenue house rules (shared by every reel style)

The rules below stay the same in the toy-town style. Where the toy-town look differs (colour, mood, characters), `style/IN_THIS_TOWN_STYLE.md` wins. Updated 21 Dec 2026, copied from the Kard Avenue playbook §0 (without its black/white look rule).

## Hook
- **Relate to the viewer first** (their collection, their cards, something they do), **then the news or fact as proof.** Don't make it too obvious: hide the answer, lead with the surprise; never tell viewers they already know it. News hooks must be fresh. A hook needs drama, genre or fun, never an empty frame. The opening never feels empty. Never reuse the previous video's hook animation.

## Script
- Bahasa, **"kamu"** register (never "lo"), calm storyteller, story-like natural spoken lines. No hard selling in the VO (selling goes in the post caption). Numbers written as words for the recording. Captions in English, max 3 lines (max width 900 px), no orphan word, names kept on one line; one caption per shot, matching what is on screen.
- **About 135–170 words for 60–75 s.** Structure: Hook → story beats → proof → payoff (soft CTA) → FOLLOW US! end card. Story simple and linear for non-fans; give every fact enough context (what it is, who someone is); dates in both VO and caption. No "number 1, 2, 3" lists in story reels.
- The script doc is the single source of truth: captions, script doc and editor page match word for word (`script` command generates the doc from the config).
- Facts: 2+ sources, exact numbers, the month and source on screen ("as of [date]"), re-checked on posting day; never overclaim ("considered", "one of the most wanted"); monthly figures never shown as all-time; averages labelled; don't reuse facts already used on the same subject; check that a "new" card isn't a reprint.
- Product beats = **collectible angle, never gameplay** (no card effects, cost/power, box odds): rarity, art, "first set with…", Japanese prints in stock.
- Stock: "ada di Kard Avenue" only for cards found on the kardavenue.com listings or confirmed by the user (`stock_confirmed`); never claim consignment cards as stock. Prices only in **Rupiah**; no prices in Riftbound reels. Never mention TGA.

## Voiceover and timing
- The user's own recording, one file, no music. Map every line to the real recording (silencedetect pauses + syllable counts); never estimate. Visuals start exactly on the spoken word; nothing reveals early. After rendering, check that no speech crosses a cut (except deliberate mid-sentence splits) and that the frames at cue words show the right thing.
- Tighten pauses (0.32 s between lines, 0.22 s inside, 0.42 s after the hook, 0.62 s only for an emotional beat); never speed up the voice; too short → `tools/vo_pad.py`, and tell the user where. The user may ask for a slightly higher, thinner ("cempreng") voice like the references; use ffmpeg `atempo`/`asetrate`, never rubberband.
- Trial Reel: only the new hook lines (+ optional bridge) are recorded and spliced in front of the main VO. Once the main Reel is approved it is never re-rendered while working on the trial. Trials get no cover.

## Pace and motion
- 1080×1920, 30 fps, H.264. A new picture or perspective every 1–2.5 s, at most about 4 s. The camera never stops (one eased path per shot; no stop-start). Neighbouring shots never use the same style or image; every repeated beat gets a different entrance.
- Transitions 0.15–0.35 s, mixed from the engine's set (whip, glitch, zoom, leak, ink, focus, page, burst), never the same twice in a row. At most one full-screen white-out per video. Scenes never feel empty; rotating backgrounds cover the full frame.
- Physics and continuity: objects never vanish, fall, land and stand naturally; perspective natural and proportional.

## Look (shared parts)
- Telegraf for all text (no ♥ glyph: draw hearts as shapes). Kard Avenue logo centred at the top on every scene except the end card (width 370, y 150), never overlapped; the top badge never overlaps the main object. Centring checked closely (trim the glyph box before centring text); side margins ≥30 px.
- Captions plain white with `caption_shadow: strong`, never a box; ≥60 px gap above the caption; nothing important below y≈1680 (Instagram safe zone). The bottom band is never blank: the two-line tracked credit footer.
- No draft tags or watermarks. End on the FOLLOW US! poster (`assets/23_follow_us_cta.jpg`, full-bleed, slow push-in, no caption or logo overlay; the VO still plays).

## Cards and assets
- Never stretch, crop or recolour a card shown as a card (3D tilts use true rotation); label Japanese prints "(JP)". Card corners follow the real card: cut away white scan corners, never add a rounded mask the card doesn't have; pointy stays pointy.
- Every card named in the VO gets its own big frame (hero ≥1000 px tall). A close-up must show exactly what the line says. Close-up art details only on high-rarity / full-art cards. When a card is named again later, show another print.
- Upscale blurry scans before zooming (`tools/upscale_edsr.py`). Never draw Pokémon or other IP characters, devices or store badges; use official art or the user's own photos; never another shop's product photos.
- Assets: give the user image links plus one ready-to-paste download prompt (for the Chrome extension); stock-check prompts use English/romaji names and also search the Japanese prints. Attaching a zip in chat is the reliable route.

## Sound
- Use movement sounds only (see the style guide §6); one light sound per visual event, under the voice, nothing harsh. No music baked into main Reels.

## Workflow
- New chat per video; the first message brings everything at once. Script locked → storyboard → stills (one batched round of notes) → render. Every preview goes on the editor page artifact; feedback comes batched with timestamps. Revised shots are shown alone for approval, then spliced into the full video (`clip OUT.mp4 a:b` + ffmpeg, audio copied from the original). Previews re-encoded under 32 MiB.
- Check camera framing on test stills for every shot before a full render. 2-CPU workspace: render frames in two halves, each pass in the foreground under 10 minutes.
- Deliver: MP4, cover, editor page, script doc to the Project (`claude/video-NN-<topic>-script.md`), post caption with hashtags (`#kardavenue #reels #pokemon #pokemontcg #pokemonindonesia` for Pokémon), pre-posting checklist. Post caption format: hook line + emoji; the full card label; "[Product] ready di @kardavenue · Download Kard Avenue di Google Play & App Store"; hashtags.
- Usage: about 20 % of weekly usage per reel; take all assets + VO at once, one heavy effect per video.
