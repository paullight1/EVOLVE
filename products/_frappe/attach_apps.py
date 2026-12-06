#!/usr/bin/env python3
"""Copy vendored Evolve apps into an initialized, compatible Frappe Bench.

This never changes a site's database. Installation/migration is a separate,
explicit step. Default mode prints the plan; --apply copies and registers apps.
"""

import argparse
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PROFILES = ROOT / "products/_frappe/evolve_branding/evolve_branding/profiles.json"
SOURCES = {
    "erpnext": "foundations/frappe/erpnext",
    "lending": "foundations/frappe/lending",
    "nigeria_compliance_via_digitax": "products/invoice/digitax",
    "exim": "products/trade/exim",
    "hrms": "foundations/frappe/hrms",
    "crm": "foundations/frappe/crm",
    "education": "foundations/frappe/education",
    "healthcare": "foundations/frappe/marley",
    "evolve_branding": "products/_frappe/evolve_branding",
    "evolve_field_ops": "products/_frappe/evolve_field_ops",
    "evolve_property": "products/property/evolve_property",
    "evolve_retail": "products/retail/evolve_retail",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bench", type=Path, required=True)
    parser.add_argument("--profile", choices=json.loads(PROFILES.read_text()), required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    profile = json.loads(PROFILES.read_text())[args.profile]
    bench = args.bench.resolve()
    plan = [{"app": app, "source": str(ROOT / SOURCES[app]), "destination": str(bench / "apps" / app)} for app in profile["apps"]]
    print(json.dumps({"profile": args.profile, "name": profile["name"], "framework": "16.63.1", "apps": plan}, indent=2))
    if not args.apply:
        return
    python = bench / "env/bin/python"
    apps_txt = bench / "sites/apps.txt"
    if not python.is_file() or not apps_txt.is_file():
        parser.error("Initialize a Frappe v16.63.1 Bench first; env/bin/python and sites/apps.txt are required.")
    version = subprocess.check_output([str(python), "-c", "import frappe; print(frappe.__version__)"], cwd=bench, text=True).strip()
    if version != "16.63.1":
        parser.error(f"Expected pinned Frappe 16.63.1; found {version}. Validate an upgrade separately.")
    # Preflight every path before copying anything; never overwrite an existing app.
    for item in plan:
        if Path(item["destination"]).exists():
            parser.error(f"Destination already exists: {item['destination']}. Keep the existing app and review it manually.")
        if not (Path(item["source"]) / "pyproject.toml").is_file():
            parser.error(f"Missing source package: {item['source']}")
    for item in plan:
        shutil.copytree(item["source"], item["destination"], symlinks=True)
    # Frappe's monorepo import intentionally has no nested .git directories.
    # Register editable packages directly rather than misusing bench get-app on
    # a folder which is not an independent Git repository.
    registered = [name for name in apps_txt.read_text().splitlines() if name]
    for item in plan:
        subprocess.run([str(python), "-m", "pip", "install", "-e", item["destination"]], cwd=bench, check=True)
        if item["app"] not in registered:
            registered.append(item["app"])
        apps_txt.write_text("\n".join(registered) + "\n")
    print("Apps registered. Next: bench setup requirements --node; bench build. Then install apps on the chosen site in profile order.")


if __name__ == "__main__":
    main()

