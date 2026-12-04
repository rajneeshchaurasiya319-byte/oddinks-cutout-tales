# GrowKaz Cutout Tales — 5-Step Upgrade & Quality Framework (Permanent Standard)

Every version upgrade (`V1 -> V2 -> V3 -> V4 ...`) MUST follow this exact 5-step process:

## Step 1: 4 Isolated Modules (Never Edit Everything at Once)
Keep concerns strictly separated so fixing one module never breaks another:
1. **`world`** (`scripts/modules/world.py`, `modules/world.md`): Background details, street/room props, and in-world text (shop signs, station boards, labels).
2. **`look`** (`scripts/modules/look.py`, `modules/look.md`): Character design, variable outline thickness (thick bottom-right / outer contour, thin top-left / interior detail), wedge-shaped eyebrows, lighting, shadows, and color palette.
3. **`camera`** (`scripts/modules/camera.py`, `modules/camera.md`): Smooth push-in on key words (`keyword_push_in`), smooth character-to-character panning (`pan_between`, no unnecessary jump cuts), DoF blur, and shake limits (`MAX_SHAKE_AMP`).
4. **`logic`** (`scripts/modules/logic.py`, `modules/logic.md`): Characters never walk through walls or each other (`clamp_to_bounds`, `separate_characters`), and hands actually hold objects (`hand_world_pos`, `attach_prop_to_hand`).

## Step 2: "Measure -> Compare -> Fix" Numbers Loop
- Never ask AI subjectively "what looks wrong" or "make it better".
- Run `python3 scripts/measure_compare.py <ref_frames> <test_frames>` (20 reference frames vs 20 rendered frames) to produce a numbers-only comparison table for:
  - Average brightness (`0–255`)
  - Percentage of frame in shadow (`Y < 50`, target balanced vs reference) & deep crush (`Y < 20`)
  - Color saturation (`HSV S %`)
  - Contrast (`RMS std dev` and `P95 - P5`)
  - Character outline thickness variation (`mean`, `std`, `CV %`, `IQR`)
- Fix the **single biggest numerical gap** inside its single owning module, then re-measure.
- Reference target rules:
  - **Shadow Area:** Intentional directional shadows (~20–25% scene shadow structure in daylight / readable midtone walls in night scenes without crushing >50% of pixels below `Y < 20`).
  - **Glow / Haze:** Only real light sources (lamp, window, diya) glow; highlights stay soft (`p99` controlled, no milky white wash).
  - **Line Thickness:** Variable brush feel (bold outer/bottom-right contour, fine top-left/interior detail).
  - **Eyebrows & Props:** Wedge-shaped sculpted eyebrows and clean glasses/props.
  - **Camera Shake:** Smooth micro-movement (`1–2 px` idle/micro, capped at `MAX_SHAKE_AMP`) and `pan_between()` instead of abrupt jump cuts.
  - **Audio & Captions:** `-14 LUFS` broadcast audio (`audio_kit.py`), crisp `1–3 words` or concise fixed-height captions.

## Step 3: 2 Automated Pre-Render Code Checkers (Zero-Error Gate)
Run `scripts/checkers.py` (`run_preflight_checks(shots, strict=True)`) on every shot list **before** rendering:
- **Logic Checker (`check_logic`):** Catches character-to-character collisions, wall clipping, floor sinking, and floating held props (`FLOATING_PROP`).
- **Framing Checker (`check_framing`):** Catches cropped heads (`HEAD_CROPPED_TOP`), camera border/wall leaks (`CAMERA_OUT_OF_BOUNDS`), excessive shake (`SHAKE_OVER_LIMIT`), and faces occluded by captions/overlays (`FACE_OCCLUDED`).
- **Hard Rule:** Do NOT render final MP4 until both checkers return **0 errors**.

## Step 4: Version Control & "Root Cause" Rule
- **Never delete or overwrite old versions.** Save every iteration with `python3 scripts/save_version.py <tag> --note "..."` to `/storage/emulated/0/SKILLSSS /versions/`.
- **Root Cause First:** If a bug persists after a fix attempt, diagnose and report the exact root cause in code before editing again.

## Step 5: Master Skill Lock-In
- Human user makes the final call after watching the rendered test video.
- Once a version passes visual + numerical review, lock its proven constants and rules into `SKILL.md` and `scripts/modules/` so every future video starts at 70–80% quality instead of 0%.
