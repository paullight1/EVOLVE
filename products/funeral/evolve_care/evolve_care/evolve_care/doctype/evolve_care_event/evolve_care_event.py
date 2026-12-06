import frappe
from frappe.model.document import Document

from evolve_care.operations import EVENT_TOKEN


class EvolveCareEvent(Document):
    def validate(self):
        if not self.is_new() or self.flags.get("care_event_token") is not EVENT_TOKEN:
            frappe.throw("Custody events can only be appended by the care service.", frappe.PermissionError)

    def on_trash(self):
        frappe.throw("Custody events cannot be deleted through the application.")
