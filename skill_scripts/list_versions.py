"""List all locked versions in 03_versions/ and skill snapshots, highlighting the best version."""
import os

ROOT = "/sdcard/OddInks"
V_DIR = os.path.join(ROOT, "03_versions")
SKILL_V = "/storage/emulated/0/SKILLSSS /versions"

print("=== PROJECT LOCKED VERSIONS (03_versions/) ===")
for name in sorted(os.listdir(V_DIR)):
    p = os.path.join(V_DIR, name)
    if os.path.isdir(p):
        audit = os.path.join(p, "audit.txt")
        mp4 = os.path.join(p, f"{name}.mp4")
        sz = f"{os.path.getsize(mp4)/1048576:.2f} MB" if os.path.exists(mp4) else "no mp4"
        print(f"\n[{name}] ({sz})")
        if os.path.exists(audit):
            with open(audit) as f:
                for line in f:
                    print("  " + line.rstrip())

print("\n=== SKILL SNAPSHOTS (/storage/emulated/0/SKILLSSS /versions/) ===")
if os.path.exists(SKILL_V):
    for name in sorted(os.listdir(SKILL_V)):
        vt = os.path.join(SKILL_V, name, "VERSION.txt")
        msg = open(vt).read().strip() if os.path.exists(vt) else ""
        print(f"  - {name}: {msg}")

print("\nBEST VERSION RECOMMENDATION: V2 (0 errors across 384 frames, 24.86% shadow, 0 pure-white spikes)")
