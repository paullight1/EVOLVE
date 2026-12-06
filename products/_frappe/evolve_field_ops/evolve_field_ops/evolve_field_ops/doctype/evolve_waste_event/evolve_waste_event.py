import frappe
from frappe.model.document import Document
from evolve_field_ops.access import require_access
from evolve_field_ops.operations import deny_delete
from evolve_field_ops.policy import RuleViolation, text

from evolve_field_ops.operations import require_generated


class EvolveWasteEvent(Document):
    def validate(self):
        require_access("waste")
        require_generated(self)

    def on_trash(self):
        deny_delete()
