# Module: `camera` (`scripts/modules/camera.py`)

Scope: Smooth push-in on key words, smooth pan between characters (reducing unnecessary jump cuts), DoF blur, and shake limits.

## Responsibilities
- **Shot Framing & Zoom:** `SHOT_PRESETS`, `cam_transform`.
- **Smooth Push-In & Panning:** `keyword_push_in(t, cues, ...)` for smooth emphasis on key words; `pan_between(t, t0, t1, focus_a, focus_b, ...)` for continuous character-to-character pans instead of harsh jump cuts.
- **Depth of Field & Framing:** `blur_layer`, `fg_silhouette`.
- **Shake Limit & Flash:** `MAX_SHAKE_AMP`, `shake_offset(..., max_amp=...)`, `flash`.

## Isolation Boundary
- Controls viewport transforms, DoF blur, and shake clamping only.
- Never alters character geometry, outline thickness, or scene lighting (`look`).
