import frappe
from frappe.model.document import Document
from evolve_field_ops.access import require_access
from evolve_field_ops.operations import deny_delete
from evolve_field_ops.policy import RuleViolation, text

from frappe.utils import get_datetime, now_datetime

from evolve_field_ops.access import ROLE_PAIRS
from evolve_field_ops.operations import immutable, record_event
from evolve_field_ops.policy import MAX_CHECKPOINTS, encoded, shift_window


class EvolveGuardShift(Document):
    def validate(self):
        require_access("guard", manager=True)
        immutable(self)
        try:
            start = get_datetime(self.planned_start)
            end = get_datetime(self.planned_end)
            shift_window(start, end)
            if start < now_datetime():
                raise RuleViolation("New shifts must begin in the future.")
        except RuleViolation as exc:
            frappe.throw(str(exc))

        # Lock employee before the overlap check. Other shift creators for
        # this employee wait; actions on existing shifts never lock employees.
        employee = frappe.get_doc("Employee", self.employee, for_update=True)
        employee.check_permission("read")
        if employee.status != "Active" or not employee.user_id:
            frappe.throw("Choose an active employee with a linked user account.")
        if not frappe.db.get_value("User", employee.user_id, "enabled"):
            frappe.throw("The employee's user account is disabled.")
        if ROLE_PAIRS["guard"][0] not in frappe.get_roles(employee.user_id):
            frappe.throw("The assigned user must have the Evolve Guard Officer role.")
        overlap = frappe.db.get_value("Evolve Guard Shift", [
            ["employee", "=", self.employee], ["planned_start", "<", end],
            ["planned_end", ">", start], ["status", "in", ["Scheduled", "Active", "Completed"]],
        ], "name", for_update=True, order_by="name")
        if overlap:
            frappe.throw("This employee already has an overlapping shift.")

        post = frappe.get_doc("Evolve Guard Post", self.post, for_update=True)
        post.check_permission("read")
        if not post.enabled:
            frappe.throw("The assigned post is disabled.")
        checkpoints = frappe.get_list("Evolve Guard Checkpoint", filters={"post": self.post, "enabled": 1},
                                      pluck="name", order_by="name", limit_page_length=MAX_CHECKPOINTS + 1)
        if not 0 < len(checkpoints) <= MAX_CHECKPOINTS:
            frappe.throw("Configure between 1 and 100 active checkpoints for this post.")
        self.assigned_user = employee.user_id
        self.post_location = post.location
        self.checkpoint_plan = encoded(checkpoints)
        self.visited_checkpoints = "[]"
        self.pending_incidents = "[]"
        self.started_at = None
        self.ended_at = None
        self.status = "Scheduled"
        self.revision = 0

    def after_insert(self):
        record_event("guard", self, 0, "Assign", self.post, {"status": "Scheduled"})

    def on_trash(self):
        deny_delete()
