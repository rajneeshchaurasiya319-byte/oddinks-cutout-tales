"""Step 4 Version Control Snapshot Helper for growkaz-cutout-tales.
Saves an immutable snapshot of SKILL.md, UPGRADE_FRAMEWORK.md, modules/, scripts/, examples/
before/after every skill change so any version can be restored in 1 step.
"""
import argparse
import datetime
import os
import shutil

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_VERSIONS_DIR = "/storage/emulated/0/SKILLSSS /versions"


def save_version(tag, note="", versions_root=DEFAULT_VERSIONS_DIR):
    dest = os.path.join(versions_root, tag)
    if os.path.exists(dest):
        raise FileExistsError(f"Version '{tag}' already exists at {dest}. Never overwrite old versions!")
    os.makedirs(dest, exist_ok=True)
    for fname in ("SKILL.md", "LICENSE.txt", "UPGRADE_FRAMEWORK.md"):
        src = os.path.join(SKILL_DIR, fname)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dest, fname))
    for dname in ("modules", "scripts", "examples"):
        src = os.path.join(SKILL_DIR, dname)
        if os.path.exists(src):
            shutil.copytree(src, os.path.join(dest, dname), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    with open(os.path.join(dest, "VERSION.txt"), "w") as f:
        f.write(f"{tag} - {note} (saved {datetime.datetime.now().isoformat(timespec='seconds')})\n")
    return dest


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tag", help="Version folder name, e.g. v4_shadow_lift")
    ap.add_argument("--note", default="", help="Short summary of changes")
    ap.add_argument("--root", default=DEFAULT_VERSIONS_DIR, help="Versions directory")
    a = ap.parse_args()
    out = save_version(a.tag, a.note, a.root)
    print("Saved version snapshot:", out)
