# Module: `logic` (`scripts/modules/logic.py`)

Scope: Spatial collision guards (characters do not pass through walls or each other) and physical prop-to-hand attachment (hands genuinely hold objects rather than floating).

## Responsibilities
- **Wall & Bounds Guard:** `clamp_to_bounds(x, y, margin_x=110.0, min_y=540.0, max_y=1060.0)` keeps characters inside room/frame walls.
- **Character Separation & Overlap:** `separate_characters(xs, min_dist=220.0)` and `check_overlap(box_a, box_b)` prevent characters from passing through one another.
- **Hand-to-Object Attachment:** `hand_world_pos(...)` computes exact forward-kinematics hand joint positions from `POSES` (`ba1`, `ba2`, `fa1`, `fa2`); `attach_prop_to_hand(...)` anchors held props directly to the hand joint.

## Isolation Boundary
- Pure spatial/kinematic constraints; does not draw backgrounds (`world`), alter shaders/outlines (`look`), or apply camera transforms (`camera`).
