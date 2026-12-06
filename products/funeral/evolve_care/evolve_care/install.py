import frappe

from evolve_care.policy import PROFILES, OPERATOR, SUPERVISOR


def before_install():
    if frappe.conf.get("evolve_profile") not in PROFILES:
        frappe.throw("Set evolve_profile to funeral or mortuary before installing Evolve Care.")
    for role in (OPERATOR, SUPERVISOR):
        if not frappe.db.exists("Role", role):
            frappe.get_doc({
                "doctype": "Role", "role_name": role,
                "desk_access": 1, "is_custom": 1,
            }).insert(ignore_permissions=True)
