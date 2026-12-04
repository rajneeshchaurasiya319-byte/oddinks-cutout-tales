"""LOGIC module: Spatial wall/character collision guards and hand-to-object grip anchors."""
import math
from .core import W, H, clamp, lerp
from .look import CAST, POSES

def clamp_to_bounds(x, y, margin_x=110.0, min_y=540.0, max_y=1060.0):
    """Keep character anchor within room/screen walls so rigs do not clip through walls."""
    return clamp(x, margin_x, W - margin_x), clamp(y, min_y, max_y)

def separate_characters(xs, min_dist=220.0, margin_x=110.0):
    """Enforce minimum horizontal separation between character centers so they never pass through each other."""
    if len(xs) < 2:
        return list(xs)
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = list(xs)
    for idx in range(1, len(order)):
        prev_i = order[idx - 1]
        cur_i = order[idx]
        if out[cur_i] - out[prev_i] < min_dist:
            mid = 0.5 * (out[prev_i] + out[cur_i])
            out[prev_i] = clamp(mid - min_dist * 0.5, margin_x, W - margin_x - min_dist)
            out[cur_i] = clamp(out[prev_i] + min_dist, margin_x, W - margin_x)
    return out

def check_overlap(box_a, box_b):
    """Return True if two (x0, y0, x1, y1) bounding boxes overlap."""
    ax0, ay0, ax1, ay1 = box_a
    bx0, by0, bx1, by1 = box_b
    return not (ax1 <= bx0 or bx1 <= ax0 or ay1 <= by0 or by1 <= ay0)

def hand_world_pos(cx, cy, scale=1.0, pose='idle', side='front', flip=False,
                   name=None, ua=88.0, fa=80.0, pose2=None, k=0.0):
    """Compute exact world-space (hx, hy) of a character's hand from rig FK angles so props attach cleanly."""
    d = CAST.get(name, {}) if name else {}
    p = dict(POSES[pose])
    if pose2:
        q = POSES[pose2]
        for key in ('ba1', 'ba2', 'fa1', 'fa2'):
            p[key] = lerp(p[key], q[key], k)
    chibi = bool(d.get('chibi'))
    s_chibi = 0.62 if chibi else 1.0
    wid = 1.25 if d.get('chubby') else 1.0
    legh = 150.0 if chibi else 230.0
    is_saree = bool(d.get('saree'))

    if is_saree:
        sx = (-48.0 if side == 'back' else 48.0) * wid
        sy = -148.0
        ua_eff, fa_eff, elb_off = 80.0, 78.0, 0.0
    else:
        sx = (-52.0 if side == 'back' else 52.0) * wid
        sy = -150.0
        ua_eff, fa_eff, elb_off = ua - 4.0, fa + 4.0, 0.0

    a1 = p['ba1'] if side == 'back' else p['fa1']
    a2 = p['ba2'] if side == 'back' else p['fa2']

    # Local arm forward kinematics (matches look.arm / look._saree_arm local coordinates)
    # In Cairo: translate(sx, sy); rotate(a1); translate(0, ua_eff); rotate(a2); point(0, fa_eff)
    # Note: Cairo's rotate(theta) maps local (0, L) -> (-L*sin(theta), L*cos(theta))
    ex = sx - ua_eff * math.sin(a1)
    ey = sy + ua_eff * math.cos(a1)
    tot = a1 + a2
    hx_local = ex - fa_eff * math.sin(tot)
    hy_local = ey + fa_eff * math.cos(tot) - legh + 2.0

    eff_scale = scale * s_chibi
    if flip:
        hx_local = -hx_local
    return cx + hx_local * eff_scale, cy + hy_local * eff_scale

def attach_prop_to_hand(c, cx, cy, scale, pose, draw_prop_fn, side='front',
                        flip=False, name=None, angle_offset=0.0):
    """Draw a held prop anchored directly at the character's hand joint (zero floating)."""
    hx, hy = hand_world_pos(cx, cy, scale=scale, pose=pose, side=side, flip=flip, name=name)
    p = POSES[pose]
    a1 = p['ba1'] if side == 'back' else p['fa1']
    a2 = p['ba2'] if side == 'back' else p['fa2']
    rot = (-1 if flip else 1) * (a1 + a2) + angle_offset
    c.save()
    c.translate(hx, hy)
    c.rotate(rot)
    c.scale(scale, scale)
    draw_prop_fn(c)
    c.restore()
    return hx, hy
