import frappe
from frappe.model.document import Document
from evolve_field_ops.access import require_access
from evolve_field_ops.operations import deny_delete
from evolve_field_ops.policy import RuleViolation, text

from evolve_field_ops.policy import integer


class EvolveWasteBin(Document):
    def before_naming(self):
        try:
            self.bin_code = text(self.bin_code, "Bin code")
        except RuleViolation as exc:
            frappe.throw(str(exc))

    def validate(self):
        require_access("waste", manager=True)
        try:
            self.pickup_address = text(self.pickup_address, "Pickup address", 140)
            self.capacity_litres = integer(self.capacity_litres, "Bin capacity", 1, 100000)
        except RuleViolation as exc:
            frappe.throw(str(exc))
        if not self.is_new() and self.has_value_changed("bin_code"):
            frappe.throw("Bin identifier cannot be changed.")
        old = self.get_doc_before_save()
        for route in sorted({x for x in (self.route, old.route if old else None) if x}):
            route_doc = frappe.get_doc("Evolve Waste Route", route, for_update=True)
            route_doc.check_permission("read")
            if route == self.route and self.enabled and not route_doc.enabled:
                frappe.throw("An enabled bin requires an active route.")

    def on_trash(self):
        deny_delete()
