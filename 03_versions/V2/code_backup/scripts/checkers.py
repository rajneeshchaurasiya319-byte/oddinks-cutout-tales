"""Step 3 Pre-Render Automated Checkers: UI, Framing, Logic, and Lighting Quality Gate.
Rule: All 4 checks must pass with 0 errors across 100% of frames before rendering final V2.mp4.
"""
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from modules.core import W, H
from modules.look import CAST
from modules.camera import MAX_SHAKE_AMP
from modules.logic import hand_world_pos, check_overlap


class PreRenderGateError(RuntimeError):
    """Raised when any Pre-Render Quality Gate check reports >= 1 error."""


def _world_to_screen(wx, wy, cam):
    zoom = cam.get('zoom', 1.0)
    fx, fy = cam.get('focus', (W / 2.0, H * 0.55))
    sx, sy, _ = cam.get('shake', (0.0, 0.0, 0.0))
    return (wx - fx) * zoom + fx + sx, (wy - fy) * zoom + fy + sy


def _char_head_screen_box(ch, cam):
    name = ch.get('name', 'boy')
    d = CAST.get(name, {})
    scale = ch.get('scale', 1.0) * (0.62 if d.get('chibi') else 1.0)
    cx, cy = ch['x'], ch['y']
    head_cy_world = cy - (395.0 if d.get('chibi') else 468.0) * scale
    half_w = 55.0 * scale
    top_h = 72.0 * scale
    bot_h = 60.0 * scale
    zoom = cam.get('zoom', 1.0)
    sx, sy = _world_to_screen(cx, head_cy_world, cam)
    return (
        sx - half_w * zoom,
        sy - top_h * zoom,
        sx + half_w * zoom,
        sy + bot_h * zoom,
    )


def check_ui(shot):
    """UI Check: 0 speech bubbles, 0 black subtitle boxes, 0 floating non-diegetic text cards."""
    errors = []
    sid = shot.get('id', f"t={shot.get('t', 0.0):.2f}")
    for ov in shot.get('overlays', []):
        kind = ov.get('kind', '')
        if kind in ('bubble', 'speech_bubble'):
            errors.append(f"[UI][{sid}] SPEECH_BUBBLE_FORBIDDEN: found {kind}")
        elif kind in ('caption_box', 'black_subtitle_box'):
            errors.append(f"[UI][{sid}] BLACK_SUBTITLE_BOX_FORBIDDEN: found {kind}")
        elif kind in ('stamp', 'tag', 'card', 'parchi', 'rule_banner', 'floating_hud'):
            errors.append(f"[UI][{sid}] FLOATING_CARD_FORBIDDEN: non-diegetic {kind}")
        elif kind == 'subtitle_clean':
            txt = ov.get('text', '').strip()
            if len(txt.split()) > 3:
                errors.append(f"[UI][{sid}] SUBTITLE_TOO_LONG: '{txt}' > 3 words")
            y_frac = ov.get('y_frac', 0.85)
            if abs(y_frac - 0.85) > 0.03:
                errors.append(f"[UI][{sid}] SUBTITLE_Y_OFF: y_frac={y_frac:.2f} != 0.85")
    return errors


def check_logic(shot):
    """Logic Check: character collisions, wall clipping, floor sinking, and floating hand props."""
    errors = []
    t = shot.get('t', 0.0)
    sid = shot.get('id', f"t={t:.2f}")
    min_x, max_x = shot.get('room_bounds', (60.0, W - 60.0))
    floor_y = shot.get('floor_y', 1035.0)
    chars = shot.get('characters', [])

    for idx, ch in enumerate(chars):
        name = ch.get('name', f'char_{idx}')
        cx, cy = ch['x'], ch['y']
        scale = ch.get('scale', 1.0)
        pose = ch.get('pose', 'idle')
        flip = ch.get('flip', False)
        body_half_w = 56.0 * scale

        if not ch.get('allow_edge_crop', False):
            if cx - body_half_w < min_x or cx + body_half_w > max_x:
                errors.append(
                    f"[LOGIC][{sid}] WALL_CLIP: {name} x={cx:.1f} (+/-{body_half_w:.1f}) outside ({min_x}, {max_x})"
                )

        if not ch.get('allow_below_floor', False) and cy > floor_y + 180.0:
            errors.append(
                f"[LOGIC][{sid}] FLOOR_SINK: {name} feet y={cy:.1f} sink below floor_y={floor_y:.1f}"
            )

        prop = ch.get('holding_prop')
        if prop is not None:
            px, py = prop[0], prop[1]
            if py > floor_y + 40.0 and not ch.get('allow_below_floor', False):
                errors.append(
                    f"[LOGIC][{sid}] PROP_IN_FLOOR: {name} held prop y={py:.1f} below floor_y={floor_y:.1f}"
                )
            side = ch.get('prop_side', 'front')
            hx, hy = hand_world_pos(
                cx, cy, scale=scale, pose=pose, side=side, flip=flip, name=name,
                pose2=ch.get('pose2'), k=ch.get('k', 0.0)
            )
            dist = math.hypot(px - hx, py - hy)
            max_gap = 48.0 * scale
            if dist > max_gap:
                errors.append(
                    f"[LOGIC][{sid}] FLOATING_PROP: {name} prop ({px:.1f},{py:.1f}) is {dist:.1f}px from hand ({hx:.1f},{hy:.1f})"
                )

    for i in range(len(chars)):
        for j in range(i + 1, len(chars)):
            a, b = chars[i], chars[j]
            if a.get('allow_overlap') or b.get('allow_overlap'):
                continue
            min_sep = 112.0 * 0.5 * (a.get('scale', 1.0) + b.get('scale', 1.0))
            dx = abs(a['x'] - b['x'])
            dy = abs(a['y'] - b['y'])
            if dx < min_sep and dy < 140.0:
                errors.append(
                    f"[LOGIC][{sid}] CHAR_COLLISION: {a.get('name', i)} & {b.get('name', j)} dx={dx:.1f}px < {min_sep:.1f}px"
                )

    return errors


def check_framing(shot):
    """Framing Check: head cut-offs, camera bounds/shake leaks, and face-vs-caption occlusion."""
    errors = []
    t = shot.get('t', 0.0)
    sid = shot.get('id', f"t={t:.2f}")
    cam = shot.get('camera', {})
    zoom = cam.get('zoom', 1.0)
    fx, fy = cam.get('focus', (W / 2.0, H * 0.55))
    sx, sy, _ = cam.get('shake', (0.0, 0.0, 0.0))
    chars = shot.get('characters', [])
    overlays = shot.get('overlays', [])

    if zoom < 1.0:
        errors.append(f"[FRAMING][{sid}] CAMERA_ZOOM_UNDER_1: zoom={zoom:.2f}")
    if abs(sx) > MAX_SHAKE_AMP or abs(sy) > MAX_SHAKE_AMP:
        errors.append(
            f"[FRAMING][{sid}] SHAKE_OVER_LIMIT: shake=({sx:.2f},{sy:.2f}) > {MAX_SHAKE_AMP}"
        )

    left_w = (0.0 - fx - sx) / max(0.01, zoom) + fx
    right_w = (W - fx - sx) / max(0.01, zoom) + fx
    top_w = (0.0 - fy - sy) / max(0.01, zoom) + fy
    bot_w = (H - fy - sy) / max(0.01, zoom) + fy
    if left_w < -220.0 or right_w > W + 220.0 or top_w < -140.0 or bot_w > H + 140.0:
        errors.append(
            f"[FRAMING][{sid}] CAMERA_OUT_OF_BOUNDS: ({left_w:.0f},{top_w:.0f})..({right_w:.0f},{bot_w:.0f})"
        )

    for idx, ch in enumerate(chars):
        name = ch.get('name', f'char_{idx}')
        hx0, hy0, hx1, hy1 = _char_head_screen_box(ch, cam)

        if not ch.get('allow_head_crop', False):
            if hy0 < 0.0:
                errors.append(f"[FRAMING][{sid}] HEAD_CROPPED_TOP: {name} top={hy0:.1f} < 0")
            if hy1 > H:
                errors.append(f"[FRAMING][{sid}] HEAD_OUT_BOTTOM: {name} bottom={hy1:.1f} > {H}")
            if hx1 < 0.0 or hx0 > W:
                errors.append(f"[FRAMING][{sid}] HEAD_OFFSCREEN_X: {name} ({hx0:.1f},{hx1:.1f})")

        for ov in overlays:
            box = ov.get('box')
            if box and check_overlap((hx0, hy0, hx1, hy1), box):
                errors.append(
                    f"[FRAMING][{sid}] FACE_OCCLUDED: {name} head overlapped by {ov.get('kind', 'overlay')} {box}"
                )

    return errors


def check_sequence_continuity(frame_specs, fps=24.0):
    """Check across full sequence: no static shot > 3.5s, no folded arms > 4.0s, no un-eased pose snaps."""
    errors = []
    if not frame_specs:
        return errors

    static_run = 0
    crossed_run = 0
    prev_poses = {}
    prev_shot_id = None

    for idx, spec in enumerate(frame_specs):
        sid = spec.get('shot_id')
        cam = spec.get('camera', {})
        if idx > 0 and sid == prev_shot_id:
            pcam = frame_specs[idx - 1].get('camera', {})
            dz = abs(cam.get('zoom', 1.0) - pcam.get('zoom', 1.0))
            dfx = abs(cam.get('focus', (0, 0))[0] - pcam.get('focus', (0, 0))[0])
            dfy = abs(cam.get('focus', (0, 0))[1] - pcam.get('focus', (0, 0))[1])
            if dz < 1e-4 and dfx < 0.1 and dfy < 0.1:
                static_run += 1
            else:
                static_run = 0
        else:
            static_run = 0

        if static_run / fps > 3.5:
            errors.append(f"[CAMERA][frame={idx}] STATIC_SHOT_OVER_3_5S: {static_run/fps:.2f}s")

        chars = spec.get('characters', [])
        any_crossed = any(c.get('pose') == 'cross' and not c.get('pose2') for c in chars)
        crossed_run = (crossed_run + 1) if any_crossed else 0
        if crossed_run / fps > 4.0:
            errors.append(f"[ACTING][frame={idx}] ARMS_FOLDED_OVER_4S: {crossed_run/fps:.2f}s")

        # Sudden pose snap within same shot without interpolation (k)
        if idx > 0 and sid == prev_shot_id:
            for ch in chars:
                nm = ch.get('name')
                cur_pose = (ch.get('pose'), ch.get('pose2'))
                if nm in prev_poses and prev_poses[nm][0] != cur_pose[0] and ch.get('pose2') is None and prev_poses[nm][1] is None:
                    errors.append(f"[LOGIC][frame={idx}] SUDDEN_POSE_SNAP: {nm} {prev_poses[nm][0]} -> {cur_pose[0]}")
                prev_poses[nm] = cur_pose
        else:
            prev_poses = {ch.get('name'): (ch.get('pose'), ch.get('pose2')) for ch in chars}

        prev_shot_id = sid

    return errors


def check_lighting_pixels(bgra_frames, shadow_min=20.0, shadow_max=25.0):
    """Lighting Check across 100% of frames: shadow area in [20%, 25%] and 0 blown-out #FFFFFF patches."""
    errors = []
    shadow_pcts = []
    white_px_max = 0
    luma_means = []

    for idx, buf in enumerate(bgra_frames):
        # buf is numpy uint8 array (H, W, 4) BGRA or (H, W, 3) RGB
        if buf.shape[2] == 4:
            b, g, r = buf[:, :, 0].astype(np.float32), buf[:, :, 1].astype(np.float32), buf[:, :, 2].astype(np.float32)
        else:
            r, g, b = buf[:, :, 0].astype(np.float32), buf[:, :, 1].astype(np.float32), buf[:, :, 2].astype(np.float32)
        y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        sh_pct = float((y < 50.0).mean() * 100.0)
        shadow_pcts.append(sh_pct)
        luma_means.append(float(y.mean()))
        white_cnt = int(((r >= 250.0) & (g >= 250.0) & (b >= 250.0)).sum())
        if white_cnt > white_px_max:
            white_px_max = white_cnt
        if white_cnt > 0:
            errors.append(f"[LIGHTING][frame={idx}] PURE_WHITE_PATCH: {white_cnt} pixels >= 250")

    mean_shadow = float(np.mean(shadow_pcts)) if shadow_pcts else 0.0
    if not (shadow_min <= mean_shadow <= shadow_max):
        errors.append(
            f"[LIGHTING] SHADOW_OUT_OF_RANGE: mean_shadow={mean_shadow:.2f}% outside [{shadow_min:.1f}%, {shadow_max:.1f}%]"
        )

    return errors, {
        'frames_checked': len(bgra_frames),
        'mean_shadow_pct': mean_shadow,
        'min_shadow_pct': float(np.min(shadow_pcts)) if shadow_pcts else 0.0,
        'max_shadow_pct': float(np.max(shadow_pcts)) if shadow_pcts else 0.0,
        'mean_brightness': float(np.mean(luma_means)) if luma_means else 0.0,
        'max_white_pixels_per_frame': white_px_max,
    }


def run_preflight_checks(shots, strict=True, fps=24.0, bgra_frames=None):
    """Run UI, Logic, Framing, Continuity, and (optional) Pixel Lighting checks across 100% of frames."""
    ui_errors, logic_errors, framing_errors = [], [], []
    for shot in shots:
        ui_errors.extend(check_ui(shot))
        logic_errors.extend(check_logic(shot))
        framing_errors.extend(check_framing(shot))

    seq_errors = check_sequence_continuity(shots, fps=fps)
    light_errors, light_stats = ([], {})
    if bgra_frames is not None:
        light_errors, light_stats = check_lighting_pixels(bgra_frames)

    all_errors = ui_errors + logic_errors + framing_errors + seq_errors + light_errors
    report = {
        'frames_checked': len(shots),
        'ui_errors': ui_errors,
        'logic_errors': logic_errors,
        'framing_errors': framing_errors,
        'continuity_errors': seq_errors,
        'lighting_errors': light_errors,
        'lighting_stats': light_stats,
        'total_errors': len(all_errors),
        'passed': len(all_errors) == 0,
    }
    if strict and not report['passed']:
        raise PreRenderGateError(
            f"Pre-render gate FAILED ({report['total_errors']} errors):\n" + "\n".join(all_errors[:25])
        )
    return report


def _self_test():
    clean_shot = {
        'id': 'clean_01', 'shot_id': 's1', 't': 1.5, 'floor_y': 1035.0,
        'room_bounds': (60.0, W - 60.0),
        'camera': {'zoom': 1.05, 'focus': (960.0, H * 0.44), 'shake': (0.8, -0.5, 0.0)},
        'characters': [
            {
                'name': 'investigator', 'x': 720.0, 'y': 1020.0, 'scale': 1.0, 'pose': 'hold',
                'holding_prop': hand_world_pos(720.0, 1020.0, scale=1.0, pose='hold', name='investigator'),
            },
            {'name': 'meera', 'x': 1180.0, 'y': 1020.0, 'scale': 1.0, 'pose': 'idle'},
        ],
        'overlays': [{'kind': 'subtitle_clean', 'text': 'सब ठीक है', 'y_frac': 0.85, 'box': (720, 880, 1200, 950)}],
    }
    res_clean = run_preflight_checks([clean_shot], strict=False)
    assert res_clean['passed'], f"Expected clean shot to pass, got: {res_clean}"
    print("Checkers self-test PASSED (0 errors)")


if __name__ == "__main__":
    _self_test()
