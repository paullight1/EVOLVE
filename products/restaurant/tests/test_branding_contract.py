"""Validate compatibility with the pinned templates without a database.
Requires lxml and PyYAML: python3 -m pip install lxml PyYAML
"""
import ast
from pathlib import Path
from lxml import etree
import yaml

root = Path(__file__).resolve().parents[1]
addon = root / "addons/evolve_restaurant"
manifest = ast.literal_eval((addon / "__manifest__.py").read_text())
for dependency in manifest["depends"]:
    assert (root / "core/addons" / dependency / "__manifest__.py").is_file(), dependency
for assets in manifest["assets"].values():
    for asset in assets:
        assert (root / "addons" / asset).is_file(), asset
sources = {
    "web.layout": root / "core/addons/web/views/webclient_templates.xml",
    "web.login_layout": root / "core/addons/web/views/webclient_templates.xml",
    "point_of_sale.index": root / "core/addons/point_of_sale/views/pos_assets_index.xml",
}
patches = etree.parse(str(addon / "views/branding.xml"))
for template in patches.xpath("//template[@inherit_id]"):
    inherited = template.get("inherit_id")
    source = etree.parse(str(sources[inherited]))
    target = source.xpath("//template[@id=$id]", id=inherited)[0]
    for patch in template.findall("xpath"):
        assert len(target.xpath(patch.get("expr"))) == 1, (inherited, patch.get("expr"))
navbar = etree.parse(str(root / "core/addons/point_of_sale/static/src/app/components/navbar/navbar.xml"))
for patch in etree.parse(str(addon / "static/src/xml/navbar.xml")).xpath("//xpath"):
    assert len(navbar.xpath(patch.get("expr"))) == 1
for filename in (root / "scripts").glob("*.py"):
    compile(filename.read_text(), str(filename), "exec")
compose = yaml.safe_load((root / "compose.yaml").read_text())
assert compose["services"]["initialize"]["command"] == ["initialize"]
assert compose["services"]["app"]["ports"][0].startswith("127.0.0.1:")
assert set(compose["volumes"]) == {"restaurant_database", "restaurant_files"}
for filename in (addon / "static/description").glob("*.svg"):
    etree.parse(str(filename))
print("PASS: dependencies, assets, inherited views, POS navbar, Python syntax, SVGs, deployment isolation.")
