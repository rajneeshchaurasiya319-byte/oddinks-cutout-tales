import sys, os, math, subprocess
SKILL_SCRIPTS = "/data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts"
sys.path.insert(0, SKILL_SCRIPTS)

import cairo
from PIL import Image
from engine import (
    W, H, LINE, hexc, clamp, ease, ease_out, back_out, lerp, S,
    rrect, poly, stroke, fs, shade, darker, font, text_c,
    MOODS, sky, glow, sun, cloud, stars, god_rays, fog, dust, vignette,
    blur_layer, fg_silhouette, cam_transform, shake_offset, flash,
    character, CAST, EXPR, hindi_text, tag, stamp, bubble, caption,
    parchi, rule_banner, bigword, hatch_clip
)
from audio_kit import AudioTimeline

FPS = 24
DUR = 496.0
VOICE_PATH = "/data/user/0/ai.antigem/files/home/.antigem/uploads/b9de8d770d374c46/andharii.mp3"
OUT_VIDEO = "/sdcard/OddInks/Akhiri_Signal_Part1_Full.mp4"

# ------------------------------------------------------------------
# Cast Definitions (Illustrated Comic-Horror Style)
# ------------------------------------------------------------------
CAST["rohan"] = dict(
    skin='b', hair='layered', face_style='illustrated',
    hair_col=hexc('181312'), shirt=hexc('cad2dc'), jacket=hexc('263344'),
    tie=hexc('6e2326'), pants=hexc('1e2430'), shoes=hexc('181515'), stubble=True
)
CAST["ramdeen"] = dict(
    skin='c', hair='layered', face_style='illustrated', elder=True,
    hair_col=hexc('bdb9b0'), shirt=hexc('8f7e60'), shawl=hexc('4f3228'),
    pants=hexc('594c38'), shoes=hexc('33241c'), mustache=True, stubble=True
)
CAST["ananya"] = dict(
    skin='a', hair='bun', face_style='illustrated',
    hair_col=hexc('1a1311'), shirt=hexc('b84646'), dress=True,
    pants=hexc('5a282e'), shoes=hexc('2a1d1d'), female=True, bindi=False, mole=True
)
CAST["burnt_driver"] = dict(
    skin='e', hair='short', face_style='illustrated',
    hair_col=hexc('141010'), shirt=hexc('241b1a'), jacket=hexc('181313'),
    pants=hexc('141010'), shoes=hexc('100c0c'), stubble=True
)

# ------------------------------------------------------------------
# Reusable Environments & Props (Cached per shot)
# ------------------------------------------------------------------
def draw_tracks(c, y_top=760, vanish_x=960, dawn=False):
    g = cairo.LinearGradient(0, y_top, 0, H)
    if dawn:
        g.add_color_stop_rgba(0, *hexc('2e2a2c')); g.add_color_stop_rgba(1, *hexc('161315'))
    else:
        g.add_color_stop_rgba(0, *hexc('121520')); g.add_color_stop_rgba(1, *hexc('07080d'))
    c.rectangle(-200, y_top, W + 400, H - y_top + 100); c.set_source(g); c.fill()
    for i in range(12):
        t = (i / 11) ** 1.45
        yy = lerp(y_top + 10, H - 15, t)
        hw = lerp(35, 380, t)
        cx = lerp(vanish_x, 960, t)
        rrect(c, cx - hw, yy, hw * 2, lerp(4, 16, t), 2); c.set_source_rgba(*hexc('241b18')); c.fill()
    for s in (-1, 1):
        c.move_to(vanish_x + s * 18, y_top); c.line_to(960 + s * 290, H + 20)
        stroke(c, 7, hexc('8a7a64' if dawn else '647084'))

def draw_forest_bg(c, mood_name='horror', dawn=False):
    m = MOODS[mood_name]
    sky(c, m)
    if dawn:
        sun(c, 960, 480, 120, m, moon=False)
    else:
        stars(c, 0.75); sun(c, 1340, 210, 68, m, moon=True)
    for bx in range(-80, W + 120, 95):
        h = 260 + ((bx * 37) % 180)
        poly(c, [(bx, 770), (bx + 48, 770 - h), (bx + 96, 770)])
        c.set_source_rgba(*hexc(m['far'])); c.fill()
    for bx in range(-40, W + 120, 140):
        h = 210 + ((bx * 53) % 140)
        poly(c, [(bx, 775), (bx + 68, 775 - h), (bx + 136, 775)])
        c.set_source_rgba(*hexc(m['city'])); c.fill()
    draw_tracks(c, 760, 960, dawn=dawn)
    god_rays(c, 960 if dawn else 1340, 220 if dawn else 180, 0.55, m['light'], a=0.18 if dawn else 0.14, n=4)

def draw_control_room_bg(c, mode='noir'):
    # mode in {'noir', 'red', 'dark', 'dawn'}
    is_dark = (mode == 'dark')
    is_red = (mode == 'red')
    is_dawn = (mode == 'dawn')
    g = cairo.LinearGradient(0, 0, 0, 790)
    if is_dark:
        g.add_color_stop_rgba(0, *hexc('040508')); g.add_color_stop_rgba(1, *hexc('0a0c12'))
    elif is_dawn:
        g.add_color_stop_rgba(0, *hexc('2a2228')); g.add_color_stop_rgba(1, *hexc('564038'))
    else:
        g.add_color_stop_rgba(0, *hexc('0a0e16')); g.add_color_stop_rgba(1, *hexc('1a2230'))
    c.rectangle(-200, 0, W + 400, 790); c.set_source(g); c.fill()
    c.rectangle(-200, 640, W + 400, 160); c.set_source_rgba(*hexc('080a0e' if is_dark else '2b2220' if is_dawn else '121620')); c.fill()
    # Window
    rrect(c, 160, 150, 420, 340, 8); fs(c, hexc('1a1e26' if is_dark else '3a322e' if is_dawn else '2a303c'))
    c.save(); rrect(c, 174, 164, 392, 312, 4); c.clip()
    if is_dawn:
        sky(c, MOODS['gold']); sun(c, 370, 330, 65, MOODS['gold'])
    else:
        sky(c, MOODS['horror']); stars(c, 0.55); sun(c, 450, 240, 40, MOODS['horror'], True)
    c.restore()
    for lx in (305, 435): c.move_to(lx, 164); c.line_to(lx, 476); stroke(c, 5, hexc('181c24'))
    c.move_to(174, 320); c.line_to(566, 320); stroke(c, 5, hexc('181c24'))
    # Desk & signal panel
    rrect(c, 1180, 520, 640, 290, 10); fs(c, hexc('12151c' if is_dark else '232834'))
    rrect(c, 1210, 545, 580, 110, 6); fs(c, hexc('0a0c10' if is_dark else '161a24'))
    if not is_dark:
        for i, col in enumerate(('d63232' if is_red else '38a852', 'e8a832', 'd63232' if is_red else '38a852', 'd63232', '4880b8')):
            cx = 1265 + i * 115
            glow(c, cx, 595, 22, hexc(col)[:3], 0.55 if is_red else 0.35, 3.2)
            c.new_sub_path(); c.arc(cx, 595, 11, 0, 6.3); fs(c, hexc(col), 2.2)
    gf = cairo.LinearGradient(0, 790, 0, H)
    gf.add_color_stop_rgba(0, *hexc('090a0e' if is_dark else '2c221d' if is_dawn else '171922'))
    gf.add_color_stop_rgba(1, *hexc('040507' if is_dark else '181210' if is_dawn else '090a0f'))
    c.rectangle(-200, 790, W + 400, H - 790); c.set_source(gf); c.fill()
    if is_red:
        glow(c, W * 0.72, 420, 160, (1.0, 0.16, 0.14), 0.25, 4.5)
    elif is_dawn:
        god_rays(c, 360, 160, 0.55, (1.0, 0.80, 0.45), a=0.18, n=4)
    elif not is_dark:
        god_rays(c, 360, 160, 0.45, (0.55, 0.75, 1.0), a=0.10, n=3)

def draw_train_interior_bg(c, t):
    """Dark stalled Gorakhpur Passenger coach interior inside Tunnel 13."""
    c.set_source_rgba(*hexc('0a0c12')); c.paint()
    rrect(c, 120, 120, W - 240, H - 240, 18); fs(c, hexc('181c28'), 4)
    # Foggy coach window showing tunnel wall & eerie burnt silhouettes passing outside
    rrect(c, 1120, 210, 560, 350, 16); fs(c, hexc('0e121c'), 5)
    c.save(); rrect(c, 1134, 224, 532, 322, 10); c.clip()
    glow(c, 1400, 380, 160, (0.85, 0.26, 0.18), 0.30, 3.2)
    for k in range(3):
        sx = 1220 + k * 160 + math.sin(t * 2 + k) * 18
        c.new_sub_path(); c.arc(sx, 350, 34, 0, 6.3); c.set_source_rgba(0.05, 0.03, 0.04, 0.9); c.fill()
        rrect(c, sx - 38, 384, 76, 170, 18); c.fill()
        # Faint ember eyes outside window
        for ex in (-11, 11):
            c.new_sub_path(); c.arc(sx + ex, 348, 3.2, 0, 6.3); c.set_source_rgba(1, 0.35, 0.18, 0.75); c.fill()
    c.restore()
    rrect(c, 1120, 210, 560, 350, 16); stroke(c, 6, hexc('2b3242'))
    # Seat & flickering overhead bulb
    glow(c, 740, 90, 90, (0.65, 0.85, 1.0), 0.22, 4.0)

def draw_tunnel13_bg(c):
    m = MOODS['horror']; sky(c, m); stars(c, 0.65); sun(c, 1450, 190, 55, m, True)
    # Stone tunnel arch mouth in center
    c.set_source_rgba(*hexc('0c0f18')); c.rectangle(-100, 340, W + 200, 440); c.fill()
    c.new_sub_path(); c.arc(960, 520, 260, math.pi, 0); c.line_to(1220, 790); c.line_to(700, 790); c.close_path()
    c.set_source_rgba(*hexc('040508')); c.fill(); stroke(c, 6, hexc('262c3a'))
    # Stone arch blocks + glowing red number 13 plaque
    rrect(c, 880, 235, 160, 58, 8); fs(c, hexc('d4a638'), 3.5)
    text_c(c, "TUNNEL 13", 960, 274, 24, LINE, True)
    draw_tracks(c, 760, 960)

# ------------------------------------------------------------------
# Detailed Insert / ECU Props
# ------------------------------------------------------------------
def draw_walkie_ecu(c, t, col_glow=(1.0, 0.26, 0.22)):
    c.save(); c.translate(960, 530)
    rrect(c, -18, -320, 36, 220, 8); fs(c, hexc('1a1e26'), 4)
    rrect(c, -125, -130, 250, 390, 22); fs(c, hexc('7a5c28'), 5)  # brass-trimmed vintage walkie
    rrect(c, -100, -105, 200, 340, 14); fs(c, hexc('222630'), 3.5)
    for gy in range(-45, 75, 26):
        c.move_to(-65, gy); c.line_to(65, gy); stroke(c, 5, hexc('0e1118'))
    on = int(t * 6) % 2 == 0
    if on:
        glow(c, 56, -72, 38, col_glow, 0.85, 3.0)
        for r in (130, 185, 240):
            c.new_sub_path(); c.arc(0, 10, r, -0.5, 0.5); stroke(c, 3.5, hexc('ff8844', 0.65))
            c.new_sub_path(); c.arc(0, 10, r, math.pi - 0.5, math.pi + 0.5); stroke(c, 3.5, hexc('ff8844', 0.65))
    c.new_sub_path(); c.arc(56, -72, 12, 0, 6.3); fs(c, hexc('ff382e' if on else '551614'), 2.5)
    c.restore()

def draw_lever_ecu(c, t, label="LOOP LINE 04", pulled=False, green=False):
    rrect(c, 540, 210, 840, 580, 18); fs(c, hexc('1d222e'), 5)
    rrect(c, 575, 245, 770, 510, 10); fs(c, hexc('131722'), 3)
    on = (int(t * 5) % 2) == 0 or green
    col = '2ed458' if green else ('ff3028' if on else '661614')
    glow(c, 760, 410, 95, hexc(col)[:3], 0.78 if on else 0.2, 3.0)
    c.new_sub_path(); c.arc(760, 410, 48, 0, 6.3); fs(c, hexc(col), 4)
    text_c(c, label, 760, 505, 30, (0.95, 0.90, 0.86))
    rrect(c, 1070, 320, 46, 330, 8); fs(c, hexc('0a0c12'), 3)
    ang = 0.42 if pulled else -0.32
    c.save(); c.translate(1093, 560); c.rotate(ang)
    rrect(c, -10, -240, 20, 240, 6); fs(c, hexc('8a94a4'), 3)
    c.new_sub_path(); c.arc(0, -250, 32, 0, 6.3); fs(c, hexc('2ed458' if green else 'c92424'), 3.5)
    c.restore()

def draw_digital_panel_ecu(c):
    rrect(c, 420, 220, 1080, 540, 18); fs(c, hexc('181d28'), 5)
    rrect(c, 455, 255, 1010, 470, 10); fs(c, hexc('0d1118'), 3)
    for idx in range(4):
        yy = 325 + idx * 96
        c.move_to(520, yy); c.line_to(1390, yy); stroke(c, 8, hexc('273042'))
        c.new_sub_path(); c.arc(540, yy, 14, 0, 6.3); fs(c, hexc('34c759'), 2.4)
        text_c(c, f"TRACK 0{idx+1}  —  CLEAR", 960, yy + 10, 26, hexc('72e08d'))

def draw_timetable_ecu(c):
    rrect(c, 530, 170, 860, 660, 12); fs(c, hexc('e8d8b0'), 5)
    rrect(c, 555, 195, 810, 610, 6); stroke(c, 2.5, hexc('6e4c30'))
    text_c(c, "NORTHERN RAILWAY TIME-TABLE", 960, 255, 30, LINE, True)
    c.move_to(600, 280); c.line_to(1320, 280); stroke(c, 3, LINE)
    rows = [
        ("1402 UP", "LUCKNOW PASSENGER", "10:15 AM"),
        ("1408 DN", "KALPI LOCAL", "04:40 PM"),
        ("1998 DN", "EXPRESS (CLOSED)", "12 NOV 1998"),
    ]
    for i, (num, nm, tm) in enumerate(rows):
        yy = 370 + i * 120
        col = hexc('a81c1c') if i == 2 else LINE
        text_c(c, f"{num}   |   {nm}", 960, yy, 27, col, True)
        text_c(c, tm, 960, yy + 38, 22, col, False)
        if i == 2:
            c.move_to(640, yy - 8); c.line_to(1280, yy - 8); stroke(c, 4, hexc('a81c1c'))

def draw_register_ecu(c, line4_danger=False):
    rrect(c, 470, 190, 980, 640, 14); fs(c, hexc('7a181e'), 5)
    rrect(c, 505, 220, 445, 580, 8); fs(c, hexc('efe2c0'), 3)
    rrect(c, 970, 220, 445, 580, 8); fs(c, hexc('f4e8ca'), 3)
    text_c(c, "STATION LOG — 1998", 725, 280, 25, hexc('7a181e'), True)
    text_c(c, "NIGHT SHIFT 02:14 AM", 1195, 280, 25, hexc('7a181e'), True)
    for i in range(6):
        yy = 350 + i * 68
        c.move_to(545, yy); c.line_to(905, yy); stroke(c, 2, hexc('b8a47c'))
        c.move_to(1010, yy); c.line_to(1370, yy); stroke(c, 2, hexc('b8a47c'))
    if line4_danger:
        glow(c, 1195, 480, 140, (1.0, 0.20, 0.16), 0.35, 2.5)
        text_c(c, "02:14 AM  |  GORAKHPUR PASS.", 1195, 440, 22, hexc('b81414'), True)
        text_c(c, "SENT TO -> LOOP LINE 04", 1195, 515, 24, hexc('b81414'), True)

def draw_phone_ring_ecu(c, t, name="ANANYA"):
    rrect(c, 770, 180, 380, 680, 36); fs(c, hexc('1a1d26'), 6)
    rrect(c, 795, 220, 330, 590, 20); fs(c, hexc('101824'), 3)
    glow(c, 960, 440, 110, (0.20, 0.90, 0.45), 0.45, 3.0)
    text_c(c, "INCOMING CALL", 960, 320, 24, hexc('9aa8b8'), False)
    text_c(c, name, 960, 415, 44, (1, 1, 1), True)
    c.new_sub_path(); c.arc(960, 650, 44 + 4*math.sin(t*12), 0, 6.3); fs(c, hexc('28c754'), 3)

# ------------------------------------------------------------------
# Characters & Special Effects
# ------------------------------------------------------------------
def draw_burnt_driver(c, t, x, y, sc, expr='intense', rim=None, rim_side=1, flip=False):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    character(c, 'burnt_driver', t, pose='point' if expr == 'angry' else 'idle',
              expr=expr, blink=False, flip=flip, rim=rim or hexc('ff4422', 0.9), rim_side=rim_side, ground_shadow=True)
    # Hollow pitch-black eye sockets + tiny red ember pinpoints over face
    hy = -238 - 228 + 2
    for ex in (-16.5, 16.5):
        c.new_sub_path(); c.arc(ex, hy - 7, 8.2, 0, 6.3); c.set_source_rgb(0.03, 0.02, 0.02); c.fill()
        c.new_sub_path(); c.arc(ex, hy - 7, 2.2, 0, 6.3); c.set_source_rgba(1.0, 0.25, 0.12, 0.85); c.fill()
    c.restore()

def draw_rohan(c, t, x, y, sc, pose='idle', expr='neutral', talking=False,
               rim=None, rim_side=1, walkie=False, phone=False):
    ex = expr
    if talking and int(t * 8) % 2 == 0:
        EXPR['_talk'] = dict(EXPR[expr]); EXPR['_talk']['mouth_o'] = True; ex = '_talk'
    c.save(); c.translate(x, y); c.scale(sc, sc)
    character(c, 'rohan', t, pose=pose, expr=ex, blink=((t * 1.1) % 3.4) < 0.13,
              rim=rim, rim_side=rim_side, ground_shadow=True)
    if walkie:
        c.save(); c.translate(26, -296)
        rrect(c, -4, -90, 9, 65, 3); fs(c, hexc('1e222a'), 2.2)
        rrect(c, -22, -32, 44, 78, 7); fs(c, hexc('7a5c28'), 2.4)
        if int(t * 7) % 2 == 0:
            glow(c, 10, -22, 14, (1.0, 0.25, 0.2), 0.7, 2.4)
            c.new_sub_path(); c.arc(10, -22, 4, 0, 6.3); c.set_source_rgba(*hexc('ff3838')); c.fill()
        c.restore()
    if phone:
        c.save(); c.translate(26, -296)
        rrect(c, -16, -34, 32, 58, 5); fs(c, hexc('1c202a'), 2.2)
        rrect(c, -12, -28, 24, 42, 3); c.set_source_rgba(*hexc('4490d8')); c.fill()
        c.restore()
    c.restore()

def draw_ramdeen(c, t, x, y, sc, pose='hold', expr='dread', rim=None, rim_side=1, lantern=True, bhasm=False):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    character(c, 'ramdeen', t, pose=pose, expr=expr, blink=((t + 1.4) % 3.8) < 0.13,
              rim=rim, rim_side=rim_side, ground_shadow=True)
    if lantern:
        glow(c, 26, -242, 52, (1.0, 0.72, 0.28), 0.70, 3.6)
        rrect(c, 12, -260, 28, 36, 5); fs(c, hexc('ffbe4a'), 2.6)
        rrect(c, 8, -266, 36, 9, 3); fs(c, hexc('382a24'), 2.2)
        rrect(c, 8, -226, 36, 9, 3); fs(c, hexc('382a24'), 2.2)
    if bhasm:
        c.save(); c.translate(26, -270)
        poly(c, [(-14, 12), (14, 12), (8, -14), (-8, -14)]); fs(c, hexc('e2dcd0'), 2.2)
        c.restore()
    c.restore()

def draw_ananya(c, t, x, y, sc, pose='hold', expr='fear', talking=True, rim=None, rim_side=1):
    ex = expr
    if talking and int(t * 8) % 2 == 0:
        EXPR['_talk'] = dict(EXPR[expr]); EXPR['_talk']['mouth_o'] = True; ex = '_talk'
    c.save(); c.translate(x, y); c.scale(sc, sc)
    character(c, 'ananya', t, pose=pose, expr=ex, blink=((t + 0.8) % 3.5) < 0.13,
              rim=rim or hexc('4cc9f0', 0.85), rim_side=rim_side, ground_shadow=True)
    # Phone near ear/hand
    rrect(c, 12, -330, 28, 52, 5); fs(c, hexc('1c202a'), 2.2)
    c.restore()

# ------------------------------------------------------------------
# Caching Helpers
# ------------------------------------------------------------------
_BG_CACHE = {}
_FG_CACHE = {}

def cached_bg(key, draw_fn, blur_r=4.0):
    if key not in _BG_CACHE:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        if blur_r > 0:
            blur_layer(ctx, draw_fn, radius=blur_r, scale_down=2)
        else:
            draw_fn(ctx)
        _BG_CACHE[key] = surf
    return _BG_CACHE[key]

def cached_fg(kind, blur_r=8.0):
    key = (kind, blur_r)
    if key not in _FG_CACHE:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        fg_silhouette(cairo.Context(surf), kind=kind, blur_r=blur_r)
        _FG_CACHE[key] = surf
    return _FG_CACHE[key]

# ------------------------------------------------------------------
# Full 496s Shot List (Synced to andharii.mp3)
# ------------------------------------------------------------------
def make_shots():
    shots = []
    def add(t0, t1, fn): shots.append((t0, t1, fn))

    # Helpers for standard framing
    def ctrl_rohan(bgk, mode, z0, z1, pose, expr, talk=False, rim='ffb44c', rside=1, walkie=False, phone=False, shk_amp=0, fg=None, ov=None, fl=None):
        def fn(c, t, lt, dur):
            bg = cached_bg(bgk, lambda ctx: draw_control_room_bg(ctx, mode), blur_r=4.6)
            shk = shake_offset(t, amp=shk_amp, freq=28.0) if shk_amp else (0, 0, 0)
            c.save(); cam_transform(c, lt, dur, 0.6, (1.05, 1.15), (900, H*0.38), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
            c.save(); cam_transform(c, lt, dur, 1.0, (z0, z1), (900, H*0.36), shake=shk)
            draw_rohan(c, t, 880, 1110, 1.50, pose=pose, expr=expr, talking=talk, rim=hexc(rim, 0.88), rim_side=rside, walkie=walkie, phone=phone)
            c.restore()
            if fg: c.set_source_surface(cached_fg(fg, 8.0), 0, 0); c.paint()
            dust(c, t, MOODS['horror']['dust']); vignette(c, 0.74)
            if fl: flash(c, t, fl, 0.28, (1.0, 0.45, 0.35))
            if ov: ov(c, lt)
        return fn

    def ctrl_ramdeen(bgk, mode, z0, z1, pose, expr, rim='ffb44c', rside=1, lantern=True, bhasm=False, fg='pillar', ov=None):
        def fn(c, t, lt, dur):
            bg = cached_bg(bgk, lambda ctx: draw_control_room_bg(ctx, mode), blur_r=5.0)
            c.save(); cam_transform(c, lt, dur, 0.6, (1.06, 1.16), (960, H*0.36)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
            c.save(); cam_transform(c, lt, dur, 1.0, (z0, z1), (960, H*0.34))
            draw_ramdeen(c, t, 960, 1125, 1.50, pose=pose, expr=expr, rim=hexc(rim, 0.88), rim_side=rside, lantern=lantern, bhasm=bhasm)
            c.restore()
            if fg: c.set_source_surface(cached_fg(fg, 8.0), 0, 0); c.paint()
            dust(c, t, MOODS['horror']['dust']); vignette(c, 0.75)
            if ov: ov(c, lt)
        return fn

    def ecu_scene(bgk, mode, draw_prop_fn, z0=1.02, z1=1.16, shk_amp=0, ov=None, fl=None):
        def fn(c, t, lt, dur):
            bg = cached_bg(bgk, lambda ctx: draw_control_room_bg(ctx, mode), blur_r=6.0)
            shk = shake_offset(t, amp=shk_amp, freq=28.0) if shk_amp else (0, 0, 0)
            c.save(); cam_transform(c, lt, dur, 0.5, (1.02, 1.10), (960, 500), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
            c.save(); cam_transform(c, lt, dur, 1.0, (z0, z1), (960, 500), shake=shk)
            draw_prop_fn(c, t, lt)
            c.restore()
            dust(c, t, MOODS['horror']['dust']); vignette(c, 0.75)
            if fl: flash(c, t, fl, 0.30, (1.0, 0.55, 0.4))
            if ov: ov(c, lt)
        return fn

    # ---- ACT 1 (0.00 - 109.00): Ramdeen Warning & 1998 Ghost Train ----
    add(0.00, 4.30, ctrl_ramdeen('ctrl_noir', 'noir', 1.55, 1.72, 'hold', 'intense', ov=lambda c, lt: tag(c, lt, 0.3, 1410, 290, "रामदीन काका", "पॉइंट्समैन", 0.03)))
    add(4.30, 8.60, ctrl_ramdeen('ctrl_noir', 'noir', 1.92, 2.15, 'hold', 'dread', ov=lambda c, lt: caption(c, lt, 0.2, 4.1, "एक बात गाँठ बाँध लो...", y=940, size=42)))
    add(8.60, 12.80, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_walkie_ecu(c, t), ov=lambda c, lt: rule_banner(c, lt, 0.2, 4.0, "WARNING", "पीतल वाले वॉकी-टॉकी का जवाब मत देना!", 110)))
    add(12.80, 18.30, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_lever_ecu(c, t, "LOOP LINE 04"), ov=lambda c, lt: stamp(c, lt, 0.5, 1440, 250, "LEVER MAT KHINCHNA", 0.05, size=28)))
    add(18.30, 22.80, ctrl_rohan('ctrl_noir', 'noir', 1.48, 1.62, 'cross', 'smirk', talk=True, rim='4cc9f0'))
    add(22.80, 27.00, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_digital_panel_ecu(c), ov=lambda c, lt: stamp(c, lt, 0.4, 1450, 220, "4 TRACKS CLEAR", -0.04, (0.2, 0.65, 0.3, 1), 28)))
    add(27.00, 31.00, ctrl_rohan('ctrl_noir', 'noir', 1.92, 2.16, 'guard', 'worried', talk=True, rim='7ad8ff', rside=-1, fg='doorframe', ov=lambda c, lt: caption(c, lt, 0.2, 3.8, "कमरे का तापमान गिरने लगा...", y=940, size=40, col=(0.82, 0.94, 1))))
    add(31.00, 36.20, ctrl_rohan('ctrl_red', 'red', 1.48, 1.64, 'hold', 'shock', rim='ff4438', walkie=True, shk_amp=5.0, ov=lambda c, lt: bubble(c, lt, 0.2, 5.0, 1340, 270, "कालपी कंट्रोल! हम आउटर पार कर चुके हैं!", tip=(-260, 110), size=28, maxw=460)))
    add(36.20, 41.20, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_walkie_ecu(c, t), shk_amp=4.5, ov=lambda c, lt: bigword(c, lt, 0.3, 960, 860, "गाड़ी नं. 1998 डाउन", 68, hexc('ff5544'))))
    add(41.20, 45.20, ctrl_rohan('ctrl_red', 'red', 1.95, 2.18, 'guard', 'fear', rim='ff3838', shk_amp=8.5, fg='bars'))
    add(45.20, 49.20, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_lever_ecu(c, t, "LOOP LINE 04"), shk_amp=7.0, ov=lambda c, lt: rule_banner(c, lt, 0.2, 3.8, "URGENT", "हमें लूप लाइन चार पर डालो!", 110)))
    add(49.20, 54.50, ctrl_rohan('ctrl_red', 'red', 1.90, 2.12, 'idle', 'shock', talk=True, rim='4cc9f0', ov=lambda c, lt: stamp(c, lt, 0.4, 1440, 260, "1998 DOWN", 0.05, size=34)))
    add(54.50, 60.50, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_timetable_ecu(c), ov=lambda c, lt: caption(c, lt, 0.4, 5.8, "1998 के बाद ऐसी कोई ट्रेन चली ही नहीं!", y=950, size=40)))
    add(60.50, 66.50, ctrl_rohan('ctrl_noir', 'noir', 1.85, 2.08, 'think', 'dread', talk=True, rim='4cc9f0', fg='doorframe'))
    add(66.50, 72.50, ctrl_rohan('ctrl_noir', 'noir', 1.50, 1.65, 'idle', 'worried', talk=True, rim='4cc9f0', fg='table'))
    def shot_tracks_shake(c, t, lt, dur):
        bg = cached_bg('horror_tracks', lambda ctx: draw_forest_bg(ctx, 'horror'), blur_r=3.0)
        shk = shake_offset(t, amp=8.5, freq=26.0)
        c.save(); cam_transform(c, lt, dur, 0.8, (1.10, 1.25), (960, H*0.5), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        fog(c, t, 810, MOODS['horror']['dust'], 0.28); c.set_source_surface(cached_fg('branch', 8.0), 0, 0); c.paint()
        dust(c, t, MOODS['horror']['dust']); vignette(c, 0.74)
    add(72.50, 78.50, shot_tracks_shake)
    add(78.50, 82.80, ctrl_rohan('ctrl_red', 'red', 1.95, 2.18, 'guard', 'fear', rim='ff4438', shk_amp=10.0))
    add(82.80, 87.20, ctrl_rohan('ctrl_red', 'red', 1.55, 1.72, 'point', 'angry', talk=True, rim='ff8844', shk_amp=6.0, ov=lambda c, lt: bubble(c, lt, 0.1, 4.0, 1340, 260, "काका! बाहर देखो!", tip=(-260, 120), size=30)))
    add(87.20, 91.30, ctrl_ramdeen('ctrl_noir', 'noir', 1.85, 2.05, 'hold', 'dread', rim='ffb44c'))
    def shot_torch_tracks(c, t, lt, dur):
        bg = cached_bg('horror_tracks', lambda ctx: draw_forest_bg(ctx, 'horror'), blur_r=3.2)
        shk = shake_offset(t, amp=9.0 if lt > 4.0 else 3.0, freq=28.0)
        c.save(); cam_transform(c, lt, dur, 0.7, (1.12, 1.28), (960, H*0.5), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        # Sweeping flashlight cone across tracks
        tx = 960 + math.sin(t * 2.4) * 260
        god_rays(c, 220, 900, 0.25, (1.0, 0.94, 0.78), 0.16, 2)
        glow(c, tx, 720, 140, (1.0, 0.95, 0.8), 0.35, 2.6)
        fog(c, t, 820, MOODS['horror']['dust'], 0.28); dust(c, t, MOODS['horror']['dust']); vignette(c, 0.76)
        if lt > 8.5: stamp(c, lt, 8.5, 960, 250, "PATRI BILKUL KHALI THI", -0.02, size=32)
    add(91.30, 109.00, shot_torch_tracks)  # Wait: split 91.3..109 into 3 cuts for 3-5s pacing!
    shots.pop()
    add(91.30, 96.80, ctrl_rohan('ctrl_noir', 'noir', 1.55, 1.72, 'point', 'fear', talk=True, rim='ffe088', shk_amp=5.0))
    add(96.80, 102.50, shot_tracks_shake)
    add(102.50, 109.00, shot_torch_tracks)

    # ---- ACT 2 (109.00 - 203.50): Ananya Call, Rules & Blackout ----
    add(109.00, 115.20, ctrl_rohan('ctrl_noir', 'noir', 1.65, 1.82, 'hold', 'worried', talk=True, rim='4cc9f0', phone=True, ov=lambda c, lt: stamp(c, lt, 0.5, 1410, 270, "NO NETWORK", 0.04, size=30)))
    add(115.20, 122.00, ctrl_rohan('ctrl_noir', 'noir', 1.95, 2.15, 'think', 'dread', talk=True, rim='4cc9f0', fg='doorframe'))
    add(122.00, 127.00, ctrl_ramdeen('ctrl_red', 'red', 1.85, 2.05, 'point', 'angry', rim='ff6644', ov=lambda c, lt: caption(c, lt, 0.2, 4.6, "होश में आओ बाबू! ये उनका जाल है!", y=940, size=40)))
    add(127.00, 131.50, ctrl_ramdeen('ctrl_red', 'red', 2.05, 2.25, 'hold', 'intense', rim='ffb44c'))
    add(131.50, 136.80, ctrl_rohan('ctrl_red', 'red', 1.88, 2.08, 'idle', 'worried', talk=True, rim='4cc9f0', ov=lambda c, lt: bubble(c, lt, 0.2, 4.8, 1340, 260, "काका, वो मेरी बहन थी!", tip=(-260, 120), size=28)))
    add(136.80, 141.90, ctrl_rohan('ctrl_noir', 'noir', 1.65, 1.82, 'shrug', 'intense', talk=True, rim='ffb44c'))
    add(141.90, 148.80, ctrl_ramdeen('ctrl_noir', 'noir', 1.72, 1.92, 'hold', 'dread', rim='ffb44c', ov=lambda c, lt: stamp(c, lt, 0.5, 1420, 260, "LAAL REGISTER", -0.04, size=30)))
    add(148.80, 155.50, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_register_ecu(c, False)))
    add(155.50, 163.50, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_register_ecu(c, False), ov=lambda c, lt: (
        rule_banner(c, lt, 0.1, 7.8, "NIYAM #1", "कंट्रोल रूम की बत्तियाँ कभी मत बुझाना", 110),
        parchi(c, lt, 0.4, 960, 560, "तीन नियम", ["1. बत्तियाँ कभी मत बुझाना"], w=660, rot=-0.015)
    )))
    add(163.50, 170.50, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_register_ecu(c, False), ov=lambda c, lt: (
        rule_banner(c, lt, 0.1, 6.8, "NIYAM #2", "अपनों की आवाज़ सुनकर नाम मत बोलना", 110),
        parchi(c, lt, 0.2, 960, 560, "तीन नियम", ["1. बत्तियाँ कभी मत बुझाना", "2. अपना नाम मत बोलना"], w=660, rot=-0.015)
    )))
    add(170.50, 178.00, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_register_ecu(c, False), ov=lambda c, lt: (
        rule_banner(c, lt, 0.1, 7.2, "NIYAM #3", "हेडलाइट दिखे तो ज़मीन पर लेट जाना", 110),
        parchi(c, lt, 0.2, 960, 560, "तीन नियम", ["1. बत्तियाँ कभी मत बुझाना", "2. अपना नाम मत बोलना", "3. हेडलाइट में आँखें मत मिलाना"], w=700, rot=-0.015)
    )))
    # Fuse Blows!
    add(178.00, 184.50, ctrl_rohan('ctrl_dark', 'dark', 1.65, 1.85, 'guard', 'shock', rim='ff4438', shk_amp=12.0, fl=178.5, ov=lambda c, lt: bigword(c, lt, 0.4, 960, 220, "FUSE BLOWN!", 78, hexc('ff4438'))))
    add(184.50, 190.50, ctrl_rohan('ctrl_dark', 'dark', 1.98, 2.20, 'guard', 'fear', rim='ff3838', fg='bars'))
    add(190.50, 196.00, ecu_scene('ctrl_dark', 'dark', lambda c, t, lt: draw_register_ecu(c, False), ov=lambda c, lt: stamp(c, lt, 0.4, 960, 480, "पहला नियम टूट चुका था", -0.04, size=34)))
    add(196.00, 203.50, ctrl_ramdeen('ctrl_dark', 'dark', 1.95, 2.18, 'point', 'fear', rim='ff4438', lantern=False, ov=lambda c, lt: caption(c, lt, 0.2, 7.2, "मेज़ के नीचे लालटेन है बाबू... जल्दी जलाओ!", y=940, size=40)))

    # ---- ACT 3 (203.50 - 334.50): Matchsticks, Burnt Driver & Bhasm ----
    add(203.50, 210.50, ctrl_rohan('ctrl_dark', 'dark', 1.75, 1.92, 'think', 'fear', rim='ff6622', fl=206.0))
    add(210.50, 217.50, ctrl_rohan('ctrl_dark', 'dark', 1.92, 2.15, 'hold', 'shock', rim='ffbe4a', fl=214.0, ov=lambda c, lt: stamp(c, lt, 3.2, 1420, 260, "LANTERN LIT", 0.04, (0.85, 0.55, 0.12, 1), 28)))
    def shot_burnt_reveal(c, t, lt, dur):
        bg = cached_bg('ctrl_red', lambda ctx: draw_control_room_bg(ctx, 'red'), blur_r=5.0)
        shk = shake_offset(t, amp=11.0, freq=26.0, decay=1.4, t0=217.6)
        c.save(); cam_transform(c, lt, dur, 0.6, (1.15, 1.05), (960, H*0.4), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, dur, 1.0, (1.65, 1.25), (960, H*0.4), shake=shk, zoom_ease=ease_out)
        draw_burnt_driver(c, t, 1180, 1080, 1.50, expr='angry', rim=hexc('ff4422', 0.92), rim_side=-1, flip=True)
        draw_rohan(c, t, 720, 1090, 1.48, pose='guard', expr='fear', rim=hexc('ffbe4a', 0.85), rim_side=1)
        c.restore()
        dust(c, t, MOODS['crimson']['dust']); vignette(c, 0.80)
        flash(c, t, 217.6, 0.30, (1.0, 0.65, 0.35))
    add(217.50, 224.00, shot_burnt_reveal)
    def shot_burnt_ecu(c, t, lt, dur, ov=None, shk_amp=5.0):
        def fn(c, t, lt, dur):
            bg = cached_bg('ctrl_red', lambda ctx: draw_control_room_bg(ctx, 'red'), blur_r=6.0)
            shk = shake_offset(t, amp=shk_amp, freq=28.0)
            c.save(); cam_transform(c, lt, dur, 0.6, (1.08, 1.18), (960, H*0.33), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
            c.save(); cam_transform(c, lt, dur, 1.0, (2.05, 2.28), (960, H*0.32), shake=shk)
            draw_burnt_driver(c, t, 960, 1185, 1.55, expr='intense', rim=hexc('ff4422', 0.94), rim_side=1)
            c.restore()
            dust(c, t, MOODS['crimson']['dust']); vignette(c, 0.82)
            if ov: ov(c, lt)
        return fn
    add(224.00, 231.50, shot_burnt_ecu(0, 0, 0, 0, ov=lambda c, lt: caption(c, lt, 0.2, 7.0, "उसकी आँखें नहीं थीं... सिर्फ़ दो काले गड्ढे!", y=940, size=40)))
    add(231.50, 241.00, shot_burnt_ecu(0, 0, 0, 0, shk_amp=7.0, ov=lambda c, lt: bubble(c, lt, 0.2, 9.0, 1410, 290, "रास्ता दो... लाइन चार खोलो...", tip=(-280, 110), size=30)))
    add(241.00, 248.50, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_lever_ecu(c, t, "LOOP LINE 04"), shk_amp=6.0))
    add(248.50, 255.70, ctrl_ramdeen('ctrl_red', 'red', 1.55, 1.72, 'present', 'intense', rim='e2dcd0', bhasm=True, ov=lambda c, lt: stamp(c, lt, 0.6, 1420, 250, "SHMASHAN BHASM", -0.03, (0.3, 0.3, 0.3, 1), 26)))
    add(255.70, 265.00, ctrl_ramdeen('ctrl_red', 'red', 1.92, 2.15, 'point', 'angry', rim='ffb44c', bhasm=True, ov=lambda c, lt: caption(c, lt, 0.2, 8.8, "ये श्मशान की भस्म ज़्यादा देर नहीं रोकेगी!", y=940, size=40)))
    add(265.00, 275.00, ctrl_ramdeen('ctrl_red', 'red', 1.78, 1.96, 'point', 'intense', rim='2ed458', ov=lambda c, lt: rule_banner(c, lt, 0.3, 9.2, "MISSION", "मेन लाइन का सिग्नल RED से GREEN करो!", 110)))
    add(275.00, 283.50, ctrl_rohan('ctrl_red', 'red', 1.68, 1.86, 'think', 'dread', talk=True, rim='ffb44c'))
    add(283.50, 291.00, ctrl_rohan('ctrl_red', 'red', 1.95, 2.18, 'idle', 'intense', talk=True, rim='ffb44c', ov=lambda c, lt: bubble(c, lt, 0.2, 7.0, 1340, 270, "लालटेन की रोशनी उसकी आँखों पर डालना!", tip=(-260, 115), size=28)))
    add(291.00, 299.00, ctrl_rohan('ctrl_dark', 'dark', 1.75, 1.98, 'guard', 'dread', talk=True, rim='7ad8ff', fg='doorframe'))
    add(299.00, 305.00, shot_burnt_ecu(0, 0, 0, 0, shk_amp=10.5))
    add(305.00, 309.00, ctrl_ramdeen('ctrl_red', 'red', 1.85, 2.08, 'present', 'angry', rim='ffe066', ov=lambda c, lt: flash(c, lt, 0.5, 0.45, (1.0, 0.92, 0.65))))
    add(309.00, 314.50, shot_burnt_ecu(0, 0, 0, 0, shk_amp=13.0, ov=lambda c, lt: (flash(c, lt, 0.1, 0.35, (1.0, 0.92, 0.65)), bigword(c, lt, 0.2, 960, 220, "रोशनी बंद करो!", 72, hexc('ffd25a')))))
    add(314.50, 321.50, ecu_scene('ctrl_noir', 'noir', lambda c, t, lt: draw_lever_ecu(c, t, "MAIN LINE", pulled=lt > 2.0, green=lt > 2.0), shk_amp=7.0, ov=lambda c, lt: stamp(c, lt, 2.2, 1440, 250, "SIGNAL GREEN", -0.04, (0.16, 0.65, 0.28, 1), 30)))
    add(321.50, 328.50, shot_tracks_shake)
    add(328.50, 334.50, ctrl_rohan('ctrl_noir', 'noir', 1.55, 1.72, 'idle', 'happy', rim='ffe088', fl=329.0, ov=lambda c, lt: stamp(c, lt, 0.8, 1420, 260, "POWER RESTORED", 0.04, (0.2, 0.6, 0.3, 1), 28)))

    # ---- ACT 4 (334.50 - 496.00): Dawn, Flashback Echo & Tunnel 13 Twist ----
    def shot_dawn_tracks(c, t, lt, dur):
        bg = cached_bg('dawn_tracks', lambda ctx: draw_forest_bg(ctx, 'gold', dawn=True), blur_r=2.5)
        c.save(); cam_transform(c, lt, dur, 0.7, (1.06, 1.18), (960, H*0.48)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        fog(c, t, 830, MOODS['gold']['dust'], 0.18); dust(c, t, MOODS['gold']['dust']); vignette(c, 0.55)
        tag(c, lt, 0.4, 340, 240, "05:40 AM", "कालपी जंक्शन", -0.03)
    add(334.50, 344.00, shot_dawn_tracks)
    add(344.00, 354.50, ctrl_rohan('ctrl_dawn', 'dawn', 1.62, 1.78, 'idle', 'happy', talk=True, rim='ffd27d'))
    def shot_dawn_both(c, t, lt, dur):
        bg = cached_bg('ctrl_dawn', lambda ctx: draw_control_room_bg(ctx, 'dawn'), blur_r=4.2)
        c.save(); cam_transform(c, lt, dur, 0.6, (1.05, 1.15), (960, H*0.40)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, dur, 1.0, (1.35, 1.48), (960, H*0.38))
        draw_rohan(c, t, 740, 1085, 1.48, pose='idle', expr='happy', talking=True, rim=hexc('ffd27d', 0.85), rim_side=1)
        draw_ramdeen(c, t, 1180, 1085, 1.46, pose='idle', expr='neutral', rim=hexc('ffd27d', 0.80), rim_side=-1, lantern=False)
        c.restore()
        dust(c, t, MOODS['gold']['dust']); vignette(c, 0.58)
    add(354.50, 363.00, shot_dawn_both)
    # 363.00 - 378.50: Lingering Flashback Echo matching spliced line in andharii.mp3
    add(363.00, 370.50, ecu_scene('ctrl_dark', 'dark', lambda c, t, lt: draw_lever_ecu(c, t, "MANUAL LEVER"), z0=1.08, z1=1.22, ov=lambda c, lt: stamp(c, lt, 0.4, 1440, 250, "MEMORY FLASHBACK", -0.03, (0.35, 0.45, 0.6, 1), 26)))
    add(370.50, 378.50, shot_burnt_ecu(0, 0, 0, 0, shk_amp=3.5))
    add(378.50, 386.00, ctrl_ramdeen('ctrl_dawn', 'dawn', 1.88, 2.08, 'idle', 'sly', rim='ffd27d', lantern=False, ov=lambda c, lt: caption(c, lt, 0.3, 7.0, "रात 02:14 वाली एंट्री ज़रूर चढ़ा देना...", y=940, size=40)))
    add(386.00, 393.00, ctrl_rohan('ctrl_dawn', 'dawn', 1.65, 1.82, 'think', 'neutral', talk=True, rim='ffd27d'))
    add(393.00, 402.00, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_register_ecu(c, True), fl=397.5))
    add(402.00, 410.00, ctrl_rohan('ctrl_red', 'red', 1.98, 2.25, 'idle', 'shock', talk=True, rim='ff3838', shk_amp=7.5))
    add(410.00, 418.00, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_register_ecu(c, True), shk_amp=8.0, ov=lambda c, lt: (
        rule_banner(c, lt, 0.1, 7.6, "MISTAKE", "गोरखपुर पैसेंजर -> लूप लाइन 4!", 110),
        stamp(c, lt, 0.5, 1420, 620, "WRONG TRACK", 0.05, size=34)
    )))
    add(418.00, 427.00, ctrl_rohan('ctrl_red', 'red', 2.05, 2.30, 'guard', 'fear', talk=True, rim='ff3838', shk_amp=9.0))
    add(427.00, 436.00, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_phone_ring_ecu(c, t, "ANANYA"), shk_amp=5.0))
    add(436.00, 446.50, ctrl_rohan('ctrl_red', 'red', 1.85, 2.08, 'hold', 'dread', talk=True, rim='4cc9f0', phone=True))

    # Ananya inside Stalled Train in Tunnel 13
    def shot_ananya_train(z0, z1, ov=None):
        def fn(c, t, lt, dur):
            bg = cached_bg('train_int', lambda ctx: draw_train_interior_bg(ctx, 0.0), blur_r=3.5)
            shk = shake_offset(t, amp=4.0, freq=24.0)
            c.save(); cam_transform(c, lt, dur, 0.6, (1.05, 1.15), (720, H*0.40), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
            c.save(); cam_transform(c, lt, dur, 1.0, (z0, z1), (720, H*0.38), shake=shk)
            draw_ananya(c, t, 740, 1110, 1.50, pose='hold', expr='fear', talking=True, rim=hexc('4cc9f0', 0.88), rim_side=1)
            c.restore()
            c.set_source_surface(cached_fg('doorframe', 8.0), 0, 0); c.paint()
            dust(c, t, MOODS['horror']['dust']); vignette(c, 0.78)
            if ov: ov(c, lt)
        return fn
    add(446.50, 455.50, shot_ananya_train(1.65, 1.85, ov=lambda c, lt: tag(c, lt, 0.3, 1380, 240, "ANANYA", "Gorakhpur Passenger", 0.03)))
    add(455.50, 465.50, shot_ananya_train(2.05, 2.28, ov=lambda c, lt: caption(c, lt, 0.2, 9.4, "बाहर जले हुए लोग पटरियों पर चल रहे हैं!", y=940, size=40, col=(1, 0.86, 0.82))))
    add(465.50, 472.50, ecu_scene('ctrl_red', 'red', lambda c, t, lt: draw_walkie_ecu(c, t), shk_amp=5.0, ov=lambda c, lt: stamp(c, lt, 0.3, 420, 260, "CALL DISCONNECTED", -0.04, size=26)))
    add(472.50, 479.00, shot_burnt_ecu(0, 0, 0, 0, shk_amp=7.5, ov=lambda c, lt: caption(c, lt, 0.2, 6.2, "एक जान बचाने के लिए दूसरी जान भेज दी?", y=940, size=40)))
    def shot_tunnel13(c, t, lt, dur, end_card=False):
        bg = cached_bg('tunnel13', lambda ctx: draw_tunnel13_bg(ctx), blur_r=2.5)
        c.save(); cam_transform(c, lt, dur, 0.8, (1.08, 1.24), (960, H*0.48)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        fog(c, t, 810, MOODS['horror']['dust'], 0.28); dust(c, t, MOODS['horror']['dust']); vignette(c, 0.78)
        if end_card:
            bigword(c, lt, 0.4, 960, 145, "TO BE CONTINUED — PART 2", 64, hexc('ffd25a'))
            caption(c, lt, 1.0, 4.4, "असली खेल अभी शुरू हुआ था...", y=940, size=42)
        else:
            rule_banner(c, lt, 0.2, 6.2, "DESTINATION", "अकेले टनल नंबर 13 के अंदर आओ!", 110)
    add(479.00, 485.50, lambda c, t, lt, dur: shot_tunnel13(c, t, lt, dur, False))
    add(485.50, 491.50, ctrl_rohan('ctrl_dark', 'dark', 1.65, 1.88, 'point', 'intense', talk=True, rim='4cc9f0', fg='doorframe'))
    add(491.50, 496.00, lambda c, t, lt, dur: shot_tunnel13(c, t, lt, dur, True))

    return shots

SHOTS = make_shots()

def frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    t0, t1, fn = next((s for s in SHOTS if s[0] <= t < s[1]), SHOTS[-1])
    fn(c, t, t - t0, max(0.1, t1 - t0))

    # Crisp 0.16s cut dip + opening/closing fade
    f = 0.0
    for s in SHOTS[1:]:
        d = abs(t - s[0])
        if d < 0.12:
            f = max(f, 1.0 - ease(d / 0.12))
    if t < 0.45:
        f = max(f, 1.0 - ease(t / 0.45))
    if t > DUR - 0.8:
        f = max(f, ease((t - (DUR - 0.8)) / 0.8))
    if f > 0:
        c.set_source_rgba(0, 0, 0, f); c.paint()
    return surf

def build_audio(out_m4a):
    ax = AudioTimeline(dur=DUR)
    # Chaptered Horror BGM & Ambient Beds across 496s
    ax.add_bgm("bgm_horror",       start=0.0,   end=110.0, vol=0.20, fade_in=1.2, fade_out=2.0)
    ax.add_bgm("bgm_scary_loop",   start=109.0, end=218.0, vol=0.22, fade_in=1.5, fade_out=2.0)
    ax.add_bgm("bgm_haunted",      start=217.0, end=335.0, vol=0.24, fade_in=1.2, fade_out=2.5)
    ax.add_bgm("amb_room",         start=334.0, end=395.0, vol=0.16, fade_in=1.5, fade_out=1.5)
    ax.add_bgm("bgm_horror",       start=393.0, end=496.0, vol=0.24, fade_in=1.2, fade_out=2.2)
    ax.add_bgm("amb_night_forest", start=0.0,   end=110.0, vol=0.12, fade_in=1.0, fade_out=2.0)
    ax.add_bgm("amb_night_forest", start=445.0, end=496.0, vol=0.12, fade_in=1.0, fade_out=2.0)

    # Synced Horror & Mystery SFX across all 4 acts
    for ts, sfx_name, v, md in [
        (8.6,   "whoosh",         0.50, None),
        (14.5,  "sub_drop",       0.60, None),
        (27.0,  "bgm_wind",       0.30, 4.0),
        (31.2,  "sting",          0.65, None),
        (45.5,  "riser_2s",       0.60, None),
        (49.5,  "sub_drop",       0.68, None),
        (72.5,  "thunder_rumble", 0.55, 5.0),
        (96.8,  "whoosh_deep",    0.75, None),
        (103.5, "owl",            0.40, None),
        (122.0, "sting",          0.62, None),
        (148.8, "appear",         0.55, None),
        (155.8, "pop",            0.50, None),
        (163.8, "pop",            0.50, None),
        (170.8, "pop",            0.50, None),
        (178.2, "boom",           0.85, None),
        (179.0, "heartbeat",      0.65, 4.0),
        (206.0, "floor_creak",    0.55, None),
        (214.0, "whoosh",         0.55, None),
        (217.6, "jumpscare",      0.80, None),
        (231.5, "ghost_voice",    0.40, 3.0),
        (248.5, "appear",         0.55, None),
        (291.0, "heartbeat_fast", 0.65, 5.0),
        (305.0, "riser_2s",       0.65, None),
        (309.0, "jumpscare",      0.82, None),
        (316.5, "slam",           0.75, None),
        (321.5, "thunder_rumble", 0.65, 5.0),
        (329.0, "appear",         0.55, None),
        (363.0, "sub_drop",       0.55, None),
        (397.5, "sting",          0.78, None),
        (410.5, "boom",           0.80, None),
        (427.5, "heartbeat_fast", 0.65, 4.5),
        (446.5, "whoosh_deep",    0.60, None),
        (465.5, "sting_violin",   0.70, None),
        (472.5, "braam",          0.75, None),
        (479.0, "riser_4s",       0.65, None),
        (492.0, "boom",           0.85, None),
    ]:
        ax.add_sfx(sfx_name, t=ts, vol=v, max_dur=md)

    ax.render(out_m4a, voice_path=VOICE_PATH, duck_bgm=True, loudnorm=True)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "qc"
    if mode == "qc":
        tmp_png = os.path.join(os.environ.get("TMPDIR", "/sdcard/OddInks"), "_full_qc_tmp.png")
        for s_idx, ts in enumerate(([2.0, 33.0, 157.0, 219.0], [311.0, 338.0, 449.0, 493.5])):
            sheet = Image.new("RGB", (1920, 1080))
            for idx, t in enumerate(ts):
                frame(int(t * FPS)).write_to_png(tmp_png)
                sheet.paste(Image.open(tmp_png).resize((960, 540)), ((idx % 2) * 960, (idx // 2) * 540))
            out_qc = f"/sdcard/OddInks/full_qc_{s_idx+1}.jpg"
            sheet.save(out_qc, quality=88)
            print("Saved QC:", out_qc)
        if os.path.exists(tmp_png):
            os.remove(tmp_png)
    elif mode == "chunk":
        c_idx = int(sys.argv[2])
        t_start = float(sys.argv[3])
        t_end = float(sys.argv[4])
        out_mp4 = sys.argv[5]
        i0 = int(round(t_start * FPS))
        i1 = int(round(t_end * FPS))
        p = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out_mp4
        ], stdin=subprocess.PIPE)
        for i in range(i0, i1):
            p.stdin.write(bytes(frame(i).get_data()))
        p.stdin.close(); rc = p.wait()
        if rc != 0:
            raise RuntimeError(f"Chunk {c_idx} failed: {rc}")
        print(f"Chunk {c_idx} done ({i1-i0} frames):", out_mp4)
    elif mode == "audio":
        out_m4a = sys.argv[2]
        build_audio(out_m4a)
        print("Audio mix done:", out_m4a)
