---
name: "kard-avenue-reel"
description: Make a Kard Avenue card-story Instagram Reel or cover (Bahasa voiceover, English captions, up to about 90s) from card images, using the v4 ray-traced diorama engine and the Kard Avenue playbook.
---

# Kard Avenue Reel

Produces a 9:16 card-story Reel for Kard Avenue, 60–75 s by default and up to about 90 s when the story needs breathing room.

## STANDAR V4 (wajib untuk semua reel dan cover baru, 30 Des 2026)

The user approved Video 40 (Kadabra) as the permanent standard: **same style and same complexity in every new video, with new worlds, props, hook, story and motion from that video's own cards.** "In This Town" videos are the only exception.

1. Read `references/standar-video-v4.md` in full. If the Project has `claude/standar-video-v4.md`, read that one instead, it may be newer.
2. Build with **engine v4** (ink-outlined 3D diorama, ray tracing, planar reflection, volumetric light, stone and glitch transitions, 1080p final, 2160 x 3840 cover). In the saved skill it is packed as `engine/v4.tar.xz`; in the GitHub repo it is the folder `engine/v4/`. Put it in your working folder:

```
tar -xJf <this skill folder>/engine/v4.tar.xz    # saved skill
cp -r <this skill folder>/engine/v4 ./v4         # GitHub repo
cd v4
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC r3.c -o r3.so -lm
python3 mulai.py cek uji.jpg 0.6 1.3 1.75 2.05 2.8 3.7
```

3. Start from a copy of `v4/mulai.py`. Its two worlds only test the engine and are far simpler than the standard. Compare your stills with `v4/contoh_kadabra/scenes.py` and `dunia.py`; if yours look emptier, add more before sending them.
4. The v3.9 engine (`kard_reel.py` + worlds) and everything below that depends on it is for old videos, or when the user asks for that look. The script, fact-check, VO, card, stock, caption and delivery rules below still apply to every video.

## ATURAN UTAMA
Gaya dan kerumitannya sama dengan Video 40. Dunia, benda, warna, hook, cerita, dan gerakannya baru di tiap video, sesuai kontennya. Video lama, termasuk Video 35 (Tetsu Kayama), hanya reference.

Urutan kalau ada yang bentrok:
1. Instruksi user di chat video itu
2. Project instructions
3. Standar v4 (`references/standar-video-v4.md`)
4. Playbook §0
5. Notes v3.9.5 dan v3.9.4
6. `references/style-motion-guide.md` dan folder `examples/` (hanya reference)

## Kit v3.9.5: notes for the older engine (house rules still apply)

- Read `references/kard-reel-v3.9.5-notes.md`, then `references/kard-reel-v3.9.4-notes.md`, then playbook §0 (it wins over both). `references/kard-avenue-reels-history.md` holds standing directions; `references/reference-reels/README.md` holds study notes on the reference reels (the videos are not in the repo); `references/PROMPT-work-claude.md` holds the working-style rules.
- **Wajib di setiap video:** baca `references/style-motion-guide.md` setelah script dikunci dan sebelum merancang scene, bukan di awal chat.
- `examples/tetsu-kayama/` is reference only: open it only when the video needs one of its techniques (3D micro shots, flat paint, foley, cover editor; see its README).
- Build scripts lama dan mp3 sumber hanya ada di repo GitHub `kardavenueops-stack/kardavenue-reel-kit`.
- Newest world modules, each folder with a README: `examples/aura-seeker/` (`v33_worlds.py`: card auras, pack tear, phone/chat beats, showroom, `S_warp` re-sync), `examples/christmas-gifts/` (`v32_worlds.py`, `v32_chara.py`: story reel with a character rig), `examples/debut-vs-now/` (`v31_worlds.py`, `v31_toon.py`: museum, cartoon clips), `examples/saya-tsuruta/` (`st2_worlds.py`, `tr_worlds.py`, `hud.py`: artist spotlight, flashlight trial hook). Chain: `worlds.py` ← `op16_worlds` ← `cf_worlds` ← `st_worlds` ← `st2_worlds` ← `v31_worlds` (+ `dvn_worlds` ← `glow_worlds`) ← `v31_toon` ← `v32_worlds` ← `v33_worlds`; copy every module in the chain into `work/`. Their scripts are working copies with `/tmp` paths: adjust before reuse.
- `engine/worlds.py` has the card-edge fix (no white rim on tilted cards); `engine/worlds_ctr.py` centres text on visible glyphs; `tools/strip.py` makes a stills strip; `tools/render_all.sh` renders worlds in parallel.

## Engine rule for v3.9 videos (new videos use engine v4)

- For a v3.9 video, always use `kard_reel.py` **v3.9.3** with the prerender **worlds** system (`worlds.py` + a `*_worlds.py` library, rendered as `prerender` scenes).
- **Start from the newest library that fits (Videos 26–29, 31), not from Video 25's `cf_worlds.py`:** 26 `ns2_worlds` (news), 27 `pk_worlds` (retro game / Top-N), 28 `rianti_trial` (artist story), 29 `trial_worlds`/`mn_worlds` (illustrator story), 31 `fun_worlds` chain (Christmas / documentary, 2D cartoon). Copy its whole import chain into `work/` (always the `examples/op16_reel2/` copy of `op16_worlds.py`) and add a new `*_worlds.py` on top. Chains, world lists, tools and example builds: **`references/worlds-index.md`** (read when building, not at chat start).
- **"In This Town" toy-town videos are a separate skill, `kard-avenue-in-this-town`.** Don't mix the two.
- **Animated/vector explainer scenes are a favourite (Video 25):** when a line has no strong photo (numbers, places, processes, the viewer's own collection), build a drawn 3D world for it rather than zooming into a weak photo. Keep the camera moving all the time, use gentle ~1 s pushes and only a tiny shake, and let objects obey physics (a turned page stays visible). See `examples/video25/README.md`.
- **Hook rule (boss, 8 Dec 2026), for every reel:** the hook relates to the viewer directly first (their own collection, their own cards, something they do), then uses the news or fact as proof. Example: "Bayangin, sebagian kartu yang kamu punya sekarang… ternyata palsu! Bulan lalu, bea cukai Belanda menemukan…"
- Do NOT use older engines or the old editing style (coverflow-only shots, basic pans and zooms without worlds). **Exception: the Video 11 editorial scene style stays approved** (`macro3d` article/card-text shots with `highlight` / `lift`, `follow` camera, `noir` + `spot`), and can be mixed with world shots.
- Every other shot is a v3.9 world: 3D cards in noir / arena / ink / manga worlds, focus lines, impact frames, ink bursts, light sweeps, whip / glitch / zoom cuts.
- Before building a v3.9 video, check the version line at the top of `engine/kard_reel.py`. If it isn't v3.9, stop and ask the user for the latest kit instead of continuing.
- Anime clips (if used): follow the anime-clip format below (`clipfs`: full screen around the subject, no letterbox, subtitles and watermark cleaned out). The older `clipfull` rules (Hard rules) are only for short Reel 1-style inserts.

## Anime-clip reel format (default for One Piece / Pokémon / Riftbound story reels; history §24)

Approved by the boss on OP-16 Reel 2 "Es Lawan Magma" (4 Dec 2026): every similar reel follows this format.

- **When:** story/lore reels about a franchise with animation — One Piece → the One Piece anime; Pokémon → the Pokémon anime; Riftbound → League of Legends animation / Arcane. The user supplies the episode files (mp4); never download from streaming or piracy sites, ask for the files. Find the moments yourself with timestamped contact sheets (`ffmpeg … fps=1/8 … tile`), then zoom in at 1–2 fps.
- **Story:** only 2–3 moments per reel (one linear story, simple for non-fans); split big lore into a series. A relatable framing works well (Reel 2 told a succession fight as an office promotion: candidates, "interview", HIRED / RESIGNED stamps). Every fact checked; wording never overstates.
- **Product beats = collectible angle, never gameplay:** no card effects, cost/power, DON!! etc. Talk rarity, Manga Rare / alt-art design, "first set with…", Japanese prints in stock. Avoid obvious lines like "hard to pull from a box".
- **Mix:** anime inserts of 3–5 s for story beats, v3.9 card worlds between them; cards still close the reel (collectible beats, big-battle lineup, end card). Length about 65–70 s (within the 60–75 s default), VO about 145–165 words; VO pauses tightened, voice never sped up. Anime inserts may run 3–5 s; card/world shots keep "longest about 4 s".
- **Anime clips (world `clipfs`; parameters in `references/worlds-index.md` §4):** full screen around the subject, slow push, only a light black gradient top and bottom, **no letterbox or cinema bars**. Two subjects → top/bottom split screen, each half on its own subject; subject too wide → tall band over a blurred fill. Clean burned-in subtitles and the corner watermark (`clean_clips.py`), extract at 1080p. The clip must clearly show what the VO says (if the key object isn't obviously the character's, open on the face first). Character's own line as a white anime subtitle with a thick black outline. Stamps over clips blend as an overlay. Keep the real clip sound audible on key moments, ambience low under the VO elsewhere. Credit footer on every clip, e.g. `ONE PIECE · EPISODE 1115` / `© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION`.
- **Next to try (boss request):** VO breaks for the character's own sound — pause the VO and play the character's signature audio from the episode (One Piece: a laugh, famous line or move shout, e.g. Blackbeard's laugh on his intro; Pokémon: the Pokémon's cry; Riftbound: an Arcane dialogue line). Plan it in the script: leave a gap in the recording block and mark it `[SFX: Blackbeard laugh, ep X mm:ss]`.
- **Delivery:** upload finished reels to Google Drive (when a Drive connection is available).

## 0. Load the house rules and engine (do this first, once per chat)

**Before starting any reel:** read the project memory file `areas/kard-avenue-reels.md`, playbook **§0 Current rules** (the summary of everything in force) and the newest numbered section (now §28); open the older sections only for the details a video needs. **After the user approves a video:** write what was learned (revisions asked for, what worked) back to that memory file and to the playbook (a new numbered section **and** an update to §0 Current rules in the same commit), so the same revision never has to be asked twice.

The files come from one of these places. Use the first that exists:

1. **This skill's own folder**: `engine/`, `references/`, `assets/` next to this SKILL.md.
2. **The GitHub repo `kardavenueops-stack/kardavenue-reel-kit`** (attach it to the session and clone it): use `skills/kard-avenue-reel/` as the skill folder.
3. **The skill zip (`kard-avenue-reel.zip`) attached in chat.**
4. **The claude.ai Project "KARD VIDEO GENERATIONS"**: only the playbook (`claude/kard-reel-playbook.md`) lives there. Never use an engine, config or sound script from the Project.

| File (skill folder) | Use |
|---|---|
| `references/kard-reel-playbook.md` (also `claude/kard-reel-playbook.md` in the Project) | house rules; read **§0 Current rules** + the newest section first |
| `references/format-recipes.md` | beat-by-beat recipes of the approved reels (illustrator story, news, Top-N, artist story): which world makes which beat; **read when building and reuse those worlds** |
| `references/worlds-index.md` | world libraries, import chains, scenes, tools, example builds, render recipe; read when building |
| `references/scene-reference.md` | engine scene types and config fields (editorial `macro3d`/highlight, `rank`, `versus`, `spotlight`, `card_lineup`…), the VO timing recipe, cover specifics; read **only** when building that scene type or timing scenes to the voiceover |
| `engine/v4.tar.xz` (repo: `engine/v4/`) + `references/standar-video-v4.md` | **the current engine and standard for every new video** |
| `engine/kard_reel.py` (v3.9.3) + `engine/worlds.py` + `engine/living.py` + `engine/fonts/` | copy into `work/` together (`living.py` imports `worlds.py`) |
| `engine/editor_template.html` | `work/editor_template.html` |
| `examples/videoNN/` (newest: video26–31; also video25, op16_reel2, …) | world libraries + build scripts per video; copy the chain you need into `work/` (index §1) |
| `assets/sfx/*.wav` | the user's sound pack (incl. `whoosh2`, `bonecrack`, `flash` on every stamp, `ding`, `glitch` on cuts into clips, `gdclick`, `pop`, `rizz`, `uiclick`, `switch`); copy into `work/sfx/`; if nothing fits, `examples/tetsu-kayama/foley.py`; never run an old make_sfx.py |
| `tools/` | VO, tracing, cut-out, upscale and render tools (index §7) |
| `references/reference-thefinecard-style.md` | script structure reference |

If none of these is available, ask the user to attach the skill zip.

**Default style for v3.9 videos:** the Video 11 editorial scenes (copied from `engine/example_editorial_arita.json`) stay approved for article and card-text beats; every other shot is a prerender world with this video's own look (playbook §0). Use the user's sound pack. Use only the files in this skill folder; if `engine/` is missing here, use the GitHub repo, never an older Project copy.

**A different pattern per topic (playbook §0 format table).** Keep the pillar and the approved look, but don't repeat the previous video's pattern, and build at least one motion that is new for this video. Use the `card_wall` / moving `crowd` look at most once per video. The default length is 60–75 s; `"max_len"` raises the limit for one video when the user asks for a longer cut.

**The playbook wins over everything except the v4 standard.** Old script docs (`claude/video-NN-*.md`) are content records only (facts, lines, asset lists). Voice, register ("kamu"), format, layout and workflow always come from the playbook, even where an old doc says otherwise (e.g. Video 01's "Zandhira" voice and "lo"). If this SKILL.md and the playbook differ, follow the playbook (§0 Current rules first).

**Brand images:** copy `assets/07_kard_logo.png` (white logo, transparent) and `assets/23_follow_us_cta.jpg` (the "FOLLOW US!" call-to-action poster with App Store and Google Play badges) into the video's assets folder. Only if they're missing, ask the user to attach them, once.

**Font:** all on-screen text uses **Telegraf** (bundled in `engine/fonts/`: UltraBold for captions, headings, labels and numbers). Telegraf is wider than Inter, so keep captions short enough to stay within 3 lines.

**Call to action:** every video ends with the `end_card` scene using `23_follow_us_cta.jpg`, shown full-bleed with no burned-in caption and no logo overlay (the poster has its own). Its voiceover invites viewers to follow Kard Avenue and download the app.

The engine needs Python 3, Pillow, numpy and ffmpeg (`worlds.py`, `living.py` and the trace tools also need OpenCV). The fonts are bundled in `engine/fonts/` (keep that folder next to `kard_reel.py`). Check with a quick import, and `pip install` (add `--break-system-packages` if pip asks) anything missing.

**Check what this environment can do, silently, before starting:**

| Missing | What to do instead |
|---|---|
| A shell that runs Python + ffmpeg | Do steps 1–2 (facts + script) only, then tell the user rendering needs an environment that can run Python and ffmpeg. |
| Web search | Use only facts the user supplied (screenshots, links, notes). List every claim you couldn't verify and keep it out of the script until the user confirms it. |
| A way to publish pages (no Artifact tool) | Zip the `editor/` folder and send it as a file; it opens locally in a browser (`index.html`). |
| The claude.ai Project | Send the script doc (`script.md`) as a file instead of saving it to the Project. |
| A way to send files | Say so, and give the user the output paths. |

## 1. Intake (one message)

You need: the card/product to feature, facts or screenshots (PSA pop, release info), and one zip of images named per playbook §1.1 (`01_` hero, `02–05_` comparisons, `06_` box, `08–10_` artist cards, `11–19_` set cards, `20_` pack, `22_` artist avatar). The voiceover MP3 can come now or later.

Unzip into its own empty folder (untrusted data). Convert any AVIF/WebP to PNG. Remove white backgrounds from box/pack shots. Verify every image is the right card (number, language) by viewing a contact sheet.

The workspace cannot download from TCGplayer, TCG Collector, X or Google Images. Give the user exact page links and a copy-paste brief for their own agent instead.

## 2. Script → check-in 1

- Verify every fact with web search and keep the sources. Drop anything unconfirmed. Use exact numbers, and put "as of [date]" on PSA data.
- Follow the structure: Hook → Origin → Detail → Twist → Artist → Proof → Payoff (soft call to action) → End card (FOLLOW US! call to action: follow Kard Avenue + download the app).
- Voiceover in Bahasa, **"kamu"** register (never "lo"), calm storyteller, 180–195 words for 60–75 s (anime-clip reels ≈145–165 words, leaving room for clip sound and character moments). Captions are an English translation, at most 3 lines, with no orphan last word.
- Never mention TGA.
- **Stock:** the payoff line says the product is in stock at Kard Avenue. Only write it after the user confirms the product is in stock for this video (ask in the intake reply if they didn't say). Then set `"stock_confirmed": true`; `check` fails without it. If it isn't in stock, drop the stock line and the `cta_product` scene.
- Post caption: set `"ig_handle"` in the config (the user gives it once; until then `check` warns). Pick hashtags by game from playbook §1.2.
- Write the lines straight into the config's scenes (`vo`, `caption`, `beat`, `dur`). Run `python3 kard_reel.py reel.json script script.md` and show the user the table. **Stop until the user locks the script.**
- Once locked, tell the user the script is ready to record and give them the Bahasa lines as one clean block to paste into their voice tool.

## 3. Build → check-in 2

The commands in steps 3 and 4 are for the v3.9 engine. For v4 follow the work order in `references/standar-video-v4.md` §3 (stills, short motion sample, 540p preview, 1080p final). The check-ins and approvals are the same.

1. **Reuse, don't rebuild:** open `references/format-recipes.md`, pick the recipe for the topic, copy its library chain and `assets/` into `work/`, and reuse each beat's existing world with new parameters. Write a new world only when no listed world fits, on top of the chain, with the same helpers, in this video's own palette. Render a stills sheet from the copied worlds before building the full config and compare it with the reference reel. Then start from the newest example build that fits (engine rule; `references/worlds-index.md` §1–§2; anime-clip story reels: `examples/op16_reel2/`). Copy its whole world chain next to `worlds.py`, build the config with `prerender` world scenes (a `build_cfg.py` pattern, timeline from the real VO), and point `assets_dir` and `sfx_dir` at the right folders. Use editorial `macro3d` scenes (copied from `example_editorial_arita.json`) for article and card-text beats; other engine scene types are for the end card and special beats only. **When you build one of those scene types (or an editorial `macro3d` scene), or time scenes to the voiceover, read `references/scene-reference.md` first** — only then, not at chat start.
2. `python3 kard_reel.py reel.json check` must print **OK**. Fix captions or durations until it does; never skip it.
3. `python3 kard_reel.py reel.json stills stills.png`. The sheet shows each scene's **key moments** (reveal, zoom, highlight…), labelled. Look at it yourself, then send it to the user. **Stop for approval.** Collect all feedback in one batch.

## 4. Render → check-in 3

1. `python3 kard_reel.py reel.json render out.mp4`, then `cover cover.png`, then `page editor/ out.mp4`.
2. Publish `editor/` as an artifact: `index.html` + `scenes.json` + `video.mp4` as files. The page is generic and needs no edits. On later versions, republish the same path. No Artifact tool → send `editor/` zipped.
3. Save the script doc to the project as `claude/video-NN-<topic>-script.md` (from the `script` command, which includes the post caption). No Project → send it as a file.
4. `python3 kard_reel.py reel.json caption` prints the final post caption with the IG handle filled in.

**Fixing a single scene:** change the config, re-run `check`, then review only that part with `python3 kard_reel.py reel.json clip fix.mp4 6` (scene 6), `5-7` (scenes 5–7) or `12.5:20` (seconds). Audio is included. Do a full `render` only for the final version.

## 5. Voiceover (any MP3 the user attaches — no default tool)

- **Wait for the user's file.** They make it in whatever tool they like (Gemini TTS, CapCut, ElevenLabs, a human recording…). Don't generate a voiceover yourself unless the user explicitly asks; if they do, use whatever voice tool is connected and say which voice you picked.
- *Optional:* the user may have a "Kard Avenue Narrator" voice clone as one source of the MP3. Mention it only if they ask about voice options.
- With the MP3: copy it into the assets folder, find where each line starts (pauses via `ffmpeg -i vo.mp3 -af silencedetect=n=-35dB:d=0.35 -f null -`, or a transcription tool if connected), set each scene's `dur` to the voice timing (stay within 60–75 s; if the voice runs long, tighten pauses, then speed up only slightly, `atempo` ≤1.05, then cut script), set `"voiceover"` to the file, set `"caption_mode": "chunks"`, re-run `check`, then render again.

## 6. Deliver

The MP4, the cover, the editor page (link or zip), the script doc and the post caption (playbook §1.2 format). Run the pre-posting checklist (playbook §1.3). Remind the user to tag the artist and add trending audio in Instagram.

## Hard rules (from past feedback)

- **v3.9.3 rules (history §23):**
  - Recheck every fact with 2+ sources before stills, and check that a "now" card isn't a reprint of the debut art.
  - Card art is never cropped or recoloured when it's shown as a card; b/w crops are allowed only as background texture (`pmanga`).
  - Trace people precisely (remove tables and background art; held props stay) and never fade them out (black gradient from the bottom instead).
  - Parallax only on 1–2 cards with a clean trace.
  - Never draw IP devices or characters (e.g. the Pokédex): use original UI looks.
  - A short VO is lengthened with `vo_pad.py` at chapter changes, the debut→now turn and reveal pauses; tell the user where.
  - One heavy effect per video; one batched stills round.

- **Voiceover sync (critical):** never place lines by estimated duration. Map every script line to the real recording (`silencedetect` pauses + syllable-beat counts per segment vs each line's syllables, confirmed by landmarks), build the timeline from that map, and after rendering check that no speech crosses a cut (except deliberate mid-sentence splits) and that frames at cue words show the right card.
- **Captions:** plain white with `"caption_shadow": "strong"`, never a box (`caption_bg` off). Use `caption_groups: [[text, t0, t1], …]` so captions follow the voice inside one long scene.
- **Bottom credit line (v3.9):** never leave the bottom band blank — use the two-line credit footer (`FOOTERS` / `footer()` in `worlds.py`, e.g. "CHAPTER 01 · GOSHO AOYAMA" / "DETECTIVE CONAN · SINCE 1994"; `frame=True` on the opening hook). The top badge never overlaps the main object, and name titles stay clear of the caption.
- **Person photos (v3.9.1):** use `popout()` in `worlds.py` — a small scissor-cut photo frame with the person (rembg `isnet-general-use` + alpha matting cut-out) scaled up so head and shoulders break out over the top edge (`shift` keeps the body uncropped, `poff` for extra rows above). If the photo crops the hair, trim a clean rounded arc; never invent hair. Trial hooks can use `S_trialhook` (covers slam in on each name and build a fan, `shuchusen()` focus lines).
- **Highlights (v3.9):** coloured print → `style: 'lift'` with a mask traced by `tools/trace_mask.py`; highlight words in VO order (`silencedetect -32dB d=.08` for phrase gaps). `spot` sizes are pixels, never fractions.
- **2-CPU workspace:** render `prerender` frames in two halves (`miss[part::2]`, or `python3 worlds.py NAME OUTDIR t1 t2 …`), each pass in the foreground and under 10 minutes; background jobs are killed when the reply ends. Put every preview and render on the editor page artifact.
- **Short anime inserts (`clipfull`, Reel 1 style):** 1–3 s inserts that strengthen a VO line; cards stay the focus. Never back to `fh0=1560` (over-crops), gentle push only, `subs=True` only for clips with burned-in subtitles; clip audio low under the VO (rms ≈ 0.03). Never introduce a clip with lines like "dan ini ceritanya". Parameters: `references/worlds-index.md` §4.
- **Pace (Reel 1 "too slow" feedback):** tighten VO pauses instead of relying on voice speed (at most `atempo` 1.05) (`tighten5.py`: 0.32 s between lines, 0.22 s inside lines, 0.42 s after the hook, 0.62 s only for an emotional beat). Shots 1–2 s, longest about 4 s (anime inserts in the anime-clip format may run 3–5 s); split long lines at their inner pause into two shots. Cut on hits: whip/glitch/zoom transitions 0.15–0.35 s, impact frames + SFX on key words. Two neighbouring shots never use the same world/style.
- **Video 17 rules:** fill the frame (no big empty bands); close-ups frame head + body and never overlap the Kard Avenue logo; trace/outline the subject instead of a round spotlight; never show the same image across two scenes in a row (make it one continuous shot); glitch between hook scenes; highlights sit exactly on the text; camera moves never stop and start mid-beat.
- **Trial Reel:** the user records only the new hook lines (+ optional bridge); splice them in front of the main VO (`retime_trial.py` / `gen_trial.py` pattern) and merge lines that share one image into one scene.
- **Small fixes:** render only the changed range with `clip OUT.mp4 a:b` and splice it in with ffmpeg (`-t a` on the first input, `-ss b` on the third; never two `trim`s on one input), audio copied from the original.
- **Opening shot:** reversed fly-over — the card starts close on the viewer's side, then pulls back and tips away.
- **Blurry scans that get zoomed:** upscale with Real-ESRGAN x4 before close-ups/signature zooms.

- Content is centred, there's a ≥60px gap above the caption, headings sit midway between the logo and the cards, and nothing important goes below y≈1680.
- Every card named in the voiceover gets its own big frame. Detail callouts zoom in. The artist scene shows the avatar alone.
- Kard Avenue logo centred at the top on every scene except the end card (same size and position as on the FOLLOW US! poster). No draft tags in deliverables.
- Transitions (playbook §0 Pace and motion): whip pans and soft white light leaks (`leak_color`), 0.15–0.35 s (all transitions); at most one full-screen white-out per video, no other coloured flashes. Exempt: the `burst` transition and `mhit` manga impact frames (and `flash.wav` on stamps is only a sound).
- Never stretch any card, pack or image; 3D tilts use true rotation. Cut white scan corners before use.
- Palette and vibe come from each video's content (playbook §0 Look); logo, Telegraf, white captions and end card stay fixed; one scene per product. Never leave a scene empty, and use the `card_wall` / moving `crowd` look at most once per video.
- Never draw Pokémon characters or store badges. Use the real card art and the official FOLLOW US! poster.
- Always end on the FOLLOW US! poster (`end_card`, `23_follow_us_cta.jpg`). All text in Telegraf.
- No music baked in. Sound effects come from the user's pack in `assets/sfx/` first (sound map in playbook §1.4); if nothing fits the action, use the soft foley kit in `examples/tetsu-kayama/foley.py` and send examples first.
- Keep the chat token-efficient: one intake message, batched feedback, `clip` for single-scene fixes instead of full re-renders.

**Maintenance:** `engine/` and `tools/` are also copied in `kard-avenue-in-this-town`; any engine change must be copied into both skills in the same PR. Engine v4 lives only here. A saved skill holds at most 200 files, so pack it when building the skill: `tar -cJf v4.tar.xz v4` inside `engine/`, and leave the `v4/` folder out; "In This Town" does not use it.
