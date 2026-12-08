# Video 25 — Counterfeit Check (main + trial), approved 8 Dec 2026

Educational / MOFU reel, CTA "save this": a news hook (1.7 M fake cards seized in Rotterdam) and 5 collector-level checks.
Main reel 68.4 s, trial 70.3 s. Engine `kard_reel.py` v3.9.3, unchanged. All new motion lives in `cf_worlds.py`.

**The user loved the animated/vector "explainer" worlds in this reel.** Reuse them, and build new ones in the same spirit, whenever a line talks about something that has no good photo (numbers, places, processes, "your collection").

## Files

| File | What it is |
|---|---|
| `cf_worlds.py` | world library. Chain: `worlds.py` ← `op16_worlds.py` (op16_reel2) ← `cf_worlds.py` |
| `build_cfg.py` → `reel.json` | main config builder; shot times come from `timeline2.json` (VO phrase map) |
| `make_trial.py` → `build_trial.py` → `reel_trial.json` | derives the trial from the main builder: swaps the VO/timeline, replaces the first 3 shots with the trial hook and adds hook captions |
| `align.py`, `tighten2.py`, `tighten_trial.py`, `timeline*.json`, `align_trial.json` | VO landmark → tighten → timeline workflow (pauses: line ends .30–.32 s, inside a line .18–.22 s, hook .38–.45 s, room tone in gaps) |
| `cover_alt.py` | approved cover (detective magnifier over the fake print, "5 CARA CEK KARTU PALSU" / "KARTUMU ASLI?", centred) |

Run: `export REEL=reel_trial.json` (default `reel.json`), then `python3 cf_worlds.py NAME w_NAME [--part k/2] [t ...]` for frames.
Render two halves in parallel. Render heavy macro shots **alone**: run in parallel, they get OOM-killed.
Then run `kard_reel.py REEL check / clip OUT a-b / render OUT`.
Paths in the build scripts are this video's working paths (`/home/claude/v25/...`); adjust them before reuse.

## Animated / vector worlds (the ones to reuse)

All of these are drawn in code, monochrome (black / white / grey). Red is used only for FAKE. Colour comes only from photos and cards.

| World | What it does | Key params |
|---|---|---|
| `swarm` | 3D storm of card backs flying past in depth (fog, sprite rotation, near-card shadows) + a big count-up | `counter=dict(a, b, n, y, label)` (count from `a`s to `b`s up to `n`) |
| `dive` | camera dives into one card in the storm; it flips into a real photo; red scan line; FAKE stamp | `flip, scan, stamp_at, img` |
| `port` | drawn 3D night port: container (`quad_warp`) gets scanned by a beam; doors open showing boxes; location tag | `open_at, scan=(t0, t1), tag_at` |
| `tower` | card stack rising past the frame with a metre counter (scale proof for "515 m") | `top` |
| `shell` | shell game: real and fake card backs swap, then "REAL OR FAKE?" | `a, b, swaps, q_at` |
| `deck` / `deck2` | numbered check cards dealt into a fan with SAVE THIS / ticks for "check all 5" | `at, gap, save_at` / `ticks` |
| `chap` | chapter slam: number + title over an ink world, optional image | `n, title, img, world` |
| `layers2` | full-frame animated cross-section of a card: REAL top / FAKE bottom, particles, light from below, real blocks vs fake glows | `beam_at` |
| `binder3` | **trial hook**: 3D open binder spread. Pages bend as they turn (22 strips with shading, specular sheen, cast shadow). Turned pages stay on the left showing card backs. Metal rings, desk-lamp light, depth of field. The camera moves nonstop from **frog's eye → top-down POV**. Fake reveal: glitch → red flash + slight colour split → slow ~1 s glide onto the fakes → pulsing red outline + FAKE stamps → real cards greyed. Tiny shake only. | `pages=[[9 imgs], ...]` (last page holds the fakes), `fakes=[idx]`, `flips=[[t0, t1], ...]` back to back, `fake_at, gap` |
| `ring` | 3D showcase ring of cards + AUTHENTIC stamp, footer "KARD AVENUE / EVERY CARD 100% AUTHENTIC · GUARANTEED" | `cards, stamp, stamp_at` |

Photo / evidence worlds:
- `photo`: evidence camera on a real photo. Eased `path=[[t, cx, cy, view_h, roll], ...]`, traced `lifts`, `rings`, `chips`, `stamps`, `labels`, `counter`. `spot` gives an editorial noir band. Use `wobble=False` for a plain left-to-right pan.
- `evid`: the photo print lies in a lit 3D desk scene. A `loupe=[[t, sx, sy, r, zoom], ...]` magnifier glides over the detail. `cam` gives a push-in that dissolves into a full-resolution close-up and super close-up (BORDER_CONSTANT dark fill, never reflect).
- `split`: full-bleed top/bottom FAKE | REAL (`HALVES` cover the whole canvas). Twin magnifiers light **one spot at a time**: `spots=[[t0, fx, fy, rx, ry, caption, zm, r], ...]`. Labels sit on the divider.
- `pair`: two cards side by side with lifts.

`binder3` building blocks you can lift into new worlds:
- Camera: `_kf` (keyframe interpolation), a pinhole `proj()` (look-at camera with target, distance, pitch, yaw and roll, f = 1500), and `quad()` (perspective-warp a texture onto any 3D quad inside its bounding box, with an anti-aliased mask).
- Page curl: the page is cut into strips; each strip angle is `theta − .75·sin θ·(s/PW)^1.4`, positions come from integrating along the page, back faces use their own texture, and strips are drawn far to near.

## What the user asked for (do these by default)

- **Hooks relate to the viewer first** (boss): open on the viewer's own collection, then use the news as proof. Trial hook A: "Bayangin, sebagian kartu yang kamu punya sekarang… ternyata palsu! Bulan lalu, bea cukai Belanda…"
- **Pictures must show what each line says.** When no photo fits, build an animated world (storm, port, tower, binder) instead of zooming into a weak photo.
- **Camera:**
  - Keep moving continuously. No stop-start, and no camera that only moves during page turns.
  - Gentle pushes onto the key detail (about 1 s glide), no harsh snaps.
  - Shake stays tiny.
  - Interesting viewpoints, e.g. frog's eye rising to a first-person POV.
- **Objects must stay where physics puts them:** a turned page has to stay visible on the left. Things never just vanish.
- **Card backs and text must never be mirrored:** check a full-resolution crop of the left page/back faces before rendering.
- **Comparison photos:** close-ups and super close-ups on the real photographed card for texture beats (not official scans). Only light what the VO mentions; if a source photo has red circles, either name them in the VO with a split screen plus magnifiers, or keep them out of view.
- **Split screens cover the full canvas**, and so do diagrams (`layers2`).
- **Facts:**
  - Triple-check every fact.
  - Use "bulan lalu" rather than "kemarin" for older news.
  - The top Jirachi circle is art beyond the frame (Amazing Rare), not foil.
  - Never claim stock that isn't confirmed (footers use the guarantee line instead).
- **Preview workflow:** show only the revised shot(s) on the editor/Revised Shots page, get approval, then render the full reel. Re-encode previews under the 32 MiB publish limit (`-crf 23 -maxrate 8M`).
- **Trial Reels:** the same video after the hook, no cover.
