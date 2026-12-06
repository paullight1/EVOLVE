"""Permission-checked, transactional custody actions and append-only event records."""

import re

import frappe
from frappe.utils import get_datetime, now_datetime

from evolve_care.policy import (
    ACTIONS, OPERATOR, SUPERVISOR, PROFILES, RuleViolation,
    plan_bays, plan_transition, reference_text,
)

CASE = "Evolve Care Case"
BAY = "Evolve Care Bay"
EVENT = "Evolve Care Event"
EVENT_TOKEN = object()
CONTROLLED = (
    "profile", "status", "current_bay", "hold_reference", "authorization_reference",
    "release_reference", "service_at", "service_location", "revision",
)
IDENTITY = ("case_reference", "deceased_name", "contact_name", "contact_phone")


def site_profile():
    profile = frappe.conf.get("evolve_profile")
    if profile not in PROFILES:
        frappe.throw("Evolve Care is unavailable for this site profile.", frappe.PermissionError)
    return profile


def roles():
    user = frappe.session.user
    if user == "Guest":
        frappe.throw("Authentication required.", frappe.PermissionError)
    assigned = set(frappe.get_roles(user))
    supervisor = user == "Administrator" or bool(assigned & {SUPERVISOR, "System Manager"})
    if not supervisor and OPERATOR not in assigned:
        frappe.throw("Care staff access required.", frappe.PermissionError)
    return supervisor


def event(case, action, reference, changes=None):
    changes = changes or {}
    revision = changes.get("revision", case.revision)
    payload = {
        "doctype": EVENT,
        "event_key": f"{case.name}-{revision}",
        "care_case": case.name,
        "revision": revision,
        "action": action,
        "event_at": now_datetime(),
        "actor": frappe.session.user,
        "from_status": "" if action == "Register" else case.status,
        "to_status": changes.get("status", case.status),
        "from_bay": case.current_bay or None,
        "to_bay": changes.get("current_bay", case.current_bay) or None,
        "reference": reference,
        "service_at": changes.get("service_at"),
        "service_location": changes.get("service_location"),
    }
    record = frappe.get_doc(payload)
    record.flags.care_event_token = EVENT_TOKEN
    record.insert(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def perform_action(case_name, action, reference, expected_revision, bay=None,
                   service_at=None, location=None):
    profile = site_profile()
    supervisor = roles()
    if not isinstance(action, str) or action not in ACTIONS:
        frappe.throw("Unknown care action.")
    if not isinstance(case_name, str) or not case_name or len(case_name) > 140:
        frappe.throw("Invalid case identifier.")
    # Revision is required even for non-status actions: a stale UI or repeat
    # submission cannot silently replace a newer authorization or schedule.
    if isinstance(expected_revision, bool) or not re.fullmatch(r"[0-9]{1,10}", str(expected_revision)):
        frappe.throw("A valid case revision is required.")
    if int(expected_revision) >= 2147483647:
        frappe.throw("A valid case revision is required.")
    frappe.db.savepoint("evolve_care_transition")
    try:
        case = frappe.get_doc(CASE, case_name, for_update=True)
        case.check_permission("write")
        if int(case.revision) != int(expected_revision):
            frappe.throw("This case changed. Reload before performing another action.")
        state = {key: case.get(key) for key in CONTROLLED}
        if state.get("service_at"):
            state["service_at"] = get_datetime(state["service_at"])
        if action == "Schedule Service":
            if not service_at:
                frappe.throw("Service date and time are required.")
            service_at = get_datetime(service_at)
        else:
            service_at = None
        now = now_datetime()
        ref = reference_text(reference)
        patch = plan_transition(
            profile, state, action, ref, supervisor=supervisor, bay=bay,
            service_at=service_at, location=location, now=now,
        )
        old_bay = case.current_bay or None
        new_bay = patch.get("current_bay", old_bay) or None
        # All writers lock the case first, then storage rows in stable order.
        locked = {}
        for name in sorted({x for x in (old_bay, new_bay) if x}):
            slot = frappe.get_doc(BAY, name, for_update=True)
            slot.check_permission("read")
            locked[name] = {"enabled": slot.enabled, "occupied_case": slot.occupied_case}
        occupancy = plan_bays(case.name, old_bay, new_bay, locked)
        patch["revision"] = int(case.revision) + 1
        for name, occupant in occupancy.items():
            frappe.db.set_value(BAY, name, "occupied_case", occupant)
        # Ordinary document edits are rejected by the controllers. Only this
        # checked service writes state, with the matching event in the same
        # transaction. No explicit commit: Frappe owns the POST transaction.
        frappe.db.set_value(CASE, case.name, patch)
        event(case, action, ref, patch)
        return {"case": case.name, "revision": patch["revision"],
                "status": patch.get("status", case.status)}
    except RuleViolation as exc:
        frappe.db.rollback(save_point="evolve_care_transition")
        frappe.throw(str(exc))
    except Exception:
        frappe.db.rollback(save_point="evolve_care_transition")
        raise
