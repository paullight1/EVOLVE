#!/usr/bin/env python3
"""Seed the native Xibo brand volume without overwriting customer changes."""
import argparse
import shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent
FILES = ("config.json", "logo.svg", "logo-dark.svg", "logo-icon.svg", "theme.css")
def prepare(target):
    for name in FILES:
        existing = target / name
        if existing.exists() and existing.read_bytes() != (ROOT / "branding" / name).read_bytes():
            raise SystemExit(f"Preserving existing branding; review manually: {existing}")
    target.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        shutil.copyfile(ROOT / "branding" / name, target / name)
    return len(FILES)
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=ROOT / "source/shared/cms/library/brand")
    args = parser.parse_args()
    print(f"Prepared {prepare(args.target)} Evolve brand files in {args.target}")
