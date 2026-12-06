import frappe
from frappe.model.document import Document
from evolve_field_ops.access import require_access
from evolve_field_ops.operations import deny_delete
from evolve_field_ops.policy import RuleViolation, text

class EvolveWasteRoute(Document):
    def before_naming(self):
        try:
            self.route_code = text(self.route_code, "Route code")
        except RuleViolation as exc:
            frappe.throw(str(exc))

    def validate(self):
        require_access("waste", manager=True)
        try:
            self.route_name = text(self.route_name, "Route name")
            self.area = text(self.area, "Service area")
        except RuleViolation as exc:
            frappe.throw(str(exc))
        if not self.is_new() and self.has_value_changed("route_code"):
            frappe.throw("Route code cannot be changed.")

    def on_trash(self):
        deny_delete()
