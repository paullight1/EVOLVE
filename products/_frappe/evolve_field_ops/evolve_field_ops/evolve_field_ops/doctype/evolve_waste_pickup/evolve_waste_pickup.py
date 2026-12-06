import frappe
from frappe.model.document import Document
from evolve_field_ops.access import require_access
from evolve_field_ops.operations import deny_delete
from evolve_field_ops.policy import RuleViolation, text

from evolve_field_ops.operations import require_generated


class EvolveWastePickup(Document):
    def validate(self):
        require_access("waste", manager=True)
        require_generated(self)
        if self.status != "Scheduled" or self.revision:
            frappe.throw("Generated pickups must start scheduled.")

    def on_trash(self):
        deny_delete()
