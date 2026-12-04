# Locked Versions Index (`03_versions/`)

| Version | Status | Video | Brightness | Shadow % | White >=250 px | Gate Errors | Notes |
|---|---|---|---|---|---|---|---|
| **V1** | Baseline Archive | `03_versions/V1/V1.mp4` (`3.3 MB`) | `32.83` | `88.61%` | N/A | N/A | Monolithic V1: speech bubbles, black subtitle boxes, floating HUD stamps, 100% cyan rim |
| **V2** | **CURRENT BEST** | `03_versions/V2/V2.mp4` (`3.6 MB`) | **`76.34`** | **`24.86%`** | **`0`** | **`0 / 384 frames`** | 4-module split, diegetic desk monitor, 2–3 word outlined subtitles @ 85% Y, soft 10px blurred rim (30%), tapered brush lines (1.5–3.5px), 5-finger walkie grip |

## Skill Snapshots (`/storage/emulated/0/SKILLSSS /versions/`)
- `v1` — Original monolithic GrowKaz Cutout Tales skill
- `v2_modular` — Split into 4 isolated modules (`world`, `look`, `camera`, `logic`) + `core.py`
- `v3_look_fix` — Lifted dark `MOODS` + softer vignette + variable outline pass
- `v3.1_framework` — Added 5-step `UPGRADE_FRAMEWORK.md`, `checkers.py`, `measure_compare.py`, `save_version.py`
- `v4_cinematic_v2` / `v4.1_v2_final` — Full V2 cinematic standard (`brush_shade`, `soft_rim_layer`, `subtitle_clean`, `diegetic_monitor`, `draw_hand_5finger`)

## 1-Command Rollback
To restore any locked version's code back into the active skill:
```bash
cp -r /sdcard/OddInks/03_versions/V1/code_backup/scripts/* /data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts/
```
(Replace `V1` with `V2` or any future `V3`, etc.)
