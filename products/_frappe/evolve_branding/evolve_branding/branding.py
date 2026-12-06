"""Site-specific identity using public Frappe extension hooks.

Internal app names, document types, database identifiers and licence notices
remain upstream-compatible. Product names are presentation metadata only.
"""

from functools import lru_cache
from html import escape
from importlib.resources import files
import json

ASSET_ROOT = "/assets/evolve_branding"
LOGO = f"{ASSET_ROOT}/images/evolve-mark.svg"


@lru_cache(maxsize=1)
def profiles():
    return json.loads(files("evolve_branding").joinpath("profiles.json").read_text())


def get_profile(key="erp"):
    if key not in profiles():
        raise ValueError(f"Unknown Evolve profile: {key!r}")
    return dict(profiles()[key], id=key)


def site_brand():
    import frappe

    profile = get_profile(frappe.conf.get("evolve_profile") or "erp")
    return {
        "id": profile["id"],
        "name": profile["name"],
        "logo": LOGO,
        "primary": "#087443",
        "home": profile["home"],
    }


def extend_bootinfo(bootinfo):
    brand = site_brand()
    bootinfo["evolve_branding"] = brand
    bootinfo["app_logo_url"] = LOGO
    names = {
        "frappe": "Evolve Workspace",
        "erpnext": brand["name"],
        "hrms": brand["name"] if brand["id"] in ("attendance", "guard") else "Evolve HR",
        "lending": "Evolve Collections",
        "nigeria_compliance_via_digitax": "Evolve Invoice",
        "exim": "Evolve Trade",
        "crm": "Evolve CRM",
        "education": "Evolve School",
        "healthcare": "Evolve Hospital",
        "evolve_field_ops": brand["name"] if brand["id"] in ("waste", "guard") else "Evolve Field Operations",
        "evolve_branding": "Evolve",
        "evolve_property": "Evolve Property",
    }
    # v16 app rail uses app_data; compatible clients may wrap apps_data in apps.
    for collection in ("app_data", "apps_data"):
        entries = bootinfo.get(collection) or []
        if isinstance(entries, dict):
            entries = entries.get("apps") or []
        for app in entries:
            key = app.get("app_name") or app.get("name")
            if key in names:
                app["app_title"] = names[key]
                app["title"] = names[key]
                app["app_logo_url"] = LOGO
                app["logo"] = LOGO
    navbar = bootinfo.get("navbar_settings")
    if isinstance(navbar, dict):
        navbar["app_logo"] = LOGO


def update_website_context(context):
    brand = site_brand()
    # Frappe's website base template serializes context.boot, rather than every
    # top-level context value. Preserve its existing values and expose identity
    # through the same boot key consumed by the Desk/website branding script.
    boot = dict(context.get("boot") or {})
    boot["evolve_branding"] = brand
    return {
        "boot": boot,
        "app_name": brand["name"],
        "website_title": brand["name"],
        "favicon": LOGO,
        "splash_image": LOGO,
        "evolve_branding": brand,
        "brand_html": (
            f'<img src="{LOGO}" alt="{escape(brand["name"])}" '
            'width="32" height="32"> '
            f'<span>{escape(brand["name"])}</span>'
        ),
    }

