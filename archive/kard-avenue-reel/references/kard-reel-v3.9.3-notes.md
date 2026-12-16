# Kard Avenue Reel kit v3.9.3: notes and handoff

Engine core is unchanged (`engine/kard_reel.py` v3.9.2, `worlds.py`, `living.py` are byte-identical to the repo). v3.9.3 is a **library + tools** release built during Video 20 ("Debut vs Sekarang: Glow Up Ilustrator", 6 artists) and Debut vs Now Vol. 1 (Arita / Ooyama / Egawa). Everything is a prerender world, so a new video still means one config builder + one worlds module.

## What's new

### 1. World libraries (copy next to `worlds.py` + `op16_worlds.py` in `work/`)
Import chain: `worlds.py` ← `op16_worlds.py` ← `examples/video20/glow_worlds.py` ← `examples/dvn1/dvn_worlds.py`. Render any scene with `python3 <module> NAME w_NAME [--part k/n] [t …]`.

**`glow_worlds.py` (Video 20).** Per-artist monochrome backgrounds, picked through `world(name, t)`:

| Background | Look |
|---|---|
| `bokeh` | charcoal bokeh |
| `stars` | star field |
| `paper` | drafting paper (art school) |
| `forest` | night forest, parallax trunks |
| `water` | caustics + light shafts |
| `ring` | wrestling ring |
| `sun` | b/w beach sun |
| `halftone` | manga screentone |

Older names still work: `noir`, `arena`, `studio`, `gallery`, `manga`.

Building blocks:
- `chip()`: artist avatar sticker.
- `tag()`: white pill.
- `stamp()`: rubber-stamp slam.

Scenes:
- `hook1`: debut cards slam into a grid, then VS.
- `hook2`: ink floods the grid into the NOW cards, which open into a fan.
- `intro`: debut card + chip. `bwc` = black-and-white → colour on a cue word; `plaque`, `stamp_txt`.
- `macro`: art close-up.
- `pair`: A → B with labels.
- `join`: connecting art. `slide`/`drop` modes lock cards edge to edge, seams glow, then the camera pans along the panorama.
- `hara`: full-body person cut-out in a screentone world.
- `hit`: cardhit in any of these worlds; `drop`, `impact[]`.

**`dvn_worlds.py` (Debut vs Now).** New backgrounds:

| Background | Look |
|---|---|
| `tunnel` | time tunnel, frames rushing at the camera |
| `crt` | green retro scanner screen |
| `blue` | blueprint with construction circles |
| `pmanga` | floating manga panels filled with **Pokémon art cropped from this video's own cards** (`PANEL_ART`), b/w + inked outlines |

`pmanga` replaces the abstract screentone panels in every `manga` world when those cards exist in `assets/`. User feedback: "more relatable".

Scenes:
- `trio`: 3 tall panels, each a full-colour artist cut-out, names + one-liner. A hook for 3-artist videos.
- `tease`: hero card with one area redacted (black plate + pulsing "?"). Teases a later reveal.
- `chapter`: giant outlined chapter number + full-colour cut-out + name + credit tag. The artist intro for multi-artist videos.
- `year`: a giant year slams in behind a rising b/w card.
- `tm`: **time machine**. An odometer counter rolls (e.g. 1996 → 2026) while in-between cards rush past from the vanishing point (b/w → colour, year tags). Optional `stamp_txt` landing.
- `split`: diagonal THEN / NOW split. The top card goes b/w when NOW lands; `bot=None` shows a "?" outline instead (the "Sekarang?" beat).
- `design`: blueprint with b/w cards and measurement lines (designer / creator facts).
- `pixel`: the artist photo de-pixelates from an 8-bit mosaic on the CRT (video-game credits).
- `dex`: **retro scanner**. The beam scans the card, locks on a box, and a typed readout appears ("ENTRY No. 025 · PIKACHU"). It glitches during the VO pause ("ERROR ####"), then snaps ("KOUICHI OOYAMA (ARTIST)") as the traced doodle lifts off the card on an impact frame; the real photo pops in ("THE REAL ONE"). Times: `lock`, `push`, `glitch`, `snap`, `photo_at`. The doodle mask comes from `tools/trace_doodle.py`.
  - **Do not draw the anime/game Pokédex device.** It's IP. The scanner is an original green-CRT look.
- `eye`: an almond eye aperture opens on the card in the dark, then widens to full frame with a flash (dark / ghost / Darkrai-type cards).

**`pl.py` (Video 20): clean 2.5D parallax.**
- A traced character layer sits over an inpainted, blurred, darkened plate (reads as the layer's own shadow).
- Text-lock bands, a contact shadow and one continuous homography camera.
- Small shift only. v1 smeared and doubled outlines, and the user called it out.
- `SPECS` per card; `lift` option for stamps.
- Config: `{"type": "prerender", "frames": "../w_x", "world_fn": "parallax", "world": {"card": "<spec>"}}`.
- Use on at most 1–2 cards per video, and only with a precise trace.

### 2. Tools (`tools/`)

**Voice (playbook §19 sync, §22 pace)**
- `vo_kws.py VO.wav KW.json`: offline keyword landmarks (pocketsphinx; whisper/HF downloads are blocked). Give phones for names and Pokémon.
- `vo_pad.py IN.wav GAPS.json OUT.wav --lead .31`: **lengthen a VO to a target length by stretching chosen pauses with each gap's own room tone**. Never slows the voice. Writes `OUT.tmap.json` to remap line/keyword times. Example: `examples/dvn1/vo_gaps.json` (59.5 → 65.8 s).
  - Where to put length: chapter changes about 1.0 s; the debut → now turn 1.3 s; a reveal pause 0.8 s ("diganti…"); a question ("Sekarang?") 0.6 s; names 0.5 s; other lines 0.6–0.8 s.
- `vo_tighten.py`: the opposite (caps pauses); needs an `align1.json` line map.

**Cut-outs and tracing**
- `cutout_person.py`: rembg isnet-general-use + matting, `--keep-largest`, `--kill` boxes, green preview. A PNG that's already transparent is kept as is.
- `trace_sam.py` / `merge_mask.py` / `grab.py`: SAM point/box prompts → merge + hole fill → GrabCut refine. This is the reliable chain for parallax layers and props. BiRefNet gets OOM-killed here, so don't use it.
- `trace_hero.py`: anime-model trace inside a box.
- `trace_doodle.py`: flat-background doodle mask (largest shape, handwriting dropped).
- `upscale_edsr.py`: 4× EDSR for tiny scans/photos. Pin `opencv-contrib-python-headless==4.10.0.84`; OpenCV 5 breaks `cv2`.

**Render**
- `keys.py` (key frames only, for `stills`) and `render_parts.py` (resumable, budgeted parts).
- `WORLDS=<module>.py` picks the world module; parallax scenes route to `pl.py`.

### 3. Examples
- `examples/video20/`: `build_cfg2.py` (timeline → config, inner caption splits), `reel.json`, `glow_worlds.py`, `pl.py`, `glow_living.py`, `cover_glow6.py` (final cover), `tighten.py`, `timeline2.json`.
- `examples/dvn1/`: `build_cfg.py` (caption chunks per inner pause, keyword-timed cues via `tl.mp()`), `reel.json`, `dvn_worlds.py`, `tl.py`, `tmap.json`, `timeline_v1.json`, `vo_gaps.json`, `vo_kw.json`, and `fix_eg.py` + `sam_fig.py` (person + held prop cut-out against a busy painted wall).

## Rules learned (add to memory / playbook)

**Multi-artist "Debut vs Now" format**
- Hook → per-artist chapter (name card → debut → journey → now) → CTA grid of **listed** stock → FOLLOW US.
- Each artist gets its own world.
- Two neighbouring shots never share a world.
- Captions say "(JP)" for Japanese prints.

**Card art**
- Never stretch, recolour or crop a card *when it's shown as a card*.
- Crops of card art are allowed only as **background texture** (`pmanga` panels), in b/w.

**Person photos**
- Trace precisely and check on green.
- Remove tables, furniture and background art.
- A held prop (a plush) stays.
- Never fade a person out. Use a black gradient from the bottom instead (Tetsuo Hara cover feedback).

**Parallax**
- Only on cards with a clean trace (include aura/tendrils in the mask).
- No parallax on the rest.
- Weird-looking scenes get cut, not patched.

**Covers (Video 20, approved)**
- One-line headline ("DEBUT VS NOW!").
- Full-screen card blurred about 30 % under a black gradient.
- Artists as big as the cards or bigger (not every artist is needed).
- One full-body cut-out kept solid with a bottom gradient.
- 3 cards with the hero big and centred.
- Glow on the cards behind only.
- Tight spacing, block centred slightly high.

**Facts**
- Re-verify every claim with 2+ sources before stills ("make sure to do a recheck on the data").
- Check reprints: a "new" card can be a reprint of debut art (the 30th Celebration Charizard = 1996 art), so pick a truly new card.
- Flag mislabelled Kard Avenue listings to the user.

**VO length**
- If the recording is short of the target, pad pauses (`vo_pad.py`) where the edit needs air.
- Say where the pauses went and why.

**Usage**
- About 20 % of weekly usage per reel.
- Reuse the world module per series.
- Ask for all assets + VO at once.
- One stills round with batched notes.
- One heavy effect per video.

## Workflow (unchanged order, new commands)
1. Facts, script, lock, then the clean VO block for the voice tool.
2. VO arrives:
   - `silencedetect` + `vo_kws.py` → line map.
   - `vo_pad.py` / `vo_tighten.py` to the target length.
   - `timeline.json`.
3. Cut-outs (`cutout_person.py`, SAM for props), doodle/parallax traces.
4. `build_cfg.py` → `reel.json` → `check` (OK; "no voiceover line" warnings on split lines are expected).
5. `keys.py` ×2 in parallel → `stills` → publish the stills page → **one batched feedback round**.
6. `render_parts.py` ×2 until 0 left → `render` (or `clip` halves + concat) → `cover` → editor page.
