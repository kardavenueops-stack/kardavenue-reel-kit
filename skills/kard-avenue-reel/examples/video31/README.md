# Video 31 "Kepingan Salju" — world library + scripts (approved 14 Dec 2026)

Christmas snowflake-stamp documentary reel, 66.4 s, engine kard_reel.py **v3.9.3**. Script: `claude/video-31-kepingan-salju-script.md`; lessons: `claude/kard-reel-v31-notes.md` (Project).

## World chain
`worlds.py` ← `op16_worlds.py` (examples/op16_reel2) ← `cf_worlds.py` (examples/video25) ← **`salju_worlds.py`** ← **`toon_worlds.py`** ← **`xmas_worlds.py`** ← **`fun_worlds.py`**
Run any world: `python3 fun_worlds.py NAME w_NAME [--part k/2] [t …]` (config from env REEL or reel.json). Render with `WORLDS=fun_worlds.py`.

| File | Worlds / helpers |
|---|---|
| salju_worlds.py | night + snow `bg_snow`/`snowfall`, `flake_icon`, `sparkle`, `trim` (glyph-box trim for centring), centred `chip`, pinhole `Cam` (+`tz`, **mipmapped textures** = no flicker), `advent` (3D advent calendar: thickness, ribbon, gold-foil numbers, fairy lights; modes pov/empty/tour/door24), `cardsnow`, `stampmac` (log-zoom eased macro), `years`, `vanish`, `binderS` (cf binder3, white highlight, gentler camera), `search`, `vstamp`, `coin`, `storm`, `pikarow`, `novcal`, `chart`, `wall`, `payoffD`, `chapS`. Accents `GOLD`, `RIBBON` |
| toon_worlds.py | cairo 2D cartoon: original blocky kid (red cap), room/window/town; `toon` modes `morning` (walk-in, opens door 1), `gone` (empty 2026 spot), `google` (typing, lifts card, "?") |
| xmas_worlds.py | `worldmap` (dot-matrix map from world110.json), `gifts` (3D gift corridor + DAY counter), `pikafly`, `novcal2` (filled-frame calendar, ribbons, string lights) |
| fun_worlds.py | `cardout` (zoom into the cartoon slot → real card lifts out), `worldmap2` (gold delivery arc + bouncing pins), `giftpop` (gift bounce, lid blast, card springs out, coin flips out), `globe` (snow globe, shake to swap year), `chart3d` (3D price line, camera tracks the head) |

Shots used in the final: toon morning · cardout · evid(2008 box) · years · toon gone · chapS 2008 · advent tour · stampmac gold · advent door24 · stampmac silver · worldmap2 · binderS · evid(forum) · toon google · chapS 2022 · vstamp · giftpop · gifts · globe · novcal2 · evid(2025 box) · chart3d · wall · payoffD · end_card.

## Scripts
- `prep_assets.py` — asset prep (aNN → cNN rounded/upscaled cards, coin crop, forum crop with name blurred, world110.json export).
- `align.py` + `align2.json` + `kw.json` — VO phrase map (silencedetect -32dB d=.12 + pocketsphinx landmarks); `tighten2.py` from the kit → `timeline2.json`.
- `build_cfg.py` → `reel.json` (timeline-driven, two phrases split at measured inner pauses).
- `render.sh` — frames, stills, two-half clip render, single audio build, concat, web preview, single-shot splice recipe, cover.
- `cover31.py` — cover (hero DP16 Pikachu, Bidoof/Glaceon ±8°, blurred calendar bg, 3-line headline auto-sized).

Not included: card images and VO (user's zip/recording), engine + base worlds (in the kit).
