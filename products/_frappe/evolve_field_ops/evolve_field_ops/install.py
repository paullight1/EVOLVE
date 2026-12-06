import frappe

from evolve_field_ops.access import ROLE_PAIRS


def before_install():
    profile = frappe.conf.get("evolve_profile")
    if profile not in ROLE_PAIRS:
        frappe.throw("Set evolve_profile to waste or guard before installing Field Operations.")
    if profile == "guard" and "hrms" not in frappe.get_installed_apps():
        frappe.throw("Install HRMS before the Guard profile.")
    # Both sets must exist for standard DocType permission rows at sync time.
    # Only assign the relevant roles on the isolated site.
    for pair in ROLE_PAIRS.values():
        for role in pair:
            if not frappe.db.exists("Role", role):
                frappe.get_doc({
                    "doctype": "Role", "role_name": role, "desk_access": 1, "is_custom": 1,
                }).insert(ignore_permissions=True)
