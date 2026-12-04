#!/usr/bin/env python3
"""
Akhiri Signal — Thumbnail Generator
GrowKaz Cutout Tales Style
1280x720 (YouTube Standard Thumbnail)
"""

import sys, os, math, cairo
sys.path.insert(0, '/data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts')

from engine import (
    hexc, vignette, god_rays, fog, flash,
    hindi_text, W as EW, H as EH
)
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np

TW, TH = 1280, 720
OUT = '/sdcard/OddInks/akhiri_signal_thumb.png'

# ── helpers ──────────────────────────────────────────────────────────────────
def rgba(r,g,b,a=1.0): return (r/255, g/255, b/255, a)
def hexc_local(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)

def make_surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    return s, c

# ── BACKGROUND: night railway ─────────────────────────────────────────────────
def draw_bg(c):
    # Deep dark gradient — night sky
    grad = cairo.LinearGradient(0, 0, 0, TH)
    grad.add_color_stop_rgb(0.0, 0.03, 0.03, 0.08)   # near black
    grad.add_color_stop_rgb(0.45, 0.06, 0.04, 0.12)  # dark indigo
    grad.add_color_stop_rgb(1.0, 0.02, 0.02, 0.05)   # almost black bottom
    c.rectangle(0, 0, TW, TH)
    c.set_source(grad)
    c.fill()

    # Stars
    rng = np.random.default_rng(42)
    for _ in range(180):
        sx = rng.uniform(0, TW)
        sy = rng.uniform(0, TH * 0.55)
        sr = rng.uniform(0.5, 2.2)
        sa = rng.uniform(0.3, 0.9)
        c.arc(sx, sy, sr, 0, 2*math.pi)
        c.set_source_rgba(1,1,1, sa)
        c.fill()

def draw_rails(c):
    """Perspective railway tracks going to vanishing point"""
    vx, vy = TW * 0.52, TH * 0.42   # vanishing point (slightly right)

    # Ground fill
    grad = cairo.LinearGradient(0, TH*0.42, 0, TH)
    grad.add_color_stop_rgb(0.0, 0.08, 0.06, 0.04)
    grad.add_color_stop_rgb(1.0, 0.04, 0.03, 0.02)
    c.rectangle(0, TH*0.42, TW, TH*0.58)
    c.set_source(grad)
    c.fill()

    # Fog layer on horizon
    fog_grad = cairo.LinearGradient(0, TH*0.38, 0, TH*0.55)
    fog_grad.add_color_stop_rgba(0.0, 0.5, 0.45, 0.6, 0.0)
    fog_grad.add_color_stop_rgba(1.0, 0.5, 0.45, 0.6, 0.18)
    c.rectangle(0, TH*0.38, TW, TH*0.17)
    c.set_source(fog_grad)
    c.fill()

    # Left rail
    c.move_to(vx, vy)
    c.line_to(TW*0.05, TH)
    c.set_source_rgba(*hexc_local('8b7355', 0.7))
    c.set_line_width(5)
    c.stroke()

    # Right rail
    c.move_to(vx, vy)
    c.line_to(TW*0.98, TH)
    c.set_source_rgba(*hexc_local('8b7355', 0.7))
    c.set_line_width(5)
    c.stroke()

    # Sleepers (perspective)
    n_sleepers = 14
    for i in range(n_sleepers):
        t = (i / n_sleepers) ** 1.6
        y = vy + (TH - vy) * t
        # Width of tracks at this y
        spread = (y - vy) / (TH - vy)
        lx = vx - spread * (vx - TW*0.05)
        rx = vx + spread * (TW*0.98 - vx)
        alpha = min(0.6, t * 1.2)
        c.move_to(lx, y)
        c.line_to(rx, y)
        c.set_source_rgba(*hexc_local('5c4a2a', alpha))
        c.set_line_width(max(1.5, 4*t))
        c.stroke()

def draw_ghost_train(c):
    """Ghostly train headlights approaching from distance"""
    tx, ty = TW*0.52, TH*0.42

    # Headlight glow — yellow-white eerie
    for radius, alpha in [(160,0.06),(90,0.10),(50,0.16),(25,0.30),(10,0.50)]:
        grd = cairo.RadialGradient(tx, ty, 0, tx, ty, radius)
        grd.add_color_stop_rgba(0.0, 1.0, 0.95, 0.6, alpha)
        grd.add_color_stop_rgba(1.0, 0.8, 0.6, 0.0, 0.0)
        c.rectangle(0, 0, TW, TH)
        c.set_source(grd)
        c.fill()

    # Train silhouette (small, distant, ghostly)
    tw_body = 60
    th_body = 32
    bx = tx - tw_body/2
    by = ty - th_body

    # Body
    c.rectangle(bx, by, tw_body, th_body)
    c.set_source_rgba(0.08, 0.06, 0.04, 0.85)
    c.fill()

    # Chimney
    c.rectangle(bx + tw_body*0.7, by - 10, 8, 10)
    c.set_source_rgba(0.08, 0.06, 0.04, 0.85)
    c.fill()

    # Smoke (ghostly wisps)
    for i, (sx_off, sy_off, sr, sa) in enumerate([
        (tw_body*0.74, -18, 12, 0.08),
        (tw_body*0.72, -32, 18, 0.06),
        (tw_body*0.68, -48, 25, 0.04),
    ]):
        c.arc(bx+sx_off, by+sy_off, sr, 0, 2*math.pi)
        c.set_source_rgba(0.7, 0.7, 0.8, sa)
        c.fill()

    # Two headlight circles
    for hx_off in [tw_body*0.25, tw_body*0.75]:
        c.arc(bx+hx_off, by+th_body-6, 4, 0, 2*math.pi)
        c.set_source_rgba(1.0, 0.95, 0.6, 0.9)
        c.fill()

def draw_signal_post(c, x, y, h=200, signal_on=True, color='red'):
    """Railway signal post"""
    # Post
    c.rectangle(x-4, y-h, 8, h)
    c.set_source_rgba(*hexc_local('3a3a3a', 1.0))
    c.fill()

    # Signal box
    c.rectangle(x-16, y-h-28, 32, 24)
    c.set_source_rgba(*hexc_local('1a1a1a', 1.0))
    c.fill()
    c.rectangle(x-16, y-h-28, 32, 24)
    c.set_source_rgba(*hexc_local('333333', 0.8))
    c.set_line_width(1.5)
    c.stroke()

    # Signal light
    if signal_on:
        col = hexc_local('ff2020', 1.0) if color=='red' else hexc_local('00ff44', 1.0)
        # Glow
        grd = cairo.RadialGradient(x, y-h-16, 0, x, y-h-16, 20)
        grd.add_color_stop_rgba(0, col[0], col[1], col[2], 0.9)
        grd.add_color_stop_rgba(1, col[0], col[1], col[2], 0.0)
        c.rectangle(0,0,TW,TH)
        c.set_source(grd)
        c.fill()
        c.arc(x, y-h-16, 7, 0, 2*math.pi)
        c.set_source_rgba(col[0], col[1], col[2], 1.0)
        c.fill()

def draw_control_room_panel(c):
    """Dark control room panel — right side"""
    # Panel bg
    px, py, pw, ph = TW*0.62, TH*0.08, TW*0.36, TH*0.72
    c.rectangle(px, py, pw, ph)
    c.set_source_rgba(*hexc_local('0a0a0f', 0.92))
    c.fill()
    c.rectangle(px, py, pw, ph)
    c.set_source_rgba(*hexc_local('1a1a2e', 0.5))
    c.set_line_width(2)
    c.stroke()

    # Panel details — switches, dials, meters
    rng = np.random.default_rng(7)
    # Rows of indicator lights
    for row in range(5):
        for col in range(8):
            lx = px + 20 + col*40
            ly = py + 30 + row*55
            is_on = rng.random() > 0.5
            lc = rng.choice(['ff2020','00ff44','ffaa00','4cc9f0','ff44ff'])
            c.arc(lx, ly, 5, 0, 2*math.pi)
            if is_on:
                col_v = hexc_local(lc, 0.9)
                c.set_source_rgba(*col_v)
                # glow
                grd = cairo.RadialGradient(lx,ly,0,lx,ly,10)
                grd.add_color_stop_rgba(0,col_v[0],col_v[1],col_v[2],0.6)
                grd.add_color_stop_rgba(1,col_v[0],col_v[1],col_v[2],0.0)
                c.rectangle(0,0,TW,TH); c.set_source(grd); c.fill()
                c.arc(lx, ly, 5, 0, 2*math.pi)
                c.set_source_rgba(*col_v); c.fill()
            else:
                c.set_source_rgba(*hexc_local('1a1a1a',1.0)); c.fill()

    # Horizontal meter bars
    for i in range(3):
        my = py + 320 + i*55
        mx = px + 20
        mw_total = pw - 40
        fill_frac = rng.uniform(0.2, 0.9)
        # bg
        c.rectangle(mx, my, mw_total, 12)
        c.set_source_rgba(*hexc_local('0d0d0d',1.0)); c.fill()
        # fill
        fill_col = ['ff2020','ffaa00','00ff44'][i]
        c.rectangle(mx, my, mw_total*fill_frac, 12)
        c.set_source_rgba(*hexc_local(fill_col, 0.8)); c.fill()
        c.rectangle(mx, my, mw_total, 12)
        c.set_source_rgba(*hexc_local('333333',0.6)); c.set_line_width(1); c.stroke()

    # Walkie-talkie / phone outline
    wx, wy = px+20, py+450
    c.rectangle(wx, wy, 45, 80)
    c.set_source_rgba(*hexc_local('1a1a1a',0.9)); c.fill()
    c.rectangle(wx, wy, 45, 80)
    c.set_source_rgba(*hexc_local('333333',0.8)); c.set_line_width(1.5); c.stroke()
    c.arc(wx+22, wy+15, 10, 0, 2*math.pi)
    c.set_source_rgba(*hexc_local('ff2020',0.5)); c.fill()

# ── CHARACTER: Rohan (station master, illustrated style) ─────────────────────
def draw_rohan_illustrated(c, cx, cy, scale=1.0, expr='fear', rim_color=None):
    """Draw Rohan — young man, uniform, horror expression — illustrated style"""
    if rim_color is None:
        rim_color = hexc_local('4cc9f0', 0.85)

    s = scale
    # --- Body (station master khaki uniform) ---
    # Torso
    bw, bh = int(80*s), int(100*s)
    bx = cx - bw//2
    by = cy - bh

    # Jacket/shirt — khaki dark
    c.move_to(bx, by + bh)
    c.line_to(bx - int(10*s), by + bh + int(30*s))  # left arm
    c.line_to(bx + bw + int(10*s), by + bh + int(30*s))  # right arm
    c.line_to(bx + bw, by + bh)
    c.line_to(bx + bw, by)
    c.line_to(bx, by)
    c.close_path()
    c.set_source_rgba(*hexc_local('3d3220', 1.0))
    c.fill()

    # Collar
    c.move_to(cx - int(10*s), by)
    c.line_to(cx, by - int(5*s))
    c.line_to(cx + int(10*s), by)
    c.set_source_rgba(*hexc_local('2a2015', 1.0))
    c.set_line_width(2*s); c.stroke()

    # Shirt buttons
    for i in range(3):
        c.arc(cx, by + int((15 + i*22)*s), 2*s, 0, 2*math.pi)
        c.set_source_rgba(*hexc_local('1a1510', 1.0)); c.fill()

    # Shoulder stripes (station master)
    for side in [-1, 1]:
        sx2 = cx + side * int(38*s)
        c.rectangle(sx2 - int(6*s), by, int(12*s), int(16*s))
        c.set_source_rgba(*hexc_local('d4a017', 0.9)); c.fill()
        c.rectangle(sx2 - int(6*s), by, int(12*s), int(16*s))
        c.set_source_rgba(*hexc_local('8b6914', 0.6)); c.set_line_width(1); c.stroke()

    # Rim light on body (left side — moonlight cyan)
    rim_grad = cairo.LinearGradient(bx - int(5*s), by, bx + int(25*s), by)
    rim_grad.add_color_stop_rgba(0, rim_color[0], rim_color[1], rim_color[2], 0.55)
    rim_grad.add_color_stop_rgba(1, rim_color[0], rim_color[1], rim_color[2], 0.0)
    c.rectangle(bx - int(5*s), by, int(30*s), bh)
    c.set_source(rim_grad); c.fill()

    # Hatch shadows on body
    c.save()
    c.rectangle(bx + int(10*s), by + int(10*s), bw - int(20*s), bh - int(20*s))
    c.clip()
    for i in range(0, 60, 5):
        c.move_to(bx + i*s, by)
        c.line_to(bx + (i-10)*s, by + bh)
    c.set_source_rgba(0, 0, 0, 0.12)
    c.set_line_width(0.8)
    c.stroke()
    c.restore()

    # --- NECK ---
    nw = int(22*s)
    c.rectangle(cx - nw//2, by - int(32*s), nw, int(32*s))
    c.set_source_rgba(*hexc_local('7a5c3a', 1.0)); c.fill()
    # Neck cast shadow
    c.rectangle(cx - nw//2, by - int(32*s), int(5*s), int(32*s))
    c.set_source_rgba(0,0,0,0.25); c.fill()

    # --- HEAD (illustrated — chiseled tapered jaw, male) ---
    fy = by - int(32*s)   # neck top = face bottom anchor
    fw, fh = int(70*s), int(85*s)
    fx = cx - fw//2
    face_top = fy - fh
    face_skin = hexc_local('7a5c3a', 1.0)
    shadow_skin = hexc_local('5c4228', 1.0)

    # Head shape — rounded rect with tapered jaw
    c.move_to(cx, fy)                              # chin point
    c.curve_to(cx - int(28*s), fy - int(5*s),     # jaw-left
               fx, fy - int(30*s),                 # cheek-left
               fx, face_top + int(20*s))           # temple-left
    c.arc(cx, face_top + int(20*s), fw//2, math.pi, 0)  # top arc
    c.curve_to(fx+fw, face_top + int(30*s),        # temple-right
               cx + int(28*s), fy - int(5*s),      # cheek-right
               cx, fy)                             # chin
    c.set_source_rgba(*face_skin); c.fill_preserve()
    c.set_source_rgba(*hexc_local('3a2810', 0.6)); c.set_line_width(2*s); c.stroke()

    # Cheek shadow (fear hollows)
    for side in [-1, 1]:
        grd = cairo.RadialGradient(cx + side*int(26*s), fy - int(20*s), 0,
                                   cx + side*int(26*s), fy - int(20*s), int(18*s))
        grd.add_color_stop_rgba(0, 0, 0, 0, 0.30)
        grd.add_color_stop_rgba(1, 0, 0, 0, 0.0)
        c.arc(cx + side*int(26*s), fy - int(20*s), int(18*s), 0, 2*math.pi)
        c.set_source(grd); c.fill()

    # Hatch lines on face (ink style)
    c.save()
    c.arc(cx, face_top + int(42*s), fw//2 - int(2*s), 0, 2*math.pi); c.clip()
    for i in range(0, 50, 6):
        c.move_to(fx + i*s, face_top)
        c.line_to(fx + (i-15)*s, fy)
    c.set_source_rgba(0,0,0,0.08); c.set_line_width(0.7); c.stroke()
    c.restore()

    # Rim light on face
    rim_face = cairo.LinearGradient(fx, face_top, fx + int(20*s), face_top)
    rim_face.add_color_stop_rgba(0, rim_color[0], rim_color[1], rim_color[2], 0.60)
    rim_face.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.arc(cx, face_top + int(42*s), fw//2, 0, 2*math.pi)
    c.set_source(rim_face); c.fill()

    # --- HAIR (dark, swept, horror disheveled) ---
    c.arc(cx, face_top + int(20*s), fw//2 - int(1*s), math.pi, 0)
    c.set_source_rgba(*hexc_local('1a1008', 1.0)); c.fill()
    # Hair strands
    for i, (hx_o, hy_o, hx2_o, hy2_o) in enumerate([
        (-25, 0, -35, -18), (-10, -5, -18, -22), (5, -8, 0, -25),
        (20, -3, 28, -16), (30, 5, 40, -8)
    ]):
        c.move_to(cx + hx_o*s, face_top + int(20*s) + hy_o*s)
        c.line_to(cx + hx2_o*s, face_top + int(20*s) + hy2_o*s)
        c.set_source_rgba(*hexc_local('2a1a08', 0.7)); c.set_line_width(2*s); c.stroke()

    # --- EYES (fear expression) ---
    eye_y = face_top + int(45*s)
    for side, ex in [(-1, cx - int(18*s)), (1, cx + int(18*s))]:
        # Eye white
        c.save()
        c.scale(1.0, 0.65)
        c.arc(ex, eye_y/0.65, int(10*s), 0, 2*math.pi)
        c.restore()
        c.set_source_rgba(0.95, 0.90, 0.82, 1.0); c.fill()

        # Iris — fear: wide open, pupil dilated
        c.arc(ex, eye_y, int(7*s), 0, 2*math.pi)
        c.set_source_rgba(*hexc_local('3d2008', 1.0)); c.fill()
        # Pupil (large — fear)
        c.arc(ex, eye_y, int(5*s), 0, 2*math.pi)
        c.set_source_rgba(0,0,0,1); c.fill()
        # Catchlight
        c.arc(ex + int(2*s), eye_y - int(2*s), int(2*s), 0, 2*math.pi)
        c.set_source_rgba(1,1,1,0.9); c.fill()

        # Eyelid top (fear = wide, raised upper lid)
        c.move_to(ex - int(10*s), eye_y - int(4*s))
        c.curve_to(ex - int(5*s), eye_y - int(12*s),
                   ex + int(5*s), eye_y - int(12*s),
                   ex + int(10*s), eye_y - int(4*s))
        c.set_source_rgba(*hexc_local('1a0a00', 0.9)); c.set_line_width(1.5*s); c.stroke()

        # Under-eye tension line
        c.move_to(ex - int(10*s), eye_y + int(5*s))
        c.curve_to(ex - int(5*s), eye_y + int(8*s),
                   ex + int(5*s), eye_y + int(8*s),
                   ex + int(10*s), eye_y + int(5*s))
        c.set_source_rgba(*hexc_local('3a1a00', 0.6)); c.set_line_width(0.8*s); c.stroke()

    # Eyebrows — furrowed/raised fear
    for side, bex in [(-1, cx - int(18*s)), (1, cx + int(18*s))]:
        brow_y = eye_y - int(16*s)
        c.move_to(bex - int(12*s), brow_y + side * int(4*s))
        c.curve_to(bex, brow_y - int(4*s), bex, brow_y - int(4*s),
                   bex + int(12*s), brow_y + side * -int(4*s))
        c.set_source_rgba(*hexc_local('1a0a00', 1.0)); c.set_line_width(3.5*s); c.stroke()

    # --- NOSE ---
    nose_y = eye_y + int(22*s)
    c.move_to(cx - int(5*s), nose_y - int(10*s))
    c.curve_to(cx - int(8*s), nose_y - int(5*s),
               cx - int(8*s), nose_y,
               cx - int(4*s), nose_y)
    c.curve_to(cx, nose_y + int(2*s),
               cx + int(4*s), nose_y,
               cx + int(8*s), nose_y)
    c.set_source_rgba(*hexc_local('3a1a00', 0.6)); c.set_line_width(1.5*s); c.stroke()

    # --- MOUTH (fear — open slightly, shocked) ---
    mouth_y = nose_y + int(16*s)
    c.move_to(cx - int(10*s), mouth_y)
    c.curve_to(cx - int(5*s), mouth_y + int(4*s),
               cx + int(5*s), mouth_y + int(4*s),
               cx + int(10*s), mouth_y)
    c.set_source_rgba(*hexc_local('1a0800', 1.0)); c.set_line_width(2*s); c.stroke()
    # Slight open — dark inside
    c.move_to(cx - int(7*s), mouth_y + int(1*s))
    c.curve_to(cx - int(3*s), mouth_y + int(5*s),
               cx + int(3*s), mouth_y + int(5*s),
               cx + int(7*s), mouth_y + int(1*s))
    c.close_path()
    c.set_source_rgba(0.08, 0.04, 0.02, 0.8); c.fill()

    # Lips
    c.move_to(cx - int(10*s), mouth_y)
    c.curve_to(cx - int(5*s), mouth_y - int(3*s),
               cx + int(5*s), mouth_y - int(3*s),
               cx + int(10*s), mouth_y)
    c.set_source_rgba(*hexc_local('7a3020', 0.8)); c.set_line_width(1.5*s); c.stroke()

    # Stubble dots
    rng = np.random.default_rng(99)
    for _ in range(30):
        dx = rng.uniform(-18, 18) * s
        dy = rng.uniform(2, 20) * s
        c.arc(cx+dx, mouth_y+dy, 0.8*s, 0, 2*math.pi)
        c.set_source_rgba(*hexc_local('1a0a00', 0.4)); c.fill()

    # --- Station master CAP ---
    cap_y = face_top + int(12*s)
    # Cap body
    c.move_to(cx - int(38*s), cap_y)
    c.line_to(cx - int(35*s), cap_y - int(25*s))
    c.line_to(cx + int(35*s), cap_y - int(25*s))
    c.line_to(cx + int(38*s), cap_y)
    c.close_path()
    c.set_source_rgba(*hexc_local('1a1208', 1.0)); c.fill()
    # Cap brim
    c.move_to(cx - int(42*s), cap_y + int(5*s))
    c.line_to(cx + int(42*s), cap_y + int(5*s))
    c.set_source_rgba(*hexc_local('1a1208', 1.0)); c.set_line_width(8*s); c.stroke()
    c.set_source_rgba(*hexc_local('d4a017', 0.7)); c.set_line_width(2*s); c.stroke()
    # Cap badge
    c.arc(cx, cap_y - int(10*s), int(8*s), 0, 2*math.pi)
    c.set_source_rgba(*hexc_local('d4a017', 0.9)); c.fill()
    c.arc(cx, cap_y - int(10*s), int(5*s), 0, 2*math.pi)
    c.set_source_rgba(*hexc_local('8b6914', 1.0)); c.fill()

    # Ground shadow
    c.save()
    c.scale(1.0, 0.25)
    c.arc(cx, (cy+30)/0.25, int(55*s), 0, 2*math.pi)
    c.restore()
    c.set_source_rgba(0,0,0,0.35); c.fill()


# ── TEXT OVERLAYS using PIL ──────────────────────────────────────────────────
def add_text_overlays(surf):
    # Convert cairo surface to PIL
    buf = surf.get_data()
    pil = Image.frombuffer('RGBA', (TW, TH), bytes(buf), 'raw', 'BGRA', 0, 1)

    draw = ImageDraw.Draw(pil)

    # Try system fonts
    font_paths = [
        '/system/fonts/NotoSansDevanagari-VF.ttf',
        '/system/fonts/Roboto-Bold.ttf',
        '/system/fonts/DroidSans-Bold.ttf',
        '/system/fonts/arial.ttf',
    ]
    def load_font(size):
        for fp in font_paths:
            if os.path.exists(fp):
                try: return ImageFont.truetype(fp, size)
                except: pass
        return ImageFont.load_default()

    # ── TITLE: "आखिरी सिग्नल" ───────────────────────────────────────────────
    title_font = load_font(102)
    title_text = "आखिरी सिग्नल"
    # Shadow
    for dx, dy in [(-3,3),(3,3),(0,4),(-4,0),(4,0)]:
        draw.text((62+dx, 48+dy), title_text, font=title_font, fill=(0,0,0,200))
    # Red glow outline
    for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
        draw.text((62+dx, 48+dy), title_text, font=title_font, fill=(200,20,20,180))
    # Main text — bright orange-red
    draw.text((62, 48), title_text, font=title_font, fill=(255,80,30,255))

    # ── SUBTITLE ─────────────────────────────────────────────────────────────
    sub_font = load_font(42)
    sub_text = "भाग १ — काल्पी जंक्शन"
    draw.text((65, 162), sub_text, font=sub_font, fill=(0,0,0,180))
    draw.text((64, 160), sub_text, font=sub_font, fill=(220,180,80,230))

    # ── HORROR TAGLINE ────────────────────────────────────────────────────────
    tag_font = load_font(34)
    tag_text = "\"ट्रेन रुक नहीं रही...\""
    # Box bg
    bbox = draw.textbbox((0,0), tag_text, font=tag_font)
    bw2 = bbox[2]-bbox[0]; bh2 = bbox[3]-bbox[1]
    draw.rectangle([62, 220, 62+bw2+24, 220+bh2+16], fill=(180,0,0,200))
    draw.text((74, 228), tag_text, font=tag_font, fill=(255,230,200,255))

    # ── BOTTOM LABEL ──────────────────────────────────────────────────────────
    bot_font = load_font(36)
    draw.text((64, TH-80), "GrowKaz", font=bot_font, fill=(0,0,0,160))
    draw.text((62, TH-82), "GrowKaz", font=bot_font, fill=(220,180,60,220))

    # ── EPISODE BADGE ─────────────────────────────────────────────────────────
    ep_font = load_font(28)
    draw.ellipse([TW-170, 25, TW-25, 110], fill=(180,0,0,220), outline=(255,80,30,200), width=3)
    draw.text((TW-150, 42), "Episode", font=load_font(22), fill=(255,220,180,230))
    draw.text((TW-140, 65), "01", font=load_font(32), fill=(255,255,255,255))

    return pil

# ── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    surf, c = make_surface(TW, TH)

    # 1. Sky + stars
    draw_bg(c)

    # 2. Railway tracks + ground + fog
    draw_rails(c)

    # 3. Ghost train headlight glow
    draw_ghost_train(c)

    # 4. Left side: signal post
    draw_signal_post(c, int(TW*0.14), int(TH*0.72), h=180, signal_on=True, color='red')
    draw_signal_post(c, int(TW*0.08), int(TH*0.75), h=140, signal_on=True, color='red')

    # 5. Right side: control room panel
    draw_control_room_panel(c)

    # 6. Rohan — large, left-center, horror expression
    draw_rohan_illustrated(c, cx=int(TW*0.26), cy=int(TH*0.88), scale=2.3,
                            expr='fear', rim_color=hexc_local('4cc9f0', 0.85))

    # 7. Vignette overlay
    vgrd = cairo.RadialGradient(TW/2, TH/2, TH*0.3, TW/2, TH/2, TH*0.85)
    vgrd.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    vgrd.add_color_stop_rgba(1, 0, 0, 0, 0.72)
    c.rectangle(0, 0, TW, TH)
    c.set_source(vgrd)
    c.fill()

    # 8. Red horror tint on bottom 1/3
    red_tint = cairo.LinearGradient(0, TH*0.65, 0, TH)
    red_tint.add_color_stop_rgba(0, 0.5, 0, 0, 0.0)
    red_tint.add_color_stop_rgba(1, 0.5, 0, 0, 0.22)
    c.rectangle(0, TH*0.65, TW, TH*0.35)
    c.set_source(red_tint); c.fill()

    # 9. PIL text overlays
    final_pil = add_text_overlays(surf)

    # 10. Post-process: slight contrast boost
    final_pil = ImageEnhance.Contrast(final_pil).enhance(1.08)

    # Save as PNG
    final_rgb = final_pil.convert('RGB')
    final_rgb.save(OUT, 'PNG', quality=97)
    print(f"✅ Thumbnail saved: {OUT}")
    print(f"   Size: {TW}x{TH} px")

if __name__ == '__main__':
    main()
