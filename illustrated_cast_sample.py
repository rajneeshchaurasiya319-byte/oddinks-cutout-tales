import sys
SKILL_SCRIPTS = "/data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts"
sys.path.insert(0, SKILL_SCRIPTS)

import cairo
from engine import (
    W, H, hexc, MOODS, sky, glow, character, vignette, dust, tag, CAST, EXPR
)

def render_showcase(out_path):
    t = 2.0
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)

    sky(c, MOODS['horror'])
    glow(c, W/2, H*0.45, 220, (0.35, 0.22, 0.18), 0.35, 4.5)

    # 4 close-up / bust portraits across the frame
    panels = [
        ("meera",  300,  "happy",     "MEERA",  "Wife / Dulhan",   hexc('ff8a4c', 0.85), 1),
        ("boy",    740,  "suspicion", "AARAV",  "Boy / Hero",      hexc('4cc9f0', 0.85), 1),
        ("dadi",   1180, "dread",     "DADI",   "Budhi / Elder",   hexc('ff4d4d', 0.82), -1),
        ("pandit", 1620, "intense",   "PANDIT", "Elder / Pujari",  hexc('ffd166', 0.82), -1),
    ]
    for name, cx, expr, title, sub, rim_col, rside in panels:
        c.save()
        # Bust close-up framing (scale 2.35, feet well below bottom)
        c.translate(cx, 1520)
        c.scale(2.35, 2.35)
        character(c, name, t, pose='idle', expr=expr, rim=rim_col, rim_side=rside)
        c.restore()

    dust(c, t, MOODS['horror']['dust'])
    vignette(c, 0.65)

    for _, cx, _, title, sub, _, _ in panels:
        tag(c, t, 0.2, cx, 955, title, sub, rot=0.0)

    surf.write_to_png(out_path)

if __name__ == "__main__":
    # Verify all CAST + EXPR still render cleanly
    s0 = cairo.ImageSurface(cairo.FORMAT_RGB24, 200, 200)
    ctx0 = cairo.Context(s0)
    for n in CAST:
        character(ctx0, n, 1.0, pose='idle', expr='neutral', rim=hexc('4cc9f0', 0.7), ground_shadow=True)
    for e in EXPR:
        character(ctx0, 'meera', 1.0, pose='idle', expr=e)
        character(ctx0, 'boy', 1.0, pose='idle', expr=e)

    out = "/sdcard/OddInks/illustrated_cast_sample.png"
    render_showcase(out)
    print("Verified & saved:", out)
