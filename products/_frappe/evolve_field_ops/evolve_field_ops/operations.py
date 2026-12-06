"""Server-side Frappe adapters. POST-only operations; no explicit commits."""
import hashlib
import json
import re

import frappe
from frappe.utils import get_datetime, getdate, now_datetime

from evolve_field_ops.access import require_access
from evolve_field_ops.policy import (
    WASTE_ACTIONS, GUARD_ACTIONS, RuleViolation, waste_transition, guard_transition,
    revision, text, service_date, encoded, MAX_CHECKPOINTS, shift_window,
)

TOKEN = object()
WASTE_PICKUP = "Evolve Waste Pickup"
GUARD_SHIFT = "Evolve Guard Shift"
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def guarded(call):
    """Rollback DB writes on failure, including event creation."""
    frappe.db.savepoint("evolve_field_operation")
    try:
        return call()
    except RuleViolation as exc:
        frappe.db.rollback(save_point="evolve_field_operation")
        frappe.throw(str(exc))
    except Exception:
        frappe.db.rollback(save_point="evolve_field_operation")
        raise


def record_event(profile, doc, number, action, reference, patch, *, detail=None, checkpoint=None, incident=None):
    kind = "Waste" if profile == "waste" else "Guard"
    data = {
        "doctype": f"Evolve {kind} Event",
        "event_key": f"{doc.name}-{number}",
        "operation": doc.name,
        "revision": number,
        "action": action,
        "reference": reference,
        "actor": frappe.session.user,
        "event_at": now_datetime(),
        "previous_status": "" if number == 0 else doc.status,
        "resulting_status": patch.get("status", doc.status),
        "changes_json": json.dumps(patch, default=str, ensure_ascii=False, sort_keys=True),
        "detail": detail,
    }
    if profile == "guard":
        data.update(assigned_user=doc.assigned_user, checkpoint=checkpoint, incident_event=incident)
    entry = frappe.get_doc(data)
    entry.flags.field_ops_token = TOKEN
    entry.insert(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def generate_pickups(route, date):
    """One immutable pickup per active bin per service date; repeat calls are safe."""
    require_access("waste", manager=True)
    def generate():
        route_id = text(route, "Route")
        if not isinstance(date, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
            raise RuleViolation("Use YYYY-MM-DD for the service date.")
        route_doc = frappe.get_doc("Evolve Waste Route", route_id, for_update=True)
        route_doc.check_permission("read")
        if not route_doc.enabled:
            raise RuleViolation("Route is disabled.")
        day = service_date(getdate(date), WEEKDAYS.index(route_doc.weekday), getdate(now_datetime()))
        bins = frappe.get_list("Evolve Waste Bin", filters={"route": route_id, "enabled": 1},
                               fields=["name", "customer", "pickup_address"], order_by="name", limit_page_length=501)
        if len(bins) > 500:
            raise RuleViolation("Limit a route to 500 enabled bins; split this route.")
        created = existing = 0
        for row in bins:
            # Date and immutable bin ID define the occurrence, even after reassignment.
            key = hashlib.sha256(f"{row.name}|{day.isoformat()}".encode()).hexdigest()
            if frappe.db.exists(WASTE_PICKUP, key):
                existing += 1
                continue
            doc = frappe.get_doc({
                "doctype": WASTE_PICKUP, "pickup_key": key, "route": route_id, "bin": row.name,
                "customer": row.customer, "pickup_address": row.pickup_address,
                "service_date": day, "status": "Scheduled", "revision": 0,
            })
            doc.flags.field_ops_token = TOKEN
            doc.insert(ignore_permissions=True)
            record_event("waste", doc, 0, "Generate", route_id, {"status": "Scheduled"})
            created += 1
        return {"created": created, "existing": existing, "service_date": day.isoformat()}
    return guarded(generate)


@frappe.whitelist(methods=["POST"])
def perform_action(kind, name, action, expected_revision, reference,
                   detail=None, gross_grams=None, tare_grams=None, invoice=None,
                   checkpoint=None, incident=None):
    if kind not in ("waste", "guard"):
        frappe.throw("Unknown product.")
    level = require_access(kind)
    manager = level == "manager"
    def perform():
        record_name = text(name, "Record")
        action_name = text(action, "Action")
        rev = revision(expected_revision)
        ref = text(reference)
        if detail not in (None, ""):
            detail_text = text(detail, "Details", 240)
        else:
            detail_text = None
        if kind == "waste":
            if action_name not in WASTE_ACTIONS:
                raise RuleViolation("Unknown waste action.")
            doc = frappe.get_doc(WASTE_PICKUP, record_name, for_update=True)
        else:
            if action_name not in GUARD_ACTIONS:
                raise RuleViolation("Unknown guard action.")
            doc = frappe.get_doc(GUARD_SHIFT, record_name, for_update=True)
        doc.check_permission("read")
        if int(doc.revision) != rev:
            raise RuleViolation("Record changed; reload before recording another action.")
        number = rev + 1
        state = doc.as_dict()
        if kind == "waste":
            patch = waste_transition(state, action_name, ref, manager=manager, detail=detail_text,
                                     gross_grams=gross_grams, tare_grams=tare_grams, invoice=invoice)
            if action_name in {"Collect", "Miss"} and getdate(doc.service_date) > getdate(now_datetime()):
                raise RuleViolation("The pickup is not due yet.")
            if action_name == "Link Invoice":
                invoice_doc = frappe.get_doc("Sales Invoice", patch["sales_invoice"], for_update=True)
                invoice_doc.check_permission("read")
                if invoice_doc.docstatus != 1 or invoice_doc.customer != doc.customer or invoice_doc.is_return:
                    raise RuleViolation("Choose a submitted, non-return invoice for the pickup customer.")
        else:
            for field in ("planned_start", "planned_end"):
                state[field] = get_datetime(state[field])
            patch = guard_transition(state, action_name, ref, manager=manager,
                                     assigned=doc.assigned_user == frappe.session.user,
                                     checkpoint=checkpoint, incident=incident, detail=detail_text,
                                     now=now_datetime(), event_key=f"{doc.name}-{number}")
        patch["revision"] = number
        frappe.db.set_value(doc.doctype, doc.name, patch)
        record_event(kind, doc, number, action_name, ref, patch, detail=detail_text,
                     checkpoint=checkpoint if action_name == "Visit" else None,
                     incident=incident if action_name == "Resolve Incident" else None)
        return {"name": doc.name, "revision": number, "status": patch.get("status", doc.status)}
    return guarded(perform)


def immutable(doc):
    if not doc.is_new():
        frappe.throw("Use the recorded operational actions; direct changes are disabled.")


def require_generated(doc):
    immutable(doc)
    if doc.flags.get("field_ops_token") is not TOKEN:
        frappe.throw("Only the field operations service can create this record.", frappe.PermissionError)


def deny_delete():
    frappe.throw("Operational records cannot be deleted through this application.")
