# Video 28 — Rianti Hidayat "coretan" reel + TRIAL (hook D)

Engine v3.9.3, repo commit edecfa0. Shared modules used unchanged (byte-identical to the repo):
engine/kard_reel.py, engine/worlds.py, engine/living.py, examples/op16_reel2/op16_worlds.py, examples/video25/cf_worlds.py, tools/vo_kws.py.

Import chain: worlds.py <- op16_worlds.py <- cf_worlds.py <- rianti_worlds.py <- rianti_v3.py <- rianti_trial.py

| File | What it is |
|---|---|
| rianti_worlds.py | v1/v2 worlds: desk (pencil sketch of her Togedemaru, DITEGUR! stamp, ink flood), name, world, flight, status, flyimp, volt (Electivire, full card then slow R→L close-up) |
| rianti_v3.py | v3 worlds: crt2, itemget2, tablet2, pika2, master2 (master-set grid crop), tvcredits, shop |
| rianti_trial.py | TRIAL world `coll`: toploader collection on a desk, Pikachu 19/30 lifts, 3D Indonesia map + Bandung pin |
| build_cfg.py → reel.json | main reel config (18 scenes, 64.22s) |
| trial.json | trial config (hook D + main scenes from the name card, 60.4s) |
| render_all.sh | renders every world in 2 parallel halves |
| cover.py | main cover (trial has no cover) |
| storyboard_sb.py | storyboard sheet used for the first review |
| post_process.sh | VO timing, clip/concat, single-scene splice, cover, trial splice, editor pages |
| tmap.json, timeline.json | VO timing maps used by build_cfg.py |
| assets/sea_map.json | Indonesia + neighbours outlines (Natural Earth 110m, from geopandas 0.12.2's bundled naturalearth_lowres) |

Not included: card/photo/game assets, the VO recordings and renders (large, and the card images belong in the team's asset storage).
