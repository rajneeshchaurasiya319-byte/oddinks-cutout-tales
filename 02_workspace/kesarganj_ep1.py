"""Kesarganj Ep1 (55.82s) — Built with 01_master_skill/style_engine.md + 4-Module Engine.
Supports CLI modes:
  preflight                     -> Run 100%-frame Logic, Framing, UI & Continuity Gate
  chunk <idx> <t0> <t1> <out>   -> Render MP4 chunk for 20-runner GitHub Actions
  audio <out_m4a>               -> Layer synced procedural SFX + master to -14 LUFS
"""
import math
import os
import subprocess
import sys
import wave
import cairo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
SKILL_SCRIPTS = os.path.join(REPO_ROOT, "skill_scripts")
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

from modules.core import W, H, LINE, hexc, clamp, ease, lerp, rrect, poly, stroke, fs, brush_shade, text_c
from modules.look import CAST, EXPR, character, glow, god_rays, dust, fog, vignette, draw_hand_5finger, soft_rim_layer
from modules.world import sky, stars, sun, subtitle_clean
from modules.camera import blur_layer, cam_transform, shake_offset, MAX_SHAKE_AMP
from modules.logic import hand_world_pos
from indian_sets import set_haveli, draw_diya, draw_marigold_garland, draw_arch
from checkers import check_ui, check_logic, check_framing, check_sequence_continuity, PreRenderGateError

FPS = 24
DUR = 55.82
VOICE_MP3 = os.path.join(HERE, "assets", "dellooaoao.mp3")

# Master Skill Palette Constants (00_reference/reference_params.json)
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

CAST["nikhil"] = dict(
    skin='b', hair='layered', face_style='illustrated',
    hair_col=hexc('14151A'), shirt=hexc('8E282A'),
    pants=hexc('222D3D'), shoes=hexc('3B404A'), stubble=False
)
CAST["dad_k"] = dict(
    skin='b', hair='short', face_style='illustrated',
    hair_col=hexc('1C1A19'), shirt=hexc('C8C2B8'),
    pants=hexc('2E2B28'), shoes=hexc('26201E'), mustache=True, stubble=True
)
CAST["meera_k"] = dict(
    skin='a', hair='bun', face_style='illustrated',
    hair_col=hexc('141312'), shirt=hexc('C48428'), saree=hexc('1E5A5E'),
    gold=hexc('D6A63A'), pants=hexc('1E5A5E'), shoes=hexc('3A2820'),
    female=True, bindi=True, sindoor=True, jhumka=True, mole=True
)
CAST["chutki"] = dict(
    skin='a', hair='long', face_style='illustrated',
    hair_col=hexc('141312'), shirt=hexc('C86A78'), dress=True,
    pants=hexc('8C3D4A'), shoes=hexc('2A2020'), female=True, chibi=True
)

_CACHE = {}


def cached_surf(key, fn, blur_r=0.0):
    if key not in _CACHE:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(s)
        if blur_r > 0:
            blur_layer(ctx, fn, radius=blur_r, scale_down=2)
        else:
            fn(ctx)
        _CACHE[key] = s
    return _CACHE[key]


def draw_clock_scene(c, t):
    c.set_source_rgba(*hexc('0D1117')); c.paint()
    glow(c, W * 0.5, H * 0.5, 280, PAL['cool_moon'][:3], 0.35, 2.2)
    cx, cy, R = W * 0.5, H * 0.5, 290.0
    c.new_sub_path(); c.arc(cx, cy, R + 40, 0, 6.3); fs(c, hexc('632220'), 4.0)
    g_dial = cairo.LinearGradient(cx - R, cy - R, cx + R, cy + R)
    g_dial.add_color_stop_rgba(0, *hexc('B8B0A6')); g_dial.add_color_stop_rgba(1, *hexc('8C847C'))
    c.new_sub_path(); c.arc(cx, cy, R, 0, 6.3); c.set_source(g_dial); c.fill_preserve(); stroke(c, 3.5, PAL['shadow'])
    for k in range(60):
        ang = k * math.pi / 30.0 - math.pi / 2.0
        r_in = R - (25 if k % 5 == 0 else 14)
        c.move_to(cx + r_in * math.cos(ang), cy + r_in * math.sin(ang))
        c.line_to(cx + (R - 6) * math.cos(ang), cy + (R - 6) * math.sin(ang))
        stroke(c, 3.6 if k % 5 == 0 else 1.8, PAL['shadow'])
    for n in range(1, 13):
        ang = n * math.pi / 6.0 - math.pi / 2.0
        text_c(c, str(n), cx + (R - 56) * math.cos(ang), cy + (R - 56) * math.sin(ang) + 12, 36, PAL['shadow'], True)
    text_c(c, "SAMAY", cx, cy - 86, 22, hexc('26201E'), True)
    text_c(c, "QUARTZ", cx, cy + 108, 16, hexc('3A322E'), False)
    for ang, ln, w_h, col in (
        ((3.17 * math.pi / 6.0) - math.pi / 2.0, 150, 11, '181514'),
        ((10.0 * math.pi / 30.0) - math.pi / 2.0, 220, 8, '181514'),
        (((7.0 + t) * math.pi / 30.0) - math.pi / 2.0, 240, 3.2, '9E2220')
    ):
        c.move_to(cx - 26 * math.cos(ang), cy - 26 * math.sin(ang))
        c.line_to(cx + ln * math.cos(ang), cy + ln * math.sin(ang)); stroke(c, w_h, hexc(col))
    c.new_sub_path(); c.arc(cx, cy, 10, 0, 6.3); fs(c, hexc('A88A38'), 2.0)

    def _bars(ctx):
        for bx in (420, 740, 1060):
            poly(ctx, [(bx, -40), (bx + 135, -40), (bx + 490, H + 40), (bx + 355, H + 40)])
            ctx.set_source_rgba(0.24, 0.31, 0.42, 0.24); ctx.fill()
    blur_layer(c, _bars, radius=18.0, scale_down=4)


def draw_courtyard_bg(c, dusk=False):
    set_haveli(c, 0.0, mood='haveli_dusk' if dusk else 'horror', festive=False, diyas=True)


def draw_bedroom_bg(c):
    gw = cairo.LinearGradient(0, 0, W, 720)
    gw.add_color_stop_rgba(0, *hexc('212B3B')); gw.add_color_stop_rgba(1, *hexc('141922'))
    c.rectangle(-200, -100, W + 400, 820); c.set_source(gw); c.fill()
    # Window on left with moonlight shaft
    rrect(c, 160, 130, 340, 300, 6); fs(c, hexc('26303D'), 3.0)
    rrect(c, 174, 144, 312, 272, 3); fs(c, PAL['cool_moon'], 2.0)
    god_rays(c, 320, 140, 0.45, hexc('4A6580')[:3], a=0.22, n=3)
    # Wall clock & portrait
    c.new_sub_path(); c.arc(820, 185, 52, 0, 6.3); fs(c, hexc('2E2622'), 3.0)
    c.new_sub_path(); c.arc(820, 185, 44, 0, 6.3); fs(c, hexc('8E8A82'), 2.0)
    rrect(c, 1040, 150, 130, 160, 4); fs(c, hexc('3A2C22'), 3.0)
    # Bed headboard + floor
    rrect(c, 320, 490, 1280, 320, 14); fs(c, hexc('241A15'), 3.0)
    c.rectangle(-200, 740, W + 400, 460); c.set_source_rgba(*PAL['shadow']); c.fill()


def draw_patchwork_quilt(c):
    """Colorful patchwork blanket across bottom of family bed + corner diya."""
    cols = ('243648', '5E2224', '2A4234', '7A5A28', '3C283C')
    y0 = 670
    rrect(c, 180, y0, 1560, 450, 28); c.set_source_rgba(*hexc('1A181C')); c.fill()
    c.save(); rrect(c, 180, y0, 1560, 450, 28); c.clip()
    for row in range(4):
        for col_i in range(13):
            px, py = 180 + col_i * 124, y0 + row * 112
            c.rectangle(px, py, 122, 110)
            c.set_source_rgba(*hexc(cols[(row * 5 + col_i) % len(cols)], 0.92)); c.fill()
            c.rectangle(px, py, 122, 110); stroke(c, 1.5, hexc('141214', 0.6))
    c.restore()
    rrect(c, 180, y0, 1560, 450, 28); stroke(c, 3.5, PAL['shadow'])
    draw_diya(c, 1690, 960, 0.5, 1.4)


def draw_jhaadu_prop(c, t, red_thread=True, sc=1.0):
    c.save(); c.scale(sc, sc)
    brush_shade(c, lambda: rrect(c, -12, -40, 24, 95, 8), hexc('9E3228'), hexc('631C16'), w_tl=1.4, w_br=3.2)
    if red_thread:
        for ty in (-18, -6, 6, 18):
            c.move_to(-13, ty); c.line_to(13, ty + 6); stroke(c, 3.2, hexc('C92222'))
    def _sg():
        g = cairo.LinearGradient(-35, 50, 40, 235)
        g.add_color_stop_rgba(0, *hexc('C29D54')); g.add_color_stop_rgba(1, *hexc('8C6B32'))
        return g
    brush_shade(c, lambda: poly(c, [(-13, 50), (13, 50), (54, 235), (-50, 235)]),
                hexc('C29D54'), hexc('8C6B32'), grad_fn=_sg, w_tl=1.4, w_br=3.4)
    for sx in range(-36, 40, 10):
        c.move_to(sx * 0.25, 56); c.line_to(sx, 232); stroke(c, 1.2, hexc('6B5022', 0.6))
    c.restore()


def draw_dadaji_portrait(c, t):
    c.set_source_rgba(*hexc('14161D')); c.paint()
    glow(c, W * 0.5, 760, 180, PAL['warm_halo'][:3], 0.45, 2.8)
    rrect(c, 700, 130, 520, 620, 10); fs(c, hexc('3E281C'), 4.0)
    rrect(c, 725, 155, 470, 570, 4); fs(c, hexc('8E867E'), 2.5)
    c.save(); rrect(c, 725, 155, 470, 570, 4); c.clip()
    c.save(); c.translate(960, 820); c.scale(1.25, 1.25)
    character(c, 'pandit', t, pose='idle', expr='neutral', brush_style=True)
    c.restore()
    c.rectangle(725, 155, 470, 570); c.set_source_rgba(0.18, 0.14, 0.12, 0.35); c.fill()
    c.restore()
    draw_marigold_garland(c, 730, 170, 960, 620, sag=35, n=12)
    draw_marigold_garland(c, 960, 620, 1190, 170, sag=-35, n=12)
    rrect(c, 650, 770, 620, 26, 4); fs(c, hexc('3E281C'), 3.0)
    draw_diya(c, 960, 768, t, 1.35)


# Shot timeline (18 dynamic cuts across 55.82s, all <= 3.5s, 2-3 word clean subtitles at 85% Y)
SHOTS = [
    (0.00, 3.20,  'clock',     (1.00, 1.08), (960, 540),  "रात के 3:10"),
    (3.20, 6.20,  'sil_sweep', (1.00, 1.07), (960, 540),  "सर, सर, सर"),
    (6.20, 9.40,  'family_w',  (1.00, 1.06), (960, 500),  "हम पांचों साथ"),
    (9.40, 12.60, 'family_c',  (1.18, 1.28), (1260, 450), "एक ही कमरे"),
    (12.60, 16.00,'jhaadu_cu', (1.05, 1.15), (960, 540),  "लाल धागे से"),
    (16.00, 19.20,'nikhil_cu', (1.00, 1.08), (960, 410),  "बाहर कौन था?"),
    (19.20, 22.40,'nikhil_m',  (1.02, 1.08), (920, 480),  "मेरा नाम निखिल"),
    (22.40, 25.80,'dusk_sweep',(1.00, 1.06), (860, 540),  "एक छोटी गलती"),
    (25.80, 29.20,'dadi_warn', (1.00, 1.08), (960, 430),  "सूरज ढलने बाद"),
    (29.20, 32.60,'dadi_cu',   (1.12, 1.22), (960, 400),  "झाड़ू मत लगाना"),
    (32.60, 35.80,'nikhil_guilt',(1.04, 1.12),(960, 430), "मैंने लगा दी"),
    (35.80, 39.20,'dadaji',    (1.00, 1.07), (960, 460),  "दादाजी के बाद"),
    (39.20, 42.60,'kesarganj', (1.00, 1.08), (960, 520),  "केसरगंज आ गए"),
    (42.60, 46.00,'haveli_m',  (1.04, 1.12), (960, 520),  "दादी का घर"),
    (46.00, 49.40,'haveli_a',  (1.08, 1.16), (860, 560),  "बड़ा सा आंगन"),
    (49.40, 52.60,'sil_sweep', (1.06, 1.14), (960, 520),  "कोने में कोई"),
    (52.60, 55.82,'nikhil_end',(1.05, 1.14), (960, 410),  "रात के 3:10"),
]


def eval_shot_state(t):
    s = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    t0, t1, mode, zm, foc, sub_txt = s
    dur = max(0.1, t1 - t0)
    u = ease(clamp((t - t0) / dur))
    zoom = lerp(zm[0], zm[1], u)
    shk = shake_offset(t, amp=0.9, freq=16.0, max_amp=MAX_SHAKE_AMP)

    # Checkers metadata
    chars = []
    if mode == 'nikhil_m':
        chars = [{'name': 'nikhil', 'x': 920.0, 'y': 920.0, 'scale': 1.15, 'pose': 'idle', 'allow_head_crop': False}]
    elif mode in ('nikhil_cu', 'nikhil_guilt', 'nikhil_end'):
        chars = [{'name': 'nikhil', 'x': 960.0, 'y': 1680.0, 'scale': 2.75, 'pose': 'idle', 'allow_head_crop': False, 'allow_below_floor': True}]
    elif mode in ('dadi_warn', 'dadi_cu'):
        sc = 1.65 if mode == 'dadi_warn' else 2.55
        yy = 1120.0 if mode == 'dadi_warn' else 1580.0
        chars = [{'name': 'dadi', 'x': 960.0, 'y': yy, 'scale': sc, 'pose': 'point', 'allow_head_crop': False, 'allow_below_floor': True}]
    elif mode == 'family_w':
        for nm, xx in (('dad_k', 510), ('meera_k', 720), ('dadi', 940), ('chutki', 1140), ('nikhil', 1390)):
            chars.append({'name': nm, 'x': float(xx), 'y': 1020.0, 'scale': 1.15, 'pose': 'idle', 'allow_head_crop': False})

    overlays = [{
        'kind': 'subtitle_clean',
        'text': sub_txt,
        'y_frac': 0.85,
        'box': (720, int(H * 0.85) - 42, 1200, int(H * 0.85) + 18),
    }]

    return {
        'id': f"{mode}_{t:.2f}",
        'shot_id': mode,
        't': t,
        'mode': mode,
        't0': t0, 't1': t1,
        'floor_y': 1035.0,
        'room_bounds': (60.0, W - 60.0),
        'camera': {'zoom': zoom, 'focus': foc, 'shake': shk},
        'characters': chars,
        'overlays': overlays,
        'sub_txt': sub_txt,
    }


def render_frame(i):
    t = i / FPS
    st = eval_shot_state(t)
    mode = st['mode']
    cam = st['camera']
    zoom, foc, shk = cam['zoom'], cam['focus'], cam['shake']

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)

    if mode == 'clock':
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        draw_clock_scene(c, t); c.restore()
    elif mode == 'sil_sweep':
        bg = cached_surf('court_dark', lambda ctx: draw_courtyard_bg(ctx, dusk=False), blur_r=5.5)
        c.save(); cam_transform(c, 0, 1, 0.75, (zoom, zoom), foc, 0.0, shk)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        c.save(); c.translate(940 + math.sin(t * 4.5) * 18, 860); c.scale(0.92, 0.92)
        character(c, 'nikhil', t, pose='hold', expr='neutral', brush_style=True)
        c.restore()
        c.save(); c.translate(880 + math.sin(t * 4.5) * 35, 670); c.rotate(math.sin(t * 4.5) * 0.22)
        draw_jhaadu_prop(c, t, red_thread=False, sc=1.05); c.restore()
        c.restore()
    elif mode in ('family_w', 'family_c'):
        bg = cached_surf('bed_bg', draw_bedroom_bg, blur_r=4.5)
        c.save(); cam_transform(c, 0, 1, 0.75, (zoom, zoom), foc, 0.0, shk)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        for nm, xx, ps, ex in (
            ('dad_k', 510, 'idle', 'worried'), ('meera_k', 720, 'guard', 'fear'),
            ('dadi', 940, 'namaste', 'dread'), ('chutki', 1140, 'idle', 'fear'),
            ('nikhil', 1390, 'hold', 'shock')
        ):
            c.save(); c.translate(xx, 1020); c.scale(1.15, 1.15)
            character(c, nm, t, pose=ps, expr=ex, rim=hexc('4A6580'), rim_side=-1, brush_style=True, soft_rim=True)
            c.restore()
        draw_patchwork_quilt(c)
        c.restore()
    elif mode == 'jhaadu_cu':
        bg = cached_surf('bed_bg', draw_bedroom_bg, blur_r=6.5)
        c.save(); cam_transform(c, 0, 1, 0.7, (zoom, zoom), foc, 0.0, shk)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        c.save(); c.translate(960, 520); c.rotate(-0.18)
        draw_jhaadu_prop(c, t, red_thread=True, sc=2.05)
        draw_hand_5finger(c, 0, -2, rot=0.0, skin=PAL['skin_lit'], scale=2.9, grip=True, w_tl=1.5, w_br=3.5)
        c.restore(); c.restore()
    elif mode in ('nikhil_cu', 'nikhil_guilt', 'nikhil_end', 'nikhil_m'):
        bg = cached_surf('bed_bg', draw_bedroom_bg, blur_r=5.5)
        c.save(); cam_transform(c, 0, 1, 0.72, (zoom, zoom), foc, 0.0, shk)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        ch = st['characters'][0]
        ex = 'shock' if mode in ('nikhil_cu', 'nikhil_end') else ('sad' if mode == 'nikhil_guilt' else 'neutral')
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        c.save(); c.translate(ch['x'], ch['y']); c.scale(ch['scale'], ch['scale'])
        character(c, 'nikhil', t, pose=ch['pose'], expr=ex, rim=hexc('4A6580'), rim_side=-1, brush_style=True, soft_rim=True)
        c.restore(); c.restore()
    elif mode == 'dusk_sweep':
        bg = cached_surf('court_dusk', lambda ctx: draw_courtyard_bg(ctx, dusk=True), blur_r=4.5)
        c.save(); cam_transform(c, 0, 1, 0.75, (zoom, zoom), foc, 0.0, shk)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        c.save(); c.translate(900, 860); c.scale(0.95, 0.95)
        character(c, 'nikhil', t, pose='hold', expr='neutral', rim=hexc('D98A36'), rim_side=1, brush_style=True, soft_rim=True)
        c.restore()
        c.save(); c.translate(920 + math.sin(t * 5.0) * 30, 680); c.rotate(math.sin(t * 5.0) * 0.2)
        draw_jhaadu_prop(c, t, red_thread=True, sc=1.0); c.restore()
        c.restore()
    elif mode in ('dadi_warn', 'dadi_cu'):
        bg = cached_surf('court_dusk', lambda ctx: draw_courtyard_bg(ctx, dusk=True), blur_r=5.5)
        c.save(); cam_transform(c, 0, 1, 0.72, (zoom, zoom), foc, 0.0, shk)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()
        ch = st['characters'][0]
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        c.save(); c.translate(ch['x'], ch['y']); c.scale(ch['scale'], ch['scale'])
        character(c, 'dadi', t, pose='point', expr='intense', rim=hexc('D98A36'), rim_side=1, brush_style=True, soft_rim=True)
        c.restore(); c.restore()
    elif mode == 'dadaji':
        c.save(); cam_transform(c, 0, 1, 1.0, (zoom, zoom), foc, 0.0, shk)
        draw_dadaji_portrait(c, t); c.restore()
    else:  # kesarganj, haveli_m, haveli_a
        bg = cached_surf('court_dusk', lambda ctx: draw_courtyard_bg(ctx, dusk=True), blur_r=3.2)
        c.save(); cam_transform(c, 0, 1, 0.85, (zoom, zoom), foc, 0.0, shk)
        c.set_source_surface(bg, 0, 0); c.paint(); c.restore()

    dust(c, t, (0.76, 0.78, 0.84))
    vignette(c, 0.38)
    subtitle_clean(c, t, st['t0'] + 0.15, st['t1'] - 0.15, st['sub_txt'], y_frac=0.85, size=44)
    surf.flush()
    return surf


def run_preflight():
    total = int(round(DUR * FPS))
    specs, errs = [], []
    for i in range(total):
        sp = eval_shot_state(i / FPS)
        specs.append(sp)
        errs.extend(check_ui(sp))
        errs.extend(check_logic(sp))
        errs.extend(check_framing(sp))
    errs.extend(check_sequence_continuity(specs, fps=FPS))
    if errs:
        raise PreRenderGateError(f"Preflight failed ({len(errs)} errors):\n" + "\n".join(errs[:15]))
    print(f"Preflight PASSED: {total} frames, 0 errors (UI/Framing/Logic/Continuity)")


def build_audio(out_m4a):
    """Layer subtle horror clock-tick + broom-sweep + sting SFX under voiceover, mastered to -14 LUFS."""
    sr = 44100
    n_samp = int(round(DUR * sr))
    sfx = np.zeros(n_samp, dtype=np.float32)

    # Clock ticks 0.2s .. 3.0s
    for k in range(3):
        idx0 = int((0.4 + k * 1.0) * sr)
        t_arr = np.arange(int(0.06 * sr)) / sr
        tick = np.sin(2 * math.pi * 1600 * t_arr) * np.exp(-t_arr * 80) * 0.22
        sfx[idx0:idx0 + len(tick)] += tick

    # Subtle horror sting at 16.0s and 49.4s
    for ts in (16.0, 49.4):
        idx0 = int(ts * sr)
        ln = min(int(1.8 * sr), n_samp - idx0)
        t_arr = np.arange(ln) / sr
        sting = (np.sin(2 * math.pi * 62 * t_arr) + 0.5 * np.sin(2 * math.pi * 93 * t_arr)) * np.exp(-t_arr * 2.2) * 0.18
        sfx[idx0:idx0 + ln] += sting

    sfx_wav = out_m4a + ".sfx.wav"
    pcm = np.clip(sfx * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(sfx_wav, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", VOICE_MP3, "-i", sfx_wav,
        "-filter_complex",
        "[0:a]aformat=channel_layouts=stereo,volume=1.0[v];"
        "[1:a]aformat=channel_layouts=stereo,volume=0.8[s];"
        "[v][s]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-c:a", "aac", "-b:a", "192k", out_m4a
    ], check=True)
    if os.path.exists(sfx_wav):
        os.remove(sfx_wav)
    print("Audio built (-14 LUFS):", out_m4a)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preflight"
    if mode == "preflight":
        run_preflight()
    elif mode == "audio":
        build_audio(sys.argv[2])
    elif mode == "chunk":
        c_idx = int(sys.argv[2])
        t0, t1 = float(sys.argv[3]), float(sys.argv[4])
        out_mp4 = sys.argv[5]
        i0, i1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        p = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out_mp4
        ], stdin=subprocess.PIPE)
        for i in range(i0, i1):
            p.stdin.write(bytes(render_frame(i).get_data()))
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError(f"Chunk {c_idx} failed")
        print(f"Chunk {c_idx} done ({i1-i0} frames)")
