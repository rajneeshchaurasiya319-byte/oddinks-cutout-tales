"""Step 2: 5-second Replica of Reference Clip (02_workspace/preview.mp4)
Calibrated to exact extracted parameters in 00_reference/reference_params.json.
"""
import math
import os
import subprocess
import sys
import cairo

SKILL_SCRIPTS = "/data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

from modules.core import W, H, hexc, ease, lerp, rrect, poly, stroke, fs, brush_shade, text_c
from modules.look import glow, dust, vignette, draw_hand_5finger
from modules.camera import blur_layer, cam_transform, shake_offset

FPS = 30
DUR = 5.0
REF_VIDEO = "/data/user/0/ai.antigem/files/home/.antigem/uploads/f9aedd576d904056/lv_0_20261204064118.mp4"
OUT_MP4 = "/sdcard/OddInks/02_workspace/preview.mp4"

PAL = {
    'shadow': hexc('181514'),
    'midtone': hexc('725C47'),
    'highlight': hexc('D0B1A0'),
    'skin_lit': hexc('D9975D'),
    'skin_shd': hexc('9E663C'),
    'warm_core': hexc('F8F3CC'),
    'warm_halo': hexc('D98A36'),
    'cool_moon': hexc('303F59'),
    'wall_dark': hexc('1E2530'),
    'wall_mid': hexc('3B4552'),
    'shirt_red': hexc('8E282A'),
    'pants_navy': hexc('222D3D'),
}


def draw_clock_scene(c, t):
    """0.0s - 2.2s: SAMAY QUARTZ wall clock (3:10) with diagonal moonlight shadow bars."""
    c.set_source_rgba(*hexc('0D1117')); c.paint()
    glow(c, W * 0.5, H * 0.5, 280, hexc('303F59')[:3], 0.35, 2.2)

    cx, cy, R = W * 0.5, H * 0.5, 295.0
    c.new_sub_path(); c.arc(cx, cy, R + 42, 0, 6.3); fs(c, hexc('632220'), 4.0)
    g_dial = cairo.LinearGradient(cx - R, cy - R, cx + R, cy + R)
    g_dial.add_color_stop_rgba(0, *hexc('B8B0A6'))
    g_dial.add_color_stop_rgba(1, *hexc('8C847C'))
    c.new_sub_path(); c.arc(cx, cy, R, 0, 6.3); c.set_source(g_dial); c.fill_preserve(); stroke(c, 3.5, hexc('181514'))

    for k in range(60):
        ang = k * math.pi / 30.0 - math.pi / 2.0
        r_in = R - (26 if k % 5 == 0 else 15)
        c.move_to(cx + r_in * math.cos(ang), cy + r_in * math.sin(ang))
        c.line_to(cx + (R - 6) * math.cos(ang), cy + (R - 6) * math.sin(ang))
        stroke(c, 3.8 if k % 5 == 0 else 1.8, hexc('181514'))
    for n in range(1, 13):
        ang = n * math.pi / 6.0 - math.pi / 2.0
        nx, ny = cx + (R - 58) * math.cos(ang), cy + (R - 58) * math.sin(ang) + 12
        text_c(c, str(n), nx, ny, 38, hexc('181514'), True)
    text_c(c, "SAMAY", cx, cy - 88, 22, hexc('26201E'), True)
    text_c(c, "QUARTZ", cx, cy + 110, 16, hexc('3A322E'), False)

    ang_h = (3.17 * math.pi / 6.0) - math.pi / 2.0
    ang_m = (10.0 * math.pi / 30.0) - math.pi / 2.0
    ang_s = ((7.0 + t) * math.pi / 30.0) - math.pi / 2.0
    for ang, ln, w_h, col in ((ang_h, 155, 11, '181514'), (ang_m, 225, 8, '181514'), (ang_s, 245, 3.2, '9E2220')):
        c.move_to(cx - 28 * math.cos(ang), cy - 28 * math.sin(ang))
        c.line_to(cx + ln * math.cos(ang), cy + ln * math.sin(ang))
        stroke(c, w_h, hexc(col))
    c.new_sub_path(); c.arc(cx, cy, 10, 0, 6.3); fs(c, hexc('A88A38'), 2.0)

    def _bars(ctx):
        for bx in (420, 740, 1060):
            poly(ctx, [(bx, -40), (bx + 135, -40), (bx + 490, H + 40), (bx + 355, H + 40)])
            ctx.set_source_rgba(0.24, 0.31, 0.42, 0.24); ctx.fill()
    blur_layer(c, _bars, radius=18.0, scale_down=4)
    dust(c, t, (0.78, 0.80, 0.84))
    vignette(c, 0.55)


def draw_room_bg(c):
    """2.2s - 5.0s: Detailed Indian room background (blurred 6.5px for reference DoF match)."""
    gw = cairo.LinearGradient(0, 0, W, 680)
    gw.add_color_stop_rgba(0, *PAL['wall_dark'])
    gw.add_color_stop_rgba(0.6, *PAL['wall_mid'])
    gw.add_color_stop_rgba(1, *hexc('2B323C'))
    c.rectangle(-200, -100, W + 400, 760); c.set_source(gw); c.fill()

    rrect(c, -200, 480, W + 400, 180, 0); fs(c, hexc('2E3C3B'), 2.5)
    gf = cairo.LinearGradient(0, 660, 0, H + 100)
    gf.add_color_stop_rgba(0, *hexc('382218')); gf.add_color_stop_rgba(1, *PAL['shadow'])
    c.rectangle(-200, 660, W + 400, H - 540); c.set_source(gf); c.fill()

    rrect(c, 110, 80, 430, 580, 6); fs(c, hexc('2C1E18'), 4.0)
    for dx in (130, 330):
        rrect(c, dx, 105, 190, 540, 4); fs(c, hexc('1B2B42'), 3.0)
        for py in (140, 340):
            rrect(c, dx + 24, py, 142, 165, 3); stroke(c, 2.5, hexc('121D2E'))

    rrect(c, 635, 355, 110, 95, 5); fs(c, hexc('7A7A76'), 2.4)
    rrect(c, 815, 225, 185, 255, 4); fs(c, hexc('C8C0AE'), 2.6)
    rrect(c, 830, 240, 155, 85, 2); fs(c, hexc('8E7B42'), 1.8)
    text_c(c, "2026", 908, 346, 15, hexc('181514'), True)
    rrect(c, 1020, 260, 145, 175, 4); fs(c, hexc('5A422C'), 2.8)
    rrect(c, 1036, 276, 113, 143, 2); fs(c, hexc('9E8E74'), 1.8)

    glow(c, 1230, 260, 87, PAL['warm_halo'][:3], 0.68, 3.2)
    glow(c, 1230, 260, 36, PAL['warm_core'][:3], 0.85, 2.2)
    c.new_sub_path(); c.arc(1230, 260, 18, 0, 6.3); fs(c, PAL['warm_core'], 2.0)

    rrect(c, 1360, 170, 360, 310, 6); fs(c, hexc('3E2B1E'), 3.0)
    rrect(c, 1380, 188, 320, 274, 3); fs(c, PAL['cool_moon'], 2.0)
    rrect(c, 1350, 170, 140, 350, 4); fs(c, hexc('8E7E66'), 2.4)
    poly(c, [(1500, 600), (1600, 600), (1586, 720), (1514, 720)]); fs(c, hexc('6B737E'), 2.4)
    rrect(c, 1670, 675, 46, 52, 5); fs(c, hexc('26406E'), 2.0)


def draw_boy_sweeping(c, t, sweep_phase):
    """Sharp midground character leaning forward and genuinely gripping broom with 5-finger hand."""
    sway = math.sin(sweep_phase) * 0.14
    c.save()
    c.translate(770, 845)

    c.save(); c.scale(1.0, 0.18); c.new_sub_path(); c.arc(-20, 0, 155, 0, 6.3)
    c.set_source_rgba(0.05, 0.04, 0.04, 0.55); c.fill(); c.restore()

    for lx, ang in ((-35, 0.18), (55, -0.06)):
        c.save(); c.translate(lx, -265); c.rotate(ang)
        brush_shade(c, lambda: rrect(c, -18, 0, 36, 260, 14), PAL['pants_navy'], hexc('141B26'), w_tl=1.6, w_br=3.8)
        brush_shade(c, lambda: rrect(c, -22, 246, 54, 22, 10), hexc('3B404A'), hexc('181514'), w_tl=1.4, w_br=3.4)
        c.restore()

    c.save(); c.translate(20, -255); c.rotate(-0.28)
    def _shirt_grad():
        g = cairo.LinearGradient(-60, -185, 65, 10)
        g.add_color_stop_rgba(0, *PAL['shirt_red'])
        g.add_color_stop_rgba(1, *hexc('561517'))
        return g
    brush_shade(c, lambda: rrect(c, -56, -185, 118, 195, 36), PAL['shirt_red'], hexc('561517'), grad_fn=_shirt_grad, w_tl=1.6, w_br=3.8)
    for sy in (-112, -96):
        c.move_to(-52, sy); c.line_to(58, sy); stroke(c, 4.5, hexc('D0B1A0'))

    brush_shade(c, lambda: rrect(c, -15, -225, 30, 52, 8), PAL['skin_lit'], PAL['skin_shd'], w_tl=1.5, w_br=3.4)
    c.save(); c.translate(-3, -262); c.rotate(0.24)
    def _face_fn():
        c.move_to(-40, -24); c.curve_to(-42, 6, -34, 34, -14, 48); c.curve_to(-4, 54, 4, 54, 14, 48)
        c.curve_to(34, 34, 42, 6, 40, -24); c.curve_to(34, -56, -34, -56, -40, -24); c.close_path()
    def _face_grad():
        g = cairo.LinearGradient(35, -30, -38, 40)
        g.add_color_stop_rgba(0, *PAL['skin_lit'])
        g.add_color_stop_rgba(1, *PAL['skin_shd'])
        return g
    brush_shade(c, _face_fn, PAL['skin_lit'], PAL['skin_shd'], grad_fn=_face_grad, w_tl=1.5, w_br=3.8)
    for s in (-1, 1):
        ex = s * 16.0
        c.new_sub_path(); c.arc(ex, -6, 6.2, 0, 6.3); c.set_source_rgb(0.93, 0.90, 0.86); c.fill()
        c.new_sub_path(); c.arc(ex + 1.0, -6, 3.4, 0, 6.3); c.set_source_rgb(0.12, 0.08, 0.07); c.fill()
        c.new_sub_path(); c.arc(ex, -7.2, 1.3, 0, 6.3); c.set_source_rgb(0.95, 0.95, 0.92); c.fill()
        poly(c, [(ex - s*10, -21), (ex + s*2, -24), (ex + s*12, -19), (ex + s*2, -19), (ex - s*10, -17)])
        c.set_source_rgba(*hexc('181514')); c.fill()
    c.move_to(-9, 26); c.curve_to(-2, 31, 6, 31, 12, 26); stroke(c, 2.5, hexc('181514'))
    def _hair():
        c.move_to(-43, -14); c.curve_to(-48, -68, 48, -70, 42, -14)
        c.line_to(28, -32); c.line_to(12, -22); c.line_to(0, -34); c.line_to(-16, -20); c.line_to(-32, -30); c.close_path()
    brush_shade(c, _hair, hexc('14151A'), hexc('0B0C10'), w_tl=1.6, w_br=3.8)
    c.restore()

    c.save(); c.translate(-44, -158); c.rotate(0.65 + sway)
    brush_shade(c, lambda: rrect(c, -14, -8, 28, 78, 12), PAL['shirt_red'], hexc('561517'), w_tl=1.4, w_br=3.2)
    brush_shade(c, lambda: rrect(c, -11, 56, 22, 52, 10), PAL['skin_lit'], PAL['skin_shd'], w_tl=1.4, w_br=3.0)
    c.translate(0, 102); c.rotate(-1.05 - sway * 0.5)
    brush_shade(c, lambda: rrect(c, -10, -6, 20, 86, 9), PAL['skin_lit'], PAL['skin_shd'], w_tl=1.4, w_br=3.0)
    c.save(); c.translate(0, 84); c.rotate(0.55)
    brush_shade(c, lambda: rrect(c, -11, -24, 22, 85, 8), hexc('9E3228'), hexc('631C16'), w_tl=1.5, w_br=3.4)
    def _straw_grad():
        g = cairo.LinearGradient(-40, 60, 45, 245)
        g.add_color_stop_rgba(0, *hexc('C29D54'))
        g.add_color_stop_rgba(1, *hexc('8C6B32'))
        return g
    brush_shade(c, lambda: poly(c, [(-13, 55), (13, 55), (56, 245), (-52, 245)]), hexc('C29D54'), hexc('8C6B32'), grad_fn=_straw_grad, w_tl=1.5, w_br=3.6)
    for sx in range(-36, 40, 10):
        c.move_to(sx * 0.25, 62); c.line_to(sx, 242); stroke(c, 1.3, hexc('6B5022', 0.65))
    draw_hand_5finger(c, 0, 2, rot=0.0, skin=PAL['skin_lit'], scale=1.15, grip=True, w_tl=1.3, w_br=2.8)
    c.restore()
    c.restore()

    c.save(); c.translate(46, -155); c.rotate(-0.18)
    brush_shade(c, lambda: rrect(c, -14, -8, 28, 72, 12), PAL['shirt_red'], hexc('561517'), w_tl=1.4, w_br=3.2)
    brush_shade(c, lambda: rrect(c, -10, 52, 20, 48, 9), PAL['skin_lit'], PAL['skin_shd'], w_tl=1.4, w_br=3.0)
    c.translate(0, 94); c.rotate(1.35)
    brush_shade(c, lambda: rrect(c, -9, -6, 18, 72, 8), PAL['skin_lit'], PAL['skin_shd'], w_tl=1.4, w_br=3.0)
    draw_hand_5finger(c, 0, 68, rot=0.2, skin=PAL['skin_lit'], scale=1.0, grip=True, w_tl=1.2, w_br=2.6)
    c.restore()

    c.restore()
    c.restore()


_BG_SURF = None


def get_room_bg():
    global _BG_SURF
    if _BG_SURF is None:
        _BG_SURF = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        blur_layer(cairo.Context(_BG_SURF), draw_room_bg, radius=6.5, scale_down=2)
    return _BG_SURF


def render_frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)

    if t < 2.2:
        u = ease(t / 2.2)
        zoom = lerp(1.00, 1.08, u)
        shk = shake_offset(t, amp=0.9, freq=14.0, max_amp=1.5)
        c.save()
        cam_transform(c, 0.0, 1.0, depth=1.0, zoom=(zoom, zoom), focus=(W * 0.5, H * 0.5), drift=0.0, shake=shk)
        draw_clock_scene(c, t)
        c.restore()
    else:
        lt = t - 2.2
        u = ease(lt / 2.8)
        zoom = lerp(1.00, 1.06, u)
        shk = shake_offset(t, amp=0.8, freq=14.0, max_amp=1.5)
        c.save()
        cam_transform(c, 0.0, 1.0, depth=0.75, zoom=(zoom, zoom), focus=(860, 500), drift=0.0, shake=shk)
        c.set_source_surface(get_room_bg(), 0, 0); c.paint()
        c.restore()

        c.save()
        cam_transform(c, 0.0, 1.0, depth=1.0, zoom=(zoom, zoom), focus=(860, 500), drift=0.0, shake=shk)
        draw_boy_sweeping(c, t, sweep_phase=lt * 4.5)
        c.restore()

        glow(c, 1230, 260, 180, PAL['warm_halo'][:3], 0.16, 2.2)
        dust(c, t, (0.82, 0.78, 0.70))
        vignette(c, 0.42)

    surf.flush()
    return surf


def main():
    os.makedirs(os.path.dirname(OUT_MP4), exist_ok=True)
    raw_vid = os.path.join(os.environ["TMPDIR"], "preview_raw.mp4")
    n_frames = int(round(DUR * FPS))
    p = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", raw_vid
    ], stdin=subprocess.PIPE)
    for i in range(n_frames):
        p.stdin.write(bytes(render_frame(i).get_data()))
    p.stdin.close()
    assert p.wait() == 0, "ffmpeg failed"

    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", raw_vid,
        "-ss", "0.0", "-t", str(DUR), "-i", REF_VIDEO,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT_MP4
    ], check=True)
    print("Preview render COMPLETE:", OUT_MP4)


if __name__ == "__main__":
    main()
