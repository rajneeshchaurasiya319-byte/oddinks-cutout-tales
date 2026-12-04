"""Step 2 Measure -> Compare -> Fix quantitative frame analyzer.
Usage:
  python3 measure_compare.py <ref_frames_dir> <test_frames_dir> [<test2_frames_dir> ...]
  python3 measure_compare.py --videos <ref.mp4> <test.mp4> [--n 20]
"""
import argparse
import glob
import os
import subprocess
import tempfile
import numpy as np
from PIL import Image, ImageFilter


def stroke_widths_at_720p(y_img):
    """Estimate perpendicular ink outline widths (px @ 720p) using local-contrast mask + H/V run lengths."""
    pil_y = Image.fromarray(y_img.astype(np.uint8), mode="L")
    local_max = np.asarray(pil_y.filter(ImageFilter.MaxFilter(15)), dtype=np.float32)
    mask = (y_img < 65.0) & ((local_max - y_img) > 30.0)
    h, w = mask.shape

    h_run = np.zeros((h, w), dtype=np.int16)
    cur = np.zeros(h, dtype=np.int16)
    for x in range(w):
        m = mask[:, x]
        cur = np.where(m, cur + 1, 0)
        h_run[:, x] = cur
    for x in range(w - 2, -1, -1):
        m = mask[:, x] & (h_run[:, x + 1] > 0)
        h_run[:, x] = np.where(m, h_run[:, x + 1], h_run[:, x])

    v_run = np.zeros((h, w), dtype=np.int16)
    cur_v = np.zeros(w, dtype=np.int16)
    for y in range(h):
        m = mask[y, :]
        cur_v = np.where(m, cur_v + 1, 0)
        v_run[y, :] = cur_v
    for y in range(h - 2, -1, -1):
        m = mask[y, :] & (v_run[y + 1, :] > 0)
        v_run[y, :] = np.where(m, v_run[y + 1, :], v_run[y, :])

    valid = mask & (h_run >= 1) & (v_run >= 1)
    if not np.any(valid):
        return np.array([], dtype=np.float32)
    wh = h_run[valid].astype(np.float32)
    wv = v_run[valid].astype(np.float32)
    w_perp = (wh * wv) / np.sqrt(wh * wh + wv * wv)
    return w_perp[(w_perp >= 0.8) & (w_perp <= 12.0)]


def analyze_folder(folder):
    paths = sorted(glob.glob(os.path.join(folder, "*.png")) + glob.glob(os.path.join(folder, "*.jpg")))
    if not paths:
        raise FileNotFoundError(f"No PNG/JPG frames found in {folder}")

    b_list, sh_list, cr_list, sat_list, rms_list, rng_list = [], [], [], [], [], []
    om_list, os_list, ocv_list, oiqr_list = [], [], [], []

    for p in paths:
        im = Image.open(p).convert("RGB")
        if im.size != (1280, 720):
            im = im.resize((1280, 720), Image.Resampling.LANCZOS)
        arr = np.asarray(im, dtype=np.float32)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

        y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        b_list.append(float(y.mean()))
        sh_list.append(float((y < 50.0).mean() * 100.0))
        cr_list.append(float((y < 20.0).mean() * 100.0))

        cmax = np.maximum(np.maximum(r, g), b)
        cmin = np.minimum(np.minimum(r, g), b)
        sat = np.where(cmax > 1.0, (cmax - cmin) / np.maximum(cmax, 1e-6), 0.0) * 100.0
        sat_list.append(float(sat.mean()))

        rms_list.append(float(y.std()))
        p5, p95 = np.percentile(y, [5, 95])
        rng_list.append(float(p95 - p5))

        ws = stroke_widths_at_720p(y)
        if len(ws) > 50:
            m = float(ws.mean())
            sd = float(ws.std())
            q25, q75 = np.percentile(ws, [25, 75])
            om_list.append(m)
            os_list.append(sd)
            ocv_list.append(float(sd / max(m, 1e-6) * 100.0))
            oiqr_list.append(float(q75 - q25))

    return {
        "frames": len(paths),
        "brightness": float(np.mean(b_list)),
        "shadow_pct": float(np.mean(sh_list)),
        "crushed_pct": float(np.mean(cr_list)),
        "saturation_pct": float(np.mean(sat_list)),
        "contrast_rms": float(np.mean(rms_list)),
        "contrast_p95_p5": float(np.mean(rng_list)),
        "outline_mean_px": float(np.mean(om_list)) if om_list else 0.0,
        "outline_std_px": float(np.mean(os_list)) if os_list else 0.0,
        "outline_cv_pct": float(np.mean(ocv_list)) if ocv_list else 0.0,
        "outline_iqr_px": float(np.mean(oiqr_list)) if oiqr_list else 0.0,
    }


def extract_video_frames(video_path, out_dir, n=20):
    os.makedirs(out_dir, exist_ok=True)
    dur_s = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", video_path],
        text=True,
    ).strip()
    dur = float(dur_s)
    for i, t in enumerate(np.linspace(dur * 0.05, dur * 0.95, n)):
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", video_path, "-frames:v", "1",
             os.path.join(out_dir, f"f_{i:02d}.png"), "-loglevel", "error"],
            check=True,
        )


def print_comparison(ref_stats, others):
    keys = [
        "brightness", "shadow_pct", "crushed_pct", "saturation_pct",
        "contrast_rms", "contrast_p95_p5", "outline_mean_px",
        "outline_std_px", "outline_cv_pct", "outline_iqr_px",
    ]
    header = f"{'metric':18s} | {'Ref':>8s}" + "".join(f" | {lbl:>17s}" for lbl, _ in others)
    print(header)
    print("-" * len(header))
    for k in keys:
        rv = ref_stats[k]
        row = f"{k:18s} | {rv:8.2f}"
        for _, st in others:
            vv = st[k]
            rel = ((vv - rv) / max(abs(rv), 1e-6)) * 100.0
            row += f" | {vv:7.2f} ({rel:+6.2f}%)"
        print(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+", help="Frame directories (first = reference) or MP4s if --videos")
    ap.add_argument("--videos", action="store_true", help="Treat inputs as MP4 files and sample frames")
    ap.add_argument("--n", type=int, default=20, help="Frames per video when --videos is set")
    args = ap.parse_args()

    if args.videos:
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
            dirs = []
            for idx, vp in enumerate(args.inputs):
                d = os.path.join(td, f"set_{idx}")
                extract_video_frames(vp, d, n=args.n)
                dirs.append((os.path.basename(vp), analyze_folder(d)))
            print_comparison(dirs[0][1], dirs[1:])
    else:
        stats = [(os.path.basename(os.path.abspath(d)), analyze_folder(d)) for d in args.inputs]
        print_comparison(stats[0][1], stats[1:])


if __name__ == "__main__":
    main()
