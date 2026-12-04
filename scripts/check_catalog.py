#!/usr/bin/env python3
"""Validate all product mappings, pinned sources and retained upstream files."""

import argparse
import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


def check(require_git_index=False, new_import=False):
    errors = []
    catalog = json.loads((ROOT / "catalog/products.json").read_text())
    source_lock = json.loads((ROOT / "catalog/sources.lock.json").read_text())
    products = catalog["products"]
    sources = source_lock["sources"]
    source_ids = {s["id"] for s in sources}
    if len(products) != 50:
        errors.append(f"Expected 50 requested products, found {len(products)}")
    if len(source_ids) != len(sources):
        errors.append("Duplicate source ID")
    all_products = products + catalog["additional_existing_products"]
    if len({p["id"] for p in all_products}) != len(all_products):
        errors.append("Duplicate product ID")
    if [p["priority"] for p in products] != list(range(1, 21)) + list(range(151, 181)):
        errors.append("Product priorities must remain 1 through 20 followed by 151 through 180")

    if new_import:
        all_products = [p for p in products if p["priority"] >= 151]
        sources = [s for s in sources if s.get("import_batch") == "151-180"]
        if len(all_products) != 30 or not sources:
            errors.append("New import must contain all 30 requested categories and source records")

    def local_path(raw):
        path = PurePosixPath(raw)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Path must stay within the repository: {raw}")
        return ROOT.joinpath(*path.parts)

    tracked = None
    if require_git_index:
        tracked = set(subprocess.check_output(
            ["git", "ls-files", "-z"], cwd=ROOT).decode().rstrip("\0").split("\0"))

    for p in all_products:
        if not re.fullmatch(r"evolve[a-z]+", p["id"]):
            errors.append(f"Invalid Evolve product ID: {p['id']}")
        if not p["name"].startswith("Evolve "):
            errors.append(f"Missing Evolve display name: {p['id']}")
        for field in ("directory", "readme", "profile"):
            if field in p and not local_path(p[field]).exists():
                errors.append(f"{p['id']}: missing {p[field]}")
        if tracked is not None:
            for field in ("readme", "profile"):
                if p.get(field) and p[field] not in tracked:
                    errors.append(f"{p['id']}: metadata omitted from Git index: {p[field]}")
            for field in ("tokens", "logo"):
                raw = p.get("branding", {}).get(field)
                if raw and raw not in tracked:
                    errors.append(f"{p['id']}: brand asset omitted from Git index: {raw}")
        for sid in p["sources"]:
            if sid not in source_ids:
                errors.append(f"{p['id']}: unknown source {sid}")
        if "profile" in p and local_path(p["profile"]).is_file():
            profile = json.loads(local_path(p["profile"]).read_text())
            if profile.get("catalog_id") != p["id"] or profile.get("display_name") != p["name"]:
                errors.append(f"{p['id']}: profile identity disagrees with catalogue")
        for field in ("tokens", "extension"):
            raw = p.get("branding", {}).get(field)
            if raw and not local_path(raw).exists():
                errors.append(f"{p['id']}: missing branding {raw}")

    verified_paths = 0
    for source in sources:
        sid = source["id"]
        base = local_path(source["directory"])
        if not base.is_dir():
            errors.append(f"{sid}: missing source directory")
            continue
        if (base / ".git").exists():
            errors.append(f"{sid}: nested .git metadata must not be imported")
        if not re.fullmatch(r"[a-f0-9]{40}", source["commit"]):
            errors.append(f"{sid}: source commit must be an exact SHA")
        if not local_path(source["provenance"]).is_file():
            errors.append(f"{sid}: missing provenance")
        if tracked is not None and source["provenance"] not in tracked:
            errors.append(f"{sid}: provenance omitted from Git index")
        for filename, expected_hash in source["license_files"].items():
            license_file = local_path(source["directory"] + "/" + filename)
            if not license_file.is_file():
                errors.append(f"{sid}: missing licence/notice {filename}")
            elif hashlib.sha256(license_file.read_bytes()).hexdigest() != expected_hash:
                errors.append(f"{sid}: licence/notice changed: {filename}")
        if "tracked_file_list" not in source:
            continue
        if tracked is not None and source["tracked_file_list"] not in tracked:
            errors.append(f"{sid}: inventory omitted from Git index")
        compressed = local_path(source["tracked_file_list"]).read_bytes()
        if hashlib.sha256(compressed).hexdigest() != source["tracked_file_list_sha256"]:
            errors.append(f"{sid}: upstream file-list hash changed")
            continue
        paths = json.loads(gzip.decompress(compressed))
        if len(paths) != source["upstream_tracked_files"] or len(paths) != len(set(paths)):
            errors.append(f"{sid}: upstream file count/uniqueness mismatch")
        for relative in paths:
            full_name = source["directory"] + "/" + relative
            path = local_path(full_name)
            if not path.exists() and not path.is_symlink():
                errors.append(f"{sid}: missing upstream path {relative}")
            submodule_id = source.get("expanded_submodules", {}).get(relative)
            if submodule_id:
                child = next((s for s in sources if s["id"] == submodule_id), None)
                if child is None or child["directory"] != full_name:
                    errors.append(f"{sid}: invalid expanded submodule {relative}")
            if tracked is not None and full_name not in tracked and not submodule_id:
                errors.append(f"{sid}: source path omitted from Git index: {relative}")
            verified_paths += 1
    for raw in ([] if new_import else source_lock.get("additional_distribution_metadata", [])):
        if not local_path(raw).is_file():
            errors.append(f"Missing distribution metadata: {raw}")
    if errors:
        for error in errors[:60]:
            print(f"ERROR: {error}", file=sys.stderr)
        if len(errors) > 60:
            print(f"... plus {len(errors) - 60} further errors", file=sys.stderr)
        return 1
    print(f"Verified {len(all_products)} catalogue entries, {len(sources)} source records, "
          f"{verified_paths:,} upstream paths and preserved licence hashes.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-git-index", action="store_true",
                        help="Also ensure upstream tracked files are staged/committed.")
    parser.add_argument("--new-import", action="store_true",
                        help="Verify only categories 151–180 and their new source snapshots (for sparse checkouts).")
    args = parser.parse_args()
    raise SystemExit(check(args.require_git_index, args.new_import))
