# Module: `world` (`scripts/modules/world.py`, `scripts/indian_sets.py`)

Scope: Background details, street/room props, and in-world text (shop signs, station boards, room labels, and overlays).

## Responsibilities
- **Atmospheric Backdrops:** `sky`, `sun`, `cloud`, `stars`, `skyline`, `street`, `ground_street`, `stage`, `plain`.
- **Interior & Street Props:** `wall`, `window`, `lamp`, `couch`, `desk`, `table`, `plant`, `frame_pic`, `streetlamp`, plus Indian sets (`set_haveli`, `set_dark_corridor`, `set_village_night`, `draw_arch`, `draw_marigold_garland`, `draw_diya`, `draw_rangoli`).
- **In-World Text & Overlays:** `world_sign` (diegetic shop signs, station boards, room labels), `tag`, `stamp`, `bubble`, `caption`, `parchi`, `rule_banner`, `card`, `counter`, `bigword`, `arrow_label`, `icon`.

## Isolation Boundary
- Never modifies character anatomy, outline stroke rules, or palette definitions (`look`).
- Never computes camera zoom/pan/shake (`camera`) or collision/grip coordinates (`logic`).
