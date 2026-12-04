import sys
SKILL_SCRIPTS = "/data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts"
sys.path.insert(0, SKILL_SCRIPTS)

import cairo
from engine import (
    W, H, hexc, MOODS, character, dust, vignette,
    blur_layer, tag, stamp, bubble
)
from indian_sets import set_haveli

def render_sample(out_path):
    t = 2.4
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)

    # Subtle background Depth-of-Field blur on the dusk haveli courtyard
    blur_layer(c, lambda ctx: set_haveli(ctx, t, mood='haveli_dusk', festive=True, diyas=True), radius=2.6)

    # Vikram (husband) & Meera (wife) using the upgraded illustrated facial structure
    c.save(); c.translate(735, 985); c.scale(1.38, 1.38)
    character(c, 'vikram', t, pose='present', expr='happy',
              rim=hexc('ffb44c', 0.85), rim_side=1, ground_shadow=True)
    c.restore()

    c.save(); c.translate(1185, 985); c.scale(1.32, 1.32)
    character(c, 'meera', t, pose='hips', expr='happy',
              rim=hexc('ff8a4c', 0.85), rim_side=-1, ground_shadow=True)
    c.restore()

    dust(c, t, MOODS['haveli_dusk']['dust'])
    vignette(c, 0.56)

    # Non-overlapping overlays
    tag(c, t, 0.4, 220, 665, "VIKRAM", "the husband", rot=-0.04)
    tag(c, t, 0.8, 1700, 240, "MEERA", "the wife", rot=0.04)
    stamp(c, t, 1.1, 1700, 665, "FESTIVE SEASON", rot=0.05, col=(0.76, 0.16, 0.14, 1), size=28)
    bubble(c, t, 1.2, 6.0, 490, 232, "दिवाली के दीये तैयार हैं!", tip=(215, 132), size=28, maxw=420, rot=-0.02)

    surf.write_to_png(out_path)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/sdcard/OddInks/indian_couple_sample.png"
    render_sample(out)
    print("Saved:", out)
