# Video 31 · Debut vs Now (Kouki Saitou / Akira Komayama / Naoki Saito), approved 18 Dec 2026

Final: v4 video + cover v9 (`cover31e.py`). Working copies from `/tmp/v31/work`: fix paths before reuse.
Render with `WORLDS=v31_toon.py` (it imports `v31_worlds.py`, which imports `st2_worlds`, `dvn_worlds`, `op16_worlds`, `cf_worlds`, `worlds_ctr`: copy saya-tsuruta + dvn1 + op16_reel2 + video25 modules into `work/`).

Reusable ideas:
- "Artist's museum" theme: museum placard text UI (`placard`), gallery hook, `S_xsec` museum cross-section with a camera pull-back from a dusty debut archive to the lit NOW room (Arsya liked it).
- `S_dusty`: debut card in a real place covered in dust that gets cleaned (desk wipe, cork board fall, card shop with a hand brushing), one consistent perspective.
- Cartoon clips: `toon()`, `person()` + scenes `S_museum S_attic S_rip2 S_storm2 S_hunt S_crowd S_wall S_phone S_vs2`.
- `S_chap4`: chapter cards with the artist's graded cut-out.
- Debut vs Now cover series format: big NOW card centre, two tilted cards behind, artists' cut-outs in front (same size/height/grade; an icon in a white rounded tile when there's no photo), white names, yellow kicker "ILUSTRATOR POKÉMON TCG · VOL. N", title "DEBUT VS NOW!".
- `tighten.py` + `timeline_tight.json` (VO pause tightening), `strip.py` (now generic in `tools/strip.py`), `runall.sh` (parts render).
Lessons: Aquapolis as an underwater city read wrong; trainer cards on a generic stadium "don't fit" (use a blurred backdrop from the card's own art); few small text badges; balance effects across all artists; grade artist photos to the scene.
