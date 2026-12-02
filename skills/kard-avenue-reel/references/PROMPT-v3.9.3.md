# Prompt for a new chat (kit v3.9.3)

Paste this at the start of a new chat in the KARD VIDEO GENERATIONS project, then add the video brief underneath.

---

/kard-avenue-reel

Use the Kard Avenue reel kit **v3.9.3** from the GitHub repo `kardavenueops-stack/kardavenue-reel-kit` (attach and clone it; use `skills/kard-avenue-reel/`). Before anything else:

1. Check that `references/kard-reel-v3.9.3-notes.md` exists and that playbook §23 is present. If either is missing, stop and tell me the repo isn't updated yet.
2. Read SKILL.md, playbook §16–§23, `references/kard-reel-v3.9.3-notes.md` and the project memory for Kard Avenue reels.
3. Set up `work/` with the engine (`engine/kard_reel.py`, `worlds.py`, `living.py`, `fonts/`, `editor_template.html`), the sound pack, and the full world chain: `examples/op16/op16_worlds.py`, `examples/video20/glow_worlds.py`, `examples/video20/pl.py`, `examples/dvn1/dvn_worlds.py`. Use `tools/` for the VO, tracing and render steps.

You may use everything in v3.9.3:
- **Scenes:** `trio`, `tease`, `chapter`, `year`, `tm` time machine, `split`, `design`, `pixel`, `dex` scanner, `eye`, plus the Video 20 scenes (`hook1/hook2/intro/macro/pair/join/hara/hit`).
- **Worlds:** `tunnel`, `crt`, `blue`, `pmanga` (Pokémon manga panels from the video's own cards) and `bokeh/stars/paper/forest/water/ring/sun/halftone`.
- **Clean parallax:** `pl.py`, on 1–2 cards with a precise trace only.
- **VO:** `vo_kws.py` landmarks, `vo_pad.py` to lengthen by pauses, `vo_tighten.py` to shorten.
- **Cut-outs and traces:** `cutout_person.py`, SAM/GrabCut tracing, `trace_doodle.py`, `upscale_edsr.py`.
- **Render:** `keys.py` and `render_parts.py` with `WORLDS=<module>.py`.

Build any new motion as a new `*_worlds.py` on top of `dvn_worlds.py`. Never edit the engine core. Keep the series look but give each video at least one new motion and one heavy effect.

Workflow:
1. Recheck all facts with 2+ sources, and check stock (include JP versions listed under English names).
2. Script for me to lock, then the clean VO block.
3. With my VO: map every line to the real recording, then pad or tighten to the target length and tell me where.
4. Stills on an editor page, one batched round of my notes.
5. Render, cover, editor page, script doc to the Project, post caption.

Brief: <topic / artists / cards / target length / anything special>
Assets: <zip of card scans + artist photos>   VO: <attach when ready>

---
