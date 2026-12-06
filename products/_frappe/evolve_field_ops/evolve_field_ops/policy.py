"""Framework-independent business rules shared by the Frappe adapters."""
from datetime import date, datetime
import json
import re

MAX_GRAMS = 2_000_000_000
MAX_REVISION = 2_147_483_646
MAX_CHECKPOINTS = 100
MAX_INCIDENTS = 100
WASTE_ACTIONS = {"Collect", "Miss", "Retry", "Dispose", "Dispatch Reference", "Link Invoice"}
GUARD_ACTIONS = {"Start", "Visit", "Incident", "Resolve Incident", "Finish", "Abort"}


class RuleViolation(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise RuleViolation(message)


def text(value, label="Reference", maximum=140):
    require(isinstance(value, str), f"{label} is required.")
    value = value.strip()
    require(0 < len(value) <= maximum and not any(ord(c) < 32 for c in value),
            f"{label} must contain 1–{maximum} single-line characters.")
    return value


def integer(value, label, minimum=0, maximum=MAX_GRAMS):
    require(not isinstance(value, bool) and bool(re.fullmatch(r"[0-9]{1,10}", str(value))),
            f"{label} must be a whole number.")
    number = int(value)
    require(minimum <= number <= maximum, f"{label} is outside the supported range.")
    return number


def revision(value):
    return integer(value, "Revision", 0, MAX_REVISION)


def service_date(value, weekday, today):
    require(isinstance(value, date) and not isinstance(value, datetime), "Invalid service date.")
    require(value >= today and (value - today).days <= 90, "Choose a date in the next 90 days.")
    require(value.weekday() == weekday, "Date does not match the route weekday.")
    return value


def waste_transition(state, action, reference, *, manager=False, detail=None,
                     gross_grams=None, tare_grams=None, invoice=None):
    require(action in WASTE_ACTIONS, "Unknown waste action.")
    text(reference)
    status = state.get("status")
    if action == "Collect":
        require(status == "Scheduled", "Only scheduled pickups can be collected.")
        return {"status": "Collected", "collection_reference": text(reference)}
    if action == "Miss":
        require(status == "Scheduled", "Only scheduled pickups can be marked missed.")
        return {"status": "Missed", "miss_reason": text(detail, "Missed-pickup reason", 240)}
    if action == "Retry":
        require(manager and status == "Missed", "A manager must reopen a missed pickup.")
        return {"status": "Scheduled", "miss_reason": None}
    if action == "Dispose":
        require(status == "Collected", "Disposal requires a collected pickup.")
        gross = integer(gross_grams, "Gross weight", 1)
        tare = integer(tare_grams, "Tare weight")
        require(gross > tare, "Gross weight must exceed tare weight.")
        return {"status": "Disposed", "gross_grams": gross, "tare_grams": tare,
                "net_grams": gross - tare, "disposal_site": text(detail, "Disposal site"),
                "disposal_reference": text(reference)}
    if action == "Dispatch Reference":
        require(manager and status in {"Scheduled", "Missed"} and not state.get("dispatch_reference"),
                "A manager may record one dispatch reference before collection.")
        return {"dispatch_reference": text(reference)}
    if action == "Link Invoice":
        require(manager and status == "Disposed" and not state.get("sales_invoice"),
                "A manager may link one invoice after disposal.")
        return {"sales_invoice": text(invoice, "Sales invoice")}
    raise RuleViolation("Unhandled waste action.")


def parse_list(value, label, limit=MAX_CHECKPOINTS):
    if value is None or value == "":
        return []
    try:
        items = json.loads(value) if isinstance(value, str) else value
    except (TypeError, ValueError) as exc:
        raise RuleViolation(f"{label} is invalid.") from exc
    require(isinstance(items, list) and len(items) <= limit and
            all(isinstance(x, str) and 0 < len(x) <= 140 for x in items),
            f"{label} is invalid.")
    require(len(set(items)) == len(items), f"{label} contains duplicates.")
    return list(items)


def encoded(items):
    return json.dumps(items, ensure_ascii=False, separators=(",", ":"))


def shift_window(start, end):
    require(isinstance(start, datetime) and isinstance(end, datetime) and start < end,
            "Shift end must be later than start.")
    require((end - start).total_seconds() <= 24 * 3600, "A shift cannot exceed 24 hours.")


def guard_transition(state, action, reference, *, manager=False, assigned=False,
                     checkpoint=None, incident=None, detail=None, now=None, event_key=None):
    require(action in GUARD_ACTIONS, "Unknown guard action.")
    text(reference)
    status = state.get("status")
    plan = parse_list(state.get("checkpoint_plan"), "Checkpoint plan")
    visited = parse_list(state.get("visited_checkpoints"), "Visited checkpoints")
    pending = parse_list(state.get("pending_incidents"), "Pending incidents", MAX_INCIDENTS)
    require(set(visited) <= set(plan), "Checkpoint history is inconsistent.")
    require(isinstance(now, datetime), "Invalid operation time.")
    if action == "Resolve Incident":
        require(manager and incident in pending, "A manager must select an unresolved incident.")
        return {"pending_incidents": encoded([item for item in pending if item != incident])}
    if action == "Abort":
        require(manager and status in {"Scheduled", "Active"}, "Only managers may abort an open shift.")
        return {"status": "Aborted", "ended_at": now}
    require(assigned, "Only the assigned officer can record patrol actions.")
    if action == "Start":
        require(status == "Scheduled", "Shift is not scheduled.")
        start, end = state.get("planned_start"), state.get("planned_end")
        shift_window(start, end)
        require(start <= now < end, "Start is outside the scheduled shift window.")
        return {"status": "Active", "started_at": now}
    require(status == "Active", "Start the shift before recording patrol activity.")
    if action == "Visit":
        require(now <= state["planned_end"], "Checkpoint visit is outside the shift window.")
        require(checkpoint in plan and checkpoint not in visited, "Checkpoint is not outstanding for this shift.")
        return {"visited_checkpoints": encoded(visited + [checkpoint])}
    if action == "Incident":
        require(len(pending) < MAX_INCIDENTS, "Resolve earlier incidents before adding another.")
        text(detail, "Incident summary", 240)
        return {"pending_incidents": encoded(pending + [text(event_key, "Incident event ID")])}
    if action == "Finish":
        require(set(plan) == set(visited), "All planned checkpoints must be visited; otherwise ask a manager to abort.")
        return {"status": "Completed", "ended_at": now}
    raise RuleViolation("Unhandled guard action.")
