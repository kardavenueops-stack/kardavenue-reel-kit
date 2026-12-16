---
name: kard-avenue-reel
description: Make a Kard Avenue card-story Instagram Reel (Bahasa voiceover, English captions, 60-75s) from card images using the Kard Avenue reel engine and playbook.
---

# Kard Avenue Reel

Produces a 9:16, 60–75s card-story Reel for Kard Avenue in the thefinecard style. A config-driven engine renders it, so a new video means writing one JSON config, not code.

## Engine rule (read first)

- Always use `kard_reel.py` **v3.9** (currently **v3.9.3**: adds the `burst` transition; kit v3.9.3 also adds the world libraries and tools) with the prerender **worlds** system: `worlds.py` + a custom `*_worlds.py` world library, rendered as `prerender` scenes. Base chain: `worlds.py` ← `op16_worlds.py` (use `examples/op16_reel2/op16_worlds.py`, a backward-compatible superset of `examples/op16/`'s) ← `examples/video25/cf_worlds.py` (animated/vector explainer worlds). Older side branch: `op16_worlds.py` ← `examples/video20/glow_worlds.py` ← `examples/dvn1/dvn_worlds.py` (multi-artist / debut-vs-now).
- **Newest libraries (Videos 26–31) — start from these, not from Video 25.** `cf_worlds.py` is no longer the newest; each later video added its own library on top of it. Pick the one whose genre fits, copy its whole import chain into `work/`, and add a new `*_worlds.py` on top for the new motion:
  - `examples/video26/ns2_worlds.py` (← `ns_worlds.py` ← `cf_worlds` + `dvn_worlds` + `glow_worlds`): news reel — notification storm hook, flipping calendars, dot-matrix map with footsteps, handheld/2D platformer game, VHS rewind.
  - `examples/video27/pk_worlds.py` (← `cf_worlds`): retro 2D console-game genre, Top-N countdown — CRT power-on, inventory cursor, boss stage, slab towers.
  - `examples/video28/rianti_trial.py` (← `rianti_v3.py` ← `rianti_worlds.py` ← `cf_worlds`): artist story — school desk doodles, RPG name/status screens, pixel flight map, toploader collection + 3D map.
  - `examples/video29/trial_worlds.py` (← `mn_worlds.py` ← `cf_worlds`): illustrator story — desk-POV sketch hooks, binder, stamp parallax, storm/dragon reveal, comment UI.
  - `examples/video30/town_worlds.py` (← `toy3d.py` + `worlds.py`) + `post.py`: "In This Town" toy-town reel; Blender kit and style guide in `styles/in-this-town/`.
  - `examples/video31/fun_worlds.py` (← `xmas_worlds.py` ← `toon_worlds.py` ← `salju_worlds.py` ← `cf_worlds`): Christmas / documentary — pinhole `Cam` with mipmapped textures, 3D advent board, snow globe, gift jack-in-the-box, 2D cartoon kid (needs `cairocffi`).
  Each folder's `README.md` lists its worlds and how to run them.
- **Animated/vector explainer scenes are a favourite (Video 25):** when a line has no strong photo (numbers, places, processes, the viewer's own collection), build a drawn 3D world for it rather than zooming into a weak photo. Keep the camera moving all the time, use gentle ~1 s pushes and only a tiny shake, and let objects obey physics (a turned page stays visible). See `examples/video25/README.md`.
- **Hook rule (boss, 8 Dec 2026), for every reel:** the hook relates to the viewer directly first (their own collection, their own cards, something they do), then uses the news or fact as proof. Example: "Bayangin, sebagian kartu yang kamu punya sekarang… ternyata palsu! Bulan lalu, bea cukai Belanda menemukan…"
- Do NOT use older engines or the old editing style (coverflow-only shots, basic pans and zooms without worlds). **Exception: the Video 11 editorial scene style stays approved** (`macro3d` article/card-text shots with `highlight` / `lift`, `follow` camera, `noir` + `spot`), and can be mixed with world shots.
- Every other shot is a v3.9 world: 3D cards in noir / arena / ink / manga worlds, focus lines, impact frames, ink bursts, light sweeps, whip / glitch / zoom cuts.
- Before building, check the version line at the top of `engine/kard_reel.py`. If it isn't v3.9, stop and ask the user for the latest kit instead of continuing.
- Anime clips (if used): follow the anime-clip format below (`clipfs`: full screen around the subject, no letterbox, subtitles and watermark cleaned out). The older `clipfull` rules (Hard rules) are only for short Reel 1-style inserts.

## Anime-clip reel format (default for One Piece / Pokémon / Riftbound story reels, playbook §24)

Approved by the boss on OP-16 Reel 2 "Es Lawan Magma" (4 Dec 2026): every similar reel follows this format.

- **When:** story/lore reels about a franchise with animation — One Piece → the One Piece anime; Pokémon → the Pokémon anime; Riftbound → League of Legends animation / Arcane. The user supplies the episode files (mp4); never download from streaming or piracy sites, ask for the files. Find the moments yourself with timestamped contact sheets (`ffmpeg … fps=1/8 … tile`), then zoom in at 1–2 fps.
- **Story:** only 2–3 moments per reel (one linear story, simple for non-fans); split big lore into a series. A relatable framing works well (Reel 2 told a succession fight as an office promotion: candidates, "interview", HIRED / RESIGNED stamps). Every fact checked; wording never overstates.
- **Product beats = collectible angle, never gameplay:** no card effects, cost/power, DON!! etc. Talk rarity, Manga Rare / alt-art design, "first set with…", Japanese prints in stock. Avoid obvious lines like "hard to pull from a box".
- **Mix:** anime inserts of 3–5 s for story beats, v3.9 card worlds between them; cards still close the reel (collectible beats, big-battle lineup, end card). Length about 65–70 s (within the 60–75 s default), VO about 145–165 words; VO pauses tightened, voice never sped up. Anime inserts may run 3–5 s; card/world shots keep "longest about 4 s".
- **Anime clips (world `clipfs`):**
  - Full screen, cropped around the subject (`fx`/`fy`), slow push (≤1.08), only a light black gradient top and bottom. **No letterbox or cinema bars.**
  - Two or more subjects in one clip → top/bottom split screen, each half framed on its own subject: `split=[{cx, cy, h}, {cx, cy, h}]`. Subject too wide for 9:16 → `band=.62` (tall band over a blurred, dimmed fill of the same shot). Two framings in one shot: `fxs=[fx_first, fx_second, switch_frame]`.
  - Clean the frames: `clean_clips.py <clip>` removes burned-in subtitles and the corner watermark (`subclean.py`). Extract at 1080p (`scale=-2:1080`).
  - The clip must clearly show what the VO says; if the key object isn't obviously the character's, open on the character's face first, then the object.
  - Character's own line as an anime subtitle: `animesub=[[text, t0, t1, y]]` (white text, thick black outline) on the shot where they talk.
  - Stamps over clips blend as an overlay (5th stamp value = overlay strength, e.g. `.9`).
  - Real clip sound: keep the original audio audible on key moments (per-clip gain as the 5th value of a `timeline.json` clip, e.g. `.085`); elsewhere the ambience sits low (rms ≈ .03) under the VO (`build_audio.py`).
  - Credit footer on every clip, e.g. `ONE PIECE · EPISODE 1115` / `© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION`.
- **Next to try (boss request):** VO breaks for the character's own sound — pause the VO and play the character's signature audio from the episode (One Piece: a laugh, famous line or move shout, e.g. Blackbeard's laugh on his intro; Pokémon: the Pokémon's cry; Riftbound: an Arcane dialogue line). Plan it in the script: leave a gap in the recording block and mark it `[SFX: Blackbeard laugh, ep X mm:ss]`.
- **Delivery:** upload finished reels to Google Drive (when a Drive connection is available).

## 0. Load the house rules and engine (do this first, once per chat)

**Before starting any reel:** read the project memory file `areas/kard-avenue-reels.md`, playbook **§0 Current rules** (the summary of everything in force) and the newest numbered section (now §25); open the older sections only for the details a video needs. **After the user approves a video:** write what was learned (revisions asked for, what worked) back to that memory file and to the playbook (a new numbered section **and** an update to §0 Current rules in the same commit), so the same revision never has to be asked twice.

The files come from one of these places. Use the first that exists:

1. **This skill's own folder**: `engine/`, `references/`, `assets/` next to this SKILL.md.
2. **The GitHub repo `kardavenueops-stack/kardavenue-reel-kit`** (attach it to the session and clone it): use `skills/kard-avenue-reel/` as the skill folder.
3. **The skill zip (`kard-avenue-reel.zip`) attached in chat.**
4. **The claude.ai Project "KARD VIDEO GENERATIONS"**: only the playbook (`claude/kard-reel-playbook.md`) lives there. Never use an engine, config or sound script from the Project.

| File (skill folder) | Save locally as |
|---|---|
| `references/kard-reel-playbook.md` (also `claude/kard-reel-playbook.md` in the Project) | read only — all rules (layout, branding, script, sound, checklist); start with §0 Current rules |
| `engine/kard_reel.py` (v3.9.3) + `engine/worlds.py` + `engine/living.py` | `work/` (keep all three and `fonts/` together; `living.py` imports `worlds.py`) |
| `engine/editor_template.html` | `work/editor_template.html` |
| `assets/sfx/*.wav` (the user's sound pack, incl. v3.9.3 `whoosh2`, `bonecrack`, `flash` (every stamp), `ding`, `glitch` (cuts into clips), `gdclick`, `pop`, `rizz` (villain grin), `uiclick` (label pops), `switch` (counter ticks)) | copy into `work/sfx/` (no synthesized sounds; never run an old make_sfx.py) |
| `engine/example_editorial_arita.json` | pattern for the editorial scenes (Video 11: article / card-text shots with highlights, `noir` + `spot`); copy these scenes into the world-based config |
| `engine/example_countdown_most_graded.json` | reference for top-N / data-story reels (Video 12 "Ranked Countdown"; card file names are placeholders) |
| `engine/example_rivalry_lore_vendetta.json` | reference for story/lore reels (Video 15 "Rivalry Lore": `versus`, `versus_rows`, `diptych`, `shadow_clones`, `seal`, rain slam, editorial marker on card text) |
| `examples/video17/` (`reel.json`, `reel_trial.json`, `gen.py`, `gen_trial.py`, `retime.py`, `retime_trial.py`, `beats.py`) | reference for group-art / music-band reels (Video 17 HEARTSTEEL: `player_freeze`, `spotlight`, `flip`, `spot_groups`) and the VO retime + trial workflow (playbook §20). The scripts are Video 17's working copies: adjust their file paths before reuse |
| `tools/make_masks.py` + `tools/hs_boxes.json` | outline masks + rim lights for `spotlight` (trace mode) / `spot_groups`: `python3 tools/make_masks.py ART.png boxes.json --preview` (needs `rembg[cpu]`, model `isnet-anime`; check the preview, re-run one member with `--only key`) |
| `examples/video18/` (`gen.py`, `reel.json`, `reel_trial.json`, `prep.py`, `hl_sunday_*.png`) | reference for v3.9 (Video 18 Mangaka × Pokémon: `prerender` scenes from `worlds.py` / `living.py`, ink/focus/page/iris transitions, traced `lift` highlights). Scripts use Video 18's working paths: adjust before reuse |
| `tools/trace_mask.py` | glyph mask from coloured print for `lift` highlights |
| `tools/trace_outline.py` | character outline mask for living cards (`living.py`) |
| `tools/cover_v18.py` | Video 18 cover builder (card-focused layout, B/W manga-cover wall, person cut-out hero) — cover reference |
| `references/kard-reel-v3.9-notes.md` | full v3.9 change list (playbook §21) |
| `examples/op16/` (`op16_worlds.py`, `build_cfg6.py`, `reel.json`, `tighten5.py`, `build_audio.py`, `cover_v19.py`, `cover_reel1.py`) | **default world library + reference build** (Video 19 OP-16 / Reel 1 "Ace vs Akainu", playbook §22). Copy `op16_worlds.py` next to `worlds.py` in `work/` (it imports `worlds`). Scripts use Reel 1's working paths: adjust before reuse |
| `references/kard-reel-v3.9.2-handoff.md` | full v3.9.2 handoff (playbook §22) |
| `references/kard-reel-v3.9.3-notes.md` | **v3.9.3 notes (playbook §23): new worlds, tools, rules from Video 20 + Debut vs Now Vol. 1 — read before building** |
| `examples/video20/` (`glow_worlds.py`, `pl.py`, `glow_living.py`, `build_cfg2.py`, `reel.json`, `cover_glow6.py`) | Video 20 Glow Up: per-artist worlds (`bokeh/stars/paper/forest/water/ring/sun/halftone`), `chip`/`tag`/`stamp`, scenes `hook1/hook2/intro/macro/pair/join/hara/hit`, clean 2.5D parallax `pl.py`, approved cover |
| `examples/dvn1/` (`dvn_worlds.py`, `build_cfg.py`, `tl.py`, `reel.json`, `vo_gaps.json`, `vo_kw.json`) | Debut vs Now Vol. 1: worlds `tunnel/crt/blue/pmanga`, scenes `trio/tease/chapter/year/tm/split/design/pixel/dex/eye`; keyword-timed cues via `tl.mp()` |
| `examples/video25/` (`cf_worlds.py`, `build_cfg.py`, `make_trial.py`, `reel.json`, `reel_trial.json`, `cover_alt.py`, VO tighten scripts, `README.md`) | Counterfeit Check (main + trial): worlds `swarm/dive/port/tower/shell/deck/deck2/chap/layers2/binder3/ring` + `photo/evid/split/pair`; trial derived from the main builder; read `README.md` first |
| `tools/vo_kws.py`, `tools/vo_pad.py`, `tools/vo_tighten.py` | VO landmarks (pocketsphinx), lengthen by stretching pauses with room tone, tighten pauses |
| `tools/cutout_person.py`, `tools/trace_sam.py`, `tools/merge_mask.py`, `tools/grab.py`, `tools/trace_hero.py`, `tools/trace_doodle.py`, `tools/upscale_edsr.py` | person cut-outs, SAM/GrabCut traces for parallax and props, doodle masks, 4× EDSR upscale |
| `examples/op16_reel2/` (`op16_worlds.py`, `build_cfg.py`, `reel.json`, `tighten2.py`, `build_audio.py`, `clean_clips.py`, `subclean.py`, `cover_reel2.py`) | **reference build for the anime-clip format** (OP-16 Reel 2, playbook §24). `op16_worlds.py` here is the newest `op16_worlds` (all Reel 1 worlds + Reel 2 worlds): copy it into `work/`. `tighten2.py` splices a re-recorded VO into the main VO and writes `timeline.json`; `cover_reel2.py` = cover with a split-screen anime still behind the card layout. Scripts use Reel 2's working paths: adjust before reuse |
| `references/kard-reel-v3.9.3-anime-clip-handoff.md` | full anime-clip format handoff (playbook §24) |
| `tools/keys.py`, `tools/render_parts.py` | key frames for `stills`; resumable budgeted frame render (`WORLDS=<module>.py`) |
| `engine/example_brand_mono_delta_reign.json` | reference only (Video 06) |
| `engine/example_3d_illustration_contest.json` | reference only (Video 05) |
| `references/reference-thefinecard-style.md` | read only — script structure reference |

If none of these is available, ask the user to attach the skill zip.

**Default style (approved, keep until the user says otherwise):** the Video 11 editorial style in playbook §16, on top of the Video 06 "brand mono" base in §15 (black #0a0a0a / white #fafafa, the user's sound pack), built from `engine/example_editorial_arita.json` (engine v3.9, which keeps the v3.2 features: glitch + zoom transitions, `macro3d` with `"card": false`, editorial `highlight` with `follow` camera, `noir` + `spot` detective look, fly-over `plane` mode, artist `cutout`, `card_wall` scene; `mono_ui` turns all accents white, no navy/purple tints). Since v3.9.2 (engine rule above), start new reels from `examples/op16/` (`op16_worlds.py` + `reel.json` / `build_cfg6.py`) with card shots as prerender worlds, and keep using the editorial scenes from `engine/example_editorial_arita.json` for article and card-text beats. Use only the files in this skill folder; if `engine/` is missing here, use the GitHub repo, never an older Project copy.

**A different pattern per topic (playbook §17).** Keep the pillar and the approved look, but do not repeat the previous video's pattern: pick Artist Spotlight, Set preview or Ranked Countdown by topic, and build at least one motion that is new for this video. Engine v3.3 adds `rank`, `bar_race`, `leaderboard`, `coverflow`, `deal` and `conveyor`; v3.4–v3.6 add `versus`, `versus_rows`, `diptych`, `shadow_clones`, `seal`, the falling-cards `rain` slam and `"caption_shadow": "strong"` (playbook §18–§19); v3.7–v3.8 add `stage_table`, `player_freeze`, `spotlight` (trace mode + logo drive-through), `flip` and `spot_groups` (`mask_fmt`/`rim_fmt`), plus `card_lineup` `rows: 2`/`bg_img`, highlight `style: 'band'`, `caption_groups` and `chunk_list` (playbook §20); v3.9 adds the `prerender` scene type (plays a folder of JPG frames made by `worlds.py` — monochrome worlds, `card3d`, `S_versus` / `S_flip` / `S_payoff` recipes — or `living.py` layered 2.5D living cards, camera-only motion), `ink` / `focus` / `page` / `iris` transitions, `lift` highlights on `macro3d` (real colours on a dimmed noir page, exact letters via a traced `mask`), `hl_boost` / `hl_glow`, and `caption_groups` on any scene (playbook §21). v3.9.2 adds a per-scene `"footer": ["LINE 1", "LINE 2"]` credit footer and checks every `caption_groups` entry. v3.9.3 (libraries, playbook §23) adds the time-machine counter `tm`, diagonal THEN/NOW `split`, chapter cards, the retro scanner `dex`, the eye-opening reveal `eye`, `trio`/`tease` hooks, Pokémon manga panels (`pmanga`), clean parallax `pl.py`, and VO padding (`vo_pad.py`).

**Reel 2 worlds (`examples/op16_reel2/op16_worlds.py`, playbook §24):**
- `clipfs` — full-screen anime insert (split / band / fxs / animesub / overlay stamps / impact frames).
- `vacant2` — cinematic hook: lightning reveal, a boss card rises from smoke and shatters, VACANT stamp, ice + fire storms carry two cards in, lightning clash.
- `stampcard` — card "file" in a world with rubber stamps (CANDIDATE #1, HIRED, RESIGNED…), labels, drop-in, drain to b/w with frost.
- `days` — DAY 1→10 counter slamming while two cards trade hits (start `t0` after the incoming transition).
- `fireice` — world split diagonally into ice (snow) and fire (embers) with a card in each half.
- `bigbattle` — big-battle lineup: one side charges down, the other up, lightning + shockwave, VS, hold the line.
- `vault` — collector's vault: Manga Rare in a glass case, volumetric beams + dust, "AMONG THE RAREST" → red reticle lock + camera flashes "MOST WANTED".
- `comicpage` — manga panels fly in b/w and lock into the card, gutters close, colour floods in.
- `mangaglide` (macro glide across panels), `tenth` (card in front of a boss card + stamp), `rule2` (card-text spotlight in phases, only for non-collectible content).
- Helpers: `put_stamp` (solid worn rubber stamp, `overlay=` for see-through), `mhit`, `_ring` (shockwave), `_crop` (sharpened crop for clips).
- Engine transition `trans: "burst"` (`xfade_in` ≈ .3): old shot punches in, white-hot shockwave ring + radial streaks + flash, new shot revealed inside the ring. Use into big battle/clash beats, with about 0.5 s extra hold on the shot before it.

**World library (`examples/op16/op16_worlds.py`, playbook §22).** Render a world with `python3 op16_worlds.py NAME w_NAME --part 0/2` and `--part 1/2` (two halves in parallel, each pass under 10 min); in the config: `{"type": "prerender", "frames": "../w_NAME", "world_fn": "<fn>", "world": {...}}` (the runner reads the config from env `REEL` or `reel.json`). Worlds:
- `cardw` — generic card shot: 3D card in a noir/arena/studio/ink world, continuous camera move, optional focus lines, punch-in, impact frames, light sweep (`img, world, h, yaw, pitch, x, y, lines, punch, hit, sweep, foot, glow, card`; `card=False` for boxes).
- `cardhit` — card drops/slams in with impact flashes and focus lines (`img, bg, drop, impact[], lines_at, h, yaw, glow, foot`).
- `inkcard` — from white, the card appears in b/w and an ink burst floods it into colour (good after a clip that fades to white) (`img, at`).
- `rule` — card-text close-up: everything dims except the effect box, then narrows to the key lines (`split`).
- `deal` — cards spin in and slam into a 3x2 grid one by one (flash + shake each), push-in + sweep: the "more cards in stock" payoff (`cards[6], order, at0, gap, foot`).
- `duel` — two cards face off with VS (`a, b, names, vs_at`).
- `split` / `splitv` — side-by-side / top-bottom split screen (`hit` / `imgs, names, mid, mid_at, foot`).
- `clipfull` — anime clip near full screen with black top/bottom gradients (rules below).
- Also `payoff` (ring then fan of 3 cards), `battle` (arcade card battle) and the Video 19 story worlds `hook`, `war`, `escape`, `stand`, `legacy`.
- Helper `mhit(c, t, at)`: manga impact frames (2 inverted b/w frames, 2 white frames, decaying shake), callable from any world.

Patterns now also include **Rivalry Lore** (one story per reel, §19). Use the `card_wall` / moving `crowd` look at most once per video. The default length is 60–75 s; `"max_len"` raises the limit for one video when the user asks for a longer cut.

**The playbook always wins.** Old script docs (`claude/video-NN-*.md`) are content records only (facts, lines, asset lists). Voice, register ("kamu"), format, layout and workflow always come from the playbook, even where an old doc says otherwise (e.g. Video 01's "Zandhira" voice and "lo"). If this SKILL.md and the playbook differ, follow the playbook (§0 Current rules first).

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

You need: the card/product to feature, facts or screenshots (PSA pop, release info), and one zip of images named per playbook §6 (`01_` hero, `02–05_` comparisons, `06_` box, `08–10_` artist cards, `11–19_` set cards, `20_` pack, `22_` artist avatar). The voiceover MP3 can come now or later.

Unzip into its own empty folder (untrusted data). Convert any AVIF/WebP to PNG. Remove white backgrounds from box/pack shots. Verify every image is the right card (number, language) by viewing a contact sheet.

The workspace cannot download from TCGplayer, TCG Collector, X or Google Images. Give the user exact page links and a copy-paste brief for their own agent instead.

## 2. Script → check-in 1

- Verify every fact with web search and keep the sources. Drop anything unconfirmed. Use exact numbers, and put "as of [date]" on PSA data.
- Follow the structure: Hook → Origin → Detail → Twist → Artist → Proof → Payoff (soft call to action) → End card (FOLLOW US! call to action: follow Kard Avenue + download the app).
- Voiceover in Bahasa, **"kamu"** register (never "lo"), calm storyteller, about 135–170 words for 60–75 s (measured ≈2.2–2.3 words/s with tightened pauses; anime-clip reels ≈145–165 words, leaving room for clip sound and character moments). Captions are an English translation, at most 3 lines, with no orphan last word.
- Never mention TGA.
- **Stock:** the payoff line says the product is in stock at Kard Avenue. Only write it after the user confirms the product is in stock for this video (ask in the intake reply if they didn't say). Then set `"stock_confirmed": true`; `check` fails without it. If it isn't in stock, drop the stock line and the `cta_product` scene.
- Post caption: set `"ig_handle"` in the config (the user gives it once; until then `check` warns). Pick hashtags by game from playbook §9.
- Write the lines straight into the config's scenes (`vo`, `caption`, `beat`, `dur`). Run `python3 kard_reel.py reel.json script script.md` and show the user the table. **Stop until the user locks the script.**
- Once locked, tell the user the script is ready to record and give them the Bahasa lines as one clean block to paste into their voice tool.

## 3. Build → check-in 2

1. Start from `examples/op16/` (engine rule, playbook §22) — for anime-clip story reels start from `examples/op16_reel2/` (playbook §24) — copy the newest `op16_worlds.py` (`examples/op16_reel2/`) next to `worlds.py`, build the config with `prerender` world scenes (`build_cfg6.py` pattern, timeline from the real VO), and point `assets_dir` and `sfx_dir` at the right folders. Use editorial `macro3d` scenes (copied from `example_editorial_arita.json`) for article and card-text beats; other engine scene types from the playbook §11 table are for the end card and special beats only.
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
- With the MP3: copy it into the assets folder, find where each line starts (pauses via `ffmpeg -i vo.mp3 -af silencedetect=n=-35dB:d=0.35 -f null -`, or a transcription tool if connected), set each scene's `dur` to the voice timing (stay within 60–75 s; if the voice runs long, cut script, never speed up the voice), set `"voiceover"` to the file, set `"caption_mode": "chunks"`, re-run `check`, then render again.

## 6. Deliver

The MP4, the cover, the editor page (link or zip), the script doc and the post caption (playbook §9 format). Run the pre-posting checklist (playbook §10). Remind the user to tag the artist and add trending audio in Instagram.

## Hard rules (from past feedback)

- **v3.9.3 rules (playbook §23):**
  - Recheck every fact with 2+ sources before stills, and check that a "now" card isn't a reprint of the debut art.
  - Card art is never cropped or recoloured when it's shown as a card; b/w crops are allowed only as background texture (`pmanga`).
  - Trace people precisely (remove tables and background art; held props stay) and never fade them out (black gradient from the bottom instead).
  - Parallax only on 1–2 cards with a clean trace.
  - Never draw IP devices or characters (e.g. the Pokédex): use original UI looks.
  - A short VO is lengthened with `vo_pad.py` at chapter changes, the debut→now turn and reveal pauses; tell the user where.
  - One heavy effect per video; one batched stills round.

- **Voiceover sync (playbook §19, critical):** never place lines by estimated duration. Map every script line to the real recording (`silencedetect` pauses + syllable-beat counts per segment vs each line's syllables, confirmed by landmarks), build the timeline from that map, and after rendering check that no speech crosses a cut (except deliberate mid-sentence splits) and that frames at cue words show the right card.
- **Captions:** plain white with `"caption_shadow": "strong"`, never a box (`caption_bg` off). Use `caption_groups: [[text, t0, t1], …]` so captions follow the voice inside one long scene.
- **Bottom credit line (v3.9):** never leave the bottom band blank — use the two-line credit footer (`FOOTERS` / `footer()` in `worlds.py`, e.g. "CHAPTER 01 · GOSHO AOYAMA" / "DETECTIVE CONAN · SINCE 1994"; `frame=True` on the opening hook). The top badge never overlaps the main object, and name titles stay clear of the caption.
- **Person photos (v3.9.1):** use `popout()` in `worlds.py` — a small scissor-cut photo frame with the person (rembg `isnet-general-use` + alpha matting cut-out) scaled up so head and shoulders break out over the top edge (`shift` keeps the body uncropped, `poff` for extra rows above). If the photo crops the hair, trim a clean rounded arc; never invent hair. Trial hooks can use `S_trialhook` (covers slam in on each name and build a fan, `shuchusen()` focus lines).
- **Highlights (v3.9):** coloured print → `style: 'lift'` with a mask traced by `tools/trace_mask.py`; highlight words in VO order (`silencedetect -32dB d=.08` for phrase gaps). `spot` sizes are pixels, never fractions.
- **2-CPU workspace:** render `prerender` frames in two halves (`miss[part::2]`, or `python3 worlds.py NAME OUTDIR t1 t2 …`), each pass in the foreground and under 10 minutes; background jobs are killed when the reply ends. Put every preview and render on the editor page artifact.
- **Anime clips (`clipfull`, playbook §22):** extract at native res, 30 fps, into `clip2fr/<name>/`; `fh0=1150` (never back to 1560, it over-crops); `fx` keeps the subject in frame; `push` at most (1.0, 1.05); `subs=True` only for clips with burned-in subtitles. Clips are 1–3 s inserts that strengthen a VO line — cards stay the focus. Mix clip audio low under the VO (rms ≈ 0.03, `build_audio.py`; amix with normalize=0 + alimiter). Never introduce a clip with lines like "dan ini ceritanya".
- **Pace (Reel 1 "too slow" feedback):** tighten VO pauses instead of speeding up the voice (`tighten5.py`: 0.32 s between lines, 0.22 s inside lines, 0.42 s after the hook, 0.62 s only for an emotional beat). Shots 1–2 s, longest about 4 s (anime inserts in the anime-clip format may run 3–5 s); split long lines at their inner pause into two shots. Cut on hits: whip/glitch/zoom transitions 0.15–0.35 s, impact frames + SFX on key words. Two neighbouring shots never use the same world/style.
- **Video 17 rules (playbook §20):** fill the frame (no big empty bands); close-ups frame head + body and never overlap the Kard Avenue logo; trace/outline the subject instead of a round spotlight; never show the same image across two scenes in a row (make it one continuous shot); glitch between hook scenes; highlights sit exactly on the text; camera moves never stop and start mid-beat.
- **Trial Reel:** the user records only the new hook lines (+ optional bridge); splice them in front of the main VO (`retime_trial.py` / `gen_trial.py` pattern) and merge lines that share one image into one scene.
- **Small fixes:** render only the changed range with `clip OUT.mp4 a:b` and splice it in with ffmpeg (`-t a` on the first input, `-ss b` on the third; never two `trim`s on one input), audio copied from the original.
- **Opening shot:** reversed fly-over — the card starts close on the viewer's side, then pulls back and tips away.
- **Blurry scans that get zoomed:** upscale with Real-ESRGAN x4 before close-ups/signature zooms.

- Content is centred, there's a ≥60px gap above the caption, headings sit midway between the logo and the cards, and nothing important goes below y≈1680.
- Every card named in the voiceover gets its own big frame. Detail callouts zoom in. The artist scene shows the avatar alone.
- Kard Avenue logo centred at the top on every scene except the end card (same size and position as on the FOLLOW US! poster). No draft tags in deliverables.
- Transitions per playbook §14 motion rules: whip pans and soft white light leaks (`leak_color`, §15), 0.15–0.35 s (all transitions); at most one full-screen white-out per video, no other coloured flashes. Exempt: the `burst` transition and `mhit` manga impact frames (and `flash.wav` on stamps is only a sound).
- Never stretch any card, pack or image; 3D tilts use true rotation. Cut white scan corners before use.
- Keep the approved Video 11 style (playbook §16 on top of §15, with §14 motion) until the user updates it: black #0a0a0a / white #fafafa only, white captions, one scene per product. Never leave a scene empty, but use the `card_wall` / moving `crowd` look at most once per video (§17).
- Never draw Pokémon characters or store badges. Use the real card art and the official FOLLOW US! poster.
- Always end on the FOLLOW US! poster (`end_card`, `23_follow_us_cta.jpg`). All text in Telegraf.
- No music baked in. Sound effects come only from the user's pack in `assets/sfx/` (sound map in playbook §15); no synthesized sounds.
- Keep the chat token-efficient: one intake message, batched feedback, `clip` for single-scene fixes instead of full re-renders.
