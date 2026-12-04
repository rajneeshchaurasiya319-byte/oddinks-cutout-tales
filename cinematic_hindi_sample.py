import sys
SKILL_SCRIPTS = "/data/user/0/ai.antigem/files/home/.gemini/config/skills/growkaz-cutout-tales/scripts"
sys.path.insert(0, SKILL_SCRIPTS)

import cairo
from engine import (
    W, H, hexc, MOODS, character, dust, vignette,
    blur_layer, fg_silhouette, cam_transform, shake_offset,
    rule_banner, parchi, bubble, CAST, EXPR
)
from indian_sets import set_dark_corridor, draw_diya

def verify_all_cast():
    """Smoke-test every character archetype & expression in CAST/EXPR."""
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 320, 320)
    c = cairo.Context(surf)
    for name in CAST:
        character(c, name, 1.2, pose='idle', expr='neutral', rim=hexc('4cc9f0', 0.7), ground_shadow=True)
    for ex in EXPR:
        character(c, 'vikram', 1.2, pose='hold', expr=ex)

def render_cinematic_sample(out_path):
    t = 2.6
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)

    # 1. Background layer with real Depth-of-Field Gaussian Blur + camera push-in
    c.save()
    cam_transform(c, t, 5.0, depth=0.6, zoom=(1.0, 1.10), focus=(960, H*0.46))
    blur_layer(c, lambda ctx: set_dark_corridor(ctx, t, mood='horror'), radius=4.5)
    c.restore()

    # 2. Sharp Midground: Vikram (cyan moonlight rim) & Meera (crimson danger rim)
    c.save()
    shk = shake_offset(t, amp=4.0, freq=22.0)
    cam_transform(c, t, 5.0, depth=1.0, zoom=(1.08, 1.18), focus=(960, H*0.46), shake=shk)
    # Vikram holding the signature Laal Diary with suspicious gaze
    c.save(); c.translate(650, 995); c.scale(1.36, 1.36)
    character(c, 'investigator', t, pose='hold', expr='suspicion',
              rim=hexc('4cc9f0', 0.88), rim_side=1, ground_shadow=True)
    c.restore()

    # Meera in crimson saree with fearful eyes & constricted pupils
    c.save(); c.translate(1075, 995); c.scale(1.32, 1.32)
    character(c, 'meera', t, pose='guard', expr='fear',
              rim=hexc('ff3838', 0.90), rim_side=-1, ground_shadow=True)
    c.restore()

    # Warm flickering diya on floor between them
    draw_diya(c, 865, 995, t, 1.25)
    c.restore()

    # 3. Blurred foreground doorframe silhouette + dust + moody vignette
    fg_silhouette(c, kind='doorframe', blur_r=8.0)
    dust(c, t, MOODS['horror']['dust'])
    vignette(c, 0.70)

    # 4. Hindi Devanagari Rules Horror Overlays (shaped via Pillow + libraqm)
    rule_banner(c, t, 0.2, 6.0, "NIYAM #1", "आधी रात के बाद दरवाज़ा मत खोलना", y=115)
    parchi(c, t, 0.6, 1525, 520, "पुरानी पर्ची", [
        "1. आठवें फेरे पर हाथ छोड़ देना",
        "2. दिया बुझे तो पीछे मत मुड़ना",
        "3. लाल डायरी किसी को मत देना"
    ], w=560, rot=-0.025)
    bubble(c, t, 0.8, 6.0, 325, 255, "ये आवाज़ बाहर से आ रही है...", tip=(190, 140), size=28, maxw=360, rot=-0.02)

    surf.write_to_png(out_path)

if __name__ == "__main__":
    verify_all_cast()
    out = "/sdcard/OddInks/cinematic_hindi_sample.png"
    render_cinematic_sample(out)
    print("Verified all CAST/EXPR & saved:", out)
