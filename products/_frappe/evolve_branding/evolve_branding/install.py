"""Idempotent identity configuration; no business records or users are created."""

from evolve_branding.branding import LOGO, site_brand, update_website_context


def _set_existing_fields(doctype, values):
    import frappe

    if not frappe.db.exists("DocType", doctype):
        return
    meta = frappe.get_meta(doctype)
    supported = {field: value for field, value in values.items() if meta.has_field(field)}
    if supported:
        frappe.db.set_single_value(doctype, supported)


def apply_branding():
    import frappe

    brand = site_brand()
    context = update_website_context({})
    _set_existing_fields("Website Settings", {
        "app_name": brand["name"],
        "website_title": brand["name"],
        "favicon": LOGO,
        "splash_image": LOGO,
        "banner_image": LOGO,
        "brand_html": context["brand_html"],
    })
    _set_existing_fields("Navbar Settings", {"app_logo": LOGO})
    # CRM has supported, first-class branding settings; use these rather than
    # replacing arbitrary content or removing upstream legal attribution.
    _set_existing_fields("FCRM Settings", {
        "brand_name": "Evolve CRM", "brand_logo": LOGO, "favicon": LOGO,
    })
    frappe.clear_cache()
    return {"profile": brand["id"], "name": brand["name"], "logo": LOGO}

