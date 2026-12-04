# Master Style Engine (`01_master_skill/style_engine.md`)

Extracted from `00_reference/reference_params.json` (`lv_0_20261204064118.mp4`).

## 1. Exact Color Palette Constants
| Role | HEX | Usage |
|---|---|---|
| Shadow | `#181514` | Deep floor/corner shadows & dark outlines |
| Midtone | `#725C47` | Warm architectural wood/wall midtones |
| Highlight | `#D0B1A0` | Soft warm highlight accents (never `#FFFFFF`) |
| Skin (Lit) | `#D9975D` | Key-lit warm skin tone |
| Skin (Shadow) | `#241012` / `#9E663C` | Directional shadow gradient away from light |
| Warm Light Source | `#F8F3CC` (core) / `#D98A36` (halo) | Wall bulbs, diyas, practical lamps |
| Cool Light Source | `#303F59` | Moonlight window shafts & diagonal bar shadows |

## 2. Lighting, Shading & Depth Rules
- **Mean Brightness:** `~54 / 255` | **Shadow Coverage (`Y < 50`):** `~59%` (night interior) / `20–25%` (balanced lit control room).
- **Glow / Bloom Radius:** `87 px` (`@ 1080p`) half-max radius around practical bulbs/diyas.
- **Background Gaussian Blur:** `6.5–8.0 px` (`@ 1080p`) on background layer; midground character `100%` sharp.
- **Rim Light:** Soft feathered offscreen blur (`8–12 px`, `25–35%` opacity), never harsh `100%` cyan strokes.

## 3. Line Work & Character Proportions
- **Tapered Brush Outlines:** `1.5 px` top-left (`w_tl`), `3.5–3.8 px` bottom-right (`w_br`) via `brush_shade()`.
- **Head-to-Body Ratio:** `1 : 4.2` (`head ~24%` of standing height).
- **Hand & Prop Grip:** Articulated 5-finger gripping hand (`draw_hand_5finger()`) anchored directly to FK hand joint (`hand_world_pos()`).

## 4. Camera & Pacing
- **Average Shot Duration:** `~3.1 s` (never hold static framing `> 3.5 s`).
- **Camera Motion:** Smooth `ease()` push-in (`1.00x -> 1.06x–1.08x`), micro-shake `<= 1.5 px/frame`.

## 5. Linked Engine Modules
- `growkaz-cutout-tales/scripts/modules/core.py` (`brush_shade`, premultiplied `hindi_text`)
- `growkaz-cutout-tales/scripts/modules/world.py` (`subtitle_clean`, `diegetic_monitor`)
- `growkaz-cutout-tales/scripts/modules/look.py` (`soft_rim_layer`, `draw_hand_5finger`, `character`)
- `growkaz-cutout-tales/scripts/modules/camera.py` (`MAX_SHAKE_AMP=1.5`, `cam_transform`, `blur_layer`)
- `growkaz-cutout-tales/scripts/modules/logic.py` (`hand_world_pos`, `clamp_to_bounds`, `separate_characters`)
- `growkaz-cutout-tales/scripts/checkers.py` (`check_ui`, `check_framing`, `check_logic`, `check_lighting_pixels`)
