#!/usr/bin/env python3
"""Fetch a pinned official openMAINT runtime and add Evolve co-brand assets.

The complete corresponding CMDBuild source is vendored in ../core. The exact
openMAINT models/workflows are in ../resources/database. No upstream branding,
licence, or legal notice is removed. The large compiled WAR is not committed.
"""
from __future__ import annotations
import argparse
import hashlib
import lzma
import json
from pathlib import Path
import shutil
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
URL = "https://downloads.sourceforge.net/project/openmaint/2.4/Core%20updates/openmaint-2.4-4.3.0/openmaint-2.4.2-4.3.0.war"
SHA256 = "e26f0da2c79cfb0cfe5b649778752d376a9783e07676a1e398064d1c92afc048"

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--war", type=Path, help="Use an already downloaded exact upstream WAR")
    args = parser.parse_args()
    runtime = ROOT / "runtime"
    runtime.mkdir(exist_ok=True)
    original = args.war or runtime / "openmaint-upstream.war"
    if not original.exists():
        temp = original.with_suffix(".part")
        with urllib.request.urlopen(URL, timeout=60) as source, temp.open("wb") as target:
            shutil.copyfileobj(source, target)
        if digest(temp) != SHA256:
            temp.unlink()
            raise SystemExit("Upstream WAR SHA-256 mismatch; no runtime was prepared.")
        temp.replace(original)
    if digest(original) != SHA256:
        raise SystemExit("Upstream WAR SHA-256 mismatch; use the exact pinned release.")
    output = runtime / "openmaint.war"
    temporary = runtime / "openmaint.war.part"
    with zipfile.ZipFile(original) as source:
        candidates = [name for name in source.namelist() if name in ("ui/index.html", "index.html")]
        if "ui/index.html" in candidates:
            index = "ui/index.html"
        elif "index.html" in candidates:
            index = "index.html"
        else:
            raise SystemExit("Runtime has no expected UI index; inspect before adapting this script.")
        prefix = index.rsplit("/", 1)[0] + "/" if "/" in index else ""
        html = source.read(index).decode("utf-8")
        if "</head>" not in html:
            raise SystemExit("Cannot identify the UI head; original package remains unchanged.")
        html = html.replace("</head>", '<link rel="stylesheet" href="evolve-branding.css">\n<script src="evolve-branding.js" defer></script>\n</head>', 1)
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as target:
            for info in source.infolist():
                if info.filename == index:
                    target.writestr(info, html)
                else:
                    with source.open(info) as src, target.open(info, "w") as dst:
                        shutil.copyfileobj(src, dst)
            for filename in ("evolve-branding.js", "evolve-branding.css"):
                target.write(ROOT / "deployment" / filename, prefix + filename)
    temporary.replace(output)
    resource_manifest = json.loads((ROOT / "resources/UPSTREAM.json").read_text())
    for item in resource_manifest["files"]:
        compressed = ROOT / item["path"]
        if digest(compressed) != item["sha256"]:
            raise SystemExit(f"Bundled resource checksum mismatch: {compressed.name}")
        destination = runtime / compressed.name.removesuffix(".xz")
        with lzma.open(compressed, "rb") as src, destination.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        if digest(destination) != item["uncompressed_sha256"]:
            raise SystemExit(f"Decompressed resource checksum mismatch: {destination.name}")
    (runtime / "BUILD.json").write_text(json.dumps({"upstream_url": URL, "upstream_sha256": SHA256, "branded_sha256": digest(output), "ui_index": index, "licence": "AGPL-3.0-only; required upstream logos retained"}, indent=2) + "\n")
    print(f"Prepared {output}; database models and workflows verified. Run the guided setup; no server was started.")

if __name__ == "__main__":
    main()
