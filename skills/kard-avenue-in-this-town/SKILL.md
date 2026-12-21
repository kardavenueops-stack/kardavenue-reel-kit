---
name: kard-avenue-in-this-town
description: Make a Kard Avenue Instagram Reel in the "In This Town" toy-town style (blocky R6 characters, path-traced Blender look, Bahasa VO, English captions, 60-75s). Self-contained; separate from the black/white kard-avenue-reel skill.
---

# Kard Avenue Reel: "In This Town" style

A 9:16, 60–75 s Reel where a blocky toy town (Roblox / LEGO mood, rendered like a finished 3D animation) carries the story, characters and feeling, and the real card scans carry the product moments. About 70 % town shots, 30 % Kard Avenue card shots (boss note, 15 Dec 2026). First made for Video 30 (Christmas Wishlist).

**This skill is self-contained.** It has its own engine, tools, brand files, sound kit and rules. It does not read, and must not be mixed with, the black/white `kard-avenue-reel` skill: that skill's "black and white only" look rule does **not** apply here. Use this skill only when the video is in the toy-town style.

## Files

| Path | What it is | When to read |
|---|---|---|
| `references/house-rules.md` | The Kard Avenue rules that stay the same in every reel: script, VO and timing, facts and stock, captions, logo, fonts, end card, workflow | **Read first, every chat** |
| `style/IN_THIS_TOWN_STYLE.md` | The look: characters, animation, shots, materials and light, sound, cover, practical notes | **Read first, every chat** |
| `references/video30-notes.md` | What was approved and rejected on Video 30 | Read before the first storyboard |
| `style/blender/` | Blender (bpy + Cycles) scripts: `bt.py`, `bt2.py` (figures, outfit, faces, walk, set dressing, light, head-framed camera), `shots.py`, `shots2.py` (Video 30 shots), `cover.py`, `textures/` | Only to render new town shots |
| `style/sound/` | Movement-sound kit: `fx/` (foley), `sfx/` (transition and UI sounds), `foley.py`, `mix.py`, README | Only when mixing sound |
| `examples/video30/` | `town_worlds.py` (town scenes + card shots), `toy3d.py`, `post.py` (Blender frames → 30 fps engine frames), README | When building scenes |
| `engine/` | `kard_reel.py` **v3.9.3**, `worlds.py`, `editor_template.html`, `fonts/` (Telegraf) | Always the engine |
| `tools/` | `keys.py`, `render_parts.py`, VO tools, trace and upscale tools | When needed |
| `assets/` | `07_kard_logo.png`, `23_follow_us_cta.jpg` (end card) | Always |

Paths in the scripts are relative to the work folder, with env overrides: `ITT_ASSETS`, `ITT_FONTS`, `ITT_OUT`, `ITT_TEX`, `ITT_FX`, `REEL`, `WORK`.

## Workflow (same three check-ins as every Kard Avenue reel)

0. **Set up the work folder:** copy `engine/` (`kard_reel.py`, `worlds.py`, `fonts/`), `examples/video30/` (`toy3d.py`, `town_worlds.py`, `post.py`), `tools/`, `assets/` into one `work/` folder. Check the version line at the top of `kard_reel.py` says v3.9.x; if not, stop and ask for the latest kit. Never edit the engine core in a video chat.
1. **Script → check-in 1.** Verify facts (web, 2+ sources), write the script per `references/house-rules.md`, in "kamu" register. The user locks it, then records the VO (any tool) and attaches the MP3.
2. **Storyboard → check-in 2.** Write the shot list: each story beat is 2–3 camera setups (wide → medium action → close-up reaction or detail), a new setup every ~1–1.5 s, with the card shots mixed in. Render **test stills of every camera setup first** (no camera inside walls, faces visible, nothing blocking the subject), then build the config with `prerender` scenes (`world_fn` from `town_worlds.py`, or Blender frames processed by `post.py`). Run `python3 kard_reel.py reel.json check`; it must print **OK**. Send the stills sheet (`... stills sheet.png`) and wait for approval.
3. **Render → check-in 3.** Blender town pass in resumable parts (a full ~35 s town pass takes about an hour on 2 CPUs); `post.py NAME` turns frames into engine frames; render the video in two halves, each pass in the foreground under 10 minutes; `cover`, `page` (editor page), `script`, `caption`. Show every preview on the editor page.

## Rules in short (details in the two files above)

- Looks: the style guide. Never draw Pokémon or other IP characters; only real card scans appear. Night scenes bright and magical, never dark; every frame has foreground, middle ground and background life.
- Logo centred at the top on every scene (width 370, y 150) except the end card; Telegraf for all text; captions plain white with a strong shadow; the two-line credit footer; end on the FOLLOW US! poster.
- Movement sounds only (soft whooshes on cuts, card swishes, paper, pops); no ambient beds, footsteps, crowd, chewing; no music on main Reels.
- Prices in Rupiah only; stock claims only for cards found on kardavenue.com; never claim consignment cards; never mention TGA.
- Cover: one full-resolution 3D still (style guide §7); only the main Reel gets a cover; trials get none.

Memory and Project docs for this style: `claude/in-this-town-style-guide.md`, `claude/video-30-*` in the KARD VIDEO GENERATIONS Project.

**Maintenance:** `engine/` and `tools/` are copies of those in `kard-avenue-reel`; any engine change must be copied into both skills in the same PR.
