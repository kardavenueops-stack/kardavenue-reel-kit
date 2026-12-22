# Video 33 · "Most searched cards in Aura Seeker" (JP M7), 21–22 Dec 2026

Final: v5 video (75 s) + cover v15 (`cover33b.py`). Working copies from `/tmp/v33/work`: fix paths before reuse.
`v33_worlds.py` imports `worlds`, `op16_worlds`, `st2_worlds`, `worlds_ctr`, `v31_toon`, `v32_worlds`, `v32_chara`: copy the saya-tsuruta, debut-vs-now and christmas-gifts modules into `work/` too.

Look: night dojo, per-card aura flames, sumi brush bands, brush rank numerals + red hanko stamp, a time-lapse room (moon → sun → moon), a dark velvet "luxury" showroom.

Reusable ideas:
- `acard()` / `aura()`: aura computed from the card's own 3D pose (rounded mask, moves with the card); noise scrolls with sub-pixel interpolation (integer steps read as an FPS drop).
- `S_hook` real pack tear flowing straight into `S_fan` (swipe the FRONT card aside and tuck it behind, like a real opening).
- Cartoon story beats: `phone_ui`, `notif_banner` (lock-screen notification before the chat), `S_chat`/`S_reply` (clean chat UI: group name never under the avatar, long lines wrap in the bubble, zooms keep the phone centred below the logo), `hand_hold`, `thumb_tap`.
- `S_macro`: stepped crash-zoom + focus lines + glint, avoiding card text. `S_sar_spin` slow turntable on a mirror plinth with key lights switching on, anamorphic flare, gold dust. `S_sar_rocks` / `S_sar_air`: varied repeat shots of the same card (ink b&w → colour flood; charge-up + shockwave + colour split).
- `S_warp(fn, od)`: replay an existing world time-stretched to a new length so its beats land on the real VO words (used to re-sync shots 21–27 without redesigning them).
- `dimc`: real cards in shadow inside dark silhouettes (never empty black blocks). Never cache images per float size inside a frame loop (it ran out of memory).
- `prep_assets.py`: official pack/box cut-outs. `tighten.py` + `timeline.json`: VO tightening + line map.
