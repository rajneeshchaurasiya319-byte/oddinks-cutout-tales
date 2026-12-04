"""WORLD module: Background details, street/room props, and in-world text (shop signs, labels, overlays)."""
import cairo, math, random
from .core import (
    W, H, LINE, hexc, clamp, ease, lerp, S, rrect, poly, stroke, fs, darker,
    font, text_c, wrap, _has_devanagari, hindi_text, pop, shadow_rect
)
from .look import MOODS, glow

# Preserve deterministic V1 starfield & skyline geometry
random.seed(7)
STARS = [(random.random()*W*1.4 - 100, random.random()*420, random.random()) for _ in range(80)]

random.seed(11)
SKYLINE = []
_x = -300
while _x < W + 400:
    _w = random.randint(90, 200); _h = random.randint(180, 480)
    SKYLINE.append((_x, _w, _h, random.random()))
    _x += _w + random.randint(-10, 20)
SKYLINE2 = [(x + 60, w_ * 0.8, h_ * 0.7, r) for x, w_, h_, r in SKYLINE]

def sky(c, m):
    a, b, d = m['sky']; g = cairo.LinearGradient(0, 0, 0, H*0.8)
    g.add_color_stop_rgba(0, *hexc(a)); g.add_color_stop_rgba(0.55, *hexc(b)); g.add_color_stop_rgba(1, *hexc(d))
    c.set_source(g); c.paint()

def sun(c, x, y, r, m, moon=False):
    glow(c, x, y, r, m['light'])
    c.arc(x, y, r, 0, 6.3); c.set_source_rgba(1, 0.95, 0.8 if not moon else 0.92, 1); c.fill()

def cloud(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(s, s)
    for dx, dy, r in ((0, 0, 40), (45, -18, 48), (95, -6, 38), (135, 6, 28), (-35, 8, 26)):
        c.new_sub_path(); c.arc(dx, dy, r, 0, 6.3)
    c.rectangle(-60, 6, 220, 30); c.set_source_rgba(*col); c.fill(); c.restore()

def stars(c, a=0.4):
    for x, y, s in STARS:
        c.arc(x, y, 1+s, 0, 6.3); c.set_source_rgba(1, 1, 1, a*s); c.fill()

def skyline(c, base, m, t, far=False):
    col = hexc(m['far' if far else 'city'])
    for x, w_, h_, r in (SKYLINE2 if far else SKYLINE):
        hh = h_ * (0.75 if far else 1)
        c.rectangle(x, base - hh, w_, hh); c.set_source_rgba(*col); c.fill()
        if not far:
            random.seed(int(x))
            for wy in range(int(base - hh + 24), int(base - 20), 34):
                for wx in range(int(x + 14), int(x + w_ - 20), 30):
                    if random.random() < 0.38:
                        c.rectangle(wx, wy, 14, 18); c.set_source_rgba(*hexc(m['win'], 0.85)); c.fill()

# ---- Interior pieces & room/street props
def wall(c, col, floor_col, fy=800):
    g = cairo.LinearGradient(0, 0, 0, fy); g.add_color_stop_rgba(0, *darker(col, 0.8)); g.add_color_stop_rgba(1, *col)
    c.rectangle(0, 0, W, fy); c.set_source(g); c.fill()
    c.rectangle(0, fy-150, W, 150); c.set_source_rgba(*darker(col, 0.86)); c.fill()
    c.move_to(0, fy-150); c.line_to(W, fy-150); stroke(c, 3, darker(col, 0.6))
    g = cairo.LinearGradient(0, fy, 0, H); g.add_color_stop_rgba(0, *floor_col); g.add_color_stop_rgba(1, *darker(floor_col, 0.7))
    c.rectangle(-300, fy, W+600, H); c.set_source(g); c.fill()
    for i in range(-4, 30):
        c.move_to(i*90, fy); c.line_to(i*90 - 260 + (i*90-W/2)*0.4, H); stroke(c, 2, darker(floor_col, 0.82))
    c.move_to(-300, fy); c.line_to(W+300, fy); stroke(c, 3)

def window(c, x, y, w, h, m, t, city=True):
    rrect(c, x-14, y-14, w+28, h+28, 6); fs(c, hexc('f0e6d6'))
    c.save(); rrect(c, x, y, w, h, 3); c.clip()
    c.translate(x, y); c.scale(w/W, h/(H*0.8))
    sky(c, m)
    if m in (MOODS['night'], MOODS['horror'], MOODS['noir']): stars(c, 0.7); sun(c, W*0.75, 160, 60, m, True)
    else: sun(c, W*0.7, 420, 80, m)
    if city: skyline(c, H*0.8, m, t, True); skyline(c, H*0.8 + 40, m, t)
    c.restore()
    rrect(c, x, y, w, h, 3); stroke(c, 4)
    c.move_to(x + w/2, y); c.line_to(x + w/2, y + h); c.move_to(x, y + h/2); c.line_to(x + w, y + h/2); stroke(c, 7, hexc('f0e6d6'))
    rrect(c, x-24, y+h+10, w+48, 18, 4); fs(c, hexc('e2d6c4'))

def lamp(c, x, y, on=True):
    if on: glow(c, x, y-120, 60, (1, 0.85, 0.5), 0.45, 5)
    rrect(c, x-8, y-110, 16, 110, 4); fs(c, hexc('5a4a3a'))
    rrect(c, x-40, y-10, 80, 14, 6); fs(c, hexc('5a4a3a'))
    poly(c, [(x-55, y-110), (x+55, y-110), (x+34, y-180), (x-34, y-180)]); fs(c, hexc('f2d79a'))

def couch(c, x, y, col):
    rrect(c, x, y-170, 520, 120, 30); fs(c, darker(col, 0.85))
    rrect(c, x-20, y-90, 560, 70, 24); fs(c, col)
    for dx in (-40, 500): rrect(c, x+dx, y-140, 60, 120, 26); fs(c, darker(col, 0.9))
    for dx in (10, 490): rrect(c, x+dx, y-24, 20, 24, 4); fs(c, hexc('3a2a22'))

def desk(c, x, y):
    rrect(c, x, y-180, 560, 26, 6); fs(c, hexc('8a5a3a'))
    for dx in (20, 520): rrect(c, x+dx, y-156, 20, 156, 4); fs(c, hexc('6a4228'))
    rrect(c, x+180, y-360, 220, 150, 8); fs(c, hexc('2e3240'))
    rrect(c, x+192, y-348, 196, 126, 4); c.set_source_rgba(*hexc('7ab8e0')); c.fill()
    for i in range(4): c.rectangle(x+206, y-334+i*26, 120 - i*18, 10); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    rrect(c, x+276, y-210, 28, 30, 4); fs(c, hexc('2e3240'))
    rrect(c, x+440, y-232, 40, 52, 8); fs(c, hexc('e8e0d4'))

def table(c, x, y, w=700):
    rrect(c, x, y-200, w, 30, 8); fs(c, hexc('9a6a44'))
    for dx in (30, w-50): rrect(c, x+dx, y-170, 20, 170, 4); fs(c, hexc('6a4228'))

def plant(c, x, y):
    rrect(c, x-34, y-80, 68, 80, 8); fs(c, hexc('c4704a'))
    for a in (-0.9, -0.45, 0, 0.45, 0.9):
        c.save(); c.translate(x, y-78); c.rotate(a); c.scale(0.45, 1); c.arc(0, -60, 50, 0, 6.3); c.restore(); fs(c, hexc('5a8a4a'), 2.6)

def frame_pic(c, x, y, w, h, col):
    rrect(c, x, y, w, h, 4); fs(c, hexc('6a4a34')); rrect(c, x+10, y+10, w-20, h-20, 2); fs(c, col, 2)

def street(c, m, t):
    sky(c, m)
    if m in (MOODS['night'], MOODS['horror'], MOODS['noir']): stars(c); sun(c, 1500, 180, 55, m, True)
    else: sun(c, 1250, 560, 75, m)
    cloud(c, 250 + t*6, 160, 1.1, (*hexc(m['near'])[:3], 0.45)); cloud(c, 1350 + t*4, 110, 1.3, (*hexc(m['near'])[:3], 0.4))
    skyline(c, 760, m, t, True); skyline(c, 790, m, t)

def ground_street(c):
    c.rectangle(-300, 790, W+600, 60); c.set_source_rgba(*hexc('8a8a90')); c.fill()
    c.move_to(-300, 790); c.line_to(W+300, 790); stroke(c, 3)
    g = cairo.LinearGradient(0, 850, 0, H); g.add_color_stop_rgba(0, *hexc('4a4a54')); g.add_color_stop_rgba(1, *hexc('2e2e36'))
    c.rectangle(-300, 850, W+600, H); c.set_source(g); c.fill()
    c.move_to(-300, 850); c.line_to(W+300, 850); stroke(c, 3)
    for i in range(-2, 14): rrect(c, i*190, 960, 100, 12, 4); c.set_source_rgba(0.95, 0.85, 0.5, 0.8); c.fill()

def streetlamp(c, x, on=True):
    if on: glow(c, x+40, 420, 50, (1, 0.85, 0.5), 0.5, 5)
    rrect(c, x-7, 420, 14, 380, 4); fs(c, hexc('2e2e36'))
    c.move_to(x, 430); c.curve_to(x, 400, x+30, 395, x+46, 405); stroke(c, 8, hexc('2e2e36'))
    rrect(c, x+28, 402, 36, 18, 6); fs(c, hexc('ffe0a0'))

def stage(c, t):
    c.set_source_rgba(*hexc('241a2a')); c.paint()
    glow(c, W/2, 500, 200, (1, 0.85, 0.6), 0.45, 4)
    g = cairo.LinearGradient(0, 820, 0, H); g.add_color_stop_rgba(0, *hexc('8a5a3a')); g.add_color_stop_rgba(1, *hexc('4a2e20'))
    c.rectangle(0, 820, W, H); c.set_source(g); c.fill(); c.move_to(0, 820); c.line_to(W, 820); stroke(c, 3)
    for s in (-1, 1):
        x0 = 0 if s < 0 else W
        for i in range(6):
            xx = x0 - s*(i*46) if s > 0 else i*46
            c.move_to(xx, 0); c.curve_to(xx + 30, 300, xx - 20, 600, xx + 10, 840); c.line_to(xx + 50, 840)
            c.curve_to(xx + 20, 600, xx + 70, 300, xx + 46, 0); c.close_path(); fs(c, hexc('9a2a2a') if i % 2 else hexc('7a1e22'), 2.5)
    for i in range(14):
        xx = i*150 - 20; c.move_to(xx, 0); c.curve_to(xx+40, 90, xx+110, 90, xx+150, 0); c.close_path(); fs(c, hexc('8a2226'), 2.5)

def plain(c, col1, col2):
    g = cairo.RadialGradient(W/2, H*0.45, 100, W/2, H/2, H*1.0)
    g.add_color_stop_rgba(0, *hexc(col1)); g.add_color_stop_rgba(1, *hexc(col2)); c.set_source(g); c.paint()

# ---- In-world signage & labels
def world_sign(c, x, y, w, h, txt, bg_col='d8b45a', text_col=LINE, size=30, rot=0.0):
    """Draw a diegetic in-world sign board (shop sign, station board, room label) supporting Hindi/Latin."""
    c.save(); c.translate(x, y); c.rotate(rot)
    shadow_rect(c, -w/2, -h/2, w, h, 8, 0.35)
    rrect(c, -w/2, -h/2, w, h, 8); fs(c, hexc(bg_col) if isinstance(bg_col, str) else bg_col, 3.2)
    rrect(c, -w/2 + 8, -h/2 + 8, w - 16, h - 16, 4); stroke(c, 1.8, text_col)
    if _has_devanagari(txt):
        hindi_text(c, txt, 0, size * 0.32, size, (*text_col[:3], 1), True, maxw=w - 28, shadow=False)
    else:
        text_c(c, txt, 0, size * 0.35, size, text_col)
    c.restore()

def subtitle_clean(c, t, t0, t1, txt, y_frac=0.85, size=44):
    """Module 1 strict clean subtitle: 2-3 words max, NO black box, white bold + 2px black outline at 85% Y."""
    if t < t0 or t > t1:
        return
    words = txt.strip().split()
    if len(words) > 3:
        raise ValueError(f"subtitle_clean strictly allows <= 3 words per beat, got {len(words)}: '{txt}'")
    alpha = clamp((t - t0) / 0.12) * (1.0 - clamp((t - (t1 - 0.12)) / 0.12))
    y_pos = H * y_frac
    c.save()
    hindi_text(
        c, txt, W / 2.0, y_pos, size=size,
        col=(0.94, 0.94, 0.94, alpha), bold=True, align='center',
        shadow=False, outline_w=2, outline_col=(0, 0, 0, int(235 * alpha))
    )
    c.restore()

def diegetic_monitor(c, x, y, w, h, lines, time_str="02:14 AM", header="KALPI CONTROL — TRACKS",
                     skew_y=-0.06, alert=False):
    """Module 1 diegetic desk monitor obeying perspective & screen glare (replaces floating HUD cards)."""
    c.save()
    c.translate(x, y)
    # Subtle perspective matrix (skew vertical axis)
    m = cairo.Matrix(1.0, skew_y, 0.0, 1.0, 0.0, 0.0)
    c.transform(m)
    # Monitor stand & base
    rrect(c, -26, h * 0.45, 52, 54, 6); fs(c, hexc('2b313a'), 2.4)
    rrect(c, -86, h * 0.45 + 46, 172, 18, 6); fs(c, hexc('343b46'), 2.4)
    # Outer CRT/LED casing
    shadow_rect(c, -w/2, -h/2, w, h, 14, 0.32)
    rrect(c, -w/2, -h/2, w, h, 14); fs(c, hexc('2e3540'), 3.2)
    rrect(c, -w/2 + 12, -h/2 + 12, w - 24, h - 24, 8); fs(c, hexc('1c222a'), 2.2)
    # Inner screen glass with dim green/amber glow
    sx, sy, sw, sh = -w/2 + 22, -h/2 + 22, w - 44, h - 54
    scr_col = hexc('14221d') if not alert else hexc('261518')
    rrect(c, sx, sy, sw, sh, 6); c.set_source_rgba(*scr_col); c.fill()
    glow_col = (0.28, 0.78, 0.48) if not alert else (0.90, 0.32, 0.24)
    glow(c, 0, -6, min(sw, sh) * 0.48, glow_col, 0.22, 2.2)
    # Header bar + timestamp inside monitor
    c.rectangle(sx + 10, sy + 10, sw - 20, 32); c.set_source_rgba(glow_col[0], glow_col[1], glow_col[2], 0.16); c.fill()
    text_c(c, header, -sw * 0.17, sy + 31, 15, (*glow_col, 0.92), True)
    text_c(c, time_str, sw * 0.34, sy + 31, 15, hexc('d9a84e', 0.92), True)
    # Status lines inside monitor
    step_y = (sh - 64) / max(1, len(lines))
    for idx, line in enumerate(lines):
        ly = sy + 68 + idx * step_y
        c.new_sub_path(); c.arc(sx + 26, ly - 6, 6.5, 0, 6.3)
        c.set_source_rgba(*hexc('44cc6e' if not alert else 'e0483e', 0.92)); c.fill()
        text_c(c, line, 12, ly, 21, hexc('8ce6a6' if not alert else 'f09a8a', 0.92), True)
    # Scanlines & diagonal glass glare reflection
    c.save(); rrect(c, sx, sy, sw, sh, 6); c.clip()
    for gy in range(int(sy), int(sy + sh), 6):
        c.move_to(sx, gy); c.line_to(sx + sw, gy)
    c.set_source_rgba(0, 0, 0, 0.16); c.set_line_width(1.2); c.stroke()
    poly(c, [(sx + sw * 0.08, sy), (sx + sw * 0.34, sy), (sx + sw * 0.12, sy + sh), (sx - sw * 0.05, sy + sh)])
    c.set_source_rgba(0.82, 0.90, 0.95, 0.09); c.fill()
    c.restore()
    rrect(c, sx, sy, sw, sh, 6); stroke(c, 2.2, hexc('14181f'))
    # Power LED on bezel
    c.new_sub_path(); c.arc(w/2 - 32, h/2 - 17, 4.5, 0, 6.3)
    c.set_source_rgba(*hexc('48d476' if not alert else 'e84438')); c.fill()
    c.restore()

# ======================= OVERLAYS & WORLD LABELS =======================
def tag(c, t, t0, x, y, title, sub=None, rot=-0.05):
    if t < t0: return
    s = pop(t, t0); c.save(); c.translate(x, y); c.rotate(rot); c.scale(S(s), S(s))
    font(c, 38); e = c.text_extents(title); w = max(e.width, 140) + 52; h = 92 if sub else 64
    shadow_rect(c, -w/2, -h/2, w, h, 14); rrect(c, -w/2, -h/2, w, h, 14); c.set_source_rgb(0.98, 0.97, 0.94); c.fill_preserve(); stroke(c, 4)
    if _has_devanagari(title):
        hindi_text(c, title, 0, -4 if sub else 16, 36, (*LINE, 1), True, shadow=False)
    else:
        text_c(c, title, 0, -6 if sub else 14, 38)
    if sub:
        if _has_devanagari(sub): hindi_text(c, sub, 0, 32, 20, (0.35, 0.3, 0.28, 1), False, shadow=False)
        else: text_c(c, sub, 0, 30, 20, (0.35, 0.3, 0.28), False)
    c.restore()

def stamp(c, t, t0, x, y, txt, rot=0.07, col=(0.78, 0.15, 0.13, 1), size=34):
    if t < t0: return
    sc = lerp(2.2, 1, ease((t-t0)/0.18)) if t - t0 < 0.18 else 1
    a = clamp((t-t0)/0.12)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    font(c, size); e = c.text_extents(txt); w, h = e.width + 56, size*2
    rrect(c, -w/2, -h/2, w, h, 6); c.set_source_rgba(0.98, 0.95, 0.88, 0.95*a); c.fill()
    for o in (0, 7):
        rrect(c, -w/2 + o/2, -h/2 + o/2, w - o, h - o, 6); c.set_source_rgba(col[0], col[1], col[2], a); c.set_line_width(5 if o == 0 else 2.5); c.stroke()
    text_c(c, txt, 0, size*0.36, size, (col[0], col[1], col[2], a))
    c.restore()

def bubble(c, t, t0, t1, x, y, txt, tip=None, size=34, maxw=620, think=False, rot=-0.02):
    if t < t0 or t > t1 + 0.01: return
    s = pop(t, t0, 0.3) * (1 - ease((t - (t1 - 0.2))/0.2))
    is_hi = _has_devanagari(txt)
    if is_hi:
        lw = min(maxw, max(220, len(txt) * size * 0.56))
        w = lw + 90; h = size * 2.2 + 44
    else:
        lines = wrap(c, txt, size, maxw)
        font(c, size); lw = max(c.text_extents(l).x_advance for l in lines)
        w = lw + 80; h = len(lines)*size*1.3 + 46
    nch = int(len(txt) * clamp((t - t0)/min(1.2, (t1-t0)*0.4)))
    c.save(); c.translate(x, y); c.scale(S(s), S(s)); c.rotate(rot)
    if think:
        if tip:
            for i, r in enumerate((16, 11, 7)):
                fx = lerp(0, tip[0], 0.45 + i*0.2); fy = lerp(h/2, tip[1], 0.45 + i*0.2)
                c.new_sub_path(); c.arc(fx, fy, r, 0, 6.3); c.set_source_rgb(0.99, 0.99, 0.97); c.fill_preserve(); stroke(c, 3.5)
        shadow_rect(c, -w/2, -h/2, w, h, h/2, 0.2)
        rrect(c, -w/2, -h/2, w, h, min(h/2, 50)); c.set_source_rgb(0.99, 0.99, 0.97); c.fill_preserve(); stroke(c, 4)
    else:
        shadow_rect(c, -w/2, -h/2, w, h, min(h/2, 45), 0.2)
        if tip:
            bx = clamp(tip[0]*0.3, -w/2 + 50, w/2 - 80)
            c.move_to(bx - 26, h/2 - 6); c.line_to(tip[0], tip[1]); c.line_to(bx + 26, h/2 - 6); c.close_path()
            c.set_source_rgb(0.99, 0.99, 0.97); c.fill_preserve(); stroke(c, 4)
        rrect(c, -w/2, -h/2, w, h, min(h/2, 45)); c.set_source_rgb(0.99, 0.99, 0.97); c.fill_preserve(); stroke(c, 4)
        if tip:
            c.move_to(bx - 22, h/2 - 2); c.line_to(bx + 22, h/2 - 2); c.set_source_rgb(0.99, 0.99, 0.97); c.set_line_width(8); c.stroke()
    if is_hi:
        hindi_text(c, txt[:max(1, nch)], 0, 10, size, (*LINE, 1), True, maxw=maxw, shadow=False)
    else:
        shown = 0; font(c, size)
        for i, l in enumerate(lines):
            part = l[:max(0, nch - shown)]; shown += len(l) + 1
            y0 = -h/2 + 23 + size*1.05 + i*size*1.3
            c.move_to(-lw/2, y0); c.set_source_rgb(*LINE); c.show_text(part)
    c.restore()

def caption(c, t, t0, t1, txt, y=960, size=46, col=(1, 1, 1)):
    """big bold explainer text on a dark ribbon (supports Latin & Hindi Devanagari)"""
    if t < t0 or t > t1: return
    s = pop(t, t0, 0.3) * (1 - ease((t - (t1 - 0.2))/0.2))
    c.save(); c.translate(W/2, y); c.scale(S(s), S(s)); c.rotate(-0.012)
    if _has_devanagari(txt):
        lw = min(1320, max(360, len(txt) * size * 0.56)); h = size * 1.65 + 34
        rrect(c, -lw/2 - 36, -h/2, lw + 72, h, 12); c.set_source_rgba(0.08, 0.05, 0.08, 0.86); c.fill()
        hindi_text(c, txt, 0, size*0.32, size, (*col[:3], 1), True, maxw=1320, shadow=False)
    else:
        lines = wrap(c, txt, size, 1400); font(c, size)
        lw = max(c.text_extents(l).x_advance for l in lines); h = len(lines)*size*1.25 + 34
        rrect(c, -lw/2 - 36, -h/2, lw + 72, h, 12); c.set_source_rgba(0.1, 0.07, 0.1, 0.82); c.fill()
        for i, l in enumerate(lines): text_c(c, l, 0, -h/2 + 17 + size*0.95 + i*size*1.25, size, col)
    c.restore()

def parchi(c, t, t0, x, y, title, rules, w=620, rot=-0.025, t1=None, aged=True):
    """Peeli parchi / Rules Horror note card with sequential rule reveal."""
    if t < t0 or (t1 and t > t1): return
    s = pop(t, t0, 0.32)
    if t1: s *= 1 - ease((t - (t1 - 0.2))/0.2)
    h = 120 + len(rules) * 58
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(S(s), S(s))
    shadow_rect(c, -w/2, -h/2, w, h, 8, 0.42)
    bg = hexc('e8d39a') if aged else hexc('f5ecd4')
    rrect(c, -w/2, -h/2, w, h, 8); fs(c, bg, 3.8)
    c.set_source_rgba(0.55, 0.12, 0.10, 0.85)
    c.rectangle(-w/2, -h/2, w, 12); c.fill()
    if _has_devanagari(title):
        hindi_text(c, title, 0, -h/2 + 64, 36, hexc('821717'), True, shadow=False)
    else:
        text_c(c, title, 0, -h/2 + 64, 36, hexc('821717'))
    c.move_to(-w/2 + 36, -h/2 + 86); c.line_to(w/2 - 36, -h/2 + 86); stroke(c, 2.5, hexc('821717', 0.7))
    for i, rtxt in enumerate(rules):
        k = clamp((t - t0 - 0.3 - i*0.4)/0.25)
        if k <= 0: continue
        yy = -h/2 + 136 + i*58
        if _has_devanagari(rtxt):
            hindi_text(c, rtxt, -w/2 + 44, yy, 27, (0.16, 0.10, 0.08, k), True, align='left', maxw=w-88, shadow=False)
        else:
            font(c, 28, True); c.move_to(-w/2 + 44, yy); c.set_source_rgba(0.16, 0.10, 0.08, k); c.show_text(rtxt)
    c.restore()

def rule_banner(c, t, t0, t1, label, txt, y=135):
    """Dark horror/mystery chapter or rule banner at top of screen."""
    if t < t0 or t > t1: return
    s = pop(t, t0, 0.28) * (1 - ease((t - (t1 - 0.22))/0.22))
    c.save(); c.translate(W/2, y); c.scale(S(s), S(s))
    w, h = 920, 96
    shadow_rect(c, -w/2, -h/2, w, h, 10, 0.5)
    rrect(c, -w/2, -h/2, w, h, 10); c.set_source_rgba(0.08, 0.06, 0.09, 0.90); c.fill_preserve()
    stroke(c, 3.0, hexc('c93636'))
    rrect(c, -w/2 + 14, -26, 170, 52, 6); c.set_source_rgba(*hexc('a82024')); c.fill()
    text_c(c, label, -w/2 + 99, 10, 28, (1, 0.95, 0.88))
    if _has_devanagari(txt):
        hindi_text(c, txt, -w/2 + 208, 12, 32, (0.98, 0.95, 0.90, 1), True, align='left', shadow=False)
    else:
        font(c, 32, True); c.move_to(-w/2 + 208, 11); c.set_source_rgb(0.98, 0.95, 0.90); c.show_text(txt)
    c.restore()

def card(c, t, t0, x, y, title, lines_, w=560, rot=-0.03, paper=True, t1=None):
    if t < t0 or (t1 and t > t1): return
    s = pop(t, t0, 0.32)
    if t1: s *= 1 - ease((t - (t1 - 0.2))/0.2)
    h = 110 + len(lines_)*56
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(S(s), S(s))
    shadow_rect(c, -w/2, -h/2, w, h, 10)
    rrect(c, -w/2, -h/2, w, h, 10); fs(c, hexc('f6ecd6') if paper else hexc('2f4a3a'), 4)
    if not paper: rrect(c, -w/2+14, -h/2+14, w-28, h-28, 6); stroke(c, 6, hexc('8a5a3a'))
    tc = LINE if paper else (0.97, 0.97, 0.92)
    text_c(c, title, 0, -h/2 + 62, 40, tc)
    c.move_to(-w/2 + 40, -h/2 + 82); c.line_to(w/2 - 40, -h/2 + 82); stroke(c, 2.5, tc)
    for i, l in enumerate(lines_):
        k = clamp((t - t0 - 0.35 - i*0.45)/0.25)
        if k <= 0: continue
        font(c, 30, False); c.move_to(-w/2 + 46, -h/2 + 136 + i*56); c.set_source_rgba(tc[0], tc[1], tc[2], k); c.show_text(l)
    c.restore()

def counter(c, t, t0, t1, x, y, a, b, prefix='$', size=96, col=(1, 0.86, 0.35)):
    if t < t0: return
    v = lerp(a, b, ease((t - t0)/max(0.5, (t1 - t0)*0.6)))
    s = pop(t, t0)
    txt = f"{prefix}{int(v):,}"
    c.save(); c.translate(x, y); c.scale(S(s), S(s))
    font(c, size); e = c.text_extents(txt)
    c.move_to(-e.width/2 - e.x_bearing + 5, 6); c.set_source_rgba(0, 0, 0, 0.45); c.show_text(txt)
    c.move_to(-e.width/2 - e.x_bearing, 0); c.set_source_rgb(*col); c.show_text(txt)
    c.restore()

def bigword(c, t, t0, x, y, txt, size=84, col=(1, 1, 1), rot=-0.03, t1=None):
    if t < t0 or (t1 and t > t1): return
    s = pop(t, t0)
    if t1: s *= 1 - ease((t - (t1 - 0.2))/0.2)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(S(s), S(s))
    if _has_devanagari(txt):
        hindi_text(c, txt, 0, size*0.35, size, (*col[:3], 1), True, shadow=True)
    else:
        font(c, size); e = c.text_extents(txt)
        c.move_to(-e.width/2 - e.x_bearing + 5, 7); c.set_source_rgba(0, 0, 0, 0.45); c.show_text(txt)
        c.move_to(-e.width/2 - e.x_bearing, 0); c.set_source_rgba(*(col if len(col) == 4 else (*col, 1))); c.show_text(txt)
    c.restore()

def arrow_label(c, t, t0, x, y, tx, ty, txt):
    if t < t0: return
    k = ease((t - t0)/0.4)
    c.move_to(x, y + 14); ex, ey = lerp(x, tx, k), lerp(y + 14, ty, k)
    mx, my = (x + tx)/2 + 40, (y + ty)/2
    c.curve_to(mx, my, mx, my, ex, ey); stroke(c, 5, (1, 1, 1))
    if k > 0.95:
        a = math.atan2(ty - my, tx - mx)
        for da in (2.6, -2.6):
            c.move_to(tx, ty); c.line_to(tx + 22*math.cos(a + da), ty + 22*math.sin(a + da)); stroke(c, 5, (1, 1, 1))
    bigword(c, t, t0, x, y - 4, txt, 40)

def icon(c, t, t0, x, y, kind, s=1.0, t1=None):
    if t < t0 or (t1 and t > t1): return
    k = pop(t, t0) * s
    if t1: k *= 1 - ease((t - (t1 - 0.2))/0.2)
    c.save(); c.translate(x, y + math.sin(t*2 + x)*4); c.scale(S(k), S(k))
    if kind == 'money':
        for i in range(3):
            c.save(); c.translate(i*14 - 14, -i*10); c.rotate(-0.15 + i*0.12)
            rrect(c, -70, -38, 140, 76, 6); fs(c, hexc('7ab06a')); c.arc(0, 0, 20, 0, 6.3); fs(c, hexc('a8d098'), 2.5)
            text_c(c, '$', 0, 11, 30, hexc('3a6a2e')); c.restore()
    elif kind == 'bag':
        c.move_to(-60, 60); c.curve_to(-80, -10, -40, -40, -20, -50); c.line_to(20, -50); c.curve_to(40, -40, 80, -10, 60, 60); c.close_path(); fs(c, hexc('d9b56a'))
        rrect(c, -26, -70, 52, 24, 8); fs(c, hexc('b8944a')); text_c(c, '$', 0, 30, 60, hexc('6a4a1e'))
    elif kind == 'house':
        rrect(c, -70, -30, 140, 100, 4); fs(c, hexc('f0e2c4')); poly(c, [(-90, -26), (0, -100), (90, -26)]); fs(c, hexc('c4504a'))
        rrect(c, -18, 14, 36, 56, 3); fs(c, hexc('8a5a3a')); rrect(c, 28, -10, 30, 28, 3); fs(c, hexc('f6d26a'))
    elif kind == 'heart':
        c.move_to(0, 50); c.curve_to(-90, -10, -50, -80, 0, -36); c.curve_to(50, -80, 90, -10, 0, 50); fs(c, hexc('e05a5a'))
    elif kind == 'shield':
        c.move_to(0, -70); c.curve_to(40, -50, 60, -50, 64, -46); c.curve_to(64, 20, 30, 60, 0, 76); c.curve_to(-30, 60, -64, 20, -64, -46)
        c.curve_to(-60, -50, -40, -50, 0, -70); fs(c, hexc('5a8ac4')); c.move_to(-24, 0); c.line_to(-6, 20); c.line_to(28, -20); stroke(c, 8, (1, 1, 1))
    elif kind == 'clock':
        c.new_path(); c.arc(0, 0, 66, 0, 6.3); fs(c, hexc('f6ecd6')); c.new_path(); c.arc(0, 0, 66, 0, 6.3); stroke(c, 6)
        a = t*2; c.new_path(); c.move_to(0, 0); c.line_to(40*math.sin(a), -40*math.cos(a)); c.move_to(0, 0); c.line_to(0, -28); stroke(c, 6)
    elif kind == 'trophy':
        c.move_to(-50, -60); c.line_to(50, -60); c.curve_to(50, 10, 20, 30, 0, 30); c.curve_to(-20, 30, -50, 10, -50, -60); fs(c, hexc('e8c04a'))
        rrect(c, -10, 30, 20, 30, 3); fs(c, hexc('c89a2a')); rrect(c, -40, 58, 80, 18, 4); fs(c, hexc('6a4a2a'))
        text_c(c, '★', 0, -6, 40, (1, 1, 1))
    elif kind == 'scale':
        rrect(c, -6, -80, 12, 150, 3); fs(c, hexc('c8a24a')); rrect(c, -50, 66, 100, 14, 4); fs(c, hexc('8a6a2a'))
        tl = math.sin(t*1.5)*0.12; c.save(); c.translate(0, -76); c.rotate(tl)
        c.move_to(-110, 0); c.line_to(110, 0); stroke(c, 7, hexc('8a6a2a'))
        for s_ in (-1, 1):
            c.move_to(s_*110, 0); c.line_to(s_*110 - 34, 70); c.move_to(s_*110, 0); c.line_to(s_*110 + 34, 70); stroke(c, 2.5)
            c.move_to(s_*110 - 44, 70); c.curve_to(s_*110 - 30, 96, s_*110 + 30, 96, s_*110 + 44, 70); c.close_path(); fs(c, hexc('e0c060'))
        c.restore()
    elif kind == 'question':
        text_c(c, '?', 0, 30, 130, (1, 1, 1))
    elif kind == 'bill':
        rrect(c, -60, -80, 120, 160, 6); fs(c, (1, 1, 1, 1))
        for i in range(5): c.rectangle(-40, -50 + i*22, 80 - (i % 2)*30, 8); c.set_source_rgba(0.6, 0.6, 0.6, 1); c.fill()
        text_c(c, 'DUE', 0, 70, 26, (0.8, 0.2, 0.2))
    elif kind == 'warning':
        poly(c, [(0, -70), (74, 60), (-74, 60)]); fs(c, hexc('f2c43a')); text_c(c, '!', 0, 46, 80, LINE)
    elif kind == 'phone':
        rrect(c, -40, -74, 80, 148, 14); fs(c, hexc('2e3240')); rrect(c, -32, -62, 64, 118, 6); c.set_source_rgba(*hexc('7ab8e0')); c.fill()
    elif kind == 'briefcase':
        rrect(c, -80, -40, 160, 110, 10); fs(c, hexc('7a4a2c')); rrect(c, -26, -64, 52, 30, 8); stroke(c, 7); c.move_to(-80, 0); c.line_to(80, 0); stroke(c, 3)
    elif kind == 'gear':
        for i in range(8):
            c.save(); c.rotate(i*math.pi/4 + t); rrect(c, -14, -74, 28, 30, 4); fs(c, hexc('9aa4b0')); c.restore()
        c.arc(0, 0, 54, 0, 6.3); fs(c, hexc('9aa4b0')); c.arc(0, 0, 20, 0, 6.3); fs(c, hexc('5a6470'))
    elif kind == 'book':
        rrect(c, -80, -56, 160, 112, 6); fs(c, hexc('8a3a3a')); rrect(c, -70, -46, 140, 92, 4); fs(c, hexc('f6ecd6'), 2); c.move_to(0, -46); c.line_to(0, 46); stroke(c, 3)
    elif kind == 'diary':
        rrect(c, -56, -74, 112, 148, 8); fs(c, hexc('82171d'))
        c.move_to(-34, -70); c.line_to(-34, 70); stroke(c, 4, hexc('e8bf4d'))
        rrect(c, -16, -26, 48, 28, 4); fs(c, hexc('f0e2c0'), 2.2)
    elif kind == 'lock':
        c.arc(0, -30, 34, math.pi, 0); stroke(c, 12, hexc('9aa4b0')); rrect(c, -52, -30, 104, 90, 10); fs(c, hexc('e8c04a'))
    elif kind == 'handshake':
        c.save(); c.rotate(-0.3); rrect(c, -100, -20, 110, 40, 18); fs(c, hexc('c98d68')); c.restore()
        c.save(); c.rotate(0.3); rrect(c, -10, -20, 110, 40, 18); fs(c, hexc('8d5a3b')); c.restore()
    c.restore()
