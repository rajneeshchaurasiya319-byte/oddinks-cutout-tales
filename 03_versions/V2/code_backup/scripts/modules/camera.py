"""CAMERA module: Smooth push-in on key words, pan between characters, DoF blur, and shake limits."""
import cairo, math
from PIL import Image, ImageFilter
from .core import W, H, hexc, clamp, ease, lerp

MAX_SHAKE_AMP = 1.5

SHOT_PRESETS = {
    'wide':         dict(z0=1.12, z1=1.22, fy=0.52),
    'medium':       dict(z0=1.45, z1=1.58, fy=0.44),
    'medium_close': dict(z0=1.75, z1=1.90, fy=0.38),
    'closeup':      dict(z0=2.15, z1=2.35, fy=0.33),
    'ecu':          dict(z0=3.05, z1=3.35, fy=0.29),
    'reveal':       dict(z0=1.75, z1=1.18, fy=0.45),
}

def blur_layer(c, draw_fn, radius=4.0, scale_down=2):
    """Render draw_fn(offscreen_ctx) and composite with real Gaussian blur (DoF)."""
    sw, sh = max(1, W // scale_down), max(1, H // scale_down)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    ctx = cairo.Context(surf)
    ctx.scale(1 / scale_down, 1 / scale_down)
    draw_fn(ctx)
    surf.flush()
    im = Image.frombuffer("RGBA", (sw, sh), bytes(surf.get_data()), "raw", "BGRA", 0, 1)
    if radius > 0:
        im = im.filter(ImageFilter.GaussianBlur(radius / scale_down))
    if scale_down != 1:
        im = im.resize((W, H), Image.BILINEAR)
    out_surf = cairo.ImageSurface.create_for_data(bytearray(im.tobytes("raw", "BGRA")), cairo.FORMAT_ARGB32, W, H)
    c.save(); c.set_source_surface(out_surf, 0, 0); c.paint(); c.restore()

def shake_offset(t, amp=12.0, freq=28.0, decay=0.0, t0=0.0, max_amp=None):
    """Deterministic handheld micro-shake (dx, dy, drot) with optional shake limit."""
    eff_amp = min(amp, max_amp) if max_amp is not None else amp
    dt = max(0.0, t - t0)
    k = math.exp(-decay * dt) if decay > 0 else 1.0
    dx = eff_amp * k * (0.6*math.sin(t*freq) + 0.4*math.cos(t*freq*1.73 + 1.1))
    dy = eff_amp * k * (0.6*math.cos(t*freq*1.31 + 0.7) + 0.4*math.sin(t*freq*2.11))
    drot = (eff_amp / 1400.0) * k * math.sin(t*freq*0.9 + 0.4)
    return dx, dy, drot

def cam_transform(c, lt, dur, depth=1.0, zoom=(1.0, 1.12), focus=(W/2, H*0.55),
                  drift=6.0, shake=(0.0, 0.0, 0.0), zoom_ease=ease):
    """Apply parallax zoom + drift + optional handheld shake to context c."""
    u = clamp(lt / max(0.001, dur))
    z = lerp(zoom[0], zoom[1], zoom_ease(u))
    zz = 1 + (z - 1) * depth
    fx, fy = focus
    sx, sy, srot = shake
    c.translate(fx + sx * depth, fy + sy * depth)
    c.rotate(srot * depth)
    c.scale(zz, zz)
    c.translate(-fx - lt * drift * depth, -fy)

def keyword_push_in(t, cues, base_zoom=1.0, boost=0.14, ramp=0.35):
    """Compute smooth zoom multiplier that eases in on key word timestamps (t0, t1)."""
    extra = 0.0
    for t0, t1 in cues:
        if t0 <= t <= t1:
            in_u = ease((t - t0) / max(0.05, ramp))
            out_u = 1.0 - ease((t - (t1 - ramp)) / max(0.05, ramp))
            extra = max(extra, boost * min(in_u, out_u))
    return base_zoom + extra

def pan_between(t, t0, t1, focus_a, focus_b, zoom_a=1.45, zoom_b=1.45):
    """Smoothly pan camera focus & zoom from character A to character B instead of jump-cutting."""
    u = ease((t - t0) / max(0.001, t1 - t0))
    fx = lerp(focus_a[0], focus_b[0], u)
    fy = lerp(focus_a[1], focus_b[1], u)
    z = lerp(zoom_a, zoom_b, u)
    return (fx, fy), z

def flash(c, t, t0, dur=0.28, col=(0.85, 0.92, 1.0)):
    """Lightning / shock flash overlay."""
    if t < t0 or t > t0 + dur: return
    u = (t - t0) / dur
    a = (1 - ease(u)) * 0.78
    c.set_source_rgba(col[0], col[1], col[2], a); c.paint()

def fg_silhouette(c, kind='doorframe', blur_r=8.0, col=None):
    """Blurred foreground framing element for cinematic depth."""
    scol = col or hexc('07060b', 0.92)
    def draw_fg(ctx):
        ctx.set_source_rgba(*scol)
        if kind == 'doorframe':
            ctx.rectangle(-40, -40, 165, H + 80); ctx.fill()
            ctx.rectangle(W - 125, -40, 165, H + 80); ctx.fill()
            ctx.rectangle(-40, -40, W + 80, 90); ctx.fill()
        elif kind == 'pillar':
            ctx.rectangle(-30, -40, 190, H + 80); ctx.fill()
        elif kind == 'branch':
            ctx.move_to(-40, 0); ctx.curve_to(180, 80, 320, 190, 440, 260)
            ctx.line_to(380, 290); ctx.curve_to(250, 220, 120, 140, -40, 90); ctx.close_path(); ctx.fill()
            for bx, by, r in ((160, 120, 90), (290, 200, 110), (410, 250, 80)):
                ctx.new_sub_path(); ctx.arc(bx, by, r, 0, 6.3); ctx.fill()
        elif kind == 'bars':
            for bx in (70, 210, W - 210, W - 70):
                ctx.rectangle(bx - 16, -40, 32, H + 80); ctx.fill()
        elif kind == 'table':
            ctx.rectangle(-40, H - 150, W + 80, 200); ctx.fill()
    blur_layer(c, draw_fg, radius=blur_r, scale_down=2)
