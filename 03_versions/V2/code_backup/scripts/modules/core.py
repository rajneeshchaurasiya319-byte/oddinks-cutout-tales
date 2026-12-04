"""Core math, Cairo geometry, and Devanagari/Latin text primitives."""
import cairo, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
LINE = (0.17, 0.11, 0.09)
FONT = "Poppins"
DEVA_FONT = "/system/fonts/NotoSansDevanagari-VF.ttf"
DEVA_SERIF = "/system/fonts/NotoSerifDevanagari-VF.ttf"
LATIN_FONT = "/system/fonts/Roboto-Regular.ttf"

def hexc(h, a=1):
    h = h.lstrip('#'); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(t): t = clamp(t); return t*t*(3-2*t)
def ease_out(t): t = clamp(t); return 1 - (1 - t)**3
def back_out(t):
    t = clamp(t); c = 2.2; return 1 + (c+1)*(t-1)**3 + c*(t-1)**2
def lerp(a, b, t): return a + (b-a)*t
def S(s): return max(s, 0.001)

def rrect(c, x, y, w, h, r):
    r = min(r, w/2, h/2); c.new_sub_path()
    c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 3*math.pi/2); c.close_path()

def poly(c, pts):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()

def stroke(c, w=3.2, col=LINE):
    c.set_source_rgba(*(col if len(col) == 4 else (*col, 1)))
    c.set_line_width(w); c.set_line_join(1); c.set_line_cap(1); c.stroke()

def fs(c, col, lw=3.2):
    c.set_source_rgba(*(col if len(col) == 4 else (*col, 1))); c.fill_preserve(); stroke(c, lw)

def shade(c, path_fn, shadow_fn, base, dark, lw=3.2):
    path_fn(); c.set_source_rgba(*(base if len(base) == 4 else (*base, 1))); c.fill_preserve()
    c.save(); c.clip(); shadow_fn(); c.set_source_rgba(*(dark if len(dark) == 4 else (*dark, 1))); c.fill(); c.restore()
    path_fn(); stroke(c, lw)

def brush_shade(c, path_fn, base, dark, shadow_fn=None, grad_fn=None, w_tl=1.5, w_br=3.5, col=LINE):
    """Tapered brush-style fill + outline (thicker bottom-right ~3.5px, thinner top-left ~1.5px)."""
    shift = max(0.0, (w_br - w_tl) * 0.5)
    if shift > 0.05:
        c.save(); c.translate(shift, shift); path_fn(); stroke(c, w_br, col); c.restore()
    path_fn()
    if grad_fn is not None:
        c.set_source(grad_fn())
    else:
        c.set_source_rgba(*(base if len(base) == 4 else (*base, 1)))
    c.fill_preserve()
    if shadow_fn is not None:
        c.save(); c.clip(); shadow_fn()
        c.set_source_rgba(*(dark if len(dark) == 4 else (*dark, 1))); c.fill(); c.restore()
    path_fn(); stroke(c, w_tl, col)

def darker(col, k=0.78):
    return (col[0]*k, col[1]*k, col[2]*k, col[3] if len(col) > 3 else 1)

def font(c, size, bold=True):
    c.select_font_face(FONT, 0, 1 if bold else 0); c.set_font_size(size)

def text_c(c, txt, x, y, size, col=LINE, bold=True):
    font(c, size, bold); e = c.text_extents(txt)
    c.move_to(x - e.width/2 - e.x_bearing, y); c.set_source_rgba(*(col if len(col) == 4 else (*col, 1))); c.show_text(txt)

def wrap(c, txt, size, maxw, bold=True):
    font(c, size, bold); words = txt.split(); lines = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if c.text_extents(t).x_advance > maxw and cur: lines.append(cur); cur = w_
        else: cur = t
    if cur: lines.append(cur)
    return lines

def _has_devanagari(txt):
    return any('\u0900' <= ch <= '\u097f' for ch in txt)

_FONT_CACHE = {}
_HINDI_CACHE = {}

def _pil_font(size, bold=True, devanagari=False, serif=False):
    path = (DEVA_SERIF if serif else DEVA_FONT) if devanagari else LATIN_FONT
    key = (path, int(size), bool(bold), bool(devanagari))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    try:
        f = ImageFont.truetype(path, int(size))
        if bold and devanagari:
            try: f.set_variation_by_axes([700, 100])
            except Exception: pass
    except Exception:
        f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f

def hindi_text(c, txt, x, y, size=40, col=(1, 1, 1, 1), bold=True, align='center', maxw=None, serif=False, shadow=True, outline_w=0, outline_col=(0, 0, 0, 235)):
    """Render properly shaped Devanagari/Hindi or mixed Unicode text via Pillow+raqm onto Cairo (cached)."""
    rgba = tuple(int(clamp(v)*255) for v in (col if len(col) == 4 else (*col, 1)))
    oc_rgba = tuple(int(v) for v in (outline_col if len(outline_col) == 4 else (*outline_col, 235)))
    key = (txt, int(size), rgba, bool(bold), align, maxw, bool(serif), bool(shadow), int(outline_w), oc_rgba)
    if key in _HINDI_CACHE:
        surf, tw, th = _HINDI_CACHE[key]
    else:
        f = _pil_font(size, bold=bold, devanagari=_has_devanagari(txt), serif=serif)
        dummy = Image.new("RGBA", (8, 8))
        d0 = ImageDraw.Draw(dummy)
        lines = []
        if maxw:
            cur = ""
            for w_ in txt.split():
                cand = (cur + " " + w_).strip()
                bb = d0.textbbox((0, 0), cand, font=f)
                if (bb[2] - bb[0]) > maxw and cur:
                    lines.append(cur); cur = w_
                else:
                    cur = cand
            if cur: lines.append(cur)
        else:
            lines = txt.split("\n")

        pad = int(outline_w) * 2
        line_h = int(size * 1.32)
        widths = [max(4, d0.textbbox((0, 0), l, font=f)[2] - d0.textbbox((0, 0), l, font=f)[0]) for l in lines]
        tw = max(widths) + 24 + pad * 2
        th = max(int(size * 1.6), len(lines) * line_h + 18 + pad * 2)
        img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        for i, l in enumerate(lines):
            w_l = widths[i]
            lx = 12 + pad if align == 'left' else (tw - 12 - pad - w_l if align == 'right' else (tw - w_l) // 2)
            ly = 6 + pad + i * line_h
            if shadow:
                draw.text((lx + 2, ly + 3), l, font=f, fill=(10, 6, 12, int(rgba[3]*0.55)))
            if outline_w > 0:
                draw.text((lx, ly), l, font=f, fill=rgba, stroke_width=int(outline_w), stroke_fill=oc_rgba)
            else:
                draw.text((lx, ly), l, font=f, fill=rgba)

        bgra = img.convert("RGBa").tobytes("raw", "BGRa")
        surf = cairo.ImageSurface.create_for_data(bytearray(bgra), cairo.FORMAT_ARGB32, tw, th)
        if len(_HINDI_CACHE) > 256:
            _HINDI_CACHE.clear()
        _HINDI_CACHE[key] = (surf, tw, th)
    ox = x - (12 if align == 'left' else (tw - 12 if align == 'right' else tw / 2))
    oy = y - size * 0.95
    c.save(); c.set_source_surface(surf, ox, oy); c.paint(); c.restore()
    return tw, th

def pop(t, t0, d=0.28):
    return back_out((t - t0)/d)

def shadow_rect(c, x, y, w, h, r, a=0.3):
    c.save(); c.translate(6, 8); rrect(c, x, y, w, h, r); c.set_source_rgba(0, 0, 0, a); c.fill(); c.restore()
