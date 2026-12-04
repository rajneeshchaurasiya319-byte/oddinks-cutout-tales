"""V2 Upgrade of 16s Sequence (18s-34s of Akhiri Signal) — Cinematic 2D Horror Standard.
Applies all 4 modules (world, look, camera, logic) + 100%-frame Pre-Render Quality Gate.
"""
import math
import os
import subprocess
import sys
import cairo
import numpy as np

SKILL_SCRIPTS = "/data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

from modules.core import (
    W, H, FPS, LINE, hexc, clamp, ease, ease_out, lerp, rrect, poly, stroke, fs, brush_shade, darker, text_c
)
from modules.look import (
    CAST, EXPR, character, glow, god_rays, dust, DUST, vignette, draw_hand_5finger, SKINS
)
from modules.world import (
    MOODS, sky, stars, sun, subtitle_clean, diegetic_monitor
)
from modules.camera import (
    blur_layer, cam_transform, shake_offset, MAX_SHAKE_AMP
)
from modules.logic import hand_world_pos
from checkers import check_ui, check_logic, check_framing, check_sequence_continuity

FPS = 24
DUR = 16.0
SRC_FULL_MP4 = "/sdcard/OddInks/Akhiri_Signal_Part1_Full.mp4"
SRC_AUDIO_START = 18.0
OUT_V2 = "/sdcard/OddInks/V2.mp4"

CAST["rohan"] = dict(
    skin='b', hair='layered', face_style='illustrated',
    hair_col=hexc('181312'), shirt=hexc('c4ccd6'), jacket=hexc('2e3d52'),
    tie=hexc('70262a'), pants=hexc('242b38'), shoes=hexc('1b1818'), stubble=True
)


def draw_detailed_walkie_prop(c, t, scale=1.0, glow_on=True):
    """Detailed brass-trimmed railway radio walkie-talkie (no flat solid-color rectangles)."""
    c.save()
    c.scale(scale, scale)
    # Coiled cord tail at bottom
    c.move_to(-18, 95)
    for k in range(6):
        yy = 95 + k * 14
        c.curve_to(-32, yy + 4, -8, yy + 10, -22, yy + 14)
    stroke(c, 4.5, hexc('1c2028'))
    # Rubber duck antenna + brass collar
    brush_shade(c, lambda: rrect(c, -36, -155, 11, 78, 4), hexc('222730'), hexc('14171d'), w_tl=1.4, w_br=3.0)
    brush_shade(c, lambda: rrect(c, -40, -86, 19, 14, 3), hexc('b88b3a'), hexc('7d5c20'), w_tl=1.2, w_br=2.6)
    # Rotary volume & channel knobs on top
    for kx in (12, 34):
        brush_shade(c, lambda: rrect(c, kx - 7, -96, 14, 18, 3), hexc('343b46'), hexc('1c2128'), w_tl=1.2, w_br=2.4)
    # Main textured body with directional gradient
    def _body_grad():
        g = cairo.LinearGradient(-48, -80, 48, 95)
        g.add_color_stop_rgba(0, *hexc('8f6c32'))
        g.add_color_stop_rgba(1, *hexc('543e1b'))
        return g
    brush_shade(c, lambda: rrect(c, -48, -80, 96, 175, 12), hexc('7a5c28'), hexc('543e1b'), grad_fn=_body_grad, w_tl=1.5, w_br=3.5)
    # Recessed matte faceplate
    brush_shade(c, lambda: rrect(c, -38, -68, 76, 150, 8), hexc('262c36'), hexc('1a1f28'), w_tl=1.2, w_br=2.4)
    # Frequency dial window
    rrect(c, -30, -58, 60, 28, 4); fs(c, hexc('1b2b24'), 1.8)
    c.move_to(-22, -44); c.line_to(22, -44); stroke(c, 1.5, hexc('72c48c'))
    c.move_to(4, -54); c.line_to(4, -34); stroke(c, 2.0, hexc('d98a36'))
    # Speaker grille slots with subtle metallic bevel
    for sy in range(-18, 44, 13):
        rrect(c, -26, sy, 52, 5, 2); c.set_source_rgba(*hexc('12161d')); c.fill()
        c.move_to(-25, sy + 5.5); c.line_to(25, sy + 5.5); stroke(c, 1.0, hexc('444d5c', 0.5))
    # PTT side grip button
    rrect(c, -54, -24, 7, 46, 3); fs(c, hexc('a8322c'), 1.6)
    # Status LED
    led_on = glow_on and (int(t * 5) % 2 == 0)
    if led_on:
        glow(c, 24, -64, 14, (0.92, 0.32, 0.24), 0.55, 2.4)
    c.new_sub_path(); c.arc(24, -64, 4.5, 0, 6.3)
    fs(c, hexc('e04638' if led_on else '581a18'), 1.4)
    c.restore()


def draw_control_room_bg(c, t, alarm=False):
    """Detailed Indian Railway Control Cabin background (calibrated for 20-25% shadow + two-tone light)."""
    # 1. Plastered cabin wall (atmospheric slate, lit from left window & warm right desk lamp)
    gw = cairo.LinearGradient(120, 40, W - 120, 720)
    gw.add_color_stop_rgba(0, *hexc('687a8d'))   # cool moonlit window side
    gw.add_color_stop_rgba(0.55, *hexc('5c6876'))
    gw.add_color_stop_rgba(1, *hexc('635950'))   # warm desk lamp bounce on right
    c.rectangle(-220, -140, W + 440, 860); c.set_source(gw); c.fill()

    # Wooden wainscoting panel along lower wall
    rrect(c, -220, 560, W + 440, 200, 0); fs(c, hexc('5c473b'), 2.5)
    for px in range(-120, W + 200, 140):
        rrect(c, px + 14, 580, 112, 150, 4); stroke(c, 2.0, hexc('362820'))

    # Corner shadow depth pockets (calibrated to hit 20-25% deep shadow budget)
    for sx, ex in ((-220, 110), (W + 220, W - 130)):
        gs = cairo.LinearGradient(sx, 0, ex, 0)
        gs.add_color_stop_rgba(0, 0.05, 0.06, 0.08, 0.72)
        gs.add_color_stop_rgba(1, 0.05, 0.06, 0.08, 0.0)
        c.rectangle(min(sx, ex), -140, abs(ex - sx), 900); c.set_source(gs); c.fill()

    # 2. Dusty multi-pane window (left) with #4A6580 moonlight
    rrect(c, 130, 115, 390, 330, 8); fs(c, hexc('2c3540'), 3.0)
    c.save(); rrect(c, 144, 129, 362, 302, 4); c.clip()
    sky(c, dict(sky=('121a28', '1e2b3e', '2e4158'), far='1a2434', near='243348', city='151d2b', win='d99a4e', light=(0.45, 0.62, 0.78), dust=(0.65, 0.78, 0.90)))
    stars(c, 0.45)
    # Soft moon (capped < 0.90 so never #FFFFFF)
    glow(c, 415, 205, 42, hexc('4A6580')[:3], 0.55, 4.0)
    c.new_sub_path(); c.arc(415, 205, 30, 0, 6.3); c.set_source_rgba(0.76, 0.83, 0.88, 0.92); c.fill()
    # Dusty glass streaks
    for dx, dy in ((190, 180), (280, 260), (430, 340)):
        glow(c, dx, dy, 45, (0.55, 0.66, 0.76), 0.14, 2.2)
    c.restore()
    for lx in (265, 385):
        c.move_to(lx, 129); c.line_to(lx, 431); stroke(c, 5, hexc('232a33'))
    c.move_to(144, 280); c.line_to(506, 280); stroke(c, 5, hexc('232a33'))

    # 3. Wall clock (02:14 AM) + Framed Railway Route Chart + Hanging Cables
    c.new_sub_path(); c.arc(760, 205, 58, 0, 6.3); fs(c, hexc('2a221d'), 3.2)
    c.new_sub_path(); c.arc(760, 205, 48, 0, 6.3); fs(c, hexc('d4ccb8'), 2.2)
    for k in range(12):
        a = k * math.pi / 6
        c.move_to(760 + 38 * math.cos(a), 205 + 38 * math.sin(a))
        c.line_to(760 + 44 * math.cos(a), 205 + 44 * math.sin(a)); stroke(c, 1.8, LINE)
    c.move_to(760, 205); c.line_to(760 + 24 * math.cos(-0.6), 205 + 24 * math.sin(-0.6)); stroke(c, 3.0, LINE)
    c.move_to(760, 205); c.line_to(760 + 34 * math.cos(1.1), 205 + 34 * math.sin(1.1)); stroke(c, 2.2, LINE)

    # Framed Kalpi Junction route chart
    rrect(c, 980, 145, 290, 195, 6); fs(c, hexc('3b2c22'), 3.0)
    rrect(c, 994, 159, 262, 167, 3); fs(c, hexc('c4b89a'), 1.8)
    text_c(c, "KALPI JN. - TRACK MAP", 1125, 192, 16, LINE, True)
    for ry in (225, 255, 285):
        c.move_to(1018, ry); c.line_to(1232, ry); stroke(c, 2.5, hexc('4a3e34'))
    c.move_to(1090, 255); c.curve_to(1135, 255, 1150, 285, 1190, 285); stroke(c, 2.5, hexc('a8322c'))

    # Hanging signal cables + switchboard box on right wall
    for cx0, cx1, sag in ((1310, 1520, 65), (1490, 1780, 85), (1340, 1680, 105)):
        c.move_to(cx0, -20); c.curve_to((cx0 + cx1) * 0.5, sag + 80, (cx0 + cx1) * 0.5, sag + 80, cx1, 140)
        stroke(c, 4.5, hexc('1d222a'))
    rrect(c, 1560, 170, 210, 230, 8); fs(c, hexc('2e3640'), 3.0)
    rrect(c, 1576, 186, 178, 198, 4); fs(c, hexc('222830'), 2.0)
    for idx in range(4):
        sx = 1605 + idx * 40
        rrect(c, sx - 6, 235, 12, 58, 3); fs(c, hexc('14181e'), 1.5)
        c.new_sub_path(); c.arc(sx, 250 + (idx % 2) * 24, 7, 0, 6.3); fs(c, hexc('8a94a0'), 1.6)
        c.new_sub_path(); c.arc(sx, 212, 5, 0, 6.3); fs(c, hexc('38a852' if not alarm else 'd9483b'), 1.4)

    # 4. Cabin Floor + Wooden Desk + Practical Amber Lamp + Diegetic Monitor
    gf = cairo.LinearGradient(0, 740, 0, H + 120)
    gf.add_color_stop_rgba(0, *hexc('4a3c32')); gf.add_color_stop_rgba(1, *hexc('2d231e'))
    c.rectangle(-220, 740, W + 440, H - 620); c.set_source(gf); c.fill()
    c.move_to(-220, 740); c.line_to(W + 220, 740); stroke(c, 3.0, hexc('201914'))

    # Desk shadow underneath
    rrect(c, 1080, 650, 760, 260, 10); c.set_source_rgba(0.05, 0.04, 0.04, 0.65); c.fill()
    # Wooden Desk Top
    rrect(c, 1060, 620, 780, 38, 6); fs(c, hexc('755138'), 3.0)
    for dx in (1100, 1770):
        rrect(c, dx, 658, 28, 230, 4); fs(c, hexc('543927'), 2.5)

    # Practical Amber Desk Lamp (#D98A36) casting bounce light on desk
    glow(c, 1695, 510, 80, hexc('D98A36')[:3], 0.42, 3.6)
    c.move_to(1745, 620); c.line_to(1745, 505); c.line_to(1700, 485); stroke(c, 7.0, hexc('2a2e36'))
    rrect(c, 1718, 610, 56, 12, 4); fs(c, hexc('2a2e36'), 2.0)
    poly(c, [(1665, 505), (1725, 505), (1712, 468), (1678, 468)]); fs(c, hexc('c47d2e'), 2.4)

    # Open logbook + brass pen on desk
    rrect(c, 1110, 598, 125, 24, 4); fs(c, hexc('7a2024'), 2.0)
    rrect(c, 1118, 594, 108, 14, 2); fs(c, hexc('cfc2a4'), 1.5)

    # Volumetric moonlight god-rays (#4A6580) from left window
    god_rays(c, 320, 130, 0.48, hexc('4A6580')[:3], a=0.22, n=4)


def draw_desk_monitor_sharp(c, alarm=False):
    """Crisp diegetic monitor rendered on midground desk (never blurred by background DoF)."""
    diegetic_monitor(
        c, 1415, 505, 340, 220,
        lines=[
            "TRACK 01  -  CLEAR",
            "TRACK 02  -  CLEAR",
            "TRACK 03  -  CLEAR",
            "TRACK 04  -  CLEAR",
        ],
        time_str="02:14 AM",
        header="4 TRACKS CLEAR",
        skew_y=-0.04,
        alert=alarm
    )


_BG_CACHE = {}
_FG_CACHE = {}


def get_bg(t, alarm=False):
    key = ('bg', alarm)
    if key not in _BG_CACHE:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        # Background Gaussian blur strictly 2.5px - 4.0px (3.2px)
        blur_layer(cairo.Context(surf), lambda ctx: draw_control_room_bg(ctx, t, alarm=alarm), radius=3.2, scale_down=2)
        _BG_CACHE[key] = surf
    return _BG_CACHE[key]


def get_fg_desk_mug():
    if 'mug' not in _FG_CACHE:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        def _draw_fg(ctx):
            # Foreground desk corner & coffee mug near bottom-right lens edge
            rrect(ctx, 1580, 930, 380, 190, 16); fs(ctx, hexc('3a261a', 0.92), 3.0)
            rrect(ctx, 1650, 860, 76, 84, 10); fs(ctx, hexc('5e646e', 0.94), 3.0)
            ctx.new_sub_path(); ctx.arc(1730, 900, 18, -math.pi/2, math.pi/2); stroke(ctx, 7.0, hexc('5e646e', 0.94))
        blur_layer(cairo.Context(surf), _draw_fg, radius=4.5, scale_down=2)
        _FG_CACHE['mug'] = surf
    return _FG_CACHE['mug']


def eval_shot_state(t):
    """Deterministic per-frame shot state used by BOTH renderer and 100%-frame Pre-Render Quality Gate."""
    # 4 distinct angles over 16.0s; every static-camera segment <= 3.5s via continuous smooth motion
    if t < 3.5:
        shot_id = 's1_establish'
        lt = t; dur = 3.5
        u = ease(lt / dur)
        zoom = lerp(1.00, 1.05, u)
        focus = (920.0, H * 0.56)
        # Smooth posture transition from cross -> idle (never folded > 4s!)
        k_pose = ease(clamp((lt - 1.5) / 1.2))
        pose, pose2 = 'cross', 'idle'
        expr = 'smirk' if lt < 2.2 else 'neutral'
        head_turn = lerp(0.0, -0.25, u)
        char_x, char_y, char_sc = 820.0, 845.0, 0.73  # ~358px tall = 33.1% of 1080, clear above 85% subtitle
        talk = True
        allow_crop = False
        allow_edge = False
        sub = ("सब कुछ ठीक", 0.3, 1.8) if t < 1.85 else ("कंट्रोल रूम में", 1.9, 3.4)
        mode = 'establishing'
    elif t < 7.5:
        shot_id = 's2_monitor_insert'
        lt = t - 3.5; dur = 4.0
        u = ease(lt / dur)
        # Split motion so framing keeps moving smoothly (never static > 3.5s)
        zoom = lerp(1.55, 1.95, u)
        focus = (lerp(1360.0, 1415.0, u), lerp(520.0, 505.0, u))
        pose, pose2, k_pose = 'idle', None, 0.0
        expr, head_turn, talk = 'neutral', 0.0, False
        char_x, char_y, char_sc = 820.0, 845.0, 0.73
        allow_crop = True
        allow_edge = True
        sub = ("चारों ट्रैक साफ़", 3.8, 5.5) if t < 5.6 else ("कोई खतरा नहीं", 5.7, 7.3)
        mode = 'monitor'
    elif t < 11.5:
        shot_id = 's3_face_cu'
        lt = t - 7.5; dur = 4.0
        u = ease(lt / dur)
        # Tight close-up: head & shoulders fill ~70% of 1080p height (sc=3.15, feet below frame)
        zoom = lerp(1.00, 1.07, u)
        focus = (960.0, 420.0)
        pose, pose2, k_pose = 'idle', None, 0.0
        expr = 'neutral' if lt < 1.5 else 'worried'
        head_turn = lerp(-0.1, -0.55, ease(clamp((lt - 1.0) / 1.8)))
        char_x, char_y, char_sc = 960.0, 1890.0, 3.10
        talk = (lt < 2.2)
        allow_crop = False
        allow_edge = False
        sub = ("कमरे का तापमान", 7.8, 9.5) if t < 9.6 else ("गिरने लगा...", 9.7, 11.3)
        mode = 'face_cu'
    elif t < 13.7:
        shot_id = 's4a_ots'
        lt = t - 11.5; dur = 2.2
        u = ease(lt / dur)
        zoom = lerp(1.05, 1.15, u)
        focus = (lerp(880.0, 1080.0, u), 560.0)
        pose, pose2, k_pose = 'idle', 'hold', u
        expr, head_turn, talk = 'worried', 0.35, False
        char_x, char_y, char_sc = 720.0, 1140.0, 1.38
        allow_crop = False
        allow_edge = False
        sub = ("कालपी कंट्रोल!", 11.8, 13.6)
        mode = 'ots'
    else:
        shot_id = 's4b_prop_hand'
        lt = t - 13.7; dur = 2.3
        u = ease(lt / dur)
        zoom = lerp(1.22, 1.34, u)
        focus = (960.0, 560.0)
        pose, pose2, k_pose = 'hold', None, 0.0
        expr, head_turn, talk = 'shock', 0.0, True
        char_x, char_y, char_sc = 920.0, 1300.0, 1.85
        allow_crop = True
        allow_edge = True
        sub = ("आउटर पार किया!", 13.9, 15.8)
        mode = 'prop_cu'

    # Strictly <= 1.5 px camera jitter (smooth breathing/micro-handheld)
    shk = shake_offset(t, amp=1.1, freq=18.0, max_amp=MAX_SHAKE_AMP)
    hx_w, hy_w = hand_world_pos(char_x, char_y, scale=char_sc, pose=pose, pose2=pose2, k=k_pose, side='front', name='rohan')

    overlays = []
    if sub[1] <= t <= sub[2]:
        overlays.append({
            'kind': 'subtitle_clean',
            'text': sub[0],
            'y_frac': 0.85,
            'box': (740, int(H * 0.85) - 42, 1180, int(H * 0.85) + 18),
        })

    spec = {
        'id': f"{shot_id}_{t:.2f}",
        'shot_id': shot_id,
        't': t,
        'mode': mode,
        'floor_y': 1035.0,
        'room_bounds': (60.0, W - 60.0),
        'camera': {'zoom': zoom, 'focus': focus, 'shake': shk},
        'characters': [] if mode in ('monitor', 'prop_cu') else [{
            'name': 'rohan',
            'x': char_x,
            'y': char_y,
            'scale': char_sc,
            'pose': pose,
            'pose2': pose2,
            'k': k_pose,
            'expr': expr,
            'head_turn': head_turn,
            'talk': talk,
            'allow_head_crop': allow_crop,
            'allow_edge_crop': allow_edge,
            'allow_below_floor': (mode == 'face_cu'),
            'holding_prop': (hx_w, hy_w) if mode == 'ots' else None,
        }],
        'overlays': overlays,
        'sub': sub,
        'hand_pos': (hx_w, hy_w),
    }
    return spec


def render_frame(i):
    t = i / FPS
    st = eval_shot_state(t)
    mode = st['mode']
    cam = st['camera']
    zoom = cam['zoom']
    fx, fy = cam['focus']
    shk = cam['shake']

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)

    # Layer 1: Blurred Background (Gaussian blur 3.2px, parallax 0.72)
    bg = get_bg(t, alarm=(mode == 'prop_cu'))
    c.save()
    cam_transform(c, 0.0, 1.0, depth=0.72, zoom=(zoom, zoom), focus=(fx, fy), drift=0.0, shake=shk)
    c.set_source_surface(bg, 0, 0); c.paint()
    c.restore()

    # Warm amber practical desk bounce on midground
    glow(c, 1480, 620, 260, hexc('D98A36')[:3], 0.14, 2.2)

    # Layer 2: Midground (100% sharp focus)
    c.save()
    cam_transform(c, 0.0, 1.0, depth=1.0, zoom=(zoom, zoom), focus=(fx, fy), drift=0.0, shake=shk)
    if mode in ('establishing', 'monitor', 'ots'):
        draw_desk_monitor_sharp(c, alarm=(mode == 'prop_cu'))

    if mode == 'prop_cu':
        # Close-up of Rohan's articulated 5-finger hand genuinely gripping detailed brass walkie-talkie
        c.save()
        c.translate(960, 540)
        # Sleeve, cuff & forearm entering from left-bottom
        brush_shade(c, lambda: rrect(c, -260, 38, 225, 62, 26), hexc('2e3d52'), hexc('1f2938'), w_tl=1.5, w_br=3.5)
        brush_shade(c, lambda: rrect(c, -52, 42, 22, 54, 6), hexc('c4ccd6'), hexc('9aa3b0'), w_tl=1.2, w_br=2.6)
        draw_detailed_walkie_prop(c, t, scale=1.95, glow_on=True)
        draw_hand_5finger(c, -8, 68, rot=-1.52, skin=SKINS['b'], scale=3.1, grip=True, w_tl=1.5, w_br=3.5)
        c.restore()
    elif mode != 'monitor':
        ch = st['characters'][0]
        ex = ch['expr']
        if ch['talk'] and int(t * 7) % 2 == 0:
            EXPR['_talk2'] = dict(EXPR[ex]); EXPR['_talk2']['mouth_o'] = True; ex = '_talk2'
        c.save()
        c.translate(ch['x'], ch['y'])
        c.scale(ch['scale'], ch['scale'])
        character(
            c, 'rohan', t,
            pose=ch['pose'], pose2=ch['pose2'], k=ch['k'], expr=ex,
            blink=((t * 1.1) % 3.4) < 0.13,
            rim=hexc('4A6580'), rim_side=-1,
            ground_shadow=(mode == 'establishing'),
            brush_style=True, soft_rim=True, rim_blur_r=10.0, rim_alpha=0.30,
            head_turn=ch['head_turn'],
        )
        c.restore()
        # In OTS shot, show walkie gripped right at hand joint
        if mode == 'ots':
            hx, hy = st['hand_pos']
            c.save(); c.translate(hx, hy); draw_detailed_walkie_prop(c, t, scale=0.45, glow_on=True); c.restore()

    c.restore()

    # Layer 3: Subtle Foreground Blur (establishing shot only so it never blocks monitor/face)
    if mode == 'establishing':
        c.set_source_surface(get_fg_desk_mug(), 0, 0); c.paint()

    dust(c, t, (0.65, 0.74, 0.84))
    vignette(c, 0.20)

    # Clean white bold subtitle + 2px black outline at 85% Y (0 black boxes, 0 bubbles)
    sub_txt, st0, st1 = st['sub']
    subtitle_clean(c, t, st0, st1, sub_txt, y_frac=0.85, size=44)

    surf.flush()
    return surf


def run_quality_gate_and_render():
    total_frames = int(round(DUR * FPS))
    specs = []
    ui_errors, logic_errors, framing_errors, lighting_errors = [], [], [], []
    shadow_pcts, luma_means = [], []
    white_px_max = 0
    raw_bgra_path = os.path.join(os.environ.get("TMPDIR", "/sdcard/OddInks"), "v2_frames.bgra")

    print(f"Running 100%-frame Pre-Render Quality Gate over {total_frames} frames...")
    with open(raw_bgra_path, "wb") as f_raw:
        for i in range(total_frames):
            t = i / FPS
            spec = eval_shot_state(t)
            specs.append(spec)
            ui_errors.extend(check_ui(spec))
            logic_errors.extend(check_logic(spec))
            framing_errors.extend(check_framing(spec))

            surf = render_frame(i)
            raw_bytes = bytes(surf.get_data())
            f_raw.write(raw_bytes)
            arr = np.frombuffer(raw_bytes, dtype=np.uint8).reshape(H, W, 4)
            b, g, r = arr[:, :, 0].astype(np.float32), arr[:, :, 1].astype(np.float32), arr[:, :, 2].astype(np.float32)
            y = 0.2126 * r + 0.7152 * g + 0.0722 * b
            shadow_pcts.append(float((y < 50.0).mean() * 100.0))
            luma_means.append(float(y.mean()))
            white_cnt = int(((r >= 250.0) & (g >= 250.0) & (b >= 250.0)).sum())
            if white_cnt > white_px_max:
                white_px_max = white_cnt
            if white_cnt > 0:
                lighting_errors.append(f"[LIGHTING][frame={i}] PURE_WHITE_PATCH: {white_cnt} px >= 250")

    seq_errors = check_sequence_continuity(specs, fps=FPS)
    mean_shadow = float(np.mean(shadow_pcts))
    if not (20.0 <= mean_shadow <= 25.0):
        lighting_errors.append(f"[LIGHTING] SHADOW_OUT_OF_RANGE: mean_shadow={mean_shadow:.2f}% outside [20.0%, 25.0%]")

    all_errors = ui_errors + framing_errors + logic_errors + seq_errors + lighting_errors
    print("PRE-RENDER QUALITY GATE REPORT:")
    print(f"  Frames Checked:     {total_frames}")
    print(f"  UI Errors:          {len(ui_errors)}")
    print(f"  Framing Errors:     {len(framing_errors)}")
    print(f"  Logic Errors:       {len(logic_errors)}")
    print(f"  Continuity Errors:  {len(seq_errors)}")
    print(f"  Lighting Errors:    {len(lighting_errors)}")
    print(f"  Shadow Area Mean:   {mean_shadow:.2f}% (min {min(shadow_pcts):.2f}%, max {max(shadow_pcts):.2f}%)")
    print(f"  Brightness Mean:    {float(np.mean(luma_means)):.2f} / 255")
    print(f"  Max White >=250 px: {white_px_max}")

    if all_errors:
        if os.path.exists(raw_bgra_path):
            os.remove(raw_bgra_path)
        for err in all_errors[:20]:
            print("  ERROR:", err)
        raise SystemExit(2)

    raw_vid = os.path.join(os.environ.get("TMPDIR", "/sdcard/OddInks"), "v2_raw.mp4")
    with open(raw_bgra_path, "rb") as f_in:
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", raw_vid
        ], stdin=f_in, check=True)
    if os.path.exists(raw_bgra_path):
        os.remove(raw_bgra_path)

    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", raw_vid,
        "-ss", str(SRC_AUDIO_START), "-t", str(DUR), "-i", SRC_FULL_MP4,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT_V2
    ], check=True)
    print("V2 render COMPLETE:", OUT_V2)


if __name__ == "__main__":
    run_quality_gate_and_render()
