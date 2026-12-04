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
    character, CAST, EXPR, hindi_text, tag, stamp, bubble, caption, rule_banner, bigword
)
from audio_kit import AudioTimeline

FPS = 24
DUR = 52.2
VOICE_PATH = "/data/user/0/ai.antigem/files/home/.antigem/uploads/4b4b3509bc2a4562/11.mp3"
OUT_VIDEO = "/sdcard/OddInks/Kalpi_Junction_Sample.mp4"

# Add episode-specific characters using our illustrated face style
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

# ------------------------------------------------------------------
# Custom Railway Horror Sets (Cached per shot for fast mobile render)
# ------------------------------------------------------------------
def draw_tracks(c, y_top=760, vanish_x=960):
    g = cairo.LinearGradient(0, y_top, 0, H)
    g.add_color_stop_rgba(0, *hexc('121520')); g.add_color_stop_rgba(1, *hexc('07080d'))
    c.rectangle(-200, y_top, W + 400, H - y_top + 100); c.set_source(g); c.fill()
    # Sleepers
    for i in range(12):
        t = (i / 11) ** 1.45
        yy = lerp(y_top + 10, H - 15, t)
        hw = lerp(35, 380, t)
        cx = lerp(vanish_x, 960, t)
        rrect(c, cx - hw, yy, hw * 2, lerp(4, 16, t), 2); c.set_source_rgba(*hexc('221a18')); c.fill()
    # Steel rails
    for s in (-1, 1):
        c.move_to(vanish_x + s * 18, y_top)
        c.line_to(960 + s * 290, H + 20)
        stroke(c, 7, hexc('647084'))

def draw_station_sign(c, x=1360, y=370):
    rrect(c, x - 10, y + 110, 14, 300, 3); fs(c, hexc('2e2a2c'))
    rrect(c, x - 150, y, 300, 124, 8); fs(c, hexc('d9a938'), 4)
    rrect(c, x - 138, y + 12, 276, 100, 4); stroke(c, 2.5, hexc('382618'))
    hindi_text(c, "कालपी जंक्शन", x, y + 64, 34, (*LINE, 1), True, shadow=False)
    text_c(c, "KALPI JN.", x, y + 96, 20, (0.22, 0.14, 0.10), True)

def draw_forest_bg(c, mood_name='horror'):
    m = MOODS[mood_name]
    sky(c, m); stars(c, 0.75); sun(c, 1340, 210, 68, m, moon=True)
    for bx in range(-80, W + 120, 95):
        h = 260 + ((bx * 37) % 180)
        poly(c, [(bx, 770), (bx + 48, 770 - h), (bx + 96, 770)])
        c.set_source_rgba(*hexc(m['far'])); c.fill()
    for bx in range(-40, W + 120, 140):
        h = 210 + ((bx * 53) % 140)
        poly(c, [(bx, 775), (bx + 68, 775 - h), (bx + 136, 775)])
        c.set_source_rgba(*hexc(m['city'])); c.fill()
    draw_tracks(c, 760, 960)
    god_rays(c, 1340, 180, 0.55, m['light'], a=0.14, n=4)

def draw_control_room_bg(c, mood_name='noir', red_alert=False):
    m = MOODS[mood_name]
    # Dark station control room interior
    g = cairo.LinearGradient(0, 0, 0, 790)
    g.add_color_stop_rgba(0, *hexc('0a0e16')); g.add_color_stop_rgba(1, *hexc('1a2230'))
    c.rectangle(-200, 0, W + 400, 790); c.set_source(g); c.fill()
    c.rectangle(-200, 640, W + 400, 160); c.set_source_rgba(*hexc('121620')); c.fill()
    c.move_to(-200, 640); c.line_to(W + 200, 640); stroke(c, 3, hexc('090b10'))
    # Moonlit grid window on left
    rrect(c, 160, 150, 420, 340, 8); fs(c, hexc('2a303c'))
    c.save(); rrect(c, 174, 164, 392, 312, 4); c.clip()
    sky(c, MOODS['horror']); stars(c, 0.6); sun(c, 450, 240, 40, MOODS['horror'], True)
    c.restore()
    for lx in (305, 435): c.move_to(lx, 164); c.line_to(lx, 476); stroke(c, 5, hexc('1c202a'))
    c.move_to(174, 320); c.line_to(566, 320); stroke(c, 5, hexc('1c202a'))
    # Control desk & signal console on right
    rrect(c, 1180, 520, 640, 290, 10); fs(c, hexc('232834'))
    rrect(c, 1210, 545, 580, 110, 6); fs(c, hexc('161a24'))
    for i, col in enumerate(('d63232' if red_alert else '38a852', 'e8a832', 'd63232', 'd63232', '4880b8')):
        cx = 1265 + i * 115
        glow(c, cx, 595, 22, hexc(col)[:3], 0.55 if red_alert else 0.35, 3.2)
        c.new_sub_path(); c.arc(cx, 595, 11, 0, 6.3); fs(c, hexc(col), 2.2)
    # Vintage control phone / bell on wall
    rrect(c, 1180, 230, 150, 180, 10); fs(c, hexc('342620'))
    c.new_sub_path(); c.arc(1255, 210, 24, 0, 6.3); fs(c, hexc('b88b3a'), 2.6)
    # Floor
    gf = cairo.LinearGradient(0, 790, 0, H); gf.add_color_stop_rgba(0, *hexc('171922')); gf.add_color_stop_rgba(1, *hexc('090a0f'))
    c.rectangle(-200, 790, W + 400, H - 790); c.set_source(gf); c.fill()
    if red_alert:
        glow(c, W * 0.72, 420, 160, (1.0, 0.16, 0.14), 0.25, 4.5)
    god_rays(c, 360, 160, 0.45, (0.55, 0.75, 1.0), a=0.10, n=3)

def draw_burning_train(c, t, lt):
    """28-year-old burning ghost tomb train rushing down the tracks."""
    sc = lerp(0.55, 1.38, ease_out(lt / 3.5))
    c.save(); c.translate(960, 795); c.scale(sc, sc)
    fl = 0.85 + 0.15 * math.sin(t * 17)
    glow(c, 0, -240, 260 * fl, (1.0, 0.34, 0.10), 0.76, 2.8)
    # Flames rising behind & around locomotive
    for fx, fh, fw in ((-205, 250, 75), (-85, 315, 92), (45, 330, 95), (180, 260, 78)):
        h = fh * (0.9 + 0.15 * math.sin(t * 15 + fx))
        c.move_to(fx - fw, -220); c.curve_to(fx - fw*0.6, -220 - h*0.6, fx - 12, -220 - h*0.9, fx + 10*math.sin(t*11 + fx), -220 - h)
        c.curve_to(fx + 22, -220 - h*0.7, fx + fw*0.7, -220 - h*0.5, fx + fw, -220); c.close_path()
        c.set_source_rgba(*hexc('e84418', 0.88)); c.fill()
        c.move_to(fx - fw*0.55, -220); c.curve_to(fx - 10, -220 - h*0.55, fx + 5, -220 - h*0.68, fx + fw*0.55, -220); c.close_path()
        c.set_source_rgba(*hexc('ffb838', 0.92)); c.fill()
    # Trailing burning coach silhouette
    rrect(c, -255, -310, 510, 260, 20); fs(c, hexc('180c10'), 3.2)
    # Smokestack + locomotive hood
    rrect(c, -28, -395, 56, 70, 8); fs(c, hexc('140a0d'), 3.4)
    rrect(c, -185, -335, 370, 70, 22); fs(c, hexc('1e0e13'), 3.6)
    rrect(c, -215, -280, 430, 265, 24); fs(c, hexc('140b0e'), 4.2)
    # Steel front grill & buffer beam
    rrect(c, -225, -44, 450, 34, 6); fs(c, hexc('261519'), 3.2)
    for sx in (-170, 170):
        c.new_sub_path(); c.arc(sx, -27, 14, 0, 6.3); fs(c, hexc('42282a'), 2.4)
    # Blazing furnace headlight + glowing ghost cab windows
    glow(c, 0, -110, 95 * fl, (1.0, 0.65, 0.2), 0.88, 2.6)
    c.new_sub_path(); c.arc(0, -110, 42, 0, 6.3); fs(c, hexc('ffd25a'), 3.2)
    for wx in (-125, 125):
        rrect(c, wx - 46, -245, 92, 68, 8); fs(c, hexc('ff7a24'), 2.8)
    # Cowcatcher V-frame
    poly(c, [(-175, -10), (175, -10), (195, 42), (-195, 42)]); fs(c, hexc('1a0d10'), 3.0)
    for bx in range(-150, 160, 38):
        c.move_to(bx, -10); c.line_to(bx * 1.15, 42); stroke(c, 5, hexc('452529'))
    # Flying sparks
    for k in range(18):
        ex = ((k * 73 + int(t * 210)) % 520) - 260
        ey = -40 - ((k * 97 + int(t * 260)) % 340)
        c.new_sub_path(); c.arc(ex, ey, 3.2, 0, 6.3); c.set_source_rgba(*hexc('ffd670', 0.85)); c.fill()
    c.restore()

def draw_clock_214(c, t, lt):
    """ECU Wall Clock at 2:14 AM + trembling station bell."""
    cx, cy = 960, 470
    glow(c, cx, cy, 240, (0.85, 0.25, 0.22), 0.28, 2.6)
    c.new_sub_path(); c.arc(cx, cy, 235, 0, 6.3); fs(c, hexc('2c221d'), 6)
    c.new_sub_path(); c.arc(cx, cy, 205, 0, 6.3); fs(c, hexc('e8dcc2'), 4)
    for i in range(12):
        a = i * math.pi / 6 - math.pi / 2
        c.move_to(cx + 168 * math.cos(a), cy + 168 * math.sin(a))
        c.line_to(cx + 190 * math.cos(a), cy + 190 * math.sin(a))
        stroke(c, 5 if i % 3 == 0 else 2.5, LINE)
    # 2:14 hands
    a_hr = (2 + 14/60) * (math.pi / 6) - math.pi / 2
    a_min = 14 * (math.pi / 30) - math.pi / 2
    c.move_to(cx, cy); c.line_to(cx + 110 * math.cos(a_hr), cy + 110 * math.sin(a_hr)); stroke(c, 11, LINE)
    c.move_to(cx, cy); c.line_to(cx + 162 * math.cos(a_min), cy + 162 * math.sin(a_min)); stroke(c, 7, hexc('a82020'))
    c.new_sub_path(); c.arc(cx, cy, 14, 0, 6.3); fs(c, hexc('a82020'))

def draw_signal_lever_panel(c, t, lt):
    """ECU Signal Box Line 4 blinking red warning."""
    rrect(c, 540, 210, 840, 580, 18); fs(c, hexc('1d222e'), 5)
    rrect(c, 575, 245, 770, 510, 10); fs(c, hexc('131722'), 3)
    # Blinking red indicator
    on = (int(lt * 5) % 2) == 0
    if on:
        glow(c, 760, 410, 90, (1.0, 0.18, 0.14), 0.78, 3.0)
    c.new_sub_path(); c.arc(760, 410, 48, 0, 6.3); fs(c, hexc('ff3028' if on else '661614'), 4)
    text_c(c, "LINE 04", 760, 505, 36, (0.95, 0.90, 0.86))
    # Heavy lever
    rrect(c, 1070, 320, 46, 330, 8); fs(c, hexc('0a0c12'), 3)
    ang = lerp(-0.35, 0.15, clamp((lt - 1.2) / 1.5))
    c.save(); c.translate(1093, 560); c.rotate(ang)
    rrect(c, -10, -240, 20, 240, 6); fs(c, hexc('8a94a4'), 3)
    c.new_sub_path(); c.arc(0, -250, 30, 0, 6.3); fs(c, hexc('c92424'), 3.5)
    c.restore()

def draw_walkie_talkie(c, x, y, t, active=True):
    c.save(); c.translate(x, y)
    rrect(c, -4, -105, 10, 75, 3); fs(c, hexc('1e222a'), 2.4)
    rrect(c, -26, -36, 52, 92, 8); fs(c, hexc('262c38'), 2.8)
    for gy in (-14, -4, 6):
        c.move_to(-16, gy); c.line_to(16, gy); stroke(c, 2.5, hexc('12161e'))
    if active and int(t * 7) % 2 == 0:
        glow(c, 12, -24, 16, (1.0, 0.25, 0.2), 0.7, 2.5)
        c.new_sub_path(); c.arc(12, -24, 4.5, 0, 6.3); c.set_source_rgba(*hexc('ff3838')); c.fill()
        # Static wave arcs
        for r in (22, 34):
            c.new_sub_path(); c.arc(22, -16, r, -0.7, 0.7); stroke(c, 2.4, hexc('ffd25a', 0.85))
    c.restore()

# ------------------------------------------------------------------
# Shot Caching & Dynamic Render Engine
# ------------------------------------------------------------------
_BG_CACHE = {}
_FG_CACHE = {}

def cached_bg(key, draw_fn, blur_r=3.5):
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

def draw_rohan(c, t, x, y, sc, pose='idle', expr='neutral', talking=False,
               rim=None, rim_side=1, walkie=False):
    ex = expr
    if talking and int(t * 8) % 2 == 0:
        EXPR['_talk'] = dict(EXPR[expr]); EXPR['_talk']['mouth_o'] = True; ex = '_talk'
    c.save(); c.translate(x, y); c.scale(sc, sc)
    character(c, 'rohan', t, pose=pose, expr=ex, blink=((t * 1.1) % 3.4) < 0.13,
              rim=rim, rim_side=rim_side, ground_shadow=True)
    if walkie:
        draw_walkie_talkie(c, 26, -296, t, active=True)
    c.restore()

def draw_ramdeen(c, t, x, y, sc, pose='hold', expr='dread', rim=None, rim_side=1):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    character(c, 'ramdeen', t, pose=pose, expr=expr, blink=((t + 1.4) % 3.8) < 0.13,
              rim=rim, rim_side=rim_side, ground_shadow=True)
    # Warm glowing kerosene lantern in Ramdeen's front hand
    glow(c, 26, -242, 48, (1.0, 0.72, 0.28), 0.65, 3.6)
    rrect(c, 12, -260, 28, 36, 5); fs(c, hexc('ffbe4a'), 2.6)
    rrect(c, 8, -266, 36, 9, 3); fs(c, hexc('382a24'), 2.2)
    rrect(c, 8, -226, 36, 9, 3); fs(c, hexc('382a24'), 2.2)
    c.restore()

# Shot table: (t0, t1, renderer_fn)
def render_frame_content(c, t):
    # 1. 0.00 - 3.70: Wide misty forest station + Kalpi Junction sign
    if t < 3.70:
        lt = t
        bg = cached_bg('forest_horror', lambda ctx: draw_forest_bg(ctx, 'horror'), blur_r=3.2)
        c.save(); cam_transform(c, lt, 3.7, 0.8, (1.06, 1.16), (1120, H*0.48))
        c.set_source_surface(bg, 0, 0); c.paint(); draw_station_sign(c, 1360, 370); c.restore()
        fog(c, t, 820, MOODS['horror']['dust'], 0.22)
        c.set_source_surface(cached_fg('branch', 8.0), 0, 0); c.paint()
        dust(c, t, MOODS['horror']['dust']); vignette(c, 0.72)
        rule_banner(c, lt, 0.3, 3.6, "FILE 1998", "भारतीय रेलवे के पुराने सरकारी रजिस्टर", y=115)

    # 2. 3.70 - 7.50: Medium-Close Rohan at dark Kalpi Junction sign
    elif t < 7.50:
        lt = t - 3.70
        bg = cached_bg('forest_horror', lambda ctx: draw_forest_bg(ctx, 'horror'), blur_r=4.2)
        c.save(); cam_transform(c, lt, 3.8, 0.6, (1.18, 1.28), (960, H*0.40)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 3.8, 1.0, (1.28, 1.40), (880, H*0.38))
        draw_station_sign(c, 1380, 375)
        draw_rohan(c, t, 860, 1080, 1.48, pose='idle', expr='intense', rim=hexc('4cc9f0', 0.88), rim_side=1)
        c.restore()
        fog(c, t, 860, MOODS['horror']['dust'], 0.24)
        dust(c, t, MOODS['horror']['dust']); vignette(c, 0.72)
        tag(c, lt, 0.35, 430, 270, "कालपी जंक्शन", "निषिद्ध स्टेशन", rot=-0.03)

    # 3. 7.50 - 11.20: ECU Clock 2:14 AM + Control Room Ringing
    elif t < 11.20:
        lt = t - 7.50
        bg = cached_bg('ctrl_noir', lambda ctx: draw_control_room_bg(ctx, 'noir', False), blur_r=5.0)
        shk = shake_offset(t, amp=9.0, freq=30.0) if lt > 1.8 else (0, 0, 0)
        c.save(); cam_transform(c, lt, 3.7, 0.7, (1.0, 1.08), (960, 470), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 3.7, 1.0, (1.05, 1.18), (960, 470), shake=shk)
        draw_clock_214(c, t, lt)
        c.restore()
        dust(c, t, MOODS['noir']['dust']); vignette(c, 0.75)
        bigword(c, lt, 0.4, 960, 825, "02:14 AM", 88, hexc('ff5248'), rot=-0.02)

    # 4. 11.20 - 15.30: Medium-Close Rohan inside Control Room
    elif t < 15.30:
        lt = t - 11.20
        bg = cached_bg('ctrl_noir', lambda ctx: draw_control_room_bg(ctx, 'noir', False), blur_r=4.2)
        c.save(); cam_transform(c, lt, 4.1, 0.6, (1.05, 1.14), (840, H*0.42)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 4.1, 1.0, (1.35, 1.48), (840, H*0.38))
        draw_rohan(c, t, 840, 1085, 1.50, pose='think', expr='think', talking=True, rim=hexc('ffb44c', 0.85), rim_side=1)
        c.restore()
        c.set_source_surface(cached_fg('table', 7.5), 0, 0); c.paint()
        dust(c, t, MOODS['noir']['dust']); vignette(c, 0.70)
        tag(c, lt, 0.3, 1420, 310, "ROHAN", "Station Master", rot=0.04)

    # 5. 15.30 - 18.60: Close-Up Rohan Whispering ("लेकिन उस रात पटरी पर कोई इंजन नहीं...")
    elif t < 18.60:
        lt = t - 15.30
        bg = cached_bg('ctrl_noir', lambda ctx: draw_control_room_bg(ctx, 'noir', False), blur_r=6.0)
        c.save(); cam_transform(c, lt, 3.3, 0.5, (1.1, 1.18), (960, H*0.34)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 3.3, 1.0, (1.85, 2.08), (960, H*0.32))
        draw_rohan(c, t, 960, 1180, 1.55, pose='idle', expr='dread', talking=True, rim=hexc('4cc9f0', 0.90), rim_side=-1)
        c.restore()
        c.set_source_surface(cached_fg('doorframe', 8.5), 0, 0); c.paint()
        dust(c, t, MOODS['horror']['dust']); vignette(c, 0.78)
        caption(c, lt, 0.2, 3.2, "कोई इंजन नहीं...", y=940, size=44, col=(1, 0.92, 0.86))

    # 6. 18.60 - 22.10: Zoom-Out Reveal + Flash — Burning 28-Year-Old Tomb Train!
    elif t < 22.10:
        lt = t - 18.60
        bg = cached_bg('crimson_track', lambda ctx: draw_forest_bg(ctx, 'crimson'), blur_r=3.0)
        shk = shake_offset(t, amp=13.0, freq=26.0, decay=1.2, t0=19.2)
        c.save(); cam_transform(c, lt, 3.5, 0.7, (1.35, 1.05), (960, H*0.52), shake=shk, zoom_ease=ease_out)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 3.5, 1.0, (1.28, 1.04), (960, H*0.52), shake=shk, zoom_ease=ease_out)
        draw_burning_train(c, t, lt)
        c.restore()
        fog(c, t, 840, MOODS['crimson']['dust'], 0.25)
        dust(c, t, MOODS['crimson']['dust']); vignette(c, 0.72)
        flash(c, t, 19.35, dur=0.35, col=(1.0, 0.75, 0.45))
        stamp(c, lt, 0.7, 1480, 230, "28 SAL PURANI KABR", rot=0.06, col=(0.86, 0.16, 0.12, 1), size=30)

    # 7. 22.10 - 26.80: Medium-Close Rohan with Walkie-Talkie Static
    elif t < 26.80:
        lt = t - 22.10
        bg = cached_bg('ctrl_red', lambda ctx: draw_control_room_bg(ctx, 'crimson', True), blur_r=4.8)
        shk = shake_offset(t, amp=5.5, freq=28.0)
        c.save(); cam_transform(c, lt, 4.7, 0.6, (1.05, 1.15), (900, H*0.40), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 4.7, 1.0, (1.42, 1.56), (900, H*0.36), shake=shk)
        draw_rohan(c, t, 840, 1085, 1.52, pose='hold', expr='shock', rim=hexc('ff4438', 0.90), rim_side=1, walkie=True)
        c.restore()
        dust(c, t, MOODS['crimson']['dust']); vignette(c, 0.75)
        bubble(c, lt, 0.15, 4.5, 1340, 275, "कालपी जंक्शन... कोई सुन रहा है?!", tip=(-260, 110), size=30, maxw=460, rot=0.02)

    # 8. 26.80 - 30.80: ECU Signal Panel Line 4 + Danger Alert
    elif t < 30.80:
        lt = t - 26.80
        bg = cached_bg('ctrl_red', lambda ctx: draw_control_room_bg(ctx, 'crimson', True), blur_r=5.5)
        shk = shake_offset(t, amp=8.0, freq=26.0)
        c.save(); cam_transform(c, lt, 4.0, 0.6, (1.05, 1.15), (960, 500), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 4.0, 1.0, (1.12, 1.24), (960, 500), shake=shk)
        draw_signal_lever_panel(c, t, lt)
        c.restore()
        dust(c, t, MOODS['crimson']['dust']); vignette(c, 0.75)
        rule_banner(c, lt, 0.2, 3.8, "ALERT", "लाइन नंबर 4 का सिग्नल डाउन करो!", y=115)

    # 9. 30.80 - 35.00: Tight Close-Up Fear / Panic ("ब्रेक फेल हो चुके हैं... ट्रेन रुक नहीं रही!")
    elif t < 35.00:
        lt = t - 30.80
        bg = cached_bg('ctrl_red', lambda ctx: draw_control_room_bg(ctx, 'crimson', True), blur_r=6.0)
        shk = shake_offset(t, amp=10.5, freq=32.0)
        c.save(); cam_transform(c, lt, 4.2, 0.6, (1.1, 1.2), (960, H*0.32), shake=shk); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 4.2, 1.0, (1.95, 2.18), (960, H*0.30), shake=shk)
        draw_rohan(c, t, 960, 1185, 1.56, pose='guard', expr='fear', rim=hexc('ff3838', 0.92), rim_side=1)
        c.restore()
        c.set_source_surface(cached_fg('bars', 8.0), 0, 0); c.paint()
        dust(c, t, MOODS['crimson']['dust']); vignette(c, 0.80)
        flash(c, t, 30.9, dur=0.25, col=(1.0, 0.35, 0.30))
        caption(c, lt, 0.2, 4.0, "ब्रेक फेल हो चुके हैं... ट्रेन रुक नहीं रही!", y=940, size=42, col=(1, 0.88, 0.84))

    # 10. 35.00 - 39.20: Medium Rohan at Forest Station (Posting Day 3)
    elif t < 39.20:
        lt = t - 35.00
        bg = cached_bg('mystic_station', lambda ctx: draw_forest_bg(ctx, 'mystic'), blur_r=3.8)
        c.save(); cam_transform(c, lt, 4.2, 0.6, (1.05, 1.14), (820, H*0.42)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 4.2, 1.0, (1.36, 1.48), (820, H*0.40))
        draw_station_sign(c, 1380, 380)
        draw_rohan(c, t, 780, 1075, 1.50, pose='idle', expr='worried', talking=True, rim=hexc('56d8c8', 0.85), rim_side=1)
        c.restore()
        fog(c, t, 850, MOODS['mystic']['dust'], 0.22)
        dust(c, t, MOODS['mystic']['dust']); vignette(c, 0.68)
        tag(c, lt, 0.3, 400, 260, "DAY 3", "कालपी जंक्शन पोस्टिंग", rot=-0.03)

    # 11a. 39.20 - 42.50: Dense Forest Station Tracks
    elif t < 42.50:
        lt = t - 39.20
        bg = cached_bg('mystic_nosign', lambda ctx: draw_forest_bg(ctx, 'mystic'), blur_r=2.5)
        c.save(); cam_transform(c, lt, 3.3, 0.8, (1.08, 1.20), (960, H*0.50)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        fog(c, t, 810, MOODS['mystic']['dust'], 0.28)
        c.set_source_surface(cached_fg('branch', 8.0), 0, 0); c.paint()
        dust(c, t, MOODS['mystic']['dust']); vignette(c, 0.72)

    # 11b. 42.50 - 45.80: Medium-Close Rohan Looking Down Empty Tracks
    elif t < 45.80:
        lt = t - 42.50
        bg = cached_bg('mystic_station', lambda ctx: draw_forest_bg(ctx, 'mystic'), blur_r=4.5)
        c.save(); cam_transform(c, lt, 3.3, 0.6, (1.12, 1.22), (820, H*0.40)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 3.3, 1.0, (1.50, 1.65), (820, H*0.36))
        draw_rohan(c, t, 820, 1085, 1.52, pose='cross', expr='think', talking=True, rim=hexc('56d8c8', 0.85), rim_side=1)
        c.restore()
        dust(c, t, MOODS['mystic']['dust']); vignette(c, 0.70)
        stamp(c, lt, 0.3, 1440, 290, "ONLY 2 TRAINS / DAY", rot=-0.04, col=(0.24, 0.56, 0.54, 1), size=26)

    # 12a. 45.80 - 49.00: Medium-Close Rohan & Ramdeen Kaka Together
    elif t < 49.00:
        lt = t - 45.80
        bg = cached_bg('mystic_nosign', lambda ctx: draw_forest_bg(ctx, 'mystic'), blur_r=4.6)
        c.save(); cam_transform(c, lt, 3.2, 0.6, (1.08, 1.18), (960, H*0.42)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 3.2, 1.0, (1.35, 1.48), (960, H*0.38))
        draw_rohan(c, t, 730, 1080, 1.48, pose='idle', expr='worried', talking=True, rim=hexc('56d8c8', 0.80), rim_side=-1)
        draw_ramdeen(c, t, 1170, 1080, 1.46, pose='hold', expr='dread', rim=hexc('ffb44c', 0.88), rim_side=1)
        c.restore()
        fog(c, t, 860, MOODS['mystic']['dust'], 0.22)
        dust(c, t, MOODS['mystic']['dust']); vignette(c, 0.72)

    # 12b. 49.00 - 52.20: Close-Up Ramdeen Kaka ("रामदीन काका") + Eerie Cliffhanger
    else:
        lt = t - 49.00
        bg = cached_bg('mystic_nosign', lambda ctx: draw_forest_bg(ctx, 'mystic'), blur_r=6.0)
        c.save(); cam_transform(c, lt, 3.2, 0.6, (1.15, 1.24), (960, H*0.34)); c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, lt, 3.2, 1.0, (1.92, 2.15), (960, H*0.32))
        draw_ramdeen(c, t, 960, 1175, 1.54, pose='hold', expr='intense', rim=hexc('ffb44c', 0.90), rim_side=1)
        c.restore()
        c.set_source_surface(cached_fg('pillar', 8.5), 0, 0); c.paint()
        dust(c, t, MOODS['mystic']['dust']); vignette(c, 0.78)
        tag(c, lt, 0.35, 1410, 380, "रामदीन काका", "पॉइंट्समैन", rot=0.03)

# Cut boundaries for quick 0.2s dark dip transitions
CUTS = [0.0, 3.70, 7.50, 11.20, 15.30, 18.60, 22.10, 26.80, 30.80, 35.00, 39.20, 42.50, 45.80, 49.00, DUR]

def frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    render_frame_content(c, t)
    # Crisp 0.18s cut dip + opening/closing fade
    f = 0.0
    for ct in CUTS[1:-1]:
        d = abs(t - ct)
        if d < 0.14:
            f = max(f, 1.0 - ease(d / 0.14))
    if t < 0.45:
        f = max(f, 1.0 - ease(t / 0.45))
    if t > DUR - 0.65:
        f = max(f, ease((t - (DUR - 0.65)) / 0.65))
    if f > 0:
        c.set_source_rgba(0, 0, 0, f); c.paint()
    return surf

def build_audio(out_m4a):
    ax = AudioTimeline(dur=DUR)
    # Dark Horror BGM + Night Forest Ambience
    ax.add_bgm("bgm_horror", start=0.0, end=22.0, vol=0.22, fade_in=1.0, fade_out=1.5)
    ax.add_bgm("bgm_scary_loop", start=21.5, end=35.5, vol=0.25, fade_in=0.8, fade_out=1.2)
    ax.add_bgm("bgm_haunted", start=35.0, end=DUR, vol=0.22, fade_in=1.0, fade_out=1.8)
    ax.add_bgm("amb_night_forest", start=0.0, end=DUR, vol=0.14, fade_in=1.0, fade_out=1.5)

    # Synced Horror & Cutout SFX
    ax.add_sfx("owl", t=1.1, vol=0.45)
    ax.add_sfx("whoosh_deep", t=3.55, vol=0.60)
    ax.add_sfx("sub_drop", t=4.10, vol=0.65)
    ax.add_sfx("clock_tick", t=7.55, vol=0.60, max_dur=3.5)
    ax.add_sfx("bell_toll", t=9.20, vol=0.60, max_dur=3.0)
    ax.add_sfx("whoosh", t=11.05, vol=0.55)
    ax.add_sfx("riser_2s", t=15.40, vol=0.65)
    ax.add_sfx("heartbeat", t=16.10, vol=0.70, max_dur=2.4)
    ax.add_sfx("boom", t=19.35, vol=0.85)
    ax.add_sfx("thunder", t=19.65, vol=0.65, max_dur=3.0)
    ax.add_sfx("heartbeat_fast", t=23.20, vol=0.65, max_dur=3.2)
    ax.add_sfx("sting", t=27.00, vol=0.72)
    ax.add_sfx("jumpscare", t=30.85, vol=0.78)
    ax.add_sfx("whoosh", t=34.90, vol=0.55)
    ax.add_sfx("owl", t=42.80, vol=0.45)
    ax.add_sfx("riser_2s", t=49.10, vol=0.65)
    ax.add_sfx("sting", t=50.60, vol=0.75)

    ax.render(out_m4a, voice_path=VOICE_PATH, duck_bgm=True, loudnorm=True)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "qc"
    if mode == "qc":
        ts = [2.2, 13.0, 20.1, 50.6]
        sheet = Image.new("RGB", (1920, 1080))
        tmp_png = os.path.join(os.environ.get("TMPDIR", "/sdcard/OddInks"), "_kalpi_qc_tmp.png")
        for idx, t in enumerate(ts):
            frame(int(t * FPS)).write_to_png(tmp_png)
            sheet.paste(Image.open(tmp_png).resize((960, 540)), ((idx % 2) * 960, (idx // 2) * 540))
        if os.path.exists(tmp_png):
            os.remove(tmp_png)
        qc_path = "/sdcard/OddInks/kalpi_qc.jpg"
        sheet.save(qc_path, quality=88)
        print("QC saved:", qc_path)
    elif mode == "full":
        tmp_dir = os.environ.get("TMPDIR", "/sdcard/OddInks")
        vid_only = os.path.join(tmp_dir, "_kalpi_video.mp4")
        aud_only = os.path.join(tmp_dir, "_kalpi_audio.m4a")
        total_frames = int(DUR * FPS)
        p = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", vid_only
        ], stdin=subprocess.PIPE)
        for i in range(total_frames):
            p.stdin.write(bytes(frame(i).get_data()))
        p.stdin.close(); rc = p.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg video encode failed: {rc}")
        print("Video stream encoded, building audio mix...")
        build_audio(aud_only)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", vid_only, "-i", aud_only,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT_VIDEO
        ], check=True)
        for f in (vid_only, aud_only):
            if os.path.exists(f): os.remove(f)
        print("Final video saved:", OUT_VIDEO)
