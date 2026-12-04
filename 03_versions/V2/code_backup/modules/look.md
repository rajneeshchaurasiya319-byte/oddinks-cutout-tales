# Module: `look` (`scripts/modules/look.py`)

Scope: Character design, variable outline thickness, eyebrows, lighting, shadows, and color palette.

## Responsibilities
- **Color Palette:** `MOODS` (`dusk`, `night`, `day`, `gold`, `horror`, `crimson`, `noir`, `mystic`, `haveli_dusk`), `SKINS`, `LINE`.
- **Lighting & Shadows:** `glow`, `god_rays`, `fog`, `vignette`, `dust`, `draw_ground_shadow`, `hatch_clip`, and `rim` / `rim_side` rim-light passes.
- **Character Design & Facial Rig:** `CAST`, `POSES`, `EXPR` (including eyebrows `brow`, `brow_asym`, eyelid `lid`, `pupil_s`), `arm`, `_saree_arm`, `_head_illustrated`, `head`, `character`.

## Isolation Boundary
- Changes to stroke width variation, brow geometry, lighting intensity, shadow coverage, or palette brightness stay strictly inside `look.py` (and `core.py` stroke primitives if needed).
- Does not move camera framing (`camera`), draw room props (`world`), or solve collision/grip (`logic`).
