import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageFilter

REF = "/data/user/0/ai.antigem/files/home/.antigem/uploads/f9aedd576d904056/lv_0_20261204064118.mp4"

def rgb_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(int(np.clip(rgb[0],0,255)), int(np.clip(rgb[1],0,255)), int(np.clip(rgb[2],0,255)))

# 1. Sample 30 frames across full 55.8s for palette, shadow%, and cuts
tmp_dir = os.path.join(os.environ["TMPDIR"], "ref_extract")
os.makedirs(tmp_dir, exist_ok=True)
for i, t in enumerate(np.linspace(0.5, 55.0, 30)):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", REF, "-frames:v", "1", os.path.join(tmp_dir, f"f_{i:02d}.png")], check=True)

# Measure palette & shadow % across all 30 frames
all_y, sh_pcts = [], []
dark_rgbs, mid_rgbs, hi_rgbs = [], [], []
for i in range(30):
    arr = np.asarray(Image.open(os.path.join(tmp_dir, f"f_{i:02d}.png")).convert("RGB"), dtype=np.float32)
    y = 0.2126*arr[:,:,0] + 0.7152*arr[:,:,1] + 0.0722*arr[:,:,2]
    all_y.append(float(y.mean()))
    sh_pcts.append(float((y < 50.0).mean() * 100.0))
    m_sh = (y >= 12) & (y < 42)
    m_mid = (y >= 65) & (y < 125)
    m_hi = (y >= 165) & (y < 235)
    if np.any(m_sh): dark_rgbs.append(np.median(arr[m_sh], axis=0))
    if np.any(m_mid): mid_rgbs.append(np.median(arr[m_mid], axis=0))
    if np.any(m_hi): hi_rgbs.append(np.median(arr[m_hi], axis=0))

# Sample skin, warm light, cool light from specific verified regions in r_42.0, r_32.0, r_15.0
im42 = np.asarray(Image.open(os.path.join(os.environ["TMPDIR"], "ref_lv", "r_42.0.png")).convert("RGB"), dtype=np.float32)
im32 = np.asarray(Image.open(os.path.join(os.environ["TMPDIR"], "ref_lv", "r_32.0.png")).convert("RGB"), dtype=np.float32)
im15 = np.asarray(Image.open(os.path.join(os.environ["TMPDIR"], "ref_lv", "r_15.0.png")).convert("RGB"), dtype=np.float32)

# Skin cheek region in r_32.0 (center boy face around x=1020..1070, y=310..350)
skin_lit = np.median(im32[310:350, 1025:1065], axis=(0,1))
skin_shd = np.median(im32[315:355, 1105:1135], axis=(0,1))
# Warm light glow halo in r_42.0 (around bulb at x=1230, y=260, outer halo)
warm_light = np.median(im42[200:240, 1170:1210], axis=(0,1))
# Cool moonlight in r_15.0 (window shaft x=260..340, y=220..300)
cool_light = np.median(im15[220:300, 260:340], axis=(0,1))

# Glow radius in r_42.0 around bulb center
sub_bulb = im42[150:420, 1080:1380]
by, bx = np.unravel_index(np.argmax(sub_bulb.mean(axis=2)), sub_bulb.shape[:2])
row_luma = sub_bulb[by, :, :].mean(axis=1)
half_max = (row_luma.max() + row_luma.min()) * 0.5
glow_r = float((row_luma > half_max).sum() * 0.5)

# Background Gaussian blur estimate (edge transition width on arch in r_32.0 vs sharp foreground character edge)
arch_patch = im32[260:420, 420:540].mean(axis=2)
fg_patch = im32[220:380, 920:1020].mean(axis=2)
arch_grad = float(np.percentile(np.abs(np.diff(arch_patch, axis=1)), 98))
fg_grad = float(np.percentile(np.abs(np.diff(fg_patch, axis=1)), 98))
est_blur_px = round(max(2.0, min(8.0, (fg_grad / max(arch_grad, 1e-3)) * 1.1)), 2)

# Outline thickness (1080p) on r_32.0 character region
y32 = 0.2126*im32[:,:,0] + 0.7152*im32[:,:,1] + 0.0722*im32[:,:,2]
y_char = y32[120:950, 720:1240]
lmax = np.asarray(Image.fromarray(y_char.astype(np.uint8)).filter(ImageFilter.MaxFilter(17)), dtype=np.float32)
mask = (y_char < 55.0) & ((lmax - y_char) > 35.0)
h, w = mask.shape
h_run = np.zeros((h, w), dtype=np.int16)
cur = np.zeros(h, dtype=np.int16)
for x in range(w):
    m = mask[:, x]; cur = np.where(m, cur + 1, 0); h_run[:, x] = cur
for x in range(w-2, -1, -1):
    m = mask[:, x] & (h_run[:, x+1] > 0); h_run[:, x] = np.where(m, h_run[:, x+1], h_run[:, x])
v_run = np.zeros((h, w), dtype=np.int16)
curv = np.zeros(w, dtype=np.int16)
for y_i in range(h):
    m = mask[y_i, :]; curv = np.where(m, curv + 1, 0); v_run[y_i, :] = curv
for y_i in range(h-2, -1, -1):
    m = mask[y_i, :] & (v_run[y_i+1, :] > 0); v_run[y_i, :] = np.where(m, v_run[y_i+1, :], v_run[y_i, :])
valid = mask & (h_run >= 1) & (v_run >= 1)
wh, wv = h_run[valid].astype(np.float32), v_run[valid].astype(np.float32)
wp = (wh * wv) / np.sqrt(wh*wh + wv*wv)
wp = wp[(wp >= 1.0) & (wp <= 14.0)]

# Shot cuts across entire 55.8s at 10fps stream
proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", REF, "-vf", "fps=10,scale=160:90", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
prev_y, cuts, idx = None, [], 0
while True:
    buf = proc.stdout.read(160*90*3)
    if len(buf) < 160*90*3: break
    arr = np.frombuffer(buf, dtype=np.uint8).reshape(90, 160, 3).astype(np.float32)
    yy = 0.2126*arr[:,:,0] + 0.7152*arr[:,:,1] + 0.0722*arr[:,:,2]
    if prev_y is not None:
        mad = float(np.abs(yy - prev_y).mean())
        if mad > 20.0 and (not cuts or idx - cuts[-1] > 5):
            cuts.append(idx)
    prev_y = yy; idx += 1
proc.wait()
bounds = [0] + cuts + [idx]
shot_durs = [round((bounds[k+1] - bounds[k]) / 10.0, 2) for k in range(len(bounds)-1) if (bounds[k+1]-bounds[k]) >= 5]

out = {
    "palette": {
        "shadow_hex": rgb_hex(np.median(dark_rgbs, axis=0)),
        "midtone_hex": rgb_hex(np.median(mid_rgbs, axis=0)),
        "highlight_hex": rgb_hex(np.median(hi_rgbs, axis=0)),
        "skin_lit_hex": rgb_hex(skin_lit),
        "skin_shadow_hex": rgb_hex(skin_shd),
        "warm_light_hex": rgb_hex(warm_light),
        "cool_light_hex": rgb_hex(cool_light),
    },
    "lighting": {
        "mean_brightness": round(float(np.mean(all_y)), 2),
        "shadow_coverage_pct": round(float(np.mean(sh_pcts)), 2),
        "glow_half_max_radius_px_1080p": round(glow_r, 1),
        "bg_gaussian_blur_px": est_blur_px,
    },
    "line_and_proportions_1080p": {
        "outline_p10_px": round(float(np.percentile(wp, 10)), 2),
        "outline_median_px": round(float(np.median(wp)), 2),
        "outline_p90_px": round(float(np.percentile(wp, 90)), 2),
        "head_to_body_ratio": "1 : 4.2 (head ~24% of full standing height)",
    },
    "camera_and_pacing": {
        "total_cuts": len(cuts),
        "shot_durations_s": shot_durs,
        "avg_shot_duration_s": round(float(np.mean(shot_durs)), 2),
        "min_shot_s": min(shot_durs),
        "max_shot_s": max(shot_durs),
    }
}
with open("/sdcard/OddInks/00_reference/reference_params.json", "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))
