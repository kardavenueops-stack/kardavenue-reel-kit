# Video 32 · Christmas gifts "card or box?" (approved 18 Dec 2026)

Final: v3 video (75.0 s) + cover_final. Working copies from `/tmp/v32/work`: fix paths before reuse.
`v32_worlds.py` imports `cf_worlds`, `op16_worlds`, `st2_worlds`, `worlds_ctr`, `v31_toon`, `v31_worlds`, `v32_chara`: copy the saya-tsuruta and debut-vs-now modules into `work/` too. `engine/worlds.py` already has this video's card-edge fix (thickness edge = darkened card face, not light grey).

Reusable ideas:
- Story script with a "kamu" POV and three people (gift swap / partner / yourself), one card-or-box choice per budget; ends asking the viewer. `script_v3.md`, `vo_script_final.txt`, `vo_block_with_style.txt` show the VO block format with the Google AI Studio style note.
- Character rig `v32_chara.py`: main character (red beanie, mustard scarf, green sweater) + partner (brown hair, red bow, teal cardigan), fixed look across shots, real faces/hair/clothes/shading, POV shots facing the other person.
- Per-chapter mood/grade (partner chapter = warm bloom, bokeh, light leak; "yourself" beat = lonely desaturated shot that warms up).
- Kraft gift-tag UI `gtag()`, satin ribbon chips `ribbon()`, ribbon-pull/paper-tear hook `S_hook`, 34 drawn toon scenes (wallet, stocking, rooftop gift, sleigh, snowmen, party, POV shopping-cart aisle).
- Product shots on spotlit plinths (`S_hold`), not drawn POV hands ("serem").
- `timeline.json`: line map made with silencedetect segments + syllable-peak DP (see notes v3.9.4 §VO sync).
