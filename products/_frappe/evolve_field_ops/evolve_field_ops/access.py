"""Site/profile isolation and server-side access rules for field operations."""
import frappe

ROLE_PAIRS = {
    "waste": ("Evolve Waste Operator", "Evolve Waste Manager"),
    "guard": ("Evolve Guard Officer", "Evolve Guard Manager"),
}
GUARD_ASSIGNED = {"Evolve Guard Shift", "Evolve Guard Event"}


def profile_for(doctype):
    if doctype.startswith("Evolve Waste "):
        return "waste"
    if doctype.startswith("Evolve Guard "):
        return "guard"
    return None


def access_level(profile, user=None):
    user = user or frappe.session.user
    if profile not in ROLE_PAIRS or frappe.conf.get("evolve_profile") != profile or user == "Guest":
        return None
    roles = set(frappe.get_roles(user))
    staff, manager = ROLE_PAIRS[profile]
    if user == "Administrator" or roles & {"System Manager", manager}:
        return "manager"
    return "staff" if staff in roles else None


def require_access(profile, *, manager=False):
    level = access_level(profile)
    if not level or (manager and level != "manager"):
        frappe.throw("Field operations access denied.", frappe.PermissionError)
    return level


def query_conditions(user=None, doctype=None):
    if not doctype:
        return "1=0"
    user = user or frappe.session.user
    profile = profile_for(doctype)
    level = access_level(profile, user)
    if not level:
        return "1=0"
    if level == "staff" and profile == "guard":
        if doctype not in GUARD_ASSIGNED:
            return "1=0"
        # doctype is restricted to an explicit allowlist above.
        return f"`tab{doctype}`.`assigned_user` = {frappe.db.escape(user)}"
    return ""


def document_permission(doc, ptype=None, user=None, **kwargs):
    user = user or frappe.session.user
    profile = profile_for(doc.doctype)
    level = access_level(profile, user)
    if not level:
        return False
    if level == "manager":
        return True  # DocPerm still limits the operation.
    if ptype not in (None, "read", "select"):
        return False
    if profile == "guard":
        return doc.doctype in GUARD_ASSIGNED and doc.get("assigned_user") == user
    return True
