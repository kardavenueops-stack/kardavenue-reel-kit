# Kard Avenue reel kit — v3.9.2 handoff (from the OP-16 / Reel 1 "Ace vs Akainu" chat)

Please fold this into the **kard-avenue-reel** skill: update SKILL.md, replace the engine files in the kit,
and add the new world library. Delete or archive any older `kard_reel.py` (v3.8 and below) so nothing old
can be picked up by mistake.

## 1. Engine rule (put near the top of SKILL.md)

- Always use `kard_reel.py` **v3.9** (this zip = v3.9.2) with the prerender **worlds** system
  (`worlds.py` + a custom `*_worlds.py` module, `prerender` scenes).
- Do NOT use older engines or the old editing style (plain macro3d / coverflow-only shots, basic pans and
  zooms without worlds).
- Every shot should be a v3.9 world: 3D cards in noir / arena / ink / manga worlds, focus lines, impact
  frames, ink bursts, light sweeps, whip / glitch / zoom cuts.
- Before building, check the version line at the top of `kard_reel.py`. If it isn't v3.9, stop and ask
  for the latest kit instead of continuing.
- Anime clips (if used): near full screen but not over-cropped — show at least about half the frame width,
  and only cover burned-in subtitles with the bottom gradient.

## 2. What's in this zip

```
engine/
  kard_reel.py          engine v3.9.2 (replaces the kit copy)
  worlds.py             world helpers (card3d, bg_*, shuchusen, ink_burst, footer, rgba, ...)
  editor_template.html  editor page template used by `page`
examples/
  op16_worlds.py        world library from Video 19 + Reel 1 (new reusable worlds, see §4)
  build_cfg6.py         Reel 1 v3 config builder (fast cut, 21 shots, timeline-driven)
  reel.json             the config it produces (reference)
  tighten5.py           VO pause tightener (speeds up the pace without speeding up the voice)
  build_audio.py        builds the low anime-clip ambience track mixed under the VO
  cover_v19.py          approved cover layout (hero card + 2 mirrored side cards, card wall, kicker + title)
  cover_reel1.py        same layout, one-line title auto-fit ("ACE vs AKAINU!")
```

## 3. Engine changes in v3.9.2 (kard_reel.py)

1. **Per-scene footer** — optional `"footer": ["LINE 1", "LINE 2"]` on any scene draws the two-line tracked
   credit footer (`footer_img`), so the bottom band is never blank. Skipped on NO_LOGO scenes.
2. **Caption check with split captions** — `check` now validates each entry of `caption_groups`
   (not only `caption`), and orphan-word warnings are skipped in chunks mode.

Everything else is identical to v3.9.

## 4. New reusable worlds (examples/op16_worlds.py)

Run a world: `python3 op16_worlds.py NAME w_NAME --part k/2` (render in two parallel halves, each pass
under 10 min). In the config: `{"type":"prerender","frames":"../w_NAME","world_fn":"<fn>","world":{...}}`.
The runner reads the config from env `REEL` or `reel.json`.

| world_fn | What it does | Key params |
|---|---|---|
| `cardw` | Generic v3.9 card shot: 3D card in a noir/arena/studio/ink world, continuous camera move, optional focus lines, punch-in, impact frames, light sweep | `img, world, h, yaw, pitch, x, y, lines, punch, hit, sweep, foot, glow, card` (`card=False` for boxes) |
| `cardhit` | Card drops/slams in with impact flashes and focus lines | `img, bg, drop, impact[], lines_at, h, yaw, glow, foot` |
| `inkcard` | From white: card appears in b/w, an ink burst floods it into colour (great after a clip that fades to white) | `img, at` |
| `rule` | Card-text close-up: everything dims except the effect text box, then narrows to the key lines (e.g. "8000+ → Rush") | `split` (time of the narrow-in) |
| `deal` | Cards spin in and slam into a 3x2 grid one by one (flash + shake per landing), then push-in and a sweep across the spread — payoff "more cards in stock" shot | `cards[6], order, at0, gap, foot` |
| `duel` | Two cards face off with VS | `a, b, names, vs_at` |
| `split` / `splitv` | Side-by-side / top-bottom split screen | `hit` / `imgs, names, mid, mid_at, foot` |
| `payoff` | Ring then fan of 3 cards | `cards, at, fan, sub` |
| `battle` | Arcade card-battle (Animal Kaiser style) | `win, q` |
| `clipfull` | Anime clip, near full screen with black top/bottom gradients | see §5 |
| `hook`, `war`, `escape`, `stand`, `legacy` | Video 19 story worlds | see code |

Helper `mhit(c, t, at)` = manga impact frames (2 inverted b/w frames, 2 white frames, decaying shake);
any world can call it.

## 5. Anime clip rules (clipfull)

- Frames: extract the clip at native res, 30 fps, into `clip2fr/<name>/`.
- `fh0=1150` (clip scaled to ~1150 px tall). The old value 1560 cropped too much — don't go back.
- `fx` = horizontal focus 0..1 so the subject stays in frame; `push=(1.0, 1.05)` max, gentle.
- `subs=True` only for clips with burned-in subtitles (the bottom gradient goes solid at 81% of the frame);
  `subs=False` shows the full frame.
- Clips are short inserts (1–3 s) that strengthen a VO line; cards stay the focus.
- Clip audio is mixed low under the VO (rms ≈ 0.03, `build_audio.py`), amixed with the engine audio
  (normalize=0, alimiter).
- Don't introduce clips with lines like "dan ini ceritanya".

## 6. Pace lessons (Reel 1 feedback: "too slow, editing not great")

- Tighten the VO pauses instead of speeding up the voice (`tighten5.py`): 0.32 s between lines,
  0.22 s inside lines, 0.42 s after the hook, longer only for an emotional beat (0.62 s).
- Shots 1–2 s, longest about 4 s. Split long lines at their inner pause into two shots.
- Cut on hits: whip/glitch/zoom transitions 0.12–0.2 s, impact frames + SFX on key words.
- Two neighbouring shots must not use the same world/style (e.g. ring payoff followed by deal grid,
  not two ring/fan shots in a row).

## 7. Render recipe

```
python3 build_cfg6.py                         # writes reel.json from the timeline
python3 kard_reel.py reel.json check
for w in <world list>; do python3 op16_worlds.py $w w_$w --part 0/2 & python3 op16_worlds.py $w w_$w --part 1/2; wait; done
python3 kard_reel.py reel.json stills stills.jpg
python3 kard_reel.py reel.json clip p1.mp4 0:28  &  python3 kard_reel.py reel.json clip p2.mp4 28:END
python3 -c "import kard_reel as k; k.load('reel.json'); k.build_audio('eng.wav')"
ffmpeg ... concat p1+p2, amix eng.wav + clip_audio.wav, 12 Mbps H.264
python3 kard_reel.py reel.json page <dir>     # editor page files
```
To fix one shot, re-render only that time range with `clip` and splice it in.
