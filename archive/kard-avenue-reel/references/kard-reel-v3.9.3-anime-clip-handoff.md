# Kard reel kit — v3.9.3 handoff: the ANIME-CLIP REEL format (OP-16 Reel 2 "Es Lawan Magma", 4 Dec 2026)

The boss approved Reel 2 v5 and asked that **every similar reel follow this format from now on**
("lebih idup, lebih dynamic … next harus gini terus"). Fold this into the **kard-avenue-reel** skill:
add §1–§5 to SKILL.md / the playbook, replace the engine files, add the world library and the tools.
v3.9.2 (Reel 1 handoff) still applies; this builds on it.

## 1. When to use this format

Story/lore reels about a franchise that has animation:
- **One Piece** → the One Piece anime
- **Pokémon** → the Pokémon anime
- **Riftbound** → League of Legends animation / Arcane

The user supplies the episode files (mp4). Do not download from streaming/piracy sites; ask for the files.
Find the moments yourself with timestamped contact sheets (`ffmpeg … fps=1/8 … tile`), then zoom in at 1–2 fps.

## 2. Structure and story rules

- Tell only **2–3 moments** per reel (one story, linear, simple for non-fans). Split big lore into a series.
- A relatable framing works well (Reel 2 told a succession fight as an office promotion: candidates, "interview",
  HIRED / RESIGNED stamps). Keep every fact checked; wording must never overstate.
- **Product beats = collectible angle, never gameplay.** No card effects, cost/power, DON!! etc. — these are
  collectibles. Talk rarity, Manga Rare / alt-art design, "first set with…", Japanese prints in stock.
  Avoid obvious lines like "hard to pull from a box".
- Mix anime and cards all the way through: **anime inserts of 3–5 s** for story beats, v3.9 card worlds between them.
  Cards still close the reel (collectible beats, big-battle lineup, end card).
- Length ~65–70 s; VO pauses tightened, voice never sped up.

## 3. Anime clip rules (world `clipfs` in examples/op16_reel2/op16_worlds.py)

- **Full screen** (crop around the subject, `fx`/`fy`), slow push (≤1.08), only a **light black gradient** top and
  bottom for depth. **No letterbox/cinema bars** — they don't suit 9:16 (boss feedback).
- **Two or more subjects in one clip → split screen** (top/bottom), each half framed on its own subject:
  `split=[{cx, cy, h}, {cx, cy, h}]`.
- If the subject is too wide for a 9:16 crop, use `band=.62`: a tall band of the wider frame over a blurred,
  dimmed fill of the same shot.
- Two cuts in one shot with different framing: `fxs=[fx_first, fx_second, switch_frame]`.
- **Clean the frames**: `clean_clips.py <clip>` removes burned-in subtitles and the corner watermark by inpainting
  (`subclean.py`). Extract clips at 1080p (`scale=-2:1080`) for sharpness.
- The clip must **clearly show what the VO says**. If the key object isn't obviously the character's (e.g. Kuzan's
  prosthetic leg), open on the character's face first, then the object.
- **Character's own line as anime subtitle**: `animesub=[[text, t0, t1, y]]` — white text, thick black outline,
  shown on the shot where that character is talking.
- Stamps over clips blend through as an overlay: stamp entry 5th value = overlay strength (e.g. `.9`).
- **Real clip sound**: keep the clip's original audio audible on key moments (per-clip gain as 5th value in
  `timeline.json` clips, e.g. `.085`); everywhere else the clip ambience sits low (rms ≈ .03) under the VO.
- Credit footer on every clip: `ONE PIECE · EPISODE 1115` / `© EIICHIRO ODA / SHUEISHA, TOEI ANIMATION`.

## 4. Next to try (boss request)

- **VO breaks for the character's own sound**: pause the VO for a beat and play the character's signature audio from
  the episode —
  - One Piece: their laugh (e.g. Blackbeard's laugh when he's introduced), famous line or signature move shout
  - Pokémon: the Pokémon's cry
  - Riftbound: a dialogue line from an Arcane scene
  Plan it in the script (leave a gap in the recording block, mark it `[SFX: Blackbeard laugh, ep X mm:ss]`).
- Upload finished reels to Google Drive.

## 5. Engine + worlds added in v3.9.3

**Engine (`engine/kard_reel.py`)**
- New transition `trans: "burst"` (`xfade_in` ≈ .3): old shot punches in, white-hot shockwave ring + radial
  streaks + flash, new shot revealed inside the ring. Use into big battle/clash beats, with ~0.5 s extra hold on
  the shot before it so it isn't hurried.

**World library (`examples/op16_reel2/op16_worlds.py`)**, run `python3 op16_worlds.py NAME w_NAME --part k/2`:

| world_fn | What it does |
|---|---|
| `clipfs` | Full-screen anime insert (split / band / fxs / animesub / overlay stamps / impact frames) — §3 |
| `vacant2` | Cinematic hook: lightning reveal, boss card rises from smoke and shatters, VACANT stamp, ice + fire storms carry two cards in, lightning clash |
| `stampcard` | Card "file" in a world with rubber stamps (CANDIDATE #1, HIRED, RESIGNED…), labels, drop-in, drain to b/w with frost |
| `days` | DAY 1→10 counter slamming while two cards trade hits (start `t0` after the incoming transition) |
| `fireice` | World split diagonally into ice (snow) and fire (embers) with a card in each half |
| `bigbattle` | Big-battle lineup: one side charges down, the other up, lightning + shockwave, VS, hold the line |
| `vault` | Collector's vault: Manga Rare in a glass case, volumetric beams + dust, "AMONG THE RAREST" → red reticle lock + camera flashes "MOST WANTED" |
| `comicpage` | Manga panels fly in b/w and lock into the card, gutters close, colour floods in |
| `mangaglide`, `tenth`, `rule2` | Macro glide across panels; card in front of a boss card + stamp; card-text spotlight in phases (only for non-collectible content) |

Helpers: `put_stamp` (solid worn rubber stamp, `overlay=` for see-through), `mhit` (manga impact frames),
`_ring` (shockwave), `_crop` (sharpened crop for clips).

**Tools (`examples/op16_reel2/`)**
- `tighten2.py` — splices a re-recorded VO (lines replaced) into the main VO, level-matched, pauses tightened,
  writes `timeline.json` line times.
- `build_audio.py` — clip ambience track from several episode files, per-clip gain.
- `clean_clips.py` / `subclean.py` — subtitle + watermark removal on extracted frames.
- `build_cfg.py` — full Reel 2 config (25 shots, timeline-driven) as the reference build.
- `cover_reel2.py` — cover in the approved card layout with a **split-screen anime still as the background**
  (top = ice side, bottom = fire side), one-line headline "AOKIJI vs AKAINU!", block centred under the logo.

**Sounds (`sfx/`, 48 kHz stereo WAV, from the user's "More Sound Effects" pack)**
`whoosh2` (metal whoosh), `bonecrack`, `flash` (camera flash — every stamp), `ding`, `glitch` (cuts into clips),
`gdclick`, `pop`, `rizz` (villain grin), `uiclick` (label pops), `switch` (counter ticks).
