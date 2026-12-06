"""Pure transition rules. No framework, database or external dependencies."""

from datetime import datetime

PROFILES = {"funeral", "mortuary"}
OPERATOR = "Evolve Care Operator"
SUPERVISOR = "Evolve Care Supervisor"
SUPERVISED = {"Authorize", "Revoke Authorization", "Hold", "Clear Hold", "Release"}
ACTIONS = SUPERVISED | {"Receive", "Admit", "Transfer", "Schedule Service", "Complete Service"}
STATES = {"Registered", "In Custody", "Released", "Completed"}


class RuleViolation(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise RuleViolation(message)


def reference_text(value, label="Reference"):
    require(isinstance(value, str) and 0 < len(value.strip()) <= 140, f"{label} is required (1–140 characters).")
    require(not any(ord(ch) < 32 for ch in value.strip()), f"{label} must be single-line.")
    return value.strip()


def plan_transition(profile, state, action, reference, *, supervisor=False,
                    bay=None, service_at=None, location=None, now=None):
    require(profile in PROFILES and state.get("profile") == profile, "Case belongs to a different product profile.")
    require(action in ACTIONS, "Unknown action.")
    ref = reference_text(reference)
    status = state.get("status")
    old_bay = state.get("current_bay") or None
    held = bool(state.get("hold_reference"))
    authorized = bool(state.get("authorization_reference"))
    require(status in STATES, "Invalid case status.")
    require(not (profile == "mortuary" and status == "In Custody" and not old_bay), "Custody storage is inconsistent.")
    require(not (old_bay and (profile != "mortuary" or status != "In Custody")), "Unexpected storage assignment.")
    require(action not in SUPERVISED or supervisor, "A care supervisor must perform this action.")
    require(status != "Completed", "A completed case is closed.")
    if action == "Authorize":
        require(status in {"Registered", "In Custody"} and not authorized, "Authorization is already set or custody is closed.")
        return {"authorization_reference": ref}
    if action == "Revoke Authorization":
        require(status in {"Registered", "In Custody"} and authorized, "No active authorization to revoke.")
        return {"authorization_reference": None}
    if action == "Hold":
        require(status in {"Registered", "In Custody"} and not held, "A hold is already active or custody is closed.")
        return {"hold_reference": ref}
    if action == "Clear Hold":
        require(status in {"Registered", "In Custody"} and held, "No active hold to clear.")
        return {"hold_reference": None}
    if action == "Receive":
        require(profile == "funeral" and status == "Registered", "Receive is only available for a registered funeral case.")
        return {"status": "In Custody"}
    if action == "Admit":
        require(profile == "mortuary" and status == "Registered", "Admit is only available for a registered mortuary case.")
        return {"status": "In Custody", "current_bay": reference_text(bay, "Storage bay")}
    if action == "Transfer":
        require(profile == "mortuary" and status == "In Custody", "Transfer requires an admitted mortuary case.")
        target = reference_text(bay, "Storage bay")
        require(target != old_bay, "Choose a different storage bay.")
        return {"current_bay": target}
    if action == "Release":
        require(status == "In Custody" and authorized and not held, "Release requires custody, active authorization and no hold.")
        return {"status": "Released", "current_bay": None, "release_reference": ref}
    if action == "Schedule Service":
        require(profile == "funeral", "Only funeral sites can schedule services.")
        require(isinstance(service_at, datetime) and isinstance(now, datetime) and service_at > now,
                "Service time must be in the future.")
        return {"service_at": service_at, "service_location": reference_text(location, "Service location")}
    if action == "Complete Service":
        require(profile == "funeral" and status == "Released" and authorized and not held,
                "Completion requires a released, authorized funeral case without a hold.")
        require(isinstance(state.get("service_at"), datetime) and isinstance(now, datetime)
                and state["service_at"] <= now, "A scheduled service must have reached its scheduled time.")
        return {"status": "Completed"}
    raise RuleViolation("Unhandled action.")


def plan_bays(case_name, old_bay, new_bay, bays):
    """Validate locked rows before any writes; return occupancy changes."""
    if old_bay == new_bay:
        if old_bay:
            require(old_bay in bays and bays[old_bay].get("occupied_case") == case_name,
                    "Existing storage assignment does not match the case.")
        return {}
    result = {}
    if old_bay:
        require(old_bay in bays and bays[old_bay].get("occupied_case") == case_name,
                "Existing storage assignment does not match the case.")
        result[old_bay] = None
    if new_bay:
        require(new_bay in bays and bool(bays[new_bay].get("enabled")), "Storage bay is disabled or missing.")
        require(not bays[new_bay].get("occupied_case"), "Storage bay is already occupied.")
        result[new_bay] = case_name
    return result
