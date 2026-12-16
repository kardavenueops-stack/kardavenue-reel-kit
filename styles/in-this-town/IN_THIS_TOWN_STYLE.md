# "In This Town" style — Kard Avenue toy-town look (style memory)

A blocky toy town in the Roblox / LEGO mood, rendered like a finished 3D animation. The style was built for Video 30 (Christmas Wishlist). The real cards still carry the product moments. The town gives the story, the characters and the feeling.

## 1. The look in one line
A bright storybook night (or a clean sunny day) in a dense, lived-in toy town. Chunky R6-style characters have big expressive faces and real-looking materials, lit like a real place. Nothing is flat, empty or dark.

## 2. Characters
- **Body:** R6 blocky proportions:
  - 2×2×1 torso, 1×2×1 arms and legs
  - a big rounded-cube head (about 1.35 × torso depth) with soft bevels everywhere
  - hands as skin-coloured end blocks, shoes as slightly wider blocks with soles
- **Faces are decals and they act.** Thick dark ink and big shiny eyes, plus brows, blush and an open mouth with a tongue when needed. The set: smile, grin, wow (round eyes + O mouth), think (one brow up, side mouth), yum (closed happy eyes + open mouth), shout, hope (looking up, soft smile), happy2 (closed eyes laughing), cheeky (wink). Switch expressions inside a shot on the beat (e.g. smile → wow when the card appears).
- **Main character = "best-dressed kid in town":**
  - red quilted puffer jacket with a KA chest patch, and a black crossbody bag with a gold buckle
  - mint headphones round the neck
  - cream knit beanie with round sunglasses pushed up on top
  - beige cargo pants with pockets, chunky white sneakers with red soles
  - Always recognisable, always the best outfit on screen. Keep him in every story beat he belongs to.
- **Crowd:** every extra is different:
  - shirt colours: red, blue, yellow, green, purple, orange, teal, white
  - hair and hats: spiky, side-part, bun, cap, beanie, Santa
  - skin tones vary
  - props in hand (gifts, booklets, food)
- **Never draw Pokémon or other IP characters.** Only the real card scans appear. Cards are images on thin card planes with a slight glow.

## 3. Animation logic
- **Walking is foot-planted:**
  - travel speed comes from the stride (leg length × swing), so the feet never slide
  - hips dip as the legs open, arms swing opposite to the legs
  - ease in and out over 0.2–0.35 s at start and stop
  - footfall times are exported so footsteps (if used) land exactly on each step
- **Everyone is alive:** idle bobbing, heads turning, arms busy (eating, holding, pointing, waving), small hops when cheering. No statues in frame.
- **Reactions are big and readable:** arms up to cheer, a lean in to look, a turn to camera to ask the viewer something.
- **Objects obey physics:** things fall and land, lids fly off and tumble, a card rises with an ease-back overshoot, coins spin while falling and lie flat after landing.
- **Book / booklet:** held in two hands and tilted toward camera. The cover swings open on the spine, then 1–2 pages turn, and the card sits on the revealed page. Never a page flipping off a table.

## 4. Shots and editing
- **Cut often:** a new camera setup every ~1–1.5 s, following the VO phrases. Each story beat is 2–3 setups: wide establishing → medium action → close-up reaction or detail.
- **Close-ups sell it:** faces fill the frame (framed from the character's head position so they never miss), with the main kid's reactions at the key words.
- **Camera always moves:** slow push, dolly, crane down or tracking walk, with gentle depth of field on close-ups.
- **Camera (conditional):** for street establishing shots, eye level ~1.6 m with a wide ~22 mm lens looking down the street gives the most real "I'm standing in this town" feel. Use it when the beat is about the place. Character beats use the closer, lower, character-led framing.
- **Never empty:** every frame has foreground, middle ground and background life. Use people, string lights, bunting, fences, snowmen, parked toy cars, bushes, mailboxes, lamps, windows that glow, signs and posters. Wide shots must not show bare road or sky alone.
- **Mix with the usual Kard Avenue style:** card close-ups, real scans and the normal card worlds sit between town shots. Keep the Kard Avenue logo on top, captions plain white with a strong shadow, and the credit footer.

## 5. Materials and light (what makes it look rendered, not "raw")
- **Materials:**
  - add noise, dirt and roughness variation to every material, with no flat colours
  - bevel every block and use soft speculars
  - give snow a slight sparkle, windows a warm glow, metal some sheen
- **Light:**
  - render with path tracing: one key light (sun or moon), a real sky, and light that bounces
  - add warm practical lights (windows, shop doors, string bulbs, candles, fireplace) against a cool blue night ambient
  - add a soft key that follows the camera so faces always read
  - **Night should feel bright and magical, not dark:** rich blue sky with stars, a big moon, warm pools of light
- **Colour:** saturated but clean (AgX-style punchy tone mapping), bloom on bulbs and glowing cards, plus a 2D snowfall overlay.
- **Inside rooms:** warm wall colours, framed cards on the walls, string lights, a window showing the night outside, a tree or fireplace for warmth.

## 6. Sound
- **Movement sounds only.** Use soft whooshes on cuts, card swishes and soft taps when cards move or settle, a paper sound for books and paper, a pop when a card appears, and soft clicks for UI-like beats (e.g. decoding letters).
- **No world/ambient sound:** no wind or room beds, footsteps, crowd voices, chewing or construction-like thumps.
- Everything soft and below the VO; nothing harsh or "cling". No music on main Reels.

## 7. Cover in this style
- One full-resolution 3D still. The main kid stands front and centre holding a gift, smiling, in front of a big decorated tree or a town backdrop.
- The cards float in a fan above and behind him: the two hero cards largest in the middle, two more at the sides. They're rendered sharp (no blur on the cards) and as big as the frame allows.
- Kard Avenue logo at the top. A small red pill kicker plus a two-line headline (white line + yellow line) in the lower third, over a medium-dark bottom gradient. The headline sits just below the main prop, not too high.
- Keep cards, kid and headline inside the 3:4 grid crop.

## 8. Practical notes (2-CPU workspace)
- **Engine:** Blender (bpy) + Cycles CPU, about 3 spp with OIDN denoise and low bounces. Render town shots at 24 fps, 432×768, then post-process: upscale, sharpen, bloom, snow.
  - Roughly 4–6 s per frame, so a full town pass of ~35 s takes about an hour.
  - Cover stills render at full 1080×1920.
- Always render test stills of every camera setup first and check framing (no camera inside walls, faces visible, nothing blocking the subject), then render frames resumably.
- Keep the matching toolkit (`bt.py`, `bt2.py`, `shots2.py`, `cover.py`) as the starting point. It holds the R6 figures, hero outfit, faces, foot-planted Walk, set dressing, look and lighting, and the head-framed camera helper.
